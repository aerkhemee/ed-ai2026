# ED AI Organization — Architecture

## v0.1 scope
This repository starts with a responsive Dark Neon command-center UI and a minimal FastAPI service boundary. The dashboard currently uses clearly-labelled local demo data. It does not call an LLM or execute autonomous work.

## Target architecture
- Web: Next.js App Router, React, TypeScript.
- API: FastAPI; authenticated REST endpoints.
- Orchestration: OpenAI Agents SDK for agent runs and handoffs.
- Persistence: PostgreSQL for users, agents, tasks, runs, approvals and audit events.
- Background execution: durable queue/worker for long-running jobs; do not rely on a request lifecycle for multi-minute agent runs.
- Integrations: isolated tool adapters with least-privilege credentials.
- Hosting: Vercel for the web app; separate container platform for API and workers.

## Execution lifecycle
1. A user creates a task.
2. API validates identity, role, quota and requested action.
3. Orchestrator selects an allowed agent and creates a run.
4. Worker executes bounded steps and emits events.
5. Events are persisted and streamed to the dashboard.
6. Sensitive actions enter an approval state.
7. Result, usage and audit metadata are stored.

## Security boundaries
- Keep provider keys only in backend environment variables or a secrets manager.
- Never expose secrets through `NEXT_PUBLIC_*`.
- Require authentication and authorization before enabling real task dispatch.
- Apply per-user and per-agent quotas, timeouts, input limits and tool allowlists.
- Require human approval for external messages, payments, publishing, destructive changes and contract actions.
- Record tool calls and approvals in an append-only audit trail.
- Treat model output and external content as untrusted input.
