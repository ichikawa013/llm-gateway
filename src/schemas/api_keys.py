from sqlmodel import SQLModel
from datetime import datetime

class ApiKeyCreate(SQLModel):
    name: str

class ApiKeyCreated(SQLModel):
    api_key: str     
    prefix: str
    name: str

class ApiKeyRead(SQLModel):
    id: int
    name: str
    prefix: str
    revoked: bool
    created_at: datetime
    last_used_at: datetime | None