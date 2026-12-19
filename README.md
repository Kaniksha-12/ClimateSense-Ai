# ClimateSense AI

Flood-stress scores for nine Indian cities, each measured against its own 24 years of weather.

![ClimateSense AI dashboard](docs/dashboard.jpg)

## 🚩 The problem

Flooding is not just heavy rain. It is heavy rain on ground that is already full. Most dashboards show a rainfall number and leave the reader to guess what it means for a city.

## 💡 What it does

Every city is scored against its own record, never against another city. The index blends excess rain over 1, 7 and 30 days with how saturated the soil is, because the same rain on wet ground is the version that floods. The result falls into LOW, MEDIUM or HIGH.

The dashboard shows the score on a map and a city grid, replays days that actually flooded, and prints the backtest next to the claim.

## 🌟 What is in it

- Nine cities, each ranked against its own 2000-2023 record.
- A flood-stress index with fixed weights, no fitting: 0.60 seven-day rain, 0.25 thirty-day, 0.15 one-day, scaled by root-zone soil moisture.
- A separate RandomForest that estimates the chance a day is a documented flood day. It sits beside the index and does not feed it.
- A map, a city grid, a replay of real dates, and a "typical July" view so a dry December does not look broken.
- The backtest on screen: 78,894 city-days, 1,151 documented flood days.
- A form that scores your own rain numbers for one city.

## 🧠 How it is built

FastAPI and a React + Vite dashboard, served by one process. NASA POWER daily data for 2000-2023, Open-Meteo for current conditions, and the India Flood Inventory v3 for the flood-day labels.

## 🛠 Run it

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

```bash
cd frontend
npm ci
npm run dev
```

`pytest` from the repository root runs the backend suite. `cd frontend && npm test` runs the request-layer tests.

## 🚧 What it is not

- Not a forecast. Every number describes a day that already happened, or today's observation.
- No river data. GloFAS discharge needs a free Copernicus account, and reservoir releases, drainage and embankments are not modelled at all.
- A screen, not a hydraulic model. It says where rain and ground are stacked badly.
- The forest is a modest gain: ROC-AUC 0.822 on 2019-2023, and at its threshold it flags 1,039 test days with precision 0.108. Most of its loud days are false alarms.
- Not deployed. `render.yaml` is ready for a free Render service; there is no public URL.
