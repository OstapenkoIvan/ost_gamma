import re,glob,os,json,sys,struct,math,collections
src=open('/home/claude/scripts/armor_tbl.py').read().split('res=[]')[0]
exec(src)
def f32(x): return struct.unpack('f',struct.pack('f',x))[0]
RAWK={'armor':None,'thr':'hit_fraction_actor','burn':'burn_protection','shock':'shock_protection','chem':'chemical_burn_protection','wound':'wound_protection','psy':'telepatic_protection','rad':'radiation_protection','expl':'explosion_protection','weight':'inv_weight','carry':'additional_inventory_weight','arts':'artefact_count'}
ADJ={'expl':0.45,'armor':0.8,'burn':1.0,'shock':0.102,'chem':1.32,'wound':0.58*1.20,'psy':1.70}
def rawbase(k):
    r={'armor':spine(k.get('bones_koeff_protection',''))}
    for p,key in RAWK.items():
        if key: r[p]=f(k.get(key),1 if p=='thr' else 0)
    return r
def rawdelta(sec):
    V=ukv(sec); d={}
    if 'bones_koeff_protection_add' in V: d['armor']=spine(V['bones_koeff_protection_add'])
    for p,key in RAWK.items():
        if key and key in V: d[p]=f(V[key])
    return d
def rgroups(k):
    seen=set(); order=[]
    st=[g.strip() for g in k.get('upgrades','').split(',') if g.strip()]
    while st:
        g=st.pop(0)
        if g in seen: continue
        seen.add(g); els=[e.strip() for e in ukv(g).get('elements','').split(',') if e.strip()]
        order.append([rawdelta(ukv(e).get('section','')) for e in els])
        for e in els:
            for x in ukv(e).get('effects','').split(','):
                if x.strip(): st.append(x.strip())
    return order
def disp(r):
    o={}
    for p,a in ADJ.items(): o[p]=math.ceil(f32(r[p])*a*100) if r[p]>0 else 0
    o['rad']=math.ceil(f32(r['rad'])*(100/0.055)/1.82143) if r['rad']>0 else 0
    o['thr']=round((1-r['thr'])*100)
    o['weight']=round(r['weight'],1); o['carry']=round(r['carry'],1); o['arts']=int(round(r['arts']))
    return o
res=[]
for s in O:
    k=ocoll(s); rt=k.get('repair_type','')
    if not rt.startswith('outfit_') or not k.get('bones_koeff_protection'): continue
    b=rawbase(k); a=dict(b)
    for g in rgroups(k):
        for p in b:
            vals=[e.get(p,0) for e in g]
            if p=='weight': best=min(vals+[0])
            elif p=='thr': best=0  # ADB reads section hit_fraction_actor, upgrades don't apply
            else: best=max(vals+[0])
            a[p]=f32(a[p]+best) if p not in('weight','carry','arts') else a[p]+best
    res.append({'sec':s,'name':names.get(k.get('inv_name'),k.get('inv_name')),'cls':rt,'cost':f(k.get('cost')),'sprint':k.get('sprint_allowed','true'),'B':disp(b),'A':disp(a)})
json.dump(res,open('/tmp/armor2.json','w'),ensure_ascii=False)
for x in res:
    if x['sec'] in('merc_coyote_outfit','cs_nbc_outfit','merc_exolight_outfit'): print(x['name'],x['B'],x['A'])
