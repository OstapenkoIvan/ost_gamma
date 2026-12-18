# -*- coding: utf-8 -*-
"""Генератор справочника снаряжения (docs/gear/db) из конфигов сборки Ивана.

Запуск (после bash bootstrap.sh):  python3 -I tools/gear/gear_db.py [папка_вывода] [--json]
По умолчанию пишет в docs/gear/db/. Всё считается из файлов игры, ничего не вводится руками,
кроме констант скриптов GAMMA (у каждой — файл и строка в комментарии).
"""
import os, re, sys, json, csv, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ltx

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
WANT_JSON = '--json' in sys.argv          # gear.json (~3 МБ) — только по запросу, в репозиторий не кладём
OUT = ARGS[0] if ARGS else os.path.join(REPO, 'docs', 'gear', 'db')

# ---------- константы скриптов GAMMA (проверены по коду) ----------
# grok_bo.script («G.A.M.M.A. Close Quarter Combat»)
SNIPERS = {'wpn_dvl10_m1', 'wpn_dvl10', 'wpn_l96a1', 'wpn_l96a1m', 'wpn_m98b', 'wpn_m24', 'wpn_remington700',
           'wpn_remington700_archangel', 'wpn_remington700_lapua700', 'wpn_remington700_magpul_pro',
           'wpn_remington700_mod_x_gen3', 'wpn_steyr_scout_big', 'wpn_sv98', 'wpn_sv98_custom', 'wpn_k98_mod',
           'wpn_wa2000', 'wpn_trg', 'wpn_mosin'}                      # grok_bo.script:30–49, +0.05 к k_ap×10 (=+5 пробития), :859
INTEGRATED_SIL = {'wpn_dvl10_m1', 'wpn_vssk', 'wpn_val_tac', 'wpn_vintorez', 'wpn_val', 'wpn_val_modern',
                  'wpn_vintorez_m1', 'wpn_vintorez_m2', 'wpn_vintorez_isg', 'wpn_mp5sd', 'wpn_mp5sd_custom',
                  'wpn_mp5sd_new'}                                     # grok_bo.script:14–27, ×1.07 урон и пробитие, :588
MUTANT_AMMO_MULT = {  # grok_bo.script:269, 307–349 (по мутантам; по умолчанию 0.85)
    'ammo_12x70_buck': 0.90, 'ammo_20x70_buck': 0.90, 'ammo_23x75_shrapnel': 1.00, 'ammo_12x76_zhekan': 1.00,
    'ammo_23x75_barrikada': 1.00, 'ammo_9x19_pbp': 1.00, 'ammo_9x18_pmm': 1.00, 'ammo_5.45x39_ep': 1.00,
    'ammo_5.56x45_ss190': 1.00, 'ammo_7.62x25_ps': 1.00, 'ammo_7.62x25_p': 1.75, 'ammo_357_hp_mag': 1.00,
    'ammo_11.43x23_hydro': 1.00, 'ammo_11.43x23_fmj': 1.00}
# grok_actor_damage_balancer.script:222–330 — множители защит костюма для урона по игроку и для цифр в инвентаре
ADB_ADJ = {'fire_wound': 0.80, 'wound': 0.58 * 1.20, 'strike': 0.55, 'explosion': 0.45, 'burn': 1.00,
           'shock': 0.102, 'chemical_burn': 1.32, 'telepatic': 1.70}

DISTS = [25, 50, 100, 200, 300]


def falloff(air, d):
    """grok_bo.script:495, 894, 897 — делитель урона и пробития по дистанции (одинаковый)."""
    return 1.0 / (1 + d / 200.0 * (air * 0.5 / (1 - air + 0.1)))


def L(v):
    return [x.strip() for x in (v or '').split(',') if x.strip()]


def fnum(v, d=None):
    return ltx.to_f(v, d)


def r(x, n=2):
    if x is None:
        return None
    x = round(x, n)
    return int(x) if x == int(x) else x


# ---------- загрузка ----------
print('загрузка VFS и system.ltx ...', file=sys.stderr)
VFS = ltx.VFS()
SYS = ltx.Ini(VFS, 'configs/system.ltx')
DMG = ltx.Ini(VFS, 'configs/creatures/damages.ltx')            # ini_file("creatures\\damages.ltx") в grok_bo
BONES = ltx.Ini(VFS, 'configs/creatures/grok_bo_bone_profiles.ltx')
CAPT = ltx.Ini(VFS, 'configs/creatures/grok_bo_models_capture.ltx')
T_RU = ltx.load_texts('rus')
T_EN = ltx.load_texts('eng')


def tr(tid):
    if not tid:
        return ''
    v = T_RU.get(tid) or T_EN.get(tid) or tid
    return v.replace('\\n', ' ').strip()


NO_TEXT = set()


def name_of(sec):
    tid = SYS.get(sec, 'inv_name')
    if tid and tid not in T_RU and tid not in T_EN:
        NO_TEXT.add((sec, tid))
        return '⟨%s⟩' % tid      # текста нет в данных — название не выдумываем (правило CLAUDE.md)
    return tr(tid) or sec


# ---------- дерево улучшений (движок: inventory_upgrade_group.cpp:86–130) ----------
# Внутри группы ставится только одно улучшение; дочерние группы открываются, когда в родительской
# группе стоит любое улучшение. Числовые поля складываются (inventory_item_inline.h:22–40),
# hit_power, fire_modes, ammo_class, *_status, cam_return задаются (process_if_exists_set).
SET_KEYS = {'hit_power', 'fire_modes', 'ammo_class', 'silencer_status', 'scope_status', 'grenade_launcher_status',
            'cam_return', 'cam_return_stop', 'rpm_mode_2', 'nightvision_sect', 'bones_koeff_protection',
            'scope_nightvision', 'scope_dynamic_zoom', 'silencer_name', 'grenade_launcher_name'}


def build_tree(sec):
    """[(group, [(element, prop_section, deltas)], children_groups)] в порядке обхода."""
    roots = L(SYS.get(sec, 'upgrades'))
    seen, order, kids = set(), [], {}
    q = list(roots)
    while q:
        g = q.pop(0)
        if g in seen or not SYS.has(g):
            continue
        seen.add(g)
        els = []
        ch = []
        for e in L(SYS.get(g, 'elements')):
            ps = SYS.get(e, 'section')
            els.append((e, ps, dict(SYS.sec(ps)) if ps else {}))
            for c in L(SYS.get(e, 'effects')):
                if c not in ch:
                    ch.append(c)
        kids[g] = ch
        order.append((g, els, ch))
        q += ch
    return roots, order, kids


def best_sum(roots, order, kids, getter, sign):
    """Максимум суммы параметра по дереву: группа = max(0, лучший элемент + сумма лучших дочерних)."""
    G = {g: els for g, els, ch in order}
    memo = {}
    claimed = set()

    def val(g, stack=()):
        if g in memo:
            return memo[g]
        if g not in G or g in stack:
            return 0.0
        best = max([sign * (getter(d) or 0.0) for e, ps, d in G[g]] + [-1e18]) if G[g] else 0.0
        sub = 0.0
        for c in kids.get(g, []):
            if c in claimed:
                continue
            claimed.add(c)
            sub += val(c, stack + (g,))
        v = max(0.0, best + sub)
        memo[g] = v
        return v

    tot = 0.0
    for g in roots:
        if g in claimed:
            continue
        claimed.add(g)
        tot += val(g)
    return sign * tot


def best_build(roots, order, kids, score):
    """Лучшая СОВМЕСТИМАЯ сборка по весовой оценке score(d) элемента: в группе — один элемент,
    дочерние группы открываются, когда в родительской что-то стоит (inventory_upgrade_group.cpp:86–130).
    Возвращает (оценка, [(группа, элемент, d), ...])."""
    G = {g: els for g, els, ch in order}
    claimed = set()

    def val(g, stack=()):
        if g not in G or g in stack or not G[g]:
            return 0.0, []
        bs, be = max(((score(d), (e, d)) for e, ps, d in G[g]), key=lambda x: x[0])
        sub, subch = 0.0, []
        for c in kids.get(g, []):
            if c in claimed:
                continue
            claimed.add(c)
            v, ch = val(c, stack + (g,))
            sub += v
            subch += ch
        if bs + sub > 1e-12:
            return bs + sub, [(g, be[0], be[1])] + subch
        return 0.0, []

    tot, chosen = 0.0, []
    for g in roots:
        if g in claimed:
            continue
        claimed.add(g)
        v, ch = val(g)
        tot += v
        chosen += ch
    return tot, chosen


# ---------- патроны ----------
AMMO_KEYS = ['k_hit', 'k_ap', 'k_air_resistance', 'k_disp', 'k_dist', 'k_bullet_speed', 'k_cam_dispersion',
             'buck_shot', 'impair', 'k_impulse', 'wm_size', 'box_size', 'cost', 'inv_weight', 'tracer']


def caliber_of(a):
    m = re.match(r'ammo_([^_]+)', a)
    return m.group(1) if m else a


def desc_pen(a):
    d = tr(SYS.get(a, 'description'))
    m = re.search(r'BR(\d)\s*\((\d+)\)', d)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def ammo_rec(a):
    S = SYS.sec(a)
    rec = {'sec': a, 'name': name_of(a), 'short': tr(S.get('inv_name_short')), 'caliber': caliber_of(a)}
    for k in AMMO_KEYS:
        v = S.get(k)
        rec[k] = v if k == 'tracer' else fnum(v)
    rec['pen'] = r((rec['k_ap'] or 0) * 1000, 1)                   # число из описания патрона (BRx (N))
    rec['desc_br'], rec['desc_pen'] = desc_pen(a)
    rec['falloff'] = {d: r(falloff(rec['k_air_resistance'] or 0.05, d) * 100, 0) for d in DISTS}
    rec['mutant_mult'] = MUTANT_AMMO_MULT.get(a, 0.85)
    if rec['cost'] and rec['box_size']:
        rec['cost_round'] = r(rec['cost'] / rec['box_size'], 0)
    return rec


AMMO = {}


def ammo(a):
    if a not in AMMO:
        AMMO[a] = ammo_rec(a)
    return AMMO[a]


BAD = re.compile(r'_(bad|verybad)$')

