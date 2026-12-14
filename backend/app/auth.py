"""Native password authentication with hashed, database-backed sessions."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import hashlib
import hmac
import secrets

from pydantic import BaseModel, EmailStr, Field
from .authentication import hash_password, verify_password
from .config import env
from fastapi import APIRouter, Cookie, HTTPException, Query, Response, status
from fastapi.responses import RedirectResponse
import httpx

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
SESSION_COOKIE = "domainintel_session"
STATE_COOKIE = "domainintel_oauth_state"
SESSION_DAYS = 7
RESET_MINUTES = 30
VERIFY_HOURS = 24


def _oauth_configuration_errors() -> bool:
    return not (_env("GITHUB_CLIENT_ID") and _env("GITHUB_CLIENT_SECRET"))


def _send_auth_email(address: str, subject: str, body: str) -> bool:
    """Attempt delivery; auth flows remain usable until SMTP is configured."""
    import smtplib
    from email.message import EmailMessage
    host, sender = _env("SMTP_HOST"), _env("SMTP_FROM")
    if not host or not sender:
        return False
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = sender, address, subject
    message.set_content(body)
    try:
        with smtplib.SMTP(host, int(_env("SMTP_PORT", "587")), timeout=10) as smtp:
            if _env("SMTP_USERNAME"):
                smtp.starttls()
                smtp.login(_env("SMTP_USERNAME"), _env("SMTP_PASSWORD"))
            smtp.send_message(message)
        return True
    except (OSError, smtplib.SMTPException, ValueError):
        return False



class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class Registration(Credentials):
    username: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_-]+$")


def _ensure_native_schema(conn) -> None:
    conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS password_hash TEXT")
    conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS email_verified BOOLEAN NOT NULL DEFAULT FALSE")


def _create_session(conn, user_id: int, response: Response):
    raw = secrets.token_urlsafe(48)
    expiry = datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)
    conn.execute("INSERT INTO sessions (user_id, session_token_hash, expires_at) VALUES (%s,%s,%s)", (user_id, _hash(raw), expiry))
    _cookie(response, raw, expiry)


@router.post("/register", status_code=201)
def register(payload: Registration, response: Response):
    _ensure_schema()
    try:
        with _db() as conn:
            _ensure_native_schema(conn)
            row = conn.execute("INSERT INTO users (github_id, username, email, password_hash, email_verified) VALUES (%s,%s,%s,%s,FALSE) RETURNING id,username,email,avatar_url", ("native:" + payload.email.lower(), payload.username, payload.email.lower(), hash_password(payload.password))).fetchone()
            raw = secrets.token_urlsafe(48)
            conn.execute("INSERT INTO email_verification_tokens (user_id,token_hash,expires_at) VALUES (%s,%s,%s)", (row[0], _hash(raw), datetime.now(timezone.utc)+timedelta(hours=VERIFY_HOURS)))
            link = _env('FRONTEND_URL', 'http://localhost:5173').rstrip('/') + '/verify-email?token=' + raw
            _send_auth_email(str(payload.email), "Verify your DomainIntel email", f"Verify your email within 24 hours: {link}")
            _create_session(conn, row[0], response)
    except HTTPException:
        raise
    except Exception as exc:
        if getattr(exc, "sqlstate", None) == "23505":
            raise HTTPException(status_code=409, detail="An account with this email or username already exists") from exc
        raise HTTPException(status_code=503, detail="Authentication database unavailable") from exc
    return {"id": row[0], "username": row[1], "email": row[2], "avatar_url": row[3]}


@router.post("/login")
def native_login(payload: Credentials, response: Response):
    _ensure_schema()
    try:
        with _db() as conn:
            _ensure_native_schema(conn)
            row = conn.execute("SELECT id,username,email,avatar_url,password_hash FROM users WHERE email=%s", (payload.email.lower(),)).fetchone()
            if not row or not row[4] or not verify_password(payload.password, row[4]):
                raise HTTPException(status_code=401, detail="Invalid email or password")
            _create_session(conn, row[0], response)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Authentication database unavailable") from exc
    return {"id": row[0], "username": row[1], "email": row[2], "avatar_url": row[3]}


class EmailOnly(BaseModel):
    email: EmailStr


class PasswordReset(BaseModel):
    token: str = Field(min_length=32, max_length=200)
    password: str = Field(min_length=12, max_length=128)


class TokenPayload(BaseModel):
    token: str = Field(min_length=32, max_length=200)


@router.post("/forgot-password", status_code=202)
def forgot_password(payload: EmailOnly):
    # Always return the same response so account existence cannot be enumerated.
    _ensure_schema()
    try:
        with _db() as conn:
            _ensure_native_schema(conn)
            row = conn.execute("SELECT id FROM users WHERE lower(email)=lower(%s)", (str(payload.email),)).fetchone()
            if row:
                raw = secrets.token_urlsafe(48)
                conn.execute("DELETE FROM password_reset_tokens WHERE user_id=%s", (row[0],))
                conn.execute("INSERT INTO password_reset_tokens (user_id,token_hash,expires_at) VALUES (%s,%s,%s)", (row[0], _hash(raw), datetime.now(timezone.utc) + timedelta(minutes=RESET_MINUTES)))
                link = _env("FRONTEND_URL", "http://localhost:5173").rstrip("/") + "/reset-password?token=" + raw
                _send_auth_email(str(payload.email), "Reset your DomainIntel password", f"Use this link within 30 minutes to reset your password: {link}")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to process password recovery") from exc
    return {"detail": "If the account exists, password recovery instructions have been sent."}


@router.post("/reset-password")
def reset_password(payload: PasswordReset):
    _ensure_schema()
    try:
        with _db() as conn:
            row = conn.execute("SELECT user_id FROM password_reset_tokens WHERE token_hash=%s AND expires_at>now()", (_hash(payload.token),)).fetchone()
            if not row:
                raise HTTPException(status_code=400, detail="Reset token is invalid or expired")
            conn.execute("UPDATE users SET password_hash=%s WHERE id=%s", (hash_password(payload.password), row[0]))
            conn.execute("DELETE FROM password_reset_tokens WHERE user_id=%s", (row[0],))
            conn.execute("DELETE FROM sessions WHERE user_id=%s", (row[0],))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to reset password") from exc
    return {"detail": "Password reset successfully. Please sign in."}


@router.post("/verify-email")
def verify_email(payload: TokenPayload):
    _ensure_schema()
    try:
        with _db() as conn:
            row = conn.execute("SELECT user_id FROM email_verification_tokens WHERE token_hash=%s AND expires_at>now()", (_hash(payload.token),)).fetchone()
            if not row:
                raise HTTPException(status_code=400, detail="Verification token is invalid or expired")
            conn.execute("UPDATE users SET email_verified=TRUE WHERE id=%s", (row[0],))
            conn.execute("DELETE FROM email_verification_tokens WHERE user_id=%s", (row[0],))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to verify email") from exc
    return {"detail": "Email verified successfully."}


@router.post("/resend-verification", status_code=202)
def resend_verification(payload: EmailOnly):
    _ensure_schema()
    try:
        with _db() as conn:
            row = conn.execute("SELECT id,email_verified FROM users WHERE lower(email)=lower(%s)", (str(payload.email),)).fetchone()
            if row and not row[1]:
                raw = secrets.token_urlsafe(48)
                conn.execute("DELETE FROM email_verification_tokens WHERE user_id=%s", (row[0],))
                conn.execute("INSERT INTO email_verification_tokens (user_id,token_hash,expires_at) VALUES (%s,%s,%s)", (row[0], _hash(raw), datetime.now(timezone.utc)+timedelta(hours=VERIFY_HOURS)))
                link = _env("FRONTEND_URL", "http://localhost:5173").rstrip("/") + "/verify-email?token=" + raw
                _send_auth_email(str(payload.email), "Verify your DomainIntel email", f"Verify your email within 24 hours: {link}")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to process verification") from exc
    return {"detail": "If verification is required, instructions have been sent."}




def _env(name: str, default: str = "") -> str:
    return env(name, default)


def _hash(value: str) -> str:
    return hmac.new(_env("SESSION_SECRET").encode(), value.encode(), hashlib.sha256).hexdigest()


def _db():
    import psycopg
    return psycopg.connect(_env("DATABASE_URL", _env("DOMAININTEL_DATABASE_URL")))


def _ensure_schema() -> None:
    try:
        with _db() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY, github_id TEXT UNIQUE, username TEXT NOT NULL,
                email TEXT, avatar_url TEXT, password_hash TEXT, email_verified BOOLEAN NOT NULL DEFAULT FALSE, created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                last_login_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
            conn.execute("""CREATE TABLE IF NOT EXISTS sessions (
                id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                session_token_hash TEXT UNIQUE NOT NULL, expires_at TIMESTAMPTZ NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
            conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS password_hash TEXT")
            conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS email_verified BOOLEAN NOT NULL DEFAULT FALSE")
            conn.execute("CREATE TABLE IF NOT EXISTS password_reset_tokens (id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE, token_hash TEXT UNIQUE NOT NULL, expires_at TIMESTAMPTZ NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now())")
            conn.execute("CREATE TABLE IF NOT EXISTS email_verification_tokens (id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE, token_hash TEXT UNIQUE NOT NULL, expires_at TIMESTAMPTZ NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now())")
    except Exception:
        # Startup must remain usable for health checks when the database is unavailable.
        pass


def _cookie(response: Response, token: str, expires: datetime) -> None:
    response.set_cookie(SESSION_COOKIE, token, httponly=True, secure=_env("DOMAININTEL_ENV", "development") == "production", samesite="lax", expires=expires, max_age=SESSION_DAYS * 86400, path="/")


def _github_login_url(state: str) -> str:
    params = {"client_id": _env("GITHUB_CLIENT_ID"), "redirect_uri": _env("GITHUB_CALLBACK_URL", "http://localhost:8000/api/v1/auth/github/callback"), "scope": "read:user user:email", "state": state}
    return "https://github.com/login/oauth/authorize?" + urlencode(params)


@router.get("/github/login")
def github_login(response: Response):
    if _oauth_configuration_errors():
        raise HTTPException(status_code=503, detail="GitHub OAuth is not configured")
    state = secrets.token_urlsafe(32)
    response = RedirectResponse(_github_login_url(state), status_code=status.HTTP_307_TEMPORARY_REDIRECT)
    response.set_cookie(STATE_COOKIE, state, httponly=True, secure=_env("DOMAININTEL_ENV", "development") == "production", samesite="lax", max_age=600, path="/")
    return response


@router.get("/github/callback")
async def github_callback(code: str = Query(...), state: str = Query(...), domainintel_oauth_state: str | None = Cookie(default=None)):
    if _oauth_configuration_errors():
        raise HTTPException(status_code=503, detail="GitHub OAuth is not configured")
    if not domainintel_oauth_state or not hmac.compare_digest(state, domainintel_oauth_state):
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    async with httpx.AsyncClient(timeout=10.0) as client:
        token_response = await client.post("https://github.com/login/oauth/access_token", data={"client_id": _env("GITHUB_CLIENT_ID"), "client_secret": _env("GITHUB_CLIENT_SECRET"), "code": code, "redirect_uri": _env("GITHUB_CALLBACK_URL", "http://localhost:8000/api/v1/auth/github/callback")}, headers={"Accept": "application/json"})
        if token_response.status_code != 200 or not token_response.json().get("access_token"):
            raise HTTPException(status_code=400, detail="GitHub authorization failed")
        access_token = token_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/vnd.github+json"}
        identity = await client.get("https://api.github.com/user", headers=headers)
        if identity.status_code != 200:
            raise HTTPException(status_code=400, detail="Unable to validate GitHub identity")
        github_user = identity.json()
        email = github_user.get("email")
        if not email:
            emails = await client.get("https://api.github.com/user/emails", headers=headers)
            if emails.status_code == 200:
                primary = next((item for item in emails.json() if item.get("primary") and item.get("verified")), None)
                email = primary.get("email") if primary else None
    if not github_user.get("id") or not github_user.get("login"):
        raise HTTPException(status_code=400, detail="Invalid GitHub identity")
    _ensure_schema()
    raw = secrets.token_urlsafe(48)
    expiry = datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)
    try:
        with _db() as conn:
            user = conn.execute("""INSERT INTO users (github_id, username, email, avatar_url, last_login_at) VALUES (%s,%s,%s,%s,now()) ON CONFLICT (github_id) DO UPDATE SET username=EXCLUDED.username,email=EXCLUDED.email,avatar_url=EXCLUDED.avatar_url,last_login_at=now() RETURNING id""", (str(github_user["id"]), github_user["login"], email, github_user.get("avatar_url"))).fetchone()
            conn.execute("INSERT INTO sessions (user_id, session_token_hash, expires_at) VALUES (%s,%s,%s)", (user[0], _hash(raw), expiry))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Authentication database unavailable") from exc
    redirect = RedirectResponse(_env("FRONTEND_URL", "http://localhost:5173"), status_code=303)
    _cookie(redirect, raw, expiry)
    redirect.delete_cookie(STATE_COOKIE, path="/")
    return redirect


def current_user(session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE)):
    if not session_token:
        raise HTTPException(status_code=401, detail="Authentication required")
    # Keep dependency setup failures distinct from authentication failures. Connection
    # construction itself may raise (for example, absent DB URL or driver error).
    try:
        connection = _db()
        with connection as conn:
            row = conn.execute("""SELECT u.id,u.github_id,u.username,u.email,u.avatar_url FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.session_token_hash=%s AND s.expires_at > now()""", (_hash(session_token),)).fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Authentication database unavailable") from exc
    if not row:
        raise HTTPException(status_code=401, detail="Session expired")
    return {"id": row[0], "github_id": row[1], "username": row[2], "email": row[3], "avatar_url": row[4]}


@router.get("/me")
def me(domainintel_session: str | None = Cookie(default=None)):
    return current_user(domainintel_session)


@router.post("/logout", status_code=204)
def logout(response: Response, domainintel_session: str | None = Cookie(default=None)):
    if domainintel_session:
        try:
            with _db() as conn:
                conn.execute("DELETE FROM sessions WHERE session_token_hash=%s", (_hash(domainintel_session),))
        except Exception:
            pass
    response.delete_cookie(SESSION_COOKIE, path="/")
    return None
