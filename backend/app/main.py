import os
import re
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import Body, FastAPI, HTTPException

from .planner import GeminiPlanner, MockPlanner, Plan, Task
from .workflow import DEMO, Result, run

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
app = FastAPI(title="Code Sentinal AI")


def provider() -> GeminiPlanner | MockPlanner:
    mode = os.getenv("PLANNER_PROVIDER", "mock")
    if mode == "mock":
        return MockPlanner()
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()
    if mode == "gemini" and key and re.fullmatch(r"[a-zA-Z0-9._-]+", model):
        return GeminiPlanner(key, model)
    raise HTTPException(503, "Check PLANNER_PROVIDER, GEMINI_API_KEY and GEMINI_MODEL.")


@app.get("/health")
def health():
    return {"status": "ok", "provider": os.getenv("PLANNER_PROVIDER", "mock")}


@app.post("/plan")
def plan(task: Task) -> Plan:
    try:
        return provider().plan(task)
    except httpx.TimeoutException:
        raise HTTPException(504, "Planner timed out.") from None
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(502, "Planner failed or returned an invalid plan.") from None


@app.post("/workflow")
def workflow(task: Task = Body(..., examples=[DEMO.model_dump()])) -> Result:
    agent = provider()
    if isinstance(agent, MockPlanner) and task != DEMO:
        raise HTTPException(422, detail={"mock_example": DEMO.model_dump()})
    try:
        return run(task, agent)
    except httpx.TimeoutException:
        raise HTTPException(504, "Agent timed out.") from None
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(502, "Agent failed or returned invalid data.") from None
