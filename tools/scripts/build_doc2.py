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
    for lim,nm in [(3999,''),(5999,'с ранга «начинающий»'),(9999,'с ранга «опытный»'),(15999,'с ранга «профи»'),(23999,'с ранга «ветеран»'),(34999,'с ранга «эксперт»')]:
        if pts<=lim: return nm
    return 'с ранга «мастер»'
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
FS={'stalker':'Одиночки','csky':'ЧН','dolg':'Долг','freedom':'Свобода','killer':'Наёмники','army':'Военные','bandit':'Бандиты','monolith':'Монолит','ecolog':'Экологи','isg':'ИИГ','greh':'Грех','renegade':'Ренегаты'}
out={}
for cls in CLS:
    xs=[x for x in A if x['cls']==cls and x['name'] not in dom]
    n=len(xs); k=max(2,math.ceil(0.15*n))
    tags=collections.defaultdict(list)
    for p,t,sg in TAG:
        srt=sorted(xs,key=lambda x:-sg*x['A'][p])
        thr=srt[k-1]['A'][p]
        for x in xs:
            if (x['A'][p]>=thr if sg==1 else x['A'][p]<=thr) and x['A'][p]!=0: tags[x['sec']].append(t)
    def rk(key,p):
        s=sorted(xs,key=lambda x:-x[key][p]); return {x['sec']:i for i,x in enumerate(s)}
    up=set()
    for p in('armor','thr'):
        rb,ra=rk('B',p),rk('A',p)
        for x in xs:
            if rb[x['sec']]-ra[x['sec']]>=4 and ra[x['sec']]<n//2: up.add(x['sec'])
    keep=[x for x in xs if tags[x['sec']]]; mid=[x for x in xs if not tags[x['sec']]]
    def nm(x): return x['name']+(' ¹' if x['sprint'].strip()=='false' and cls!='outfit_exo' else '')
    H='| Костюм | Фракция | Где взять | Пули | Класс | Огонь | Электро | Хим | Разрыв | Пси | Вес | Перенос | Слоты | Чем хорош |\n|'+' --- |'*14+'\n'
    rows=''
    for x in sorted(keep,key=lambda x:(-x['B']['armor'],-x['B']['thr'])):
        b=x['B']; f='/'.join(FS[c] for c in faction(x['sec']))
        rows+=f"| {nm(x)}{' ↑' if x['sec'] in up else ''} | {f} | {source(x)} | {b['armor']} | {b['thr']} | {b['burn']} | {b['shock']} | {b['chem']} | {b['wound']} | {b['psy']} | {b['weight']:g} | +{b['carry']:g} | {b['arts']} | {', '.join(tags[x['sec']])} |\n"
    H2='| Костюм | Пули | Класс | Огонь | Электро | Хим | Разрыв | Пси | Вес | Перенос | Слоты |\n|'+' --- |'*11+'\n'
    rows2=''
    for x in sorted(keep,key=lambda x:(-x['A']['armor'],-x['A']['thr'])):
        a=x['A']
        rows2+=f"| {nm(x)}{' ↑' if x['sec'] in up else ''} | {a['armor']} | {a['thr']} | {a['burn']} | {a['shock']} | {a['chem']} | {a['wound']} | {a['psy']} | {a['weight']:g} | +{a['carry']:g} | {a['arts']} |\n"
    out[cls]={'before':H+rows,'after':H2+rows2,'mid':[(nm(x),'/'.join(FS[c] for c in faction(x['sec'])),source(x)) for x in mid],'n':len(keep),'k':k,
      'top':{p:max(x['A'][p] for x in xs) for p in ('armor','thr','carry')}}
    print(cls,len(xs),'keep',len(keep),'mid',len(mid),'k',k)
json.dump(out,open('/tmp/doc.json','w'),ensure_ascii=False)
