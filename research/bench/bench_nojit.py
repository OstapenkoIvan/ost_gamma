from lupa import luajit21 as lupa
import sys
L=lupa.LuaRuntime(unpack_returned_tuples=True)
print(L.eval('jit and jit.version or _VERSION'))
src=open('/home/claude/audit/bench/spairs_real.lua').read()
L.execute("jit.off()")
L.execute(src)
L.execute('''
local N=...
''')
bench=L.eval('''
function(N, reps)
  local t={}
  local fns={}
  for i=1,N do local f=function() end; fns[i]=f; t[f]=i end
  -- current dispatch
  local function cur()
    local c=0
    for f,v in spairs(t, sort_func_values_ascend) do f(); c=c+1 end
    return c
  end
  local arr={}
  for f,v in pairs(t) do arr[v]=f end
  local function cached()
    local c=0
    local list=arr
    for i=1,#list do local f=list[i]; if t[f]~=nil then f(); c=c+1 end end
    return c
  end
  local clock=os.clock
  for i=1,2000 do cur(); cached() end
  local t0=clock(); for i=1,reps do cur() end; local a=(clock()-t0)/reps*1e6
  t0=clock(); for i=1,reps do cached() end; local b=(clock()-t0)/reps*1e6
  return a,b
end''')
for n in (1,2,3,4,10,20,55,112,134):
    a,b=bench(n,20000 if n>20 else 100000)
    print(f"N={n:4d} current {a:8.2f} us  cached {b:7.3f} us  saved {a-b:8.2f}")
