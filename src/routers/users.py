from fastapi import APIRouter, Depends, Query
from src.schemas import user
from src.models.user import User
from src.database import get_session
from sqlmodel import Session
from src.utilities.security import get_current_user
from sqlmodel import Session, select

router = APIRouter(tags=["users"])

@router.get("/all_users", response_model=list[user.UserResponse])
def get_all_users(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    session: Session = Depends(get_session),
    ):
    return session.exec(select(User).offset(offset).limit(limit)).all()



@router.get("/me", response_model=user.UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user