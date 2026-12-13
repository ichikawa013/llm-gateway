from datetime import timedelta, datetime,UTC
from typing import Annotated
from sqlmodel import SQLModel, Session, select

from fastapi.security import OAuth2PasswordBearer
import jwt 
from jwt import InvalidTokenError
from src.models.user import User
from src.database import settings, get_session
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status
import hashlib
import secrets


password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


class TokenData(SQLModel):
    username: str


def get_password_hash(plain_password : str) -> str:
    return password_hash.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(
        data: dict, 
        expires_delta: timedelta | None = None
    ):

    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return encoded_jwt 

def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)], 
        session: Session = Depends(get_session)
        ):
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception
        
        current_user = session.get(User, int(user_id))

    except (InvalidTokenError, ValueError):
        raise credentials_exception

    
    if current_user is None:
        raise credentials_exception

    return current_user

def get_user(session: Session, username: str) -> User | None:
    return session.exec(select(User).where(User.username == username)).first()

def authenticate_user(session: Session, username: str, password: str) -> User | None:
    user = get_user(session, username)
    if user is None or not verify_password(password, user.password):
        return None
    return user

def create_api_gateway_key() -> tuple[str, str, str]:
    raw_key = "gw_" + secrets.token_urlsafe(32)
    hash_key = hashlib.sha256(raw_key.encode()).hexdigest()
    prefix = raw_key[:10]

    return raw_key,hash_key, prefix

def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode()).hexdigest()