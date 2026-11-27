# Multi-model climate workflow (v6)

## Purpose

The original scenario outputs use ACCESS-CM2 only. The comparison exercise found that ACCESS-CM2 is substantially warmer than four comparison models under SSP5-8.5 by 2100. Version 6 therefore adds a reproducible workflow to export five models under SSP2-4.5 and SSP5-8.5, then summarize the annual model spread.

Selected models: ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0, NorESM2-MM. This is a practical comparison set, not a statistically optimized or exhaustive CMIP6 ensemble. Model dependence and shared model biases remain possible.

## Step A — Export in Google Colab

1. Open Google Colab and create a new notebook.
2. Open `scripts/earth_engine_multimodel_export.py` from this project and copy its complete contents into one Colab cell.
3. Replace `YOUR_GOOGLE_CLOUD_PROJECT_ID` with the Google Cloud project ID already used for Earth Engine.
4. Run the cell and complete authentication if prompted.
5. The code checks the Uttar Pradesh boundary and checks that 183 daily images exist for the first and last target year for each model/scenario before submitting the export.
6. It submits 10 Earth Engine table exports (5 models × 2 SSPs) to a Google Drive folder named `UP_Rice_Climate_Multimodel`. Exports can queue; monitor the Tasks panel and wait until all tasks succeed.
7. Download all 10 CSVs from Drive. Do not rename them. Put them in the local project folder `data/projections/multimodel/`.

The export script does not modify the existing ACCESS-CM2 files. If any task fails or returns incomplete coverage, do not proceed as if the ensemble were complete; record the error and rerun only the failed task after resolving it.

## Step B — Build and validate the ensemble locally

From the project root in VS Code, run:

```bash
python src/build_multimodel_climate_ensemble.py
```

The script validates filenames, required columns, model/scenario labels, 2015–2100 year coverage, missing values, duplicate years, nonnegative rainfall/count indicators and the 183-day maximum for count variables. It stops rather than building summaries if an input is missing or fails validation.

Expected outputs under `outputs/tables/multimodel_climate/`:

- `multimodel_climate_long.csv`: all 5 models × 2 scenarios × 86 years.
- `multimodel_climate_ensemble_annual.csv`: per-year median, 10th percentile, 90th percentile, minimum and maximum across the five model members for each indicator.
- `multimodel_climate_decadal_summary.csv`: summaries of annual ensemble statistics for selected decades.

The 10th and 90th percentiles describe spread among this selected set of climate models. They are not formal probability intervals or calibrated confidence intervals. The five models are not necessarily independent.

## Indicator definitions

- Season: June 1 inclusive to December 1 exclusive (June–November, 183 days).
- `rain_mm`: sum of daily precipitation after multiplying `pr` by 86,400; appropriate when `pr` is in kg m-2 s-1 (equivalent to mm/s for liquid water).
- `tmean_c`: mean over daily midpoints of tasmin and tasmax after Kelvin-to-Celsius conversion.
- `hot_days_30c`: spatial mean of pixel-level seasonal count of days when tasmax > 30°C.
- `heavy_rain_days_50mm`: spatial mean of pixel-level seasonal count of days with daily precipitation > 50 mm.
- Spatial summary: arithmetic mean of raster pixels intersecting the GAUL 2025 Uttar Pradesh geometry at nominal 27,830 m scale. This is not an area-weighted polygon average unless pixel area weighting is explicitly implemented; retain this limitation in the report.

## Interpretation rules

1. Preserve the original ACCESS-CM2 outputs for traceability and use them as a model-specific sensitivity case.
2. Use the five-model median as a central descriptive climate pathway only after all exports validate.
3. Do not describe model spread as a probability distribution.
4. Do not infer rice yields directly from climate projections without validated yield-response assumptions.
5. Historical model validation previously showed climate-plus-trend underperformed trend-only (MAE 177.76 vs 156.75 kg/ha). Report this honestly and keep the trend-only result as a benchmark.
6. Aggregate fertilizer consumption is all-agriculture, not rice-specific. India-wide IAM cereal-yield pathways are contextual benchmarks, not UP rice-yield projections.
