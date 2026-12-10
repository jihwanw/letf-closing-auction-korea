"""Generate the definitions table in two forms from one row list (code/concepts.json):
  tables_tex/T_defs_short.{tex,pdf}  -- short form, Appendix Table C1 of the main manuscript (one page)
  tables_tex/T_defs_full.{tex,pdf}   -- full form, Supplement Table S1 (same numbers, same order)
Run from paper/m7v4_jfsr with python3."""
import json, os, subprocess

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TT = os.path.join(PAPER, "tables_tex")
rows = json.load(open(os.path.join(PAPER, "code", "concepts.json")))["rows"]

def wrap(body, size, landscape=False):
    return ("\\documentclass[border=2pt]{standalone}\n\\usepackage{booktabs,array,amsmath}\n\\usepackage[T1]{fontenc}\n\\usepackage{lmodern}\n"
            "\\begin{document}" + size + "\n" + body + "\n\\end{document}\n")

def write(name, body, size):
    p = os.path.join(TT, f"T_{name}.tex"); open(p, "w").write(wrap(body, size))
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", TT, p], capture_output=True, check=True)
    for ext in (".aux", ".log"):
        try: os.remove(os.path.join(TT, f"T_{name}{ext}"))
        except FileNotFoundError: pass
    print("wrote", name)

# short form: No. | Concept | Definition (one sentence) | Sources (roles) | Applied
short = ["\\begin{tabular}{@{}p{0.6cm}p{3.6cm}p{7.2cm}p{4.2cm}p{2.6cm}@{}}", "\\toprule", "No. & Concept & Definition & Sources (role) & Applied in \\\\", "\\midrule"]
for r in rows:
    short.append(f"{r['id']} & {r['name']} & {r['short']} & {r['sources']} & {r['applied']} \\\\")
short += ["\\bottomrule", "\\end{tabular}"]
write("defs_short", "\n".join(short), "\\scriptsize")

# full form: same rows, full definitions
full = ["\\begin{tabular}{@{}p{0.6cm}p{3.4cm}p{11.0cm}p{3.6cm}@{}}", "\\toprule", "No. & Concept & Full definition and sources (role) & Applied in \\\\", "\\midrule"]
for r in rows:
    full.append(f"{r['id']} & {r['name']} & {r['full']} \\emph{{Sources:}} {r['sources']}. & {r['applied']} \\\\[2pt]")
full += ["\\bottomrule", "\\end{tabular}"]
write("defs_full", "\n".join(full), "\\scriptsize")
print(len(rows), "rows")

# full form as a longtable body (for the supplement, which is a plain article and can break the table across pages)
lt = ["\\begin{longtable}{@{}p{0.6cm}p{3.0cm}p{9.3cm}p{2.8cm}@{}}", "\\caption{Measures and statistics used in the article: full form (same rows, numbering and order as Appendix Table C1 of the main text)}\\label{tab:defsfull}\\\\", "\\toprule", "No. & Concept & Full definition and sources (role) & Applied in \\\\", "\\midrule", "\\endfirsthead",
      "\\toprule", "No. & Concept & Full definition and sources (role) & Applied in \\\\", "\\midrule", "\\endhead", "\\bottomrule", "\\endlastfoot"]
for r in rows:
    lt.append(f"{r['id']} & {r['name']} & {r['full']} \\emph{{Sources:}} {r['sources']}. & {r['applied']} \\\\[3pt]")
lt.append("\\end{longtable}")
open(os.path.join(TT, "T_defs_full_long.tex"), "w").write("\n".join(lt) + "\n"); print("wrote defs_full_long (longtable body)")
