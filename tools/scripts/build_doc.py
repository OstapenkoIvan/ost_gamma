import json,collections,math
A=json.load(open('/tmp/armor2.json')); SRC=json.load(open('/tmp/src.json'))
FN={'stalker':'Одиночки','csky':'ЧН','dolg':'Долг','freedom':'Свобода','killer':'Наёмники','army':'Военные','bandit':'Бандиты','monolith':'Монолит','ecolog':'Экологи','isg':'ИИГ','greh':'Грех','renegade':'Ренегаты'}
PREF=[('merc_','killer'),('dolg','dolg'),('exo_dolg','dolg'),('nbc_dolg','dolg'),('cs_','csky'),('isg','isg'),('svoboda','freedom'),('freedom','freedom'),('nbc_freedom','freedom'),('nbc_merc','killer'),('monolit','monolith'),('military_bandit','bandit'),('military_','army'),('army','army'),('bandit','bandit'),('greh','greh'),('renegade','renegade'),('ecolog','ecolog'),('exo_merc','killer'),('light_merc','killer'),('light_voen','army'),('light_loner','stalker'),('stalker','stalker'),('wastelander','stalker'),('nomad','stalker'),('travel','stalker'),('nbc_outfit','stalker'),('scientific_outfit','ecolog'),('specops_bandit','bandit'),('specops_dolg','dolg'),('specops_merc','killer'),('specops','army'),('exo_wood','stalker'),('exolight','stalker'),('exo_outfit','stalker'),('hybrid','stalker'),('ghillie','stalker'),('trenchcoat_brown','bandit'),('trenchcoat_dolg','dolg'),('trenchcoat_green','bandit'),('trenchcoat_freedom','freedom'),('trenchcoat','bandit')]
def faction(sec):
    c=collections.Counter()
    for k,v in SRC.get(sec,{}).get('comm',{}).items():
        k=k.rstrip('?')
        if k in FN: c[k]+=v
    tot=sum(c.values())
    for pre,fc in PREF:
        if sec.startswith(pre): main=fc; break
    else: main=c.most_common(1)[0][0] if c else None
    out=[main] if main else []
    for k,v in c.most_common():
        if k!=main and tot and v/tot>=0.25: out.append(k)
    return out
# traders
TR={'ecolog_guard_outfit':'Сахаров/Герман','ecolog_outfit_orange':'Сахаров/Герман','ecolog_outfit_green':'Сахаров/Герман (500)','ecolog_outfit_white':'Сахаров/Герман (1000)',
 'ecolog_outfit_blue':'Сахаров/Герман (1500)','ecolog_outfit_red':'Сахаров/Герман (1500)','ecolog_outfit_yello':'Сахаров/Герман (1500)','scientific_outfit':'Сахаров/Герман (1500)',
 'ecolog_proto_exo_outfit':'Сахаров/Герман (1500)','ecolog_exo_outfit':'Сахаров/Герман (2000)','bandit_nbc_outfit':'торговцы бандитов (1000)','specops_bandit_outfit':'торговцы бандитов (1000)',
 'light_merc_outfit':'торговцы наёмников, ИИГ (1000)','nbc_merc_outfit':'торговцы наёмников, ИИГ (1000)','nbc_outfit':'Лорис, Кордон (500)','wastelander_outfit':'Лорис, Кордон (500)','light_loner_outfit':'Сыч, Скадовск (1000)'}
RAREX={'army_nosorog_outfit','freedom_nosorog_outfit','isg_nosorog_outfit','merc_nosorog_outfit','monolith_nosorog_outfit','dolg_nosorog_outfit'}
def rank_need(cost):
    pts=(cost-25000)/20
    for lim,nm in [(3999,''),(5999,'с «Любителя»'),(9999,'с «Опытного»'),(15999,'с «Профессионала»'),(23999,'с «Ветерана»'),(34999,'с «Эксперта»')]:
        if pts<=lim: return nm
    return 'с «Мастера»'
def source(x):
    s=[]
    if x['sec'] in TR: s.append('🛒 '+TR[x['sec']])
    n=SRC.get(x['sec'],{}).get('vis',0)
    if n>=15: d='часто'
    elif n>=5: d='иногда'
    elif n>=1: d='редко'
    else: d='не падает'
    if x['sec'] in RAREX and n: d='редко, ½ шанс'
    rn=rank_need(x['cost']) if n else ''
    s.append('💀 '+d+((' '+rn) if rn else ''))
    return '; '.join(s)
json.dump({'faction':{x['sec']:faction(x['sec']) for x in A},'source':{x['sec']:source(x) for x in A}},open('/tmp/meta.json','w'),ensure_ascii=False)
for x in A:
    if x['cls']=='outfit_light': print(x['name'],faction(x['sec']),source(x))

TBL=json.load(open('/tmp/tbl.json'))
J=TBL['J']
dom=set()
for cls,lst in J.items():
    for it in lst:
        dom.add(it[0] if isinstance(it,list) else it)
TAG=[('armor','пули',1),('thr','класс',1),('carry','перенос',1),('arts','слоты',1),('weight','лёгкий',-1),('burn','огонь',1),('shock','электро',1),('chem','химия',1),('psy','пси',1),('wound','разрывы',1)]
CLS=['outfit_light','outfit_medium','outfit_heavy','outfit_exo']
rows={}
for cls in CLS:
    xs=[x for x in A if x['cls']==cls and x['name'] not in dom]
    tags=collections.defaultdict(list)
    for p,t,sg in TAG:
        vals=sorted({x['A'][p] for x in xs},reverse=(sg==1))
        top=vals[:2] if p not in('armor','thr') else vals[:3]
        for x in xs:
            if x['A'][p] in top: tags[x['sec']].append(t)
    def rk(key,p):
        s=sorted(xs,key=lambda x:-x[key][p]); return {x['sec']:i for i,x in enumerate(s)}
    up=set()
    for p in('armor','thr'):
        rb,ra=rk('B',p),rk('A',p)
        for x in xs:
            if rb[x['sec']]-ra[x['sec']]>=5 and ra[x['sec']]<len(xs)//2: up.add(x['sec'])
    rows[cls]=(xs,tags,up)
    print('==',cls,len(xs))
    for x in sorted(xs,key=lambda x:-x['A']['armor']): print(' ',x['name'],faction(x['sec']),tags[x['sec']],'↑' if x['sec'] in up else '')
