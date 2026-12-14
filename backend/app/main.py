from fastapi import FastAPI, Depends, HTTPException, status, Cookie, Request
import hashlib
import json
from . import auth
from psycopg import OperationalError
from .auth import _db, current_user, SESSION_COOKIE
from . import auth
from . import auth
from fastapi import Request


async def _safe_current_user(request: Request):
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        with auth._db() as conn:
            row = conn.execute("SELECT u.id,u.username,u.email,u.avatar_url FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.session_token_hash=%s AND s.expires_at > now()", (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Authentication database unavailable") from exc
    if not row:
        raise HTTPException(status_code=401, detail="Session expired")
    return {"id": row[0], "username": row[1], "email": row[2], "avatar_url": row[3]}



from .auth import router as auth_router
from .config import cors_origins, log_startup_configuration


async def _safe_current_user(request: Request):
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        with auth._db() as conn:
            row = conn.execute("SELECT u.id,u.username,u.email,u.avatar_url FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.session_token_hash=%s AND s.expires_at > now()", (__import__('hashlib').sha256(token.encode()).hexdigest(),)).fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Authentication database unavailable") from exc
    if not row:
        raise HTTPException(status_code=401, detail="Session expired")
    return {"id": row[0], "username": row[1], "email": row[2], "avatar_url": row[3]}

app = FastAPI(title="DomainIntel API", version="0.1.0")

@app.on_event("startup")
def validate_runtime_configuration() -> None:
    log_startup_configuration()

app.include_router(auth_router)
app.add_middleware(CORSMiddleware, allow_origins=cors_origins(), allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class DomainRequest(BaseModel):
    domain: str
    @field_validator("domain")
    @classmethod
    def valid_domain(cls, value: str) -> str:
        value = value.strip().lower().removeprefix("https://").removeprefix("http://").split("/")[0]
        if len(value) > 253 or not re.fullmatch(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", value):
            raise ValueError("Enter a valid public domain name")
        return value

@app.get("/health")
def health():
    return {"status": "ok", "service": "domainintel-api"}

class InvestigationCreate(BaseModel):
    domain: str
    @field_validator("domain")
    @classmethod
    def valid_domain(cls, value: str) -> str:
        return DomainRequest(domain=value).domain


def _investigation_payload(row):
    result = row[4] if isinstance(row[4], dict) else json.loads(row[4])
    return {"id": row[0], "domain": row[1], "status": row[2], "collection": row[3], "results": result, "created_at": row[5].isoformat() if row[5] else None}


@app.post("/api/v1/investigations", status_code=status.HTTP_201_CREATED)
def create_investigation(request: InvestigationCreate, user: dict = Depends(_safe_current_user)):
    result = {"domain": request.domain, "status": "queued", "collection": "passive-public-only"}
    try:
        with _db() as conn:
            row = conn.execute("""INSERT INTO investigations (user_id, domain, status, collection, results)
                VALUES (%s, %s, %s, %s, %s::jsonb) RETURNING id,domain,status,collection,results,created_at""",
                (user["id"], request.domain, result["status"], result["collection"], json.dumps(result))).fetchone()
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail="Investigation database unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage operation failed") from exc
    return _investigation_payload(row)


@app.get("/api/v1/investigations")
def list_investigations(user: dict = Depends(_current_user_with_database_error_handling)):
    try:
        with _db() as conn:
            rows = conn.execute("SELECT id,domain,status,collection,results,created_at FROM investigations WHERE user_id=%s ORDER BY created_at DESC,id DESC", (user["id"],)).fetchall()
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail="Investigation database unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage operation failed") from exc
    return [_investigation_payload(row) for row in rows]


@app.get("/api/v1/investigations/{investigation_id}")
def get_investigation(investigation_id: int, user: dict = Depends(_current_user_with_database_error_handling)):
    try:
        with _db() as conn:
            row = conn.execute("SELECT id,domain,status,collection,results,created_at FROM investigations WHERE id=%s AND user_id=%s", (investigation_id, user["id"])).fetchone()
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail="Investigation database unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage operation failed") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return _investigation_payload(row)


@app.delete("/api/v1/investigations/{investigation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_investigation(investigation_id: int, user: dict = Depends(_current_user_with_database_error_handling)):
    try:
        with _db() as conn:
            row = conn.execute("DELETE FROM investigations WHERE id=%s AND user_id=%s RETURNING id", (investigation_id, user["id"])).fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage unavailable") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return None
from pydantic import BaseModel, field_validator
from fastapi.middleware.cors import CORSMiddleware
import re
from .auth import router as auth_router, current_user
from fastapi import Request


from .config import cors_origins, log_startup_configuration

app = FastAPI(title="DomainIntel API", version="0.1.0")

@app.on_event("startup")
def validate_runtime_configuration() -> None:
    # Configuration problems are reported clearly without preventing /health from working.
    log_startup_configuration()

app.include_router(auth_router)
app.add_middleware(CORSMiddleware, allow_origins=cors_origins(), allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class DomainRequest(BaseModel):
    domain: str
    @field_validator("domain")
    @classmethod
    def valid_domain(cls, value: str) -> str:
        value = value.strip().lower().removeprefix("https://").removeprefix("http://").split("/")[0]
        if len(value) > 253 or not re.fullmatch(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", value):
            raise ValueError("Enter a valid public domain name")
        return value

@app.get("/health")
def health():
    return {"status": "ok", "service": "domainintel-api"}

class InvestigationCreate(BaseModel):
    domain: str
    @field_validator("domain")
    @classmethod
    def valid_domain(cls, value: str) -> str:
        return DomainRequest(domain=value).domain


def _investigation_payload(row):
    result = row[4] if isinstance(row[4], dict) else json.loads(row[4])
    return {"id": row[0], "domain": row[1], "status": row[2], "collection": row[3], "results": result, "created_at": row[5].isoformat() if row[5] else None}


@app.post("/api/v1/investigations", status_code=status.HTTP_201_CREATED)
def create_investigation(request: InvestigationCreate, user: dict = Depends(_current_user_with_database_error_handling)):
    result = {"domain": request.domain, "status": "queued", "collection": "passive-public-only"}
    try:
        with _db() as conn:
            row = conn.execute("""INSERT INTO investigations (user_id, domain, status, collection, results)
                VALUES (%s, %s, %s, %s, %s::jsonb) RETURNING id,domain,status,collection,results,created_at""",
                (user["id"], request.domain, result["status"], result["collection"], json.dumps(result))).fetchone()
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail="Investigation database unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage operation failed") from exc
    return _investigation_payload(row)


@app.get("/api/v1/investigations")
def list_investigations(user: dict = Depends(current_user)):
    try:
        with _db() as conn:
            rows = conn.execute("SELECT id,domain,status,collection,results,created_at FROM investigations WHERE user_id=%s ORDER BY created_at DESC,id DESC", (user["id"],)).fetchall()
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail="Investigation database unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage operation failed") from exc
    return [_investigation_payload(row) for row in rows]


@app.get("/api/v1/investigations/{investigation_id}")
def get_investigation(investigation_id: int, user: dict = Depends(current_user)):
    try:
        with _db() as conn:
            row = conn.execute("SELECT id,domain,status,collection,results,created_at FROM investigations WHERE id=%s AND user_id=%s", (investigation_id, user["id"])).fetchone()
    except OperationalError as exc:
        raise HTTPException(status_code=503, detail="Investigation database unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage operation failed") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return _investigation_payload(row)


@app.delete("/api/v1/investigations/{investigation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_investigation(investigation_id: int, user: dict = Depends(current_user)):
    try:
        with _db() as conn:
            row = conn.execute("DELETE FROM investigations WHERE id=%s AND user_id=%s RETURNING id", (investigation_id, user["id"])).fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Investigation storage unavailable") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return None
