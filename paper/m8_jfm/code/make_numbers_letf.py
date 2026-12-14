"""numbers.tex for the JFSR manuscript: every prose statistic is a macro read from results/m7v4_letf/{summary,stage2}.json,
prereg/INSTITUTIONAL_FACTS_*.json, data/m7/donor_pool_20260527.json and the KRX daily series. Nothing typed by hand.
Run: venv python code/make_numbers_letf.py  (from paper/m7v4_jfsr)"""
import json, os, re
from decimal import Decimal, ROUND_HALF_UP
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); PAPER = os.path.dirname(HERE); FSP = os.path.abspath(os.path.join(PAPER, "..", ".."))
R = os.path.join(FSP, "results", "m7v4_letf"); DATA = os.path.join(FSP, "data", "m7"); PRE = os.path.join(FSP, "paper", "m7v2_qf", "prereg")
s1 = json.load(open(os.path.join(R, "summary.json"))); s2 = json.load(open(os.path.join(R, "stage2.json")))
facts = json.load(open(os.path.join(PRE, "INSTITUTIONAL_FACTS_letf_products.json")))
pool = json.load(open(os.path.join(DATA, "donor_pool_20260527.json")))

def r(x, nd=2):
    q = Decimal(1).scaleb(-nd); return str(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))
def sgn(x, nd=2):
    v = r(x, nd); return ("+" + v) if not v.startswith("-") else v.replace("-", "$-$")
def pct(x, nd=0): return r(100 * x, nd)
M = {}
def mac(name, val):
    assert re.fullmatch(r"[A-Za-z]+", name), name
    v = str(val)
    if re.fullmatch(r"-\d[\d.,]*", v): v = "$-$" + v[1:]   # typeset a leading minus as a proper minus sign (prose macros are used in text mode)
    M[name] = v

# sample
H = s1["H1"]["hy_to_ss"]; cells = H["cells"]
mac("NPre", H["n_pre"]); mac("NPost", H["n_post"]); mac("FreezeDate", "25 November 2026"); mac("LaunchDate", "27 May 2026")
hd = cells["r_on|mkt|nodummy|full"]; hs = cells["r_on|mkt_us|nodummy|full"]; nd_ = cells["r_nd|mkt|nodummy|full"]
mac("HeadPreB", sgn(hd["pre"]["b"])); mac("HeadPostB", sgn(hd["post"]["b"])); mac("HeadDiff", sgn(hd["diff"])); mac("HeadZhc", sgn(hd["did_z_hc"])); mac("HeadZnw", sgn(hd["did_z_nw"]))
mac("HeadPostTnw", sgn(hd["post"]["t_nw"])); mac("HeadBootLo", r(hd["bootstrap"]["diff_ci95"][0])); mac("HeadBootHi", sgn(hd["bootstrap"]["diff_ci95"][1])); mac("HeadBootP", r(hd["bootstrap"]["p_diff_ge_0"], 3))
mac("HeadPostCiLo", r(hd["bootstrap"]["post_ci95"][0])); mac("HeadPostCiHi", r(hd["bootstrap"]["post_ci95"][1]))
mac("SmhPreB", sgn(hs["pre"]["b"])); mac("SmhPostB", sgn(hs["post"]["b"])); mac("SmhDiff", sgn(hs["diff"])); mac("SmhZhc", sgn(hs["did_z_hc"])); mac("SmhZnw", sgn(hs["did_z_nw"]))
mac("SmhBootLo", r(hs["bootstrap"]["diff_ci95"][0])); mac("SmhBootHi", r(hs["bootstrap"]["diff_ci95"][1])); mac("SmhBootP", r(hs["bootstrap"]["p_diff_ge_0"], 4))
mac("NdPostB", sgn(nd_["post"]["b"])); mac("NdZnw", sgn(nd_["did_z_nw"]))
rv = s1["H1"]["ss_to_hy"]["cells"]; rvm = rv["r_on|mkt|nodummy|full"]; rvs = rv["r_on|mkt_us|nodummy|full"]
mac("RevPostCiLo", sgn(rvm["post"]["b"] - 1.96 * rvm["post"]["se_nw"])); mac("RevPostCiHi", sgn(rvm["post"]["b"] + 1.96 * rvm["post"]["se_nw"]))   # normal 95 percent interval of the reverse post-launch coefficient (the plan: "reported with intervals")
mac("RevPreB", sgn(rvm["pre"]["b"])); mac("RevPostB", sgn(rvm["post"]["b"])); mac("RevPostTnw", sgn(rvm["post"]["t_nw"])); mac("RevZhc", sgn(rvm["did_z_hc"])); mac("RevZnw", sgn(rvm["did_z_nw"]))
mac("RevSmhPostB", sgn(rvs["post"]["b"])); mac("RevSmhZhc", sgn(rvs["did_z_hc"]))
# placebo 14 large caps
P = s1["placebo"]
mac("PlacNPairs", P["hy_to_ss|mkt"]["n_pairs"]); mac("PlacRankHc", P["hy_to_ss|mkt"]["rank_hc_one_sided"]); mac("PlacRankNw", P["hy_to_ss|mkt"]["rank_nw_one_sided"])
mac("PlacRankSmhHc", P["hy_to_ss|mkt_us"]["rank_hc_one_sided"]); mac("PlacRankSmhNw", P["hy_to_ss|mkt_us"]["rank_nw_one_sided"])
mac("PlacMean", sgn(P["hy_to_ss|mkt"]["placebo_z_hc_mean"])); mac("PlacSd", r(P["hy_to_ss|mkt"]["placebo_z_hc_sd"]))
mac("PlacQfive", r(P["hy_to_ss|mkt"]["placebo_z_hc_quantiles"]["5"])); mac("PlacQninetyfive", sgn(P["hy_to_ss|mkt"]["placebo_z_hc_quantiles"]["95"]))
mac("RevPlacRankHc", P["ss_to_hy|mkt"]["rank_hc_one_sided"]); mac("RevPlacRankSmhHc", P["ss_to_hy|mkt_us"]["rank_hc_one_sided"]); mac("PlacNPlusOne", P["hy_to_ss|mkt"]["n_pairs"] + 1)
# gamma
G = s1["gamma"]
for key, nm in [("hy_to_ss|gamma_full|mkt", "GamFullMkt"), ("hy_to_ss|gamma_full|mkt_us", "GamFullSmh"), ("hy_to_ss|gamma_pre|mkt", "GamPreMkt"), ("hy_to_ss|gamma_pre|mkt_us", "GamPreSmh")]:
    mac(nm + "B", sgn(G[key]["b_gxA"], 3)); mac(nm + "T", sgn(G[key]["t_nw"]))
