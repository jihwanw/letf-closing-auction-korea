"""
M7-v4 stage 2c (plan amendment A7, 2026-11-29): exploratory computations requested by the second cross-provider review.
No hypothesis, registered cell or decision rule is changed; all use the frozen data.
 (a) market control that excludes the treated pair: equal-weighted daily return of the 14 placebo stocks ('ew14');
     headline and reverse cells (pre/post/z, full and held-out) and the 182-pair placebo distribution with this control;
 (b) SMH control measured as the U.S. regular-session (open-to-close) return, which lies inside Samsung's overnight window,
     instead of the close-to-close return whose first part overlaps the Korean session; headline cells full and held-out;
 (c) influence: headline, reverse and gain-interaction post-launch coefficients without the five largest |r_A| days, and
     leave-one-day-out min/max of the post-launch coefficient;
 (d) flow leg vs rebalancing leg: won of stock delivered/redeemed through creations and redemptions (change in units x stock per unit x close)
     against the fixed-unit stock-leg adjustment, per fund, over the sample (sum of absolute values, median daily absolute values);
 (e) H4 pre-close cell with a non-overlapping own control (previous overnight return instead of the pre-close return that contains the outcome);
 (f) H2 contrast b_stock - b_fut with its Newey-West standard error from the joint covariance matrix;
 (g) a dated example fund-day (KODEX SK hynix 2x, 2026-11-24) for the text.
Output: results/m7v4_letf/stage2c.json
"""
import json, os, sys, datetime
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7v4_letf_analysis as m
import m7v4_stage2_analysis as st2

OUT = os.path.join(m.OUT, "stage2c.json"); HELD = pd.Timestamp("2026-08-22")
out = {"meta": {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "plan": "A7 (exploratory, post-registration; cross-review round 2)"}}

def ols_cov(y, X):
    """OLS with NW(lag) covariance matrix returned (for contrasts)."""
    Xm = np.column_stack([np.ones(len(X)), X]); n, k = Xm.shape
    beta, *_ = np.linalg.lstsq(Xm, y, rcond=None); e = y - Xm @ beta
    XtXi = np.linalg.inv(Xm.T @ Xm); S = Xm * e[:, None]; G = S.T @ S
    for h in range(1, m.NW_LAG + 1):
        w = 1 - h / (m.NW_LAG + 1); Gh = S[h:].T @ S[:-h]; G += w * (Gh + Gh.T)
    return beta, XtXi @ G @ XtXi

codes = set(sum(m.TREATED.values(), ())) | set(m.CONTROLS) | {"069500"}
S = {c: m.build_series(c) for c in codes}
ew14 = pd.concat([S[c].r1 for c in m.CONTROLS], axis=1).mean(axis=1).rename("ew")
smh = m.load_daily("SMH"); us_cc = np.log(smh.Close / smh.Close.shift(1)).rename("us"); us_oc = np.log(smh.Close / smh.Open).rename("usoc")
def frame(A, Bc):
    return pd.DataFrame({"r_on": S[Bc].r_on, "xA": S[A].r1, "xB": S[Bc].r1, "m": S["069500"].r1, "ew": ew14}).join(us_cc).join(us_oc)
def cell(f, xc, post_start=m.LAUNCH, post_end=m.FREEZE):
    pre = f[f.index < m.LAUNCH]; post = f[(f.index >= post_start) & (f.index <= post_end)]
    fp, fq = m.fit(pre, "r_on", xc), m.fit(post, "r_on", xc)
    if not fp or not fq: return None
    return {"pre": fp, "post": fq, "diff": fq["b"] - fp["b"], "z_hc": (fq["b"] - fp["b"]) / np.sqrt(fp["se_hc"]**2 + fq["se_hc"]**2), "z_nw": (fq["b"] - fp["b"]) / np.sqrt(fp["se_nw"]**2 + fq["se_nw"]**2)}

