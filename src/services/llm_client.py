import httpx
from src.database import settings

def make_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=settings.LLM_BASE_URL,
        timeout=settings.LLM_TIMEOUT
    )