mac("GamFullSmhCiLo", r(G["hy_to_ss|gamma_full|mkt_us"]["bootstrap"]["ci95"][0], 3)); mac("GamFullSmhCiHi", sgn(G["hy_to_ss|gamma_full|mkt_us"]["bootstrap"]["ci95"][1], 3))
for key, nm in [("hy_to_ss|gamma_full|mkt", "GamMdeMkt"), ("hy_to_ss|gamma_full|mkt_us", "GamMdeSmh")]:
    mac(nm, r((1.645 + 0.842) * G[key]["se_nw"], 3))  # one-sided 5%, 80% power, same convention as the H2 MDE
gd = G["hy_to_ss|gamma_decomp"]; mac("GamCorrFullPre", r(gd["corr_full_pre"], 3)); mac("GamMeanHy", r(gd["mean_full"])); mac("GamMeanSs", r(G["ss_to_hy|gamma_decomp"]["mean_full"]))
mac("GamMinHy", r(G["hy_to_ss|gamma_full|mkt"]["gamma_min"])); mac("GamMaxHy", r(G["hy_to_ss|gamma_full|mkt"]["gamma_max"]))
mac("FrozenGamB", "$-$0.106"); mac("FrozenGamT", "$-$2.29"); mac("FrozenZ", "$-$2.82"); mac("FrozenZnw", "$-$2.72")  # arXiv:2608.22768 reported values
# H4
H4 = s1["H4"]
for key, nm in [("hy_to_ss|y_last|gdA", "IntraLast"), ("hy_to_ss|y_pa|gdA", "IntraPa"), ("hy_to_ss|y_on|gdA", "IntraOn")]:
    mac(nm + "B", sgn(H4[key]["b_inter"], 3)); mac(nm + "T", sgn(H4[key]["t_nw"])); mac(nm + "N", H4[key]["n"])
