import os,re,glob,subprocess,json
MODS='/home/claude/user_gamma/gamma/mods'
en=[l.rstrip('\r\n') for l in open('/tmp/enabled.txt',encoding='utf-8') if l.strip()]
def rd(p):
    b=open(p,'rb').read()
    for e in ('utf-8','cp1251'):
        try: return b.decode(e).replace('\r','')
        except: pass
    return b.decode('latin1').replace('\r','')
# --- props with inheritance
PF=MODS+"/G.A.M.M.A. Economy (don't disable, turn on Black Market to buy gear)/gamedata/configs/misc/simulation_objects_props.ltx"
sec={};par={};cur=None;com={};last=''
for l in rd(PF).split('\n'):
    s=l.strip()
    if s.startswith(';'): last=s.lstrip('; -').strip(); continue
    m=re.match(r'\[([^\]]+)\]\s*(?::\s*([\w,@ ]+))?',s)
    if m:
        cur=m.group(1); sec[cur]={}; par[cur]=[x.strip() for x in (m.group(2) or '').split(',') if x.strip()]; com[cur]=last; last=''; continue
    if not s: last=''; continue
    if cur and '=' in s:
        k,v=s.split('=',1); sec[cur][k.strip()]=v.split(';')[0].strip()
def res(n,seen=()):
    d={}
    for p in par.get(n,[]):
        if p in sec and p not in seen: d.update(res(p,seen+(n,)))
    d.update(sec.get(n,{}))
    return d
# --- names
NF='/home/claude/gamma_repo/G.A.M.M.A/modpack_addons/287- G.A.M.M.A. Massive Text Overhaul Project - SageDaHerb and Dr.Pr1nkos/gamedata/configs/text/rus/st_smart_names.xml'
names=dict(re.findall(r'<string id="st_(\w+)_name">\s*<text>([^<]*)</text>',rd(NF)))
# --- smart ltx winners
def winner(rel):
    for m in en:
        p=os.path.join(MODS,m,'gamedata',rel)
        if os.path.isfile(p): return p,m
    p=os.path.join('/home/claude/anomaly_src/gamedata',rel)
    return (p,'anomaly') if os.path.isfile(p) else (None,None)
idx={}
for root in [os.path.join(MODS,m,'gamedata/configs/scripts') for m in en]+['/home/claude/anomaly_src/gamedata/configs/scripts']:
    for p in glob.glob(root+'/*/smart/*.ltx'):
        n=os.path.basename(p)[:-4].lower()
        idx.setdefault(n,p)   # first = highest priority
FACT=['stalker','bandit','csky','army','dolg','freedom','killer','ecolog','monolith','renegade','greh','isg','zombied']
rows=[]
for n in sec:
    if n.startswith('default') or n in('actor','weak_lair'): continue
    d=res(n)
    typ=[k for k in('base','territory','resource','lair') if float(d.get(k,0) or 0)>0]
    fa={k:d[k] for k in FACT if k in d and d[k] not in('0','')}
    if float(d.get('all',0) or 0)>0 or float(d.get('all_stalker',0) or 0)>0: fa['ALL']='1'
    cfg=idx.get(n.lower()); info={}
    if cfg:
        t=rd(cfg)
        for k in('max_population','respawn_idle','faction_controlled','faction_respawn_num','default_faction','respawn_params','respawn_only_smart'):
            m=re.search(r'^\s*'+k+r'\s*=\s*([^;\n]*)',t,re.M)
            if m: info[k]=m.group(1).strip()
        info['spawn_squads']=sorted(set(x.strip() for s in re.findall(r'^\s*spawn_squads\s*=\s*([^;\n]*)',t,re.M) for x in s.split(',') if x.strip()))
        info['cfg_mod']=cfg.split('/mods/')[1].split('/gamedata')[0] if '/mods/' in cfg else 'anomaly'
    rows.append(dict(smart=n,level=n.split('_')[0],name=names.get(n,''),comment=com.get(n,''),types=typ,sim_avail=d.get('sim_avail',''),factions=fa,**info))
json.dump(rows,open('/home/claude/audit/ai_work/smarts.json','w'),ensure_ascii=False,indent=0)
print(len(rows),sum(1 for r in rows if 'base' in r['types']), len(idx))
