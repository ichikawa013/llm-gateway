from datetime import datetime, UTC
from fastapi import Depends, Header, HTTPException, status
from sqlmodel import select, Session

from src.database import get_session
from src.utilities.security import hash_api_key
from src.models.api_keys import ApiKey

def get_api_key_principal(
    authorization: str | None = Header(default=None),
    session: Session = Depends(get_session)
) -> ApiKey:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing API key",
        headers={"WWW-Authenticate": "Bearer"}
    )
    if authorization is None or not authorization.startswith("Bearer "):
        raise unauthorized

    raw_key = authorization.removeprefix("Bearer ")
    key = session.exec(
        select(ApiKey).where(
            ApiKey.key_hash == hash_api_key(raw_key),
            ApiKey.revoked == False,
        )
    ).first()

    if key is None:
        raise unauthorized

    key.last_used_at = datetime.now(UTC)
    session.add(key)
    session.commit()
    return key

