from lupa import luajit21 as lj
import os
os.chdir('/home/claude/prof')
L=lj.LuaRuntime(unpack_returned_tuples=True)
L.execute('dofile("/home/claude/prof/test.lua")')
