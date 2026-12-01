"""Komponen Folium; seluruh teks pengguna di-escape sebelum menjadi HTML."""
from __future__ import annotations

from html import escape
from pathlib import Path
import json

import folium
import pandas as pd
from branca.element import Element
from folium.plugins import HeatMap, MarkerCluster

GREEN = "#27644C"
ORANGE = "#CF7A3D"
BASEMAP_PATH = Path(__file__).resolve().parents[1] / "data" / "basemap.geojson"


def directions_url(latitude: float, longitude: float) -> str:
    # Hanya koordinat numerik, tidak menerima URL dari file unggahan.
    return f"https://www.google.com/maps/dir/?api=1&destination={float(latitude):.6f},{float(longitude):.6f}"


def escape_map_text(value) -> str:
    """HTML entities juga menetralkan interpolasi template literal JS Folium."""
    return (escape(str(value), quote=True).replace("$", "&#36;")
            .replace("`", "&#96;").replace("\\", "&#92;"))


def popup_html(row: dict) -> str:
    e = lambda key: escape_map_text(row.get(key, ""))
    color = GREEN if row["jenis"] == "UMKM" else ORANGE
    return (
        '<div style="font-family:Arial,sans-serif;width:245px;padding:7px;color:#243a30;line-height:1.5">'
        f'<div style="font-size:10px;letter-spacing:1px;color:{color};font-weight:700">{e("jenis")} / {e("kategori")}</div>'
        f'<h3 style="font-size:17px;margin:8px 0">{e("nama")}</h3>'
        f'<p style="font-size:12px;margin:0 0 8px">{e("kota")} · {e("provinsi")}</p>'
        f'<p style="font-size:12px">{e("deskripsi")}</p>'
        f'<p style="font-size:10px;color:#67796d">{e("status_data")} · verifikasi sebelum digunakan.</p>'
        f'<a href="{directions_url(row["latitude"], row["longitude"])}" target="_blank" rel="noopener noreferrer" '
        'style="color:#27644c;font-size:12px">Lihat arah di Google Maps ↗</a></div>'
    )


def marker_icon(kind: str, selected: bool = False) -> folium.DivIcon:
    color = GREEN if kind == "UMKM" else ORANGE
    path = (
        '<path d="M5 10h14M6 10v9h12v-9M4 10l2-5h12l2 5M10 19v-5h4v5"/>'
        if kind == "UMKM" else
        '<path d="M3 9l9-5 9 5-9 5-9-5zM6 11v6c4 3 8 3 12 0v-6M21 9v7"/>'
    )
    ring = "0 0 0 5px #ffffffaa,0 3px 10px #123c3529" if selected else "0 2px 6px #123c3520"
    return folium.DivIcon(
        icon_size=(34, 34), icon_anchor=(17, 17), class_name="nusa-marker",
        html=f'<div style="width:30px;height:30px;border:2px solid white;border-radius:50%;background:{color};box-shadow:{ring};display:flex;align-items:center;justify-content:center">'
             f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{path}</svg></div>',
    )


