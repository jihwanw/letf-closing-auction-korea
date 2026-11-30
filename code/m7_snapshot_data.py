"""
M7 data snapshot — perishable intraday bars + daily series (no DataGuide).

Motivation: yfinance 5m bars = rolling ~60d window; the single-stock LETF launch era
(2026-05-27) is being erased daily. Snapshot everything NOW, then re-run daily/weekly
to extend forward (append mode). Sources: Yahoo Finance (bars), Naver Finance (ETF
universe + AUM snapshot). All timestamps KST from exchange.

Outputs under data/m7/:
  universe_YYYYMMDD.csv          ETF universe snapshot (name, code, marketSum)
  bars5m_<ticker>.parquet        5m bars, deduped-append across snapshots
  daily_<ticker>.parquet         daily OHLCV since 2026-01-01
  SNAPSHOT_LOG.md                what was collected when (data snapshot discipline)
"""
import os, re, datetime, warnings
import pandas as pd
import requests
import yfinance as yf

warnings.filterwarnings("ignore")
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "m7")
os.makedirs(BASE, exist_ok=True)
TODAY = datetime.date.today().strftime("%Y%m%d")

# ---------- 1. ETF universe from Naver ----------
def get_universe():
    url = "https://finance.naver.com/api/sise/etfItemList.nhn"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    items = r.json()["result"]["etfItemList"]
    df = pd.DataFrame(items)
    df.to_csv(os.path.join(BASE, f"universe_{TODAY}.csv"), index=False)
    lev = df[df.itemname.str.contains("레버리지|2X")]
    single = lev[lev.itemname.str.contains("단일종목")]
    index_lev = lev[lev.itemname.str.contains("200|코스닥|코스피")]
    return df, single, index_lev

# ---------- 2. bars ----------
def append_parquet(df, path):
    if df is None or len(df) == 0:
        return 0
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    if os.path.exists(path):
        old = pd.read_parquet(path)
        df = pd.concat([old, df])
        df = df[~df.index.duplicated(keep="last")].sort_index()
    df.to_parquet(path)
    return len(df)

def snap_ticker(code, tag):
    """code: 6-char KRX code -> yahoo .KS; collect 5m (60d) + daily (YTD)."""
    ysym = f"{code}.KS"
    n5 = nd = 0
    try:
        b5 = yf.download(ysym, period="60d", interval="5m", progress=False, auto_adjust=False)
        n5 = append_parquet(b5, os.path.join(BASE, f"bars5m_{code}.parquet"))
    except Exception as e:
        print(f"  {ysym} 5m FAIL: {e}")
    try:
        bd = yf.download(ysym, start="2026-01-01", progress=False, auto_adjust=False)
        nd = append_parquet(bd, os.path.join(BASE, f"daily_{code}.parquet"))
    except Exception as e:
        print(f"  {ysym} daily FAIL: {e}")
    print(f"  {tag} {code}: 5m rows total={n5}, daily rows total={nd}", flush=True)
    return n5, nd

# ---------- 3. Naver investor-type flow history (full since listing) ----------
def snap_naver_trend(code):
    """개인/기관/외국인 일별 순매수 — 상장일부터 전체. append+dedup parquet."""
    rows, page = [], 1
    while page <= 10:
        u = f"https://m.stock.naver.com/api/stock/{code}/trend?pageSize=60&page={page}"
        r = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        if r.status_code != 200 or not r.text.strip().startswith("["):
            break
        j = r.json()
        if not j:
            break
        rows += j
        if len(j) < 60:
            break
        page += 1
    if not rows:
        return 0
    df = pd.DataFrame(rows)
    for c in ["foreignerPureBuyQuant", "organPureBuyQuant", "individualPureBuyQuant",
              "closePrice", "accumulatedTradingVolume"]:
        if c in df:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(r"[+,%]", "", regex=True),
                                  errors="coerce")
    df = df.set_index("bizdate").sort_index()
    df = df[~df.index.duplicated(keep="last")]
    path = os.path.join(BASE, f"invflow_{code}.parquet")
    if os.path.exists(path):
        old = pd.read_parquet(path)
        df = pd.concat([old, df])
        df = df[~df.index.duplicated(keep="last")].sort_index()
    df.to_parquet(path)
    return len(df)

