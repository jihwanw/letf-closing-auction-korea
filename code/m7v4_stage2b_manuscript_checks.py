"""
M7-v4 stage 2b (plan amendment A6, 2026-11-29): exploratory computations requested by the first cross-provider review of the
manuscript. None changes a registered test; all are derived from the frozen data and the stored stage-1/2 outputs.
 (a) held-out cell: the registered headline regression with the post-launch sample restricted to 2026-08-22 .. 2026-11-24
     (observations not available to the frozen 2026-08-21 analysis), KOSPI 200 and SMH controls, both directions;
 (b) complex-level stock-leg share: regression of the complex's total stock-leg trade (sum over funds) on the complex's total
     model demand (sum over funds), per underlying, NW s.e.; same for the futures leg; plus the demand-weighted mean of fund slopes;
 (c) simple-return robustness of the leg slopes: model demand with simple instead of log returns, per fund (median change);
 (d) descriptive: share of complex AUM in the two largest funds at the end of the first trading day; total AUM at 2026-05-27;
     no-control and next-day cells' pre coefficients; SK Square correlations with each treated stock.
Output: results/m7v4_letf/stage2b.json
"""
import json, os, sys, datetime
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7v4_letf_analysis as m
import m7v4_stage2_analysis as st2

OUT = os.path.join(m.OUT, "stage2b.json"); HELDOUT_START = pd.Timestamp("2026-08-22")
out = {"meta": {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "plan": "A6 (exploratory, post-registration; requested by cross-review round 1)",
                "heldout_start": str(HELDOUT_START.date()), "note": "no registered test is changed; these cells are reported as exploratory"}}

# ---------------- (a) held-out cells
codes = set(sum(m.TREATED.values(), ())) | {"069500"}
S = {c: m.build_series(c) for c in codes}
smh = m.load_daily("SMH"); us = np.log(smh.Close / smh.Close.shift(1)).rename("us")
def frame(A, Bc):
    return pd.DataFrame({"r_on": S[Bc].r_on, "xA": S[A].r1, "xB": S[Bc].r1, "m": S["069500"].r1}).join(us)
CTRL = {"mkt": ["xA", "xB", "m"], "mkt_us": ["xA", "xB", "m", "us"]}
H = {}
for name, (A, Bc) in m.TREATED.items():
    f = frame(A, Bc); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
    for cname, xc in CTRL.items():
        pre = f[f.index < m.LAUNCH]; disc = f[(f.index >= m.LAUNCH) & (f.index < HELDOUT_START)]; held = f[f.index >= HELDOUT_START]
        fp, fd, fh = m.fit(pre, "r_on", xc), m.fit(disc, "r_on", xc), m.fit(held, "r_on", xc)
        cell = {"pre": fp, "discovery_post": fd, "heldout_post": fh}
        for lab, fq in [("heldout", fh), ("discovery", fd)]:
            if fp and fq:
                cell[f"z_hc_{lab}_vs_pre"] = (fq["b"] - fp["b"]) / np.sqrt(fp["se_hc"]**2 + fq["se_hc"]**2)
                cell[f"z_nw_{lab}_vs_pre"] = (fq["b"] - fp["b"]) / np.sqrt(fp["se_nw"]**2 + fq["se_nw"]**2)
        H[f"{name}|{cname}"] = cell
out["heldout_cells"] = H

