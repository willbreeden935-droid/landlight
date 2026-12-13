// Landlight smoke test: serves the repo root and checks every view in headless Chrome.
// Usage: node tests/smoke.js [chromePath]  (needs puppeteer-core)
const p=require(process.env.PUPPETEER||'puppeteer-core');const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..');const TYPES={'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png','.webmanifest':'application/manifest+json'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/')u='/index.html';const f=path.join(ROOT,u);if(!f.startsWith(ROOT)){r.writeHead(403);return r.end()}fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':TYPES[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(8770);
const res=[];const ok=(name,pass,detail='')=>{res.push({name,pass,detail});console.log((pass?'PASS':'FAIL')+'  '+name+(detail?'  — '+detail:''))};
(async()=>{const b=await p.launch({executablePath:process.argv[2]||'/usr/bin/google-chrome',args:['--no-sandbox']});
for(const w of [1360,390]){const pg=await b.newPage();await pg.setViewport({width:w,height:900});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8770/#home',{waitUntil:'networkidle0'});await new Promise(r=>setTimeout(r,1500));
 for(const v of ['home','map','resurrect','parcels','revisit','changes','forecast','economics','rules','ask','method']){await pg.evaluate(v=>location.hash=v,v);await new Promise(r=>setTimeout(r,v==='resurrect'||v==='forecast'?1200:300));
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
  await pg.evaluate(()=>location.hash='resurrect');await new Promise(r=>setTimeout(r,1200));
  const rz=await pg.evaluate(()=>({n:document.querySelectorAll('#rzList li[data-id]').length,map:document.querySelectorAll('#rzMap g').length,reason:/Unknown\./.test(document.querySelector('#rzD')?.innerText||''),top:document.querySelector('#rzList li b')?.textContent}));
  ok('revive list fills (Indiana pilot)',rz.n>0,`${rz.n} rows; first: ${rz.top}`);ok('Indiana county map draws 92 counties',rz.map===92,`${rz.map}`);ok('withdrawal reason shown as Unknown',rz.reason);
  await pg.evaluate(()=>{const s=document.querySelector('#rzTech');s.value='wind';s.dispatchEvent(new Event('change'))});const allW=await pg.evaluate(()=>[...document.querySelectorAll('#rzList li[data-id]>span:nth-child(2)>b')].every(b=>/Wind/.test(b.textContent)));ok('technology filter keeps only wind',allW);
  const nst=await pg.evaluate(()=>document.querySelectorAll('#rzSt option').length);ok('state picker lists 40+ states',nst>=40,`${nst}`);
  for(const [st,cn] of [['TX',254],['CA',58]]){await pg.evaluate(st=>{const s=document.querySelector('#rzSt');s.value=st;s.dispatchEvent(new Event('change'))},st);await new Promise(r=>setTimeout(r,2500));
    const r2=await pg.evaluate(()=>({n:document.querySelectorAll('#rzList li[data-id]').length,map:document.querySelectorAll('#rzMap g').length}));ok(`switching to ${st} loads its list`,r2.n>0,`${r2.n} rows`);ok(`${st} map draws ${cn} counties`,r2.map===cn,`${r2.map}`);}
  await pg.evaluate(()=>document.querySelectorAll('#rzList li[data-id]')[1]?.click());const sel=await pg.evaluate(()=>document.querySelector('#rzD h2')?.textContent===document.querySelector('#rzD h2')?.textContent&&document.querySelectorAll('#rzList li.sel').length===1);ok('clicking a row selects it',sel);
  await pg.evaluate(()=>location.hash='parcels');await new Promise(r=>setTimeout(r,600));
  const pc=await pg.evaluate(()=>({cov:document.querySelectorAll('#pcCov tbody tr').length,badge:document.querySelector('#pcCovB').innerText,co:!!document.querySelector('#pmapG .co'),sale:/Sale status: Unknown/.test(document.querySelector('#pcCard').innerText)}));
  ok('land page: coverage table lists 17 states plus the rest',pc.cov===18,`${pc.cov} rows`);ok('land page: county outline drawn and coverage badge shown',pc.co&&!!pc.badge,pc.badge);ok('land page: sale status says Unknown',pc.sale);
  await pg.evaluate(()=>{const s=document.querySelector('#pcSt');s.value='PA';s.dispatchEvent(new Event('change'))});const pa=await pg.evaluate(()=>document.querySelector('#pcCovB').innerText);ok('state without a service says so',/No free statewide/.test(pa),pa);
  await pg.evaluate(()=>location.hash='forecast');await new Promise(r=>setTimeout(r,800));const f1=await pg.evaluate(()=>document.querySelector('.fcbig')?.textContent);
  await pg.evaluate(()=>{const s=document.querySelector('#fcTg');s.value='Gas';s.dispatchEvent(new Event('change'))});const f2=await pg.evaluate(()=>document.querySelector('.fcbig')?.textContent);
  ok('forecast gives a percentage',/%$/.test(f1||''),f1);ok('changing technology changes the forecast',f1!==f2,`Solar ${f1} → Gas ${f2}`);
  const cal=await pg.evaluate(()=>document.querySelectorAll('#fcCal circle').length);ok('calibration chart draws',cal>3,`${cal} groups`);
  await pg.evaluate(()=>location.hash='economics');const npv=await pg.evaluate(()=>document.querySelector('#ecoK .v')?.textContent);ok('economics computes an NPV',/\$/.test(npv||''),npv);
  await pg.evaluate(()=>{const i=document.querySelector('#ecoF input[data-k=ppa]');i.value='80';i.dispatchEvent(new Event('input'))});const npv2=await pg.evaluate(()=>document.querySelector('#ecoK .v')?.textContent);ok('raising the power price raises NPV',npv2!==npv,`${npv} → ${npv2}`);
  const be=await pg.evaluate(()=>[...document.querySelectorAll('#ecoK .kpi')].find(k=>/Break-even/.test(k.textContent))?.querySelector('.v').textContent);const beN=+String(be).replace(/[^0-9.]/g,'');ok('break-even price sits between the two tested prices',beN>55&&beN<80,be);
  const mc=await pg.evaluate(()=>document.querySelectorAll('#mc rect').length);ok('Monte Carlo histogram draws',mc>=10,`${mc} bars`);
  await pg.evaluate(()=>{const i=document.querySelector('#ecoF input[data-k=debt]');i.value='60';i.dispatchEvent(new Event('input'))});const ds=await pg.evaluate(()=>/loan coverage/.test(document.querySelector('#ecoK').textContent));ok('a loan adds owner return and loan coverage',ds);
 }
 ok(`[${w}px] no script errors`,errs.length===0,errs.join(' | '));await pg.close()}
await b.close();srv.close();fs.writeFileSync(path.join(ROOT,'tests','last-run.json'),JSON.stringify({when:new Date().toISOString(),results:res},null,1));process.exit(res.every(r=>r.pass)?0:1)})();
