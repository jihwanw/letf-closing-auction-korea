"""Standalone table PDFs for the JFSR manuscript (booktabs), every cell from results JSONs / facts cards / KRX series.
Run: venv python code/make_tables_letf.py  (from paper/m7v4_jfsr); writes tables_tex/T_*.tex and compiles to PDF."""
import json, os, subprocess
from decimal import Decimal, ROUND_HALF_UP
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); PAPER = os.path.dirname(HERE); FSP = os.path.abspath(os.path.join(PAPER, "..", ".."))
R = os.path.join(FSP, "results", "m7v4_letf"); DATA = os.path.join(FSP, "data", "m7"); PRE = os.path.join(FSP, "paper", "m7v2_qf", "prereg"); TT = os.path.join(PAPER, "tables_tex")
s1 = json.load(open(os.path.join(R, "summary.json"))); s2 = json.load(open(os.path.join(R, "stage2.json")))
facts = json.load(open(os.path.join(PRE, "INSTITUTIONAL_FACTS_letf_products.json"))); pool = json.load(open(os.path.join(DATA, "donor_pool_20260527.json")))

def r(x, nd=2):
    if x is None or (isinstance(x, float) and np.isnan(x)): return "n/a"
    q = Decimal(1).scaleb(-nd); v = str(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)); return v.replace("-", "$-$")
def wrap(body, caption_note=None, landscape=False, size="\\small"):
    pre = "\\documentclass[border=2pt]{standalone}\n\\usepackage{booktabs,array,amsmath}\n\\usepackage[T1]{fontenc}\n\\usepackage{lmodern}\n\\begin{document}" + size + "\n"
    return pre + body + "\n\\end{document}\n"
def write(name, body, size="\\small"):
    p = os.path.join(TT, f"T_{name}.tex"); open(p, "w").write(wrap(body, size=size))
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", TT, p], capture_output=True, check=True)
    for ext in (".aux", ".log"): 
        try: os.remove(os.path.join(TT, f"T_{name}{ext}"))
        except FileNotFoundError: pass
    print("wrote", name)

ENG = {"0192L0": "RISE SK hynix 2x", "0192M0": "RISE Samsung 2x", "0193K0": "PLUS Samsung 2x", "0193L0": "PLUS Samsung futures $-$2x", "0193T0": "KODEX SK hynix 2x", "0193W0": "KODEX Samsung 2x",
       "0194M0": "ACE Samsung 2x", "0194N0": "KIWOOM Samsung futures 2x", "0194R0": "KIWOOM SK hynix futures 2x", "0194T0": "ACE SK hynix 2x", "0195R0": "TIGER Samsung 2x", "0195S0": "TIGER SK hynix 2x",
       "0197W0": "SOL SK hynix 2x", "0197X0": "SOL SK hynix futures $-$2x", "0198B0": "1Q Samsung futures 2x", "0198D0": "1Q SK hynix futures 2x"}
MGR = {"케이비자산운용": "KB", "한화자산운용": "Hanwha", "삼성자산운용": "Samsung AM", "한국투자신탁운용": "Korea Investment", "키움투자자산운용": "Kiwoom", "미래에셋자산운용": "Mirae Asset", "신한자산운용": "Shinhan", "하나자산운용": "Hana"}
def krx(code):
    d = pd.read_parquet(os.path.join(DATA, f"krx_etf_daily_{code}.parquet")); d.index = pd.to_datetime(d.index).tz_localize(None); return d

# ---------------- T1 products
rows = []
for f in sorted(facts["funds"], key=lambda x: (x["underlying"] != "005930", x["index_type"] != "stock-based", x["code"])):
    d = krx(f["code"]); a0 = d.loc["2026-05-27"]; a1 = d.loc["2026-11-25"]
    rows.append(f"{ENG[f['code']]} & {MGR[f['manager']]} & {'stock' if f['index_type']=='stock-based' else 'futures'} & {f['leverage']:+d} & {a0['LIST_SHRS']*a0['LST_NAV']/1e9:,.0f} & {a1['LIST_SHRS']*a1['LST_NAV']/1e9:,.0f} \\\\")
