/* Browser QA and reproducible screenshot deliverables; no test framework needed. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require(process.argv[2] || 'playwright');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'output/playwright/mockups');
fs.mkdirSync(output, { recursive: true });

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, reducedMotion: 'reduce' });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => {
    if (response.status() >= 400 && !response.url().endsWith('/favicon.ico')) errors.push(`${response.status()} ${response.url()}`);
  });
  const pages = ['home', 'projects', 'resume', '404'];
  const results = [];
  for (const theme of ['studio', 'dark', 'light']) {
    for (const name of pages) {
      await page.goto(`http://127.0.0.1:4173/mockups/${theme}/${name}/`, { waitUntil: 'networkidle' });
      await page.addStyleTag({ content: '.mockup-bar{display:none!important}' });
      await page.evaluate(() => document.fonts.ready);
      await page.locator('.hero-preview, .project-image').evaluateAll(images => Promise.all(images.map(image => {
        image.loading = 'eager';
        return image.decode();
      })));
      await page.locator('body').screenshot({ path: path.join(output, `${name}-${theme}-full.png`) });
      await page.screenshot({ path: path.join(output, `${name}-${theme}.png`) });
      assert.equal(await page.locator('h1').count(), 1, `${theme}/${name}: one H1`);
      for (const width of [1440, 1280, 768, 390, 360]) {
        await page.setViewportSize({ width, height: width < 768 ? 844 : 1000 });
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
        assert.equal(overflow, false, `${theme}/${name} overflows at ${width}px`);
        const croppedImages = await page.locator('.hero-preview, .project-image').evaluateAll(images => images.filter(image => {
          const rect = image.getBoundingClientRect();
          if (!rect.width || !rect.height) return false;
          // srcset density correction rounds naturalWidth/naturalHeight; compare
          // against the source dimensions and allow one pixel for thumbnail rounding.
          const sourceRatio = Number(image.getAttribute('height')) / Number(image.getAttribute('width'));
          return Math.abs(rect.height - rect.width * sourceRatio) > 1;
        }).map(image => image.alt));
        assert.deepEqual(croppedImages, [], `${theme}/${name}: screenshots preserve original proportions at ${width}px`);
      }
      if (theme === 'dark') {
        await page.setViewportSize({ width: 390, height: 844 });
        await page.screenshot({ path: path.join(output, `${name}-dark-mobile.png`), fullPage: true });
      }
      await page.setViewportSize({ width: 1440, height: 1000 });
      results.push(`${theme}/${name}: responsive and rendered`);
    }
  }

  await page.goto('http://127.0.0.1:4173/projects/', { waitUntil: 'networkidle' });
  assert.equal(await page.locator('.work-grid .work-card').count(), 17);
  assert.deepEqual(await page.locator('.site-header nav a').allTextContents(), ['Projects', 'Resume']);
  assert.equal(await page.locator('.site-header .brand').getAttribute('href'), '/');
  assert.equal(await page.locator('.site-header .brand img').evaluate(img => img.complete && img.naturalWidth > 0), true);
  await page.getByRole('button', { name: 'Ecommerce', exact: true }).click();
  assert.equal(await page.locator('.work-grid .work-card:visible').count(), 3);
  await page.getByRole('button', { name: 'Websites', exact: true }).click();
  assert.equal(await page.locator('.work-grid .work-card:visible').count(), 9);
  await page.getByRole('button', { name: 'All projects', exact: true }).click();
  await page.getByRole('button', { name: 'Preview images of Aquila', exact: true }).click();
  assert.equal(await page.locator('#imageModal').evaluate(el => el.open), true);
  await page.getByRole('button', { name: 'Next image', exact: true }).click();
  assert.equal(await page.locator('#modalStatus').textContent(), '2 of 6');
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#imageModal').evaluate(el => el.open), false);
  assert.equal(await page.locator('button[data-preview="aquila"]').first().evaluate(el => el === document.activeElement), true, 'Dialog restores focus');

  await page.goto('http://127.0.0.1:4173/projects/', { waitUntil: 'networkidle' });
  assert.equal(await page.locator('[data-buy-template]').count(), 8);
  await page.locator('[data-buy-template="Jerezee Construction"]').click();
  assert.equal(await page.locator('#templateChat').evaluate(el => el.open), true);
  await page.locator('#templateChatMessage').fill('Hello Lester, I would like to customize Jerezee.');
  assert.match(await page.locator('#templateWhatsAppLink').getAttribute('href'), /Hello%20Lester/);
  await page.keyboard.press('Escape');

  await page.goto('http://127.0.0.1:4173/#projects', { waitUntil: 'networkidle' });
  assert.equal(new URL(page.url()).pathname, '/projects/', 'Original hash link resolves');
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'dark', 'Refined dark is the default');
  await page.getByRole('button', { name: 'Switch to light theme', exact: true }).click();
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'light');
  await page.reload({ waitUntil: 'networkidle' });
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'light', 'Theme persists');
  await page.getByRole('link', { name: 'Resume', exact: true }).first().click();
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'light', 'Theme persists across pages');
  await page.getByRole('button', { name: 'Switch to dark theme', exact: true }).click();
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'dark', 'Switch returns to dark without studio');
  await page.getByRole('link', { name: 'Lester home', exact: true }).click();
  assert.equal(new URL(page.url()).pathname, '/', 'Logo returns to landing page');
  await page.screenshot({ path: path.join(root, 'output/playwright/home-refined-dark.png') });
  for (const legacy of ['building/', 'templates/', '#building', '#templates']) {
    await page.goto('http://127.0.0.1:4173/' + legacy, { waitUntil: 'networkidle' });
    await page.waitForURL('**/projects/');
    assert.equal(await page.locator('.work-grid .work-card').count(), 17, `${legacy}: combined projects preserved`);
  }

  await page.goto('http://127.0.0.1:4173/resume/', { waitUntil: 'networkidle' });
  const pdf = await page.getByRole('link', { name: 'Download PDF' }).getAttribute('href');
  assert.equal((await context.request.get('http://127.0.0.1:4173' + pdf)).status(), 200);
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: path.join(root, 'output/playwright/resume-print-preview.pdf'), format: 'A4', printBackground: false, preferCSSPageSize: true });

  const noJs = await browser.newContext({ javaScriptEnabled: false });
  for (const name of pages.filter(p => p !== '404')) {
    const staticPage = await noJs.newPage();
    await staticPage.goto(`http://127.0.0.1:4173/${name === 'home' ? '' : name + '/'}`);
    assert.equal(await staticPage.locator('h1:visible').count(), 1, `${name}: readable without JS`);
    if (name === 'projects') assert.equal(await staticPage.locator('.work-card:visible').count(), 17);
    await staticPage.close();
  }
  await noJs.close();
  assert.deepEqual(errors, [], 'No JS errors or broken local requests');
  results.push('Filters, gallery controls, Escape and focus restoration, template inquiry, legacy links, persistent theme, PDF, print, and no-JS content passed.');
  fs.writeFileSync(path.join(root, 'output/playwright/verification.json'), JSON.stringify({ results, errors, mockups: 12, projects: 17, viewports: [1440, 1280, 768, 390, 360] }, null, 2) + '\n');
  console.log(results.join('\n'));
  await browser.close();
})().catch(error => { console.error(error); process.exit(1); });
