import csv,html
from pathlib import Path
def read(n):return list(csv.DictReader(open(n+'.csv')))
def txt(n):return ''.join('<p>'+html.escape(z)+'</p>' for z in Path(n+'.txt').read_text(encoding='utf-8-sig').splitlines())
def num(r,k,d=2):return f'{float(r[k]):.{d}f}'
def table(h,g):
 return '<div><table><thead><tr>'+''.join('<th>'+s+'</th>'for s in h.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(s)+'</td>'for s in row)+'</tr>' for row in g)+'</tbody></table></div>'
def bounds(r,t):return num(r,'low'+t)+' to '+num(r,'high'+t)
s,p,c=map(read,['summary','primary','contrasts'])
def arm(r):return 'Network' if r['mode']=='link' else 'Broker'
def code(r):return 'ABCD'[int(r['code'])%4]
def row(r):return [arm(r),code(r),'Fixed 2' if r['policy']=='2' else 'Predictive']+[num(r,k)for k in ['ms','late','scheduled','over20','over50','p95','avg']]
def sizes(i):
 v=[r for r in s if code(r)==i]
 def mean(k):return round(sum(float(r[k])for r in v)/len(v))
 return [i,mean('out_bytes'),mean('in_bytes'),mean('bytes')]
doc=f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Phase 14 | Four cryptographic profiles</title>
<style>body{{max-width:1080px;margin:36px auto;padding:0 18px;color:#19384b;font:16px/1.5 system-ui}}small,h2{{color:#006f70}}h1{{line-height:1.1;font-size:36px}}section{{padding:4px 21px;background:#ebf5f4;border-left:4px solid teal}}h2{{margin-top:34px}}div{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}}td,th{{text-align:right;padding:7px;border-bottom:1px solid #dae5ea;font-variant-numeric:tabular-nums}}th{{background:#163b52;color:white}}td:nth-child(-n+3),th:nth-child(-n+3){{text-align:left}}tr:nth-child(even){{background:#f2f6f9}}img{{max-width:98%;display:block;margin:1em auto}}@media print{{table{{font-size:10px}}td,th{{padding:4px}}tr{{break-inside:avoid}}h2,h3{{break-after:avoid}}}}</style>
<small>PHASE 14 &nbsp; / &nbsp; ECLIPSE MOSQUITTO 2.1.4 &nbsp; / &nbsp; 28 DECEMBER 2026</small>
<h1>What changes when a fleet adopts post-quantum client signatures or hybrid key exchange?</h1>
<section>{txt('fixed')}{txt('primarytext')}</section>
<h2>Cryptographic profiles</h2>
{table('ID|Client signature|TLS 1.3 group|Migration step',[['A','ECDSA P-256','X25519','Classical baseline'],['B','ECDSA P-256','X25519MLKEM768','Hybrid exchange'],['C','ML-DSA-44','X25519','Client authentication'],['D','ML-DSA-44','X25519MLKEM768','Both changes']])}
{txt('verification')}
<p>The issuer and broker used ECDSA throughout. Persistent background and monitored MQTT connections retained profile A. Only the 96 rotating clients varied. These are partial migration configurations.</p>
<h2>Measured outcomes</h2>
{table('Stress|ID|Admission|Rotation ms|Late %|Scheduled %|>20 ms %|>50 ms %|P95 ms|In flight',[row(r)for r in s])}
<p>Each row covers 32 rotations. Late means over 10 ms from actual publication until both subscriber receipt and publisher acknowledgement. Scheduled counts from nominal release. The other cutoffs and average within-run P95 use post-publication delay. The primary window includes 100 messages per run.</p>
<h2>Primary effects under fixed two</h2>
{table('Stress|Effect|Outcome|Change|95% interval|Adjusted interval|Direction',[[arm(r),r['contrast'],'Rotation ms' if r['endpoint']=='ms' else 'Late share (pp)',num(r,'estimate'),bounds(r,'95'),bounds(r,'_adj'),r['decision']] for r in p])}
<p>Changes are in milliseconds or percentage points. Signature averages C−A and D−B. Exchange averages B−A and D−C. Interaction is (D−C)−(B−A). Positive values mean longer rotations or more late messages. The twelve primary contrasts use 100,000 paired resamples within wave. Two-sided 99.583% individual intervals target 95% familywise coverage by Bonferroni adjustment. An inconclusive result does not show equivalence.</p>
<h2>Client socket bytes at connection acknowledgement</h2>
{table('ID|Written|Read|Total',[sizes(i)for i in 'ABCD'])}
{txt('bytes')}
<h2>Predictive minus fixed two</h2>
{table('Stress|ID|Rotation Δ (ms)|Late Δ (pp)|Scheduled Δ (pp)|>50 ms Δ (pp)',[[arm(r),r['contrast']]+[num(r,k)for k in ['ms','late','scheduled','over50']]for r in c if r['policy']=='predictive_minus_2'])}
{txt('policy')}
<h2>Scope and limitations</h2>
{txt('interpret')}{txt('slip')}
<p>Workload windows are new draws from the earlier stress generator on the same Windows laptop. Broker and network conditions are emulated. Timings cover only activation of pre-issued credentials. The UCI <a href="https://doi.org/10.24432/C5CW21">hydraulic systems</a> pressure extract by Helwig, Pignanelli and Schütze (2015) was adapted under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. No cutoff is a plant safety limit.</p></html>"""
Path('Phase14.html').write_text(doc,encoding='utf8')
