from fastapi import APIRouter, Depends
from sqlmodel import Session
from src.database import get_session
from sqlalchemy import text

router = APIRouter(tags=["health"])

@router.get("/")
def home():
    return {"message": "FastAPI connected to PostgreSQL"}


@router.get("/test")
def test_db(session: Session = Depends(get_session)):
    result = session.exec(text("SELECT 1")).scalar_one()

    return {
        "message": "Database session injected",
        "database_result": result
    }