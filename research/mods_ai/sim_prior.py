#!/usr/bin/env python3
"""Приоритет точек для отрядов симуляции (порт simulation_objects.evaluate_prior без множителя расстояния).
Запуск: python3 -I research/mods_ai/sim_prior.py [фракция ...]
Источник формулы: G.A.M.M.A. Rare Stashes Balance/gamedata/scripts/simulation_objects.script:252-342.
Свойства точек: G.A.M.M.A. Economy/.../configs/misc/simulation_objects_props.ltx (через research/ai_work/smarts.json
нельзя: там нет surge/all), поэтому файл свойств разбирается здесь заново."""
import re, sys, json, os, glob, collections
MODS='/home/claude/user_gamma/gamma/mods'
PF=MODS+"/G.A.M.M.A. Economy (don't disable, turn on Black Market to buy gear)/gamedata/configs/misc/simulation_objects_props.ltx"
def rd(p):
    b=open(p,'rb').read()
    for e in ('utf-8','cp1251'):
        try: return b.decode(e).replace('\r','')
        except Exception: pass
    return b.decode('latin1').replace('\r','')
sec={};par={};cur=None
for l in rd(PF).split('\n'):
    s=l.split(';')[0].strip()
    m=re.match(r'\[([^\]]+)\]\s*(?::\s*([\w,@ ]+))?',s)
    if m:
        cur=m.group(1); sec[cur]={}; par[cur]=[x.strip() for x in (m.group(2) or '').split(',') if x.strip()]; continue
    if cur and '=' in s:
        k,v=s.split('=',1); sec[cur][k.strip()]=v.strip()
def res(n,seen=()):
    d={}
    for p in par.get(n,[]):
        if p in sec and p not in seen: d.update(res(p,seen+(n,)))
    d.update(sec.get(n,{}))
    return d
SQ={'actor':0,'all':1,'base':1,'lair':0,'resource':2,'squad':0,'surge':3,'territory':1}
MO={'actor':0,'base':0,'lair':1,'monster':1,'resource':0,'squad':0,'surge':0,'territory':1}
MON=('monster','monster_predatory_day','monster_predatory_night','monster_vegetarian','monster_zombied_day','monster_zombied_night','monster_special','zoo_monster')
def num(d,k):
    try: return float(d.get(k,0) or 0)
    except ValueError: return 0.0
def prior(d,fac):
    p=5+num(d,fac)
    for k,v in (MO if fac in MON else SQ).items(): p+=v*num(d,k)
    return p
def allowed(d,fac):
    """smart_terrain.script:1507 target_precondition, без условий времени и заполненности"""
    if fac in MON:
        return (num(d,'all')>0 or num(d,'all_monster')>0 or num(d,fac)>0) and (num(d,'lair')>0 or num(d,'territory')>0)
    if fac=='zombied':
        return (num(d,'all')>0 or num(d,'all_stalker')>0 or num(d,fac)>0) and num(d,'territory')>0
    return (num(d,'all')>0 or num(d,'all_stalker')>0 or num(d,fac)>0) and (num(d,'base')>0 or num(d,'resource')>0 or num(d,'territory')>0)
# вместимость точек (max_population) из конфигов-победителей
en=[l.rstrip('\r\n') for l in open('/tmp/enabled.txt',encoding='utf-8') if l.strip()]
idx={}
for root in [os.path.join(MODS,m,'gamedata/configs/scripts') for m in en]+['/home/claude/anomaly_src/gamedata/configs/scripts']:
    for p in glob.glob(root+'/*/smart/*.ltx'):
        idx.setdefault(os.path.basename(p)[:-4].lower(),p)
def cfg(n):
    p=idx.get(n.lower()); o={}
    if not p: return o
    t=rd(p)
    for k in('max_population','default_faction','faction_controlled','respawn_params'):
        m=re.search(r'^\s*'+k+r'\s*=\s*([^;\n]*)',t,re.M)
        if m: o[k]=m.group(1).strip()
    return o
def rows():
    out=[]
    for n in sec:
        if n.startswith('default') or n in('actor','weak_lair'): continue
        d=res(n); c=cfg(n)
        out.append((n,d,c))
    return out
if __name__=='__main__':
    R=rows()
    facs=sys.argv[1:] or ['freedom','monolith','dolg','stalker','bandit','killer','army','ecolog','csky','renegade','greh','isg']
    for f in facs:
        cl=collections.defaultdict(list)
        for n,d,c in R:
            if allowed(d,f): cl[prior(d,f)].append((n,c.get('max_population','?')))
        print('==',f)
        for p in sorted(cl,reverse=True):
            lv=collections.Counter(n.split('_')[0] for n,_ in cl[p])
            cap=0
            for _,m in cl[p]:
                try: cap+=int(float(m))
                except ValueError: pass
            print('  класс %5.1f: точек %3d, вместимость ~%3d отрядов | %s'%(p,len(cl[p]),cap,' '.join('%s:%d'%kv for kv in sorted(lv.items()))))