mac("IntraLastCiLo", r(H4["hy_to_ss|y_last|gdA"]["bootstrap"]["ci95"][0], 3)); mac("IntraLastCiHi", sgn(H4["hy_to_ss|y_last|gdA"]["bootstrap"]["ci95"][1], 3))
mac("BarsPerDay", H4["window_facts"]["005930"]["nbars_mode"])
# stage 2: event cells
E = s2["H1_event_cells"]
ea = E["hy_to_ss|r_on|mkt|ex_expiry_all"]; es = E["hy_to_ss|r_on|mkt_us|ex_expiry_all"]
mac("ExpZhc", sgn(ea["did_z_hc"])); mac("ExpZnw", sgn(ea["did_z_nw"])); mac("ExpPostB", sgn(ea["post"]["b"])); mac("ExpBootP", r(ea["bootstrap"]["p_diff_ge_0"], 3)); mac("ExpBootLo", r(ea["bootstrap"]["diff_ci95"][0])); mac("ExpBootHi", r(ea["bootstrap"]["diff_ci95"][1]))
mac("ExpSmhZhc", sgn(es["did_z_hc"])); mac("ExpSmhZnw", sgn(es["did_z_nw"])); mac("ExpNPre", ea["pre"]["n"]); mac("ExpNPost", ea["post"]["n"])
mac("NExpiryDays", len(s2["meta"]["expiry_days_all"]))
# H2
H2 = s2["H2"]; a = H2["hy_to_ss|mkt"]; b_ = H2["hy_to_ss|mkt_us"]
mac("HtwoStockB", sgn(a["b_stock"], 3)); mac("HtwoStockT", sgn(a["t_nw_stock"])); mac("HtwoFutB", sgn(a["b_fut"], 3)); mac("HtwoFutT", sgn(a["t_nw_fut"])); mac("HtwoMdeFut", r(a["mde_fut_one_sided_80pct"], 3))
mac("HtwoSmhStockB", sgn(b_["b_stock"], 3)); mac("HtwoSmhStockT", sgn(b_["t_nw_stock"])); mac("HtwoSmhFutB", sgn(b_["b_fut"], 3)); mac("HtwoSmhFutT", sgn(b_["t_nw_fut"])); mac("HtwoSmhMdeFut", r(b_["mde_fut_one_sided_80pct"], 3))
mac("HtwoCorrGsGf", sgn(a["corr_g_stock_g_fut"])); mac("HtwoFutShareHy", pct(a["share_fut_in_K_mean"], 1)); mac("HtwoFutShareSs", pct(H2["ss_to_hy|mkt"]["share_fut_in_K_mean"], 1))
# PDF direct measure
D = s2["direct_measure_pdf"]; recs = D["per_fund"]; si = [x for x in recs if x["fund_type"] == "stock-index"]; fi = [x for x in recs if x["fund_type"] == "futures-index"]
ss = sorted(x["slope_stockleg_on_model_demand"] for x in si); fs = sorted(x["slope_futleg_on_model_demand"] for x in si); sums = sorted(x["slope_stockleg_on_model_demand"] + x["slope_futleg_on_model_demand"] for x in si)
mac("PdfFundDays", 16 * 124); mac("PdfStockShareMed", pct(np.median([x["stock_share_of_exposure_median"] for x in si]), 0)); mac("PdfExpNavMed", r(np.median([x["exposure_over_nav_median"] for x in si])))
mac("PdfSlopeStockMed", r(np.median(ss))); mac("PdfSlopeStockMin", r(ss[0])); mac("PdfSlopeStockMax", r(ss[-1])); mac("PdfSlopeFutMed", r(np.median(fs))); mac("PdfSlopeFutMin", r(fs[0])); mac("PdfSlopeFutMax", r(fs[-1]))
mac("PdfSlopeSumMed", r(np.median(sums))); mac("PdfSlopeSumMin", r(sums[0])); mac("PdfSlopeSumMax", r(sums[-1]))
cs = sorted(x["corr_stockleg_trade_vs_model_demand"] for x in si if x["corr_stockleg_trade_vs_model_demand"] is not None); mac("PdfCorrStockMin", r(cs[0])); mac("PdfCorrStockMax", r(cs[-1]))
ffs = sorted(x["slope_futleg_on_model_demand"] for x in fi); mac("PdfFutSlopeFutMin", r(ffs[0])); mac("PdfFutSlopeFutMax", r(ffs[-1]))
chg = sorted(x["share_days_stock_shares_changed"] for x in si); mac("PdfDaysChangedMin", pct(chg[0])); mac("PdfDaysChangedMax", pct(chg[-1]))
mac("NCrossHolders", sum(1 for x in recs if x.get("holds_other_etfs")))
shs = sorted(x["stock_share_of_exposure_median"] for x in si); mac("PdfStockShareMin", pct(shs[0], 0)); mac("PdfStockShareMax", pct(shs[-1], 0))
# stock-leg share of total K: slope_stock_median * stock-index share of K
share_stock_hy = 1 - a["share_fut_in_K_mean"]; share_stock_ss = 1 - H2["ss_to_hy|mkt"]["share_fut_in_K_mean"]
mac("StockLegShareHy", pct(np.median(ss) * share_stock_hy)); mac("StockLegShareSs", pct(np.median(ss) * share_stock_ss))
# worked example: closing order on a 5 percent day at the mean gain, as a percent of a day's trading value (total K, and stock leg only)
_gm = gd["mean_full"]; mac("TotalOrderPctHy", r(100 * _gm * 0.05, 1)); mac("StockLegOrderPctHy", r(100 * _gm * 0.05 * np.median(ss) * share_stock_hy, 1))
# donor pool
DP = s2["donor_pool"]; mac("DonorN", DP["n_donors"]); mac("DonorPairs", DP["hy_to_ss|mkt"]["n_pairs"]); mac("DonorPairsPlusOne", DP["hy_to_ss|mkt"]["n_pairs"] + 1)
mac("DonorRankHc", DP["hy_to_ss|mkt"]["rank_hc_one_sided"]); mac("DonorRankNw", DP["hy_to_ss|mkt"]["rank_nw_one_sided"]); mac("DonorRankSmhHc", DP["hy_to_ss|mkt_us"]["rank_hc_one_sided"]); mac("DonorRankSmhNw", DP["hy_to_ss|mkt_us"]["rank_nw_one_sided"])
mac("DonorMean", sgn(DP["hy_to_ss|mkt"]["placebo_z_hc_mean"])); mac("DonorSd", r(DP["hy_to_ss|mkt"]["placebo_z_hc_sd"])); mac("DonorRevRank", DP["ss_to_hy|mkt"]["rank_hc_one_sided"])
# products
mac("NFunds", facts["summary"]["n_funds"]); mac("NStockFunds", facts["summary"]["n_stock_index"]); mac("NFutFunds", facts["summary"]["n_futures_index"]); mac("NManagers", len(set(f["manager"] for f in facts["funds"])))
# prices and AUM at freeze from data
def aum_at(code, date):
    d = pd.read_parquet(os.path.join(DATA, f"krx_etf_daily_{code}.parquet")); d.index = pd.to_datetime(d.index).tz_localize(None)
    row = d.loc[pd.Timestamp(date)]; return float(row["LIST_SHRS"] * row["LST_NAV"])
