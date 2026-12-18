import sys,re,glob,os
files=sys.argv[1:]
secre=re.compile(r'^\s*(!*)\[([^\]]+)\]\s*(?::\s*(.*))?$')
S={}
for f in files:
    cur=None
    for line in open(f,encoding='latin-1',errors='ignore'):
        line=line.split(';')[0].rstrip()
        m=secre.match(line)
        if m:
            b,n,p=m.group(1),m.group(2).strip(),[x.strip() for x in (m.group(3) or '').split(',') if x.strip()]
            if b:
                cur=S.setdefault(n,{'p':[],'kv':{}})
                cur['p']+= [x for x in p if x not in cur['p']]
            else:
                cur={'p':p,'kv':{}}; S[n]=cur
            continue
        if cur is not None and '=' in line:
            k,v=line.split('=',1); cur['kv'][k.strip()]=v.strip()
def g(n,k,d=0):
    if n not in S or d>20: return None
    if k in S[n]['kv']: return S[n]['kv'][k]
    for p in S[n]['p']:
        v=g(p,k,d+1)
        if v is not None: return v
for n in sorted(S):
    if not n.startswith('ammo_') or re.search(r'_(bad|verybad)$',n) or n in('ammo_base',) or 'knife' in n: continue
    kh=g(n,'k_hit'); ap=g(n,'k_ap'); c=g(n,'cost'); bs=g(n,'box_size'); air=g(n,'k_air_resistance')
    if kh is None: continue
    try: per=float(c)/float(bs)
    except: per=None
    print(f"{n}|hit={kh}|ap={ap}|air={air}|box={bs}|cost={c}|per={per and round(per)}")
