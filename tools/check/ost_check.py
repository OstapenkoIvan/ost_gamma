#!/usr/bin/env python3
"""Проверка Ost-модов «как их увидит игра». Аргументы: пути к zip."""
import sys, zipfile, re, os, xml.dom.minidom, subprocess, glob
GAMMA_MODS = '/home/claude/user_gamma/gamma/mods'
ENABLED = [l.rstrip('\n') for l in open('/tmp/enabled.txt', encoding='utf-8')]
AXR = '/home/claude/gamma_repo/G.A.M.M.A/modpack_patches/gamedata/scripts/axr_main.script'
BASE_SCRIPTS = '/home/claude/user_anom/anomaly/gamedata/scripts'

# известные колбэки: intercepts в axr_main + callback_add/AddScriptCallback где угодно
known = set()
s = open(AXR, encoding='cp1251', errors='replace').read()
m = re.search(r'local intercepts = \{(.*?)\n\}', s, re.S)
known |= set(re.findall(r'\[?"?([A-Za-z_][A-Za-z0-9_]*)"?\]?\s*=\s*\{\}', m.group(1)))
for f in glob.glob(GAMMA_MODS + '/*/gamedata/scripts/*.script') + glob.glob(BASE_SCRIPTS + '/*.script'):
    try: t = open(f, encoding='cp1251', errors='replace').read()
    except: continue
    known |= set(re.findall(r'(?:AddScriptCallback|callback_add)\s*\(\s*"([^"]+)"', t))

# скрипты и строки других модов
other_scripts = {}
other_strings = {}
for m_ in ENABLED:
    if m_.lower().startswith('ost'): continue
    for f in glob.glob(f'{GAMMA_MODS}/{glob.escape(m_)}/gamedata/scripts/*.script'):
        other_scripts.setdefault(os.path.basename(f), m_)
    for f in glob.glob(f'{GAMMA_MODS}/{glob.escape(m_)}/gamedata/configs/text/*/*.xml'):
        try: t = open(f, encoding='cp1251', errors='replace').read()
        except: continue
        for sid in re.findall(r'<string id="([^"]+)"', t): other_strings.setdefault(sid, m_)
for f in glob.glob(BASE_SCRIPTS + '/*.script'): other_scripts.setdefault(os.path.basename(f), 'Anomaly base')

# файлы частиц .pe: проверка так, как их читает движок (tools/scripts/pe_tool.py, схема из исходника модовых экзе)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import pe_tool, tempfile
PE_SCHEMA = pe_tool.schema(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'pe_schema.json'))

def lua_ok(code, name):
    p = subprocess.run(['python3', '-c', 'import sys\nfrom lupa import luajit21 as lj\nL=lj.LuaRuntime()\nchk=L.eval("function(c,n) local f,e=loadstring(c,n) if f then return \'OK\' end return e end")\nprint(chk(sys.stdin.read(),"@"+sys.argv[1]))', name], input=code, capture_output=True, text=True)
    return p.stdout.strip()

