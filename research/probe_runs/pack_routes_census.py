import re,collections,json,csv
P='/tmp/pack/'
pat=re.compile(r'\| SQUAD_LEVEL \| [^\[]+\[(\S+) x(\d+)[^\]]*\] \| (\S+) -> (\S+)')
pe=re.compile(r'\| SQUAD_ENTER \| [^\[]+\[(\S+) x\d+[^\]]*\] \| smart=(gar_\S+)')
edges=collections.Counter(); ent=collections.Counter()
for line in open(P+'ost_ai_probe_events.txt',errors='replace'):
    m=pat.search(line)
    if m:
        f,n,a,b=m.groups()
        if a!='nil' and b!='nil' and a!=b:
            f='zombied' if f.startswith('monster_zombied') else f
            edges[(f,a,b)]+=1
        continue
    m=pe.search(line)
    if m: ent[(m.group(1),m.group(2))]+=1
tot=collections.Counter()
for (f,a,b),n in edges.items(): tot[(a,b)]+=n
print(len(edges), sum(edges.values()))
for (a,b),n in tot.most_common(30): print(n,a,b)
bf=collections.Counter()
for (f,a,b),n in edges.items(): bf[f]+=n
print(bf)
gar=collections.defaultdict(collections.Counter)
for (f,s),n in ent.items():
    if f.startswith('monster'): f='mutants' if not f.startswith('monster_zombied') else 'zombied'
    gar[s][f]+=n
for s,c in sorted(gar.items(),key=lambda x:-sum(x[1].values())): print(s,sum(c.values()),dict(c.most_common(6)))
# census
cen=list(csv.DictReader(open(P+'ost_ai_probe_census.csv'),delimiter=';'))
zone=collections.defaultdict(collections.Counter); g=collections.defaultdict(dict); gp=collections.defaultdict(dict)
for r in cen:
    t=int(r['game_day'])*24+int(r['game_time'].split(':')[0])
    f=r['faction']
    if f.startswith('monster_zombied'): f='zombied'
    elif f.startswith('monster'): f='mutants'
    zone[t][f]+=int(r['npcs'])
    if r['level']=='l02_garbage':
        g[t][f]=g[t].get(f,0)+int(r['npcs']); gp[t][f]=gp[t].get(f,0)+int(r['points'])
json.dump({'edges':[[f,a,b,n] for (f,a,b),n in edges.items()],'garsm':{s:dict(c) for s,c in gar.items()},
 'zone':{t:dict(c) for t,c in zone.items()},'gar':g,'garp':gp},open('/tmp/ana/b.json','w'),ensure_ascii=False)
ts=sorted(zone); print(ts[0],ts[-1],len(ts))
for t in ts[::12]: print(t, dict(zone[t]))
