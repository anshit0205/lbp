# Finalization checklist — v6

## Must complete
- [ ] Run all 10 Earth Engine climate exports (5 models × SSP2-4.5/SSP5-8.5).
- [ ] Download each completed CSV to `data/projections/multimodel/` without renaming.
- [ ] Run `python src/build_multimodel_climate_ensemble.py` and require a validation pass.
- [ ] Inspect annual and decadal ensemble summaries for plausible coverage and values.
- [ ] Regenerate scenario figures and yield outputs only after deciding how the ensemble climate indicators enter the yield model.
- [ ] Run the existing `src/final_audit.py` and retain its output.
- [ ] Update the final report to clearly distinguish historical data, climate projections, model spread and conditional yield scenarios.

## Decisions already made
- Keep original ACCESS-CM2 files unchanged for traceability.
- Treat ACCESS-CM2 as a model-specific sensitivity case, not the sole primary climate projection.
- Use a five-model ensemble median for descriptive climate summaries once complete.
- Do not apply an arbitrary temperature correction.
- Do not claim the climate-plus-trend model improves forecasting; its current expanding-window validation is worse than trend-only.
- Fertilizer intensity and total fertilizer consumption are separate datasets with different units; 170.1 kg/ha is labelled 2018–19, while 2019–20 remains missing pending source verification.
- Cereal-yield pathways are not rice-yield pathways.

## Completion criterion
The project can be called complete when the climate ensemble inputs pass validation, all results can be regenerated, final figures and report match the validated outputs, and limitations are explicit. If climate exports or model checks fail, document the failure instead of silently filling missing values.
