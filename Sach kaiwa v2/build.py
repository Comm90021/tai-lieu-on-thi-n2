#!/usr/bin/env python3
"""Sinh index.html (một file tự chứa) cho Sách kaiwa v2.
Chạy: py -I -X utf8 build.py [--bai-dir D] [--audio-dir D] [--out F]"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bai-dir", default=os.path.join(HERE, "bai"))
    ap.add_argument("--audio-dir", default=os.path.join(HERE, "audio"))
    ap.add_argument("--out", default=os.path.join(HERE, "index.html"))
    ap.add_argument("--muc-luc", default=os.path.join(HERE, "muc_luc.json"))
    a = ap.parse_args()
    warns = []
    with open(a.muc_luc, encoding="utf-8-sig") as f:
        ml = json.load(f)
    ids = [b["id"] for b in ml["bai"]]
    bai = {}
    for i in ids:
        p = os.path.join(a.bai_dir, i + ".json")
        if not os.path.isfile(p):
            continue
        try:
            with open(p, encoding="utf-8-sig") as f:
                d = json.load(f)
            if not isinstance(d, dict):
                raise ValueError("không phải object")
            bai[i] = d
        except Exception as e:
            warns.append("Bỏ qua %s.json: %s" % (i, e))
    audio = {}
    n_audio = 0
    for i in ids:
        d = os.path.join(a.audio_dir, i)
        if os.path.isdir(d):
            fs = sorted(x for x in os.listdir(d) if x.lower().endswith(".mp3"))
            if fs:
                audio[i] = fs
                n_audio += len(fs)
    # đối chiếu lượt hội thoại / audio
    for i, d in bai.items():
        for k in ("hoi_thoai", "ba_tang", "shadowing", "tu_dap", "mau_cau", "tu_vung", "nhan_vat"):
            if k not in d:
                warns.append("Bài %s thiếu trường %s" % (i, k))
    pl = {}
    pdir = os.path.join(HERE, "phu_luc") if a.bai_dir == os.path.join(HERE, "bai") else os.path.join(os.path.dirname(os.path.abspath(a.bai_dir)), "phu_luc")
    if os.path.isdir(pdir):
        for fn in sorted(os.listdir(pdir)):
            if not fn.lower().endswith(".json") or not fn.lower().startswith("pl"):
                continue
            try:
                with open(os.path.join(pdir, fn), encoding="utf-8-sig") as f:
                    d = json.load(f)
                if not isinstance(d, dict) or not isinstance(d.get("nhom"), list):
                    raise ValueError("thiếu nhom")
                d["id"] = os.path.splitext(fn)[0].lower()
                pl[d["id"]] = d
            except Exception as e:
                warns.append("Bỏ qua phụ lục %s: %s" % (fn, e))
    payload = {"muc_luc": ml, "bai": bai, "audio": audio, "pl": pl}
    js = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.replace("/*@@DATA@@*/", js)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("Bài có dữ liệu: %d / %d" % (len(bai), len(ids)))
    print("Phụ lục: %d" % len(pl))
    print("File audio: %d" % n_audio)
    print("Đã ghi:", a.out)
    for w in warns:
        print("CẢNH BÁO:", w)

TEMPLATE = r'''<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sách kaiwa v2</title>
<style>
:root{
  --bg:#f6f4ef;--panel:#fffdf8;--ink:#23262b;--mute:#6b7076;--line:#e1ddd2;
  --accent:#b8412f;--accent-soft:#f6e3de;--blue:#2f5f8f;--blue-soft:#e3edf6;
  --a-bg:#fffdf8;--b-bg:#e8f0e4;--hi:#fff1b8;--note:#fbf2d6;--shadow:0 1px 3px rgba(0,0,0,.08);
}
@media (prefers-color-scheme: dark){
  :root{
    --bg:#16181b;--panel:#1f2226;--ink:#e6e4de;--mute:#9aa0a6;--line:#33373c;
    --accent:#e8806d;--accent-soft:#3a2622;--blue:#8ab4e0;--blue-soft:#23303d;
    --a-bg:#262a2f;--b-bg:#243126;--hi:#5a4d14;--note:#3a3418;--shadow:none;
  }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Noto Sans JP","Yu Gothic UI","Yu Gothic","Meiryo",system-ui,sans-serif;
  font-size:1rem;line-height:1.7;overflow-x:hidden}
button{font:inherit;color:inherit;cursor:pointer}
.layout{display:flex;min-height:100vh}
#side{width:300px;flex:none;background:var(--panel);border-right:1px solid var(--line);
  height:100vh;position:sticky;top:0;overflow-y:auto;padding:16px}
#side h2{font-size:1.05rem;margin:0 0 8px}
#q{width:100%;padding:6px 10px;margin-bottom:6px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;font-size:.9rem}
#qres{max-height:50vh;overflow-y:auto;margin-bottom:6px}
#qres a.hit{display:block;border-bottom:1px solid var(--line)}
#side h3{font-size:.8rem;color:var(--mute);margin:16px 0 4px;text-transform:uppercase;letter-spacing:.04em}
#side a{display:flex;gap:6px;align-items:baseline;padding:4px 8px;border-radius:6px;color:var(--ink);
  text-decoration:none;font-size:.88rem;line-height:1.4}
#side a:hover{background:var(--accent-soft)}
#side a.cur{background:var(--accent-soft);font-weight:700}
#side a.off{opacity:.45;pointer-events:none}
#side a .n{flex:none;width:1.7em;color:var(--mute)}
#side a .ck{margin-left:auto;color:var(--accent);flex:none}
#side a small{margin-left:auto;font-size:.72rem;color:var(--mute);flex:none}
#side .home{font-size:.9rem;margin-bottom:4px}
#main{flex:1;min-width:0;padding:24px 32px 80px}
.wrap{max-width:860px;margin:0 auto}
#menubtn{display:none}
.toolbar{position:sticky;top:0;z-index:5;background:var(--bg);padding:8px 0;margin-bottom:8px;
  display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;border-bottom:1px solid var(--line)}
.toolbar label{display:inline-flex;gap:5px;align-items:center;font-size:.88rem;cursor:pointer}
.toolbar .sp{display:inline-flex;gap:4px;align-items:center;font-size:.88rem}
.chip{border:1px solid var(--line);background:var(--panel);border-radius:999px;padding:2px 10px;font-size:.85rem}
.chip.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.btn{border:1px solid var(--line);background:var(--panel);border-radius:8px;padding:5px 12px}
.btn:hover{border-color:var(--accent)}
.btn.main{background:var(--accent);color:#fff;border-color:var(--accent)}
header.hd .no{color:var(--accent);font-weight:700;font-size:.95rem}
header.hd h1{margin:2px 0;font-size:1.5rem;line-height:1.35}
header.hd .ja{font-size:1.3rem;color:var(--blue);margin:0}
header.hd .ph{color:var(--mute);font-size:.88rem}
section{margin-top:28px}
section>h2{font-size:1.1rem;margin:0 0 10px;padding-bottom:4px;border-bottom:2px solid var(--accent-soft)}
.chars{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.char{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:6px 12px;font-size:.88rem}
.char b{font-size:1.15rem}
.dialog{display:flex;flex-direction:column;gap:10px;margin-top:12px}
.turn{max-width:88%;display:flex;flex-direction:column}
.turn.A{align-self:flex-start}
.turn.B{align-self:flex-end}
.turn .who{font-size:.78rem;color:var(--mute);margin:0 8px 2px}
.turn.B .who{text-align:right}
.bubble{border:1px solid var(--line);border-radius:14px;padding:8px 12px;position:relative}
.turn.A .bubble{background:var(--a-bg);border-top-left-radius:4px}
.turn.B .bubble{background:var(--b-bg);border-top-right-radius:4px}
.turn.playing .bubble{outline:3px solid var(--accent);background:var(--hi)}
.jp{font-size:1.2rem;line-height:1.6}
.jp,.kana,.vi{overflow-wrap:anywhere}
.turn,.bubble,.row>div{min-width:0}
.kana{font-size:.88rem;color:var(--mute)}
.vi{font-size:.95rem;color:var(--blue)}
.note{font-size:.82rem;background:var(--note);border-radius:6px;padding:2px 8px;margin-top:4px}
.hide-kana .kana{display:none}
.hide-vi .vi{display:none}
.cover .jp{filter:blur(7px);cursor:pointer;transition:filter .15s}
.cover .jp.show{filter:none}
.play{border:1px solid var(--line);background:var(--panel);border-radius:999px;width:28px;height:28px;padding:0;
  line-height:1;font-size:.75rem;color:var(--accent);flex:none}
.play.on{background:var(--accent);color:#fff}
.row{display:flex;gap:8px;align-items:flex-start}
.row>div{flex:1;min-width:0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-bottom:12px;box-shadow:var(--shadow)}
.card .y{font-weight:700;margin-bottom:8px}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.col{border:1px solid var(--line);border-radius:8px;padding:8px;background:var(--bg)}
.col .lab{font-size:.74rem;color:var(--mute);font-weight:700;margin-bottom:2px}
.col.tn .lab{color:var(--blue)}
.col.kheo .lab{color:var(--accent)}
.expl{margin-top:8px;font-size:.92rem}
table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:var(--accent-soft)}
.tablewrap{overflow-x:auto}
.fun{background:var(--note);border-left:5px solid var(--accent);border-radius:8px;padding:12px 16px}
.fun h3{margin:0 0 4px;font-size:1.02rem}
.shad{display:flex;gap:8px;align-items:center;padding:8px 0;border-bottom:1px dashed var(--line);flex-wrap:wrap}
.shad .t{flex:1;min-width:200px}
.nav{display:flex;justify-content:space-between;gap:8px;margin-top:32px}
.done{margin-top:24px;display:flex;gap:8px;align-items:center}
details{margin-top:6px}
summary{cursor:pointer;color:var(--accent)}
.cover-page h1{font-size:2rem;margin:.2em 0}
.cover-page ol{padding-left:1.2em}
.how{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
.how span{background:var(--accent-soft);border-radius:999px;padding:2px 12px}
@media (max-width:820px){
  #side{position:fixed;left:0;top:0;z-index:20;width:min(86vw,320px);transform:translateX(-102%);transition:transform .2s}
  body.menu #side{transform:none;box-shadow:0 0 0 100vmax rgba(0,0,0,.4)}
  #main{padding:12px 16px 80px}
  #menubtn{display:inline-block}
  .cols{grid-template-columns:1fr}
  .turn{max-width:96%}
  header.hd h1{font-size:1.25rem}
}
</style>
</head>
<body>
<div class="layout">
<nav id="side" aria-label="Mục lục"></nav>
<main id="main"><div class="wrap">
  <div class="toolbar" id="tb">
    <button class="btn" id="menubtn">Mục lục</button>
    <label><input type="checkbox" id="o-kana"> Cách đọc</label>
    <label><input type="checkbox" id="o-vi"> Tiếng Việt</label>
    <label><input type="checkbox" id="o-cover"> Che chữ Nhật</label>
    <span class="sp">Tốc độ
      <button class="chip" data-sp="0.75">0.75</button>
      <button class="chip" data-sp="1">1</button>
      <button class="chip" data-sp="1.25">1.25</button>
    </span>
  </div>
  <div id="view"></div>
</div></main>
</div>
<script type="application/json" id="data">/*@@DATA@@*/</script>
<script>
(function(){
var D=JSON.parse(document.getElementById('data').textContent);
var IDS=D.muc_luc.bai.map(function(b){return b.id});
var $=function(s,r){return (r||document).querySelector(s)};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
var opt={kana:ls('kv2.kana')!=='0',vi:ls('kv2.vi')!=='0',cover:ls('kv2.cover')==='1',sp:parseFloat(ls('kv2.sp'))||1};
var learned={};try{learned=JSON.parse(ls('kv2.learned')||'{}')||{}}catch(e){learned={}}
function hasAudio(id,f){return D.audio[id]&&D.audio[id].indexOf(f)>=0}
function pad(n){return (n<10?'0':'')+n}
function titleOf(id){for(var i=0;i<D.muc_luc.bai.length;i++)if(D.muc_luc.bai[i].id===id)return D.muc_luc.bai[i]}
function phanName(n){for(var i=0;i<D.muc_luc.phan.length;i++)if(D.muc_luc.phan[i].so===n)return D.muc_luc.phan[i].ten;return ''}

/* ---- audio ---- */
var player=new Audio(),curBtn=null,seqToken=0,timers=[];
function clearTimers(){timers.forEach(clearTimeout);timers=[]}
function stopAll(){seqToken++;clearTimers();player.pause();player.onended=null;player.onerror=null;
  if(curBtn){curBtn.classList.remove('on');curBtn=null}
  document.querySelectorAll('.turn.playing').forEach(function(e){e.classList.remove('playing')});
  document.querySelectorAll('[data-all].on,[data-rep].on').forEach(function(e){e.classList.remove('on');e.textContent=e.dataset.label})}
function playFile(src,btn,done){
  player.pause();player.onended=null;player.onerror=null;
  if(curBtn)curBtn.classList.remove('on');
  curBtn=btn||null;if(btn)btn.classList.add('on');
  player.src=src;player.playbackRate=opt.sp;
  var fin=function(){if(btn)btn.classList.remove('on');if(curBtn===btn)curBtn=null;if(done)done()};
  player.onended=fin;player.onerror=fin;
  var p=player.play();if(p&&p.catch)p.catch(fin);
}
function playBtn(src){return '<button class="play" data-src="'+esc(src)+'" title="Nghe" aria-label="Nghe">&#9654;</button>'}

/* ---- sidebar ---- */
function side(cur){
  var h='<h2>Sách kaiwa v2</h2><a class="home" href="#" data-home>Trang bìa</a>';
  D.muc_luc.phan.forEach(function(p){
    h+='<h3>Phần '+p.so+' · '+esc(p.ten)+'</h3>';
    D.muc_luc.bai.filter(function(b){return b.phan===p.so}).forEach(function(b){
      var ok=!!D.bai[b.id];
      h+='<a href="#bai-'+b.id+'" class="'+(ok?'':'off')+(b.id===cur?' cur':'')+'"><span class="n">'+b.id+'</span><span>'+esc(b.tieu_de)+'</span>'+
        (ok?(learned[b.id]?'<span class="ck">&#10003;</span>':''):'<small>đang soạn</small>')+'</a>';
    });
  });
  var pk=Object.keys(D.pl||{}).sort(function(a,b){return parseInt(a.slice(2))-parseInt(b.slice(2))});
  if(pk.length){h+='<h3>Phụ lục</h3>';pk.forEach(function(k){
    h+='<a href="#'+k+'" class="'+(k===cur?'cur':'')+'"><span class="n">'+k.toUpperCase()+'</span><span>'+esc(D.pl[k].tieu_de)+'</span></a>'})}
  $('#side').innerHTML='<input type="search" id="q" placeholder="Tìm (Nhật, kana, Việt)" aria-label="Tìm kiếm"><div id="qres"></div>'+h;
  $('#q').value=lastQ;$('#q').oninput=function(){lastQ=this.value;doSearch()};doSearch();
}
var lastQ='',IDX=null;
function buildIdx(){
  IDX=[];
  function add(txt,href,lab){var t=txt.filter(Boolean).join(' ').toLowerCase();if(t)IDX.push({t:t,h:href,l:lab,s:txt[0]||''})}
  Object.keys(D.bai).forEach(function(id){var d=D.bai[id],L='Bài '+id;
    (d.hoi_thoai||[]).forEach(function(x){add([x.ja,x.kana,x.vi],'#bai-'+id,L+' · hội thoại')});
    (d.ba_tang||[]).forEach(function(x){['sgk','tu_nhien','kheo'].forEach(function(k){add([x[k],x['vi_'+(k==='tu_nhien'?'tu_nhien':k)]],'#bai-'+id,L+' · ba tầng')})});
    (d.mau_cau||[]).forEach(function(x){add([x.mau,x.nghia,x.vi_du,x.vi_du_vi],'#bai-'+id,L+' · mẫu câu')});
    (d.tu_vung||[]).forEach(function(x){add([x.tu,x.doc,x.nghia],'#bai-'+id,L+' · từ vựng')});
  });
  Object.keys(D.pl||{}).forEach(function(k){(D.pl[k].nhom||[]).forEach(function(g){(g.muc||[]).forEach(function(x){add([x.ja,x.kana,x.vi],'#'+k,'Phụ lục '+k.slice(2))})})});
}
function doSearch(){
  var q=lastQ.trim().toLowerCase(),r=$('#qres');if(!r)return;
  if(!q){r.innerHTML='';return}
  if(!IDX)buildIdx();
  var out=[],seen={};
  for(var i=0;i<IDX.length&&out.length<30;i++){var e=IDX[i];if(e.t.indexOf(q)>=0){var key=e.h+e.s;if(seen[key])continue;seen[key]=1;out.push(e)}}
  r.innerHTML=out.length?out.map(function(e){return '<a class="hit" href="'+e.h+'"><span class="jp" style="font-size:.95rem">'+esc(e.s)+'</span><small style="margin:0;display:block">'+esc(e.l)+'</small></a>'}).join(''):'<p style="font-size:.85rem;color:var(--mute)">Không thấy.</p>';
}
function plPage(k){
  var d=D.pl[k];stopAll();side(k);
  var h='<header class="hd"><div class="no">Phụ lục '+k.slice(2)+'</div><h1>'+esc(d.tieu_de)+'</h1></header>';
  if(d.gioi_thieu)h+='<p>'+esc(d.gioi_thieu)+'</p>';
  (d.nhom||[]).forEach(function(g){
    h+='<section><h2>'+esc(g.ten)+'</h2>'+(g.ghi_chu?'<p class="note">'+esc(g.ghi_chu)+'</p>':'')+
      '<div class="tablewrap"><table><tr><th>Nhật</th><th>Nghĩa</th><th>Dùng khi</th></tr>'+(g.muc||[]).map(function(m){
        return '<tr><td><div class="jp">'+esc(m.ja)+'</div><div class="kana">'+esc(m.kana)+'</div></td><td class="vi">'+esc(m.vi)+'</td><td class="vi" style="color:var(--ink)">'+esc(m.dung_khi)+'</td></tr>'}).join('')+'</table></div></section>';
  });
  $('#view').innerHTML=h;document.title=d.tieu_de+' · Sách kaiwa v2';applyOpts();window.scrollTo(0,0);
}

/* ---- views ---- */
function cover(){
  stopAll();side(null);
  var n=Object.keys(D.bai).length;
  var h='<div class="cover-page"><p class="ph" style="color:var(--mute)">Hội thoại tiếng Nhật cho người Việt</p><h1>Sách kaiwa v2</h1>'+
   '<p>Từ phản xạ tự nhiên đến lúc nói khéo, nói hay. '+n+' / '+IDS.length+' bài đã sẵn sàng.</p>'+
   '<h2>Sáu phần</h2><ol>'+D.muc_luc.phan.map(function(p){return '<li>'+esc(p.ten)+'</li>'}).join('')+'</ol>'+
   '<h2>Cách học mỗi bài</h2><div class="how"><span>nghe</span>&rarr;<span>đọc</span>&rarr;<span>ba tầng</span>&rarr;<span>shadowing</span>&rarr;<span>tự đáp</span></div>'+
   '<p style="color:var(--mute);font-size:.92rem">Nghe cả hội thoại trước, đọc theo, so ba cách nói của cùng một ý, nói đuổi theo giọng đọc, rồi tự đáp không nhìn gợi ý.</p>';
  var first=IDS.filter(function(i){return D.bai[i]})[0];
  if(first)h+='<p><a class="btn main" style="text-decoration:none;display:inline-block" href="#bai-'+first+'">Bắt đầu bài '+first+'</a></p>';
  $('#view').innerHTML=h+'</div>';
  document.title='Sách kaiwa v2';
}
function jpLine(t,cls){return '<div class="jp'+(cls?' '+cls:'')+'">'+esc(t)+'</div>'}
function bai(id){
  var d=D.bai[id],meta=titleOf(id);
  if(!d){cover();return}
  stopAll();side(id);
  var A=id,h='';
  var ph=d.phan||(meta&&meta.phan);
  h+='<header class="hd"><div class="no">Bài '+esc(id)+'</div><h1>'+esc(d.tieu_de||(meta&&meta.tieu_de))+'</h1>'+
     (d.tieu_de_ja?'<p class="ja">'+esc(d.tieu_de_ja)+'</p>':'')+'<div class="ph">Phần '+ph+' · '+esc(phanName(ph))+'</div></header>';
  if(d.muc_tieu)h+='<section><h2>Mục tiêu</h2><p>'+esc(d.muc_tieu)+'</p></section>';
  var chars=d.nhan_vat||[],side0=chars.length?chars[0].ten:'';
  h+='<section><h2>Cảnh</h2><p>'+esc(d.canh)+'</p><div class="chars">'+chars.map(function(c){
    return '<div class="char"><b>'+esc(c.ten)+'</b> '+(c.ten_vi?'('+esc(c.ten_vi)+') ':'')+'<br><span style="color:var(--mute)">'+esc(c.vai)+'</span></div>'}).join('')+'</div></section>';
  var ht=d.hoi_thoai||[],anyAudio=false;
  h+='<section><h2>Hội thoại</h2>';
  var hasH=ht.some(function(t,i){return hasAudio(A,'h'+pad(i+1)+'.mp3')});
  if(hasH)h+='<button class="btn main" data-all data-label="&#9654; Nghe cả hội thoại">&#9654; Nghe cả hội thoại</button>';
  h+='<div class="dialog">';
  ht.forEach(function(t,i){
    var f='h'+pad(i+1)+'.mp3',side=(t.nguoi===side0)?'A':'B';
    h+='<div class="turn '+side+'" data-i="'+i+'"><div class="who">'+esc(t.nguoi)+'</div><div class="bubble"><div class="row"><div>'+
      jpLine(t.ja,'')+'<div class="kana">'+esc(t.kana)+'</div><div class="vi">'+esc(t.vi)+'</div>'+
      (t.ghi_chu?'<div class="note">'+esc(t.ghi_chu)+'</div>':'')+'</div>'+
      (hasAudio(A,f)?playBtn('audio/'+A+'/'+f):'')+'</div></div></div>';
  });
  h+='</div></section>';
  var bt=d.ba_tang||[];
  h+='<section><h2>Ba tầng câu nói</h2>';
  bt.forEach(function(b,j){
    var n=j+1;
    function col(cls,lab,ja,vi,f){return '<div class="col '+cls+'"><div class="lab">'+lab+'</div><div class="row"><div>'+jpLine(ja)+'<div class="vi">'+esc(vi)+'</div></div>'+
      (hasAudio(A,f)?playBtn('audio/'+A+'/'+f):'')+'</div></div>'}
    h+='<div class="card"><div class="y">'+esc(b.y)+'</div><div class="cols">'+
      col('sgk','Sách giáo khoa',b.sgk,b.vi_sgk,'b'+n+'_sgk.mp3')+
      col('tn','Tự nhiên',b.tu_nhien,b.vi_tu_nhien,'b'+n+'_tn.mp3')+
      col('kheo','Khéo · dí dỏm',b.kheo,b.vi_kheo,'b'+n+'_kheo.mp3')+'</div>'+
      '<div class="expl">'+esc(b.giai_thich)+'</div></div>';
  });
  h+='</section>';
  var mc=d.mau_cau||[];
  h+='<section><h2>Mẫu câu</h2><div class="tablewrap"><table><tr><th>Mẫu</th><th>Nghĩa</th><th>Dùng khi</th><th>Ví dụ</th></tr>'+
    mc.map(function(m){return '<tr><td class="jp">'+esc(m.mau)+'</td><td>'+esc(m.nghia)+'</td><td>'+esc(m.dung_khi)+'</td><td><div class="jp">'+esc(m.vi_du)+'</div><div class="vi">'+esc(m.vi_du_vi)+'</div></td></tr>'}).join('')+
    '</table></div></section>';
  var tv=d.tu_vung||[];
  h+='<section><h2>Từ vựng</h2><div class="tablewrap"><table><tr><th>Từ</th><th>Cách đọc</th><th>Nghĩa</th></tr>'+
    tv.map(function(m){return '<tr><td class="jp">'+esc(m.tu)+'</td><td>'+esc(m.doc)+'</td><td>'+esc(m.nghia)+'</td></tr>'}).join('')+'</table></div></section>';
  if(d.chuyen_thu_vi)h+='<section><h2>Chuyện thú vị</h2><div class="fun"><h3>'+esc(d.chuyen_thu_vi.tieu_de)+'</h3><div>'+esc(d.chuyen_thu_vi.noi_dung)+'</div></div></section>';
  var sh=d.shadowing||{luot:[]};
  h+='<section><h2>Shadowing</h2>';
  (sh.luot||[]).forEach(function(k){
    var t=ht[k-1];if(!t)return;var f='h'+pad(k)+'.mp3',au=hasAudio(A,f);
    h+='<div class="shad"><span style="color:var(--mute)">#'+k+'</span><div class="t">'+jpLine(t.ja,'sj')+'<div class="kana">'+esc(t.kana)+'</div></div>'+
      (au?playBtn('audio/'+A+'/'+f)+'<button class="btn" data-rep="audio/'+A+'/'+f+'" data-label="Lặp ×3">Lặp ×3</button>':'')+'</div>';
  });
  if(sh.meo)h+='<p class="note" style="margin-top:10px"><b>Mẹo.</b> '+esc(sh.meo)+'</p>';
  h+='</section>';
  var td=d.tu_dap||[];
  h+='<section><h2>Tự đáp</h2>'+td.map(function(t){
    return '<div class="card"><div>'+esc(t.tinh_huong)+'</div>'+(t.loi_doi_phuong?jpLine(t.loi_doi_phuong):'')+
      '<details><summary>Xem gợi ý</summary>'+jpLine(t.goi_y)+'<div class="vi">'+esc(t.goi_y_vi)+'</div></details></div>'}).join('')+'</section>';
  h+='<div class="done"><label><input type="checkbox" id="learned"'+(learned[id]?' checked':'')+'> Đánh dấu đã học</label></div>';
  var ix=IDS.indexOf(id),prev=null,next=null;
  for(var i=ix-1;i>=0;i--)if(D.bai[IDS[i]]){prev=IDS[i];break}
  for(var i2=ix+1;i2<IDS.length;i2++)if(D.bai[IDS[i2]]){next=IDS[i2];break}
  h+='<div class="nav">'+(prev?'<a class="btn" style="text-decoration:none" href="#bai-'+prev+'">&larr; Bài '+prev+'</a>':'<span></span>')+
     (next?'<a class="btn" style="text-decoration:none" href="#bai-'+next+'">Bài '+next+' &rarr;</a>':'<span></span>')+'</div>';
  $('#view').innerHTML=h;
  document.title='Bài '+id+' · Sách kaiwa v2';
  applyOpts();window.scrollTo(0,0);
}

/* ---- options ---- */
function applyOpts(){
  var v=$('#view');
  v.classList.toggle('hide-kana',!opt.kana);
  v.classList.toggle('hide-vi',!opt.vi);
  v.classList.toggle('cover',opt.cover);
  if(!opt.cover)document.querySelectorAll('.jp.show').forEach(function(e){e.classList.remove('show')});
  $('#o-kana').checked=opt.kana;$('#o-vi').checked=opt.vi;$('#o-cover').checked=opt.cover;
  document.querySelectorAll('[data-sp]').forEach(function(b){b.classList.toggle('on',parseFloat(b.dataset.sp)===opt.sp)});
  player.playbackRate=opt.sp;
}
$('#o-kana').onchange=function(){opt.kana=this.checked;ls('kv2.kana',opt.kana?'1':'0');applyOpts()};
$('#o-vi').onchange=function(){opt.vi=this.checked;ls('kv2.vi',opt.vi?'1':'0');applyOpts()};
$('#o-cover').onchange=function(){opt.cover=this.checked;ls('kv2.cover',opt.cover?'1':'0');applyOpts()};
document.querySelectorAll('[data-sp]').forEach(function(b){b.onclick=function(){opt.sp=parseFloat(b.dataset.sp);ls('kv2.sp',String(opt.sp));applyOpts()}});
$('#menubtn').onclick=function(){document.body.classList.toggle('menu')};
$('#side').addEventListener('click',function(e){if(e.target.closest('a'))document.body.classList.remove('menu')});

/* ---- delegated clicks ---- */
document.addEventListener('click',function(e){
  var t=e.target;
  var home=t.closest('[data-home]');
  if(home){e.preventDefault();history.pushState(null,'',location.pathname+location.search);route();return}
  var pb=t.closest('.play');
  if(pb){
    if(pb===curBtn&&!player.paused){stopAll();return}
    stopAll();var tr=pb.closest('.turn');
    playFile(pb.dataset.src,pb);return}
  var all=t.closest('[data-all]');
  if(all){
    if(all.classList.contains('on')){stopAll();return}
    stopAll();all.classList.add('on');all.textContent='■ Dừng';
    var turns=[].slice.call(document.querySelectorAll('.turn')).filter(function(x){return x.querySelector('.play')});
    var tok=seqToken,k=0;
    (function step(){
      if(tok!==seqToken)return;
      if(k>=turns.length){stopAll();return}
      var tr=turns[k++];
      document.querySelectorAll('.turn.playing').forEach(function(e){e.classList.remove('playing')});
      tr.classList.add('playing');tr.scrollIntoView({block:'center',behavior:'smooth'});
      playFile(tr.querySelector('.play').dataset.src,null,function(){
        if(tok!==seqToken)return;timers.push(setTimeout(step,250))});
    })();
    return}
  var rep=t.closest('[data-rep]');
  if(rep){
    if(rep.classList.contains('on')){stopAll();return}
    stopAll();rep.classList.add('on');rep.textContent='■ Dừng';
    var tok2=seqToken,n=0,src=rep.dataset.rep;
    (function go(){
      if(tok2!==seqToken)return;
      if(n>=3){stopAll();return}
      n++;
      var t0=Date.now();
      playFile(src,null,function(){
        if(tok2!==seqToken)return;
        var len=Math.max(Date.now()-t0,1200);
        timers.push(setTimeout(go,len+300));
      });
    })();
    return}
  var jp=t.closest('.cover .jp');
  if(jp){jp.classList.toggle('show');return}
});
document.addEventListener('change',function(e){
  if(e.target.id==='learned'){
    var id=(location.hash.match(/^#bai-(\d+)/)||[])[1];if(!id)return;
    if(e.target.checked)learned[id]=1;else delete learned[id];
    ls('kv2.learned',JSON.stringify(learned));side(id);
  }
});

function route(){
  var m=location.hash.match(/^#bai-(\d+)/);
  var p=location.hash.match(/^#(pl\d+)/);
  if(p&&D.pl&&D.pl[p[1]])plPage(p[1]);else if(m&&D.bai[m[1]])bai(m[1]);else cover();
  applyOpts();
  var y=location.search.match(/[?&]y=(\d+)/);if(y)window.scrollTo(0,+y[1]);
  if(/[?&]dark=1/.test(location.search)){var r=document.documentElement.style;
    ['--bg:#16181b','--panel:#1f2226','--ink:#e6e4de','--mute:#9aa0a6','--line:#33373c','--accent:#e8806d','--accent-soft:#3a2622','--blue:#8ab4e0','--blue-soft:#23303d','--a-bg:#262a2f','--b-bg:#243126','--hi:#5a4d14','--note:#3a3418'].forEach(function(p){var kv=p.split(':');r.setProperty(kv[0],kv[1])})}
}
window.addEventListener('hashchange',route);
route();
})();
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
