"""
M7 — KRX daily ETF history collection (gamma_t material).

Uses authenticated KRX Data Marketplace session (credentials from api_keys.ini [krx],
never printed). Endpoint: MDCSTAT04501 (개별종목 시세 추이) — includes LIST_SHRS
(상장좌수), INVSTASST_NETASST_TOTAMT (순자산총액), NAV, OHLCV, 거래대금.

Output: data/m7/krx_etf_daily_<code>.parquet  (append+dedup on re-run)
Cross-check: LIST_SHRS last value vs Daum shares_daily.csv.
Rate limit: 1.2s between calls (free-tier politeness).
"""
import os, time, json, configparser, datetime
import pandas as pd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "m7")
START, END = "20260527", datetime.date.today().strftime("%Y%m%d")

SINGLE = ["0193T0","0193W0","0195S0","0195R0","0197X0","0194T0","0197W0","0194M0",
          "0192L0","0192M0","0198B0","0198D0","0193K0","0194R0","0193L0","0194N0"]
PLACEBO = ["233740","252670","243880","267770"]

NUM_COLS = ["TDD_CLSPRC","LST_NAV","TDD_OPNPRC","TDD_HGPRC","TDD_LWPRC",
            "ACC_TRDVOL","ACC_TRDVAL","MKTCAP","INVSTASST_NETASST_TOTAMT",
            "LIST_SHRS","OBJ_STKPRC_IDX"]

def get_session():
    cfg = configparser.ConfigParser()
    cfg.read("/Users/jihwanw/PhD/code/api_info/api_keys.ini")
    os.environ["KRX_ID"] = cfg["krx"]["krx_id"]
    os.environ["KRX_PW"] = cfg["krx"]["krx_pw"]
    from pykrx.website.comm.auth import get_auth_session
    return get_auth_session()

def main():
    s = get_session()
    assert s is not None, "KRX login failed"
    url = "https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"
    # ISIN 매핑
    r = s.post(url, data={"bld": "dbms/MDC/STAT/standard/MDCSTAT04601",
                          "locale": "ko_KR", "share": "1", "csvxls_isNo": "false"})
    isin = {x["ISU_SRT_CD"]: x["ISU_CD"] for x in r.json().get("output", [])}
    print("ISIN map size:", len(isin))

    summary = []
    for code in SINGLE + PLACEBO:
        if code not in isin:
            print(f"  {code}: no ISIN — skip"); continue
        r = s.post(url, data={"bld": "dbms/MDC/STAT/standard/MDCSTAT04501",
                              "locale": "ko_KR", "isuCd": isin[code],
                              "strtDd": START, "endDd": END,
                              "share": "1", "money": "1", "csvxls_isNo": "false"})
        rows = r.json().get("output", [])
        if not rows:
            print(f"  {code}: 0 rows"); time.sleep(1.2); continue
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["TRD_DD"], format="%Y/%m/%d")
        for c in NUM_COLS:
            if c in df:
                df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "")
                                      .replace("-", None), errors="coerce")
        df = df.set_index("date").sort_index()
        path = os.path.join(BASE, f"krx_etf_daily_{code}.parquet")
        if os.path.exists(path):
            old = pd.read_parquet(path)
            df = pd.concat([old, df])
            df = df[~df.index.duplicated(keep="last")].sort_index()
        df.to_parquet(path)
        summary.append({"code": code, "rows": len(df),
                        "first": str(df.index.min().date()), "last": str(df.index.max().date()),
                        "shrs_first": float(df.LIST_SHRS.iloc[0]),
                        "shrs_last": float(df.LIST_SHRS.iloc[-1])})
        print(f"  {code}: {len(df)} rows, LIST_SHRS {df.LIST_SHRS.iloc[0]:,.0f} -> {df.LIST_SHRS.iloc[-1]:,.0f}", flush=True)
        time.sleep(1.2)

    with open(os.path.join(BASE, "krx_collect_log.json"), "w") as fp:
        json.dump({"collected_at": datetime.datetime.now().isoformat(),
                   "range": [START, END], "summary": summary}, fp, indent=2)
    print(f"done: {len(summary)} tickers")

if __name__ == "__main__":
    main()
