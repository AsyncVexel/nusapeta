"""Jarak great-circle (Haversine), bukan jarak jalan atau waktu tempuh."""
from __future__ import annotations

import numpy as np
import pandas as pd

EARTH_RADIUS_KM = 6371.0088


def validate_origin(latitude: float, longitude: float) -> tuple[float, float]:
    lat, lon = float(latitude), float(longitude)
    if not np.isfinite([lat, lon]).all() or not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Titik acuan harus berupa latitude/longitude hingga yang valid.")
    return lat, lon


def haversine_km(lat1, lon1, lat2, lon2):
    """Menerima angka atau array NumPy; urutan argumen selalu lat, lon."""
    a_lat, a_lon, b_lat, b_lon = [np.radians(np.asarray(v, dtype=float)) for v in (lat1, lon1, lat2, lon2)]
    dlat, dlon = b_lat - a_lat, b_lon - a_lon
    a = np.sin(dlat / 2) ** 2 + np.cos(a_lat) * np.cos(b_lat) * np.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def with_distances(df: pd.DataFrame, origin: tuple[float, float]) -> pd.DataFrame:
    lat, lon = validate_origin(*origin)
    out = df.copy()
    out["jarak_km"] = haversine_km(lat, lon, out["latitude"].to_numpy(), out["longitude"].to_numpy())
    return out


def within_radius(df: pd.DataFrame, radius_km: float) -> pd.DataFrame:
    if not np.isfinite(radius_km) or radius_km < 0:
        raise ValueError("Radius harus angka nonnegatif yang hingga.")
    if "jarak_km" not in df:
        raise ValueError("Hitung jarak terlebih dahulu dengan with_distances().")
    return df.loc[df["jarak_km"] <= radius_km].copy()
