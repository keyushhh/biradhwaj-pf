import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const browser=await chromium.launch();const report=[];
try {
 for(const width of [1440,390]) {
 const page=await browser.newPage({viewport:{width,height:1000},acceptDownloads:true});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 for(const route of ['/','/about','/case-study','/services','/blog','/play-ground','/case-study/meridian-health','/case-study/stylebook','/case-study/homestead','/case-study/north-light']) {
  const response=await page.goto('http://127.0.0.1:5174'+route,{waitUntil:'networkidle'});assert.equal(response.status(),200);
  await page.waitForTimeout(route==='/'?6500:1000);
  await page.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,60));}await document.fonts.ready;});
  const state=await page.evaluate(()=>({text:document.body.innerText,overflow:document.documentElement.scrollWidth>innerWidth+1,broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src),oldPortrait:[...document.images].filter(i=>/M2iKrRxf|O9xt0wGig/.test(i.src)).map(i=>i.src),gridPosition:[...document.images].filter(i=>i.src.endsWith('/gridpe.webp')).map(i=>getComputedStyle(i).objectPosition)}));
  assert(!state.overflow,route+' horizontal overflow');assert.deepEqual(state.broken,[],route+' broken images');assert.deepEqual(state.oldPortrait,[],route+' old portrait');
  if(route==='/'||route.startsWith('/case-study'))assert(!/HEALTHCARE|WORKFLOW DESIGN|PROPTECH|TRANSFORMATION/.test(state.text),route+' old tags');
  if(route==='/'){for(const tag of ['FINTECH','MOBILE APP','TELECOM','ENTERPRISE CRM','DEVELOPER TOOLS','DESIGN TOKENS','UI SYSTEMS','COMPONENT LIBRARY'])assert(state.text.includes(tag),route+' missing '+tag);assert(state.gridPosition.every(p=>p==='55% 50%'));}
  report.push({width,route,status:response.status(),broken:state.broken,overflow:state.overflow});console.log('PASS',width,route);
 }
 assert.deepEqual(errors,[]);await page.close();
 }
 await fs.writeFile('reference/portfolio-audit.json',JSON.stringify(report,null,2));
}finally{await browser.close();}
