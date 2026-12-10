from fastapi import APIRouter

from app.models import RiskCollection
from app.services.risk_service import score_cities

router = APIRouter(tags=["risks"])


@router.get("/risks", response_model=RiskCollection)
def risks() -> dict:
    scored = score_cities()
    return {
        "demo": scored["demo"],
        "source": scored["source"],
        "items": [
            {
                "location": item["location"],
                "risk_type": item["risk_type"],
                "risk_score": item["risk_score"],
                "risk_level": item["risk_level"],
                "temperature": round(item["weather"]["temperature"], 1),
                "humidity": round(item["weather"]["humidity"], 1),
                "rainfall": round(item["weather"]["rainfall"], 1),
                "wind_speed": round(item["weather"]["wind_speed"], 1),
                "model_probability": item.get("model_probability"),
                "data_as_of": item.get("data_as_of"),
            }
            for item in scored["items"]
        ],
    }
