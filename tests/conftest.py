from pathlib import Path
import pytest
from core.data import load_locations

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def locations():
    return load_locations(ROOT / "data/lokasi.csv").data
