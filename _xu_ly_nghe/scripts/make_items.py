KINDS=[("課題理解","Hiểu vấn đề"),("ポイント理解","Hiểu điểm chính"),("概要理解","Hiểu khái quát"),("即時応答","Phản xạ tức thời"),("統合理解","Hiểu tổng hợp")]
OCR_OPT="(chữ phương án lỗi OCR — nghe audio, xem script)"
OCR_Q="(câu hỏi lỗi OCR — xem script)"


def make(ky,blocks,paper,keys,segments):
    instr,printed,images=paper
    media={s["file"]:s for s in segments}
    exam="n2-"+ky
    root=dict(id=exam,ky=ky,label=f"{int(ky[5:])}/{ky[:4]}",status=dict(audio=True,script=ky!="2025-12",answers=True,vi=False),mondai=[])
    diffs=[];warnings=[]
    for n,(kind,vi) in enumerate(KINDS,1):
        prefix=f"audio/{ky}/m{n}-"
        group=dict(n=n,kind=kind,kind_vi=vi,intro_audio=prefix+"intro.mp3",instr_ja=instr[n],items=[])
        root["mondai"].append(group)
        for (m,num),b in blocks.items():
            if m!=n:continue
            file=f"m{n}-{num}.mp3";s=media[file]
            sub=b["subs"] or [(None,b["q"],b["answer"])]
            for k,q,ans in sub:
                no=f"{num}-{k}" if k else str(num)
                key=(n,no)
                p=printed.get(key,{}) if n<=2 or k else b["options"]
                img=images.get(key)
                opts=[dict(so=i,text=p.get(i) or (f"(hình {i})" if img else ""),vi="",img=img) for i in range(1,4 if n==4 else 5)]
                flag=False
                for o in opts:
                    if not o["text"]:o["text"]=OCR_OPT;flag=True
                if not q:q=OCR_Q;flag=True
                index=len(group["items"])
                official=keys.get(n,[])
                if len(official)>index:
                    if ans and official[index]!=ans:diffs.append([n,no,ans,official[index]])
                    ans=ans or official[index]
                else:warnings.append(f"m{n}-{no}: key unread")
                turns=list(b["turns"])
                if k:turns.append(("ナ",q))
                if n>=3 and not k:turns.extend(("ナ",f"{i}. {t}") for i,t in b["options"].items())
                script=[dict(sp=sp,ja=t,vi="") for sp,t in turns if t] if root["status"]["script"] else []
                if root["status"]["script"] and not script:script=[dict(sp="",ja=OCR_Q,vi="")];flag=True
                item=dict(id=f"{exam}-m{n}-{no}",no=no,audio=prefix+str(num)+".mp3",dur=s["dur"],answer_gap=s["answer_gap"],question_ja=q,options=opts,answer=ans,script=script,explain_vi="",traps_vi="",vocab=[])
                if flag:item["ocr_loi"]=True
                group["items"].append(item)
    return root,diffs,warnings
