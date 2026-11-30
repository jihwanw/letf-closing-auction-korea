"""Collect the daily ETF portfolio deposit file (PDF, 자산구성내역) for the 16 single-stock LETFs from the KRX Data
Marketplace (bld dbms/MDC/STAT/standard/MDCSTAT05001; one request per fund-day), 2026-05-27 → 2026-11-25.
Output: data/m7/krx_pdf_single.parquet (long: date, code, COMPST_ISU_CD, COMPST_ISU_NM, SECUGRP_ID, shares_per_CU, valu_amt, compst_amt)
and data/m7/krx_pdf_collect_log.json. Resumable (skips fund-days already stored). Run on the Mac (KRX credentials)."""
import os, sys, time, json, datetime
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_krx_collect as k

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "m7")
OUT = os.path.join(BASE, "krx_pdf_single.parquet")
START, END = "2026-05-27", "2026-11-25"

def main():
    s = k.get_session(); assert s is not None
    url = "https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"
    r = s.post(url, data={"bld": "dbms/MDC/STAT/standard/MDCSTAT04601", "locale": "ko_KR", "share": "1", "csvxls_isNo": "false"})
    isin = {x["ISU_SRT_CD"]: x["ISU_CD"] for x in r.json()["output"]}
    # trading days from the treated stock's KRX daily series
    days = pd.read_parquet(os.path.join(BASE, "krx_etf_daily_0193T0.parquet")).index
    days = [d for d in pd.to_datetime(days) if pd.Timestamp(START) <= d <= pd.Timestamp(END)]
    old = pd.read_parquet(OUT) if os.path.exists(OUT) else pd.DataFrame()
    done = set(zip(old["date"].astype(str), old["code"])) if len(old) else set()
    rows, n_req, t0 = [], 0, time.time()
    for d in days:
        ds = d.strftime("%Y%m%d")
        for code in k.SINGLE:
            if (str(d.date()), code) in done: continue
            for attempt in range(3):
                try:
                    r = s.post(url, data={"bld": "dbms/MDC/STAT/standard/MDCSTAT05001", "locale": "ko_KR", "isuCd": isin[code],
                                          "trdDd": ds, "share": "1", "money": "1", "csvxls_isNo": "false"}, timeout=60)
                    out = r.json().get("output", []); break
                except Exception as e:
                    out = None; time.sleep(5)
            n_req += 1
            if out is None:
                rows.append({"date": d.date(), "code": code, "COMPST_ISU_CD": None, "COMPST_ISU_NM": "REQUEST_FAILED", "SECUGRP_ID": None,
                             "shares_per_CU": None, "valu_amt": None, "compst_amt": None}); continue
            if not out:
                rows.append({"date": d.date(), "code": code, "COMPST_ISU_CD": None, "COMPST_ISU_NM": "EMPTY", "SECUGRP_ID": None,
                             "shares_per_CU": None, "valu_amt": None, "compst_amt": None})
            for x in out:
                def num(v):
                    try: return float(str(v).replace(",", ""))
                    except: return None
                rows.append({"date": d.date(), "code": code, "COMPST_ISU_CD": x.get("COMPST_ISU_CD"), "COMPST_ISU_NM": x.get("COMPST_ISU_NM"),
                             "SECUGRP_ID": x.get("SECUGRP_ID"), "shares_per_CU": num(x.get("COMPST_ISU_CU1_SHRS")),
                             "valu_amt": num(x.get("VALU_AMT")), "compst_amt": num(x.get("COMPST_AMT"))})
            time.sleep(1.0)
            if time.time() - t0 > 3300:  # session expires after 60 min: re-login
                s = k.get_session(); t0 = time.time()
        if rows and len(rows) % 200 < 20:
            df = pd.concat([old, pd.DataFrame(rows)]) if len(old) else pd.DataFrame(rows); df.to_parquet(OUT)
        print(ds, "done; requests", n_req, flush=True)
    df = pd.concat([old, pd.DataFrame(rows)]) if len(old) else pd.DataFrame(rows)
    df.to_parquet(OUT)
    json.dump({"collected_at": datetime.datetime.now().isoformat(timespec="seconds"), "range": [START, END], "requests": n_req,
               "rows": len(df), "fund_days": int(df.groupby(["date", "code"]).ngroups)}, open(os.path.join(BASE, "krx_pdf_collect_log.json"), "w"), indent=1)
    print("written", OUT, len(df), "rows")

if __name__ == "__main__":
    main()
