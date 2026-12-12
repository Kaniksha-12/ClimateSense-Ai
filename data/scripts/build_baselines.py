"""Single-feature baselines for the flood screen, on the same 2019-2023 test split.

Each feature is scored on its own as a probability (percentiles are already 0-1),
so a baseline here is "rank the days by this one number and see how well it sorts
flood days from ordinary days". No fitting, no thresholds tuned on the test years.

Run from the repo root:  python data/scripts/build_baselines.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASET = REPO_ROOT / "data" / "processed" / "city_day_flood.csv.gz"
OUTPUT = REPO_ROOT / "data" / "processed" / "flood_screen_baselines.json"

FEATURES = ["rain_1_pct", "rain_3_pct", "rain_7_pct", "rain_30_pct", "gwetroot_pct", "gwetprof_pct"]
TEST_START = "2019-01-01"


def main() -> None:
    frame = pd.read_csv(DATASET, parse_dates=["date"])
    test = frame[frame["date"] >= TEST_START]
    labels = test["label"].astype(int)

    baselines = {}
    for feature in FEATURES:
        score = test[feature].astype(float)
        baselines[feature] = {
            "roc_auc": round(float(roc_auc_score(labels, score)), 3),
            "pr_auc": round(float(average_precision_score(labels, score)), 3),
        }

    payload = {
        "method": (
            "Each feature used alone as a score on the 2019-2023 test years, no fitting and no "
            "threshold tuning. Percentile features are already on a 0-1 scale."
        ),
        "test_years": "2019-2023",
        "rows_test": int(len(test)),
        "event_days_test": int(labels.sum()),
        "base_rate": round(float(labels.mean()), 4),
        "features": baselines,
        "source": "data/processed/city_day_flood.csv.gz; labels from the India Flood Inventory v3",
    }
    OUTPUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(payload["features"], indent=1))


if __name__ == "__main__":
    main()
