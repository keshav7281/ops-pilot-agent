# Architecture

```mermaid
flowchart TD
    A[Customer request] --> B[Security scanner]
    B -->|safe| C[ADK root agent]
    B -->|blocked| H[Human review path]
    C --> D[Classification tool]
    C --> E[MCP policy server]
    E --> F[Routing policy and SLA]
    D --> G[Ticket plan]
    F --> G
```

## Components

- ADK root agent: coordinates the secure workflow and tool calls.
- Security scanner: redacts emails, phone numbers, and secret-like tokens.
- MCP server: exposes routing policy and ticket-planning tools.
- Local web demo: provides a free way to demonstrate the workflow.

## Data Flow

1. A user enters a customer message.
2. Security checks run before planning.
3. Safe requests are classified by category and urgency.
4. The agent retrieves policy context through MCP tools.
5. The app returns a structured ticket plan.
