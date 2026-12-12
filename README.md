# ClimateSense AI

A flood-stress dashboard for nine Indian cities. It scores each city against its own 24 years of
rainfall and soil moisture, shows the number as a map and a city grid, replays days that actually
flooded, and prints the backtest next to every claim it makes.

**Not deployed yet.** There is no public URL. `render.yaml` is ready for a free Render web service
and nothing has been pushed to it.

![ClimateSense AI dashboard](docs/dashboard.jpg)

## What the number is

Two separate numbers per city, and they are not interchangeable.

**1. The flood-stress index** is the headline figure. It is a fixed-weight blend, no fitting:

- **Rain signal** = 0.60 × 7-day rain + 0.25 × 30-day rain + 0.15 × 1-day rain, where each term is
  *excess*: 0 at the city's own 2000-2023 median, 1 at its wettest day on record, and the 0-0.5
  half of the percentile range is clipped to 0 so a dry day cannot earn stress.
- **Soil modulation** = 0.55 + 0.45 × root-zone soil-moisture percentile, because the same rain on
  saturated ground is the version that floods.
- **Index** = rain signal × soil modulation. Bands: LOW under 0.55, MEDIUM 0.55 to 0.80, HIGH at
  0.80 and above.

Every input is ranked against that city's own record, so Mumbai is never compared with Jaipur.

**2. `model_probability`** is a separate RandomForest that predicts the chance a day is a documented
flood day. It does not feed the index; it sits next to it. Ten features (the six percentiles plus
month and day-of-year sine and cosine), trained on 2000-2018 and tested on 2019-2023.

## What the backtest actually says

Index, over all 78,894 city-days in 2000-2023 with 1,151 documented flood days:

| | flood days | ordinary days |
| --- | --- | --- |
| mean index | 0.641 | 0.225 |
| share at MEDIUM or above (0.55) | 68.8% | 16.4% |
| share at HIGH (0.80) | 34.5% | — |

RandomForest, on the years it never saw (2019-2023, 16,434 city-days, 285 flood days, 1.73% base
rate):

| | ROC-AUC | PR-AUC |
| --- | --- | --- |
| RandomForest | 0.822 | 0.092 |
| logistic regression, same features | 0.767 | 0.170 |
| 7-day rain percentile alone | 0.756 | 0.101 |
| 3-day rain percentile alone | 0.751 | 0.101 |
| root-zone soil-moisture percentile alone | 0.690 | 0.045 |

At its operating threshold (0.2898, the 95th percentile of training scores) the forest flags 1,039
of 16,434 test days with precision 0.108 and recall 0.393. Most of its loud days were false
alarms, and one rain percentile on its own is close behind it: this is a modest gain over a
threshold, not a forecast. Per-city ROC-AUC ranges from 0.699 (Bengaluru) to 0.908 (Chennai);
Delhi and Kolkata have too few labelled test days to score at all, so the page prints no number
for them.

Run `python data/scripts/build_baselines.py` to regenerate the single-feature numbers.

## What it is not

- **Not a forecast.** Every number describes a day that already happened, or today's observation.
- **No river data.** GloFAS discharge would need a free Copernicus CDS account; reservoir releases,
  drainage capacity and embankment condition are not modelled at all.
- **A screen, not a hydraulic model.** It says where the rain and the ground are stacked badly.
- **The chance figure is small on purpose.** A 1.7% base rate means a good day still reads low.

## Endpoints

| Method | Path | What it returns |
| --- | --- | --- |
| `GET` | `/api/health` | `{"status":"ok"}`. `/health` is the same thing, for host health checks. |
| `GET` | `/api/conditions` | Current conditions for Delhi from Open-Meteo, with its source string |
| `GET` | `/api/risks` | All nine cities: index, level, live weather, `model_probability`, data date |
| `GET` | `/api/predictions` | The same nine scores in the older prediction shape (adds coordinates) |
| `POST` | `/api/predictions` | Validate and persist prediction records to SQLite; HIGH creates an alert |
| `GET` | `/api/gis` | GeoJSON FeatureCollection of the nine cities, each at its own coordinate, coloured by level |
| `GET` | `/api/alerts` | Active alerts, raised when a city scores HIGH on the latest observation |
| `GET` | `/api/screen` | The full screen: method, weights, bands, backtest, per-city record and today's items |
| `POST` | `/api/screen/score` | Score your own rain for one city: `{city, rainfall_1d, rainfall_7d}` |
| `GET` | `/api/screen/replay?date=` | Every city's index on a real date from the bundled record, event days marked |
| `GET` | `/api/history?city=&days=&end=` | The real 2000-2023 index series for any city and end date, default the 90 days to its wettest day, documented flood days marked |
| `GET` | `/api/season?month=` | Month climatology: median index over every day of that month, 2000-2023. Labelled as a climatology, not a forecast |
| `GET` | `/api/model` | The RandomForest behind `model_probability`: features, threshold, backtest, per-city scores, single-feature baselines, limits |

