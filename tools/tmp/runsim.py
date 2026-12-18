from lupa import luajit21 as lj
L=lj.LuaRuntime(unpack_returned_tuples=True)
g=L.globals()
g.arg_mcm="/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script"
L.execute('''arg_scripts = { ost_perf_mcm = "/home/claude/perf/mod/gamedata/scripts/ost_perf_mcm.script", ost_profiler_mcm = "/home/claude/prof/mod/gamedata/scripts/ost_profiler_mcm.script" }
arg_paths = { "ostperf/cache", "ostperf/selfcheck", "ostperf/guards", "ostperf/speed", "ostprof/enable", "ostperf/nonexistent" }''')
L.execute('dofile("/home/claude/mcmsim/sim.lua")')
