# Reproducibility Checklist

- [ ] Confirm source URL, retrieval date and licence for yield data.
- [x] Record yield file coverage and column names.
- [x] Record historical climate source family, model and time window.
- [x] Store unmodified source files in `data/raw/`.
- [x] Store a year-matched merged file in `data/processed/`.
- [x] Validate duplicate years, overlap and missing climate values.
- [ ] Confirm whether `rain_mm` represents a seasonal sum of state-spatial mean daily precipitation.
- [ ] Acquire multiple GCM historical and future scenario data.
- [ ] Verify scenario availability/model coverage before exporting.
- [ ] Compare model historical climate against a suitable observational product where feasible.
- [ ] Run time-aware validation and compare against trend-only baseline.
- [ ] Perform sensitivity analysis for future technology/trend assumptions.
- [ ] Document software versions and execution date for final analysis.
- [ ] Review all figures and tables for labels, units and uncertainty.
