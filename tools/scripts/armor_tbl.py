import re,glob,os,json,sys
exec(open('/home/claude/scripts/ures2.py').read())
O=S; ocoll=coll
# upgrades
exec(open('/home/claude/scripts/upres.py').read().split("seen=set()")[0])
U=S; ukv=kv
# damages
dmg=parse('/home/claude/user_gamma/gamma/mods/G.A.M.M.A. Outfits Balances/gamedata/configs/creatures/damages.ltx')
D={}
for s in dmg: D.setdefault(s['name'],{'parents':s['parents'],'kv':{}})['kv'].update(s['kv'])
def dkv(n,d=0,out=None):
    out={} if out is None else out
    if n not in D or d>10: return out
    for p in D[n]['parents']: dkv(p,d+1,out)
    out.update(D[n]['kv']); return out
def spine(sec):
    v=dkv(sec).get('bip01_spine')
    return float(v.split(',')[1]) if v else 0.0
names={}
for p in glob.glob('/home/claude/gamma_repo/G.A.M.M.A/modpack_addons/287-*/**/text/rus/*.xml',recursive=True)+glob.glob('/home/claude/gamma_repo/G.A.M.M.A/modpack_addons/**/text/rus/*.xml',recursive=True):
    s=open(p,'rb').read().decode('cp1251','ignore')
    for i,v in re.findall(r'<string id="([^"]+)">\s*<text>(.*?)</text>',s,re.S): names.setdefault(i,v.strip())
def f(x,d=0.0):
    try: return float(str(x).split(',')[0])
    except: return d
P=['armor','thr','burn','shock','chem','wound','psy','rad','weight','carry','arts']
def base(k):
    return {'armor':spine(k.get('bones_koeff_protection','')),'thr':1-f(k.get('hit_fraction_actor'),1),
      'burn':f(k.get('burn_protection')),'shock':f(k.get('shock_protection'))*0.102,'chem':f(k.get('chemical_burn_protection'))*1.32,
      'wound':f(k.get('wound_protection'))*0.696,'psy':f(k.get('telepatic_protection'))*1.7,'rad':f(k.get('radiation_protection')),
      'weight':f(k.get('inv_weight')),'carry':f(k.get('additional_inventory_weight')),'arts':f(k.get('artefact_count'))}
def updelta(sec):
    V=ukv(sec); d={}
    if 'bones_koeff_protection_add' in V: d['armor']=spine(V['bones_koeff_protection_add'])
    m={'hit_fraction_actor':('thr',-1),'burn_protection':('burn',1),'shock_protection':('shock',0.102),'chemical_burn_protection':('chem',1.32),
       'wound_protection':('wound',0.696),'telepatic_protection':('psy',1.7),'radiation_protection':('rad',1),'inv_weight':('weight',1),
       'additional_inventory_weight':('carry',1),'artefact_count':('arts',1)}
    for k,(p,mul) in m.items():
        if k in V: d[p]=d.get(p,0)+f(V[k])*mul
    return d
def groups(k):
    seen=set(); order=[]
    st=[g.strip() for g in k.get('upgrades','').split(',') if g.strip()]
    while st:
        g=st.pop(0)
        if g in seen: continue
        seen.add(g); els=[e.strip() for e in ukv(g).get('elements','').split(',') if e.strip()]
        order.append([updelta(ukv(e).get('section','')) for e in els])
        for e in els:
            for x in ukv(e).get('effects','').split(','):
                if x.strip(): st.append(x.strip())
    return order
res=[]
for s in O:
    k=ocoll(s); rt=k.get('repair_type','')
    if not rt.startswith('outfit_') or not k.get('bones_koeff_protection'): continue
    b=base(k); a=dict(b)
    for g in groups(k):
        for p in P:
            vals=[e.get(p,0) for e in g]
            if p=='weight': best=min(vals+[0])
            else: best=max(vals+[0])
            a[p]+=best
    res.append({'sec':s,'name':names.get(k.get('inv_name'),k.get('inv_name')),'cls':rt,'cost':f(k.get('cost')),'sprint':k.get('sprint_allowed','true'),'helmet':k.get('helmet_avaliable','true'),'b':b,'a':a})
json.dump(res,open('/tmp/armor.json','w'),ensure_ascii=False,indent=0)
print(len(res))
