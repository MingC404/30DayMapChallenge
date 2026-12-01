// Scoped, repeatable local preparation for the two final days; no Git operations.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,'');
const write=(p,s)=>{fs.mkdirSync(path.dirname(path.join(root,p)),{recursive:true});fs.writeFileSync(path.join(root,p),s)};
const json=(p,v)=>write(p,JSON.stringify(v,null,2)+'\n');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const esc=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const description29='From Six Dynasties Jiankang to modern Nanjing, the animation reveals documented sites, city walls, and built-up areas for each period. The layers represent different kinds of evidence, rather than a complete, directly comparable growth series.';
const description30='A memory map of growing up in the Huabei Oilfield. Pumpjacks stood in wheat fields, beside family housing compounds, and near parks. Schools, hospitals, and industrial sites were all part of the landscape I knew as a child.';
const specs=[{
 day:'29',theme:'Raster',title:'Nanjing, Layer by Layer',author:'Ming Cao',credits:'By Ming Cao',description:description29,
 tools:['Python','NumPy','Rasterio','Pillow'],
 evidence:['29/README.md','29/REPUBLIC_REVIEW.md','29/outputs/animation_validation.json','29/outputs/source_manifest.json','29/outputs/republic_review_manifest.json'],
 media:[{source:'29/outputs/nanjing_layer_by_layer.gif',path:'assets/29/nanjing_layer_by_layer.gif',label:'View animation',alt:'Nanjing timeline from Six Dynasties sites and inferred axis to Ming walls, selected Republican-era blocks and landmarks, and 2020 classified built-up pixels.',staticFallback:'assets/29/nanjing_layer_by_layer.png'}],
 downloads:[{source:'29/outputs/nanjing_layer_by_layer_modern.png',path:'assets/29/nanjing_layer_by_layer.png',label:'Static PNG',alt:'Modern 2020 frame of Nanjing, Layer by Layer, with timeline, evidence notes and Ming wall reference.'}]
},{
 day:'30',theme:'Pen & Paper',title:'Oilfield Childhood',author:'Ming Cao',credits:'By Ming Cao',description:description30,
 tools:['AI-assisted drawing','Pen & paper study'],evidence:['30/README.md','30/d30-v5-imagegen-prompt.txt'],
 media:[{source:'30/d30-oilfield-plan-sketch-v5.png',path:'assets/30/oilfield_childhood.png',label:'Full-size PNG',alt:'Black-and-white overhead memory map of Huabei Oilfield, with family housing, school, hospital, wheat fields, park, drilling site, refinery and three pumpjacks.'}],downloads:[]
}];
// Scale relative to each card's original media column, on desktop and mobile.
for(const e of specs)Object.assign(e.media[0],{displayScale:0.7,fitViewport:false});
const baselineFiles=['docs/index.html','scripts/maps_index_template.html','scripts/gallery_entries.json','docs/gallery-manifest.json'];
const baselinePath='.work/final-days/baseline.json';
if(!fs.existsSync(path.join(root,baselinePath)))json(baselinePath,Object.fromEntries(baselineFiles.map(p=>[p,read(p)])));
const assets=[];
for(const e of specs){
 json(`${e.day}/gallery-entry.json`,e);
 for(const m of [...e.media,...e.downloads]){
  const bytes=fs.readFileSync(path.join(root,m.source));write('docs/'+m.path,bytes);assets.push({source:m.source,path:m.path,sha256:hash(bytes)});
 }
}
const registryPath='scripts/gallery_entries.json',registryRaw=read(registryPath),registry=JSON.parse(registryRaw);
const others=registry.filter(e=>!['29','30'].includes(e.day));
json(registryPath,[...others,...specs].sort((a,b)=>Number(a.day)-Number(b.day)));
assert.deepEqual(JSON.parse(read(registryPath)).filter(e=>!['29','30'].includes(e.day)),others);
function card(e){
 const m=e.media[0],b=fs.readFileSync(path.join(root,m.source));
 const [w,h]=m.path.endsWith('.gif')?[b.readUInt16LE(6),b.readUInt16LE(8)]:[b.readUInt32BE(16),b.readUInt32BE(20)];
 let img=`<img src="${m.path}" alt="${esc(m.alt)}" width="${w}" height="${h}" loading="lazy"${m.staticFallback?` data-static-fallback="${m.staticFallback}" onerror="this.onerror=null;this.src=this.dataset.staticFallback"`:''}>`;
 if(m.staticFallback)img=`<picture><source media="(prefers-reduced-motion: reduce)" srcset="${m.staticFallback}">${img}</picture>`;
 const links=[...e.media,...e.downloads].map(m=>`<a href="${m.path}" target="_blank" rel="noopener noreferrer">${esc(m.label)}</a>`).join('');
 const figureStyle=` style="width:${m.displayScale*100}%;margin-inline:auto"`;
 return `<article id="day-${e.day}" aria-labelledby="title-${e.day}" data-author="${e.author}"><header><p class="day">DAY ${e.day} / ${esc(e.theme.toUpperCase())}</p><h2 id="title-${e.day}">${esc(e.title)}</h2><p class="description">${esc(e.description)}</p><p class="description">${e.credits}</p><p class="tools">${esc(e.tools.join(' · '))}</p><nav class="links" aria-label="Day ${e.day} resources">${links}<a href="https://github.com/MingC404/30DayMapChallenge/tree/main/${e.day}" target="_blank" rel="noopener noreferrer">Source &amp; methods</a></nav></header><div class="media-grid"><figure${figureStyle}><a class="cover-link" href="${m.path}" target="_blank" rel="noopener noreferrer" aria-label="${esc(e.title)} — Open full-size ${e.day==='29'?'animation':'map'} (new tab)">${img}</a></figure></div></article>\n`;
}
const strip=s=>s.replace(/<article id="day-(?:29|30)"(?=\s|>)[\s\S]*?<\/article>\r?\n?/g,'');
for(const p of ['docs/index.html','scripts/maps_index_template.html']){
 const before=read(p),without=strip(before),cards=[...without.matchAll(/<article id="day-(\d+)"[\s\S]*?<\/article>\r?\n?/g)];
 const last=cards.filter(m=>Number(m[1])<29).at(-1);assert(last);
 const at=last.index+last[0].length,after=without.slice(0,at)+specs.map(card).join('')+without.slice(at);
 assert.equal(strip(after),without);write(p,after);
}
const mp='docs/gallery-manifest.json',manifest=JSON.parse(read(mp));
manifest.entries=[...manifest.entries.filter(e=>!['29','30'].includes(e.day)),...specs.map(e=>({day:e.day,interactive:null,status:'local-assets-ready'}))].sort((a,b)=>Number(a.day)-Number(b.day));
manifest.managedAssets=[...manifest.managedAssets.filter(p=>!/^assets\/(29|30)\//.test(p)),...assets.map(m=>m.path)];json(mp,manifest);
let md=read('README.md');
for(const e of specs){
 md=md.replace(new RegExp(`^\\| ${e.day} /.*(?:\\r?\\n|$)`,'gm'),'');
 const row=e.day==='29'?'| 29 / Raster | Nanjing, Layer by Layer | [GIF](29/outputs/nanjing_layer_by_layer.gif) / [Static PNG](29/outputs/nanjing_layer_by_layer_modern.png) / [Notes](29/README.md) / [Personal collection](docs/index.html#day-29) |':'| 30 / Pen & Paper | Oilfield Childhood | [PNG](30/d30-oilfield-plan-sketch-v5.png) / [Notes](30/README.md) / [Personal collection](docs/index.html#day-30) |';
 const rows=[...md.matchAll(/^\| \d{2} \/.*$/gm)],last=rows.at(-1),at=last.index+last[0].length;md=md.slice(0,at)+'\n'+row+md.slice(at);
}
write('README.md',md);
md=read('29/README.md').replace('未改 gallery，未 commit 或 push。','已加入本地 gallery；未 commit、push 或部署。');
if(!md.includes('## Gallery description'))md+='\n\n## Gallery description\n\n'+description29+'\n\nGIF 为作品展示；对应现代帧 PNG 用作静态下载、减少动态效果时的封面与加载失败回退。图库使用原文件的逐字节副本。运行 `node scripts/update_final_days.cjs` 更新 D29、D30，运行 `node scripts/check_final_days.cjs` 核对本地展示。年代、来源、证据口径及复现步骤见上文与 `REPUBLIC_REVIEW.md`。\n';
write('29/README.md',md);
md=read('docs/GALLERY.md');
md=md.replace(/^## Day (?:29|30) \/[^\n]*\n[\s\S]*?(?=^## |$(?![\s\S]))/gm,'');
md=md.trimEnd()+'\n';
md+='\n## Day 29 / Raster — Nanjing, Layer by Layer\n\n'+description29+'\n\nBy Ming Cao. `assets/29/nanjing_layer_by_layer.gif` is the approved single-map 1600 × 1600 timeline (61 frames, 17.8 seconds, looping). `assets/29/nanjing_layer_by_layer.png` is the matching modern hold frame, used as the static download, reduced-motion cover and load-error fallback. Source years: Six Dynasties 317–589; Ming c.1386 (wall geometry proxied from a later map); Republican map published 1927, revised 1932; modern classification 2020. The 1932–2020 timeline segment is explicitly enlarged. Full sources and evidence limits remain in `29/README.md` and `29/REPUBLIC_REVIEW.md`.\n\n## Day 30 / Pen & Paper — Oilfield Childhood\n\n'+description30+'\n\nBy Ming Cao. `assets/30/oilfield_childhood.png` is a byte-identical copy of the owner-confirmed v5. The original artwork is unchanged; attribution is visible on the card. Facility placement is a schematic childhood memory composition. AI-assisted drawing process, reference links and retained edit inputs: `30/README.md`.\n\nFor both days, run `node scripts/update_final_days.cjs` and `node scripts/check_final_days.cjs`. Other cards and styles are preserved. Local publication preparation only; commit and push remain with the owner.\n';
write('docs/GALLERY.md',md);
json('.work/final-days/preparation.json',{assets,other_cards_and_styles_unchanged:true,status:'Local only; no commit, push or deployment.'});
console.log('Prepared Day 29 and Day 30; preserved other gallery cards and styles.');
