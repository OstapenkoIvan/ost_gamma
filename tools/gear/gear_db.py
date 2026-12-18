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
    ('cam_dispersion_frac', 'Множитель подброса frac (среднее; разброс ±|1−frac|)', 0, 1, 2),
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
                'zoom_cam_max_angle_horz': 'cam_max_angle_horz', 'zoom_cam_relax_speed': 'cam_relax_speed'}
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
        rows.append({'ammo': a, 'short': A['short'] or A['name'], 'dmg': r(dmg, 1), 'pellets': pel, 'pen': r(pen, 1),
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
    # оценка подъёма ствола за 10 выстрелов (EffectorShot.cpp:52–100; среднее, без возврата)
    for p in ('', 'zoom_'):
        d0 = rec['base'].get(p + 'cam_dispersion') or 0
        inc = rec['base'].get(p + 'cam_dispersion_inc') or 0
        mx = rec['base'].get(p + 'cam_max_angle') or 99
        frac = rec['base']['cam_dispersion_frac'] or 0.7
        rec['climb10_' + (p or 'hip_')] = r(min(mx, frac * sum(d0 + inc * n for n in range(10))), 2)
        d0 = rec['max'].get(p + 'cam_dispersion') or 0
        inc = rec['max'].get(p + 'cam_dispersion_inc') or 0
        mx = rec['max'].get(p + 'cam_max_angle') or 99
        rec['climb10max_' + (p or 'hip_')] = r(min(mx, frac * sum(max(0, d0 + inc * n) for n in range(10))), 2)
    return rec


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
                eff.append('%s %s%s' % (UP_OUT_RU.get(k, k), '+' if uv > 0 else '−', r(abs(uv), 2)))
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
        ('bullet_speed', 'Пуля м/с', 0, 1), ('condition_shot_dec', 'Износ ×1000', 2, 1000), ('inv_weight', 'Вес', 2, 1)]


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
        row.append(bm(w['base'].get(k), w['max'].get(k), nd, mul))
    row.append(bm(w['climb10_zoom_'], w['climb10max_zoom_'], 2))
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
        head.append('Макс. прокачка')
    for v in w['kit_variants']:
        head.append('Кит «%s»' % esc(v['kit_name']))
        if v['tree']:
            head.append('Кит, макс.')
    rows = []
    for k, lab, better, mul, nd in WP:
        row = [lab]
        any_ = False
        for v in vs:
            b = v['base'].get(k)
            row.append(fv(b * mul if b is not None else None, nd))
            any_ |= b is not None
            if v['tree']:
                m = v['max'].get(k)
                row.append(fv(m * mul if m is not None else None, nd))
        if any_:
            rows.append(row)
    row = ['≈ Подъём ствола за 10 выстрелов в прицеле, °']
    for v in vs:
        row.append(fv(v['climb10_zoom_']))
        if v['tree']:
            row.append(fv(v['climb10max_zoom_']))
    rows.append(row)
    row = ['≈ Подъём ствола за 10 выстрелов от бедра, °']
    for v in vs:
        row.append(fv(v['climb10_hip_']))
        if v['tree']:
            row.append(fv(v['climb10max_hip_']))
    rows.append(row)
    out.append(md_table(head, rows))
    out.append('')
    ar = [[esc(a['short']), '`%s`' % a['ammo'], fv(a['dmg'], 1) + (' ×%d дробин' % a['pellets'] if a['pellets'] > 1 else ''),
           fv(a['pen'], 1), fv(a['speed'], 0)] for a in w['ammo_rows']]
    out.append('Патроны (вплотную, ствол ≥ 69%):')
    out.append('')
    out.append(md_table(['Патрон', 'Секция', 'Урон за выстрел', 'Пробитие', 'Скорость пули, м/с'], ar))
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
        out = ['# %s: базовые и максимальные характеристики' % t, '',
               'Все цифры из конфигов сборки. «а → б» = без улучшений → максимум прокачки (по каждому параметру '
               'отдельно, развилки взаимоисключающие — смотри дерево в карточке). Урон/пробитие в колонке «Патроны» — '
               'урон за выстрел / пробитие (число из описания патрона), вплотную, ствол ≥ 69%. Улучшения урон не '
               'меняют. ⟨st_…⟩ — текста названия нет в наших данных. Как читать параметры — [README](README.md).', '']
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


OCOLS = [('fire_wound', 'Пули'), ('br', 'BR'), ('wound', 'Разрыв'), ('strike', 'Удар'), ('explosion', 'Взрыв'),
         ('burn', 'Ожог'), ('shock', 'Электро'), ('chemical_burn', 'Хим'), ('radiation', 'Рад'), ('telepatic', 'Пси'),
         ('artefact_count', 'Слоты'), ('carry', 'Перенос'), ('inv_weight', 'Вес'), ('power_loss', 'Выносл.')]
KIND_O = {'o_light': 'Лёгкие', 'o_medium': 'Средние', 'o_sci': 'Научные', 'o_heavy': 'Тяжёлые и экзоскелеты'}


def armor_md(items, fname, title, helmet=False):
    out = ['# %s: без улучшений → максимум прокачки' % title, '',
           'Цифры — как в инвентаре GAMMA (мод «Accurate Defense Values» + Actor Damage Balancer): '
           '«Пули» = броня кости %s × 0.8 × 100; «BR» = порог пробития (1 − hit_fraction_actor) × 100 — пуля с пробитием '
           '≤ BR не пробивает (урон −40%% и дальше броня); остальные защиты × множители ADB. «а → б» = без улучшений → '
           'лучшее значение этого параметра (развилки взаимоисключающие, см. дерево). BR прокачкой не меняется. '
           'Подробности — [README](README.md).' % ('головы' if helmet else 'корпуса'), '']
    groups = {}
    for a in items:
        groups.setdefault(KIND_O.get(a['kind'], 'Шлемы' if helmet else (a['kind'] or '?')), []).append(a)
    for gname in (['Шлемы'] if helmet else list(KIND_O.values())) + sorted(set(groups) - set(KIND_O.values()) - {'Шлемы'}):
        if gname not in groups:
            continue
        rows = []
        for a in sorted(groups[gname], key=lambda a: (-a['base']['fire_wound'], a['name'])):
            row = [esc(a['name']), '`%s`' % a['sec']]
            for k, lab in OCOLS:
                if helmet and k in ('artefact_count', 'carry', 'power_loss'):
                    continue
                row.append(bm(a['base'][k], a['max'][k], 3))
            if not helmet:
                row.append('нет' if a['helmet'] == 'false' else '')
            row.append(fv(a['cost'], 0))
            rows.append(row)
        head = ['Название', 'Секция'] + [lab for k, lab in OCOLS if not (helmet and k in ('artefact_count', 'carry', 'power_loss'))]
        if not helmet:
            head.append('Шлем')
        head.append('Цена')
        if not helmet:
            out.append('## ' + gname)
            out.append('')
        out.append(md_table(head, rows))
        out.append('')
    out.append('## Деревья улучшений')
    out.append('')
    for a in sorted(items, key=lambda a: a['name']):
        out.append('<details><summary>%s (<code>%s</code>)</summary>' % (esc(a['name']), a['sec']))
        out.append('')
        out.append(tree_md(a['tree']))
        out.append('')
        out.append('</details>')
        out.append('')
    write(fname, '\n'.join(out))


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
                    'ammo(dmg/pen)', 'climb10_zoom', 'climb10_zoom_max', 'climb10_hip', 'climb10_hip_max'] +
                   ['%s' % k for k in keys] + ['max_%s' % k for k in keys])
        for w in W:
            for v in [w] + w['kit_variants']:
                c.writerow([v['sec'], v['name'], v.get('kit') or '', v.get('base_sec') or '', w['kind'],
                            '/'.join(sorted({caliber_of(a) for a in v['ammo']})), v['hit_power'], ' '.join(v['fire_modes']),
                            v['silencer'], v['gl'], ammo_cell(v), v['climb10_zoom_'], v['climb10max_zoom_'],
                            v['climb10_hip_'], v['climb10max_hip_']] +
                           [v['base'].get(k) for k in keys] + [v['max'].get(k) for k in keys])
    for fname, items in (('outfits.csv', O), ('helmets.csv', Hm)):
        with open(os.path.join(OUT, fname), 'w', newline='', encoding='utf-8') as f:
            c = csv.writer(f)
            keys = [k for k, _ in OCOLS]
            c.writerow(['sec', 'name', 'kind', 'cost', 'helmet_avaliable'] + keys + ['max_' + k for k in keys])
            for a in items:
                c.writerow([a['sec'], a['name'], a['kind'], a['cost'], a['helmet']] + [a['base'][k] for k in keys] +
                           [a['max'][k] for k in keys])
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
    armor_md(O, 'outfits.md', 'Костюмы')
    armor_md(Hm, 'helmets.md', 'Шлемы', helmet=True)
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
