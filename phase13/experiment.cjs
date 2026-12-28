const Admission=require('./controller.cjs')
const tls=require('node:tls'),{fork}=require('node:child_process'),fs=require('node:fs'),{base,identity,init}=require('./cert.cjs'),assert=require('node:assert/strict')
const now=()=>Number(process.hrtime.bigint())/1e6,sleep=t=>new Promise(r=>setTimeout(r,Math.max(0,t))),host='127.0.0.1'
const b=(...a)=>Buffer.from(a),cat=(...a)=>Buffer.concat(a),word=n=>b(n>>8,n),str=s=>cat(word(s.length),Buffer.from(s)),pkt=(h,...a)=>{let z=cat(...a);assert(z.length<128);return cat(b(h,z.length),z)}
function parse(x,cb){let q=b();x.on('data',d=>{q=cat(q,d);while(q.length>=2&&q.length>=q[1]+2){let p=q.subarray(0,q[1]+2);q=q.subarray(p.length);cb(p)}});x.on('error',e=>{if(e.code!=='ECONNRESET')throw e})}
const topic=str('ot/flow'),role=process.argv[2]
function dial(ctx,id,port,receive=()=>{}){return new Promise(ok=>{
 let socket=require("net").connect({host,port});let x=tls.connect({socket,servername:'localhost',secureContext:ctx,rejectUnauthorized:true},()=>{
 assert.equal(x.getProtocol(),'TLSv1.3');assert.equal(x.isSessionReused(),false);assert.equal(x.getEphemeralKeyInfo().name,'X25519');assert.equal(x.getCipher().standardName,'TLS_AES_128_GCM_SHA256')
 x.write(pkt(16,str('MQTT'),b(4,2,0,0),str(id)))})
 x.retire=()=>socket.resetAndDestroy();x.setNoDelay(true);parse(x,p=>{if(p[0]===32){assert.equal(p[3],0);ok(x)}else receive(p,x)})})}
