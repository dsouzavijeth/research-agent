# Research Assistant

A multi-agent research assistant built with **LangGraph**, **CopilotKit**, and **AG-UI**. A Supervisor Agent orchestrates a dedicated Research Agent and Writer Agent to handle complex research tasks end-to-end.

---

## Architecture

```
User (CopilotKit UI)
        │
        ▼
 Supervisor Agent          ← Orchestrator
    ├── Research Agent     ← Web search via Tavily
    └── Writer Agent       ← Content synthesis
```

The system is composed of three agents communicating via **A2A (Agent-to-Agent)** protocol:

### Supervisor Agent
The top-level orchestrator. It receives user requests, breaks them into subtasks, delegates to the appropriate worker agents, and assembles the final response.

### Research Agent
Focuses on information gathering. Uses **Tavily** to search the web, collect relevant evidence, and return structured findings to the Supervisor.

### Writer Agent
Focuses on content generation. Receives structured findings from the Supervisor, drafts and formats the final output, and returns polished content.

---

## Stack

| Layer | Technology |
|---|---|
| Agent framework | LangGraph |
| Frontend UI | CopilotKit + Next.js |
| Agent protocol | AG-UI, A2A |
| LLM provider | Nebius |
| Web search | Tavily |
| Backend server | FastAPI |

---

## Getting Started

### Prerequisites

- Python (with `uv` installed)
- Node.js + npm

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd <your-repo>
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
NEBIUS_API_KEY=your_nebius_api_key
TAVILY_API_KEY=your_tavily_api_key
```

### 3. Run the backend

```bash
uv run python -m supervisor.server
uv run python -m research_agent.server
uv run python -m writer_agent.server
```

### 4. Run the frontend

```bash
cd frontend
npm run dev
```

### 5. Open the UI

```
http://localhost:3000
```

---

## Endpoints

| Endpoint | Description |
|---|---|
| `GET http://localhost:8000/health` | Health check |
| `POST http://localhost:8000/copilotkit` | AG-UI endpoint used by CopilotKit |

CopilotKit routes frontend requests through:

```
http://localhost:3000/api/copilotkit  →  http://127.0.0.1:8000/copilotkit
```

---

## Quick Checks

**Health check:**

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{"status": "supervisor is running"}
```

**Test the AG-UI endpoint directly:**

```bash
curl -X POST http://localhost:8000/copilotkit \
  -H "Content-Type: application/json" \
  -d '{
    "threadId": "test-thread-1",
    "runId": "test-run-1",
    "state": {},
    "messages": [{"id": "msg-1", "role": "user", "content": "Hi"}],
    "tools": [],
    "context": [],
    "forwardedProps": {}
  }'
```

---

## How It Works

1. The user sends a request in the CopilotKit UI.
2. The **Supervisor Agent** receives it and breaks the task into subtasks.
3. The Supervisor delegates research to the **Research Agent** via A2A.
4. The Research Agent uses **Tavily** to gather web information.
5. The Supervisor delegates writing to the **Writer Agent** via A2A.
6. The Writer Agent synthesizes and formats the research into a final response.
7. Both agents use **Nebius** for reasoning and generation.
8. The Supervisor returns the final answer to the UI.

---

## Project Structure

| Module | Role |
|---|---|
| `supervisor/server.py` | Starts FastAPI and exposes the AG-UI endpoint |
| `supervisor/agent.py` | Defines the Supervisor graph and task delegation |
| Research agent module | Web search workflow using Tavily |
| Writer agent module | Content drafting and synthesis |

---

## Run Summary

```bash
# Terminal 1 — backend
uv run python -m supervisor.server

# Terminal 2 — backend
uv run python -m research_agent.server

# Terminal 3 — backend
uv run python -m writer_agent.server

# Terminal 4 — frontend
cd frontend && npm run dev
```

Then open `http://localhost:3000`.

---
