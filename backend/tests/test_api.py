import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)
task = {"requirement": "Validate names", "acceptance_criteria": ["Reject blank names"]}


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setenv("PLANNER_PROVIDER", "mock")
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: pytest.fail("Unexpected network call"))


def test_health():
    assert client.get("/health").json() == {"status": "ok", "provider": "mock"}


def test_mock():
    plan = client.post("/plan", json=task).json()
    assert task["requirement"] in plan["steps"]
    assert plan["checks"] == task["acceptance_criteria"]


@pytest.mark.parametrize("invalid", [{"requirement": " "}, {"acceptance_criteria": []},
                                     {"acceptance_criteria": [" "]}, {"extra": True}])
def test_invalid(invalid):
    assert client.post("/plan", json=task | invalid).status_code == 422


def test_missing_key(monkeypatch):
    monkeypatch.setenv("PLANNER_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert client.post("/plan", json=task).status_code == 503


@pytest.mark.parametrize("output,status", [('{"steps":["Edit"],"checks":["Test"]}', 200),
                                            ('{"steps":[]}', 502)])
def test_gemini(monkeypatch, output, status):
    monkeypatch.setenv("PLANNER_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")

    def respond(url, headers, json, timeout):
        assert headers["x-goog-api-key"] == "dummy"
        assert task["requirement"] in json["contents"][0]["parts"][0]["text"]
        candidate = {"content": {"parts": [{"text": output}]}}
        return httpx.Response(200, request=httpx.Request("POST", url),
                              json={"candidates": [candidate]})

    monkeypatch.setattr(httpx, "post", respond)
    assert client.post("/plan", json=task).status_code == status
