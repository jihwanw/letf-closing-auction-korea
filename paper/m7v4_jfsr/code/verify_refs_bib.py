"""Field-level verification of refs.bib against the primary bibliographic record.
For every @article with a DOI: fetch the Crossref record for that DOI and compare title (similarity), author family names
(set and order), container title (word-prefix match against container-title / short-container-title), volume, issue,
first/last page or article number, and year (print year; Crossref 'issued' may be the online-first year, so a one-year
difference is reported as a WARN, not a FAIL). @misc arXiv entries are checked through the arXiv export API (title, authors).
@misc FSC press releases are checked by fetching the URL and confirming HTTP 200 and the release date in the page.
Output: reviews/REFCHECK_bib_<date>.json and a Markdown table on stdout.  Run from paper/m7v4_jfsr with the venv python."""
from __future__ import annotations
import json, re, sys, time, html, datetime, os
from difflib import SequenceMatcher
import requests

PAPER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIB = os.path.join(PAPER, "refs.bib"); OUT = os.path.join(PAPER, "reviews", f"REFCHECK_bib_{datetime.date.today():%Y%m%d}.json")
H = {"User-Agent": "FSP-ref-verifier/2.0 (mailto:jihwan.woo@gmail.com)"}

def detex(s):
    s = re.sub(r"\{\\'([a-zA-Z])\}", lambda m: {"o": "ó", "e": "é", "a": "á"}.get(m.group(1), m.group(1)), s)
    s = s.replace("{\\\"u}", "ü").replace("{\\ss}", "ß").replace("{\\c{n}}", "ņ").replace("{\\v{s}}", "š").replace("{\\=a}", "ā")
    s = s.replace("{\\ldots}", "…").replace("\\&", "&").replace("``", '"').replace("''", '"')
    s = re.sub(r"\\[a-zA-Z]+", "", s); s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()

def parse_bib(text):
    entries = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, re.S):
        typ, key, body = m.group(1), m.group(2).strip(), m.group(3)
        f = {}
        for fm in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", body, re.S):
            f[fm.group(1).lower()] = fm.group(2).strip()
        entries.append({"type": typ, "key": key, **{k: detex(v) if k != "doi" else v for k, v in f.items()}})
    return entries

def fams(author_field):
    out = []
    for a in re.split(r"\s+and\s+", author_field):
        a = a.strip()
        if not a: continue
        out.append(a.split(",")[0].strip() if "," in a else a.split()[-1])
    return out

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def container_match(bib_j, cr_titles):
    bj = norm(bib_j)
    for c in cr_titles:
        if norm(c) == bj or norm(c).replace("the", "") == bj.replace("the", ""): return True
    # word-prefix match (abbreviations)
    bw = re.findall(r"[a-z]+", bib_j.lower())
    for c in cr_titles:
        cw = re.findall(r"[a-z]+", c.lower()); cw = [w for w in cw if w not in ("the", "of", "and", "&")]
        bw2 = [w for w in bw if w not in ("the", "of", "and", "&")]
        if len(cw) == len(bw2) and all(x.startswith(y[:4]) or y.startswith(x[:4]) for x, y in zip(cw, bw2)): return True
    return False

