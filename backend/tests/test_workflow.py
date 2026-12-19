import json

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.planner import GeminiPlanner, MockPlanner
from backend.app.workflow import CODER, DEMO, FIX, REVIEWER, SOURCE, run

client = TestClient(app)


def test_demo(monkeypatch):
    monkeypatch.setenv("PLANNER_PROVIDER", "mock")
    result = client.post("/workflow", json=DEMO.model_dump()).json()
    assert result["attempts"] == 1 and result["status"] == "review_passed"
    assert result["test_results"] == "not_run"
    assert "+        raise ValueError" in result["patch"]
    assert result["task_id"]
    assert client.post("/workflow", json=DEMO.model_dump() | {"requirement": "Other"}).status_code == 422


@pytest.mark.parametrize("passes_on,attempts,status", [
    (2, 2, "review_passed"), (4, 3, "retry_limit")])
def test_routing(monkeypatch, passes_on, attempts, status):
    calls = []

    def fake(self, prompt, data, schema):
        calls.append(prompt)
        if prompt == CODER:
            if calls.count(CODER) > 1:
                assert json.loads(data)["feedback"] == "Reject whitespace too"
                assert json.loads(data)["patch"]
            return json.dumps({"source": FIX if calls.count(CODER) >= passes_on else
                               SOURCE.replace("name.strip()", "name")})
        if prompt == REVIEWER:
            approved = calls.count(REVIEWER) >= passes_on
            return json.dumps({"approved": approved,
                               "feedback": "OK" if approved else "Reject whitespace too"})
        return MockPlanner().plan(DEMO).model_dump_json()

    monkeypatch.setattr(GeminiPlanner, "generate", fake)
    result = run(DEMO, GeminiPlanner("dummy", "test"))
    assert result.attempts == attempts and result.status == status
    assert calls[1:] == [CODER, REVIEWER] * attempts


def test_no_change(monkeypatch):
    agent = GeminiPlanner("dummy", "test")
    monkeypatch.setattr(agent, "plan", MockPlanner().plan)
    monkeypatch.setattr(agent, "generate", lambda *args: json.dumps({"source": SOURCE}))
    result = run(DEMO, agent)
    assert result.attempts == 3 and not result.review.approved
