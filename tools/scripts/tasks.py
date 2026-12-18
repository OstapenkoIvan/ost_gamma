import os,re,glob,json,sys
base='/home/claude/user_gamma/gamma'
ml=[l.strip().lstrip('﻿') for l in open(base+'/profiles/G.A.M.M.A/modlist.txt',encoding='utf-8',errors='ignore') if l.strip() and not l.startswith('#')]
en=[l[1:] for l in ml if l[0]=='+' and not l.endswith('_separator')]
def win(rel):
    for m in en:
        p=os.path.join(base,'mods',m,rel)
        if os.path.exists(p): return p
    p='/home/claude/anomaly_src/'+rel
    return p if os.path.exists(p) else None
files={}
for f in glob.glob('/home/claude/anomaly_src/gamedata/configs/misc/task/tm_*.ltx'):
    files[os.path.basename(f)]=win('gamedata/configs/misc/task/'+os.path.basename(f))
for m in en:
    for f in glob.glob(os.path.join(base,'mods',m,'gamedata/configs/misc/task/*.ltx')):
        b=os.path.basename(f)
        if b not in files: files[b]=f
secs={}
# apply in low->high priority for mod_ patches: base files first, then mod_ files from lowest priority mod
order=[b for b in files if not b.startswith('mod_')]+sorted([b for b in files if b.startswith('mod_')])
for b in order:
    cur=None
    for line in open(files[b],encoding='cp1251',errors='ignore'):
        line=line.split(';')[0].strip()
        m=re.match(r'^[!@]?\[([^\]]+)\]',line)
        if m: cur=m.group(1); secs.setdefault(cur,{'file':b}); continue
        if cur and '=' in line:
            k,v=[x.strip() for x in line.split('=',1)]
            secs[cur][k]=v
out=[]
for s,d in secs.items():
    oc=d.get('on_complete','')
    r=re.search(r'reward_random_money\((\d+):(\d+)\)',oc); f=re.search(r'reward_money\((\d+)\)',oc)
    kind='random' if r else ('fixed' if f else ('fetch' if 'money_task_payment' in oc or 'fetch' in oc else None))
    out.append(dict(sec=s,file=d['file'],lo=int(r.group(1)) if r else (int(f.group(1)) if f else None),hi=int(r.group(2)) if r else (int(f.group(1)) if f else None),kind=kind,story=d.get('storyline'),rep=d.get('repeat_timeout'),oc=oc[:200]))
json.dump(out,open('/tmp/tasks.json','w'),ensure_ascii=False)
print(len(out)); print(sorted(set(files.values())))
