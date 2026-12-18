#!/usr/bin/env python3
# pack_stats.py <папка с распакованным ost_pack> — сводка по файлам зонда: потери и пополнение отрядов, кто кого убил, перепись.
import sys, re, csv, collections
d = sys.argv[1]
ev = open(d + '/ost_ai_probe_events.txt', encoding='utf-8', errors='replace').read().split('\n')
seg = []; cur = None
loss = []; new_npc = collections.Counter(); deaths = []
re_sq = re.compile(r'(\S+?)\[(\S+) x(\d+) act=(\S+) tgt=(\S+) online=(\w+)\]')
for l in ev:
    if l.startswith('====='):
        m = re.search(r'level=(\S+) game_time=(\d+):(\d+)', l)
        cur = {'level': m.group(1), 'gt': int(m.group(2)) * 60 + int(m.group(3)), 'tmax': 0.0}; seg.append(cur); continue
    p = [x.strip() for x in l.split('|')]
    if len(p) < 2 or cur is None: continue
    try: t = float(p[0])
    except ValueError: continue
    cur['tmax'] = max(cur['tmax'], t)
    if p[1] == 'SQUAD_LOSS':
        m = re_sq.match(p[2]); k = re.search(r'npc=(\S+) killer=(\S*)', p[3])
        loss.append({'squad': m.group(1), 'fac': m.group(2), 'online': m.group(6) == 'true', 'npc': k.group(1), 'killer': (k.group(2) or 'nil'), 'level': cur['level']})
    elif p[1] == 'SQUAD_NPC_NEW':
        m = re_sq.match(p[2]); new_npc[m.group(2)] += 1
    elif p[1] == 'DEATH':
        deaths.append(l)
real = sum(s['tmax'] for s in seg)
print(f'отрезков записи {len(seg)}, реального времени {real/60:.0f} мин; уровни: {collections.Counter(s["level"] for s in seg).most_common()}')
def kind(n):
    if n == 'nil' or n == 'none': return 'нет данных'
    if n.startswith('actor') or n == 'single_player': return 'игрок'
    if re.match(r'(sim_default_|.*stalker|.*_squad)', n) and not re.match(r'(dog|boar|flesh|m_|snork|zombie|cat|chimera|bloodsucker|burer|controller|gigant|tushkano|pseudodog|psy_dog|fracture|poltergeist|karlik|lurker|psysucker|rat)', n): return 'сталкер'
    return 'мутант/прочее'
mon = lambda f: f.startswith('monster')
hum = [x for x in loss if not mon(x['fac'])]; mut = [x for x in loss if mon(x['fac'])]
print(f'\nПотери людей: {len(hum)} (онлайн {sum(x["online"] for x in hum)}, оффлайн {sum(not x["online"] for x in hum)})')
c = collections.Counter((x['fac'], 'онлайн' if x['online'] else 'оффлайн', kind(x['killer'])) for x in hum)
for k, v in sorted(c.items(), key=lambda x: -x[1]): print('  ', v, k)
print(f'Потери мутантов: {len(mut)} (онлайн {sum(x["online"] for x in mut)}, оффлайн {sum(not x["online"] for x in mut)})')
c = collections.Counter(('онлайн' if x['online'] else 'оффлайн', kind(x['killer'])) for x in mut)
for k, v in sorted(c.items(), key=lambda x: -x[1]): print('  ', v, k)
print('Убийцы мутантов (сталкеры), топ:', collections.Counter(x['killer'] for x in mut if kind(x['killer']) == 'сталкер').most_common(8))
print('Новые бойцы по фракциям:', dict(new_npc))
print('DEATH (онлайн, в радиусе записи):', len(deaths))
# перепись
rows = list(csv.DictReader(open(d + '/ost_ai_probe_census.csv', encoding='utf-8'), delimiter=';'))
snaps = collections.OrderedDict()
for r in rows: snaps.setdefault((r['game_day'], r['game_time']), []).append(r)
print(f'\nПерепись: {len(snaps)} снимков: {list(snaps.keys())}')
T = ['novice', 'trainee', 'experienced', 'professional', 'veteran', 'expert', 'master', 'legend']
for key, rs in snaps.items():
    hum = [r for r in rs if not r['faction'].startswith('monster') and r['faction'] not in ('monster',)]
    n = sum(int(r['npcs']) for r in hum); rk = sum(int(r['rank_sum']) for r in hum)
    tiers = [sum(int(r[t]) for r in hum) for t in T]
    dth = sum(int(r['deaths']) for r in hum); nw = sum(int(r['new_npcs']) for r in hum)
    print(f'  день {key[0]} {key[1]}: людей {n}, средний ранг {rk/max(n,1):.0f}, ступени {tiers}, смертей с прошлого снимка {dth}, новых {nw}')
last = list(snaps.values())[-1]
fac = collections.defaultdict(lambda: [0, 0, 0] + [0] * 8)
for r in last:
    f = fac[r['faction']]; f[0] += int(r['squads']); f[1] += int(r['npcs']); f[2] += int(r['rank_sum'])
    for i, t in enumerate(T): f[3 + i] += int(r[t])
print('Последний снимок по фракциям: фракция отрядов бойцов средний_ранг | ступени')
for k, f in sorted(fac.items(), key=lambda x: -x[1][1]):
    print(f'  {k:22s} {f[0]:4d} {f[1]:4d} {f[2]/max(f[1],1):7.0f} | {f[3:]}')
lv = collections.defaultdict(lambda: [0, 0, 0])
for r in last:
    m = r['faction'].startswith('monster'); x = lv[r['level']]
    x[0 if not m else 1] += int(r['squads']); 
    if not m: x[2] += int(r['npcs'])
print('Отряды по локациям (люди / мутанты / бойцов):', {k: v for k, v in sorted(lv.items(), key=lambda x: -(x[1][0] + x[1][1]))})
