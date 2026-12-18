import os,glob,re,sys
base='/home/claude/user_gamma/gamma'
ml=[l.strip().lstrip('﻿') for l in open(base+'/profiles/G.A.M.M.A/modlist.txt',encoding='utf-8',errors='ignore') if l.strip() and not l.startswith('#')]
en=[l[1:] for l in ml if l[0]=='+' and not l.endswith('_separator')]
roots=[os.path.join(base,'mods',m,'gamedata') for m in en]+['/home/claude/anomaly_src/gamedata']
def winner(rel):
    for r in roots:
        p=os.path.join(r,rel)
        if os.path.exists(p): return p
names=set()
for r in roots:
    for p in glob.glob(r+'/configs/items/trade/*.ltx'): names.add(os.path.basename(p))
for n in sorted(names):
    p=winner('configs/items/trade/'+n)
    s=None; hits=[]
    for line in open(p,encoding='cp1251',errors='ignore'):
        line=line.split(';')[0].strip()
        m=re.match(r'\[([^\]]+)\]',line)
        if m: s=m.group(1); continue
        if 'outfit' in line and '=' in line and s and s.startswith('supplies'):
            hits.append((s,line.split('=')[0].strip()))
    if hits: print(n, p.split('/mods/')[-1].split('/')[0] if '/mods/' in p else 'BASE', hits)
