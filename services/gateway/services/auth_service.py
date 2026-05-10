"""
AURA Gateway — JWT Authentication Service
===========================================
Real JWT token generation/validation with role-based access control.
"""

import time
import logging
from typing import Optional, Dict
from fastapi import HTTPException, Security, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

logger = logging.getLogger("aura.gateway.auth")
security = HTTPBearer(auto_error=False)

# In-memory user store (replace with DB in production)
USER_STORE = {
    "admin": {"password": "admin123", "role": "admin", "zones": ["*"]},
    "manager": {"password": "manager123", "role": "facility_manager", "zones": ["zone-lobby", "zone-focus-01", "zone-collab-01"]},
    "occupant": {"password": "occupant123", "role": "occupant", "zones": ["zone-lobby"]},
}


def create_token(username: str, role: str, zones: list) -> str:
    """Create a JWT token."""
    try:
        from jose import jwt
        from config import settings
        payload = {
            "sub": username,
            "role": role,
            "zones": zones,
            "iat": int(time.time()),
            "exp": int(time.time()) + settings.JWT_EXPIRATION_MINUTES * 60,
        }
        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    except ImportError:
        # Fallback: base64 token when python-jose not installed
        import base64, json
        payload = {"sub": username, "role": role, "zones": zones, "exp": int(time.time()) + 3600}
        return base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()


def verify_token(token: str) -> Optional[Dict]:
    """Verify and decode a JWT token."""
    try:
        from jose import jwt, JWTError
        from config import settings
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        if payload.get("exp", 0) < time.time():
            return None
        return payload
    except ImportError:
        import base64, json
        try:
            payload = json.loads(base64.urlsafe_b64decode(token + "==").decode())
            if payload.get("exp", 0) < time.time():
                return None
            return payload
        except Exception:
            return None
    except Exception:
        return None


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """Authenticate user credentials."""
    user = USER_STORE.get(username)
    if not user or user["password"] != password:
        return None
    return {"username": username, "role": user["role"], "zones": user["zones"]}


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
) -> Dict:
    """FastAPI dependency: extract and validate current user from JWT."""
    if not credentials:
        # Allow unauthenticated access in dev mode
        from config import settings
        if settings.DEBUG:
            return {"sub": "dev-user", "role": "admin", "zones": ["*"]}
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return payload


def require_role(*roles: str):
    """FastAPI dependency factory: require specific role(s)."""
    async def role_checker(user: Dict = Depends(get_current_user)):
        if user.get("role") not in roles and user.get("role") != "admin":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return user
    return role_checker