body = ("\\begin{tabular}{@{}lllrrr@{}}\n\\toprule\nFund & Manager & Index & Multiple & AUM at launch & AUM at freeze \\\\\n & & & & (KRW bn) & (KRW bn) \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}")
write("products", body, "\\footnotesize")

# ---------------- T3 H1 grid
def cellrow(label, c, boot=True):
    bs = c.get("bootstrap")
    bcol = f"[{r(bs['diff_ci95'][0])}, {r(bs['diff_ci95'][1])}] & {r(bs['p_diff_ge_0'],3)}" if bs else "n/a & n/a"
    return f"{label} & {r(c['pre']['b'])} & {r(c['post']['b'])} & {r(c['diff'])} & {r(c['did_z_hc'])} & {r(c['did_z_nw'])} & {bcol} & {c['pre']['n']}/{c['post']['n']} \\\\"
H = s1["H1"]; E = s2["H1_event_cells"]; HO = json.load(open(os.path.join(R, "stage2b.json")))["heldout_cells"]
def horow(label, c, which):
    q = c[which + "_post"]; return f"{label} & {r(c['pre']['b'])} & {r(q['b'])} & {r(q['b'] - c['pre']['b'])} & {r(c['z_hc_' + which + '_vs_pre'])} & {r(c['z_nw_' + which + '_vs_pre'])} & n/a & n/a & {c['pre']['n']}/{q['n']} \\\\"
lines = ["\\multicolumn{9}{@{}l}{\\emph{Panel A: SK hynix $\\to$ Samsung Electronics (pre-specified direction)}} \\\\"]
lines.append(cellrow("Overnight, KOSPI 200 (registered headline)", H["hy_to_ss"]["cells"]["r_on|mkt|nodummy|full"]))
lines.append(cellrow("Overnight, KOSPI 200 + SMH (frozen specification)", H["hy_to_ss"]["cells"]["r_on|mkt_us|nodummy|full"]))
lines.append(cellrow("Overnight, no control", H["hy_to_ss"]["cells"]["r_on|none|nodummy|full"]))
lines.append(cellrow("Next-day close-to-close, KOSPI 200", H["hy_to_ss"]["cells"]["r_nd|mkt|nodummy|full"]))
lines.append(cellrow("Overnight, KOSPI 200, expiry days excluded", E["hy_to_ss|r_on|mkt|ex_expiry_all"]))
lines.append(cellrow("Overnight, KOSPI 200 + SMH, expiry days excluded", E["hy_to_ss|r_on|mkt_us|ex_expiry_all"]))
lines.append(horow("Overnight, KOSPI 200, discovery period (27 May to 21 Aug)", HO["hy_to_ss|mkt"], "discovery"))
lines.append(horow("Overnight, KOSPI 200, held-out period (22 Aug to 24 Nov)", HO["hy_to_ss|mkt"], "heldout"))
lines.append(horow("Overnight, KOSPI 200 + SMH, discovery period", HO["hy_to_ss|mkt_us"], "discovery"))
lines.append(horow("Overnight, KOSPI 200 + SMH, held-out period", HO["hy_to_ss|mkt_us"], "heldout"))
S2C = json.load(open(os.path.join(R, "stage2c.json"))); EW = S2C["ew14_control"]; SO = S2C["smh_open_to_close"]
def crow(label, c):
    return f"{label} & {r(c['pre']['b'])} & {r(c['post']['b'])} & {r(c['diff'])} & {r(c['z_hc'])} & {r(c['z_nw'])} & n/a & n/a & {c['pre']['n']}/{c['post']['n']} \\\\"
