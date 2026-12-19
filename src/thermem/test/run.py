# Запуск test.lua в LuaJIT. Имена колбэков — из реальных файлов сборки (как в тестах зонда):
# axr_main.script GAMMA (таблица intercepts) + все AddScriptCallback("...") в скриптах сборки и модов.
import os, re, sys, glob
from lupa import luajit21 as lj
HERE = os.path.dirname(os.path.abspath(__file__))
AXR = '/home/claude/gamma_repo/G.A.M.M.A/modpack_patches/gamedata/scripts/axr_main.script'
names = set()
src = open(AXR, encoding='latin-1').read()
m = re.search(r'local intercepts\s*=\s*\{(.*?)\n\}', src, re.S)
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
        t = open(f, encoding='latin-1').read()
        for mm in re.finditer(r'AddScriptCallback\(\s*"([A-Za-z0-9_]+)"\s*\)', t): names.add(mm.group(1))
L = lj.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.REAL_CALLBACKS = L.table_from(sorted(names))
g.MOD_SCRIPT = os.path.join(HERE, '..', 'mod', 'gamedata', 'scripts', 'ost_thermal_memory_mcm.script')
g.MS_SCRIPT = '/home/claude/user_gamma/gamma/mods/410- 3DSS for GAMMA - Redotix99 & Andtheherois & party50/gamedata/scripts/z_mark_switch.script'
g.RESET_CP = 'СБРОС найден'.encode('cp1251')
g.OUT_DIR = '/tmp/thermem_out'
os.makedirs('/tmp/thermem_out', exist_ok=True)
for f in glob.glob('/tmp/thermem_out/*'): os.remove(f)
L.execute('dofile("%s")' % os.path.join(HERE, 'test.lua'))
print('checks passed: %d, failed: %d' % (g.PASS, g.FAIL))
sys.exit(1 if g.FAIL > 0 else 0)
