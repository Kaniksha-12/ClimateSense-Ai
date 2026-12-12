from fastapi import APIRouter, Query

from app.models import SeasonResponse
from app.services.series_service import season as build_season

router = APIRouter(tags=["season"])


@router.get("/season", response_model=SeasonResponse)
def season_view(month: int = Query(default=7, ge=1, le=12)) -> dict:
    """Month climatology: the median index over every day of that month, 2000-2023."""
    return build_season(month)
