const {chromium} = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const base = process.env.PORTFOLIO_URL || 'http://127.0.0.1:4367/';
const output = process.env.PORTFOLIO_QA || path.resolve('output/portfolio');
fs.mkdirSync(output, {recursive:true});

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    const page = await browser.newPage({ viewport:{width:1440,height:900} });
    const errors = [];
    page.setDefaultTimeout(6000);
    page.on('pageerror', e => errors.push(e.message));
    page.on('response', r => { if (r.status() >= 400) errors.push(r.url()); });
    const click = s => page.locator(s).first().click();
    const key = k => page.keyboard.press(k);
    const go = async (p='') => {
      await page.goto(base+p);
      await page.evaluate(() => document.fonts.ready);
    };
    const snap = name => page.screenshot({path:path.join(output,name+'.png')});
    const view = (width,height) => page.setViewportSize({width,height});
    await go();
    await page.waitForTimeout(1400);
    await snap('home');
    const badge = page.locator('.badge');
    const bounds = await badge.boundingBox();
    const x = bounds.x + bounds.width/2, y = bounds.y + bounds.height/2;
    await page.mouse.move(x,y);
    await page.mouse.down();
    await page.mouse.move(x+100,y,{steps:8});
    const swung = await badge.boundingBox();
    assert.ok(swung.x + swung.width/2 > x+40);
    await page.mouse.up();
    assert.equal(await page.getAttribute('.id-back','aria-hidden'),'true');
    await badge.press('Enter');
    await page.waitForTimeout(900);
    assert.equal(await page.getAttribute('.id-back','aria-hidden'),'false');
    await snap('badge-back');
    await badge.press('Space');
    await page.waitForTimeout(900);
    assert.equal(await page.getAttribute('.id-front','aria-hidden'),'false');
    await click('.theme');
    await page.waitForTimeout(850);
    assert.equal(await page.getAttribute('html','data-theme'),'dark');
    await snap('dark');
    await page.reload();
    assert.equal(await page.getAttribute('html','data-theme'),'dark');
    await page.emulateMedia({reducedMotion:'reduce'});
    await click('.theme');
    for (const id of ['interface','logic','data']) {
      if (!(await page.locator('#'+id).evaluate(d=>d.open))) await click('#'+id+' summary');
      assert.ok(await page.locator('#'+id).evaluate(d=>d.open));
    }
    await click('.work-jump');
    assert.ok(page.url().endsWith('#work'));
    await click('.mast nav a:last-child');
    assert.ok(page.url().endsWith('#contact'));
    await click('[data-copy]');
    await page.waitForFunction(()=>document.querySelector('.email span').textContent.length);
    await click('.end a:last-child');
    await click('.intro-links .primary');
    await page.waitForURL('**/projects/');
    await snap('projects');
    for (const [name,count] of Object.entries({Applications:5,Ecommerce:3,Websites:9,All:17})) {
      await click('[data-filter="'+name+'"]');
      assert.equal(await page.locator('.project:visible').count(),count);
    }
    const data = await page.evaluate(()=>JSON.parse(document.querySelector('#gallery-data').textContent));
    let count = 0, buys = 0;
    for (const [id,record] of Object.entries(data)) {
      const row = '[id="'+id+'"] ';
      if (await page.getAttribute(row+'.row','aria-expanded')==='false') await click(row+'.row');
      await click(row+'.actions [data-gallery]');
      assert.equal(await page.textContent('#project-title'),record.name);
      for (const [i,img] of record.images.entries()) {
        if (i) await key('ArrowRight');
        await page.locator('.viewer img').evaluate(el=>el.decode());
        assert.equal(await page.getAttribute('.original','href').then(decodeURI),decodeURI(base+img.src));
        assert.equal(await page.getAttribute('.viewer img','alt'),img.alt);
        count++;
      }
      if (record.images.length>1) {
        assert.equal(await page.locator('.strip button').count(),record.images.length);
        await click('.strip button:first-child');
        assert.ok((await page.textContent('#gallery [role=status]')).startsWith('1 /'));
        await key('ArrowLeft');
        await click('.next');
        assert.ok((await page.textContent('#gallery [role=status]')).startsWith('1 /'));
        await click('.prev');
        assert.ok((await page.textContent('#gallery [role=status]')).startsWith(record.images.length+' /'));
      } else assert.ok(await page.isHidden('.next'));
      if (count===6) await snap('gallery');
      await key('Escape');
      if (record.is_sample) {
        await click(row+'[data-buy-template]');
        assert.ok((await page.inputValue('textarea')).includes(record.name));
        await page.fill('textarea','Hello & thank you!');
        assert.equal(new URL(await page.getAttribute('#inquiry a','href')).searchParams.get('text'),'Hello & thank you!');
        await click('#inquiry .close');
        buys++;
      }
    }
    console.log(count, 'originals linked and gallery images decoded,',buys,'WhatsApp inquiries prepared without sending');
    assert.equal(count,80);
    assert.equal(buys,8);
    await go('projects/#tech-care');
    assert.equal(await page.getAttribute('#tech-care .row','aria-expanded'),'true');
    await page.waitForSelector('.stage[data-gallery="tech-care"]');
    await click('.stage');
    assert.equal(await page.textContent('#project-title'),'Tech Care');
    await click('#gallery .close');
    await click('.mast a[href="/resume/"]');
    await snap('resume');
    const [download] = await Promise.all([page.waitForEvent('download'),click('[download]')]);
    assert.ok(fs.readFileSync(await download.path()).subarray(0,5).toString()==='%PDF-');
    await page.evaluate(()=> window.print=()=>window.printCalled=true);
    await click('[data-print]');
    assert.ok(await page.evaluate(()=>window.printCalled));
    await page.pdf({path:path.join(output,'print.pdf'),format:'A4'});
    await click('.brand');
    assert.equal(page.url(),base);
    console.log('Badge controls, links, theme persistence, print handler, PDF and navigation passed');
    for (const [w,h] of [[320,640],[375,667],[390,844],[430,932],[768,1024],[820,1180],[1024,768],[1280,720],[1920,1080]]) {
      await view(w,h);
      for (const p of ['','projects/','resume/','404.html']) {
        await go(p);
        const over = await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
        if (over>0) errors.push(p+' @'+w+' overflow '+over);
        if ([390,820,1280].includes(w)) await snap((p.split('/')[0]||'home')+'-'+w);
        if (w===390 && p==='projects/') {
          await click('#tech-care .row');
          await click('#tech-care .mobile-preview');
          await click('.next');
          await click('#gallery .close');
        }
      }
    }
    console.log('Checked widths 320 through 1920 across 4 routes');
    assert.deepEqual(errors,[]);
  } finally {
    await browser.close();
  }
}
run().catch(error => {console.error(error);process.exitCode=1;});
