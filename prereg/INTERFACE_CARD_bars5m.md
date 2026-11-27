# Interface card — Yahoo Finance 5-minute bars for KRX tickers (data/m7/bars5m_<code>.parquet)

Written 2026-11-27 23:05 KST from direct inspection of the parquet files pulled from ec2-jei (`code/pull_m7_from_ec2.sh`), snapshot `20261127 (2026-11-27T09:10:03 UTC)`. Every item below has a source; nothing is inferred from documentation alone.

| Item | Fact | Source |
|---|---|---|
| Collector call | `yf.download(ysym, period="60d", interval="5m", progress=False, auto_adjust=False)`; parquet appended across snapshots, duplicates dropped | `code/m7_snapshot_data.py` line 55 |
| Index | tz-aware `Asia/Seoul` (+09:00) timestamps; first bar of a day labelled 09:00:00 | inspection of `bars5m_005930.parquet`, `bars5m_000660.parquet`, `bars5m_0193T0.parquet` |
| Bar label convention | label = bar start (09:00 bar is the first bar of the 09:00 open) | inferred from first-bar time = 09:00 on 124/126 days; **[UNVERIFIED whether label is start or end — does not affect the window definitions below, which use the last bar's close as "the 15:00 price"]** |
| Session coverage | **72 bars per regular day = 09:00 … 14:55 labels → covers 09:00–15:00 KST only.** The 15:00–15:30 interval, which contains the KRX closing single-price auction, is **absent**. | last-bar time = 14:55:00 on 124 of 126 days for 005930 and 000660 (exceptions: one day 14:30, one day 14:50); bars/day mode 72 (115 days), 67 (8 days) |
| Evidence that the missing interval is real | daily Close ≠ last-bar Close and daily Volume > Σ bar Volume on every day checked: 11/24 189,400 vs 191,400, vol 17.08M vs 13.52M; 11/25 170,700 vs 171,200, 22.05M vs 16.37M; 11/26 171,300 vs 172,900, 13.97M vs 11.26M (005930) | `daily_005930.parquet` (yf daily) vs bar sums |
| Consequence for the analysis plan | A 15:20→close "auction window" **cannot** be built from these bars. Feasible intraday windows: r_pa = ln(P_{15:00}/Open_t) with P_{15:00} = Close of the 14:55 bar; r_last = ln(Close_t/P_{15:00}) = last 30 minutes (20 min continuous trading + 10 min closing auction); overnight and next-day windows from daily data as before. Volume in the last 30 minutes = daily Volume − Σ bar Volume. | this card |
| Days ≤ freeze (2026-11-25) | 124 trading days for 005930 and 000660 (2026-05-27 → 2026-11-25); ETF bars start 2026-06-10 for 0193T0 (115 days) — ETF bars begin later than the stocks' because the first snapshot's 60-day window started 2026-05-27 for stocks only [UNVERIFIED reason; count is verified] | inspection |
| Short days | 8 days with 67 bars, 1 with 66, 1 with 60 (10:00 first bar), 1 with 70 — to be listed against the KRX calendar (half days / delayed opens) before estimation | inspection; **[UNVERIFIED mapping to calendar events]** |
| Holiday gap | 2026-09-24, 09-25 absent | inspection; **[UNVERIFIED against KRX holiday table]** |

Open items before estimation: confirm the KRX closing-auction start time and the regular-session end in the current KRX business regulation (primary source), map the short days and the holiday gap to the KRX calendar, and check whether KRX Data Marketplace publishes closing-auction volume by stock (would allow a direct auction-volume measure).
