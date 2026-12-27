from sqlmodel import create_engine
from sqlmodel import Session
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str = "redis://127.0.0.1:6379/0"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    RATE_LIMIT_PER_MINUTE: int = 3
    LLM_BASE_URL: str = "http://localhost:11434/v1"
    LLM_TIMEOUT: float = 120.0

    model_config = SettingsConfigDict(env_file=ENV_FILE)

settings = Settings()

engine = create_engine(
    settings.DATABASE_URL,
    echo=True
)


def get_session():
    with Session(engine, expire_on_commit=False) as session:
        yield session

