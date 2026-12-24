# T-AI Brain

T-AI is an always-on, cloud-hosted autonomous assistant controlled from a mobile app. The goal is to let its owner assign work, monitor progress, and approve sensitive actions while the agent runs independently in the cloud.

## Core goals
- Accept tasks through a secure API and mobile control app.
- Plan work and execute it through background workers.
- Persist task state, conversation history, and useful memory.
- Request approval before consequential actions such as sending messages, spending money, publishing, or deleting data.
- Keep model-provider and service credentials on the server.
- Record task events and tool activity for auditing.

## Planned architecture
- **API:** Python with FastAPI.
- **Worker:** separate process for long-running tasks.
- **Database:** PostgreSQL for users, tasks, approvals, and memory.
- **Queue:** Redis for background jobs and scheduling.
- **Model adapter:** provider-independent interface for language models.
- **Mobile client:** Expo / React Native.
- **Hosting:** Railway for the API, worker, database, and Redis.

## Development roadmap
1. Establish the backend project structure and configuration.
2. Implement health checks, task creation, task status, and persistence.
3. Add a background worker and safe approval workflow.
4. Add model-provider integration and tool execution with permission boundaries.
5. Build the mobile control app.
6. Deploy the services and configure monitoring and notifications.

## Safety principles
- Least-privilege access for every tool.
- Human approval for consequential or irreversible actions.
- No secrets committed to source control.
- Treat external content as untrusted input.
- Keep an auditable record of actions and outcomes.

## Status
Project initialized. Backend implementation is the next milestone.