def check_crossref(e):
    r = requests.get(f"https://api.crossref.org/works/{e['doi']}", headers=H, timeout=60)
    if r.status_code != 200: return {"status": "FAIL", "problems": [f"DOI not resolvable on Crossref (HTTP {r.status_code})"]}
    m = r.json()["message"]; probs = []; warns = []
    cr_title = html.unescape(" ".join(m.get("title", [""]))); cr_title = re.sub(r"<[^>]+>", "", cr_title)
    sim = SequenceMatcher(None, norm(e.get("title", "")), norm(cr_title)).ratio()
    if sim < 0.85: probs.append(f"title sim {sim:.2f}: CR=\"{cr_title[:90]}\"")
    cr_f = [a.get("family", "") for a in m.get("author", [])]
    bf = fams(e.get("author", ""))
    if [norm(x) for x in cr_f] != [norm(x) for x in bf]:
        # Crossref sometimes lists fewer authors (known: Hasbrouck & Seppi 2001 lists one author)
        if len(cr_f) < len(bf) and all(norm(x) in [norm(y) for y in bf] for x in cr_f): warns.append(f"Crossref lists fewer authors {cr_f} than bib {bf} (record incomplete)")
        else: probs.append(f"authors bib {bf} vs CR {cr_f}")
    conts = m.get("container-title", []) + m.get("short-container-title", [])
    if e.get("journal") and conts and not container_match(e["journal"], conts): probs.append(f"journal '{e['journal']}' vs CR {conts}")
    if e.get("volume") and str(m.get("volume", "")) != e["volume"]: probs.append(f"volume {e['volume']} vs CR {m.get('volume')}")
    if e.get("number") and m.get("issue") and str(m.get("issue")) != e["number"]: probs.append(f"issue {e['number']} vs CR {m.get('issue')}")
    bp = e.get("pages", "").replace("–", "-").replace("--", "-")
    crp = (m.get("page") or m.get("article-number") or "").replace("–", "-")
    if bp and crp and bp != crp:
        if "-" not in crp and bp.split("-")[0] == crp: warns.append(f"CR gives first page only ({crp}); bib {bp}")
        else: probs.append(f"pages {bp} vs CR {crp}")
    cr_year = None
    for k in ("published-print", "issued", "published-online"):
        dp = (m.get(k) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]: cr_year = dp[0][0]; break
    pp = ((m.get("published-print") or {}).get("date-parts") or [[None]])[0][0]
    by = int(e.get("year", "0"))
    if pp and pp != by: probs.append(f"year {by} vs CR print year {pp}")
    elif not pp and cr_year and cr_year != by:
        if abs(cr_year - by) == 1: warns.append(f"year {by} vs CR issued {cr_year} (online-first/print difference; print year kept)")
        else: probs.append(f"year {by} vs CR issued {cr_year}")
    return {"status": "FAIL" if probs else ("WARN" if warns else "OK"), "problems": probs, "warnings": warns, "crossref": {"title": cr_title, "authors": cr_f, "container": conts[:2], "volume": m.get("volume"), "issue": m.get("issue"), "page": crp, "print_year": pp, "issued": cr_year}}

def check_arxiv(e):
    aid = re.search(r"arXiv:(\d{4}\.\d{4,5})", e.get("howpublished", "")).group(1)
    t = requests.get(f"https://export.arxiv.org/api/query?id_list={aid}", headers=H, timeout=60).text
    titles = re.findall(r"<title>(.*?)</title>", t, re.S); title = html.unescape(re.sub(r"\s+", " ", titles[1])).strip() if len(titles) > 1 else ""
    names = re.findall(r"<name>(.*?)</name>", t); probs = []
    sim = SequenceMatcher(None, norm(e.get("title", "")), norm(title)).ratio()
    if sim < 0.85: probs.append(f"title sim {sim:.2f}: arXiv=\"{title}\"")
    bf = fams(e.get("author", "")); af = [n.split()[-1] for n in names]
    if [norm(x) for x in bf] != [norm(x) for x in af]: probs.append(f"authors bib {bf} vs arXiv {af}")
    pub = re.findall(r"<published>(\d{4})", t)
    if pub and pub[0] != e.get("year"): probs.append(f"year {e.get('year')} vs arXiv {pub[0]}")
    return {"status": "FAIL" if probs else "OK", "problems": probs, "arxiv": {"id": aid, "title": title, "authors": names, "published": pub[:1]}}

def check_url(e):
    url = re.search(r"https?://\S+", e.get("howpublished", "")).group(0).rstrip(".")
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
    date = re.search(r"\d{1,2} \w+ 2026", e.get("howpublished", ""))
    ok = r.status_code == 200
    d = datetime.datetime.strptime(date.group(0), "%d %B %Y").strftime("%Y-%m-%d") if date else None
    found = d in r.text if d else None
    return {"status": "OK" if ok and found else "FAIL", "problems": [] if ok and found else [f"HTTP {r.status_code}, date {d} found={found}"], "url": url}

def main():
    entries = parse_bib(open(BIB, encoding="utf-8").read()); res = {}
    for e in entries:
        try:
            if e.get("doi"): res[e["key"]] = check_crossref(e)
            elif "arXiv" in e.get("howpublished", ""): res[e["key"]] = check_arxiv(e)
            elif "fsc.go.kr" in e.get("howpublished", ""): res[e["key"]] = check_url(e)
            else: res[e["key"]] = {"status": "MANUAL", "problems": ["no DOI/arXiv/URL — verify against the publisher record by hand"]}
        except Exception as ex:
            res[e["key"]] = {"status": "ERROR", "problems": [str(ex)[:200]]}
        time.sleep(0.2)
    json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(f"| key | status | notes |\n|---|---|---|")
    for k, v in res.items():
        print(f"| {k} | {v['status']} | {'; '.join(v.get('problems', []) + v.get('warnings', []))[:160]} |")
    n = {s: sum(1 for v in res.values() if v["status"] == s) for s in ("OK", "WARN", "FAIL", "MANUAL", "ERROR")}
    print(f"\n{len(res)} entries: {n}  -> {OUT}")

if __name__ == "__main__":
    main()
