# -*- coding: utf-8 -*-
"""Виртуальная файловая система сборки (MO2) + загрузчик LTX с правилами DLTX модифицированного движка.

Повторяет движок (data: /tmp/xm/src/xrCore/Xr_ini.cpp, LocatorAPI.cpp):
- порядок файлов: ваниль Anomaly (распакованная) < anomaly/gamedata Ивана < моды MO2 (modlist.txt: верхняя строка = высший приоритет);
- #include "file" и #include "mask*.ltx" (рекурсивный список папки, маска с начала относительного пути, Xr_ini.cpp:618–660, LocatorAPI.cpp:995–1052);
- корневой файл подхватывает mod_<имя>_*.ltx из своей папки (и подпапок, если путь начинается с маски) в алфавитном порядке,
  каждый следующий мод-файл «глубже» (-200, -400 ...) и побеждает (Xr_ini.cpp:520–585, SortAndFilterSection);
- ![sec] перекрытие, @[sec] безопасное перекрытие/создание, !![sec] удаление секции, !key удаление ключа,
  >key / <key добавление/удаление элементов списка; родители перекрытия сливаются, !parent удаляет родителя;
- наследование: значения родителей по порядку (поздний побеждает), затем свои.
"""
import os, re, fnmatch

H = '/home/claude'
ANOM = H + '/anomaly_src/gamedata'
USER_ANOM = H + '/user_anom/anomaly/gamedata'
GAMMA = H + '/user_gamma/gamma'
MODLIST = GAMMA + '/profiles/G.A.M.M.A/modlist.txt'


def enabled_mods():
    """Включённые моды от низшего приоритета к высшему."""
    out = []
    for l in open(MODLIST, encoding='utf-8', errors='ignore'):
        l = l.strip().lstrip('\ufeff')
        if l.startswith('+') and not l.endswith('_separator'):
            out.append(l[1:])
    return list(reversed(out))


class VFS:
    def __init__(self):
        self.files = {}   # 'configs/items/x.ltx' -> (abs, origin)
        self.roots = [(ANOM, 'Anomaly'), (USER_ANOM, 'anomaly/gamedata')]
        for m in enabled_mods():
            gd = os.path.join(GAMMA, 'mods', m, 'gamedata')
            if os.path.isdir(gd):
                self.roots.append((gd, m))
        for root, origin in self.roots:
            for dp, dn, fn in os.walk(root):
                for f in fn:
                    a = os.path.join(dp, f)
                    rel = os.path.relpath(a, root).replace('\\', '/').lower()
                    self.files[rel] = (a, origin)
        self._sorted = sorted(self.files)

    def get(self, rel):
        return self.files.get(rel.replace('\\', '/').lower())

    def file_list(self, folder, mask):
        folder = folder.replace('\\', '/').lower().rstrip('/') + '/'
        mask = mask.replace('\\', '/').lower()
        out = []
        for r in self._sorted:
            if r.startswith(folder):
                rel = r[len(folder):]
                if pattern_match(rel, mask):
                    out.append(rel)
        return sorted(out)


def pattern_match(s, mask):
    # LocatorAPI_defs.cpp:117 — '*' совпадает с чем угодно, включая '/'
    return fnmatch.fnmatchcase(s, mask.replace('[', '[[]'))


SEC_RE = re.compile(r'^(!!|!|@)?\[([^\]]+)\]\s*(?::\s*(.*))?$')


def strip_comment(line):
    c = line.find(';')
    c2 = line.find('//')
    if c2 >= 0 and (c < 0 or c2 < c):
        c = c2
    if c >= 0:
        q1 = line.find('"')
        if q1 >= 0 and q1 < c:
            q2 = line.find('"', q1 + 1)
            if q2 > c:
                return line
        line = line[:c]
    return line


