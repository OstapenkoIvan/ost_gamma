-- Test harness for ost_perf_mcm.script against REAL axr_main / spairs / guards_spawner / speed code
local DIR = "/home/claude/audit/drafts/test/"
local fails, checks = 0, 0
local function ok(c, msg) checks = checks + 1; if not c then fails = fails + 1; print("FAIL: " .. msg) end end

-- ---- engine stubs
local log = {}
function printf(fmt, ...) log[#log+1] = string.format(fmt, ...) end
function callstack() end
local now_c, now_g = 0, 0
function time_continual() return now_c end
function time_global() return now_g end
dofile(DIR .. "spairs_real.lua")
CALLBACKS_PRE, CALLBACKS_NORMAL, CALLBACKS_POST = 0, 1, 2

local function load_module(name, file)
	local env = setmetatable({}, { __index = _G })
	local f = assert(loadfile(file))
	setfenv(f, env); f()
	_G[name] = env
	return env
end

load_module("axr_main", DIR .. "axr_core.lua")
function RegisterScriptCallback(n, f, ...) axr_main.callback_set(n, f, ...) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
function SendScriptCallback(n, ...) axr_main.make_callback(n, ...) end
function AddScriptCallback(n) axr_main.callback_add(n) end
local real_make = axr_main.make_callback

ui_mcm = { get = function(id) return nil end }
local perf = load_module("ost_perf_mcm", "/home/claude/audit/drafts/ost_perf/gamedata/scripts/ost_perf_mcm.script")
local api = perf._test_api()

-- ---- A. fuzz equivalence of dispatch order
math.randomseed(12345)
local NAME = "actor_on_update"
local seq
local pool = {}
local function mk(i)
	local f = function() seq[#seq+1] = i end
	return f
end
local objs = {}
local function mkobj(i)
	local o = newproxy(true)   -- userdata like a luabind object
	getmetatable(o).__index = { [NAME] = function(self) seq[#seq+1] = -i end }
	return o
end
for i = 1, 140 do pool[i] = (i % 7 == 0) and mkobj(i) or mk(i) end
local registered = {}
ok(api.cache_start() == true, "cache_start")
ok(axr_main.make_callback ~= real_make, "make_callback replaced")
local function compare(tag)
	seq = {}; real_make(NAME); local a = seq
	seq = {}; axr_main.make_callback(NAME); local b = seq
	local same = #a == #b
	if same then for i = 1, #a do if a[i] ~= b[i] then same = false break end end end
	ok(same, "dispatch order differs: " .. tag .. " (#" .. #a .. " vs #" .. #b .. ")")
end
local tiers = { CALLBACKS_PRE, CALLBACKS_NORMAL, CALLBACKS_NORMAL, CALLBACKS_NORMAL, CALLBACKS_POST }
for step = 1, 1500 do
	local i = math.random(#pool)
	local f = pool[i]
	local r = math.random()
	if r < 0.55 then
		local before, after
		if math.random() < 0.15 then before = { pool[math.random(#pool)] } end
		if math.random() < 0.15 then after = { pool[math.random(#pool)] } end
		local tier = tiers[math.random(#tiers)]
		local okc = pcall(RegisterScriptCallback, NAME, f, before, after, tier)
		registered[f] = true
	else
		UnregisterScriptCallback(NAME, f)
		registered[f] = nil
	end
	now_c = now_c + 16
	compare("step " .. step)
	if fails > 3 then break end
end

-- ---- B. mutation during dispatch
for f in pairs(registered) do UnregisterScriptCallback(NAME, f) end
local trace
local h3 = function() trace[#trace+1] = 3 end
local h4 = function() trace[#trace+1] = 4 end
local h5 = function() trace[#trace+1] = 5 end
local h2
local h1 = function() trace[#trace+1] = 1; UnregisterScriptCallback(NAME, h3); RegisterScriptCallback(NAME, h5) end
h2 = function() trace[#trace+1] = 2; UnregisterScriptCallback(NAME, h2) end
local function setup() for _, f in ipairs({h1,h2,h3,h4,h5}) do UnregisterScriptCallback(NAME, f) end
	RegisterScriptCallback(NAME, h1); RegisterScriptCallback(NAME, h2); RegisterScriptCallback(NAME, h3); RegisterScriptCallback(NAME, h4) end
setup(); trace = {}; real_make(NAME); local ta = table.concat(trace, ",")
local t2 = {}; trace = t2; real_make(NAME); local ta2 = table.concat(trace, ",")
setup(); trace = {}; axr_main.make_callback(NAME); local tb = table.concat(trace, ",")
trace = {}; axr_main.make_callback(NAME); local tb2 = table.concat(trace, ",")
ok(ta == tb, "mid-dispatch mutation: real " .. ta .. " vs cached " .. tb)
ok(ta2 == tb2, "dispatch after mutation: real " .. ta2 .. " vs cached " .. tb2)
print("mutation traces:", ta, "|", ta2)

-- unknown callback name -> same path as original (prints error, no crash)
local n0 = #log
axr_main.make_callback("no_such_callback_xyz")
ok(#log > n0, "unknown callback reports like original")

-- ---- C. bypass detection (someone edits intercepts directly)
local function up(fn, w) local i = 1 while true do local n, v = debug.getupvalue(fn, i) if not n then return end if n == w then return v end i = i + 1 end end
local intercepts = up(real_make, "intercepts")
ok(type(intercepts) == "table", "intercepts upvalue reachable")
local CN = "actor_on_first_update"
local plain = {}
for i = 1, 4 do plain[i] = function() end; RegisterScriptCallback(CN, plain[i]) end
axr_main.make_callback(CN)                   -- builds cache
local rogue_called = 0
local rogue = function() rogue_called = rogue_called + 1 end
intercepts[CN][rogue] = 999                  -- bypass
now_c = now_c + 5000
axr_main.make_callback(CN)                   -- self-check must catch, fall back to original this very call
ok(rogue_called == 1, "bypass: rogue handler still called via fallback")
local c_on, _, _, c_failed = api.state()
ok(c_on == false and c_failed == true, "bypass: cache disabled itself")
ok(axr_main.make_callback == real_make, "bypass: original make_callback restored")
ok(api.cache_start() == false, "bypass: cache stays off for the session")
intercepts[CN][rogue] = nil

-- ---- D. start/stop restore (fresh module instance)
local perf2 = load_module("ost_perf_mcm", "/home/claude/audit/drafts/ost_perf/gamedata/scripts/ost_perf_mcm.script")
local api2 = perf2._test_api()
local set0, unset0 = axr_main.callback_set, axr_main.callback_unset
ok(api2.cache_start() == true, "restart cache")
ok(axr_main.callback_set ~= set0, "callback_set wrapped")
api2.cache_stop()
ok(axr_main.make_callback == real_make and axr_main.callback_set == set0 and axr_main.callback_unset == unset0, "stop restores all three")
ok(api2.cache_start() == true, "cache on again for following tests")

-- ---- E. guards spawner equivalence
local online, communities, squads = {}, {}, {}
local function gobj(id) return { id = function() return id end } end
level = { object_by_id = function(id) return online[id] end }
function alife_object(id) return squads[id] end
function character_community(o) return communities[o:id()] end
local enemies = { ["stalker|bandit"] = true, ["bandit|stalker"] = true, ["army|bandit"] = true, ["bandit|army"] = true, ["stalker|monster"] = true, ["bandit|monster"] = true, ["army|monster"] = true, ["army|stalker"] = true, ["stalker|army"] = true }
game_relations = { is_factions_enemies = function(a, b) return enemies[tostring(a) .. "|" .. tostring(b)] == true end }
utils_data = { CTime_to_table = function() end, CTime_from_table = function() end }
DIK_keys = setmetatable({}, { __index = function() return 0 end })
local gs = load_module("guards_spawner", DIR .. "guards_spawner.lua")
gs.on_game_start()
-- other subscribers around it, to check queue position
local order_log
local before_h = function() order_log[#order_log+1] = "A" end
local after_h  = function() order_log[#order_log+1] = "Z" end
UnregisterScriptCallback("on_enemy_eval", gs.on_enemy_eval)
RegisterScriptCallback("on_enemy_eval", before_h)
RegisterScriptCallback("on_enemy_eval", gs.on_enemy_eval)
RegisterScriptCallback("on_enemy_eval", after_h)

local function mksquad(sid, ids)
	squads[sid] = { id = sid, commander_id = function() end,
		squad_members = function(self) local i = 0 return function() i = i + 1 if ids[i] then return { id = ids[i] } end end end }
	for _, id in ipairs(ids) do online[id] = gobj(id) end
end
-- guards: rookie village (stalker) squads 1001,1002 ; bandit base squad 1003 ; unknown smart (not in guards_t) 1004
mksquad(1001, {1, 2}); mksquad(1002, {3}); mksquad(1003, {4, 5}); mksquad(1004, {6})
gs.guarded_smarts = { esc_smart_terrain_2_12 = {1001, 1002}, val_smart_terrain_7_4 = {1003}, not_in_table_smart = {1004}, esc_smart_terrain_5_7 = {} }
local comm_list = { "stalker", "bandit", "army", "monster" }
for id = 1, 6 do communities[id] = "stalker" end
communities[4], communities[5] = "bandit", "bandit"
for id = 7, 30 do online[id] = gobj(id); communities[id] = comm_list[(id % 4) + 1] end
squads[1005] = nil  -- dead squad id stays in the list
table.insert(gs.guarded_smarts.val_smart_terrain_7_4, 1005)
online[2] = nil     -- guard 2 is offline: original ignores him

local orig_eval = gs.on_enemy_eval
ok(api2.guards_start() == true, "guards_start")
local function run_eval(fn, a, b)
	local flags = { override = false, result = true }
	fn(a, b, flags)
	return tostring(flags.override) .. "/" .. tostring(flags.result)
end
local mism = 0
for a = 1, 30 do for b = 1, 30 do
	if a ~= b and a ~= 2 and b ~= 2 then   -- offline npc can't take part in enemy evaluation
		now_g = now_g + 5
		local r1 = run_eval(orig_eval, gobj(a), gobj(b))
		local r2 = run_eval(api2.guards_eval, gobj(a), gobj(b))
		if r1 ~= r2 then mism = mism + 1; if mism < 5 then print("guards mismatch", a, b, r1, r2) end end
	end
end end
ok(mism == 0, "guards: " .. mism .. " mismatches vs original over 812 pairs")
-- queue position preserved
order_log = {}
local mark = function() order_log[#order_log+1] = "G" end
-- call through dispatch with a guard pair; detect position by wrapping flags metatable
local flags = setmetatable({}, { __newindex = function(t, k, v) if k == "override" then order_log[#order_log+1] = "G" end rawset(t, k, v) end })
SendScriptCallback("on_enemy_eval", gobj(1), gobj(3), flags)
ok(table.concat(order_log) == "AGZ", "guards handler keeps its queue position: " .. table.concat(order_log))
api2.guards_stop()
order_log = {}
flags = setmetatable({}, { __newindex = function(t, k, v) if k == "override" then order_log[#order_log+1] = "G" end rawset(t, k, v) end })
SendScriptCallback("on_enemy_eval", gobj(1), gobj(3), flags)
ok(table.concat(order_log):gsub("G+", "G") == "AGZ", "original handler restored at the same position: " .. table.concat(order_log))

-- ---- F. speed patch
local setter_calls, coefs = 0, {}
db = { actor = {
	set_actor_run_coef = function(self, v) setter_calls = setter_calls + 1; coefs.run = v end,
	set_actor_runback_coef = function(self, v) setter_calls = setter_calls + 1; coefs.back = v end,
	set_actor_sprint_koef = function(self, v) setter_calls = setter_calls + 1; coefs.sprint = v end } }
function clamp(v, a, b) return v < a and a or (v > b and b or v) end
local sp = load_module("speed", DIR .. "speed.lua")
local function scenario()
	local out = {}
	local function rec() out[#out+1] = string.format("%.5f/%.5f/%.5f", coefs.run or 0, coefs.back or 0, coefs.sprint or 0) end
	for frame = 1, 200 do
		local legs = (frame < 80) and 10 or ((frame < 140) and 6 or 10)
		speed.add_speed("bhs_speed_run", 0.0625 * legs + 0.375, false, true); rec()
		speed.add_speed("bhs_speed_sprint", 0.025 * legs + 0.75, true, true); rec()
		if frame == 50 then out[#out+1] = tostring(speed.add_speed("other", 0.9, false, false)); rec() end
		if frame == 60 then out[#out+1] = tostring(speed.add_speed("other", 0.5, false, false)); rec() end
		if frame == 100 then speed.remove_speed("other"); rec() end
		if frame == 120 then out[#out+1] = tostring(speed.add_speed("other", 0.7, true, true)); rec() end
	end
	return table.concat(out, ";")
end
setter_calls = 0; local base = scenario(); local calls_orig = setter_calls
speed.remove_speed("other"); speed.remove_speed("bhs_speed_run"); speed.remove_speed("bhs_speed_sprint")
ok(api2.speed_start() == true, "speed_start")
setter_calls = 0; local patched = scenario(); local calls_new = setter_calls
ok(base == patched, "speed: coefficients identical after every call")
ok(calls_new < calls_orig / 10, "speed: setter calls " .. calls_orig .. " -> " .. calls_new)
print("speed setter calls", calls_orig, "->", calls_new)
local add_mine = speed.add_speed
api2.speed_stop()
ok(speed.add_speed ~= add_mine, "speed_stop restores")

-- ---- G. apply_cfg via MCM values
local vals = { ["ostperf/cache"] = false, ["ostperf/guards"] = false, ["ostperf/speed"] = false }
ui_mcm.get = function(id) return vals[id] end
api2.apply_cfg()
local a, b, c = api2.state()
ok(a == false and b == false and c == false, "MCM off turns everything off")
ok(axr_main.make_callback == real_make, "MCM off: original dispatch")
vals = {}
api2.apply_cfg()
a, b, c = api2.state()
ok(a and b and c, "defaults turn everything on")
api2.stop_all()
ok(axr_main.make_callback == real_make and speed.add_speed ~= add_mine, "net_destroy restores everything")

print(string.format("checks %d, fails %d", checks, fails))
