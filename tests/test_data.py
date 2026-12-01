import json
import numpy as np
import pandas as pd
import pytest
from core.data import (
    ALL_COLUMNS, MAX_BYTES, DataValidationError, filter_locations,
    load_locations, to_geojson, to_safe_csv, validate_locations,
)


def test_sample_integrity(locations):
    assert len(locations) == 36
    assert locations["jenis"].value_counts().to_dict() == {"UMKM": 24, "Kampus": 12}
    assert locations["kota"].nunique() == 12
    assert locations["id"].is_unique
    assert locations.loc[locations.jenis.eq("UMKM"), "nama"].str.endswith("(Demo)").all()


def test_required_column(locations):
    with pytest.raises(DataValidationError, match="Kolom wajib"):
        validate_locations(locations.drop(columns="nama"))


def test_optional_columns(locations):
    out = validate_locations(locations.drop(columns=["alamat", "kata_kunci"]))
    assert out.data["alamat"].eq("").all()


def test_extra_columns_warn(locations):
    frame = locations.assign(rahasia="tidak digunakan")
    out = validate_locations(frame)
    assert "rahasia" not in out.data.columns
    assert out.warnings


def test_empty_dataset(locations):
    with pytest.raises(DataValidationError, match="minimal"):
        validate_locations(locations.iloc[:0])


def test_duplicate_id(locations):
    locations.loc[1, "id"] = locations.loc[0, "id"]
    with pytest.raises(DataValidationError, match="ID duplikat"):
        validate_locations(locations)


def test_id_restricts_markup(locations):
    locations.loc[0, "id"] = "<script>"
    with pytest.raises(DataValidationError, match="ID hanya"):
        validate_locations(locations)


@pytest.mark.parametrize("col,value", [
    ("jenis", "Toko"), ("status_data", "Dijamin benar"), ("nama", " "),
    ("sumber", ""), ("deskripsi", "x" * 801),
])
def test_invalid_fields(locations, col, value):
    locations.loc[0, col] = value
    with pytest.raises(DataValidationError):
        validate_locations(locations)


@pytest.mark.parametrize("col,value", [
    ("latitude", np.nan), ("latitude", float("inf")), ("longitude", -float("inf")),
    ("latitude", 110.3), ("longitude", -7.8), ("latitude", 7.0),
    ("longitude", 150.0),
])
def test_invalid_coordinates(locations, col, value):
    locations.loc[0, col] = value
    with pytest.raises(DataValidationError):
        validate_locations(locations)


def test_numeric_text_is_parsed(locations):
    frame = locations.astype(str)
    assert validate_locations(frame).data["latitude"].dtype.kind == "f"


def test_duplicate_coordinate_warns_not_drops(locations):
    locations.loc[1, ["latitude", "longitude"]] = locations.loc[0, ["latitude", "longitude"]].values
    out = validate_locations(locations)
    assert len(out.data) == 36 and out.warnings


def test_too_many_rows(locations):
    with pytest.raises(DataValidationError, match="Maksimal"):
        validate_locations(pd.concat([locations] * 56, ignore_index=True))


def test_too_large_file():
    with pytest.raises(DataValidationError, match="2 MiB"):
        load_locations(b"x" * (MAX_BYTES + 1))


@pytest.mark.parametrize("payload", [b"", b"\xff\xfe\xff", b"id,id\na,b\n", b"id;nama\na;b\n"])
def test_bad_csv(payload):
    with pytest.raises(DataValidationError):
        load_locations(payload)


def test_utf8_bom_roundtrip(locations):
    out = load_locations(to_safe_csv(locations)).data
    assert out["id"].tolist() == locations["id"].tolist()
    assert list(out.columns) == ALL_COLUMNS


def test_filters_combine(locations):
    out = filter_locations(locations, city="Bandung", types=["UMKM"], category="Kuliner")
    assert out["id"].tolist() == ["U-BDG-01"]


def test_empty_type_selection_means_empty(locations):
    assert filter_locations(locations, types=[]).empty


def test_search_is_case_insensitive_and_literal(locations):
    assert not filter_locations(locations, search="kOpI").empty
    assert filter_locations(locations, search="[.*]").empty


def test_export_formula_protection(locations):
    locations.loc[0, "nama"] = '=HYPERLINK("https://example.org","x")'
    text = to_safe_csv(locations).decode("utf-8-sig")
    reread = pd.read_csv(__import__("io").StringIO(text))
    assert reread.loc[0, "nama"].startswith("'=")
    assert isinstance(reread.loc[0, "latitude"], float)
    assert reread.loc[3, "latitude"] < 0


def test_geojson_lon_lat_order(locations):
    obj = json.loads(to_geojson(locations))
    p = locations.iloc[0]
    assert obj["features"][0]["geometry"]["coordinates"] == [p.longitude, p.latitude]
    assert len(obj["features"]) == 36


def test_export_empty(locations):
    assert json.loads(to_geojson(locations.iloc[:0]))["features"] == []
    assert "latitude" in to_safe_csv(locations.iloc[:0]).decode("utf-8-sig")
