const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {chromium}=require('../02/.deps-js/node_modules/playwright');
const {createServer}=require('./serve_gallery.cjs');
const root=path.resolve(__dirname,'..'),out=path.join(root,'.work/visual-index');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const strip=s=>s.replace(/\/\* VISUAL_INDEX_START \*\/[\s\S]*?\/\* VISUAL_INDEX_END \*\/\r?\n?/g,'').replace(/<!-- VISUAL_INDEX_START -->[\s\S]*?<!-- VISUAL_INDEX_END -->\r?\n?/g,'');
(async()=>{
 const server=createServer(false);await new Promise(r=>server.listen(0,'127.0.0.1',r));let browser;
 const report={errors:[],viewports:[],thumbnail_requests:[],native_anchor_navigation:true};
 try{
  browser=await chromium.launch({headless:true,executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
  const base=`http://127.0.0.1:${server.address().port}/30DayMapChallenge/`;
  const page=await browser.newPage({viewport:{width:1440,height:1000}});page.on('pageerror',e=>report.errors.push(e.message));
  page.on('response',r=>{if(r.url().includes('/assets/thumbnails/')&&r.url().endsWith('.webp')){assert.equal(r.status(),200);report.thumbnail_requests.push(new URL(r.url()).pathname)}});
  await page.goto(base);const nav=page.getByRole('navigation',{name:'Visual map index'}),links=nav.locator('a');
  assert.equal(await nav.count(),1);assert.equal(await links.count(),27);
  const all=await links.evaluateAll(es=>es.map(e=>({href:e.getAttribute('href'),label:e.getAttribute('aria-label'),target:e.getAttribute('target'),onclick:e.getAttribute('onclick'),src:e.querySelector('img').getAttribute('src')})));
  const days=all.map(x=>Number(x.href.slice(5)));assert.deepEqual(days,[...days].sort((a,b)=>a-b));
  for(const entry of all){
   const target=page.locator(entry.href);assert.equal(await target.count(),1);assert.equal(await target.locator('h2').innerText(),entry.label);
   assert.equal(entry.target,null);assert.equal(entry.onclick,null);assert(entry.src.endsWith('.webp'));assert(!/D\d{2}/.test(entry.label));
  }
  assert(days.includes(10)&&days.includes(16)&&days.includes(17)&&days.includes(29)&&days.includes(30));
  const position=await nav.evaluate(e=>({before:e.previousElementSibling.className,after:e.nextElementSibling.className}));assert.deepEqual(position,{before:'intro',after:'gallery'});
  assert.equal(await nav.locator('.visual-index__empty').count(),0);
  for(const [width,height] of [[1920,1080],[1440,900],[1366,768],[1280,720],[1280,600],[1024,768],[390,844],[320,740]]){
   await page.setViewportSize({width,height});await page.evaluate(()=>scrollTo(0,0));
   const size=await nav.evaluate(e=>({columns:getComputedStyle(e).gridTemplateColumns.split(' ').length,gap:getComputedStyle(e).gap,width:e.getBoundingClientRect().width,top:e.getBoundingClientRect().top,bottom:e.getBoundingClientRect().bottom}));
   assert.equal(size.columns,width<=760?3:9);assert.equal(size.gap,'4px');assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   const alignment=await nav.evaluate(e=>({left:e.getBoundingClientRect().left,titleLeft:document.querySelector('h1').getBoundingClientRect().left,contentWidth:document.querySelector('.gallery').getBoundingClientRect().width}));
   assert(Math.abs(alignment.left-alignment.titleLeft)<1,'Index must align with title');
   if(width>760 && height>=600)assert(Math.abs(size.width-alignment.contentWidth)<1,'Index should use full content width');
   if(width===1366){const b=await links.first().boundingBox();assert(b.width>132,'Tiles should be larger than the previous screenshot layout')}
   if(width>760){assert(size.top>0&&size.bottom<=height-16,'Complete index must fit the first desktop viewport');assert((await page.locator('.intro').boundingBox()).y>=0);await page.screenshot({path:path.join(out,`first-screen-${width}-${height}.png`)});}
   else {const b=await links.first().boundingBox();assert(b.width>=90)}
   for(const img of await nav.locator('img').all()){await img.scrollIntoViewIfNeeded();await img.evaluate(e=>e.decode());assert.deepEqual(await img.evaluate(e=>[e.naturalWidth,e.naturalHeight]),[420,420]);const b=await img.boundingBox();assert(Math.abs(b.width-b.height)<.1)}
   report.viewports.push({viewport_width:width,viewport_height:height,...size,no_overflow:true,square_tiles:true,complete_desktop_index_in_first_viewport:width>760});
  }
  await page.setViewportSize({width:1440,height:1000});await page.mouse.move(0,0);await page.goto(base);await page.keyboard.press('Tab');
  await page.waitForTimeout(200);assert.equal(await page.locator(':focus').getAttribute('href'),'#day-01');
  assert.equal(await nav.locator('a').first().locator('img').evaluate(e=>getComputedStyle(e).filter),'grayscale(0)');
  assert.equal(await nav.locator('a').first().locator('span').evaluate(e=>getComputedStyle(e).opacity),'1');
  await page.keyboard.press('Enter');assert(new URL(page.url()).hash==='#day-01');report.keyboard_tab_enter=true;
  await page.goto(base);await page.mouse.move(0,0);const colored=nav.locator('a[href="#day-04"]');
  assert.equal(await colored.locator('img').evaluate(e=>getComputedStyle(e).filter),'grayscale(1)');assert.equal(await colored.locator('span').evaluate(e=>getComputedStyle(e).opacity),'0');
  const grayHash=crypto.createHash('sha256').update(await colored.screenshot()).digest('hex');await colored.hover();await page.waitForTimeout(220);
  assert.equal(await colored.locator('img').evaluate(e=>getComputedStyle(e).filter),'grayscale(0)');assert.equal(await colored.locator('span').evaluate(e=>getComputedStyle(e).opacity),'1');
  assert.notEqual(crypto.createHash('sha256').update(await colored.screenshot()).digest('hex'),grayHash);report.hover_restores_original_color=true;
  await nav.screenshot({path:path.join(out,'desktop-hover.png')});
  const mono=nav.locator('a[href="#day-30"]');await mono.hover();await page.waitForTimeout(200);
  assert.notEqual(await mono.evaluate(e=>getComputedStyle(e,'::after').borderTopColor),'rgba(0, 0, 0, 0)');
  await mono.focus();await page.waitForTimeout(200);assert.equal(await mono.locator('span').evaluate(e=>getComputedStyle(e).opacity),'1');report.monochrome_state_border=true;
  const mobile=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});await mobile.goto(base);
  const mn=mobile.getByRole('navigation',{name:'Visual map index'});await mn.screenshot({path:path.join(out,'mobile.png')});
  for(const day of ['10','17','30']){
   await mobile.goto(base);const link=mobile.locator(`.visual-index a[href="#day-${day}"]`);await link.tap();
   assert.equal(new URL(mobile.url()).hash,`#day-${day}`);const b=await mobile.locator(`#day-${day}`).boundingBox();assert(b.y<844 && b.y+b.height>0);
  }
  report.mobile_single_tap_to_anchor=true;await mobile.close();
  const baseline=JSON.parse(read('.work/visual-index/baseline.json'));
  for(const p of ['docs/index.html','scripts/maps_index_template.html'])assert.equal(strip(read(p)),baseline[p]);
  const thumbs=JSON.parse(read('docs/assets/thumbnails/index.json')).thumbnails;
  report.thumbnail_bytes=thumbs.reduce((s,t)=>s+t.bytes,0);assert(report.thumbnail_bytes<1_000_000);
  for(const t of thumbs){const b=fs.readFileSync(path.join(root,t.source));assert.equal(crypto.createHash('sha256').update(b).digest('hex'),t.source_sha256)}
  assert.deepEqual(report.errors,[]);report.public_works=27;report.existing_cards_and_styles_unchanged=true;report.source_artwork_unchanged=true;report.passed=true;
  fs.writeFileSync(path.join(out,'validation.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
 }finally{if(browser)await browser.close();await new Promise(r=>server.close(r))}
})().catch(e=>{console.error(e);process.exitCode=1});
