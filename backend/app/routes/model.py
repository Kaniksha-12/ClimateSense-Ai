from fastapi import APIRouter

from app.services.stress_service import model_card

router = APIRouter(tags=["model"])


@router.get("/model")
def model_info() -> dict:
    """Describe the RandomForest behind model_probability, with its backtest."""
    return model_card()
