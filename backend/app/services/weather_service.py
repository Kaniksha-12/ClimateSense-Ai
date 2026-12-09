"""Live weather observations with a cached fallback to the bundled NASA POWER history."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

import httpx
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
PROCESSED_DATASET = REPO_ROOT / "data" / "processed" / "delhi_climate_daily_processed.csv"

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_TTL_SECONDS = 600

CITIES: list[dict[str, Any]] = [
    {"name": "Mumbai, Maharashtra", "latitude": 19.076, "longitude": 72.8777},
    {"name": "Chennai, Tamil Nadu", "latitude": 13.0827, "longitude": 80.2707},
    {"name": "Jaipur, Rajasthan", "latitude": 26.9124, "longitude": 75.7873},
    {"name": "Bengaluru, Karnataka", "latitude": 12.9716, "longitude": 77.5946},
    {"name": "Delhi, NCT of Delhi", "latitude": 28.6139, "longitude": 77.209},
    {"name": "Ahmedabad, Gujarat", "latitude": 23.0225, "longitude": 72.5714},
    {"name": "Kolkata, West Bengal", "latitude": 22.5726, "longitude": 88.3639},
    {"name": "Hyderabad, Telangana", "latitude": 17.385, "longitude": 78.4867},
    {"name": "Guwahati, Assam", "latitude": 26.1445, "longitude": 91.7362},
]

_cache: dict[str, Any] = {"fetched_at": 0.0, "payload": None}


def _fallback_observations() -> dict[str, Any]:
    """Use the newest row of the bundled NASA POWER Delhi history when live weather is unreachable."""
    frame = pd.read_csv(PROCESSED_DATASET)
    row = frame.iloc[-1]
    observations = [
        {
            "location": city["name"],
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "rainfall": float(row["rainfall_mm"]),
            "temperature": float(row["temperature_c"]),
            "humidity": float(row["relative_humidity_pct"]),
            "pressure": float(row["surface_pressure_kpa"]),
            "wind_speed": float(row["wind_speed_m_s"]),
            "observed_at": f"{row['date']}T00:00:00Z",
        }
        for city in CITIES
    ]
    return {
        "demo": False,
        "source": (
            "Live weather unavailable; showing the latest NASA POWER 2024 observation "
            f"({row['date']}) for every city."
        ),
        "observations": observations,
    }


def _fetch_live() -> dict[str, Any]:
    params = {
        "latitude": ",".join(str(city["latitude"]) for city in CITIES),
        "longitude": ",".join(str(city["longitude"]) for city in CITIES),
        "current": "temperature_2m,relative_humidity_2m,precipitation,surface_pressure,wind_speed_10m",
        "daily": "precipitation_sum",
        "timezone": "auto",
        "forecast_days": 1,
    }
    response = httpx.get(OPEN_METEO_URL, params=params, timeout=8.0)
    response.raise_for_status()
    payload = response.json()
    entries = payload if isinstance(payload, list) else [payload]
    if len(entries) != len(CITIES):
        raise ValueError("Open-Meteo returned an unexpected number of locations.")

    observations = []
    for city, entry in zip(CITIES, entries):
        current = entry.get("current") or {}
        daily_rain = ((entry.get("daily") or {}).get("precipitation_sum") or [None])[0]
        rainfall = daily_rain if daily_rain is not None else current.get("precipitation", 0.0)
        observations.append(
            {
                "location": city["name"],
                "latitude": city["latitude"],
                "longitude": city["longitude"],
                "rainfall": float(rainfall or 0.0),
                "temperature": float(current["temperature_2m"]),
                "humidity": float(current["relative_humidity_2m"]),
                "pressure": float(current["surface_pressure"]) / 10.0,  # hPa -> kPa
                "wind_speed": float(current["wind_speed_10m"]) / 3.6,  # km/h -> m/s
                "observed_at": current.get("time"),
            }
        )
    return {
        "demo": False,
        "source": "Live weather from Open-Meteo (current conditions, today's rainfall total).",
        "observations": observations,
    }


def get_observations(force: bool = False) -> dict[str, Any]:
    """Return per-city weather observations, cached for CACHE_TTL_SECONDS."""
    now = time.time()
    if not force and _cache["payload"] is not None and now - _cache["fetched_at"] < CACHE_TTL_SECONDS:
        return _cache["payload"]
    if os.getenv("CLIMATESENSE_OFFLINE") == "1":
        payload = _fallback_observations()
        _cache.update({"fetched_at": now, "payload": payload})
        return payload
    try:
        payload = _fetch_live()
    except Exception:
        payload = _fallback_observations()
    _cache.update({"fetched_at": now, "payload": payload})
    return payload
