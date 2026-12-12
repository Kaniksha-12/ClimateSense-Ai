# ClimateSense AI Dashboard

React + Vite dashboard for the flood-stress API. It reads health, conditions, risks, alerts, the GIS layer, the screen, the index history and the month climatology from FastAPI through the Vite `/api` proxy. Every number on the page comes from a response: the city grid and the map both draw `/api/gis` and `/api/risks`, the trend card draws `/api/history`, and the Today / Typical July toggle switches the grid between today's index and `/api/season?month=7`.

The map is an SVG India outline with the nine cities projected from their own GeoJSON coordinates (equirectangular, 33 px per degree, fitted to the outline's anchors) and coloured by level, with a legend. It is checked at 1280px and at 390px wide.

## Run

```bash
npm install
npm run dev
```

Start the backend separately on `http://127.0.0.1:8000`. Vite serves the dashboard at `http://localhost:5173` and forwards `/api` requests to FastAPI. Override the development proxy with `VITE_BACKEND_URL` if FastAPI uses another local URL.

The centralized API service uses an empty `VITE_API_BASE_URL` by default, so browser requests remain relative `/api/...` and work with the Vite proxy. For a production build, set the API origin at build time, for example:

```bash
VITE_API_BASE_URL=https://api.example npm run build
```

The output is written to `dist/`; `npm run preview` serves the built frontend locally. Do not place secrets in Vite variables because they are embedded in client-side assets.

## Reliability checks

API requests time out after 10 seconds, including response-body reads, so a stalled backend shows the existing error and Retry state instead of loading indefinitely. Requests are cancelled when a resource unmounts or its retry starts. There is no automatic polling or retry loop.

Run `npm test` (Node.js 18 or newer) for request timeout/cancellation and HTTP/JSON error regression checks. Run `npm run build` for the production build.
