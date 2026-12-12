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


class HistoryPoint(StrictModel):
    date: str
    index: float = Field(ge=0, le=1)
    level: RiskLevel
    documented_event_day: bool


class HistoryResponse(StrictModel):
    city: str
    location: str
    window: dict[str, Any]
    default_window: dict[str, Any]
    record: dict[str, Any]
    event_days: int
    event_days_marked: list[str]
    max_index: float | None = None
    mean_index: float | None = None
    source: str
    items: list[HistoryPoint]


class SeasonResponse(StrictModel):
    month: int = Field(ge=1, le=12)
    month_name: str
    kind: Literal["climatology"]
    note: str
    source: str
    items: list[dict[str, Any]]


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
