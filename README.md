# Code Sentinal AI — Autonomous AI Software Engineer

> A collaborative, five-day learning project to build a practical AI software-engineering agent that can understand requirements, propose changes, generate code, review it, and run tests in a restricted environment.

**Status:** 🚧 Day 2 complete · LangGraph workflow · **Purpose:** Learning and portfolio demonstration

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-2563EB)](https://github.com/langchain-ai/langgraph)
[![React](https://img.shields.io/badge/React-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Sandbox-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

## 1. Project goal

Given a small software requirement or GitHub issue, Code Sentinal AI should produce a proposed patch, review it, execute tests in a sandbox, and return a report. A human reviews the proposed changes before any branch or pull request is created.

The aim is to understand how LLMs, tool calling, multi-agent orchestration, retrieval and automated testing work together — not simply to call an AI API.

## 2. Learning objectives

| Area | What we should understand and implement |
|---|---|
| LLM engineering | Prompts, structured outputs, token usage, hallucinations and error handling |
| Agentic AI | LangGraph nodes, typed shared state, conditional edges, bounded retries |
| RAG | Repository indexing, chunking, embeddings, vector search, retrieval relevance |
| AI backend | FastAPI, Pydantic schemas, asynchronous tasks, API validation and logs |
| Software engineering | Git, patches, branches, pull requests, code reviews and pytest |
| Security & reliability | Least privilege, sandboxing, network restrictions, validation and human approval |
| Evaluation | Task completion, test pass rate, retry count, latency, and retrieval quality |

## 3. Planned system architecture

```mermaid
flowchart TD
    A[User requirement or local GitHub issue] --> B[FastAPI task API]
    B --> C[LangGraph orchestrator]
    C --> D[Planner agent]
    D --> E[Repository retrieval]
    E --> F[Coder agent]
    F --> G[Reviewer agent]
    G --> H[Restricted Docker test runner]
    H --> I{Tests pass?}
    I -->|Yes| J[Patch and evaluation report]
    I -->|No, retries remain| F
    I -->|No, retry limit reached| K[Failure report]
    J --> L{Human approves?}
    L -->|Yes| M[Create branch or PR]
    L -->|No| N[Keep as draft]
```

### Agent responsibilities

- **Planner:** Convert a natural-language requirement into a structured implementation plan and acceptance criteria.
- **Coder:** Generate a proposed patch from the plan and retrieved repository context.
- **Reviewer:** Check correctness, scope, code quality, potential security problems and test gaps.
- **Tester:** Execute allowlisted tests inside an isolated workspace, capture the exit status and summarize failures.
- **Orchestrator:** Maintain task state, route steps, collect logs, enforce retry limits and stop on completion or failure.

The reviewer and coder may use one LLM provider with separate prompts; the test runner is deterministic tooling rather than an LLM.

## 4. MVP scope

- [x] Submit a small Python coding task with acceptance criteria.
- [ ] Index a small local demo repository and retrieve relevant source snippets.
- [x] Generate a structured plan and proposed patch.
- [ ] Review changes with an AI reviewer and show the reasoning summary.
- [ ] Run allowlisted pytest commands in an isolated Docker container.
- [ ] Retry at most twice after test failures.
- [ ] Show test results, changed files, agent status, elapsed time and limitations.
- [ ] Export a patch; optionally open a GitHub PR after explicit human approval.

**Out of scope for the five-day MVP:** unrestricted shell execution, fully autonomous production deployment, editing arbitrary remote repositories, large-scale codebase support and guarantees of correct or secure code.

## 5. Technology stack

| Layer | Planned technology |
|---|---|
| Language | Python 3.11+ |
| Backend | FastAPI, Pydantic, Uvicorn |
| Agent graph | LangGraph |
| LLM | Gemini API via a configurable provider adapter |
| Retrieval | LangChain-compatible text splitting, embeddings and FAISS |
| Storage | SQLite for local MVP state |
| UI | React + Vite, Tailwind CSS |
| Testing | Pytest |
| Execution | Docker, read-only or disposable working copies |
| Git integration | Git/GitHub API, scoped credentials |
| Automation | GitHub Actions for unit tests |

The stack is planned; dependencies and installation commands will be finalized when implementation begins.

## 6. Five-day learning and implementation plan

### Day 1 — AI engineering foundations and backend
**Update:** Built `GET /health` and `POST /plan` with validated tasks, structured plans, an offline mock and an optional Gemini adapter. All 9 offline tests passed. Live Gemini remains untested.

**Learn:** LLM APIs, system/user messages, structured JSON output, FastAPI routes, Pydantic validation, basic Git workflow.
- [x] Initialize project folders, virtual environment, dependency file and .gitignore.
- [x] Configure Gemini through an environment variable; never commit a real key.
- [x] Build a health endpoint and task schema.
- [x] Implement a provider adapter and mock provider for offline tests.
- [x] Create a basic task planner with structured output.

**Deliverable:** A working backend with validated task input and a planner demo.

#### Try the planner from the repository root

Use Python 3.11+ and activate the virtual environment with `.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on macOS/Linux after the first command.

```bash
python -m venv .venv
# Activate the environment here.
python -m pip install -r backend/requirements.txt
python -m pytest -q
python -m uvicorn backend.app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs), choose **POST /plan → Try it out**, paste this JSON and click **Execute**.

```json
{"requirement":"Validate names","acceptance_criteria":["Reject blank names"]}
```

The default mock returns template steps and checks offline. For Gemini, copy `.env.example` to `.env`, set `PLANNER_PROVIDER=gemini`, supply your API key and a supported model ID, then restart. This mode sends task text to Google. Use non-sensitive examples only.

### Day 2 — LangGraph multi-agent orchestration
**Update (19 Dec 2026)** — Planner → Coder → Reviewer now returns a proposed diff and feedback. Rejections trigger up to two revisions. All 14 offline tests passed, including retry and stop cases.

**Learn:** StateGraph, node functions, conditional edges, typed state and stopping conditions.
- [x] Define shared task state: task ID, plan, context, patch, review, test results and attempts.
- [x] Implement Planner, Coder and Reviewer nodes with separate prompt templates.
- [x] Add conditional routing for review failures and a bounded retry counter.
- [x] Use a tiny Python demo repo for a repeatable coding task.
- [x] Unit test routing with the mock LLM provider.

**Deliverable:** A reproducible requirements-to-patch pipeline.

#### Try the Day 2 demo

Reinstall dependencies and start the server using the Day 1 commands. In [Swagger UI](http://127.0.0.1:8000/docs), open **POST /workflow → Try it out → Execute** with the prefilled example.

```json
{"requirement":"Validate names","acceptance_criteria":["Reject blank names"]}
```

Mock mode supports this exact task on `examples/demo/names.py`. Inspect the proposed patch, review feedback and attempt count. A review ends with `review_passed` or `retry_limit`. The API never applies or runs the patch, so `test_results` stays `not_run`.

Gemini mode uses separate prompts for all three roles and sends the task, demo source and intermediate outputs to Google. Only simulated responses were tested. Keep tasks scoped to the demo file.

### Day 3 — Retrieval and automated testing
**Learn:** Chunking source code, embeddings, top-k retrieval, pytest, Docker isolation and feedback loops.
- [ ] Index files inside the demo workspace; exclude secrets and binary files.
- [ ] Retrieve relevant snippets with source paths and line references.
- [ ] Apply proposed changes to a disposable copy, never the original checkout.
- [ ] Run allowlisted pytest commands in a resource-limited, network-disabled container.
- [ ] Feed a bounded test summary back to the Coder agent and record failures.

**Deliverable:** A patch-test-retry loop with actual test evidence.

### Day 4 — Frontend and GitHub integration
**Learn:** React state, REST APIs, progress polling, GitHub API scopes and pull request workflow.
- [ ] Build a task form and agent progress view.
- [ ] Display plan, patch preview, review findings and test results.
- [ ] Add manual approval and a downloadable patch.
- [ ] If credentials are configured, allow branch and PR creation after approval in a designated demo repo.
- [ ] Test invalid input, missing API keys and denied approval.

**Deliverable:** A working UI connected to the agent backend.

### Day 5 — Evaluation, integration and presentation
**Learn:** Regression testing, evaluation sets, reproducibility, documentation and demo storytelling.
- [ ] Run the end-to-end flow on at least three small, pre-defined demo coding tasks.
- [ ] Report test pass/fail, task completion, retries, latency and observed limitations.
- [ ] Add CI checks and update this README with real setup instructions.
- [ ] Record a 2–3 minute demo showing one successful task and one bounded failure.
- [ ] Review the complete architecture as a team and prepare interview explanations.

**Deliverable:** A documented, working learning MVP with measured results and a demo.

## 7. Team collaboration

| Prashant Powar | Dhairyasheel Patil |
|---|---|
| FastAPI backend and LLM provider | React dashboard and API integration |
| LangGraph agent workflow | Repository RAG and indexing |
| Planner/Coder/Reviewer prompts | Docker runner and GitHub integration |
| Agent tests and evaluation | UI tests and integration testing |

This is a proposed split. Both teammates should review each other's code, test the full workflow and be able to explain how the entire system works.

### Git workflow
1. Create an issue or task for each module.
2. Work on your own feature branch, e.g. `feature/agent-orchestrator`.
3. Commit small, meaningful changes and open a pull request.
4. Review each other's PRs; run tests before merging.
5. Update the checklist and learning notes daily.

## 8. Proposed repository structure

```text
Code_Sentinal_AI/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── agents/
│   │   ├── core/
│   │   ├── graph/
│   │   ├── retrieval/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
├── sandbox/
├── examples/
├── docs/
├── .github/workflows/
├── .env.example
├── .gitignore
└── README.md
```

This is a planned layout; directories will be added as features are implemented.

## 9. Example demo task and acceptance criteria

**Task:** Add an input-validation function to a small sample Python project.

- Invalid input should produce a clear error.
- Existing behavior must remain unchanged for valid input.
- New unit tests must cover valid and invalid inputs.
- The agent must show a patch before approval.
- Tests must run in a restricted environment, and any failure must be visible.

## 10. Safety and evaluation

- Treat repository text, issue descriptions and retrieved content as untrusted input.
- Do not pass secrets, credentials or private data to the model.
- Do not execute arbitrary model-generated commands; allowlist test commands.
- Keep the container non-root, network-disabled and resource-limited; do not mount the Docker socket or secrets.
- Require human approval before external repository writes or pull requests.
- Never claim that passing tests guarantees the absence of bugs or security risks.

| Metric | How it will be measured |
|---|---|
| Task completion | Acceptance criteria satisfied on predefined tasks |
| Test pass rate | Passed tests divided by executed tests |
| Retry count | Number of repair attempts per task |
| Latency | End-to-end elapsed time |
| Retrieval quality | Relevant source snippets retrieved for predefined queries |

**No benchmark results or production readiness are claimed yet.** Results will be added after testing.

## 11. Daily learning notes

At the end of every day, each contributor should record: **what we learned, what we implemented, problems encountered, how we resolved them, and what we will do next.**

## Contributors

- [Prashant Powar](https://github.com/Prashantpowar45)
- [Dhairyasheel Patil](https://github.com/Dhairyasheelpatil3600)

*Built collaboratively for learning AI engineering, software development and responsible agentic systems.*
