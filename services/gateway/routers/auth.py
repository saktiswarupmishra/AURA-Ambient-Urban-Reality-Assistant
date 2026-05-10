"""
AURA Gateway — Auth Router
===========================
JWT authentication and RBAC authorization.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
import time

from services.auth_service import authenticate_user, create_token, get_current_user

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    role: str


class UserInfo(BaseModel):
    user_id: str
    username: str
    role: str
    zones: list


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Authenticate and receive JWT token."""
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    token = create_token(user["username"], user["role"], user["zones"])

    return TokenResponse(
        access_token=token,
        expires_in=3600,
        role=user["role"],
    )


@router.get("/me", response_model=UserInfo)
async def get_me(user=Depends(get_current_user)):
    """Get current authenticated user info."""
    return UserInfo(
        user_id=f"usr_{user.get('sub', 'unknown')}",
        username=user.get("sub", "unknown"),
        role=user.get("role", "guest"),
        zones=user.get("zones", []),
    )
