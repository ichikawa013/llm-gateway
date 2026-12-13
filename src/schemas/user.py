from sqlmodel import SQLModel

class UserRegister(SQLModel):
    username: str
    age: int | None = None
    password: str

class UserResponse(SQLModel):
    id: int
    username: str
    age: int | None

from sqlmodel import SQLModel

class Token(SQLModel):
    access_token: str
    token_type: str