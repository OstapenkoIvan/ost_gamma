#!/usr/bin/env python3
# npc_stats.py — разбор реестра NPC зонда v1.4 (ost_ai_probe_npc.csv).
# Запуск: python3 -I npc_stats.py /путь/ost_ai_probe_npc.csv [ещё файлы...]
# Что считает (по фракциям и по стартовой ступени):
#   сколько NPC видели, сколько новых и погибших за игровые сутки, от кого гибнут;
#   наблюдаемый срок жизни (оценка: суммарные NPC-часы наблюдения / число смертей);
#   прирост ранга в очках за игровые сутки (вдали от игрока и рядом с ним), переходы между ступенями;
#   доли времени: рядом с игроком, отряд стоит на точке / идёт, в бою с людьми / с мутантами.
import sys, csv, collections

TIERS = ['novice', 'trainee', 'experienced', 'professional', 'veteran', 'expert', 'master', 'legend']
TIER_LO = [0, 4000, 6000, 10000, 16000, 24000, 35000, 50000]


def tier_of(rank):
    i = 0
    for k, lo in enumerate(TIER_LO):
        if rank >= lo: i = k
    return i


def num(v, d=0.0):
    try: return float(v)
    except Exception: return d


def load(paths):
    """Возвращает список «жизней»: одна запись на NPC в пределах одной сессии записи."""
    lives = []; sessions = []
    for p in paths:
        cur = {}; ses = None
        with open(p, encoding='utf-8', errors='replace', newline='') as f:
            for row in csv.DictReader(f, delimiter=';'):
                ev = row.get('event')
                gs = num(row.get('game_sec'))
                if ev == 'session':
                    for L in cur.values(): lives.append(L)
                    cur = {}
                    ses = {'file': p, 'start': gs, 'end': gs, 'info': row.get('smart', ''), 'ver': row.get('name', '')}
                    sessions.append(ses)
                    continue
                if ses: ses['end'] = max(ses['end'], gs)
                key = (row.get('id'), row.get('name'))
                L = cur.get(key)
                if L is None:
                    L = cur[key] = {'id': row.get('id'), 'name': row.get('name'), 'profile': row.get('profile'), 'fac': row.get('faction'),
                                    'first_ev': ev, 't0': gs, 'rank0': num(row.get('rank_first'), num(row.get('rank'))), 'rows': [],
                                    'levels': [], 'end_ev': None, 'ses': ses}
                L['rows'].append((gs, ev, num(row.get('rank')), bool(num(row.get('online')))))
                L['t1'] = gs; L['rank1'] = num(row.get('rank')); L['level'] = row.get('level')
                if not L['levels'] or L['levels'][-1] != row.get('level'): L['levels'].append(row.get('level'))
                for k in ('ticks', 't_online', 't_stay', 't_move', 't_fight_stalker', 't_fight_mutant'): L[k] = num(row.get(k))
                for k in ('killed_stalkers', 'killed_monsters', 'wounded_helped', 'items_sold'):
                    v = row.get(k); L[k] = num(v) if v not in (None, '') else None
                L['leader'] = row.get('leader') == '1'
                if ev in ('death', 'gone', 'end'):
                    L['end_ev'] = ev
                    if ev == 'death':
                        L['killer'] = row.get('killer'); L['killer_fac'] = row.get('killer_faction'); L['killer_rank'] = num(row.get('killer_rank'))
                    lives.append(L); del cur[key]
        for L in cur.values(): lives.append(L)   # сессия оборвалась (вылет) — жизнь без конца
    return lives, sessions


def split_gain(L):
    """Прирост ранга, разделённый на «рос, когда был рядом с игроком» и «вдали» — по флагу online строки, где прирост замечен."""
    on = off = 0.0; prev = None
    for gs, ev, rank, online in L['rows']:
        if prev is not None and rank != prev:
            if online: on += rank - prev
            else: off += rank - prev
        prev = rank
    return on, off


