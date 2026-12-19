-- Integration: REAL axr_main + REAL hspairs + Ost Perf + Ost Profiler v1.1
local DIR = "/home/claude/perf/test/"
local fails, checks = 0, 0
local function ok(c, msg) checks = checks + 1; if not c then fails = fails + 1; print("FAIL: " .. msg) end end
local clock = os.clock
local function now_us() return clock() * 1e6 end
local PT = {}; PT.__index = PT
function profile_timer() return setmetatable({acc=0, mark=0, st=0}, PT) end
function PT:start() if self.mark > 0 then self.mark = self.mark + 1 return end self.mark = 1; self.st = now_us() end
function PT:stop() if self.mark == 0 then return end self.mark = self.mark - 1; if self.mark > 0 then return end local f = now_us(); if f > self.st then self.acc = self.acc + (f - self.st) end end
function PT:time() return self.acc end
local T = 0
function time_continual() return T end
function time_global() return T end
LOG = {}
function printf(...) LOG[#LOG+1] = string.format(...) end
function callstack() end
db = { actor = {} }
news_manager = { send_tip = function() end }
game = { translate_string = function(s) return s end }
MCM = {}
ui_mcm = { get = function(k) return MCM[k] end, kb_mod_radio = "radio_h", get_mod_key = function() return true end }
function getFS() return { update_path = function(self, a, f) return "/tmp/ostinteg_" .. f end } end
dofile(DIR .. "spairs_real.lua")
CALLBACKS_PRE, CALLBACKS_NORMAL, CALLBACKS_POST = 0, 1, 2
local function load_module(name, file, chunk)
	local fh = assert(io.open(file)); local code = fh:read("*a"); fh:close()
	local f = assert(loadstring(code, "@C:\\anomaly\\gamedata\\scripts\\" .. (chunk or name) .. ".script"))
	local env = setmetatable({}, { __index = _G }); setfenv(f, env); f(); _G[name] = env; return env
end
load_module("axr_main", DIR .. "axr_main_core.lua")
function RegisterScriptCallback(n, f, ...) axr_main.callback_set(n, f, ...) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
function SendScriptCallback(n, ...) axr_main.make_callback(n, ...) end
local real_make = axr_main.make_callback

local perf = load_module("ost_perf_mcm", "/home/claude/perf/mod/gamedata/scripts/ost_perf_mcm.script")
-- профайлер v1.3 работает на Ost Core 0.1: модули Core загружены, как в игре (axr_main грузит все скрипты заранее)
for _, n in ipairs({ "ost_core_log", "ost_core_events", "ost_core_store", "ost_core_mcm" }) do
	load_module(n, "/home/claude/core/mod/gamedata/scripts/" .. n .. ".script")
end
local prof = load_module("ost_profiler_mcm", "/home/claude/prof/mod/gamedata/scripts/ost_profiler_mcm.script")
local PA, RA = perf._test_api(), prof._test_api()
-- guards/speed модулей в этом стенде нет: start должен тихо вернуть false
MCM["ostperf/guards"] = true; MCM["ostperf/speed"] = true

local NAME = "actor_on_update"
local seq = {}
local N = 112
local subs = {}
for i = 1, N do subs[i] = function() seq[#seq+1] = i end; RegisterScriptCallback(NAME, subs[i]) end
local function run() seq = {}; SendScriptCallback(NAME); return table.concat(seq, ",") end
local ref = run()

-- 1. Perf первым, профайлер поверх
PA.apply_cfg()
local c_on, g_on, s_on = PA.state()
ok(c_on and not g_on and not s_on, "perf: cache on, guards/speed quietly off without their mods")
ok(PA.hooked(), "perf hooked")
ok(run() == ref, "order with perf")
ok(RA.start() == true, "profiler starts over perf")
ok(axr_main.make_callback ~= real_make and not PA.hooked(), "profiler on top")
RA.reset()
for i = 1, 300 do T = T + 16; ok(run() == ref, "order perf+profiler") if fails > 0 then break end end
ok(RA.win.cached == 300 and RA.win.sorted == 0, "profiler dispatched through cache: " .. RA.win.cached .. "/" .. RA.win.sorted)
local rep = table.concat((RA.report()), "\n")
local line = rep:match("Ost Perf:[^\n]*")
ok(line and line:find("cache=on", 1, true) and line:find("300 through cache", 1, true), "report line: " .. tostring(line))
local d_cached = RA.cbs()[NAME].us / 300
-- подписка/отписка под профайлером
local extra_n = 0
local extra = function() extra_n = extra_n + 1 end
RegisterScriptCallback(NAME, extra); run(); UnregisterScriptCallback(NAME, extra); run()
ok(extra_n == 1, "subscribe/unsubscribe under profiler+cache")
-- выключаем кэш в MCM при работающем профайлере
MCM["ostperf/cache"] = false; PA.apply_cfg()
RA.reset()
for i = 1, 300 do T = T + 16; run() end
ok(RA.win.cached == 0 and RA.win.sorted == 300, "cache off -> profiler sorts: " .. RA.win.cached .. "/" .. RA.win.sorted)
ok(run() == ref, "order without cache")
local d_sorted = RA.cbs()[NAME].us / 300
line = table.concat((RA.report()), "\n"):match("Ost Perf:[^\n]*")
ok(line and line:find("cache=off", 1, true), "report line off: " .. tostring(line))
print(string.format("dispatch+handlers per call, 112 subs under profiler: sorted %.1f us, cached %.1f us", d_sorted, d_cached))
ok(d_cached < d_sorted, "cached dispatch is cheaper under profiler")
-- профайлер стоп: возвращает функцию Perf (кэш выключен) -> rehook снимает её
RA.stop()
ok(axr_main.make_callback == real_make, "after profiler stop with cache off: pristine")
-- 2. профайлер первым, Perf включается под ним
ok(RA.start() == true, "profiler starts on pristine")
MCM["ostperf/cache"] = true; PA.apply_cfg()
ok(not PA.hooked(), "perf passive under profiler")
RA.reset(); for i = 1, 50 do T = T + 16; ok(run() == ref, "order profiler+perf(passive)") end
ok(RA.win.cached == 50, "passive cache used by profiler")
RA.stop()
ok(PA.hooked(), "profiler stop -> perf rehooked")
ok(run() == ref, "order after rehook")
PA.stop_all()
ok(axr_main.make_callback == real_make, "all restored")
-- 3. v1.2: автостарт профайлера и A/B-тест Ost Perf
MCM["ostperf/cache"] = true; PA.apply_cfg()
os.remove("/tmp/ostinteg_ost_profiler_ab.txt"); os.remove("/tmp/ostinteg_ost_profiler_history.txt")
axr_main.callback_add("mcm_option_change")
prof.on_game_start(); perf.on_game_start()
MCM["ostprof/on"] = nil; MCM["ostprof/ab"] = nil; MCM["ostprof/report_min"] = 1
SendScriptCallback("actor_on_first_update")
ok(RA.active(), "autostart: profiler on by default on first update")
ok(RA.ab_cur() == nil, "ab off by default")
MCM["ostprof/ab"] = true
SendScriptCallback("mcm_option_change")
ok(RA.ab_cur() == false and not (PA.state()), "ab on: first window forces Perf OFF")
ok(run() == ref, "order in ab OFF window")
local function window()
	RA.reset()
	for i = 1, 100 do T = T + 16; SendScriptCallback(NAME); seq = {} end
	T = T + 61000
	SendScriptCallback("actor_on_update")
end
window()
ok(RA.ab_cur() == true and (PA.state()), "after window 1: Perf ON for window 2")
ok(RA.ab_sum[false].n == 1 and RA.ab_sum[true].n == 0, "window 1 counted as OFF")
ok(run() == ref, "order in ab ON window")
window()
ok(RA.ab_cur() == false and RA.ab_sum[true].n == 1, "after window 2: counted ON, back to OFF")
local abf = io.open("/tmp/ostinteg_ost_profiler_ab.txt") ; local abt = abf and abf:read("*a") or ""; if abf then abf:close() end
ok(abt:find("window: Perf OFF", 1, true) and abt:find("window: Perf ON", 1, true) and abt:find("totals:", 1, true), "ab file has both windows")
local hist = io.open("/tmp/ostinteg_ost_profiler_history.txt"); local ht = hist and hist:read("*a") or ""; if hist then hist:close() end
ok(ht:find("A/B test window: Ost Perf OFF", 1, true) and ht:find("A/B test window: Ost Perf ON", 1, true), "reports labelled with A/B state")
MCM["ostprof/ab"] = false
SendScriptCallback("mcm_option_change")
ok(RA.ab_cur() == nil and (PA.state()) and perf.ab_state() == nil, "ab off: Perf back to MCM (cache on)")
MCM["ostprof/ab"] = true; SendScriptCallback("mcm_option_change")
ok(RA.ab_cur() == false, "ab on again")
SendScriptCallback("actor_on_net_destroy")
ok(not RA.active() and perf.ab_state() == nil, "net destroy: profiler off, Perf forcing cleared")
ok(axr_main.make_callback == real_make, "net destroy: pristine dispatch")
MCM["ostprof/on"] = false; SendScriptCallback("actor_on_first_update")
ok(not RA.active(), "on=false: no autostart")
for _, l in ipairs(LOG) do if l:find("^!") then print("LOG", l) end end
print(string.format("integ checks %d, fails %d", checks, fails))
