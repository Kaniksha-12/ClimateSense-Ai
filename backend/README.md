# ClimateSense AI backend

FastAPI service behind the dashboard. It computes the flood-stress index, loads the RandomForest
bundle, serves the bundled 2000-2023 record, and serves the built dashboard from `frontend/dist/`.

Run from `backend/`. Nothing here is deployed yet.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt   # or requirements.txt for runtime only
uvicorn app.main:app --reload
```

The API listens at `http://localhost:8000`, with OpenAPI at `/docs`. CORS permits the Vite
dev/preview origins by default; set `CORS_ORIGINS` to a comma-separated list of exact origins for a
deployment. Wildcards are rejected and credentials are not enabled.

Environment variables:

| Variable | Default | Effect |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///backend/data/climatesense.db` | Where prediction and alert records live |
| `CORS_ORIGINS` | the four local Vite origins | Exact origins allowed to call the API |
| `CLIMATESENSE_OFFLINE` | unset | `1` skips every network call and uses the bundled NASA POWER record, for tests and offline work |

## Layout

| Path | Role |
| --- | --- |
| `app/main.py` | App, CORS, routers, `/api/health` and `/health`, static serving of `frontend/dist/` |
| `app/routes/` | `conditions`, `risks`, `predictions`, `alerts`, `gis`, `screen`, `history`, `season`, `model` |
| `app/services/stress_service.py` | The index: NASA POWER fetch and cache, percentiles, weights, the model card |
| `app/services/series_service.py` | The bundled 2000-2023 record: `/api/history` windows and `/api/season` climatology |
| `app/services/weather_service.py` | Live Open-Meteo conditions, cached 10 minutes, with the bundled record as fallback |
| `app/services/risk_service.py` | Joins live weather to the index for the city list |
| `app/services/gis_service.py` | The nine scored cities as a GeoJSON FeatureCollection |
| `app/services/alert_service.py` | Alert rules and persistence |
| `app/services/prediction_service.py` | Persistence for submitted prediction records |
| `app/services/demo_data.py` | The one seeded record the persistence tests use; no model is behind it |
| `app/models/schemas.py` | Pydantic contracts for every response |

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health`, `/health` | `{"status":"ok"}`. Does not touch the network, the model or the database |
| `GET` | `/api/conditions` | Current Delhi conditions from Open-Meteo, with `source` and `demo: false` |
| `GET` | `/api/risks` | Nine cities: index, level, live weather, `model_probability`, `data_as_of` |
| `GET` | `/api/predictions` | The same nine scores in the prediction shape, with coordinates |
| `POST` | `/api/predictions` | Persist validated records (`202`); a HIGH record creates an alert |
| `GET` | `/api/gis` | FeatureCollection of the nine cities at their own coordinates, coloured by level |
| `GET` | `/api/alerts` | Active alerts, synced from the current scores; HIGH only, deduplicated |
| `GET` | `/api/screen` | Method, weights, bands, backtest, baselines, per-city record, today's items |
| `POST` | `/api/screen/score` | `{city, rainfall_1d, rainfall_7d}` scored against that city's climatology |
| `GET` | `/api/screen/replay?date=` | Every city's index on a real date; 404 outside 2000-2023 |
| `GET` | `/api/history?city=&days=&end=` | Index series for any city and end date; default the 90 days ending on its wettest day |
| `GET` | `/api/season?month=` | Median index over every day of that month, 2000-2023, labelled a climatology |
| `GET` | `/api/model` | The RandomForest behind `model_probability`: features, threshold, backtest, baselines, limits |

There is no `/api/model/score`: the synthetic demo model it served is gone, along with
`models/demo_flood_model.joblib`. Anything that scored a raw weather row through that model is not
part of this API any more.

### What the numbers mean

The index is a fixed-weight blend: `0.60 × excess(7-day rain) + 0.25 × excess(30-day rain) +
0.15 × excess(1-day rain)`, multiplied by `0.55 + 0.45 × soil-moisture percentile`. Excess is 0 at
the city's own 2000-2023 median and 1 at its wettest day. Bands are LOW under 0.55, MEDIUM 0.55 to
0.80, HIGH at 0.80 and above. `model_probability` is a separate RandomForest over ten percentile
and calendar features; it does not feed the index. Both backtests ship in `/api/model` and
`/api/screen`, including the single-feature baselines that show how little the forest adds over one
rain percentile.

### History and season

`/api/history` reads `data/processed/flood_index_series.csv.gz` (one row per city and day,
2000-2023) and returns `{date, index, level, documented_event_day}` per day. With no parameters it
returns Mumbai, 90 days ending on 2014-07-31, its wettest day in the record. Any city key
(`Chennai`) or label (`Chennai, Tamil Nadu`) works, and `end` accepts any date inside the record.

`/api/season?month=7` returns, per city, the median, mean, 90th percentile and maximum index over
every day of that month across the 24 years, with `kind: "climatology"` and a note saying it is not
a forecast. December medians are 0.00-0.25 because it is dry; July medians are 0.23-0.75.

### Errors

Validation failures return `422` with `detail: "Invalid request data"` and field-level `errors`.
An unknown city or a date outside the record returns `404` with the reason. Location names are
trimmed before persistence and alert deduplication, and a batch with one invalid record writes
nothing.

## Persistence

SQLAlchemy with SQLite by default at `backend/data/climatesense.db`; set `DATABASE_URL` to move it.
Startup creates missing `predictions` and `alerts` tables and never drops existing data. Free hosts
reset the file when the instance restarts, which is fine because every score is recomputed from
live weather or the bundled record.

## Tests

```bash
pytest                      # from the repository root, via pytest.ini
python -m pytest            # or from this directory
```

The suite covers the contracts above: the index bounds and weights, the score and replay routes,
the model card and its baselines, history windows and rejections, the season climatology, the GIS
layer's coordinates, the alert rules, prediction validation and CORS.
