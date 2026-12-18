# ltxdiff.py base.ltx a.ltx [b.ltx ...] : значения ключей по секциям, только где различаются
import sys,re
def parse(p):
    d={};sec=None
    for ln in open(p,encoding='cp1251',errors='replace'):
        ln=ln.split(';')[0].rstrip()
        if not ln.strip(): continue
        m=re.match(r'\s*!?!?\[([^\]]+)\]',ln)
        if m: sec=m.group(1); d.setdefault(sec,{}); continue
        m=re.match(r'\s*(!?[^=\s]+)\s*=?\s*(.*)',ln)
        if m and sec is not None: d[sec][m.group(1)]=m.group(2).strip()
    return d
fs=[parse(p) for p in sys.argv[1:]]
secs=[]
for f in fs:
    for s in f:
        if s not in secs: secs.append(s)
for s in secs:
    keys=[]
    for f in fs:
        for k in f.get(s,{}):
            if k not in keys: keys.append(k)
    out=[]
    for k in keys:
        vals=[f.get(s,{}).get(k,'—') for f in fs]
        if len(set(vals))>1: out.append((k,vals))
    if out:
        print(f'[{s}]')
        for k,v in out: print('  '+k.ljust(34)+' | '.join(x[:40] for x in v))
