import json
from pathlib import Path
B=Path('_xu_ly_nghe/build')
def item(ky,s):
 d=json.loads((B/'items'/f'n2-{ky}.json').read_text(encoding='utf8'))
 return next(i for g in d['mondai'] for i in g['items'] if i['id'].endswith(s))
def save(ky,patches):
 (B/ky/'overrides.json').write_text(json.dumps({f'n2-{ky}-{k}':v for k,v in patches.items()},ensure_ascii=False,indent=2),encoding='utf8')
def script(i):return [{'sp':t['sp'],'ja':t['ja']} for t in i['script']]
def opts(ky,id,options,question=None):
 it=item(ky,id); s=script(it)
 while s and (s[-1]['ja'].startswith(tuple(f'{n}.' for n in range(1,5)))):s.pop()
 if question and s and s[-1]['ja']!=question and id=='m3-4':s[-1]['ja']=question
 s += [{'sp':'ナ','ja':f'{n}. {t}'} for n,t in enumerate(options,1)]
 return {'options':options,'script':s,'note':'script PDF trang '+({'2018-12':'6–7','2018-07':'8–9','2011-12':'6–7'}[ky]),**({'question_ja':question} if question else {})}
a=['間に合ったんだから、いいですよ。','新幹線、行っちゃったんですか。','ぎりぎりかもしれませんね。'];q='道、渋滞してますね。新幹線の時間、間に合えばいいですけど。'
save('2019-12',{'m4-5':{'options':a,'question_ja':q,'script':[{'sp':'ナ','ja':q}]+[{'sp':'ナ','ja':f'{n}. {x}'} for n,x in enumerate(a,1)],'note':'script PDF trang 9'}})
a=['自分が気に入っているが、家族の評判は良くない。','自分が気に入っていないが、家族の評判はいい。','自分も家族も気に入っている。','自分も家族も気に入っていない。']
p=opts('2018-12','m3-1',a); s=p['script'];s[2]['ja']='うん。パンを作る機械を買ったんだ。材料を入れて、スイッチを押して、放っておけば、簡単にパンができちゃうんだ。焼きあがった時の香りとか、出来立ての味とか、たまらないんだよ。';s[3]['ja']='へえ、お父さんがパンを作ってくれて、お子さんも喜んでるんじゃない？';s[5]['ja']='奥さんの反応はどう？';s[6]['ja']='妻は毎日同じパンだから、飽きるって。';s[1]['ja']='最近、パン作るのに凝ってるんだって？'
save('2018-12',{'m3-1':p,'m5-1':{'answer':2,'note':'script PDF trang 11'},'m5-2':{'answer':4,'note':'script PDF trang 12'},'m5-3':{'answer':4,'note':'script PDF trang 13, câu hỏi 2; câu hỏi 1 bị gộp'}})
a=['海外からこの街を訪れる人が増えた理由','この映画が日本で話題になった理由','ある俳優が映画賞をとった理由','この街で映画が撮影された理由'];q='アナウンサーは何について話していますか。';p=opts('2018-07','m3-4',a,q);p['script'][0]['ja']='テレビでアナウンサーが話しています。今、若葉町の中央高校に来ています。去年からこちらの高校の校門の前で記念写真を取ろうという外国人の観光客がたくさん訪れるようになりました。それは、この高校で映画「青春ストーリー」が撮影されたためです。この映画は10年前に日本で公開され、大変話題になりました。この映画に出演していた俳優青木たくやさんが去年別の映画で世界的な映画賞を取ったことで、海外でもこの映画が注目されるようになったんだそうです。高校だけでなく、町のあちこちにこの映画が撮影された場所があり、ファンに大変人気があるとのことです。'
save('2018-07',{'m3-4':p,'m4-10':{'answer':2,'note':'script PDF trang 11: 設備もよければ文句ない; đáp án tổng đọc là 1'}})
p1=opts('2011-12','m3-1',['道に迷う原因。','地図の書き方。','道に迷わない方法。','道案内サービスの使い方。']);p2=opts('2011-12','m3-2',['食費の記録方法','食生活の変化','食生活の調査方法','食生活を調査する理由'])
save('2011-12',{'m3-1':p1,'m3-2':p2,'m4-6':{'answer':2,'note':'script PDF trang 9, phương án 2 màu đỏ'}})
i1=item('2010-12','m5-3-1'); i2=item('2010-12','m5-3-2');s1=script(i1);s2=script(i2);s1[-2]['ja']='二人はどこで昼ご飯を食べますか。';s1[-1]['ja']='二人はどこで昼ご飯を食べますか。';s2[-2]['ja']='二人はどこで昼ご飯を食べますか。';s2[-1]['ja']='二人はお昼を食べた後、どこへ行きますか。'
save('2010-12',{'m5-2':{'answer':4,'note':'script PDF trang 10–11: chọn điện thoại nhiều chức năng'},'m5-3-1':{'answer':2,'question_ja':'二人はどこで昼ご飯を食べますか。','script':s1,'note':'script PDF trang 11: ăn cạnh hồ 紅葉広場'},'m5-3-2':{'question_ja':'二人はお昼を食べた後、どこへ行きますか。','script':s2,'note':'script PDF trang 11: đi cưỡi ngựa 緑の広場'}})
save('2023-07',{'m1-5':{'answer':3,'note':'script PDF trang 3: đặt phong bì hôm nay, hướng dẫn khách ngày mai'}})
