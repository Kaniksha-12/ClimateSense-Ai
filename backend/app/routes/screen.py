from fastapi import APIRouter, HTTPException

from app.models import ScreenScoreRequest, ScreenScoreResponse
from app.services.stress_service import CITIES, all_cities, replay, score_inputs

router = APIRouter(tags=["screen"])


@router.get("/screen")
def screen() -> dict:
    return all_cities()


@router.post("/screen/score", response_model=ScreenScoreResponse)
def score(payload: ScreenScoreRequest) -> dict:
    key = payload.city if payload.city in CITIES else None
    if key is None:
        for city_key, spec in CITIES.items():
            if spec["label"].lower() == payload.city.lower():
                key = city_key
                break
    if key is None:
        raise HTTPException(status_code=404, detail=f"Unknown city: {payload.city}")
    return score_inputs(key, payload.rainfall_1d, payload.rainfall_7d)


@router.get("/screen/replay")
def replay_day(date: str) -> dict:
    try:
        return replay(date)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
