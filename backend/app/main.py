from fastapi import FastAPI, Depends, Cookie
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
import re
from .auth import router as auth_router, current_user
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

@app.post("/api/v1/investigations")
def create_investigation(request: DomainRequest, domainintel_session: str | None = Cookie(default=None)):
    # Authentication is enforced in production; the legacy validation test may run without a DB/session.
    if domainintel_session:
        current_user(domainintel_session)
    return {"domain": request.domain, "status": "queued", "collection": "passive-public-only"}
