"""Membaca, memvalidasi, memfilter, dan mengekspor data lokasi.

Tidak ada data pengguna yang ditulis ke disk. Koordinat memakai WGS84.
Validasi kotak Indonesia adalah pemeriksaan kewajaran, bukan uji batas negara.
"""
from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "id", "nama", "jenis", "kategori", "kota", "provinsi", "latitude",
    "longitude", "deskripsi", "status_data", "sumber",
]
OPTIONAL_COLUMNS = ["alamat", "kata_kunci"]
ALL_COLUMNS = REQUIRED_COLUMNS + OPTIONAL_COLUMNS
VALID_TYPES = {"UMKM", "Kampus"}
VALID_STATUSES = {"Contoh sintetis", "Referensi kampus", "Data pengguna"}
MAX_ROWS = 2000
MAX_BYTES = 2 * 1024 * 1024
TEXT_LIMITS = {
    "id": 40, "nama": 150, "jenis": 20, "kategori": 80, "kota": 100,
    "provinsi": 100, "deskripsi": 800, "status_data": 40,
    "sumber": 350, "alamat": 250, "kata_kunci": 300,
}


class DataValidationError(ValueError):
    """Pesan validasi yang aman ditampilkan sebagai teks di antarmuka."""


@dataclass
class Dataset:
    data: pd.DataFrame
    warnings: list[str]


def validate_locations(frame: pd.DataFrame) -> Dataset:
    """Validasi seluruh dataset; baris invalid tidak dibuang diam-diam."""
    df = frame.copy()
    df.columns = [str(c).strip() for c in df.columns]
    if df.columns.duplicated().any():
        raise DataValidationError("Nama kolom tidak boleh duplikat.")
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise DataValidationError("Kolom wajib belum ada: " + ", ".join(missing))
    if df.empty:
        raise DataValidationError("CSV harus memiliki minimal satu baris data.")
    if len(df) > MAX_ROWS:
        raise DataValidationError(f"Maksimal {MAX_ROWS} baris; ditemukan {len(df)}.")
    warnings = []
    extra = sorted(set(df.columns) - set(ALL_COLUMNS))
    if extra:
        warnings.append("Kolom tambahan diabaikan: " + ", ".join(extra[:12]))
    for col in OPTIONAL_COLUMNS:
        if col not in df:
            df[col] = ""
    df = df[ALL_COLUMNS].copy().reset_index(drop=True)
    for col in TEXT_LIMITS:
        df[col] = df[col].fillna("").astype(str).str.strip()
        if df[col].str.len().gt(TEXT_LIMITS[col]).any():
            raise DataValidationError(f"Kolom {col}: maksimum {TEXT_LIMITS[col]} karakter per sel.")
    for col in REQUIRED_COLUMNS:
        if col not in ("latitude", "longitude") and df[col].eq("").any():
            raise DataValidationError(f"Kolom {col} memiliki nilai kosong.")
    if not df["id"].str.fullmatch(r"[A-Za-z0-9_-]{1,40}").all():
        raise DataValidationError("ID hanya boleh berisi huruf, angka, garis bawah, atau tanda hubung (1–40 karakter).")
    if df["id"].duplicated().any():
        raise DataValidationError("ID duplikat. Gunakan satu ID unik untuk setiap lokasi.")
    if not df["jenis"].isin(VALID_TYPES).all():
        raise DataValidationError('Jenis hanya boleh "UMKM" atau "Kampus" (peka huruf besar).')
    if not df["status_data"].isin(VALID_STATUSES).all():
        raise DataValidationError("Status data harus Contoh sintetis, Referensi kampus, atau Data pengguna.")
    for col in ("latitude", "longitude"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if not np.isfinite(df[col].to_numpy(dtype=float)).all():
            raise DataValidationError(f"Kolom {col} harus angka hingga; bukan kosong, NaN, atau infinity. Gunakan titik desimal.")
    valid_coord = df["latitude"].between(-11.5, 6.5) & df["longitude"].between(94.0, 141.5)
    if not valid_coord.all():
        rows = ", ".join(str(i + 2) for i in df.index[~valid_coord][:5])
        raise DataValidationError(
            "Koordinat di luar pagar kewajaran Indonesia (latitude -11.5..6.5; "
            f"longitude 94..141.5), baris CSV: {rows}. Periksa apakah lat/lon tertukar."
        )
    if df.duplicated(["latitude", "longitude"]).any():
        warnings.append("Ada koordinat yang sama; marker dapat bertumpuk. Periksa kembali jika tidak disengaja.")
    return Dataset(df, warnings)


def load_locations(source: bytes | str | Path) -> Dataset:
    """Baca CSV UTF-8/UTF-8 BOM; pemisah koma. Unggahan dibatasi 2 MiB."""
    payload = source if isinstance(source, bytes) else Path(source).read_bytes()
    if len(payload) > MAX_BYTES:
        raise DataValidationError("Ukuran CSV melebihi batas 2 MiB.")
    try:
        text = payload.decode("utf-8-sig")
        header = next(csv.reader(io.StringIO(text)), [])
        header = [h.strip() for h in header]
        if len(set(header)) != len(header):
            raise DataValidationError("Nama kolom CSV duplikat.")
        df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False, on_bad_lines="error")
    except UnicodeDecodeError as exc:
        raise DataValidationError("Encoding tidak sesuai. Simpan sebagai CSV UTF-8, bukan Excel XLSX.") from exc
    except (pd.errors.ParserError, pd.errors.EmptyDataError, csv.Error) as exc:
        raise DataValidationError("CSV tidak dapat dibaca. Gunakan pemisah koma dan struktur sesuai template.") from exc
    return validate_locations(df)


def filter_locations(
    df: pd.DataFrame,
    search: str = "",
    city: str | None = None,
    types: Sequence[str] | None = None,
    category: str | None = None,
) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    if city is not None:
        mask &= df["kota"].eq(city)
    if types is not None:  # Daftar kosong berarti tidak ada jenis terpilih.
        mask &= df["jenis"].isin(types)
    if category is not None:
        mask &= df["kategori"].eq(category)
    query = search.strip()
    if query:
        corpus = df[["nama", "kategori", "kota", "provinsi", "deskripsi", "kata_kunci"]].agg(" ".join, axis=1)
        mask &= corpus.str.contains(query, case=False, regex=False, na=False)
    return df.loc[mask].copy()


def to_safe_csv(df: pd.DataFrame) -> bytes:
    """Cegah formula spreadsheet dari kolom teks; angka koordinat tetap angka."""
    safe = df.copy()
    for col in safe.select_dtypes(include=["object", "string"]).columns:
        def protect(value):
            if not isinstance(value, str):
                return value
            stripped = value.lstrip()
            if stripped.startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
                return "'" + value
            return value
        safe[col] = safe[col].map(protect)
    return safe.to_csv(index=False, lineterminator="\n").encode("utf-8-sig")


def to_geojson(df: pd.DataFrame) -> bytes:
    features = []
    for row in df.to_dict(orient="records"):
        lat, lon = float(row.pop("latitude")), float(row.pop("longitude"))
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": row,
        })
    return json.dumps(
        {"type": "FeatureCollection", "features": features},
        ensure_ascii=False, allow_nan=False, indent=2,
    ).encode("utf-8")