class Ini:
    def __init__(self, vfs, root_rel, log=None):
        self.vfs = vfs
        self.base = {}        # sec -> list of [key, val, depth, idx, file]
        self.over = {}
        self.base_par = {}
        self.over_par = {}
        self.modlist = {}     # sec -> list of (op,key,val,idx,file)
        self.delete = set()
        self.sec_file = {}
        self.log = log if log is not None else []
        self.loaded_files = []
        self._idx = 0
        folder, name = os.path.split(root_rel.replace('\\', '/'))
        self._load(root_rel, 0)
        stem = os.path.splitext(name)[0].lower()
        amb = [os.path.splitext(f)[0] for f in vfs.file_list(folder, stem + '_*.ltx')]
        d = -200
        for mf in vfs.file_list(folder, 'mod_' + stem + '_*.ltx'):
            if any(re.fullmatch(re.escape('mod_' + a + '_') + '.+.ltx', mf) for a in amb):
                continue
            self._load(folder + '/' + mf, d)
            d -= 200
        self.data = {}
        self._resolve()

    def _merge_par(self, base, over, incl_removers):
        for p in over:
            rem = p.startswith('!')
            stale = p[1:] if rem else '!' + p
            base[:] = [x for x in base if x != stale]
            if incl_removers or not rem:
                base.append(p)

    def _load(self, rel, depth):
        f = self.vfs.get(rel)
        if not f:
            self.log.append('нет файла: ' + rel)
            return
        path, origin = f
        self.loaded_files.append((rel, origin, depth))
        folder = os.path.dirname(rel.replace('\\', '/'))
        lines = open(path, encoding='cp1251', errors='ignore').read().splitlines()
        cur = None  # (kind, name)
        i = 0
        while i < len(lines):
            raw = lines[i].strip()
            i += 1
            line = strip_comment(raw).strip()
            if not line:
                continue
            if line.startswith('#') and '#include' in line:
                m = re.search(r'"([^"]+)"', line)
                if not m:
                    continue
                inc = m.group(1).replace('\\', '/')
                full = os.path.normpath(os.path.join(folder, inc)).replace('\\', '/')
                if '*.ltx' in inc:
                    d2, mask = os.path.split(full)
                    for f2 in self.vfs.file_list(d2, os.path.basename(inc)):
                        self._load(d2 + '/' + f2, depth + 1)
                else:
                    self._load(full, depth + 1)
                continue
            m = SEC_RE.match(line)
            if m:
                pref, name, par = m.group(1), m.group(2).strip().lower(), m.group(3)
                if pref == '!!':
                    self.delete.add(name)
                    cur = None
                    continue
                pars = [p.strip().lower() for p in (par or '').split(',') if p.strip()]
                if pref in ('!', '@'):
                    if pref == '@' and name not in self.base:
                        self._mark_create = getattr(self, '_mark_create', set())
                        self._mark_create.add((name, rel))
                    self.over.setdefault(name, [])
                    if pars:
                        self._merge_par(self.over_par.setdefault(name, []), pars, True)
                    cur = ('o', name)
                else:
                    if name in self.base:
                        self.log.append('ДУБЛЬ секции [%s] в %s (движок падает), первая: %s' % (name, rel, self.sec_file.get(name)))
                    self.base.setdefault(name, [])
                    self.sec_file[name] = rel
                    if pars:
                        self._merge_par(self.base_par.setdefault(name, []), pars, True)
                    cur = ('b', name)
                continue
            if cur is None:
                continue
            dele = line.startswith('!')
            body = line[1:] if dele else line
            if '=' in body:
                k, v = body.split('=', 1)
                k = k.strip()
                v = v.strip()
                while v.count('"') % 2 == 1 and i < len(lines):
                    v += '\r\n' + lines[i]
                    i += 1
                if len(v) >= 2 and v[0] == '"' and v[-1] == '"' and v.count('"') == 2:
                    v = v[1:-1]
            else:
                k, v = body.strip(), None
            if not k:
                continue
            if dele:
                v = '\0DEL'
            self._idx += 1
            if k[0] in '<>':
                self.modlist.setdefault(cur[1], []).append((k[0], k[1:], v, self._idx, rel))
                continue
            (self.base if cur[0] == 'b' else self.over)[cur[1]].append([k, v, depth, self._idx, rel])
        for name, r in getattr(self, '_mark_create', set()):
            if name not in self.base:
                self.base[name] = []
                self.sec_file[name] = r
        self._mark_create = set()

    @staticmethod
    def _filter(items):
        best = {}
        for k, v, d, idx, f in items:
            b = best.get(k)
            if b is None or d < b[2] or (d == b[2] and idx > b[3]):
                best[k] = (k, v, d, idx, f)
        return best

    def _resolve(self):
        B = {s: self._filter(v) for s, v in self.base.items()}
        O = {s: self._filter(v) for s, v in self.over.items()}
        cache = {}
        self.origin = {}

        def ev(s, stack=()):
            if s in cache:
                return cache[s]
            if s in stack:
                self.log.append('цикл наследования: ' + ' > '.join(stack + (s,)))
                return {}
            bp = list(self.base_par.get(s, []))
            if s in self.over_par:
                self._merge_par(bp, self.over_par[s], False)
            res = {}
            org = {}
            deleted = set()
            for p in bp:
                if p.startswith('!'):
                    continue
                if p not in B:
                    self.log.append('[%s] наследует несуществующую [%s]' % (s, p))
                pv = ev(p, stack + (s,))
                res.update(pv)
                org.update(self.origin.get(p, {}))
            own = {k: (v[1], v[4]) for k, v in B.get(s, {}).items()}
            for k, v in O.get(s, {}).items():
                if v[1] == '\0DEL':
                    own.pop(k, None)
                    deleted.add(k)
                else:
                    own[k] = (v[1], v[4])
            for k, (v, f) in own.items():
                if v == '\0DEL':
                    continue
                res[k] = v
                org[k] = f
            for op, k, v, idx, f in sorted(self.modlist.get(s, []), key=lambda x: (x[1], x[3])):
                if v is None:
                    continue
                if k not in res and k in deleted:
                    continue
                items = [x.strip() for x in (res.get(k) or '').split(',') if x.strip()]
                add = [x.strip() for x in v.split(',') if x.strip()]
                if op == '>':
                    items += add
                else:
                    items = [x for x in items if x not in add]
                res[k] = ','.join(items)
                org[k] = f
                if not items:
                    res.pop(k)
            cache[s] = res
            self.origin[s] = org
            return res

        for s in list(B):
            ev(s)
        for s in self.delete:
            cache.pop(s, None)
        for s in O:
            if s not in B:
                self.log.append('перекрытие несуществующей секции [%s]' % s)
        self.data = cache
        self.parents = {}
        for s in B:
            bp = list(self.base_par.get(s, []))
            if s in self.over_par:
                self._merge_par(bp, self.over_par[s], False)
            self.parents[s] = [p for p in bp if not p.startswith('!')]

    # удобные чтения
    def has(self, s):
        return s in self.data

    def sec(self, s):
        return self.data.get(s, {})

    def get(self, s, k, d=None):
        v = self.data.get(s, {}).get(k)
        return d if v is None else v

    def f(self, s, k, d=None):
        return to_f(self.get(s, k), d)

    def lst(self, s, k):
        return [x.strip() for x in (self.get(s, k) or '').split(',') if x.strip()]

    def src(self, s, k=None):
        if k:
            return self.origin.get(s, {}).get(k)
        return self.sec_file.get(s)