# ---------- оружие ----------
# (ключ, подпись, лучше: +1 больше / -1 меньше / 0 нейтрально, множитель вывода, знаков)
WP = [
    ('fire_dispersion_base', 'Разброс (база), °', -1, 1, 3),
    ('zoom_cam_dispersion', 'Отдача в прицеле: подброс за выстрел, °', -1, 1, 3),
    ('zoom_cam_dispersion_inc', 'Отдача в прицеле: рост подброса за выстрел, °', -1, 1, 3),
    ('zoom_cam_max_angle', 'Отдача в прицеле: предел подброса, °', -1, 1, 2),
    ('zoom_cam_step_angle_horz', 'Отдача в прицеле: шаг вбок, °', -1, 1, 3),
    ('zoom_cam_max_angle_horz', 'Отдача в прицеле: предел вбок, °', -1, 1, 2),
    ('cam_dispersion', 'Отдача от бедра: подброс за выстрел, °', -1, 1, 3),
    ('cam_dispersion_inc', 'Отдача от бедра: рост подброса за выстрел, °', -1, 1, 3),
    ('cam_max_angle', 'Отдача от бедра: предел подброса, °', -1, 1, 2),
    ('cam_step_angle_horz', 'Отдача от бедра: шаг вбок, °', -1, 1, 3),
    ('cam_max_angle_horz', 'Отдача от бедра: предел вбок, °', -1, 1, 2),
    ('cam_dispersion_frac', 'Множитель подброса frac от бедра (каждый выстрел: подброс × (frac ± случайно |1−frac|))', 0, 1, 2),
    ('zoom_cam_dispersion_frac', 'Множитель подброса frac в прицеле', 0, 1, 2),
    ('cam_relax_speed', 'Возврат ствола от бедра, °/с', 1, 1, 1),
    ('zoom_cam_relax_speed', 'Возврат ствола в прицеле, °/с', 1, 1, 1),
    ('PDM_disp_base', 'Разброс в движении: множитель базы', -1, 1, 2),
    ('PDM_disp_vel_factor', 'Разброс в движении: от скорости', -1, 1, 2),
    ('PDM_disp_accel_factor', 'Разброс в движении: от ускорения', -1, 1, 2),
    ('PDM_disp_crouch', 'Разброс сидя (множитель)', -1, 1, 2),
    ('PDM_disp_crouch_no_acc', 'Разброс сидя без движения (множитель)', -1, 1, 2),
    ('rpm', 'Темп, выстр/мин', 1, 1, 0),
    ('ammo_mag_size', 'Магазин, патронов', 1, 1, 0),
    ('bullet_speed', 'Скорость пули ствола, м/с (× k патрона)', 1, 1, 0),
    ('fire_distance', 'Дальность, м', 1, 1, 0),
    ('misfire_start_prob', 'misfire_start_prob, % (у Ивана — только для заклинивания с глушителем; улучшения не действуют)', 0, 100, 3),
    ('condition_shot_dec', 'Износ деталей за выстрел, ×1000 (улучшения не действуют)', 0, 1000, 2),
    ('control_inertion_factor', 'Инерция мыши (1 = нет замедления)', -1, 1, 2),
    ('zoom_rotate_time', 'Время прицеливания, с', -1, 1, 2),
    ('inv_weight', 'Вес, кг', -1, 1, 2),
]
ZOOM_DEFAULT = {'zoom_cam_dispersion': 'cam_dispersion', 'zoom_cam_dispersion_inc': 'cam_dispersion_inc',
                'zoom_cam_max_angle': 'cam_max_angle', 'zoom_cam_step_angle_horz': 'cam_step_angle_horz',
                'zoom_cam_max_angle_horz': 'cam_max_angle_horz', 'zoom_cam_relax_speed': 'cam_relax_speed',
                'zoom_cam_dispersion_frac': 'cam_dispersion_frac'}  # Weapon.cpp:688–741


def climb(v, p):
    """Подъём ствола за 10 выстрелов очередью (EffectorShot.cpp:52–90): каждый выстрел
    a_n = (подброс + рост × n) × (frac + U(−1..1) × (1 − frac)), сумма ограничена пределом.
    Возвращает (среднее, разброс σ). Возврат ствола между выстрелами не учитывается."""
    d0 = v.get(p + 'cam_dispersion') or 0
    inc = v.get(p + 'cam_dispersion_inc') or 0
    mx = v.get(p + 'cam_max_angle') or 99
    frac = v.get(p + 'cam_dispersion_frac')
    frac = 0.7 if frac is None else frac
    a = [max(0.0, d0 + inc * n) for n in range(10)]
    return r(min(mx, frac * sum(a)), 2), r(abs(1 - frac) * math.sqrt(sum(x * x for x in a) / 3), 2)


def climb_s(c):
    return '—' if c is None else ('%s ± %s' % (fv(c[0]), fv(c[1])) if c[1] else fv(c[0]))
UP_IGNORED = {'crosshair_inertion'}  # в секции улучшения есть, движок не применяет (WeaponUpgrade.cpp:63–135)

KIND_RU = {'w_pistol': 'Пистолеты', 'w_smg': 'Пистолеты-пулемёты', 'w_rifle': 'Автоматы и винтовки',
           'w_sniper': 'Снайперские и марксманские', 'w_shotgun': 'Дробовики', 'other': 'Прочее (гранатомёты и т. п.)'}
KIND_FILE = {'w_pistol': 'weapons_pistols', 'w_smg': 'weapons_smg', 'w_rifle': 'weapons_rifles',
             'w_sniper': 'weapons_snipers', 'w_shotgun': 'weapons_shotguns', 'other': 'weapons_other'}
FIRE_MODE = {'1': 'одиночный', '-1': 'авто', '2': 'очередь 2', '3': 'очередь 3', '4': 'очередь 4'}

PARAM_RU = {k: lab for k, lab, *_ in WP}
PARAM_RU.update({'hit_power': 'мощность ствола (задаётся; на урон по NPC не влияет)', 'fire_modes': 'режимы',
                 'ammo_class': 'калибр/патроны', 'silencer_status': 'глушитель', 'grenade_launcher_status': 'подствольник',
                 'scope_status': 'прицел', 'crosshair_inertion': 'инерция перекрестия (движок не применяет)',
                 'condition_queue_shot_dec': 'износ очередью (не действует)', 'misfire_start_condition': 'порог осечки (не действует)', 'misfire_end_prob': 'осечка при износе (не используется в GAMMA)',
                 'ammo_elapsed': 'патроны при спавне', 'scope_zoom_factor': 'кратность прицела', 'hit_impulse': 'импульс',
                 'rpm_mode_2': 'темп 2-го режима (задаётся)', 'cam_return': 'возврат ствола вкл/выкл',
                 'scope_nightvision': 'ночной прицел', 'scope_dynamic_zoom': 'переменная кратность'})
PARAM_RU['misfire_start_prob'] = 'осечка, % (не действует у Ивана)'
PARAM_RU['condition_shot_dec'] = 'износ ×1000 (не действует)'


def wpn_val(S, k):
    v = S.get(k)
    if v is None and k in ZOOM_DEFAULT:
        return wpn_val(S, ZOOM_DEFAULT[k])
    if v is None and k == 'cam_dispersion_frac':
        v = '0.7'
    if v is None and k == 'cam_dispersion_inc':
        v = '0'
    return fnum(v)


def fmt_delta(k, v):
    if k in UP_IGNORED:
        return None
    if k in ('hit_power',):
        return 'мощность = %s' % L(v)[0] if L(v) else None
    if k == 'fire_modes':
        return 'режимы: ' + ', '.join(FIRE_MODE.get(x, x) for x in L(v))
    if k == 'ammo_class':
        cals = []
        for a in L(v):
            if not BAD.search(a) and caliber_of(a) not in cals:
                cals.append(caliber_of(a))
        return 'переделка под ' + '/'.join(cals)
    if k == 'silencer_status':
        return 'глушитель: ' + {'0': 'нельзя', '1': 'встроенный', '2': 'можно ставить'}.get(v.strip(), v)
    if k == 'grenade_launcher_status':
        return 'подствольник: ' + {'0': 'нельзя', '1': 'встроенный', '2': 'можно ставить'}.get(v.strip(), v)
    if k == 'scope_status':
        return 'прицел: ' + {'0': 'нельзя', '1': 'встроенный', '2': 'можно ставить'}.get(v.strip(), v)
    if k in ('cost', 'value', 'inv_weight') and fnum(v) in (0, None):
        return None
    if k in ('cost', 'value', 'snd_silncer_shot', 'silencer_name', 'silencer_x', 'silencer_y', 'grenade_launcher_name',
             'grenade_launcher_x', 'grenade_launcher_y', 'shell_particles') or k.startswith('snd_') or k.startswith('silencer_'):
        return None
    x = fnum(v)
    if x is None:
        return '%s = %s' % (PARAM_RU.get(k, k), v)
    if x == 0:
        return None
    mul = next((m for kk, _, _, m, _ in WP if kk == k), 1)
    nd = next((n for kk, _, _, _, n in WP if kk == k), 3)
    val = r(x * mul, max(nd, 3))
    return '%s %s%s' % (PARAM_RU.get(k, k), '+' if x > 0 else '−', abs(val))


def weapon_rec(sec, kit=None, base_sec=None):
    S = SYS.sec(sec)
    roots, order, kids = build_tree(sec)
    rec = {'sec': sec, 'name': name_of(sec), 'kind': S.get('kind'), 'class': S.get('class'), 'kit': kit,
           'base_sec': base_sec, 'cost': fnum(S.get('cost')),
           'fire_modes': [FIRE_MODE.get(x, x) for x in L(S.get('fire_modes'))],
           'silencer': S.get('silencer_status', '0').strip(), 'scope': S.get('scope_status', '0').strip(),
           'gl': S.get('grenade_launcher_status', '0').strip(),
           'integrated_sil': (S.get('parent_section') or sec) in INTEGRATED_SIL or sec in INTEGRATED_SIL,
           'sniper_bonus': (S.get('parent_section') or sec) in SNIPERS,
           'cam_return': S.get('cam_return', '1').strip(),
           'hit_power': fnum(S.get('hit_power')),
           'scopes': [], 'kits': [], 'base': {}, 'max': {}}
    for x in L(S.get('scopes')):
        if SYS.get(x, 'weapon_kit') == 'true':
            rec['kits'].append(x)
        else:
            rec['scopes'].append(x)
    for k, lab, better, mul, nd in WP:
        b = wpn_val(S, k)
        rec['base'][k] = b
        if b is None:
            continue
        if better == 0:
            rec['max'][k] = b
            continue

        def g(d, k=k):
            v = d.get(k)
            if v is None and k == 'zoom_cam_dispersion' and 'cam_dispersion' in d and 'zoom_cam_dispersion' not in S:
                return None
            return fnum(v)
        rec['max'][k] = b + best_sum(roots, order, kids, g, better)
    # патроны
    ac = [a for a in L(S.get('ammo_class')) if not BAD.search(a) and SYS.has(a)]
    rec['ammo'] = ac
    hp = rec['hit_power'] or 0
    sil = 1.07 if rec['integrated_sil'] else 1.0
    rows = []
    for a in ac:
        A = ammo(a)
        pel = int(A['buck_shot'] or 1)
        dmg = hp * (A['k_hit'] or 1) * 100 * sil
        pen = A['pen'] * sil + (5 if rec['sniper_bonus'] else 0)
        can_sil = rec['integrated_sil'] or rec['silencer'] == '2'
        sk = 1.0 if rec['integrated_sil'] else 1.07
        rows.append({'ammo': a, 'short': A['short'] or A['name'], 'dmg': r(dmg, 1), 'pellets': pel, 'pen': r(pen, 1),
                     'dmg_sil': r(dmg * sk, 1) if can_sil else None,
                     'pen_sil': r(A['pen'] * sil * sk + (5 if rec['sniper_bonus'] else 0), 1) if can_sil else None,
                     'speed': r((rec['base']['bullet_speed'] or 0) * (A['k_bullet_speed'] or 1), 0),
                     'disp_k': A['k_disp']})
    rec['ammo_rows'] = rows
    # дерево
    tree = []
    for gi, (g, els, ch) in enumerate(order):
        opts = []
        for e, ps, d in els:
            eff = [x for x in (fmt_delta(k, v) for k, v in d.items()) if x]
            opts.append({'el': e, 'name': tr(SYS.get(e, 'name')), 'eff': eff, 'raw': d})
        tree.append({'group': g, 'opts': opts})
    rec['tree'] = tree
    # что задаётся улучшениями (не суммируется)
    sets = {}
    for t in tree:
        for o in t['opts']:
            for k in ('fire_modes', 'ammo_class', 'silencer_status', 'grenade_launcher_status', 'hit_power', 'scope_status'):
                if k in o['raw']:
                    sets.setdefault(k, []).append(fmt_delta(k, o['raw'][k]))
    rec['up_sets'] = sets
    rec['build'] = weapon_build(rec, S, roots, order, kids)
    # подъём ствола за 10 выстрелов: среднее ± разброс
    for p in ('', 'zoom_'):
        rec['climb10_' + (p or 'hip_')] = climb(rec['base'], p)
        rec['climb10max_' + (p or 'hip_')] = climb(rec['max'], p)
    return rec


