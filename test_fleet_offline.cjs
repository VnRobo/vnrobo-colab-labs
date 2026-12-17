// With Playwright Chromium installed, pipe python test_fleet_offline.py into this test.
const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {pathToFileURL} = require('node:url')
const expected = JSON.parse(fs.readFileSync(0,'utf8'))
assert.equal(expected.length,1111)
;(async()=>{
  const browser = await chromium.launch()
  try {
    for (const [locale,width] of [['vi',320],['en',390],['vi',768],['en',1280]]) {
      const ctx = await browser.newContext({offline:true,locale,viewport:{width,height:900}})
      const p = await ctx.newPage()
      const errors = []
      p.on('pageerror', e => errors.push(e.message))
      p.on('request', r => { if (!r.url().startsWith('file:')) errors.push(r.url()) })
      await p.goto(pathToFileURL(process.argv[2] || __dirname+'/fleet-triage.html').href)
      const at = id => p.locator('#'+id)
      const fit = async () => assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      assert.equal(await p.locator('html').getAttribute('lang'),locale)
      assert(await at('lab').isHidden())
      assert.deepEqual(await p.evaluate(()=>Array.from({length:1111},(_,i)=>{
        const age=Math.floor(i/101), charge=i%101
        return [age,charge,alerts(age,charge)]
      })),expected)
      await at('r1').click()
      assert.match(await at('feedback').innerText(),/Thử nhìn|Check the timestamps/)
      assert.equal(await p.locator('li').count(),3)
      assert.match(await p.locator('li').first().innerText(),/AMR-02/)
      await fit()
      if (process.env.SHOTS) await p.screenshot({path:process.env.SHOTS+'/fleet-'+width+'.png',fullPage:true})
      const checkReplay = async (lang, battery, age) => {
        const prefix = lang === 'en' ? '/en' : ''
        assert.equal(await at('sample').getAttribute('href'), 'https://app.vnrobo.com'+(prefix || '/')+'#fleet-sample/'+battery+'/'+age)
        assert.equal(await at('quote').getAttribute('href'), 'https://vnrobo.com'+prefix+'/contact?interest=fleet-quote#name')
        const args = ' -I first_ping.py --preview '+battery+' --age-minutes '+age
        assert.equal(await at('win').textContent(), 'py -3'+args)
        assert.equal(await at('unix').textContent(), 'python3'+args)
      }
      await p.locator('summary').click()
      await fit()
      await checkReplay(locale,9,6)
      await p.evaluate(() => {
        const prefix = document.documentElement.lang === 'en' ? '/en' : '/'
        for (let age=0;age<=10;age++) {
          for (let battery=0;battery<=100;battery++) {
            el('age').value=age
            el('battery').value=battery
            update()
            const args=' -I first_ping.py --preview '+battery+' --age-minutes '+age
            if (el('sample').href !== 'https://app.vnrobo.com'+prefix+'#fleet-sample/'+battery+'/'+age ||
                el('win').textContent !== 'py -3'+args || el('unix').textContent !== 'python3'+args)
              throw Error(args)
          }
        }
        el('age').value=6
        el('battery').value=9
        update()
      })
      await at('age').press('ArrowLeft')
      assert.match(await p.locator('li .critical').locator('..').innerText(),/AMR-01/)
      await at('battery').press('ArrowRight')
      assert.equal(await p.locator('li .critical').count(),0)
      await at('language').click()
      await checkReplay(locale==='vi'?'en':'vi',10,5)
      assert(await at('unix').isVisible())
      assert.equal(await at('battery').inputValue(),'10')
      assert.equal(await at('age').inputValue(),'5')
      assert.equal(await at('connect').getAttribute('href'),'https://app.vnrobo.com'+(locale==='vi'?'/en':'')+'/onboarding/robot')
      await fit()
      await at('age').press('ArrowRight')
      await at('battery').press('End')
      await at('fresh').click()
      assert.equal(await at('age').inputValue(),'0')
      assert.equal(await p.locator('li').count(),1)
      assert.match(await p.locator('li').innerText(),/AMR-02/)
      await checkReplay(locale==='vi'?'en':'vi',100,0)
      await at('reset').click()
      assert(await at('lab').isHidden())
      await at('r2').press('Enter')
      assert(await at('unix').isHidden())
      await checkReplay(locale==='vi'?'en':'vi',9,6)
      assert.match(await at('feedback').innerText(),/Đúng|Correct/)
      assert.equal(await at('age').inputValue(),'6')
      assert.equal(await at('battery').inputValue(),'9')
      await fit()
      assert.deepEqual(errors,[])
      await ctx.close()
      console.log(locale,width,'1111 rankings and offline exercise passed')
    }
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