# (a) ew14 control
A = {}
for name, (a_, b_) in m.TREATED.items():
    f = frame(a_, b_); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
    A[f"{name}|ew"] = cell(f, ["xA", "xB", "ew"]); A[f"{name}|ew|heldout"] = cell(f, ["xA", "xB", "ew"], HELD)
    A[f"{name}|ew_us"] = cell(f, ["xA", "xB", "ew", "us"])
    A[f"{name}|ew_usoc"] = cell(f, ["xA", "xB", "ew", "usoc"]); A[f"{name}|ew_usoc|heldout"] = cell(f, ["xA", "xB", "ew", "usoc"], HELD)
    A[f"{name}|ew|discovery"] = cell(f, ["xA", "xB", "ew"], m.LAUNCH, pd.Timestamp("2026-08-21"))
plc = []
for a_ in m.CONTROLS:
    for b_ in m.CONTROLS:
        if a_ == b_: continue
        f = frame(a_, b_); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
        c = cell(f, ["xA", "xB", "ew"])
        if c: plc.append({"pair": f"{a_}->{b_}", "z_hc": c["z_hc"], "z_nw": c["z_nw"]})
zs = np.array([x["z_hc"] for x in plc]); zn = np.array([x["z_nw"] for x in plc]); t_ = A["hy_to_ss|ew"]
A["placebo_ew"] = {"n_pairs": len(plc), "mean_z_hc": float(zs.mean()), "sd_z_hc": float(zs.std(ddof=1)), "rank_hc": int((zs <= t_["z_hc"]).sum()) + 1, "rank_nw": int((zn <= t_["z_nw"]).sum()) + 1,
                   "rev_rank_hc": int((zs <= A["ss_to_hy|ew"]["z_hc"]).sum()) + 1}
out["ew14_control"] = A

# (b) SMH open-to-close
B = {}
for name, (a_, b_) in m.TREATED.items():
    f = frame(a_, b_); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
    B[f"{name}|mkt_usoc"] = cell(f, ["xA", "xB", "m", "usoc"]); B[f"{name}|mkt_usoc|heldout"] = cell(f, ["xA", "xB", "m", "usoc"], HELD)
    B[f"{name}|mkt_usoc|discovery"] = cell(f, ["xA", "xB", "m", "usoc"], m.LAUNCH, pd.Timestamp("2026-08-21"))
# placebo ranks with usoc for the forward direction
plc2 = []
for a_ in m.CONTROLS:
    for b_ in m.CONTROLS:
        if a_ == b_: continue
        f = frame(a_, b_); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
        c = cell(f, ["xA", "xB", "m", "usoc"])
        if c: plc2.append(c["z_hc"])
zs2 = np.array(plc2); B["placebo_usoc"] = {"n_pairs": len(plc2), "rank_hc_fwd": int((zs2 <= B["hy_to_ss|mkt_usoc"]["z_hc"]).sum()) + 1, "mean_z_hc": float(zs2.mean())}
# correlation of the two SMH measures and of close-to-close SMH with SK hynix's day return (overlap check)
f = frame("000660", "005930"); f = f[(f.index >= m.LAUNCH) & (f.index <= m.FREEZE)].dropna(subset=["us", "usoc", "xA"])
B["corr_us_cc_vs_oc"] = float(f.us.corr(f.usoc)); B["corr_us_cc_vs_rA"] = float(f.us.corr(f.xA)); B["corr_us_oc_vs_rA"] = float(f.usoc.corr(f.xA))
out["smh_open_to_close"] = B

# (c) influence
C = {}
for name, (a_, b_) in m.TREATED.items():
    f = frame(a_, b_); f = f[(f.index >= m.LAUNCH) & (f.index <= m.FREEZE)].dropna(subset=["r_on", "xA", "xB", "m"])
    xc = ["xA", "xB", "m"]
    full = m.fit(f, "r_on", xc)
    drop5 = f.drop(f.xA.abs().nlargest(5).index); d5 = m.fit(drop5, "r_on", xc)
    loo = [m.fit(f.drop(i), "r_on", xc)["b"] for i in f.index]
    C[f"{name}|post_mkt"] = {"b_full": full["b"], "b_drop5_largest_rA": d5["b"], "t_nw_drop5": d5["t_nw"], "loo_min": float(min(loo)), "loo_max": float(max(loo)), "dropped_days": [str(d.date()) for d in f.xA.abs().nlargest(5).index]}
