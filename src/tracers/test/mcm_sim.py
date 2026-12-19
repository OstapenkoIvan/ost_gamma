# Симуляция MCM: настоящий ui_mcm.script из сборки сканирует *mcm.script и читает значения по умолчанию (tools/mcmsim/sim2.lua)
import os
from lupa import luajit21 as lj
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
L = lj.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.arg_mcm = '/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script'
g.arg_scripts = L.table_from({'ost_enemy_tracers_mcm': os.path.join(HERE, '..', 'mod', 'gamedata', 'scripts', 'ost_enemy_tracers_mcm.script')})
g.arg_paths = L.table_from(['osttracer/enable', 'osttracer/mode', 'osttracer/preset', 'osttracer/silenced', 'osttracer/max_dist', 'osttracer/marker', 'osttracer/engine_off', 'osttracer/debug', 'osttracer/snd', 'osttracer/snd_radius', 'osttracer/snd_vol', 'osttracer/fade', 'osttracer/marker_size'])
L.execute('dofile("%s")' % os.path.join(ROOT, 'tools', 'mcmsim', 'sim2.lua'))
