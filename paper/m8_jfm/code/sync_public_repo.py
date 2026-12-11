"""Assemble the public replication repository (jihwanw/letf-closing-auction-korea) from the working tree.

Mirrors the working-tree layout so that every script runs unchanged once the (non-redistributed) input files are placed under
data/m7/: code/ (collection + stage 1-2d analysis), paper/m7v2_qf/prereg/ (registered plan with amendments, stage memos,
interface card, institutional-fact cards), paper/m7v4_jfsr/code/ (table / figure / number / definitions generators and package
builders), results/m7v4_letf/*.json (results), data/m7/ (interface card + SHA-256 manifest of every input file; no market data).

Also writes SHA-256 manifests (data/m7, results/m7v4_letf incl. the derived pdf_legs_*.parquet that are not redistributed) and
verifies by SHA-256 that every copied file equals its source (code exists in two places only: working tree and public repo).

Usage: python3 code/sync_public_repo.py [--repo <clone dir>] [--check-only]
"""
import argparse, hashlib, json, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); PAPER = os.path.dirname(HERE)
FSP = os.path.abspath(os.path.join(PAPER, "..", ".."))
DEFAULT_REPO = os.path.join(FSP, "50_Reproducibility_Repo")

FILES = [
    # collection (document how the inputs were obtained; credentials are read from a local ini that is not published)
    "code/m7_snapshot_data.py", "code/m7v4_extend_daily.py", "code/m7_krx_collect.py", "code/m7_krx_pdf_collect.py",
    "code/m7_collect_product_info.py", "code/m7v4_donor_pool.py",
    # analysis: stage 1 (registered), stage 2 (A4), stage 2b (A6), stage 2c (A7), stage 2d (A8)
    "code/m7v4_letf_analysis.py", "code/m7v4_stage2_analysis.py", "code/m7v4_stage2b_manuscript_checks.py",
    "code/m7v4_stage2c_review2_checks.py", "code/m7v4_stage2d_review3_checks.py",
    # registered plan and memos
    "paper/m7v2_qf/prereg/ANALYSIS_PLAN_LETF_2026-11-25.md", "paper/m7v2_qf/prereg/RESULTS_STAGE1_2026-11-28.md",
    "paper/m7v2_qf/prereg/RESULTS_STAGE2_2026-11-29.md", "paper/m7v2_qf/prereg/INTERFACE_CARD_bars5m.md",
    "paper/m7v2_qf/prereg/INSTITUTIONAL_FACTS_fsc_policy.json", "paper/m7v2_qf/prereg/INSTITUTIONAL_FACTS_krx_calendar.json",
    "paper/m7v2_qf/prereg/INSTITUTIONAL_FACTS_letf_products.json",
    # manuscript generators and package builders
    "paper/m8_jfm/code/make_numbers_letf.py", "paper/m8_jfm/code/make_tables_letf.py", "paper/m8_jfm/code/make_figs_letf.py",
    "paper/m8_jfm/code/make_defs_table.py", "paper/m8_jfm/code/concepts.json", "paper/m8_jfm/code/build.py",
    "paper/m8_jfm/code/build_supplement.py", "paper/m8_jfm/code/make_flat_latex_zip.py",
    "paper/m8_jfm/code/make_submission_package.py", "paper/m8_jfm/code/apply_manual_overrides.py",
    "paper/m8_jfm/code/verify_refs_bib.py", "paper/m8_jfm/code/crossref_lookup.py", "paper/m8_jfm/code/sync_public_repo.py",
    "paper/m8_jfm/PROVENANCE.md",
    # results (JSON only; pdf_legs_*.parquet are derived from KRX portfolio deposit files and are listed in the manifest instead)
    "results/m7v4_letf/summary.json", "results/m7v4_letf/stage2.json", "results/m7v4_letf/stage2b.json",
    "results/m7v4_letf/stage2c.json", "results/m7v4_letf/stage2d.json", "results/m7v4_letf/fig_stats.json",
    # JFM revision (amendment A9): exchange-price checks, sensitivity, futures-leg checks, donor sensitivity; feed-close results kept
    "code/m8_check_krx_stock_ohlc.py", "code/m8_sensitivity_krx_close.py", "code/m8_donor_sensitivity.py", "code/m8_futures_leg_checks.py", "code/m8_june8_episode.py", "code/m8_sstock_futures_series.py", "code/m8_futures_market_depth.py", "results/m8_jfm/futures_market_depth.json", "results/m8_jfm/futures_series_raw_check.json", "results/m8_jfm/june8_episode.json", "paper/m8_jfm/code/m8_fetch_abstracts.py",
    "results/m8_jfm/krx_stock_ohlc_check.json", "results/m8_jfm/krx_close_sensitivity.json", "results/m8_jfm/futures_leg_checks.json", "results/m8_jfm/donor_affiliate_sensitivity.json",
    "results/m7v4_letf_registered_feed_close/summary.json", "results/m7v4_letf_registered_feed_close/stage2.json",
    "results/m7v4_letf_registered_feed_close/stage2b.json", "results/m7v4_letf_registered_feed_close/stage2c.json",
    "results/m7v4_letf_registered_feed_close/stage2d.json",
    # data documentation (no market data)
    "data/m7/INTERFACE_CARD_bars5m.md", "data/m7/SNAPSHOT_LOG.md",
]
REMOVED_DIRS = ["prereg"]  # prereg-v1 kept the plan at the repository root; jfsr-v1 mirrors the working tree (paper/m7v2_qf/prereg/)

