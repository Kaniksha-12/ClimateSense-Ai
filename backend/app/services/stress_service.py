"""Real-data flood-stress screen.

Two honest numbers per city, both from open data only:

1. ``index`` - a transparent, fixed-weight blend of rainfall and soil-moisture
   percentiles, each ranked against that city's own 2000-2023 NASA POWER record.
   No fitting; the weights ship in the API response and on the page.
2. ``model_probability`` - a RandomForest trained on real labels from the India
   Flood Inventory v3 (documented flood-event days, 2000-2023). Its backtest
   numbers ship with the bundle and are shown next to the score.

River discharge (GloFAS) is not included: that needs a Copernicus account.
"""

from __future__ import annotations

import csv
import json
import math
import os
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import httpx
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
CDF_PATH = REPO_ROOT / "data" / "processed" / "power_cdf.json"
BUNDLE_PATH = REPO_ROOT / "models" / "flood_screen_real.joblib"
METRICS_PATH = REPO_ROOT / "data" / "processed" / "flood_screen_metrics.json"
BASELINES_PATH = REPO_ROOT / "data" / "processed" / "flood_screen_baselines.json"
REFERENCE_PATH = REPO_ROOT / "data" / "processed" / "flood_reference.json"
SERIES_PATH = REPO_ROOT / "data" / "processed" / "flood_index_series.csv.gz"
RAW_POWER_DIR = REPO_ROOT / "data" / "raw" / "power"

POWER_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
POWER_PARAMS = "PRECTOTCORR,GWETROOT,GWETPROF,T2M,RH2M,WS2M"
HISTORY_DAYS = 45
CACHE_TTL_SECONDS = 6 * 3600
FILL = -999.0

CITIES: dict[str, dict[str, Any]] = {
    "Mumbai": {"label": "Mumbai, Maharashtra", "latitude": 19.076, "longitude": 72.8777},
    "Chennai": {"label": "Chennai, Tamil Nadu", "latitude": 13.0827, "longitude": 80.2707},
    "Jaipur": {"label": "Jaipur, Rajasthan", "latitude": 26.9124, "longitude": 75.7873},
    "Bengaluru": {"label": "Bengaluru, Karnataka", "latitude": 12.9716, "longitude": 77.5946},
    "Delhi": {"label": "Delhi, NCT of Delhi", "latitude": 28.6139, "longitude": 77.209},
    "Ahmedabad": {"label": "Ahmedabad, Gujarat", "latitude": 23.0225, "longitude": 72.5714},
    "Kolkata": {"label": "Kolkata, West Bengal", "latitude": 22.5726, "longitude": 88.3639},
    "Hyderabad": {"label": "Hyderabad, Telangana", "latitude": 17.385, "longitude": 78.4867},
    "Guwahati": {"label": "Guwahati, Assam", "latitude": 26.1445, "longitude": 91.7362},
}
LABEL_TO_KEY = {spec["label"]: key for key, spec in CITIES.items()}

WEIGHTS = {"rain_7": 0.60, "rain_30": 0.25, "rain_1": 0.15, "soil_modulation": 0.45}

METHOD = (
    "Flood-stress index = rain signal x soil modulation. Rain signal: 7-day rainfall (60%), "
    "30-day rainfall (25%), 1-day rainfall (15%), each scored as how far it sits above that "
    "city's own median for 2000-2023 (0 at the median, 1 at the wettest day on record). Soil "
    "modulation: 55% + 45% x root-zone soil-moisture percentile, so saturated ground amplifies "
    "the same rain. Open rainfall and soil-moisture data only; a stress screen, not a hydraulic forecast."
)

_cdf: dict[str, Any] | None = None
_bundle: dict[str, Any] | None = None
_metrics: dict[str, Any] | None = None
_recent_cache: dict[str, dict[str, Any]] = {}


def _load_cdf() -> dict[str, Any]:
    global _cdf
    if _cdf is None:
        _cdf = json.loads(CDF_PATH.read_text())
    return _cdf


def _load_bundle() -> dict[str, Any] | None:
    global _bundle
    if _bundle is None:
        try:
            import joblib

            _bundle = joblib.load(BUNDLE_PATH)
        except Exception:  # pragma: no cover - bundle is optional at runtime
            _bundle = {"unavailable": True}
    return _bundle


def backtest() -> dict[str, Any]:
    global _metrics
    if _metrics is None:
        _metrics = json.loads(METRICS_PATH.read_text())
    return _metrics


def baselines() -> dict[str, Any]:
    """Single-feature baselines measured on the same 2019-2023 test years."""
    return json.loads(BASELINES_PATH.read_text())


