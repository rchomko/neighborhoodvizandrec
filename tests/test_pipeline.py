import pandas as pd

from pipeline.build_counts import assign_neighborhoods, count_categories


def square(name, x):
    ring = [[x, 0], [x + 1, 0], [x + 1, 1], [x, 1], [x, 0]]
    return {"properties": {"name": name}, "geometry": {"type": "Polygon", "coordinates": [ring]}}


def test_places_are_deduplicated_located_and_counted():
    places = pd.DataFrame(
        [("a", 0.5, 0.5, "Bars"), ("a", 0.5, 0.5, "Bars"), ("b", 0.2, 0.2, "Bars"),
         ("c", 1.5, 0.5, "Parks"), ("outside", 9, 9, "Parks")],
        columns=["mqap_id", "lng", "lat", "group_sic_code_name_ext"],
    )
    located = assign_neighborhoods(places, {"features": [square("West", 0), square("East", 1)]})
    counts = count_categories(located)
    assert counts.loc["West", "Bars"] == 2
    assert counts.loc["East", "Parks"] == 1
    assert counts.to_numpy().sum() == 3
