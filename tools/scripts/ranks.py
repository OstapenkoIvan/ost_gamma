import os,re,glob,collections
base='/home/claude/user_gamma/gamma'
ml=[l.strip().lstrip('﻿') for l in open(base+'/profiles/G.A.M.M.A/modlist.txt',encoding='utf-8',errors='ignore') if l.strip() and not l.startswith('#')]
en=[l[1:] for l in ml if l[0]=='+' and not l.endswith('_separator')]
rels=set()
src='/home/claude/anomaly_src/gamedata/'
for f in glob.glob(src+'configs/scripts/*/smart/*.ltx'): rels.add(os.path.relpath(f,src))
for m in en:
    for f in glob.glob(os.path.join(base,'mods',m,'gamedata/configs/scripts/*/smart/*.ltx')): rels.add(os.path.relpath(f,os.path.join(base,'mods',m,'gamedata')))
def win(rel):
    for m in en:
        p=os.path.join(base,'mods',m,'gamedata',rel)
        if os.path.exists(p): return p
    p=src+rel; return p if os.path.exists(p) else None
cnt=collections.defaultdict(collections.Counter)
for rel in rels:
    p=win(rel); lvl=rel.split('/')[2]
    s=open(p,encoding='cp1251',errors='ignore').read()
    for line in s.splitlines():
        line=line.split(';')[0]
        if 'spawn_squads' in line:
            for tok in line.split('=',1)[1].split(','):
                tok=tok.strip()
                m=re.match(r'(\w+?)_sim_squad_(novice|advanced|veteran|master|sniper)',tok)
                if m and m.group(1) not in ('simulation',): cnt[lvl][m.group(2)]+=1
# also simulation.ltx initial
for lvl,c in sorted(cnt.items()):
    tot=sum(c.values())
    print(f"{lvl:22s}", ' '.join(f"{k}:{round(100*c[k]/tot)}%" for k in ['novice','advanced','veteran','master','sniper'] if c[k]), 'n=',tot)
