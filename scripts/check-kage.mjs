import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const browser=await chromium.launch();
const results=[];
try {
 for(const width of [1440,390]) {
  const page=await browser.newPage({viewport:{width,height:1000}});
  const errors=[];
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  page.on('pageerror',e=>errors.push(e.message));
  for(const route of ['/','/about','/case-study','/case-study/meridian-health','/case-study/stylebook','/case-study/homestead','/case-study/north-light','/services','/contact']) {
   await page.goto('http://127.0.0.1:5174'+route,{waitUntil:'networkidle'});
   await page.waitForTimeout(route==='/'?7000:700);
   const text=await page.locator('body').innerText();
   assert(!/Bejaman|Chicago, IL|BUY\s*NUDGE|Meridian Health|StyleBook|Homestead|North Light/.test(text),route+' old content');
   assert.equal(await page.locator('a[href*="buy.polar"]').count(),0);
   if(route==='/'){
    for(const title of ['Biradhwaj','Grid.Pe','eSIM CRM','System Studio','Design System'])assert(text.toLowerCase().includes(title.toLowerCase()),title);
    if(width===1440)assert(text.includes('BENGALURU, KA'));
    await page.screenshot({path:`reference/kage-home-${width}.png`});
   }
   const state=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth+1,broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src),projectImages:[...document.images].filter(i=>i.src.includes('/assets/work/')&&!i.src.includes('portrait')).map(i=>i.getAttribute('src'))}));
   assert(!state.overflow,route+' overflow');assert.equal(state.broken.length,0,route+' broken images');
   if(route.startsWith('/case-study'))assert(state.projectImages.length>0,route+' project images');
   results.push({route,width,...state});console.log('PASS',width,route);
  }
  assert.deepEqual(errors,[]);
  await page.close();
 }
 await fs.writeFile('reference/kage-verification.json',JSON.stringify(results,null,2));
} finally {await browser.close();}