# ---------------- (b) complex-level stock-leg share, (c) simple-return robustness
C = {}
for und in ["005930", "000660"]:
    funds = st2.STOCK_FUNDS[und] + st2.FUT_FUNDS[und]
    legs = {}
    for code in funds:
        d = pd.read_parquet(os.path.join(m.OUT, f"pdf_legs_{code}.parquet")); legs[code] = d
    idx = sorted(set.union(*[set(d.index) for d in legs.values()]))
    tot = pd.DataFrame(index=pd.DatetimeIndex(idx))
    for col in ["stock_leg_trade_krw", "fut_leg_trade_krw", "model_demand_krw"]:
        tot[col] = sum(legs[c][col].reindex(tot.index) for c in funds)
    tot = tot.dropna()
    b_s, se_hc_s, se_nw_s = m.ols_full(tot.stock_leg_trade_krw.values, tot[["model_demand_krw"]].values)
    b_f, se_hc_f, se_nw_f = m.ols_full(tot.fut_leg_trade_krw.values, tot[["model_demand_krw"]].values)
    # demand-weighted mean of fund-level slopes (weights = mean |model demand| per fund)
    w = np.array([legs[c].model_demand_krw.abs().mean() for c in funds]); w = w / w.sum()
    recs = {r["code"]: r for r in json.load(open(os.path.join(m.OUT, "stage2.json")))["direct_measure_pdf"]["per_fund"]}
    sl = np.array([recs[c]["slope_stockleg_on_model_demand"] or 0.0 for c in funds])
    # simple-return robustness: recompute each fund's stock-leg slope with simple-return demand
    r1 = m.build_series(und)["r1"]
    chg = []
    for c in funds:
        d = legs[c].dropna(subset=["stock_leg_trade_krw", "model_demand_krw"]).copy()
        rl = r1.reindex(d.index); rs = np.exp(rl) - 1
        d["model_demand_simple"] = d.model_demand_krw / rl.replace(0, np.nan) * rs
        d = d.dropna(subset=["model_demand_simple"])
        if len(d) > 10 and d.model_demand_simple.std() > 0 and d.stock_leg_trade_krw.std() > 0:
            b_log, *_ = m.ols_full(d.stock_leg_trade_krw.values, d[["model_demand_krw"]].values)
            b_sim, *_ = m.ols_full(d.stock_leg_trade_krw.values, d[["model_demand_simple"]].values)
            chg.append({"code": c, "slope_log": float(b_log[0]), "slope_simple": float(b_sim[0])})
    C[und] = {"n_days": int(len(tot)), "complex_stock_slope": float(b_s[0]), "complex_stock_se_nw": float(se_nw_s[0]), "complex_stock_se_hc": float(se_hc_s[0]),
              "complex_fut_slope": float(b_f[0]), "complex_fut_se_nw": float(se_nw_f[0]),
              "demand_weighted_mean_stock_slope": float((w * sl).sum()), "weights": {c: float(x) for c, x in zip(funds, w)},
              "simple_return_check": chg, "max_abs_slope_change_simple_vs_log": float(max(abs(x["slope_simple"] - x["slope_log"]) for x in chg)) if chg else None}
out["complex_level"] = C

# ---------------- (d) descriptives
facts = json.load(open(os.path.join(m.ROOT if hasattr(m, "ROOT") else os.path.join(os.path.dirname(m.DATA), ".."), "paper", "m7v2_qf", "prereg", "INSTITUTIONAL_FACTS_letf_products.json")))
D = {}
for und in ["005930", "000660"]:
    aums = {}
    for f in facts["funds"]:
        if f["underlying"] != und: continue
        d = pd.read_parquet(os.path.join(m.DATA, f"krx_etf_daily_{f['code']}.parquet")); d.index = pd.to_datetime(d.index).tz_localize(None)
        aums[f["code"]] = float(d.loc["2026-05-27", "LIST_SHRS"] * d.loc["2026-05-27", "LST_NAV"])
    tot = sum(aums.values()); top2 = sum(sorted(aums.values())[-2:])
    D[und] = {"aum_launch_total": tot, "top2_share_launch": top2 / tot}
D["aum_launch_total_all"] = D["005930"]["aum_launch_total"] + D["000660"]["aum_launch_total"]
# pre coefficients of the no-control and next-day cells are already in summary.json (cells); SK Square correlations:
pool = json.load(open(os.path.join(m.DATA, "donor_pool_20260527.json")))
D["sksquare_corr_with_hynix"] = next(x["corr_with_other"] for x in pool["detail"]["005930"]["picks"] if x["code"] == "402340")   # Samsung's list: corr with the OTHER treated stock = SK hynix
D["sksquare_corr_with_samsung"] = next(x["corr_with_other"] for x in pool["detail"]["000660"]["picks"] if x["code"] == "402340") # SK hynix's list: corr with Samsung
# price change on the launch-day-close base (to match the quoted prices)
for und, nm in [("005930", "ss"), ("000660", "hy")]:
    d = m.load_daily(und)
    D[f"ret_{nm}_launchclose_to_freeze"] = float(d.Close.loc["2026-11-25"] / d.Close.loc["2026-05-27"] - 1)
out["descriptives"] = D
json.dump(out, open(OUT, "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in out["heldout_cells"].items()}, indent=1, default=lambda x: round(x, 4) if isinstance(x, float) else str(x))[:3000])
print(json.dumps({u: {k: v for k, v in C[u].items() if k not in ("simple_return_check", "weights")} for u in C}, indent=1))
print(json.dumps(D, indent=1))
