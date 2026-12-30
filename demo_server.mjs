import http from 'node:http';
import { readFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import path from 'node:path';
const port=Number(process.env.ORDERSAFE_UI_PORT||18086);
const state=path.resolve(process.env.ORDERSAFE_STATE||'state-ui');
const active=new Set();
function run(args){return new Promise((resolve,reject)=>{const child=spawn(process.execPath,['ordersafe.mjs',...args],{env:{...process.env,ORDERSAFE_STATE:state},shell:false,windowsHide:true});let stdout='',stderr='';child.stdout.on('data',b=>stdout+=b);child.stderr.on('data',b=>stderr+=b);child.on('error',reject);child.on('close',(code,signal)=>{if(code!==0){if(args.includes('--crash-after-write'))return resolve({crashed:true,exitCode:code,signal});return reject(Error(stderr.slice(-2000)||'Worker failed'))}try{resolve(JSON.parse(stdout))}catch(e){reject(Error('Worker response invalid'))}})})}
function respond(res,status,data){let s=JSON.stringify(data);res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','Content-Length':Buffer.byteLength(s)});res.end(s)}
const html=readFileSync(new URL('./demo.html',import.meta.url),'utf8');
http.createServer(async(req,res)=>{
 try{
  if(req.url==='/'&&req.method==='GET'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(html);return}
  if(req.url==='/api/catalog'&&req.method==='GET'){respond(res,200,await run(['catalog']));return}
  if(req.method!=='POST'||!req.url.startsWith('/api/'))return respond(res,404,{error:'Not found'});
  if(req.headers.origin && req.headers.origin!==('http://127.0.0.1:'+port))return respond(res,403,{error:'Origin invalid'});
  let chunks=[];let total=0;for await(const b of req){total+=b.length;if(total>16000)throw Error('Request exceeds limit');chunks.push(b)}
  const body=JSON.parse(Buffer.concat(chunks).toString('utf8')||'{}');
  let action=req.url.slice(5),id=body.id,args=[];
  if(action==='start'){if(typeof body.message!=='string'||!body.message.trim()||body.message.length>4000)throw Error('Enter an order message');id=randomUUID();args=['start','--id',id,'--message',body.message]}
  else {if(!/^[A-Za-z0-9_-]{1,80}$/.test(id||''))throw Error('Invalid case ID');if(action==='status')args=['status','--id',id];else if(action==='approve'){if(!/^[0-9a-f]{64}$/.test(body.digest||''))throw Error('Exact quote digest required');args=['approve','--id',id,'--digest',body.digest]}else if(action==='revoke')args=['revoke','--id',id];else if(action==='resume')args=['resume','--id',id];else if(action==='crash')args=['resume','--id',id,'--crash-after-write'];else throw Error('Invalid action')}
  if(active.has(id))return respond(res,409,{error:'Case already processing'});
  active.add(id);
  try{const out=await run(args);if(out.crashed){const snapshot=await run(['status','--id',id]);return respond(res,200,{...snapshot,...out})}return respond(res,200,out)}finally{active.delete(id)}
 }catch(e){respond(res,400,{error:String(e.message).slice(0,300)})}
}).listen(port,'127.0.0.1',()=>console.log('OrderSafe local demo http://127.0.0.1:'+port));

