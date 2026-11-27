# Codebook

## Raw rice-yield file

| Variable | Type | Unit | Meaning | Use |
|---|---|---|---|---|
| `State` | string | — | State name; expected Uttar Pradesh | Geography check |
| `Year` | integer | year | Observation year | Merge key / time trend |
| `Area (Ha)` | numeric | hectares | Rice area as provided | Descriptive / consistency check |
| `Production (Tonnes)` | numeric | metric tonnes | Rice production as provided | Descriptive / consistency check |
| `Yield (Kg/ha)` | numeric | kg per hectare | Reported rice yield | Primary outcome |

## Raw climate export

| Variable | Type | Unit | Meaning | Notes |
|---|---|---|---|---|
| `year` | integer | year | Climate summary year | Merge key |
| `rain_mm` | numeric | mm per June–November season | Seasonal precipitation total | State spatial mean |
| `tmean_c` | numeric | °C | Seasonal mean temperature proxy | Mean of seasonal mean tasmin and tasmax |
| `hot_days_30c` | numeric | days | Average number of days with tasmax > 30°C | Spatial average; may be fractional |
| `heavy_rain_days_50mm` | numeric | days | Average number of days with precipitation > 50 mm/day | Spatial average; may be fractional |
| `model` | string | — | Climate model identifier | Current data: ACCESS-CM2 |
| `scenario` | string | — | Climate experiment label | Current data: historical |
| `system:index` | string/integer | — | Earth Engine export row index | Technical metadata; not a predictor |
| `.geo` | string/JSON | — | Earth Engine geometry field | Empty geometry in table export; not used |

## Processed merged file

All variables above are retained except technical climate metadata (`system:index`, `.geo`). Additional fields:
| Variable | Type | Unit | Meaning |
|---|---|---|---|
| `year` | integer | year | Common join year |
| `calculated_yield_kg_ha` | numeric | kg/ha | Production × 1000 / area |
| `yield_consistency_error_kg_ha` | numeric | kg/ha | Reported yield minus calculated yield |

## Model variables
- Outcome: `Yield (Kg/ha)`.
- Trend-only predictor: `year`.
- Climate predictors: `rain_mm`, `tmean_c`, `hot_days_30c`, `heavy_rain_days_50mm`.
- Not predictors: `Area (Ha)` and `Production (Tonnes)` in the primary climate response model, because they are mechanically related to yield and may leak outcome information.
