"""Matched donor pool (plan §5, A4-4): KOSPI 200 constituents as of 2026-05-27 (KRX MDCSTAT00601, authenticated),
daily prices via yfinance for 2026, pre-launch statistics (2026-01-02 → 05-26), Mahalanobis selection of 10 donors per
treated stock on (correlation with the other treated stock, log mean KRW trading value, realised volatility).
Outputs: data/m7/kospi200_constituents_20260527.json, data/m7/daily_<code>.parquet (new series), data/m7/donor_pool_20260527.json.
Run on the Mac after any other KRX session has finished (one KRX login at a time)."""
import os, sys, json, time, datetime
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_krx_collect as k
import yfinance as yf

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "m7")
LAUNCH, PRE_START = pd.Timestamp("2026-05-27"), pd.Timestamp("2026-01-02")
TREATED = ["005930", "000660"]

def constituents():
    p = os.path.join(BASE, "kospi200_constituents_20260527.json")
    if os.path.exists(p): return json.load(open(p))
    s = k.get_session(); assert s is not None
    url = "https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"
    r = s.post(url, data={"bld": "dbms/MDC/STAT/standard/MDCSTAT00601", "locale": "ko_KR", "indIdx": "1", "indIdx2": "028",
                          "tboxindIdx_finder_equidx0_0": "코스피 200", "codeNmindIdx_finder_equidx0_0": "코스피 200", "trdDd": "20260527", "money": "3", "csvxls_isNo": "false"})
    rows = r.json().get("output", [])
    out = {"as_of": "2026-05-27", "source": "KRX Data Marketplace MDCSTAT00601 (지수구성종목, 코스피 200), authenticated query " + datetime.datetime.now().isoformat(timespec="seconds"),
           "n": len(rows), "fields": list(rows[0].keys()) if rows else [], "members": [{"code": x.get("ISU_SRT_CD"), "name": x.get("ISU_ABBRV"), "mktcap": x.get("MKTCAP")} for x in rows]}
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1); return out

def ensure_daily(code):
    p = os.path.join(BASE, f"daily_{code}.parquet")
    if os.path.exists(p):
        d = pd.read_parquet(p); d.index = pd.to_datetime(d.index)
        if d.index.min() <= PRE_START + pd.Timedelta(days=3) and d.index.max() >= pd.Timestamp("2026-11-25"): return d
    df = yf.download(f"{code}.KS", start="2026-01-01", progress=False, auto_adjust=False)
    if isinstance(df.columns, pd.MultiIndex): df.columns = [c[0] for c in df.columns]
    if len(df) == 0: return None
    df.index = pd.to_datetime(df.index); df.to_parquet(p); return df

def main():
    cons = constituents(); print("constituents", cons["n"])
    stats = {}
    for mbr in cons["members"]:
        c = mbr["code"]
        if c is None: continue
        d = ensure_daily(c)
        if d is None or len(d) < 150: continue
        r = np.log(d.Close / d.Close.shift(1)); pre = r[(r.index >= PRE_START) & (r.index < LAUNCH)]
        val = (d.Volume * d.Close); valp = val[(val.index >= PRE_START) & (val.index < LAUNCH)]
        stats[c] = {"name": mbr["name"], "pre_days": int(pre.notna().sum()), "log_adv": float(np.log(valp.mean())) if valp.mean() > 0 else None, "vol": float(pre.std() * np.sqrt(252)), "_r": pre}
        time.sleep(0.2)
    print("with data", len(stats))
    donors = {}; detail = {}
    for t in TREATED:
        other = [x for x in TREATED if x != t][0]
        ro = stats[other]["_r"]
        feats = {}
        for c, s in stats.items():
            if c in TREATED or s["log_adv"] is None: continue
            corr = float(s["_r"].corr(ro)); feats[c] = np.array([corr, s["log_adv"], s["vol"]])
        tf = np.array([float(stats[t]["_r"].corr(ro)), stats[t]["log_adv"], stats[t]["vol"]])
        X = np.array(list(feats.values())); cov = np.cov(X.T); icov = np.linalg.inv(cov)
        dist = {c: float(np.sqrt((f - tf) @ icov @ (f - tf))) for c, f in feats.items()}
        picks = sorted(dist, key=dist.get)[:10]
        donors[t] = picks
        detail[t] = {"treated_features": {"corr_with_other": tf[0], "log_adv": tf[1], "vol": tf[2]},
                     "picks": [{"code": c, "name": stats[c]["name"], "dist": dist[c], "corr_with_other": feats[c][0], "log_adv": feats[c][1], "vol": feats[c][2]} for c in picks]}
    out = {"as_of": "2026-05-27", "rule": "10 nearest KOSPI 200 constituents (excluding both treated stocks) by Mahalanobis distance on pre-launch (2026-01-02 to 05-26) daily-return correlation with the other treated stock, log mean KRW trading value, annualised realised volatility; covariance from all candidates",
           "n_candidates": len(feats), "donors": donors, "detail": detail, "built_at": datetime.datetime.now().isoformat(timespec="seconds")}
    json.dump(out, open(os.path.join(BASE, "donor_pool_20260527.json"), "w"), ensure_ascii=False, indent=1)
    for t in TREATED: print(t, [(p["code"], p["name"], round(p["dist"], 2)) for p in detail[t]["picks"]])

if __name__ == "__main__":
    main()