# gain interaction influence
g = m.gamma_series("000660"); f = frame("000660", "005930"); f = f[(f.index >= m.LAUNCH) & (f.index <= m.FREEZE)].join(g).dropna(subset=["r_on", "xA", "xB", "m", "gamma"])
gs = (f.gamma - f.gamma.mean()) / f.gamma.std(); f = f.assign(gxA=gs * f.xA)
for cname, xc in [("mkt", ["xA", "xB", "m", "gxA"]), ("mkt_us", ["xA", "xB", "m", "us", "gxA"])]:
    ff = f.dropna(subset=xc); bb, se_hc, se_nw = m.ols_full(ff.r_on.values, ff[xc].values)
    d5 = ff.drop(ff.xA.abs().nlargest(5).index); b5, _, se5 = m.ols_full(d5.r_on.values, d5[xc].values)
    loo = []
    for i in ff.index:
        dd = ff.drop(i); b_, *_ = m.ols_full(dd.r_on.values, dd[xc].values); loo.append(b_[-1])
    C[f"gamma|{cname}"] = {"b_full": float(bb[-1]), "t_nw_full": float(bb[-1] / se_nw[-1]), "b_drop5": float(b5[-1]), "t_nw_drop5": float(b5[-1] / se5[-1]), "loo_min": float(min(loo)), "loo_max": float(max(loo))}
out["influence"] = C

# (d) flow leg vs rebalancing leg
D = {}
for und in ["005930", "000660"]:
    funds = st2.STOCK_FUNDS[und] + st2.FUT_FUNDS[und]; rows = []
    px = m.load_daily(und).Close
    for code in funds:
        legs = pd.read_parquet(os.path.join(m.OUT, f"pdf_legs_{code}.parquet"))
        shrs = pd.read_parquet(os.path.join(m.DATA, f"krx_etf_daily_{code}.parquet")); shrs.index = pd.to_datetime(shrs.index).tz_localize(None)
        cu = st2.CU.get(code, 25000); ncu = (shrs["LIST_SHRS"] / cu)
        # units created/redeemed on day t = ncu(t+1 file basis): LIST_SHRS is end-of-day t; stock delivered = d(ncu) x stock shares per unit (file t+1) x close t
        d_ncu = ncu.diff().reindex(legs.index)  # change in units outstanding during day t (end t minus end t-1)
        stock_pu_next = legs.stock_shares_cu.shift(-1)
        flow_krw = (d_ncu * stock_pu_next * px.reindex(legs.index)).dropna()
        reb = legs.stock_leg_trade_krw.reindex(flow_krw.index).dropna(); flow_krw = flow_krw.reindex(reb.index)
        rows.append({"code": code, "sum_abs_flow_stock_krw": float(flow_krw.abs().sum()), "sum_abs_rebal_stock_krw": float(reb.abs().sum()),
                     "median_abs_flow": float(flow_krw.abs().median()), "median_abs_rebal": float(reb.abs().median()), "n": int(len(reb)),
                     "ratio_flow_to_rebal_sumabs": float(flow_krw.abs().sum() / reb.abs().sum()) if reb.abs().sum() > 0 else None})
    tot_f = sum(r["sum_abs_flow_stock_krw"] for r in rows); tot_r = sum(r["sum_abs_rebal_stock_krw"] for r in rows)
    D[und] = {"per_fund": rows, "complex_ratio_flow_to_rebal_sumabs": float(tot_f / tot_r) if tot_r else None, "complex_sum_abs_flow_tn": tot_f / 1e12, "complex_sum_abs_rebal_tn": tot_r / 1e12}
out["flow_leg_vs_rebalancing_leg"] = D

# (e) H4 pre-close cell with non-overlapping own control
bars = {c: m.load_bars(c) for c in ["005930", "000660", "069500"]}
def intraday(code):
    d = m.load_daily(code); b = bars[code]; j = d.join(b, how="inner")
    return pd.DataFrame({"r_pa": np.log(j.p15 / j.Open), "r_last": np.log(j.Close / j.p15), "r_pre": np.log(j.p15 / j.Close.shift(1)),
                         "r_on_prev": np.log(j.Open / j.Close.shift(1)), "r1": np.log(j.Close / j.Close.shift(1))})
