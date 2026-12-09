from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.models import PredictionAccepted, PredictionCollection, PredictionSubmission
from app.db.database import get_db
from app.services.prediction_service import submit_predictions
from app.services.risk_service import score_cities

router = APIRouter(tags=["predictions"])


@router.get("/predictions", response_model=PredictionCollection)
def predictions() -> dict:
    scored = score_cities()
    return {
        "demo": scored["demo"],
        "source": scored["source"],
        "items": [
            {
                "location": item["location"],
                "latitude": item["latitude"],
                "longitude": item["longitude"],
                "risk_type": item["risk_type"],
                "risk_score": item["risk_score"],
                "risk_level": item["risk_level"],
                "temperature": round(item["weather"]["temperature"], 1),
                "humidity": round(item["weather"]["humidity"], 1),
                "rainfall": round(item["weather"]["rainfall"], 1),
            }
            for item in scored["items"]
        ],
    }


@router.post(
    "/predictions",
    response_model=PredictionAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_prediction_records(
    payload: PredictionSubmission,
    session: Session = Depends(get_db),
) -> dict:
    return submit_predictions(session, payload)
