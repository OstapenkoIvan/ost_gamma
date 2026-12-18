local DIR = "/home/claude/audit/drafts/test/"
function printf(fmt, ...) print("LOG " .. string.format(fmt, ...)) end
function callstack() end
local now_c = 0
function time_continual() return now_c end
function time_global() return 0 end
dofile(DIR .. "spairs_real.lua")
CALLBACKS_PRE, CALLBACKS_NORMAL, CALLBACKS_POST = 0, 1, 2
local function load_module(name, file)
	local env = setmetatable({}, { __index = _G })
	local f = assert(loadfile(file)); setfenv(f, env); f(); _G[name] = env; return env
end
load_module("axr_main", DIR .. "axr_core.lua")
function RegisterScriptCallback(n, f, ...) axr_main.callback_set(n, f, ...) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
local real_make = axr_main.make_callback
ui_mcm = { get = function(id) return nil end }
local perf = load_module("ost_perf_mcm", "/home/claude/audit/drafts/ost_perf/gamedata/scripts/ost_perf_mcm.script")
local api = perf._test_api()
print(api.cache_start())
local NAME="actor_on_update"
local h=function() end
RegisterScriptCallback(NAME,h)
axr_main.make_callback(NAME)
local function up(fn, w) local i = 1 while true do local n, v = debug.getupvalue(fn, i) if not n then return end if n == w then return v end i = i + 1 end end
local intercepts = up(real_make, "intercepts")
local rc=0
intercepts[NAME][function() rc=rc+1 end]=999
now_c=now_c+5000
print(pcall(axr_main.make_callback,NAME))
print(rc, api.state())
print(axr_main.make_callback==real_make)
