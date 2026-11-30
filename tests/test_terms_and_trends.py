import pandas as pd

from mena_fashion.config import ANCHOR_TERMS
from mena_fashion.trends import batches, load_terms, rescale_to_anchor


def test_terms_file_is_valid():
    rows = load_terms()
    assert len(rows) >= 30
    assert {r["language"] for r in rows} == {"en", "ar"}
    terms = [r["term"] for r in rows]
    assert len(terms) == len(set(terms)), "duplicate terms"


def test_batches_include_anchor_and_respect_limit():
    bs = batches(["a", "b", "c", "d", "e", "dress"], anchor="dress")
    assert all(b[0] == "dress" and len(b) <= 5 for b in bs)
    assert sum(len(b) - 1 for b in bs) == 5


def test_rescale_matches_anchor_scale():
    idx = pd.date_range("2024-01-07", periods=3, freq="W")
    b1 = pd.DataFrame({"dress": [100, 80, 60], "abaya": [50, 40, 30]}, index=idx)
    b2 = pd.DataFrame({"dress": [50, 40, 30], "kaftan": [20, 10, 10]}, index=idx)  # half scale
    out = rescale_to_anchor([b1, b2], "dress")
    assert list(out["kaftan"]) == [40, 20, 20]
    assert ANCHOR_TERMS["ar"]
