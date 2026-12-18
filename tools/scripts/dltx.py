import os,re,glob,sys
base='/home/claude/user_gamma/gamma'
ml=[l.strip().lstrip('﻿') for l in open(base+'/profiles/G.A.M.M.A/modlist.txt',encoding='utf-8',errors='ignore') if l.strip() and not l.startswith('#')]
en=[l[1:] for l in ml if l[0]=='+' and not l.endswith('_separator')]
def win(rel):
    for m in en:
        p=os.path.join(base,'mods',m,'gamedata',rel)
        if os.path.exists(p): return p
    p='/home/claude/anomaly_src/gamedata/'+rel
    return p if os.path.exists(p) else None
S={}; PAR={}
def parse(path, dltx=False):
    cur=None
    for raw in open(path,encoding='cp1251',errors='ignore'):
        line=raw.split(';')[0].rstrip()
        if not line.strip(): continue
        m=re.match(r'^\s*([!@]?)\[([^\]]+)\]\s*(?::\s*(.*))?$',line)
        if m:
            mod,cur,par=m.groups()
            if mod=='!' or mod=='@' or not dltx:
                S.setdefault(cur,{})
            else:
                S[cur]={}
            if par: PAR[cur]=[p.strip() for p in par.split(',')]
            continue
        if cur and '=' in line:
            k,v=line.split('=',1); k=k.strip()
            if k.startswith('!'): S[cur].pop(k[1:],None); continue
            S[cur][k]=v.strip()
        elif cur and line.strip().startswith('#include'): pass
def get(sec,k,seen=None):
    seen=seen or set()
    if sec in seen: return None
    seen.add(sec)
    if k in S.get(sec,{}): return S[sec][k]
    for p in PAR.get(sec,[]):
        v=get(p,k,seen)
        if v is not None: return v
    return None
if __name__=='__main__':
    files=sys.argv[1].split(',')
    for rel in files:
        p=win(rel); print('#base',p); parse(p)
    names={}
    for m in reversed(en):
        for f in glob.glob(os.path.join(base,'mods',m,'gamedata/configs/mod_system_*.ltx'))+glob.glob(os.path.join(base,'mods',m,'gamedata/configs/*/mod_system_*.ltx')):
            names[os.path.basename(f)]=f
    for n in sorted(names):
        parse(names[n],dltx=True)
    secs=sys.argv[2].split(','); keys=sys.argv[3].split(',')
    for s in secs:
        print('['+s+']', ' | '.join(f"{k}={get(s,k)}" for k in keys))
