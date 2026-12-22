"""Build data/<city>_counts.csv from the MapQuest Search API.

You don't need this to run the app, because the counts are already in data/.

    MAPQUEST_API_KEY=... python -m pipeline.build_counts chicago
"""

import argparse
import json
import os

import pandas as pd
import requests
from shapely import STRtree
from shapely.geometry import Point, shape

from backend.recommender import DATA_DIR

SEARCH_URL = "https://www.mapquestapi.com/search/v2/radius"
RADIUS_MILES = {"chicago": 10, "washingtondc": 5}
MAX_MATCHES = 500  # The most the API returns for one search.


def fetch_places(boundaries: dict, radius: int, api_key: str) -> pd.DataFrame:
    """Search around the center of each neighborhood."""
    records = []
    for feature in boundaries["features"]:
        center = shape(feature["geometry"]).centroid
        response = requests.get(
            SEARCH_URL,
            params={
                "key": api_key,
                "origin": f"{center.y},{center.x}",
                "radius": radius,
                "ambiguities": "ignore",
                "outFormat": "json",
                "maxMatches": MAX_MATCHES,
            },
            timeout=30,
        )
        response.raise_for_status()
        records += [r["fields"] for r in response.json().get("searchResults", [])]
    return pd.DataFrame(records)


def assign_neighborhoods(places: pd.DataFrame, boundaries: dict) -> pd.DataFrame:
    """Drop repeats, then label each place with the neighborhood that contains it."""
    places = places.drop_duplicates(subset="mqap_id").reset_index(drop=True)
    names = [f["properties"]["name"] for f in boundaries["features"]]
    tree = STRtree([shape(f["geometry"]) for f in boundaries["features"]])
    points = [Point(xy) for xy in zip(places["lng"].astype(float), places["lat"].astype(float))]
    place_index, area_index = tree.query(points, predicate="within")
    labels = pd.Series(area_index, index=place_index).groupby(level=0).min()
    places = places.loc[labels.index].copy()
    places["Neighborhood"] = [names[i] for i in labels]
    return places


def count_categories(places: pd.DataFrame) -> pd.DataFrame:
    """One row per neighborhood, one column per place type."""
    return pd.crosstab(places["Neighborhood"], places["group_sic_code_name_ext"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("city", choices=RADIUS_MILES)
    city = parser.parse_args().city
    boundaries = json.loads((DATA_DIR / f"{city}.geojson").read_text())
    places = fetch_places(boundaries, RADIUS_MILES[city], os.environ["MAPQUEST_API_KEY"])
    count_categories(assign_neighborhoods(places, boundaries)).to_csv(DATA_DIR / f"{city}_counts.csv")


if __name__ == "__main__":
    main()
