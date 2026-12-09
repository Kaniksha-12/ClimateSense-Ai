"""GIS adapter: serves the Member 3 GeoJSON artifact, re-scored with the trained model."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.services.risk_service import score_cities

REPO_ROOT = Path(__file__).resolve().parents[3]
PREDICTIONS_GEOJSON = REPO_ROOT / "gis" / "output" / "predictions.geojson"


@lru_cache(maxsize=1)
def _artifact() -> dict[str, Any]:
    with PREDICTIONS_GEOJSON.open(encoding="utf-8") as handle:
        return json.load(handle)


def get_gis_output() -> dict[str, Any]:
    """Return a FeatureCollection of model-scored city points."""
    artifact = _artifact()
    geometry_by_location = {
        feature["properties"]["location"]: feature["geometry"] for feature in artifact.get("features", [])
    }
    scored = score_cities()

    features = []
    for item in scored["items"]:
        geometry = geometry_by_location.get(item["location"]) or {
            "type": "Point",
            "coordinates": [item["longitude"], item["latitude"]],
        }
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "location": item["location"],
                    "risk_type": item["risk_type"],
                    "risk_score": item["risk_score"],
                    "risk_level": item["risk_level"],
                },
                "geometry": geometry,
            }
        )

    return {
        "status": "ok",
        "source": "gis",
        "data": {"type": "FeatureCollection", "features": features},
    }
