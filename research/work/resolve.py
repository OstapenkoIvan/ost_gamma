import os,sys
MODS='/home/claude/user_gamma/gamma/mods'
PATCH='/home/claude/user_anom/anomaly/gamedata/scripts'
ANOM='/home/claude/audit/vanilla/repo/gamedata/scripts'
res={}
for f in os.listdir(ANOM):
    if f.endswith('.script'): res[f.lower()]=('anomaly',os.path.join(ANOM,f))
for f in os.listdir(PATCH):
    if f.endswith('.script'): res[f.lower()]=('modpack_patches',os.path.join(PATCH,f))
for l in open('/tmp/winners.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if not l: continue
    mod=l.split('/gamedata/')[0]; f=os.path.basename(l).lower()
    res[f]=(mod,os.path.join(MODS,l))
with open('resolved.tsv','w',encoding='utf-8') as o:
    for f in sorted(res):
        o.write(f"{f}\t{res[f][0]}\t{res[f][1]}\n")
print(len(res), sum(1 for v in res.values() if not os.path.exists(v[1])))
