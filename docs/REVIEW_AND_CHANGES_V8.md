# Review and changes — v8

Scope: the user's data files were NOT changed. No existing script, table or figure was modified or overwritten. Two scripts and their outputs were added, plus this note.

## What was checked and found sound
- Data hygiene: yield file has 39 unique years (1987-2025); merged overlap is 28 rows; yield consistency error is under 0.5 kg/ha everywhere.
- Season window, unit conversions, expanding-window (no shuffling) validation, and the honest reporting that climate features do not beat trend-only.
- `final_audit.py` runs with no failed checks (two review warnings, both already acknowledged in the docs).

## Issues found
1. **Observed 2015-2025 yields were never used.** The model trains on 1987-2014 only, yet yields exist to 2025. Backtest (new `src/backtest_2015_2025.py`, models not refitted):

   | Model | MAE kg/ha | RMSE kg/ha | Mean error (obs - pred) |
   |---|---|---|---|
   | Trend-only | 245.7 | 267.4 | +199 |
   | Climate-informed, SSP2-4.5 median | 326.7 | 364.9 | +304 |
   | Climate-informed, SSP5-8.5 median | 343.2 | 380.8 | +321 |
   | Mean of 2012-14 (naive) | 329.8 | 365.7 | +281 |

   Both models under-predict recent yields; climate-informed is again worse than trend-only. Observed 2025 yield is 2817 kg/ha versus 2515 (trend-only) and ~2360 (climate-informed) in the v7 tables. The slope is also steeper over 1987-2025 (28.9 kg/ha/yr) than over 1987-2014 (22.2).
2. **Climate years are not matched to real weather.** CMIP6 historical runs do not reproduce actual year-to-year weather (your own ERA5-Land comparison shows correlation -0.106). Regressing yearly yield on yearly GCM output therefore cannot identify a climate effect; the 28-year climate coefficients are essentially noise. Recommended fix (needs new data, so not done): fit on observed weather (ERA5-Land or IMD) and apply to bias-corrected future climate.
3. **Double counting in `extended_agriculture_scenarios.py`.** It multiplies technology, fertilizer and nutrient-efficiency factors onto a trend model that already embeds technology growth, and it starts from an older single-model file (`annual_yield_scenario_projections.csv`), not the v7 five-model outputs. It also starts from a 2025 value (~2450) well below observed 2025 (2817). Its 2100 SSP5-8.5 value (6754 kg/ha) is 2.4x observed 2025.
4. **Fertilizer elasticity is not identifiable from your data.** With UP N+P+K per ha (1990-2018, n=29) and yield: fertilizer correlates 0.92 with year; the log-log elasticity is 0.34 without a trend but 0.07 (SE 0.16) with a trend, and 0.11 (SE 0.26) in first differences. The assumed 0.10 is compatible with the data but cannot be tested by it. The series also stops at 2018-19 and has an unexplained 2012-13 to 2013-14 drop (180.1 to 138.4) flagged in your evidence notes.
5. `build_ssp_anchored_benchmark.py` cannot run: `india_historical_rice_yield.csv` and `india_ssp_rice_pathways.csv` are not in the project (only templates and cereal-yield files exist).

## What was added
`src/ssp_anchored_scenarios_v8.py` (outputs in `outputs/tables/ssp_anchored_v8/`, figure in `outputs/figures/ssp_anchored_v8/`):
- Level: mean observed 2023-2025 UP yield (2804 kg/ha).
- Technology/management growth: relative change in the India cereal-yield pathways already in your data (WITCH 6.0 Medium-SSP2 for SSP2-4.5; WITCH 6.0 High-SSP5 for SSP5-8.5), damped by eta = 0.5, 0.75, 1.0 and shown as a range.
- Fertilizer: separate sensitivity column, at most +0.75% yield; not in the headline because IAM pathways already embed input intensification.
- Climate: separate, unvalidated ratio from the existing model (about 0.95-1.0); not in the headline.

Headline range (eta 0.5 to 1.0), kg/ha: SSP2-4.5 2050 = 3228-3716, 2085 = 3680-4829; SSP5-8.5 2050 = 3257-3782, 2085 = 3784-5107.

## Caveats on the new scenarios
- India aggregate cereal yield (t DM/ha) is a proxy for UP rice. eta cannot be estimated without an India historical rice series, so the range is a sensitivity, not a calibration. This relaxes the earlier rule not to convert cereal yield to rice yield without a validated transfer model, so treat results as proxy-based.
- IAM pathways may already include climate and other effects; none are added on top.
- IAM data are 5-year points; annual values are log-linear interpolations. The REMIND SSP3 series is unused (no matching RCP pairing).
- Pairing SSP2 with RCP4.5 and SSP5 with RCP8.5 is a convention, not a derived link.

## Still recommended
- Obtain observed weather and refit climate relationships on it.
- Obtain India historical rice yield to estimate eta; replace cereal proxy with rice-specific SSP pathways if available.
- Verify the fertilizer transcription and add 2019-20 onward.
- Consider retiring `extended_agriculture_scenarios.py` outputs, or label them legacy.