# «Универсальная» сборка оружия: на каждой развилке одно улучшение; оценка = сумма относительных улучшений
# (изменение / базовое значение) с весами. Веса — здесь, чтобы было видно, что важнее.
WBUILD_W = {'fire_dispersion_base': 3, 'zoom_cam_dispersion': 2, 'zoom_cam_dispersion_inc': 1,
            'zoom_cam_step_angle_horz': 1, 'cam_dispersion': 0.5, 'cam_step_angle_horz': 0.3, 'rpm': 1.5,
            'ammo_mag_size': 0.5, 'inv_weight': 0.5, 'PDM_disp_base': 0.2, 'PDM_disp_vel_factor': 0.2,
            'PDM_disp_accel_factor': 0.2, 'zoom_rotate_time': 0.3, 'bullet_speed': 0.3, 'fire_distance': 0.1,
            'zoom_cam_max_angle': 0.2, 'cam_max_angle': 0.1, 'zoom_cam_relax_speed': 0.2, 'cam_relax_speed': 0.1}
WBUILD_DESC = ('разброс ×3, подброс в прицеле ×2, темп ×1.5, рост подброса и шаг вбок в прицеле ×1, магазин и вес ×0.5, '
               'остальное меньше (оценка — сумма изменений в долях от базового значения)')


def weapon_build(rec, S, roots, order, kids):
    better = {k: b for k, _, b, _, _ in WP}

    def get(d, k):
        v = d.get(k)
        if v is None and k == 'zoom_cam_dispersion' and 'cam_dispersion' in d and 'zoom_cam_dispersion' not in S:
            return None
        return fnum(v)

    def score(d):
        sc = 0.0
        for k, w in WBUILD_W.items():
            v = get(d, k)
            if not v:
                continue
            b = abs(rec['base'].get(k) or 0) or 1.0
            sc += w * better.get(k, 0) * v / b
        return sc
    _, chosen = best_build(roots, order, kids, score)
    out = dict(rec['base'])
    for g, e, d in chosen:
        for k, lab, bt, mul, nd in WP:
            if bt == 0:
                continue
            v = get(d, k)
            if v and out.get(k) is not None:
                out[k] = out[k] + v
    out['climb10_zoom'] = climb(out, 'zoom_')
    out['climb10_hip'] = climb(out, '')
    out['chosen'] = [e for g, e, d in chosen]
    return out


def collect_weapons():
    base = []
    for s, d in SYS.data.items():
        if not s.startswith('wpn_') or s.endswith('_hud') or not d.get('class', '').startswith('WP_'):
            continue
        if d.get('parent_section', s) != s or not d.get('ammo_class') or not d.get('rpm') or not d.get('inv_name'):
            continue
        if d.get('kind') not in ('w_pistol', 'w_smg', 'w_rifle', 'w_sniper', 'w_shotgun', 'w_explosive'):
            continue  # ножи, бинокли, фонарь-генератор, ПДА
        base.append(s)
    kitsecs = set()
    pairs = {}
    for s in base:
        for k in L(SYS.get(s, 'scopes')):
            if SYS.get(k, 'weapon_kit') == 'true' and SYS.has(s + '_' + k):
                pairs.setdefault(s, []).append((k, s + '_' + k))
                kitsecs.add(s + '_' + k)
    W = []
    for s in sorted(base):
        if s in kitsecs:
            continue
        w = weapon_rec(s)
        w['kit_variants'] = []
        for k, ks in pairs.get(s, []):
            kv = weapon_rec(ks, kit=k, base_sec=s)
            kv['kit_name'] = name_of(k)
            w['kit_variants'].append(kv)
            for k2, ks2 in pairs.get(ks, []):  # кит поверх кита (например ПМ + набор + ЛЦУ)
                kv2 = weapon_rec(ks2, kit=k2, base_sec=ks)
                kv2['kit_name'] = name_of(k) + ' + ' + name_of(k2)
                w['kit_variants'].append(kv2)
        W.append(w)
    return W


# ---------- костюмы и шлемы ----------
def bone_armor(bsec, bone):
    v = L(SYS.get(bsec, bone)) if bsec else []
    if len(v) >= 2:
        return fnum(v[1], 0.0)
    v = L(SYS.get(bsec, 'default')) if bsec else []
    return fnum(v[1], 0.0) if len(v) >= 2 else 0.0


RAD_MAX = fnum(SYS.get('actor_condition', 'radio_zone_max_power'), 0.055)
# (ключ, подпись, как в инвентаре)
OP = [('fire_wound', 'Пули'), ('br', 'Класс BR (порог)'), ('wound', 'Разрыв'), ('strike', 'Удар'),
      ('explosion', 'Взрыв'), ('burn', 'Ожог'), ('shock', 'Электро'), ('chemical_burn', 'Хим'),
      ('radiation', 'Рад'), ('telepatic', 'Пси'), ('artefact_count', 'Слоты'), ('carry', 'Перенос, кг'),
      ('inv_weight', 'Вес, кг'), ('power_loss', 'Расход выносл.')]


def outfit_raw(S, bone):
    d = {k: fnum(S.get(k + '_protection'), 0.0) for k in ('wound', 'strike', 'explosion', 'burn', 'shock',
                                                         'chemical_burn', 'radiation', 'telepatic')}
    d['bone'] = bone_armor(S.get('bones_koeff_protection'), bone)
    d['hf'] = fnum(S.get('hit_fraction_actor'), 1.0)
    d['artefact_count'] = fnum(S.get('artefact_count'), 0.0)
    d['carry'] = fnum(S.get('additional_inventory_weight'), 0.0)
    d['inv_weight'] = fnum(S.get('inv_weight'), 0.0)
    d['power_loss'] = fnum(S.get('power_loss'), 0.0)
    return d


def f32(x):
    """Движок хранит защиты во float32; скрипты получают это значение (ADB to_float, :621)."""
    import struct
    return struct.unpack('f', struct.pack('f', x))[0]


def outfit_ui(d):
    """Цифры как в инвентаре GAMMA: «G.A.M.M.A. Accurate Defense Values» ish_item_stats.script:16–28 +
    grok_actor_damage_balancer.get_outfit_value (:650–700) / get_outfit_ap_res (:197–218): float32 × множитель × 100, вверх."""
    u = {'fire_wound': math.ceil(f32(d['bone']) * ADB_ADJ['fire_wound'] * 100),
         'br': math.ceil((1 - f32(d['hf'])) * 100)}
    for k in ('wound', 'strike', 'explosion', 'burn', 'shock', 'chemical_burn', 'telepatic'):
        u[k] = math.ceil(f32(d[k]) * ADB_ADJ[k] * 100)
    u['radiation'] = math.ceil(f32(d['radiation']) * (100 / f32(RAD_MAX)) / 1.82143)
    for k in ('artefact_count', 'carry', 'inv_weight', 'power_loss'):
        u[k] = r(d[k], 3)
    return u


def outfit_delta(V, bone):
    d = {}
    for k in ('wound', 'strike', 'explosion', 'burn', 'shock', 'chemical_burn', 'radiation', 'telepatic'):
        if k + '_protection' in V:
            d[k] = fnum(V[k + '_protection'], 0.0)
    if 'bones_koeff_protection_add' in V:
        d['bone'] = bone_armor(V['bones_koeff_protection_add'], bone)
    if 'hit_fraction_actor' in V:
        d['hf'] = fnum(V['hit_fraction_actor'], 0.0)
    for k, kk in (('artefact_count', 'artefact_count'), ('carry', 'additional_inventory_weight'),
                  ('inv_weight', 'inv_weight'), ('power_loss', 'power_loss')):
        if kk in V:
            d[k] = fnum(V[kk], 0.0)
    for k in ('health_restore_speed', 'bleeding_restore_speed', 'radiation_restore_speed', 'power_restore_speed'):
        if k in V:
            d[k] = fnum(V[k], 0.0)
    return d


UP_OUT_RU = {'bone': 'пули', 'hf': 'порог BR (не действует: ADB читает конфиг)', 'wound': 'разрыв', 'strike': 'удар',
             'explosion': 'взрыв', 'burn': 'ожог', 'shock': 'электро', 'chemical_burn': 'хим', 'radiation': 'рад',
             'telepatic': 'пси', 'artefact_count': 'слоты', 'carry': 'перенос, кг', 'inv_weight': 'вес, кг',
             'power_loss': 'расход выносливости', 'health_restore_speed': 'реген. здоровья',
             'bleeding_restore_speed': 'кровотечение', 'radiation_restore_speed': 'вывод радиации',
             'power_restore_speed': 'реген. выносливости'}


def IMMUN_RU(sect):
    """immunities_sect_add — множители урона самому предмету (износ костюма), не защита игрока:
    CHitImmunity::AddImmunities, inventory_item_upgrade.cpp:198; секции в upgrade_presets.ltx."""
    kinds = []
    for k, v in SYS.sec(sect).items():
        if k.endswith('_immunity') and fnum(v, 0.0):
            kinds.append('%s %s' % ({'wound': 'разрыв', 'explosion': 'взрыв', 'fire_wound': 'пули', 'burn': 'ожог',
                                       'chemical_burn': 'хим', 'shock': 'электро', 'radiation': 'рад',
                                       'telepatic': 'пси', 'strike': 'удар', 'wound_2': 'разрыв-2'}.get(k[:-9], k[:-9]), v.strip()))
    return 'износ самого предмета (%s)' % ', '.join(kinds) if kinds else 'износ самого предмета'


# Сборки костюмов после прокачки: веса в единицах инвентаря. Каждая сборка — реально ставящийся набор
# (на развилке одно улучшение), найденный best_build по этим весам.
OUT_BUILDS = [
    ('броня', 'пули ×10, разрыв ×2, взрыв ×1, слоты ×3, остальное по чуть-чуть',
     {'fire_wound': 10, 'wound': 2, 'explosion': 1, 'strike': 0.5, 'burn': 0.3, 'shock': 0.3, 'chemical_burn': 0.3,
      'radiation': 0.3, 'telepatic': 0.3, 'artefact_count': 3, 'carry': 0.2, 'inv_weight': -0.2, 'power_loss': -200}),
    ('аномалии', 'ожог, электро, хим, рад, пси ×3, слоты ×20, пули ×1',
     {'fire_wound': 1, 'wound': 0.5, 'explosion': 0.3, 'burn': 3, 'shock': 3, 'chemical_burn': 3, 'radiation': 3,
      'telepatic': 3, 'artefact_count': 20, 'carry': 0.2, 'inv_weight': -0.2, 'power_loss': -100}),
    ('груз', 'перенос ×10, вес −10, слоты ×5, защиты по чуть-чуть',
     {'carry': 10, 'inv_weight': -10, 'artefact_count': 5, 'power_loss': -500, 'fire_wound': 0.2, 'wound': 0.2,
      'explosion': 0.2, 'burn': 0.2, 'shock': 0.2, 'chemical_burn': 0.2, 'radiation': 0.2, 'telepatic': 0.2}),
    ('баланс', 'пули ×3, каждая защита ×1, слоты ×10, перенос и вес ×1',
     {'fire_wound': 3, 'wound': 1, 'explosion': 1, 'strike': 0.5, 'burn': 1, 'shock': 1, 'chemical_burn': 1,
      'radiation': 1, 'telepatic': 1, 'artefact_count': 10, 'carry': 1, 'inv_weight': -1, 'power_loss': -200}),
]
RAW2UI = {'bone': 'fire_wound'}
HELM_NORTH = {'telepatic': 5, 'radiation': 1, 'fire_wound': 1, 'chemical_burn': 0.5, 'burn': 0.3, 'shock': 0.3,
              'explosion': 0.3, 'wound': 0.3, 'inv_weight': -0.2}  # шлем «север»: пси прежде всего


