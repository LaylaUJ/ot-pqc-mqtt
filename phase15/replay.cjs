const fs=require('node:fs'),assert=require('node:assert/strict'),Budget=require('./budget.cjs')
let samples=0,traces=0
for(const line of fs.readFileSync('phase15.jsonl','utf8').trim().split('\n')){
 const r=JSON.parse(line)
 if(!r.block || !r.cap)continue
 const ctl=new Budget(r.grid[0][0],96,r.prior,r.cap,r.randomSeed11)
 for(const [t,i,v] of r.feedback){
   let q=r.rows[i]
   assert.equal(Math.max(q.recv,q.ack)-q.start,v)
   ctl.sample(t,v);samples++
 }
 ctl.advance(ctl.origin+800)
 assert.deepEqual(ctl.grid.map(([t,k,,d])=>[t,k,d]),r.grid.map(([t,k,,d])=>[t,k,d]))
 assert.deepEqual(ctl.signal.trace,r.signal)
 assert.deepEqual(ctl.trace,r.trace)
 traces++
}
console.log(traces,'replayed schedules and',samples,'verified feedback samples')
assert.equal(traces,288)
