import { chromium } from 'playwright';
import fs from 'node:fs/promises';
const base = process.env.TEST_URL || 'http://127.0.0.1:5174';
const {routes} = JSON.parse(await fs.readFile('reference/manifest.json','utf8'));
const browser = await chromium.launch({headless:true});
const results=[];
for (const width of [1440,390]) {
  for (let start=0;start<routes.length;start+=4) {
    await Promise.all(routes.slice(start,start+4).map(async route=>{
      const page=await browser.newPage({viewport:{width,height:width===390?844:1000}});
      const errors=[],failed=[];
      page.on('pageerror',e=>errors.push(e.message));
      page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
      page.on('response',r=>{if(r.status()>=400)failed.push({url:r.url(),status:r.status()});});
      await page.goto(base+route,{waitUntil:'networkidle'});
      await page.waitForTimeout(route==='/'?7000:1500);
      await page.evaluate(async()=>{await document.fonts.ready;for(let y=0;y<document.body.scrollHeight;y+=700){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,70));}window.scrollTo(0,0);});
      await page.waitForTimeout(1200);
      const state=await page.evaluate(()=>({title:document.title,text:document.body.innerText.length,overflow:document.documentElement.scrollWidth>innerWidth+1,brokenImages:[...document.images].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.src),links:[...document.querySelectorAll('a')].map(a=>a.getAttribute('href')),forms:[...document.querySelectorAll('form')].map(f=>({action:f.action,inputs:[...f.querySelectorAll('input,textarea,button')].map(i=>({tag:i.tagName,type:i.type,name:i.name,text:i.textContent}))}))}));
      if(['/', '/about','/contact','/services','/play-ground','/case-study/meridian-health','/blog/ideas-need-silence'].includes(route))await page.screenshot({path:`reference/local-${route.replaceAll('/','-')||'home'}-${width}.png`,fullPage:true});
      const invalidLinks=state.links.filter(h=>h&&!/^(https?:|mailto:|tel:|#)/.test(h)).filter(h=>!routes.includes(new URL(h,base+route).pathname.replace(/\/$/,'')||'/'));
      results.push({route,width,errors,failed,invalidLinks,...state});
      console.log(JSON.stringify({route,width,errors,failed,overflow:state.overflow,broken:state.brokenImages.length,invalidLinks}));
      await page.close();
    }));
  }
}
await fs.writeFile('reference/verification.json',JSON.stringify(results,null,2));
await browser.close();

if(results.some(r=>r.errors.length||r.failed.length||r.brokenImages.length||r.invalidLinks.length||r.overflow))process.exitCode=1;
