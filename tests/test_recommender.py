import numpy as np
import pandas as pd
import pytest

from backend.recommender import Recommender, similarity_matrix


@pytest.fixture(scope="module")
def model():
    return Recommender.from_files()


def test_same_mix_scores_one_whatever_the_size():
    small, large = np.array([[1, 2, 3]]), np.array([[10, 20, 30]])
    assert similarity_matrix(small, large)[0, 0] == pytest.approx(1)


def test_nothing_in_common_scores_zero():
    assert similarity_matrix(np.array([[5, 0]]), np.array([[0, 5]]))[0, 0] == 0


def test_empty_neighborhood_scores_zero_not_nan():
    assert similarity_matrix(np.array([[0, 0]]), np.array([[1, 1]]))[0, 0] == 0


def test_chosen_activities_change_the_ranking():
    source = pd.DataFrame({"Parks": [5], "Bars": [5], "Banks": [10]}, index=["Home"])
    target = pd.DataFrame(
        {"Parks": [9, 0], "Bars": [0, 5], "Banks": [11, 15]}, index=["Leafy", "Lively"]
    )
    model = Recommender(source, target, ["Parks", "Bars"])
    assert model.recommend("Home", ["Parks"], k=1)[0].neighborhood == "Leafy"
    assert model.recommend("Home", ["Bars"], k=1)[0].neighborhood == "Lively"


def test_every_chicago_neighborhood_gets_three_ranked_matches(model):
    for name in model.source.index:
        matches = model.recommend(name)
        scores = [m.similarity for m in matches]
        assert len({m.neighborhood for m in matches}) == 3
        assert scores == sorted(scores, reverse=True)
        assert all(0 <= s <= 1 for s in scores)


def test_low_data_flag(model):
    source = model.source
    tiny = (model.target.iloc[:1] * 0).assign(**{"Parks": 3})
    assert Recommender(source, tiny, ["Parks"]).recommend("Loop", k=1)[0].low_data


def test_unknown_input_is_rejected(model):
    with pytest.raises(ValueError, match="Unknown neighborhood"):
        model.recommend("Gotham")
    with pytest.raises(ValueError, match="Unknown activities"):
        model.recommend("Loop", ["Jousting"])


def test_offered_activities_have_enough_places_in_both_cities(model):
    for city in (model.source, model.target):
        assert (city[model.activities].sum() >= 5).all()
