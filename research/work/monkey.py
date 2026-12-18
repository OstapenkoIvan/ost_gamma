import re,sys,collections,os
sys.path.insert(0,'/home/claude/audit/work')
import luafn
files=[l.rstrip('\n').split('\t') for l in open('resolved.tsv',encoding='utf-8')]
mods=set(f[0][:-7] for f in files)
PAT=re.compile(r'^\s*(?:_G\.)?([A-Za-z_]\w*)\.([A-Za-z_][\w\.]*)\s*=\s*(function\b|[A-Za-z_][\w\.]*\s*$)')
GPAT=re.compile(r'^\s*_G\.([A-Za-z_]\w*)\s*=\s*(function\b|[A-Za-z_][\w\.]*\s*$)')
FPAT=re.compile(r'^\s*function\s+([A-Za-z_]\w*)\.([A-Za-z_][\w\.:]*)\s*\(')
tg=collections.defaultdict(list)
for f,mod,path in files:
    me=f[:-7]
    try: lines,cl,funcs=luafn.parse(path)
    except Exception as e: continue
    for ln,l in enumerate(cl,1):
        m=PAT.match(l) or FPAT.match(l)
        if m:
            t=m.group(1)
            if t in mods and t!=me:
                tg[t+'.'+m.group(2)].append((f,mod,ln))
            continue
        g=GPAT.match(l)
        if g and me not in ('_g','_g_patches'):
            tg['_G.'+g.group(1)].append((f,mod,ln))
out=open('monkey.tsv','w',encoding='utf-8')
for k in sorted(tg,key=lambda k:(-len(set(x[0] for x in tg[k])),k)):
    v=tg[k]
    out.write(k+'\t'+str(len(set(x[0] for x in v)))+'\t'+'; '.join(f"{a}:{c} [{b}]" for a,b,c in v)+'\n')
out.close()
print('targets',len(tg),'multi',sum(1 for k in tg if len(set(x[0] for x in tg[k]))>1))
