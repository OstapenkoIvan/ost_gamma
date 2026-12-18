import os,re,sys
A="290- Atmospherics Shaders Weathers and Reshade Latest - Hippobot/gamedata/configs/environment/weathers"
G="G.A.M.M.A. Weathers/gamedata/configs/environment/weathers"
files={}
for d in (A,G):
    for f in os.listdir(d): files[f]=os.path.join(d,f)
def lum(v): x,y,z=[float(t) for t in v.split(',')[:3]]; return 0.21*x+0.72*y+0.07*z
res={}
for f,p in sorted(files.items()):
    if 'indoor' in f: continue
    sec=None; d={}
    for ln in open(p,encoding='latin-1'):
        ln=ln.split(';')[0].strip()
        m=re.match(r'\[(\d\d):(\d\d):\d\d\]',ln)
        if m: sec=int(m.group(1))+int(m.group(2))/60; d[sec]={}; continue
        m=re.match(r'(sun_color|hemisphere_color)\s*=\s*(.*)',ln)
        if m and sec is not None: d[sec][m.group(1)]=lum(m.group(2))
    res[f]={h:max(v.get('sun_color',0),v.get('hemisphere_color',0)) for h,v in d.items()}
hours=sorted({h for r in res.values() for h in r})
print('file'.ljust(20)+''.join(f'{h:5.0f}' for h in hours))
for f,r in res.items():
    print(f.ljust(20)+''.join(f'{r.get(h,float("nan")):5.2f}' for h in hours))