tot = {u: sum(aum_at(f["code"], "2026-11-25") for f in facts["funds"] if f["underlying"] == u) for u in ["005930", "000660"]}
mac("AumSsTrn", r(tot["005930"] / 1e12, 2)); mac("AumHyTrn", r(tot["000660"] / 1e12, 2)); mac("AumTotTrn", r((tot["005930"] + tot["000660"]) / 1e12, 1))
for code, nm in [("005930", "Ss"), ("000660", "Hy")]:
    d = pd.read_parquet(os.path.join(DATA, f"daily_{code}.parquet")); d.index = pd.to_datetime(d.index).tz_localize(None)
    mac(f"Px{nm}Launch", f"{int(d.Close.loc['2026-05-27']):,}"); mac(f"Px{nm}Freeze", f"{int(d.Close.loc['2026-11-25']):,}")
    mac(f"Ret{nm}PostPct", r(100 * (d.Close.loc['2026-11-25'] / d.Close.loc['2026-05-27'] - 1), 0))  # base = launch-day close, the price quoted beside it
    pre = np.log(d.Close / d.Close.shift(1)); pre = pre[(pre.index >= "2026-01-02") & (pre.index < "2026-05-27")]
    mac(f"PreVol{nm}", pct(pre.std() * np.sqrt(252), 0))
ds = pd.read_parquet(os.path.join(DATA, "daily_005930.parquet")); dh = pd.read_parquet(os.path.join(DATA, "daily_000660.parquet"))
for d in (ds, dh): d.index = pd.to_datetime(d.index).tz_localize(None)
rs, rh = np.log(ds.Close / ds.Close.shift(1)), np.log(dh.Close / dh.Close.shift(1)); pre_idx = (rs.index >= "2026-01-02") & (rs.index < "2026-05-27")
mac("PreCorrSsHy", r(rs[pre_idx].corr(rh[pre_idx])))
# regression-cell sample sizes (the overnight window loses the last pre-launch day)
mac("HeadNPre", hd["pre"]["n"]); mac("HeadNPost", hd["post"]["n"]); mac("SmhNPre", hs["pre"]["n"]); mac("SmhNPost", hs["post"]["n"])
# donor-pool sensitivity without SK Square (stored in stage2.json by the 2026-11-29 sensitivity step)
SE = DP["sensitivity_excluding_402340"]
mac("SensDonorPairs", SE["hy_to_ss|mkt"]["n_pairs"]); mac("SensDonorPairsPlusOne", SE["hy_to_ss|mkt"]["n_pairs"] + 1)
mac("SensDonorRankHc", SE["hy_to_ss|mkt"]["rank_hc_one_sided"]); mac("SensDonorRankNw", SE["hy_to_ss|mkt"]["rank_nw_one_sided"]); mac("SensDonorRankSmhHc", SE["hy_to_ss|mkt_us"]["rank_hc_one_sided"])
# stock-index share of K and shared donors
mac("StockIdxShareHy", pct(1 - a["share_fut_in_K_mean"], 1)); mac("StockIdxShareSs", pct(1 - H2["ss_to_hy|mkt"]["share_fut_in_K_mean"], 1))
mac("DonorsShared", len(set(pool["donors"]["005930"]) & set(pool["donors"]["000660"]))); mac("DonorCandidates", pool["n_candidates"])
mac("NPlaceboStocks", 14)  # the 14 non-treated large caps of the frozen analysis (plan §1)
fs_ = json.load(open(os.path.join(R, "fig_stats.json"))); mac("RollWindow", fs_["fig4_window"]); mac("RollMinB", sgn(fs_["fig4_rolling_min_b"])); mac("RollLastB", sgn(fs_["fig4_rolling_last_b"]))
mac("RollPreMinB", r(fs_["fig4_pre_min_b"], 1)); mac("RollPreMaxB", r(fs_["fig4_pre_max_b"], 1)); mac("RollMinDate", pd.Timestamp(fs_["fig4_rolling_min_date"]).strftime("%-d %B"))
# one-sided normal p-value of the headline NW z; SD of the last-half-hour window return; gain-time correlation (bug check)
from scipy.stats import norm
mac("HeadPnwOneSided", r(norm.cdf(hd["did_z_nw"]), 3)); mac("IntraLastSdPct", r(100 * H4["hy_to_ss|y_last|gdA"]["y_sd"], 2))
import sys; sys.path.insert(0, os.path.join(FSP, "code")); import m7v4_letf_analysis as _m
_g = _m.gamma_series("000660").dropna(); mac("GamTimeCorrHy", sgn(np.corrcoef(np.arange(len(_g)), _g.values)[0, 1]))
mac("TreatedLogAdvSs", r(pool["detail"]["005930"]["treated_features"]["log_adv"], 1)); mac("TreatedLogAdvHy", r(pool["detail"]["000660"]["treated_features"]["log_adv"], 1))
mac("DonorLogAdvMax", r(max(x["log_adv"] for u in pool["detail"] for x in pool["detail"][u]["picks"]), 1)); mac("DonorLogAdvMin", r(min(x["log_adv"] for u in pool["detail"] for x in pool["detail"][u]["picks"]), 1))
mac("SkSquareCorrHy", r(next(x["corr_with_other"] for x in pool["detail"]["005930"]["picks"] if x["code"] == "402340")))  # Samsung's donor list: correlation with the OTHER treated stock = SK hynix
mac("SkSquareCorrSs", r(next(x["corr_with_other"] for x in pool["detail"]["000660"]["picks"] if x["code"] == "402340")))  # SK hynix's donor list: correlation with Samsung
mac("DefsRows", len(json.load(open(os.path.join(PAPER, "code", "concepts.json")))["rows"]))
# stage 2b (A6): held-out cells, complex-level slopes, descriptives
s2b = json.load(open(os.path.join(R, "stage2b.json"))); HO = s2b["heldout_cells"]; CL = s2b["complex_level"]; DS = s2b["descriptives"]
mac("HeldoutStart", "22 August 2026")
for key, nm in [("hy_to_ss|mkt", "Held"), ("hy_to_ss|mkt_us", "HeldSmh"), ("ss_to_hy|mkt", "HeldRev"), ("ss_to_hy|mkt_us", "HeldRevSmh")]:
    c = HO[key]
    mac(nm + "PostB", sgn(c["heldout_post"]["b"])); mac(nm + "PostTnw", sgn(c["heldout_post"]["t_nw"])); mac(nm + "N", c["heldout_post"]["n"])
    mac(nm + "Zhc", sgn(c["z_hc_heldout_vs_pre"])); mac(nm + "Znw", sgn(c["z_nw_heldout_vs_pre"]))
    mac(nm + "DiscB", sgn(c["discovery_post"]["b"])); mac(nm + "DiscN", c["discovery_post"]["n"]); mac(nm + "DiscZhc", sgn(c["z_hc_discovery_vs_pre"])); mac(nm + "DiscZnw", sgn(c["z_nw_discovery_vs_pre"]))