def check(zpath):
    errs, warns = [], []
    z = zipfile.ZipFile(zpath)
    names = z.namelist()
    texts = {}
    for n in names:
        if re.search(r'configs/text/(rus|eng)/.*\.xml$', n):
            raw = z.read(n)
            lang = n.split('/')[-2]
            try:
                dec = raw.decode('cp1251')
            except Exception as e:
                errs.append(f'{n}: не cp1251'); continue
            if 'windows-1251' not in dec.split('\n')[0]: errs.append(f'{n}: нет encoding windows-1251 в заголовке')
            try: xml.dom.minidom.parseString(raw)
            except Exception as e: errs.append(f'{n}: XML не парсится: {e}')
            ids = re.findall(r'<string id="([^"]+)"', dec)
            dup = {i for i in ids if ids.count(i) > 1}
            if dup: errs.append(f'{n}: дубли id {sorted(dup)[:5]}')
            texts.setdefault(lang, set()).update(ids)
            for i in ids:
                if i in other_strings: warns.append(f'строка {i} уже есть в моде «{other_strings[i]}» — перекроет или будет перекрыта')
    if set(texts) != {'rus', 'eng'} and texts: warns.append(f'тексты только для {sorted(texts)}')
    allt = set.intersection(*texts.values()) if texts else set()
    for lang, ids in texts.items():
        miss = (set.union(*texts.values()) - ids)
        if miss: errs.append(f'{lang}: нет строк {sorted(miss)[:8]}')
    for n in names:
        if not n.endswith('.script'): continue
        base = os.path.basename(n)
        code = z.read(n).decode('utf-8', errors='replace')
        r = lua_ok(code, base)
        if r != 'OK': errs.append(f'{base}: не компилируется: {r}')
        if base in other_scripts and not code.lstrip().startswith('--') and 'OST' not in code[:400].upper():
            warns.append(f'{base} перекрывает файл из «{other_scripts[base]}» (проверить, что намеренно)')
        elif base in other_scripts:
            warns.append(f'{base} перекрывает файл из «{other_scripts[base]}» (намеренная замена?)')
        has_mcm = re.search(r'function\s+on_mcm_load\s*\(', code)
        if has_mcm and not base.endswith('mcm.script'):
            errs.append(f'{base}: есть on_mcm_load, но имя не кончается на mcm.script — MCM его не увидит')
        if has_mcm:
            mid = re.search(r'id\s*=\s*"([^"]+)"\s*,\s*sh\s*=', code) or re.search(r'return\s*\{\s*id\s*=\s*([A-Za-z_"][^,]*)', code)
            mcm_id = None
            if mid:
                v = mid.group(1).strip('"')
                if not re.match(r'^[a-z0-9_]+$', v):
                    mv = re.search(r'local\s+' + re.escape(v) + r'\s*=\s*"([^"]+)"', code)
                    v = mv.group(1) if mv else None
                mcm_id = v
            if not mcm_id: warns.append(f'{base}: не удалось определить id MCM')
            else:
                need = {f'ui_mcm_menu_{mcm_id}'}
                body = code[has_mcm.start():]
                body = body[:body.find('\nend')]
                for o in re.finditer(r'\{\s*id\s*=\s*"([^"]+)"\s*,\s*type\s*=\s*("?[a-z_.]+"?|ui_mcm[^,]*)(.*?)\}', body, re.S):
                    oid, typ, rest = o.group(1), o.group(2).strip('"'), o.group(3)
                    if typ in ('line',): continue
                    if typ == 'slide':
                        tm = re.search(r'text\s*=\s*"([^"]+)"', rest)
                        if tm: need.add(tm.group(1))
                        continue
                    if 'hint' in rest: continue
                    need.add(f'ui_mcm_{mcm_id}_{oid}')
                for t_ in re.findall(r'ui_mcm_lst_[A-Za-z0-9_]+|"(' + re.escape(mcm_id) + r'_[a-z0-9_]+)"', body):
                    pass
                miss = sorted(n_ for n_ in need if n_ not in allt)
                if miss: errs.append(f'{base}: нет подписей MCM {miss}')
                for fn in re.findall(r'functor(?:_ui)?\s*=\s*\{\s*([A-Za-z_][A-Za-z0-9_.]*)', body):
                    if not re.search(r'^function\s+' + re.escape(fn) + r'\s*\(', code, re.M):
                        errs.append(f'{base}: functor {fn} не глобальная функция модуля — MCM не вызовет')
        for k in set(re.findall(r'translate_string\(\s*"([^"]+)"', code)):
            if k not in allt and k not in other_strings: errs.append(f'{base}: translate_string("{k}") — нет строки')
        for cb in set(re.findall(r'RegisterScriptCallback\(\s*"([^"]+)"', code)):
            if cb not in known: errs.append(f'{base}: колбэк "{cb}" не существует в axr_main/модах')
        bad = []
        for i, line in enumerate(code.split('\n'), 1):
            c = line.split('--')[0]
            if re.search(r'"[^"]*[А-Яа-яЁё][^"]*"', c): bad.append(i)
        # строки внутри блочного комментария пропускаем грубо
        blk = [(m.start(), m.end()) for m in re.finditer(r'--\[\[.*?\]\]', code, re.S)]
        def inblk(ln):
            pos = sum(len(l) + 1 for l in code.split('\n')[:ln-1])
            return any(a <= pos <= b for a, b in blk)
        bad = [b for b in bad if not inblk(b)]
        if bad: warns.append(f'{base}: кириллица в строках кода, строки {bad[:6]}')
        for uix in re.findall(r'"([a-z0-9_]+\.xml)"', code):
            if not any(n_.endswith('/' + uix) for n_ in names) and not glob.glob(f'{GAMMA_MODS}/*/gamedata/configs/ui/{uix}'):
                warns.append(f'{base}: ссылается на {uix}, в архиве нет')
    pes = [n for n in names if n.lower().endswith('.pe')]
    for n in pes:
        if not n.startswith('gamedata/particles/'): errs.append(f'{n}: .pe вне gamedata/particles — движок не загрузит'); continue
        with tempfile.NamedTemporaryFile('wb', suffix='.pe', delete=False) as tf: tf.write(z.read(n)); tp = tf.name
        try: e_ = pe_tool.check_pe(tp, PE_SCHEMA)
        finally: os.unlink(tp)
        if e_: errs.append(f'{n}: {e_[:3]}')
    if pes: print(f'  частиц .pe: {len(pes)}, проверены по схеме движка')
    return errs, warns

rc = 0
for zp in sys.argv[1:]:
    e, w = check(zp)
    print(f'=== {os.path.basename(zp)}: {"ОК" if not e else "ОШИБКИ"}')
    for x in e: print('  ОШИБКА', x)
    for x in w: print('  внимание', x)
    rc |= bool(e)
sys.exit(rc)
