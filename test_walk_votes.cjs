// Run with Playwright and an optional path to the extracted teacher file.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const { pathToFileURL } = require('node:url')
const path = require('node:path')
const file = pathToFileURL(path.resolve(process.argv[2] || 'classroom/walk-votes.html')).href

;(async () => {
  const browser = await chromium.launch()
  try {
    for (const [locale, width] of [['vi',320],['en',390],['vi',768],['en',1360]]) {
      const page = await browser.newPage({locale,offline:true,viewport:{width,height:860}})
      const errors = []
      page.on('request', r => { if (r.url() !== file) errors.push(r.url()) })
      page.on('pageerror', e => errors.push(e.message))
      await page.addInitScript(() => {
        Object.defineProperty(navigator, 'clipboard', {value:{
          writeText: async text => {
            if (!window.allowCopy) throw new Error('denied')
            window.copied = text
          }
        }})
      })
      await page.goto(file)
      const $ = id => page.locator('#'+id)
      const en = locale === 'en'
      assert.equal(await page.locator('html').getAttribute('lang'),locale)
      assert(await $('results').isHidden())
      await $('size').fill('20')
      assert.match(await $('draft').inputValue(),/Walk to Grasp/)
      const draft = await $('draft').inputValue()
      for (let i=1;i<=6;i++) {
        assert(await $('results').isHidden())
        await $('v'+i).fill(String([18,7,2,0,1,7][i-1]))
      }
      assert.match(await $('summary').innerText(),/101\s*\/\s*120/)
      assert.equal(await page.locator('#prompts li').count(),2)
      assert.deepEqual(await page.locator('#prompts li').evaluateAll(rows=>rows.map(r=>r.dataset.trial)),['2','6'])
      assert.equal(await page.locator('.revote input').count(),2)
      await $('again2').fill('2')
      await $('again6').fill('8')
      assert.match(await $('change2').innerText(),/13\/20 → 18\/20 \(\+5\)/)
      assert.match(await $('change6').innerText(),/13\/20 → 12\/20 \(-1\)/)
      assert.match(await $('summary').innerText(),/101\/120/)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      if(process.env.SHOTS)await page.screenshot({path:process.env.SHOTS+'/revote-'+width+'.png',fullPage:true})
      assert.equal(await $('draft').inputValue(),draft)
      assert.equal(await $('contact').getAttribute('href'),'https://vnrobo.com'+(en?'/en':'')+'/contact?interest=classes-projects#name')
      await $('copy').click()
      assert.equal(await $('draft').evaluate(e=>e.value.slice(e.selectionStart,e.selectionEnd)),draft)
      await page.evaluate(()=>{window.allowCopy=true})
      await $('copy').click()
      assert.equal(await page.evaluate(()=>window.copied),draft)
      await $('language').click()
      assert.equal(await $('v6').inputValue(),'7')
      assert.equal(await $('again2').inputValue(),'2')
      assert.match(await $('change2').innerText(),/13\/20 → 18\/20/)
      for (const invalid of ['21','-2','1e1','2.5']) {
        await $('again2').fill(invalid)
        assert.equal(await $('again2').getAttribute('aria-invalid'),'true')
        assert(!((await $('change2').innerText()).includes('→')))
      }
      await $('again2').fill('7')
      assert.match(await $('change2').innerText(),/13\/20 → 13\/20 \(0\)/)
      await $('v1').fill('17')
      assert.equal(await $('again2').inputValue(),'')
      assert.equal(await $('change6').innerText(),'')
      assert.notEqual(await $('draft').inputValue(),draft)
      await $('language').click()
      for (const bad of ['', '21', '2.5', '-1', '1e1', '<b>']) {
        await $('v1').fill(bad)
        assert(await $('results').isHidden())
        assert.equal(await $('summary').innerText(),'')
      }
      await $('size').fill('0')
      assert(await $('support').isHidden())
      assert.equal(await $('draft').inputValue(),'')
      await $('size').fill('999')
      await page.evaluate(()=>{
        for(let mask=0;mask<64;mask++){
          for(let i=0;i<6;i++)document.querySelector('#v'+(i+1)).value=mask&(1<<i)?'999':'0'
          document.querySelector('#v1').dispatchEvent(new Event('input',{bubbles:true}))
          const correct=6-(mask^1).toString(2).split('1').length+1
          if(!document.querySelector('#summary').innerText.includes((999*correct)+'/5994'))throw Error('mask '+mask)
        }
      })
      await $('v1').fill('0')
      assert.equal(await page.locator('#prompts li').count(),6)
      for(let i=1;i<=6;i++)await $('again'+i).fill(i===1?'999':'0')
      for(let i=1;i<=6;i++)assert.match(await $('change'+i).innerText(),/0\/999 → 999\/999 \(\+999\)/)
      if(process.env.SHOTS)await page.pdf({path:process.env.SHOTS+'/tie-'+width+'.pdf',format:'A4'})
      await $('size').fill('1')
      assert(await $('results').isHidden())
      for(let i=1;i<=6;i++)await $('v'+i).fill(i===1?'1':'0')
      assert.match(await $('summary').innerText(),/6\/6/)
      assert.equal(await page.locator('#prompts li').count(),0)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      if(process.env.SHOTS){
        await page.screenshot({path:process.env.SHOTS+'/votes-'+width+'.png',fullPage:true})
        await page.pdf({path:process.env.SHOTS+'/votes-'+width+'.pdf',format:'A4'})
      }
      await $('reset').click()
      assert(await $('results').isHidden())
      assert(await $('support').isHidden())
      assert.equal(await $('size').inputValue(),'')
      for(let i=1;i<=6;i++)assert.equal(await $('v'+i).inputValue(),'')
      assert.deepEqual(errors,[])
      await page.close()
      console.log(locale,width,'64 verdict patterns, mixed votes, language, privacy and reset passed')
    }
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
