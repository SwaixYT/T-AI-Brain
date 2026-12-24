# T-AI Brain

T-AI is an always-on, cloud-hosted autonomous assistant controlled from a mobile app. The goal is to let its owner assign work, monitor progress, and approve sensitive actions while the agent runs independently in the cloud.

## Current backend foundation

- FastAPI control API with bearer-token authentication.
- PostgreSQL-compatible persistence (SQLite is supported for local development).
- Redis + RQ background task queue.
- Separate worker process for long-running model tasks.
- OpenAI-compatible model-provider adapter.
- Approval records with approve/reject endpoints.
- Railway Docker deployment configuration.

## Local development

1. Install Python 3.12+ and Redis.
2. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Set `T_AI_API_KEY` to a long random secret and set `MODEL_API_KEY` to your model provider key.
4. Start Redis locally.
5. In terminal 1, start the API:

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. In terminal 2, start the worker:

   ```bash
   python -m app.worker
   ```

The API documentation is available at `http://localhost:8000/docs`. The health endpoint is `http://localhost:8000/health`.

## API overview

All endpoints except `GET /health` require:

```http
Authorization: Bearer YOUR_T_AI_API_KEY
```

Create a task:

```http
POST /tasks
Content-Type: application/json

{
  "title": "Research an idea",
  "instruction": "Compare three approaches and summarize their tradeoffs."
}
```

Other task endpoints:

- `GET /tasks` — list recent tasks.
- `GET /tasks/{task_id}` — retrieve task status and result.

Approval endpoints:

- `POST /approvals` — create an approval request.
- `GET /approvals` — list approval requests.
- `POST /approvals/{approval_id}/approve` — approve a request.
- `POST /approvals/{approval_id}/reject` — reject a request.

## Railway deployment

Create separate Railway services from this repository:

- **API service:** use the Dockerfile's default start command.
- **Worker service:** override the start command to `python -m app.worker`.
- Add a PostgreSQL service and a Redis service.
- Set `DATABASE_URL` and `REDIS_URL` on both API and worker services.
- Set `T_AI_API_KEY`, `MODEL_API_KEY`, `MODEL_BASE_URL`, and `MODEL_NAME` as needed. Never commit real secrets.
- Expose the API service and use `/health` as its health check.

Railway services and credentials still need to be configured in your Railway account; this repository is not deployed yet.

## Safety boundaries

- The current worker can ask a configured model to reason and produce text, but it cannot execute arbitrary external actions.
- Approval records currently store human decisions; they are not yet connected to an action executor.
- Future tools must use least-privilege credentials and require approval for consequential or irreversible actions.
- External content is untrusted input.
- Keep secrets in environment variables, not source control.

## Roadmap

1. Backend task API and worker foundation — in progress.
2. Automated tests, retries, cancellation, and stronger task observability.
3. A permissioned tool framework with approval enforcement.
4. Mobile control app (Expo / React Native).
5. Railway deployment, monitoring, and notifications.
