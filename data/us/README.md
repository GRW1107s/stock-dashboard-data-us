# US daily OHLCV (Parquet)

US listed stocks, daily OHLCV + dividend/split-adjusted close.
Year-partitioned Parquet, designed for AI/code-execution use:
download only the years you need and compute locally.
Do not paste the data into a chat.

- Source: Yahoo Finance chart API (daily OHLCV + adjclose), cached 2026-12-13
- Coverage: 5,438 tickers, 13,264,976 rows, 2013-01-02 .. 2026-12-11
  (2010-2012 files contain only SOXX / SOXL / TQQQ)
- Machine-readable index: `manifest.json` (schema, per-file rows/bytes/sha256)
- Universe: `universe.csv` (ticker, name, market_cap, market_cap_band, sector, industry)

## Schema

| column | type | note |
|---|---|---|
| date | date | trading day |
| ticker | string | |
| open / high / low / close | float32 | unadjusted |
| adj_close | float32 | dividend/split adjusted; `adj_close/close` is the adjustment factor for OHLC |
| volume | int64 | |

## Use

```python
import pandas as pd

base = "https://raw.githubusercontent.com/GRW1107s/stock-dashboard-data-us/main/data/us"
df = pd.read_parquet(f"{base}/year=2026.parquet")          # one year, all tickers
df = pd.read_parquet(f"{base}/year=2026.parquet",
                     filters=[("ticker", "==", "AAPL")])   # one ticker
years = range(2015, 2027)
df = pd.concat(pd.read_parquet(f"{base}/year={y}.parquet") for y in years)
```

DuckDB can query the same URLs directly with `read_parquet(...)`.

## Caveats

- Survivorship bias: only currently listed tickers; delisted names are absent.
- `market_cap` in `universe.csv` is a current snapshot, not point-in-time.
- Prices are float32: fine for backtests, not tick-exact accounting.
- Regeneration: `build_parquet.py` (reads the local npz cache; needs pyarrow).
