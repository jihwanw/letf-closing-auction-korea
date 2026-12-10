"""Figures for the JFSR manuscript (matplotlib, PDF). Data: KRX daily ETF series, results/m7v4_letf/{summary,stage2}.json, pdf_legs_*.parquet.
Run: venv python code/make_figs_letf.py (from paper/m7v4_jfsr)."""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); PAPER = os.path.dirname(HERE); FSP = os.path.abspath(os.path.join(PAPER, "..", ".."))
R = os.path.join(FSP, "results", "m7v4_letf"); DATA = os.path.join(FSP, "data", "m7"); FIG = os.path.join(PAPER, "figs")
sys.path.insert(0, os.path.join(FSP, "code")); import m7v4_letf_analysis as m; import m7v4_stage2_analysis as st2
s1 = json.load(open(os.path.join(R, "summary.json"))); s2 = json.load(open(os.path.join(R, "stage2.json")))
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
C1, C2, C3 = "#1f4e79", "#c0504d", "#7f7f7f"

# Figure 1: gains, total and by fund type, both complexes
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, (und, lab) in zip(axes, [("000660", "SK hynix complex"), ("005930", "Samsung Electronics complex")]):
    g = m.gamma_series(und); gs_ = st2.gamma_subset(und, st2.STOCK_FUNDS[und]); gf_ = st2.gamma_subset(und, st2.FUT_FUNDS[und])
    ax.plot(g.index, g.values, color=C1, lw=1.4, label="total $\\gamma_t$")
    ax.plot(gs_.index, gs_.values, color=C2, lw=1.0, label="stock-index funds")
    ax.plot(gf_.index, gf_.values, color=C3, lw=1.0, label="futures-index funds")
    ax.set_title(lab); ax.set_xlabel("2026"); ax.tick_params(axis="x", labelrotation=0)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b"))
axes[0].set_ylabel("$\\gamma_t = K_{t-1}/\\mathrm{ADV}_{t-1}$")
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(os.path.join(FIG, "fig1_gains.pdf")); plt.close(fig)

# Figure 2: placebo distributions (two sets) with treated z
P = s1["placebo"]; D = s2["donor_pool"]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
for ax, (rows, key, lab) in zip(axes, [(P["pairs|mkt"], "hy_to_ss|mkt", "14 large caps (182 ordered pairs)"), (D["pairs|mkt"], "hy_to_ss|mkt", f"matched donors ({D['hy_to_ss|mkt']['n_pairs']} ordered pairs)")]):
    zs = np.array([x["z_hc"] for x in rows]); ax.hist(zs, bins=25, color="#bfbfbf", edgecolor="white")
    zt = s1["H1"]["hy_to_ss"]["cells"]["r_on|mkt|nodummy|full"]["did_z_hc"]; zs_smh = s1["H1"]["hy_to_ss"]["cells"]["r_on|mkt_us|nodummy|full"]["did_z_hc"]
    zr = s1["H1"]["ss_to_hy"]["cells"]["r_on|mkt|nodummy|full"]["did_z_hc"]
    ax.axvline(zt, color=C1, lw=1.6, label="SK hynix $\\to$ Samsung (KOSPI 200)"); ax.axvline(zs_smh, color=C1, lw=1.2, ls="--", label="SK hynix $\\to$ Samsung (+SMH)")
    ax.axvline(zr, color=C2, lw=1.6, label="Samsung $\\to$ SK hynix (KOSPI 200)")
    ax.set_title(lab); ax.set_xlabel("slope-change $z$ (HC) of control pairs")
axes[0].set_ylabel("number of pairs"); axes[0].legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig2_placebo.pdf")); plt.close(fig)

# Figure 3: where the rebalancing is executed (PDF): (a) scatter for the largest stock-index fund of each complex; (b) slopes per fund
recs = s2["direct_measure_pdf"]["per_fund"]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1.1, 1.4]})
ax = axes[0]
for code, col, lab in [("0193T0", C1, "SK hynix"), ("0193W0", C2, "Samsung")]:
    d = pd.read_parquet(os.path.join(R, f"pdf_legs_{code}.parquet")).dropna(subset=["stock_leg_trade_krw", "fut_leg_trade_krw", "model_demand_krw"])
    ax.scatter(d.model_demand_krw / 1e9, d.stock_leg_trade_krw / 1e9, s=9, color=col, alpha=0.7, label=f"{lab}: stock leg")
    ax.scatter(d.model_demand_krw / 1e9, d.fut_leg_trade_krw / 1e9, s=9, marker="x", color=col, alpha=0.6, label=f"{lab}: futures leg")
