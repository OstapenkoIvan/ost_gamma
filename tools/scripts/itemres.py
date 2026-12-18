import sys, os, re, glob
A='/home/claude/anomaly_src'; G='/home/claude/gamma_repo/G.A.M.M.A/modpack_addons'
ml=[l.strip() for l in open('/home/claude/gnew/modlist.txt',encoding='utf-8',errors='ignore')]
enabled=[l[1:] for l in ml if l.startswith('+') and not l.endswith('_separator')]
enabled=list(reversed(enabled))  # low -> high priority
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
    return out
files={}  # relpath -> abs (priority override)
def add(root):
    for f in glob.glob(root+'/**/configs/**/*.ltx',recursive=True):
        rel=f[f.index('configs/'):].lower()
        files[rel]=f
add(A)
for m in enabled:
    p=os.path.join(G,m)
    if os.path.isdir(p): add(p)
S={}
base=[(r,f) for r,f in files.items() if not os.path.basename(r).startswith('mod_')]
for r,f in base:
    for s in parse(f):
        if not s['bang']:
            S.setdefault(s['name'],{'parents':s['parents'],'kv':{}})
            S[s['name']]['kv'].update(s['kv']); S[s['name']]['parents']=s['parents'] or S[s['name']]['parents']
mods=sorted([(os.path.basename(r),f) for r,f in files.items() if os.path.basename(r).startswith('mod_')])
for b,f in mods:
    for s in parse(f):
        S.setdefault(s['name'],{'parents':s['parents'],'kv':{}})
        S[s['name']]['kv'].update(s['kv'])
        if s['parents']: S[s['name']]['parents']=s['parents']
def get(n,k,d=0):
    if n not in S or d>25: return None
    if k in S[n]['kv']: return S[n]['kv'][k]
    for p in S[n]['parents']:
        v=get(p,k,d+1)
        if v is not None: return v
keys=sys.argv[2].split(',')
for t in sys.argv[1].split(','):
    print(t,'|',' | '.join(f"{k}={get(t,k)}" for k in keys))
