KF=0.10


exec(open('/home/claude/scripts/build_doc2.py').read().split("out={}")[0])
TAG=[('rad','радиация',1),('expl','взрывы',1)]+TAG
PP=['armor','thr','burn','shock','chem','rad','psy','wound','expl','carry','arts']
dom=set(); DOMBY={}
for x in A:
    for y in A:
        if y is x or y['cls']!=x['cls']: continue
        a,b=x['A'],y['A']
        if all(b[p]>=a[p] for p in PP) and b['weight']<=a['weight'] and (any(b[p]>a[p] for p in PP) or b['weight']<a['weight']):
            dom.add(x['name']); DOMBY[x['name']]=y['name']; break
COL=[('armor','пули'),('thr','класс'),('burn','огонь'),('shock','электро'),('chem','химия'),('rad','радиация'),('psy','пси'),('wound','разрывы'),('expl','взрывы'),('weight','лёгкий'),('carry','перенос'),('arts','слоты')]
AN={'огонь','электро','химия','радиация'}
def role(t):
    t=set(t); c=bool(t&{'пули','класс'}); a=bool(t&AN) or ('пси' in t and not c)
    if c and (t&AN): return 1
    if c: return 0
    if a: return 2
    return 3
RN=['Бой — пули и класс брони','Универсалы — бой плюс защита от аномалий','Аномалии — огонь, электричество, химия, радиация, пси','Прочее — перенос, слоты, лёгкость, разрывы, взрывы']
def fmt(v,p):
    if p=='weight': return f"{v:g}"
    if p=='carry': return f"+{v:g}"
    return str(v)
out={}
for cls in CLS:
    xs=[x for x in A if x['cls']==cls and x['name'] not in dom]
    n=len(xs); k=max(2,math.ceil(KF*n))
    tags=collections.defaultdict(list)
    for p,t,sg in TAG:
        srt=sorted(xs,key=lambda x:-sg*x['A'][p]); thr=srt[k-1]['A'][p]
        if sum(1 for x in xs if (x['A'][p]>=thr if sg==1 else x['A'][p]<=thr))>2*k: thr=srt[0]['A'][p]
        if sum(1 for x in xs if x['A'][p]==thr)>2*k: continue
        for x in xs:
            if (x['A'][p]>=thr if sg==1 else x['A'][p]<=thr) and (x['A'][p]!=0 or p=='weight'): tags[x['sec']].append(t)
    tagsB=collections.defaultdict(list)
    for p,t,sg in TAG:
        srt=sorted(xs,key=lambda x:-sg*x['B'][p]); thr=srt[k-1]['B'][p]
        if sum(1 for x in xs if (x['B'][p]>=thr if sg==1 else x['B'][p]<=thr))>2*k: thr=srt[0]['B'][p]
        if sum(1 for x in xs if x['B'][p]==thr)>2*k: continue
        for x in xs:
            if (x['B'][p]>=thr if sg==1 else x['B'][p]<=thr) and (x['B'][p]!=0 or p=='weight'): tagsB[x['sec']].append(t)
    def rk(key,p):
        s=sorted(xs,key=lambda x:-x[key][p]); return {x['sec']:i for i,x in enumerate(s)}
    up=set()
    for p in('armor','thr'):
        rb,ra=rk('B',p),rk('A',p)
        for x in xs:
            if rb[x['sec']]-ra[x['sec']]>=4 and ra[x['sec']]<n//2: up.add(x['sec'])
    keep=[x for x in xs if tags[x['sec']]]
    def nm(x): return x['name']+(' ¹' if x['sprint'].strip()=='false' and cls!='outfit_exo' else '')+(' ↑' if x['sec'] in up else '')
    def fr(x): return '/'.join(FS[c] for c in faction(x['sec']))
    def cells(x,key):
        t=set((tags if key=='A' else tagsB)[x['sec']]); r=[]
        for p,tg in COL:
            s=fmt(x[key][p],p); r.append(f"**{s}**" if tg in t else s)
        return r
    hb=['Костюм','Фракция','Где взять','Пули','Класс','Огонь','Электро','Хим','Рад','Пси','Разрыв','Взрыв','Вес','Перенос','Слоты','Чем хорош']
    ha=['Костюм','Фракция','Пули','Класс','Огонь','Электро','Хим','Рад','Пси','Разрыв','Взрыв','Вес','Перенос','Слоты']
    SK=[lambda x:(-x['A']['armor'],-x['A']['thr']),lambda x:(-x['A']['armor'],-x['A']['thr']),lambda x:-(x['A']['burn']+x['A']['shock']+x['A']['chem']+x['A']['psy']),lambda x:(-x['A']['carry'],-x['A']['arts'])]
    def tbl(h,key,rowf):
        s='| '+' | '.join(h)+' |\n|'+' --- |'*len(h)+'\n'
        for ri in range(4):
            grp=[x for x in keep if role(tags[x['sec']])==ri]
            if not grp: continue
            s+='| **'+RN[ri]+'** |'+' |'*(len(h)-1)+'\n'
            for x in sorted(grp,key=SK[ri]): s+='| '+' | '.join(rowf(x))+' |\n'
        return s.strip()
    out[cls]={'before':tbl(hb,'B',lambda x:[nm(x),fr(x),source(x)]+cells(x,'B')+[', '.join(tags[x['sec']])]),
              'after':tbl(ha,'A',lambda x:[nm(x),fr(x)]+cells(x,'A')),
              'roles':collections.Counter(role(tags[x['sec']]) for x in keep)}
    print(cls,out[cls]['roles'])
json.dump(out,open('/tmp/doc3.json','w'),ensure_ascii=False)

mids={}
for cls in CLS:
    xs=[x for x in A if x['cls']==cls and x['name'] not in dom]
    n=len(xs); k=max(2,math.ceil(KF*n)); has=set()
    for p,t,sg in TAG:
        srt=sorted(xs,key=lambda x:-sg*x['A'][p]); thr=srt[k-1]['A'][p]
        if sum(1 for x in xs if (x['A'][p]>=thr if sg==1 else x['A'][p]<=thr))>2*k: thr=srt[0]['A'][p]
        if sum(1 for x in xs if x['A'][p]==thr)>2*k: continue
        for x in xs:
            if (x['A'][p]>=thr if sg==1 else x['A'][p]<=thr) and (x['A'][p]!=0 or p=='weight'): has.add(x['sec'])
    mids[cls]=[(x['name'],'/'.join(FS[c] for c in faction(x['sec']))) for x in xs if x['sec'] not in has]
print(json.dumps(mids,ensure_ascii=False,indent=0))
