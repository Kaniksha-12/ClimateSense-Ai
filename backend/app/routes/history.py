from fastapi import APIRouter, HTTPException, Query

from app.models import HistoryResponse
from app.services.series_service import DEFAULT_WINDOW_DAYS, history as build_history

router = APIRouter(tags=["history"])


@router.get("/history", response_model=HistoryResponse)
def history(
    city: str = Query(default="Mumbai", max_length=80),
    days: int = Query(default=DEFAULT_WINDOW_DAYS, ge=7, le=366),
    end: str | None = Query(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
) -> dict:
    """A window of the real 2000-2023 index series, with documented flood days marked.

    The default window is the 90 days ending on that city's wettest day in the record.
    """
    try:
        return build_history(city, days, end)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
