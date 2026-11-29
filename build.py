import json
t=open('template.html',encoding='utf-8').read()
d=json.load(open('scenario.json',encoding='utf-8'))
for w in d['women']:
    for q in w['qs']:
        assert max(c['p'] for c in q['choices'])==q['max'], (w['name'],q['line'])
    assert sum(q['max'] for q in w['qs'])==100, w['name']
open('index.html','w',encoding='utf-8').write(t.replace('__SCENARIO__',json.dumps(d,ensure_ascii=False)))
print('ok')
