#!/usr/bin/env python3
# npc_gear.py — снаряжение NPC по фракции и рангу «как в сборке Ивана».
# Источники (все — победители по порядку модов, через вид /tmp/win, см. mkwin.py):
#   профили:  configs/gameplay/character_desc_general*.xml + gameplay/profiles/character_desc_<фракция>_<тир>.xml
#   оружие:   configs/items/settings/npc_loadouts/npc_loadouts.ltx (+ #include + DLTX mod_npc_loadouts_*.ltx), скрипт xrs_rnd_npc_loadout.script
#   броня:    визуал -> creatures/grok_bo_models_capture.ltx -> models/capture/*.ltx [bone_protection] -> creatures/grok_bo_bone_profiles.ltx -> creatures/damages.ltx
# Запуск: python3 -I npc_gear.py [--json /путь/out.json]   (после bootstrap.sh и mkwin.py)
import os, re, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ltxdb

WIN = '/tmp/win/gamedata'
RANKS = [('novice', 0, 3999), ('trainee', 4000, 5999), ('experienced', 6000, 9999), ('professional', 10000, 15999),
         ('veteran', 16000, 23999), ('expert', 24000, 34999), ('master', 35000, 49999), ('legend', 50000, 10**9)]
FACTIONS = ['stalker', 'bandit', 'csky', 'army', 'dolg', 'freedom', 'killer', 'ecolog', 'monolith', 'renegade', 'greh', 'isg', 'zombied']


def rank_name(v):
    for n, lo, hi in RANKS:
        if lo <= v <= hi: return n


def rd(rel):
    p = os.path.join(WIN, rel.lower())
    return open(p, 'rb').read().decode('cp1251', errors='replace').replace('\r', '') if os.path.exists(p) else None


def expand(rel, depth=0, missing=None):
    if '*' in rel:      # маска в #include (XML движок раскрывает так же, как LTX)
        import fnmatch
        d = os.path.dirname(rel); full = os.path.join(WIN, d.lower())
        names = sorted(n for n in (os.listdir(full) if os.path.isdir(full) else []) if fnmatch.fnmatch(n, os.path.basename(rel).lower()))
        return '\n'.join(expand(d + '/' + n, depth + 1, missing) for n in names)
    t = rd(rel)
    if t is None:
        if missing is not None: missing.add(rel)
        return ''
    out = []
    for line in t.split('\n'):
        if line.lstrip().startswith(';'): continue
        m = re.match(r'\s*#include\s+"([^"]+)"', line)
        if m and depth < 8:
            out.append(expand('configs/' + m.group(1).replace('\\', '/'), depth + 1, missing))
        else:
            out.append(line)
    return '\n'.join(out)


def profiles():
    """specific_character блоки с классом sim_default_*: класс -> {'rank':(min,max), 'money':(min,max), 'comm':.., 'visuals':[..]}"""
    missing = set()
    txt = expand('configs/gameplay/character_desc_general.xml', missing=missing)
    res = {}
    for m in re.finditer(r'<specific_character\s+id="([^"]+)"[^>]*>(.*?)</specific_character>', txt, re.S):
        cid, body = m.group(1), m.group(2)
        cls = re.search(r'<class>([^<]+)</class>', body)
        if not cls: continue
        cls = cls.group(1).strip()
        r = re.search(r'<rank\s+min="(-?\d+)"\s+max="(-?\d+)"', body)
        r1 = re.search(r'<rank>(-?\d+)</rank>', body)
        mo = re.search(r'<money\s+min="(\d+)"\s+max="(\d+)"', body)
        vis = re.search(r'<visual>([^<]+)</visual>', body)
        com = re.search(r'<community>([^<]+)</community>', body)
        d = res.setdefault(cls, {'rank': None, 'money': None, 'comm': None, 'visuals': [], 'no_random': 0})
        if 'no_random' in m.group(0)[:200]: d['no_random'] += 1
        if r: d['rank'] = (int(r.group(1)), int(r.group(2)))
        elif r1: d['rank'] = (int(r1.group(1)), int(r1.group(1)))
        if mo: d['money'] = (int(mo.group(1)), int(mo.group(2)))
        if com: d['comm'] = com.group(1).strip()
        if vis: d['visuals'].append(vis.group(1).strip().lower())
    return res, missing


class Armor:
    def __init__(self):
        self.cap = ltxdb.load('configs/creatures/grok_bo_models_capture.ltx')
        self.prof = ltxdb.load('configs/creatures/grok_bo_bone_profiles.ltx')
        self.dmg = ltxdb.load('configs/creatures/damages.ltx')
        self.capl = {k.lower(): k for k in self.cap.base}

    def of(self, visual):
        """-> (секция защиты, броня корпуса, броня головы, hit_fraction, ap_scale) как их читает grok_bo.script:736-786"""
        key = self.capl.get(visual.lower())
        fallback = False
        if not key:
            key = self.capl.get('actors\\stalker_bandit\\stalker_bandit_berill_nohelm_1'); fallback = True  # grok_bo.script:739-743
        mp = self.cap.get(key).get('model_path')
        t = rd('configs/' + mp.replace('\\', '/'))
        sect = None
        if t:
            m = re.search(r'bones_protection_sect\s*=\s*(\S+)', t)
            sect = m.group(1) if m else None
        p = self.prof.get(sect) if sect else {}
        def val(name, bone):
            s = self.dmg.get(name).get(bone) if name else None
            return float(s.split(',')[1]) if s else None
        return {'sect': sect, 'body': val(p.get('bone_profile'), 'bip01_spine'), 'head': val(p.get('head_profile'), 'bip01_head'),
                'hf': float(p.get('hit_fraction_npc', 'nan')), 'ap_scale': float(p.get('ap_scale', 'nan')), 'fallback': fallback}


