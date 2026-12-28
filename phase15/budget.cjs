const Warning=require('./ablated.cjs')
// A grid is defined in trial-relative milliseconds. Advance before incorporating
// a newly observed delay so no slot uses a future observation.
class Budget {
 constructor(t,size,prior,policy,seed){
  this.signal=new Warning(t,size,prior,'nobudget')
  this.origin=t;this.seed=seed;this.policy=policy;this.trace=[];this.grid=[]
  this.pool=[...Array(22).fill(1),...Array(12).fill(2),3,3,3,3,4]
  this.advance(t)
 }
 advance(t){
  while(this.grid.length<40 && t>=this.origin+20*this.grid.length){
   const due=this.origin+20*this.grid.length
   const wanted=this.signal.check(due)
   let k=4
   if(this.grid.length){
    let i
    if(this.policy==='random'){
     this.seed=this.seed*16807%2147483647
     i=Math.floor(this.pool.length*this.seed/2147483647)
    }else{
     i=this.pool.reduce((best,x,j)=>Math.abs(x-wanted)<Math.abs(this.pool[best]-wanted)?j:best,0)
    }
    k=this.pool.splice(i,1)[0]
   }
   this.grid.push([due,k,t,wanted])
   if(k!==this.limit)this.trace.push([due,k,'slot'])
   this.limit=k
  }
  if(t>=this.origin+800 && this.limit!==1){this.trace.push([this.origin+800,1,'tail']);this.limit=1}
 }
 sample(t,x){this.advance(t);this.signal.sample(t,x)}
 check(t){this.advance(t);return this.limit}
}
module.exports=Budget
