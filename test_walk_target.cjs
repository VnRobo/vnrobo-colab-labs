// Run with Playwright. An optional argument points to the extracted student file.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const { pathToFileURL } = require('node:url')
const url = pathToFileURL(path.resolve(process.argv[2] || 'classroom/walk-target.html')).href

;(async () => {
  const browser = await chromium.launch()
  try {
    for (const [locale, width] of [['vi', 320], ['en', 390], ['vi', 768], ['en', 1280]]) {
      const ctx = await browser.newContext({ locale, viewport: {width, height: 850}, offline: true, hasTouch: width < 500 })
      const p = await ctx.newPage()
      const errors = []
      p.on('pageerror', e => errors.push(e.message))
      p.on('request', req => { if (req.url() !== url) errors.push(req.url()) })
      await p.goto(url)
      const text = id => p.locator('#'+id).innerText()
      const vi = locale === 'vi'
      const pass = vi ? 'Đạt' : 'Pass'
      const fail = vi ? 'Trượt' : 'Fail'
      const fits = async () => assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      assert.equal(await text('axisTag'), pass)
      assert.equal(await text('radialTag'), fail)
      assert.match(await text('dist'), /11[.,]31 mm/)
      assert.equal(await p.locator('#lesson').getAttribute('href'), 'https://vnrobo.com'+(vi?'':'/en')+'/blog/wbm-walk-to-grasp-9-precision-placement')
      await fits()
      if (process.env.SHOTS) await p.screenshot({path:path.join(process.env.SHOTS,'map-'+width+'.png'), fullPage:true})
      const target = await p.evaluate(() => {
        const at = new DOMPoint(-60,-80).matrixTransform(document.getElementById('plot').getScreenCTM())
        return [at.x, at.y]
      })
      if (width < 500) await p.touchscreen.tap(...target)
      else {
        const box = await p.locator('#dot').boundingBox()
        await p.mouse.move(box.x+box.width/2, box.y+box.height/2)
        await p.mouse.down()
        await p.mouse.move(...target, {steps:5})
        await p.mouse.up()
      }
      assert.equal(await text('coords'), '(-6, 8) mm')
      assert.equal(await text('radialTag'), pass)
      await p.locator('#y').press('ArrowRight')
      assert.equal(await text('radialTag'), fail)
      // Independent oracle for the complete slider domain, including both boundaries.
      const mismatch = await p.evaluate(({pass,fail}) => {
        const get = id => document.getElementById(id)
        for (let x=-14;x<=14;x++) for(let y=-14;y<=14;y++) {
          get('x').value=x
          get('y').value=y
          get('y').dispatchEvent(new Event('input'))
          const square = x>=-10 && x<=10 && y>=-10 && y<=10
          const circle = x*x+y*y <= 100
          for (const [name,ok] of [['axisTag',square],['radialTag',circle],['a',square],['r',circle]]) {
            if (get(name).textContent !== (ok?pass:fail)) return [x,y,name]
          }
        }
        return null
      }, {pass,fail})
      assert.equal(mismatch,null)
      await p.click('#reset')
      assert.equal(await text('coords'), '(8, 8) mm')
      for (const perfect of [false,true]) {
        for (const [i,choice] of [0,1,3,0,1].entries()) {
          await p.click('#next')
          assert.equal(await p.isVisible('#recap'),false)
          assert.equal(await p.locator('#rows li').count(),0)
          assert.equal(await text('axisTag'),'')
          assert.equal(await text('radialTag'),'')
          assert.equal(await p.isVisible('#rules'),false)
          assert.equal(await p.isVisible('#next'),false)
          assert.equal(await p.isVisible('#controls'),false)
          const coords = await text('coords')
          await p.locator('#plot').click()
          assert.equal(await text('coords'),coords)
          const buttons = p.locator('#options button')
          await buttons.nth(perfect?choice:2).click()
          assert.equal(await p.locator('#options button:disabled').count(),4)
          assert((await text('verdict')).includes(await buttons.nth(choice).innerText()))
          const score = (perfect?i+1:0)+'/'+(i+1)
          await p.click('#lang')
          assert((await text('mode')).endsWith(score))
          assert.equal(await text('coords'),coords)
          await p.click('#lang')
          await fits()
        }
        assert((await text('why')).includes(perfect?'5/5':'0/5'))
        await p.click('#reviewJump')
        assert.equal(await p.locator('#rows li').count(),5)
        assert.equal(await p.locator('#rows .wrong').count(),perfect?0:5)
        const expected = perfect?'5/5':'0/5'
        assert((await text('recapTitle')).endsWith(expected))
        const original = await text('rows')
        assert(original.includes('X² + Y² = 100 mm²'))
        assert(original.includes('101 > 100 mm²'))
        assert(original.includes('98 < 100 mm²'))
        await p.click('#lang')
        assert.notEqual(await text('rows'),original)
        assert((await text('recapTitle')).endsWith(expected))
        await p.click('#lang')
        assert.equal(await text('rows'),original)
        await p.click('#reviewJump')
        await fits()
        if (process.env.SHOTS && !perfect) {
          const prefix = path.join(process.env.SHOTS,'recap-'+width)
          await p.locator('#recap').screenshot({path:prefix+'.png'})
          await p.pdf({path:prefix+'.pdf',format:'A4',preferCSSPageSize:true})
        }
        const [download] = await Promise.all([p.waitForEvent('download',{timeout:5000}),p.click('#save')])
        assert.equal(download.suggestedFilename(),'walk-target-'+locale+'.txt')
        const raw = fs.readFileSync(await download.path(),'utf8')
        assert(raw.includes(expected))
        assert(raw.includes(await text('hint')))
        assert((await text('hint')).includes(perfect ? (vi?'Thử thách':'Extra challenge') : '1.'))
        assert(!/https?:|file:|@|\uFFFD/.test(raw))
        assert.equal(raw.split('X² + Y² = ').length,6)
        for(const line of await p.locator('#rows li b, #rows li p').allTextContents()) assert(raw.includes(line))
        if (perfect && process.env.SHOTS) await p.screenshot({path:path.join(process.env.SHOTS,'score-'+width+'.png'),fullPage:true})
        await p.click('#next')
        assert.equal(await text('coords'),'(8, 8) mm')
        assert.equal(await p.isVisible('#controls'),true)
        await p.locator('#rows button').nth(1).click()
        assert.equal(await text('coords'),'(10, -1) mm')
        await p.locator('#y').press('ArrowRight')
        assert.equal(await text('radialTag'),pass)
        assert.equal(await text('rows'),original)
        if (perfect) {
          await p.click('#clearReport')
          assert.equal(await p.isVisible('#recap'),false)
          assert.equal(await p.locator('#rows li').count(),0)
          assert.equal(await p.isVisible('#reviewJump'),false)
          assert.equal(await p.locator('#recapTitle').textContent(),'')
          assert.equal(await p.locator('#hint').textContent(),'')
        }
      }
      for (const answer of [0,0,3,2,1]) {
        await p.click('#next')
        await p.locator('#options button').nth(answer).click()
      }
      assert((await text('recapTitle')).endsWith('3/5'))
      assert((await text('hint')).includes('2.'))
      assert.deepEqual(await p.locator('#rows .wrong').allTextContents().then(rows=>rows.map(v=>v.match(/\d/)[0])),['2','4'])
      await p.reload()
      assert.equal(await p.isVisible('#recap'),false)
      assert.equal(await p.locator('#rows li').count(),0)
      assert.deepEqual(errors,[])
      console.log(locale,width,'841 positions, pointer, keyboard, 0/5, 3/5, 5/5, local review and download offline OK')
      await ctx.close()
    }
  } finally { await browser.close() }
})().catch(error => { console.error(error); process.exitCode=1 })
