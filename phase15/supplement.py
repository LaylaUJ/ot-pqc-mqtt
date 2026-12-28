"""Build a review-friendly flat summary from the validated CSV files."""
from pathlib import Path
import csv
def read(n):
    return list(csv.DictReader(Path(n+'.csv').open(encoding='utf-8-sig')))
out=[]
for m in read('matching'):
    def select(row):
        return (row['mode'],row['alg'])==(m['mode'],m['alg'])
    a=dict(workload='Network' if m['mode']=='link' else 'Broker',client='ECDSA P-256' if m['alg']=='ec' else 'ML-DSA-44',paired_windows=int(m['n']))
    for r in filter(select,read('summary')):
        name={'P':'warning','R':'random','Z':'no_rotation'}[r['policy']]
        for key in ('late','subscriber','scheduled','over50','ms','avg','peak'):
            if r[key]!='':a[name+'_'+{'late':'late_pct','subscriber':'subscriber_late_pct','scheduled':'scheduled_late_pct','over50':'above50_pct','ms':'rotation_ms','avg':'mean_occupancy','peak':'mean_peak'}[key]]=round(float(r[key]),5)
    for r in filter(select,read('primary')):
        prefix='warning_minus_random_'+{'late':'late_pp','ms':'duration_ms'}[r['endpoint']]
        for key in ('estimate','lo_adj','hi_adj'):
            a[prefix+'_'+key]=round(float(r[key]),5)
    for key in ('same_peak','strict','mean_abs_gap','mean_tv','strict_late','strict_ms','P_minus_Z','R_minus_Z'):
        a[{'same_peak':'pairs_same_peak','strict':'strict_pairs','strict_late':'strict_warning_minus_random_pp','strict_ms':'strict_warning_minus_random_ms','P_minus_Z':'warning_minus_no_rotation_pp','R_minus_Z':'random_minus_no_rotation_pp'}.get(key,key)]=round(float(m[key]),5) if m[key] else ''
    out.append(a)
with open('study-summary.csv','w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,out[0].keys());w.writeheader();w.writerows(out)