def build_map(
    data: pd.DataFrame,
    selected_id: str | None = None,
    basemap: str = "Kontur lokal",
    heatmap: bool = False,
    origin: tuple[float, float] | None = None,
    radius_km: float | None = None,
    focus: bool = False,
) -> folium.Map:
    m = folium.Map(
        location=[-2.2, 118.0], zoom_start=4, tiles=None, control_scale=True,
        min_zoom=3, max_zoom=18, prefer_canvas=True, zoom_control=True,
    )
    # Folium 0.20 menerapkan min_zoom/max_zoom ke TileLayer, bukan Map.
    # Tanpa tile, MarkerCluster memerlukan maxZoom yang eksplisit pada Map.
    m.options.update(min_zoom=3, max_zoom=18)
    m.get_root().header.add_child(Element('''<style>
      .leaflet-container{background:#eaf1ed!important;font-family:Arial,sans-serif}
      .leaflet-control-zoom a{color:#27644c!important}
      .leaflet-popup-content-wrapper{border-radius:14px}
      .leaflet-tooltip{border:1px solid #dbe4db;border-radius:7px;box-shadow:0 2px 8px #123c3515}
    </style>'''))
    if basemap == "OpenStreetMap":
        folium.TileLayer(
            tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
            attr='© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
            name="OpenStreetMap", max_zoom=19,
        ).add_to(m)
    else:
        background = json.loads(BASEMAP_PATH.read_text(encoding="utf-8"))
        folium.GeoJson(
            background, name="Kontur Natural Earth (1:110m)", control=False,
            style_function=lambda feature: {
                "fillColor": "#d6e1ca" if feature["properties"]["name"] == "Indonesia" else "#edf0e8",
                "color": "#bacdb7", "weight": 0.8, "fillOpacity": 0.9,
            },
        ).add_to(m)
        m.get_root().html.add_child(Element(
            '<div style="position:absolute;bottom:22px;right:8px;z-index:900;background:#ffffffd9;padding:3px 6px;font:10px Arial;color:#576b5e;border-radius:4px">'
            'Made with Natural Earth · kontur ilustratif</div>'
        ))
    # Satu cluster gabungan mencegah dua jenis saling menutupi pada zoom nasional.
    group = folium.FeatureGroup(name="Lokasi (hasil filter)", show=True).add_to(m)
    cluster = MarkerCluster(
        name="Kelompok lokasi", control=False,
        options={"disableClusteringAtZoom": 12, "showCoverageOnHover": False, "maxClusterRadius": 38},
        icon_create_function=f'''function(cluster) {{
          var markers = cluster.getAllChildMarkers();
          var u = markers.some(function(m) {{ return m.options.nusaKind === "UMKM"; }});
          var k = markers.some(function(m) {{ return m.options.nusaKind === "Kampus"; }});
          var bg = u ? "{GREEN}" : "{ORANGE}";
          var border = (u && k) ? "{ORANGE}" : "#ffffffcc";
          return L.divIcon({{html:'<div style="width:34px;height:34px;border:3px solid '+border+';border-radius:50%;background:'+bg+';color:white;font:600 13px Arial;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px #183d2926">'+markers.length+'</div>',className:'nusa-cluster',iconSize:[40,40],iconAnchor:[20,20]}});
        }}''',
    ).add_to(group)
    for row in data.to_dict(orient="records"):
        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            tooltip=escape_map_text(f'{row["id"]} · {row["nama"]}'),
            popup=folium.Popup(popup_html(row), max_width=290),
            icon=marker_icon(row["jenis"], row["id"] == selected_id),
            nusa_kind=row["jenis"],
        ).add_to(cluster)
    if heatmap and not data.empty:
        HeatMap(
            data[["latitude", "longitude"]].values.tolist(), name="Kepadatan titik contoh",
            radius=25, blur=20, min_opacity=0.2,
            gradient={0.3: "#c4dcc1", 0.65: "#78ab7a", 1.0: "#29664c"},
        ).add_to(m)
    if origin is not None and radius_km is not None:
        folium.Circle(
            location=origin, radius=radius_km * 1000, color=GREEN,
            weight=1.5, dash_array="5 6", fill=True, fill_opacity=0.04,
            tooltip="Radius garis lurus dari titik acuan",
        ).add_to(m)
        folium.CircleMarker(location=origin, radius=5, color="#14372A", fill=True, fill_opacity=1, tooltip="Titik acuan").add_to(m)
    if focus and selected_id in set(data["id"]):
        point = data.loc[data["id"].eq(selected_id)].iloc[0]
        m.location = [float(point["latitude"]), float(point["longitude"])]
        m.options["zoom"] = 15 if basemap == "OpenStreetMap" else 13
    elif not data.empty:
        if len(data) == 1:
            m.location = data[["latitude", "longitude"]].iloc[0].tolist()
            m.options["zoom"] = 13
        else:
            m.fit_bounds(
                [data[["latitude", "longitude"]].min().tolist(), data[["latitude", "longitude"]].max().tolist()],
                padding=(40, 40), max_zoom=13,
            )
    folium.LayerControl(position="topright", collapsed=True).add_to(m)
    return m
