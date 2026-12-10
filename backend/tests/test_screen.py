from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_screen_returns_every_city_with_a_bounded_index():
    response = client.get("/api/screen")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["items"]) == 9
    assert payload["weights"]["rain_7"] == 0.60
    for item in payload["items"]:
        assert 0.0 <= item["index"] <= 1.0
        assert item["level"] in {"LOW", "MEDIUM", "HIGH"}
        assert item["components"]["rain_7_mm"] >= 0.0
        assert item["as_of"]
    backtest = payload["backtest"]
    assert backtest["index_backtest"]["event_days"] > 0
    assert backtest["metrics"]["random_forest"]["roc_auc"] > 0.5


def test_screen_score_scales_with_rainfall():
    dry = client.post("/api/screen/score", json={"city": "Mumbai", "rainfall_1d": 0, "rainfall_7d": 0})
    wet = client.post("/api/screen/score", json={"city": "Mumbai", "rainfall_1d": 180, "rainfall_7d": 620})
    assert dry.status_code == wet.status_code == 200
    assert dry.json()["index"] < wet.json()["index"]
    assert wet.json()["index"] > 0.5
    assert wet.json()["level"] in {"MEDIUM", "HIGH"}
    assert dry.json()["level"] == "LOW"


def test_screen_score_rejects_unknown_city():
    response = client.post("/api/screen/score", json={"city": "Atlantis", "rainfall_1d": 10, "rainfall_7d": 20})
    assert response.status_code == 404


def test_screen_replay_scores_a_documented_event_day():
    response = client.get("/api/screen/replay", params={"date": "2015-12-02"})
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 9
    chennai = next(item for item in items if item["city"] == "Chennai")
    assert chennai["documented_event_day"] is True
    assert chennai["level"] == "HIGH"


def test_risks_carry_the_stress_index_and_screen_probability():
    payload = client.get("/api/risks").json()
    assert len(payload["items"]) == 9
    for item in payload["items"]:
        assert 0.0 <= item["risk_score"] <= 1.0
        assert item["risk_level"] in {"LOW", "MEDIUM", "HIGH"}
        assert item["data_as_of"]
