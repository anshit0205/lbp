
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs/tables"
FIGURES = ROOT / "outputs/figures"
FIGURES.mkdir(parents=True, exist_ok=True)

annual = pd.read_csv(
    TABLES / "annual_yield_scenario_projections.csv"
)
decadal = pd.read_csv(
    TABLES / "decadal_yield_scenario_summary.csv"
)

sns.set_theme(style="whitegrid")

# 1. Future temperature pathways
fig, ax = plt.subplots(figsize=(10, 5))
sns.lineplot(
    data=annual, x="year", y="tmean_c",
    hue="scenario", ax=ax
)
ax.set(title="Projected Rice-Season Mean Temperature",
       xlabel="Year", ylabel="Temperature (°C)")
fig.tight_layout()
fig.savefig(FIGURES / "future_temperature_scenarios.png", dpi=200)
plt.close(fig)

# 2. Conditional yield trajectories
fig, ax = plt.subplots(figsize=(10, 5))
sns.lineplot(
    data=annual, x="year", y="climate_model_yield_kg_ha",
    hue="scenario", ax=ax
)
ax.set(title="Conditional Climate-Informed Rice Yield Scenarios",
       xlabel="Year", ylabel="Yield (kg/ha)")
fig.tight_layout()
fig.savefig(FIGURES / "conditional_yield_scenarios.png", dpi=200)
plt.close(fig)

# 3. Decadal comparison
long = decadal.melt(
    id_vars=["scenario", "period"],
    value_vars=[
        "mean_trend_only_yield_kg_ha",
        "mean_climate_model_yield_kg_ha"
    ],
    var_name="model",
    value_name="yield_kg_ha"
)
long["model"] = long["model"].map({
    "mean_trend_only_yield_kg_ha": "Trend-only baseline",
    "mean_climate_model_yield_kg_ha": "Climate-informed model"
})

fig, ax = plt.subplots(figsize=(11, 6))
sns.barplot(
    data=long, x="period", y="yield_kg_ha",
    hue="model", errorbar=None, ax=ax
)
ax.set(title="Decadal Conditional Yield Comparison",
       xlabel="Future period", ylabel="Mean yield (kg/ha)")
fig.tight_layout()
fig.savefig(FIGURES / "decadal_yield_comparison.png", dpi=200)
plt.close(fig)

print("Saved figures to:", FIGURES)