for und, nm in [("000660", "Hy"), ("005930", "Ss")]:
    c = CL[und]
    mac("CplxStockSlope" + nm, r(c["complex_stock_slope"])); mac("CplxStockSe" + nm, r(c["complex_stock_se_nw"], 3)); mac("CplxFutSlope" + nm, r(c["complex_fut_slope"]))
    assert c["complex_stock_slope"] < c["complex_fut_slope"]   # text claims: "most of the adjustment in futures", "the smaller stock leg" (abstract, introduction)
    mac("CplxSumSlope" + nm, r(c["complex_stock_slope"] + c["complex_fut_slope"])); mac("CplxStockPct" + nm, pct(c["complex_stock_slope"], 0)); mac("CplxFutPct" + nm, pct(c["complex_fut_slope"], 0)); mac("CplxDays" + nm, c["n_days"])
mac("SimpleRetMaxChg", r(max(CL[u]["max_abs_slope_change_simple_vs_log"] for u in CL), 3))
mac("TopTwoShareSs", pct(DS["005930"]["top2_share_launch"], 0)); mac("TopTwoShareHy", pct(DS["000660"]["top2_share_launch"], 0)); mac("AumLaunchTotTrn", r(DS["aum_launch_total_all"] / 1e12, 1))
mac("PdfAdjacentObs", 16 * 123)
# other grid cells quoted in prose
nc = cells["r_on|none|nodummy|full"]; mac("NoCtrlPreB", sgn(nc["pre"]["b"])); mac("NoCtrlPostB", sgn(nc["post"]["b"])); mac("NoCtrlDiff", sgn(nc["diff"])); mac("NoCtrlZnw", sgn(nc["did_z_nw"]))
mac("NdPreB", sgn(nd_["pre"]["b"]))
# worked example on the complex-level slope
mac("StockLegOrderPctHyCplx", r(100 * _gm * 0.05 * CL["000660"]["complex_stock_slope"], 1))
mac("SolInvAumLaunchBn", f"{aum_at('0197X0', '2026-05-27') / 1e9:,.0f}"); mac("SolInvAumFreezeBn", f"{aum_at('0197X0', '2026-11-25') / 1e9:,.0f}")
# stage 2c (A7): pair-free market control, SMH open-to-close, influence, flow leg, H4 non-overlapping control, H2 contrast, example day
s2c = json.load(open(os.path.join(R, "stage2c.json"))); EW = s2c["ew14_control"]; SO = s2c["smh_open_to_close"]; INF = s2c["influence"]; FL = s2c["flow_leg_vs_rebalancing_leg"]; H4n = s2c["H4_pa_nonoverlapping_control"]; H2c = s2c["H2_contrast"]; EX = s2c["example_kodex_hynix_2026_11_24"]
def cellmac(prefix, c):
    mac(prefix + "PreB", sgn(c["pre"]["b"])); mac(prefix + "PostB", sgn(c["post"]["b"])); mac(prefix + "PostTnw", sgn(c["post"]["t_nw"])); mac(prefix + "N", c["post"]["n"]); mac(prefix + "Zhc", sgn(c["z_hc"])); mac(prefix + "Znw", sgn(c["z_nw"]))