lines.append("\\addlinespace\\multicolumn{9}{@{}l}{\\emph{Panel A, continued: cells added after registration (exploratory)}} \\\\")
lines.append(crow("Overnight, pair-free control, full post sample", EW["hy_to_ss|ew"]))
lines.append(crow("Overnight, pair-free control, held-out period", EW["hy_to_ss|ew|heldout"]))
lines.append(crow("Overnight, pair-free control + SMH-RS, full post sample", EW["hy_to_ss|ew_usoc"]))
lines.append(crow("Overnight, pair-free control + SMH-RS, held-out period", EW["hy_to_ss|ew_usoc|heldout"]))
lines.append(crow("Overnight, KOSPI 200 + SMH-RS, full post sample", SO["hy_to_ss|mkt_usoc"]))
lines.append(crow("Overnight, KOSPI 200 + SMH-RS, held-out period", SO["hy_to_ss|mkt_usoc|heldout"]))
lines.append("\\addlinespace\\multicolumn{9}{@{}l}{\\emph{Panel B: Samsung Electronics $\\to$ SK hynix (reverse direction, no sign test registered)}} \\\\")
lines.append(cellrow("Overnight, KOSPI 200", H["ss_to_hy"]["cells"]["r_on|mkt|nodummy|full"]))
lines.append(cellrow("Overnight, KOSPI 200 + SMH", H["ss_to_hy"]["cells"]["r_on|mkt_us|nodummy|full"]))
lines.append(cellrow("Next-day close-to-close, KOSPI 200", H["ss_to_hy"]["cells"]["r_nd|mkt|nodummy|full"]))
lines.append(horow("Overnight, KOSPI 200, held-out period", HO["ss_to_hy|mkt"], "heldout"))
lines.append(crow("Overnight, pair-free control, full post sample", EW["ss_to_hy|ew"]))
lines.append(crow("Overnight, pair-free control, held-out period", EW["ss_to_hy|ew|heldout"]))
body = ("\\begin{tabular}{@{}lrrrrrccr@{}}\n\\toprule\nSpecification & $b_{\\mathrm{pre}}$ & $b_{\\mathrm{post}}$ & Post$-$pre & $z_{\\mathrm{HC}}$ & $z_{\\mathrm{NW}}$ & Bootstrap 95\\% CI of post$-$pre & $P(\\text{diff}\\ge0)$ & $n_{\\mathrm{pre}}/n_{\\mathrm{post}}$ \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}")
write("h1grid", body, "\\footnotesize")

# ---------------- T3 (main text): compact form of the grid. Same cells as in h1grid; the bootstrap-interval column is dropped (it stays in T_h1grid).
def compact(line):
    f = line[:-len(" \\\\")].split(" & "); assert len(f) == 9, line
    return " & ".join(f[:6] + f[7:]) + " \\\\"
mlines = ["\\multicolumn{8}{@{}l}{\\emph{Panel A: SK hynix $\\to$ Samsung Electronics (pre-specified direction)}} \\\\"]
mlines.append(compact(cellrow("KOSPI 200 (registered headline)", H["hy_to_ss"]["cells"]["r_on|mkt|nodummy|full"])))
mlines.append(compact(cellrow("KOSPI 200 + SMH (frozen specification)", H["hy_to_ss"]["cells"]["r_on|mkt_us|nodummy|full"])))
mlines.append(compact(horow("KOSPI 200, held-out period", HO["hy_to_ss|mkt"], "heldout")))
mlines.append(compact(horow("KOSPI 200 + SMH, held-out period", HO["hy_to_ss|mkt_us"], "heldout")))
mlines.append(compact(crow("Pair-free control (exploratory)", EW["hy_to_ss|ew"])))
mlines.append(compact(crow("Pair-free control, held-out period (exploratory)", EW["hy_to_ss|ew|heldout"])))
mlines.append(compact(crow("Pair-free control + SMH-RS, held-out period (exploratory)", EW["hy_to_ss|ew_usoc|heldout"])))
mlines.append("\\addlinespace\\multicolumn{8}{@{}l}{\\emph{Panel B: Samsung Electronics $\\to$ SK hynix (reverse direction, no sign test registered)}} \\\\")
mlines.append(compact(cellrow("KOSPI 200", H["ss_to_hy"]["cells"]["r_on|mkt|nodummy|full"])))
mlines.append(compact(crow("Pair-free control (exploratory)", EW["ss_to_hy|ew"])))
body = ("\\begin{tabular}{@{}lrrrrrcr@{}}\n\\toprule\nMarket control and sample & $b_{\\mathrm{pre}}$ & $b_{\\mathrm{post}}$ & Post$-$pre & $z_{\\mathrm{HC}}$ & $z_{\\mathrm{NW}}$ & $P(\\text{diff}\\ge0)$ & $n_{\\mathrm{pre}}/n_{\\mathrm{post}}$ \\\\\n\\midrule\n" + "\n".join(mlines) + "\n\\bottomrule\n\\end{tabular}")
write("h1main", body, "\\footnotesize")

