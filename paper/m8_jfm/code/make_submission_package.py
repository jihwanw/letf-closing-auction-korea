"""Assemble the JFSR submission package from the current build (run after the final build):
  submission_jfsr_<date>/
    01_Manuscript_blind.pdf            (reviewer copy; author details withheld)
    02_Supplementary_blind.pdf
    03_Cover_letter.pdf
    04_Title_page_and_declarations.pdf (full version first page(s): title, author, affiliation, ORCID, abstract, keywords, JEL)
    05_LaTeX_source_blind.zip          (main.tex, sections/, numbers.tex, refs.bib, sn-jnl.cls, sn-basic.bst, tables_tex/*.pdf, figs/*.pdf, blindmode.tex)
    MANIFEST.md                        (md5 of every file, build time, git commit)
Run from paper/m7v4_jfsr: python3 code/make_submission_package.py"""
import os, shutil, subprocess, hashlib, datetime, zipfile, glob

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
date = datetime.date.today().strftime("%Y-%m-%d"); OUT = os.path.join(PAPER, f"submission_jfsr_{date}")
os.makedirs(OUT, exist_ok=True)
def md5(p):
    h = hashlib.md5(); h.update(open(p, "rb").read()); return h.hexdigest()
files = {"01_Manuscript_blind.pdf": "build/main_blind.pdf", "02_Supplementary_blind.pdf": "build/supplement_blind.pdf", "03_Cover_letter.pdf": "build/cover_letter_jfsr.pdf"}
for dst, src in files.items(): shutil.copy(os.path.join(PAPER, src), os.path.join(OUT, dst))
# title page = first page of the full build
subprocess.run(["pdfseparate", "-f", "1", "-l", "1", os.path.join(PAPER, "build/main_full.pdf"), os.path.join(OUT, "04_Title_page_and_declarations.pdf")], check=True)
# blind LaTeX source zip
open(os.path.join(PAPER, "blindmode.tex"), "w").write("\\blindtrue\n")
z = zipfile.ZipFile(os.path.join(OUT, "05_LaTeX_source_blind.zip"), "w", zipfile.ZIP_DEFLATED)
for rel in ["main.tex", "numbers.tex", "refs.bib", "sn-jnl.cls", "sn-basic.bst", "blindmode.tex"] + sorted(glob.glob("sections/*.tex", root_dir=PAPER)) + sorted(glob.glob("tables_tex/T_*.pdf", root_dir=PAPER)) + sorted(glob.glob("figs/*.pdf", root_dir=PAPER)):
    z.write(os.path.join(PAPER, rel), rel)
z.close()
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=PAPER, capture_output=True, text=True).stdout.strip()
lines = [f"# Submission package — {date} (git {commit})", "", "| file | md5 | bytes |", "|---|---|---|"]
for f in sorted(os.listdir(OUT)):
    if f == "MANIFEST.md": continue
    p = os.path.join(OUT, f); lines.append(f"| {f} | {md5(p)} | {os.path.getsize(p)} |")
open(os.path.join(OUT, "MANIFEST.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
