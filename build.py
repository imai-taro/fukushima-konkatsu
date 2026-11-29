import json
t=open('template.html',encoding='utf-8').read()
d=json.load(open('scenario.json',encoding='utf-8'))
import os
d['women']=[w for w in d['women'] if os.path.exists(w['img'])]
print('使う人数',len(d['women']))
for w in d['women']:
    for q in w['qs']:
        assert max(c['p'] for c in q['choices'])==20, q['line']
        assert all('r' in c for c in q['choices']), q['line']
    # 自己紹介(1問目)は満点30、ほかは35。3問で100点
    for i,q in enumerate(w['qs']):
        k=1.5 if i==0 else 1.75
        for c in q['choices']: c['p']=max(round(c['p']*k),-100)
        q['max']=max(c['p'] for c in q['choices'])
    assert len(w['qs'])>=3
open('index.html','w',encoding='utf-8').write(t.replace('__SCENARIO__',json.dumps(d,ensure_ascii=False)))
print('ok')
