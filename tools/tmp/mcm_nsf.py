from lupa import luajit21 as lj
L = lj.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.arg_mcm = '/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script'
g.arg_scripts = L.table_from({'nsf_mcm': '/home/claude/patch36/mod/gamedata/scripts/nsf_mcm.script'})
g.arg_paths = L.table_from(['nsf/night_enable','nsf/night_from','nsf/night_range','nsf/dark_light','nsf/dark_lum','nsf/dusk_from','nsf/dawn_to','nsf/snd_miss_window'])
L.execute('dofile("/home/claude/mcmsim/sim2.lua")')