def outfit_build(raw, roots, order, kids, bone, weights):
    def score(d):
        sc = 0.0
        for k, v in outfit_delta(d, bone).items():
            sc += weights.get(RAW2UI.get(k, k), 0) * ui_delta(k, v)
        return sc
    _, chosen = best_build(roots, order, kids, score)
    raw2 = dict(raw)
    extra = {}
    for g, e, d in chosen:
        for k, v in outfit_delta(d, bone).items():
            if k == 'hf':
                continue  # порог считается из конфига (ADB), прокачка его не меняет
            if k in raw2:
                raw2[k] = raw2[k] + v
            else:
                extra[k] = extra.get(k, 0) + v
    u = outfit_ui(raw2)
    u['net'] = r(u['carry'] - u['inv_weight'], 2)
    return {'ui': u, 'extra': extra, 'chosen': [e for g, e, d in chosen]}


def ui_delta(k, v):
    """Перевод прироста улучшения в единицы инвентаря."""
    if k == 'bone':
        return v * ADB_ADJ['fire_wound'] * 100
    if k == 'hf':
        return -v * 100
    if k == 'radiation':
        return v * (100 / RAD_MAX) / 1.82143
    if k in ADB_ADJ:
        return v * ADB_ADJ[k] * 100
    return v


def armor_rec(sec, helmet=False):
    S = SYS.sec(sec)
    bone = 'bip01_head' if helmet else 'bip01_spine'
    raw = outfit_raw(S, bone)
    rec = {'sec': sec, 'name': name_of(sec), 'kind': S.get('kind'), 'repair_type': S.get('repair_type'),
           'cost': fnum(S.get('cost')), 'helmet': S.get('helmet_avaliable', 'true'),
           'sprint': S.get('sprint_allowed', 'true'), 'bones': S.get('bones_koeff_protection'),
           'npc_visual': S.get('npc_visual') or S.get('actor_visual'), 'raw': raw, 'base': outfit_ui(raw)}
    roots, order, kids = build_tree(sec)
    tree = []
    for g, els, ch in order:
        opts = []
        for e, ps, d in els:
            dd = outfit_delta(d, bone)
            eff = []
            for k, v in dd.items():
                if not v:
                    continue
                uv = ui_delta(k, v)
                eff.append('%s %s%s' % (UP_OUT_RU.get(k, k), '+' if uv > 0 else '−', '%.3g' % abs(uv)))
            if d.get('immunities_sect_add'):
                eff.append(IMMUN_RU(d['immunities_sect_add']))
            opts.append({'el': e, 'name': tr(SYS.get(e, 'name')), 'eff': eff, 'd': dd})
        tree.append({'group': g, 'opts': opts})
    rec['tree'] = tree
    # максимум по каждому параметру отдельно (развилки — альтернативы, см. дерево)
    mx = dict(rec['base'])
    for k, lab in OP:
        if k == 'br':
            continue  # порог прокачкой не меняется (grok_actor_damage_balancer.script:388)
        src = {'fire_wound': 'bone'}.get(k, k)
        sign = -1 if k in ('inv_weight', 'power_loss') else 1
        getter = lambda d, s=src: outfit_delta(d, bone).get(s)
        if src in ('artefact_count', 'carry', 'inv_weight', 'power_loss'):
            add = best_sum(roots, order, kids, getter, sign)
            mx[k] = r(raw[src] + add, 3)
            continue
        # защиты: сначала сумма в сырых единицах, потом округление как в игре
        add = best_sum(roots, order, kids, getter, 1)
        raw2 = dict(raw)
        raw2[src] = raw[src] + add
        mx[k] = outfit_ui(raw2)[k]
    rec['max'] = mx
    rec['base']['net'] = r(rec['base']['carry'] - rec['base']['inv_weight'], 2)
    rec['max']['net'] = None
    rec['builds'] = {}
    if not helmet:
        for bname, _, w in OUT_BUILDS:
            rec['builds'][bname] = outfit_build(raw, roots, order, kids, bone, w)
    else:
        rec['builds']['броня'] = outfit_build(raw, roots, order, kids, bone, OUT_BUILDS[0][2])
        rec['builds']['север'] = outfit_build(raw, roots, order, kids, bone, HELM_NORTH)
    rec['forks'] = [t for t in tree if len(t['opts']) > 1]
    return rec


def collect_armor():
    O, Hm = [], []
    for s, d in SYS.data.items():
        if s.startswith('mp_') or not d.get('inv_name') or not d.get('bones_koeff_protection'):
            continue
        slot = d.get('slot', '').strip()
        if slot == '6' and d.get('kind', '').startswith('o_'):
            O.append(armor_rec(s))
        elif slot == '11' or 'HLMET' in d.get('class', ''):
            Hm.append(armor_rec(s, helmet=True))
    return O, Hm


# ---------- броня NPC (grok_bo) ----------
def npc_profiles():
    import glob
    vis_by_file = {}
    for v, d in CAPT.data.items():
        mp = d.get('model_path')
        if mp:
            vis_by_file.setdefault(mp.replace('\\', '/').lower(), []).append(v)
    prof_files = {}
    for mp, vis in vis_by_file.items():
        f = VFS.get('configs/' + mp)
        if not f:
            continue
        ini = ltx.Ini(VFS, 'configs/' + mp)
        p = ini.get('bone_protection', 'bones_protection_sect')
        if p:
            prof_files.setdefault(p.strip(), []).extend(vis)
    out = []
    for p, d in BONES.data.items():
        bp, hp = d.get('bone_profile'), d.get('head_profile')
        body = fnum((L(DMG.get(bp, 'bip01_spine')) + ['0', '0'])[1], 0.0) if bp else None
        head = fnum((L(DMG.get(hp, 'bip01_head')) + ['0', '0'])[1], 0.0) if hp else None
        aps = fnum(d.get('ap_scale'), 1.0)
        hf = fnum(d.get('hit_fraction_npc'), 1.0)
        vis = sorted(set(prof_files.get(p, [])))
        out.append({'profile': p, 'body_profile': bp, 'head_profile': hp, 'body': body, 'head': head,
                    'ap_scale': aps, 'hf': hf, 'visuals': vis})
    return out


def need_pen(armor, aps, head=False):
    """Пробитие патрона (число из описания), при котором пуля проходит броню кости.
    k_eff = (P/100 [+0.04 шея/лицо]) × ap_scale × 0.8 (сложность ×1, ствол ≥69%, вплотную).
    Полный урон: k_eff ≥ броня; ослабленный (×hit_fraction_npc): k_eff > броня/1.6 (grok_bo.script:904–915)."""
    if armor is None or not aps:
        return None, None
    add = 0  # для самой кости головы (bip01_head) бонуса нет; шея/глаза/челюсть: +4 к P (grok_bo.script:879–886)
    full = armor * 100 / (aps * 0.8) - add
    part = armor * 100 / 1.6 / (aps * 0.8) - add
    return r(max(0, full), 1), r(max(0, part), 1)


# =====================================================================
# Вывод
# =====================================================================
def fv(x, nd=2):
    if x is None:
        return '—'
    x = round(x, nd)
    if x == int(x):
        return str(int(x))
    return ('%.*f' % (nd, x)).rstrip('0').rstrip('.')


def bm(b, m, nd=2, mul=1):
    """«база → макс» или одно число."""
    if b is None:
        return '—'
    b2, m2 = fv(b * mul, nd), fv((m if m is not None else b) * mul, nd)
    return b2 if b2 == m2 else '%s → %s' % (b2, m2)


def md_table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    for r_ in rows:
        out.append('| ' + ' | '.join(str(c).replace('|', '/') for c in r_) + ' |')
    return '\n'.join(out)


def esc(s):
    return (s or '').replace('|', '/').replace('<', '‹').replace('>', '›')


def group_label(g, opts):
    try:
        si = [int(x) for x in L(SYS.get(opts[0]['el'], 'scheme_index'))]
        return 'колонка %d, ряд %d' % (si[0] + 1, si[1] + 1)
    except Exception:
        return g


def scheme_pos(t):
    try:
        si = [int(x) for x in L(SYS.get(t['opts'][0]['el'], 'scheme_index'))]
        return (si[0], si[1])
    except Exception:
        return (99, 99)


def tree_md(tree):
    lines = []
    for t in sorted(tree, key=scheme_pos):
        if not t['opts']:
            continue
        lab = group_label(t['group'], t['opts'])
        alts = []
        for i, o in enumerate(t['opts']):
            eff = '; '.join(o['eff']) or 'без изменения цифр'
            alts.append(('%s) ' % 'абвгде'[i] if len(t['opts']) > 1 else '') + eff)
        sep = ' **или** ' if len(alts) > 1 else ''
        lines.append('- %s: %s' % (lab, sep.join(alts)))
    return '\n'.join(lines) if lines else '- улучшений нет'


HEADER = '''<!-- СГЕНЕРИРОВАНО tools/gear/gear_db.py — не править руками, правки вносить в генератор -->
'''


def write(name, text):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(HEADER + text.rstrip() + '\n')


def ammo_md(W):
    users = {}
    for w in W:
        for v in [w] + w['kit_variants']:
            for a in v['ammo']:
                users.setdefault(a, set()).add(w['name'])
    cals = {}
    for a, A in sorted(AMMO.items()):
        cals.setdefault(A['caliber'], []).append(A)
    out = ['# Патроны: урон и пробитие в игровых числах', '',
           'Урон за выстрел = мощность ствола × 100 × множитель патрона (k_hit). Пробитие = число из описания патрона '
           '(«Пробивает броню класса: BRx (N)») = k_ap × 1000. Колонка «BR в описании» — что написано в игре; если '
           'расходится с конфигом, верить конфигу (так считает скрипт). Остаток на дистанции — сколько % урона и '
           'пробития остаётся (одна формула для обоих, grok_bo.script:894–897). «По мутантам ×» — множитель урона '
           'по мутантам (grok_bo.script:269–349, обычный 0.85). Подробности формул — [README](README.md).', '']
    korder = ['w_pistol', 'w_smg', 'w_rifle', 'w_sniper', 'w_shotgun', 'w_explosive']
    ckind = {}
    for w in W:
        for v in [w] + w['kit_variants']:
            for a in v['ammo']:
                c0 = caliber_of(a)
                ki = korder.index(w['kind']) if w['kind'] in korder else 9
                ckind[c0] = min(ckind.get(c0, 9), ki)
    for c in sorted(cals, key=lambda x: (ckind.get(x, 9), x)):
        if c not in ckind:
            continue
        rows = []
        for A in sorted(cals[c], key=lambda A: A['pen']):
            fo = '/'.join(fv(A['falloff'][d], 0) for d in DISTS)
            desc = ('BR%s (%s)' % (A['desc_br'], A['desc_pen'])) if A['desc_pen'] is not None else '—'
            if A['desc_pen'] is not None and abs(A['desc_pen'] - A['pen']) > 0.6:
                desc += ' ⚠'
            rows.append([esc(A['short'] or A['name']), '`%s`' % A['sec'], fv(A['k_hit']), fv(A['pen'], 1), desc,
                         int(A['buck_shot'] or 1), fo, fv(A['k_disp']), fv(A['k_bullet_speed']), fv(A['mutant_mult']),
                         fv(A.get('cost_round'), 0)])
        out.append('## %s' % c)
        out.append('')
        out.append(md_table(['Патрон', 'Секция', 'Урон ×', 'Пробитие', 'BR в описании', 'Дробин', 'Остаток % на 25/50/100/200/300 м',
                             'Разброс ×', 'Скорость ×', 'По мутантам ×', 'Цена/шт'], rows))
        us = sorted(set().union(*[users.get(A['sec'], set()) for A in cals[c]]))
        if us:
            out.append('')
            out.append('Стреляют: ' + ', '.join(esc(u) for u in us))
        out.append('')
    write('ammo.md', '\n'.join(out))


