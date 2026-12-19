#!/usr/bin/env python3
# Симуляция MCM (настоящий ui_mcm.script, tools/mcmsim/sim2.lua): меню Core, зонда и профайлера строятся
# без ошибок, get() отдаёт значения по умолчанию для каждого параметра. Запуск: python3 -I mcm_sim.py
import os, re, sys
from lupa import luajit21 as lj
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))
MCM = '/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script'
SIM = os.path.join(os.path.dirname(SRC), 'tools', 'mcmsim', 'sim2.lua')
scripts = {
    'ost_core_mcm': os.path.join(SRC, 'core/mod/gamedata/scripts/ost_core_mcm.script'),
    'ost_core_events': os.path.join(SRC, 'core/mod/gamedata/scripts/ost_core_events.script'),
    'ost_core_log': os.path.join(SRC, 'core/mod/gamedata/scripts/ost_core_log.script'),
    'ost_core_store': os.path.join(SRC, 'core/mod/gamedata/scripts/ost_core_store.script'),
    'ost_ai_probe_mcm': os.path.join(SRC, 'probe/mod/gamedata/scripts/ost_ai_probe_mcm.script'),
    'ost_profiler_mcm': os.path.join(SRC, 'prof/mod/gamedata/scripts/ost_profiler_mcm.script'),
}
paths = []
for mid, f in (('ostcore', 'ost_core_mcm'), ('ostprobe', 'ost_ai_probe_mcm'), ('ostprof', 'ost_profiler_mcm')):
    code = open(scripts[f], encoding='utf-8').read()
    body = code[code.find('function on_mcm_load'):]
    for oid, typ in re.findall(r'\{\s*id\s*=\s*"([^"]+)"\s*,\s*type\s*=\s*("?[a-z_]+"?|radio)', body):
        if typ.strip('"') in ('line', 'slide', 'button'): continue
        paths.append(f'{mid}/{oid}')
L = lj.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.arg_mcm = MCM
g.arg_scripts = L.table_from(scripts)
g.arg_paths = L.table_from(paths)
L.execute('dofile(%r)' % SIM)
