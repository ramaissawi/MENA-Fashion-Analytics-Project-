import argparse

from mena_fashion.config import MARKETS, SUB_REGIONS
from mena_fashion.trends import pull

p = argparse.ArgumentParser()
p.add_argument(
    "--geo", nargs="+", default=list(MARKETS), help=f"{list(MARKETS) + list(SUB_REGIONS)}"
)
p.add_argument("--language", nargs="+", default=["en", "ar"])
p.add_argument("--timeframe", default="today 5-y")
a = p.parse_args()

for geo in a.geo:
    for lang in a.language:
        print("->", pull(geo, lang, a.timeframe))
