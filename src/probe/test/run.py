# Runs test.lua in LuaJIT. Callback names are collected from the real game files:
# GAMMA axr_main.script (intercepts table) + every AddScriptCallback("...") in exe scripts,
# vanilla scripts, GAMMA patches and enabled mods.
import os, re, sys, glob
from lupa import luajit21 as lj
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
L = lj.LuaRuntime(unpack_returned_tuples=True)
L.globals().REAL_CALLBACKS = L.table_from(sorted(names))
L.globals().MOD_SCRIPT = '/home/claude/probe/mod/gamedata/scripts/ost_ai_probe_mcm.script'
# v1.5: зонд работает на Ost Core — модули Core из соседней папки src/core
L.globals().CORE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))), 'core', 'mod', 'gamedata', 'scripts')
L.execute('dofile("/home/claude/probe/test/test.lua")')
sys.exit(1 if L.globals().RESULT_FAIL else 0)