FAMILIES = [  # (glob-like prefix, description, collector) — descriptions from the collectors' docstrings
    ("bars5m_", "Yahoo Finance 5-minute bars (09:00-15:00 KST session; see INTERFACE_CARD_bars5m.md)", "code/m7_snapshot_data.py"),
    ("daily_", "Yahoo Finance daily OHLCV (treated stocks, controls, KODEX 200, SMH, KOSPI 200 donor candidates)", "code/m7_snapshot_data.py, code/m7v4_extend_daily.py, code/m7v4_donor_pool.py"),
    ("krx_etf_daily_", "KRX Data Marketplace MDCSTAT04501 daily ETF series (listed shares, NAV, net assets, OHLCV, value)", "code/m7_krx_collect.py"),
    ("krx_pdf_single.parquet", "KRX Data Marketplace MDCSTAT05001 daily portfolio deposit files, 16 funds, 2026-05-27 to 2026-11-25", "code/m7_krx_pdf_collect.py"),
    ("kospi200_constituents_", "KRX MDCSTAT00601 KOSPI 200 constituents as of 2026-05-27", "code/m7v4_donor_pool.py"),
    ("donor_pool_", "Matched donor pool (plan section 5, amendment A4)", "code/m7v4_donor_pool.py"),
    ("krx_etf_basicinfo_single_", "KRX ETF master fields for the 16 funds (benchmark index, replication method, creation unit)", "code/m7_collect_product_info.py"),
    ("universe_", "Naver Finance ETF universe snapshots", "code/m7_snapshot_data.py"),
    ("etf_product_info_naver_", "Naver Finance product fields (secondary source; primary facts are in INSTITUTIONAL_FACTS_letf_products.json)", "code/m7_collect_product_info.py"),
]


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def kst(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S+09:00", time.gmtime(ts + 9 * 3600))


def family(name: str) -> str:
    for prefix, desc, _ in FAMILIES:
        if name.startswith(prefix):
            return desc
    return "other (collection log or earlier-project file; not read by the m7v4 pipeline unless listed above)"


def write_manifest(src_dir: str, out_path: str, title: str, note: str):
    rows = []
    for name in sorted(os.listdir(src_dir)):
        p = os.path.join(src_dir, name)
        if os.path.isdir(p) or name.startswith(".") or name.startswith("SHA256_MANIFEST"):
            continue
        st = os.stat(p)
        rows.append((sha256(p), st.st_size, kst(st.st_mtime), name))
    with open(out_path, "w") as f:
        f.write(f"# {title}\n# generated {time.strftime('%Y-%m-%dT%H:%M:%S%z')} by paper/m8_jfm/code/sync_public_repo.py\n# {note}\n")
        f.write("# columns: sha256  size_bytes  mtime_KST  filename  family\n")
        for h, size, mt, name in rows:
            f.write(f"{h}  {size:>12d}  {mt}  {name}  # {family(name)}\n")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--check-only", action="store_true", help="verify hashes only; copy nothing")
    a = ap.parse_args()
    repo = a.repo
    if not os.path.isdir(os.path.join(repo, ".git")):
        sys.exit(f"not a git clone: {repo}")

    problems = []
    if not a.check_only:
        for d in REMOVED_DIRS:
            p = os.path.join(repo, d)
            if os.path.isdir(p):
                shutil.rmtree(p); print(f"removed {d}/ (moved to paper/m7v2_qf/prereg/)")
        for rel in FILES:
            src = os.path.join(FSP, rel); dst = os.path.join(repo, rel)
            if not os.path.exists(src):
                problems.append(f"missing source: {rel}"); continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
        # manifests
        data_rows = write_manifest(os.path.join(FSP, "data", "m7"), os.path.join(repo, "data", "m7", "SHA256_MANIFEST_data_m7.txt"),
                                   "SHA-256 manifest of the frozen input directory data/m7 (Korean series frozen at the KRX close of 2026-11-25; files collected through 2026-11-29)",
                                   "Market data are not redistributed (Yahoo Finance and KRX Data Marketplace terms); a reader who re-collects a file can compare its hash.")
        res_rows = write_manifest(os.path.join(FSP, "results", "m7v4_letf"), os.path.join(repo, "results", "m7v4_letf", "SHA256_MANIFEST_results.txt"),
                                  "SHA-256 manifest of results/m7v4_letf (JSON results are included in this repository; pdf_legs_*.parquet are derived from the KRX portfolio deposit files by code/m7v4_stage2_analysis.py and are not redistributed)",
                                  "Regenerate pdf_legs_*.parquet by running code/m7v4_stage2_analysis.py with data/m7/krx_pdf_single.parquet in place.")
        # cross-check: stage-1 recorded 16-hex prefixes must match the manifest
        s1 = json.load(open(os.path.join(FSP, "results", "m7v4_letf", "summary.json")))["meta"]["data_sha256"]
        by_name = {r[3]: r[0] for r in data_rows}
        bad = [n for n, pre in s1.items() if not by_name.get(n, "").startswith(pre)]
        print(f"data/m7 files hashed: {len(data_rows)}; stage-1 recorded prefixes: {len(s1)}; mismatches: {bad or 'none'}")
        if bad: problems.append(f"stage-1 hash prefixes not matching current files: {bad}")
        print(f"results files hashed: {len(res_rows)}")

    # verify copies
    n_ok = 0
    for rel in FILES:
        src = os.path.join(FSP, rel); dst = os.path.join(repo, rel)
        if not os.path.exists(dst):
            problems.append(f"missing in repo: {rel}"); continue
        if sha256(src) != sha256(dst):
            problems.append(f"differs: {rel}")
        else:
            n_ok += 1
    print(f"verified identical: {n_ok}/{len(FILES)}")
    if problems:
        print("PROBLEMS:"); [print("  -", p) for p in problems]; sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
