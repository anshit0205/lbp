# Inspection report (findings kept separate from the dashboard; nothing in the research was modified)

## Reconstructed workflow
Raw ICAR-IIRR yield (1987–2025) + NASA NEX-GDDP-CMIP6 climate (EE export; Jun–Nov, UP polygon) → clean/merge on year (28 rows, 1987–2014) → four climate indicators →
Ridge trend-only (α=1) and climate+trend (α=10) → expanding-window validation (4×3 yrs) → five-model, two-SSP climate ensemble (median/p10/p90) → v7 conditional yields →
hold-out test 2015–25 → v8: observed 2023–25 mean × (IAM India cereal-yield index)^η, η∈{0.5,0.75,1.0}; fertilizer factor and climate ratio as separate unvalidated columns.

## Findings
1. **Core task gap.** SSP-specific technology and fertilizer assumptions are not available for UP rice. Technology = India cereal-yield proxy (WITCH Medium-SSP2 / High-SSP5); fertilizer = analyst factor (caps +5%/+10%, elasticity 0.10, ≤ +0.75%). η and elasticities are not estimated.
2. **Climate response is not identifiable** (project's own ERA5-Land check, r = −0.106; GCM years are not real weather). Climate-informed model fails expanding-window validation (MAE 177.8 vs 156.7) and hold-out 2015–25 (326.7 vs 245.7).
3. **Both fitted v7 models under-predict observed 2015–25 yields.** v8 re-anchors to observed 2023–25.
4. **Legacy multiplier scenarios** double-count technology and start from single-model output; kept and flagged.
5. **SSP coverage:** only SSP2-4.5 and SSP5-8.5 climate. WITCH Low-SSP2 and REMIND SSP3 cereal yields are present but unused.
6. **Reproducibility:** `data/projections/multimodel/` raw exports are not in the ZIP, so `build_multimodel_climate_ensemble.py` cannot rerun; `data/projections/README.md` is stale ("empty"); `build_ssp_anchored_benchmark.py` cannot run (no India rice series). README repository map predates v7/v8.
7. **Observed-series oddities (unexplained):** area +27% in 2024 (5.77→7.35 Mha) with flat yield; yield +18% between 2017 and 2018.
8. **Baseline mismatch:** historical climate is ACCESS-CM2 only; future is a five-model median, so anomalies mix a single-model baseline with ensemble values.
9. **Provenance:** yield export date/version/licence not recorded; fertilizer series is a screenshot transcription with a 2013-14 drop and missing 2019-20.
10. IAM data are prerelease explorer output, 5-year points, log-linearly interpolated; SSP↔RCP pairing is a convention.

## Implications
Rising simulated yields reflect assumed technology growth, not a demonstrated climate benefit. The v8 range reflects η sensitivity, not calibrated uncertainty.
Recommended (not done here): calibrate on observed weather (ERA5-Land/IMD) with bias-corrected projections; obtain an India rice-yield series to estimate η; verify fertilizer table and source metadata.
