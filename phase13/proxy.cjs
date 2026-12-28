const net=require('node:net'), now=()=>Number(process.hrtime.bigint())/1e6
let plan={}, queues=[[],[]],free=[0,0],scheduled=false,metrics
function flush(){
 scheduled=false
 for(let q of queues)while(q.length && q[0].due<=now()){
  let {dst,buf,due,marked}=q.shift()
  if(!dst.destroyed){dst.write(buf);if(marked)metrics.maxSlip=Math.max(metrics.maxSlip,now()-due)}
 }
 if(queues.some(q=>q.length)){scheduled=true;setImmediate(flush)}
}
function send(dst,buf,i){
 const t=now(),on=plan.phases?.find(p=>t>=p.from&&t<p.to)
 const bw=on?.mbps,delay=on?.oneway
 if(on){metrics.bytes[i]+=buf.length;metrics.chunks++}
 free[i]=Math.max(free[i],t)+(bw?buf.length*8/(1000*bw):0)
 const q=queues[i],due=Math.max(free[i]+(delay||0),q.length?q.at(-1).due:0)
 if(!q.length && due<=t)return dst.write(buf)
 q.push({dst,buf,due,marked:on})
 if(!scheduled){scheduled=true;setImmediate(flush)}
}
process.on('message',m=>{
 if(m.cmd==='plan'){plan=m;metrics={bytes:[0,0],chunks:0,maxSlip:0};process.send(true);return}
 if(m.cmd==='stats'){process.send(metrics);return}
 net.createServer(a=>{
  const b=net.connect({host:'127.0.0.1',port:m.port})
  for(let [src,dst,i] of [[a,b,0],[b,a,1]]){
   src.setNoDelay(true);src.on('data',buf=>send(dst,buf,i))
   src.on('error',e=>{if(e.code!=='ECONNRESET'&&e.code!=='EPIPE')throw e})
   src.on('close',()=>{if(!dst.destroyed)dst.resetAndDestroy()})
  }
 }).listen(0,'127.0.0.1',function(){process.send(this.address().port)})
})

