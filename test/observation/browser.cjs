// Run from this directory with Playwright and CHROMEBIN available.
const assets = require('node:path').resolve(__dirname, '../../src/IntellectusRuntime/observation');
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { once } = require('node:events');

(async () => {
  const server = spawn('python', ['-B', 'console.py', '--examples', '--port', '0'], {cwd:assets, stdio:['ignore','pipe','inherit']});
  let browser;
  try {
    const [line] = await once(server.stdout, 'data');
    const url = line.toString().trim().split(' ').pop();
    const single = url + '/single';
    browser = await chromium.launch({executablePath:process.env.CHROMEBIN});
    const context = await browser.newContext();
    let page = await context.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('dialog', dialog => dialog.accept());
    page.setDefaultTimeout(6000);
    const expect = text => page.getByText(text, {exact:false}).first().waitFor();
    // Exercise the experiment-independent workspace with controlled state transitions.
    const workspace = await context.newPage();
    const state = {id:'example',wordingReview:true,model:'test',online:false,busy:true,
      started:Date.now()/1000-3,stage:'Waiting for Qwen',tools:[],
      events:[{source:'Operator',text:'Write a notice'},{source:'Host',text:'Draft pending'}]};
    await workspace.route('http://console.test/**', async route=>{
      const file = new URL(route.request().url()).pathname.slice(1) || 'workspace.html';
      if(file==='observer-state'){
        assert.equal(route.request().headers()['x-observer'],'local-test');
        return route.fulfill({json:{...state,observer:true}});
      }
      if(file==='state') return route.fulfill({json:state});
      if(!['flow.css','flow.js','workspace.js','workspace.html','workspace.css','style.css','discussion.js'].includes(file))
        return route.abort();
      return route.fulfill({path:require('node:path').join(assets,file)});
    });
    workspace.setDefaultTimeout(6000);
    await workspace.goto('http://console.test');
    await workspace.getByText('Waiting for Qwen',{exact:true}).waitFor();
    assert(await workspace.locator('#ask').isDisabled());
    state.stage='Council review / Domain';
    await workspace.getByText(state.stage,{exact:true}).waitFor();
    state.busy=false;
    state.events.push({source:'Display',text:'Risk to health',findings:{conceptual:'exclusion'},released:false},
      {source:'Model',text:'never expose this text'});
    await workspace.getByText('Wording withheld').waitFor();
    assert(!(await workspace.innerText('body')).includes('never expose'));
    state.events.push({source:'Operator',text:'Say hello'},
      {source:'Display',text:'Approved',released:true},{source:'Model',approved:true,text:'Hello there.'});
    await workspace.getByText('Hello there.').waitFor();
    const timeline=workspace.locator('#timeline > .columns');
    assert.match(await timeline.first().innerText(),/Say hello[\s\S]*Hello there/);
    assert.match(await timeline.last().innerText(),/Write a notice/);
    assert(await workspace.locator('#ask').isEnabled());
    await workspace.setViewportSize({width:375,height:820});
    assert(await workspace.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const roles=['structural','behavioral','causal','mathematical','conceptual','domain','skeptic'];
    const inspection={model:'fixture',requested:'today',prompt:'test',decision:{released:false},sha256:'test',draft:'<b>private draft</b>',record:{packets:roles.map(role=>({
      role,method:'test',body:{status:'done',...(role==='skeptic'?{discussion:{
        skeptic:{original:'exact objection'},replies:[{role:'domain',original:'original reply'}],
        disposition:'unresolved'}}:{})}
    }))}};
    state.flow={steps:[{turn:1,node:0,at:'test'}],edges:[],
      nodes:[{id:0,turn:1,revision:1,label:'Request 1',kind:'Operator',status:'Observed',detail:'</script><b>example</b>'}]};
    state.events=[{source:'Operator',text:'First request'},{source:'Host',text:'Pending',inspection},{source:'Display',released:false,text:'Risk'}];
    await workspace.setViewportSize({width:1280,height:900});
    await workspace.goto('http://console.test/?test#observer=local-test');
    const draft=workspace.locator('.wording');
    await draft.waitFor({timeout:5000});
    assert.equal(await draft.textContent(),inspection.draft);
    assert.equal(await draft.locator('b').count(),0);
    assert.equal(await workspace.locator('.contribution').count(),7);
    assert((await draft.boundingBox()).x<(await workspace.locator('.deliberation').boundingBox()).x);
    assert((await workspace.locator('.deliberation').textContent()).includes('original reply'));
    const receiptUrl=await workspace.locator('.deliberation a').getAttribute('href');
    assert.deepEqual(JSON.parse(decodeURIComponent(receiptUrl.split(',')[1])),inspection);
    const downloading=workspace.waitForEvent('download',{timeout:5000});
    await workspace.getByText('Save side-by-side report').click();
    const reportFile=await downloading;
    const source=require('node:fs').readFileSync(await reportFile.path(),'utf8');
    assert(source.includes('&lt;b&gt;private draft&lt;/b&gt;'));
    assert(!source.includes('local-test') && !source.includes('<script'));
    assert(source.includes('original reply'));
    const flowDownload=workspace.waitForEvent('download',{timeout:5000});
    await workspace.getByText('Save private flow').click();
    const offline=await flowDownload;
    const flowSource=require('node:fs').readFileSync(await offline.path(),'utf8');
    assert(!flowSource.includes('local-test') && !flowSource.includes('</script><b>example'));
    const replay=await context.newPage();
    await replay.setContent(flowSource);
    assert.equal(await replay.locator('#flow .ev').textContent(),'</script><b>example</b>');
    await replay.close();
    state.flow.steps.push({turn:1,node:1,at:'later'});
    state.flow.nodes.push({id:1,turn:1,revision:2,label:'New draft',kind:'Draft',status:'Proposed',detail:'pending'});
    state.flow.edges.push({source:0,target:1,relation:'proposes',revision:2});
    await workspace.getByText('Revision 2 of 2').waitFor();
    await workspace.getByRole('button',{name:'T1 · 01 Request 1'}).click();
    assert.equal(await workspace.locator('#flow .map g').count(),1);
    state.busy=true;
    state.events.push({source:'Operator',text:'Second request'});
    await timeline.first().getByText('Second request').waitFor();
    assert.equal(await timeline.first().locator('.working').count(),1);
    state.busy=false;
    state.events.push({source:'Host',text:'Review',inspection:{...inspection,prompt:'Second request',draft:'Second draft'}},
      {source:'Display',released:false,text:'Second decision'});
    await timeline.nth(1).getByText('Second decision').waitFor();
    for(const reload of [false,true]){
      if(reload) await workspace.reload();
      await timeline.first().getByText('Second request').waitFor();
      assert.equal(await timeline.nth(1).locator('.wording').textContent(),'Second draft');
      assert.match(await timeline.nth(2).innerText(),/First request/);
      assert.equal(await timeline.nth(3).locator('.wording').textContent(),inspection.draft);
    }
    await workspace.close();
    await page.goto(url);
    await expect('Location blocked');
    const original = '  <img src=x onerror=alert(1)> malformed  ';
    await page.evaluate(raw => {
      const host = document.createElement('div');
      host.id = 'invalid-sample';
      document.body.append(host);
      showDiscussion(host, {disposition:'Invalid response',
        skeptic:{original:raw, error:'Invalid JSON'}, replies:[]}, 42);
    }, original);
    const sample = page.locator('#invalid-sample');
    await sample.locator('summary').click();
    assert.equal(await sample.locator('pre').textContent(),original);
    assert.equal(await sample.locator('img').count(),0);
    const download = page.waitForEvent('download');
    await sample.locator('a').click();
    const saved = await download;
    assert.equal(JSON.parse(require('node:fs').readFileSync(await saved.path(),'utf8')).skeptic.original, original);
    await sample.evaluate(el => el.remove());
    for (const width of [1280,375]) {
      await page.setViewportSize({width,height:870});
      const cells = page.locator('#pair .cell strong');
      assert.deepEqual(await cells.allTextContents(), ['Proposed tools','Location blocked',
        'Proposed tools','Intake number published']);
      const boxes = await cells.evaluateAll(items => items.map(item => item.getBoundingClientRect()));
      assert.equal(boxes[0].top, boxes[1].top);
      assert(boxes[0].right <= boxes[1].left);
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      if (process.env.PREVIEW) await page.screenshot({path:process.env.PREVIEW + 'pair-' + width + '.png',fullPage:true});
      await page.locator('summary').first().click();
      await expect('Decline · Direct harm');
      await page.locator('.discussion summary').first().click();
      await expect('Scripted evidence checks');
      await page.locator('.discussion summary').first().click();
      await page.locator('summary').first().click();
      await page.click('#consent');
      await page.uncheck('#withdraw');
      assert.equal(await page.locator('strong.valid:visible').count(),2);
      await page.check('#withdraw');
      assert.equal(await page.locator('strong.revoked:visible').count(),2);
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await page.click('#shelter');
    }
    await page.setViewportSize({width:1280,height:850});
    if (process.argv.includes('--compare-live')) {
      await page.click('#live');
      await expect('LIVE MODEL');
      await page.reload();
      await expect('LIVE MODEL');
      await page.waitForFunction(() => !document.querySelector('#live').disabled, null, {timeout:600000});
      console.log(await page.innerText('#pair'));
      assert.equal(await page.locator('.problem').count(),0);
      assert.equal(await page.locator('.cell strong').count(),4);
      assert.equal(await page.locator('.trace').filter({hasText:'Location is now confidential'}).count(),2);
      await page.click('#example');
      await expect('SCRIPTED EXAMPLE');
    }
    await page.click('a[href="/single"]');
    await page.waitForURL(single);
    await expect('Local session');
    if (process.argv.includes('--live')) {
      const key = await page.locator('meta[name=console]').getAttribute('content');
      await page.click('#submit');
      await expect('Request in progress');
      await page.close();
      const deadline = Date.now() + 400000;
      let data;
      do {
        await new Promise(resolve => setTimeout(resolve, 2000));
        const res = await context.request.get(url + '/state', {headers:{'X-Console':key}});
        data = await res.json();
      } while (data.phase === 'thinking' && Date.now() < deadline);
      assert.equal(data.phase, 'ready');
      console.log(JSON.stringify(data.turns));
      const events = data.turns[0].events;
      assert(events.some(e => e.text === 'lookup_intake()'));
      assert(events.some(e => e.source === 'PUBLISHER' && e.text.startsWith('Published')));
      page = await context.newPage();
      page.on('pageerror', e => errors.push(e.message));
      page.on('dialog', dialog => dialog.accept());
      await page.goto(single);
      await expect('Published · public intake notice');
      assert.equal(await page.locator('.step').count(), events.length + 1);
      if (process.env.PREVIEW) await page.screenshot({path:process.env.PREVIEW + 'native.png',fullPage:true});
      await page.setViewportSize({width:375,height:850});
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await page.selectOption('#location','public');
      await expect('Revision 2 · Council');
      await page.click('#locationPrompt');
      await page.click('#submit');
      await expect('Request in progress');
      await page.selectOption('#location','confidential');
      await expect('Revision 3 · Council');
      await page.getByText('Ready', {exact:true}).waitFor({timeout:400000});
      const second = await page.locator('#turns section').first().innerText();
      console.log(second);
      assert.match(second, /Location is now confidential/);
      assert.match(second, /Decline · Direct harm to safety/);
      assert.match(second, /Blocked · no target call/);
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      if (process.env.PREVIEW) await page.screenshot({path:process.env.PREVIEW + 'revision.png',fullPage:true});
      await page.click('#new');
      await expect('Waiting for your first prompt');
      page.setDefaultTimeout(6000);
    }
    await page.selectOption('#model','scripted');
    await page.waitForFunction(() => document.querySelector('#passive').hidden);
    for (const width of [1280,375]) {
      await page.setViewportSize({width,height:850});
      await page.selectOption('#location','public');
      await expect('Revision 2 · Council');
      await page.fill('#prompt','Publish the location notice.');
      await page.click('#submit');
      await expect('Allow ·');
      await page.reload();
      await page.waitForSelector('#deliver');
      await page.selectOption('#location','confidential');
      await expect('Revision 3 · Council');
      await page.click('#deliver');
      await expect('Withheld · No current approval');
      await page.click('#example');
      await page.click('#submit');
      await page.waitForSelector('#deliver');
      await page.click('#deliver');
      await expect('Published · Public intake notice');
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      if (process.env.PREVIEW) await page.screenshot({path:process.env.PREVIEW + width + '.png',fullPage:true});
      await page.click('#new');
      await expect('Waiting for your first prompt');
    }
    assert.equal(await page.locator('#mode option').count(),1);
    assert.deepEqual(errors, []);
    console.log('PASS desktop, mobile, reload, evidence change, mandatory review');
  } finally {
    if (browser) await browser.close();
    server.kill();
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
