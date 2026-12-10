"""Build the single-file LaTeX upload for the Springer submission system (blind version):
  one flattened main.tex (all \\input files, numbers.tex and the blind switch inlined; figure/table paths flattened),
  the class and bst, refs.bib, a precompiled main.bbl (so the bibliography appears even if the compiler does not run bibtex),
  and every table/figure PDF, all in one directory -> build/JFSR_manuscript_latex_blind.zip.
The folder is test-compiled twice before zipping: (a) pdflatex + bibtex + pdflatex x2, (b) pdflatex only with the shipped .bbl.
Run from paper/m7v4_jfsr: python3 code/make_flat_latex_zip.py"""
import os, re, shutil, subprocess, zipfile, glob

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAT = os.path.join(PAPER, "_work", "flat_blind"); OUT = os.path.join(PAPER, "build", "JFSR_manuscript_latex_blind.zip")
shutil.rmtree(FLAT, ignore_errors=True); os.makedirs(FLAT)

t = open(os.path.join(PAPER, "main.tex"), encoding="utf-8").read()
t = "\n".join(l for l in t.splitlines() if not l.startswith("%% Build:")) + "\n"   # the build comment mentions \input{numbers}; drop it before inlining
t = t.replace("\\input{numbers}", open(os.path.join(PAPER, "numbers.tex"), encoding="utf-8").read())
t = t.replace("\\InputIfFileExists{blindmode}{}{\\blindtrue}", "\\blindtrue")
def inc(m):
    return open(os.path.join(PAPER, m.group(1) + ".tex"), encoding="utf-8").read()
t = re.sub(r"\\input\{(sections/[^}]+)\}", inc, t)
assert "\\input{" not in t, "unresolved \\input"
t = t.replace("tables_tex/", "").replace("figs/", "")
# resolve every \ifblind ... \else ... \fi to its blind branch so that the shipped source carries no author identifiers
t = t.replace("\\providecommand{\\blindtrue}{}\\providecommand{\\blindfalse}{}\n", "").replace("\\newif\\ifblind\n", "").replace("\\blindtrue\n", "")
t = re.sub(r"\\ifblind\s*(.*?)\\else\s*(.*?)\\fi", lambda m: m.group(1).rstrip(), t, flags=re.S)
assert "\\ifblind" not in t, "unresolved \\ifblind"
t = re.sub(r"\\newcommand\{\\PlanDoi\}\{[^}]*\}", lambda m: "\\newcommand{\\PlanDoi}{[DOI withheld for anonymous review]}", t)  # unused in blind mode; remove the identifier anyway
# strip provenance comments (author-only) and the build comment lines
t = "\n".join(l for l in t.splitlines() if not l.startswith("% provenance") and not l.startswith("%% Build:")) + "\n"
open(os.path.join(FLAT, "main.tex"), "w", encoding="utf-8").write(t)
for f in ["sn-jnl.cls", "sn-basic.bst", "refs.bib"]: shutil.copy(os.path.join(PAPER, f), FLAT)
for f in glob.glob(os.path.join(PAPER, "tables_tex", "T_*.pdf")) + glob.glob(os.path.join(PAPER, "figs", "*.pdf")): shutil.copy(f, FLAT)

def run(args): return subprocess.run(args, cwd=FLAT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
# (a) full compile
for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["bibtex", "main"], ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "main.tex"]):
    r = run(cmd)
log = open(os.path.join(FLAT, "main.log"), errors="ignore").read()
errs = len(re.findall(r"^! ", log, re.M)); undef = len(re.findall(r"undefined", log)); pages = re.findall(r"\((\d+) pages", log)
print(f"(a) full compile: errors={errs} undefined={undef} pages={pages[-1] if pages else '?'}")
assert errs == 0 and undef == 0
shutil.copy(os.path.join(FLAT, "main.pdf"), os.path.join(PAPER, "build", "main_blind_flat.pdf"))
# (b) pdflatex-only with the shipped .bbl (fresh aux)
for f in glob.glob(os.path.join(FLAT, "main.*")):
    if not f.endswith((".tex", ".bbl")): os.remove(f)
for _ in range(2): run(["pdflatex", "-interaction=nonstopmode", "main.tex"])
log = open(os.path.join(FLAT, "main.log"), errors="ignore").read()
errs = len(re.findall(r"^! ", log, re.M)); undef = len(re.findall(r"undefined", log))
print(f"(b) pdflatex-only with .bbl: errors={errs} undefined={undef}")
assert errs == 0 and undef == 0
# zip the sources (tex, bbl, cls, bst, bib, pdfs) without the compile by-products
ship = ["main.tex", "main.bbl", "sn-jnl.cls", "sn-basic.bst", "refs.bib"] + sorted(os.path.basename(p) for p in glob.glob(os.path.join(FLAT, "*.pdf")) if os.path.basename(p) != "main.pdf")
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in ship: z.write(os.path.join(FLAT, f), f)
print("->", OUT, f"({os.path.getsize(OUT)/1e6:.1f} MB, {len(ship)} files)")
print("blind check:", "no identifiers" if not re.search(r"Jihwan|jihwan|zenodo|github", t) else "IDENTIFIER FOUND")
