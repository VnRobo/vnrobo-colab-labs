// Run with Playwright and Chromium installed. Pass the Python notebook results on stdin.
const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {pathToFileURL} = require('node:url')
const expected = JSON.parse(fs.readFileSync(0, 'utf8'))
;(async () => {
  const browser = await chromium.launch()
  try {
    for (const [locale,width] of [['vi',320],['en',390],['vi',768],['en',1280]]) {
      const ctx = await browser.newContext({locale,viewport:{width,height:900},offline:true})
      const page = await ctx.newPage()
      const errors = []
      page.on('request',req=>{if(!req.url().startsWith('file:')) errors.push(req.url())})
      page.on('pageerror',error=>errors.push(error.message))
      await page.goto(pathToFileURL(__dirname+'/g1-sampling.html').href)
      const $ = id => page.locator('#'+id)
      const fit = async () => assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      await fit()
      assert.equal(await page.locator('html').getAttribute('lang'),locale)
      assert.equal(await page.locator('circle').count(),2)
      for (const [key,rows] of Object.entries(expected)) {
        const [step,start] = key.split('/')
        const peak = Math.max(...rows.map(([,d])=>Math.abs(d)))
        for (const guess of ['','0','10','20']) {
          await $('step').selectOption(step)
          await $('start').selectOption(start)
          await $('guess').selectOption(guess)
          await $('run').click()
          const result = await $('result').textContent()
          assert.equal(/Đúng rồi|Correct/.test(result),guess===String(peak))
          assert.equal(/thấp quá|Too low/.test(result),guess!=='' && Number(guess)<peak)
          assert.equal(/cao quá|Too high/.test(result),Number(guess)>peak)
          if (peak) assert(result.includes(rows.find(([,d])=>Math.abs(d)===peak)[0]+' ms'))
          assert.equal(await page.locator('circle').count(),rows.length)
        }
        assert.deepEqual(await $('readings').evaluate(el=>Array.from(el.rows,r=>Array.from(r.cells,c=>Number(c.textContent)))),rows.map(([t,d])=>[t,700+d,d]))
        await fit()
      }
      assert.equal(await page.locator('#trials tr').count(),8)
      assert(await $('insight').isVisible())
      await $('lang').click()
      const prefix = locale==='en'?'':'/en'
      assert.equal(await $('preview').getAttribute('href'),'https://app.vnrobo.com'+prefix+'/lab-preview#lab-preview-worksheet')
      assert.equal(await $('contact').getAttribute('href'),'https://vnrobo.com'+prefix+'/contact?interest=classes-projects#name')
      await $('lang').click()
      await $('step').selectOption('100')
      assert.equal(await $('result').textContent(),'')
      await $('guess').selectOption('10')
      await $('run').click()
      await page.locator('summary').click()
      await fit()
      if (process.env.SHOTS) await page.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true})
      await $('reset').click()
      assert(await $('history').isHidden())
      assert(await $('samples').isHidden())
      assert.equal(await page.locator('polyline').count(),0)
      assert.deepEqual(errors,[])
      await ctx.close()
      console.log(locale,width,'offline OK')
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
