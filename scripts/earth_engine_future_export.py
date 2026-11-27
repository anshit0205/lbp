# Run in Google Colab after Earth Engine project registration/authentication.
# This template exports future seasonal indicators for one model and one SSP.
# Confirm collection availability for the chosen model/scenario before running.
import ee

ee.Initialize(project="YOUR_GOOGLE_CLOUD_PROJECT_ID")

MODEL = "ACCESS-CM2"
SCENARIO = "ssp245"  # Use "ssp585" in a separate run; verify availability first.
START_YEAR = 2015
END_YEAR = 2100

admin = ee.FeatureCollection("FAO/GAUL/2025/level1")
up = admin.filter(ee.Filter.eq("GAUL0_NAME", "India")).filter(
    ee.Filter.eq("GAUL1_NAME", "Uttar Pradesh")
)
geometry = up.geometry()

collection = (
    ee.ImageCollection("NASA/GDDP-CMIP6")
    .filter(ee.Filter.eq("model", MODEL))
    .filter(ee.Filter.eq("scenario", SCENARIO))
    .select(["pr", "tasmin", "tasmax"])
)

def summarize_year(y):
    year = ee.Number(y).toInt()
    daily = collection.filterDate(
        ee.Date.fromYMD(year, 6, 1),
        ee.Date.fromYMD(year, 12, 1)
    )

    def convert(img):
        rain = img.select("pr").multiply(86400).rename("rain_mm_day")
        tmin = img.select("tasmin").subtract(273.15).rename("tmin_c")
        tmax = img.select("tasmax").subtract(273.15).rename("tmax_c")
        return ee.Image.cat([
            rain, tmin, tmax,
            tmax.gt(30).rename("hot_day"),
            rain.gt(50).rename("heavy_rain_day")
        ])

    daily = daily.map(convert)
    seasonal = ee.Image.cat([
        daily.select("rain_mm_day").sum().rename("rain_mm"),
        daily.select("tmin_c").mean().add(
            daily.select("tmax_c").mean()
        ).divide(2).rename("tmean_c"),
        daily.select("hot_day").sum().rename("hot_days_30c"),
        daily.select("heavy_rain_day").sum().rename("heavy_rain_days_50mm")
    ])

    stats = seasonal.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=geometry, scale=27830,
        bestEffort=True, maxPixels=1e8, tileScale=4
    )
    return ee.Feature(None, stats).set({
        "year": year, "model": MODEL, "scenario": SCENARIO
    })

# Quick guard: ensure images exist before scheduling a long export.
print("First-year image count:",
      collection.filterDate("2015-06-01", "2015-06-02").size().getInfo())
print("Boundary count:", up.size().getInfo())

features = ee.FeatureCollection(ee.List.sequence(START_YEAR, END_YEAR).map(summarize_year))
task = ee.batch.Export.table.toDrive(
    collection=features,
    description=f"UP_{MODEL}_{SCENARIO}_2015_2100",
    folder="UP_Rice_Climate",
    fileNamePrefix=f"UP_{MODEL}_{SCENARIO}_2015_2100",
    fileFormat="CSV"
)
task.start()
print("Started export:", task.id)
