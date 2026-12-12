from fastapi import APIRouter

from app.models import ClimateCondition
from app.services.weather_service import get_observations

router = APIRouter(tags=["conditions"])

DELHI = "Delhi, NCT of Delhi"


@router.get("/conditions", response_model=ClimateCondition)
def conditions() -> dict:
    weather = get_observations()
    observation = next(
        (item for item in weather["observations"] if item["location"] == DELHI),
        weather["observations"][0],
    )
    return {
        "location": observation["location"],
        "temperature": round(observation["temperature"], 1),
        "humidity": round(observation["humidity"], 1),
        "rainfall": round(observation["rainfall"], 1),
        "air_quality": None,
        "wind_speed": (
            round(observation["wind_speed"], 1) if observation.get("wind_speed") is not None else None
        ),
        "pressure": (
            round(observation["pressure"], 1) if observation.get("pressure") is not None else None
        ),
        "updated_at": observation.get("observed_at"),
        "demo": False,
        "source": weather["source"],
    }
