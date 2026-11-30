"""Google Trends puller with caching, retries, and anchor-term normalisation.

Trends returns values scaled 0-100 *within each request* (max 5 terms). To compare
terms across requests, every batch includes the same anchor term; each batch is then
rescaled so its anchor series matches the anchor from the first batch.
"""
from __future__ import annotations

import csv
import random
import time
from datetime import date
from pathlib import Path

import pandas as pd

from .config import ANCHOR_TERMS, RAW, TERMS_CSV

BATCH_SIZE = 4  # 4 terms + 1 anchor = Trends' 5-term limit


def load_terms(path: Path = TERMS_CSV, language: str | None = None) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [r for r in rows if language is None or r["language"] == language]


def batches(terms: list[str], anchor: str, size: int = BATCH_SIZE) -> list[list[str]]:
    terms = [t for t in terms if t != anchor]
    return [[anchor, *terms[i : i + size]] for i in range(0, len(terms), size)]


def rescale_to_anchor(frames: list[pd.DataFrame], anchor: str) -> pd.DataFrame:
    """Put every batch on the first batch's scale using the shared anchor series."""
    base = frames[0][anchor]
    out = []
    for i, df in enumerate(frames):
        anchor_sum = df[anchor].sum()
        if i == 0:
            ratio = 1.0
        else:
            ratio = base.sum() / anchor_sum if anchor_sum else float("nan")
        scaled = df.drop(columns=[anchor]) * ratio
        out.append(scaled)
    combined = pd.concat(out, axis=1)
    combined[anchor] = base
    return combined


def _fetch(pytrends, kw_list, geo, timeframe, retries=5):
    for attempt in range(retries):
        try:
            pytrends.build_payload(kw_list, geo=geo, timeframe=timeframe)
            df = pytrends.interest_over_time()
            return df.drop(columns=["isPartial"], errors="ignore")
        except Exception as exc:  # pytrends raises generic errors on 429s
            wait = (2**attempt) * 10 + random.uniform(0, 5)
            print(f"  retry {attempt + 1}/{retries} after error: {exc!r}; sleeping {wait:.0f}s")
            time.sleep(wait)
    raise RuntimeError(f"Failed to fetch {kw_list} for {geo}")


def pull(geo: str, language: str, timeframe: str = "today 5-y", pause: float = 8.0) -> Path:
    """Pull all terms of one language for one geo; cache raw batches and the combined frame."""
    from pytrends.request import TrendReq  # imported lazily so tests don't need network

    anchor = ANCHOR_TERMS[language]
    terms = [r["term"] for r in load_terms(language=language)]
    run_dir = RAW / "trends" / geo / language / date.today().isoformat()
    run_dir.mkdir(parents=True, exist_ok=True)

    pytrends = TrendReq(hl="en-US", tz=-240)  # UTC+4 (Gulf Standard Time)
    frames = []
    for i, kw in enumerate(batches(terms, anchor)):
        cache = run_dir / f"batch_{i:02d}.parquet"
        if cache.exists():
            df = pd.read_parquet(cache)
        else:
            print(f"[{geo}/{language}] batch {i}: {kw}")
            df = _fetch(pytrends, kw, geo, timeframe)
            df.to_parquet(cache)
            time.sleep(pause + random.uniform(0, 4))
        frames.append(df)

    combined = rescale_to_anchor(frames, anchor)
    out = run_dir / "combined.parquet"
    combined.to_parquet(out)
    return out
