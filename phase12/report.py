from pathlib import Path
import csv,json,html
def read(n):
 with open(n+'.csv') as f:return list(csv.DictReader(f))
S,C,R=map(read,['summary','contrasts','trials'])
names={'broker':'Broker','link':'Network','ec':'ECDSA','ml-dsa-44':'ML-DSA','2':'Fixed 2','predictive':'Predictive','reactive':'Reactive','random':'Random','1':'Fixed 1'}
def label(r):return [names[r[k]] for k in ('mode','alg',('policy' if 'policy' in r else 'comparator'))]
def num(r,k):return float(r[k])
def ci(r,k):
 d=1 if k=='ms' else 2
 return f"{num(r,k):+.{d}f} [{num(r,k+'_lo'):+.{d}f}, {num(r,k+'_hi'):+.{d}f}]"
def table(head,body):
 return '<div><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in body)+'</tbody></table></div>'
def total(k):return sum(int(r[k]) for r in R)
def sub(tag):return [r for r in C if r['subset']==tag]
def graph():
 parts=['<svg role="img" aria-label="Paired differences and 95 percent intervals for late shares and rotation duration" viewBox="0 0 940 326" width="100%">']
 for k,mid,unit in [('late',383,'Late share (pp)'),('ms',760,'Rotation time (ms)')]:
  bound=max(abs(num(r,k+end)) for r in A for end in ['_lo','_hi'])
  scale=145/bound
  parts.append(f'<text x="{mid}" y="15" text-anchor="middle">{unit}</text>')
  for j in [-1,0,1]:
   x=mid+145*j
   parts.append(f'<path d="M{x} 30v263" stroke="{("#557389" if j==0 else "#e2e9ee")}"/><text x="{x}" y="316" text-anchor="middle">{bound*j:+.1f}</text>')
  for i,r in enumerate(A):
   y=i*32+50
   if k=='late':parts.append(f'<text x="2" y="{y+4}">{" · ".join(tag(r)+[r["policy"]])}</text>')
   l,c,h=[mid+num(r,k+e)*scale for e in ['_lo','','_hi']]
   color='#006f70' if i%2==0 else '#b45120'
   parts.append(f'<path d="M{l} {y}H{h}" stroke="{color}" stroke-width="2"/><circle cx="{c}" cy="{y}" r="5" fill="{color}"/>')
 return ''.join(parts)+'</svg>'
A=[dict(r,policy=('P first' if r['subset']=='PR' else 'R first')) for r in C if r['subset'] in ('PR','RP')]
P=read('pairs')
def tag(r):return [names[r[k]] for k in ('mode','alg')]
def pairs(sel):
 return table('Stress|Client|Windows|Late share (pp)|Rotation (ms)|Mean in-flight Δ',[tag(r)+[r['n'],ci(r,'late'),ci(r,'ms'),f"{num(r,'avg'):+.3f}"] for r in sub(sel)])
def matches():
 rows=[]
 for a in sub('all'):
  g=[num(r,'gap') for r in P if tag(r)==tag(a)]
  rows.append(tag(a)+[f'{sum(g)/len(g):.3f}',f'{max(g):.3f}',sum(v<=.15 for v in g),sum(v<=.05 for v in g)])
 return table('Stress|Client|Mean absolute gap|Largest gap|≤0.15 of 48|≤0.05 of 48',rows)
