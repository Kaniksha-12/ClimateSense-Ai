# Contributing

Thanks for helping build ClimateSense AI. This project is developed by a four-member team; please keep changes inside your area unless the team agrees otherwise.

## Ownership

- **Member 1** - dataset outputs (`data/`)
- **Member 2** - ML model and its backtest (`models/`, `data/processed/flood_screen_metrics.json`)
- **Member 3** - the map layer (`backend/app/services/gis_service.py`, `frontend/src/components/MapPanel.jsx`)
- **Member 4** - API, dashboard integration, local persistence, and delivery configuration (`backend/`, `frontend/`)

The original pipeline now lives in `legacy/` and nothing imports it.

## Setup

See [README.md](README.md) for requirements and local run instructions. No `.env`, Docker, PostgreSQL server, or external service is needed for local development.

## Tests and build

Run these before opening a pull request:

```bash
cd backend && pip install -r requirements-dev.txt
cd .. && pytest          # backend suite, via pytest.ini

cd frontend && npm ci && npm test && npm run build
```

## Guidelines

- Keep the existing API contracts stable; the dashboard depends on them.
- Do not commit credentials, `.env` files, or local database files.
- Mark demo or seeded data as demo; do not present it as verified ML output.
