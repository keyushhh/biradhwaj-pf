import { chromium } from 'playwright';
import fs from 'node:fs/promises';
const browser=await chromium.launch({headless:true});
const results=[];
for(const width of [1440,390]){
 for(const route of ['/','/about','/services','/contact','/play-ground','/case-study/meridian-health','/blog/ideas-need-silence']){
  const captures=await Promise.all(['https://nudge-folio.framer.website','http://127.0.0.1:5174'].map(async(base,i)=>{
   const page=await browser.newPage({viewport:{width,height:1000}});
   await page.goto(base+route,{waitUntil:'networkidle'});await page.waitForTimeout(6500);
   await page.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,80));}scrollTo(0,0);await document.fonts.ready;});await page.waitForTimeout(1500);
   const metrics=await page.locator('h1,h2,h3,p').evaluateAll(es=>es.filter(e=>e.getBoundingClientRect().width&&getComputedStyle(e).visibility!=='hidden').map(e=>{let r=e.getBoundingClientRect(),c=getComputedStyle(e);return{text:e.textContent,font:c.font,color:c.color,x:Math.round(r.x),width:Math.round(r.width),height:Math.round(r.height)};}));
   if(route==='/') await page.screenshot({path:`reference/compare-${i?'local':'live'}-${width}.png`});
   await page.close();return metrics;
  }));
  const differences=captures[0].map((x,i)=>({reference:x,local:captures[1][i]})).filter(x=>JSON.stringify(x.reference)!==JSON.stringify(x.local));
  results.push({route,width,referenceCount:captures[0].length,localCount:captures[1].length,differences});console.log(route,width,'differences',differences.length);await fs.writeFile('reference/comparison.json',JSON.stringify(results,null,2));
 }
}
await fs.writeFile('reference/comparison.json',JSON.stringify(results,null,2));await browser.close();
