// With the static site running, regenerate print, social cards and gallery strips.
const { chromium } = require('playwright');
const sharp = require('sharp');
const fs = require('node:fs');
const path = require('node:path');
const base = process.env.PORTFOLIO_URL || 'http://127.0.0.1:4367/';

async function exportAssets() {
  const browser = await chromium.launch({ executablePath:process.env.CHROME_PATH });
  try {
    const page = await browser.newPage({viewport:{width:1200,height:630},reducedMotion:'reduce'});
    const go = async route => {
      await page.goto(base+route);
      await page.evaluate(() => document.fonts.ready);
    };
    await go('resume/');
    await page.pdf({path:'pdf/Lester-Ivan-Dalaguit.pdf',format:'A4',tagged:true,printBackground:true,preferCSSPageSize:true});
    await go('');
    await page.addStyleTag({content:`
      .mast,.intro-links,.work,.about,footer,.work-jump,#gesture{display:none!important}
      .badge-layout{height:630px}
      .rig{width:300px;margin:58px auto 42px 45%}
      .pendulum{transform:rotate(4deg)!important}
      .greeting h1{font-size:84px}
      .greeting h1+p{font-size:24px}`});
    for (const [file,label] of [['home','Lester Ivan<br>Dalaguit'],['projects','Projects'],['resume','Resume'],['404','404']]) {
      await page.evaluate(([file,label])=>{
        if (file!=='home') document.querySelector('h1').innerHTML=label+'<span class="stop"></span>';
        if (file!=='home') document.querySelector('.kicker').textContent='Lester Ivan Dalaguit';
      },[file,label]);
      await page.screenshot({path:'assets/og/'+file+'.png'});
    }
    await go('projects/');
    const projects = await page.evaluate(()=>JSON.parse(document.getElementById('gallery-data').textContent));
    fs.mkdirSync('assets/strips',{recursive:true});
    for (const [id,record] of Object.entries(projects)) {
      if (record.images.length<2) continue;
      const frames = await Promise.all(record.images.map(async (image,i) => ({
        input:await sharp(decodeURIComponent(image.src)).resize(176,88).png().toBuffer(),
        left:176*i,top:0
      })));
      await sharp({create:{width:frames.length*176,height:88,channels:3,background:'#fff'}})
        .composite(frames).webp({quality:84}).toFile(path.join('assets/strips',id+'.webp'));
    }
  } finally { await browser.close(); }
}
exportAssets().catch(error=>{console.error(error);process.exitCode=1;});
