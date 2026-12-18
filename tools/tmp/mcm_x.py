from lupa import luajit21 as lj
L = lj.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.arg_mcm = '/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script'
g.arg_scripts = L.table_from({'ost_muzzle_flash_mcm': '/home/claude/flash/mod/gamedata/scripts/ost_muzzle_flash_mcm.script'})
g.arg_paths = L.table_from(['ostflash/stats','ostflash/debug'])
L.execute('dofile("/home/claude/mcmsim/sim2.lua")')
