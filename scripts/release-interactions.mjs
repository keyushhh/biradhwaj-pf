import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const origin=process.env.PORTFOLIO_URL||'http://127.0.0.1:4174';
const b=await chromium.launch();const results=[];
async function ready(p){await p.waitForFunction(()=>[...document.querySelectorAll('a,form')].some(e=>Object.keys(e).some(k=>k.startsWith('__reactProps'))));await p.waitForTimeout(600)}
try{
 for(const width of [320,390,768,1440]){
  const p=await b.newPage({viewport:{width,height:900}});let requests=0;
  await p.route('https://formsubmit.co/**',async r=>{requests++;await r.fulfill({status:200,contentType:'application/json',body:'{"success":"false","message":"Please activate your form"}'})});
  await p.goto(origin+'/contact');await ready(p);
  await p.getByPlaceholder('hello@yourmail.com').fill('invalid-email');await p.getByPlaceholder('Tell me a story, or project idea...').fill('Mocked release verification.');await p.getByText(/^next$/i).click();await p.getByText(/^post this note$/i).waitFor({state:'visible'});await p.waitForTimeout(700);await p.getByText(/^post this note$/i).click();await p.getByText('Please enter a valid email address.').waitFor();assert.equal(requests,0);
  await p.getByPlaceholder('hello@yourmail.com').fill('preview@example.com');await p.getByText(/^post this note$/i).click();await p.getByText('Email delivery is awaiting inbox confirmation. Please try again after activation.').waitFor();await p.waitForTimeout(500);
  const status=await p.locator('[data-contact-status]').boundingBox();const submit=await p.getByText(/^post this note$/i).boundingBox();assert(status.y>=submit.y+submit.height,`Feedback overlaps controls at ${width}`);assert(await p.getByPlaceholder('hello@yourmail.com').inputValue()==='preview@example.com');await p.screenshot({path:`reference/launch/form-feedback-${width}.png`,fullPage:true});
  results.push(`Email validation and non-overlapping feedback at ${width}px`);
  if(width<810){
   await p.getByText(/^menu$/i).click();const journal=p.getByRole('link',{name:/^journal$/i});await journal.waitFor({state:'visible'});await journal.click();await p.waitForURL('**/journal');await ready(p);assert((await p.locator('body').innerText()).includes('Designing Clear Fintech Flows'));results.push(`Mobile menu navigation at ${width}px`);
  }
  await p.close();
 }
 const p=await b.newPage({viewport:{width:1440,height:900}});
 await p.goto(origin+'/case-study/gridpe');await ready(p);
 for(const slug of ['esim-crm','system-studio','design-system']){
  await p.getByRole('link',{name:/next project/i}).filter({visible:true}).click();await p.waitForURL('**/case-study/'+slug);await ready(p);assert((await p.locator('img[src*="/gallery/"]').count())>=5);results.push('Next-project navigation to '+slug);
 }
 for(const route of ['/about','/contact','/case-study/gridpe','/journal/designing-clear-fintech-flows']){
  const r=await p.goto(origin+route+'/');await ready(p);assert.equal(new URL(p.url()).pathname,route);assert.equal(r.status(),200);results.push('Trailing-slash route '+route);
 }
 const missing=await p.goto(origin+'/this-page-does-not-exist');assert.equal(missing.status(),404);results.push('Unknown URL returns HTTP 404');
 const redirects=JSON.parse(fs.readFileSync('content/redirects.json'));
 for(const [from,to] of Object.entries(redirects)){const r=await p.request.get(origin+from,{maxRedirects:0});assert.equal(r.status(),308);assert.equal(r.headers().location,to)}results.push('All legacy URLs redirect correctly');
 fs.writeFileSync('reference/launch/interactions.json',JSON.stringify(results,null,2));console.log(results.join('\n'));
}finally{await b.close()}