Validation errors return `422` with `detail` and field-level `errors`. CORS origins are explicit
(`CORS_ORIGINS`, comma-separated) and wildcards are rejected.

## Data sources

- **NASA POWER** daily point API, 2000-2023, for nine cities: rainfall (`PRECTOTCORR`), root-zone
  and profile soil moisture (`GWETROOT`, `GWETPROF`), temperature (`T2M`), humidity (`RH2M`), wind
  (`WS2M`). <https://power.larc.nasa.gov/>
- **Open-Meteo** forecast API for current conditions, no key required. <https://open-meteo.com/>
- **India Flood Inventory v3**, Saharia et al., IIT Delhi HydroSense Lab, Zenodo:
  <https://doi.org/10.5281/zenodo.11275211> (v3, May 2024; all versions
  <https://doi.org/10.5281/zenodo.4742142>). A day is labelled positive when it falls within 0-2
  days of a documented flood-event start for that city's district.

## Repository layout

| Path | Role |
| --- | --- |
| `backend/` | FastAPI app: routes, services, SQLite persistence, tests |
| `frontend/` | React + Vite dashboard, with the built `dist/` committed so one process serves everything |
| `data/` | Raw NASA POWER city files, the flood inventory, processed index series, metrics and baselines, build scripts |
| `models/` | `flood_screen_real.joblib`, the RandomForest bundle |
| `legacy/` | The original Delhi 2024 pipeline, kept for the record and imported by nothing |
| `docs/` | Screenshots |

## Run locally

Python 3.10+ and Node.js 20+.

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload

# frontend, second terminal
cd frontend
npm ci
npm run dev
```

Open the Vite URL (default `http://localhost:5173`); `/api` is proxied to FastAPI on port 8000.
Set `CLIMATESENSE_OFFLINE=1` to skip the live calls and use the bundled NASA POWER record.

## Tests and build

```bash
pytest                    # from the repository root: the backend suite
cd frontend && npm test   # request-layer tests
cd frontend && npm run build
```

`npm run build` writes `frontend/dist/`, which the API serves at `/` when present, so one process
serves the whole app.

## Deploy

`render.yaml` describes one free Render web service: it installs `backend/requirements.txt`, runs
`uvicorn` from `backend/`, serves the committed `frontend/dist/`, and health-checks `/api/health`.
No secrets or environment variables are required. Free hosting sleeps after inactivity, so the
first request can take ~30 seconds, and SQLite persistence resets when the instance restarts.

## Scroll journey and photo credits

The dashboard opens with a scroll-driven sequence: Delhi scene, camera pull-back to a tilted map of
India, a fly-to over Mumbai, a fog wipe, the Mumbai scene, then back out to the map. Scroll up and
it plays in reverse. The India outline in `frontend/src/data/indiaMap.js` is a simplified public
state-boundary dataset, and the map in the GIS section projects each city's own GeoJSON coordinate
onto it.

Photographs are real, not generated:

- Delhi skyline at dusk, Wikimedia Commons (`New_Delhi_skyline_at_dusk.jpg`)
- Mumbai sunset with the Taj Mahal Palace and Gateway of India, Wikimedia Commons
  (`Lascar_Sunset_at_Mumbai_-_Taj_Mahal_Palace_and_Tower_and_the_Gateway_of_India_(4558833556).jpg`)
- Moraine Lake hero and coast cards, Unsplash

If this goes public, swap in your own photos or check each licence first.
