"""Compare both ingredient-matched ointments across all four wound measurements."""
from pathlib import Path
import csv
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'code/scripts/261023_hq_hl_variance'))
from comparison import compare

SOURCE = ROOT / 'obsidian/99_Assets/source_audits/261029_reviewed_case_tables/all_comparisons.csv'
OUT = ROOT / 'results/final/261029_niknam_addon_review'

def rounding_half(text):
    return 0.5 * 10 ** (-len(text.split('.')[1])) if '.' in text else 0.5

def summary(mean, sem, n):
    return dict(mean=float(mean), sd=float(sem)*math.sqrt(n), n=n,
                mean_rounding_half=rounding_half(mean),
                sd_rounding_half=rounding_half(sem)*math.sqrt(n))

def main():
    with SOURCE.open(newline='') as f:
        data = [r for r in csv.DictReader(f) if r['study']=='Niknam2021']
    assert len(data)==8 and {r['before'] for r in data}=={'C5','P2.5'}
    rows = []
    for x in data:
        assert x['spread_type']=='SEM' and x['n_before']=='6' and x['n_after']=='6'
        a = summary(x['mean_before'],x['spread_before'],6)
        b = summary(x['mean_after'],x['spread_after'],6)
        result = compare(a,b,primary=False)
        # Existing CSV does not preserve all printed trailing zeros; do not report rounding bounds.
        for key in ('difference_rounding_min','difference_rounding_max',
                    'ratio_rounding_min','ratio_rounding_max'):
            result.pop(key)
        assert math.isclose(result['variance_ratio'],float(x['variance_ratio']),abs_tol=1e-6)
        rows.append({'before':x['before'],'after':x['after'],'endpoint':x['endpoint'],
                     'unit':x['unit'],'source_mean_before':x['mean_before'],
                     'source_sem_before':x['spread_before'],'source_mean_after':x['mean_after'],
                     'source_sem_after':x['spread_after'],'n_before':6,'n_after':6,
                     'source':'Niknam2021 Table 3',**result})
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'wound_8_comparisons.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    meta={'source':str(SOURCE.relative_to(ROOT)),'rows':8,
          'intervals':'unadjusted, exploratory; independent normal groups; sample SD=SEM sqrt(6)',
          'note':'time points are repeated observations on shared rat groups; topical concentrations equal, actual applied mass unreported'}
    (OUT/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    print('8 comparisons saved; no individual variance-ratio 95% CI excludes 1:',all(not r['ratio_individual_excludes_one'] for r in rows))

if __name__=='__main__':
    main()