def model_card() -> dict[str, Any]:
    """What the RandomForest is, what it scored, and what it is not.

    The bundle behind ``model_probability`` is described here and nowhere else.
    The flood-stress index is a fixed-weight blend of percentiles and does not
    call this model, so the two numbers on the page come from different places.
    """
    metrics = backtest()
    single = baselines()
    bundle = _load_bundle() or {}
    forest = metrics["metrics"]["random_forest"]
    return {
        "model_name": "RandomForestClassifier",
        "used_for": (
            "model_probability, the separate event-day probability shown next to each city. "
            "The flood-stress index does not use this model."
        ),
        "bundle": "models/flood_screen_real.joblib",
        "trained_at": metrics["trained_at"],
        "features": metrics["features"],
        "label_definition": metrics["label_definition"],
        "train_years": metrics["train_years"],
        "test_years": metrics["test_years"],
        "rows_train": metrics["rows_train"],
        "rows_test": metrics["rows_test"],
        "event_days_train": metrics["event_days_train"],
        "event_days_test": metrics["event_days_test"],
        "operating_threshold": float(bundle.get("threshold_high", metrics["threshold_high"])),
        "threshold_definition": (
            "The score at the 95th percentile of the training years, chosen before looking at "
            "the test years."
        ),
        "backtest": metrics["metrics"],
        "per_city": metrics["per_city"],
        "index_backtest": metrics["index_backtest"],
        "single_feature_baselines": single["features"],
        "single_feature_method": single["method"],
        "base_rate": forest["base_rate"],
        "sources": metrics["sources"],
        "limits": [
            "Precision at the operating threshold is 0.11: most flagged days were false alarms.",
            "Rainfall alone reaches a similar ROC-AUC and a higher PR-AUC, so the forest is a "
            "modest gain over one rain threshold, not a large one.",
            "River discharge, reservoir releases and drainage capacity are not inputs.",
            "Delhi and Kolkata have too few labelled test days to score per city.",
        ],
    }


_series = None


def reference() -> dict[str, Any]:
    """Per-city record index and the documented event days used for replays."""
    return json.loads(REFERENCE_PATH.read_text())


def replay(day: str) -> dict[str, Any]:
    """Score every city on a real historical date from the bundled 2000-2023 record."""
    import pandas as pd

    global _series
    if _series is None:
        _series = pd.read_csv(SERIES_PATH, dtype={"date": str})
    rows = _series[_series["date"] == day]
    if rows.empty:
        raise ValueError(f"No record for {day} (the bundled history covers 2000-2023)")
    items = []
    for _, row in rows.iterrows():
        city = str(row["city"])
        items.append(
            {
                "city": city,
                "location": CITIES.get(city, {}).get("label", city),
                "index": round(float(row["index"]), 4),
                "level": _level(float(row["index"])),
                "documented_event_day": bool(int(row["label"])),
            }
        )
    items.sort(key=lambda item: item["index"], reverse=True)
    return {"date": day, "items": items, "source": "Bundled NASA POWER 2000-2023 record"}


def percentile(city_key: str, variable: str, value: float | None) -> float:
    """Rank a value against the city's 2000-2023 distribution (0..1)."""
    if value is None:
        return 0.5
    entry = _load_cdf()["cities"][city_key][variable]
    edges = np.asarray(entry["edges"], dtype=float)
    cumulative = np.asarray(entry["cdf"], dtype=float)
    if value <= edges[0]:
        return float(cumulative[0] * 0.5)
    if value >= edges[-1]:
        return float((cumulative[-1] + 1.0) / 2.0)
    index = int(np.searchsorted(edges, value))
    lower_cdf = float(cumulative[index - 1]) if index > 0 else 0.0
    lower_edge = float(edges[index - 1]) if index > 0 else float(edges[0])
    upper_cdf = float(cumulative[min(index, len(cumulative) - 1)])
    upper_edge = float(edges[min(index, len(edges) - 1)])
    if upper_edge <= lower_edge:
        return float((lower_cdf + upper_cdf) / 2.0)
    share = (value - lower_edge) / (upper_edge - lower_edge)
    return float(lower_cdf + share * (upper_cdf - lower_cdf))


def excess(value: float) -> float:
    """0 at the city's median, 1 at its wettest record: the flood-relevant part of the percentile."""
    return float(min(1.0, max(0.0, (value - 0.5) / 0.5)))


