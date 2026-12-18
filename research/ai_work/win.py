#!/usr/bin/env python3
# win.py <relative path under gamedata, case-insens>  -> list of enabled mods having the file (first = winner), then base
import os,sys
MODS='/home/claude/user_gamma/gamma/mods'
en=[l.rstrip('\r\n') for l in open('/tmp/enabled.txt',encoding='utf-8') if l.strip()]
rel=sys.argv[1].lower().replace('\\','/')
def find(base,rel):
    cur=base
    for part in rel.split('/'):
        try: names=os.listdir(cur)
        except: return None
        m=[n for n in names if n.lower()==part]
        if not m: return None
        cur=os.path.join(cur,m[0])
    return cur
for m in en:
    p=find(os.path.join(MODS,m,'gamedata'),rel) if os.path.isdir(os.path.join(MODS,m)) else None
    if p: print('MOD ',p)
for base,tag in [('/home/claude/user_anom/anomaly/gamedata','EXES'),('/home/claude/audit/vanilla/repo/gamedata','VAN '),('/home/claude/anomaly_src/gamedata','ANOM')]:
    p=find(base,rel)
    if p: print(tag,p)
