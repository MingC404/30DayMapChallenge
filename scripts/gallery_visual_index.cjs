const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const esc=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function addVisualIndex(html){
 const data=JSON.parse(fs.readFileSync(path.join(root,'docs/assets/thumbnails/index.json'),'utf8'));
 const publicDays=[...html.matchAll(/<article id="day-(\d+)"[\s\S]*?<\/article>/g)].filter(m=>/<img\s/.test(m[0])).map(m=>m[1]);
 const thumbs=data.thumbnails.filter(t=>publicDays.includes(t.day)).sort((a,b)=>Number(a.day)-Number(b.day));
 if(thumbs.length!==publicDays.length)throw Error('A public gallery work is missing its static thumbnail');
 const links=thumbs.map((t,i)=>`<a class="visual-index__link" href="#day-${t.day}" aria-label="${esc(t.title)}"><img src="${t.path}" alt="" width="420" height="420" decoding="async"${i<5?'':' loading="lazy"'}><span class="visual-index__title" aria-hidden="true">${esc(t.title)}</span></a>`).join('\n');
 const empty=Array.from({length:(7-thumbs.length%7)%7},()=>'<span class="visual-index__empty" aria-hidden="true"></span>').join('');
 const nav=`<!-- VISUAL_INDEX_START -->\n<nav class="visual-index" aria-label="Visual map index">\n${links}\n${empty}</nav>\n<!-- VISUAL_INDEX_END -->`;
 const css=`/* VISUAL_INDEX_START */\n${fs.readFileSync(path.join(__dirname,'gallery_visual_index.css'),'utf8').trim()}\n/* VISUAL_INDEX_END */\n`;
 html=html.replace(/\/\* VISUAL_INDEX_START \*\/[\s\S]*?\/\* VISUAL_INDEX_END \*\/\r?\n?/g,'');
 html=html.replace(/<!-- VISUAL_INDEX_START -->[\s\S]*?<!-- VISUAL_INDEX_END -->\r?\n?/g,'');
 html=html.replace('</style>',css+'</style>');
 if(html.includes('<!-- VISUAL_INDEX -->'))html=html.replace('<!-- VISUAL_INDEX -->',nav);
 else html=html.replace('<section class="gallery"',nav+'<section class="gallery"');
 return html;
}
module.exports={addVisualIndex};
if(require.main===module){
 const work=path.join(root,'.work/visual-index');fs.mkdirSync(work,{recursive:true});
 const files=['docs/index.html','scripts/maps_index_template.html'];
 const baseline=path.join(work,'baseline.json');
 if(!fs.existsSync(baseline))fs.writeFileSync(baseline,JSON.stringify(Object.fromEntries(files.map(p=>[p,fs.readFileSync(path.join(root,p),'utf8')]))));
 for(const file of files){const p=path.join(root,file);fs.writeFileSync(p,addVisualIndex(fs.readFileSync(p,'utf8')))}
 const manifestPath=path.join(root,'docs/gallery-manifest.json'),manifest=JSON.parse(fs.readFileSync(manifestPath,'utf8'));
 const thumbs=JSON.parse(fs.readFileSync(path.join(root,'docs/assets/thumbnails/index.json'),'utf8')).thumbnails;
 manifest.managedAssets=[...new Set([...manifest.managedAssets,...thumbs.map(t=>t.path)])];
 fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2)+'\n');
 console.log('Added the visual map index to the existing gallery and full-page template.');
}