WSUM = [('fire_dispersion_base', 'Разброс°', 3, 1), ('zoom_cam_dispersion', 'Подброс прицел°', 3, 1),
        ('zoom_cam_dispersion_inc', 'Рост прицел°', 3, 1), ('zoom_cam_step_angle_horz', 'Вбок прицел°', 3, 1),
        ('cam_dispersion', 'Подброс бедро°', 3, 1), ('rpm', 'Темп', 0, 1), ('ammo_mag_size', 'Маг', 0, 1),
        ('bullet_speed', 'Пуля м/с', 0, 1), ('zoom_rotate_time', 'Прицел., с', 2, 1), ('inv_weight', 'Вес', 2, 1)]


def ammo_cell(w):
    parts = []
    for a in w['ammo_rows']:
        dmg = fv(a['dmg'], 1) + ('×%d' % a['pellets'] if a['pellets'] > 1 else '')
        parts.append('%s %s/%s' % (esc(a['short']), dmg, fv(a['pen'], 1)))
    return '; '.join(parts)


def wsum_row(w, label=None):
    row = ['%s%s' % (esc(label or w['name']), ''), '`%s`' % w['sec'],
           '/'.join(sorted({caliber_of(a) for a in w['ammo']})), ammo_cell(w)]
    for k, lab, nd, mul in WSUM:
        row.append(bm(w['base'].get(k), w['build'].get(k), nd, mul))
    a, b = climb_s(w['climb10_zoom_']), climb_s(w['build']['climb10_zoom'])
    row.append(a if a == b else '%s → %s' % (a, b))
    row.append(', '.join(w['fire_modes']))
    return row


def wcard(w):
    vs = [w] + w['kit_variants']
    out = ['<details><summary><b>%s</b> (<code>%s</code>)</summary>' % (esc(w['name']), w['sec']), '']
    info = ['Калибр: %s' % ', '.join(sorted({caliber_of(a) for a in w['ammo']})),
            'режимы: %s' % ', '.join(w['fire_modes']),
            'мощность ствола: %s' % fv((w['hit_power'] or 0) * 100, 1),
            'глушитель: %s' % {'0': 'нет', '1': 'встроенный', '2': 'ставится'}.get(w['silencer'], w['silencer']),
            'подствольник: %s' % {'0': 'нет', '1': 'встроенный', '2': 'ставится'}.get(w['gl'], w['gl']),
            'цена: %s' % fv(w['cost'], 0)]
    if w['integrated_sil']:
        info.append('встроенный глушитель: урон и пробитие ×1.07 (grok_bo)')
    if w['sniper_bonus']:
        info.append('снайперская: +5 к пробитию (grok_bo)')
    if w['cam_return'] == '0':
        info.append('ствол сам не возвращается (cam_return = 0)')
    out.append('; '.join(info) + '.')
    out.append('')
    if w['scopes']:
        out.append('Прицелы (%d): ' % len(w['scopes']) + ', '.join(esc(name_of(s)) for s in w['scopes']))
        out.append('')
    if w['kit_variants']:
        out.append('Киты: ' + '; '.join('%s → `%s`' % (esc(v['kit_name']), v['sec']) for v in w['kit_variants']))
        out.append('')
    head = ['Параметр', 'База']
    if w['tree']:
        head += ['Сборка', 'Макс. каждого отдельно']
    for v in w['kit_variants']:
        head.append('Кит «%s»' % esc(v['kit_name']))
        if v['tree']:
            head += ['Кит, сборка', 'Кит, макс. отдельно']
    rows = []
    for k, lab, better, mul, nd in WP:
        row = [lab]
        any_ = False
        for v in vs:
            b = v['base'].get(k)
            row.append(fv(b * mul if b is not None else None, nd))
            any_ |= b is not None
            if v['tree']:
                bb = v['build'].get(k)
                row.append(fv(bb * mul if bb is not None else None, nd))
                m = v['max'].get(k)
                row.append(fv(m * mul if m is not None else None, nd))
        if any_:
            rows.append(row)
    row = ['≈ Подъём ствола за 10 выстрелов в прицеле, ° (среднее ± разброс)']
    for v in vs:
        row.append(climb_s(v['climb10_zoom_']))
        if v['tree']:
            row += [climb_s(v['build']['climb10_zoom']), climb_s(v['climb10max_zoom_'])]
    rows.append(row)
    row = ['≈ Подъём ствола за 10 выстрелов от бедра, ° (среднее ± разброс)']
    for v in vs:
        row.append(climb_s(v['climb10_hip_']))
        if v['tree']:
            row += [climb_s(v['build']['climb10_hip']), climb_s(v['climb10max_hip_'])]
    rows.append(row)
    out.append(md_table(head, rows))
    out.append('')
    pl = lambda a: (' ×%d дробин' % a['pellets'] if a['pellets'] > 1 else '')
    ar = [[esc(a['short']), '`%s`' % a['ammo'], fv(a['dmg'], 1) + pl(a), fv(a['pen'], 1),
           (fv(a['dmg_sil'], 1) + pl(a)) if a['dmg_sil'] is not None else 'нельзя',
           fv(a['pen_sil'], 1) if a['pen_sil'] is not None else '—', fv(a['speed'], 0)] for a in w['ammo_rows']]
    out.append('Патроны (вплотную, ствол ≥ 69%%; урон и пробитие улучшениями не меняются)%s:' % (
        ' — глушитель встроенный, ×1.07 уже в обоих столбцах' if w['integrated_sil'] else ''))
    out.append('')
    out.append(md_table(['Патрон', 'Секция', 'Урон', 'Пробитие', 'Урон с глушителем', 'Пробитие с глушителем',
                         'Скорость пули, м/с'], ar))
    if w['tree']:
        out.append('')
        out.append('«Сборка» — реальный набор улучшений (на развилке одно) по весам: %s. «Макс. каждого отдельно» — '
                   'лучшее значение параметра, если качать только его; вместе все такие значения обычно не собрать.'
                   % WBUILD_DESC)
    for v in w['kit_variants']:
        if v['ammo'] != w['ammo'] or v['hit_power'] != w['hit_power']:
            out.append('')
            out.append('С китом «%s»: ' % esc(v['kit_name']) + ammo_cell(v))
    out.append('')
    out.append('Дерево улучшений (в каждой строке-развилке ставится одно из «или»):')
    out.append('')
    out.append(tree_md(w['tree']))
    for v in w['kit_variants']:
        if v['tree'] and [t['group'] for t in v['tree']] != [t['group'] for t in w['tree']]:
            out.append('')
            out.append('С китом «%s» — своё дерево:' % esc(v['kit_name']))
            out.append('')
            out.append(tree_md(v['tree']))
    if w['up_sets']:
        out.append('')
        out.append('Улучшения, которые не складываются, а задают: ' + '; '.join(
            '%s' % ', '.join(sorted(set(x for x in v if x))) for v in w['up_sets'].values()))
    out.append('')
    out.append('</details>')
    out.append('')
    return '\n'.join(out)


RIFLE_SPLIT = [('5.45x39', 'weapons_rifles_545', 'Автоматы и винтовки 5.45×39'),
               ('5.56x45', 'weapons_rifles_556', 'Автоматы и винтовки 5.56×45'),
               ('7.62x39', 'weapons_rifles_762x39', 'Автоматы и винтовки 7.62×39')]


def file_for(w):
    k = w['kind'] if w['kind'] in KIND_FILE else 'other'
    if k == 'w_rifle':
        cal = caliber_of(w['ammo'][0]) if w['ammo'] else ''
        for c, f, t in RIFLE_SPLIT:
            if cal == c:
                return f, t
        return 'weapons_rifles_other', 'Автоматы, винтовки и пулемёты (прочие калибры)'
    return KIND_FILE[k], KIND_RU[k]


def weapons_md(W):
    cats = {}
    for w in W:
        f, t = file_for(w)
        cats.setdefault((f, t), []).append(w)
    for (f, t), ws in sorted(cats.items()):
        ws.sort(key=lambda w: (w['name'].startswith('⟨'), w['name']))
        out = ['# %s: без улучшений и после прокачки' % t, '',
               'Все цифры из конфигов сборки. «а → б» = без улучшений → **сборка**: реальный набор улучшений (на каждой '
               'развилке одно), подобранный по весам: %s. В карточке есть и «максимум каждого параметра отдельно». '
               'Урон/пробитие в колонке «Патроны» — урон за выстрел / пробитие (число из описания патрона), вплотную, '
               'ствол ≥ 69%%, без глушителя (с глушителем ×1.07 — в карточке; у встроенных уже учтено). Улучшения урон '
               'не меняют. Подъём за 10 выстрелов — среднее ± разброс. ⟨st_…⟩ — текста названия нет в наших данных. '
               'Отбор по ролям — [roles_weapons.md](roles_weapons.md); как читать параметры — [README](README.md).'
               % WBUILD_DESC, '']
        rows = []
        for w in ws:
            rows.append(wsum_row(w))
            for v in w['kit_variants']:
                rows.append(wsum_row(v, label='↳ кит «%s»' % v['kit_name']))
        out.append(md_table(['Оружие', 'Секция', 'Калибр', 'Патроны: урон/пробитие'] + [x[1] for x in WSUM] +
                            ['≈Подъём 10 выстр. прицел°', 'Режимы'], rows))
        out.append('')
        out.append('## Карточки')
        out.append('')
        for w in ws:
            out.append(wcard(w))
        write(f + '.md', '\n'.join(out))
    return cats


SIL_DISP_K, SIL_CAM_K = 0.90, 0.82  # weapon_silencers.ltx («G.A.M.M.A. Weapon Pack»): fire_dispersion_base_k, cam_dispersion_k


