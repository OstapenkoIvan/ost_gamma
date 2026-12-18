from lupa import luajit21 as lj
L=lj.LuaRuntime(unpack_returned_tuples=True)
L.globals().arg_mcm="/home/claude/user_gamma/gamma/mods/109- MCM Mod Configuration Menu - RavenAscendant/gamedata/scripts/ui_mcm.script"
L.execute('''arg_scripts = { ost_muzzle_flash_mcm = "/home/claude/flash/mod/gamedata/scripts/ost_muzzle_flash_mcm.script" }
arg_paths = { "ostflash/enable", "ostflash/preset", "ostflash/max_lights", "ostflash/shadows", "ostflash/debug", "ostflash/nonexistent" }''')
L.execute('dofile("/home/claude/mcmsim/sim.lua")')
