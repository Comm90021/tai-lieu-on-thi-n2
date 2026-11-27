import argparse
import json
import math
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run_ky import BUILD, WEB, inputs, save
from segment_audio import media


def validate(ky,root=None):
    dest=BUILD/ky
    def load(p):return json.loads(p.read_text("utf-8"))
    if root is None:root=load(BUILD/"items"/f"n2-{ky}.json")
    info=load(dest/"segments.json"); audit=load(dest/"audit.json")
    errors=[];warn=list(audit["warnings"]);residuals=[];lengths=[];chars=[]
    T,_=media(inputs(ky)[2]); prev=0
    if abs(T-info["source_duration"])>.12:errors.append("source duration")
    intervals=[(a,b) for a,b in info["discarded"]]
    for s in info["segments"]:
        f=WEB/"audio"/ky/s["file"]
        # intro lặng nhân tạo (bản thu không có hướng dẫn, chuông câu 1 ở ngay giây 0): start==end, dài ~1 s (Opus 25/11)
        synth="intro" in s["file"] and s["start"]==s["end"] and prev<=s["start"]<=T and .5<=s["dur"]<=1.5
        if not (synth or (prev<=s["start"]<s["end"]<=T and 0<=s["answer_gap"]<=12 and abs(s["end"]-s["start"]-s["dur"])<.005)):errors.append(s["file"]+" timeline")
        prev=s["end"];intervals.append((s["start"],prev))
        if not f.exists():errors.append(s["file"]+" missing");continue
        d,meta=media(f)
        # intro: bản thu cũ có thể không có hướng dẫn -> intro giữ chỗ 1 s là hợp lệ (Opus 25/11)
        if not (0.5 if "intro" in s["file"] else 5)<=d<=335 or abs(d-s["dur"])>.18 or "mono" not in meta or "48 kb/s" not in meta:errors.append(s["file"]+" encoded duration/format")
        if s["confidence"]<.55:warn.append(s["file"]+" low confidence")
    cursor=0
    for a,b in sorted(intervals):
        if abs(a-cursor)>.01 or b<a:errors.append("coverage")
        cursor=b
    if abs(cursor-T)>.12:errors.append("source end")
    for g in root["mondai"]:
        n=g["n"]; items=g["items"];samples=[]
        if len(items)!=audit["counts"][str(n)]:errors.append(f"m{n} count")
        for idx,it in enumerate(items):
            name=it["id"];opts=it["options"];ocr=it.get("ocr_loi",False);bucket=warn if ocr else errors
            if not it["question_ja"] or (not it["script"] and ky!="2025-12"):bucket.append(name+" missing text")
            if not it["answer"] in range(1,4 if n==4 else 5):errors.append(name+" answer")
            if len(opts)!=(3 if n==4 else 4) or any(not o["text"] or (o["img"] and not (WEB/o["img"]).is_file()) for o in opts):bucket.append(name+" options")
            if not (WEB/it["audio"]).is_file():errors.append(name+" audio")
            if not it["no"].endswith("-2") and it["script"] and not ocr:
                ch=sum(len(t["ja"]) for t in it["script"]); dur=it["dur"]-it["answer_gap"]
                if ch:samples.append((name,ch,dur))
        if samples:
            ratio=statistics.median(d/c for _,c,d in samples)
            for name,c,d in samples:
                residuals.append(dict(id=name,chars=c,speech_window=round(d,1),residual_sec=round(d-ratio*c,1)))
                lengths.append(d);chars.append(c)
    worst=sorted(residuals,key=lambda r:-abs(r["residual_sec"]))[:10]
    corr=round(statistics.correlation(chars,lengths),3) if len(chars)>2 and len(set(chars))>1 else None
    if corr is not None and corr<.65:warn.append("weak duration correlation")
    result=dict(errors=errors,warnings=warn,answer_differences=audit["diffs"],correlation=corr,worst10=worst,minimum_confidence=min(s["confidence"] for s in info["segments"]))
    save(dest/"validation.json",result)
    print(ky,json.dumps(result,ensure_ascii=False))
    return result


if __name__=="__main__":
    sys.exit(bool(validate(sys.argv[1])["errors"]))
