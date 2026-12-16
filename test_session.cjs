// Run with Playwright available. Pass the extracted teacher/session.html for release checks.
const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const {pathToFileURL} = require('node:url')
const fs = require('node:fs')
const url = pathToFileURL(process.argv[2] || __dirname+'/classroom/session.html').href

;(async () => {
  const browser = await chromium.launch()
  try {
    for (const [locale,width] of [['vi',320],['en',390],['vi',1280],['en',768]]) {
      const page = await browser.newPage({locale,viewport:{width,height:840},offline:true})
      const errors = []
      page.on('request', req => { if (!req.url().startsWith('file:')) errors.push(req.url()) })
      page.on('pageerror', error => errors.push(error.message))
      await page.addInitScript(() => {
        Object.defineProperty(navigator, 'clipboard', {value:{
          writeText: async text => {
            if (!window.allowCopy) throw new Error('denied')
            window.copied = text
          }
        }})
      })
      await page.goto(url)
      const $ = id => page.locator('#'+id)
      const en = locale === 'en'
      assert.equal(await page.locator('html').getAttribute('lang'),locale)
      assert(await $('support').isHidden())
      for (const [n,pairs,trio,groups] of [[1,0,false,1],[2,1,false,1],[3,0,true,1],[4,2,false,2],[5,1,true,2],[999,498,true,499]]) {
        await $('vi').fill(String(n))
        const plan = await $('plan').innerText()
        if (n===1) assert(plan.includes(en?'Individual':'cá nhân'))
        else assert(plan.includes(en?'Pairs: '+pairs:pairs+' cặp'))
        assert.equal(plan.includes(en?'group of three':'nhóm ba'),trio)
        assert(plan.includes((en?'Paper only: ':'chỉ dùng giấy: ')+groups+'.'))
      }
      for (const value of ['','-1','1.5','1e2','1000','<b>']) {
        await $('vi').fill(value)
        assert(await $('support').isHidden())
        assert(await $('print').isDisabled())
        assert.equal(await $('draft').inputValue(),'')
      }
      await $('en').fill('8')
      await $('vi').fill('992')
      assert(await $('support').isHidden())
      await $('vi').fill('17')
      await $('devices').fill('3')
      assert((await $('plan').innerText()).includes(en?'Paper only: 9.':'chỉ dùng giấy: 9.'))
      const text = await $('draft').inputValue()
      for (const part of ['25','17','8','3',en?'15-minute':'15 phút']) assert(text.includes(part))
      assert.equal(await $('contact').getAttribute('href'),'https://vnrobo.com'+(en?'/en':'')+'/contact?interest=classes-projects#name')
      await $('copy').click()
      assert.equal(await $('draft').evaluate(e=>e.value.slice(e.selectionStart,e.selectionEnd)),text)
      await page.evaluate(()=>{window.allowCopy=true})
      await $('copy').click()
      assert.equal(await page.evaluate(()=>window.copied),text)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      if (process.env.SHOTS) {
        await page.screenshot({path:process.env.SHOTS+'/session-'+locale+'-'+width+'.png',fullPage:true})
        await page.pdf({path:process.env.SHOTS+'/session-'+locale+'-'+width+'.pdf',format:'A4'})
      }
      await $('language').click()
      assert((await $('draft').inputValue()).includes(en?'15 phút':'15-minute'))
      assert.equal(await $('vi').inputValue(),'17')
      await $('devices').fill('999')
      assert((await $('plan').innerText()).includes(en?'chỉ dùng giấy: 0.':'Paper only: 0.'))
      if(process.argv[2]) {
        for (const href of await page.locator('a[href^="student/"]').evaluateAll(nodes=>nodes.map(n=>n.href))) {
          assert(fs.existsSync(new URL(href)))
        }
      }
      assert.deepEqual(errors,[])
      await page.close()
      console.log(locale,width,'offline session OK')
    }
  } finally { await browser.close() }
})().catch(error=>{console.error(error);process.exitCode=1})
