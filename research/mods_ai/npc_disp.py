# Таблица разброса стрелка-NPC по секциям спавна (победитель spawn_sections_general.ltx) и итог в градусах
# при g_dispersion_base/g_dispersion_factor из настроек сложности.
# Запуск: python3 -I research/mods_ai/npc_disp.py [base factor]
import re,sys,math,os
MODS='/home/claude/user_gamma/gamma/mods'
F=[MODS+'/G.A.M.M.A. NPCs Faster Reactions/gamedata/configs/creatures/m_stalker.ltx',
   MODS+'/G.A.M.M.A. Actor Damage Balancer/gamedata/configs/creatures/spawn_sections_general.ltx',
   MODS+'/G.A.M.M.A. NPCs Faster Reactions/gamedata/configs/creatures/m_stalker_monolith.ltx',
   MODS+'/45- Stealth Overhaul - xcvb/gamedata/configs/creatures/m_stalker_zombied.ltx']
KEYS=['disp_walk_stand','disp_walk_crouch','disp_run_stand','disp_run_crouch','disp_stand_stand','disp_stand_crouch','disp_stand_stand_zoom','disp_stand_crouch_zoom']
sec={};par={};order=[];src={}
for f in F:
    cur=None
    for ln,l in enumerate(open(f,encoding='latin-1'),1):
        s=l.split(';')[0].strip()
        m=re.match(r'\[([^\]]+)\]\s*(?::\s*(.*))?$',s)
        if m:
            cur=m.group(1).strip(); sec.setdefault(cur,{}); par[cur]=[x.strip() for x in (m.group(2) or '').split(',') if x.strip()]; order.append(cur); src[cur]=(os.path.basename(f),ln); continue
        if cur and '=' in s:
            k,v=s.split('=',1); sec[cur][k.strip()]=(v.strip(),ln)
def get(n,k,seen=()):
    if n in sec and k in sec[n]: return sec[n][k][0]
    for p in par.get(n,[]):
        if p not in seen:
            r=get(p,k,seen+(n,))
            if r is not None: return r
    return None
base=float(sys.argv[1]) if len(sys.argv)>1 else 2.0
fac=float(sys.argv[2]) if len(sys.argv)>2 else 2.2
rank=0.8
print('секция | файл:строка | '+' | '.join(k[5:] for k in KEYS)+' || градусы при base=%s factor=%s ранг-множитель %s'%(base,fac,rank))
seen=set()
for n in order:
    if n in seen: continue
    seen.add(n)
    own=[k for k in KEYS if k in sec[n]]
    if not own: continue
    vals=[get(n,k) for k in KEYS]
    try: fv=[float(v) for v in vals]
    except Exception: continue
    deg=[rank*(v*fac+base) for v in fv]
    print(f"{n} | {src[n][0]}:{sec[n][own[0]][1]} | "+' | '.join(vals)+' || '+' '.join('%.2f'%d for d in deg))
