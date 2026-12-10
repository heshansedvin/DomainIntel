"""Environment configuration for the DomainIntel API.

Loads only the backend-local .env file and never exposes secret values. Existing
process environment variables take precedence over values in that file.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger("domainintel.config")
_BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(_BACKEND_DIR / ".env", override=False)


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def oauth_configuration_errors() -> list[str]:
    errors: list[str] = []
    for name in ("GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"):
        if not env(name):
            errors.append(name)
    callback = env("GITHUB_CALLBACK_URL")
    if not callback:
        errors.append("GITHUB_CALLBACK_URL")
    elif not callback.startswith(("http://", "https://")):
        errors.append("GITHUB_CALLBACK_URL (must be an absolute http(s) URL)")
    if not env("SESSION_SECRET") or env("SESSION_SECRET") == "development-only-change-me":
        errors.append("SESSION_SECRET (set a non-default secret)")
    return errors


def log_startup_configuration() -> None:
    missing = oauth_configuration_errors()
    if missing:
        # Names only: never log IDs, secrets, cookies, or connection strings.
        logger.warning("GitHub OAuth is not configured; missing/invalid settings: %s", ", ".join(missing))
    else:
        logger.info("GitHub OAuth configuration loaded (credentials withheld).")


def cors_origins() -> list[str]:
    return [item.strip() for item in env("DOMAININTEL_CORS_ORIGINS", "http://localhost:5173").split(",") if item.strip()]