# ---------------- T4 placebo ranks
P = s1["placebo"]; D = s2["donor_pool"]
def prow(label, pm, n):
    sd = r(pm['placebo_z_hc_sd']) if 'placebo_z_hc_sd' in pm else "n/a"
    return f"{label} & {n} & {pm['rank_hc_one_sided']} & {pm['rank_nw_one_sided']} & {r(pm['placebo_z_hc_mean'])} & {sd} \\\\"
EW14 = json.load(open(os.path.join(R, "stage2c.json")))["ew14_control"]["placebo_ew"]
def pairfree(label, e, rev=False):
    return f"{label} & {e['n_pairs']} & {e['rev_rank_hc' if rev else 'rank_hc']} & {'n/a' if rev else e['rank_nw']} & {r(e['mean_z_hc'])} & {r(e['sd_z_hc'])} \\\\"
FWD, REV = "hy_to_ss", "ss_to_hy"
lines = ["\\multicolumn{6}{@{}l}{\\emph{Panel A: KOSPI 200 control}} \\\\", "\\emph{SK hynix $\\to$ Samsung Electronics} & & & & & \\\\",
         prow("14 large caps (frozen-analysis set)", P[FWD + "|mkt"], P[FWD + "|mkt"]["n_pairs"]),
         prow("Matched donor pool (pre-specified rule)", D[FWD + "|mkt"], D[FWD + "|mkt"]["n_pairs"]),
         prow("Matched donor pool without SK Square", D["sensitivity_excluding_402340"][FWD + "|mkt"], D["sensitivity_excluding_402340"][FWD + "|mkt"]["n_pairs"]),
         pairfree("14 large caps, pair-free control (exploratory)", EW14),
         "\\emph{Samsung Electronics $\\to$ SK hynix (rank from the negative end)} & & & & & \\\\",
         prow("14 large caps", P[REV + "|mkt"], P[REV + "|mkt"]["n_pairs"]),
         prow("Matched donor pool", D[REV + "|mkt"], D[REV + "|mkt"]["n_pairs"]),
         pairfree("14 large caps, pair-free control (exploratory)", EW14, rev=True),
         "\\addlinespace\\multicolumn{6}{@{}l}{\\emph{Panel B: KOSPI 200 and SMH control}} \\\\", "\\emph{SK hynix $\\to$ Samsung Electronics} & & & & & \\\\",
         prow("14 large caps (frozen-analysis set)", P[FWD + "|mkt_us"], P[FWD + "|mkt"]["n_pairs"]),
         prow("Matched donor pool (pre-specified rule)", D[FWD + "|mkt_us"], D[FWD + "|mkt"]["n_pairs"]),
         prow("Matched donor pool without SK Square", D["sensitivity_excluding_402340"][FWD + "|mkt_us"], D["sensitivity_excluding_402340"][FWD + "|mkt"]["n_pairs"]),
         "\\emph{Samsung Electronics $\\to$ SK hynix (rank from the negative end)} & & & & & \\\\",
         prow("14 large caps", P[REV + "|mkt_us"], P[REV + "|mkt"]["n_pairs"]),
         prow("Matched donor pool", D[REV + "|mkt_us"], D[REV + "|mkt"]["n_pairs"])]
