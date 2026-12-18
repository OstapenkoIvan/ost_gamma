#!/usr/bin/env python3
# xp_model.py — модель прогрессии NPC на 60 игровых дней (Кордон, Свалка, Болота).
# Запуск: python3 -I xp_model.py            (печатает таблицы; --md для таблиц в Markdown)
#
# Что в модели ПРОВЕРЕНО по коду сборки (файл:строка — в research/xp/npc_progression.md):
#   - пороги рангов GAMMA Economy; стартовый ранг = случайное число в диапазоне профиля sim_default_<фракция>_<тир>;
#   - состав отрядов novice/advanced/veteran по тирам; доля типов отрядов на локации (smarts.json);
#   - опыт: мутант +150, враг-сталкер +40 (скрипт) + 10..300 за ранг жертвы (движок); оффлайн-бой: +ceil(урон/250).
# Что взято из ЗАМЕРА (один тест Ивана 18.12, 89 минут, 7.4 игровых часа — мало, это оценка, а не факт):
#   - сколько убийств делает NPC рядом с игроком и как часто гибнет (онлайн); как редко гибнут вдали от игрока (оффлайн).
# Следующий ночной прогон с зондом v1.4 (ранг и счётчики по каждому NPC) заменит эти оценки измеренными.
import random, math, sys, collections

RANKS = [('новичок', 0), ('стажёр', 4000), ('опытный', 6000), ('профи', 10000), ('ветеран', 16000), ('эксперт', 24000), ('мастер', 35000), ('легенда', 50000)]
def rname_idx(v):
    i = 0
    for k, (n, lo) in enumerate(RANKS):
        if v >= lo: i = k
    return i

# диапазоны рангов профилей одиночек (configs/gameplay/profiles/character_desc_stalker_N.xml, мод 161) — для других фракций близко
TIER_RANK = {0: (1000, 5000), 1: (5000, 9000), 2: (9000, 16000), 3: (17000, 34000), 4: (38000, 60000)}
# состав отряда по тирам (squad_descr_default_stalkers.ltx, мод 29): npc_random
SQUAD_TIERS = {'novice': [0, 0, 1], 'advanced': [1, 1, 2], 'veteran': [2, 2, 3, 3, 4]}
# доля типов отрядов в точках возрождения локации (research/ai_work/smarts.json, tools/scripts/ranks.py) и число отрядов людей (перепись 18.12)
LEVELS = {
    'Кордон': {'mix': {'novice': .60, 'advanced': .40, 'veteran': 0}, 'squads': 28},
    'Свалка': {'mix': {'novice': .62, 'advanced': .35, 'veteran': .04}, 'squads': 20},
    'Болота': {'mix': {'novice': .30, 'advanced': .55, 'veteran': .15}, 'squads': 20},
}
# опыт за событие (game_statistics.script:141-154, game_relations.ltx [rank_kill_points])
XP_MUTANT = 150
XP_STALKER_SCRIPT = 40
KILL_POINTS = [10, 25, 40, 60, 85, 125, 175, 300]   # по рангу жертвы, начисляет движок

# --- оценки из замера 18.12 (ost_pack_1218_1816): за 7.4 игровых часа рядом с игроком ---
# 27 мутантов убито сталкерами, 12 сталкеров убито сталкерами, 14 сталкеров погибло от NPC/мутантов (ещё 21 — убийца не записан, вероятно игрок).
# Число NPC в онлайне не записано; принято 40 (на локациях теста было 34-45 бойцов). Это главный источник неточности.
ONLINE_N = 40.0; H = 7.4
BASE = dict(
    mut_kill_h=27 / H / ONLINE_N,        # убийств мутантов на одного NPC в час онлайн  ~0.09
    st_kill_h=12 / H / ONLINE_N,         # убийств людей на одного NPC в час онлайн     ~0.04
    death_h_on=14 / H / ONLINE_N,        # смертей в час онлайн (без убитых игроком)    ~0.047
    death_h_off=2 / H / 750.0,           # смертей в час оффлайн (2 на ~750 NPC)        ~0.00036
    off_xp_h=5 / H / 750.0 * 20,         # оффлайн-опыт в час: 5 убийств на всю Зону, ~+20 за убийство (ceil(урон/250)+доля командира)
    respawn_h=6.0,                       # пауза возрождения отряда, игровых часов (ZCP MCM respawn_idle 21600 с)
)

