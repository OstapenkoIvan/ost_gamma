import sys,os,glob
base='/home/claude/user_gamma/gamma'
ml=[l.strip().lstrip('﻿') for l in open(base+'/profiles/G.A.M.M.A/modlist.txt',encoding='utf-8',errors='ignore') if l.strip() and not l.startswith('#')]
en=[l[1:] for l in ml if l[0]=='+' and not l.endswith('_separator')]  # high->low
for rel in sys.argv[1:]:
    hits=[]
    for i,m in enumerate(en):
        p=os.path.join(base,'mods',m,rel)
        if os.path.exists(p): hits.append((i,m))
    print(rel,'->',hits[:6])