CAL_WP = ('5.45x39', '7.62x39', '7.62x54', '9x18', '9x39', '7.62x25', '12.7x55', '9x21', '23x75')
CAL_NATO = ('5.56x45', '7.62x51', '11.43x23', '5.7x28', '357', 'magnum_300', '338', '50_bmg', '4.6x30', '.45', '7.92x33', '300')


class Loadouts:
    def __init__(self):
        self.db = ltxdb.load('configs/items/settings/npc_loadouts/npc_loadouts.ltx')
        self.sys = ltxdb.load('configs/system.ltx')
        s = self.db.get('settings')
        self.def_scope = [float(x) for x in s['default_scope_chance'].split(',')]
        self.def_gl = [float(x) for x in s['default_gl_chance'].split(',')]
        self.def_sil = [float(x) for x in s['default_sil_chance'].split(',')]
        self.scope_bl = set(k for k, v, f in self.db.items('scope_blacklist'))
        self.wscope_bl = {k: set(x.strip() for x in (v or '').split(',')) for k, v, f in self.db.items('weapon_scope_blacklist')}

    def loadout_section(self, comm, rank):
        s = comm + '_' + rank
        if not self.db.exists(s): s = comm
        if not self.db.exists(s): s = 'default'
        return s

    def wmeta(self, sec):
        k = self.sys.get(sec)
        ammo = [a.strip() for a in (k.get('ammo_class') or '').split(',') if a.strip()]
        cal = re.sub(r'^ammo_', '', ammo[0]) if ammo else '?'
        cal = re.match(r'[\d.]+x\d+|[a-z_]*\d+[a-z_]*', cal).group(0) if re.match(r'[\d.]+x\d+|[a-z_]*\d+[a-z_]*', cal) else cal
        def st(n):
            try: return int(float((k.get(n) or '0').split(',')[0]))
            except: return 0
        scopes = [x.strip() for x in (k.get('scopes') or '').split(',') if x.strip()]
        return {'kind': (k.get('kind') or '?').replace('w_', ''), 'ammo': ammo, 'cal': cal, 'scope_status': st('scope_status'),
                'gl_status': st('grenade_launcher_status'), 'sil_status': st('silencer_status'), 'scopes': scopes,
                'cost': float(k.get('cost') or 0), 'exists': self.sys.exists(sec)}

    def entries(self, slot):
        """строки слота как их читает xrs_rnd_npc_loadout.script:109-132: (секция, обвес, тип патрона, вес, шанс прицела, ГП, глушителя)"""
        out = []
        for k, v, f in self.db.items(slot):
            t = k.split(':')
            sec = t[0].strip()
            if not self.sys.exists(sec): continue            # :115 — нет секции в system.ltx -> строка пропускается с ошибкой в лог
            def num(i, d=None):
                try: return float(t[i])
                except Exception: return d
            out.append({'sec': sec, 'att': (t[1].strip() if len(t) > 1 and t[1].strip() else '0'), 'ammo': (t[2].strip() if len(t) > 2 and t[2].strip() else '0'),
                        'w': int(num(3, 10)), 'scope': num(4), 'gl': num(5), 'sil': num(6), 'file': f})
        return out

    def slot_stats(self, slot, diff=1):
        """доли по весам + вероятности обвесов (diff — индекс сложности экономики 1..4 для default_*_chance)"""
        E = self.entries(slot); tot = sum(e['w'] for e in E)
        if not tot: return None
        kinds = collections.Counter(); cals = collections.Counter(); weps = collections.Counter(); bloc = collections.Counter()
        p_scope = p_gl = p_sil = 0.0; cost = 0.0; ap = collections.Counter()
        for e in E:
            m = self.wmeta(e['sec']); p = e['w'] / tot
            kinds[m['kind']] += p; cals[m['cal']] += p; weps[e['sec']] += p; cost += p * m['cost']
            b = 'ОВД' if m['cal'].startswith(CAL_WP) else 'НАТО' if m['cal'].startswith(CAL_NATO) else '9x19' if m['cal'].startswith('9x19') else 'дробь' if m['kind']=='shotgun' else 'прочее:'+m['cal']
            bloc[b] += p
            # обвесы: xrs_rnd_npc_loadout.script:208-257
            can_scope = m['scope_status'] == 2 or bool(m['scopes'])
            can_gl = m['gl_status'] == 2; can_sil = m['sil_status'] == 2
            if e['att'] == 'r':
                # случайный выбор из допустимых комбинаций (:295-327): каждый флаг в половине комбинаций
                f_scope = 0.5 if can_scope else 0; f_gl = 0.5 if can_gl else 0; f_sil = 0.5 if can_sil else 0
            else:
                a = int(float(e['att'])); f_scope = 1 if a & 1 else 0; f_gl = 1 if a & 2 else 0; f_sil = 1 if a & 4 else 0
            sc = (e['scope'] if e['scope'] is not None else self.def_scope[diff - 1]) / 100
            gl = (e['gl'] if e['gl'] is not None else self.def_gl[diff - 1]) / 100
            sl = (e['sil'] if e['sil'] is not None else self.def_sil[diff - 1]) / 100
            # прицел остаётся только если scope_status==2 (съёмный) ИЛИ есть вариант секции <оружие>_<прицел> (:216-249)
            scope_ok = 0
            if f_scope and sc > 0:
                ok_var = [s for s in m['scopes'] if s not in self.scope_bl and s not in self.wscope_bl.get(e['sec'], ()) and self.sys.exists(e['sec'] + '_' + s)]
                scope_ok = 1 if (m['scope_status'] == 2 or ok_var) else 0
            p_scope += p * f_scope * sc * scope_ok
            p_gl += p * f_gl * gl * (1 if can_gl else 0)
            p_sil += p * f_sil * sl * (1 if can_sil else 0)
            # тип патрона: индекс в ammo_class (:261-271); 'r' — случайный
            if m['ammo']:
                if e['ammo'] == 'r':
                    for a in m['ammo']: ap[a] += p / len(m['ammo'])
                else:
                    i = int(float(e['ammo'])); a = m['ammo'][i] if i < len(m['ammo']) else m['ammo'][0]
                    ap[a] += p
        return {'n': len(E), 'kinds': dict(kinds), 'cals': dict(cals), 'bloc': dict(bloc), 'top': weps.most_common(6), 'cost': cost,
                'p_scope': p_scope, 'p_gl': p_gl, 'p_sil': p_sil, 'ammo': dict(ap)}


