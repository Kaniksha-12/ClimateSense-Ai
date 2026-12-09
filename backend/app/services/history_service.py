"""Historical series: the bundled NASA POWER Delhi year, scored by the trained model."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import pandas as pd

from app.services.model_service import score_rows
from app.services.weather_service import PROCESSED_DATASET


@lru_cache(maxsize=1)
def _scored_history() -> list[dict[str, Any]]:
    frame = pd.read_csv(PROCESSED_DATASET)
    rows = [
        {
            "location": "Delhi",
            "rainfall": float(record["rainfall_mm"]),
            "temperature": float(record["temperature_c"]),
            "humidity": float(record["relative_humidity_pct"]),
            "pressure": float(record["surface_pressure_kpa"]),
            "wind_speed": float(record["wind_speed_m_s"]),
        }
        for record in frame.to_dict("records")
    ]
    results = score_rows(rows)
    return [
        {
            "date": str(frame.iloc[index]["date"]),
            "rainfall": round(rows[index]["rainfall"], 2),
            "temperature": round(rows[index]["temperature"], 2),
            "humidity": round(rows[index]["humidity"], 2),
            "wind_speed": round(rows[index]["wind_speed"], 2),
            "pressure": round(rows[index]["pressure"], 2),
            "risk_score": round(float(result.get("risk_score", 0.0)), 4),
            "risk_level": result.get("risk_category", "LOW"),
        }
        for index, result in enumerate(results)
    ]


def get_history(days: int = 120) -> dict[str, Any]:
    items = _scored_history()[-days:]
    return {
        "location": "Delhi",
        "demo": False,
        "source": "NASA POWER daily weather for Delhi, 2024, scored by the trained flood-risk model.",
        "items": items,
    }
