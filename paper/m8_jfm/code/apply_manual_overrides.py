"""Reference-verification decisions (skill::reference-verification, 2026-11-30) applied to refs.bib.
Each decision names the primary record it rests on, or the rule that forbids a value. Run from paper/m7v4_jfsr:  python3 code/apply_manual_overrides.py
Input: refs.bib (as committed before verification; backup lit/refcheck_2026-11-30/refs_pre_verify_2026-11-30.bib). Output: refs.bib rewritten in place.
Report: lit/refcheck_2026-11-30/REF_VERIFICATION.md (tool) + the table below (decisions)."""
import re, os

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BIB = os.path.join(PAPER, "refs.bib")
t = open(BIB, encoding="utf-8").read()

def set_field(key, field, value):
    """Set or replace a field inside entry `key`; value None removes the field."""
    global t
    m = re.search(r"(@\w+\{" + re.escape(key) + r",)(.*?)(\n\})", t, re.S); assert m, key
    body = m.group(2)
    pat = re.compile(r",?\s*" + field + r"\s*=\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", re.S)
    if value is None:
        body2, n = pat.subn("", body); assert n == 1, (key, field, "not found to remove")
    elif pat.search(body):
        body2 = pat.sub(f", {field} = {{{value}}}", body, count=1)
    else:
        body2 = body.rstrip() + f",\n  {field} = {{{value}}}"
    t = t[:m.start(2)] + body2 + t[m.end(2):]

# 1. stollwhaley1990 — pages 441--468 CONFIRMED on Cambridge Core (publisher): "Journal of Financial and Quantitative Analysis / Volume 25 / Issue 4 /
#    December 1990 … pp. 441-468" (search page, 2026-11-30). Crossref (JSTOR deposit) gives the first page only. Keep.
# 2. neweywest1987 — Crossref (JSTOR deposit) gives first page 703 only; JSTOR, the Econometric Society page and Wiley were unreachable (bot block / JS shell).
#    Rule: a range confirmed by no primary record is not written. Pages removed; volume 55, issue 3, year 1987, DOI 10.2307/1913610 kept (Crossref).
set_field("neweywest1987", "pages", None)
# 3. chengmadhavan2009 — no DOI. Publisher page joim.com (issue 2009q4, 2026-11-30): title, authors Minder Cheng and Ananth Madhavan, Volume 7, No. 4,
#    Fourth Quarter 2009 confirmed; page range not shown without login. Pages 43--62 (from memory/secondary) removed.
set_field("chengmadhavan2009", "pages", None)
# 4. hasbrouckseppi2001 — Crossref deposit lists one author (J Hasbrouck); JFE 59(3) 383-411 confirmed. The article has two authors (Hasbrouck and Seppi):
#    OpenAlex and RePEc (both secondary) list both; the publisher page (ScienceDirect) blocks automated access. Documented exception: both authors kept.
# 5. tuzun2013 — Crossref: Finance and Economics Discussion Series, volume 2013, issue 48, pages 1-43, DOI 10.17016/FEDS.2013.48. The series identifier is
#    "2013-48"; we record it as number = {2013-48} (Fed convention) and do not add the working paper's internal page count (article-number-type venue rule).
# 6. bendavid2017 — Crossref: Annual Review of Financial Economics 9(1) 169-189; issue number added.
set_field("bendavid2017", "number", "1")
# 7. woo2026loopgain, woo2026methods, zhao2026 — arXiv records confirmed (title, author, year); no published version found on Crossref (2026-11-30). Kept as arXiv.
# 8. fsc2026may, fsc2026july16, fsc2026july24 — government press releases (grey literature): URL fetched (HTTP 200) and release date confirmed on the page
#    (code/verify_refs_bib.py, 2026-11-29); local copies in docs/sources/fsc/. No DOI exists; kept with URL and date.
open(BIB, "w", encoding="utf-8").write(t)
print("overrides applied: neweywest1987 pages removed; chengmadhavan2009 pages removed; bendavid2017 number=1 added")
