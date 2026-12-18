# Где и при каких условиях респавнятся отряды фракции (победители смартов по приоритету модов).
# Запуск: python3 -I tools/scripts/smart_spawns.py monolith   (VAN=1 — только ваниль Anomaly)
import os,re,sys,glob
MODS='/home/claude/user_gamma/gamma/mods'
VAN='/home/claude/anomaly_src/gamedata'
enabled=[] if os.environ.get("VAN") else [l.rstrip("\n") for l in open("/tmp/enabled.txt")]
def winner(rel):
    for m in enabled:
        p=os.path.join(MODS,m,'gamedata',rel)
        if os.path.isfile(p): return p,m
    p=os.path.join(VAN,rel)
    return (p,'vanilla') if os.path.isfile(p) else (None,None)
# collect all smart ltx rel paths
rels=set()
for p in glob.glob(VAN+'/configs/scripts/*/smart/*.ltx'): rels.add(os.path.relpath(p,VAN))
for m in enabled:
    for p in glob.glob(os.path.join(MODS,m,'gamedata/configs/scripts/*/smart/*.ltx')): rels.add(os.path.relpath(p,os.path.join(MODS,m,'gamedata')))
def parse(path):
    secs={};cur=None
    for line in open(path,encoding='cp1251',errors='replace'):
        l=line.split(';')[0].strip()
        m=re.match(r'\[([^\]]+)\]',l)
        if m: cur=m.group(1);secs.setdefault(cur,[]);continue
        if cur and l: secs[cur].append(l)
    return secs
fac=sys.argv[1]
for rel in sorted(rels):
    p,m=winner(rel)
    s=parse(p)
    st=dict(x.split('=',1) if '=' in x else (x,'') for x in s.get('smart_terrain',[]))
    st={k.strip():v.strip() for k,v in st.items()}
    out=[]
    if fac in st.get('faction_controlled','') or fac in st.get('default_faction',''):
        out.append(f"faction_controlled={st.get('faction_controlled')} default={st.get('default_faction')} num={st.get('faction_respawn_num')}")
    rp=st.get('respawn_params')
    if rp and rp in s:
        for line in s[rp]:
            sec=line.split('=')[0].strip()
            body=dict((x.split('=',1)[0].strip(),x.split('=',1)[1].strip()) for x in s.get(sec,[]) if '=' in x)
            if fac in body.get('spawn_squads',''):
                out.append(f"[{sec}] squads={body.get('spawn_squads')} num={body.get('spawn_num')}")
    if out:
        print(os.path.basename(rel)[:-4], f"maxpop={st.get('max_population')} idle={st.get('respawn_idle')} src={m[:30]}")
        for o in out: print('    ',o)
