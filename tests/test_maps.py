import json
from core.maps import build_map, popup_html, directions_url, BASEMAP_PATH


def test_popup_escapes_user_content(locations):
    row = locations.iloc[0].to_dict()
    row["nama"] = '<script>alert("xss")</script>'
    output = popup_html(row)
    assert "<script>" not in output
    assert "&lt;script&gt;" in output
    assert 'rel="noopener noreferrer"' in output


def test_folium_template_literal_injection_neutralized(locations):
    frame = locations.iloc[:1].copy()
    frame.loc[frame.index[0], "nama"] = '${window.__nusa_xss=1} ` backslash \\ <script>alert(1)</script>'
    output = build_map(frame).get_root().render()
    assert '${window.__nusa_xss' not in output
    assert '&#36;{window.__nusa_xss=1}' in output
    assert '<script>alert(1)</script>' not in output


def test_directions_only_coordinates():
    assert directions_url(-7.77, 110.37) == "https://www.google.com/maps/dir/?api=1&destination=-7.770000,110.370000"


def test_local_map_does_not_request_osm_tiles(locations):
    output = build_map(locations).get_root().render()
    assert "tile.openstreetmap.org" not in output
    assert "Natural Earth" in output and "markerClusterGroup" in output


def test_local_map_has_maxzoom_for_markercluster(locations):
    # Regresi: tanpa maxZoom, MarkerCluster gagal pada basemap tanpa tile.
    m = build_map(locations)
    assert m.options["max_zoom"] == 18
    assert '"maxZoom": 18' in m.get_root().render()


def test_osm_attribution_and_heatmap(locations):
    output = build_map(locations, basemap="OpenStreetMap", heatmap=True).get_root().render()
    assert "openstreetmap.org/copyright" in output
    assert "heatLayer" in output


def test_empty_map_and_radius(locations):
    output = build_map(locations.iloc[:0], origin=(-7.77, 110.37), radius_km=5).get_root().render()
    assert "5000" in output


def test_focus_selected_point(locations):
    m = build_map(locations, selected_id="U-BDG-01", focus=True)
    row = locations.loc[locations.id.eq("U-BDG-01")].iloc[0]
    assert m.location == [row.latitude, row.longitude]


def test_local_geometry_valid():
    obj = json.loads(BASEMAP_PATH.read_text())
    assert obj["type"] == "FeatureCollection"
    assert any(f["properties"]["name"] == "Indonesia" for f in obj["features"])