I = {c: intraday(c) for c in bars}
g = m.gamma_series("000660")
d = pd.DataFrame({"y_pa": I["005930"].r_pa, "dA": I["000660"].r_pre, "dA_pa": I["000660"].r_pa, "dB_on_prev": I["005930"].r_on_prev, "dm_pa": I["069500"].r_pa, "dm": I["069500"].r_pre}).join(g)
d = d[(d.index >= m.LAUNCH) & (d.index <= m.FREEZE)].dropna()
gs = (d.gamma - d.gamma.mean()) / d.gamma.std()
E = {}
for lab, drv, ctrls in [("driver r_pre_A, own control = previous overnight return of B, market = r_pre_mkt", "dA", ["dB_on_prev", "dm"]),
                        ("driver r_pa_A (open-15:00), own control = previous overnight return of B, market = r_pa_mkt", "dA_pa", ["dB_on_prev", "dm_pa"])]:
    dd = d.assign(gx=gs * d[drv]); xc = [drv] + ctrls + ["gx"]
    bb, se_hc, se_nw = m.ols_full(dd.y_pa.values, dd[xc].values)
    E[lab] = {"b_driver": float(bb[0]), "b_inter": float(bb[-1]), "se_nw": float(se_nw[-1]), "t_nw": float(bb[-1] / se_nw[-1]), "n": int(len(dd))}
out["H4_pa_nonoverlapping_control"] = E

# (f) H2 contrast with covariance
F = {}
f = frame("000660", "005930"); f = f[(f.index >= m.LAUNCH) & (f.index <= m.FREEZE)]
gs_ = st2.gamma_subset("000660", st2.STOCK_FUNDS["000660"]).rename("g_stock"); gf_ = st2.gamma_subset("000660", st2.FUT_FUNDS["000660"]).rename("g_fut")
d = f.join(gs_).join(gf_).dropna(subset=["g_stock", "g_fut", "r_on", "xA", "xB", "m"])
zsd = (d.g_stock - d.g_stock.mean()) / d.g_stock.std(); zfd = (d.g_fut - d.g_fut.mean()) / d.g_fut.std(); d = d.assign(gsA=zsd * d.xA, gfA=zfd * d.xA)
for cname, xc in [("mkt", ["xA", "xB", "m", "gsA", "gfA"]), ("mkt_us", ["xA", "xB", "m", "us", "gsA", "gfA"])]:
    dd = d.dropna(subset=xc); beta, cov = ols_cov(dd.r_on.values, dd[xc].values)
    i_s = 1 + xc.index("gsA"); i_f = 1 + xc.index("gfA"); diff = beta[i_s] - beta[i_f]; var = cov[i_s, i_s] + cov[i_f, i_f] - 2 * cov[i_s, i_f]
    F[cname] = {"b_stock": float(beta[i_s]), "b_fut": float(beta[i_f]), "diff_stock_minus_fut": float(diff), "se_nw_diff": float(np.sqrt(var)), "t_nw_diff": float(diff / np.sqrt(var)), "n": int(len(dd))}
out["H2_contrast"] = F

# (g) example fund-day
legs = pd.read_parquet(os.path.join(m.OUT, "pdf_legs_0193T0.parquet")); r1 = m.build_series("000660")["r1"]
day = pd.Timestamp("2026-11-24"); row = legs.loc[day]
out["example_kodex_hynix_2026_11_24"] = {"date": str(day.date()), "r1_hynix": float(r1.loc[day]), "close_hynix": float(row.px), "units_outstanding": float(row.ncu),
    "stock_shares_per_unit_before": float(row.stock_shares_cu), "stock_shares_per_unit_after": float(legs.stock_shares_cu.shift(-1).loc[day]),
    "fut_contracts_per_unit_before": float(row.fut_contracts_cu), "fut_contracts_per_unit_after": float(legs.fut_contracts_cu.shift(-1).loc[day]),
    "model_demand_krw": float(row.model_demand_krw), "stock_leg_krw": float(row.stock_leg_trade_krw), "fut_leg_krw": float(row.fut_leg_trade_krw)}
json.dump(out, open(OUT, "w"), indent=1, default=float)
def rnd(o):
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items() if k not in ("per_fund",)}
    if isinstance(o, float): return round(o, 4)
    return o
print(json.dumps(rnd({k: v for k, v in out.items() if k != "meta"}), indent=1)[:9000])
