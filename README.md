# Stock and futures legs of single-stock leveraged ETF rebalancing: portfolio-file evidence and a registered cross-stock test from Korea's 2026 launch

Replication package (release `jfm-v12`, 15 December 2026; earlier releases `jfsr-v1`, `jfm-v1` to `jfm-v11`). Author: Jihwan Woo (ORCID 0000-0002-0424-0242), Amazon Web Services, Seoul.

| Release | Date | DOI | Content |
|---|---|---|---|
| `prereg-v1` | 2026-11-28 | 10.5281/zenodo.24617649 | Registration deposit: analysis plan with amendments A1–A2, stage-1 results memo, 5-minute-bar interface card, stage-1 code. Made public before the second stage of estimation began. |
| `jfsr-v1` | 2026-11-30 | 10.5281/zenodo.24686059 | Plan with amendments A1–A8, stage-1 and stage-2 memos, institutional-fact cards, all collection and analysis code (stages 1, 2, 2b, 2c, 2d), the generators of every table, figure and number in the manuscript, the results files, and SHA-256 manifests of the input files. |
| `jfm-v1` | 2026-12-10 | 10.5281/zenodo.25033996 | Amendment A9 (one feed price corrected against the exchange's daily series: SK hynix close of 2026-06-24), stages 1, 2, 2b, 2c, 2d re-run on the corrected input with unchanged code (the corrected stage results replace the files of `jfsr-v1`; the feed-price results are kept in `results/m7v4_letf_registered_feed_close/`), the exchange-price comparison, the one-day sensitivity, the donor-pool sensitivity (previously an unrecorded step), the futures-leg checks, and the generators for the revised manuscript under `paper/m8_jfm/code/`. |
| `jfm-v2` | 2026-12-10 | 10.5281/zenodo.25036048 | Amendment A10: donor-pool sensitivity without the Samsung-group affiliates and without all three group affiliates (`results/m8_jfm/donor_affiliate_sensitivity.json`, produced by `code/m8_donor_sensitivity.py`); everything else as `jfm-v1`. |
| `jfm-v3` | 2026-12-10 | 10.5281/zenodo.25039813 | Revised manuscript generators: separate supplementary file, corrected definitions table (`paper/m8_jfm/code/concepts.json`), build script, and the abstract-comparison script for the literature table (`paper/m8_jfm/code/m8_fetch_abstracts.py`); results as `jfm-v2`. |
| `jfm-v4` | 2026-12-10 | 10.5281/zenodo.25076758 | Corrections from the sentence-level review: number generators (futures-leg share from the slope, open-gap, correlation and trading-day macros, long futures-index fund stock shares), the stock-valuation check in `code/m8_futures_leg_checks.py`, the definitions table, the table labels; amendment A11 (time label of A1). Results of stages 1 to 2d as `jfm-v3`. |
| `jfm-v5` | 2026-12-11 | 10.5281/zenodo.25077356 | The introduction's example of 8 June 2026 (closing price of the ACE SK hynix fund against the stock and its sister funds): `code/m8_june8_episode.py`, `results/m8_jfm/june8_episode.json`, and the number generator. Results of stages 1 to 2d as `jfm-v4`. |
| `jfm-v6` | 2026-12-11 | 10.5281/zenodo.25079553 | Generators after the language pass (first person singular, no dashes in the printed text): the definitions table (`paper/m8_jfm/code/concepts.json`) and the table generator (`make_tables_letf.py`, empty cells printed as n/a). Results as `jfm-v5`. |
| `jfm-v7`  | 2026-12-12 | 10.5281/zenodo.25107758 | Amendment A12: daily series of the 14 single-stock futures contracts the funds hold (`code/m8_sstock_futures_series.py`) and the funds' stake in them relative to open interest and volume, with the futures close against the stock close (`code/m8_futures_market_depth.py`, `results/m8_jfm/futures_market_depth.json`); number generator extended; H2 contrast refit note. Registered results unchanged. |
| `jfm-v8`  | 2026-12-14 | 10.5281/zenodo.25180431 | Manuscript restructured into five sections: definitions table (`paper/m8_jfm/code/concepts.json`) with the new section and table numbers, and the build script (supplement bibliography). Results as `jfm-v7`. |
| `jfm-v9` | 2026-12-14 | 10.5281/zenodo.25180775 | Table generator: the intraday localisation table is rebuilt with the three windows in columns (`paper/m8_jfm/code/make_tables_letf.py`). Results as `jfm-v7`. |
| `jfm-v10` | 2026-12-14 | 10.5281/zenodo.25181166 | Table generator: the placebo-rank table is rebuilt as two stacked panels (`paper/m8_jfm/code/make_tables_letf.py`). Results as `jfm-v7`. |
| `jfm-v11` | 2026-12-14 | 10.5281/zenodo.25194883 | Manuscript retitled ("Stock and futures legs of single-stock leveraged ETF rebalancing: ...") and its results section compressed: a compact cross-reversal table for the main text (`T_h1main`, same cells as `T_h1grid`), definitions table locations, a normal interval for the reverse coefficient and two assertions on text claims in the number generator. Results as `jfm-v7`. |
| `jfm-v12` (this release) | 2026-12-15 | 10.5281/zenodo.25218181 | Figure generator: the axis label of the gain figure now uses the notation of equation (2) of the manuscript (`paper/m8_jfm/code/make_figs_letf.py`). Results as `jfm-v7`. |

Concept DOI (always resolves to the latest version): 10.5281/zenodo.24617648.

The layout mirrors the author's working tree, so every script runs unchanged once the input files are placed under `data/m7/` (see "Data"). `prereg-v1` kept the plan at `prereg/`; from `jfsr-v1` it is at `paper/m7v2_qf/prereg/`, where the code expects it.

## Contents

| Path | Content |
|---|---|
| `paper/m7v2_qf/prereg/ANALYSIS_PLAN_LETF_2026-11-25.md` | Pre-specified plan (data freeze 2026-11-25; hypotheses H1–H4 with directional predictions; estimation, inference, placebo design; expected ranges, bug-first thresholds, kill and re-frame rules) with dated amendments A1–A8. A1 preceded any estimation; A2 recorded the framing decision after stage 1; A3 the public deposit; A4 the stage-2 facts and the exploratory venue measurement; A5 reporting choices made at the manuscript stage; A6–A8 the computations added during manuscript review, each labelled exploratory. |
| `paper/m7v2_qf/prereg/RESULTS_STAGE1_2026-11-28.md`, `RESULTS_STAGE2_2026-11-29.md` | Stage memos written against the plan, applying its decision rules. |
| `paper/m7v2_qf/prereg/INTERFACE_CARD_bars5m.md` | Verified facts about the 5-minute bars (session coverage 09:00–15:00 KST) that fixed the intraday windows (amendment A1). |
| `paper/m7v2_qf/prereg/INSTITUTIONAL_FACTS_*.json` | Institutional-fact cards: Financial Services Commission measures (press releases 86973, 87353, 87403 and the related releases quoted in the card), Korea Exchange calendar facts, and the sixteen funds' prospectus fields; each row quotes the primary document. |
| `code/m7_snapshot_data.py`, `code/m7v4_extend_daily.py` | Collection of 5-minute bars and daily prices (Yahoo Finance) and of the ETF universe (Naver Finance). |
| `code/m7_krx_collect.py`, `code/m7_krx_pdf_collect.py`, `code/m7v4_donor_pool.py`, `code/m7_collect_product_info.py` | Collection of the daily ETF series (KRX MDCSTAT04501), the daily portfolio deposit files (KRX MDCSTAT05001), the KOSPI 200 constituent list and donor pool (KRX MDCSTAT00601), and product fields. The KRX scripts use the author's KRX Data Marketplace login, read from a local credentials file that is not published. |
| `code/m7v4_letf_analysis.py` | Stage 1 (registered): H1 specification grid, placebo rank test over 182 ordered control pairs, block bootstrap, gain interactions (H3), intraday windows (H4). Output `results/m7v4_letf/summary.json`, which records a 16-hex SHA-256 prefix of every input file it read. |
| `code/m7v4_stage2_analysis.py` | Stage 2 (amendment A4): event-dummy cells, H2 stock/futures split, matched donor pool, venue decomposition from the portfolio deposit files. Output `stage2.json` and the derived `pdf_legs_<fund>.parquet`. |
| `code/m7v4_stage2b_manuscript_checks.py`, `…2c_review2_checks.py`, `…2d_review3_checks.py` | Exploratory computations added after registration (amendments A6, A7, A8): held-out and discovery sub-periods, complex-level venue slopes, pair-free control, open-to-close U.S. semiconductor control, influence diagnostics, flow leg, supervisory statistic, collinearity of the registered control. Outputs `stage2b.json`, `stage2c.json`, `stage2d.json`. |
| `paper/m7v4_jfsr/code/make_numbers_letf.py`, `make_tables_letf.py`, `make_figs_letf.py`, `make_defs_table.py`, `concepts.json` | Generators of `numbers.tex` (every statistic in the prose is a macro read from the results files), of the seven tables, the four figures and the definitions table. `make_figs_letf.py` also writes `fig_stats.json`. |
| `paper/m7v4_jfsr/code/build.py`, `build_supplement.py`, `make_flat_latex_zip.py`, `make_submission_package.py` | Package builders (anonymised and full PDF, supplement, flattened LaTeX upload). They require the manuscript source, which is not part of this release. |
| `paper/m7v4_jfsr/code/apply_manual_overrides.py`, `verify_refs_bib.py`, `crossref_lookup.py` | Reference verification against Crossref and the recorded manual decisions. |
| `paper/m7v4_jfsr/code/sync_public_repo.py` | Builds this repository from the working tree and writes the manifests; verifies by SHA-256 that every published file equals its source. |
| `paper/m7v4_jfsr/PROVENANCE.md` | Table and figure → results-file → script mapping for the manuscript. |
| `results/m7v4_letf/*.json` | Results: `summary.json` (stage 1), `stage2.json`, `stage2b.json`, `stage2c.json`, `stage2d.json`, `fig_stats.json`. Each carries its run time and the plan amendment it implements. |
| `results/m7v4_letf/SHA256_MANIFEST_results.txt` | Hashes of the results files, including the derived `pdf_legs_<fund>.parquet`, which are not redistributed (regenerated by `m7v4_stage2_analysis.py`). |
| `data/m7/SHA256_MANIFEST_data_m7.txt` | SHA-256, size and modification time of every file in the frozen input directory (336 files), with the data family of each. |
| `data/m7/INTERFACE_CARD_bars5m.md`, `data/m7/SNAPSHOT_LOG.md` | Interface card read by the supplement builder; log of what was collected when. |

## Data

All inputs are public data; none is redistributed here, in line with the providers' terms.

- Korea Exchange, KRX Data Marketplace (data.krx.co.kr): daily ETF statistics (listed shares, net asset value, net assets, prices, traded value; `krx_etf_daily_<code>.parquet`, 35 funds), daily portfolio deposit files for the sixteen single-stock funds, 2026-05-27 to 2026-11-25 (`krx_pdf_single.parquet`), KOSPI 200 constituents as of 2026-05-27, and ETF master fields.
- Financial Supervisory Service, DART (dart.fss.or.kr): fund prospectuses, read into `INSTITUTIONAL_FACTS_letf_products.json`.
- Financial Services Commission (fsc.go.kr): press releases 86973 (2026-05-26), 87353 (2026-07-16), 87403 (2026-07-24) and related releases, read into `INSTITUTIONAL_FACTS_fsc_policy.json`.
- Yahoo Finance: daily prices (`daily_<code>.parquet`) and 5-minute bars (`bars5m_<code>.parquet`, 24 series). Yahoo serves 5-minute bars for a rolling window of about 60 days, so the launch-period bars cannot be re-collected; the author's frozen copies are available on request.

The Korean series are frozen at the KRX close of 2026-11-25 (plan §1). `data/m7/SHA256_MANIFEST_data_m7.txt` lets a reader who re-collects a file check that it matches the file used here; the 99 prefixes recorded in `summary.json` (`meta.data_sha256`) match the manifest.

## Reproduction order

Python 3.13 with pandas 2.2, numpy 2.4, pyarrow 19, scipy 1.17, matplotlib 3.10, requests; `yfinance` 1.6 for collection only. Run from the repository root with the input files under `data/m7/`.

1. `python3 code/m7v4_letf_analysis.py` → `results/m7v4_letf/summary.json` (stage 1; seed 20261125, 2,000 block-bootstrap draws, block length 10, Newey–West lag 5).
2. `python3 code/m7v4_stage2_analysis.py` → `stage2.json`, `pdf_legs_<fund>.parquet`.
3. `python3 code/m7v4_stage2b_manuscript_checks.py`, `…2c_review2_checks.py`, `…2d_review3_checks.py` → `stage2b.json`, `stage2c.json`, `stage2d.json`.
4. `python3 paper/m8_jfm/code/make_figs_letf.py` (for `jfsr-v1`: `paper/m7v4_jfsr/code/`) (also writes `fig_stats.json`), then `make_numbers_letf.py`, `make_tables_letf.py`, `make_defs_table.py` → `numbers.tex`, `tables_tex/T_*.tex`, `figs/fig*.pdf` under `paper/m7v4_jfsr/`.

## Chronology of registration and estimation

The plan was committed to the author's private working repository at 23:48:57 KST on 27 November 2026 (commit `e7deca8a`; SHA-256 of the plan file `579277224813089d66da4645a30f56b97e88e36c2945c39d01a4c36e4df8df19`), when no estimate on data after 21 August 2026 existed. Amendment A1 (commit `6d4374c4`, 23:51:13 KST) preceded the stage-1 run (23:54:46 KST, `summary.json`). Amendment A2 (2026-11-28 00:34 KST) recorded the framing decision. The plan, A1–A2, the stage-1 memo and the stage-1 code were made public as `prereg-v1` on 28 November 2026 before stage 2 ran (2026-11-29 14:03 KST). Stages 2b, 2c and 2d ran on 29 November 2026 at 21:46, 23:16 and 23:57 KST, each after a review round of the manuscript, and are labelled exploratory in the plan (A6–A8) and in the manuscript. The frozen earlier analysis (sample through 2026-08-21) is arXiv:2608.22768; the methods paper is arXiv:2608.25844.

## Citation

Woo, J. (2026). Replication package for "Stock and futures legs of single-stock leveraged ETF rebalancing: portfolio-file evidence and a registered cross-stock test from Korea's 2026 launch" (jfm-v12). Zenodo. https://doi.org/10.5281/zenodo.25218181

License: MIT (see `LICENSE`).