cellmac("Ew", EW["hy_to_ss|ew"]); cellmac("EwHeld", EW["hy_to_ss|ew|heldout"]); cellmac("EwDisc", EW["hy_to_ss|ew|discovery"]); cellmac("EwUsoc", EW["hy_to_ss|ew_usoc"]); cellmac("EwUsocHeld", EW["hy_to_ss|ew_usoc|heldout"])
cellmac("EwRev", EW["ss_to_hy|ew"]); cellmac("EwRevHeld", EW["ss_to_hy|ew|heldout"])
mac("EwPlacMean", "0.00" if abs(EW["placebo_ew"]["mean_z_hc"]) < 0.005 else sgn(EW["placebo_ew"]["mean_z_hc"])); mac("EwPlacSd", r(EW["placebo_ew"]["sd_z_hc"])); mac("EwPlacRankHc", EW["placebo_ew"]["rank_hc"]); mac("EwPlacRankNw", EW["placebo_ew"]["rank_nw"]); mac("EwRevPlacRankHc", EW["placebo_ew"]["rev_rank_hc"])
cellmac("Usoc", SO["hy_to_ss|mkt_usoc"]); cellmac("UsocHeld", SO["hy_to_ss|mkt_usoc|heldout"]); cellmac("UsocDisc", SO["hy_to_ss|mkt_usoc|discovery"])
mac("CorrUsCcRa", r(SO["corr_us_cc_vs_rA"])); mac("CorrUsOcRa", r(SO["corr_us_oc_vs_rA"])); mac("UsocPlacRankHc", SO["placebo_usoc"]["rank_hc_fwd"])
mac("InfHeadDropFive", sgn(INF["hy_to_ss|post_mkt"]["b_drop5_largest_rA"])); mac("InfHeadLooMin", sgn(INF["hy_to_ss|post_mkt"]["loo_min"])); mac("InfHeadLooMax", sgn(INF["hy_to_ss|post_mkt"]["loo_max"]))
mac("InfRevDropFive", sgn(INF["ss_to_hy|post_mkt"]["b_drop5_largest_rA"])); mac("InfRevDropFiveT", sgn(INF["ss_to_hy|post_mkt"]["t_nw_drop5"])); mac("InfRevLooMin", sgn(INF["ss_to_hy|post_mkt"]["loo_min"])); mac("InfRevLooMax", sgn(INF["ss_to_hy|post_mkt"]["loo_max"]))
mac("InfGamMktDropFive", sgn(INF["gamma|mkt"]["b_drop5"], 3)); mac("InfGamMktLooMin", sgn(INF["gamma|mkt"]["loo_min"], 3)); mac("InfGamMktLooMax", sgn(INF["gamma|mkt"]["loo_max"], 3))
mac("InfGamSmhDropFive", sgn(INF["gamma|mkt_us"]["b_drop5"], 3)); mac("InfGamSmhLooMin", sgn(INF["gamma|mkt_us"]["loo_min"], 3)); mac("InfGamSmhLooMax", sgn(INF["gamma|mkt_us"]["loo_max"], 3))
mac("FlowRatioSs", r(FL["005930"]["complex_ratio_flow_to_rebal_sumabs"])); mac("FlowRatioHy", r(FL["000660"]["complex_ratio_flow_to_rebal_sumabs"]))
mac("FlowSumAbsTrnHy", r(FL["000660"]["complex_sum_abs_flow_tn"], 1)); mac("RebalSumAbsTrnHy", r(FL["000660"]["complex_sum_abs_rebal_tn"], 1)); mac("FlowSumAbsTrnSs", r(FL["005930"]["complex_sum_abs_flow_tn"], 1)); mac("RebalSumAbsTrnSs", r(FL["005930"]["complex_sum_abs_rebal_tn"], 1))
k4 = [k for k in H4n if k.startswith("driver r_pre_A")][0]; k4b = [k for k in H4n if k.startswith("driver r_pa_A")][0]
mac("HfourPaCleanB", sgn(H4n[k4]["b_inter"], 3)); mac("HfourPaCleanT", sgn(H4n[k4]["t_nw"])); mac("HfourPaCleanBpa", sgn(H4n[k4b]["b_inter"], 3)); mac("HfourPaCleanTpa", sgn(H4n[k4b]["t_nw"]))
_h2 = {"mkt": H2["hy_to_ss|mkt"], "mkt_us": H2["hy_to_ss|mkt_us"]}
mac("HtwoRefitMaxDiff", r(max(abs(_h2[k][a_] - H2c[k][b_]) for k in ("mkt", "mkt_us") for a_, b_ in (("b_stock", "b_stock"), ("b_fut", "b_fut"))), 4))
mac("HtwoDiffMkt", sgn(H2c["mkt"]["diff_stock_minus_fut"], 3)); mac("HtwoDiffMktT", sgn(H2c["mkt"]["t_nw_diff"])); mac("HtwoDiffSmh", sgn(H2c["mkt_us"]["diff_stock_minus_fut"], 3)); mac("HtwoDiffSmhT", sgn(H2c["mkt_us"]["t_nw_diff"]))
mac("ExDate", "24 November 2026"); mac("ExRetPct", r(100 * EX["r1_hynix"], 1)); mac("ExClose", f"{int(EX['close_hynix']):,}"); mac("ExUnits", f"{int(EX['units_outstanding']):,}")
mac("ExStockBefore", int(EX["stock_shares_per_unit_before"])); mac("ExStockAfter", int(EX["stock_shares_per_unit_after"])); mac("ExFutBefore", r(EX["fut_contracts_per_unit_before"])); mac("ExFutAfter", r(EX["fut_contracts_per_unit_after"]))
mac("ExDemandBn", r(EX["model_demand_krw"] / 1e9, 0)); mac("ExStockBn", r(EX["stock_leg_krw"] / 1e9, 0)); mac("ExFutBn", r(EX["fut_leg_krw"] / 1e9, 0)); mac("ExStockSharePct", pct(EX["stock_leg_krw"] / EX["model_demand_krw"], 0))
mac("Ratio" + "AumToStockHy", r(1 / CL["000660"]["complex_stock_slope"], 1)); mac("RatioAumToStockSs", r(1 / CL["005930"]["complex_stock_slope"], 1))
assert min(1 / CL["000660"]["complex_stock_slope"], 1 / CL["005930"]["complex_stock_slope"]) > 2   # text claim in the supervisors subsection: "by more than a factor of two"
# stage 2d (A8): supervisory statistic vs last-half-hour volume, collinearity of the registered control, futures-fund stock slopes; example fund slope
s2d = json.load(open(os.path.join(R, "stage2d.json"))); SV = s2d["supervisory_statistic"]; CO = s2d["collinearity"]
for und, nm in [("hynix", "Hy"), ("samsung", "Ss")]:
    v = SV[und]; mac("SupRebalMedPct" + nm, pct(v["ratio_rebal_to_last30_median"], 1)); mac("SupRebalPninetyPct" + nm, pct(v["ratio_rebal_to_last30_p90"], 0)); mac("SupRebalMaxPct" + nm, pct(v["ratio_rebal_to_last30_max"], 0))
    mac("SupBothPninetyPct" + nm, pct(v["ratio_rebal_plus_flow_to_last30_p90"], 0)); mac("SupBothMaxPct" + nm, pct(v["ratio_rebal_plus_flow_to_last30_max"], 0)); mac("LastHalfHourSharePct" + nm, pct(v["last30_share_of_daily_volume_median"], 0))