lim = ax.get_xlim(); ax.plot(lim, lim, color="k", lw=0.6, ls=":"); ax.plot(lim, [0.5 * x for x in lim], color="k", lw=0.6, ls="--")
ax.set_xlabel("model demand $(L^2-L)\\,\\mathrm{AUM}_{t-1}\\,r_{1,t}$ (KRW bn)"); ax.set_ylabel("KRW traded on day $t$ (bn)"); ax.legend(frameon=False, fontsize=8, loc="lower right", title="KODEX 2x funds", title_fontsize=8)
ax = axes[1]
order = sorted(recs, key=lambda x: (x["fund_type"] != "stock-index", x["underlying"], -(x["slope_stockleg_on_model_demand"] or 0)))
names = {"0192L0": "RISE hynix", "0192M0": "RISE Samsung", "0193K0": "PLUS Samsung", "0193L0": "PLUS Samsung fut $-$2x", "0193T0": "KODEX hynix", "0193W0": "KODEX Samsung", "0194M0": "ACE Samsung", "0194N0": "KIWOOM Samsung fut", "0194R0": "KIWOOM hynix fut", "0194T0": "ACE hynix", "0195R0": "TIGER Samsung", "0195S0": "TIGER hynix", "0197W0": "SOL hynix", "0197X0": "SOL hynix fut $-$2x", "0198B0": "1Q Samsung fut", "0198D0": "1Q hynix fut"}
y = np.arange(len(order)); ss_ = [x["slope_stockleg_on_model_demand"] or 0 for x in order]; fs_ = [x["slope_futleg_on_model_demand"] or 0 for x in order]
ax.barh(y, ss_, color=C2, label="stock leg"); ax.barh(y, fs_, left=ss_, color=C3, label="futures leg")
ax.set_yticks(y); ax.set_yticklabels([names[x["code"]] for x in order], fontsize=8.5); ax.invert_yaxis(); ax.axvline(1, color="k", lw=0.6, ls=":")
ax.set_xlim(0, 1.65); ax.set_xlabel("won traded per won of model demand"); ax.legend(frameon=False, fontsize=8.5, loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig3_legs.pdf")); plt.close(fig)

# Figure 4: rolling 60-day cross-slope (Samsung overnight on SK hynix daily return), KOSPI 200 control, with launch line
S = {c: m.build_series(c) for c in ["005930", "000660", "069500"]}
f = pd.DataFrame({"y": S["005930"].r_on, "xA": S["000660"].r1, "xB": S["005930"].r1, "mk": S["069500"].r1}).dropna(); f = f[f.index >= m.PRE_START]
W = 60; bs, ses, idx = [], [], []
for i in range(W, len(f) + 1):
    w = f.iloc[i - W:i]; b, se_hc, se_nw = m.ols_full(w.y.values, w[["xA", "xB", "mk"]].values); bs.append(b[0]); ses.append(se_nw[0]); idx.append(w.index[-1])
bs, ses = np.array(bs), np.array(ses)
fig, ax = plt.subplots(figsize=(7.2, 2.9))
ax.plot(idx, bs, color=C1, lw=1.4, label="rolling 60-day cross-slope (window end date)"); ax.fill_between(idx, bs - 1.96 * ses, bs + 1.96 * ses, color=C1, alpha=0.15, label="$\\pm$1.96 NW s.e.")
ax.axhline(0, color="k", lw=0.6); ax.axvline(m.LAUNCH, color=C2, lw=1.2, ls="--", label="launch 27 May 2026"); ax.axvline(pd.Timestamp("2026-07-31"), color=C3, lw=1.0, ls=":", label="deposit rule 31 July 2026")
ax.set_ylabel("$b_{\\mathrm{cross}}$"); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b")); ax.set_xlabel("2026"); ax.legend(frameon=False, fontsize=8.5, loc="lower left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig4_rolling.pdf")); plt.close(fig)
idx = pd.DatetimeIndex(idx); pre_mask = idx < m.LAUNCH
json.dump({"fig4_rolling_last_b": float(bs[-1]), "fig4_rolling_min_b": float(bs.min()), "fig4_rolling_min_date": str(idx[int(bs.argmin())].date()),
           "fig4_pre_min_b": float(bs[pre_mask].min()), "fig4_pre_max_b": float(bs[pre_mask].max()), "fig4_window": W,
           "fig4_last_date": str(idx[-1].date())}, open(os.path.join(R, "fig_stats.json"), "w"), indent=1)
print("figures written")