def main():
    P, missing = profiles()
    A = Armor(); L = Loadouts()
    out = {'profiles': {}, 'loadouts': {}, 'missing_includes': sorted(missing)}
    for cls in sorted(P):
        m = re.match(r'sim_default_(\w+?)_(\d+|special)$', cls)
        if not m: continue
        d = P[cls]; arm = collections.Counter(); heads = collections.Counter(); fb = 0
        for v in d['visuals']:
            a = A.of(v); arm[(a['sect'], a['body'])] += 1; heads[a['head']] += 1; fb += a['fallback']
        n = len(d['visuals']) or 1
        bodies = collections.Counter()
        for (s, b), c in arm.items(): bodies[b] += c
        out['profiles'][cls] = {'comm': d['comm'], 'rank': d['rank'], 'money': d['money'], 'n_visuals': len(d['visuals']),
                                'armor_body': {str(k): round(c / n, 3) for k, c in sorted(bodies.items(), key=lambda x: (x[0] is None, x[0]))},
                                'armor_sect': {str(k[0]): c for k, c in arm.most_common()},
                                'armor_mean': round(sum((b or 0) * c for b, c in bodies.items()) / n, 3),
                                'head_mean': round(sum((h or 0) * c for h, c in heads.items()) / n, 3), 'fallback': fb}
    for f in FACTIONS:
        for rn, lo, hi in RANKS:
            sec = L.loadout_section(f, rn); ld = L.db.get(sec)
            row = {'section': sec}
            for slot in ('primary', 'secondary', 'extra'):
                s = ld.get(slot)
                row[slot] = L.slot_stats(s) if s and L.db.exists(s) else None
                row[slot + '_sect'] = s
            out['loadouts'][f + '_' + rn] = row
    if '--json' in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), ensure_ascii=False, indent=1)
    # краткая печать
    print('НЕ НАЙДЕНЫ включаемые файлы:', len(missing))
    for cls, d in out['profiles'].items():
        print(f"{cls:28s} ранг {d['rank']} деньги {d['money']} визуалов {d['n_visuals']:3d} броня(ср) {d['armor_mean']:.2f} распределение {d['armor_body']}")
    for k, r in out['loadouts'].items():
        p = r['primary']
        if not p: print(k, r['section'], 'нет primary'); continue
        kinds = ' '.join(f"{a}:{round(100*b)}" for a, b in sorted(p['kinds'].items(), key=lambda x: -x[1]))
        bl = ' '.join(f"{a}:{round(100*b)}" for a, b in sorted(p['bloc'].items(), key=lambda x: -x[1]))
        print(f"{k:24s} [{r['section']}] n={p['n']:2d} | {kinds} | {bl} | прицел {100*p['p_scope']:.1f}% ГП {100*p['p_gl']:.1f}% глуш {100*p['p_sil']:.1f}% | цена ср {p['cost']:.0f}")


if __name__ == '__main__':
    main()
