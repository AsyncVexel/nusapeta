"""Integrasi Python-side Streamlit. Interaksi Leaflet diuji terpisah di browser."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app():
    result = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not result.exception
    return result


def widget_by_label(widgets, label):
    return next(widget for widget in widgets if widget.label == label)


def test_initial_metrics(app):
    assert [m.value for m in app.metric] == ["36", "24", "12", "12"]


def test_city_filter(app):
    widget_by_label(app.selectbox, "Kota / kawasan").select("Bandung").run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["3", "2", "1", "1"]


def test_empty_type_filter(app):
    widget_by_label(app.multiselect, "Jenis lokasi").set_value([]).run()
    assert not app.exception
    assert app.metric[0].value == "0"


def test_search_and_reset(app):
    widget_by_label(app.text_input, "Cari lokasi").set_value("__tidak_ada__").run()
    assert app.metric[0].value == "0"
    widget_by_label(app.button, "Atur ulang filter").click().run()
    assert not app.exception and app.metric[0].value == "36"


def test_radius_filter(app):
    widget_by_label(app.toggle, "Batasi radius").set_value(True).run()
    assert not app.exception
    assert app.metric[0].value == "3"


def test_unknown_query(app):
    widget_by_label(app.text_input, "Apa yang Anda cari?").set_value("xyzzzy987654").run()
    assert not app.exception
    assert any("Belum ada kecocokan kata" in info.value for info in app.info)


def test_map_modes_and_heatmap(app):
    widget_by_label(app.selectbox, "Gaya peta").select("OpenStreetMap").run()
    widget_by_label(app.toggle, "Heatmap titik").set_value(True).run()
    assert not app.exception