def wrole_entry(w, label):
    rows = w['ammo_rows']
    if not rows:
        return None
    can_sil = w['integrated_sil'] or w['silencer'] == '2'
    ap = max(rows, key=lambda a: (a['pen'], a['dmg']))
    hp = max(rows, key=lambda a: (a['dmg'] * a['pellets'], -a['pen']))
    b = w['build']
    dmg_ap = (ap['dmg_sil'] if can_sil else ap['dmg']) * ap['pellets']
    auto = 'авто' in w['fire_modes']
    att = w['silencer'] == '2'
    bs = dict(b)
    if att:  # навесной глушитель: WeaponMagazined.cpp:1583–1600, EffectorShot.cpp:62–74; у 42 из 43 глушителей 0.9 и 0.82
        if bs.get('fire_dispersion_base') is not None:
            bs['fire_dispersion_base'] *= SIL_DISP_K
        for k in ('cam_dispersion', 'zoom_cam_dispersion'):
            if bs.get(k) is not None:
                bs[k] *= SIL_CAM_K
    return {'att': att, 'disp_s': bs.get('fire_dispersion_base'), 'zc_s': bs.get('zoom_cam_dispersion'),
            'climb_s': climb(bs, 'zoom_'),'w': w, 'label': label, 'cal': '/'.join(sorted({caliber_of(a) for a in w['ammo']})), 'ap': ap, 'hp': hp,
            'can_sil': can_sil, 'rpm': b.get('rpm') or 0, 'dps': r(dmg_ap * (b.get('rpm') or 0) / 60, 0),
            'disp': b.get('fire_dispersion_base'), 'zc': b.get('zoom_cam_dispersion'),
            'zi': b.get('zoom_cam_dispersion_inc'),
            'zh': abs(b['zoom_cam_step_angle_horz']) if b.get('zoom_cam_step_angle_horz') is not None else None,  # знак не важен: × U(−1..1)
            'climb': b['climb10_zoom'], 'mag': b.get('ammo_mag_size'), 'wt': b.get('inv_weight'),
            'aim': b.get('zoom_rotate_time'), 'auto': auto, 'modes': ', '.join(w['fire_modes'])}


def dmg_s(a, sil):
    pl = ('×%d' % a['pellets']) if a['pellets'] > 1 else ''
    return '%s%s / %s%s' % (fv(a['dmg'], 1), pl, fv(a['dmg_sil'], 1) + pl if sil and a['dmg_sil'] is not None else '—', '')


def roles_weapons_md(W, cats):
    out = ['# Оружие по ролям — только после прокачки', '',
           'Все цифры — после прокачки, **реальная сборка** (на каждой развилке одно улучшение), веса: %s. Урон и '
           'пробитие — игровые числа патрона: урон за выстрел = мощность ствола × 100 × множитель патрона; пробитие = '
           'число из описания патрона. Улучшения их не меняют (grok_bo.script:290, 580). «С глуш.» — с навесным '
           'глушителем ×1.07 к урону и пробитию; у стволов со встроенным глушителем ×1.07 уже в обеих цифрах; «—» — '
           'глушитель не ставится. Навесной глушитель ещё меняет обращение (WeaponMagazined.cpp:1583–1600, '
           'EffectorShot.cpp:62–74; у 42 из 43 глушителей сборки): разброс ×0.9, подброс за выстрел ×0.82 (рост подброса '
           'не меняется), скорость пули ×1.03 — это второе число после «/». Встроенный глушитель этих множителей не даёт '
           '(движок читает их только у навесного). «Урон/с» = урон бронебойным с глушителем (если ставится) × темп / 60 — для '
           'сравнения стволов между собой; для одиночного огня темп — предел, а не реальная скорость. Подъём за 10 '
           'выстрелов — среднее ± разброс, без возврата ствола. Броня NPC и нужное пробитие — [npc_armor.md](npc_armor.md), '
           'шкала — в [README](README.md).' % WBUILD_DESC, '']
    order = ['weapons_pistols', 'weapons_smg', 'weapons_rifles_545', 'weapons_rifles_556', 'weapons_rifles_762x39',
             'weapons_rifles_other', 'weapons_snipers', 'weapons_shotguns']
    head = ['Оружие', 'Калибр', 'Бронебойный: урон / с глуш.', 'Пробитие / с глуш.', 'Лучший по урону: урон / с глуш.',
            'Темп', 'Урон/с', 'Разброс° / с глуш.', 'Подброс прицел° / с глуш. (+рост)', 'Вбок°',
            'Подъём 10 выстр.° / с глуш.', 'Маг', 'Вес',
            'Режимы']

    def row(e):
        ap, hp = e['ap'], e['hp']
        return [esc(e['label']), e['cal'], dmg_s(ap, e['can_sil']),
                '%s / %s' % (fv(ap['pen'], 1), fv(ap['pen_sil'], 1) if e['can_sil'] and ap['pen_sil'] is not None else '—'),
                '%s: %s' % (esc(hp['short']), dmg_s(hp, e['can_sil'])), fv(e['rpm'], 0), fv(e['dps'], 0),
                fv(e['disp'], 3) + (' / %s' % fv(e['disp_s'], 3) if e['att'] else ''),
                '%s%s (+%s)' % (fv(e['zc'], 3), (' / %s' % fv(e['zc_s'], 3)) if e['att'] else '', fv(e['zi'], 3)),
                fv(e['zh'], 3), climb_s(e['climb']) + (' / %s' % climb_s(e['climb_s']) if e['att'] else ''),
                fv(e['mag'], 0), fv(e['wt'], 2), e['modes']]
    for (f, t) in sorted(cats, key=lambda x: order.index(x[0]) if x[0] in order else 99):
        if f not in order:
            continue
        ents = []
        for w in cats[(f, t)]:
            for v, lab in [(w, w['name'])] + [(v, '%s + кит «%s»' % (w['name'], v['kit_name'])) for v in w['kit_variants']]:
                e = wrole_entry(v, lab)
                if e:
                    ents.append(e)
        if not ents:
            continue
        cnt = {}
        for e in ents:
            cnt[e['label']] = cnt.get(e['label'], 0) + 1
        for e in ents:
            if cnt[e['label']] > 1:
                e['label'] += ' (%s)' % e['w']['sec']
        out += ['## ' + t, '']
        cl = lambda e: (e['climb_s'][0] + e['climb_s'][1]) if e['climb_s'] else 99
        lists = [
            ('Урон в секунду (бронебойный, с глушителем, если ставится)', sorted([e for e in ents if e['auto']], key=lambda e: -e['dps'])),
            ('Точность — наименьший разброс (с глушителем, если ставится)', sorted(ents, key=lambda e: e['disp_s'] if e['disp_s'] is not None else 99)),
            ('Меньше всего уводит в прицеле — подъём за 10 выстрелов, среднее + разброс (с глушителем, если ставится)', sorted([e for e in ents if e['auto']], key=cl)),
            ('Урон за выстрел (лучший патрон)', sorted(ents, key=lambda e: -(e['hp']['dmg'] * e['hp']['pellets']))),
            ('Самые лёгкие', sorted(ents, key=lambda e: e['wt'] if e['wt'] is not None else 99)),
        ]
        tops = {}
        for title, L_ in lists:
            if not L_:
                continue
            out += ['**%s:** ' % title + '; '.join(
                '%s (%s)' % (esc(e['label']), {0: fv(e['dps'], 0) + ' урон/с', 1: fv(e['disp_s'], 3) + '°', 2: climb_s(e['climb_s']) + '°',
                                               3: fv(e['hp']['dmg'] * e['hp']['pellets'], 1), 4: fv(e['wt'], 2) + ' кг'}[
                    [x[0] for x in lists].index(title)]) for e in L_[:5]), '']
            for e in L_[:10]:
                tops.setdefault(id(e), [e, 0])[1] += 1
        allr = sorted([x for x in tops.values() if x[1] >= 3], key=lambda x: (-x[1], -x[0]['dps']))
        if allr:
            out += ['**Всесторонние** — в первой десятке минимум трёх списков выше:', '',
                    md_table(head, [row(e) for e, n in allr]), '']
        else:
            out += ['**Всесторонних** (в первой десятке трёх и больше списков) в этой группе нет.', '']
        out += ['<details><summary>Вся группа (%d), по урону в секунду</summary>' % len(ents), '',
                md_table(head, [row(e) for e in sorted(ents, key=lambda e: -e['dps'])]), '', '</details>', '']
    write('roles_weapons.md', '\n'.join(out))


OCOLS = [('fire_wound', 'Пули'), ('br', 'BR'), ('wound', 'Разрыв'), ('strike', 'Удар'), ('explosion', 'Взрыв'),
         ('burn', 'Ожог'), ('shock', 'Электро'), ('chemical_burn', 'Хим'), ('radiation', 'Рад'), ('telepatic', 'Пси'),
         ('artefact_count', 'Слоты'), ('carry', 'Перенос'), ('inv_weight', 'Вес'), ('power_loss', 'Выносл.')]
KIND_O = {'o_light': 'Лёгкие', 'o_medium': 'Средние', 'o_sci': 'Научные', 'o_heavy': 'Тяжёлые и экзоскелеты'}


WEIGHT_NOTE = ('**Перенос и вес** (движок, проверено по коду): «Перенос» костюма (`additional_inventory_weight`) '
               'прибавляется к обоим порогам — к «max» в инвентаре и к порогу, после которого нельзя идти '
               '(Actor_Movement.cpp:693–731). Вес самого костюма считается в общем весе инвентаря, как любой предмет '
               '(Inventory.cpp:1053–1061). Поэтому реальный выигрыш = перенос − вес костюма, это столбец «Нетто». '
               'В инвентаре игра показывает перенос без вычета веса (ish_item_stats.script:26, 222–226).')


def fork_text(t):
    alts = []
    for o in t['opts']:
        eff = [e for e in o['eff'] if not e.startswith('износ самого')] or (['износ предмета'] if o['eff'] else ['—'])
        alts.append(', '.join(eff[:3]))
    return ' ↔ '.join(alts)


BCOLS = [('fire_wound', 'Пули'), ('br', 'BR'), ('wound', 'Разрыв'), ('explosion', 'Взрыв'), ('burn', 'Ожог'),
         ('shock', 'Электро'), ('chemical_burn', 'Хим'), ('radiation', 'Рад'), ('telepatic', 'Пси'),
         ('artefact_count', 'Слоты'), ('carry', 'Перенос'), ('inv_weight', 'Вес'), ('net', 'Нетто'),
         ('power_loss', 'Выносл.')]
HCOLS = [('fire_wound', 'Пули'), ('br', 'BR'), ('wound', 'Разрыв'), ('explosion', 'Взрыв'), ('burn', 'Ожог'),
         ('shock', 'Электро'), ('chemical_burn', 'Хим'), ('radiation', 'Рад'), ('telepatic', 'Пси'),
         ('inv_weight', 'Вес')]


