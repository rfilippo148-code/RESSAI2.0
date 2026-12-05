# RESSAI — Intelligent Business Automation System

RESSAI is being developed as a coordinated business-automation platform with ten specialized bots, a Flutter client and a Python backend.

> **Development status:** foundational code and the first automated checks are present. This repository is not a production-ready trading, accounting or automation system. Marketplace, banking, email, payment and shipping integrations are not enabled. No real purchase, order, payment or email may be triggered by the current code.

## Approved technical architecture

- Flutter: iPhone, Android, desktop and installable Web/PWA client. The PWA is prepared for iPhone Home Screen installation; deployment awaits an HTTPS origin and a configured backend.
- Python + FastAPI backend.
- PostgreSQL central database.
- Redis + Celery asynchronous queues.
- REST API for commands/data and an authenticated, user-scoped Redis-backed WebSocket event stream (Flutter client connected with heartbeat and reconnect).
- Ten independent bot workers.
- LiteLLM central AI gateway scaffold with a multi-provider model catalog to be configured, task-based routing and strict budget reservations.
- EU-only location for application data, database, documents, photos, logs, telemetry and backups.

## The ten bots

Vendite, Magazzino, Contabilità, Gestore Acquisti, Cercatore, Controllore, Analista, Fotografo, Segreteria and Controllo Sistema.

The approved functional baseline is in [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md). The consolidated end-to-end design, architecture, data model, security boundaries, workflows, integrations, release gates and implementation status are in [docs/MASTER_DESIGN.md](docs/MASTER_DESIGN.md). The detailed technical design currently contains 36 numbered chapters covering architecture, security, data model, API contracts, all ten bots, end-to-end workflows, Flutter screens, threat model, operational runbooks and implementation backlog. These are design drafts under review, not a declaration that the features are implemented. See the [detailed design index](docs/DETAILED_DESIGN/README.md).

## Financial boundaries

- Commercial starting capital: **€500**, kept separate from technical costs.
- AI budget: **€30/month**, shared by all ten bots.
- Infrastructure budget: **€20/month**, separate from AI.
- No automatic budget increase or transfer from commercial capital.
- Every individual purchase requires explicit human approval, including after launch.

## Safety and release

- All ten bots are intended to enter a simulation phase together, with external integrations enabled progressively.
- Minimum simulation: **14 days**, with no real orders, purchases, payments or emails.
- A final user approval is required before real operations.
- Intensive monitoring for **60 days** after go-live, then continuous monitoring.
- A global pause and individual bot pauses must override queued work.
- Audit, idempotency, security checks, backups and recovery are required before production.

## Repository layout

- `app/`: Flutter application.
- `backend/app/`: FastAPI application, models, API, security, audit chain and Celery worker scaffolding.
- `docker-compose.app.yml`: local API service and ten isolated worker containers.
- `backend/alembic/`: PostgreSQL schema migrations.
- `backend/tests/`: automated backend tests.
- `.github/workflows/`: backend, Flutter, iOS and PWA build CI.
- `docs/`: functional specification, architecture, development and operations.

## Local development

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md). Never commit `.env`, secrets, credentials or real customer data.

## Important

A green CI run confirms only the checks actually executed by that workflow. It does not certify external integrations, legal compliance, security readiness, production availability or safe autonomous operation.
