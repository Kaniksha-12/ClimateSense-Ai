from datetime import datetime
from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class RiskType(str, Enum):
    FLOOD = "flood"
    DROUGHT = "drought"
    HEATWAVE = "heatwave"
    AIR_QUALITY = "air_quality"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ClimateCondition(StrictModel):
    location: str
    temperature: float
    humidity: float
    rainfall: float
    air_quality: int | None = None
    wind_speed: float | None = None
    pressure: float | None = None
    updated_at: datetime | None = None
    demo: bool
    source: str


class Risk(StrictModel):
    location: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    risk_type: RiskType
    risk_score: float = Field(ge=0, le=1, description="Flood-stress index, 0-1")
    risk_level: RiskLevel
    temperature: float | None = None
    humidity: float | None = None
    rainfall: float | None = None
    wind_speed: float | None = None
    model_probability: float | None = Field(default=None, ge=0, le=1)
    data_as_of: str | None = None


class Prediction(Risk):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class Alert(StrictModel):
    id: str
    location: str
    risk_type: RiskType
    risk_level: RiskLevel
    message: str
    severity: RiskLevel


class PredictionSubmission(StrictModel):
    items: list[Prediction] = Field(min_length=1)


class PredictionAccepted(StrictModel):
    accepted: bool
    persisted: bool
    message: str
    items: list[Prediction]


class PredictionCollection(StrictModel):
    demo: bool
    source: str
    items: list[Prediction]


class RiskCollection(StrictModel):
    demo: bool
    source: str
    items: list[Risk]


class AlertCollection(StrictModel):
    demo: bool
    source: str
    items: list[Alert]


class GISAvailable(StrictModel):
    status: Literal["ok"]
    source: Literal["gis"]
    data: dict[str, Any]


class GISUnavailable(StrictModel):
    status: Literal["unavailable"]
    source: Literal["gis"]
    message: str


GISResponse = GISAvailable | GISUnavailable


class ModelScoreRequest(StrictModel):
    location: str | None = Field(default=None, max_length=160)
    rainfall: float = Field(ge=0, le=2000, description="Rainfall in millimetres")
    temperature: float = Field(ge=-50, le=60, description="Temperature in Celsius")
    humidity: float = Field(ge=0, le=100, description="Relative humidity in percent")
    pressure: float = Field(ge=50, le=110, description="Surface pressure in kPa")
    wind_speed: float = Field(ge=0, le=120, description="Wind speed in m/s")


class ModelScoreResponse(StrictModel):
    location: str
    risk_type: RiskType
    risk_score: float = Field(ge=0, le=1)
    risk_level: RiskLevel
    model: str
    data_notice: str | None = None
    low_risk_threshold: float
    high_risk_threshold: float
    features: dict[str, float | None]


class HistoryPoint(StrictModel):
    date: str
    rainfall: float
    temperature: float
    humidity: float
    wind_speed: float
    pressure: float
    risk_score: float = Field(ge=0, le=1)
    risk_level: RiskLevel


class HistoryResponse(StrictModel):
    location: str
    demo: bool
    source: str
    items: list[HistoryPoint]


class ScreenScoreRequest(StrictModel):
    city: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
    rainfall_1d: float = Field(ge=0, le=2000, description="Rainfall today, millimetres")
    rainfall_7d: float = Field(ge=0, le=6000, description="Rainfall over the last 7 days, millimetres")


class ScreenScoreResponse(StrictModel):
    city: str
    location: str
    index: float = Field(ge=0, le=1)
    level: RiskLevel
    components: dict[str, float]
    soil_basis: str
    weights: dict[str, float]
    method: str