def _fetch_power(city_key: str) -> dict[str, Any]:
    spec = CITIES[city_key]
    today = date.today()
    params = {
        "parameters": POWER_PARAMS,
        "community": "AG",
        "longitude": spec["longitude"],
        "latitude": spec["latitude"],
        "start": (today - timedelta(days=HISTORY_DAYS)).strftime("%Y%m%d"),
        "end": (today - timedelta(days=1)).strftime("%Y%m%d"),
        "format": "JSON",
    }
    response = httpx.get(POWER_URL, params=params, timeout=12.0)
    response.raise_for_status()
    parameter = response.json()["properties"]["parameter"]
    rows = []
    for stamp in sorted(parameter["PRECTOTCORR"]):
        rows.append(
            {
                "date": f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:]}",
                "rain": parameter["PRECTOTCORR"].get(stamp),
                "gwetroot": parameter.get("GWETROOT", {}).get(stamp),
                "gwetprof": parameter.get("GWETPROF", {}).get(stamp),
                "t2m": parameter.get("T2M", {}).get(stamp),
            }
        )
    return {"rows": rows, "live": True, "source": "NASA POWER daily (live fetch)"}


def _local_power(city_key: str) -> dict[str, Any]:
    """Fallback: the bundled 2000-2023 POWER record for this city."""
    path = RAW_POWER_DIR / f"{city_key.lower()}.csv"
    with path.open() as handle:
        rows = list(csv.DictReader(handle))[-HISTORY_DAYS:]
    parsed = []
    for row in rows:
        parsed.append(
            {
                "date": f"{row['date'][:4]}-{row['date'][4:6]}-{row['date'][6:]}",
                "rain": float(row["PRECTOTCORR"]),
                "gwetroot": float(row["GWETROOT"]),
                "gwetprof": float(row["GWETPROF"]),
                "t2m": float(row["T2M"]),
            }
        )
    return {
        "rows": parsed,
        "live": False,
        "source": "Bundled NASA POWER 2000-2023 record (live fetch unavailable)",
    }


def recent(city_key: str) -> dict[str, Any]:
    cached = _recent_cache.get(city_key)
    now = time.time()
    if cached and now - cached["fetched_at"] < CACHE_TTL_SECONDS:
        return cached["payload"]
    if os.getenv("CLIMATESENSE_OFFLINE") == "1":
        payload = _local_power(city_key)
        _recent_cache[city_key] = {"fetched_at": now, "payload": payload}
        return payload
    try:
        payload = _fetch_power(city_key)
    except Exception:
        payload = _local_power(city_key)
    _recent_cache[city_key] = {"fetched_at": now, "payload": payload}
    return payload


