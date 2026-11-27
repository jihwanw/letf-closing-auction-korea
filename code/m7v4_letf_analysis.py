"""
M7-v4 — pre-specified analysis of the Korean single-stock LETF episode, freeze 2026-11-25.
Plan: paper/m7v2_qf/prereg/ANALYSIS_PLAN_LETF_2026-11-25.md (registered commit e7deca8a, amendment A1 commit 6d4374c4).
Stage 1 (this script): H1 grid without event dummies, placebo rank test (182 ordered control pairs),
block bootstrap, gamma interaction with full gamma and predetermined gamma (H3), intraday windows (H4, amended A1).
Not here (stage 2, after primary-source facts): event-dummy cells, VI/sidecar exclusions, H2 stock/futures split, donor pool.
Output: results/m7v4_letf/summary.json   Run: venv python code/m7v4_letf_analysis.py
"""
import json, os, hashlib, datetime
import numpy as np, pandas as pd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(BASE, "data", "m7")
OUT = os.path.join(BASE, "results", "m7v4_letf"); os.makedirs(OUT, exist_ok=True)
FREEZE = pd.Timestamp("2026-11-25"); LAUNCH = pd.Timestamp("2026-05-27"); PRE_START = pd.Timestamp("2026-01-02")
SEED, B, BLOCK, NW_LAG = 20261125, 2000, 10, 5
TREATED = {"hy_to_ss": ("000660", "005930"), "ss_to_hy": ("005930", "000660")}
CONTROLS = ["005380","000270","373220","006400","005490","051910","035420","035720",
            "105560","055550","207940","068270","012330","066570"]
FUNDS = {"005930": ["0193W0","0195R0","0194M0","0192M0","0198B0","0193K0","0194N0","0193L0"],
         "000660": ["0193T0","0195S0","0197X0","0194T0","0197W0","0192L0","0198D0","0194R0"]}
LEV = {"0193L0": -2, "0197X0": -2}   # inverse 2x; all others +2 (PRODUCT_TABLE_draft_20261124.md; prospectus check pending)

# ------------------------------------------------------------------ data
def load_daily(code):
    d = pd.read_parquet(os.path.join(DATA, f"daily_{code}.parquet")); d.index = pd.to_datetime(d.index).tz_localize(None)
    return d[d.index <= FREEZE]

def build_series(code):
    d = load_daily(code)
    return pd.DataFrame({"r1": np.log(d.Close / d.Close.shift(1)),
                         "r_on": np.log(d.Open.shift(-1) / d.Close),      # needs Open(t+1) <= freeze: last usable t = 11/24
                         "r_nd": np.log(d.Close.shift(-1) / d.Close),
                         "krw_val": d.Volume * d.Close})

def load_bars(code):
    b = pd.read_parquet(os.path.join(DATA, f"bars5m_{code}.parquet")); idx = pd.DatetimeIndex(b.index).tz_convert("Asia/Seoul")
    b = b.copy(); b.index = idx
    day = idx.tz_localize(None).normalize()
    p15 = b.groupby(day)["Close"].last()                 # close of the last bar of the day (label 14:55 -> price at 15:00)
    first_open = b.groupby(day)["Open"].first()
    nbars = b.groupby(day).size()
    out = pd.DataFrame({"p15": p15, "open_bar": first_open, "nbars": nbars})
    return out[out.index <= FREEZE]

def gamma_series(underlying, predetermined=False):
    ws = []
    for code in FUNDS[underlying]:
        df = pd.read_parquet(os.path.join(DATA, f"krx_etf_daily_{code}.parquet")); df.index = pd.to_datetime(df.index).tz_localize(None)
        L = LEV.get(code, 2)
        shrs = df["LIST_SHRS"].shift(2) if predetermined else df["LIST_SHRS"].shift(1)
        aum_lag = shrs * df["LST_NAV"].shift(1)
        ws.append(((L * L - L) * aum_lag).rename(code))
    K = pd.concat(ws, axis=1).sum(axis=1, min_count=1)
    val = build_series(underlying)["krw_val"]
    adv = val.rolling(20, min_periods=5).mean().shift(1)
    g = (K / adv).rename("gamma")
    return g[(g.index >= LAUNCH) & (g.index <= FREEZE)]