summary=table('Stress|Client|Policy|Late / 4,800|Late %|Rotation ms|In flight|P95 ms',[label(r)+[r['late_count']]+[f'{num(r,k):.2f}' for k in ('late','ms','avg','p95')] for r in S])
sens=table('Stress|Client|First 50|Full run|Scheduled|Over 20 ms|Over 50 ms',[tag(r)+[f'{num(r,k):+.2f}' for k in ('first50','full','scheduled','over20','over50')] for r in sub('all')])
wave=table('Stress|Client|Wave 1 (pp)|Wave 2 (pp)|Wave 1 (ms)|Wave 2 (ms)',[tag(r)+[f'{num(z,k):+.2f}' for k in ['late','ms'] for z in [r,s]] for r,s in zip(sub('wave1'),sub('wave2'))])
doc=f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Phase 12 | Counterbalanced certificate activation</title>
<style>body{{max-width:1000px;margin:34px auto;padding:0 18px;color:#19384b;font:16px/1.52 system-ui}}small,h2{{color:#006f70}}h1{{line-height:1.13;max-width:800px;font-size:36px}}section{{padding:15px 21px;background:#ebf5f4;border-left:4px solid teal}}h2{{margin-top:36px}}div{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}}td,th{{text-align:right;padding:7px;border-bottom:1px solid #dae5ea;font-variant-numeric:tabular-nums}}th{{background:#163b52;color:white}}td:nth-child(-n+2),th:nth-child(-n+2){{text-align:left}}tr:nth-child(even){{background:#f2f6f9}}svg{{font:13px system-ui;fill:#19384b}}@media print{{table{{font-size:10px}}td,th{{padding:4px}}svg,table,tr{{break-inside:avoid}}h2,h3{{break-after:avoid}}}}</style>
<small>PHASE 12 &nbsp; / &nbsp; MOSQUITTO 2.1.4 &nbsp; / &nbsp; 28 DECEMBER 2026</small>
<h1>Does predictive admission outperform randomized control when each runs first?</h1>
<p>384 scored trials · 36,864 certificate activations · {total('messages'):,} monitored messages · 96 clients per rotation</p>
<section>{Path('interpretation.txt').read_text(encoding='utf-8-sig')}</section>
<h2>Primary comparison across both orders</h2>
<p>Each estimate is predictive minus randomized. Negative values favor prediction for lateness and rotation time. The paired 95% intervals resample whole windows. The preselected criterion for a joint win requires both upper limits below zero in the same setting. The in-flight column shows the signed difference in time-weighted concurrency.</p>
{pairs('all')}
<h3>Observed performance</h3>{summary}
<p>Each policy contributes 48 runs per row. A message is late if more than 10 ms elapse from actual publish until both subscriber receipt and publisher acknowledgement. We scored the first 100 messages, including those after fast rotations. P95 is the mean of within-run 95th percentiles. Rotation spans first launch to last accepted MQTT connection.</p>
<h2>What happens when the order reverses?</h2>
<p>Each workload starts with a separate predictive calibration, excluded from scoring. Half of each wave then runs <b>P → R → R → P</b> and half <b>R → P → P → R</b>, with a 100 ms pause after each run. Every window contributes both orders. Each policy occupies every period equally often within a wave. This removes the fixed order of Phase 11. Carryover, host drift and other time effects can remain.</p>
<p>P denotes prediction and R denotes randomized control. Both rows in each pair of dots show predictive minus randomized. Left of zero favors prediction.</p>
{graph()}
<h3>Order contrast</h3>{pairs('order_difference')}
<p>We subtract the R-first estimate from the P-first estimate within each window. An interval spanning zero cannot rule out an order effect. A negative value means prediction looked more favorable when it ran first.</p>
<h3>Only the first two scored periods</h3>{pairs('first_pair')}
<p>This check uses one pair per window, balanced between starting sequences, before the second pair can be affected by the first.</p>
<h2>Did calibration match concurrency?</h2>
<p>Predictive control chooses limits from one to four using telemetry delay, variation and positive changes. The randomized control uses the separate calibration average as its target. It draws limits of one or two with independent seeds for each run, correcting accumulated occupancy error without using telemetry latency. It is an experimental comparator with prior workload information.</p>
{matches()}
<p>Absolute gaps compare summed activation time divided by rotation duration, separately for each order. Equal means do not imply equal peaks or timing. The two randomized trials target calibration, never a scored result.</p>
<h3>Only windows where both gaps were at most 0.15</h3>{pairs('matched')}
<h3>Only windows where both gaps were at most 0.05</h3>{pairs('strict')}
<p>Filtering on achieved concurrency can introduce selection bias. Sparse subsets have unstable intervals and empty subsets are omitted. All 24 windows per setting remain in the primary analysis.</p>
<h2>Sensitivity checks</h2>
<h3>Repeatability</h3>{wave}
<h3>Other delay definitions</h3>{sens}
<p>All entries are differences in percentage points. First 50 uses half the primary window. Full run continues through the rotation and drain with at least 100 samples. Scheduled includes release jitter. The 20 and 50 ms columns use the first 100 messages.</p>
<h3>Only windows with maximum proxy dispatch slip at most 5 ms in all four trials</h3>{pairs('slip5')}
<p>The maximum measured slip was {max(num(r,'slip') for r in R):.2f} ms. Timing filters can remove demanding workloads.</p>
<h2>Experimental scope</h2>
<p>Each of 48 new severe schedules included five to eight shocks. Broker stress added 3–6.5 ms per connection and 0.16–0.41 ms per incoming publication during bursts. Network stress imposed 2.5–6 Mbps per direction and 3–9 ms one-way delay with lighter broker work. These are synthetic mixed stressors. Of {total('planned'):,} planned background messages, publishers sent {total('sent'):,} and Mosquitto recorded {total('received'):,}. Catch-up sends can compress arrival timing.</p>
<p>The same Windows laptop hosted Eclipse Mosquitto, an instrumentation and workload plugin, a shared link proxy and MQTT 3.1.1 clients using TLS 1.3. Only activation of pre-issued ECDSA P-256 or ML-DSA-44 client certificates was timed. The server and issuer used ECDSA, with X25519 key exchange. The broker verified client credentials. The harness checked serials, identities, key types and delivered payloads.</p>
<p>The 100 Hz PS1–PS6 values come from Helwig, Pignanelli and Schütze, <a href="https://doi.org/10.24432/C5CW21">UCI hydraulic systems</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Phase 12 starts 180 samples later in the same cycles than Phase 11. The longest Phase 11 stream used 144 samples. Cutoffs are exploratory and do not establish OT safety.</p>
<p>Each setting has 24 paired windows, shared between client types. The two orders are averaged within each window before 10,000 percentile bootstrap draws stratified by wave and starting sequence. Each primary stratum has six windows. Intervals are exploratory with no multiplicity correction. Repeated windows and one machine limit generalization.</p></html>"""
Path('Phase12.html').write_text(doc,encoding='utf8')

