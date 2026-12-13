from fastapi.testclient import TestClient
from sqlmodel import Session, select

from src.models.user import User

USER = {"username": "piyush", "age": 20, "password": "secret123"}

def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "FastAPI connected to PostgreSQL"
        }


def test_register(client):
    response = client.post("/register", json=USER)
    assert response.status_code == 200
    data = response.json()
    print(response.json())
    assert data["username"] == "piyush"
    assert data["age"] == 20
    assert isinstance(data["id"], int)
    assert "password" not in data

def test_get_all_users(client):
    client.post("/register", json={"username": "alice", "age": 20, "password": "pass123"})
    client.post("/register", json={"username": "bob", "password": "pass456"})

    response = client.get("/all_users")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 2
    assert data[0]["username"] == "alice"
    assert data[1]["username"] == "bob"
    assert data[1]["age"] is None
    assert all("password" not in user for user in data)

def login(client, password = "secret123"):
    return client.post("/login", data = {
        "username": "piyush", "password": password}
    )

def test_login_succcess(client):
    client.post("/register", json=USER)
    response = login(client)
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_get_me(client):
    client.post("/register", json=USER)
    token = client.post(
        "/login",
        data={"username": USER["username"], "password": USER["password"]}
    ).json()["access_token"]

    response = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    data = response.json()

    assert response.status_code == 200
    assert data["username"] == USER["username"]
    assert "password" not in data

def test_login_wrong_password(client):
    client.post("/register", json=USER)
    assert login(client, password="wrong").status_code == 401


def test_me_without_token(client):
    assert client.get("/me").status_code == 401