def armor_md(items, fname, title, helmet=False):
    main_b = 'броня' if helmet else 'баланс'
    cols = HCOLS if helmet else BCOLS
    out = ['# %s после полной прокачки' % title, '',
           'Цифры — как в инвентаре GAMMA (мод «Accurate Defense Values» + Actor Damage Balancer): «Пули» = броня кости '
           '%s × 0.8 × 100; «BR» = порог пробития (1 − hit_fraction_actor) × 100 — пуля с пробитием ≤ BR не пробивает '
           '(урон −40%% и дальше броня); BR прокачкой не меняется. Остальные защиты × множители ADB. '
           'Подробности — [README](README.md).' % ('головы' if helmet else 'корпуса'), '',
           'В таблицах — **сборка «%s»**: реальный набор улучшений (на каждой развилке одно), подобранный по весам: %s. '
           'Другие сборки (%s) и цифры без улучшений — в карточке костюма ниже. Столбец «Развилки» — что на что '
           'меняется (лево ↔ право).' % (main_b, dict((b, d) for b, d, _ in OUT_BUILDS)[main_b],
                                         ', '.join(b for b, _, _ in OUT_BUILDS if b != main_b) if not helmet else 'нет'), '']
    if not helmet:
        out += [WEIGHT_NOTE, '']
    groups = {}
    for a in items:
        groups.setdefault(KIND_O.get(a['kind'], 'Шлемы' if helmet else (a['kind'] or '?')), []).append(a)
    for gname in (['Шлемы'] if helmet else list(KIND_O.values())) + sorted(set(groups) - set(KIND_O.values()) - {'Шлемы'}):
        if gname not in groups:
            continue
        rows = []
        for a in sorted(groups[gname], key=lambda a: (-a['builds'][main_b]['ui']['br'], -a['builds'][main_b]['ui']['fire_wound'], a['name'])):
            u = a['builds'][main_b]['ui']
            row = [esc(a['name']), '`%s`' % a['sec']] + [fv(u[k], 3) for k, _ in cols]
            if not helmet:
                row.append('нет' if a['helmet'] == 'false' else '')
            row.append(fv(a['cost'], 0))
            row.append(esc('; '.join(fork_text(t) for t in sorted(a['forks'], key=scheme_pos))) or '—')
            rows.append(row)
        head = ['Название', 'Секция'] + [lab for _, lab in cols] + ([] if helmet else ['Свой шлем']) + ['Цена', 'Развилки']
        if not helmet:
            out.append('## ' + gname)
            out.append('')
        out.append(md_table(head, rows))
        out.append('')
    out.append('## Карточки: без улучшений, сборки, дерево')
    out.append('')
    for a in sorted(items, key=lambda a: a['name']):
        out.append('<details><summary>%s (<code>%s</code>)</summary>' % (esc(a['name']), a['sec']))
        out.append('')
        rows = [['без улучшений'] + [fv(a['base'].get(k), 3) for k, _ in cols]]
        for b, v in a['builds'].items():
            rows.append(['сборка «%s»' % b] + [fv(v['ui'].get(k), 3) for k, _ in cols])
        out.append(md_table([''] + [lab for _, lab in cols], rows))
        out.append('')
        out.append(tree_md(a['tree']))
        out.append('')
        out.append('</details>')
        out.append('')
    write(fname, '\n'.join(out))


# ---------- шпаргалка «по ролям» ----------
REF_AMMO = ['ammo_9x19_fmj', 'ammo_5.45x39_fmj', 'ammo_5.56x45_fmj', 'ammo_7.62x39_fmj', 'ammo_9x39_pab9',
            'ammo_7.62x51_fmj', 'ammo_9x19_ap', 'ammo_12x76_dart', 'ammo_7.62x54_7h14', 'ammo_5.45x39_ap',
            'ammo_5.56x45_ap', 'ammo_7.62x39_ap', 'ammo_9x39_ap', 'ammo_7.62x51_ap', 'ammo_7.62x54_ap']
IVAN_REF = {'light': 'bandit_nbc_outfit', 'mid': 'merc_scientific_outfit', 'heavy': 'merc_exolight_outfit'}


def holds(br):
    """Какие ходовые патроны порог BR не пропускает (P ≤ BR, ADB :494–506), а какой — первый пробивающий."""
    rs = sorted(((ammo(a)['pen'], re.sub(r'^Патроны\s+', '', ammo(a)['short'] or a)) for a in REF_AMMO if SYS.has(a)),
                key=lambda x: x[0])
    held = [x for x in rs if x[0] <= br]
    nxt = next((x for x in rs if x[0] > br), None)
    s = ('держит до %s (%s)' % (held[-1][1], fv(held[-1][0]))) if held else 'ничего из ходовых'
    if nxt:
        s += '; пробивает %s (%s)' % (nxt[1], fv(nxt[0]))
    return s


ROLE_KEYS = [('fire_wound', 'пули', 1), ('br', 'BR', 1), ('wound', 'разрыв', 1), ('explosion', 'взрыв', 1),
             ('burn', 'ожог', 1), ('shock', 'электро', 1), ('chemical_burn', 'хим', 1), ('radiation', 'рад', 1),
             ('telepatic', 'пси', 1), ('artefact_count', 'слоты', 1), ('net', 'нетто', 1)]


def vs_ref(u, ref):
    better, worse = [], []
    for k, lab, _ in ROLE_KEYS:
        d = (u.get(k) or 0) - (ref.get(k) or 0)
        if abs(d) < 0.5:
            continue
        (better if d > 0 else worse).append('%s %s%s' % (lab, '+' if d > 0 else '−', fv(abs(d), 1)))
    return better, worse


def roles_md(O, Hm):
    by = {a['sec']: a for a in O}
    anom = lambda u: u['burn'] + u['shock'] + u['chemical_burn'] + u['radiation']
    cols = [('fire_wound', 'Пули'), ('br', 'BR'), ('wound', 'Разрыв'), ('explosion', 'Взрыв'), ('burn', 'Ожог'),
            ('shock', 'Электро'), ('chemical_burn', 'Хим'), ('radiation', 'Рад'), ('telepatic', 'Пси'),
            ('artefact_count', 'Слоты'), ('carry', 'Перенос'), ('inv_weight', 'Вес'), ('net', 'Нетто')]

    def table(items, bname, extra_head, extra_fn, n=None):
        rows = []
        for a in items[:n] if n else items:
            u = a['builds'][bname]['ui']
            rows.append([esc(a['name']), KIND_O.get(a['kind'], a['kind'] or '?').split()[0]] +
                        [fv(u[k], 2) for k, _ in cols] + extra_fn(a, u) + [fv(a['cost'], 0)])
        return md_table(['Костюм', 'Класс'] + [l for _, l in cols] + extra_head + ['Цена'], rows)

    out = ['# Костюмы и шлемы по ролям — только после полной прокачки', '',
           'Все цифры — после прокачки, в единицах инвентаря GAMMA, **реальные сборки** (на каждой развилке одно '
           'улучшение). Какая сборка взята — написано у каждого раздела; цифры других сборок и дерево — в '
           '[outfits.md](outfits.md). Отбор — по числам, без оценок «на глаз»; комментарий «почему тут» собран из тех же '
           'чисел. «Держит» — какие ходовые патроны не пробивают порог BR (у пробития нет поправки на дистанцию против '
           'игрока, ADB :494–506; пластины-артефакты добавляют к порогу).', '', WEIGHT_NOTE, '']

    # 1. груз
    L1 = sorted([a for a in O if a['kind'] != 'o_heavy'], key=lambda a: -a['builds']['груз']['ui']['net'])
    L1h = sorted([a for a in O if a['kind'] == 'o_heavy'], key=lambda a: -a['builds']['груз']['ui']['net'])
    spr = lambda a, u: ['нет' if a['sprint'] == 'false' else 'да']
    out += ['## 1. Груз («мул» для ходок к торговцам)', '',
            'Сборка «груз». Сортировка по «Нетто» (перенос минус вес самого костюма). Класс — как в конфиге '
            '(`kind`). Первые 15 нетяжёлых, ниже — 8 тяжёлых (протоэкзоскелеты и экзоскелеты везут больше, но тяжёлые '
            'сами по себе; «Бег» — можно ли бежать спринтом, `sprint_allowed`).', '',
            table(L1, 'груз', ['Бег'], spr, 15), '', table(L1h, 'груз', ['Бег'], spr, 8), '']
    # 2. аномалии
    L2 = sorted([a for a in O if a['kind'] != 'o_heavy'], key=lambda a: -(anom(a['builds']['аномалии']['ui']) + 2 * a['builds']['аномалии']['ui']['artefact_count']))
    out += ['## 2. Аномалии и артефакты (лёгкие, средние, научные)', '',
            'Сборка «аномалии». Сортировка по сумме ожог + электро + хим + рад (+2 за каждый слот). Пси — отдельным '
            'столбцом: для севера нужен свой костюм или шлем. Первые 15.', '',
            table(L2, 'аномалии', ['Сумма аном.'], lambda a, u: [fv(anom(u), 0)], 15), '']
    # 3. средние универсальные против эталона Ивана
    ref = by.get(IVAN_REF['mid'])
    if ref:
        ru = ref['builds']['баланс']['ui']
        mids = [a for a in O if a['kind'] in ('o_medium', 'o_sci', 'o_light') and a['sec'] != ref['sec']]
        sc = []
        for a in mids:
            b, w = vs_ref(a['builds']['баланс']['ui'], ru)
            sc.append((len(b) - len(w), a, b, w))
        sc.sort(key=lambda x: (-x[0], -x[1]['builds']['баланс']['ui']['br']))
        out += ['## 3. Средние универсальные — против научного комбинезона наёмников (костюм Ивана)', '',
                'Сборка «баланс» у всех, включая эталон. Эталон: %s. Сортировка: сколько параметров лучше эталона '
                'минус сколько хуже (разница меньше 0.5 не считается). Первые 20.' % ', '.join(
                    '%s %s' % (l, fv(ru[k], 1)) for k, l, _ in ROLE_KEYS), '']
        rows = []
        for d, a, b, w in sc[:20]:
            u = a['builds']['баланс']['ui']
            rows.append([esc(a['name']), KIND_O.get(a['kind'], '?').split()[0], fv(u['fire_wound']), fv(u['br']),
                         fv(anom(u), 0), fv(u['telepatic']), fv(u['artefact_count']), fv(u['net'], 1),
                         ', '.join(b) or '—', ', '.join(w) or '—', fv(a['cost'], 0)])
        out += [md_table(['Костюм', 'Класс', 'Пули', 'BR', 'Сумма аном.', 'Пси', 'Слоты', 'Нетто', 'Лучше эталона',
                          'Хуже эталона', 'Цена'], rows), '']
    # 4. тяжёлые
    refh = by.get(IVAN_REF['heavy'])
    hv = sorted([a for a in O if a['kind'] == 'o_heavy'], key=lambda a: (-a['builds']['броня']['ui']['br'], -a['builds']['броня']['ui']['fire_wound']))
    rh = refh['builds']['броня']['ui'] if refh else {}
    out += ['## 4. Тяжёлые и экзоскелеты (север)', '',
            'Сборка «броня». Сортировка по порогу BR, потом по пулям. Сравнение — с тяжёлым бронекостюмом наёмников '
            '(есть у Ивана): BR %s, пули %s, пси %s, нетто %s.' % (fv(rh.get('br')), fv(rh.get('fire_wound')),
                                                                 fv(rh.get('telepatic')), fv(rh.get('net'), 1)), '']
    rows = []
    for a in hv:
        u = a['builds']['броня']['ui']
        b, w = vs_ref(u, rh)
        rows.append([esc(a['name']), fv(u['fire_wound']), fv(u['br']), holds(u['br']), fv(u['wound']), fv(u['explosion']),
                     fv(u['telepatic']), fv(anom(u), 0), fv(u['artefact_count']), fv(u['net'], 1), fv(u['power_loss'], 3),
                     'нет' if a['sprint'] == 'false' else 'да',
                     ', '.join(b) or '—', ', '.join(w) or '—', fv(a['cost'], 0)])
    out += [md_table(['Костюм', 'Пули', 'BR', 'Держит', 'Разрыв', 'Взрыв', 'Пси', 'Сумма аном.', 'Слоты', 'Нетто',
                      'Выносл.', 'Бег', 'Лучше тяжёлого наёмников', 'Хуже', 'Цена'], rows), '']
    # 5. рекордсмены
    out += ['## 5. Рекордсмены: одна сильная черта', '',
            'По каждому параметру — три лучших костюма любого класса. Здесь берётся сборка, в которой этот параметр '
            'максимален (из четырёх), и показаны остальные цифры той же сборки.', '']
    rows = []
    for k, lab, _ in ROLE_KEYS:
        best = []
        for a in O:
            bn, bv = max(((bn, v['ui'][k]) for bn, v in a['builds'].items()), key=lambda x: x[1])
            best.append((bv, a, bn))
        best.sort(key=lambda x: -x[0])
        for bv, a, bn in best[:3]:
            u = a['builds'][bn]['ui']
            rows.append([lab, esc(a['name']), KIND_O.get(a['kind'], '?').split()[0], fv(bv, 1), bn,
                         'пули %s, BR %s, аном. %s, пси %s, слоты %s, нетто %s' % (fv(u['fire_wound']), fv(u['br']),
                                                                               fv(anom(u), 0), fv(u['telepatic']),
                                                                               fv(u['artefact_count']), fv(u['net'], 1))])
    out += [md_table(['Параметр', 'Костюм', 'Класс', 'Значение', 'Сборка', 'Остальное в этой сборке'], rows), '']
    # 6. шлемы
    hs = sorted(Hm, key=lambda a: (-a['builds']['броня']['ui']['br'], -a['builds']['броня']['ui']['fire_wound']))
    rows = []
    for a in hs:
        u = a['builds']['броня']['ui']
        n = a['builds']['север']['ui']
        rows.append([esc(a['name']), fv(u['fire_wound']), fv(u['br']), holds(u['br']),
                     fv(u['telepatic']) + ('' if n['telepatic'] == u['telepatic'] else ' / %s' % fv(n['telepatic'])),
                     fv(u['radiation']) + ('' if n['radiation'] == u['radiation'] else ' / %s' % fv(n['radiation'])),
                     fv(u['burn']) + ('' if n['burn'] == u['burn'] else ' / %s' % fv(n['burn'])),
                     fv(u['chemical_burn']) + ('' if n['chemical_burn'] == u['chemical_burn'] else ' / %s' % fv(n['chemical_burn'])),
                     fv(u['inv_weight'], 2), fv(a['cost'], 0)])
    out += ['## 6. Шлемы', '', 'Сборка «броня» (пули и BR у шлемов прокачкой почти не меняются, развилки — между '
            'пси, ожогом, химией и радиацией). Где через «/» два числа — второе в сборке «север» (пси прежде всего, '
            'на развилке теряется то, что стоит первым). Сортировка по BR головы. При попадании в голову считается '
            'только шлем (ADB :494–496).', '',
            md_table(['Шлем', 'Пули', 'BR', 'Держит', 'Пси', 'Рад', 'Ожог', 'Хим', 'Вес', 'Цена'], rows), '']
    write('roles_outfits.md', '\n'.join(out))


