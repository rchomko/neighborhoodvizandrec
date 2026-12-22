import json

import pandas as pd
import pytest

from backend.app import create_app
from backend.recommender import DATA_DIR


@pytest.fixture(scope="module")
def client():
    return create_app().test_client()


def test_recommend(client):
    response = client.post(
        "/api/recommend", json={"neighborhood": "Wicker Park", "activities": ["Bars", "Cafes"]}
    )
    assert response.status_code == 200
    assert len(response.json["matches"]) == 3
    assert len(response.json["scores"]) == 34
    assert [s["category"] for s in response.json["matches"][0]["shared"]] == ["Bars", "Cafes"]


@pytest.mark.parametrize(
    "body",
    [None, [], {}, {"neighborhood": 5}, {"neighborhood": "Gotham"},
     {"neighborhood": "Loop", "activities": "Bars"}, {"neighborhood": "Loop", "activities": [["Bars"]]}],
)
def test_bad_requests_get_a_400(client, body):
    assert client.post("/api/recommend", json=body).status_code == 400


def test_unknown_city_is_404(client):
    assert client.get("/api/boundaries/atlantis").status_code == 404


@pytest.mark.parametrize("city", ["chicago", "washingtondc"])
def test_map_names_match_the_counts(city):
    features = json.loads((DATA_DIR / f"{city}.geojson").read_text())["features"]
    counts = pd.read_csv(DATA_DIR / f"{city}_counts.csv")
    assert {f["properties"]["name"] for f in features} == set(counts["Neighborhood"])
