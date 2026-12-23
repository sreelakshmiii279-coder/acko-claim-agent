// Automated caller: holds real Bolna web calls using a synthetic voice, four at a time (account limit is five).
// Usage: node run.mjs 1 2 3   (scenario numbers; needs Chrome, edge-tts, and .env)
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process'; import {fileURLToPath} from 'node:url'; import puppeteer from 'puppeteer-core';
const here=path.dirname(fileURLToPath(import.meta.url)), root=path.resolve(here,'../..'), priv=path.join(root,'private');
const env=Object.fromEntries(fs.readFileSync(path.join(root,'.env'),'utf8').split(/\r?\n/).filter(l=>l.includes('=')).map(l=>[l.slice(0,l.indexOf('=')),l.slice(l.indexOf('=')+1)]));
const {auto,tests}=JSON.parse(fs.readFileSync(path.join(root,'tests/scenarios.json'),'utf8'));
const runs=path.join(priv,'runs'), tts=path.join(priv,'tts'); fs.mkdirSync(runs,{recursive:true}); fs.mkdirSync(tts,{recursive:true});
const VO={en:{m:'en-IN-PrabhatNeural',f:'en-IN-NeerjaNeural'},hi:{m:'hi-IN-MadhurNeural',f:'hi-IN-SwaraNeural'}};
function audio(text,lang,v){const f=crypto.createHash('md5').update(lang+v+text).digest('hex')+'.mp3',p=path.join(tts,f);
  if(!fs.existsSync(p))execFileSync('python',['-m','edge_tts','-v',VO[lang][v],'-t',text,'--write-media',p],{stdio:'pipe'}); return '/tts/'+f;}
const srv=http.createServer(async(q,r)=>{const u=new URL(q.url,'http://x'); try{
  if(u.pathname==='/session'){const a=await fetch('https://api.bolna.ai/web-call/session',{method:'POST',headers:{Authorization:'Bearer '+env.BOLNA_API_KEY,'Content-Type':'application/json'},body:JSON.stringify({agent_id:u.searchParams.get('bad')?env.BOLNA_AGENT_ID_BADKEY:env.BOLNA_AGENT_ID,...(process.env.NO_TZ?{}:{user_data:{timezone:'Asia/Kolkata'}})})});
    r.writeHead(a.status,{'Content-Type':'application/json'}); return r.end(await a.text());}
  const f=u.pathname==='/sdk.js'?path.join(priv,'sdk.js'):u.pathname.startsWith('/tts/')?path.join(tts,path.basename(u.pathname)):path.join(here,'page.html');
  r.writeHead(200,{'Content-Type':f.endsWith('js')?'text/javascript':f.endsWith('mp3')?'audio/mpeg':'text/html'}); r.end(fs.readFileSync(f));}catch(e){r.writeHead(500);r.end(String(e))}});
await new Promise(r=>srv.listen(0,'127.0.0.1',r)); const base='http://127.0.0.1:'+srv.address().port;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const FILL=/(One moment while I find your policy|Let me check the status of your claim|I am registering your claim now|आपकी पॉलिसी देख रही हूँ|स्टेटस देख रही हूँ|अभी रजिस्टर कर रही हूँ)[.।]?\s*$/;
async function one(id){const t=tests[id], browser=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--autoplay-policy=no-user-gesture-required','--use-fake-ui-for-media-stream']});
  const out={test:id,name:t.name,notes:[]}; try{
    const steps=t.steps.map(s=>typeof s==='string'?{say:s}:s); for(const s of steps)s.url=audio(s.say,s.lang||'en',t.voice);
    const au=auto.map(a=>({...a,re:new RegExp(a.on,'i'),url:{en:audio(a.say,'en',t.voice),hi:audio(a.hi,'hi',t.voice)}}));
    const ag=t.again&&{...t.again,re:new RegExp(t.again.on,'i'),url:audio(t.again.say,t.again.lang||'en',t.voice),left:2};
    const p=await browser.newPage(); await p.goto(base); await p.evaluate(b=>begin(b),!!t.badkey);
    let i=0,seen=0,lastSay=Date.now(),lang='en',t0=Date.now(),used=new Set(),done=false;
    while(Date.now()-t0<210000){await sleep(200); const s=await p.evaluate(()=>S); out.id=s.id;
      if(s.state==='ended'||s.end){out.end=s.end;break}
      const A=s.lines.filter(l=>l.role==='assistant'), fresh=A.slice(seen).map(l=>l.text).join(' '), wait=Date.now()-lastSay, quiet=Date.now()-s.quietSince;
      if(quiet<1100||wait<1500)continue; if(!fresh&&wait<20000)continue; if(FILL.test(fresh)&&wait<18000)continue;
      if(done){if(quiet>12000)break;continue}
      const st=steps[i]; const a=seen===0?null:au.find((a,k)=>!used.has(k)&&a.re.test(fresh)&&!(a.not&&new RegExp(a.not,'i').test(fresh))&&!(st?.when&&new RegExp(st.when,'i').test(fresh)&&k!==1)&&!(a.end&&st));
      let url; if(ag&&ag.left&&i>=(ag.after||0)&&ag.re.test(fresh)){ag.left--;url=ag.url;} else if(a){used.add(au.indexOf(a));url=a.url[lang];if(a.end)done=true;}
      else if(!st){if(quiet>9000)break;continue}
      else{if(st.when&&!new RegExp(st.when,'i').test(fresh)&&wait<22000&&quiet<9000)continue; url=st.url;lang=st.lang||'en';i++;}
      seen=A.length; await p.evaluate(u=>say(u),url); lastSay=Date.now();}
    const s=await p.evaluate(()=>S); out.lines=s.lines.map(l=>({role:l.role,text:l.text,interrupted:l.interrupted})); out.errors=s.errors; out.stepsDone=i+'/'+steps.length;
    fs.writeFileSync(path.join(runs,`${id}.webm`),Buffer.from(await p.evaluate(()=>finish()),'base64'));
  }catch(e){out.crash=String(e)} finally{await browser.close()}
  fs.writeFileSync(path.join(runs,`${id}.json`),JSON.stringify(out,null,1));
  console.log(`\n##### ${id} ${t.name} [${out.id}] steps ${out.stepsDone} end=${out.end||''} ${out.crash||''} ${(out.errors||[]).join(';')}\n`+(out.lines||[]).map(l=>(l.role==='user'?'  C: ':'  A: ')+l.text+(l.interrupted?' [cut]':'')).join('\n'));}
const q=process.argv.slice(2); await Promise.all([0,1,2,3].map(async()=>{while(q.length)await one(q.shift())})); srv.close(); process.exit(0);
