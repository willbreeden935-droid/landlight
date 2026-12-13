// Landlight smoke test: serves the repo root and checks every view in headless Chrome.
// Usage: node tests/smoke.js [chromePath]  (needs puppeteer-core)
const p=require(process.env.PUPPETEER||'puppeteer-core');const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..');const TYPES={'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png','.webmanifest':'application/manifest+json'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/')u='/index.html';const f=path.join(ROOT,u);if(!f.startsWith(ROOT)){r.writeHead(403);return r.end()}fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':TYPES[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(8770);
const res=[];const ok=(name,pass,detail='')=>{res.push({name,pass,detail});console.log((pass?'PASS':'FAIL')+'  '+name+(detail?'  — '+detail:''))};
(async()=>{const b=await p.launch({executablePath:process.argv[2]||'/usr/bin/google-chrome',args:['--no-sandbox']});
for(const w of [1360,390]){const pg=await b.newPage();await pg.setViewport({width:w,height:900});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8770/#home',{waitUntil:'networkidle0'});await new Promise(r=>setTimeout(r,1500));
 for(const v of ['home','map','revisit','changes','economics','rules','ask','method']){await pg.evaluate(v=>location.hash=v,v);await new Promise(r=>setTimeout(r,300));
  const vis=await pg.evaluate(v=>document.querySelector('#v-'+v).classList.contains('on'),v);
  const over=await pg.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
  ok(`[${w}px] view #${v} shows`,vis);ok(`[${w}px] view #${v} has no sideways scroll`,over<=1,`overflow ${over}px`)}
 if(w===1360){
  await pg.evaluate(()=>location.hash='map');await new Promise(r=>setTimeout(r,300));
  const n=await pg.evaluate(()=>document.querySelectorAll('#cg path').length);ok('map draws county shapes',n>3000,`${n} paths`);
  for(const t of ['solar','wind','storage','geothermal','bio','hydro']){await pg.evaluate(t=>document.querySelector(`#techSeg [data-t=${t}]`).click(),t);
   const top=await pg.evaluate(()=>document.querySelector('#toplist li b')?.textContent);ok(`top list for ${t}`,!!top,top);}
  await pg.evaluate(()=>document.querySelector('#toplist li').click());const d=await pg.evaluate(()=>document.querySelector('#detail .big')?.textContent);ok('county detail opens with a score',!!d&&d!=='–',d);
  await pg.evaluate(()=>document.querySelector('#techSeg [data-t=wind]').click());const top2=await pg.evaluate(()=>!!document.querySelector('#toplist li'));ok('switching tech after selecting a county keeps the top list',top2);
  await pg.evaluate(()=>location.hash='revisit');const rows=await pg.evaluate(()=>document.querySelectorAll('#wdT tbody tr').length);ok('cancelled projects table fills',rows>0,`${rows} rows`);
  await pg.evaluate(()=>{const s=document.querySelector('#wdState');s.value='IN';s.dispatchEvent(new Event('change'))});const rIN=await pg.evaluate(()=>[...document.querySelectorAll('#wdT tbody tr td:nth-child(2)')].every(td=>/, IN$/.test(td.textContent)));ok('state filter limits rows to that state',rIN);
  await pg.evaluate(()=>location.hash='changes');const ev=await pg.evaluate(()=>document.querySelectorAll('#evList .ev').length);ok('change feed fills',ev>0,`${ev} items`);
  await pg.evaluate(()=>location.hash='economics');const npv=await pg.evaluate(()=>document.querySelector('#ecoK .v')?.textContent);ok('economics computes an NPV',/\$/.test(npv||''),npv);
  await pg.evaluate(()=>{const i=document.querySelector('#ecoF input[data-k=ppa]');i.value='80';i.dispatchEvent(new Event('input'))});const npv2=await pg.evaluate(()=>document.querySelector('#ecoK .v')?.textContent);ok('raising the power price raises NPV',npv2!==npv,`${npv} → ${npv2}`);
 }
 ok(`[${w}px] no script errors`,errs.length===0,errs.join(' | '));await pg.close()}
await b.close();srv.close();fs.writeFileSync(path.join(ROOT,'tests','last-run.json'),JSON.stringify({when:new Date().toISOString(),results:res},null,1));process.exit(res.every(r=>r.pass)?0:1)})();
