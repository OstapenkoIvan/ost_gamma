import sys, os, re, glob
A='/home/claude/anomaly_src/gamedata'; U='/home/claude/user_gamma/gamma'
ml=[l.strip().lstrip('﻿') for l in open(U+'/profiles/G.A.M.M.A/modlist.txt',encoding='utf-8',errors='ignore') if l.strip() and not l.startswith('#')]
en=list(reversed([l[1:] for l in ml if l[0]=='+' and not l.endswith('_separator')]))  # low->high
secre=re.compile(r'^\s*(!*)\[([^\]]+)\]\s*(?::\s*(.*))?$')
def parse(path):
    out=[];cur=None
    for line in open(path,encoding='latin-1',errors='ignore'):
        line=line.split(';')[0].rstrip()
        m=secre.match(line)
        if m:
            cur={'bang':m.group(1),'name':m.group(2).strip(),'parents':[p.strip() for p in (m.group(3) or '').split(',') if p.strip()],'kv':{}};out.append(cur);continue
        if cur and '=' in line:
            k,v=line.split('=',1);cur['kv'][k.strip()]=v.strip()
        elif cur and line.strip().startswith('!'):
            cur['kv'].pop(line.strip()[1:].strip(),None)
    return out
files={}
def add(gd):
    for f in glob.glob(gd+'/configs/**/*.ltx',recursive=True):
        rel=os.path.relpath(f,gd).lower(); files[rel]=f
add(A)
for m in en:
    gd=os.path.join(U,'mods',m,'gamedata')
    if os.path.isdir(gd): add(gd)
S={}
skip=lambda r: '/plugins/' in r or r.startswith('configs/magazines') or 'upgrades/' in r
for r,f in sorted(files.items()):
    b=os.path.basename(r)
    if b.startswith('mod_') or skip(r): continue
    if not (r.startswith('configs/items/') or r.startswith('configs/weapons') ): continue
    for s in parse(f):
        if s['bang']: continue
        S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
mods=sorted([(os.path.basename(r),f) for r,f in files.items() if os.path.basename(r).startswith('mod_system') and not skip(r)])
for b,f in mods:
    for s in parse(f):
        if s['bang']:
            if s['name'] in S:
                S[s['name']]['kv'].update(s['kv'])
                if s['parents']: S[s['name']]['parents']=s['parents']
        else:
            S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
def get(n,k,d=0):
    if n not in S or d>30: return None
    if k in S[n]['kv']: return S[n]['kv'][k]
    for p in S[n]['parents']:
        v=get(p,k,d+1)
        if v is not None: return v
    return None
if __name__=='__main__':
    keys=sys.argv[2].split(',')
    for t in sys.argv[1].split(','):
        if t not in S: print(t,'NOT FOUND'); continue
        print('==',t,'<-',S[t]['parents'],'|',os.path.relpath(S[t]['src'],U+'/mods')[:90])
        for k in keys: print('   ',k,'=',get(t,k))