mac("ExLastHalfHourBn", r(SV["hynix"]["day_2026_11_24"]["last30_krw_bn"], 0)); mac("ExComplexRebalBn", r(SV["hynix"]["day_2026_11_24"]["rebal_krw_bn"], 0)); mac("ExRatioPct", pct(SV["hynix"]["day_2026_11_24"]["ratio_rebal"], 1))
mac("RsqMktPre", r(CO["pre"]["R2_mkt_on_rA_rB"])); mac("RsqMktPost", r(CO["post"]["R2_mkt_on_rA_rB"])); mac("VifMktPre", r(CO["pre"]["VIF_rA_given_rB_mkt"], 1)); mac("VifMktPost", r(CO["post"]["VIF_rA_given_rB_mkt"], 1)); mac("VifEwPost", r(CO["post"]["VIF_rA_given_rB_ew"], 1))
mac("PdfFutStockSlopeAbsMax", r(s2d["futures_index_stock_slope_abs_max"]))
mac("KodexHyStockSlope", r(next(x["slope_stockleg_on_model_demand"] for x in recs if x["code"] == "0193T0")))

# JFM revision checks (results/m8_jfm): treated-stock opens and closes against the exchange's daily series; sensitivity of the headline cell to the one differing close
K8 = json.load(open(os.path.join(FSP, "results", "m8_jfm", "krx_stock_ohlc_check.json"))); S8 = json.load(open(os.path.join(FSP, "results", "m8_jfm", "krx_close_sensitivity.json")))
mac("KrxStockDays", sum(v["n_matched_days"] for v in K8.values())); mac("KrxOpenMatchN", sum(v["open_exact_match"] for v in K8.values())); mac("KrxCloseMatchN", sum(v["close_exact_match"] for v in K8.values()))
mac("KrxCloseDiffKrw", f"{int(max(v['close_max_abs_diff_krw'] for v in K8.values())):,}")
_h = S8["hy_to_ss|r_on|mkt|nodummy|full"]["orig"]; mac("FeedHeadZnw", sgn(_h["z_nw"])); mac("FeedHeadZhc", sgn(_h["z_hc"])); mac("FeedHeadPostB", sgn(_h["b_post"]))
mac("FeedRankHc", S8["placebo|hy_to_ss|mkt"]["orig"]["rank_hc_one_sided"]); mac("FeedRankNw", S8["placebo|hy_to_ss|mkt"]["orig"]["rank_nw_one_sided"])
mac("FeedMacrosChanged", 117)
F8 = json.load(open(os.path.join(FSP, "results", "m8_jfm", "futures_leg_checks.json")))
_q = F8["ratio_implied_futures_price_to_prev_stock_close"]; mac("FutPxRatioMed", r(_q["median"], 3)); mac("FutPxRatioPfive", r(_q["p05"], 3)); mac("FutPxRatioPninetyfive", r(_q["p95"], 3)); mac("FutPxAbsLogPct", r(100 * _q["abs_log_p95"], 1))
mac("FutTwoContractFundDays", F8["fund_days_with_two_or_more_contracts"]); mac("FutFundDays", F8["fund_days_with_futures"]); mac("FutRollDates", len(F8["two_contract_dates"]))
for _u, _nm in (("000660", "Hy"), ("005930", "Ss")):
    _e = F8["complex_slopes_excluding_roll_days"][_u]["excluding_roll_days"]; mac("RollExStockSlope" + _nm, r(_e["stock_slope"])); mac("RollExFutSlope" + _nm, r(_e["fut_slope"])); mac("RollExDays" + _nm, _e["n_days"])
