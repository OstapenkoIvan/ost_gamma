import os,sys,glob
src=open('/home/claude/scripts/ures.py').read()
exec(src.split("S={}")[0])
S={}
for r,f in sorted(files.items()):
    b=os.path.basename(r)
    if b.startswith('mod_'): continue
    if 'upgrades' not in r and not r.startswith('configs/items/'): continue
    for s in parse(f):
        if s['bang']: continue
        if s['name'] in S: S[s['name']]['kv'].update(s['kv'])
        else: S[s['name']]={'parents':s['parents'],'kv':dict(s['kv'])}
mods=sorted([(os.path.basename(r),f) for r,f in files.items() if os.path.basename(r).startswith('mod_system')])
for b,f in mods:
    for s in parse(f):
        if s['name'] in S: S[s['name']]['kv'].update(s['kv'])
        elif not s['bang']: S[s['name']]={'parents':s['parents'],'kv':dict(s['kv'])}
def kv(n):
    out={}
    def c(n,d=0):
        if n not in S or d>8: return
        for p in S[n]['parents']: c(p,d+1)
        out.update(S[n]['kv'])
    c(n); return out
seen=set()
def group(g,depth=0):
    if g in seen: print('  '*depth+'-> '+g); return
    seen.add(g)
    G=kv(g); els=[e.strip() for e in G.get('elements','').split(',') if e.strip()]
    print('  '*depth+f'[{g}]')
    nxt=set()
    for e in els:
        E=kv(e); sec=E.get('section'); V={k:v for k,v in kv(sec).items()} if sec else {}
        print('  '*depth+f'  * {e} cost={E.get("cost")} tool={E.get("tools")} | '+', '.join(f'{k}={v}' for k,v in V.items()))
        for x in (E.get('effects') or '').split(','):
            if x.strip(): nxt.add(x.strip())
    for x in sorted(nxt): group(x,depth+1)
for o in sys.argv[1:]:
    print('=====',o); seen.clear()
    for g in kv(o).get('upgrades','').split(','):
        if g.strip(): group(g.strip())
