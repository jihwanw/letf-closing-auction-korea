"""Extend yfinance daily series (Open/High/Low/Close/Volume) for the 14 control stocks, SMH and KODEX 200
from 2026-01-01 to today, append-merge into data/m7/daily_<code>.parquet (duplicates keep the newest).
Needed because the EC2 snapshot collects only treated/ETF/ADR series; controls ended 2026-08-21.
Log: data/m7/extend_daily_log.json. Run on the Mac (Yahoo reachable)."""
import os, json, datetime
import pandas as pd, yfinance as yf

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "m7")
CONTROLS = ["005380","000270","373220","006400","005490","051910","035420","035720",
            "105560","055550","207940","068270","012330","066570"]
TARGETS = [(c, f"{c}.KS") for c in CONTROLS] + [("SMH", "SMH"), ("069500", "069500.KS")]

def main():
    log = {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "series": []}
    for code, ysym in TARGETS:
        df = yf.download(ysym, start="2026-01-01", progress=False, auto_adjust=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [c[0] for c in df.columns]
        df.index = pd.to_datetime(df.index)
        path = os.path.join(BASE, f"daily_{code}.parquet")
        n_old = 0
        if os.path.exists(path):
            old = pd.read_parquet(path); old.index = pd.to_datetime(old.index)
            n_old = len(old)
            df = pd.concat([old, df]); df = df[~df.index.duplicated(keep="last")].sort_index()
        df.to_parquet(path)
        log["series"].append({"code": code, "rows_before": n_old, "rows_after": len(df),
                              "first": str(df.index.min().date()), "last": str(df.index.max().date()),
                              "nan_close": int(df["Close"].isna().sum())})
        print(code, n_old, "->", len(df), df.index.max().date(), flush=True)
    json.dump(log, open(os.path.join(BASE, "extend_daily_log.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
