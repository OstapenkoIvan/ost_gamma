from lupa import luajit21 as lj
L=lj.LuaRuntime(unpack_returned_tuples=True)
L.execute('dofile("/home/claude/flash/test/test.lua")')
