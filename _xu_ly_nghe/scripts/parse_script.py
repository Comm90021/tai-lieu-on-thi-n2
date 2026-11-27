import base64
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from pypdf import PdfReader
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from parse_options import rows, norm

# Windows' offline Japanese OCR is used only for bitmap text in the source PDF.
OCR = r"""
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$task=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetGenericArguments().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'} | Select-Object -First 1
function ResolveOp($op,$type){$t=$task.MakeGenericMethod($type).Invoke($null,@($op));$t.Wait();$t.Result}
$eng=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('ja'))
$imgs=Get-Content -Raw -Encoding UTF8 -LiteralPath $list | ConvertFrom-Json
$result=@{}
foreach($p in $imgs){
$f=ResolveOp ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
$s=ResolveOp ($f.OpenAsync(0)) ([Windows.Storage.Streams.IRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime])
$d=ResolveOp ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
$b=ResolveOp ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics.Imaging,ContentType=WindowsRuntime])
$r=ResolveOp ($eng.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime])
$result[$p]=@($r.Lines | ForEach-Object {foreach($w in $_.Words){$box=$w.BoundingRect;,@($box.X,$box.Y,$box.Width,$box.Height,$w.Text)}})
$b.Dispose();$s.Dispose()
}
[IO.File]::WriteAllText($out,($result | ConvertTo-Json -Depth 5))
"""


def raster_lines(path, dest):
    import pypdfium2 as pdf
    doc = pdf.PdfDocument(path)
    images = defaultdict(list)
    dest.mkdir(parents=True, exist_ok=True)
    for i, page in enumerate(doc):
        if not any(True for _ in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE])):continue
        fname=dest/f"raster-{i+1}.png"
        if not fname.exists():
            for obj in list(page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_TEXT],max_depth=1)):
                page.remove_obj(obj)
            page.render(scale=3).to_pil().convert("RGB").save(fname)
        images[i].append((page.get_height(),0,fname))
    files = [str(f) for im in images.values() for _,_,f in im]
    if not files:
        return {}
    listing, output = dest/"images.json", dest/"ocr.json"
    if not output.exists() or set(json.loads(output.read_text("utf-8-sig"))) != set(files):
        listing.write_text(json.dumps(files,ensure_ascii=False),"utf-8")
        command = f"$list='{listing}';$out='{output}';\n"+OCR
        subprocess.run(["powershell","-NoProfile","-NonInteractive","-EncodedCommand",base64.b64encode(command.encode("utf-16le")).decode()],check=True)
    results = json.loads(output.read_text("utf-8-sig"))
    from PIL import Image
    import numpy as np
    merged=defaultdict(list)
    for i, entries in images.items():
        for height,_,f in entries:
            im=np.asarray(Image.open(f).convert("RGB"))
            words=[]
            for x,y,w,h,t in results[str(f)]:
                if not t.strip():continue
                crop=im[int(y):int(y+h+1),int(x):int(x+w+1)]
                red=(crop[:,:,0]>155)&(crop[:,:,1]<130)&(crop[:,:,2]<130)
                words.append((y+h/2,x,norm(t),int(red.sum()),int((crop.min(axis=2)<140).sum()),h))
            lines=[]
            for mid,x,t,red,ink,h in sorted(words):
                if not lines or abs(mid-lines[-1][0])>15:lines.append((mid,[]))
                lines[-1][1].append((x,t,red,ink,h))
            columns=[]
            for mid,ws in lines:
                ws.sort()
                split=next((j for j,w in enumerate(ws[1:],1) if re.match(r"^[2-4][.、]?$",w[1]) and w[0]>im.shape[1]*.32 and re.match(r"^[13]",ws[0][1]) and w[0]-ws[j-1][0]>36),len(ws))
                columns.append((mid,ws[:split]))
                if split<len(ws):columns.append((mid,ws[split:]))
            for mid,ws in columns:
                line="".join(w[1] for w in ws).replace(" ","")
                if not line.strip() or max(w[4] for w in ws)<18 or line in ("ロ","口") or "☆" in line:continue
                if re.match(r"^[1-4]",line) and sum(w[2] for w in ws)>sum(w[3] for w in ws)*.45:
                    line+=" (正解:"+line[0]+")"
                merged[i].append((height-mid/3-3,ws[0][0]/3,["~"+line]))
    return merged