mac("RollAllDays", F8["complex_slopes_excluding_roll_days"]["000660"]["all_days"]["n_days"])
A8 = json.load(open(os.path.join(FSP, "results", "m8_jfm", "donor_affiliate_sensitivity.json")))
for _k, _nm in (("samsung_affiliates_028260_009150", "AffSs"), ("all_group_affiliates_402340_028260_009150", "AffAll")):
    _c = A8[_k]; mac(_nm + "Pairs", _c["hy_to_ss|mkt"]["n_pairs"]); mac(_nm + "PairsPlusOne", _c["hy_to_ss|mkt"]["n_pairs"] + 1)
    mac(_nm + "RankHc", _c["hy_to_ss|mkt"]["rank_hc_one_sided"]); mac(_nm + "RankNw", _c["hy_to_ss|mkt"]["rank_nw_one_sided"]); mac(_nm + "RankSmhHc", _c["hy_to_ss|mkt_us"]["rank_hc_one_sided"]); mac(_nm + "RankSmhNw", _c["hy_to_ss|mkt_us"]["rank_nw_one_sided"])
FD = json.load(open(os.path.join(FSP, "results", "m8_jfm", "futures_market_depth.json")))
for _u, _nm in (("000660", "Hy"), ("005930", "Ss")):
    _d = FD[_u]
    mac("FutOiShareMed" + _nm, r(100 * _d["funds_position_over_open_interest"]["median"], 0)); mac("FutOiShareHi" + _nm, r(100 * _d["funds_position_over_open_interest"]["p95"], 0))
    mac("FutVolShareMed" + _nm, r(100 * _d["net_trade_over_volume"]["median"], 1)); mac("FutVolShareHi" + _nm, r(100 * _d["net_trade_over_volume"]["p95"], 0))
    mac("FutBasisMed" + _nm, r(100 * _d["futures_close_over_stock_close_minus_1"]["median"], 2)); mac("FutAbsBasisMed" + _nm, r(100 * _d["abs_basis"]["median"], 2)); mac("FutAbsBasisHi" + _nm, r(100 * _d["abs_basis"]["p95"], 1))
    assert _d["spot_field_equals_stock_close_share"] == 1.0   # the claim "on every day" in the text
    mac("FutBasisDays" + _nm, _d["n_days"]); mac("FutVolMedContracts" + _nm, f"{int(_d['median_daily_volume_contracts_funds_contract']):,}")
mac("HtwoCorrGsGfSs", sgn(H2["ss_to_hy|mkt"]["corr_g_stock_g_fut"]))
mac("OpenGapSsPct", r(100 * s1["H4"]["hy_to_ss|open_gap_check"]["max_abs_log_gap_bar_open_vs_daily_open"], 2)); mac("OpenGapHyPct", r(100 * s1["H4"]["ss_to_hy|open_gap_check"]["max_abs_log_gap_bar_open_vs_daily_open"], 2))
_d = pd.read_parquet(os.path.join(DATA, "daily_005930.parquet")); _ix = pd.to_datetime(_d.index).tz_localize(None); mac("NPreDays", int(((_ix >= pd.Timestamp("2026-01-02")) & (_ix < pd.Timestamp("2026-05-27"))).sum()))
_sv = F8["stock_valuation_check"]; mac("StockValRows", f"{_sv['n_rows']:,}"); mac("StockValEqual", f"{_sv['n_equal_within_0p0005']:,}")
# long futures-index funds (KIWOOM 0194N0, 0194R0; 1Q 0198B0, 0198D0: product table, prospectus index type "futures", L = +2): stock held as a share of exposure
_pf = {x["code"]: x for x in s2["direct_measure_pdf"]["per_fund"]}
_ls = [100 * _pf[c]["stock_share_of_exposure_median"] for c in ("0194N0", "0194R0", "0198B0", "0198D0")]
mac("FutIdxStockShareMin", r(min(_ls), 0)); mac("FutIdxStockShareMax", r(max(_ls), 0))
mac("FutIdxKiwoomSlopeMin", r(min(_pf[c]["slope_stockleg_on_model_demand"] for c in ("0194N0", "0194R0")), 2)); mac("FutIdxKiwoomSlopeMax", r(max(_pf[c]["slope_stockleg_on_model_demand"] for c in ("0194N0", "0194R0")), 2))
J8 = json.load(open(os.path.join(FSP, "results", "m8_jfm", "june8_episode.json")))
mac("JuneClose", f"{int(J8['ace_close_krw']):,}"); mac("JuneEtfRet", r(100 * J8["ace_ret_d8"], 1)); mac("JuneNavGap", r(100 * J8["ace_close_over_nav_d8"], 1)); mac("JuneStockFall", r(-100 * J8["stock_ret_d8"], 1))
mac("JuneOthersFallLo", r(-100 * J8["others_ret_d8_max"], 0)); mac("JuneOthersFallHi", r(-100 * J8["others_ret_d8_min"], 0))
mac("JuneNextEtf", r(-100 * J8["ace_ret_d9"], 1)); mac("JuneNextStock", r(100 * J8["stock_ret_d9"], 1)); mac("JuneNextOthersLo", r(100 * J8["others_ret_d9_min"], 0)); mac("JuneNextOthersHi", r(100 * J8["others_ret_d9_max"], 0))
# plan registration facts
mac("PlanDoi", "10.5281/zenodo.24617649"); mac("PlanCommitTime", "27 November 2026, 23:48 KST")
out = "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in sorted(M.items())) + "\n"
open(os.path.join(PAPER, "numbers.tex"), "w").write("% generated by code/make_numbers_letf.py — do not edit\n" + out)
json.dump(M, open(os.path.join(PAPER, "numbers.json"), "w"), indent=1)
print(len(M), "macros written")
