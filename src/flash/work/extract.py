import sys,os,re,json
EXCL=sys.argv[1]=='pre'
src=open('/home/claude/scripts/ures.py').read().split("S={}")[0]
exec(src)
if EXCL:
    files={r:f for r,f in files.items() if "Streamlined Weapon VFX" not in f}
skip=lambda r: '/plugins/' in r or r.startswith('configs/magazines') or 'upgrades/' in r
# parse with removal markers kept
def parse2(path):
    out=[];cur=None
    for line in open(path,encoding='latin-1',errors='ignore'):
        line=line.split(';')[0].rstrip()
        m=secre.match(line)
        if m:
            cur={'bang':m.group(1),'name':m.group(2).strip(),'parents':[p.strip() for p in (m.group(3) or '').split(',') if p.strip()],'kv':{},'rm':set()};out.append(cur);continue
        if cur is None: continue
        st=line.strip()
        if st.startswith('!') and '=' not in st:
            k=st[1:].strip(); cur['kv'].pop(k,None); cur['rm'].add(k)
        elif '=' in line:
            k,v=line.split('=',1);cur['kv'][k.strip()]=v.strip(); cur['rm'].discard(k.strip())
    return out
S={}
for r,f in sorted(files.items()):
    b=os.path.basename(r)
    if b.startswith('mod_') or skip(r): continue
    if not (r.startswith('configs/items/') or r.startswith('configs/weapons')): continue
    for s in parse2(f):
        if s['bang']: continue
        S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'rm':set()}
mods=sorted([(os.path.basename(r),f) for r,f in files.items() if os.path.basename(r).startswith('mod_system') and not skip(r)])
for b,f in mods:
    for s in parse2(f):
        if s['bang']:
            if s['name'] in S:
                T=S[s['name']]
                for k in s['rm']: T['kv'].pop(k,None); T['rm'].add(k)
                for k,v in s['kv'].items(): T['kv'][k]=v; T['rm'].discard(k)
                if s['parents']: T['parents']=s['parents']
        else:
            S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'rm':set(s['rm'])}
def get(n,k,d=0):
    if n not in S or d>30: return None
    if k in S[n]['kv']: return S[n]['kv'][k]
    if k in S[n]['rm']: return None
    for p in S[n]['parents']:
        v=get(p,k,d+1)
        if v is not None: return v
    return None
KEYS=['flame_particles','silencer_flame_particles','light_disabled','light_range','light_time','light_color','light_var_range','light_var_color','silencer_light_range','silencer_light_time','silencer_light_color','silencer_light_disabled','fire_point','fire_point_silencer','ammo_class','class','silencer_status','silencer_name','hit_power','inv_name','parent_section','visual','kind','rpm','misfire_probability']
out={}
for n in S:
    if not n.startswith('wpn_'): continue
    if get(n,'ammo_class') is None or get(n,'hit_power') is None: continue
    out[n]={k:get(n,k) for k in KEYS}
json.dump(out,open(f'/home/claude/flash/work/wpn_{sys.argv[1]}.json','w'),ensure_ascii=False,indent=0)
print(sys.argv[1],len(out))
