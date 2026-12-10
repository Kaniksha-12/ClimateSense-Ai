"""Build the real-data flood assets from open sources.

Inputs (both checked into data/raw/):
  * power/<city>.csv  - NASA POWER daily 2000-01-01..2023-12-31 for each city grid point
  * india_flood_inventory_v3.csv - India Flood Inventory v3 (IIT Delhi HydroSense Lab + IMD)

Outputs:
  * processed/city_day_flood.csv.gz - one row per city-day with rolling rain, soil moisture and labels
  * processed/power_cdf.json        - per-city percentile tables used at inference time
  * processed/flood_screen_metrics.json - honest backtest numbers
  * models/flood_screen_real.joblib - RandomForest trained on real flood-event labels

Run: python data/build_flood_assets.py
"""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
PROCESSED.mkdir(parents=True, exist_ok=True)
MODELS.mkdir(parents=True, exist_ok=True)

CITY_DISTRICTS = {
    "Delhi": ["delhi"],
    "Mumbai": ["mumbai"],
    "Chennai": ["chennai"],
    "Jaipur": ["jaipur"],
    "Bengaluru": ["bengaluru", "bangalore"],
    "Ahmedabad": ["ahmedabad"],
    "Kolkata": ["kolkata"],
    "Hyderabad": ["hyderabad"],
    "Guwahati": ["kamrup"],
}
RAIN_VARS = ["rain_1", "rain_3", "rain_7", "rain_30"]
SOIL_VARS = ["gwetroot", "gwetprof"]
PCT_FEATURES = [f"{v}_pct" for v in RAIN_VARS + SOIL_VARS]
SEASON_FEATURES = ["month_sin", "month_cos", "doy_sin", "doy_cos"]
FEATURES = PCT_FEATURES + SEASON_FEATURES
LABEL_LEAD_DAYS = 2  # a day is positive if it falls within 0-2 days of a documented event start


