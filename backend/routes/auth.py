from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel

# ===== Settings =====
SECRET_KEY = "CHANGE_ME"             # put in env var
ALGORITHM = "HS256"
ACCESS_EXPIRE_MIN = 15
REFRESH_EXPIRE_DAYS = 30
COOKIE_DOMAIN: Optional[str] = None  # e.g., ".cires.ma" in production
SECURE_COOKIES = False               # True behind HTTPS

# ===== Fake user store (replace with DB) =====
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_FAKE_USER_DB = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("admin123"),
        "role": "admin",
    }
}

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def get_user(username: str):
    return _FAKE_USER_DB.get(username)

def create_token(subject: str, role: str, expires_delta: timedelta, token_type: str):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "role": role,
        "type": token_type,
        "exp": now + expires_delta,
        "iat": now,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def set_cookie(resp: Response, key: str, value: str, max_age: int):
    resp.set_cookie(
        key=key, value=value, max_age=max_age, httponly=True, secure=SECURE_COOKIES,
        samesite="lax", domain=COOKIE_DOMAIN, path="/"
    )

def clear_cookie(resp: Response, key: str):
    resp.delete_cookie(key=key, domain=COOKIE_DOMAIN, path="/")

class LoginBody(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    username: str
    role: str

router = APIRouter(prefix="/auth", tags=["auth"])

def _decode(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

def _issue_tokens(username: str, role: str, response: Response):
    access = create_token(username, role, timedelta(minutes=ACCESS_EXPIRE_MIN), "access")
    refresh = create_token(username, role, timedelta(days=REFRESH_EXPIRE_DAYS), "refresh")
    set_cookie(response, "access_token", access, ACCESS_EXPIRE_MIN * 60)
    set_cookie(response, "refresh_token", refresh, REFRESH_EXPIRE_DAYS * 86400)
    return {"ok": True}

@router.post("/login")
def login(body: LoginBody, response: Response):
    user = get_user(body.username)
    if not user or not verify_password(body.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return _issue_tokens(user["username"], user["role"], response)

@router.post("/logout")
def logout(response: Response):
    clear_cookie(response, "access_token")
    clear_cookie(response, "refresh_token")
    return {"ok": True}

@router.get("/me", response_model=UserOut)
def me(request: Request):
    access = request.cookies.get("access_token")
    if not access:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = _decode(access)
    return {"username": payload["sub"], "role": payload.get("role", "admin")}

@router.post("/refresh")
def refresh(request: Request, response: Response):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=401, detail="No refresh token")
    payload = _decode(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Wrong token type")
    return _issue_tokens(payload["sub"], payload.get("role", "admin"), response)

# ----- Dependencies for protecting routes -----
from fastapi import Depends

def get_current_user(request: Request) -> UserOut:
    access = request.cookies.get("access_token")
    if not access:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = _decode(access)
    return UserOut(username=payload["sub"], role=payload.get("role", "admin"))

def admin_required(user: UserOut = Depends(get_current_user)) -> UserOut:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user
