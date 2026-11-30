# Stage-2 results against the registered plan (A4) — 2026-11-29 15:xx KST

Code: `code/m7v4_stage2_analysis.py` → `results/m7v4_letf/stage2.json`; inputs: `data/m7/krx_pdf_single.parquet` (1,984 fund-days, 0 failures), `data/m7/donor_pool_20260527.json`, `INSTITUTIONAL_FACTS_letf_products.json`, `INSTITUTIONAL_FACTS_krx_calendar.json`. Registration: Zenodo 10.5281/zenodo.24617649 (before this run); plan commit b4adcfa7 (A4) before this run.

## (a) Event-day cells (expiry days excluded; the only sourced event list)
| Cell (Hynix → Samsung, overnight) | pre b | post b | z HC / NW | boot CI of diff, P(diff ≥ 0) |
|---|---|---|---|---|
| KOSPI 200 control, all 2nd-Thursday expiries excluded | +0.67 | +0.175 | **−1.90 / −1.79** | [−1.17, −0.03], **0.023** |
| + SMH, expiries excluded | +0.47 | −0.188 | −3.06 / −2.99 | [−1.20, −0.28], 0.001 |
| KOSPI 200 control, quarterly expiries only excluded | | +0.209 | −1.73 / −1.61 | |
| + SMH, quarterly only | | −0.152 | −2.92 / −2.82 | |
Removing the six expiry days moves the registered headline cell across the 5% one-sided line (NW −1.79). The headline stays the full-sample registered cell (§4); these are grid cells, reported alongside. Reverse direction unchanged (+2.9 / +1.6–1.8).

## (b) H2 — stock-index vs futures-index gain (post sample, overnight)
| Spec | b(γ^stock × r1_A) | t NW | b(γ^fut × r1_A) | t NW | MDE(fut), 80%, one-sided | share of K from futures-type funds |
|---|---|---|---|---|---|---|
| Hynix→Samsung, KOSPI 200 | +0.022 | +0.50 | **−0.059** | **−1.96** | 0.075 | 0.097 |
| Hynix→Samsung, + SMH | −0.064 | −1.82 (boot CI [−0.145, 0.03]) | −0.065 | −2.79 | 0.058 | 0.097 |
| Samsung→Hynix, KOSPI 200 | +0.044 | +0.69 | −0.006 | −0.09 | 0.166 | 0.045 |
| Samsung→Hynix, + SMH | −0.061 | −1.10 | −0.001 | −0.03 | 0.114 | 0.045 |
Pre-specified prediction: stock-type coefficient negative and larger in magnitude than the futures-type coefficient. **Not supported**; where anything is significant it is the futures-type interaction (Hynix→Samsung), i.e., the opposite asymmetry. γ^fut is dominated by the two inverse-2X funds' AUM ((L²−L) = 6 for L = −2) and is uncorrelated with γ^stock (−0.03), so this coefficient tracks the growth of bearish positioning in the inverse products rather than closing-auction demand. Per §6(ii) the closing-auction venue claim is withdrawn.

## (c) Direct measure of where the rebalancing is executed (exploratory, A4-3)
From the KRX daily portfolio deposit file (PDF dated t = portfolio after the close-(t−1) rebalancing; verified: implied stock price / previous close = 1.000 every day):
- Stock-index funds (10): exposure/NAV median 2.00; stock ≈ 45% of exposure (≈ 0.9 × NAV), futures ≈ 55%. Regressing the day-t trade in each leg (per-CU change × units outstanding × close) on the model demand (L²−L)·AUM_{t−1}·r₁_t gives slopes **stock leg 0.20–0.53 (median 0.35), futures leg 0.47–0.66 (median 0.61); the two legs sum to 0.79–1.01** (median 0.97), so the model's demand formula is quantitatively right in total but only about one-third of it is executed in the stock. Correlations of the stock-leg trade with model demand 0.37–0.94. Stock shares per CU changed on 58–98% of days.
- Futures-index funds (6): futures-leg slope 0.93–1.04, stock leg ≈ 0 (two inverse funds: exposure/NAV −2.0, short futures; 1Q funds hold ~22% stock but do not trade it).
- Cross-holdings: PLUS 삼성전자 and ACE (both complexes) hold competitor single-stock LETFs (RISE/TIGER/KODEX) as part of their exposure, passing part of their rebalancing through to those funds' creations/redemptions.
- Implication for γ: the stock-market closing demand is ≈ 0.35 × (stock-index share of K ≈ 0.90–0.96) ≈ **one-third of K·r₁**; the remaining two-thirds go to the single-stock futures market, whose session ends at 15:45 (closing call 15:35–15:45, after the stock close). This is the institutional reason the plan's γ (built from total K) is a weak measure of closing-auction pressure, and it is measured here directly rather than assumed.

## (d) Matched donor pool (§5)
11 distinct donors (10 per treated stock; 9 shared): 두산에너빌리티, 기아, NAVER, HD현대일렉트릭, 현대차, 삼성전기, 카카오, 삼성물산, SK스퀘어, 효성중공업, LS ELECTRIC → 110 ordered pairs. Placebo DiD mean −0.03 (sd 1.21), i.e., no systematic post-launch shift among matched donors (the 14-large-cap set had mean +0.60). Treated Hynix→Samsung rank: **4/111 (HC), 9/111 (NW)** with KOSPI 200 control; **1/111, 2/111** with SMH. Samsung→Hynix: 109/111 (positive tail). (SK스퀘어 is SK Hynix's parent holding company — selected by the pre-specified rule; a sensitivity without it is reported in the paper.)

## Claim ladder after stage 2 (supersedes the stage-1 list only where stated)
1. Fact: the Hynix→Samsung overnight cross-reversal coefficient fell after the launch; against both placebo sets the treated pair is in the extreme negative tail (ranks 1–9 of 111–183 depending on controls); the registered headline cell is at the 5% boundary (bootstrap P 0.038 full sample, 0.023 excluding expiry days; HAC z −1.52 / −1.79), and significant with the U.S. semiconductor control. The Samsung→Hynix coefficient rose (ranks 97–109 of 111; 154–183 of 183).
2. Fact: the change does not scale with the disclosed rebalancing capital γ (stage 1), nor with its stock-index component (stage 2); the only significant interaction is with the inverse/futures-type component, the opposite of the venue prediction.
3. Measured fact: about one-third of the model-implied rebalancing demand is executed in the stock; two-thirds in single-stock futures after the stock close. The venue mechanism as pre-specified is withdrawn; the paper reports the measured split as the main institutional finding.
4. No stability, spectral or imported-variance claim.
