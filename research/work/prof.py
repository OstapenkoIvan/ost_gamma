import re,json,collections
txt=open('/home/claude/audit/profiler_history_2026-12-14.txt',encoding='utf-8',errors='replace').read()
reps=re.split(r'(?=Ost Profiler - report #)',txt)
reps=[r for r in reps if r.strip()]
out=[]
for r in reps:
    m=re.search(r'Window: ([\d\.]+) s real time, frames: (\d+), avg frame: ([\d\.]+) ms',r)
    lua=re.search(r'top level\): ([\d\.]+) ms',r)
    rows=[]
    sec=r.split('TOP-')[1].split('CALLBACKS AS A WHOLE')[0]
    for l in sec.split('\n'):
        mm=re.match(r'\s*(\d+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+(\d+)\s+(\S+)\s+(.+)$',l)
        if mm: rows.append(dict(msf=float(mm.group(2)),cpf=float(mm.group(4)),avg=float(mm.group(5)),mx=int(mm.group(6)),cb=mm.group(7),h=mm.group(8).strip()))
    cbs=[]
    sec2=r.split('CALLBACKS AS A WHOLE')[1].split('BY SCRIPT FILE')[0]
    for l in sec2.split('\n'):
        mm=re.match(r'\s*([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+(\d+)\s+(\S+)\s*$',l)
        if mm: cbs.append(dict(msf=float(mm.group(1)),disp=float(mm.group(2)),pf=float(mm.group(3)),subs=int(mm.group(4)),cb=mm.group(5)))
    out.append(dict(win=float(m.group(1)),frames=int(m.group(2)),frame_ms=float(m.group(3)),lua=float(lua.group(1)),rows=rows,cbs=cbs))
json.dump(out,open('prof.json','w'))
# sessions: indices 4 (s1 final), 7 (s2 final), 8 (s3)
fin=[out[4],out[7],out[8]]
agg=collections.defaultdict(lambda:[None,None,None])
for i,r in enumerate(fin):
    for row in r['rows']: agg[(row['cb'],row['h'])][i]=row
print('sessions frames',[r['frames'] for r in fin],'lua',[r['lua'] for r in fin])
def key(k):
    v=agg[k]; return -max(x['msf'] for x in v if x)
for k in sorted(agg,key=key):
    v=agg[k]
    print(f"{k[0][:24]:24} {k[1][:58]:58} "+' | '.join((f"{x['msf']:.4f} {x['cpf']:5.2f} {x['avg']:8.1f} {x['mx']:7d}" if x else ' '*31) for x in v))
print()
ca=collections.defaultdict(lambda:[None,None,None])
for i,r in enumerate(fin):
    for c in r['cbs']: ca[c['cb']][i]=c
for k in sorted(ca,key=lambda k:-max(x['msf'] for x in ca[k] if x))[:30]:
    print(f"{k[:30]:30} "+' | '.join((f"{x['msf']:.4f} d{x['disp']:.4f} pf{x['pf']:5.2f} s{x['subs']:3d}" if x else ' '*30) for x in ca[k]))
