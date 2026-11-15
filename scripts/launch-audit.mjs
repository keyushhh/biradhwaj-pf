import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const origin=process.env.PORTFOLIO_URL||'http://127.0.0.1:4174';
const content=JSON.parse(fs.readFileSync('content/portfolio.json'));
const routes=['/','/about','/case-study','/services','/contact','/journal','/playground',...content.projects.map(p=>'/case-study/'+p.slug),...content.articles.map(a=>'/journal/'+a.slug)];
const widths=process.env.AUDIT_WIDTHS?process.env.AUDIT_WIDTHS.split(',').map(Number):[320,390,768,1024,1440,1920];
const results=[];const problems=[];const b=await chromium.launch();fs.mkdirSync('reference/launch',{recursive:true});
try{
 for(const width of widths){
  const page=await b.newPage({viewport:{width,height:900}});let errors=[],badResponses=[];page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.url().startsWith(origin)&&r.status()>=400)badResponses.push({url:r.url(),status:r.status()})});
  for(const route of routes){
   errors=[];badResponses=[];
   const response=await page.goto(origin+route,{waitUntil:'domcontentloaded'});await page.waitForFunction(()=>[...document.querySelectorAll('a,form')].some(e=>Object.keys(e).some(k=>k.startsWith('__reactProps'))));await page.waitForTimeout(route==='/'?7000:700);
   await page.evaluate(async()=>{await document.fonts.ready;for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,18));}});await page.waitForTimeout(200);
   const state=await page.evaluate(()=>{
    const visible=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'};
    return {text:document.body.innerText,overflow:document.documentElement.scrollWidth>innerWidth+1,broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.currentSrc||i.src),links:[...document.querySelectorAll('a[href]')].filter(visible).map(a=>({label:a.innerText,href:a.href})),gallery:[...document.querySelectorAll('img[src*="/gallery/"]')].map(i=>i.getAttribute('src')),clipped:[...document.querySelectorAll('p,h1,h2,h3,h4,h5,input,textarea,button')].filter(e=>visible(e)&&e.getBoundingClientRect().width>innerWidth+3).map(e=>({tag:e.tagName,text:e.textContent.slice(0,60),width:e.getBoundingClientRect().width})),title:document.title,description:document.querySelector('meta[name="description"]')?.content}
   });
   const faults=[];if(response.status()!==200)faults.push('HTTP '+response.status());if(state.overflow)faults.push('Document overflow');if(state.broken.length)faults.push('Broken images');if(errors.length)faults.push('JS errors');if(badResponses.length)faults.push('Failed local requests');if(/&(?:amp|lt|gt|quot);/i.test(state.text))faults.push('Visible HTML entity');if(/mental health|therapist|salon|HIPAA|sample content|BUY NUDGE|\bFramer\b/i.test(state.text))faults.push('Template copy');if(state.clipped.length)faults.push('Oversized content');
   for(const link of state.links){const u=new URL(link.href);if(u.origin!==origin)continue;let pathname=decodeURIComponent(u.pathname);if(pathname==='/'||pathname==='/index.html')continue;const file=path.join('dist',pathname);if(!fs.existsSync(file)&&!fs.existsSync(file+'.html')&&!fs.existsSync(path.join(file,'index.html')))faults.push('Missing link '+pathname);}
   const project=content.projects.find(p=>route==='/case-study/'+p.slug);if(project){if(state.gallery.length!==project.gallery.length||new Set(state.gallery).size!==project.gallery.length)faults.push('Wrong gallery');if(!state.text.includes(project.sections[0].heading))faults.push('Missing project content');}
   const article=content.articles.find(a=>route==='/journal/'+a.slug);if(article&&!state.text.includes(article.sections[2].heading))faults.push('Missing article content');
   if(route==='/contact'&&!/WHERE TO FIND YOU/i.test(state.text))faults.push('Missing contact form');
   if(route==='/about'&&!state.text.includes('Chillibreeze'))faults.push('Missing biography');
   if(route==='/services'&&!/CODED PROTOTYPING/i.test(state.text))faults.push('Missing services');
   const entry={width,route,status:response.status(),faults,errors,badResponses,broken:state.broken,clipped:state.clipped,links:state.links,title:state.title,description:state.description};results.push(entry);if(faults.length)problems.push(entry);console.log(faults.length?'FAIL':'PASS',width,route,faults.join('; '));
   if([390,768,1440].includes(width)&&['/','/contact','/services','/case-study/gridpe','/case-study/system-studio'].includes(route)){await page.evaluate(()=>scrollTo(0,0));await page.waitForTimeout(500);await page.screenshot({path:'reference/launch/'+width+'-'+(route.replaceAll('/','_')||'home')+'.png'});}
   fs.writeFileSync('reference/launch/audit.json',JSON.stringify({origin,results,problems},null,2));
  }
  await page.close();
 }
 console.log('TOTAL',results.length,'FAILURES',problems.length);
}finally{await b.close()}
if(problems.length)process.exitCode=1;
