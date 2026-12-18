local DIR = "/home/claude/audit/drafts/test/"
function printf() end function callstack() end
dofile(DIR .. "spairs_real.lua")
CALLBACKS_PRE, CALLBACKS_NORMAL, CALLBACKS_POST = 0, 1, 2
local env = setmetatable({}, { __index = _G }); local f = assert(loadfile(DIR .. "axr_core.lua")); setfenv(f, env); f(); axr_main = env
local out = {}
local function h(n) return function() out[#out+1] = n end end
local names = {"gameplay_peace_zone","gameplay_silent_kills","grok_bo","grok_killing","half_damage","haru_skills","hxf_tough","perk_based","wepl"}
local fn = {}
for _, n in ipairs(names) do fn[n] = h(n); axr_main.callback_set("npc_on_before_hit", fn[n]) end
axr_main.make_callback("npc_on_before_hit"); print("before: " .. table.concat(out, " > ")); out = {}
local wrapped = h("grok_bo(3dss)")
axr_main.callback_unset("npc_on_before_hit", fn.grok_bo)
axr_main.callback_set("npc_on_before_hit", wrapped)
axr_main.make_callback("npc_on_before_hit"); print("after : " .. table.concat(out, " > "))