def parse_date(text: str) -> dt.date | None:
    text = (text or "").strip()
    for fmt in ("%d-%m-%Y %H:%M", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def load_events() -> dict[str, list[tuple[dt.date, dt.date]]]:
    path = RAW / "india_flood_inventory_v3.csv"
    events: dict[str, list[tuple[dt.date, dt.date]]] = {city: [] for city in CITY_DISTRICTS}
    with path.open(encoding="utf-8", errors="replace") as handle:
        for row in csv.DictReader(handle):
            blob = f"{row.get('Districts') or ''} {row.get('Location') or ''}".lower()
            start = parse_date(row.get("Start Date"))
            if start is None:
                continue
            end = parse_date(row.get("End Date")) or start
            if end < start:
                end = start
            for city, keys in CITY_DISTRICTS.items():
                if any(key in blob for key in keys):
                    events[city].append((start, end))
    return events


def build_city_days() -> pd.DataFrame:
    events = load_events()
    frames = []
    for city in CITY_DISTRICTS:
        raw = pd.read_csv(RAW / "power" / f"{city.lower()}.csv")
        raw["date"] = pd.to_datetime(raw["date"], format="%Y%m%d")
        raw = raw.sort_values("date").reset_index(drop=True)
        raw["rain"] = raw["PRECTOTCORR"].fillna(0.0)
        raw["rain_1"] = raw["rain"]
        raw["rain_3"] = raw["rain"].rolling(3, min_periods=1).sum()
        raw["rain_7"] = raw["rain"].rolling(7, min_periods=1).sum()
        raw["rain_30"] = raw["rain"].rolling(30, min_periods=1).sum()
        raw["gwetroot"] = raw["GWETROOT"]
        raw["gwetprof"] = raw["GWETPROF"]
        raw["t2m"] = raw["T2M"]
        raw["rh"] = raw["RH2M"]
        raw["ws"] = raw["WS2M"]
        raw["city"] = city
        doy = raw["date"].dt.dayofyear
        raw["month_sin"] = np.sin(2 * math.pi * raw["date"].dt.month / 12)
        raw["month_cos"] = np.cos(2 * math.pi * raw["date"].dt.month / 12)
        raw["doy_sin"] = np.sin(2 * math.pi * doy / 365.25)
        raw["doy_cos"] = np.cos(2 * math.pi * doy / 365.25)

        positives: set[dt.date] = set()
        for start, end in events[city]:
            day = start
            # label the event start plus the following days: onset is what a screen can anticipate
            for offset in range(LABEL_LEAD_DAYS + 1):
                positives.add(start + dt.timedelta(days=offset))
            del end, day
        raw["label"] = raw["date"].dt.date.isin(positives).astype(int)
        frames.append(raw)

    frame = pd.concat(frames, ignore_index=True)
    frame = frame[frame["date"].dt.year >= 2000].copy()
    for variable in RAIN_VARS + SOIL_VARS:
        frame[f"{variable}_pct"] = frame.groupby("city")[variable].rank(pct=True)
    keep = [
        "city",
        "date",
        "label",
        *RAIN_VARS,
        *SOIL_VARS,
        "t2m",
        "rh",
        "ws",
        *SEASON_FEATURES,
        *PCT_FEATURES,
    ]
    frame = frame[keep].sort_values(["city", "date"]).reset_index(drop=True)
    frame["date"] = frame["date"].dt.strftime("%Y-%m-%d")
    return frame


def build_cdf(frame: pd.DataFrame, bins: int = 400) -> dict:
    """Per-city empirical CDF tables (histogram based) for inference-time percentiles."""
    table: dict[str, dict] = {}
    for city, group in frame.groupby("city"):
        table[city] = {}
        for variable in RAIN_VARS + SOIL_VARS:
            values = group[variable].dropna().to_numpy()
            low, high = float(values.min()), float(values.max())
            if high <= low:
                high = low + 1e-6
            counts, edges = np.histogram(values, bins=bins, range=(low, high))
            cumulative = np.cumsum(counts) / max(1, len(values))
            table[city][variable] = {
                "edges": [round(float(edge), 4) for edge in edges],
                "cdf": [round(float(value), 6) for value in cumulative],
            }
    return {"bins": bins, "cities": table}


def percentile_from_cdf(entry: dict, value: float) -> float:
    edges = np.asarray(entry["edges"], dtype=float)
    cdf = np.asarray(entry["cdf"], dtype=float)
    if value <= edges[0]:
        return float(cdf[0] * 0.5)
    if value >= edges[-1]:
        return float((cdf[-1] + 1.0) / 2.0)
    index = int(np.searchsorted(edges, value))
    lower_cdf = float(cdf[index - 1]) if index > 0 else 0.0
    lower_edge = float(edges[index - 1]) if index > 0 else float(edges[0])
    upper_cdf = float(cdf[min(index, len(cdf) - 1)])
    upper_edge = float(edges[min(index, len(edges) - 1)])
    if upper_edge <= lower_edge:
        return float((lower_cdf + upper_cdf) / 2.0)
    share = (value - lower_edge) / (upper_edge - lower_edge)
    return float(lower_cdf + share * (upper_cdf - lower_cdf))


def excess(percentile: float) -> float:
    """Map a climatological percentile to 0..1 flood-relevant excess above the median."""
    return float(min(1.0, max(0.0, (percentile - 0.5) / 0.5)))


def index_backtest(frame: pd.DataFrame, cdf: dict) -> dict:
    """Score the transparent index on every city-day and compare event vs ordinary days."""
    scores = []
    for city, group in frame.groupby("city"):
        table = cdf["cities"][city]
        for _, row in group.iterrows():
            rain_signal = (
                0.60 * excess(percentile_from_cdf(table["rain_7"], row["rain_7"]))
                + 0.25 * excess(percentile_from_cdf(table["rain_30"], row["rain_30"]))
                + 0.15 * excess(percentile_from_cdf(table["rain_1"], row["rain_1"]))
            )
            soil = percentile_from_cdf(table["gwetroot"], row["gwetroot"])
            scores.append(
                {
                    "city": city,
                    "date": row["date"],
                    "label": int(row["label"]),
                    "index": round(rain_signal * (0.55 + 0.45 * soil), 4),
                }
            )
    scored = pd.DataFrame(scores)
    scored.to_csv(PROCESSED / "flood_index_series.csv.gz", index=False, compression="gzip")
    event = scored[scored["label"] == 1]["index"]
    ordinary = scored[scored["label"] == 0]["index"]
    return {
        "scored_days": int(len(scored)),
        "event_days": int(len(event)),
        "mean_index_event_days": round(float(event.mean()), 3),
        "mean_index_ordinary_days": round(float(ordinary.mean()), 3),
        "share_event_days_at_least_0_55": round(float((event >= 0.55).mean()), 3),
        "share_ordinary_days_at_least_0_55": round(float((ordinary >= 0.55).mean()), 3),
        "share_event_days_at_least_0_80": round(float((event >= 0.80).mean()), 3),
    }


def city_reference(series: pd.DataFrame, frame: pd.DataFrame) -> dict:
    """Per-city context so a quiet day can be read against that city's own record."""
    months = pd.to_datetime(frame["date"]).dt.month
    merged = series.merge(
        frame[["city", "date"]].assign(month=months), on=["city", "date"], how="left"
    )
    reference = {}
    for city, group in merged.groupby("city"):
        top = group.loc[group["index"].idxmax()]
        peak = group.groupby("month")["index"].mean()
        reference[city] = {
            "record_index": round(float(top["index"]), 3),
            "record_date": str(top["date"]),
            "wettest_month": int(peak.idxmax()),
            "mean_index_wettest_month": round(float(peak.max()), 3),
        }
    events = []
    for city, group in series[series["label"] == 1].groupby("city"):
        top = group.loc[group["index"].idxmax()]
        events.append({"city": city, "date": str(top["date"]), "index": round(float(top["index"]), 3)})
    events.sort(key=lambda item: item["index"], reverse=True)
    return {"cities": reference, "documented_events": events}


def metrics(probabilities: np.ndarray, truth: np.ndarray, name: str) -> dict:
    precision_curve_auc = average_precision_score(truth, probabilities)
    roc = roc_auc_score(truth, probabilities)
    order = np.argsort(-probabilities)
    sorted_truth = truth[order]
    true_positives = np.cumsum(sorted_truth)
    ranked = np.arange(1, len(sorted_truth) + 1)
    false_alarm = (ranked - true_positives) / max(1, len(sorted_truth) - sorted_truth.sum())
    within = np.where(false_alarm <= 0.10)[0]
    recall_at_far = float(true_positives[within[-1]] / max(1, sorted_truth.sum())) if len(within) else 0.0
    print(
        f"{name}: PR-AUC {precision_curve_auc:.3f}  ROC-AUC {roc:.3f}  "
        f"recall@10%FAR {recall_at_far:.3f}  base rate {truth.mean():.4f}"
    )
    return {
        "pr_auc": round(float(precision_curve_auc), 3),
        "roc_auc": round(float(roc), 3),
        "recall_at_10pct_false_alarm": round(recall_at_far, 3),
        "base_rate": round(float(truth.mean()), 4),
    }


def train(frame: pd.DataFrame) -> dict:
    truth = frame["label"].to_numpy()
    train_mask = (pd.to_datetime(frame["date"]).dt.year <= 2018).to_numpy()
    test_mask = ~train_mask
    features = frame[FEATURES].astype(float).to_numpy()

    forest = Pipeline(
        [
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=500,
                    min_samples_leaf=10,
                    max_features="sqrt",
                    class_weight="balanced_subsample",
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    forest.fit(features[train_mask], truth[train_mask])
    train_scores = forest.predict_proba(features[train_mask])[:, 1]
    test_scores = forest.predict_proba(features[test_mask])[:, 1]
    results = {"random_forest": metrics(test_scores, truth[test_mask], "RandomForest")}

    logistic = Pipeline(
        [
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
            ("model", LogisticRegression(max_iter=4000, class_weight="balanced")),
        ]
    )
    logistic.fit(features[train_mask], truth[train_mask])
    results["logistic_regression"] = metrics(
        logistic.predict_proba(features[test_mask])[:, 1], truth[test_mask], "LogisticRegression"
    )

    threshold = float(np.percentile(train_scores, 95))
    flagged = test_scores >= threshold
    results["random_forest"].update(
        {
            "operating_threshold_95pct_of_training_scores": round(threshold, 4),
            "precision_at_operating_threshold": round(
                float(precision_score(truth[test_mask], flagged, zero_division=0)), 3
            ),
            "recall_at_operating_threshold": round(float(recall_score(truth[test_mask], flagged)), 3),
            "flagged_test_days": int(flagged.sum()),
        }
    )

    test_frame = frame.loc[test_mask, ["city"]].reset_index(drop=True)
    test_frame["label"] = truth[test_mask]
    test_frame["score"] = test_scores
    per_city = []
    for city, group in test_frame.groupby("city"):
        if group["label"].sum() < 10:
            per_city.append({"city": city, "event_days": int(group["label"].sum()), "scored": False})
            continue
        per_city.append(
            {
                "city": city,
                "event_days": int(group["label"].sum()),
                "scored": True,
                "roc_auc": round(float(roc_auc_score(group["label"], group["score"])), 3),
                "pr_auc": round(float(average_precision_score(group["label"], group["score"])), 3),
                "base_rate": round(float(group["label"].mean()), 3),
            }
        )

    bundle = {
        "model": forest,
        "features": FEATURES,
        "label_definition": (
            "positive = the day falls within 0-2 days of a documented flood-event start for that "
            "city's district in the India Flood Inventory v3"
        ),
        "train_years": "2000-2018",
        "test_years": "2019-2023",
        "rows_train": int(train_mask.sum()),
        "rows_test": int(test_mask.sum()),
        "event_days_train": int(truth[train_mask].sum()),
        "event_days_test": int(truth[test_mask].sum()),
        "threshold_high": round(threshold, 4),
        "metrics": results,
        "per_city": per_city,
        "sources": [
            "NASA POWER daily point API 2000-2023 (PRECTOTCORR, GWETROOT, GWETPROF, T2M, RH2M, WS2M)",
            "India Flood Inventory v3, Saharia et al. 2021 (IIT Delhi HydroSense Lab + IMD)",
        ],
        "trained_at": dt.datetime.now().isoformat(timespec="seconds"),
    }
    joblib.dump(bundle, MODELS / "flood_screen_real.joblib")
    return bundle


def main() -> None:
    frame = build_city_days()
    path = PROCESSED / "city_day_flood.csv.gz"
    with gzip.open(path, "wt", newline="") as handle:
        frame.to_csv(handle, index=False)
    print(f"city-days: {len(frame)} rows, {int(frame['label'].sum())} event days -> {path.relative_to(ROOT)}")

    cdf = build_cdf(frame)
    (PROCESSED / "power_cdf.json").write_text(json.dumps(cdf))
    print(f"percentile tables -> {(PROCESSED / 'power_cdf.json').relative_to(ROOT)}")

    index_stats = index_backtest(frame, cdf)
    print("index backtest:", json.dumps(index_stats))

    series = pd.read_csv(PROCESSED / "flood_index_series.csv.gz")
    reference = city_reference(series, frame)
    (PROCESSED / "flood_reference.json").write_text(json.dumps(reference, indent=1))
    print("replay events:", json.dumps(reference["documented_events"]))

    bundle = train(frame)
    payload = {key: value for key, value in bundle.items() if key != "model"}
    payload["index_backtest"] = index_stats
    (PROCESSED / "flood_screen_metrics.json").write_text(json.dumps(payload, indent=1))
    print(f"metrics -> {(PROCESSED / 'flood_screen_metrics.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
