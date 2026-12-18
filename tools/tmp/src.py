import re,json,collections
vis=json.load(open('/tmp/vis.json'))
p="/home/claude/user_gamma/gamma/mods/29- Dux's Innemurable Characters Kit - DuxFortis/gamedata/configs/items/settings/death_outfits.ltx"
sec=None; O=collections.defaultdict(list)
for line in open(p,encoding='cp1251',errors='ignore'):
    line=line.split(';')[0].strip()
    m=re.match(r'\[([^\]]+)\]',line)
    if m: sec=m.group(1); continue
    if sec=='outfit_by_visual' and '=' in line:
        v,o=[x.strip() for x in line.split('=',1)]
        out=o.split(',')[0].strip()
        if out: O[out].append(v)
pat=[('dolg','dolg'),('duty','dolg'),('merc','killer'),('killer','killer'),('mono','monolith'),('soldier','army'),('voen','army'),('army','army'),('milit','army'),('free','freedom'),('svob','freedom'),('neutral','stalker'),('nebo','csky'),('csky','csky'),('band','bandit'),('ecolog','ecolog'),('scien','ecolog'),('isg','isg'),('greh','greh'),('sin','greh'),('renegade','renegade'),('zombi','zombied')]
def comm(v):
    if v in vis: return set(vis[v].keys())
    for k,c in pat:
        if k in v.lower(): return {c+'?'}
    return {'?'}
A=json.load(open('/tmp/armor.json'))
res={}
for a in A:
    vs=O.get(a['sec'],[])
    cs=collections.Counter()
    for v in vs:
        for c in comm(v): cs[c]+=1
    res[a['sec']]={'name':a['name'],'cls':a['cls'],'cost':a['cost'],'vis':len(vs),'comm':dict(cs)}
json.dump(res,open('/tmp/src.json','w'),ensure_ascii=False)
for k,v in sorted(res.items(),key=lambda x:x[1]['cls']): print(v['cls'][7:],k,v['name'],int(v['cost']),v['vis'],v['comm'])
