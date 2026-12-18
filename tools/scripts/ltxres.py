import sys, os, re, glob
root = sys.argv[1]; targets = sys.argv[2].split(',')
keys = ['inv_weight','ammo_mag_size','hit_power','rpm','fire_dispersion_base','cam_dispersion','cam_dispersion_inc','zoom_cam_dispersion','zoom_cam_dispersion_inc','misfire_start_condition','misfire_start_prob','condition_shot_dec','bullet_speed','fire_distance','silencer_status','cost']
secre = re.compile(r'^\s*(!*)\[([^\]]+)\]\s*(?::\s*(.*))?$')
def parse(path):
    out=[]; cur=None
    for line in open(path, encoding='latin-1', errors='ignore'):
        line=line.split(';')[0].rstrip()
        m=secre.match(line)
        if m:
            cur={'bang':m.group(1),'name':m.group(2).strip(),'parents':[p.strip() for p in (m.group(3) or '').split(',') if p.strip()],'kv':{}}
            out.append(cur); continue
        if cur and '=' in line:
            k,v=line.split('=',1); cur['kv'][k.strip()]=v.strip()
    return out
files=[f for f in glob.glob(root+'/**/*.ltx', recursive=True) if 'agazine' not in f and '/plugins/' not in f]
base=[f for f in files if '/configs/items/weapons/' in f and not os.path.basename(f).startswith('mod_system')]
mods=sorted([f for f in files if os.path.basename(f).startswith('mod_system')], key=os.path.basename)
S={}
for f in base:
    for s in parse(f):
        if not s['bang']: S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
for f in mods:
    for s in parse(f):
        if s['bang']:
            if s['name'] in S:
                S[s['name']]['kv'].update(s['kv'])
                S[s['name']]['parents'] += [p for p in s['parents'] if p not in S[s['name']]['parents']]
        else:
            S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
def get(n,k,d=0):
    if n not in S or d>20: return None
    if k in S[n]['kv']: return S[n]['kv'][k]
    for p in S[n]['parents']:
        v=get(p,k,d+1)
        if v is not None: return v
    return None
print('section | '+' | '.join(keys))
for t in targets:
    if t not in S: print(t,'NOT FOUND'); continue
    print(t+' | '+' | '.join(str(get(t,k)) for k in keys))
