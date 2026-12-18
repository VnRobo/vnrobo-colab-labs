const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const path = require('node:path');
const file = pathToFileURL(process.argv[2] || path.join(__dirname,'fleet-battery.html')).href;
const oracle = process.env.FLEET_ORACLE ? require(process.env.FLEET_ORACLE) :
  Array.from({length:101},(_,i)=>i<10?'critical':i<20?'warning':'normal');

(async()=>{
  const browser = await chromium.launch();
  try {
    for(const [width,lang] of [[320,'vi'],[390,'en'],[768,'vi'],[1360,'en']]){
      const context = await browser.newContext({offline:true,viewport:{width,height:900},serviceWorkers:'block'});
      const traffic=[], errors=[];
      context.on('request',r=>{ if(r.url()!==file) traffic.push(r.url()); });
      const p = await context.newPage();
      p.on('pageerror',e=>errors.push(e.message));
      p.setDefaultTimeout(5000);
      await p.goto(file);
      if(lang==='en') await p.click('#lang');
      assert.equal(await p.locator('html').getAttribute('lang'),lang);
      const fits=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      const threshold=p.locator('#threshold');
      const compare=async(expected)=>{
        assert.deepEqual(await p.locator('#comparison tbody tr').evaluateAll(
          tr=>tr.map(r=>[...r.cells].map(c=>c.textContent))),expected);
      };
      await compare([['20%','4','1','6'],['25%','5','1','5']]);
      await threshold.selectOption('30');
      await compare([['20%','4','1','6'],['30%','6','1','4']]);
      await p.click('#lang');
      assert.equal(await threshold.inputValue(),'30');
      await p.click('#lang');
      const compareCSV=async nums=>{
        await p.locator('#file').setInputFiles({name:'private.csv',mimeType:'text/csv',
          buffer:Buffer.from('batteryLevel\n'+nums.join('\n'))});
        await p.waitForFunction(n=>document.querySelectorAll('#rows tr').length===n,nums.length);
        assert.equal(await threshold.inputValue(),'25');
      };
      await compareCSV([20,10,9,45]);
      await compare([['20%','2','1','2'],['25%','3','1','1']]);
      await fits();
      if(process.env.SHOTS) await p.locator('#comparison').screenshot({path:path.join(process.env.SHOTS,width+'-compare.png')});
      await compareCSV([19,20,19,25,24,30,29]);
      await compare([['20%','2','2','1'],['25%','4','2','1']]);
      await threshold.selectOption('15');
      await compare([['20%','2','2','1'],['15%','0','0','—']]);
      await threshold.selectOption('30');
      await compare([['20%','2','2','1'],['30%','6','2','1']]);
      assert.deepEqual(await p.locator('#stats strong').allTextContents(),['0','2','5']);
      await compareCSV([25,24]);
      await compare([['20%','0','0','—'],['25%','1','1','2']]);
      assert.match(await p.textContent('#delta'),/Chỉ ngưỡng thử|Only the trial/);
      await compareCSV([19,20,19]);
      await compare([['20%','2','2','1'],['25%','3','1','1']]);
      await threshold.selectOption('15');
      await p.click('#reset');
      assert.equal(await threshold.inputValue(),'25');
      const rows=p.locator('#rows tr');
      assert.equal(await rows.count(),12);
      await fits();
      if(process.env.SHOTS) await p.screenshot({path:path.join(process.env.SHOTS,'battery-'+width+'.png'),fullPage:true});
      const upload=async data=>{
        const [chooser]=await Promise.all([p.waitForEvent('filechooser'),p.click('#pick')]);
        await chooser.setFiles({name:'private.csv',mimeType:'text/csv',buffer:Buffer.from(data)});
      };
      const episodes=async expected=>{
        assert.deepEqual(await p.locator('#episodes tr').evaluateAll(rs=>rs.map(r=>
          Array.from(r.cells,c=>c.textContent))),expected);
      };
      await episodes([['6–9','5%','10']]);
      const result=p.locator('#result');
      const reading=p.locator('#reading');
      const age=p.locator('#age');
      assert.equal(await reading.inputValue(),'8 · 9%');
      await p.click('#limit');
      assert.equal(await result.getAttribute('class'),'critical');
      await age.press('ArrowRight');
      assert.equal(await age.inputValue(),'301');
      assert.match(await result.textContent(),lang==='vi'?/Mất tín hiệu.*9%.*Chưa biết/:/No heartbeat.*9%.*unknown/);
      await p.click('#lang');
      assert.equal(await age.inputValue(),'301');
      assert.equal(await reading.inputValue(),'8 · 9%');
      await p.click('#lang');
      await fits();
      await p.locator('#replay').screenshot({path:path.join(process.env.SHOTS||'/tmp',width+'-replay.png')});
      await episodes([['6–9','5%','10']]);
      await upload('batteryLevel\n20\n10\n9\n45\n19');
      await p.waitForFunction(()=>document.querySelectorAll('#rows tr').length===5);
      assert.equal(await reading.inputValue(),'5 · 19%');
      assert.equal(await age.inputValue(),'0');
      await episodes([['2–3','9%','4'],['5','19%',lang==='vi'?'Chưa thấy':'None yet']]);
      await p.check('#filter');
      await episodes([['2–3','9%','4'],['5','19%',lang==='vi'?'Chưa thấy':'None yet']]);
      await p.click('#lang');
      await episodes([['2–3','9%','4'],['5','19%',lang==='vi'?'None yet':'Chưa thấy']]);
      await p.click('#lang');
      await upload('batteryLevel\n'+('19\n20\n').repeat(100));
      await p.waitForFunction(()=>document.querySelectorAll('#episodes tr').length===100);
      await fits();
      await upload('\ufeff"batteryLevel"\r\n'+oracle.map((_,i)=>'"'+i+'"').join('\r\n')+'\r\n');
      await p.waitForFunction(()=>document.querySelectorAll('#rows tr').length===101);
      assert.deepEqual(await p.locator('#rows span').evaluateAll(ns=>ns.map(n=>n.className)),oracle);
      assert.deepEqual(await p.locator('#stats strong').allTextContents(),['10','10','81']);
      assert.equal(await p.locator('circle').count(),101);
      const matrix=await p.evaluate(()=>{
        const pick=document.getElementById('reading');
        return Array.from(pick.options,(_,i)=>{
          pick.selectedIndex=i;
          pick.dispatchEvent(new Event('change'));
          const states=[];
          for (const id of ['fresh','limit','late']) {
            document.getElementById(id).click();
            const result=document.getElementById('result');
            states.push([result.className,result.textContent.includes(i+'%'),result.querySelector('strong').textContent.includes('%')]);
          }
          return states;
        });
      });
      assert.deepEqual(matrix,oracle.map(level=>[[level,true,true],[level,true,true],['warning',true,false]]));
      await p.check('#filter');
      assert.equal(await rows.count(),20);
      await p.click('#lang');
      assert.equal(await rows.count(),20);
      await p.click('#lang');
      await fits();
      await upload('batteryLevel\n45');
      await p.waitForFunction(()=>document.querySelectorAll('#rows tr').length===1);
      await p.check('#filter');
      assert(await p.isVisible('#empty'));
      await compare([['20%','0','0','—'],['25%','0','0','—']]);
      await episodes([]);
      assert(await p.isHidden('#episodeList'));
      for(const bad of ['batteryLevel\n9\nsecret','a,b\n3,4','batteryLevel','batteryLevel\n-1','batteryLevel\n101',
        'batteryLevel\n4.3','batteryLevel\n2\n\n','batteryLevel\n'+'5\n'.repeat(201),'7'.repeat(8193),[255]]){
        await upload(bad);
        await p.locator('#alert').waitFor();
        if(String(bad).includes('secret')) assert.match(await p.textContent('#alert'),/3/);
        assert.equal(await rows.count(),0);
        assert.equal(await result.textContent(),'');
        assert.equal(await p.locator('#alternatives tr').count(),0);
        assert.equal(await p.textContent('#delta'),'');
        assert.equal(await reading.locator('option').count(),0);
        await episodes([]);
        assert.equal(await p.locator('circle').count(),0);
        assert(!/private.csv|secret/.test(await p.textContent('body')));
        await p.click('#reset');
        assert.equal(await rows.count(),12);
      }
      await upload('batteryLevel\n'+'0\n'.repeat(200));
      await p.waitForFunction(()=>document.querySelectorAll('#rows tr').length===200);
      await episodes([['1–200','0%',lang==='vi'?'Chưa thấy':'None yet']]);
      await fits();
      const prefix=lang==='vi'?'':'/en';
      for (const [id,url] of Object.entries({
        compare:'https://app.vnrobo.com'+(prefix||'/')+'#fleet-sample',
        connect:'https://app.vnrobo.com'+prefix+'/onboarding/robot',
        contact:'https://vnrobo.com'+prefix+'/contact?interest=fleet-quote#name'
      })) assert.equal(await p.locator('#'+id).getAttribute('href'),url);
      await p.reload();
      assert.equal(await rows.count(),12);
      assert.deepEqual(traffic,[]);
      assert.deepEqual(errors,[]);
      await context.close();
      console.log(width,lang,'101 battery levels at 0, 300 and 301 seconds, invalid files, reset and offline OK');
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
