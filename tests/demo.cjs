// Browser test for the real model showcase.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const base = process.env.PREVIEW_URL || 'http://127.0.0.1:4862';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME});
 try {
   for (const width of [1366,390]) {
     const page=await browser.newPage({viewport:{width,height:844}});
     const errors=[];page.on('pageerror',error=>errors.push(error.message));
     await page.goto(base);
     await page.getByLabel('Sample properties').selectOption('0');
     await page.getByRole('button',{name:'Predict',exact:true}).click();
     await page.getByRole('heading',{name:'Estimated price'}).waitFor();
     assert.equal(await page.getByTestId('price').innerText(),'₹ 1.50 Cr');
     assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
     assert.deepEqual(errors,[]);
     await page.close();
     console.log('PASS original model prediction',width);
   }
 } finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
