# Разбор журнала зонда: реальные переходы отрядов между точками (SQUAD_LEAVE -> SQUAD_ENTER).
# Запуск: python3 -I research/mods_ai/probe_transitions.py <ost_ai_probe_events.txt> [фракция ...]
import re,sys,collections
p=sys.argv[1]
last={}
tr=collections.Counter(); bylev=collections.Counter(); facs=collections.Counter()
rows=[]
rx=re.compile(r'^\s*([\d.]+) \| (SQUAD_LEAVE|SQUAD_ENTER) \| (\S+)\[(\S+) x(\d+) act=(\S+) tgt=(\S+) online=(\S+)\] \| smart=(\S+)')
rec=0
for line in open(p,encoding='latin-1'):
    if 'RECORDING' in line: rec+=1; last={}
    m=rx.match(line)
    if not m: continue
    t,ev,sq,fac,n,act,tgt,onl,smart=m.groups()
    if ev=='SQUAD_LEAVE': last[sq]=(smart,t)
    else:
        if sq in last:
            a=last.pop(sq)[0]
            rows.append((rec,float(t),sq,fac,int(n),a,smart,onl))
        else:
            rows.append((rec,float(t),sq,fac,int(n),None,smart,onl))
ALIAS={'rad2':'rad','ds2':'ds'}  # одна карта, два префикса имён точек
def lev(s):
    if not s: return None
    a=s.split('_')[0]
    return ALIAS.get(a,a)
tot=collections.Counter(); cross=collections.Counter()
for r in rows:
    if r[5] is None: continue
    f=r[3]; tot[f]+=1
    if lev(r[5])!=lev(r[6]): cross[f]+=1
print('faction transitions cross-level')
for f,c in tot.most_common(): print(f'{f:28s} {c:4d} {cross[f]:4d}')
print('new (no prior leave):',sum(1 for r in rows if r[5] is None))
for f in sys.argv[2:]:
    print('==',f)
    for r in rows:
        if r[3]==f: print(r)
