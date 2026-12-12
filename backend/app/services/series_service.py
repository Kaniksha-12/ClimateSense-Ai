"""The bundled 2000-2023 record: per-city index history and month climatology.

Everything here reads ``data/processed/flood_index_series.csv.gz``: one row per
city and day with the flood-stress index and the India Flood Inventory v3 label.
It is history, so every number is a fact about a day that already happened.
Nothing in this module is a forecast.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import pandas as pd

from app.services.stress_service import CITIES, SERIES_PATH, _level, reference

DEFAULT_WINDOW_DAYS = 90
MONTH_NAMES = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

SOURCE = (
    "Bundled NASA POWER daily record, 2000-2023, scored with the flood-stress index; "
    "flood days labelled from the India Flood Inventory v3."
)


def resolve_city(city: str) -> str:
    """Accept either the short key ("Mumbai") or the full label ("Mumbai, Maharashtra")."""
    wanted = city.strip().lower()
    for key, spec in CITIES.items():
        if wanted in {key.lower(), spec["label"].lower()}:
            return key
    raise ValueError(f"Unknown city: {city}. Known cities: {', '.join(CITIES)}")


@lru_cache(maxsize=1)
def _series() -> pd.DataFrame:
    frame = pd.read_csv(SERIES_PATH, dtype={"date": str})
    frame["index"] = frame["index"].astype(float)
    frame["label"] = frame["label"].astype(int)
    return frame


@lru_cache(maxsize=len(CITIES))
def _city_frame(city_key: str) -> pd.DataFrame:
    frame = _series()
    return frame[frame["city"] == city_key].reset_index(drop=True)


def history(city: str, days: int = DEFAULT_WINDOW_DAYS, end: str | None = None) -> dict[str, Any]:
    """A window of the real index series for one city, with documented flood days marked.

    The default window is the ``days`` days ending on that city's wettest day in the
    record, which is the day the index was built to make loud.
    """
    key = resolve_city(city)
    frame = _city_frame(key)
    record = reference()["cities"][key]
    wettest_day = record["record_date"]
    end_date = end or wettest_day

    if end_date < frame["date"].iloc[0] or end_date > frame["date"].iloc[-1]:
        raise ValueError(
            f"No record for {end_date}: the bundled history covers "
            f"{frame['date'].iloc[0]} to {frame['date'].iloc[-1]}."
        )

    window = frame[frame["date"] <= end_date].tail(days)
    items = [
        {
            "date": row["date"],
            "index": round(float(row["index"]), 4),
            "level": _level(float(row["index"])),
            "documented_event_day": bool(row["label"]),
        }
        for row in window.to_dict("records")
    ]
    event_items = [item for item in items if item["documented_event_day"]]

    return {
        "city": key,
        "location": CITIES[key]["label"],
        "window": {
            "start": items[0]["date"] if items else None,
            "end": items[-1]["date"] if items else None,
            "days": len(items),
        },
        "default_window": {"days": DEFAULT_WINDOW_DAYS, "ends_on": wettest_day},
        "record": {
            "wettest_day": wettest_day,
            "wettest_index": record["record_index"],
            "wettest_month": record["wettest_month"],
            "mean_index_wettest_month": record["mean_index_wettest_month"],
        },
        "event_days": len(event_items),
        "event_days_marked": [item["date"] for item in event_items],
        "max_index": max((item["index"] for item in items), default=None),
        "mean_index": round(sum(item["index"] for item in items) / len(items), 4) if items else None,
        "source": SOURCE,
        "items": items,
    }


@lru_cache(maxsize=12)
def _season(month: int) -> dict[str, Any]:
    frame = _series()
    month_frame = frame[frame["date"].str[5:7] == f"{month:02d}"]
    items = []
    for key, spec in CITIES.items():
        rows = month_frame[month_frame["city"] == key]
        if rows.empty:  # pragma: no cover - every month is present for every city
            continue
        index = rows["index"]
        median = float(index.median())
        items.append(
            {
                "city": key,
                "location": spec["label"],
                "median_index": round(median, 4),
                "mean_index": round(float(index.mean()), 4),
                "p90_index": round(float(index.quantile(0.9)), 4),
                "max_index": round(float(index.max()), 4),
                "level": _level(median),
                "days": int(len(index)),
                "wettest_month": reference()["cities"][key]["wettest_month"],
            }
        )
    items.sort(key=lambda item: item["median_index"], reverse=True)
    return {
        "month": month,
        "month_name": MONTH_NAMES[month - 1],
        "kind": "climatology",
        "note": (
            f"The median flood-stress index over every {MONTH_NAMES[month - 1]} day in the "
            "2000-2023 record, per city. This is what a typical day in that month looked like. "
            "It is not a forecast and it is not today's weather."
        ),
        "source": SOURCE,
        "items": items,
    }


def season(month: int) -> dict[str, Any]:
    if not 1 <= month <= 12:
        raise ValueError(f"Month must be 1-12, got {month}.")
    return _season(month)


def wettest_months() -> dict[str, int]:
    return {key: spec["wettest_month"] for key, spec in reference()["cities"].items()}
