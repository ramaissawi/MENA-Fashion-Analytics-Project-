import argparse

from mena_fashion.scraper import run_adapter
from mena_fashion.scraper.example_site import ADAPTERS

p = argparse.ArgumentParser()
p.add_argument("--site", nargs="+", default=list(ADAPTERS))
a = p.parse_args()

for site in a.site:
    run_adapter(ADAPTERS[site]())
