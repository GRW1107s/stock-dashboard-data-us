# marketcap

米国株(全上場・ETF除外)の時価総額データ置き場。

- `data/latest.csv` — 最新の時価総額(ticker, market_cap, price)
- `data/quarterly/YYYYQn.csv` — 四半期末時点の時価総額(終値 x 発行済株式数)
- `fetch_marketcap.py` — 取得スクリプト(Yahoo Finance / yfinance)

```
pip install -r marketcap/requirements.txt
python marketcap/fetch_marketcap.py latest
python marketcap/fetch_marketcap.py quarterly 2015
```

注意: 過去の株数は yfinance の `get_shares_full` に依存し、取れない銘柄は欠損になる。
`screener-archive/` の `market_cap` 列は「現在の銘柄一覧から再構成した値」で、本ディレクトリの値とは別物。
