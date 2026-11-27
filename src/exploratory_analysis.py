from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/historical_merged.csv"
FIG = ROOT / "outputs/figures"
TAB = ROOT / "outputs/tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA).sort_values("Year")
sns.set_theme(style="whitegrid")

# Yield trend
fig, ax = plt.subplots(figsize=(10, 5))
sns.lineplot(data=df, x="Year", y="Yield (Kg/ha)", marker="o", ax=ax)
ax.set_title("Uttar Pradesh Rice Yield (Historical Climate Overlap)")
ax.set_ylabel("Yield (kg/ha)")
fig.tight_layout()
fig.savefig(FIG / "yield_trend.png", dpi=180)
plt.close(fig)

# Climate indicator trends
climate_vars = [
    ("rain_mm", "Seasonal precipitation (mm)"),
    ("tmean_c", "Mean temperature (°C)"),
    ("hot_days_30c", "Mean hot days (>30°C)"),
    ("heavy_rain_days_50mm", "Mean heavy-rain days (>50 mm/day)")
]
for col, label in climate_vars:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.lineplot(data=df, x="Year", y=col, marker="o", ax=ax)
    ax.set_title(f"{label}: ACCESS-CM2 historical")
    ax.set_ylabel(label)
    fig.tight_layout()
    fig.savefig(FIG / f"trend_{col}.png", dpi=180)
    plt.close(fig)

corr_cols = ["Yield (Kg/ha)", "rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]
df[corr_cols].corr().to_csv(TAB / "correlation_matrix.csv")
df.select_dtypes(include="number").describe().to_csv(TAB / "descriptive_statistics.csv")

fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(df[corr_cols].corr(), annot=True, fmt=".2f", cmap="vlag", center=0, ax=ax)
ax.set_title("Historical correlations (descriptive, not causal)")
fig.tight_layout()
fig.savefig(FIG / "correlation_heatmap.png", dpi=180)
plt.close(fig)

print("EDA complete. Figures:", FIG)
