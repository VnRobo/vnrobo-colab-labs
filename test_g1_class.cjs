// Run offline with Playwright, Chromium and Poppler installed.
const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const {execFileSync} = require('node:child_process')
const {pathToFileURL} = require('node:url')
const path = require('node:path')
;(async () => {
  const browser = await chromium.launch()
  try {
    for (const [locale,width] of [['vi',320],['en',390],['vi',768],['en',1280]]) {
      const page = await browser.newPage({locale,viewport:{width,height:850}, offline:true})
      const errors = []
      page.on('pageerror', e => errors.push(e.message))
      page.on('request', r => { if (!r.url().startsWith('file:')) errors.push(r.url()) })
      await page.goto(pathToFileURL(process.argv[2] || path.join(__dirname,'g1-class.html')).href)
      const $ = id => page.locator('#'+id)
      const fit = async () => assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      await fit()
      assert.equal(await page.locator('html').getAttribute('lang'),locale)
      assert.deepEqual(await page.locator('#plan a').evaluateAll(a => a.map(v=>v.href)),
        ['phieu-hoc-vien-vi.pdf','student-worksheet-en.pdf','du-lieu-g1-vi-en.pdf'].map(f=>
          process.argv[3]==='--offline-kit' ? new URL(f,page.url()).href : 'https://app.vnrobo.com/worksheets/g1/'+f))
      if (process.env.SHOTS) await page.screenshot({path:path.join(process.env.SHOTS,'class-'+width+'.png'),fullPage:true})
      for (const [vi,en,devices,pairs,online,cards,pages] of [
        [12,5,6,8,6,3,3],[0,1,0,0,0,1,1],[6,0,8,3,3,0,1],
        [4,3,0,3,0,4,2],[12,8,10,10,10,0,4],[501,498,999,499,500,0,167],
      ]) {
        await $('vi').fill(String(vi))
        await $('en').fill(String(en))
        await $('devices').fill(String(devices))
        for (const lang of [locale,locale==='vi'?'en':'vi']) {
          const prefix = lang==='vi'?'':'/en'
          assert.equal(await $('preview').getAttribute('href'),'https://app.vnrobo.com'+prefix+'/lab-preview')
          assert.equal(await $('contact').getAttribute('href'),'https://vnrobo.com'+prefix+'/contact?interest=classes-projects#name')
          assert.equal(await $('contact').getAttribute('target'),'_blank')
          assert.equal(await $('contact').getAttribute('rel'),'noopener noreferrer')
          const draft = await $('draft').inputValue()
          assert.deepEqual(draft.replace('G1','').match(/\d+/g).map(Number),[20,vi+en,vi,en,...(devices?[devices,cards]:[])])
          assert(draft.includes(lang==='vi'?'giảng viên':'instructor guide'))
          if (!devices) assert(draft.includes(lang==='vi'?'bằng giấy':'on paper'))
          assert(await $('print').isEnabled())
          assert(await $('plan').isVisible())
          const numbers = async id => (await $(id).textContent()).match(/\d+/g).map(Number)
          assert.deepEqual(await numbers('summary'),[vi+en,pairs,...((vi+en)%2?[1]:[]),...(lang==='vi'?[vi+en+pages,4]:[4,vi+en+pages])])
          assert.deepEqual(await numbers('allocation'),[online,cards])
          assert.deepEqual(await page.locator('li b').evaluateAll(a=>a.map(v=>Number(v.textContent))),[vi,en,pages])
          await fit()
          await $('language').click()
        }
      }
      await page.evaluate(() => Object.defineProperty(navigator,'clipboard',{configurable:true,value:{
        writeText: async text => { window.copied = text },
      }}))
      await $('copy').click()
      assert.equal(await page.evaluate(()=>window.copied),await $('draft').inputValue())
      await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:undefined}))
      await $('copy').click()
      assert(await $('draft').evaluate(el=>document.activeElement===el && el.selectionStart===0 && el.selectionEnd===el.value.length))
      const pdf = await page.pdf({preferCSSPageSize:true})
      const info = execFileSync('pdfinfo',['-'],{input:pdf,encoding:'utf8'})
      assert.match(info,/Pages:\s+1\b/)
      assert.match(info,/\(A4\)/)
      const text = execFileSync('pdftotext',['-','-'],{input:pdf,encoding:'utf8'})
      assert(!text.includes('instructor guide') && !text.includes('giảng viên'))
      assert(text.includes('1166') && text.includes('lab-preview') && text.includes('13–20'))
      for (const bad of ['', '-1','1.2','1e2','1000','NaN']) {
        await $('devices').fill(bad)
        assert(await $('support').isHidden())
        assert.equal(await $('draft').inputValue(),'')
        assert.equal(await $('status').textContent(),'')
        assert(await $('plan').isHidden() && await $('print').isDisabled() && await $('error').isVisible())
      }
      await $('devices').fill('0')
      await $('vi').fill('502')
      assert(await $('plan').isHidden())
      await $('vi').fill('0')
      await $('en').fill('0')
      assert(await $('plan').isHidden())
      await $('en').fill('1')
      assert(await $('plan').isVisible())
      assert.deepEqual(errors,[])
      console.log(locale,width,'planner, offline, A4 and validation passed')
      await page.close()
    }
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
