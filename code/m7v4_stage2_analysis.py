"""
M7-v4 stage 2 (plan A4): (a) event-day cells of the H1 grid (verified second-Thursday expiry days excluded),
(b) H2 stock/futures split of the gamma interaction with the minimum detectable effect for the futures coefficient,
(c) exploratory direct measure from the KRX portfolio deposit file: stock-leg vs futures-leg rebalancing per fund-day,
(d) matched donor pool placebo (KOSPI 200 constituents) if data/m7/kospi200_constituents_20260527.json and donor daily
    series are present (built by code/m7v4_donor_pool.py).
Output: results/m7v4_letf/stage2.json. Reads stage-1 code for data loaders and estimators.
"""
import json, os, sys, datetime
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7v4_letf_analysis as m

OUT = os.path.join(m.OUT, "stage2.json")
EXPIRY_ALL = [pd.Timestamp(x) for x in ["2026-06-11", "2026-07-09", "2026-08-13", "2026-09-10", "2026-10-08", "2026-11-12"]]
EXPIRY_Q = [pd.Timestamp(x) for x in ["2026-06-11", "2026-09-10"]]
STOCK_FUNDS = {"005930": ["0193W0", "0195R0", "0194M0", "0192M0", "0193K0"], "000660": ["0193T0", "0195S0", "0197W0", "0192L0", "0194T0"]}
FUT_FUNDS = {"005930": ["0198B0", "0194N0", "0193L0"], "000660": ["0198D0", "0194R0", "0197X0"]}
CU = {"0193L0": 20000, "0198B0": 5000, "0198D0": 5000}  # others 25,000 (KRX basic info 2026-11-28)

def gamma_subset(underlying, funds):
    ws = []
    for code in funds:
        df = pd.read_parquet(os.path.join(m.DATA, f"krx_etf_daily_{code}.parquet")); df.index = pd.to_datetime(df.index).tz_localize(None)
        L = m.LEV.get(code, 2); ws.append(((L * L - L) * (df["LIST_SHRS"].shift(1) * df["LST_NAV"].shift(1))).rename(code))
    K = pd.concat(ws, axis=1).sum(axis=1, min_count=1)
    adv = m.build_series(underlying)["krw_val"].rolling(20, min_periods=5).mean().shift(1)
    g = (K / adv); return g[(g.index >= m.LAUNCH) & (g.index <= m.FREEZE)]

