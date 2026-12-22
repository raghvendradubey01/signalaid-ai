# SignalAid AI

A multi-agent emergency response coordination prototype with human responders in control.

SignalAid AI turns fragmented incident reports into a structured intake, urgency assessment, resource suggestions and a responder-led coordination checklist. It is a decision-support research prototype — it does not contact emergency services, dispatch responders or replace professional judgement.

## Prototype capabilities
- Incident intake with sample scenarios for collapse, flooding and fire.
- Multi-incident operations register backed by a FastAPI incident registry API.
- SQLAlchemy persistence supports SQLite for local development and PostgreSQL through `DATABASE_URL` for durable shared storage.
- Manual incident workflow status tracking: Reported, Under review, Response coordinated and Resolved, persisted through the API.
- Possible-duplicate warning for matching incident type and normalized location.
- Four workflow agents: intake, triage, resource recommendation and coordination planning.
- Explainable priority score and severity band.
- Optional Gemini review note when GEMINI_API_KEY is configured.
- Deterministic demo mode works without an API key.
- Human validation warning on every analysis.

## Stack
React, TypeScript, Vite, Python, FastAPI, Pydantic, Google Gemini API (optional).

## Run locally
Frontend: npm install, then npm run dev.
Backend: create a Python virtual environment, install requirements.txt, then run uvicorn backend.app.main:app --reload --port 8000.

Set VITE_API_BASE_URL=http://localhost:8000 in a local .env file for the frontend. API docs are at http://localhost:8000/docs.

Local development uses `sqlite:///./signalaid.db` by default. Set `DATABASE_URL` to a PostgreSQL SQLAlchemy URL (for example `postgresql+psycopg://...`) to use shared durable storage.

Optional Gemini enhancement: set GEMINI_API_KEY in the backend environment. Never commit real keys. The app remains usable in rule-based demo mode without it.

## Deploy
- Vercel: import this GitHub repository; framework preset Vite, build command npm run build, output directory dist. The included vercel.json routes /api/* to the Python FastAPI function at api/index.py.
- Render alternative: create a Blueprint from this repository using render.yaml; it hosts the FastAPI service. Set VITE_API_BASE_URL to the deployed API URL in Vercel and redeploy the frontend.
- Add GEMINI_API_KEY only in the hosting provider environment settings if desired.

## Tests
Install pytest and httpx in addition to requirements.txt, then run pytest -q. Run npm run build for the frontend.

## Architecture
Incident report -> Intake agent -> Triage agent -> Resource agent -> Coordination agent -> Human responder validates every recommendation -> API-backed incident register stores demo workflow status. Optional Gemini note provides review assistance only.

## Safety and limitations
- Do not enter real names, phone numbers, medical records or other sensitive personal data.
- Current triage is a transparent heuristic, not a clinically or operationally validated model.
- Recommendations may be incomplete or wrong. A qualified human must verify all information and follow official protocols.
- On Vercel without `DATABASE_URL`, the API uses `/tmp` SQLite only as temporary demo storage; serverless files may be discarded between invocations. Configure a managed PostgreSQL `DATABASE_URL` for durable shared records.
- The registry currently has no authentication or role-based authorization. Do not expose it for real or sensitive incident information; it is a public hackathon prototype API.
- Duplicate detection is a simple exact match on incident type and location, not semantic or cross-device deduplication.
- Status changes are manual demo actions and do not notify or dispatch anyone.
- No live maps, dispatch, emergency-number integrations, identity verification or real-time sensor feeds are connected.
- In a real emergency, contact your local emergency services directly.

Prepared as a concept prototype for INCEPTRIX 3.0. Research sources, scenario assumptions and evaluation evidence should be documented by the team before final submission.
