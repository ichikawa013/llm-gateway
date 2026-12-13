import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from src.models.api_keys import ApiKey
from src.schemas.chat import ChatRequest
from src.services.llm_client import make_client
from src.dependencies import get_api_key_principal 

router = APIRouter(tags=["chat"])

@router.post("/v1/chat/completions")
async def send_request(body: ChatRequest, key: ApiKey = Depends(get_api_key_principal)):
    payload = body.model_dump(exclude_none=True)
    client = make_client()
    try:
        res = await client.post("/chat/completions", json=payload)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Model took too long to respond")
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Model backend unreachable")
    finally:
        await client.aclose()
    return JSONResponse(content=res.json(), status_code=res.status_code)