def npc_md(P):
    rows = []
    for p in sorted(P, key=lambda p: (p['body'] or 0, p['profile'])):
        fb, pb = need_pen(p['body'], p['ap_scale'])
        fh, ph = need_pen(p['head'], p['ap_scale'], head=True)
        ex = ', '.join(v.split('\\')[-1] for v in p['visuals'][:6]) + (' … (%d)' % len(p['visuals']) if len(p['visuals']) > 6 else '')
        rows.append(['`%s`' % p['profile'], fv((p['body'] or 0) * 100, 1), fv(p['ap_scale']), fv(p['hf']),
                     fv(fb, 1), fv(pb, 1), fv((p['head'] or 0) * 100, 1), fv(fh, 1), fv(ph, 1), len(p['visuals']), ex])
    out = ['# Броня NPC: какое пробитие нужно', '',
           'Скрипт попаданий GAMMA (grok_bo.script, «G.A.M.M.A. Close Quarter Combat»). У каждой модели NPC свой профиль '
           '(grok_bo_models_capture.ltx → models/capture/*.ltx → grok_bo_bone_profiles.ltx), броня кости — 2-е число '
           'в damages.ltx; в таблице она ×100, чтобы сравнивать в одних единицах с пробитием. Пробитие патрона на попадании: P/100 × ap_scale × 0.8 × (остаток на дистанции) × '
           '(глушитель 1.07) × (сложность) × (фракция) × (ствол <69% — меньше). Колонки «голова» — для самой кости головы; '
           'шея, глаза, веки и челюсть делят с ней броню, но получают +4 к P (то есть им нужно на 4 меньше), '
           'grok_bo.script:85–101, 879–886. Бёдра, голени и стопы — броня низа тела и +7.5 к P (:870–877), таз — без бонуса.', '',
           '- **Полный урон**: эффективное пробитие ≥ брони кости — урон идёт целиком.',
           '- **Ослабленный**: больше брони/1.6 — броня кости проседает на 0.6×пробитие, урон × hit_fraction_npc '
           '(обычно 0.3). Следующие попадания в ту же кость уже пробивают.',
           '- **Не пробил**: урон ≈ 0.25% × hit_fraction × случайно 0.25–1; броня кости всё равно проседает.',
           '',
           'Колонки «P для …» — пробитие патрона из описания, вплотную, сложность ×1, без поправок фракций. '
           'Сложность умножает эффективное пробитие: 1.3 / 1.05 / 0.9 / 0.8 (grok_bo.script:51–56), то есть нужное P делится на '
           'это число. Фракции: «Монолит» и Грех ×0.9 (нужно на 11% больше), ИИГ ×0.65 (на 54% больше), бандиты ×1.1 '
           '(на 9% меньше), grok_bo.script:787–842.', '',
           md_table(['Профиль', 'Броня корпуса', 'ap_scale', 'hit_fraction', 'P для полного (корпус)', 'P для ослабленного',
                     'Броня головы', 'P для полного (голова)', 'P для ослабленного', 'Моделей', 'Примеры моделей'], rows)]
    write('npc_armor.md', '\n'.join(out))


def csvs(W, O, Hm, P):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'ammo.csv'), 'w', newline='', encoding='utf-8') as f:
        c = csv.writer(f)
        keys = ['sec', 'name', 'short', 'caliber', 'pen', 'desc_br', 'desc_pen'] + AMMO_KEYS + ['mutant_mult', 'cost_round']
        c.writerow(keys + ['falloff_%d' % d for d in DISTS])
        for a in sorted(AMMO.values(), key=lambda a: a['sec']):
            c.writerow([a.get(k) for k in keys] + [a['falloff'][d] for d in DISTS])
    with open(os.path.join(OUT, 'weapons.csv'), 'w', newline='', encoding='utf-8') as f:
        c = csv.writer(f)
        keys = [k for k, *_ in WP]
        c.writerow(['sec', 'name', 'kit', 'base_sec', 'kind', 'calibers', 'hit_power', 'fire_modes', 'silencer', 'gl',
                    'ammo(dmg/pen)', 'climb10_zoom', 'climb10_zoom_sigma', 'climb10_zoom_build', 'climb10_hip',
                    'climb10_hip_build'] +
                   ['%s' % k for k in keys] + ['build_%s' % k for k in keys] + ['max_%s' % k for k in keys])
        for w in W:
            for v in [w] + w['kit_variants']:
                c.writerow([v['sec'], v['name'], v.get('kit') or '', v.get('base_sec') or '', w['kind'],
                            '/'.join(sorted({caliber_of(a) for a in v['ammo']})), v['hit_power'], ' '.join(v['fire_modes']),
                            v['silencer'], v['gl'], ammo_cell(v), v['climb10_zoom_'][0], v['climb10_zoom_'][1],
                            v['build']['climb10_zoom'][0], v['climb10_hip_'][0], v['build']['climb10_hip'][0]] +
                           [v['base'].get(k) for k in keys] + [v['build'].get(k) for k in keys] +
                           [v['max'].get(k) for k in keys])
    for fname, items in (('outfits.csv', O), ('helmets.csv', Hm)):
        with open(os.path.join(OUT, fname), 'w', newline='', encoding='utf-8') as f:
            c = csv.writer(f)
            keys = [k for k, _ in OCOLS]
            bn = list(items[0]['builds']) if items else []
            c.writerow(['sec', 'name', 'kind', 'cost', 'helmet_avaliable', 'sprint_allowed'] + keys + ['net'] +
                       ['%s_%s' % (b, k) for b in bn for k in keys + ['net']])
            for a in items:
                c.writerow([a['sec'], a['name'], a['kind'], a['cost'], a['helmet'], a['sprint']] +
                           [a['base'][k] for k in keys] + [a['base']['net']] +
                           [a['builds'][b]['ui'][k] for b in bn for k in keys + ['net']])
    with open(os.path.join(OUT, 'npc_armor.csv'), 'w', newline='', encoding='utf-8') as f:
        c = csv.writer(f)
        c.writerow(['profile', 'body_profile', 'head_profile', 'body_armor', 'head_armor', 'ap_scale', 'hit_fraction_npc',
                    'P_full_body', 'P_partial_body', 'P_full_head', 'P_partial_head', 'visuals'])
        for p in P:
            fb, pb = need_pen(p['body'], p['ap_scale'])
            fh, ph = need_pen(p['head'], p['ap_scale'], head=True)
            c.writerow([p['profile'], p['body_profile'], p['head_profile'], p['body'], p['head'], p['ap_scale'], p['hf'],
                        fb, pb, fh, ph, ';'.join(p['visuals'])])


def index_md(W, cats):
    """Алфавитный указатель: название → файл. Удобно искать grep-ом."""
    rows = []
    for (f, t), ws in cats.items():
        for w in ws:
            rows.append((w['name'], w['sec'], f))
            for v in w['kit_variants']:
                rows.append(('%s + кит «%s»' % (w['name'], v['kit_name']), v['sec'], f))
    rows.sort(key=lambda x: (x[0].startswith('⟨'), x[0].lower()))
    out = ['# Указатель оружия', '', md_table(['Название', 'Секция', 'Файл'],
                                               [[esc(a), '`%s`' % b, '[%s](%s.md)' % (c, c)] for a, b, c in rows])]
    if NO_TEXT:
        out += ['', '## Названия, которых нет в наших текстах', '',
                'Тексты есть только у модов команды GAMMA (gamma_repo); у сторонних модов сборки (BAS, 3DSS и др.) '
                'в копии сборки нет папки configs/text. Чтобы показать игровые названия, нужна папка '
                '`gamedata/configs/text/rus` этих модов. Всего: %d.' % len(NO_TEXT), '',
                ', '.join('`%s`' % t for _, t in sorted(NO_TEXT))]
    write('weapons_index.md', '\n'.join(out))


def main():
    W = collect_weapons()
    O, Hm = collect_armor()
    P = npc_profiles()
    print('оружие %d (+%d китов), патронов %d, костюмов %d, шлемов %d, профилей NPC %d' % (
        len(W), sum(len(w['kit_variants']) for w in W), len(AMMO), len(O), len(Hm), len(P)), file=sys.stderr)
    ammo_md(W)
    cats = weapons_md(W)
    index_md(W, cats)
    roles_weapons_md(W, cats)
    armor_md(O, 'outfits.md', 'Костюмы')
    armor_md(Hm, 'helmets.md', 'Шлемы', helmet=True)
    roles_md(O, Hm)
    npc_md(P)
    csvs(W, O, Hm, P)
    if WANT_JSON:
      with open(os.path.join(OUT, 'gear.json'), 'w', encoding='utf-8') as f:
        def strip(x):
            if isinstance(x, dict):
                return {k: strip(v) for k, v in x.items() if k not in ('raw', 'd')}
            if isinstance(x, list):
                return [strip(v) for v in x]
            return x
        json.dump(strip({'weapons': W, 'ammo': AMMO, 'outfits': O, 'helmets': Hm, 'npc_profiles': P}), f,
                  ensure_ascii=False, separators=(',', ':'), default=str)
    if SYS.log:
        print('предупреждений DLTX: %d (как в логе игры)' % len(SYS.log), file=sys.stderr)


if __name__ == '__main__':
    main()