# ---------- 4. Daum listed share count (prospective daily) ----------
def snap_daum_shares(codes):
    """상장좌수 스냅샷 — 이력 미제공이므로 매 실행마다 당일 값을 축적."""
    recs = []
    for code in codes:
        try:
            u = f"https://finance.daum.net/api/quotes/A{code}?summary=false"
            r = requests.get(u, headers={"User-Agent": "Mozilla/5.0",
                                         "Referer": f"https://finance.daum.net/quotes/A{code}"},
                             timeout=15)
            j = r.json()
            recs.append({"date": TODAY, "code": code,
                         "listedShareCount": j.get("listedShareCount"),
                         "tradePrice": j.get("tradePrice")})
        except Exception as e:
            print(f"  daum shares {code} FAIL: {e}")
    path = os.path.join(BASE, "shares_daily.csv")
    df = pd.DataFrame(recs)
    if os.path.exists(path):
        old = pd.read_csv(path, dtype={"code": str})
        df = pd.concat([old, df]).drop_duplicates(subset=["date", "code"], keep="last")
    df.to_csv(path, index=False)
    return len(recs)

def main():
    df, single, index_lev = get_universe()
    print(f"universe: {len(df)} ETFs, single-stock leveraged: {len(single)}")
    log = [f"## snapshot {TODAY} ({datetime.datetime.now().isoformat(timespec='seconds')})",
           f"- universe rows: {len(df)}, single-stock LETF: {len(single)}"]
    # underlyings + KOSPI proxy + placebo index LETFs
    targets = [("005930", "underlying:samsung"), ("000660", "underlying:hynix"),
               ("069500", "market:KODEX200")]
    targets += [(c, f"single_letf:{n[:20]}") for c, n in
                zip(single.itemcode, single.itemname)]
    targets += [(c, f"index_letf:{n[:20]}") for c, n in
                zip(index_lev.itemcode.head(4), index_lev.itemname.head(4))]
    ok5 = 0
    for code, tag in targets:
        n5, nd = snap_ticker(code, tag)
        ok5 += (n5 > 0)
        log.append(f"- {tag} {code}: bars5m={n5}, daily={nd}")
    log.append(f"- tickers with 5m data: {ok5}/{len(targets)}")
    # investor flows (LETF + placebo)
    flow_codes = list(single.itemcode) + list(index_lev.itemcode.head(4))
    for code in flow_codes:
        n = snap_naver_trend(code)
        log.append(f"- invflow {code}: rows={n}")
        print(f"  invflow {code}: {n} rows", flush=True)
    # listed shares (prospective)
    ns = snap_daum_shares(flow_codes)
    log.append(f"- shares_daily: {ns} codes snapped")
    print(f"  shares_daily: {ns} codes")
    # US ADR LETF AUM (prospective accumulation, 2026-09-03~)
    try:
        import yfinance as yf, datetime as _dt, csv as _csv
        adr_prods = ["SKHU", "HYNX", "SKHX", "SKHZ", "SKHL", "SKUU", "SKDD"]
        path = os.path.join(BASE, "us_adr_aum_daily.csv")
        today = _dt.date.today().isoformat()
        rows = []
        for t in adr_prods:
            try:
                a = yf.Ticker(t).info.get("totalAssets")
            except Exception:
                a = None
            rows.append([today, t, a if a is not None else ""])
        new = not os.path.exists(path)
        with open(path, "a", newline="") as fp:
            w = _csv.writer(fp)
            if new:
                w.writerow(["date", "ticker", "total_assets_usd"])
            w.writerows(rows)
        got = sum(1 for r in rows if r[2] != "")
        log.append(f"- us_adr_aum: {got}/{len(adr_prods)} tickers snapped")
        print(f"  us_adr_aum: {got}/{len(adr_prods)}")
    except Exception as e:
        log.append(f"- us_adr_aum: FAILED ({e})")
    with open(os.path.join(BASE, "SNAPSHOT_LOG.md"), "a") as fp:
        fp.write("\n".join(log) + "\n\n")
    print("snapshot done. 5m coverage:", ok5, "/", len(targets))

if __name__ == "__main__":
    main()
