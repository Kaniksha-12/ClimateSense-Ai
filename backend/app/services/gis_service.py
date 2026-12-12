"""GIS layer: the nine scored cities as a GeoJSON FeatureCollection.

The geometry is each city's own coordinate from the screen service, so the map
and the city cards can never disagree: both read the same scored items.
"""

from __future__ import annotations

from typing import Any

from app.services.stress_service import all_cities


def get_gis_output() -> dict[str, Any]:
    """Return a FeatureCollection of the scored cities, coloured by index level."""
    scored = all_cities()
    features = [
        {
            "type": "Feature",
            "properties": {
                "location": item["location"],
                "city": item["city"],
                "risk_type": "flood",
                "risk_score": item["index"],
                "risk_level": item["level"],
                "model_probability": item["model_probability"],
                "data_as_of": item["as_of"],
            },
            "geometry": {
                "type": "Point",
                "coordinates": [item["longitude"], item["latitude"]],
            },
        }
        for item in scored["items"]
    ]
    return {
        "status": "ok",
        "source": "gis",
        "data": {"type": "FeatureCollection", "features": features},
    }
