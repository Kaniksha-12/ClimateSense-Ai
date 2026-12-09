from fastapi import APIRouter

from app.models import ModelScoreRequest, ModelScoreResponse
from app.services.model_service import model_metadata, score_rows

router = APIRouter(tags=["model"])


@router.get("/model", response_model=dict)
def model_info() -> dict:
    return model_metadata()


@router.post("/model/score", response_model=ModelScoreResponse)
def score_conditions(payload: ModelScoreRequest) -> dict:
    metadata = model_metadata()
    row = {
        "location": payload.location or "Custom observation",
        "rainfall": payload.rainfall,
        "temperature": payload.temperature,
        "humidity": payload.humidity,
        "pressure": payload.pressure,
        "wind_speed": payload.wind_speed,
    }
    result = score_rows([row])[0]
    return {
        "location": row["location"],
        "risk_type": metadata["risk_type"],
        "risk_score": round(float(result["risk_score"]), 4),
        "risk_level": result["risk_category"],
        "model": metadata["model_name"],
        "data_notice": metadata["data_notice"],
        "low_risk_threshold": metadata["low_risk_threshold"],
        "high_risk_threshold": metadata["high_risk_threshold"],
        "features": result["features"],
    }
