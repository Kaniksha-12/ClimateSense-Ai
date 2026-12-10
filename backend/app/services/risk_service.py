"""Real-data flood-stress index for the dashboard's city list."""

from __future__ import annotations

from typing import Any

from app.services.stress_service import METHOD, all_cities
from app.services.weather_service import get_observations


def score_cities() -> dict[str, Any]:
    """Blend live weather with the real-data flood-stress index for every tracked city."""
    weather = get_observations()
    observations = weather["observations"]
    stress = all_cities()
    by_location = {item["location"]: item for item in stress["items"]}

    items = []
    for observation in observations:
        screen = by_location.get(observation["location"], {})
        items.append(
            {
                "location": observation["location"],
                "latitude": observation["latitude"],
                "longitude": observation["longitude"],
                "risk_type": "flood",
                "risk_score": float(screen.get("index", 0.0)),
                "risk_level": screen.get("level", "LOW"),
                "stress_index": float(screen.get("index", 0.0)),
                "stress_level": screen.get("level", "LOW"),
                "model_probability": screen.get("model_probability"),
                "data_as_of": screen.get("as_of"),
                "observed_at": observation.get("observed_at"),
                "weather": {
                    "rainfall": observation["rainfall"],
                    "temperature": observation["temperature"],
                    "humidity": observation["humidity"],
                    "pressure": observation["pressure"],
                    "wind_speed": observation["wind_speed"],
                },
                "components": screen.get("components", {}),
            }
        )

    items.sort(key=lambda item: item["risk_score"], reverse=True)
    return {
        "demo": False,
        "source": (
            "Live weather from Open-Meteo; flood-stress index from NASA POWER rainfall and soil "
            "moisture ranked against each city's 2000-2023 record. " + METHOD
        ),
        "items": items,
    }
