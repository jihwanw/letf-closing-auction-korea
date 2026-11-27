# Cross-channel transmission of single-stock leveraged-ETF rebalancing through the KRX closing auction — pre-registration package

Author: Jihwan Woo (ORCID 0000-0002-0424-0242). Target journal: Journal of Financial Services Research.

This repository is the time-stamped pre-registration of the analysis of the 2026 Korean single-stock leveraged ETF episode (16 funds on Samsung Electronics and SK Hynix listed on 2026-05-27).

| File | Content |
|---|---|
| `prereg/ANALYSIS_PLAN_LETF_2026-11-25.md` | Pre-specified plan: sample and data freeze (2026-11-25), variable definitions, hypotheses H1–H4 with directional predictions, estimation and inference, placebo design, expected ranges, bug-first thresholds and kill/re-frame criteria. Amendments A1 (before estimation) and A2 (framing and venue, after stage 1) are dated inside the file. |
| `prereg/RESULTS_STAGE1_2026-11-28.md` | Stage-1 results against the plan, with the pre-specified decision rules applied. |
| `prereg/INTERFACE_CARD_bars5m.md` | Verified facts about the 5-minute bar data (session coverage 09:00–15:00 KST), which forced the window definitions in Amendment A1. |
| `code/m7v4_letf_analysis.py` | Stage-1 analysis (H1 grid, placebo rank test, block bootstrap, γ interaction, intraday windows). |
| `code/m7v4_extend_daily.py` | Daily price collection for control stocks. |

Provenance. The plan was first registered in the author's working repository as commit `e7deca8a` (2026-11-27 23:48:57 KST; SHA-256 of the plan file at that commit `579277224813089d66da4645a30f56b97e88e36c2945c39d01a4c36e4df8df19`), followed by amendment A1 (commit `6d4374c4`, 23:51:13 KST) before any estimation on data after 2026-08-21, the stage-1 run (commit `0cf89107`, 23:58:26 KST) and amendment A2 (commit `b999cf38`, 2026-11-28 00:34:30 KST). The frozen earlier analysis (sample through 2026-08-21) is arXiv:2608.22768; the methods paper is arXiv:2608.25844.

Data are not redistributed: daily and 5-minute prices come from Yahoo Finance, ETF shares and NAVs from the KRX Data Marketplace, each under its provider's terms.