def extract(path, dest):
    images = raster_lines(path,dest/"ocr")
    stream=[]
    for i,page in enumerate(PdfReader(path).pages):
        groups=[]
        for y, spans in rows(page):
            line=" ".join(t for x,t,h in sorted(spans)).strip()
            if re.fullmatch(r"\d+|☆.*☆",line) or re.search(r"JLPT|Script Nghe|N2.*20\d\d",line,re.I):
                continue
            groups.append((y,0,[line]))
        groups.extend(images.get(i,[]))
        for _,_,lines in sorted(groups,key=lambda g:(-g[0],g[1])):
            for line in lines:
                if re.fullmatch(r"[.⋯…]+|[A-Z]{4,}",line):continue
                if stream and stream[-1].startswith("~") and not line.startswith(("~","問い","質問")) and not re.match(r"[\d男女]\s*(?:番|[:：])",line) and re.search(r"か\s*[?。]$",line):
                    line="問い "+line
                stream.append(line)
    (dest/"lines.txt").write_text("\n".join(stream),"utf-8")
    return stream


ANSWER=r"[\(（]?\s*(?:正\s*解|解\s*答)\s*[:：]?\s*([1-4])\s*[\)）]?"
SPEAKER=r"^([一-龯ぁ-んァ-ヶa-zA-Z0-9]{1,12})[:：](.*)"
def parse(ky, path, dest):
    blocks={}
    current=None
    n=0
    for line in extract(path,dest):
        compact=line.replace(" ","")
        # Some editions print the section kind after the number ("問題 1 課題理解").
        sec=re.fullmatch(r"問題([1-5])(?:[ぁ-んァ-ヶ一-龯]{1,8})?",compact)
        if sec:
            n=int(sec[1]); current=None
            continue
        # A next-item header can be glued after the previous line ("...問い10番先日..."); start a new line there.
        glued=re.split(r"問い\s*(?=\d{1,2}\s*番)",line)
        if len(glued)>1 and n:
            for piece in glued[:-1]:
                if piece.strip() and current: blocks[current].append(piece.removeprefix("~"))
            line=glued[-1]
            compact=line.replace(" ","")
        if line.startswith("~") and re.match(r"^~\d+番.*話しています",compact):
            compact=compact[1:]
        header=re.match(r"^(?:問い)?(\d{1,2})番[.、:]?(.*)",compact)
        if header and n:
            # Some scripts drop the "問題N" heading text; a restart at 1番 means the next section.
            if int(header[1])==1 and (n,1) in blocks and n<5:
                n+=1
            current=(n,int(header[1]))
            if current in blocks:
                raise ValueError(f"duplicate header {current}")
            blocks[current]=[]
            line=header[2]
        if current and line:
            blocks[current].append(line.removeprefix("~"))
    return {k:interpret(k,ls,ky) for k,ls in blocks.items()}