def _clean(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(number) or number <= FILL + 1:
        return None
    return number


def _last_valid(rows: list[dict[str, Any]], field: str) -> float | None:
    for row in reversed(rows):
        value = _clean(row.get(field))
        if value is not None:
            return value
    return None


def _level(index: float) -> str:
    if index >= 0.80:
        return "HIGH"
    if index >= 0.55:
        return "MEDIUM"
    return "LOW"


def _model_level(probability: float, threshold: float) -> str:
    if probability >= threshold:
        return "HIGH"
    if probability >= threshold * 0.35:
        return "MEDIUM"
    return "LOW"


def _compose(p_rain_1: float, p_rain_7: float, p_rain_30: float, p_soil: float) -> dict[str, float]:
    signal = (
        WEIGHTS["rain_7"] * excess(p_rain_7)
        + WEIGHTS["rain_30"] * excess(p_rain_30)
        + WEIGHTS["rain_1"] * excess(p_rain_1)
    )
    modulation = 1.0 - WEIGHTS["soil_modulation"] + WEIGHTS["soil_modulation"] * p_soil
    return {"rain_signal": signal, "soil_modulation": modulation, "index": signal * modulation}


def city_stress(city_key: str) -> dict[str, Any]:
    history = recent(city_key)
    # POWER publishes with a 1-2 day lag and fills unready days with -999;
    # drop those so the newest real observation drives the index.
    rows = [row for row in history["rows"] if _clean(row.get("rain")) is not None]
    rains = [float(row["rain"]) for row in rows]
    rain_1 = rains[-1]
    rain_3 = sum(rains[-3:])
    rain_7 = sum(rains[-7:])
    rain_30 = sum(rains[-30:])
    soil_root = _last_valid(rows, "gwetroot")
    soil_prof = _last_valid(rows, "gwetprof")
    as_of = rows[-1]["date"]

    p_rain_1 = percentile(city_key, "rain_1", rain_1)
    p_rain_3 = percentile(city_key, "rain_3", rain_3)
    p_rain_7 = percentile(city_key, "rain_7", rain_7)
    p_rain_30 = percentile(city_key, "rain_30", rain_30)
    p_soil = percentile(city_key, "gwetroot", soil_root)
    p_soil_prof = percentile(city_key, "gwetprof", soil_prof)

    parts = _compose(p_rain_1, p_rain_7, p_rain_30, p_soil)

    probability = None
    model_level = None
    bundle = _load_bundle() or {}
    threshold = float(bundle.get("threshold_high", 0.2875))
    if bundle and not bundle.get("unavailable"):
        day = date.fromisoformat(as_of)
        doy = day.timetuple().tm_yday
        vector = [
            p_rain_1,
            p_rain_3,
            p_rain_7,
            p_rain_30,
            p_soil,
            p_soil_prof,
            math.sin(2 * math.pi * day.month / 12),
            math.cos(2 * math.pi * day.month / 12),
            math.sin(2 * math.pi * doy / 365.25),
            math.cos(2 * math.pi * doy / 365.25),
        ]
        try:
            probability = float(bundle["model"].predict_proba(np.asarray([vector], dtype=float))[0][1])
            model_level = _model_level(probability, threshold)
        except Exception:  # pragma: no cover
            probability = None
            model_level = None

    return {
        "city": city_key,
        "location": CITIES[city_key]["label"],
        "latitude": CITIES[city_key]["latitude"],
        "longitude": CITIES[city_key]["longitude"],
        "index": round(parts["index"], 4),
        "level": _level(parts["index"]),
        "as_of": as_of,
        "live": bool(history["live"]),
        "history_source": history["source"],
        "components": {
            "rain_1_mm": round(rain_1, 1),
            "rain_1_percentile": round(p_rain_1, 3),
            "rain_3_mm": round(rain_3, 1),
            "rain_3_percentile": round(p_rain_3, 3),
            "rain_7_mm": round(rain_7, 1),
            "rain_7_percentile": round(p_rain_7, 3),
            "rain_30_mm": round(rain_30, 1),
            "rain_30_percentile": round(p_rain_30, 3),
            "soil_root_percentile": round(p_soil, 3),
            "soil_profile_percentile": round(p_soil_prof, 3),
            "rain_signal": round(parts["rain_signal"], 3),
            "soil_modulation": round(parts["soil_modulation"], 3),
        },
        "model_probability": round(probability, 4) if probability is not None else None,
        "model_level": model_level,
        "model_threshold": threshold,
    }


def all_cities() -> dict[str, Any]:
    items = [city_stress(key) for key in CITIES]
    items.sort(key=lambda item: item["index"], reverse=True)
    return {
        "method": METHOD,
        "weights": WEIGHTS,
        "index_bands": {"LOW": "<0.55", "MEDIUM": "0.55-0.80", "HIGH": ">=0.80"},
        "backtest": backtest(),
        "baselines": baselines()["features"],
        "source": (
            "NASA POWER daily reanalysis (rainfall, root-zone soil moisture) ranked against each city's "
            "2000-2023 record; the backtest labels come from the India Flood Inventory v3."
        ),
        "live": all(item["live"] for item in items),
        "reference": reference(),
        "items": items,
    }


def score_inputs(city_key: str, rain_1: float, rain_7: float) -> dict[str, Any]:
    """Score user-supplied rainfall for a city using its real climatology and current soil moisture."""
    base = city_stress(city_key)
    p_rain_1 = percentile(city_key, "rain_1", rain_1)
    p_rain_7 = percentile(city_key, "rain_7", rain_7)
    # Keep the city's live 30-day total but swap its last 7 days for the user's figure,
    # so a hypothetical wet week also carries the antecedent wetness it implies.
    live_30 = base["components"]["rain_30_mm"]
    live_7 = base["components"]["rain_7_mm"]
    rain_30 = max(rain_7, live_30 - live_7 + rain_7)
    p_rain_30 = percentile(city_key, "rain_30", rain_30)
    p_soil = base["components"]["soil_root_percentile"]
    parts = _compose(p_rain_1, p_rain_7, p_rain_30, p_soil)
    return {
        "city": city_key,
        "location": base["location"],
        "index": round(parts["index"], 4),
        "level": _level(parts["index"]),
        "components": {
            "rain_1_mm": round(rain_1, 1),
            "rain_1_percentile": round(p_rain_1, 3),
            "rain_7_mm": round(rain_7, 1),
            "rain_7_percentile": round(p_rain_7, 3),
            "rain_30_mm": round(rain_30, 1),
            "rain_30_percentile": round(p_rain_30, 3),
            "soil_root_percentile": round(p_soil, 3),
            "rain_signal": round(parts["rain_signal"], 3),
            "soil_modulation": round(parts["soil_modulation"], 3),
        },
        "soil_basis": (
            f"30-day total uses the city's live record with your 7-day figure in the last week; "
            f"root-zone soil moisture percentile as of {base['as_of']} ({base['history_source']})"
        ),
        "weights": WEIGHTS,
        "method": METHOD,
    }
