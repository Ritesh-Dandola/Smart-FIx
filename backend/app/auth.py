from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Employee, Engineer
from app.schemas import UserProfile

security = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """Generate a signed JWT access token."""
    to_encode = data.copy()
    expire = datetime.now(UTC) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> UserProfile:
    """Validate Bearer JWT token and return the authenticated user profile."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    try:
        payload = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
        user_id: str | None = payload.get("sub")
        role: str | None = payload.get("role")
        if not user_id or role not in ("Employee", "Engineer"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token.",
            )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        ) from exc

    if role == "Employee":
        emp = db.query(Employee).filter(Employee.employee_id == user_id).first()
        if not emp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account not found.",
            )
        return UserProfile(
            user_id=emp.employee_id,
            name=emp.name,
            email=emp.email,
            role="Employee",
            department=emp.department,
        )

    eng = db.query(Engineer).filter(Engineer.engineer_id == user_id).first()
    if not eng:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Engineer account not found.",
        )
    return UserProfile(
        user_id=eng.engineer_id,
        name=eng.name,
        email=eng.email,
        role="Engineer",
        specialization=eng.specialization,
    )


def require_engineer(current_user: UserProfile = Depends(get_current_user)) -> UserProfile:
    """Ensure the authenticated user has the Support Engineer role."""
    if current_user.role != "Engineer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Support Engineer privileges required for this operation.",
        )
    return current_user
