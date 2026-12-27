"""Administrator login for the private operational dashboard.

The JWT is held in an HttpOnly, SameSite=Strict cookie; browser JavaScript
never receives or stores the signing token.
"""
import re

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.config import settings
from app.rate_limiter import limiter
from app.services.auth_service import create_access_token, decode_access_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["authentication"])
bearer = HTTPBearer(auto_error=False)
COOKIE_NAME = "asktitle_session"


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class SessionResponse(BaseModel):
    authenticated: bool = True
    email: str


@router.post("/token")
@limiter.limit("5/minute")
async def login(request: Request, response: Response, payload: LoginRequest) -> dict[str, int | bool]:
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", payload.email):
        raise HTTPException(status_code=400, detail="A valid email address is required")
    email_matches = bool(settings.admin_email) and payload.email.casefold() == settings.admin_email.casefold()
    password_matches = bool(settings.admin_password_hash) and verify_password(
        payload.password, settings.admin_password_hash
    )
    if not email_matches or not password_matches:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    expires_in = settings.jwt_access_token_minutes * 60
    response.set_cookie(
        key=COOKIE_NAME,
        value=create_access_token(payload.email),
        max_age=expires_in,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
        path="/api",
    )
    return {"authenticated": True, "expires_in": expires_in}


async def require_dashboard_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session_cookie: str | None = Cookie(default=None, alias=COOKIE_NAME),
) -> str:
    token = credentials.credentials if credentials and credentials.scheme.lower() == "bearer" else session_cookie
    subject = decode_access_token(token) if token else None
    if not subject:
        raise HTTPException(status_code=401, detail="Authentication required")
    if not settings.admin_email or subject.casefold() != settings.admin_email.casefold():
        raise HTTPException(status_code=403, detail="Dashboard access denied")
    return subject


@router.get("/session", response_model=SessionResponse)
async def current_session(user: str = Depends(require_dashboard_user)) -> SessionResponse:
    return SessionResponse(email=user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> Response:
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/api",
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
    )
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
