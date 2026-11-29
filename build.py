import json, os, copy
t = open('template.html', encoding='utf-8').read()
d = json.load(open('scenario.json', encoding='utf-8'))
common = json.load(open('common.json', encoding='utf-8'))['common']

d['women'] = [w for w in d['women'] if os.path.exists(w['img'])]
# 試作：賭け台本があれば差し替える
import glob
for f in glob.glob('gamble/gamble_*.json'):
    g = json.load(open(f, encoding='utf-8'))
    for q in g['qs'] + [g['kokuhaku']]:
        k = {c['kind']: c['p'] for c in q['choices']}
        assert sorted(k) == ['hit', 'miss', 'safe', 'trap'], (f, q['line'])
        assert k['hit'] == 20 and k['safe'] == 9 and k['trap'] <= -24 and -15 <= k['miss'] <= -5, (f, q['line'], k)
    assert len(g['qs']) == 10, f
    for w in d['women']:
        if w['id'] == g['id']:
            w.update(qs=g['qs'], kokuhaku=g['kokuhaku'], end=g['end'], gamble=True)
            print('賭け台本に差し替え', w['name'])
print('使う人数', len(d['women']), '（うちレア', sum(1 for w in d['women'] if w.get('rare')), '）')
ids = {w['id'] for w in d['women']}

def check(q, who):
    assert len(q['choices']) == 4, (who, q['line'])
    assert max(c['p'] for c in q['choices']) == 20, (who, q['line'])
    assert all(k in c for c in q['choices'] for k in ('t', 'p', 'r', 'why')), (who, q['line'])

def scale(q, k):
    for c in q['choices']:
        c['p'] = max(round(c['p'] * k), -100)
    q['max'] = max(c['p'] for c in q['choices'])

for cq in common:
    for c in cq['choices']:
        for wid in c['w']:
            if wid not in ids: print('共通問題の上書き先がいない（台本未統合？）', wid)

for w in d['women']:
    for q in w['qs']:
        check(q, w['id'])
    check(w['kokuhaku'], w['id'])
    assert len(w['qs']) >= 3
    for i, q in enumerate(w['qs']):
        scale(q, 1.5 if i == 0 else 1.75)
    # 共通問題を、この人向けの点・反応に解決して持たせる
    w['cq'] = []
    for cq in common:
        q = {'line': cq['line'], 'common': True, 'choices': []}
        for c in cq['choices']:
            p, r, why = c['w'].get(w['id'], [c['p'], c['r'], c['why']])
            q['choices'].append({'t': c['t'].replace('{from}', w['from']), 'p': p, 'r': r, 'why': why})
        check(q, w['id'] + ' 共通')
        scale(q, 1.75)
        w['cq'].append(q)
    k = w['kokuhaku']
    k['max'] = max(c['p'] for c in k['choices'])

open('index.html', 'w', encoding='utf-8').write(t.replace('__SCENARIO__', json.dumps(d, ensure_ascii=False)))
print('ok')
