#!/usr/bin/env python3
# ltxdb.py — загрузка LTX «как движок»: корневой файл, #include (с масками), DLTX-патчи mod_<имя>_*.ltx,
# наследование секций. Работает по «виду победителей» /tmp/win/gamedata (строит tools/scripts/mkwin.py).
#
# Использование из кода:
#   import ltxdb; db = ltxdb.load('configs/system.ltx'); db.get('wpn_ak74')  -> dict ключ->значение (с наследованием)
#   db.items('stalker_novice_primary') -> список (ключ, значение, файл) в порядке движка (для секций-списков)
# Из консоли:  python3 -I ltxdb.py configs/system.ltx wpn_ak74 [ключ]
#
# Правила DLTX сверены с xrCore/Xr_ini.cpp (xray-monolith): патчи берутся из папки корневого файла по маске
# mod_<корень>_*.ltx, кроме тех, что подходят под более длинное имя другого файла <корень>_*.ltx (стр. 560-585);
# ![секция] правит существующую, @[секция] правит или создаёт, !ключ удаляет ключ, !![секция] удаляет секцию.
import os, re, sys, glob, fnmatch

WIN = '/tmp/win/gamedata'
SEC = re.compile(r'^\s*(!!|[!@])?\[([^\]]+)\]\s*(?::\s*(.*))?$')


def _read(path):
    b = open(path, 'rb').read()
    return b.decode('cp1251', errors='replace').replace('\r', '').split('\n')


def _strip(line):
    # комментарий после ';' (вне кавычек) и '//' в начале
    out = []; q = False
    for ch in line:
        if ch == '"': q = not q
        if ch == ';' and not q: break
        out.append(ch)
    return ''.join(out).rstrip()


