"""Polite listing-snapshot framework.

Each site gets an adapter that yields Listing records for a set of category pages.
The runner checks robots.txt, rate-limits requests, and writes one Parquet file per
site per day to data/snapshots/<site>/<YYYY-MM-DD>.parquet.
"""
from __future__ import annotations

import random
import time
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from urllib import robotparser
from urllib.parse import urljoin

import pandas as pd
import requests

from ..config import SNAPSHOTS

USER_AGENT = "mena-fashion-research-bot/0.1 (student portfolio project; contact: YOUR_EMAIL)"


@dataclass
class Listing:
    site: str
    category: str
    product_id: str
    title: str
    brand: str | None
    price: float | None
    original_price: float | None
    currency: str | None
    in_stock: bool | None
    url: str
    scraped_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def markdown_pct(self) -> float | None:
        if self.price and self.original_price and self.original_price > 0:
            return round(1 - self.price / self.original_price, 4)
        return None


class SiteAdapter:
    """Subclass per site. Implement parse_category()."""

    name: str = "base"
    base_url: str = ""
    categories: dict[str, str] = {}  # category label -> relative URL
    min_delay: float = 3.0
    max_pages: int = 5

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self._robots = robotparser.RobotFileParser(urljoin(self.base_url, "/robots.txt"))
        try:
            self._robots.read()
        except Exception:
            self._robots = None

    def allowed(self, url: str) -> bool:
        return True if self._robots is None else self._robots.can_fetch(USER_AGENT, url)

    def get(self, url: str) -> requests.Response | None:
        if not self.allowed(url):
            print(f"  robots.txt disallows {url}; skipping")
            return None
        time.sleep(self.min_delay + random.uniform(0, 2))
        resp = self.session.get(url, timeout=30)
        resp.raise_for_status()
        return resp

    def parse_category(self, category: str, url: str) -> Iterator[Listing]:
        raise NotImplementedError

    def scrape(self) -> Iterator[Listing]:
        for category, path in self.categories.items():
            yield from self.parse_category(category, urljoin(self.base_url, path))


def run_adapter(adapter: SiteAdapter) -> str:
    rows = []
    for listing in adapter.scrape():
        row = asdict(listing)
        row["markdown_pct"] = listing.markdown_pct
        rows.append(row)
    out_dir = SNAPSHOTS / adapter.name
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{datetime.now(timezone.utc).date().isoformat()}.parquet"
    pd.DataFrame(rows).to_parquet(out, index=False)
    print(f"Wrote {len(rows)} listings to {out}")
    return str(out)
