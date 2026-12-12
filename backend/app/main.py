import threading
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.routes import alerts, conditions, gis, history, model, predictions, risks, screen, season
from app.config import get_cors_origins
from app.db.database import initialize_database

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def _warm_stress_cache() -> None:
    """Fill the per-city NASA POWER cache before the first request asks for it."""
    try:
        from app.services.stress_service import all_cities

        all_cities()
    except Exception:  # pragma: no cover - warming is best effort
        pass


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    threading.Thread(target=_warm_stress_cache, daemon=True).start()
    yield


app = FastAPI(
    title="ClimateSense AI API",
    description=(
        "Flood-risk intelligence API. A fixed-weight flood-stress index scores each city against "
        "its own 2000-2023 NASA POWER record, a RandomForest adds a separate event-day probability, "
        "and the backtest behind both ships with every response."
    ),
    version="0.5.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(conditions.router, prefix="/api")
app.include_router(gis.router, prefix="/api")
app.include_router(predictions.router, prefix="/api")
app.include_router(risks.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(model.router, prefix="/api")
app.include_router(screen.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(season.router, prefix="/api")


def _health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/health", tags=["system"])
def health_check() -> dict[str, str]:
    return _health()


@app.get("/health", tags=["system"], include_in_schema=False)
def health_alias() -> dict[str, str]:
    """Plain alias for hosts that want a root-level health check."""
    return _health()


@app.exception_handler(RequestValidationError)
async def request_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid request data",
            "errors": jsonable_encoder(exc.errors()),
        },
    )


if FRONTEND_DIST.is_dir():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/", include_in_schema=False)
    def dashboard() -> FileResponse:
        return FileResponse(FRONTEND_DIST / "index.html")

    @app.get("/{path:path}", include_in_schema=False)
    def dashboard_assets(path: str) -> FileResponse:
        candidate = FRONTEND_DIST / path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