class DB:
    def __init__(self):
        self.base = {}      # имя -> {'parents':[], 'items':[(k,v,file)], 'file':f}
        self.order = []
        self.ovr = []       # (имя, флаг, parents, items, file)
        self.deleted = set()
        self.files = []
        self._cache = {}

    # --- разбор одного файла (с включениями) ---
    def _parse(self, rel, is_mod, depth=0):
        path = os.path.join(WIN, rel)
        if not os.path.exists(path) or depth > 30:
            return
        self.files.append(rel)
        cur = None
        for raw in _read(path):
            line = _strip(raw)
            s = line.strip()
            if not s: continue
            if s.startswith('#include'):
                m = re.search(r'"([^"]+)"', s)
                if not m: continue
                inc = m.group(1).replace('\\', '/').lower()
                d = os.path.dirname(rel)
                target = os.path.normpath(os.path.join(d, inc)).replace('\\', '/')
                if '*' in target:
                    dd = os.path.dirname(target); pat = os.path.basename(target)
                    full = os.path.join(WIN, dd)
                    names = sorted(n for n in (os.listdir(full) if os.path.isdir(full) else []) if fnmatch.fnmatch(n, pat))
                    for n in names: self._parse(dd + '/' + n, is_mod, depth + 1)
                else:
                    self._parse(target, is_mod, depth + 1)
                cur = None if False else cur
                continue
            m = SEC.match(s)
            if m:
                flag, name, par = m.group(1) or '', m.group(2).strip(), m.group(3)
                parents = [p.strip() for p in (par or '').split(',') if p.strip()]
                if flag == '!!':
                    self.ovr.append((name, '!!', [], [], rel)); cur = None; continue
                if flag in ('!', '@'):
                    cur = {'parents': parents, 'items': [], 'file': rel}
                    self.ovr.append((name, flag, parents, cur['items'], rel))
                else:
                    cur = {'parents': parents, 'items': [], 'file': rel}
                    if name not in self.base: self.order.append(name)
                    self.base[name] = cur
                continue
            if cur is None: continue
            if '=' in s:
                k, v = s.split('=', 1); k = k.strip(); v = v.strip()
            else:
                k, v = s, None
            cur['items'].append((k, v, rel))

    def _apply(self):
        for name, flag, parents, items, rel in self.ovr:
            if flag == '!!':
                self.base.pop(name, None); self.deleted.add(name); continue
            if name not in self.base:
                if flag == '!':
                    # движок: правка несуществующей секции создаёт её (с предупреждением) — оставляем как есть
                    pass
                self.base[name] = {'parents': [], 'items': [], 'file': rel}; self.order.append(name)
            b = self.base[name]
            for p in parents:
                if p.startswith('!'):
                    b['parents'] = [x for x in b['parents'] if x != p[1:]]
                elif p not in b['parents']:
                    b['parents'].append(p)
            for k, v, f in items:
                if k.startswith('!'):
                    kk = k[1:].strip(); b['items'] = [it for it in b['items'] if it[0] != kk]; continue
                if k[:1] in '<>' and v is not None:
                    kk = k[1:].strip(); add = k[0] == '>'
                    old = [it for it in b['items'] if it[0] == kk]
                    cur = [x.strip() for x in (old[-1][1] or '').split(',') if x.strip()] if old else None
                    if cur is None: cur = [x.strip() for x in (self.get(name).get(kk) or '').split(',') if x.strip()]; self._cache.clear()
                    for x in [x.strip() for x in v.split(',') if x.strip()]:
                        if add and x not in cur: cur.append(x)
                        if not add and x in cur: cur.remove(x)
                    b['items'] = [it for it in b['items'] if it[0] != kk] + [(kk, ', '.join(cur), f)]
                    continue
                for i, it in enumerate(b['items']):
                    if it[0] == k:
                        b['items'][i] = (k, v, f); break
                else:
                    b['items'].append((k, v, f))

    # --- доступ ---
    def exists(self, name): return name in self.base

    def items(self, name, _d=0):
        """Все строки секции с наследованием: [(ключ, значение, файл)]; потомок перекрывает родителя."""
        if name in self._cache: return self._cache[name]
        if name not in self.base or _d > 20: return []
        b = self.base[name]; res = []; idx = {}
        for p in b['parents']:
            for it in self.items(p, _d + 1):
                if it[0] in idx: res[idx[it[0]]] = it
                else: idx[it[0]] = len(res); res.append(it)
        for it in b['items']:
            if it[0] in idx: res[idx[it[0]]] = it
            else: idx[it[0]] = len(res); res.append(it)
        self._cache[name] = res
        return res

    def get(self, name): return {k: v for k, v, f in self.items(name)}

    def src(self, name, key):
        for k, v, f in self.items(name):
            if k == key: return f
        return None

    def own(self, name): return self.base.get(name)


def load(root):
    root = root.lower().replace('\\', '/')
    db = DB()
    db._parse(root, False)
    d = os.path.dirname(root); stem = os.path.basename(root)[:-4]
    full = os.path.join(WIN, d)
    names = sorted(os.listdir(full)) if os.path.isdir(full) else []
    amb = [n[:-4] for n in names if fnmatch.fnmatch(n, stem + '_*.ltx')]
    mods = [n for n in names if fnmatch.fnmatch(n, 'mod_' + stem + '_*.ltx')]
    db.modfiles = []
    for n in mods:
        if any(re.fullmatch('mod_' + re.escape(a) + '_.+.ltx', n) for a in amb): continue
        db.modfiles.append(d + '/' + n)
        db._parse(d + '/' + n, True)
    db._apply()
    return db


if __name__ == '__main__':
    db = load(sys.argv[1])
    if len(sys.argv) == 2:
        print(len(db.base), 'секций;', len(db.files), 'файлов;', len(db.modfiles), 'DLTX-патчей')
    else:
        key = sys.argv[3] if len(sys.argv) > 3 else None
        for k, v, f in db.items(sys.argv[2]):
            if key is None or k == key: print(f'{k} = {v}    ; {f}')