if(role==='load'){
 let senders=[]
 process.on('message',async m=>{
  if(m.cmd==='init'){
   for(let a of m.bgs)senders.push(await dial(tls.createSecureContext({...base,ca:m.ca,...a.key}),a.id,m.port))
   process.send(true);return
  }
  let sent=0
  for(let phase of m.phases)if(phase.burst)for(let j=0;j<phase.steps;j++){
   while(now()<phase.from+j*10)await sleep(phase.from+j*10-now())
   // Catch up overdue sends to preserve the planned message count.
   for(let x of senders)for(let z=0;z<phase.burst;z++){x.write(pkt(50,str('bg'),word(++sent),Buffer.alloc(80,3)))}
  }
  process.send(sent)
 })
}else if(role==='tele'){
let pub,rows=[],next=0,k=0,stop=false,run,payload
 function stamp(i,key){
  let r=rows[i];r[key]=now()
  if(r.ack&&r.recv)process.send({feedback:true,run,i,lag:Math.max(r.ack,r.recv)-r.start})
 }
process.on('message',async m=>{
 if(m.cmd==='init'){
 let ctx=a=>tls.createSecureContext({...base,ca:m.ca,...a})
 await new Promise(async ok=>{let sub=await dial(ctx(m.sub),'watch',m.port,(p,x)=>{
 if(p[0]===144)return ok()
 let i=2+topic.length,n=++next;assert.equal(p[0],50);assert(p.subarray(2,i).equals(topic));assert(p.subarray(i+2).equals(payload.subarray((n-1)*24,n*24)));stamp(n-1,'recv');x.write(pkt(64,p.subarray(i,i+2)))})
 sub.write(pkt(130,word(1),topic,b(1)))})
 pub=await dial(ctx(m.pub),'flow',m.port,p=>{stamp(p.readUInt16BE(2)-1,'ack')});process.send(true)
 }else{
 if(m.cmd==='stop'){stop=true;return}
 rows=[];next=0;k=0;stop=false;run=m.t;payload=Buffer.from(m.payload,"base64")
 for(let j=0;!stop || j<100;j++){assert(j<500);let target=m.t+j*10;while(now()<target)await sleep(target-now())
 let n=++k,p=pkt(50,topic,word(n),payload.subarray(j*24,j*24+24));rows.push({target,start:now()});pub.write(p)}
 for(let w=0;w<120&&!rows.every(r=>r.recv&&r.ack);w++)await sleep(10);assert(rows.every(r=>r.recv&&r.ack));process.send(rows)
 }
})}
else main().catch(e=>{console.error(e);process.exit(1)})
async function main(){
init();const untrusted=identity('invalid')
let [file,plan,reps,randomSeed]=process.argv.slice(2),windows=require('./windows.json'),jobs=JSON.parse(fs.readFileSync(plan)),N=Math.max(...jobs.map(a=>a[0])),B=+reps,seed=+randomSeed,ca=init(),server=identity('localhost')
const child=r=>{let x=fork(__filename,[r]);x.on('exit',()=>process.exit(2));return x},broker=fork(require.resolve('./broker.cjs')),tele=child('tele')
const ask=(x,m)=>new Promise(ok=>{
 function handle(v){if(v.feedback)return;x.off('message',handle);ok(v)}
 x.on('message',handle);x.send(m)
})
const proxy=fork(require.resolve('./proxy.cjs')),load=child('load')
proxy.on('exit',()=>process.exit(5))
broker.on('exit',()=>process.exit(6))
const auth=await ask(broker,{server,ca,operator:identity('operator'),untrusted}),port=await ask(proxy,{port:auth.port})
console.log('Authentication controls',auth)
fs.writeFileSync(file+'.auth.json',JSON.stringify(auth))
let testConnections=[]
for(let type of ['ec','ml-dsa-44']){
 let id=type==='ec'?'dControlEC':'dControlML',a=identity(id,type)
 let x=await dial(tls.createSecureContext({...base,ca,...a}),id,auth.port)
 let seen=await ask(broker,{cmd:'read'});assert.deepEqual(seen,[[id,a.serial,type]])
 testConnections.push(seen[0]);x.retire()
}
console.log('Accepted clients',testConnections)
fs.writeFileSync(file+'.auth.json',JSON.stringify({...auth,testConnections}))

await ask(load,{cmd:'init',port,ca,bgs:Array.from({length:8},(_,i)=>({id:'bg'+i,key:identity('bg'+i)}))})
await ask(tele,{cmd:'init',port,ca,pub:identity('flow'),sub:identity('watch')})
let pool={}
for(let type of ['ec','ml-dsa-44'])pool[type]=[0,1].map(()=>Array.from({length:N},(_,i)=>{
 let id='d'+i,a=identity(id,type);return {id,ctx:tls.createSecureContext({...base,ca,...a}),serial:a.serial,bytes:a.bytes}}))
function shuffle(arr){
 for(let i=arr.length-1;i>0;i--){seed=seed*16807%2147483647;let j=seed%(i+1);[arr[i],arr[j]]=[arr[j],arr[i]]}return arr
}
const logfile=fs.openSync(file,'wx')
for(let [size,type,caps,mode,wave,ids] of [1,2].flatMap(w=>shuffle(jobs.filter(a=>a[4]===w)))){
 let pair=pool[type].map(g=>g.slice(0,size)),active=0,clients=[],open=a=>dial(a.ctx,a.id,port)
 async function verify(arr){let seen=await ask(broker,{cmd:'read'});assert.deepEqual(seen.sort(),arr.map(a=>[a.id,parseInt(a.serial),type]).sort())}
 let guard=setTimeout(()=>process.exit(4),30000)
 for(let i=0;i<size;i+=32)clients.push(...await Promise.all(pair[0].slice(i,i+32).map(open)))
 await verify(pair[0]);clearTimeout(guard);await sleep(110)
 let target,position
 function order(i){
  position=0;target=null
  return ['calibration',...windows[ids[i-1]].orders[type].split('').map(x=>({P:'predictive',R:'random',T:'reactive','1':1,'2':2})[x])]
 }
 for(let block=0;block<=B;block++)for(let cap of block?order(block):[2]){
 let timer=setTimeout(()=>{console.error('timeout',size,type,cap);process.exit(3)},30000)
 let id=ids[Math.max(0,block-1)],w=windows[id],t=now()+30,plan={cmd:'plan',phases:w.phases.map(([offset,len,mbps,oneway,connectCost,pubCost,burst])=>({from:t+offset,to:t+offset+len,steps:len/10,mbps,oneway,connectCost,pubCost,burst}))}
 const prior=[]
 function collect(m){if(m.feedback&&m.run===t)prior.push(m.lag)}
 tele.on('message',collect)
 await Promise.all([ask(proxy,plan),ask(broker,plan)])
 let telemetry=ask(tele,{t,payload:w.payload}),background=ask(load,plan),times=[],cursor=0
 while(now()<t+35)await sleep(t+35-now())
 tele.off('message',collect)
 let randomSeed11=cap==='random'?w.seeds[type]:null
 let ctl=typeof cap==='number'?new Admission(cap,now()-t):cap==='random'?new (require('./random.cjs'))(now()-t,target,randomSeed11):new (require('./ablated.cjs'))(now()-t,size,prior,cap==='reactive'?'neither':'nobudget'),feedback=[],inflight=0
 if(cap){
 active=1-active
 await new Promise((resolve,reject)=>{
 function onSample(m){
   if(!m.feedback || m.run!==t || cursor===size)return
   let u=now()-t;feedback.push([u,m.i,m.lag]);ctl.sample(u,m.lag);pump()
 }
 function pump(){
  while(cursor<size && inflight<ctl.check(now()-t,inflight,size-cursor)){
   let i=cursor++,start=now()-t
   ctl.advance?.(start,inflight);inflight++;clients[i].retire()
   open(pair[active][i]).then(x=>{
    let end=now()-t;clients[i]=x;times.push([i,start,end]);ctl.advance?.(end,inflight);inflight--
    if(times.length===size){tele.off('message',onSample);resolve()}else pump()
   }).catch(reject)
  }
 }
 tele.on('message',onSample);pump()
 })
 }else await sleep(250)
 await sleep(55);tele.send({cmd:'stop'})
 let rows=await telemetry;await verify(cap?pair[active]:[])
 let lag=rows.map(r=>Math.max(r.recv,r.ack)-r.start)
 let sent=await background,network=await ask(proxy,{cmd:'stats'}),service=await ask(broker,{cmd:'stats'})
 if(cap==='calibration')target=times.reduce((a,[i,b,e])=>a+e-b,0)/(Math.max(...times.map(v=>v[2]))-Math.min(...times.map(v=>v[1])))
 if(cap==='calibration')target=Math.max(1,Math.min(2,target))
 let rec={position:block?++position:0,target:cap==='random'?target:null,randomSeed11,broker:'Mosquitto 2.1.4',verified:size,id,signal:ctl.signal?.trace,size,type,mode,wave,plan,block,cap,t,times,rows,feedback,prior,trace:ctl.trace,sent,network,service}
 fs.writeSync(logfile,JSON.stringify(rec)+'\n');console.log(size,type,block,cap,Math.max(...lag).toFixed(2),lag.filter(x=>x>10).length,rows.length)
 clearTimeout(timer);await sleep(100)
 }
 clients.forEach(x=>x.retire());await sleep(60)
}
fs.closeSync(logfile);process.exit(0)
}
