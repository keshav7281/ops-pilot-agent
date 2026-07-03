# OpsPilot Agent

Track: Agents for Business

OpsPilot is an AI agent project for the Kaggle AI Agents capstone. It helps a small business triage customer requests, apply internal routing policy, redact sensitive data, and produce an action plan.

The submission demonstrates three course concepts:

- Agent / multi-agent system with Google ADK
- MCP Server for business policy and SLA tools
- Security features for prompt-injection checks and sensitive-data redaction

## Problem

Small teams receive support, billing, refund, and escalation messages in the same inbox. Important requests can be missed, private data can be copied into AI prompts, and every message requires manual routing.

## Solution

OpsPilot turns an incoming customer message into a structured ticket plan:

- Classifies the request category
- Assigns urgency and SLA
- Redacts secrets and sensitive fields
- Checks prompt-injection style instructions
- Routes the ticket to a business team
- Generates a short action plan

## Architecture

```mermaid
flowchart LR
    U[User request] --> W[Local web demo]
    W --> S[Security guardrails]
    S --> A[OpsPilot ADK root agent]
    A --> T[Classification and routing tools]
    A --> M[MCP policy server]
    M --> P[Routing policy and SLA data]
    A --> R[Structured ticket plan]
```

## Repository Layout

```text
ops-pilot-agent/
  README.md
  pyproject.toml
  .env.example
  src/opspilot_agent/
    adk_agent/agent.py
    domain.py
    mcp_server.py
    security.py
    web_app.py
  tests/test_security.py
  docs/
    architecture.md
    demo_instructions.md
    kaggle_writeup.md
    video_script.md
    media_cover.svg
```

## Setup

Python 3.10 or newer is required.

For the free local web demo:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

For the optional ADK and MCP runs:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[adk,mcp]"
```

Create a local `.env` from `.env.example` if you want to run the live ADK agent with Gemini. Do not commit real API keys.

## Run the Local Demo

The local demo uses the same security and ticket-planning logic without requiring a paid deployment.

```powershell
python -m opspilot_agent.web_app
```

Open:

```text
http://127.0.0.1:8080
```

## Run the MCP Server

```powershell
python -m opspilot_agent.mcp_server
```

The server exposes policy tools over stdio for MCP clients.

## Run the ADK Agent

Install ADK as shown in setup, then run from the repository root:

```powershell
adk run src/opspilot_agent/adk_agent
```

Or use ADK Web:

```powershell
adk web --port 8000
```

## Tests

```powershell
python -m unittest discover -s tests
```

## Security Notes

- `.env` is ignored.
- The app redacts emails, phone numbers, and API-key-like tokens before planning.
- The app blocks common prompt-injection phrases such as requests to ignore prior instructions or reveal secrets.
- The MCP server must write logs to stderr only, because stdio stdout is reserved for JSON-RPC messages.

## Deployment

The project is free to run locally. For a public project link, push this folder to a public GitHub repository. A live deployment is optional for the capstone; the README and demo instructions allow judges to reproduce the demo locally.
