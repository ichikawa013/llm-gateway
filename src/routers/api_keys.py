from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from src.models.api_keys import ApiKey
from src.models.user import User
from src.schemas.api_keys import ApiKeyCreated, ApiKeyCreate, ApiKeyRead
from src.utilities.security import get_current_user, create_api_gateway_key
from src.dependencies import get_api_key_principal
from src.database import get_session

router = APIRouter(tags=["api-keys"])

@router.post("/api-keys", response_model= ApiKeyCreated)
def create_api_key(
    body: ApiKeyCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    raw_key, hash_key, prefix = create_api_gateway_key()

    db_key = ApiKey(user_id=current_user.id, name=body.name,
                    key_hash=hash_key, prefix=prefix)

    session.add(db_key)

    session.commit()
    return {"api_key": raw_key, "prefix": prefix, "name": body.name}

@router.get("/api-keys", response_model=list[ApiKeyRead])
def list_api_keys(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    return session.exec(select(ApiKey).where(ApiKey.user_id == current_user.id)).all()

@router.delete("/api-keys/{key_id}", status_code=204)
def revoke_api_key(
    key_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    key =  session.get(ApiKey, key_id)
    if key is None or key.user_id != current_user.id:
        raise HTTPException(status_code=404)
    key.revoked = True
    session.add(key)
    session.commit()

@router.get("/whoami-key")
def whoami_key(key: ApiKey = Depends(get_api_key_principal)):
    return {"key_id": key.id, "user_id": key.user_id, "name": key.name}