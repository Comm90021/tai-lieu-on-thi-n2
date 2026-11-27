const fs=require('fs'),vm=require('vm');const dir='d:/N2/JLPT N2 - 32 đề web/data/';
const win={N2DATA:{}};const ctx={window:win};
const nz=s=>{let o='';for(const c of s.normalize('NFKC')){if(/\s/.test(c))continue;o+=c;}return o;};
function cueFragments(can){const out=[];String(can).split('/').forEach(seg=>{seg=seg.replace(/^\s*[AB]\s*[:：]\s*/,'');seg.split(/」\s*[、,]?\s*「/).forEach(f=>{f=f.replace(/[「」]/g,'').trim();if(f.length>=5){out.push(f);f.split(/[。、]/).forEach(g=>{g=g.trim();if(g.length>=8&&g!==f)out.push(g);});}});});return out;}
let hit=0,tot=0,miss=[];
for(const f of fs.readdirSync(dir).filter(x=>/^n2-/.test(x))){vm.runInNewContext(fs.readFileSync(dir+f,'utf8'),ctx);const d=win.N2DATA[f.slice(0,-3)];
for(const s of d.sections)for(const mo of s.mondai)for(const q of mo.qs){if(!q.can||!q.p)continue;tot++;const P=d.passages[q.p];const txt=P.p.map(x=>nz(x.replace(/<\/?u>/g,''))).join('\n');
const ok=cueFragments(q.can).some(fr=>txt.includes(nz(fr)));if(ok)hit++;else if(miss.length<6)miss.push([d.id,q.no,q.can.slice(0,70)]);}}
console.log(hit,tot,miss);
