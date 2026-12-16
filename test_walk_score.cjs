// Run with Playwright Chromium installed. Optionally supply the downloaded HTML path.
const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const assert = require('node:assert/strict');
const lab = pathToFileURL(process.argv[2] || __dirname + '/walk-score.html').href;

(async () => {
  const browser = await chromium.launch();
  try {
    for (const [locale,width] of [['vi',320],['en',390],['vi',768],['en',1360]]) {
      const context = await browser.newContext({ offline:true, viewport:{width,height:910} });
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      page.on('request', req => { if (req.url() !== lab) errors.push(req.url()); });
      await page.goto(lab);
      const by = id => page.locator('#' + id);
      if (locale === 'en') await by('lang').click();
      assert.equal(await page.locator('html').getAttribute('lang'), locale);
      assert.equal(await by('check').isDisabled(), true);
      assert.equal(await by('result').isVisible(), false);
      const compare = by('comparison');
      assert.equal(await compare.count(), 1);
      assert.equal(await compare.isVisible(), false);
      const cards = page.locator('article');
      assert.equal(await cards.count(), 6);
      for (let i = 0; i < 6; i++) {
        assert.equal(await by('check').isDisabled(), true);
        await cards.nth(i).locator('button').nth(i ? 1 : 0).click();
      }
      await by('check').click();
      const total = () => by('total').textContent();
      assert.match(await total(), /6\/6.*1\/6/);
      assert.match(await by('prefix').textContent(), /5.*5.*4.*4/);
      assert.equal(await page.locator('.miss').count(), 0);
      assert.equal(await page.evaluate(() => document.activeElement.id), 'result');
      assert.equal(await page.evaluate(() => document.body.scrollWidth <= innerWidth), true);
      if (process.env.SHOTS) await page.screenshot({path:process.env.SHOTS+'/walk-'+width+'.png',fullPage:true});
      await by('lang').click();
      assert.match(await total(), /6\/6.*1\/6/);
      assert.equal(await page.locator('[aria-pressed=true]').count(), 6);
      await by('lang').click();
      await by('adjust').click();
      assert.equal(await page.evaluate(() => document.activeElement.id), 'deg');
      await by('deg').press('End');
      assert.match(await total(), /5\/6.*2\/6/);
      assert.equal(await cards.nth(2).locator('.miss').count(), 1);
      assert.match(await by('baseline').innerText(), /10 mm.*5°.*1\/6/);
      assert.match(await by('current').innerText(), /10 mm.*15°.*2\/6/);
      assert.match(await by('changes').innerText(), /3.*(Trượt|Fail).*→.*(Đạt|Pass)/);
      await by('lang').click();
      assert.match(await by('changes').innerText(), locale === 'vi' ? /Trial 3/ : /Lượt 3/);
      await by('lang').click();
      await by('mm').press('Home');
      assert.match(await by('changes').innerText(), /1.*(Đạt|Pass).*→.*(Trượt|Fail)/);
      assert.match(await by('current').innerText(), /0\/6/);
      assert.equal(await page.evaluate(() => document.body.scrollWidth <= innerWidth), true);
      await by('restore').click();
      assert.match(await total(), /6\/6.*1\/6/);
      assert.equal(await by('deg').inputValue(), '5');
      assert.equal(await by('mm').inputValue(), '10');
      assert.equal(await by('restore').isDisabled(), true);
      for (let i = 0; i < 6; i++) await by('deg').press('ArrowRight');
      assert.match(await by('changes').innerText(), /không đổi|No change/i);
      await by('deg').press('ArrowRight');
      assert.match(await by('changes').innerText(), /3.*→/);
      if (process.env.SHOTS) await compare.screenshot({path:process.env.SHOTS+'/compare-'+width+'.png'});
      await cards.nth(2).locator('button').first().click();
      assert.equal(await by('result').isVisible(), false);
      assert.equal(await compare.isVisible(), false);
      await by('check').click();
      assert.match(await total(), /6\/6.*2\/6/);
      assert.match(await by('baseline').innerText(), /12°.*2\/6/);
      await by('mm').press('Home');
      assert.match(await by('changes').innerText(), /1.*→.*3.*→/s);
      await by('reset').click();
      assert.equal(await compare.isVisible(), false);
      assert.equal(await by('mm').inputValue(), '10');
      assert.equal(await by('deg').inputValue(), '5');
      assert.equal(await page.locator('[aria-pressed=true]').count(), 0);
      assert.equal(await by('result').isVisible(), false);
      assert.equal(await by('check').isDisabled(), true);
      const prefix = locale === 'vi' ? '' : '/en';
      assert.equal(await by('lab').getAttribute('href'), 'https://app.vnrobo.com'+prefix+'/lab-preview#height-task');
      assert.equal(await by('read').getAttribute('href'), 'https://vnrobo.com'+prefix+'/blog/wbm-walk-to-grasp-1-baseline-why-wholebody');
      const counts = await page.evaluate(() => {
        const results = [];
        for (let x = 1; x <= 15; x++) for (let y = 1; y <= 15; y++) {
          document.querySelector('#mm').value = x;
          document.querySelector('#deg').value = y;
          results.push(trials.map(score));
        }
        return results;
      });
      for (const [index,reasons] of counts.entries()) {
        const mm = Math.floor(index/15)+1, deg = index%15+1;
        assert.deepEqual(reasons, [
          mm >= 3 && deg >= 2 ? 'pass' : 'outside', 'release',
          mm >= 3 && deg >= 12 ? 'pass' : 'outside', 'assisted', 'carry', 'missing',
        ]);
      }
      assert.deepEqual(errors, []);
      await context.close();
      console.log(locale, width, '225 threshold combinations and offline exercise passed');
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
