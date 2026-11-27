import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from pypdf import PdfReader
from pypdf._text_extraction import mult


def norm(text):
    return unicodedata.normalize("NFKC", text).strip()


def clean_text(text):
    # Drop layout spaces but keep the space in digit groups such as "0001 01".
    text = text.strip()
    if re.search(r"\d\s+\d", text):
        return re.sub(r"\s+", " ", text)
    return re.sub(r"\s+", "", text)


def split_options(raw, have):
    """Find consecutive choice markers (have+1, have+2, ...) in one printed row.

    Returns [(number, start, end)] where start/end delimit the marker itself.
    A marker is either a standalone digit after whitespace/row start, or a digit
    glued to Japanese text on its left and followed by a non-digit.
    """
    found = []
    pos = 0
    k = have + 1
    while k <= 4:
        pat = re.compile(rf"(?:^|(?<=\s)){k}(?=\s|[^\d\s])|(?<=[^\d\s]){k}(?=[^\d\s])")
        m = pat.search(raw, pos)
        if not m:
            break
        found.append((k, m.start(), m.end()))
        pos = m.end()
        k += 1
    return found


def rows(page, minfont=8.6):
    # Use the first baseline of each text run in PDF user space.
    spans = []
    def visit(text, cm, tm, font, size):
        if not text.strip():
            return
        mat = mult(tm, cm)
        height = size * (mat[2]**2 + mat[3]**2)**.5
        if height < minfont:
            return
        for j, line in enumerate(text.strip("\n").splitlines()):
            if line.strip():
                spans.append((mat[5]-j*height, mat[4], norm(line), height))
    page.extract_text(visitor_text=visit)
    groups = []
    for y, x, t, h in sorted(spans, reverse=True):
        if not groups or abs(groups[-1][0]-y)>2.3:
            groups.append((y, []))
        groups[-1][1].append((x,t,h))
    return groups


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from run_ky import inputs
    files = inputs(sys.argv[1])
    for index, p in [(1,-6),(3,-1),(0,0)]:
        page = PdfReader(files[index]).pages[p]
        print(index, list(page.images.keys())[:6])
        for y, spans in rows(page):
            if index==3 and y>240:
                continue
            print(round(y), [(round(x),t,round(h,1)) for x,t,h in sorted(spans)][:25])
def read_key(path,ky,counts):
    pages=PdfReader(path).pages
    year,month=map(int,ky.split("-"))
    pattern=rf"(?:0?{month}[/.-]{year}|{year}[/.-]0?{month})"
    for page in reversed(pages):
        table=rows(page)
        if any(re.search(pattern,"".join(t for x,t,h in sorted(s))) for _,s in table):
            break
    else: raise ValueError(f"missing answer page {ky}")
    active=False; halves=[[],[]]
    for y,s in table:
        text="".join(t for x,t,h in sorted(s))
        if "聴解" in text:
            active=True;continue
        if active:
            split=float(page.mediabox.width)/2-18
            for side,(left,right) in enumerate([(0,split),(split,999)]):
                spans=sorted((x,t) for x,t,h in s if left<=x<right)
                halves[side].append(spans)
    # Label column is centered close to the left edge of each half table.
    result={}
    for side,sections in enumerate(((1,3,5),(2,4))):
        data=halves[side]
        anchors=[x for row in data for x,t in row if "問題" in t]
        if not anchors:continue
        lo=min(anchors)+22
        numeric=[[int(t) for x,t in row if x>lo and t.isdigit()] for row in data]
        numeric=[row for row in numeric if row]
        pos=0
        for n in sections:
            nums=[]
            while pos+1<len(numeric) and len(nums)<counts.get(n,0):
                head,values=numeric[pos:pos+2]
                if head[0] not in (1,len(nums)+1) or any(v not in range(1,5) for v in values):
                    pos+=1;continue
                nums.extend(values);pos+=2
            if len(nums)==counts.get(n): result[n]=nums
    return result


