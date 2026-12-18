#!/usr/bin/env python3
"""Порт действующего выбора цели отряда для уровня «Армейские склады»:
G.A.M.M.A. Economy/gamedata/scripts/target_prior.script:221-314 (get_squad_target) и :92-214 (evaluate_prior).
Этот файл подменяет функции ZCP sim_board.script:396-440 и Rare Stashes Balance simulation_objects.script:252-342.
Отличия от подменённых: в пятёрку попадают пять лучших точек; лучшая берётся в 96 % случаев, случайная из пятёрки в 4 %;
для девяти группировок людей оценка умножается на «ранг командира x уровень» (на одном уровне множитель общий,
поэтому порядок точек внутри уровня не меняется; уход на другие уровни считает sim_rank.py).
Позиции, заполненность и id точек — из снимка зонда Ивана (ivan_in/ost_pack_1218_1816.tgz, ost_ai_probe_snapshot.txt, 17.12 11:37).
Точки других уровней не учитываются (нет координат графа) — для Свободы это не искажает выбор: все её точки высшего класса на этом уровне.
Запуск: python3 -I research/mods_ai/sim_choice.py"""
import math, random, collections, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
import sim_prior as S
# id, имя, x, z, население, вместимость, фракция-хозяин (self.faction) на момент снимка
SM=[(392,'2_1',-241.5,421.4,1,1,None),(393,'2_10',-212.1,199.2,1,1,'dolg'),(394,'2_2',-359.4,391.4,1,3,'killer'),
    (395,'2_4',-176.6,374.3,1,1,'ecolog'),(396,'2_6',-35.3,359.4,1,1,None),(397,'3_8',52.5,358.4,1,4,'monolith'),
    (398,'4_2',-331.6,208.1,1,1,None),(399,'4_3',-247.1,286.9,1,1,None),(400,'4_5',-92.4,219.8,0,1,None),
    (401,'4_7',25.7,231.8,2,2,None),(402,'4_8',97.4,305.5,0,1,None),(403,'7_10',-80.7,48.4,2,2,'freedom'),
    (404,'7_12',37.5,14.9,3,4,'freedom'),(405,'7_4',-224.6,41.9,2,2,'dolg'),(406,'7_7',-35.4,-23.4,7,8,'freedom'),
    (407,'7_8',-7.0,86.8,2,3,'freedom'),(408,'8_3',-249.4,-17.2,2,2,None)]
ENEMY={('freedom','monolith'),('freedom','dolg'),('monolith','dolg'),('monolith','killer'),('monolith','ecolog'),('monolith','stalker'),('freedom','army')}
def enemies(a,b): return (a,b) in ENEMY or (b,a) in ENEMY
def in_int(h,a,b): return (a<=h<b) if a<b else (h>=a or h<b)
R={n:d for n,d,c in S.rows()}
def precond(sq_f,name,owner,hour,pop,cap):
    d=R['mil_smart_terrain_'+name]
    if pop>=cap: return False
    if not S.allowed(d,sq_f): return False
    if S.num(d,'base')>0:
        if owner in (None,sq_f): return True
        return in_int(hour,3,6) if enemies(sq_f,owner) else True
    if S.num(d,'resource')>0 and in_int(hour,10,6): return True
    if S.num(d,'territory')>0:
        if owner in (None,sq_f): return True
        return in_int(hour,9,15) if enemies(sq_f,owner) else True
    return False
def choose(sq_f,at,hour,rng,owner_override=None,pops=None):
    ax,az=[(x,z) for i,n,x,z,p,c,o in SM if n==at][0]
    lst=[]
    for i,n,x,z,p,c,o in SM:
        if owner_override and n in owner_override: o=owner_override[n]
        if pops and n in pops: p=pops[n]
        if p>=c: continue                      # evaluate_prior: заполненная точка = 0
        d=R['mil_smart_terrain_'+n]
        dist=max(1.0,math.hypot(x-ax,z-az))
        pr=S.prior(d,sq_f)*(1+1/dist)
        if not precond(sq_f,n,o,hour,p,c): continue
        if len(lst)<5: lst.append([n,pr])
        else:
            m=min(lst,key=lambda e:e[1])           # вытесняется наименьшая из пяти
            if pr>m[1]: m[0],m[1]=n,pr
    if not lst: return None,[]
    best=max(lst,key=lambda e:e[1])[0]
    return (rng.choice(lst)[0] if rng.randint(1,100)<5 else best), lst
if __name__=='__main__':
    rng=random.Random(1)
    for title,f,at,kw in (
        ('Свобода из 7_7 (Спортплощадка), Барьер у Монолита','freedom','7_7',{}),
        ('Свобода из 7_7, Барьер ничей (сразу после загрузки сейва)','freedom','7_7',{'owner_override':{'3_8':None},'pops':{'3_8':0}}),
        ('Свобода из 7_10 (точка заполнена), Барьер у Монолита','freedom','7_10',{}),
        ('Монолит на Барьере (только что появился)','monolith','3_8',{}),
        ('Долг из 7_4 (точка заполнена)','dolg','7_4',{}),
    ):
        print('==',title)
        for hour in (4,12,20):
            c=collections.Counter(choose(f,at,hour,rng,**kw)[0] for _ in range(20000))
            lst=choose(f,at,hour,rng,**kw)[1]
            print('  %02d:00  список: %s'%(hour,', '.join('%s(%.1f)'%(n,p) for n,p in lst)))
            print('         выбор: '+', '.join('%s %.0f%%'%(n,100*k/20000) for n,k in c.most_common()))