def main():
    rng = np.random.default_rng(m.SEED + 1)
    codes = set(sum(m.TREATED.values(), ())) | {"069500"}
    S = {c: m.build_series(c) for c in codes}
    smh = m.load_daily("SMH"); us = np.log(smh.Close / smh.Close.shift(1)).rename("us"); mkt = S["069500"]
    def frame(A, Bc):
        return pd.DataFrame({"r_on": S[Bc].r_on, "r_nd": S[Bc].r_nd, "xA": S[A].r1, "xB": S[Bc].r1, "m": mkt.r1}).join(us)
    CTRL = {"mkt": ["xA", "xB", "m"], "mkt_us": ["xA", "xB", "m", "us"]}
    out = {"meta": {"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "plan": "A4 (commit b4adcfa7)", "stage": 2,
                    "expiry_days_all": [str(d.date()) for d in EXPIRY_ALL], "expiry_days_quarterly": [str(d.date()) for d in EXPIRY_Q]}}
    # (a) event-day cells: drop expiry days from both pre and post (pre has none in sample window except 03-12? pre window Jan-May: second Thursdays 01-08, 02-12, 03-12, 04-09, 05-14 -> also dropped for symmetry)
    pre_exp = [pd.Timestamp(x) for x in ["2026-01-08", "2026-02-12", "2026-03-12", "2026-04-09", "2026-05-14"]]
    pre_q = [pd.Timestamp("2026-03-12")]
    H1e = {}
    for name, (A, Bc) in m.TREATED.items():
        f = frame(A, Bc); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
        for lab, drop in [("ex_expiry_all", EXPIRY_ALL + pre_exp), ("ex_expiry_quarterly", EXPIRY_Q + pre_q)]:
            fx = f[~f.index.isin(drop)]
            for dep in ["r_on", "r_nd"]:
                for cname, xc in CTRL.items():
                    cell = m.did(fx, dep, xc)
                    if cell and name == "hy_to_ss" and dep == "r_on": cell["bootstrap"] = m.boot_did(fx, dep, xc, rng)
                    H1e[f"{name}|{dep}|{cname}|{lab}"] = cell
    out["H1_event_cells"] = H1e
    # (b) H2: stock vs futures gamma, post sample, overnight
    H2 = {}
    for name, (A, Bc) in m.TREATED.items():
        f = frame(A, Bc); f = f[(f.index >= m.LAUNCH) & (f.index <= m.FREEZE)]
        gs_, gf_ = gamma_subset(A, STOCK_FUNDS[A]).rename("g_stock"), gamma_subset(A, FUT_FUNDS[A]).rename("g_fut")
        d = f.join(gs_).join(gf_).dropna(subset=["g_stock", "g_fut"])
        zs = (d.g_stock - d.g_stock.mean()) / d.g_stock.std(); zf = (d.g_fut - d.g_fut.mean()) / d.g_fut.std()
        d = d.assign(gsxA=zs * d.xA, gfxA=zf * d.xA)
        for cname in CTRL:
            xc = CTRL[cname] + ["gsxA", "gfxA"]; dd = d.dropna(subset=["r_on"] + xc)
            b, se_hc, se_nw = m.ols_full(dd["r_on"].values, dd[xc].values)
            i_s, i_f = xc.index("gsxA"), xc.index("gfxA")
            mde_f = (1.645 + 0.842) * se_nw[i_f]
            H2[f"{name}|{cname}"] = {"n": int(len(dd)), "b_stock": float(b[i_s]), "t_nw_stock": float(b[i_s] / se_nw[i_s]), "se_nw_stock": float(se_nw[i_s]),
                                     "b_fut": float(b[i_f]), "t_nw_fut": float(b[i_f] / se_nw[i_f]), "se_nw_fut": float(se_nw[i_f]),
                                     "mde_fut_one_sided_80pct": float(mde_f), "asymmetry_b_stock_minus_b_fut": float(b[i_s] - b[i_f]),
                                     "corr_g_stock_g_fut": float(d.g_stock.corr(d.g_fut)),
                                     "g_stock_mean": float(d.g_stock.mean()), "g_fut_mean": float(d.g_fut.mean()),
                                     "share_fut_in_K_mean": float((d.g_fut / (d.g_stock + d.g_fut)).mean())}
            if name == "hy_to_ss": H2[f"{name}|{cname}"]["bootstrap_stock"] = m.boot_coef(dd, "r_on", xc, i_s, rng)
    out["H2"] = H2
    # (c) direct measure from PDF holdings
    pdf_path = os.path.join(m.DATA, "krx_pdf_single.parquet")
    if os.path.exists(pdf_path):
        p = pd.read_parquet(pdf_path); p["date"] = pd.to_datetime(p["date"])
        p = p[p.date <= m.FREEZE]
        recs = []
        for code, g in p.groupby("code"):
            und = "005930" if code in STOCK_FUNDS["005930"] + FUT_FUNDS["005930"] else "000660"
            px = m.load_daily(und).Close
            cu = CU.get(code, 25000)
            shrs = pd.read_parquet(os.path.join(m.DATA, f"krx_etf_daily_{code}.parquet")); shrs.index = pd.to_datetime(shrs.index).tz_localize(None)
            ncu = (shrs["LIST_SHRS"] / cu)
            daily = []
            for d, gd in g.groupby("date"):
                st = gd[gd.SECUGRP_ID == "ST"]; fu = gd[gd.SECUGRP_ID == "FU"]; cash = gd[gd.COMPST_ISU_NM == "원화현금"]
                daily.append({"date": d, "stock_shares_cu": float(st.shares_per_CU.sum()) if len(st) else 0.0,
                              "stock_val_cu": float(st.valu_amt.sum()) if len(st) else 0.0,
                              "fut_contracts_cu": float(fu.shares_per_CU.sum()) if len(fu) else 0.0,
                              "fut_val_cu": float(fu.valu_amt.sum()) if len(fu) else 0.0,
                              "cash_cu": float(cash.compst_amt.sum()) if len(cash) else 0.0, "n_rows": int(len(gd))})
            dd = pd.DataFrame(daily).set_index("date").sort_index()
            dd["nav_cu_approx"] = dd.stock_val_cu + dd.cash_cu
            dd["stock_share_of_exposure"] = dd.stock_val_cu / (dd.stock_val_cu + dd.fut_val_cu)
            dd["exposure_over_nav"] = (dd.stock_val_cu + dd.fut_val_cu) / dd.nav_cu_approx
            # Timing (verified 2026-11-29): the PDF dated t is valued at the close of t-1 (implied stock price / prev close = 1.000 on every day),
            # i.e. it is the portfolio after the close-(t-1) rebalancing. The trade executed on day t is therefore PDF(t+1) - PDF(t).
            dd["ncu"] = ncu.shift(1).reindex(dd.index)            # units outstanding at the start of day t
            dd["px"] = px.reindex(dd.index)                       # close of day t (rebalancing price)
            dd["d_stock_shares_cu"] = dd.stock_shares_cu.shift(-1) - dd.stock_shares_cu
            dd["stock_leg_trade_krw"] = dd.d_stock_shares_cu * dd.px * dd.ncu                   # trade on day t at unchanged CU count
            dd["d_fut_contracts_cu"] = dd.fut_contracts_cu.shift(-1) - dd.fut_contracts_cu
            dd["fut_leg_trade_krw"] = dd.d_fut_contracts_cu * 10 * dd.px * dd.ncu                # multiplier 10 (KRX SSF spec)
            r1 = m.build_series(und)["r1"].reindex(dd.index)
            L = m.LEV.get(code, 2)
            dd["model_demand_krw"] = (L * L - L) * (shrs["LIST_SHRS"].shift(1) * shrs["LST_NAV"].shift(1)).reindex(dd.index) * r1   # K_{t-1} * r1_t, demand at the close of day t
            dd["model_demand_stockleg_krw"] = 0.5 * dd["model_demand_krw"]  # if the fund keeps stock ~ NAV and futures ~ NAV (stock-index funds)
            valid = dd.dropna(subset=["stock_leg_trade_krw", "model_demand_krw"])
            rec = {"code": code, "underlying": und, "fund_type": "stock-index" if code in STOCK_FUNDS[und] else "futures-index", "days": int(len(dd)),
                   "stock_share_of_exposure_median": float(dd.stock_share_of_exposure.median()) if dd.stock_val_cu.sum() > 0 else 0.0,
                   "exposure_over_nav_median": float(dd.exposure_over_nav.median()),
                   "corr_stockleg_trade_vs_model_demand": float(valid.stock_leg_trade_krw.corr(valid.model_demand_krw)) if len(valid) > 10 and valid.stock_leg_trade_krw.std() > 0 else None,
                   "corr_futleg_trade_vs_model_demand": float(valid.fut_leg_trade_krw.corr(valid.model_demand_krw)) if len(valid) > 10 and valid.fut_leg_trade_krw.std() > 0 else None,
                   "slope_stockleg_on_model_demand": None, "slope_futleg_on_model_demand": None,
                   "share_days_stock_shares_changed": float((dd.d_stock_shares_cu.abs() > 0).mean()),
                   "holds_other_etfs": bool((g.SECUGRP_ID == "EF").any())}
            for leg in ["stock", "fut"]:
                v = valid[[f"{leg}_leg_trade_krw", "model_demand_krw"]].dropna()
                if len(v) > 10 and v.model_demand_krw.std() > 0:
                    bta, *_ = m.ols_full(v[f"{leg}_leg_trade_krw"].values, v[["model_demand_krw"]].values); rec[f"slope_{leg}leg_on_model_demand"] = float(bta[0])
            recs.append(rec)
            dd.to_parquet(os.path.join(m.OUT, f"pdf_legs_{code}.parquet"))
        out["direct_measure_pdf"] = {"per_fund": recs,
            "summary": {t: {"n_funds": sum(1 for r in recs if r["fund_type"] == t),
                            "median_stock_share_of_exposure": float(np.median([r["stock_share_of_exposure_median"] for r in recs if r["fund_type"] == t])),
                            "median_slope_stockleg": float(np.median([r["slope_stockleg_on_model_demand"] for r in recs if r["fund_type"] == t and r["slope_stockleg_on_model_demand"] is not None] or [np.nan])),
                            "median_slope_futleg": float(np.median([r["slope_futleg_on_model_demand"] for r in recs if r["fund_type"] == t and r["slope_futleg_on_model_demand"] is not None] or [np.nan]))}
                        for t in ["stock-index", "futures-index"]},
            "note": "slope = KRW traded in the leg per KRW of model demand (L^2-L)*AUM_{t-1}*r1_t, at unchanged CU count; CU-count changes (creations/redemptions) are not trades of the rebalancing kind and are excluded by construction"}
    # (d) donor pool, if built
    dp = os.path.join(m.DATA, "donor_pool_20260527.json")
    if os.path.exists(dp):
        pool = json.load(open(dp)); rows = {"mkt": [], "mkt_us": []}
        donors = sorted(set(pool["donors"]["005930"] + pool["donors"]["000660"]))
        SD = {c: m.build_series(c) for c in donors if os.path.exists(os.path.join(m.DATA, f"daily_{c}.parquet"))}
        for A in SD:
            for Bc in SD:
                if A == Bc: continue
                f = pd.DataFrame({"r_on": SD[Bc].r_on, "xA": SD[A].r1, "xB": SD[Bc].r1, "m": mkt.r1}).join(us); f = f[(f.index >= m.PRE_START) & (f.index <= m.FREEZE)]
                for cname in rows:
                    c = m.did(f, "r_on", CTRL[cname])
                    if c: rows[cname].append({"pair": f"{A}->{Bc}", "z_hc": c["did_z_hc"], "z_nw": c["did_z_nw"]})
        s1 = json.load(open(os.path.join(m.OUT, "summary.json")))
        D = {"n_donors": len(SD), "donors": sorted(SD)}
        for cname, rr in rows.items():
            zs = np.array([r["z_hc"] for r in rr]); zn = np.array([r["z_nw"] for r in rr])
            for tname in m.TREATED:
                cell = s1["H1"][tname]["cells"][f"r_on|{cname}|nodummy|full"]
                D[f"{tname}|{cname}"] = {"n_pairs": len(rr), "rank_hc_one_sided": int((zs <= cell["did_z_hc"]).sum()) + 1, "rank_nw_one_sided": int((zn <= cell["did_z_nw"]).sum()) + 1,
                                        "placebo_z_hc_mean": float(zs.mean()), "placebo_z_hc_sd": float(zs.std(ddof=1))}
            D[f"pairs|{cname}"] = rr
        out["donor_pool"] = D
    json.dump(out, open(OUT, "w"), indent=1, default=float)
    for k, v in H1e.items():
        if v and "r_on" in k: print(f"{k:45s} DiD z_hc={v['did_z_hc']:+.2f} z_nw={v['did_z_nw']:+.2f} post b={v['post']['b']:+.3f} n={v['pre']['n']}/{v['post']['n']}")
    for k, v in H2.items(): print(f"{k:16s} b_stock={v['b_stock']:+.4f} (t {v['t_nw_stock']:+.2f}) b_fut={v['b_fut']:+.4f} (t {v['t_nw_fut']:+.2f}) MDE_fut={v['mde_fut_one_sided_80pct']:.4f} corr(gs,gf)={v['corr_g_stock_g_fut']:.2f} fut share of K={v['share_fut_in_K_mean']:.3f}")
    if "direct_measure_pdf" in out:
        for r in out["direct_measure_pdf"]["per_fund"]: print(f"{r['code']} {r['fund_type']:13s} stock share of exposure={r['stock_share_of_exposure_median']:.2f} exp/NAV={r['exposure_over_nav_median']:.2f} slope stock={r['slope_stockleg_on_model_demand']} fut={r['slope_futleg_on_model_demand']} days changed={r['share_days_stock_shares_changed']:.2f}")
        print(out["direct_measure_pdf"]["summary"])
    if "donor_pool" in out: print({k: v for k, v in out["donor_pool"].items() if not k.startswith("pairs") and k != "donors"})
    print("written", OUT)

if __name__ == "__main__":
    main()
