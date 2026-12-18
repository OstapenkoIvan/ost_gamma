import re
s=open('/home/claude/probe/test/test.lua').read()
s=s.replace('-- 1. загрузка','''-- dbg
for id, st in pairs(db.storage) do
  local npc = type(st)=="table" and st.object or nil
  print(id, npc, npc and pcall(function() return npc:clsid(), npc:alive(), npc:position() end))
end
''',1)
open('/tmp/dbg_test.lua','w').write(s)
