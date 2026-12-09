from fastapi import APIRouter, Query

from app.models import HistoryResponse
from app.services.history_service import get_history

router = APIRouter(tags=["history"])


@router.get("/history", response_model=HistoryResponse)
def history(days: int = Query(default=120, ge=7, le=366)) -> dict:
    return get_history(days)
