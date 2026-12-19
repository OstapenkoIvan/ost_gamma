# Запуск test.lua в LuaJIT. Имена колбэков — из реальных файлов сборки (как src/probe/test/run.py):
# axr_main.script GAMMA (local intercepts) + все AddScriptCallback("...") в скриптах ванили, патчей GAMMA и включённых модов.
# KNOWN — эффекты, которые реально лежат в mod/gamedata/particles/ost (имя = путь без расширения, как в PSLibrary.cpp).
import os, re, sys, glob
from lupa import luajit21 as lj
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', 'mod', 'gamedata')
AXR = '/home/claude/gamma_repo/G.A.M.M.A/modpack_patches/gamedata/scripts/axr_main.script'
names = set()
src = open(AXR, encoding='latin-1').read()
m = re.search(r'local intercepts\s*=\s*\{(.*?)\n\}', src, re.S)
assert m, 'intercepts table not found'
for ln in m.group(1).splitlines():
    ln = ln.split('--')[0]
    mm = re.match(r'\s*([A-Za-z0-9_]+)\s*=\s*\{\}', ln)
    if mm: names.add(mm.group(1))
base = len(names)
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
print('callbacks: axr_main %d, total with AddScriptCallback %d' % (base, len(names)))
known = {}
pdir = os.path.join(MOD, 'particles')
for root, _, files in os.walk(pdir):
    for f in files:
        if f.endswith('.pe'):
            rel = os.path.relpath(os.path.join(root, f), pdir)[:-3].replace('/', '\\')
            known[rel] = True
print('effects in archive:', len(known))
L = lj.LuaRuntime(unpack_returned_tuples=True)
L.globals().REAL_CALLBACKS = L.table_from(sorted(names))
L.globals().KNOWN = L.table_from(known)
L.globals().MOD_SCRIPT = os.path.join(MOD, 'scripts', 'ost_enemy_tracers_mcm.script')
L.execute('dofile("%s")' % os.path.join(HERE, 'test.lua'))
sys.exit(1 if L.globals().RESULT_FAIL else 0)
