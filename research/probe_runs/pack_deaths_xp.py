import csv,collections,re,json,sys
P='/tmp/pack/'
rows=list(csv.DictReader(open(P+'ost_ai_probe_npc.csv',encoding='utf-8',errors='replace'),delimiter=';'))
num=lambda v:float(v) if v not in ('',None) else 0.0
FAC=lambda f:'zombied' if f.startswith('monster_zombied') else f
# per NPC final cumulative record
last={}; first={}
for r in rows:
    if r['event'] in ('session',): continue
    i=r['id']+r['name']; first.setdefault(i,r); last[i]=r
on_h=off_h=0; on_d=off_d=0; xp_on=xp_off=0
prev_rank={}
for r in rows:
    if r['event']=='session': continue
    i=r['id']+r['name']; rk=num(r['rank'])
    if i in prev_rank and r['event']=='rank':
        d=rk-prev_rank[i]
        if d>0:
            if r['online']=='1': xp_on+=d
            else: xp_off+=d
    prev_rank[i]=rk
byf=collections.defaultdict(lambda: collections.Counter())
for i,r in last.items():
    f=FAC(r['faction']); 
    if f.startswith('monster') or f in('','trader'): continue
    t=num(r['ticks'])*0.5; to=num(r['t_online'])*0.5
    on_h+=to; off_h+=t-to
    c=byf[f]; c['h']+=t; c['hon']+=to; c['stay']+=num(r['t_stay']); c['move']+=num(r['t_move']); c['fs']+=num(r['t_fight_stalker']); c['fm']+=num(r['t_fight_mutant']); c['ticks']+=num(r['ticks'])
    c['xp']+=num(r['rank'])-num(first[i]['rank']); c['n']+=1
    if r['event']=='death':
        c['dead']+=1
        if r['online']=='1': on_d+=1; c['dead_on']+=1
        else: off_d+=1
print('online NPC-h',on_h,'offline',off_h,'deaths on',on_d,'off',off_d)
print('death/h on',on_d/on_h,'off',off_d/off_h,'xp/h on',xp_on/on_h,'off',xp_off/off_h)
out={'model':{'death_on':on_d/on_h,'death_off':off_d/off_h,'xp_on':xp_on/on_h,'xp_off':xp_off/off_h,'on_h':on_h,'off_h':off_h,'on_d':on_d,'off_d':off_d}}
fr=[]
for f,c in sorted(byf.items(),key=lambda x:-x[1]['n']):
    life=c['h']/c['dead']/24 if c['dead'] else None
    fr.append(dict(f=f,n=c['n'],dead=c['dead'],dead_on=c['dead_on'],life=life,xpday=c['xp']/c['h']*24 if c['h'] else 0,
      stay=c['stay']/c['ticks']*100,move=c['move']/c['ticks']*100,fs=c['fs']/c['ticks']*100,fm=c['fm']/c['ticks']*100,on=c['hon']/c['h']*100))
out['fac']=fr
for x in fr: print(x)
# kills
dead=[r for r in rows if r['event']=='death']
km=collections.Counter((FAC(r['killer_faction']),FAC(r['faction'])) for r in dead)
kg=collections.Counter((FAC(r['killer_faction']),FAC(r['faction'])) for r in dead if r['level']=='l02_garbage')
out['kills_all']=[[a,b,n] for (a,b),n in km.items()]
out['kills_gar']=[[a,b,n] for (a,b),n in kg.items()]
out['deaths_level']=collections.Counter(r['level'] for r in dead).most_common()
out['deaths_level_on']=collections.Counter(r['level'] for r in dead if r['online']=='1').most_common()
# tier changes
tc=[]
pt={}
for r in rows:
    if r['event']=='session': continue
    i=r['id']+r['name']
    if i in pt and r['tier']!=pt[i] and r['event'] in('rank','state','death','end','gone','level'):
        tc.append((FAC(r['faction']),pt[i],r['tier'],r['online'],r['level']))
    pt[i]=r['tier']
out['tierups']=tc; print('tierups',tc)
# garbage deaths by game day
gd=collections.Counter((int(r['game_day']),FAC(r['faction'])) for r in dead if r['level']=='l02_garbage')
out['gar_day']=[[d,f,n] for (d,f),n in gd.items()]
# deaths by hour of day on garbage
out['gar_hour']=collections.Counter(int(r['game_time'].split(':')[0]) for r in dead if r['level']=='l02_garbage').most_common()
# lifetimes of dead on garbage: hours_seen
out['legend']=[(r['game_day'],r['game_time'],r['faction'],r['tier'],r['killer_faction'],r['level']) for r in dead if r['tier'] in('legend','master','expert')]
json.dump(out,open('/tmp/ana/a.json','w'),ensure_ascii=False)
