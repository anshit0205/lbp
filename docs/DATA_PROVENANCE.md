# Data Provenance and Acquisition Log

## Current inputs

### Rice yield
- Local filename: `Rice_Data_2026-10-28.csv` (copied into repository as `rice_yield_uttar_pradesh.csv`).
- Coverage: 1987–2025, 39 annual rows.
- Fields: state, year, area, production, yield.
- Source/provider: ICAR–Indian Institute of Rice Research (ICAR-IIRR), Rice APY Dashboard, “Area, Production & Yield Analytics”: https://icar-iirr.org/Rice_APY_Dashboard/ . The dashboard provides all-India/state and district data and exposes year filters spanning 1966–2025 (page checked 2026-10-29). Uttar Pradesh is available as a state filter.
- Attribution: cite the dashboard as the source of the Uttar Pradesh rice area, production and yield series. The dashboard page does not, by itself, establish a specific downloadable dataset version, extraction timestamp for the existing local file, or reuse licence; these details should be recorded if available from the download/export workflow.
- Processing: read with `comment='<'` to skip the leading HTML-style comment in the supplied file; saved as a normalized CSV. The existing local series covers 1987–2025 (39 annual records); verify that its values match a fresh export from the dashboard before claiming exact reproducibility.

### Historical climate
- Local filename: `UP_ACCESS_CM2_Historical.csv` (copied into repository as `historical_climate_access_cm2.csv`).
- Coverage: 1987–2014, 28 annual rows.
- Climate model: ACCESS-CM2.
- Scenario label: historical.
- Dataset family: NASA NEX-GDDP-CMIP6 via Google Earth Engine.
- Collection ID: `NASA/GDDP-CMIP6`.
- Boundary collection used: `FAO/GAUL/2025/level1`, filtered using `GAUL0_NAME = India` and `GAUL1_NAME = Uttar Pradesh`.
- Seasonal window: June 1 to December 1 (end-exclusive; June–November days).
- Processing: daily precipitation multiplied by 86,400; tasmin/tasmax converted from Kelvin to Celsius; threshold-day counts computed; statistics reduced over the UP polygon.
- Retrieval date: 2026-10-28, based on project session notes.
- Important: The originally uploaded copy was later corrected after an empty boundary filter was fixed. This repository includes the corrected CSV visible in the latest upload.

## Future climate — current v7 status
- Status: future climate scenario files and a five-model ensemble are present in this project archive.
- Source family: NASA NEX-GDDP-CMIP6, exported through Google Earth Engine.
- Pathways: SSP2-4.5 (`ssp245`) and SSP5-8.5 (`ssp585`).
- Models in the ensemble: ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0 and NorESM2-MM.
- Historical overlap used for yield modelling: 1987–2014 (28 annual observations); future scenario period: 2015–2100 (86 years per scenario).
- Main outputs: `outputs/tables/multimodel_climate/multimodel_climate_long.csv`, `multimodel_climate_ensemble_annual.csv`, and `multimodel_climate_decadal_summary.csv`.
- The five-model set is a pragmatic subset, not a complete or skill-weighted CMIP6 ensemble. Record exact Earth Engine export date, script version/hash, band metadata and source URLs if recoverable from the export environment.
- The historical ACCESS-CM2 temperature comparison against ERA5-Land showed bias +1.204°C, MAE 1.299°C, RMSE 1.437°C and correlation −0.106. No arbitrary bias correction was applied.

## Provenance status and remaining caveat
The source provider and dashboard URL for the rice-yield series are now documented as ICAR-IIRR Rice APY Dashboard. However, the exact export/download date, selected filters, dataset version and reuse licence are not visible in the saved local CSV metadata. If strict reproducibility or licensing review is required, save a fresh dashboard export and record the selected state, years, export date, units and any displayed terms. Do not claim that the local file is byte-for-byte reproducible from the dashboard without that check.

## Recommended acquisition log fields
For each new file record: `filename`, `source_url`, `provider`, `collection/version`, `downloaded_at`, `scenario`, `model`, `period`, `units`, `processing script commit/hash`, `licence/terms`, `quality checks`.
