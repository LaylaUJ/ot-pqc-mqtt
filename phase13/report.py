from pathlib import Path
import csv,html
def read(f):return list(csv.DictReader(open(f+'.csv')))
A,S,C,R=map(read,('confirmatory','summary','contrasts','trials'))
def table(head,rows):
 return '<div><table><thead><tr>'+''.join('<th>'+z+'</th>' for z in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(t)+'</td>' for t in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def val(r,k):return float(r[k])
def f(r,k):return f'{val(r,k):.2f}'
def tot(k):return sum(int(r[k]) for r in R)
def tag(r):return [names[r['mode']],names[r['alg']]]
names={'broker':'Broker','link':'Network','ec':'ECDSA','ml-dsa-44':'ML-DSA','predictive':'Prediction','random':'Randomized','reactive':'Reactive','1':'Fixed 1','2':'Fixed 2','scheduled':'Scheduled >10 ms','late':'Publish >10 ms','ms':'Rotation (ms)','over50':'Publish >50 ms'}
def txt(file):
 return ''.join('<p>'+html.escape(t)+'</p>' for t in Path(file+'.txt').read_text(encoding='utf-8-sig').splitlines() if t)
def iv(r,k):return f(r,'low'+k)+' to '+f(r,'high'+k)
def sub(k):return [r for r in C if r['subset']==k and r['comparator']=='random']
def match(k):
 return table('Stress|Profile|Pairs|Mean gap|Late Δ (pp)|Scheduled Δ (pp)|Rotation Δ (ms)',[tag(r)+[r['n'],round(val(r,'mean_gap'),3)]+[f(r,v) for v in ('late','scheduled','ms')] for r in sub(k)])
def chart():
 l=[x for x in A if x['endpoint']!='ms']
 bound=max(abs(val(x,k)) for x in l for k in ('low_adj','high_adj'))
 out=['<svg viewBox="0 0 940 435" width="100%" role="img" aria-label="Multiplicity-adjusted intervals for late-message share differences">']
 def at(x):return 620+x*275/bound
 for j in [-1,-.5,0,.5,1]:
  x=at(j*bound)
  out.append(f'<path d="M{x} 5V397" stroke="{("#516275" if j==0 else "#d6e2e4")}"/><text x="{x}" y="425" text-anchor="middle">{j*bound:+.1f}</text>')
 for i,r in enumerate(l):
  x,y,z=[at(val(r,k))for k in ('low_adj','estimate','high_adj')]
  u=20+i*32
  color={'lower':'#00655f','higher':'#a4410c','uncertain':'#566071'}[r['decision']]
  out.append(f'<text x="0" y="{u+4}">{" / ".join(tag(r))}</text><text x="156" y="{u+4}">{names[r["endpoint"]]}</text><path d="M{x} {u}H{z}" stroke="{color}" stroke-width="2"/><circle cx="{y}" cy="{u}" r="5" fill="{color}"/>')
 return ''.join(out)+'</svg>'
doc=f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Phase 13 held-out validation</title>
<style>body{{max-width:1020px;margin:36px auto;padding:0 18px;color:#19384b;font:16px/1.5 system-ui}}small,h2{{color:#006f70}}h1{{line-height:1.1;font-size:36px}}section{{padding:4px 21px;background:#ebf5f4;border-left:4px solid teal}}h2{{margin-top:34px}}div{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}}td,th{{text-align:right;padding:7px;border-bottom:1px solid #dae5ea;font-variant-numeric:tabular-nums}}th{{background:#163b52;color:white}}td:nth-child(-n+3),th:nth-child(-n+3){{text-align:left}}tr:nth-child(even){{background:#f2f6f9}}svg{{font:13px system-ui;fill:#19384b}}@media print{{table{{font-size:10px}}td,th{{padding:4px}}svg,tr{{break-inside:avoid}}h2,h3{{break-after:avoid}}}}</style>
<small>PHASE 13 &nbsp; / &nbsp; MOSQUITTO 2.1.4 &nbsp; / &nbsp; 28 DECEMBER 2026</small>
<h1>Predictive admission on previously unused workloads</h1>
<p>800 scored trials · 76,800 activations · {tot('messages'):,} monitored publications · 96 clients per rotation</p>
<section>{txt('results')}</section>
<h2>Predictive minus randomized control</h2>
<p>Negative values favor prediction. Each dot shows a difference in percentage points. Lines give Bonferroni-adjusted bootstrap intervals. A reduction in the share exceeding 10 ms can coexist with more delays over 50 ms.</p>
{chart()}
{table('Stress|Client|Endpoint|Difference|95% interval|Adjusted interval|Direction',[tag(r)+[names[r['endpoint']],f(r,'estimate'),iv(r,'95'),iv(r,'_adj'),r['decision']] for r in A])}
<p>Only rotation duration uses milliseconds. Other differences are percentage points. All 16 contrasts were specified before collection. The two-sided 99.6875% intervals aim for 95% familywise coverage. The estimate is descriptive when the adjusted interval includes zero. A zero-width interval from no events cannot establish safety.</p>
<h2>Five policies</h2>
{table('Stress|Client|Policy|Late %|Scheduled %|Over 50 ms %|Rotation ms|In flight|P95 ms',[tag(r)+[names[r['policy']]]+[f(r,k) for k in ['late','scheduled','over50','ms','avg','p95']] for r in S])}
<p>Each row represents 40 windows and 4,000 primary messages. Late means more than 10 ms after actual publish. Scheduled includes release jitter. The 50 ms measure starts at publication. Both timing definitions end at the later of subscriber receipt and publisher acknowledgement. P95 is the mean of within-trial percentiles.</p>
{txt('benchmarks')}
<h2>Concurrency and order checks</h2>
{txt('matching')}
<h3>All paired windows</h3>{match('all')}
<h3>Absolute concurrency gap at most 0.15</h3>{match('matched')}
<h3>Absolute concurrency gap at most 0.05</h3>{match('strict')}
<h3>Prediction earlier than randomized</h3>{match('Pfirst')}
<h3>Randomized earlier than prediction</h3>{match('Rfirst')}
<p>These checks are descriptive. Subset selection on achieved concurrency may bias results. Randomized control targets a separate predictive calibration and may miss the mean occupancy of the scored predictive run. The randomized policy can use one or two slots while predictive and reactive policies can use one to four.</p>
<h2>Verification and interpretation</h2>
{txt('discussion')}
<p>Each of two waves contained 20 distinct windows per stress family. Each of ten balanced sequences occurred twice per group. Every policy occupied every position four times and immediately followed every other policy four times. The protocol excluded 160 calibration trials and eight warm-ups. We resampled whole paired windows within wave 100,000 times for the primary analysis.</p>
<p>The broker received {tot('received'):,} background messages from {tot('sent'):,} sent and {tot('planned'):,} planned. The peak proxy dispatch slip was {max(val(r,'slip') for r in R):.2f} ms. Late bursts catch up, so matching counts cannot ensure equal arrival times. Pre-issued client credentials were verified during full TLS 1.3 reconnections. ECDSA P-256 and ML-DSA-44 clients shared an ECDSA issuer, server and X25519 key exchange.</p>
<p>We used 80 distinct cycles from <a href="https://doi.org/10.24432/C5CW21">UCI hydraulic systems</a> by Helwig, Pignanelli and Schütze, licensed under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. PS1–PS6 form 24-byte MQTT QoS 1 payloads at nominal 100 Hz. Each new schedule contains four to eight synthetic shocks. The same laptop hosted all processes. This validation cannot establish field safety or independent hardware replication.</p></html>"""
Path('Phase13.html').write_text(doc,encoding='utf8')
