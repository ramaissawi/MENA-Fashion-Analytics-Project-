"""Shared paths and market definitions."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
SNAPSHOTS = DATA / "snapshots"
TERMS_CSV = ROOT / "config" / "terms.csv"

# Google Trends geo codes. Sub-regions give the spatial angle.
MARKETS = {
    "AE": "United Arab Emirates",
    "SA": "Saudi Arabia",
    "KW": "Kuwait",
    "QA": "Qatar",
}
SUB_REGIONS = {
    "AE-DU": "Dubai",
    "AE-AZ": "Abu Dhabi",
    "SA-01": "Riyadh Province",
    "SA-02": "Makkah Province (incl. Jeddah)",
}

# A broad term included in every Trends request so batches can be rescaled
# onto one common scale (Trends normalises each request to its own max = 100).
ANCHOR_TERMS = {"en": "dress", "ar": "فستان"}
