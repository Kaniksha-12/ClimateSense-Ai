from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models import AlertCollection
from app.db.database import get_db
from app.services.alert_service import get_alerts, sync_alerts_for_scores
from app.services.risk_service import score_cities

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=AlertCollection)
def alerts(session: Session = Depends(get_db)) -> dict:
    scored = score_cities()
    sync_alerts_for_scores(session, scored["items"])
    collection = get_alerts(session)
    collection["source"] = (
        "Alerts are raised when the trained model scores a city HIGH on the latest weather observation."
    )
    return collection
