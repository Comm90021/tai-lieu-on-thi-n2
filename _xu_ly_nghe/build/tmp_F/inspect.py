import json,pathlib
p=pathlib.Path('_xu_ly_nghe/build')
for ky in ['2019-12','2018-12','2018-07','2011-12','2013-12','2012-12','2010-12','2023-07']:
 d=json.loads((p/'items'/f'n2-{ky}.json').read_text(encoding='utf8'))
 print('\n',ky)
 for g in d['mondai']:
  for i in g['items']:
   if i.get('ocr_loi') or not i['answer']:
    print(i['id'], 'answer',i['answer'],'q',i['question_ja'],'opts',[o['text'] for o in i['options']])
