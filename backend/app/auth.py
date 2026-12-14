from datetime import timedelta

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import get_settings
from .db import AnonUser, get_db, utcnow

bearer = HTTPBearer(auto_error=False)
ALGORITHM = "HS256"


def issue_token(user_id: str) -> str:
    s = get_settings()
    payload = {"sub": user_id, "iat": utcnow(), "exp": utcnow() + timedelta(days=s.jwt_expiry_days)}
    return jwt.encode(payload, s.jwt_secret, algorithm=ALGORITHM)


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> AnonUser:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Start an anonymous session first")
    try:
        payload = jwt.decode(creds.credentials, get_settings().jwt_secret, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session expired, please start again")
    user = db.get(AnonUser, payload.get("sub"))
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session not found")
    return user
