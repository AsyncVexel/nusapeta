import numpy as np
import pytest
from core.recommender import ContentRecommender


@pytest.fixture
def model(locations):
    return ContentRecommender.fit(locations)


def test_relevant_result_first(model):
    out = model.recommend("batik tulis pewarna alami", (-7.7714, 110.3775))
    assert out.iloc[0]["id"] == "U-YGY-02"
    assert "batik" in out.iloc[0]["kata_cocok"] or "pewarna" in out.iloc[0]["kata_cocok"]


def test_coffee_near_origin(model):
    out = model.recommend("kopi wifi belajar", (-7.7714, 110.3775))
    assert out.iloc[0]["id"] == "U-YGY-01"


@pytest.mark.parametrize("query", ["", "     ", "xyzzzy987654", "dan untuk yang di"])
def test_abstains_without_vocabulary(model, query):
    assert model.recommend(query, (-7.7714, 110.3775)).empty


def test_candidate_filter_respected(model):
    out = model.recommend("kopi", (-7.7714, 110.3775), candidate_ids=["U-BDG-01"])
    assert out["id"].tolist() == ["U-BDG-01"]
    assert model.recommend("kopi", (-7.7714, 110.3775), candidate_ids=[]).empty


def test_candidate_without_text_match_excluded(model):
    assert model.recommend("noken", (-7.7714, 110.3775), candidate_ids=["K-YGY-01"], text_weight=0).empty


def test_score_formula_and_bounds(model):
    out = model.recommend("kopi", (-7.7714, 110.3775), text_weight=0.6, top_k=6)
    assert np.allclose(out["skor_total"], 0.6*out["skor_teks"] + 0.4*out["skor_jarak"])
    assert np.allclose(out["skor_jarak"], 1 / (1 + out["jarak_km"] / 5))
    assert out["skor_total"].between(0, 1).all()
    assert out["skor_total"].is_monotonic_decreasing


def test_deterministic(model):
    a = model.recommend("cetak poster", (-6.2, 106.8))
    b = model.recommend("cetak poster", (-6.2, 106.8))
    assert a.equals(b)


@pytest.mark.parametrize("kwargs", [
    {"text_weight": -0.1}, {"text_weight": 1.1}, {"text_weight": np.nan},
    {"top_k": 0}, {"top_k": 1.2}, {"distance_scale_km": 0},
])
def test_invalid_parameters(model, kwargs):
    with pytest.raises(ValueError):
        model.recommend("kopi", (-7.7714, 110.3775), **kwargs)


def test_query_length(model):
    with pytest.raises(ValueError):
        model.recommend("x" * 241, (-7.7714, 110.3775))


def test_empty_training_data(locations):
    with pytest.raises(ValueError):
        ContentRecommender.fit(locations.iloc[:0])
