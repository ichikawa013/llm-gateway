import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse

from src.models.api_keys import ApiKey
from src.schemas.chat import ChatRequest
from src.services.llm_client import make_client
from src.dependencies import get_api_key_principal 
from src.services.rate_limiter import check_rate_limit

router = APIRouter(tags=["chat"])

@router.post("/v1/chat/completions")
async def send_request(
    body: ChatRequest,
    key: ApiKey = Depends(get_api_key_principal)
):
    allowed, retry_after = await check_rate_limit(key.id)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)}
        )
    
    payload = body.model_dump(exclude_none=True)
    client = make_client()

    if body.stream:
        try:
            payload["stream_options"] = {"include_usage": True}
            req = client.build_request("POST", "/chat/completions", json=payload)
            res = await client.send(req, stream=True)
        except httpx.TimeoutException:
            await client.aclose()
            raise HTTPException(status_code=504, detail="Model took too long to respond")
        except httpx.ConnectError:
            await client.aclose()
            raise HTTPException(status_code=502, detail="Model backend unreachable")

        async def event_stream():
            try:
                async for chunk in res.aiter_raw():
                    yield chunk
            finally:
                await res.aclose()
                await client.aclose()

        return StreamingResponse(
            event_stream(),
            status_code=res.status_code,
            media_type="text/event-stream",
        )

    try:
        res = await client.post("/chat/completions", json=payload)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Model took too long to respond")
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Model backend unreachable")
    finally:
        await client.aclose()

    try:
        data = res.json()
    except ValueError:
        raise HTTPException(status_code=502, detail="Model backend returned an invalid response")
    return JSONResponse(content=data, status_code=res.status_code)