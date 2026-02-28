from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_chat_endpoint_returns_dataset_grounded_response() -> None:
    response = client.post(
        "/chat",
        json={
            "messages": [
                {
                    "role": "user",
                    "content": "Show enterprise healthcare customers active this month",
                }
            ]
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["message"]["role"] == "assistant"
    assert payload["results"]
    assert "customers.json" in payload["message"]["content"]


def test_chat_endpoint_handles_no_matches() -> None:
    response = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "find orbital shipyards"}]},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["results"] == []
    assert "No matching customers were found" in payload["message"]["content"]
