const c=require('node:crypto'),tls=require('node:tls')
const cat=(...a)=>Buffer.concat(a), hex=s=>Buffer.from(s,'hex'),buf=(...a)=>Buffer.from(a)
function der(t,...a){let b=cat(...a),n=b.length;return cat(buf(t),n<128?buf(n):n<256?buf(129,n):buf(130,n>>8,n&255),b)}
const seq=(...a)=>der(48,...a),ext=(oid,x)=>seq(der(6,hex('551d'+oid)),hex('0101ff'),der(4,x)),name=s=>seq(der(49,seq(hex('0603550403'),der(12,Buffer.from(s))))),alg=hex('300a06082a8648ce3d040302')
let serial=0,root
function identity(id,type='ec'){
 let kp=type==='ec'?c.generateKeyPairSync('ec',{namedCurve:'prime256v1'}):c.generateKeyPairSync(type)
 let n=++serial,ca=id==='pilot-root',srv=id==='localhost'
 let ex=[ext('13',ca?hex('30030101ff'):seq()),ext('0f',ca?hex('03020106'):hex('03020780'))]
 if(srv)ex.push(seq(hex('0603551d11'),der(4,seq(der(130,Buffer.from('localhost'))))))
 let body=seq(hex('a003020102'),der(2,hex(n.toString(16).padStart(n<128?2:4,'0'))),alg,name('pilot-root'),seq(...['250101000000Z','350101000000Z'].map(s=>der(23,Buffer.from(s)))),name(id),kp.publicKey.export({type:'spki',format:'der'}),der(163,seq(...ex)))
 let cert=seq(body,alg,der(3,buf(0),c.sign('sha256',body,ca?kp.privateKey:root.key)))
 return {key:kp.privateKey.export({type:'pkcs8',format:'pem'}),cert:'-----BEGIN CERTIFICATE-----\n'+cert.toString('base64').match(/.{1,64}/g).join('\n')+'\n-----END CERTIFICATE-----\n',serial:n,bytes:cert.length}
}
function init(){root=identity('pilot-root');return root.cert}
const base={minVersion:'TLSv1.3',maxVersion:'TLSv1.3',ecdhCurve:'X25519',ciphers:'TLS_AES_128_GCM_SHA256',rejectUnauthorized:true}
module.exports={base,identity,init}
if(require.main===module){
let ca=init(),s=tls.createServer({...base,ca,...identity('localhost'),requestCert:true},x=>{console.log(x.authorized,x.getPeerX509Certificate().publicKey.asymmetricKeyType);x.end();s.close()})
s.on('tlsClientError',console.error);s.listen(0,'127.0.0.1',()=>{let x=tls.connect({...base,ca,...identity('dev','ml-dsa-44'),host:'127.0.0.1',servername:'localhost',port:s.address().port},()=>console.log(x.getEphemeralKeyInfo(),x.getSharedSigalgs()));x.on('error',e=>{console.error(e);s.close()})})
}
