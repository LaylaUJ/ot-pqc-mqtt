// Admission is non-preemptive. All times are monotonic milliseconds.
class Admission {
 constructor(policy,start){
  this.dynamic=policy==='adaptive';this.limit=this.dynamic?6:policy
  this.last=start;this.changed=start;this.streak=0;this.trace=[[start,this.limit,'start']]
 }
 change(t,value,reason){
  this.streak=0
  if(this.limit===value)return
  this.limit=value;this.changed=t;this.trace.push([t,value,reason])
 }
 check(t){
  if(this.dynamic && t-this.last>40)this.change(t,1,'stale')
  return this.limit
 }
 sample(t,lag){
  if(!this.dynamic)return
  this.last=t
  if(lag>=5){
   this.streak=0
   if(t-this.changed>=10 || lag>=10)this.change(t,Math.max(1,Math.floor(this.limit/2)),lag>=10?'late':'pressure')
  }else if(lag<3){
   if(++this.streak>=3 && t-this.changed>=25)this.change(t,Math.min(16,this.limit+2),'low')
  }else this.streak=0
 }
}
module.exports=Admission