body = ("\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\nPlacebo set & Pairs & Rank (HC) & Rank (NW) & Mean $z$ & SD $z$ \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}")
write("placebo", body, "\\footnotesize")

# ---------------- T5 gain interactions
G = s1["gamma"]; H2 = s2["H2"]
def grow(label, b, se, t, n, extra=""):
    return f"{label} & {r(b,3)} & {r(se,3)} & {r(t)} & {n} & {extra} \\\\"
lines = ["\\multicolumn{6}{@{}l}{\\emph{Panel A: total disclosed gain $\\gamma$ and its predetermined version $\\gamma^{\\mathrm{pre}}$ (stage 1)}} \\\\"]
for key, lab in [("hy_to_ss|gamma_full|mkt", "$\\gamma$, KOSPI 200"), ("hy_to_ss|gamma_full|mkt_us", "$\\gamma$, KOSPI 200 + SMH"), ("hy_to_ss|gamma_pre|mkt", "$\\gamma^{\\mathrm{pre}}$, KOSPI 200"), ("hy_to_ss|gamma_pre|mkt_us", "$\\gamma^{\\mathrm{pre}}$, KOSPI 200 + SMH")]:
    g = G[key]; lines.append(grow(lab, g["b_gxA"], g["se_nw"], g["t_nw"], g["n"]))
lines.append("\\addlinespace\\multicolumn{6}{@{}l}{\\emph{Panel B: stock-index and futures-index components (stage 2, H2)}} \\\\")
for key, lab in [("hy_to_ss|mkt", "KOSPI 200"), ("hy_to_ss|mkt_us", "KOSPI 200 + SMH")]:
    h = H2[key]
    lines.append(grow(f"$\\gamma^{{\\mathrm{{stock}}}}$, {lab}", h["b_stock"], h["se_nw_stock"], h["t_nw_stock"], h["n"]))
    lines.append(grow(f"$\\gamma^{{\\mathrm{{fut}}}}$, {lab}", h["b_fut"], h["se_nw_fut"], h["t_nw_fut"], h["n"], r(h['mde_fut_one_sided_80pct'],3)))
body = ("\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\nGain measure in the interaction & Coefficient & NW s.e. & $t_{\\mathrm{NW}}$ & $n$ & MDE \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}")
write("gamma", body, "\\footnotesize")

# ---------------- T6 intraday (windows in columns, statistics in rows)
H4 = s1["H4"]
cols = []
for key, lab, pred in [("hy_to_ss|y_last|gdA", "\\shortstack{Last 30 minutes\\\\(15:00 to close)}", "$>0$"), ("hy_to_ss|y_pa|gdA", "\\shortstack{Open to 15:00\\\\(pre-close)}", "$=0$"), ("hy_to_ss|y_on|gdA", "\\shortstack{Overnight\\\\(close to next open)}", "$<0$")]:
    c = H4[key]; bs = c.get("bootstrap"); ci = f"[{r(bs['ci95'][0],3)}, {r(bs['ci95'][1],3)}]" if bs else "n/a"
    cols.append((lab, [pred, r(c['b_level_dA'],3), r(c['b_inter'],3), r(c['se_nw'],3), r(c['t_nw']), ci, str(c['n']), r(c['y_sd']*100,2)]))
rows_lab = ["Predicted sign of interaction", "$b$(driver)", "$b$($\\gamma_{\\mathrm{std}}\\times$ driver)", "Newey-West s.e. of interaction", "$t_{\\mathrm{NW}}$ of interaction", "Bootstrap 95\\% CI of interaction", "$n$", "SD of window return (\\%)"]
lines = [f"{rows_lab[k]} & " + " & ".join(c[1][k] for c in cols) + " \\\\" for k in range(len(rows_lab))]
body = ("\\begin{tabular}{@{}lccc@{}}\n\\toprule\n\\shortstack[l]{Dependent variable:\\\\Samsung's return in the window} & " + " & ".join(c[0] for c in cols) + " \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}")
write("intraday", body, "\\small")

