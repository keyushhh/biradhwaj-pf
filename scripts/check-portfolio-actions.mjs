import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
const browser=await chromium.launch();
try {
 const p=await browser.newPage({viewport:{width:1440,height:1000},acceptDownloads:true});
 await p.goto((process.env.PORTFOLIO_URL||'http://127.0.0.1:5174')+'/about',{waitUntil:'domcontentloaded'});
 await p.waitForTimeout(700);
 await p.getByRole('link',{name:'Story',exact:true}).click();
 await p.waitForFunction(()=>window.scrollY>300);
 console.log('PASS: About story tab scrolls to section');
 await p.locator('[data-framer-name="Resume"]:visible').hover();
 const downloadEvent=p.waitForEvent('download');
 await p.locator('.framer-mrzwkm-container:visible').click();
 const download=await downloadEvent;
 assert.equal(download.suggestedFilename(),'Biradhwaj-Senapati-Resume.pdf');
 const bytes=await fs.readFile(await download.path());
 const original=await fs.readFile('public/downloads/Biradhwaj-Senapati-Resume.pdf');
 assert.equal(createHash('sha256').update(bytes).digest('hex'),createHash('sha256').update(original).digest('hex'));
 assert.equal(bytes.subarray(0,5).toString(),'%PDF-');
 console.log('PASS: Resume download matches supplied PDF exactly');
 for(const [name,path] of [['Case study','/case-study'],['Services','/services'],['Journal','/journal'],['Playground','/playground'],['About','/about']]){
  await p.getByRole('link',{name:new RegExp('^'+name+'$','i')}).click();await p.waitForURL('**'+path);await p.waitForTimeout(1000);assert((await p.locator('body').innerText()).length>300);console.log('PASS: navigation to '+name);
 }
 await p.getByRole('link',{name:/^Journal$/i}).click();await p.waitForURL('**/journal');
 await p.locator('a[href*="/journal/"]').first().click();await p.waitForURL(/\/journal\/.+/);await p.waitForTimeout(1000);console.log('PASS: journal article opens');
}finally{await browser.close();}
