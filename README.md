# ClimateSense AI

ClimateSense AI is a flood-risk intelligence dashboard for India. It scores live weather
observations with a trained machine-learning model, shows the result as a city risk map and
table, raises alerts when a city scores HIGH, and lets you score any set of conditions by hand.

**Live demo:** _added after deployment_

![ClimateSense AI dashboard](docs/dashboard.jpg)

## What actually runs

- **Live weather.** Current temperature, humidity, today's rainfall, surface pressure and wind
  speed for nine Indian cities, fetched from the [Open-Meteo](https://open-meteo.com/) forecast
  API (no API key required), cached for 10 minutes.
- **A trained model.** `models/demo_flood_model.joblib` holds a scikit-learn pipeline
  (imputation + scaling + `RandomForestClassifier`) that predicts flood risk from rainfall,
  temperature, humidity, pressure and wind speed. It is loaded by the API and used for every
  score the dashboard shows. Thresholds: `< 0.35` LOW, `0.35–0.70` MEDIUM, `>= 0.70` HIGH.
- **Model provenance, stated honestly.** The model was trained on 240 **synthetic** demo rows
  (`data/demo/synthetic_flood_demo.csv`) and reaches about 0.65 accuracy / 0.57 F1 on held-out
  data (`reports/evaluation.json`, `reports/model_comparison.csv`). It is a real model on real
  weather inputs, with demo-grade skill on synthetic labels. The API returns that notice with
  every score.
- **Geospatial layer.** `gis/output/predictions.geojson` (the GIS pipeline's artifact) supplies
  the city geometry; each point is re-scored by the model so the map and the tables always agree.
- **History.** The 366 days of NASA POWER weather for Delhi in
  `data/processed/delhi_climate_daily_processed.csv` are scored by the model, and the last 90 days
  are charted as a risk trend.
- **Alerts.** A city that scores HIGH on the latest observation gets an active alert; alerts are
  deterministic rules on model output, not a notification service.

## Architecture

| Path | Role |
| --- | --- |
| `frontend/` | React + Vite dashboard (conditions, risk checker, risk register, predictions, trend, map, alerts) |
| `backend/app/routes/` | FastAPI routes: `conditions`, `risks`, `predictions`, `alerts`, `gis`, `model`, `history` |
| `backend/app/services/` | Weather fetch + cache, model adapter, risk scoring, GIS adapter, history, alert rules |
| `src/` | Data pipeline and model training/scoring library (`src/train.py`, `src/predict.py`) |
| `models/` | Trained model artifacts |
| `gis/` | GIS pipeline and its GeoJSON outputs |
| `data/` | NASA POWER raw + processed Delhi weather, synthetic demo data, metadata |
| `reports/` | Evaluation metrics, data-quality and limitation reports |

Team split from the original build: ML model (Member 2), GIS processing and GeoJSON
(Member 3), API, dashboard, persistence and delivery (Member 4).

## API

| Method | Path | Behavior |
| --- | --- | --- |
| `GET` | `/api/health` | Process health |
| `GET` | `/api/conditions` | Live weather for the configured city, with its source |
| `GET` | `/api/predictions` | Model-scored cities: location, coordinates, risk type, score, level |
| `GET` | `/api/risks` | Same scores without coordinates |
| `GET` | `/api/gis` | GeoJSON FeatureCollection of model-scored city points |
| `GET` | `/api/alerts` | Active HIGH-risk alerts, synced from the current scores |
| `GET` | `/api/history?days=90` | Scored daily series for Delhi (7–366 days) |
| `GET` | `/api/model` | Model name, features, thresholds, data notice |
| `POST` | `/api/model/score` | Score one observation: `{rainfall, temperature, humidity, pressure, wind_speed}` |
| `POST` | `/api/predictions` | Persist validated prediction records; HIGH records create alerts |

Validation errors return `422` with `detail` and field-level `errors`. CORS origins are explicit
(`CORS_ORIGINS`, comma-separated) and wildcards are rejected.

## Run locally

Requirements: Python 3.10+ and Node.js 20+.

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload

# frontend (second terminal)
cd frontend
npm ci
npm run dev
```

Open the Vite URL (default `http://localhost:5173`); `/api` is proxied to FastAPI on port 8000.
Set `CLIMATESENSE_OFFLINE=1` to skip the live weather call and use the bundled NASA POWER
observation instead.

## Tests and build

```bash
cd backend && python -m pytest -q          # API, model, GIS, alert and validation tests
cd frontend && npm test && npm run build   # request-layer tests + production build
```

`npm run build` writes `frontend/dist/`, which the FastAPI app serves at `/` when present, so one
process can serve the whole app.

## Deploy

`render.yaml` describes a single free Render web service: it installs `backend/requirements.txt`,
then runs `uvicorn` from `backend/`, serving the committed `frontend/dist/` build and the API on
one origin. No secrets or environment variables are required; `DATABASE_URL` defaults to a local
SQLite file, which is fine because every score is recomputed from live weather.

## Limitations

- The model's labels are synthetic, so treat scores as a working demonstration, not a forecast.
- The model predicts flood risk only; other risk types from the original design are not modelled.
- Live weather is current conditions, not a forecast; there is no satellite ingestion.
- SQLite persistence is per-instance and resets when the host restarts.
- Free hosting sleeps after inactivity, so the first request can take ~30 seconds.

## Scroll journey and photo credits

The dashboard opens with a scroll-driven cinematic sequence: Delhi scene, camera pull-back to a
tilted map of India, a fly-to over Mumbai, a fog wipe, the Mumbai scene, then back out to the map
before the flat dashboard. Scroll up and it plays in reverse. The India outline in
`frontend/src/data/indiaMap.js` is a simplified public state-boundary dataset; the city dots are the
same nine cities the model scores.

Photographs are real, not generated:

- Delhi skyline at dusk, Wikimedia Commons (`New_Delhi_skyline_at_dusk.jpg`)
- Mumbai sunset with the Taj Mahal Palace and Gateway of India, Wikimedia Commons
  (`Lascar_Sunset_at_Mumbai_-_Taj_Mahal_Palace_and_Tower_and_the_Gateway_of_India_(4558833556).jpg`)
- Moraine Lake hero and coast cards, Unsplash

If this goes public, swap in your own photos or check each licence first.