# ------------------------------------------------------------------ estimation
def ols_full(y, X):
    Xm = np.column_stack([np.ones(len(X)), X]); n, k = Xm.shape
    beta, *_ = np.linalg.lstsq(Xm, y, rcond=None); e = y - Xm @ beta
    XtXi = np.linalg.inv(Xm.T @ Xm); S = Xm * e[:, None]
    cov_hc = XtXi @ (S.T @ S) @ XtXi * n / (n - k)
    G = S.T @ S
    for h in range(1, NW_LAG + 1):
        w = 1 - h / (NW_LAG + 1); Gh = S[h:].T @ S[:-h]; G += w * (Gh + Gh.T)
    cov_nw = XtXi @ G @ XtXi
    return beta[1:], np.sqrt(np.diag(cov_hc))[1:], np.sqrt(np.maximum(np.diag(cov_nw), 0))[1:]

def fit(df, ycol, xcols):
    d = df[[ycol] + xcols].dropna()
    if len(d) < 25: return None
    b, se_hc, se_nw = ols_full(d[ycol].values, d[xcols].values)
    return {"b": float(b[0]), "se_hc": float(se_hc[0]), "se_nw": float(se_nw[0]),
            "t_hc": float(b[0] / se_hc[0]), "t_nw": float(b[0] / se_nw[0]), "n": int(len(d)),
            "coef_all": {c: float(v) for c, v in zip(xcols, b)}}

def did(df, ycol, xcols):
    pre, post = df[df.index < LAUNCH], df[df.index >= LAUNCH]
    fp, fq = fit(pre, ycol, xcols), fit(post, ycol, xcols)
    if not fp or not fq: return None
    z_hc = (fq["b"] - fp["b"]) / np.sqrt(fp["se_hc"]**2 + fq["se_hc"]**2)
    z_nw = (fq["b"] - fp["b"]) / np.sqrt(fp["se_nw"]**2 + fq["se_nw"]**2)
    return {"pre": fp, "post": fq, "diff": float(fq["b"] - fp["b"]), "did_z_hc": float(z_hc), "did_z_nw": float(z_nw)}

def block_resample(d, rng):
    n = len(d); nb = int(np.ceil(n / BLOCK)); starts = rng.integers(0, max(n - BLOCK, 1) + 1, nb)
    idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
    return d.iloc[idx]

def boot_did(df, ycol, xcols, rng):
    pre, post = df[df.index < LAUNCH].dropna(subset=[ycol] + xcols), df[df.index >= LAUNCH].dropna(subset=[ycol] + xcols)
    diffs, posts = [], []
    for _ in range(B):
        p, q = block_resample(pre, rng), block_resample(post, rng)
        bp = ols_full(p[ycol].values, p[xcols].values)[0][0]; bq = ols_full(q[ycol].values, q[xcols].values)[0][0]
        diffs.append(bq - bp); posts.append(bq)
    diffs, posts = np.array(diffs), np.array(posts)
    return {"B": B, "block": BLOCK, "diff_ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "p_diff_ge_0": float(np.mean(diffs >= 0)), "post_ci95": [float(np.percentile(posts, 2.5)), float(np.percentile(posts, 97.5))],
            "p_post_ge_0": float(np.mean(posts >= 0))}

def boot_coef(d, ycol, xcols, j, rng):
    d = d.dropna(subset=[ycol] + xcols); vals = []
    for _ in range(B):
        q = block_resample(d, rng); vals.append(ols_full(q[ycol].values, q[xcols].values)[0][j])
    vals = np.array(vals)
    return {"B": B, "block": BLOCK, "ci95": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))], "p_ge_0": float(np.mean(vals >= 0))}

