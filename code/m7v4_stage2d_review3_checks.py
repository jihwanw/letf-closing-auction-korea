"""
M7-v4 stage 2d (plan amendment A8, 2026-11-30): computations requested by the third cross-provider review. Exploratory; no registered item changed.
 (a) the proposed supervisory statistic: complex stock-leg adjustment (fixed-unit rebalancing leg, and rebalancing + flow legs) relative to the won
     value traded in the last half hour (daily volume minus the sum of 5-minute-bar volumes, times the close), per day; median, 90th percentile, max,
     and the value on 2026-11-24;
 (b) collinearity of the registered market control with the two regressors: R^2 of r_mkt (KODEX 200) on r_A and r_B, pre and post, and VIF of r_A;
 (c) futures-index funds' stock-leg slope range (for the text).
Output: results/m7v4_letf/stage2d.json
"""
import json, os, sys, datetime
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7v4_letf_analysis as m
import m7v4_stage2_analysis as st2

OUT = os.path.join(m.OUT, "stage2d.json")
out = {"meta": {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "plan": "A8 (exploratory; cross-review round 3)"}}

# (a) supervisory statistic
A = {}
for und, nm in [("000660", "hynix"), ("005930", "samsung")]:
    d = m.load_daily(und); b = pd.read_parquet(os.path.join(m.DATA, f"bars5m_{und}.parquet")); idx = pd.DatetimeIndex(b.index).tz_convert("Asia/Seoul")
    barvol = b.groupby(idx.tz_localize(None).normalize())["Volume"].sum()
    last30_shares = (d.Volume - barvol.reindex(d.index)).dropna(); last30_shares = last30_shares[last30_shares > 0]
    last30_krw = last30_shares * d.Close.reindex(last30_shares.index)
    funds = st2.STOCK_FUNDS[und] + st2.FUT_FUNDS[und]
    reb = sum(pd.read_parquet(os.path.join(m.OUT, f"pdf_legs_{c}.parquet")).stock_leg_trade_krw.reindex(last30_krw.index).fillna(0) for c in funds)
    flow = 0
    for c in funds:
        legs = pd.read_parquet(os.path.join(m.OUT, f"pdf_legs_{c}.parquet")); shrs = pd.read_parquet(os.path.join(m.DATA, f"krx_etf_daily_{c}.parquet")); shrs.index = pd.to_datetime(shrs.index).tz_localize(None)
        ncu = shrs["LIST_SHRS"] / st2.CU.get(c, 25000); fl = (ncu.diff().reindex(legs.index) * legs.stock_shares_cu.shift(-1) * d.Close.reindex(legs.index))
        flow = flow + fl.reindex(last30_krw.index).fillna(0)
    df = pd.DataFrame({"last30_krw": last30_krw, "reb": reb, "flow": flow}).dropna()
    df = df[(df.index >= m.LAUNCH) & (df.index <= m.FREEZE)]
    r1 = (df.reb.abs() / df.last30_krw); r2 = ((df.reb + df.flow).abs() / df.last30_krw)
    day = pd.Timestamp("2026-11-24")
    A[nm] = {"n_days": int(len(df)), "last30_share_of_daily_volume_median": float((last30_shares / d.Volume.reindex(last30_shares.index)).loc[df.index].median()),
             "ratio_rebal_to_last30_median": float(r1.median()), "ratio_rebal_to_last30_p90": float(r1.quantile(0.9)), "ratio_rebal_to_last30_max": float(r1.max()),
             "ratio_rebal_plus_flow_to_last30_median": float(r2.median()), "ratio_rebal_plus_flow_to_last30_p90": float(r2.quantile(0.9)), "ratio_rebal_plus_flow_to_last30_max": float(r2.max()),
             "day_2026_11_24": {"last30_krw_bn": float(df.last30_krw.loc[day] / 1e9) if day in df.index else None, "rebal_krw_bn": float(df.reb.loc[day] / 1e9) if day in df.index else None,
                                "flow_krw_bn": float(df.flow.loc[day] / 1e9) if day in df.index else None, "ratio_rebal": float(r1.loc[day]) if day in df.index else None}}
out["supervisory_statistic"] = A

# (b) collinearity
S = {c: m.build_series(c) for c in ["005930", "000660", "069500"]}
f = pd.DataFrame({"m": S["069500"].r1, "A": S["000660"].r1, "B": S["005930"].r1}).dropna(); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
ew = pd.concat([m.build_series(c).r1 for c in m.CONTROLS], axis=1).mean(axis=1).rename("ew").reindex(f.index)
B = {}
for lab, g in [("pre", f[f.index < m.LAUNCH]), ("post", f[f.index >= m.LAUNCH])]:
    X = np.column_stack([np.ones(len(g)), g.A, g.B]); beta, *_ = np.linalg.lstsq(X, g.m.values, rcond=None); e = g.m.values - X @ beta
    r2m = 1 - e.var() / g.m.var()
    # VIF of r_A in the regression with (r_A, r_B, r_mkt): R^2 of r_A on (r_B, r_mkt)
    X2 = np.column_stack([np.ones(len(g)), g.B, g.m]); b2, *_ = np.linalg.lstsq(X2, g.A.values, rcond=None); e2 = g.A.values - X2 @ b2; r2a = 1 - e2.var() / g.A.var()
    gw = ew.reindex(g.index); X3 = np.column_stack([np.ones(len(g)), g.B, gw]); b3, *_ = np.linalg.lstsq(X3, g.A.values, rcond=None); e3 = g.A.values - X3 @ b3; r2a_ew = 1 - e3.var() / g.A.var()
    B[lab] = {"R2_mkt_on_rA_rB": float(r2m), "coef_mkt_on_rA": float(beta[1]), "coef_mkt_on_rB": float(beta[2]), "VIF_rA_given_rB_mkt": float(1 / (1 - r2a)), "VIF_rA_given_rB_ew": float(1 / (1 - r2a_ew)), "n": int(len(g))}
out["collinearity"] = B

# (c) futures-index funds' stock-leg slopes
recs = json.load(open(os.path.join(m.OUT, "stage2.json")))["direct_measure_pdf"]["per_fund"]
fs = [abs(r["slope_stockleg_on_model_demand"] or 0) for r in recs if r["fund_type"] == "futures-index"]
out["futures_index_stock_slope_abs_max"] = float(max(fs))
json.dump(out, open(OUT, "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=lambda x: round(x, 4) if isinstance(x, float) else str(x))[:4000])
