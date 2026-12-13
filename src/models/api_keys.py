from datetime import datetime, UTC
from sqlmodel import Field, SQLModel

class ApiKey(SQLModel, table=True):
    __tablename__ = "api_keys"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    name: str
    key_hash: str = Field(unique=True, index=True)
    prefix: str
    revoked: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    last_used_at: datetime | None = None
    