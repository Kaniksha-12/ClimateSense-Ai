"""Model-scored flood risk for the dashboard's city list."""

from __future__ import annotations

from typing import Any

from app.services.model_service import model_metadata, score_rows
from app.services.weather_service import get_observations


def score_cities() -> dict[str, Any]:
    """Score live conditions for every tracked city with the trained model."""
    weather = get_observations()
    observations = weather["observations"]
    scored = score_rows(observations)
    by_location = {result.get("location"): result for result in scored}
    metadata = model_metadata()

    items = []
    for observation in observations:
        result = by_location.get(observation["location"], {})
        items.append(
            {
                "location": observation["location"],
                "latitude": observation["latitude"],
                "longitude": observation["longitude"],
                "risk_type": metadata["risk_type"],
                "risk_score": round(float(result.get("risk_score", 0.0)), 4),
                "risk_level": result.get("risk_category", "LOW"),
                "observed_at": observation.get("observed_at"),
                "weather": {
                    "rainfall": observation["rainfall"],
                    "temperature": observation["temperature"],
                    "humidity": observation["humidity"],
                    "pressure": observation["pressure"],
                    "wind_speed": observation["wind_speed"],
                },
            }
        )

    items.sort(key=lambda item: item["risk_score"], reverse=True)
    return {
        "demo": False,
        "source": (
            f"{metadata['model_name']} flood-risk score from {weather['source']} "
            f"(trained on synthetic demo labels; thresholds {metadata['low_risk_threshold']:.2f}/{metadata['high_risk_threshold']:.2f})."
        ),
        "items": items,
    }
