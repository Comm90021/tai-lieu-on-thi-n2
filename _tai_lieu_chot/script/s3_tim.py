import json,glob,re,sys
pats={'toku':r'(し|て|で|め|い|き|り|け|え|け)(とい|どい|とく|どく)(て|た|ても|てもらえ|てくれ|ちゃ)','kke':r'(だ|た|っ|の)っけ[。?？ 」]','teiu':r'(っていうか|ってゆうか|ていうか|というか)','mon':r'(もん[かだ])','toko':r'とこ(?!ろ)'}
for f in sorted(glob.glob(r'd:\N2\JLPT N2 - 32 đề web\data\nghe\n2-*.js')):
    s=open(f,encoding='utf-8').read(); i=s.index('= {'); o=json.loads(s.rstrip().rstrip(';')[i+2:])
    k=f.split('n2-')[-1][:-3]
    for m in o['mondai']:
        for it in m['items']:
            for l in it.get('script',[]):
                for n,p in pats.items():
                    if re.search(p,l['ja']): print(n,k,'m%d'%m['n'],it['id'],l['ja'],'|',l['vi'])
