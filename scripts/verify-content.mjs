import {chromium} from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const content=JSON.parse(fs.readFileSync('content/portfolio.json'));const redirects=JSON.parse(fs.readFileSync('content/redirects.json'));const origin=process.env.PORTFOLIO_URL||'http://127.0.0.1:5174';
const routes=['/','/about','/case-study','/services','/contact','/playground','/journal',...content.projects.map(x=>'/case-study/'+x.slug),...content.articles.map(x=>'/journal/'+x.slug)];
const browser=await chromium.launch();const report=[];const errors=[];
const forbidden=/mental health|therapist|salon|HIPAA|Northlight Consulting|lost work decreased|sample content|shipped mobile product|BUY NUDGE/i;
try {
 for(const width of (process.env.NAV_ONLY ? [] : [1440,390])){
  const p=await browser.newPage({viewport:{width,height:950}});p.on('pageerror',e=>errors.push(e.message));
  for(const route of routes){
   const res=await p.goto(origin+route,{waitUntil:'domcontentloaded'});assert.equal(res.status(),200,route);await p.waitForTimeout(route==='/'?2500:400);
   await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=1000){scrollTo(0,y);await new Promise(r=>setTimeout(r,10))}});await p.waitForTimeout(150);
   const state=await p.evaluate(()=>({text:document.body.innerText,overflow:document.documentElement.scrollWidth>innerWidth+1,broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src),links:[...document.querySelectorAll('a[href]')].map(a=>a.href)}));
   assert(!forbidden.test(state.text),route+' stale template copy');assert(!state.overflow,route+' horizontal overflow');assert.deepEqual(state.broken,[],route+' broken images');
   const project=content.projects.find(x=>route==='/case-study/'+x.slug);if(project){assert(state.text.includes(project.sections[0].heading));assert(state.links.includes(project.externalUrl));}
   const article=content.articles.find(x=>route==='/journal/'+x.slug);if(article)assert(state.text.includes(article.sections[2].heading));
   if(route==='/contact')assert(state.links.includes('https://www.linkedin.com/in/biradhwaj/'));
   if(route==='/'||route==='/case-study')assert(!/MAR 19|MAR 2,|JAN 2,/.test(state.text),'Invented project dates');
   report.push({width,route,status:res.status(),overflow:state.overflow,broken:state.broken});fs.writeFileSync('reference/content-verification.json',JSON.stringify(report,null,2));console.log('PASS',width,route);
  }
  await p.close();
 }
 const p=await browser.newPage({viewport:{width:1440,height:950}});p.on('pageerror',e=>errors.push(e.message));
 // Exercise CMS lookups after navigation, with no detail-page SSR cache.
 await p.goto(origin+'/case-study',{waitUntil:'domcontentloaded'});await p.waitForTimeout(500);
 for(const project of content.projects){
  await p.locator('a[href$="/case-study/'+project.slug+'"]').first().click();await p.waitForURL('**/case-study/'+project.slug);await p.waitForTimeout(500);assert((await p.locator('body').innerText()).includes(project.sections[0].heading));
  await p.getByRole('link',{name:/^Case study$/i}).click();await p.waitForURL('**/case-study');await p.waitForTimeout(200);
 }
 await p.getByRole('link',{name:/^Journal$/i}).click();await p.waitForURL('**/journal');await p.waitForTimeout(400);
 for(const article of content.articles){
  await p.locator('a[href$="/journal/'+article.slug+'"]').first().click();await p.waitForURL('**/journal/'+article.slug);await p.getByText(article.sections[2].heading,{exact:true}).waitFor({state:'attached'});assert((await p.locator('body').innerText()).includes(article.sections[2].heading));console.log('PASS client article',article.slug);
  await p.getByRole('link',{name:/^Journal$/i}).click();await p.waitForURL('**/journal');await p.waitForTimeout(200);
 }
 console.log('PASS all project and journal client navigation');
 for(const [from,to] of Object.entries(redirects)) {await p.goto(origin+from,{waitUntil:'domcontentloaded'});await p.waitForURL('**'+to);}
 console.log('PASS legacy redirects');assert.deepEqual(errors,[],'Browser runtime errors');
 await p.goto(origin+'/case-study/gridpe',{waitUntil:'domcontentloaded'});await p.waitForTimeout(700);await p.screenshot({path:'reference/gridpe-content-review.png'});
 await p.goto(origin+'/journal/designing-clear-fintech-flows',{waitUntil:'domcontentloaded'});await p.waitForTimeout(700);await p.screenshot({path:'reference/journal-content-review.png'});
 if(report.length)fs.writeFileSync('reference/content-verification.json',JSON.stringify(report,null,2));
}finally{await browser.close();}
