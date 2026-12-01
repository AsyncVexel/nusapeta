import numpy as np
import pytest
from core.geo import haversine_km, validate_origin, with_distances, within_radius


def test_same_point_zero():
    assert haversine_km(-7.7714, 110.3775, -7.7714, 110.3775) == pytest.approx(0)


def test_equator_one_degree():
    assert haversine_km(0, 0, 0, 1) == pytest.approx(111.19508, rel=1e-6)


def test_symmetric():
    a = haversine_km(-6.2, 106.8, -6.9, 107.6)
    b = haversine_km(-6.9, 107.6, -6.2, 106.8)
    assert a == pytest.approx(b)
    assert 115 < a < 120


def test_antipodal_is_finite():
    assert np.isfinite(haversine_km(0, 0, 0, 180))


@pytest.mark.parametrize("origin", [(np.nan, 110), (91, 110), (0, 181), (0, np.inf)])
def test_invalid_origin(origin):
    with pytest.raises(ValueError):
        validate_origin(*origin)


def test_radius_and_input_not_mutated(locations):
    out = with_distances(locations, (-7.7714, 110.3775))
    close = within_radius(out, 10)
    assert len(close) == 3
    assert close["kota"].eq("Sleman").all()
    assert "jarak_km" not in locations


def test_zero_radius_keeps_exact_origin(locations):
    out = within_radius(with_distances(locations, (-7.7714, 110.3775)), 0)
    assert out["id"].tolist() == ["K-YGY-01"]


@pytest.mark.parametrize("radius", [-1, np.inf, np.nan])
def test_bad_radius(locations, radius):
    with pytest.raises(ValueError):
        within_radius(with_distances(locations, (-7.7, 110.3)), radius)
