exec(open('/tmp/tw.py').read().split('names=set()')[0])
import glob,os,re,collections
files={}
for r in reversed(roots):
    for p in glob.glob(r+'/configs/scripts/*/smart/*.ltx')+glob.glob(r+'/configs/scripts/*/*.ltx'):
        rel=p.split('/configs/scripts/')[1]; files[rel]=p
C=collections.defaultdict(collections.Counter)
facs=['isg','killer','dolg','freedom','army','monolith','stalker','csky','bandit','ecolog','greh','renegade']
for rel,p in files.items():
    lvl=rel.split('/')[0]
    s=open(p,encoding='cp1251',errors='ignore').read()
    for line in s.splitlines():
        line=line.split(';')[0]
        if 'spawn_squads' in line:
            for f in facs:
                for m in re.findall(r'\b'+f+r'_sim_squad\w*',line): C[f][lvl]+=1
for f in facs: print(f, C[f].most_common(12))
