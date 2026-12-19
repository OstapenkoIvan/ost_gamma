#!/usr/bin/env python3
# Запуск тестов Ost Core в LuaJIT: python3 -I run.py [test_core.lua|test_integ.lua ...]
# Имена событий собираются из настоящих файлов сборки: таблица intercepts в axr_main (exe) +
# каждый AddScriptCallback("...") в скриптах exe, ванили, патчей GAMMA и включённых модов.
import os, re, sys, glob
from lupa import luajit21 as lj
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))             # src/
AXR = '/home/claude/user_anom/anomaly/gamedata/scripts/axr_main.script'
SPAIRS = os.path.join(SRC, 'perf', 'test', 'spairs_real.lua')
names = set()
src = open(AXR, encoding='latin-1').read()
m = re.search(r'local intercepts\s*=\s*\{(.*?)\n\}', src, re.S)
assert m, 'intercepts table not found'
for ln in m.group(1).splitlines():
    mm = re.match(r'\s*([A-Za-z0-9_]+)\s*=\s*\{\}', ln.split('--')[0])
    if mm: names.add(mm.group(1))
dirs = ['/home/claude/user_anom/anomaly/gamedata/scripts', '/home/claude/audit/vanilla/repo/gamedata/scripts',
        '/home/claude/gamma_repo/G.A.M.M.A/modpack_patches/gamedata/scripts']
for l in open('/tmp/enabled.txt', encoding='utf-8'):
    d = os.path.join('/home/claude/user_gamma/gamma/mods', l.rstrip('\r\n'), 'gamedata', 'scripts')
    if os.path.isdir(d): dirs.append(d)
for d in dirs:
    for f in glob.glob(os.path.join(d, '*.script')):
        try: t = open(f, encoding='latin-1').read()
        except Exception: continue
        for mm in re.finditer(r'AddScriptCallback\(\s*"([A-Za-z0-9_]+)"\s*\)', t): names.add(mm.group(1))
scripts = {}
for mod in ('core', 'probe', 'prof'):
    for f in glob.glob(os.path.join(SRC, mod, 'mod', 'gamedata', 'scripts', '*.script')):
        scripts[os.path.basename(f)[:-7]] = f
tests = sys.argv[1:] or ['test_core.lua', 'test_integ.lua']
fail = 0
for t in tests:
    L = lj.LuaRuntime(unpack_returned_tuples=True)
    g = L.globals()
    g.REAL_CALLBACKS = L.table_from(sorted(names))
    g.AXR_PATH = AXR
    g.SPAIRS_PATH = SPAIRS
    g.OUT = '/tmp/ostcore_' + t.replace('.lua', '')
    g.ALL_SCRIPTS = L.table_from(scripts)
    g.MOD_DIR = SRC
    L.execute('dofile(%r)' % os.path.join(HERE, t))
    p, f = g.PASS, g.FAIL
    print('%s: checks passed: %d, failed: %d' % (t, p, f))
    fail += f
print('checks failed total: %d' % fail)
sys.exit(1 if fail else 0)
