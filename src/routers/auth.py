from fastapi import APIRouter, Depends, HTTPException, status
from src.database import get_session
from src.models.user import User
from sqlmodel import Session
from datetime import timedelta
from src.database import get_session, settings
from src.schemas import user
from sqlalchemy.exc import IntegrityError
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from src.utilities.security import (
    get_password_hash,
    create_access_token,
    authenticate_user
)

router = APIRouter(tags=["health"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/register", response_model= user.UserResponse)
def registerUser(userData : user.UserRegister, session = Depends(get_session)):
    newUser = User(
        username=userData.username,
        age= userData.age,
        password= get_password_hash(userData.password)
    )

    try:
        session.add(newUser)
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Username already taken")
    session.refresh(newUser)
    return newUser

@router.post("/login", response_model=user.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session : Session = Depends(get_session)
):
    db_user = authenticate_user(session, form_data.username, form_data.password)

    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    access_token = create_access_token(
        data={"sub": str(db_user.id)},
        expires_delta=access_token_expires
    )

    return user.Token(access_token=access_token, token_type="bearer")
