from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / 'outputs' / 'tables' / 'annual_extended_agriculture_scenarios.csv'
OUT = ROOT / 'outputs' / 'figures' / 'extended_agriculture_yield_scenarios.png'
OUT.parent.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(IN)
fig, ax = plt.subplots(figsize=(11, 6.5))
for scenario, group in df.groupby('scenario'):
    group = group.sort_values('year')
    label = 'SSP2-4.5' if scenario == 'ssp245' else 'SSP5-8.5'
    ax.plot(group['year'], group['climate_model_yield_kg_ha'], linestyle='--', linewidth=1.7,
            label=f'{label}: climate-only')
    ax.plot(group['year'], group['extended_yield_kg_ha'], linewidth=2.1,
            label=f'{label}: climate + agriculture assumptions')
ax.set_title('Exploratory Rice-Yield Scenarios with Agricultural Development Assumptions')
ax.set_xlabel('Year')
ax.set_ylabel('Conditional yield (kg/ha)')
ax.grid(True, alpha=0.25)
ax.legend(frameon=False, ncol=2)
fig.text(0.01, 0.01, 'Illustrative technology/fertilizer/NUE assumptions; not validated forecasts or statistical confidence intervals.', fontsize=8)
fig.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig(OUT, dpi=220, bbox_inches='tight')
plt.close(fig)
print(f'Saved {OUT}')
