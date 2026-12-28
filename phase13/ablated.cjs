// Non-preemptive controller. Times in milliseconds relative to trial origin.
class Revised {
 constructor(start,count,prior,policy){
  const budget=500;this.policy=policy
  this.deadline=start+budget;this.remaining=count;this.service=0;this.jitter=0
  this.mean=prior.length?Math.max(...prior):3
  this.limit=this.mean>=6?1:this.mean>=3?2:4
  this.last=this.changed=start;this.calm=0;this.trace=[[start,this.limit,'start']]
 }
 change(t,k,why){
  this.calm=0
  if(this.limit===k)return
  this.changed=t;this.limit=k;this.trace.push([t,k,why])
 }
 complete(ms){
  this.remaining--;this.service=this.service?0.8*this.service+0.2*ms:ms
 }
 check(t){
  if(t-this.last>32)this.change(t,1,'stale')
  return this.limit
 }
 sample(t,lag){
  let delta=lag-this.mean
  this.last=t;this.mean+=.35*delta
  this.jitter=.75*this.jitter+.25*Math.abs(delta)
  const risk=(this.policy==="raw"||this.policy==="neither")?lag:Math.max(lag,this.mean+1.3*this.jitter+.55*Math.max(0,delta))
  const urgent=this.remaining*this.service/this.limit>this.deadline-t
  if(lag>=10 || risk>=7.5)this.change(t,1,lag>=10?'late':'forecast')
  else if(risk>=4.5)this.change(t,Math.min(2,this.limit),'pressure')
  else if(risk>=3.2)this.change(t,Math.min(3,this.limit),'guard')
  else if(++this.calm>=2 && t-this.changed>=18){
   let ceiling=4
   if(this.policy==='open5' && risk<2.5)ceiling=5
   if(this.policy==='raw' && urgent && risk<2.5)ceiling=5
   this.change(t,Math.min(ceiling,this.limit+1),ceiling===5?(this.policy==='open5'?'available':'budget'):'recover')
  }
 }
}
module.exports=Revised
