"""Build the JFSR manuscript in two versions from one source: blind (reviewers) and full (title page with author).
Run from paper/m7v4_jfsr:  python3 code/build.py [blind|full|both]
Writes blindmode.tex (\\blindtrue or \\blindfalse), runs pdflatex -> bibtex -> pdflatex x2 in _work/, copies the PDF to
build/main_blind.pdf or build/main_full.pdf, and prints the error / undefined-reference counts from the log."""
import os, re, shutil, subprocess, sys

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(PAPER, "_work"); OUT = os.path.join(PAPER, "build")
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

def build(mode):
    open(os.path.join(PAPER, "blindmode.tex"), "w").write("\\blindtrue\n" if mode == "blind" else "\\blindfalse\n")
    env = dict(os.environ, TEXINPUTS=f"{PAPER}:{PAPER}/sections:", BIBINPUTS=f"{PAPER}:", BSTINPUTS=f"{PAPER}:")
    for i in range(3):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", WORK, os.path.join(PAPER, "main.tex")],
                           cwd=PAPER, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if i == 0:
            b = subprocess.run(["bibtex", "main"], cwd=WORK, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if "error" in b.stdout.lower():
                print("bibtex:\n", b.stdout[-2000:])
    log = open(os.path.join(WORK, "main.log"), errors="ignore").read()
    errors = len(re.findall(r"^! ", log, re.M)); undefined = len(re.findall(r"undefined", log))
    warn_cit = len(re.findall(r"Citation `.*' undefined", log)); warn_ref = len(re.findall(r"Reference `.*' undefined", log))
    pages = re.findall(r"Output written on .*?\((\d+) pages", log)
    dst = os.path.join(OUT, f"main_{mode}.pdf"); shutil.copy(os.path.join(WORK, "main.pdf"), dst)
    print(f"[{mode}] errors={errors} undefined={undefined} (citations {warn_cit}, references {warn_ref}) pages={pages[-1] if pages else '?'} -> {dst}")
    if errors:
        for m in re.finditer(r"^! .*?(?=\n\n)", log, re.M | re.S): print(m.group(0)[:600]); break
    return errors == 0 and undefined == 0

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    ok = True
    for mode in (["blind", "full"] if which == "both" else [which]):
        ok = build(mode) and ok
    # leave the source in blind mode by default (the reviewer version)
    open(os.path.join(PAPER, "blindmode.tex"), "w").write("\\blindtrue\n")
    sys.exit(0 if ok else 1)
