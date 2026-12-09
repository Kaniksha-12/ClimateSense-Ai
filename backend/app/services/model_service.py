"""Adapter around the trained ClimateSense model bundle (models/demo_flood_model.joblib).

The bundle is produced by ``python -m src.train`` and contains a scikit-learn
pipeline plus metadata (feature order, class labels, risk thresholds, and the
data notice). Scoring reuses ``src.predict`` so the API and the CLI report the
same numbers.
"""

from __future__ import annotations

import sys
import warnings
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.config import DEFAULT_MODEL_PATH  # noqa: E402
from src.predict import load_model, predict_risk  # noqa: E402

FEATURE_COLUMNS = ["rainfall", "temperature", "humidity", "pressure", "wind_speed"]


@lru_cache(maxsize=1)
def get_bundle() -> dict[str, Any]:
    """Load and cache the model bundle once per process."""
    with warnings.catch_warnings():
        # The artifact was pickled by a newer scikit-learn than the runtime may
        # install; the pipeline loads and scores correctly, so keep the log clean.
        warnings.simplefilter("ignore")
        return load_model(DEFAULT_MODEL_PATH)


def model_metadata() -> dict[str, Any]:
    metadata = get_bundle()["metadata"]
    return {
        "model_name": metadata["model_name"],
        "target": metadata["target"],
        "risk_type": metadata["risk_type"],
        "low_risk_threshold": float(metadata["low_risk_threshold"]),
        "high_risk_threshold": float(metadata["high_risk_threshold"]),
        "data_notice": metadata.get("data_notice"),
        "feature_columns": [str(column) for column in metadata["feature_columns"]],
    }


def score_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Score climate observations with the trained pipeline.

    Each row must carry the model features (rainfall, temperature, humidity,
    pressure, wind_speed) and may carry a ``location`` label, which is echoed
    back in the result.
    """
    if not rows:
        return []
    frame = pd.DataFrame(rows)
    for column in FEATURE_COLUMNS:
        if column not in frame.columns:
            raise ValueError(f"Missing model feature: {column}")
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    results = predict_risk(frame, DEFAULT_MODEL_PATH)
    if isinstance(results, dict):
        return [results]
    return results
