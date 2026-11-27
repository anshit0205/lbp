"""Rebuild derived agriculture-evidence tables and figures from curated project data.
Run from repository root: python src/integrate_agriculture_evidence.py
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT_TABLE = ROOT / 'outputs' / 'tables' / 'agriculture_evidence'
OUT_FIG = ROOT / 'outputs' / 'figures' / 'agriculture_evidence'
OUT_TABLE.mkdir(parents=True, exist_ok=True)
OUT_FIG.mkdir(parents=True, exist_ok=True)

fert = pd.read_csv(ROOT / 'data' / 'raw' / 'agriculture' / 'up_fertilizer_per_hectare.csv')
total = pd.read_csv(ROOT / 'data' / 'raw' / 'agriculture' / 'up_fertilizer_total_consumption_2022_2025.csv')
ssp = pd.read_csv(ROOT / 'data' / 'external' / 'ssp' / 'india_ssp_cereal_yield_long.csv')
valid = fert.dropna(subset=['fertilizer_consumption_kg_per_ha']).copy()

# Summary values are descriptive only; the fertilizer series is all-crop, not rice-specific.
first, last = valid.iloc[0], valid.iloc[-1]
fert_summary = {
    'state': 'Uttar Pradesh',
    'first_year': str(first['agricultural_year']),
    'first_value_kg_ha': float(first['fertilizer_consumption_kg_per_ha']),
    'last_verified_year': str(last['agricultural_year']),
    'last_verified_value_kg_ha': float(last['fertilizer_consumption_kg_per_ha']),
    'percent_change': float(100 * (last['fertilizer_consumption_kg_per_ha'] / first['fertilizer_consumption_kg_per_ha'] - 1)),
    'missing_years': fert.loc[fert['fertilizer_consumption_kg_per_ha'].isna(), 'agricultural_year'].astype(str).tolist(),
    'caution': 'Aggregate all-crop fertilizer use per hectare; not rice-specific or causal evidence.'
}
(OUT_TABLE / 'fertilizer_per_hectare_summary.json').write_text(json.dumps(fert_summary, indent=2), encoding='utf-8')

summaries=[]
for (model, scenario), group in ssp.groupby(['model', 'scenario']):
    group=group.sort_values('year')
    a,b=group.iloc[0],group.iloc[-1]
    summaries.append({
        'model': model, 'scenario': scenario, 'region': group['region'].iloc[0],
        'variable': group['source_variable'].iloc[0], 'unit': group['unit'].iloc[0],
        'first_year': int(a['year']), 'first_value': float(a['value']),
        'last_year': int(b['year']), 'last_value': float(b['value']),
        'absolute_change': float(b['value']-a['value']),
        'percent_change': float(100*(b['value']/a['value']-1)),
        'n_observed_years': int(group['year'].nunique()),
        'interpretation': 'India aggregate cereal yield proxy only; not UP rice yield.'
    })
pd.DataFrame(summaries).to_csv(OUT_TABLE / 'india_ssp_cereal_yield_summary.csv', index=False)

report = {
    'fertilizer_per_hectare': {
        'rows': int(len(fert)), 'observed_values': int(valid.shape[0]),
        'missing_values': int(fert['fertilizer_consumption_kg_per_ha'].isna().sum()),
        'missing_years': fert.loc[fert['fertilizer_consumption_kg_per_ha'].isna(), 'agricultural_year'].astype(str).tolist(),
        'year_label_correction': '170.1 kg/ha assigned to 2018-19; 2019-20 left missing.',
        'flag': 'Verify the sharp 2012-13 to 2013-14 change against the original table before modelling.'
    },
    'fertilizer_total_consumption': {'rows': int(len(total)), 'years': total['financial_year'].astype(str).tolist(), 'unit': 'thousand tonnes', 'separate_from_per_hectare': True},
    'ssp_cereal_yield': {'rows': int(len(ssp)), 'series': int(ssp.groupby(['model','scenario']).ngroups), 'regions': sorted(ssp['region'].unique().tolist()), 'variables': sorted(ssp['source_variable'].unique().tolist()), 'warning': 'India aggregate cereal yield, not rice-specific; prerelease explorer output should be independently verified before publication.'},
    'policy': 'No imputation of missing fertilizer observations; do not convert cereal yield to rice yield without an explicit validated transfer model.'
}
(OUT_TABLE / 'evidence_validation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')

plt.figure(figsize=(10,5.5))
plt.plot(valid['agricultural_year'], valid['fertilizer_consumption_kg_per_ha'], marker='o', linewidth=1.8)
plt.xticks(range(0,len(valid),3), valid['agricultural_year'].iloc[::3], rotation=45, ha='right')
plt.ylabel('Fertilizer consumption (kg/ha)'); plt.xlabel('Agricultural year')
plt.title('Uttar Pradesh: reported all-crop fertilizer consumption per hectare')
plt.grid(True, alpha=.25); plt.tight_layout()
plt.savefig(OUT_FIG/'up_fertilizer_per_hectare.png', dpi=180); plt.close()

plt.figure(figsize=(10,5.5))
for (model,scenario),group in ssp.groupby(['model','scenario']):
    group=group.sort_values('year')
    plt.plot(group['year'], 100*group['value']/group['value'].iloc[0], marker='o', markersize=2.5, label=f'{model} | {scenario}')
plt.axhline(100, linewidth=.8); plt.ylabel('Cereal yield index (first year = 100)'); plt.xlabel('Year')
plt.title('India IAM cereal-yield pathways (proxy, not rice-specific)')
plt.legend(fontsize=7); plt.grid(True, alpha=.25); plt.tight_layout()
plt.savefig(OUT_FIG/'india_ssp_cereal_yield_index.png', dpi=180); plt.close()
print('Agriculture evidence outputs rebuilt.')
print(f'Fertilizer per-hectare observed values: {len(valid)}; missing years: {fert_summary["missing_years"]}')
print(f'SSP cereal-yield pathways: {len(summaries)}')
