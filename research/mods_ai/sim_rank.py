#!/usr/bin/env python3
"""Куда «хочет» идти отряд людей в зависимости от ранга командира.
Действующая формула — G.A.M.M.A. Economy/gamedata/scripts/target_prior.script:92-214 (подменяет
simulation_objects.evaluate_prior): оценка точки = (5 + свойства) x (1 + 1/расстояние) x множитель «ранг x уровень»
(таблица prior_t, :21-42; только для stalker, dolg, freedom, csky, ecolog, killer, army, bandit, renegade; не меньше 0,05).
Здесь расстояние не учитывается (вдали множитель ~1, на своей точке 2).
Запуск: python3 -I research/mods_ai/sim_rank.py [фракция ...]"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_prior as S
PRIOR_T={"l01_escape":(200,25,0,0),"k00_marsh":(150,50,0,0),"k01_darkscape":(150,50,0,0),"l02_garbage":(150,100,25,0),
 "l03_agroprom":(100,150,50,0),"l05_bar":(100,200,150,50),"l04_darkvalley":(100,150,100,0),"l06_rostok":(50,150,200,25),
 "l08_yantar":(25,100,200,50),"l07_military":(0,100,200,100),"k02_trucks_cemetery":(25,100,150,25),"l09_deadcity":(0,50,125,100),
 "l10_radar":(0,0,100,200),"l10_red_forest":(0,50,125,200),"l10_limansk":(0,50,125,100),"jupiter":(0,50,150,200),
 "zaton":(0,25,100,150),"l11_pripyat":(0,0,50,100),"pripyat":(0,0,75,150),"l12_stancia":(0,0,25,100)}
RANKS=('novice','experienced','veteran','master')
FOLDER={'agroprom':'l03_agroprom','bar':'l05_bar','darkscape':'k01_darkscape','darkvalley':'l04_darkvalley','dead_city':'l09_deadcity',
 'escape':'l01_escape','garbage':'l02_garbage','jupiter':'jupiter','limansk':'l10_limansk','marsh':'k00_marsh','military':'l07_military',
 'pripyat':'pripyat','radar':'l10_radar','red_forest':'l10_red_forest','rostok':'l06_rostok','stancia_1':'l12_stancia',
 'trucks_cemetery':'k02_trucks_cemetery','yantar':'l08_yantar','zaton':'zaton'}
F9=('stalker','dolg','freedom','csky','ecolog','killer','army','bandit','renegade')
def level_of(name):
    p=S.idx.get(name.lower())
    if not p: return None
    return FOLDER.get(p.split('/configs/scripts/')[1].split('/')[0], p.split('/configs/scripts/')[1].split('/')[0])
def mult(level, rank):
    t=PRIOR_T.get(level)
    if not t: return 1.0
    return max(t[RANKS.index(rank)],5)/100.0
if __name__=='__main__':
    R=S.rows()
    for f in (sys.argv[1:] or ['freedom','stalker','dolg']):
        print('==',f, '(множитель ранга действует)' if f in F9 else '(множителя ранга нет)')
        for rank in RANKS:
            best=collections.defaultdict(list)
            for n,d,c in R:
                if not S.allowed(d,f): continue
                lv=level_of(n)
                if not lv: continue
                sc=S.prior(d,f)*(mult(lv,rank) if f in F9 else 1.0)
                best[lv].append(sc)
            top=sorted(((max(v),lv,len(v)) for lv,v in best.items()),reverse=True)[:7]
            print('  %-11s '%rank+'; '.join('%s %.1f (точек %d)'%(lv,sc,k) for sc,lv,k in top))
