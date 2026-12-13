#!/usr/bin/env python3
"""米国株の時価総額を取得して保存する。

  python marketcap/fetch_marketcap.py latest            # 最新値 -> data/latest.csv
  python marketcap/fetch_marketcap.py quarterly 2015    # 2015年以降の四半期末値 -> data/quarterly/YYYYQn.csv

銘柄は tickers.txt(空白/改行区切り)があればそれ、無ければ NASDAQ Trader の
上場銘柄一覧(米国全上場、ETF除外)を使う。
過去の時価総額 = 四半期末終値 x その時点の発行済株式数(yfinance の get_shares_full)。
株数が取れない銘柄は欠損(空欄)にする。
"""
import sys, io, datetime as dt
from pathlib import Path
import pandas as pd
import yfinance as yf

HERE = Path(__file__).parent
DATA = HERE / "data"

def tickers():
    f = HERE / "tickers.txt"
    if f.exists():
        return f.read_text().split()
    import requests
    out = []
    for name in ("nasdaqlisted", "otherlisted"):
        txt = requests.get(f"https://www.nasdaqtrader.com/dynamic/symdir/{name}.txt", timeout=30).text
        df = pd.read_csv(io.StringIO(txt), sep="|")
        df = df[df.iloc[:, 0].notna() & ~df.iloc[:, 0].astype(str).str.startswith("File Creation")]
        if "ETF" in df.columns:
            df = df[df["ETF"] == "N"]
        if "Test Issue" in df.columns:
            df = df[df["Test Issue"] == "N"]
        sym = "Symbol" if "Symbol" in df.columns else "ACT Symbol"
        out += df[sym].astype(str).str.replace(".", "-", regex=False).tolist()
    return sorted(set(out))

def latest():
    rows = []
    for t in tickers():
        try:
            fi = yf.Ticker(t).fast_info
            rows.append({"ticker": t, "market_cap": fi["marketCap"], "price": fi["lastPrice"]})
        except Exception as e:
            print(f"skip {t}: {e}", file=sys.stderr)
    df = pd.DataFrame(rows).dropna(subset=["market_cap"]).sort_values("market_cap", ascending=False)
    df.insert(0, "date", dt.date.today().isoformat())
    DATA.mkdir(exist_ok=True)
    df.to_csv(DATA / "latest.csv", index=False)
    print(f"latest: {len(df)} rows")

def quarterly(start_year):
    qends = pd.date_range(f"{start_year}-01-01", dt.date.today(), freq="QE")
    ts = tickers()
    px = yf.download(ts, start=f"{start_year}-01-01", auto_adjust=False, progress=False)["Close"]
    rows = {q: [] for q in qends}
    for t in ts:
        try:
            sh = yf.Ticker(t).get_shares_full(start=f"{start_year-1}-01-01")
            if sh is None or sh.empty or t not in px:
                continue
            sh = sh[~sh.index.duplicated(keep="last")].sort_index()
            sh.index = sh.index.tz_localize(None)
            for q in qends:
                p = px[t][:q].dropna()
                s = sh[:q]
                if p.empty or s.empty:
                    continue
                rows[q].append({"ticker": t, "quarter_end": q.date().isoformat(),
                                "close": round(float(p.iloc[-1]), 4),
                                "shares": int(s.iloc[-1]),
                                "market_cap": float(p.iloc[-1]) * float(s.iloc[-1])})
        except Exception as e:
            print(f"skip {t}: {e}", file=sys.stderr)
    (DATA / "quarterly").mkdir(parents=True, exist_ok=True)
    for q, r in rows.items():
        if r:
            pd.DataFrame(r).sort_values("market_cap", ascending=False).to_csv(
                DATA / "quarterly" / f"{q.year}Q{q.quarter}.csv", index=False)
    print("quarterly done")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "latest"
    latest() if mode == "latest" else quarterly(int(sys.argv[2]) if len(sys.argv) > 2 else 2015)
