# MENA Fashion Trend & Demand Forecaster

> Results go here first (3–4 sentences with real numbers) once the MVP ships.

End-to-end project that detects fashion trends across GCC markets (UAE, Saudi Arabia,
Kuwait, Qatar) and turns them into 8-week demand forecasts.

## Validated vs simulated

| Component | Data | Label |
|---|---|---|
| Forecasting engine | H&M Kaggle transactions | Validated |
| Search-signal experiment | H&M + Google Trends (Sweden/Europe) | Validated |
| GCC trend radar | Google Trends, EN + AR | Validated (backtested labels) |
| GCC market tracker | Own snapshots of public e-commerce listings | Real data, descriptive |
| Allocation demo | Trend index + population + mall locations | Simulated |

## Repo layout

```
config/terms.csv            English + Arabic search terms by category
src/mena_fashion/trends.py  Google Trends puller (cached, anchor-normalised)
src/mena_fashion/scraper/   Listing snapshot framework + one adapter per site
scripts/                    Entry points used by GitHub Actions
data/raw/                   Cached raw pulls (Parquet)
data/snapshots/             Daily listing snapshots (Parquet)
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
python scripts/pull_trends.py --geo AE --timeframe "today 5-y"
python scripts/run_scraper.py --site example
```
