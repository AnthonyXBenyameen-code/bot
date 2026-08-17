from fastapi.testclient import TestClient

from bot import __version__
from bot.app import app

client = TestClient(app)


def test_health() -> None:
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["version"] == __version__


def test_index_served() -> None:
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Botty" in res.text


def test_chat_greeting() -> None:
    res = client.post("/api/chat", json={"message": "hello"})
    assert res.status_code == 200
    body = res.json()
    assert body["intent"] == "greeting"
    assert body["reply"]


def test_chat_math() -> None:
    res = client.post("/api/chat", json={"message": "2 + 2 * 3"})
    assert res.status_code == 200
    body = res.json()
    assert body["intent"] == "math"
    assert body["reply"].endswith("8")


def test_chat_requires_message() -> None:
    res = client.post("/api/chat", json={})
    assert res.status_code == 422
