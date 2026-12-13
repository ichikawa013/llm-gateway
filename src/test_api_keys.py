from fastapi.testclient import TestClient
from sqlmodel import Session, select
from src.models.user import User

USER = {"username": "piyush", "age": 20, "password": "secret123"}

def auth_headers(client):
    client.post("/register", json=USER)
    token = client.post(
        "/login",
        data={"username": USER["username"], "password": USER["password"]},
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}



def test_create_api_key(client):
    headers = auth_headers(client)
    response = client.post("/api-keys", json={"name": "my-script"}, headers=headers)
    data = response.json()
    assert response.status_code == 200
    assert data["api_key"].startswith("gw_")
    assert data["name"] == "my-script"

def test_create_api_key_requires_login(client):
    assert client.post("/api-keys", json={"name": "x"}).status_code == 401

def test_list_api_keys_hides_secrets(client):
    headers = auth_headers(client)
    client.post("/api-keys", json={"name": "k1"}, headers=headers)
    keys = client.get("/api-keys", headers=headers).json()
    assert len(keys) == 1
    assert "key_hash" not in keys[0]
    assert "api_key" not in keys[0]

def test_revoke_api_key(client):
    headers = auth_headers(client)
    client.post("/api-keys", json={"name": "k1"}, headers=headers)
    key_id = client.get("/api-keys", headers=headers).json()[0]["id"]
    assert client.delete(f"/api-keys/{key_id}", headers=headers).status_code == 204
    assert client.get("/api-keys", headers=headers).json()[0]["revoked"] is True

def test_key_auth_missing(client):
    assert client.get("/whoami-key").status_code == 401

def test_key_auth_wrong_key(client):
    r = client.get("/whoami-key", headers={"Authorization": "Bearer gw_nope"})
    assert r.status_code == 401

def test_key_auth_valid(client):
    headers = auth_headers(client)
    raw = client.post("/api-keys", json={"name": "k"}, headers=headers).json()["api_key"]
    r = client.get("/whoami-key", headers={"Authorization": f"Bearer {raw}"})
    assert r.status_code == 200


def test_key_auth_revoked(client):
    headers = auth_headers(client)
    raw = client.post("/api-keys", json={"name": "k"}, headers=headers).json()["api_key"]
    key_id = client.get("/api-keys", headers=headers).json()[0]["id"]
    client.delete(f"/api-keys/{key_id}", headers=headers)
    r = client.get("/whoami-key", headers={"Authorization": f"Bearer {raw}"})
    assert r.status_code == 401