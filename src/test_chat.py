import httpx
import pytest
from src.routers import chat

USER = {"username": "piyush", "age": 20, "password": "secret123"}
BODY = {"model": "m", "messages": [{"role": "user", "content": "hi"}]}
REDIS_URL: str = "redis://127.0.0.1:6379/0"

@pytest.fixture(autouse=True)
def no_redis(monkeypatch):
    async def allow(key_id):
        return True, 0
    monkeypatch.setattr(chat, "check_rate_limit", allow)

def fake_ollama(request: httpx.Request) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": "hi"}}],
            "usage": {"prompt_tokens": 5, "completion_tokens": 1, "total_tokens": 6},
        }
    )

def use_backend(monkeypatch, handler):
    monkeypatch.setattr(
        chat, "make_client",
        lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler),
                                  base_url="http://fake"),
    )

def make_key(client):

    client.post("/register", json=USER)

    access_token = client.post(
        "/login",
        data={"username": USER["username"], "password": USER["password"]},
    ).json()["access_token"]

    api_key = client.post(
        "/api-keys",
        json={"name": "test"},
        headers={"Authorization": f"Bearer {access_token}"},
    ).json()["api_key"]

    return api_key

def test_completion(client, monkeypatch):
    api_key = make_key(client)

    use_backend(monkeypatch, fake_ollama)

    res = client.post(
        "/v1/chat/completions",
        json=BODY,
        headers={"Authorization": f"Bearer {api_key}"},
    )

    assert res.status_code == 200
    assert res.json()["choices"][0]["message"]["content"] == "hi"


def test_no_key(client):
    res = client.post(
        "/v1/chat/completions",
                json=BODY,
    )

    assert res.status_code == 401

def test_wrong_key(client, monkeypatch):
    api_key = make_key(client)

    use_backend(monkeypatch, fake_ollama)

    res = client.post(
        "/v1/chat/completions",
        json=BODY,
        headers={"Authorization": f"Bearer {api_key + "h"}"},
    )

    assert res.status_code == 401

def test_backend_down(client, monkeypatch):
    def down(request):
        raise httpx.ConnectError("down")

    api_key = make_key(client)
    use_backend(monkeypatch, down)

    res = client.post(
        "/v1/chat/completions",
        json=BODY,
        headers={"Authorization": f"Bearer {api_key}"},
    )

    assert res.status_code == 502


def test_bad_body(client, monkeypatch):
    api_key = make_key(client)
    use_backend(monkeypatch, fake_ollama)

    res = client.post(
        "/v1/chat/completions",
        json={"model": "m"},        
        headers={"Authorization": f"Bearer {api_key}"},
    )

    assert res.status_code == 422