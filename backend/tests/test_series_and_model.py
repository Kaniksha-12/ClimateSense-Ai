"""The model card, the real history series, the season climatology and the map layer."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.stress_service import CITIES

client = TestClient(app)


def test_model_card_describes_the_forest_behind_the_probability():
    payload = client.get("/api/model").json()

    assert payload["model_name"] == "RandomForestClassifier"
    assert payload["bundle"] == "models/flood_screen_real.joblib"
    assert len(payload["features"]) == 10
    assert "index" in payload["used_for"].lower()
    forest = payload["backtest"]["random_forest"]
    assert forest["roc_auc"] > 0.5
    assert payload["per_city"]
    assert payload["train_years"] == "2000-2018"
    assert payload["test_years"] == "2019-2023"


def test_model_card_ships_single_feature_baselines():
    baselines = client.get("/api/model").json()["single_feature_baselines"]

    assert {"rain_1_pct", "rain_7_pct", "gwetroot_pct"} <= set(baselines)
    for baseline in baselines.values():
        assert 0.5 <= baseline["roc_auc"] <= 1.0
        assert 0.0 < baseline["pr_auc"] <= 1.0


def test_model_card_carries_no_demo_label():
    body = client.get("/api/model").text.lower()

    assert "demo only" not in body
    assert "synthetic" not in body


def test_the_synthetic_model_score_endpoint_is_gone():
    response = client.post(
        "/api/model/score",
        json={"rainfall": 40, "temperature": 26, "humidity": 80, "pressure": 99, "wind_speed": 3},
    )

    assert response.status_code != 200
    assert "/api/model/score" not in client.get("/openapi.json").json()["paths"]


def test_history_defaults_to_ninety_days_ending_on_the_wettest_day():
    payload = client.get("/api/history").json()

    assert payload["city"] == "Mumbai"
    assert payload["window"]["days"] == 90
    assert payload["window"]["end"] == payload["default_window"]["ends_on"]
    assert payload["window"]["end"] == payload["record"]["wettest_day"]
    assert payload["items"][-1]["date"] == payload["record"]["wettest_day"]
    assert payload["items"][-1]["index"] == pytest.approx(payload["record"]["wettest_index"], abs=1e-3)
    for item in payload["items"]:
        assert 0.0 <= item["index"] <= 1.0
        assert item["level"] in {"LOW", "MEDIUM", "HIGH"}
        assert isinstance(item["documented_event_day"], bool)


def test_history_takes_any_city_and_any_end_date():
    payload = client.get("/api/history", params={"city": "Chennai", "end": "2015-12-02", "days": 30}).json()

    assert payload["city"] == "Chennai"
    assert payload["window"]["end"] == "2015-12-02"
    assert len(payload["items"]) == 30
    event_day = next(item for item in payload["items"] if item["date"] == "2015-12-02")
    assert event_day["documented_event_day"] is True
    assert event_day["level"] == "HIGH"
    assert payload["event_days"] >= 1


def test_history_accepts_the_full_city_label():
    payload = client.get("/api/history", params={"city": "Mumbai, Maharashtra", "days": 7}).json()

    assert payload["city"] == "Mumbai"
    assert len(payload["items"]) == 7


@pytest.mark.parametrize(
    "params",
    [
        {"city": "Atlantis"},
        {"end": "1999-12-31"},
        {"end": "2024-01-01"},
        {"days": 3},
        {"days": 400},
        {"end": "yesterday"},
    ],
)
def test_history_rejects_what_the_record_cannot_answer(params):
    response = client.get("/api/history", params=params)

    assert response.status_code in {404, 422}


def test_season_returns_a_climatology_for_every_city():
    payload = client.get("/api/season", params={"month": 7}).json()

    assert payload["month"] == 7
    assert payload["month_name"] == "July"
    assert payload["kind"] == "climatology"
    assert "not a forecast" in payload["note"].lower()
    assert len(payload["items"]) == len(CITIES)
    for item in payload["items"]:
        assert 0.0 <= item["median_index"] <= 1.0
        assert item["median_index"] <= item["p90_index"] <= item["max_index"]
        assert item["level"] in {"LOW", "MEDIUM", "HIGH"}
        assert item["days"] > 0


def test_the_climatology_puts_each_monsoon_where_it_belongs():
    july = {item["city"]: item["median_index"] for item in client.get("/api/season?month=7").json()["items"]}
    december = {item["city"]: item["median_index"] for item in client.get("/api/season?month=12").json()["items"]}

    for city in CITIES:
        if city == "Chennai":
            # Chennai's rain arrives with the northeast monsoon in November and December.
            assert december[city] > july[city]
        else:
            assert july[city] > december[city]


def test_season_rejects_a_month_that_does_not_exist():
    assert client.get("/api/season", params={"month": 13}).status_code == 422
    assert client.get("/api/season", params={"month": 0}).status_code == 422


def test_gis_layer_puts_every_city_on_its_own_coordinates():
    payload = client.get("/api/gis").json()
    screen = {item["city"]: item for item in client.get("/api/screen").json()["items"]}

    assert payload["status"] == "ok"
    features = payload["data"]["features"]
    assert len(features) == len(CITIES)
    for feature in features:
        properties = feature["properties"]
        city = properties["city"]
        assert feature["geometry"]["type"] == "Point"
        assert feature["geometry"]["coordinates"] == [CITIES[city]["longitude"], CITIES[city]["latitude"]]
        assert properties["risk_level"] == screen[city]["level"]
        assert properties["risk_score"] == screen[city]["index"]


def test_health_alias_answers_like_the_api_route():
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/api/health").json() == {"status": "ok"}


def test_no_demo_only_string_survives_in_the_api():
    for path in ("/api/model", "/api/screen", "/api/risks", "/api/history", "/api/season", "/api/gis"):
        body = client.get(path).text.lower()
        assert "demo only" not in body
        assert "synthetic" not in body
