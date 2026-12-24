# T-AI Brain

T-AI is an autonomous assistant project controlled from a mobile app. The goal is to let its owner assign work, monitor progress, and approve sensitive actions.

## Current backend foundation

- FastAPI control API with bearer-token authentication.
- SQLite for local development; PostgreSQL-compatible persistence.
- Redis + RQ background task queue.
- Separate worker process for long-running model tasks.
- OpenAI-compatible model adapter, configured by default for local Ollama.
- Approval records with approve/reject endpoints.

## Run in GitHub Codespaces with a free local model

The default model provider is **Ollama**, running inside the Codespace. It does not require an OpenAI API key or paid model API.

1. Open this repository in a GitHub Codespace.
2. In the Codespaces terminal, run the setup script:

   ```bash
   bash scripts/setup_ollama.sh
   ```

   This installs Ollama if needed, starts its local server, and downloads `qwen2.5:7b`. The model is stored in the Codespace's home directory, not in Git. The initial download is several gigabytes and can take a while.
3. Copy `.env.example` to `.env` and set a strong private `T_AI_API_KEY`. Leave `MODEL_API_KEY` blank.
4. Install Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start Redis in the Codespace (if it is not already running).
6. Start the API and worker in separate terminals:

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   ```bash
   python -m app.worker
   ```

7. Check that Ollama is reachable:

   ```bash
   curl http://127.0.0.1:11434/api/tags
   ```

The API docs are available at `/docs` on the forwarded API port.

### Model and resource notes

- `qwen2.5:7b` is the initial 7B-class model choice. Ollama's default distribution is quantized; it is not a full-precision 7B download.
- A 7B model may be slow or exceed practical memory limits on the default 2-core / 8-GB Codespace, especially while the API, worker, and Redis are also running. We must benchmark it rather than promise it will fit comfortably.
- The downloaded model remains in the Codespace's persistent home storage while that Codespace exists. Rebuilding or deleting the Codespace can require downloading it again.
- Codespaces has usage quotas, idle timeouts, and lifetime limits. This is not guaranteed 24/7 hosting.
- Do not commit model weights, `.env`, or API secrets to GitHub.

## Local development

Install Python 3.12+, Redis, and Ollama. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, set `T_AI_API_KEY`, start Ollama and pull the model, then run the API and worker as above.

## API overview

All endpoints except `GET /health` require:

```http
Authorization: Bearer YOUR_T_AI_API_KEY
```

- `POST /tasks` — create a task.
- `GET /tasks` — list recent tasks.
- `GET /tasks/{task_id}` — retrieve task status and result.
- `POST /approvals` and `GET /approvals` — create/list approval requests.
- `POST /approvals/{approval_id}/approve` and `/reject` — record decisions.

## Safety boundaries

- The current worker asks a model to reason and produce text; it cannot execute arbitrary external actions.
- Approval records currently store human decisions; they are not yet connected to an action executor.
- Future tools must use least-privilege credentials and require approval for consequential or irreversible actions.
- Treat external content as untrusted input.
- Keep secrets in environment variables, not source control.

## Roadmap

1. Backend task API and worker foundation.
2. Tests, retries, cancellation, and stronger task observability.
3. Permissioned tool framework with enforced approvals.
4. Mobile control app (Expo / React Native).
5. Reliable hosting, monitoring, and notifications.
