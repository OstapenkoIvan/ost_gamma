import sys, os, re, glob
roots = sys.argv[1].split("+"); gam = sys.argv[2]
mode = sys.argv[3]
keys = ['inv_name','visual','upgrades','ammo_class','inv_weight','ammo_mag_size','hit_power','rpm','fire_modes','fire_dispersion_base','cam_dispersion','cam_dispersion_inc','cam_max_angle','bullet_speed','fire_distance','silencer_status','condition_shot_dec','misfire_start_condition','repair_type','cost','parent_section']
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
def wfiles(root):
    fs=[f for f in glob.glob(root+'/**/*.ltx', recursive=True) if 'agazine' not in f and '/plugins/' not in f]
    return fs
S={}
def load_base(fs):
    for f in fs:
        for s in parse(f):
            if not s['bang']: S[s['name']]={'parents':s['parents'],'kv':dict(s['kv']),'src':f}
allf=[]
for r in roots:
    fs=wfiles(r); allf+=fs
    load_base([f for f in fs if '/configs/items/weapons/' in f and '/upgrades/' not in f and '[OPTIONALS]' not in f and not os.path.basename(f).startswith('mod_system')])
mods=sorted([f for f in allf if os.path.basename(f).startswith('mod_system') and '[OPTIONALS]' not in f and '/configs/' in f and '/plugins/' not in f], key=os.path.basename)
for f in mods:
    for s in parse(f):
        if s['bang']:
            if s['name'] in S:
                S[s['name']]['kv'].update(s['kv'])
                S[s['name']]['parents'] += [p for p in s['parents'] if p not in S[s['name']]['parents']]
        else:
            if s['name'] not in S or '/configs/items/weapons/' not in f: pass
            S.setdefault(s['name'],{'parents':s['parents'],'kv':{},'src':f})
            S[s['name']]['kv'].update(s['kv'])
def get(n,k,d=0):
    if n not in S or d>25: return None
    if k in S[n]['kv']: return S[n]['kv'][k]
    for p in S[n]['parents']:
        v=get(p,k,d+1)
        if v is not None: return v
    return None
if mode=='list':
    pat=sys.argv[4]
    for n in sorted(S):
        if not n.startswith('wpn_') or n.endswith('_hud'): continue
        ac=get(n,'ammo_class') or ''
        if re.search(pat, ac) and get(n,'rpm'):
            print(n, '|', get(n,'parent_section'), '|', ac.split(',')[0], '|', get(n,'cost'))
else:
    for t in sys.argv[4].split(','):
        if t not in S: print(t,'NOT FOUND'); continue
        print('==',t, os.path.relpath(S[t]['src'],'/home/claude'))
        for k in keys: print('  ',k,'=',get(t,k))