# ---------------- T7 PDF direct measure
recs = sorted(s2["direct_measure_pdf"]["per_fund"], key=lambda x: (x["underlying"] != "005930", x["fund_type"] != "stock-index", x["code"]))
lines = []
for x in recs:
    lines.append(f"{ENG[x['code']]} & {'stock' if x['fund_type']=='stock-index' else 'futures'} & {r(x['exposure_over_nav_median'])} & {r(100*x['stock_share_of_exposure_median'],0)} & {r(x['slope_stockleg_on_model_demand'])} & {r(x['slope_futleg_on_model_demand'])} & {r((x['slope_stockleg_on_model_demand'] or 0)+(x['slope_futleg_on_model_demand'] or 0))} & {r(x['corr_stockleg_trade_vs_model_demand'])} & {r(100*x['share_days_stock_shares_changed'],0)} & {'yes' if x.get('holds_other_etfs') else 'no'} \\\\")
CL = json.load(open(os.path.join(R, "stage2b.json")))["complex_level"]
lines.append("\\addlinespace\\multicolumn{10}{@{}l}{\\emph{Complex level: total trade of all eight funds on total model demand (NW s.e. of the stock-leg slope in parentheses)}} \\\\")
for und, lab in [("005930", "Samsung Electronics complex"), ("000660", "SK hynix complex")]:
    c = CL[und]
    lines.append(f"{lab} & all & n/a & n/a & {r(c['complex_stock_slope'])} ({r(c['complex_stock_se_nw'],3)}) & {r(c['complex_fut_slope'])} & {r(c['complex_stock_slope'] + c['complex_fut_slope'])} & n/a & n/a & n/a \\\\")
body = ("\\begin{tabular}{@{}llrrrrrrrl@{}}\n\\toprule\nFund & Index & Exposure/NAV & Stock share of & \\multicolumn{3}{c}{KRW traded per KRW of model demand} & Corr.\\ (stock leg, & Days with stock & Holds other \\\\\n & & (median) & exposure (\\%) & stock leg & futures leg & sum & model demand) & trades (\\%) & LETFs \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}")
write("pdflegs", body, "\\footnotesize")

# ---------------- T8 donors (appendix)
DONOR_EN = {"034020": "Doosan Enerbility", "000270": "Kia", "035420": "NAVER", "267260": "HD Hyundai Electric", "005380": "Hyundai Motor", "009150": "Samsung Electro-Mechanics",
            "035720": "Kakao", "028260": "Samsung C\\&T", "402340": "SK Square", "298040": "Hyosung Heavy Industries", "010120": "LS ELECTRIC"}  # English names per KRX/company usage; Korean names in data/m7/donor_pool_20260527.json
det = pool["detail"]
lines = []
for t, lab in [("005930", "Samsung Electronics"), ("000660", "SK hynix")]:
    tf = det[t]["treated_features"]
    lines.append(f"\\multicolumn{{5}}{{@{{}}l}}{{\\emph{{Donors for {lab} (treated: corr.\\ {r(tf['corr_with_other'])}, log ADV {r(tf['log_adv'],1)}, vol.\\ {r(100*tf['vol'],0)}\\%)}}}} \\\\")
    for p in det[t]["picks"]:
        lines.append(f"{p['code']} & {DONOR_EN.get(p['code'], p['code'])} & {r(p['corr_with_other'])} & {r(p['log_adv'],1)} & {r(100*p['vol'],0)} \\\\")
body = ("\\begin{tabular}{@{}llrrr@{}}\n\\toprule\nCode & Name & Corr.\\ with other treated stock & log mean KRW value & Realised vol.\\ (\\%, ann.) \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}")
write("donors", body, "\\footnotesize")
print("done")