def interpret(key,lines,ky):
    n,num=key
    turns=[]; opts={}; subs=[]; answer=None; mode="script"
    if n>=3:
        # OCR sometimes puts several printed choices on one line ("2.価格。3.使い方。4.人").
        lines=[p for line in lines for p in re.split(r"(?<=[^\d.．])(?=[1-4][.．、])",line)]
    for line in lines:
        compact=line.replace(" ","")
        a=re.search(ANSWER,compact)
        clean=re.sub(ANSWER,"",compact).strip()
        sub=re.match(r"^質問([12])[:、.]?(.*)",clean)
        if sub and n==5:
            q=sub[2]
            tail=re.search(r"([1-4])$",q)
            subs.append([sub[1],q[:tail.start()] if tail else q,int(a[1]) if a else int(tail[1]) if tail else None])
            mode="sub";continue
        if a:
            if mode=="sub":
                subs[-1][2]=int(a[1])
            else:
                answer=int(a[1])
        if not clean: continue
        if mode=="sub" and re.match(r"^[1-4][ .、「]",line):continue
        if ky=="2023-07" and n<=2 and re.match(r"^[1-4]",clean) and (mode=="printed" or turns and turns[-1][1].endswith(("か。","か?"))):
            mode="printed";continue
        clean=re.sub(r"^(男|女)(?:[.．]|(?=\s))",r"\1:",clean)
        if re.match(r"^(男|女)\s+(?!番)",line):clean=line[0]+":"+clean[1:]
        # A leading number is a choice only in the appropriate section and sequence.
        opt=re.match(r"^([1-4])[.、:)]?(.*)",clean)
        numbered = mode=="opt" or re.match(r"^[1-4][ .、:)]",line) or not re.match(r"^[1-4](?:[0-9]|人|日|月|番|年|週間|時)",clean)
        # A repeated number right after a choice is an OCR misread of the next choice (e.g. "2." read for "3.").
        misread=bool(opt and mode=="opt" and n>=3 and int(opt[1])==len(opts) and len(opts)<4 and numbered)
        if opt and turns and n>=3 and (int(opt[1])==len(opts)+1 or misread) and (numbered or n==4 or turns[-1][1].endswith(("か。","か?","か"))):
            opts[len(opts)+1]=opt[2];mode="opt";continue
        if mode=="sub":
            subs[-1][1]+=clean;continue
        if mode=="opt":
            opts[len(opts)]+=clean;continue
        sp=re.match(SPEAKER,clean)
        qline=re.match(r"^(?:問い[:、]?|質問[:、])(.*)",clean)
        potential=re.match(r"^(?:男|女|[2-3二三]人|アナウンサー|会社|農家|旅館|この|先生|お母さん|店員|ラジオ|テレビ|話の|何について)",clean)
        if sp:
            turns.append([sp[1],sp[2]])
        elif qline or not turns or (potential and turns[-1][1].endswith(("。","?","!","ね","よ"))) or (not sp and len(clean)>8 and clean.endswith(("ですか。","ますか。","ですか?","ますか?")) and re.search("何|ど[のこ]|いつ|誰",clean)):
            turns.append(["ナ",qline[1] if qline else clean])
        else:
            turns[-1][1]+=clean
    if n>=3 and opts:
        # Two-column choice lists can leave "1.A。3.C。" inside one option; split those by their own numbers.
        fixed={}
        for k,v in opts.items():
            head,*rest=re.split(r"(?<=[^\d.．])(?=[1-4][.．、])",v)
            fixed.setdefault(k,head)
            for p in rest:
                m=re.match(r"([1-4])[.．、](.*)",p)
                fixed[int(m[1])]=m[2]
        opts=dict(sorted(fixed.items()))
    def question(s):
        parts=re.split(r"(?<=[。!?])",s)
        return next((p for p in reversed(parts) if p.strip()),s)
    q=(turns[0][1] if n==4 else question(turns[-1][1])) if turns else ""
    if n!=4 and q and turns[-1][0]!="ナ" and len(turns)>1:
        first=question(turns[0][1])
        if first in turns[-1][1]:
            turns[-1][1]=turns[-1][1].removesuffix(first)
            turns.append(["ナ",first]);q=first
    return dict(turns=turns,options=opts,subs=subs,answer=answer,q=q)
if __name__=="__main__":
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import pypdfium2 as pdf
    from run_ky import inputs,BUILD
    ky=sys.argv[1]
    if len(sys.argv)==2:
        for k,b in parse(ky,inputs(ky)[0],BUILD/ky).items():print(k,b["answer"],len(b["turns"]),b["q"],b["options"],b["subs"])
        sys.exit(0)
    i=int(sys.argv[2])
    pdf.PdfDocument(inputs(ky)[0])[i-1].render(scale=1.3).to_pil().save(BUILD/ky/f"page-{i}.png")
