import concurrent.futures
import json
import math
import re
import statistics
import subprocess
from pathlib import Path

from run_ky import ROOT, WEB, save

TOOLS=json.loads((ROOT/"tools.json").read_text("utf-8-sig"))
FALLBACK=Path("C:/Program Files (x86)/Labcenter Electronics/Proteus 8 Professional/BIN/ffmpeg.exe")


def ff():
    try:
        if Path(TOOLS["ffmpeg"]).is_file():
            return TOOLS["ffmpeg"]
    except OSError:
        pass
    return str(FALLBACK)


def media(path):
    cmd=[ff(),"-hide_banner","-nostdin","-i",str(path)]
    s=subprocess.run(cmd,capture_output=True).stderr.decode("utf-8","replace")
    m=re.search(r"Duration: (\d+):(\d+):([\d.]+)",s)
    if not m:raise ValueError(f"duration {path}: {s[-200:]}")
    return int(m[1])*3600+int(m[2])*60+float(m[3]),s


def detect(path,dest):
    cache=dest/"silences.json"
    if cache.exists():
        return json.loads(cache.read_text())
    source,_=media(path)
    cmd=[ff(),"-nostdin","-nostats","-i",str(path),"-map","0:a:0","-af","silencedetect=noise=-35dB:d=1.5","-f","null","-"]
    s=subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE).stderr.decode("utf-8","replace")
    gaps=[[float(a),float(b)] for a,b in re.findall(r"silence_end: ([\d.]+)\s*\|\s*silence_duration: ([\d.]+)",s)]
    obj=dict(source_duration=source,gaps=gaps)
    save(cache,obj);return obj


def plan(blocks,analysis,cap=245,tail_limit=38):
    T=analysis["source_duration"]
    early=[g for e,g in analysis["gaps"] if .05*T<e<.22*T and 6<g<16]
    late=[g for e,g in analysis["gaps"] if .74*T<e<.89*T and 4<g<15]
    long_gap=statistics.median(early) if early else 8.9
    short_gap=statistics.median(late) if late else 5.
    long_ends=[e for e,g in analysis["gaps"] if abs(g-long_gap)<1.5 and e>50]
    short_intro=bool(long_ends and long_ends[0]<215)
    specs=[]
    for m in range(1,6):
        subset=[(no,b) for (n,no),b in blocks.items() if n==m]
        intro=([90,31,77,28,40] if short_intro else [174,141,168,74,42])[m-1]
        specs.append((m,"intro",intro,3.15))
        chars=[sum(len(t) for _,t in b["turns"])+sum(map(len,b["options"].values())) for _,b in subset]
        mid=max(1,statistics.median(chars))
        for (no,b),c in zip(subset,chars):
            expected=[85,112,87,31,136][m-1]
            dur=expected*(.67+.33*min(2,max(.4,c/mid)))
            specs.append((m,str(no),dur,[long_gap,long_gap,short_gap,short_gap,short_gap][m-1] if not b["subs"] else long_gap))
    scale=(T-8)/sum(s[2] for s in specs)
    gaps=[(0.,0.)]+[(min(T,e),g) for e,g in analysis["gaps"] if e>3]
    # Cumulative cost for paths ending at each silence. The reading pause in
    # mondai 2 is much longer than the response pause and receives a large penalty.
    layers=[]; prev={0:0.}
    for idx,(m,no,dur,gap) in enumerate(specs):
        expect=dur*scale
        curr={};back={}
        for j,(e,g) in enumerate(gaps[1:],1):
            tail=T-e
            if idx==len(specs)-1 and tail>tail_limit:continue
            delta=abs(math.log(max(.1,g)/gap))
            gpen=(delta/.29)**2
            for k,cost in prev.items():
                length=e-gaps[k][0]
                if not max(5,expect*.36)<length<min(cap,expect*2.35):continue
                penalty=(math.log(length/expect)/(.39 if no=="intro" else .31))**2+gpen
                if idx==len(specs)-1:penalty+=((tail-8)/9)**2
                score=cost+penalty
                if score<curr.get(j,math.inf):
                    curr[j]=score;back[j]=(k,penalty)
        if not curr:raise ValueError(f"no silence path at m{m}-{no}")
        prev=curr;layers.append(back)
    j=min(prev,key=prev.get);segments=[]
    for (m,no,_,_),back in zip(reversed(specs),reversed(layers)):
        k,p=back[j];raw,g=gaps[j]
        start=max(0,gaps[k][0]-.16)
        end=min(raw-.16,raw-g+12)
        segments.append(dict(file=f"m{m}-{no}.mp3",start=round(start,3),end=round(end,3),dur=round(end-start,3),answer_gap=round(max(0,end-(raw-g)),3),confidence=round(math.exp(-p/9),3)))
        j=k
    return list(reversed(segments))


def cut(ky,path,blocks,dest):
    analysis=detect(path,dest)
    try:
        segments=plan(blocks,analysis)
    except ValueError:
        # Long two-part 5番 items can exceed 245 s; retry with a higher cap only when no path exists.
        try:
            segments=plan(blocks,analysis,cap=330)
        except ValueError:
            # Some sources have a long outro after the final answer pause.
            segments=plan(blocks,analysis,cap=330,tail_limit=125)
    folder=WEB/"audio"/ky
    folder.mkdir(parents=True,exist_ok=True)
    oldfile=dest/"segments.json"
    old={r["file"]:r for r in json.loads(oldfile.read_text())["segments"]} if oldfile.exists() else {}
    def encode(s):
        out=folder/s["file"];temp=out.with_suffix(".tmp.mp3")
        prior=old.get(s["file"],{})
        if all(prior.get(k)==s[k] for k in ("start","end")) and out.is_file() and out.stat().st_mtime>=path.stat().st_mtime and abs(out.stat().st_size-6000*s["dur"])<4500:return
        subprocess.run([ff(),"-nostdin","-v","error","-y","-ss",str(s["start"]),"-i",str(path),"-map","0:a:0","-t",str(s["dur"]),"-map_metadata","-1","-ac","1","-c:a","libmp3lame","-b:a","48k",str(temp)],check=True,stderr=subprocess.PIPE)
        temp.replace(out)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(encode,segments))
    prev=0;discard=[]
    for s in segments:
        if s["start"]>prev:discard.append([prev,s["start"]])
        prev=s["end"]
    if prev<analysis["source_duration"]:discard.append([prev,analysis["source_duration"]])
    save(dest/"segments.json",dict(source_duration=analysis["source_duration"],segments=segments,discarded=discard))
    return segments
