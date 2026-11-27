"""Export June-November climate indicators for five CMIP6 models and two SSPs.

Run in Google Colab after enabling Earth Engine for your Google Cloud project.
Exports ten CSV files to Google Drive folder UP_Rice_Climate_Multimodel.
No local project files are overwritten.
"""

import ee

# First run ee.Authenticate() in Colab if required.
ee.Authenticate()
ee.Initialize(project="YOUR_GOOGLE_CLOUD_PROJECT_ID")  # Replace this value.

MODELS = [
    "ACCESS-CM2",
    "ACCESS-ESM1-5",
    "MPI-ESM1-2-LR",
    "MRI-ESM2-0",
    "NorESM2-MM",
]
SCENARIOS = ["ssp245", "ssp585"]
START_YEAR = 2015
END_YEAR = 2100
DRIVE_FOLDER = "UP_Rice_Climate_Multimodel"

admin = ee.FeatureCollection("FAO/GAUL/2025/level1")
up = admin.filter(ee.Filter.eq("GAUL0_NAME", "India")).filter(
    ee.Filter.eq("GAUL1_NAME", "Uttar Pradesh")
)
if up.size().getInfo() != 1:
    raise RuntimeError("Expected exactly one Uttar Pradesh boundary feature.")
geometry = up.geometry()


def export_model_scenario(model, scenario):
    collection = (
        ee.ImageCollection("NASA/GDDP-CMIP6")
        .filter(ee.Filter.eq("model", model))
        .filter(ee.Filter.eq("scenario", scenario))
        .select(["pr", "tasmin", "tasmax"])
    )

    # Verify both endpoints have the expected daily coverage before exporting.
    for year in (START_YEAR, END_YEAR):
        count = collection.filterDate(
            ee.Date.fromYMD(year, 6, 1), ee.Date.fromYMD(year, 12, 1)
        ).size().getInfo()
        if count != 183:
            raise RuntimeError(
                f"{model}/{scenario}/{year}: expected 183 daily images, found {count}. "
                "Do not export this model/scenario until availability is resolved."
            )

    def summarize_year(y):
        year = ee.Number(y).toInt()
        daily = collection.filterDate(
            ee.Date.fromYMD(year, 6, 1), ee.Date.fromYMD(year, 12, 1)
        )

        def convert(img):
            rain = img.select("pr").multiply(86400).rename("rain_mm_day")
            tmin = img.select("tasmin").subtract(273.15).rename("tmin_c")
            tmax = img.select("tasmax").subtract(273.15).rename("tmax_c")
            tmean = tmin.add(tmax).divide(2).rename("tmean_c")
            return ee.Image.cat([
                rain, tmin, tmax, tmean,
                tmax.gt(30).rename("hot_day"),
                rain.gt(50).rename("heavy_rain_day"),
            ])

        daily = daily.map(convert)
        seasonal = ee.Image.cat([
            daily.select("rain_mm_day").sum().rename("rain_mm"),
            daily.select("tmean_c").mean().rename("tmean_c"),
            daily.select("hot_day").sum().rename("hot_days_30c"),
            daily.select("heavy_rain_day").sum().rename("heavy_rain_days_50mm"),
        ])

        stats = seasonal.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=geometry,
            scale=27830,
            bestEffort=False,
            maxPixels=1e8,
            tileScale=4,
        )
        return ee.Feature(None, stats).set({
            "year": year,
            "model": model,
            "scenario": scenario,
            "season": "June-November",
            "source": "NASA/GDDP-CMIP6",
        })

    features = ee.FeatureCollection(
        ee.List.sequence(START_YEAR, END_YEAR).map(summarize_year)
    )
    filename = f"UP_{model}_{scenario}_{START_YEAR}_{END_YEAR}"
    task = ee.batch.Export.table.toDrive(
        collection=features,
        description=filename,
        folder=DRIVE_FOLDER,
        fileNamePrefix=filename,
        fileFormat="CSV",
    )
    task.start()
    print(f"Started task: {filename} | task ID: {task.id}")


print("Boundary verified. Starting 10 export tasks; no local files will be changed.")
for model in MODELS:
    for scenario in SCENARIOS:
        export_model_scenario(model, scenario)

print(
    "All export tasks have been submitted. Open the Earth Engine Tasks tab / "
    "Google Drive to monitor completion before downloading the CSVs."
)
