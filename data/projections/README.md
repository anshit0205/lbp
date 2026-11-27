# Future projections input directory

This directory is intentionally empty at project creation. Do not create synthetic future data to fill it.

Place only successfully exported and validated future climate CSVs here, for example:
- `UP_ACCESS-CM2_ssp245_2015_2100.csv`
- `UP_ACCESS-CM2_ssp585_2015_2100.csv`

Before modelling, verify:
- expected year coverage and no duplicate `(model, scenario, year)` keys;
- numeric non-missing climate indicators;
- scenario and model metadata match the filename;
- values are plausible and use the same seasonal window and units as historical data.
