# legacy/

The first build of ClimateSense AI, kept for the record and not run by anything.

This directory holds the original four-member pipeline: `src/` (the Delhi 2024
cleaning, feature and training library plus its CLI), `tests/` (that pipeline's
tests), `reports/` (its evaluation JSON, figures and data-quality notes),
`gis/` (a standalone GIS script and the GeoJSON it wrote), `data/demo/` (the 240
synthetic rows the first model was trained on) and `data/delhi_climate_daily_processed.csv`
(the 366 Delhi days it scored), along with the root `requirements.txt` that
installed the plotting stack those scripts needed. It is kept because the
project's history is worth being able to read: that pipeline produced the
demo-grade model whose synthetic labels the current dashboard deliberately no
longer shows, and its reports are the evidence for why. Nothing in `backend/` or
`frontend/` imports from here, so it can be deleted at any point without
changing a single number the API returns.
