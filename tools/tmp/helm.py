import json,math,re
src=open('/home/claude/scripts/armor2.py').read(); src=src[:src.rindex('res=[]')]
exec(src)
def head(sec):
    v=dkv(sec).get('bip01_head')
    return float(v.split(',')[1]) if v else 0.0
def rawbase_h(k):
    r={'armor':head(k.get('bones_koeff_protection',''))}
    for p,key in RAWK.items():
        if key: r[p]=f(k.get(key),1 if p=='thr' else 0)
    return r
def rawdelta_h(sec):
    V=ukv(sec); d={}
    if 'bones_koeff_protection_add' in V: d['armor']=head(V['bones_koeff_protection_add'])
    for p,key in RAWK.items():
        if key and key in V: d[p]=f(V[key])
    return d
rd=rawdelta
globals()['rawdelta']=rawdelta_h
res=[]; types=collections.Counter()
for s in O:
    k=ocoll(s); rt=k.get('repair_type','')
    types[rt]+=1
    if 'helmet' not in rt or not k.get('bones_koeff_protection'): continue
    b=rawbase_h(k); a=dict(b)
    for g in rgroups(k):
        for p in b:
            vals=[e.get(p,0) for e in g]
            if p=='weight': best=min(vals+[0])
            elif p=='thr': best=0
            else: best=max(vals+[0])
            a[p]=f32(a[p]+best) if p not in('weight','carry','arts') else a[p]+best
    res.append({'sec':s,'name':names.get(k.get('inv_name'),k.get('inv_name')),'cls':rt,'cost':f(k.get('cost')),'B':disp(b),'A':disp(a)})
print(types.most_common(12))
json.dump(res,open('/tmp/helm.json','w'),ensure_ascii=False)
for x in sorted(res,key=lambda x:-x['A']['psy']):
    a=x['A']; print(f"{x['name'][:38]:38} {x['sec'][:26]:26} {x['cls']:14} arm{a['armor']:3} thr{a['thr']:3} burn{a['burn']:3} sh{a['shock']:3} ch{a['chem']:3} rad{a['rad']:3} psy{a['psy']:3} w{a['weight']}")
print('----')
got={x['sec'] for x in res}
for s in O:
    if s.startswith('helm_') and s not in got:
        k=ocoll(s); print(s, k.get('repair_type'), bool(k.get('bones_koeff_protection')), names.get(k.get('inv_name'),k.get('inv_name')))
