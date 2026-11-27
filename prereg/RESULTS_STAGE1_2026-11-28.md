# Stage-1 results against the registered plan — 2026-11-28 00:1x KST

Plan: `ANALYSIS_PLAN_LETF_2026-11-25.md` (commit e7deca8a 23:48:57; amendment A1 commit 6d4374c4 23:51:13; both before this run).
Code: `code/m7v4_letf_analysis.py` → `results/m7v4_letf/summary.json` (run 2026-11-27 23:5x; seed 20261125; B = 2,000; 10-day blocks; NW lag 5).
Sample: pre 2026-01-02 → 05-26 (95 overnight obs.), post 2026-05-27 → 11-24 (123; the 11-25 close ends the last usable window). Data checks: no duplicate dates; re-downloaded 2026-01→08 prices identical to the frozen files; γ(Hynix) ranges 0.56–1.72, corr with time −0.04 (not a trend); bar-open vs daily-open gap ≤ 0.22% (log).
Bug-first thresholds (§6): |z| > 6 — no; coefficient > 3× frozen — no; placebo mean within 1 sd of 0 — yes (mean +0.60, sd 0.98).

## H1 — cross-channel overnight reversal (Hynix → Samsung)
| Cell | pre b | post b (boot 95% CI) | post − pre | z (HC / NW) | boot CI of diff, P(diff ≥ 0) | placebo rank (HC / NW) of 183 |
|---|---|---|---|---|---|---|
| **Registered headline**: overnight, KOSPI 200 control, no dummies, full | +0.669 | **+0.247** [−0.41, 0.61] | −0.42 | **−1.64 / −1.52** | [−1.10, +0.05], **0.0375** | **4 / 8** |
| Frozen-spec column (A1.3): + same-day SMH control | +0.467 | −0.145 [−0.58, 0.13] | −0.61 | −2.91 / −2.82 | [−1.13, −0.23], 0.0015 | 1 / 1 |
| No control | — | — | — | (in JSON) | — | — |
| Next-day window, KOSPI 200 | +0.455 | +0.199 | −0.26 | −0.68 / −0.65 | — | — |

Reading against the pre-specified predictions: the post−pre decline has the predicted sign; in the registered headline cell it is significant by the block bootstrap (P = 0.0375, one-sided) and marginally not by the HAC z (−1.52 against −1.645), and the post-launch coefficient itself is **positive**, not negative as predicted. The frozen specification (with the U.S. semiconductor control) replicates the 2026-08-21 finding on twice the post-launch sample (z −2.82 then, −2.91 now; rank 1/183 both times). Per §6(iii) no cell is promoted: the paper reports the registered cell as the headline and the SMH column beside it.

## Reverse direction (Samsung → Hynix), not sign-tested
KOSPI 200 control: pre +0.235, post **+1.295** (t_NW +4.4), DiD +1.06, z +2.82, placebo rank **183/183** (most positive). With SMH: post +0.681, z +1.71, rank 154/183. The plan predicted "negative but smaller"; the data show a large positive change (overnight *continuation* of Samsung's day return into Hynix). Unanticipated; to be reported as a fact and discussed as a possible regime change in the pair's lead–lag structure coinciding with the launch.

## Placebo distribution (182 ordered pairs of 14 large caps)
DiD z: mean +0.60, sd 0.98, 5th/95th pct −1.14 / +2.12 (KOSPI 200 control). The whole cross-section shifted toward positive overnight continuation after 2026-05-27 — the launch date coincides with a market-wide change in overnight dynamics, which the rank test absorbs but a raw DiD does not.

## γ-scaling (H1b) and predetermined γ (H3)
| Spec (post sample, overnight) | b(γ_std × r1_A) | t_NW | boot 95% CI |
|---|---|---|---|
| full γ, KOSPI 200 | +0.042 | +0.78 | — |
| full γ, + SMH | −0.048 | −1.12 | [−0.13, +0.05] |
| γ^pre, KOSPI 200 | +0.034 | +0.62 | — |
| γ^pre, + SMH | −0.053 | −1.26 | — |
Frozen (2026-08-21) value: −0.106 (t −2.29). **Not replicated**: sign depends on the control set, |t| ≤ 1.3. γ^pre and γ are nearly identical (corr 0.995; the daily-share part of K contributes < 1% of its variance), so H3 has no power as designed — recorded as a design fact, not as support.
Pre-registered consequence §6(i): the gain-based identification claim is **not supported**; the paper is re-framed as a launch-period association without a gain-scaling mechanism claim.

## H4 — intraday localization (amended A1: displacement + in r_last, correction − overnight, nothing in r_pa)
| Window (Samsung, driver = Hynix pre-close return × γ_std) | b_inter | t_NW | boot 95% CI |
|---|---|---|---|
| r_last (15:00 → close) | +0.023 | +1.14 | [−0.017, +0.060] |
| r_pa (open → 15:00) — predicted absent | **+0.094** | **+3.08** | — |
| overnight — predicted negative | +0.059 | +0.95 | — |
**Not supported**: the only significant interaction is in the window where the mechanism predicts none (contemporaneous intraday co-movement that is stronger on high-γ days). The closing-window coefficient has the predicted sign but is not distinguishable from zero.

## Stage 2 (pending primary-source facts; §7)
Event-dummy cells (KRX expiry/review days, MSCI days, VI/sidecar days), H2 stock/futures split (prospectus table), matched donor pool. Given the γ-interaction null, the H2 split cannot show an asymmetry unless the pooled interaction is non-zero in some cell; it will be run and reported regardless.

## What the paper can claim (claim ladder)
1. Fact: after the 2026-05-27 launch the Hynix→Samsung overnight cross-reversal coefficient fell (registered cell: bootstrap P = 0.0375; frozen spec: z −2.9, rank 1/183) and the Samsung→Hynix coefficient rose (rank 183/183). Both are extreme against 182 control pairs.
2. Fact: the decline does not scale with disclosed rebalancing capital (γ) in the longer sample and is not localized to the closing window.
3. Therefore: the feedback-model attribution of the change to LETF rebalancing is **not identified** in this episode; the paper's contribution is the registered out-of-sample test of a first-episode finding and the demonstration of what the disclosed-gain design can and cannot establish with one treated pair.
4. No stability or spectral-radius claim; no "imported variance" number.
