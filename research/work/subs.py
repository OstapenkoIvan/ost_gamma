import re,sys,json,collections
sys.path.insert(0,'/home/claude/audit/work')
import luafn
REG=re.compile(r'RegisterScriptCallback\s*\(\s*["\'](\w+)["\']\s*,\s*([^\)\n]+?)\s*\)')
res=collections.defaultdict(list)
files=[l.rstrip('\n').split('\t') for l in open('resolved.tsv',encoding='utf-8')]
for f,mod,path in files:
    try: lines,cl,funcs=luafn.parse(path)
    except Exception as e: print('ERR',path,e); continue
    for ln,l in enumerate(cl,1):
        if 'RegisterScriptCallback' not in l or 'Unregister' in l and 'RegisterScriptCallback' not in l.replace('UnregisterScriptCallback',''): continue
        raw=lines[ln-1]
        for m2 in REG.finditer(raw):
            if raw[max(0,m2.start()-2):m2.start()]=='Un': continue
            res[m2.group(1)].append(dict(file=f,mod=mod,path=path,line=ln,handler=m2.group(2).strip()))
json.dump(res,open('subs.json','w'),ensure_ascii=False,indent=0)
for k in sorted(res,key=lambda k:-len(res[k]))[:45]: print(len(res[k]),k)