# ------------------------------------------------------------------ main
def main():
    rng = np.random.default_rng(SEED)
    codes = set(sum(TREATED.values(), ())) | set(CONTROLS) | {"069500"}
    S = {c: build_series(c) for c in codes}
    smh = load_daily("SMH"); us = np.log(smh.Close / smh.Close.shift(1)).rename("us")
    mkt = S["069500"]
    def frame(A, Bc):
        return pd.DataFrame({"r_on": S[Bc].r_on, "r_nd": S[Bc].r_nd, "xA": S[A].r1, "xB": S[Bc].r1, "m": mkt.r1}).join(us)
    CTRL = {"mkt": ["xA", "xB", "m"], "mkt_us": ["xA", "xB", "m", "us"], "none": ["xA", "xB"]}
    out = {"meta": {"freeze": str(FREEZE.date()), "launch": str(LAUNCH.date()), "pre_start": str(PRE_START.date()),
                    "seed": SEED, "B": B, "block_days": BLOCK, "nw_lag": NW_LAG, "run_at": datetime.datetime.now().isoformat(timespec="seconds"),
                    "plan_commit": "e7deca8a (plan) / 6d4374c4 (A1)", "stage": 1,
                    "note": "overnight/next-day windows usable through t=2026-11-24 (window must close by the 2026-11-25 close)"}}
    # ---- H1 grid for treated pairs (no event dummies: stage 1)
    H1 = {}
    for name, (A, Bc) in TREATED.items():
        f = frame(A, Bc); f = f[(f.index >= PRE_START) & (f.index <= FREEZE)]
        H1[name] = {"n_pre": int(((f.index < LAUNCH) & f.r_on.notna()).sum()), "n_post": int(((f.index >= LAUNCH) & f.r_on.notna()).sum()), "cells": {}}
        for dep in ["r_on", "r_nd"]:
            for cname, xc in CTRL.items():
                cell = did(f, dep, xc)
                if cell and name == "hy_to_ss" and dep == "r_on" and cname in ("mkt", "mkt_us"):
                    cell["bootstrap"] = boot_did(f, dep, xc, rng)
                H1[name]["cells"][f"{dep}|{cname}|nodummy|full"] = cell
    out["H1"] = H1
    # ---- placebo: 182 ordered control pairs, DiD z on r_on, mkt and mkt_us controls
    plc = {"mkt": [], "mkt_us": []}
    for A in CONTROLS:
        for Bc in CONTROLS:
            if A == Bc: continue
            f = frame(A, Bc); f = f[(f.index >= PRE_START) & (f.index <= FREEZE)]
            for cname in plc:
                c = did(f, "r_on", CTRL[cname])
                if c: plc[cname].append({"pair": f"{A}->{Bc}", "z_hc": c["did_z_hc"], "z_nw": c["did_z_nw"], "b_post": c["post"]["b"], "diff": c["diff"]})
    PL = {}
    for cname, rows in plc.items():
        zs = np.array([r["z_hc"] for r in rows]); zn = np.array([r["z_nw"] for r in rows])
        for tname in TREATED:
            cell = H1[tname]["cells"][f"r_on|{cname}|nodummy|full"]
            if not cell: continue
            PL[f"{tname}|{cname}"] = {"n_pairs": len(rows), "treated_z_hc": cell["did_z_hc"], "treated_z_nw": cell["did_z_nw"],
                                      "rank_hc_one_sided": int((zs <= cell["did_z_hc"]).sum()) + 1, "rank_nw_one_sided": int((zn <= cell["did_z_nw"]).sum()) + 1,
                                      "placebo_z_hc_mean": float(zs.mean()), "placebo_z_hc_sd": float(zs.std(ddof=1)),
                                      "placebo_z_hc_quantiles": {q: float(np.percentile(zs, q)) for q in (1, 5, 50, 95, 99)}}
        PL[f"pairs|{cname}"] = rows
    out["placebo"] = PL
    # ---- gamma interaction (H1b) and predetermined gamma (H3), post sample, r_on, controls mkt and mkt_us
    G = {}
    for name, (A, Bc) in TREATED.items():
        f = frame(A, Bc); f = f[(f.index >= LAUNCH) & (f.index <= FREEZE)]
        for gname, pred in [("gamma_full", False), ("gamma_pre", True)]:
            g = gamma_series(A, predetermined=pred); d = f.join(g).dropna(subset=["gamma"])
            gs = (d.gamma - d.gamma.mean()) / d.gamma.std(); d = d.assign(gxA=gs * d.xA)
            for cname in ("mkt", "mkt_us"):
                xc = CTRL[cname] + ["gxA"]; r = fit(d, "r_on", xc)
                if r:
                    r = {"b_gxA": r["coef_all"]["gxA"], "n": r["n"], "gamma_mean": float(d.gamma.mean()), "gamma_sd": float(d.gamma.std()),
                         "gamma_min": float(d.gamma.min()), "gamma_max": float(d.gamma.max()), "coef_all": r["coef_all"]}
                    bb, se_hc, se_nw = ols_full(d.dropna(subset=["r_on"] + xc)["r_on"].values, d.dropna(subset=["r_on"] + xc)[xc].values)
                    r.update({"se_hc": float(se_hc[-1]), "se_nw": float(se_nw[-1]), "t_hc": float(bb[-1] / se_hc[-1]), "t_nw": float(bb[-1] / se_nw[-1])})
                    if name == "hy_to_ss": r["bootstrap"] = boot_coef(d, "r_on", xc, len(xc) - 1, rng)
                G[f"{name}|{gname}|{cname}"] = r
        gf, gp = gamma_series(A, False), gamma_series(A, True)
        G[f"{name}|gamma_decomp"] = {"corr_full_pre": float(gf.corr(gp)), "share_flow_var": float(1 - (gp.var() / gf.var())) if gf.var() > 0 else None,
                                      "mean_full": float(gf.mean()), "mean_pre": float(gp.mean()), "n": int(gf.notna().sum())}
    out["gamma"] = G
    # ---- H4 intraday windows (A1 spec): dep in {r_last_B, r_pa_B, r_on_B}; driver r_pre_A; controls r_pre_B, r_pre_mkt; interaction gamma_std*r_pre_A
    bars = {c: load_bars(c) for c in ["005930", "000660", "069500"]}
    H4 = {"window_facts": {c: {"days": int(len(b)), "nbars_mode": int(b.nbars.mode().iloc[0]), "first": str(b.index.min().date()), "last": str(b.index.max().date())} for c, b in bars.items()}}
    def intraday(code):
        d = load_daily(code); b = bars[code]; j = d.join(b, how="inner")
        return pd.DataFrame({"r_pa": np.log(j.p15 / j.Open), "r_last": np.log(j.Close / j.p15), "r_pre": np.log(j.p15 / j.Close.shift(1)),
                             "r_on": np.log(j.Open.shift(-1) / j.Close), "open_gap_bar_vs_daily": np.log(j.open_bar / j.Open)})
    I = {c: intraday(c) for c in bars}
    for name, (A, Bc) in TREATED.items():
        g = gamma_series(A, False); gp = gamma_series(A, True)
        d = pd.DataFrame({"y_last": I[Bc].r_last, "y_pa": I[Bc].r_pa, "y_on": I[Bc].r_on, "dA": I[A].r_pre, "dB": I[Bc].r_pre, "dm": I["069500"].r_pre}).join(g).join(gp.rename("gamma_pre"))
        d = d[(d.index >= LAUNCH) & (d.index <= FREEZE)].dropna(subset=["dA", "dB", "dm", "gamma"])
        gs = (d.gamma - d.gamma.mean()) / d.gamma.std(); d = d.assign(gdA=gs * d.dA)
        gps = (d.gamma_pre - d.gamma_pre.mean()) / d.gamma_pre.std(); d = d.assign(gpdA=gps * d.dA)
        for ycol in ["y_last", "y_pa", "y_on"]:
            for gcol in ["gdA", "gpdA"]:
                xc = ["dA", "dB", "dm", gcol]; dd = d.dropna(subset=[ycol] + xc)
                if len(dd) < 25: continue
                bb, se_hc, se_nw = ols_full(dd[ycol].values, dd[xc].values)
                cell = {"b_level_dA": float(bb[0]), "b_inter": float(bb[-1]), "se_hc": float(se_hc[-1]), "se_nw": float(se_nw[-1]),
                        "t_hc": float(bb[-1] / se_hc[-1]), "t_nw": float(bb[-1] / se_nw[-1]), "n": int(len(dd)),
                        "y_sd": float(dd[ycol].std())}
                if name == "hy_to_ss" and gcol == "gdA": cell["bootstrap"] = boot_coef(dd, ycol, xc, len(xc) - 1, rng)
                H4[f"{name}|{ycol}|{gcol}"] = cell
        H4[f"{name}|open_gap_check"] = {"max_abs_log_gap_bar_open_vs_daily_open": float(I[Bc].open_gap_bar_vs_daily.abs().max())}
    out["H4"] = H4
    # ---- bug-first thresholds (plan §6)
    hz = H1["hy_to_ss"]["cells"]["r_on|mkt_us|nodummy|full"]
    flags = {"abs_z_gt_6": bool(abs(hz["did_z_hc"]) > 6) if hz else None,
             "frozen_reference": {"z_hc_mkt_us_2026-08-21": -2.82, "nw": -2.72, "rank": "1/183", "b_post_minus_pre": None},
             "placebo_mean_within_1sd_of_0": bool(abs(PL["hy_to_ss|mkt_us"]["placebo_z_hc_mean"]) < PL["hy_to_ss|mkt_us"]["placebo_z_hc_sd"]) if "hy_to_ss|mkt_us" in PL else None}
    out["bug_checks"] = flags
    # ---- data checksums
    out["meta"]["data_sha256"] = {f: hashlib.sha256(open(os.path.join(DATA, f), "rb").read()).hexdigest()[:16]
                                  for f in sorted(os.listdir(DATA)) if f.startswith(("daily_", "krx_etf_daily_", "bars5m_")) and f.endswith(".parquet")}
    json.dump(out, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)
    # console
    for name in TREATED:
        for key in ["r_on|mkt|nodummy|full", "r_on|mkt_us|nodummy|full", "r_nd|mkt|nodummy|full"]:
            c = H1[name]["cells"][key]
            if c: print(f"{name:9s} {key:26s} pre b={c['pre']['b']:+.4f} post b={c['post']['b']:+.4f} (t_nw {c['post']['t_nw']:+.2f}) DiD z_hc={c['did_z_hc']:+.2f} z_nw={c['did_z_nw']:+.2f} n={c['pre']['n']}/{c['post']['n']}")
    for k, v in PL.items():
        if not k.startswith("pairs"): print(k, {kk: v[kk] for kk in ("n_pairs", "treated_z_hc", "rank_hc_one_sided", "rank_nw_one_sided", "placebo_z_hc_mean")})
    for k, v in G.items():
        if "gamma_decomp" in k: print(k, v)
        else: print(f"{k:34s} b={v['b_gxA']:+.4f} t_nw={v['t_nw']:+.2f} n={v['n']}")
    for k, v in H4.items():
        if "|y_" in k: print(f"{k:28s} b_inter={v['b_inter']:+.4f} t_nw={v['t_nw']:+.2f} n={v['n']} y_sd={v['y_sd']:.4f}")
    print("bug checks:", flags); print("written", os.path.join(OUT, "summary.json"))

if __name__ == "__main__":
    main()
