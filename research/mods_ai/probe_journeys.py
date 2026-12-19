import re,sys,collections
p=sys.argv[1]
rx=re.compile(r'^\s*([\d.]+) \| (SQUAD_LEVEL|SQUAD_GONE|SQUAD_NEW) \| (\S+?)\[(\S+) x(\d+)')
lv=re.compile(r'\| (\S+) -> (\S+)\s*$')
path=collections.defaultdict(list); gone=set(); fac={}
MON=('monster','zombied')
for line in open(p,encoding='latin-1'):
    m=rx.match(line)
    if not m: continue
    t,ev,sq,f,n=m.groups(); fac[sq]=f
    if ev=='SQUAD_LEVEL':
        a=lv.search(line)
        if a:
            to=a.group(2)
            if not path[sq] or path[sq][-1]!=to: path[sq].append(to)
    elif ev=='SQUAD_GONE': gone.add(sq)
hum={s:p for s,p in path.items() if not fac[s].startswith(MON)}
moves=collections.Counter(min(len(p)-1,4) for p in hum.values())
print('human squads with level info',len(hum),'by #level changes (4=4+):',sorted(moves.items()))
# died after at least one move vs alive
mv=[s for s,p in hum.items() if len(p)>1]
print('moved >=1 level:',len(mv),'died later:',sum(1 for s in mv if s in gone))
st=[s for s,p in hum.items() if len(p)==1]
print('never changed level:',len(st),'died:',sum(1 for s in st if s in gone))
# Cordon starters
esc=[s for s,p in hum.items() if p[0]=='l01_escape']
reach=collections.Counter()
for s in esc:
    for l in set(hum[s][1:]): reach[l]+=1
print('started on Cordon:',len(esc),'reached:',reach.most_common())
nov=[s for s in esc if 'novice' in s]
print('  of them novice squads:',len(nov),'left Cordon:',sum(1 for s in nov if len(hum[s])>1),'died:',sum(1 for s in nov if s in gone))
# per faction moved share
byf=collections.defaultdict(lambda:[0,0,0])
for s,p in hum.items():
    b=byf[fac[s]]; b[0]+=1; b[1]+= len(p)>1; b[2]+= len(p)>2
for f,b in sorted(byf.items(),key=lambda x:-x[1][0]): print(f,'squads',b[0],'moved',b[1],'2+ maps',b[2])
