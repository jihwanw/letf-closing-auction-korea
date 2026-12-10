"""Build supplement.pdf (blind): S1 full definitions table; S2 the registered analysis plan with its amendments (anonymised: author
line, repository URL and Zenodo DOI removed in blind mode); S3 the two stage memos; S4 the interface card for the five-minute bars.
Markdown is converted with pandoc to LaTeX and included. Run from paper/m7v4_jfsr: python3 code/build_supplement.py [blind|full]"""
import os, re, subprocess, sys, shutil

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FSP = os.path.abspath(os.path.join(PAPER, "..", ".."))
PRE = os.path.join(FSP, "paper", "m7v2_qf", "prereg"); WORK = os.path.join(PAPER, "_work", "supp"); OUT = os.path.join(PAPER, "build")
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
mode = sys.argv[1] if len(sys.argv) > 1 else "blind"

def anonymise(md):
    if mode != "blind": return md
    md = re.sub(r"^Author: .*$", "Author: [blinded for review]", md, flags=re.M)
    md = re.sub(r"https://github\.com/\S+", "[repository URL withheld for review]", md)
    md = re.sub(r"10\.5281/zenodo\.\d+", "[DOI withheld for review]", md)
    md = re.sub(r"Jihwan Woo", "[author]", md)
    return md

def md2tex(src, name):
    md = anonymise(open(src, encoding="utf-8").read())
    # drop file-path noise that is not meaningful to a reviewer? keep: the plan is reproduced as registered.
    KO = {"두산에너빌리티": "Doosan Enerbility", "기아": "Kia", "NAVER": "NAVER", "HD현대일렉트릭": "HD Hyundai Electric", "현대차": "Hyundai Motor", "삼성전기": "Samsung Electro-Mechanics",
          "카카오": "Kakao", "삼성물산": "Samsung C\\&T", "SK스퀘어": "SK Square", "효성중공업": "Hyosung Heavy Industries", "LS ELECTRIC": "LS ELECTRIC", "삼성전자": "Samsung Electronics", "PLUS 삼성전자": "PLUS Samsung"}
    for k, v in sorted(KO.items(), key=lambda kv: -len(kv[0])): md = md.replace(k, v)
    REP = {"→": "$\\rightarrow$", "≈": "$\\approx$", "≤": "$\\leq$", "≥": "$\\geq$", "×": "$\\times$", "−": "$-$", "γ": "$\\gamma$", "Σ": "$\\Sum$", "θ": "$\\theta$", "Φ": "$\\Phi$",
           "—": "---", "–": "--", "§": "\\S", "·": "$\\cdot$", "²": "$^2$", "₁": "$_1$", "…": "\\ldots{}", "≠": "$\\neq$", "∈": "$\\in$", "ρ": "$\\rho$", "α": "$\\alpha$", "β": "$\\beta$"}
    for k, v in REP.items(): md = md.replace(k, v)
    assert not any(ord(ch) > 127 for ch in md), [ch for ch in md if ord(ch) > 127][:10]
    p = os.path.join(WORK, name + ".md"); open(p, "w", encoding="utf-8").write(md)
    out = os.path.join(WORK, name + ".tex")
    subprocess.run(["pandoc", p, "-f", "gfm", "-t", "latex", "--wrap=none", "-o", out], check=True)
    t = open(out, encoding="utf-8").read()
    # pandoc emits \tightlist and longtable environments; keep them (packages loaded below). Demote headings by one level.
    t = t.replace("\\section{", "\\subsection{").replace("\\subsection*{", "\\subsubsection*{")
    t = re.sub(r"\\hypertarget\{[^}]*\}\{%?\n?", "", t)
    t = t.replace("{\\def\\LTcaptype{none} % do not increment counter\n", "")
    t = re.sub(r"\\end\{longtable\}\n\}", lambda m: "\\end{longtable}", t)
    open(out, "w", encoding="utf-8").write(t); return out

parts = [md2tex(os.path.join(PRE, "ANALYSIS_PLAN_LETF_2026-11-25.md"), "plan"),
         md2tex(os.path.join(PRE, "RESULTS_STAGE1_2026-11-28.md"), "stage1"),
         md2tex(os.path.join(PRE, "RESULTS_STAGE2_2026-11-29.md"), "stage2"),
         md2tex(os.path.join(FSP, "data", "m7", "INTERFACE_CARD_bars5m.md"), "card")]

tex = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}\usepackage{amsmath,amssymb,graphicx,booktabs,longtable,array,calc,hyperref,rotating,url}
\usepackage[export]{adjustbox}\usepackage[T1]{fontenc}\usepackage{lmodern}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\newcommand{\Sum}{\Sigma}
\setcounter{secnumdepth}{2}
\title{Supplementary material\\[4pt]\large Single-stock leveraged ETF rebalancing reaches the stock market only in part: a pre-registered test of cross-stock price transmission in Korea's 2026 episode}
\author{%s}\date{}
\begin{document}\maketitle
\renewcommand{\thetable}{S\arabic{table}}
\section{Full definitions of the measures and statistics}
Table~S1 presents the %d rows of Appendix Table C1 of the main text in the same numbering and order, in full form.
{\footnotesize\input{%s}}
\clearpage
\section{The registered analysis plan, as deposited, with its dated amendments}
\emph{Reproduced verbatim from the registered document (Markdown converted to LaTeX; file paths refer to the archived repository). %s}
\input{%s}
\clearpage
\section{Stage memos written against the plan}
\subsection*{Stage 1 (2026-11-28)}\input{%s}
\clearpage
\subsection*{Stage 2 (2026-11-29)}\input{%s}
\clearpage
\section{Interface card for the five-minute bars}
\input{%s}
\end{document}
""" % ("Author blinded for review" if mode == "blind" else "Jihwan Woo", 17, os.path.join(PAPER, "tables_tex", "T_defs_full_long.tex"),
       "Author name, repository URL and deposit DOI are withheld in this review copy." if mode == "blind" else "", parts[0], parts[1], parts[2], parts[3])
main = os.path.join(WORK, "supplement.tex"); open(main, "w", encoding="utf-8").write(tex)
for _ in range(2):
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-output-directory", WORK, main], cwd=WORK, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = open(os.path.join(WORK, "supplement.log"), errors="ignore").read()
err = len(re.findall(r"^! ", log, re.M)); print("supplement errors:", err)
if err:
    print("\n".join(re.findall(r"^! .*", log, re.M)[:5]))
shutil.copy(os.path.join(WORK, "supplement.pdf"), os.path.join(OUT, f"supplement_{mode}.pdf")); print("->", os.path.join(OUT, f"supplement_{mode}.pdf"))
