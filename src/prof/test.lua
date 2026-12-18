-- ===== заглушки движка =====
local clock = os.clock
local function now_us() return clock() * 1e6 end
local PT = {}; PT.__index = PT
function profile_timer() return setmetatable({acc=0, mark=0, st=0, count=0}, PT) end
function PT:start() if self.mark > 0 then self.mark = self.mark + 1 return end self.mark = 1; self.count = self.count + 1; self.st = now_us() end
function PT:stop() if self.mark == 0 then return end self.mark = self.mark - 1; if self.mark > 0 then return end local f = now_us(); if f > self.st then self.acc = self.acc + (f - self.st) end end
function PT:time() return self.acc end

local T = 0
function time_continual() return T end
function printf(...) LOG[#LOG+1] = string.format(...) end
LOG = {}
db = { actor = {} }
TIPS = {}
news_manager = { send_tip = function(a, m) TIPS[#TIPS+1] = m end }
game = { translate_string = function(s) return s end }
MCM = {}
ui_mcm = { get = function(k) return MCM[k:gsub("ostprof/", "")] end, kb_mod_radio = "radio_h", get_mod_key = function() return true end }
function getFS() return { update_path = function(self, a, f) return "/tmp/ostprof_" .. f end } end

-- spairs и сортировка как в GAMMA
function spairs(t, order)
    local keys = {}
    for k in pairs(t) do keys[#keys+1] = k end
    if order then table.sort(keys, function(a,b) return order(t, a, b) end) else table.sort(keys) end
    local i = 0
    return function() i = i + 1; if keys[i] then return keys[i], t[keys[i]] end end
end
sort_func_values_ascend = function(t, a, b) return t[a] < t[b] end

-- axr_main как в GAMMA (локальная intercepts)
do
	local env = setmetatable({}, {__index = _G})
	local src = [[
local intercepts = { actor_on_update = {}, npc_on_update = {}, on_key_press = {}, actor_on_first_update = {}, actor_on_net_destroy = {}, on_option_change = {}, mcm_option_change = {}, custom = {} }
local next_index = {}
for k in pairs(intercepts) do next_index[k] = 1 end
function callback_set(name,f) intercepts[name][f] = next_index[name]; next_index[name] = next_index[name] + 1 end
function callback_unset(name,f) intercepts[name][f] = nil end
function make_callback(name,...)
	if (intercepts[name]) then
		for func_or_userdata, v in spairs(intercepts[name], sort_func_values_ascend) do
			if (type(func_or_userdata) == "function") then
				func_or_userdata(...)
			elseif (func_or_userdata[name]) then
				func_or_userdata[name](func_or_userdata,...)
			end
		end
	end
end
]]
	local f = assert(loadstring(src, "@C:\\anomaly\\gamedata\\scripts\\axr_main.script"))
	setfenv(f, env); f()
	axr_main = env
end
function RegisterScriptCallback(n, f) axr_main.callback_set(n, f) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
function SendScriptCallback(n, ...) axr_main.make_callback(n, ...) end
function _G.ProcessEventQueue(force) PEQ = (PEQ or 0) + 1; return false end

-- загрузка мода как модуля
local function load_module(path, name)
	local fh = assert(io.open(path)); local code = fh:read("*a"); fh:close()
	local f = assert(loadstring(code, "@C:\\anomaly\\gamedata\\scripts\\" .. name .. ".script"))
	local env = setmetatable({}, {__index = _G})
	setfenv(f, env); f()
	_G[name] = env
	return env
end

-- тестовый «чужой» мод
local function spin(us) local t0 = now_us(); while now_us() - t0 < us do end end
mymod = load_module("/dev/null", "mymod")
local CALLS = {}
local mymod_src = [[
function light(...) CALLS[#CALLS+1] = {"light", select("#", ...), ...} end
function heavy(...) spin(2000); CALLS[#CALLS+1] = {"heavy", select("#", ...), ...} end
function nester() SendScriptCallback("custom", 7) end
function on_custom(x) spin(500); CALLS[#CALLS+1] = {"custom", 1, x} end
]]
do local f = loadstring(mymod_src, "@C:\\anomaly\\gamedata\\scripts\\mymod.script"); local env = setmetatable({CALLS=CALLS, spin=spin}, {__index=_G}); setfenv(f, env); f(); mymod = env end
local obj = { actor_on_update = function(self, a) CALLS[#CALLS+1] = {"obj", self == OBJ, a} end }
OBJ = obj

local function ok(c, m) if not c then error("FAIL: " .. m, 2) end print("ok " .. m) end

-- ===== сценарий =====
local P = load_module("mod/gamedata/scripts/ost_profiler_mcm.script", "ost_profiler_mcm")
P.on_game_start()
RegisterScriptCallback("actor_on_update", mymod.light)
RegisterScriptCallback("actor_on_update", mymod.heavy)
RegisterScriptCallback("actor_on_update", obj)
RegisterScriptCallback("actor_on_update", mymod.nester)
RegisterScriptCallback("custom", mymod.on_custom)

-- эталон без профайлера
for k in pairs(CALLS) do CALLS[k] = nil end
SendScriptCallback("actor_on_update", nil, 2)
local ref = {}
for i, c in ipairs(CALLS) do ref[i] = table.concat({tostring(c[1]), tostring(c[2]), tostring(c[3]), tostring(c[4])}, ",") end

local orig = axr_main.make_callback
MCM.enable = true
SendScriptCallback("actor_on_first_update")
local A = P._test_api()
ok(A.active(), "started on first update")
ok(axr_main.make_callback ~= orig, "make_callback replaced")
ok(_G.ProcessEventQueue ~= nil and PEQ == nil, "PEQ wrapped not called")
ok(_G.ProcessEventQueue(false) == false and PEQ == 1, "PEQ wrapper returns value and calls original")

for k in pairs(CALLS) do CALLS[k] = nil end
SendScriptCallback("actor_on_update", nil, 2)
local got = {}
for i, c in ipairs(CALLS) do got[i] = table.concat({tostring(c[1]), tostring(c[2]), tostring(c[3]), tostring(c[4])}, ",") end
ok(table.concat(ref, "|") == table.concat(got, "|"), "same order, args and arg count as original: " .. table.concat(got, "|"))

A.reset()
for i = 1, 20 do T = T + 16; SendScriptCallback("actor_on_update", nil, 2) end
local r = A.recs()
local heavy, light, nest, cus
for k, v in pairs(r.actor_on_update) do
	if k:find("mymod.heavy:") then heavy = v elseif k:find("mymod.light:") then light = v elseif k:find("mymod.nester:") then nest = v end
end
for k, v in pairs(r.custom) do if k:find("mymod.on_custom:") then cus = v end end
ok(heavy and light and nest and cus, "handlers named file.func:line")
ok(heavy.calls == 20 and light.calls == 20, "call counts")
ok(heavy.us / 20 > 1800 and heavy.us / 20 < 4000, "heavy ~2000 us avg: " .. heavy.us / 20)
ok(light.us / 20 < 100, "light small: " .. light.us / 20)
ok(heavy.max >= heavy.us / 20, "max >= avg")
ok(nest.us / 20 > 450, "nester inclusive of nested callback: " .. nest.us / 20)
local W = A.win
ok(W.frames == 20, "frames counted: " .. W.frames)
local per = W.lua_us / 20
ok(per > 2400 and per < 4500, "top-level lua time not double counted: " .. per)
local objk; for k in pairs(r.actor_on_update) do if k:find("object") then objk = k end end
ok(objk ~= nil, "object handler keyed: " .. tostring(objk))

-- отписка и новая подписка во время замера
UnregisterScriptCallback("actor_on_update", mymod.heavy)
for k in pairs(CALLS) do CALLS[k] = nil end
SendScriptCallback("actor_on_update")
local hasheavy = false; for _, c in ipairs(CALLS) do if c[1] == "heavy" then hasheavy = true end end
ok(not hasheavy, "unregister works while profiling")
RegisterScriptCallback("actor_on_update", mymod.heavy)
for k in pairs(CALLS) do CALLS[k] = nil end
SendScriptCallback("actor_on_update")
hasheavy = false; for _, c in ipairs(CALLS) do if c[1] == "heavy" then hasheavy = true end end
ok(hasheavy, "register works while profiling")

-- рекурсия того же обработчика
local rec_n = 0
local function recur() rec_n = rec_n + 1; if rec_n < 3 then SendScriptCallback("custom", 1) end end
RegisterScriptCallback("custom", recur)
SendScriptCallback("custom", 1)
for k, v in pairs(A.recs().custom) do ok(v.us >= 0 and v.depth == 0, "recursion safe " .. k) end
UnregisterScriptCallback("custom", recur)

-- ошибка в обработчике пробрасывается с исходным текстом
local function boom() error("BOOM_TEST") end
RegisterScriptCallback("custom", boom)
local okc, err = pcall(SendScriptCallback, "custom", 1)
ok(not okc and tostring(err):find("BOOM_TEST"), "error propagates unchanged")
UnregisterScriptCallback("custom", boom)
-- после перехваченной ошибки счётчик вложенности лечится на следующем кадре
local f0 = W.frames
SendScriptCallback("actor_on_update")
ok(W.frames == f0 + 1, "frame counting recovers after caught error")

-- отчёт
local lines = A.report()
local txt = table.concat(lines, "\n")
ok(txt:find("TOP%-40") and txt:find("mymod.heavy") and txt:find("CALLBACKS AS A WHOLE") and txt:find("BY SCRIPT FILE"), "report sections")
ok(not txt:find("nan") and not txt:find("inf"), "no nan/inf in report")
print(lines[1]); print(lines[2]); print(lines[3])
A.write()
local fh = io.open("/tmp/ostprof_ost_profiler_report.txt"); ok(fh ~= nil, "report file written"); fh:close()
ok(#TIPS > 0 and TIPS[#TIPS] == "st_ostprof_written", "tip after write")
-- кнопка по клавише
MCM.key = 44; SendScriptCallback("mcm_option_change")
local nt = #TIPS; SendScriptCallback("on_key_press", 44); ok(#TIPS == nt + 1, "hotkey writes report")
-- авто-отчёт по таймеру
MCM.report_min = 1; SendScriptCallback("mcm_option_change")
nt = #TIPS; T = T + 61000; SendScriptCallback("actor_on_update"); ok(#TIPS == nt + 1, "auto report after interval")

-- выключение возвращает оригинал
MCM.enable = false; SendScriptCallback("mcm_option_change")
ok(not A.active() and axr_main.make_callback == orig, "disable restores original make_callback")
local before = PEQ; _G.ProcessEventQueue(); ok(PEQ == before + 1, "PEQ original restored")
-- если кто-то перекрыл make_callback после нас — не трогаем
MCM.enable = true; SendScriptCallback("mcm_option_change")
local other = function(...) return orig(...) end
axr_main.make_callback = other
MCM.enable = false; SendScriptCallback("mcm_option_change")
ok(axr_main.make_callback == other, "foreign override left intact")
axr_main.make_callback = orig
-- выход из игры
MCM.enable = true; SendScriptCallback("mcm_option_change"); ok(A.active(), "re-enabled")
SendScriptCallback("actor_on_net_destroy"); ok(not A.active() and axr_main.make_callback == orig, "net_destroy restores")

-- MCM
local m = P.on_mcm_load()
local need = {}
for _, o in ipairs(m.gr) do if o.type ~= "line" and o.type ~= "slide" and not o.hint then need[#need+1] = "ui_mcm_ostprof_" .. o.id end end
need[#need+1] = "ui_mcm_menu_ostprof"; need[#need+1] = "ui_mcm_ostprof_title"
for _, s in ipairs({"st_ostprof_on","st_ostprof_off","st_ostprof_written","st_ostprof_write_fail","st_ostprof_reset"}) do need[#need+1] = s end
for _, lang in ipairs({"rus","eng"}) do
	local fh = io.open("mod/gamedata/configs/text/" .. lang .. "/ui_st_ostprof.xml", "rb"); local x = fh:read("*a"); fh:close()
	for _, id in ipairs(need) do ok(x:find('id="' .. id .. '"', 1, true), lang .. " " .. id) end
end
print("calib", A.calib())
print("ALL OK")
