import re,glob,os,sys
src=open('/home/claude/scripts/ures.py').read()
exec(src.split("S={}")[0])
skip=lambda r: '/plugins/' in r or r.startswith('configs/magazines') or 'upgrades/' in r
S={}
for r,f in sorted(files.items()):
    b=os.path.basename(r)
    if b.startswith('mod_') or skip(r): continue
    if not r.startswith('configs/items/') or '/settings/' in r: continue
    for s in parse(f):
        if s['bang']: continue
        S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
mods=sorted([(os.path.basename(r),f) for r,f in files.items() if os.path.basename(r).startswith('mod_system') and not skip(r)])
for b,f in mods:
    for s in parse(f):
        if s['name'] in S:
            S[s['name']]['kv'].update(s['kv'])
            for pp in s['parents']:
                if pp.startswith('!'):
                    S[s['name']]['parents']=[x for x in S[s['name']]['parents'] if x!=pp[1:]]
                elif pp not in S[s['name']]['parents']: S[s['name']]['parents'].append(pp)
        elif not s['bang']:
            S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
def coll(n,d=0,kv=None):
    kv={} if kv is None else kv
    if n not in S or d>10: return kv
    for p in S[n]['parents']: coll(p,d+1,kv)
    kv.update(S[n]['kv']); return kv
