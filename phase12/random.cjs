class RandomCap{
 constructor(t,target,seed){
  this.last=t;this.target=target;this.seed=seed;this.err=0;this.trace=[];this.next=-1
 }
 advance(t,n){this.err+=(t-this.last)*(n-this.target);this.last=t}
 sample(){}
 check(t,n,left){
  this.advance(t,n)
  if(this.next!==left){
   this.next=left
   this.seed=this.seed*16807%2147483647
   let k=this.seed/2147483647<this.target-1?2:1
   const band=left<=12?1:12
   if(this.err>band)k=1
   if(this.err< -band)k=2
   if(k!==this.limit){this.limit=k;this.trace.push([t,k,this.err,left])}
  }
  return this.limit
 }
}
module.exports=RandomCap
