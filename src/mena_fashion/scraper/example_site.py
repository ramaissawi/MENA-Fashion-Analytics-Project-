"""Template adapter. Copy this file per site and fill in the TODOs.

Before writing an adapter: read the site's terms of service and robots.txt. Many
sites load products from a JSON endpoint; check the browser's Network tab, since
parsing JSON is far more stable than parsing HTML.
"""
from __future__ import annotations

from collections.abc import Iterator

from bs4 import BeautifulSoup

from .base import Listing, SiteAdapter


class ExampleSite(SiteAdapter):
    name = "example"
    base_url = "https://example.com"  # TODO: real site
    categories = {
        "abayas": "/women/abayas",  # TODO: real category paths
        "dresses": "/women/dresses",
        "sneakers": "/men/sneakers",
    }

    def parse_category(self, category: str, url: str) -> Iterator[Listing]:
        for page in range(1, self.max_pages + 1):
            resp = self.get(f"{url}?page={page}")
            if resp is None:
                return
            soup = BeautifulSoup(resp.text, "html.parser")
            cards = soup.select("div.product-card")  # TODO: real selector
            if not cards:
                return
            for card in cards:
                title = card.select_one(".title")
                yield Listing(
                    site=self.name,
                    category=category,
                    product_id=card.get("data-id", ""),
                    title=title.get_text(strip=True) if title else "",
                    brand=None,
                    price=None,
                    original_price=None,
                    currency="AED",
                    in_stock=None,
                    url=url,
                )


ADAPTERS = {"example": ExampleSite}
