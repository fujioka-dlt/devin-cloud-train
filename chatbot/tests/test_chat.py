from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_serve_index_html() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Devin Web チャットボット" in response.text


def test_health_mock_mode(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "mock"}


def test_chat_returns_mock_response_without_api_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post("/chat", json={"message": "こんにちは"})
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "mock"
    assert data["model"] == "mock"
    assert "【モック応答】" in data["reply"]
    assert "こんにちは" in data["reply"]


def test_chat_accepts_optional_system_prompt_in_mock_mode(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post(
        "/chat",
        json={
            "message": "テスト質問",
            "system_prompt": "箇条書きで回答してください。",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "mock"
    assert "テスト質問" in data["reply"]


def test_chat_rejects_empty_message(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post("/chat", json={"message": "   "})
    assert response.status_code == 422
