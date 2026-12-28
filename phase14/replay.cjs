const fs=require('node:fs'), assert=require('node:assert/strict'), Variant=require('./ablated.cjs')
let count=0,n=0
for(let l of fs.readFileSync('phase14.jsonl','utf8').split('\n').slice(0,-1)){
 let r=JSON.parse(l)
 if(!['predictive','calibration','reactive'].includes(r.cap))continue
 let ctl=new Variant(r.trace[0][0],r.size,r.prior,r.cap==='reactive'?'neither':'nobudget')
 let events=[...r.feedback.map(([t,i,v])=>[t,v]),...r.trace.filter(z=>z[2]==='stale').map(z=>[z[0]])]
 events.sort((a,b)=>a[0]-b[0])
 for(let [t,v] of events){
  if(v===undefined)ctl.check(t)
  else ctl.sample(t,v)
 }
 assert.deepEqual(ctl.trace,r.trace)
 count++;n+=r.feedback.length
}
console.log(count,'adaptive traces reproduced from',n,'feedback samples and recorded stale checks')
