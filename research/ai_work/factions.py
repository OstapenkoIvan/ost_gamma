import json,re,os,glob,collections,subprocess
def rd(p):
    b=open(p,'rb').read()
    for e in('utf-8','cp1251'):
        try: return b.decode(e).replace('\r','')
        except: pass
def win(rel):
    o=subprocess.run(['python3','-I','/home/claude/audit/ai_work/win.py',rel],capture_output=True,text=True).stdout.split('\n')[0]
    return o[5:] if o else None
def ltx(p):
    S={};cur=None
    for l in rd(p).split('\n'):
        s=l.split(';')[0].strip()
        if not s: continue
        m=re.match(r'[!@]?\[([^\]]+)\]',s)
        if m: cur=m.group(1); S.setdefault(cur,[]); continue
        if cur is not None: S[cur].append(s)
    return S
W=json.load(open('/tmp/wpn_raw.json'))
def kind(w):
    k=W.get(w,{}).get('k',{}); return k.get('kind','?').replace('w_','')
F=['stalker','bandit','csky','army','dolg','freedom','killer','ecolog','monolith','renegade','greh','isg']
out={}
# loadouts
LD='configs/items/settings/npc_loadouts/'
for f in F:
    p=win(LD+'npc_loadouts_%s.ltx'%f)
    if not p: continue
    S=ltx(p); res={}
    for sec,lines in S.items():
        d=dict((a.split('=')[0].strip(),a.split('=')[1].strip()) for a in lines if '=' in a)
        if 'primary' not in d: continue
        prim=S.get(d['primary'],[]); kc=collections.Counter(); tot=0
        for e in prim:
            a=e.split(':'); w=a[0].strip(); wt=float(a[3]) if len(a)>3 and a[3] not in('d','') else 10
            kc[kind(w)]+=wt; tot+=wt
        ex=S.get(d.get('extra',''),[]); g=sum(float(e.split(':')[3]) for e in ex if e.startswith('grenade') and len(e.split(':'))>3); et=sum(float(e.split(':')[3]) for e in ex if len(e.split(':'))>3)
        res[sec]={'kinds':{k:round(100*v/tot) for k,v in kc.most_common()} if tot else {}, 'n':len(prim),'grenade_pct':round(100*g/et) if et else 0}
    out.setdefault(f,{})['loadouts']=res
# squads
p=win('configs/misc/squad_descr/squad_descr_default_stalkers.ltx'); S=ltx(p)
for sec,lines in S.items():
    d=dict((a.split('=')[0].strip(),a.split('=',1)[1].strip()) for a in lines if '=' in a)
    f=d.get('faction'); 
    if f in out and 'sim_squad' in sec and 'npc_in_squad' in d:
        out[f].setdefault('squads',{})[sec]=d['npc_in_squad']
# relations
p=win('configs/creatures/game_relations.ltx'); S=ltx(p)
rel=S.get('communities_relations',[])
hdr=None;M={}
t=rd(p); m=re.search(r'\[communities_relations\](.*?)\n\[',t,re.S)
for l in m.group(1).split('\n'):
    if l.strip().startswith(';') and 'stalker' in l and hdr is None:
        hdr=[x for x in re.split(r'[\s,;]+',l.strip('; \t')) if x]
    s=l.split(';')[0].strip()
    if '=' in s:
        k,v=s.split('=',1); M[k.strip()]=[x.strip() for x in v.split(',')]
out['_rel']={'hdr':hdr,'M':{k:M[k] for k in M if k in F or k=='actor'}}
# homes
R=json.load(open('/home/claude/audit/ai_work/smarts.json'))
def sqf(x):
    for k,v in [('army','army'),('bandit','bandit'),('csky','csky'),('duty','dolg'),('dolg','dolg'),('freedom','freedom'),('merc','killer'),('killer','killer'),('ecolog','ecolog'),('monolith','monolith'),('renegade','renegade'),('greh','greh'),('isg','isg'),('stalker','stalker')]:
        if k in x: return v
home=collections.defaultdict(collections.Counter)
for r in R:
    for f in set(filter(None,(sqf(x) for x in r.get('spawn_squads',[])))): home[f][r['level']]+=1
out['_home']={f:dict(c.most_common(6)) for f,c in home.items()}
json.dump(out,open('/home/claude/audit/ai_work/factions.json','w'),ensure_ascii=False,indent=1)
for f in F:
    if f not in out: continue
    L=out[f].get('loadouts',{})
    print('==',f,'| squads',out[f].get('squads',{}),'| home',out['_home'].get(f))
    for sec in sorted(L): print('  ',sec,L[sec]['kinds'],'gren%',L[sec]['grenade_pct'])
print(out['_rel']['hdr'])
for k,v in out['_rel']['M'].items(): print(k,v)
