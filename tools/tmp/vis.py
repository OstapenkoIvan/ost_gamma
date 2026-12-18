import re,glob,os,json,collections
V=collections.defaultdict(lambda: collections.defaultdict(set))
for p in glob.glob('/home/claude/tosox/stalker-anomaly-gamedata/gamedata/configs/gameplay/character_desc*.xml'):
    s=open(p,'rb').read().decode('cp1251','ignore')
    for m in re.finditer(r'<specific_character\s+id="([^"]+)"(.*?)</specific_character>',s,re.S):
        cid,body=m.group(1),m.group(2)
        c=re.search(r'<community>\s*([^<\s]+)',body); v=re.search(r'<visual>\s*([^<\s]+)',body); r=re.search(r'<rank>\s*(\d+)',body)
        if c and v:
            vis=v.group(1).replace('\\','/').split('/')[-1]
            V[vis][c.group(1)].add(int(r.group(1)) if r else -1)
json.dump({k:{c:sorted(r) for c,r in d.items()} for k,d in V.items()},open('/tmp/vis.json','w'))
print(len(V))
