from lupa import luajit21 as lj
L = lj.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.arg_mcm = '/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script'
g.arg_scripts = L.table_from({'ost_ai_probe_mcm': '/home/claude/probe/mod/gamedata/scripts/ost_ai_probe_mcm.script'})
g.arg_paths = L.table_from(['ostprobe/enable','ostprobe/notify','ostprobe/key_snap','ostprobe/key_snap_mod','ostprobe/radius','ostprobe/key_rec','ostprobe/key_rec_mod','ostprobe/rec_combat','ostprobe/rec_shots','ostprobe/rec_sim','ostprobe/rec_rays','ostprobe/ray_radius','ostprobe/sample_sec','ostprobe/rec_max_min','ostprobe/census_on','ostprobe/auto_rec','ostprobe/census_hours'])
L.execute('dofile("/home/claude/mcmsim/sim2.lua")')