def report(lives, sessions, out=sys.stdout):
    w = lambda s='': print(s, file=out)
    span = sum(s['end'] - s['start'] for s in sessions) / 86400.0
    w(f'Сессий записи: {len(sessions)}, всего игровых суток: {span:.2f}')
    for s in sessions: w(f"  {s['ver']} {s['info']} длительность {(s['end'] - s['start']) / 3600:.1f} игр. ч")
    if not lives or span <= 0: w('Данных нет.'); return
    def table(keyf, title):
        G = collections.defaultdict(list)
        for L in lives: G[keyf(L)].append(L)
        w(); w(f'== {title}')
        w('группа;NPC;новых;погибло;пропало;смертей_в_сутки_на_100;срок_жизни_суток(оценка);прирост_ранга_в_сутки;из_него_рядом_с_игроком;выросли_в_ступени;'
          'доля_онлайн_%;стоит_%;идёт_%;бой_с_людьми_%;бой_с_мутантами_%;убит_игроком;убит_людьми;убит_мутантами;убийца_неизвестен')
        for g in sorted(G, key=lambda x: str(x)):
            A = G[g]
            hrs = sum((L['t1'] - L['t0']) for L in A) / 3600.0
            days = hrs / 24.0
            deaths = [L for L in A if L['end_ev'] == 'death']
            gain_on = gain_off = 0.0
            for L in A:
                a, b = split_gain(L); gain_on += a; gain_off += b
            up = sum(1 for L in A if tier_of(L['rank1']) > tier_of(L['rank0']))
            tk = sum(L.get('ticks', 0) for L in A) or 1
            sh = lambda k: 100.0 * sum(L.get(k, 0) for L in A) / tk
            kf = collections.Counter('actor' if L.get('killer_fac') == 'actor' else 'monster' if L.get('killer_fac') == 'monster' else 'none' if not L.get('killer_fac') else 'stalker' for L in deaths)
            w(f"{g};{len(A)};{sum(1 for L in A if L['first_ev'] == 'new')};{len(deaths)};{sum(1 for L in A if L['end_ev'] == 'gone')};"
              f"{(100 * len(deaths) / days if days else 0):.2f};{(days / len(deaths) if deaths else float('inf')):.1f};{((gain_on + gain_off) / days if days else 0):.1f};{(gain_on / days if days else 0):.1f};{up};"
              f"{sh('t_online'):.1f};{sh('t_stay'):.1f};{sh('t_move'):.1f};{sh('t_fight_stalker'):.2f};{sh('t_fight_mutant'):.2f};{kf['actor']};{kf['stalker']};{kf['monster']};{kf['none']}")
    table(lambda L: 'ВСЕ', 'Вся Зона')
    table(lambda L: L['fac'], 'По фракциям')
    table(lambda L: TIERS[tier_of(L['rank0'])], 'По ступени при первом виде')
    table(lambda L: 'командир' if L.get('leader') else 'рядовой', 'Командиры и рядовые')
    table(lambda L: L['levels'][0] if L['levels'] else '?', 'По локации первого вида')
    # переходы ступеней
    tr = collections.Counter()
    for L in lives:
        a, b = tier_of(L['rank0']), tier_of(L['rank1'])
        if a != b: tr[(TIERS[a], TIERS[b])] += 1
    w(); w('== Переходы между ступенями (с какой -> на какую: сколько NPC)')
    for (a, b), n in sorted(tr.items(), key=lambda x: -x[1]): w(f'{a} -> {b}: {n}')
    if not tr: w('нет ни одного')
    # кто убивает кого (ступени)
    w(); w('== Гибель: ступень жертвы / кто убил')
    kk = collections.Counter()
    for L in lives:
        if L['end_ev'] == 'death':
            kk[(TIERS[tier_of(L['rank1'])], L.get('killer_fac') or 'неизвестно')] += 1
    for (a, b), n in sorted(kk.items(), key=lambda x: -x[1]): w(f'{a} / {b}: {n}')
    # кто ушёл на другую локацию
    mv = collections.Counter()
    for L in lives:
        for a, b in zip(L['levels'], L['levels'][1:]): mv[(a, b)] += 1
    w(); w('== Переходы между локациями (топ 20)')
    for (a, b), n in mv.most_common(20): w(f'{a} -> {b}: {n}')
    # самые выросшие
    w(); w('== Самые выросшие NPC (топ 15)')
    for L in sorted(lives, key=lambda L: L['rank0'] - L['rank1'])[:15]:
        if L['rank1'] <= L['rank0']: break
        w(f"{L['name']} {L['fac']}: {L['rank0']:.0f} -> {L['rank1']:.0f} за {(L['t1'] - L['t0']) / 3600:.1f} игр. ч; убил людей {L.get('killed_stalkers')}, мутантов {L.get('killed_monsters')}")


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit('укажи путь к ost_ai_probe_npc.csv')
    lives, sessions = load(sys.argv[1:])
    report(lives, sessions)