def to_f(v, d=None):
    if v is None:
        return d
    try:
        return float(str(v).split(',')[0].strip().rstrip('f'))
    except ValueError:
        return d


def load_texts(lang='rus'):
    """Строки игры: id -> текст. Тексты есть только в репозитории GAMMA (gamma_repo), моды Ивана без текстов.
    Приоритет — порядок modlist; ваниль Anomaly в данных отсутствует."""
    import glob
    base = H + '/gamma_repo/G.A.M.M.A'
    order = {m: i for i, m in enumerate(enabled_mods())}
    dirs = []
    for d in glob.glob(base + '/modpack_addons/*'):
        dirs.append((order.get(os.path.basename(d), -1), d))
    dirs.append((10 ** 6, base + '/modpack_patches'))
    dirs.sort()
    T = {}
    for _, d in dirs:
        for p in sorted(glob.glob(d + '/gamedata/configs/text/%s/*.xml' % lang)):
            b = open(p, 'rb').read()
            enc = 'utf-8' if re.search(rb'encoding="utf-?8"', b[:200], re.I) else 'cp1251'
            s = b.decode(enc, 'replace')
            for i, v in re.findall(r'<string\s+id="([^"]+)"\s*>\s*<text>(.*?)</text>', s, re.S):
                v = re.sub(r'\s+', ' ', v).strip()
                bad = '\ufffd' in v or '\u043f\u0457\u0405' in v
                if bad and i in T:
                    continue
                T[i] = v
    return T
