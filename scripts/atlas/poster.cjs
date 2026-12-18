// Run with NODE_PATH pointing to the Playwright runtime. Requires Chrome.
const {chromium}=require('playwright');
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
(async()=>{
  const root=path.resolve(__dirname,'../..'),browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1587,height:1122}});
    await page.goto(pathToFileURL(path.join(root,'reports/evolution/atlas/SRAM_DCIM_交互路线图.html')).href);
    await page.emulateMedia({media:'print'});
    if(await page.locator('.stop').count()!==34) throw Error('Incomplete atlas');
    const target=path.join(root,'output/pdf/SRAM_DCIM_技术演进一页图.pdf');
    fs.mkdirSync(path.dirname(target),{recursive:true});
    await page.pdf({path:target,format:'A3',landscape:true,preferCSSPageSize:true,printBackground:true});
    console.log(target);
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
