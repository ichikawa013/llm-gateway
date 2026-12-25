from contextlib import asynccontextmanager
from fastapi import FastAPI


from src.routers import auth, health, users, api_keys, chat

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(api_keys.router)
app.include_router(chat.router)