def printed(path,ky,blocks,web):
    import pypdfium2 as pdf
    reader=PdfReader(path); doc=pdf.PdfDocument(path)
    instr=defaultdict(str); opts=defaultdict(dict); bounds={}
    n=0;key=None;collect=False;started=False
    for idx in range(max(0,len(reader.pages)-12),len(reader.pages)):
        page=reader.pages[idx]
        for y,spans in rows(page):
            s="".join(t for x,t,h in sorted(spans)).replace(" ","")
            if re.search(r"聴解",s) or re.match(r"問題1(?:問題1)?では",s):
                started=True
            if not started or re.match(r"(?:JLPT|N2|☆)",s) or (s.isdigit() and (y<65 or y>735)):continue
            sect=re.match(r"^問題([1-5])(?!\d)",s)
            head=re.match(r"^[\(]?(\d+)番[.)、]?$",s)
            sub=re.match(r"^質問([12])[:.]?$",s)
            if sect or head or sub:
                if key in bounds and bounds[key][0]==idx:
                    bounds[key][2]=max(bounds[key][2],y+8)
                key=None;collect=False
            if sect:
                n=int(sect[1]);instr[n]=s;collect=True
            elif head:
                # Same fallback as parse_script: a second 1番 after section 4 starts 問題5 without its heading.
                if head[1]=="1" and (n,"1") in bounds and n<5:
                    n+=1
                key=(n,head[1])
                bounds[key]=[idx,y+10,48]
            elif sub and n==5:
                last=max(i for m,i in blocks if m==5)
                key=(n,f"{last}-{sub[1]}")
                bounds[key]=[idx,y+10,48]
            elif collect:
                if "メモ" not in s:instr[n]+=s
            elif key and (n<=2 or "-" in key[1]):
                # Several choices can share one printed row ("1 ... 2 ..."), so split on the expected markers.
                raw=" ".join(t for x,t,h in sorted(spans)).strip()
                found=split_options(raw,len(opts[key]))
                if found and not raw[:found[0][1]].strip():
                    prefix=raw[:found[0][1]]
                    if prefix.strip() and opts[key]:
                        last=len(opts[key]);opts[key][last]=clean_text(opts[key][last]+prefix)
                    for j,(num,a,b) in enumerate(found):
                        end=found[j+1][1] if j+1<len(found) else len(raw)
                        opts[key][num]=clean_text(raw[b:end])
                elif found and opts[key]:
                    last=len(opts[key])
                    opts[key][last]=clean_text(opts[key][last]+raw[:found[0][1]])
                    for j,(num,a,b) in enumerate(found):
                        end=found[j+1][1] if j+1<len(found) else len(raw)
                        opts[key][num]=clean_text(raw[b:end])
                elif opts[key] and not s.isdigit() and "メモ" not in s:
                    opts[key][len(opts[key])]+=s
    # Some editions put all four answers on a single baseline. Match the
    # printed labels before Unicode normalization, which would fold ① into 1.
    compact_rows=[]
    for page in list(reader.pages)[-3:]:
        for line in page.extract_text().splitlines():
            tokens=re.split(r"(?<!\S)([1-4１-４])[ \t　]+",line.strip())
            if len(tokens)==9 and [norm(x) for x in tokens[1::2]]==list("1234"):
                compact_rows.append({j:t.strip().replace(" ","") for j,t in enumerate(tokens[2::2],1)})
    if len(compact_rows)>=2:
        last=max(num for m,num in blocks if m==5)
        for sub,values in enumerate(compact_rows[-2:],1):
            key=(5,f"{last}-{sub}")
            if len(opts[key])<4 and all(values.values()):opts[key]=values
    images={}
    for key,(idx,top,bottom) in bounds.items():
        if key[0]>2 and "-" not in key[1]:continue
        page=doc[idx]
        graphics=[o for o in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]) if o.get_bounds()[2]-o.get_bounds()[0]>42 and bottom-3 < sum(o.get_bounds()[1::2])/2 < top]
        if graphics or (len(opts[key])!=4 and top-bottom>70):
            relative=f"audio/{ky}/img/m{key[0]}-{key[1]}.png"
            out=web/relative;out.parent.mkdir(parents=True,exist_ok=True)
            page.render(scale=2,crop=(25,bottom,25,max(0,page.get_height()-top-6))).to_pil().save(out)
            images[key]=relative
    return instr,opts,images
