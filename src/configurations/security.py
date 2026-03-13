import time
import jwt

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.configurations.settings import settings

SECRET = settings.jwt_secret_key
ALG = settings.jwt_alg
TTL = settings.jwt_ttl

bearer = HTTPBearer()


def make_jwt(user_id: str) -> str:
    now = int(time.time())
    return jwt.encode(
        {"sub": user_id, "iat": now, "exp": now + TTL},
        SECRET,
        algorithm=ALG
    )


def require_jwt(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> str:
    try:
        payload = jwt.decode(creds.credentials, SECRET, algorithms=[ALG])
        return payload["sub"]
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Unauthorized")