from lupa import luajit21 as lj
L=lj.LuaRuntime(unpack_returned_tuples=True)
L.execute('dofile("/home/claude/audit/drafts/test/test.lua")')
