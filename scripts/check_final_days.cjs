// Local browser checks for final-day gallery cards, animation, fallbacks and scope.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {chromium}=require('../02/.deps-js/node_modules/playwright');
const {createServer}=require('./serve_gallery.cjs');
const root=path.resolve(__dirname,'..'),out=path.join(root,'.work/final-days');
const read=p=>fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,'');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const strip=s=>s.replace(/<article id="day-(?:29|30)"(?=\s|>)[\s\S]*?<\/article>\r?\n?/g,'').replace(/\/\* VISUAL_INDEX_START \*\/[\s\S]*?\/\* VISUAL_INDEX_END \*\/\r?\n?/g,'').replace(/<!-- VISUAL_INDEX_START -->[\s\S]*?<!-- VISUAL_INDEX_END -->\r?\n?/g,'');
(async()=>{
 fs.mkdirSync(out,{recursive:true});const server=createServer(false);await new Promise(r=>server.listen(0,'127.0.0.1',r));let browser;
 const report={viewports:[],assets:[],errors:[],status:'Local preparation only; no commit, push or deployment.'};
 try{
  browser=await chromium.launch({headless:true,executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
  const base=`http://127.0.0.1:${server.address().port}/30DayMapChallenge/`;
  const page=await browser.newPage();page.on('pageerror',e=>report.errors.push(e.message));
  page.on('response',r=>{if(r.status()>=400 && /\/assets\/(29|30)\//.test(r.url()))report.errors.push(`${r.status()} ${r.url()}`)});
  await page.goto(base);
  const entries=JSON.parse(read('scripts/gallery_entries.json'));
  assert.equal(entries.filter(e=>e.day==='29').length,1);assert.equal(entries.filter(e=>e.day==='30').length,1);
  const order=await page.locator('article').evaluateAll(es=>es.map(e=>Number(e.id.slice(4))));assert.deepEqual(order,[...order].sort((a,b)=>a-b));assert.deepEqual(order.slice(-2),[29,30]);
  for(const day of ['29','30']){
   const spec=JSON.parse(read(`${day}/gallery-entry.json`)),card=page.locator(`#day-${day}`);
   assert.equal(await card.count(),1);assert.equal(await card.locator('h2').innerText(),spec.title);
   assert.equal(await card.locator('.description').first().innerText(),spec.description);
   assert.equal(await card.locator('.description').nth(1).innerText(),'By Ming Cao');
   for(const p of spec.evidence)assert(fs.existsSync(path.join(root,p)),p);
   for(const m of [...spec.media,...spec.downloads]){
    const source=fs.readFileSync(path.join(root,m.source)),dest=fs.readFileSync(path.join(root,'docs',m.path));assert(source.equals(dest));
    const response=await page.request.get(base+m.path);assert.equal(response.status(),200);assert((await response.body()).equals(source));
    report.assets.push({path:m.path,sha256:hash(source),http_status:200,byte_identical:true});
   }
   for(const width of [1440,1366,390,320]){
    await page.setViewportSize({width,height:1100});const img=card.locator('img');await img.scrollIntoViewIfNeeded();await img.evaluate(e=>e.decode());
    assert(await img.evaluate(e=>e.complete && e.naturalWidth>0));assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const size=await img.evaluate(e=>({natural:[e.naturalWidth,e.naturalHeight],width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height}));
    assert(Math.abs(size.width/size.height-size.natural[0]/size.natural[1])<.001);
    const layout=await img.evaluate(e=>{const a=e.getBoundingClientRect(),b=e.closest('.media-grid').getBoundingClientRect();return {mediaWidth:b.width,ratio:a.width/b.width,centerOffset:(a.x+a.width/2)-(b.x+b.width/2)}});
    assert(Math.abs(layout.ratio-.7)<.001,'Media width must equal 70% of its original media column');
    assert(Math.abs(layout.centerOffset)<1,'Media must stay centered');
    if(width===1440||width===390)await card.screenshot({path:path.join(out,`day-${day}-${width}.png`),animations:'allow'});
    report.viewports.push({day,viewport_width:width,...size,...layout,no_overflow:true});
   }
   const popup=page.waitForEvent('popup');await card.locator('.cover-link').click();const tab=await popup;await tab.waitForLoadState();await tab.locator('img').evaluate(e=>e.decode());assert(tab.url().endsWith(spec.media[0].path));await tab.close();
  }
  // Sample the actual gallery GIF over its 17.8-second cycle.
  await page.setViewportSize({width:600,height:1100});const gif=page.locator('#day-29 img');await gif.scrollIntoViewIfNeeded();
  const states=new Set();for(let i=0;i<12;i++){states.add(hash(await gif.screenshot({animations:'allow'})));if(i<11)await page.waitForTimeout(1500)}
  assert(states.size>=4,'GIF must visibly animate in the local gallery');report.gif_distinct_states=states.size;
  const reduced=await browser.newPage({reducedMotion:'reduce'});await reduced.goto(base);const still=reduced.locator('#day-29 img');await still.scrollIntoViewIfNeeded();await still.evaluate(e=>e.decode());
  assert((await still.evaluate(e=>e.currentSrc)).endsWith('/assets/29/nanjing_layer_by_layer.png'));report.reduced_motion_static_cover=true;await reduced.close();
  const fallback=await browser.newPage();await fallback.route('**/assets/29/nanjing_layer_by_layer.gif',r=>r.abort());await fallback.goto(base);const rescue=fallback.locator('#day-29 img');await rescue.scrollIntoViewIfNeeded();
  await fallback.waitForFunction(()=>{const e=document.querySelector('#day-29 img');return e.complete&&e.naturalWidth>0&&e.currentSrc.endsWith('/nanjing_layer_by_layer.png')});report.load_error_static_fallback=true;await fallback.close();
  const baseline=JSON.parse(read('.work/final-days/baseline.json'));
  for(const p of ['docs/index.html','scripts/maps_index_template.html'])assert.equal(strip(read(p)),strip(baseline[p]));
  assert.deepEqual(entries.filter(e=>!['29','30'].includes(e.day)),JSON.parse(baseline['scripts/gallery_entries.json']).filter(e=>!['29','30'].includes(e.day)));
  const manifest=JSON.parse(read('docs/gallery-manifest.json')),old=JSON.parse(baseline['docs/gallery-manifest.json']);
  assert.deepEqual(manifest.entries.filter(e=>!['29','30'].includes(e.day)),old.entries.filter(e=>!['29','30'].includes(e.day)));
  assert.deepEqual(manifest.managedAssets.filter(p=>!/^assets\/(29|30|thumbnails)\//.test(p)),old.managedAssets.filter(p=>!/^assets\/(29|30|thumbnails)\//.test(p)));
  assert.deepEqual(report.errors,[]);report.other_cards_styles_entries_assets_unchanged=true;report.passed=true;
  for(const day of ['29','30']){const dir=path.join(root,day,'review');fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(path.join(dir,'gallery_validation.json'),JSON.stringify(report,null,2)+'\n')}
  console.log(JSON.stringify(report,null,2));
 }finally{if(browser)await browser.close();await new Promise(r=>server.close(r))}
})().catch(e=>{console.error(e);process.exitCode=1});
