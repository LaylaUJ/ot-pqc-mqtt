const fs=require('node:fs'),net=require('node:net'),tls=require('node:tls'),path=require('node:path'),assert=require('node:assert/strict')
const {spawn}=require('node:child_process')
const host='127.0.0.1',sleep=t=>new Promise(r=>setTimeout(r,t))
let proc,dir,op,serial=0,pending
function clean(){
 if(proc&&proc.exitCode===null)proc.kill()
 if(dir)for(let f of ['lab.key','lab.crt','ca.crt','mosquitto.conf','phases.bin','observed.txt'])try{fs.unlinkSync(path.join(dir,f))}catch{}
 if(dir)try{fs.rmdirSync(dir)}catch{}
}
process.on('exit',clean)
process.on('disconnect',()=>process.exit(0))
function request(topic){
 return new Promise((ok,fail)=>{
  pending={ok,fail,mid:++serial}
  let n=Buffer.byteLength(topic)
  op.write(Buffer.concat([Buffer.from([50,n+4,0,n]),Buffer.from(topic),Buffer.from([serial>>8,serial&255])]))
 })
}
async function init(m){
 dir=fs.mkdtempSync(path.resolve('runtime-'))
 let port=await new Promise((ok,fail)=>{const s=net.createServer();s.on('error',fail);s.listen(0,host,()=>{let port=s.address().port;s.close(()=>ok(port))})})
 const put=(k,v)=>fs.writeFileSync(path.join(dir,k),v)
 put('lab.key',m.server.key);put('lab.crt',m.server.cert);put('ca.crt',m.ca)
 put('mosquitto.conf',[
 'persistence false','set_tcp_nodelay true','log_dest stderr','log_type error',
 'plugin '+path.resolve('probe.dll').replaceAll('\\','/'),
 'listener '+port+' 127.0.0.1','protocol mqtt','cafile ca.crt','certfile lab.crt','keyfile lab.key',
 'tls_version tlsv1.3','require_certificate true','use_identity_as_username true',
 'listener_allow_anonymous false',''].join('\n'))
 proc=spawn(path.resolve('bin/mosquitto.exe'),['-c','mosquitto.conf'],{cwd:dir,windowsHide:true,stdio:['ignore','ignore','pipe']})
 let logs=''
 proc.stderr.on('data',x=>{logs=(logs+x.toString()).slice(-1600)})
 proc.on('exit',code=>{console.error('Mosquitto exited',code,logs);process.exit(2)})
 for(let i=0;i<100;i++){
  await sleep(50)
  let ready=await new Promise(ok=>{let s=net.connect({port,host});s.on('connect',()=>{s.destroy();ok(true)});s.on('error',()=>ok(false))})
  if(ready)break
 }
 const opts={host,port,servername:'localhost',ca:m.ca,minVersion:'TLSv1.3',maxVersion:'TLSv1.3',ecdhCurve:'X25519',ciphers:'TLS_AES_128_GCM_SHA256',rejectUnauthorized:true}
 const packet=id=>Buffer.concat([Buffer.from([16,12+id.length,0,4,77,81,84,84,4,2,0,0,0,id.length]),Buffer.from(id)])
 const rejected=(cred)=>new Promise((ok,fail)=>{
  let s=tls.connect({...opts,...cred},()=>s.write(packet('invalid')))
  s.once('error',e=>{if(!/alert|reset|closed/i.test(e.message))fail(e);else ok(e.code)})
  s.on('data',x=>{if(x[0]===32&&x[3]===0)fail(Error('invalid credential admitted'));else ok('rejected')})
  s.setTimeout(4000,()=>{s.destroy();fail(Error('auth check timeout'))})
 })
 let noCert=await rejected({}),badCA=await rejected(m.untrusted)
 await new Promise((ok,fail)=>{
  op=tls.connect({...opts,...m.operator},()=>op.write(packet('operator')))
  op.on('error',fail);op.setNoDelay(true)
  op.on('data',p=>{
   if(p[0]===32){assert.equal(p[3],0);return ok()}
   assert.equal(p[0],64);assert.equal(p.readUInt16BE(2),pending.mid);pending.ok()
  })
 })
 fs.unlinkSync(path.join(dir,'lab.key'))
 return {port,noCert,badCA,brokerPid:proc.pid}
}
process.on('message',async m=>{
 if(m.server)return process.send(await init(m))
 if(m.cmd==='plan'){
  let buf=Buffer.alloc(m.phases.length*32)
  m.phases.forEach((p,i)=>[p.from,p.to,p.connectCost,p.pubCost].forEach((v,j)=>buf.writeDoubleLE(v,i*32+j*8)))
  fs.writeFileSync(path.join(dir,'phases.bin'),buf)
  await request('lab/plan');return process.send(true)
 }
 await request('lab/read')
 let [stats,...peers]=fs.readFileSync(path.join(dir,'observed.txt'),'utf8').trim().split(/\r?\n/)
 let [bg,connects,busy]=stats.split(' ').map(Number)
 let seen=peers.map(line=>{let [id,n,type]=line.split(' ');return [id,+n,type.toLowerCase()]})
 if(m.cmd==='read')return process.send(seen)
 assert.equal(seen.length,0);process.send({bg,connects,busy})
})