def simulate(level, p_online, days=60, xp_mult=1.0, duty_xp_h=0.0, seed=1, par=BASE, novice_share=None, death_mult=1.0):
    """p_online — доля времени, которую NPC проводит рядом с игроком (в радиусе 450 м).
    xp_mult — множитель боевого опыта; duty_xp_h — опыт за час службы (патруль, пост), которого в сборке сейчас НЕТ (рычаг для мода)."""
    rnd = random.Random(seed); L = LEVELS[level]; mix = dict(L['mix'])
    if novice_share is not None:   # «карусель»: спавнить больше новичков
        mix = {'novice': novice_share, 'advanced': (1 - novice_share) * 0.9, 'veteran': (1 - novice_share) * 0.1}
    def new_squad(t):
        r = rnd.random(); acc = 0; typ = 'novice'
        for k, v in mix.items():
            acc += v
            if r < acc: typ = k; break
        n = rnd.randint(1, 3); M = []
        for _ in range(n):
            tier = rnd.choice(SQUAD_TIERS[typ]); lo, hi = TIER_RANK[tier]; rk = rnd.randint(lo, hi - 1)
            M.append({'rank': rk, 'rank0': rk, 'born': t, 'tier': tier})
        return M
    squads = [new_squad(0) for _ in range(L['squads'])]; wait = [0.0] * L['squads']
    dead = []; snaps = {}
    for hour in range(days * 24):
        for i, sq in enumerate(squads):
            if not sq:
                wait[i] -= 1
                if wait[i] <= 0: squads[i] = new_squad(hour)
                continue
            alive = []
            for m in sq:
                on = rnd.random() < p_online
                if on:
                    k = 0
                    if rnd.random() < par['mut_kill_h']: m['rank'] += XP_MUTANT * xp_mult
                    if rnd.random() < par['st_kill_h']: m['rank'] += (XP_STALKER_SCRIPT + rnd.choice(KILL_POINTS[:6])) * xp_mult
                    hz = par['death_h_on']
                else:
                    m['rank'] += par['off_xp_h'] * xp_mult
                    hz = par['death_h_off'] * death_mult
                m['rank'] += duty_xp_h
                if rnd.random() < hz:
                    m['died'] = hour; dead.append(m)
                else: alive.append(m)
            squads[i] = alive
            if not alive: wait[i] = par['respawn_h']
        if (hour + 1) % 24 == 0 and (hour + 1) // 24 in (10, 30, 60):
            A = [m for sq in squads for m in sq]
            snaps[(hour + 1) // 24] = A and [dict(m) for m in A]
    return snaps, dead

def summary(snaps, dead, day=60):
    A = snaps.get(day) or []
    n = len(A) or 1
    dist = collections.Counter(rname_idx(m['rank']) for m in A)
    grown = sum(1 for m in A if rname_idx(m['rank']) > rname_idx(m['rank0']))
    vet = [m for m in A if rname_idx(m['rank']) >= 4]
    vet_grown = sum(1 for m in vet if rname_idx(m['rank0']) < 4)
    gain = sum(m['rank'] - m['rank0'] for m in A) / n
    life = sum(m['died'] - m['born'] for m in dead) / max(len(dead), 1)
    return dict(n=len(A), dist=[round(100 * dist.get(i, 0) / n) for i in range(8)], grown=round(100 * grown / n), vet=len(vet), vet_grown=vet_grown,
                gain=round(gain), deaths=len(dead), life_h=round(life))

def avg(level, runs=40, **kw):
    acc = collections.defaultdict(float); dist = [0.0] * 8
    for s in range(runs):
        sn, dead = simulate(level, seed=s + 1, **kw); r = summary(sn, dead)
        for k in ('n', 'grown', 'vet', 'vet_grown', 'gain', 'deaths', 'life_h'): acc[k] += r[k] / runs
        for i in range(8): dist[i] += r['dist'][i] / runs
    return acc, dist

SCEN = [
    ('Игрок на локации не бывает (всё оффлайн)', dict(p_online=0.0)),
    ('Игрок заходит: NPC рядом с ним 10% времени', dict(p_online=0.10)),
    ('Игрок живёт на локации: NPC рядом 50% времени', dict(p_online=0.50)),
]
LEVERS = [
    ('как сейчас', {}),
    ('боевой опыт ×5', dict(xp_mult=5)),
    ('боевой опыт ×20', dict(xp_mult=20)),
    ('опыт за службу +10/час (240/день)', dict(duty_xp_h=10)),
    ('опыт за службу +25/час (600/день)', dict(duty_xp_h=25)),
    ('карусель: 85% новичков, смертность оффлайн ×20, служба +25/час', dict(novice_share=.85, death_mult=20, duty_xp_h=25)),
    ('карусель: 85% новичков, смертность оффлайн ×20, служба +50/час', dict(novice_share=.85, death_mult=20, duty_xp_h=50)),
]

def analytic(md):
    # Простая формула без случайностей: чтобы пройти путь D очков ранга при скорости v очков/час, нужно T = D/v часов;
    # при постоянном риске гибели h в час доживает доля exp(-h*T).
    rows = []
    paths = [('новичок 3000 -> опытный 6000', 3000), ('новичок 3000 -> ветеран 16000', 13000), ('опытный 7500 -> ветеран 16000', 8500), ('ветеран 20000 -> мастер 35000', 15000)]
    b = BASE
    on_xp = b['mut_kill_h'] * XP_MUTANT + b['st_kill_h'] * (XP_STALKER_SCRIPT + sum(KILL_POINTS[:6]) / 6.0)
    regimes = [('оффлайн, как сейчас', b['off_xp_h'], b['death_h_off']),
               ('рядом с игроком, как сейчас', on_xp, b['death_h_on']),
               ('оффлайн + служба 10/час', b['off_xp_h'] + 10, b['death_h_off']),
               ('оффлайн + служба 25/час', b['off_xp_h'] + 25, b['death_h_off']),
               ('оффлайн + служба 25/час, смертность x20', b['off_xp_h'] + 25, b['death_h_off'] * 20),
               ('оффлайн + служба 50/час, смертность x20', b['off_xp_h'] + 50, b['death_h_off'] * 20),
               ('оффлайн + служба 25/час, смертность x50', b['off_xp_h'] + 25, b['death_h_off'] * 50)]
    print('\n### Формула: сколько игровых дней нужно и какая доля доживает' if md else '\n== Формула: дни и доля доживших')
    if md:
        print('| Режим | Опыт, очков/час | Риск гибели в час | Средняя жизнь, дней | ' + ' | '.join(n for n, _ in paths) + ' |'); print('|---|---|---|---|' + '---|' * len(paths))
    for name, v, h in regimes:
        cells = []
        for _, D in paths:
            T = D / v; cells.append(f'{T / 24:.0f} дн., доживает {100 * math.exp(-h * T):.1f}%' if T / 24 < 100000 else 'никогда')
        if md: print(f'| {name} | {v:.2f} | {h:.5f} | {1 / h / 24:.1f} | ' + ' | '.join(cells) + ' |')
        else: print(f'  {name:45s} v={v:7.2f}/ч h={h:.5f} жизнь {1 / h / 24:6.1f} дн | ' + ' | '.join(cells))

if __name__ == '__main__':
    md = '--md' in sys.argv
    analytic(md)
    print('Оценки из замера 18.12:', {k: round(v, 5) for k, v in BASE.items()})
    for lvl in LEVELS:
        for sname, skw in SCEN:
            print(f'\n### {lvl}. {sname}' if md else f'\n== {lvl} | {sname}')
            if md:
                print('| Правило | Бойцов на 60-й день | Выросли в ступени, % | Прирост ранга, средний | Ветеран и выше (из них выросших) | Смертей за 60 дней | Средняя жизнь погибших, ч | Ступени, % (новичок…легенда) |')
                print('|---|---|---|---|---|---|---|---|')
            for lname, lkw in LEVERS:
                kw = dict(skw); kw.update(lkw)
                a, d = avg(lvl, **kw)
                ds = ' '.join(str(round(x)) for x in d)
                if md: print(f"| {lname} | {a['n']:.0f} | {a['grown']:.0f} | {a['gain']:.0f} | {a['vet']:.1f} ({a['vet_grown']:.1f}) | {a['deaths']:.0f} | {a['life_h']:.0f} | {ds} |")
                else: print(f"  {lname:62s} n={a['n']:4.0f} выросли {a['grown']:3.0f}% прирост {a['gain']:6.0f} вет+ {a['vet']:4.1f} (выросших {a['vet_grown']:4.1f}) смертей {a['deaths']:5.0f} жизнь {a['life_h']:5.0f}ч | {ds}")
