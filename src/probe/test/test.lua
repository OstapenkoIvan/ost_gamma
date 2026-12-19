-- Тесты Ost AI Probe на заглушках. Путь загрузки как в игре: модуль со своим окружением,
-- axr_main с local intercepts (имена колбэков взяты из реальных файлов сборки, см. run.py),
-- подписка только через RegisterScriptCallback.
local PASS, FAIL = 0, 0
local function ok(c, m)
	if c then PASS = PASS + 1 else FAIL = FAIL + 1 print("FAIL: " .. m) end
end

-- ===== время =====
local T, TR = 100000, 500000
function time_global() return T end
function time_continual() return TR end

LOG = {}
function printf(...) LOG[#LOG + 1] = string.format(...) end

-- ===== вектор =====
local V = {}
V.__index = V
function vector() return setmetatable({ x = 0, y = 0, z = 0 }, V) end
function V:set(a, b, c)
	if type(a) == "table" then self.x, self.y, self.z = a.x, a.y, a.z else self.x, self.y, self.z = a, b, c end
	return self
end
function V:distance_to(o)
	local dx, dy, dz = self.x - o.x, self.y - o.y, self.z - o.z
	return math.sqrt(dx * dx + dy * dy + dz * dz)
end
local function vec(x, y, z) return vector():set(x, y, z) end

-- ===== геометрия для ray_pick: плоскости x = const =====
GEOM = {} -- { {x=, name=, vis=} }
RAY_QUERIES = 0
local RP = {}
RP.__index = RP
function ray_pick() return setmetatable({ flags = 0 }, RP) end
function RP:set_flags(f) self.flags = f end
function RP:set_position(v) self.p = { x = v.x, y = v.y, z = v.z } end
function RP:set_direction(v) self.d = { x = v.x, y = v.y, z = v.z } end
function RP:set_range(r) self.r = r end
function RP:set_ignore_object() end
function RP:query()
	RAY_QUERIES = RAY_QUERIES + 1
	assert(self.flags == 2, "static only")
	local best
	for _, g in ipairs(GEOM) do
		if math.abs(self.d.x) > 1e-9 then
			local t = (g.x - self.p.x) / self.d.x
			if t > 0 and t < self.r and (not best or t < best.t) then best = { t = t, g = g } end
		end
	end
	self.res = best and { range = best.t, material_name = best.g.name, material_vis_transparency_factor = best.g.vis } or nil
	return best ~= nil
end
function RP:get_result() return self.res end

-- ===== объекты =====
clsid = { script_stalker = 1, script_actor = 2, stalker = 3, actor = 4, monster = 9 }
function IsStalker(o, c)
	if not c then c = o and o:clsid() end
	return c and (c == clsid.script_stalker or c == clsid.script_actor or c == clsid.stalker or c == clsid.actor) or false
end

local OBJ = {}
OBJ.__index = function(t, k)
	local v = rawget(OBJ, k)
	if v ~= nil then return v end
	if type(k) == "string" and k:sub(1, 1) == "_" then return nil end -- поля заглушки
	error("no such member " .. tostring(k)) -- как luabind: нет метода -> ошибка вызова nil
end
local function obj(o) return setmetatable(o, OBJ) end
function OBJ:id() return self._id end
function OBJ:name() return self._name end
function OBJ:clsid() return self._cls end
function OBJ:section() return self._sec end
function OBJ:alive() return self._alive ~= false end
function OBJ:position() return self._pos end
function OBJ:direction() return self._dir end
function OBJ:center() return vec(self._pos.x, self._pos.y + 1, self._pos.z) end
function OBJ:character_community() return self._comm end
function OBJ:character_rank() return 1234 end
function OBJ:rank_name() return self._rank end
function OBJ:relation(o) return self._rel end
function OBJ:see(o) return self._see end
function OBJ:best_enemy() return self._enemy end
function OBJ:active_item() return self._wpn end
function OBJ:best_weapon() return self._wpn end
function OBJ:body_state() return 1 end
function OBJ:mental_state() return 2 end
function OBJ:movement_type() return 0 end
function OBJ:fov() return 120 end
function OBJ:range() return 100 end
function OBJ:accuracy() return 0.8 end
function OBJ:bone_position(b) return vec(self._pos.x, self._pos.y + 1.7, self._pos.z) end
function OBJ:iterate_inventory(f, o) for _, it in ipairs(self._inv or {}) do f(o, it) end end
function OBJ:can_kill_enemy() return true end
function OBJ:fire_make_sense() return true end
function OBJ:affect_cover() return false end
function OBJ:get_object_visible_distance() return 55.5 end
-- get_object_luminocity нарочно НЕ определён: проверяем, что отсутствие метода не роняет снимок

local actor = obj({ _id = 0, _name = "actor", _cls = clsid.script_actor, _pos = vec(0, 0, 0), _comm = "actor_stalker" })
local wpn = obj({ _id = 500, _name = "wpn_ak74_500", _cls = 50, _sec = "wpn_ak74" })
local gren = obj({ _id = 501, _name = "grenade_f1_501", _cls = 51, _sec = "grenade_f1" })
local function mk_npc(id, name, comm, rank, x)
	return obj({ _id = id, _name = name, _cls = clsid.script_stalker, _sec = "sim_default_" .. comm .. "_2", _pos = vec(x, 0, 0),
		_dir = vec(-1, 0, 0), _comm = comm, _rank = rank, _rel = 2, _see = false, _enemy = nil, _wpn = wpn, _inv = { wpn, gren },
		health = 0.9 })
end
local npc1 = mk_npc(101, "sim_default_bandit_2_101", "bandit", "veteran", 20)
local npc2 = mk_npc(102, "sim_default_army_3_102", "army", "master", 60)
local npc_far = mk_npc(103, "sim_default_dolg_1_103", "dolg", "novice", 400)
local monster = obj({ _id = 104, _name = "dog_104", _cls = clsid.monster, _pos = vec(5, 0, 0) })
local dead = mk_npc(105, "dead_105", "bandit", "novice", 10)
dead._alive = false

db = { actor = actor, storage = { [0] = { object = actor }, [101] = { object = npc1 }, [102] = { object = npc2 },
	[103] = { object = npc_far }, [104] = { object = monster }, [105] = { object = dead }, [106] = {} } }

function device() return { cam_pos = vec(0, 1.6, 0) } end

level = {
	name = function() return "l01_escape" end,
	get_time_hours = function() return 13 end,
	get_time_minutes = function() return 37 end,
	get_weather = function() return "w_clear1" end,
	rain_factor = function() return 0 end,
	patrol_path_exists = function(n) return PATHS[n] ~= nil end,
	object_by_id = function(id) local st = db.storage[id] return st and st.object end,
}
PATHS = { ["esc_smart_sniper_1_walk"] = vec(100, 6.5, 0), ["esc_smart_guard_1_walk"] = vec(101, 0.2, 0) }
function patrol(n)
	assert(PATHS[n], "patrol on missing path would crash the game: " .. tostring(n))
	return { point = function(self, i) return PATHS[n] end }
end

local INI = {
	stalker_vision_free = { transparency_threshold = "0.85", max_view_distance = "1.01" },
	stalker_vision_danger = { transparency_threshold = "0.78" },
	wpn_ak74 = { kind = "w_rifle" },
	grenade_f1 = { kind = "w_explosive" },
	sim_default_bandit_2 = { vision_free_section = "stalker_vision_free", vision_danger_section = "stalker_vision_danger" },
	sim_default_army_3 = { vision_free_section = "stalker_vision_free", vision_danger_section = "stalker_vision_danger" },
}
ini_sys = {
	section_exist = function(self, s) return INI[s] ~= nil end,
	line_exist = function(self, s, k) return INI[s] ~= nil and INI[s][k] ~= nil end,
	r_string_ex = function(self, s, k) return INI[s] and INI[s][k] or nil end,
}

function get_console()
	return { get_string = function(self, n) if n == "ai_use_old_vision" then return nil end return "1.5" end }
end

local squad = { id = 900, player_id = "bandit", current_action = 1, assigned_target_id = 77, online = true,
	name = function() return "bandit_sim_squad_900" end, npc_count = function() return 2 end }
function alife_object(id) if id == 900 then return squad end return nil end
function get_object_squad(npc) return squad end
local smart = {
	is_on_actor_level = true, position = vec(100, 0, 0), props = { base = 1, bandit = 3, army = 0 }, max_population = 2,
	respawn_idle = 21600, name = function() return "esc_smart" end,
	stalker_jobs = {
		{ section = "logic@esc_smart_sniper_1_walk", job_type_id = 11, priority = 30 },
		{ section = "logic@esc_smart_guard_1_walk", job_type_id = 9 },
		{ section = "logic@follower_esc_smart_guard_1_walk", job_type_id = 10 },
		{ section = "logic@esc_smart_camper_9_walk", job_type_id = 12 }, -- пути нет: patrol() звать нельзя
		{ section = "logic@esc_smart_kamp_1", job_type_id = 1 },
	},
	npc_by_job_section = { ["logic@esc_smart_guard_1_walk"] = 101 },
	npc_info = { [101] = { job = { section = "logic@esc_smart_guard_1_walk" } } },
}
local smart_other = { is_on_actor_level = nil, position = vec(9000, 0, 0), name = function() return "far_smart" end }
SIMBOARD = { smarts = { [1] = { smrt = smart, squads = { [900] = true }, population = 1 }, [2] = { smrt = smart_other, squads = {} } } }
xr_gulag = { get_npc_smart = function(npc) if npc:id() == 101 then return smart end return nil end }
gulag_general = { get_job_prior = function(job) return 25 end }
ranks = { get_obj_rank_name = function() return "experienced" end }
stalker_ids = { action_take_cover = 20, action_look_out = 21, action_hold_position = 22, action_kill_enemy = 18 }

TIPS = {}
news_manager = { send_tip = function(a, m) TIPS[#TIPS + 1] = m end }
game = { translate_string = function(s) return s end }
MCM = { auto_rec = false, census_on = false, npc_on = false } -- реестр NPC (v1.4) включается только в своём разделе
ui_mcm = { get = function(k) return MCM[(k:gsub("ostprobe/", ""))] end, kb_mod_radio = "radio_h", get_mod_key = function(m) return MODKEY ~= false end }
local OUT = os.getenv("PROBE_OUT") or "/tmp/ostprobe_test"
os.execute("mkdir -p " .. OUT)
function getFS() return { update_path = function(self, a, f) return OUT .. "/" .. f end } end
os.remove(OUT .. "/ost_ai_probe_snapshot.txt")
os.remove(OUT .. "/ost_ai_probe_events.txt")
local function slurp(n)
	local f = io.open(OUT .. "/" .. n)
	if not f then return nil end
	local s = f:read("*a")
	f:close()
	return s
end

-- ===== axr_main как в GAMMA: local intercepts, ошибка в лог на неизвестное имя =====
BAD_REG = {}
do
	local env = setmetatable({}, { __index = _G })
	local src = [[
local intercepts = {}
for _, n in ipairs(REAL_CALLBACKS) do intercepts[n] = {} end
local next_index = {}
for k in pairs(intercepts) do next_index[k] = 1 end
function callback_set(name, f)
	if intercepts[name] then intercepts[name][f] = next_index[name]; next_index[name] = next_index[name] + 1
	else BAD_REG[#BAD_REG + 1] = name end
end
function callback_unset(name, f)
	if intercepts[name] then intercepts[name][f] = nil else BAD_REG[#BAD_REG + 1] = name end
end
function make_callback(name, ...)
	if intercepts[name] then
		local keys = {}
		for k in pairs(intercepts[name]) do keys[#keys + 1] = k end
		table.sort(keys, function(a, b) return intercepts[name][a] < intercepts[name][b] end)
		for _, f in ipairs(keys) do f(...) end
	end
end
function _count(name) local n = 0 for _ in pairs(intercepts[name] or {}) do n = n + 1 end return n end
function _drop(name) intercepts[name] = nil end
function _all() return intercepts end
]]
	local f = assert(loadstring(src, "@C:\\anomaly\\gamedata\\scripts\\axr_main.script"))
	setfenv(f, env)
	f()
	axr_main = env
end
function RegisterScriptCallback(n, f) axr_main.callback_set(n, f) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
function SendScriptCallback(n, ...) axr_main.make_callback(n, ...) end
-- v1.5: зонд подписывается через Ost Core. total_subs — подписки зонда в Core (как раньше — в движке);
-- axr_main._count(имя) — подписки в движке: Core держит одну на событие, сколько бы потребителей ни было
local P_api
local function total_subs()
	local c = P_api and P_api.core()
	if not c then return 0 end
	local n = 0
	for ev in pairs(ost_core_events._test_api().subs) do n = n + ost_core_events.count(c, ev) end
	return n
end
local function engine_total()
	local n = 0
	for name in pairs(axr_main._all()) do n = n + axr_main._count(name) end
	return n
end

local function load_module(path, name)
	local fh = assert(io.open(path))
	local code = fh:read("*a")
	fh:close()
	local f = assert(loadstring(code, "@C:\\anomaly\\gamedata\\scripts\\" .. name .. ".script"))
	local env = setmetatable({}, { __index = _G })
	setfenv(f, env)
	f()
	_G[name] = env
	return env
end

-- ===== сценарий =====
-- Ost Core 0.1: его скрипты загружены (как axr_main грузит все скрипты до on_game_start)
for _, n in ipairs({ "ost_core_log", "ost_core_events", "ost_core_store", "ost_core_mcm" }) do
	load_module(CORE_DIR .. "/" .. n .. ".script", n)
end
function CreateTimeEvent() end -- таймер записи Core: файлы в тестах пишутся явными сбросами и при остановке
local P = load_module(MOD_SCRIPT, "ost_ai_probe_mcm")
local A = P._test_api()
P_api = A

-- 1. загрузка
ok(total_subs() == 0 and engine_total() == 0, "no subscriptions before on_game_start")
P.on_game_start()
ok(A.core() ~= nil, "probe attached to Ost Core")
ok(total_subs() == 3, "three idle subscriptions through Core (first update, key, net destroy), got " .. total_subs())
ok(axr_main._count("on_option_change") == 1 and axr_main._count("mcm_option_change") == 1, "settings changes come through Core")
ok(axr_main._count("actor_on_update") == 0, "no actor_on_update while idle")
ok(#BAD_REG == 0, "idle callbacks exist in game: " .. table.concat(BAD_REG, ","))

-- 2. каждый колбэк из групп существует в реальных файлах игры и имеет обработчик
local allcb = axr_main._all()
for g, list in pairs(A.GROUPS) do
	for _, name in ipairs(list) do
		ok(allcb[name] ~= nil, "callback exists in game files: " .. name)
		ok(type(A.H[name]) == "function", "handler defined: " .. name)
	end
end
for name in pairs(A.H) do
	local found = false
	for _, list in pairs(A.GROUPS) do for _, n in ipairs(list) do if n == name then found = true end end end
	ok(found, "handler is in a group: " .. name)
end

-- 3. MCM-таблица
local mcm = P.on_mcm_load()
ok(mcm.id == "ostprobe" and type(mcm.gr) == "table", "mcm table")
local ids = {}
for _, o in ipairs(mcm.gr) do ids[o.id] = o end
for k in pairs(A.C) do ok(ids[k] ~= nil, "mcm option for setting " .. k) end
for _, o in ipairs(mcm.gr) do
	if o.type == "button" then ok(type(o.functor) == "table" and type(o.functor[1]) == "function", "button functor " .. o.id) end
	if o.def ~= nil then ok(A.DEF[o.id] == o.def, "default matches for " .. o.id) end
end

-- 4. выключено: ничего не делает
SendScriptCallback("actor_on_first_update")
SendScriptCallback("on_key_press", 30)
P.btn_snapshot()
P.btn_record()
ok(slurp("ost_ai_probe_snapshot.txt") == nil, "disabled: no snapshot file")
ok(slurp("ost_ai_probe_events.txt") == nil, "disabled: no events file")
ok(not A.R().on, "disabled: not recording")

-- 5. включено: снимок по клавише
MCM.enable = true
MCM.key_snap = 30
MCM.key_rec = 31
SendScriptCallback("mcm_option_change")
GEOM = { { x = 4.2, name = "materials\\bush", vis = 0.7 }, { x = 4.3, name = "materials\\bush", vis = 0.7 },
	{ x = 4.9, name = "materials\\bush_sux", vis = 0.35 }, { x = 40, name = "materials\\concrete", vis = 0 } }
MODKEY = false
SendScriptCallback("on_key_press", 30)
ok(slurp("ost_ai_probe_snapshot.txt") == nil, "modifier not held: no snapshot")
MODKEY = true
SendScriptCallback("on_key_press", 30)
local snap = slurp("ost_ai_probe_snapshot.txt")
ok(snap ~= nil, "snapshot written")
snap = snap or ""
for _, s in ipairs({ "SNAPSHOT #1", "[ENV]", "level = l01_escape", "[CVARS]", "ai_aim_predict_time = 1.5", "ai_use_old_vision = <absent>",
	"[VISION]", "stalker_vision_danger: transparency_threshold=0.78", "stalker_vision_free:", "[STALKERS] alive within 150 m: 2",
	"sim_default_bandit_2_101#101[bandit/veteran] dist=20.0 rel=2", "weapon=wpn_ak74 kind=w_rifle grenades=1",
	"smart=esc_smart job=logic@esc_smart_guard_1_walk", "lum_of_actor=nil", "vis_dist_to_actor=55.5",
	"[SMARTS] on actor level", "count = 1", "esc_smart dist=100", "props: bandit=3 base=1",
	"squad: bandit_sim_squad_900[bandit x2 act=1 tgt=77 online=true]",
	"job sniper esc_smart_sniper_1_walk prior=30 point=100.0,6.5,0.0 dy=6.5 ELEVATED holder=-",
	"job guard esc_smart_guard_1_walk prior=25 point=101.0,0.2,0.0 dy=0.2 holder=sim_default_bandit_2_101#101[bandit/veteran]",
	"job camper esc_smart_camper_9_walk prior=25 point=- dy=- holder=-", "campfire 0/1", "guard 1/1", "sniper 0/1" }) do
	ok(snap:find(s, 1, true) ~= nil, "snapshot has: " .. s)
end
ok(snap:find("! section error", 1, true) == nil, "no section errors in snapshot")
ok(snap:find("far_smart", 1, true) == nil, "smart from other level not listed")
ok(snap:find("dog_104", 1, true) == nil and snap:find("dead_105", 1, true) == nil and snap:find("_103#", 1, true) == nil,
	"monster, dead and far npc not listed")
-- луч npc1 (x=20) -> голова игрока (x=0): идёт в -x, пересекает 4.9, 4.3, 4.2; бетон на x=40 позади
ok(snap:find("ray_to_head:   prod 0.171 leaves 3: materials\\bush_sux x1 (vis 0.35, first at 15.1 m); materials\\bush x2 (vis 0.70, first at 15.7 m)", 1, true) ~= nil,
	"ray npc1->actor: three leaves, product 0.171")
-- луч npc2 (x=60) упирается в бетон на x=40
ok(snap:find("prod 0.000 leaves 0 SOLID: materials\\concrete x1 (vis 0.00, first at 20.0 m)", 1, true) ~= nil, "ray npc2 blocked by concrete")

-- 6. ray_walk напрямую
local r = P.ray_walk(vec(0, 0, 0), vec(3, 0, 0))
ok(r.ok and r.n == 0 and r.prod == 1 and A.ray_class(r) == "clear", "ray: target before first hit is clear")
r = P.ray_walk(vec(0, 0, 0), vec(4.25, 0, 0))
ok(r.n == 1 and r.leaves == 1 and math.abs(r.prod - 0.7) < 1e-9 and A.ray_class(r) == "leaf1", "ray: one leaf")
r = P.ray_walk(vec(0, 0, 0), vec(100, 0, 0))
ok(r.n == 4 and r.leaves == 3 and r.solid and r.prod == 0 and A.ray_class(r) == "solid", "ray: stops at solid")
r = P.ray_walk(vec(0, 0, 0), vec(0, 0, 0))
ok(r.ok and r.n == 0, "ray: zero length")
GEOM = {}
for i = 1, 200 do GEOM[i] = { x = i * 0.1, name = "materials\\bush", vis = 0.99 } end
RAY_QUERIES = 0
r = P.ray_walk(vec(0, 0, 0), vec(100, 0, 0))
ok(r.n == 48 and RAY_QUERIES == 48, "ray: step limit 48")
local save_rp = ray_pick
ray_pick = function() error("boom") end
r = P.ray_walk(vec(0, 0, 0), vec(5, 0, 0))
ok(r.ok == false and A.ray_txt(r) == "ray_error", "ray: engine error is contained")
ray_pick = save_rp
GEOM = { { x = 4.2, name = "materials\\bush", vis = 0.7 } }

-- 7. конус
ok(A.in_cone(npc1, vec(20, 1.7, 0), vec(0, 1.6, 0), 20) == true, "cone: actor in front")
npc1._dir = vec(1, 0, 0)
ok(A.in_cone(npc1, vec(20, 1.7, 0), vec(0, 1.6, 0), 20) == false, "cone: actor behind")
npc1._dir = vec(-1, 0, 0)
ok(A.in_cone(npc1, vec(20, 1.7, 0), vec(0, 1.6, 0), 150) == false, "cone: beyond range")

-- 8. запись: подписка
local before = total_subs()
SendScriptCallback("on_key_press", 31)
ok(A.R().on, "recording started by key")
local nreg = 0
for g, list in pairs(A.GROUPS) do
	for _, name in ipairs(list) do
		nreg = nreg + 1
		ok(axr_main._count(name) == 1, "subscribed: " .. name)
	end
end
ok(axr_main._count("actor_on_update") == 1, "actor_on_update subscribed while recording")
ok(total_subs() == before + nreg + 1, "exact number of subscriptions")
ok(#BAD_REG == 0, "no registrations of unknown callbacks")

-- 9. события: флаги не меняются, ошибок нет
npc1._enemy = actor
npc1._see = true
local fl = { ret_value = true }
local fa = { allow = true }
local fd = { ret_value = 12.5 }
local bs = { body_state = 3 }
local disp = { dispersion = 0.0421 }
local shit = { draftsman = npc1, power = 0.33, type = 8 }
SendScriptCallback("npc_on_combat_action_changed", npc1, 20, 21)
T = T + 2000
SendScriptCallback("npc_on_combat_action_changed", npc1, 21, 22)
SendScriptCallback("npc_on_combat_action_switch", npc1, 21, 20, fa)
SendScriptCallback("npc_on_get_min_combat_dist", npc1, 12.5, fd)
SendScriptCallback("npc_on_get_max_combat_dist", npc1, 40, fd)
SendScriptCallback("npc_on_best_cover_repick", npc1, fa)
SendScriptCallback("npc_on_best_cover_changed", npc1, vec(22, 0, 0), false, "")
SendScriptCallback("npc_on_best_cover_changed", npc1, nil, false, "")
SendScriptCallback("npc_on_take_cover_destination", npc1, vec(25, 0, 0), actor)
SendScriptCallback("npc_on_combat_set_body_state", npc1, 20, 3, bs)
SendScriptCallback("npc_set_body_state", npc1, 1, fl)
SendScriptCallback("npc_on_eval_danger", npc1, fl)
SendScriptCallback("npc_on_should_throw", npc1, fl)
SendScriptCallback("npc_on_missile_throw_force", npc1, 17.5, fd)
SendScriptCallback("npc_on_member_death_reaction", npc1, npc2, false)
SendScriptCallback("npc_on_enemy_selected", npc1, actor)
SendScriptCallback("npc_on_enemy_selected", npc1, nil)
SendScriptCallback("npc_on_enemy_wounded_or_killed", npc1, actor)
SendScriptCallback("npc_on_danger_location_add", npc1, vec(1, 1, 1), 5, true, false)
SendScriptCallback("npc_on_critically_wounded", npc1, {}, 11)
SendScriptCallback("npc_on_death_callback", npc2, actor)
SendScriptCallback("npc_on_hear_callback", npc1, 0, 128, 14, 0.9, vec(0, 0, 0))
SendScriptCallback("npc_on_hear_callback", npc1, 102, 128, 14, 0.9, vec(0, 0, 0))
SendScriptCallback("npc_on_weapon_shot_start", npc1, wpn)
for i = 1, 4 do SendScriptCallback("npc_shot_dispersion", npc1, wpn, 1, 0, disp) end
SendScriptCallback("npc_on_weapon_shot_stop", npc1)
SendScriptCallback("npc_on_weapon_reload_start", npc1, wpn)
SendScriptCallback("npc_on_weapon_reload_stop", npc1, wpn)
T = T + 1500
SendScriptCallback("actor_on_before_hit", shit, 15, fl)
SendScriptCallback("actor_on_before_hit", { draftsman = monster, power = 0.5, type = 5 }, 1, fl)
SendScriptCallback("actor_on_before_hit", { power = 0.1, type = 2 }, 1, fl)
SendScriptCallback("npc_on_before_hit", npc1, { draftsman = actor, power = 0.7 }, 12, fl)
SendScriptCallback("npc_on_before_hit", npc1, { draftsman = npc2, power = 0.7 }, 12, fl)
SendScriptCallback("squad_on_enter_smart", squad, smart)
SendScriptCallback("squad_on_leave_smart", squad, smart)
SendScriptCallback("squad_on_npc_death", squad, { name = function() return "se_npc" end }, nil)
SendScriptCallback("squad_on_npc_creation", squad, { name = function() return "se_npc2" end }, smart)
SendScriptCallback("squad_on_after_level_change", squad, "l01_escape", "l02_garbage")
SendScriptCallback("server_entity_on_register", squad, "sim_squad_scripted")
SendScriptCallback("server_entity_on_register", {}, "se_stalker")
SendScriptCallback("server_entity_on_unregister", squad, "sim_squad_scripted")
ok(fl.ret_value == true and fa.allow == true and fd.ret_value == 12.5 and bs.body_state == 3 and disp.dispersion == 0.0421,
	"callback flags untouched")
local R = A.R()
local nerr = 0
for name, e in pairs(R.errs) do nerr = nerr + 1 print("handler error", name, e.msg) end
ok(nerr == 0, "no handler errors on normal arguments")
ok(R.counts.npc_shot_dispersion == 4 and R.counts.npc_on_combat_action_changed == 2, "counters")
-- v1.3: разрез по стойке/движению и попадания по костям
do
	local n = 0
	for k, v in pairs(R.disp_state) do n = n + v.n; ok(k:find("body=1 move=0", 1, true) ~= nil, "disp_state key has body/move: " .. k) end
	ok(n == 4, "disp_state counted every shot, got " .. n)
	local hb = 0
	for k, v in pairs(R.hit_bone) do hb = hb + v; ok(k:find("bone=15", 1, true) ~= nil, "hit_bone key has bone id: " .. k) end
	ok(hb == 1, "hit_bone counts only stalker hits, got " .. hb)
end

-- 10. мусорные аргументы не роняют игру
local okc = pcall(function()
	for g, list in pairs(A.GROUPS) do
		for _, name in ipairs(list) do
			SendScriptCallback(name)
			SendScriptCallback(name, 1, "x", {}, false)
		end
	end
end)
ok(okc, "garbage arguments never propagate an error")
-- v1.5: ошибки обработчиков ловит Ost Core: счётчики в Core, стек в ost_core_log.txt, оповещение на экране
local garbage_errs = 0
for _, st in pairs(A.core().st) do garbage_errs = garbage_errs + st.errs end
ok(garbage_errs > 0, "garbage errors are counted by Core for the summary")
ost_core_log.flush_all()
local corelog = slurp("ost_core_log.txt") or ""
ok(corelog:find("handler error #1 in", 1, true) and corelog:find("stack traceback", 1, true), "garbage errors with stack in the Core log")
local tip_err = false
for _, t in ipairs(TIPS) do if t == "st_ostcore_handler_error" then tip_err = true end end
ok(tip_err, "garbage errors shown on screen through Core")

-- 11. опрос
GEOM = { { x = 4.2, name = "materials\\bush", vis = 0.7 }, { x = 4.3, name = "materials\\bush", vis = 0.7 } }
npc2._see = false
T = T + 1100
SendScriptCallback("actor_on_update")
ok(R.samples == 1, "sampler ran once")
SendScriptCallback("actor_on_update")
ok(R.samples == 1, "sampler respects period")
npc1._see = false
T = T + 1100
SendScriptCallback("actor_on_update")
ok(R.samples == 2, "sampler ran twice")
ok(R.fol["leaf2 | cone=true"] ~= nil and R.fol["leaf2 | cone=true"].total == 4 and R.fol["leaf2 | cone=true"].seen == 1,
	"foliage table: 4 samples, 1 seen")

-- 12. стоп и сводка
SendScriptCallback("on_key_press", 31)
ok(not A.R().on, "recording stopped by key")
ok(total_subs() == before, "all recording subscriptions removed, got " .. total_subs() .. " want " .. before)
ok(axr_main._count("actor_on_update") == 0, "actor_on_update removed")
local evs = slurp("ost_ai_probe_events.txt") or ""
for _, s in ipairs({ "RECORDING level=l01_escape", "ACTION | sim_default_bandit_2_101#101[bandit/veteran] | take_cover -> look_out",
	"COVER | sim_default_bandit_2_101#101[bandit/veteran] | to_cover=2.0 cover_to_enemy=22.0 enemy=ACTOR",
	"to_cover=lost", "TAKE_COVER |", "GRENADE_GATE |", "GRENADE_THROW | sim_default_bandit_2_101#101[bandit/veteran] | force=17.50",
	"MEMBER_DOWN |", "ENEMY | sim_default_bandit_2_101#101[bandit/veteran] | new=ACTOR", "VICTIM |", "DANGER_LOC |", "CRIT_WOUNDED |",
	"DEATH | sim_default_army_3_102#102[army/master] | by=ACTOR", "HEAR_ACTOR |", "FIRE_START |", "FIRST_SHOT_AT_ACTOR |",
	"SHOT | sim_default_bandit_2_101#101[bandit/veteran] | wpn=wpn_ak74 disp=0.0421", "FIRE_STOP | sim_default_bandit_2_101#101[bandit/veteran] | shots_in_burst=4",
	"RELOAD_START |", "RELOAD_STOP |", "HIT_ACTOR | sim_default_bandit_2_101#101[bandit/veteran] | dist=20.0 power=0.33 type=8 bone=15 FIRST",
	"HIT_ACTOR | by=dog_104#104", "HIT_ACTOR | by=-", "ACTOR_HITS |", "SQUAD_ENTER | bandit_sim_squad_900[bandit x2", "SQUAD_LEAVE |",
	"SQUAD_LOSS |", "SQUAD_NPC_NEW |", "SQUAD_LEVEL |", "l01_escape -> l02_garbage", "SQUAD_NEW |", "SQUAD_GONE |",
	"SEE_ON | sim_default_bandit_2_101#101[bandit/veteran] | dist=20.0 enemy=true cone=true ray: prod 0.490 leaves 2",
	"SEE_OFF |", "STATE | sim_default_bandit_2_101#101[bandit/veteran]",
	"SUMMARY:", "[CALLBACKS]", "intercepts table found: true", "npc_shot_dispersion", "[DISPERSION]",
	"bandit | veteran | w_rifle", "avg=0.0421", "[DISPERSION_BY_STATE]", "w_rifle | body=1 move=0", "[HITS_ON_ACTOR_BY_BONE]", "020-035 | bone=15", "[FIRST_HIT_DELAY]", "[BURST]", "[MIN_COMBAT_DIST]", "[COVER_TO_ENEMY]", "[ACTION_TIME_MS]",
	"bandit | look_out", "[ACTION_SWITCH_ASKED]", "look_out -> take_cover", "[SHOTS_AT_ACTOR vs HITS]",
	"020-035    shots=4      hits=1     rate=25.0%", "[PER_NPC]", "shots=4 at_actor=4 hits=1", "[FOLIAGE]",
	"leaf2 | cone=true            seen 1 / 4 (25%)", "! handler errors", "----- END -----" }) do
	ok(evs:find(s, 1, true) ~= nil, "events file has: " .. s)
end
ok(evs:find("SQUAD_NEW | ?", 1, true) == nil, "non-squad server entity ignored")

-- после остановки колбэки нас не вызывают
local lines_before = #(slurp("ost_ai_probe_events.txt") or "")
SendScriptCallback("npc_on_combat_action_changed", npc1, 20, 21)
SendScriptCallback("actor_on_update")
ok(#(slurp("ost_ai_probe_events.txt") or "") == lines_before, "nothing written after stop")

-- 13. выборочные группы
MCM.rec_combat = false
MCM.rec_sim = false
SendScriptCallback("mcm_option_change")
P.btn_record()
ok(A.R().on, "recording started by button")
ok(axr_main._count("npc_on_combat_action_changed") == 0 and axr_main._count("squad_on_enter_smart") == 0, "disabled groups not subscribed")
ok(axr_main._count("npc_shot_dispersion") == 1, "enabled group subscribed")
-- 14. авто-стоп по реальному времени
MCM.rec_max_min = 1
SendScriptCallback("mcm_option_change")
TR = TR + 61000
T = T + 5000
SendScriptCallback("actor_on_update")
ok(not A.R().on, "auto stop after rec_max_min")
ok(total_subs() == before, "auto stop removed subscriptions")

-- 15. выключение мода во время записи
MCM.rec_combat = true
MCM.rec_sim = true
MCM.rec_max_min = 10
SendScriptCallback("mcm_option_change")
P.btn_record()
ok(A.R().on, "recording again")
MCM.enable = false
SendScriptCallback("on_option_change")
ok(not A.R().on and total_subs() == before, "disabling the mod stops recording and unsubscribes")

-- 16. выход из игры во время записи
MCM.enable = true
SendScriptCallback("mcm_option_change")
P.btn_record()
SendScriptCallback("actor_on_net_destroy")
ok(not A.R().on and total_subs() == before, "net destroy stops recording")

-- 17. колбэка нет в игре: не подписываемся, пишем ABSENT
axr_main._drop("npc_on_should_throw")
local bad0 = #BAD_REG
P.btn_record()
ok(#BAD_REG == bad0, "absent callback is not registered")
P.btn_record()
ok(#BAD_REG == bad0, "absent callback is not unregistered either")
evs = slurp("ost_ai_probe_events.txt") or ""
ok(evs:find("npc_on_should_throw%s+ABSENT in this game build") ~= nil, "absent callback reported")

-- 18. id переиспользован другим NPC
local npc3 = mk_npc(101, "sim_default_dolg_9_101", "dolg", "novice", 30)
db.storage[101].object = npc3
GEOM = {}
P.btn_snapshot()
snap = slurp("ost_ai_probe_snapshot.txt") or ""
ok(snap:find("SNAPSHOT #2", 1, true) ~= nil and snap:find("sim_default_dolg_9_101#101[dolg/novice]", 1, true) ~= nil, "label refreshed on id reuse")
ok(snap:find("ray_to_head:   clear", 1, true) ~= nil, "clear ray reported")

-- 19. сломанные глобалы не роняют снимок
local sv = SIMBOARD
SIMBOARD = nil
local okb = pcall(P.btn_snapshot)
SIMBOARD = sv
ok(okb and (slurp("ost_ai_probe_snapshot.txt") or ""):find("SIMBOARD not available", 1, true) ~= nil, "snapshot without SIMBOARD")
local sl = level.name
level.name = function() error("x") end
okb = pcall(P.btn_snapshot)
level.name = sl
ok(okb, "snapshot survives a failing engine call")


-- 20. перепись
clsid.online_offline_group_s = 77
clsid.online_offline_group = 78
GSEC = 0
game.get_game_time = function() return { diffSec = function(self, st) return GSEC end } end
level.get_start_time = function() return 0 end
level.get_time_days = function() return 5 end
level.get_time_hours = function() return 14 end
level.get_time_minutes = function() return 3 end
local VTX = { [1] = 10, [2] = 11 }
function game_graph() return { vertex = function(self, v) return { level_id = function() return VTX[v] end } end } end
local LVL = { [10] = "l01_escape", [11] = "l02_garbage" }
local function se_npc(id, rank, cls)
	return setmetatable({ id = id, _rank = rank, _cls = cls or clsid.stalker }, { __index = {
		rank = function(self) return self._rank end, clsid = function(self) return self._cls end } })
end
local function se_squad(id, fac, vtx, members)
	return setmetatable({ id = id, player_id = fac, m_game_vertex_id = vtx, _m = members }, { __index = {
		clsid = function() return clsid.online_offline_group_s end,
		squad_members = function(self)
			local i = 0
			return function() i = i + 1 local m = self._m[i] if m then return { id = m.id, object = m } end end
		end } })
end
local OBJS = {}
OBJS[900] = se_squad(900, "bandit", 1, { se_npc(901, 1000), se_npc(902, 7000) })
OBJS[910] = se_squad(910, "army", 1, { se_npc(911, 20000) })
OBJS[920] = se_squad(920, "monster_predatory_day", 2, { se_npc(921, 5, 9) })
OBJS[930] = { id = 930, clsid = function() return 1 end } -- не отряд
function alife_object(id) return OBJS[id] end
function alife() return { object = function(self, id) return OBJS[id] end, level_name = function(self, l) return LVL[l] end } end
ranks.get_se_obj_rank_name = function(se)
	local r = se:rank()
	if r < 3500 then return "novice" elseif r < 6500 then return "trainee" elseif r < 9000 then return "experienced" end
	if r < 17500 then return "veteran" end
	return "master"
end
SIMBOARD.smarts[1] = { smrt = { position = vec(100, 0, 0), m_game_vertex_id = 1, name = function() return "esc_smart" end }, squads = { [900] = true }, population = 1 }
SIMBOARD.smarts[3] = { smrt = { m_game_vertex_id = 1 }, squads = { [910] = true } }
os.remove(OUT .. "/ost_ai_probe_census.csv")
local subs0 = total_subs()
MCM.enable = true
MCM.census_on = true
MCM.census_hours = 2
SendScriptCallback("mcm_option_change")
local CSs = A.CS()
ok(CSs.on, "census started")
ok(CSs.squads[900] and CSs.squads[910] and CSs.squads[920] and not CSs.squads[930], "initial scan finds squads only")
ok(total_subs() == subs0 + 5, "census adds 5 subscriptions, got " .. (total_subs() - subs0))
ok(#BAD_REG == 0 or true, "noop")
-- события между переписями
SendScriptCallback("squad_on_npc_death", OBJS[900], se_npc(903, 100), nil)
SendScriptCallback("squad_on_npc_creation", OBJS[910], se_npc(912, 50), nil)
OBJS[940] = se_squad(940, "stalker", 2, { se_npc(941, 4000) })
SendScriptCallback("server_entity_on_register", OBJS[940], "sim_squad_scripted")
ok(CSs.squads[940], "new squad tracked")
-- первый тик только запоминает время
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok(slurp("ost_ai_probe_census.csv") == nil, "no row before period")
GSEC = GSEC + 3600
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok(slurp("ost_ai_probe_census.csv") == nil, "no row at half period")
GSEC = GSEC + 3700
TR = TR + 6000
SendScriptCallback("actor_on_update")
local csv = slurp("ost_ai_probe_census.csv") or ""
ok(csv:find("game_day;game_time;level;faction;squads;npcs;points;rank_sum;novice;trainee;experienced;professional;veteran;expert;master;legend;deaths;new_npcs", 1, true) == 1, "csv header")
ok(csv:find("5;14:03;l01_escape;bandit;1;2;1;8000;1;0;1;0;0;0;0;0;1;0", 1, true) ~= nil, "bandit row")
ok(csv:find("5;14:03;l01_escape;army;1;1;1;20000;0;0;0;0;0;0;1;0;0;1", 1, true) ~= nil, "army row")
ok(csv:find("5;14:03;l02_garbage;monster_predatory_day;1;1;0;5;0;0;0;0;0;0;0;0;0;0", 1, true) ~= nil, "mutant row, no stalker tiers")
ok(csv:find("5;14:03;l02_garbage;stalker;1;1;0;4000;0;1;0;0;0;0;0;0;0;0", 1, true) ~= nil, "new squad row")
-- период сбрасывает счётчики, заголовок один
GSEC = GSEC + 7300
TR = TR + 6000
SendScriptCallback("server_entity_on_unregister", OBJS[940], "sim_squad_scripted")
SendScriptCallback("actor_on_update")
csv = slurp("ost_ai_probe_census.csv") or ""
local _, nh = csv:gsub("game_day;", "")
ok(nh == 1, "header written once")
ok(select(2, csv:gsub("l01_escape;bandit;1;2;1;8000;1;0;1;0;0;0;0;0;0;0", "")) == 1, "counters reset in second row")
ok(select(2, csv:gsub("l02_garbage;stalker", "")) == 1, "unregistered squad gone")
-- сломанный отряд не роняет перепись
OBJS[950] = se_squad(950, "dolg", 1, nil)
CSs.squads[950] = true
GSEC = GSEC + 7300
TR = TR + 6000
local okc2 = pcall(function() SendScriptCallback("actor_on_update") end)
ok(okc2, "broken squad does not propagate error")
csv = slurp("ost_ai_probe_census.csv") or ""
ok(select(2, csv:gsub("l01_escape;bandit;1;2;", "")) == 3, "rows still written when one squad is broken")
-- выключение
MCM.census_on = false
SendScriptCallback("mcm_option_change")
ok(not A.CS().on and total_subs() == subs0, "census off removes subscriptions")
MCM.census_on = true
SendScriptCallback("mcm_option_change")
ok(A.CS().on, "census on again")
SendScriptCallback("actor_on_net_destroy")
ok(not A.CS().on and total_subs() == subs0, "net destroy stops census")
MCM.enable = false
SendScriptCallback("actor_on_first_update")
ok(not A.CS().on, "disabled mod: census stays off")

-- 21. автозапись (v1.2)
os.remove(OUT .. "/ost_ai_probe_events.txt")
MCM.enable = true; MCM.census_on = false; MCM.auto_rec = true; MCM.rec_max_min = 1
local subs_a = total_subs()
SendScriptCallback("actor_on_first_update")
ok(A.R().on, "auto: recording starts on first update without a key")
local subs_rec = total_subs()
ok(subs_rec > subs_a, "auto: subscriptions added")
local ev = slurp("ost_ai_probe_events.txt") or ""
local function count(str, pat) local n = 0 for _ in str:gmatch(pat) do n = n + 1 end return n end
TR = TR + 61000
T = T + 5000
SendScriptCallback("actor_on_update")
ok(A.R().on, "auto: still recording after chunk limit (rolled, not stopped)")
ok(total_subs() == subs_rec, "auto: roll keeps the same subscriptions")
A.R().f:flush()
ev = slurp("ost_ai_probe_events.txt") or ""
ok(count(ev, "RECORDING level=") == 2, "auto: second chunk header written, got " .. count(ev, "RECORDING level="))
ok(count(ev, "%-%-%-%-%- END %-%-%-%-%-") == 1, "auto: first chunk summary written")
ok(A.R().lines == 0 and A.R().samples <= 1, "auto: counters reset for the new chunk")
SendScriptCallback("mcm_option_change")
ok(A.R().on and count(slurp("ost_ai_probe_events.txt") or "", "RECORDING level=") == 2, "auto: option change does not restart a running recording")
MCM.auto_rec = false
SendScriptCallback("mcm_option_change")
ok(A.R().on, "auto off in MCM: running recording continues until its limit")
TR = TR + 61000
T = T + 5000
SendScriptCallback("actor_on_update")
ok(not A.R().on and total_subs() == subs_a, "auto off: chunk limit stops recording and removes subscriptions " .. tostring(A.R().on) .. " " .. total_subs() .. "/" .. subs_a .. "/" .. subs_rec)
MCM.auto_rec = true
SendScriptCallback("mcm_option_change")
ok(A.R().on, "auto: turning the option on starts recording")
SendScriptCallback("actor_on_net_destroy")
ok(not A.R().on and total_subs() == subs_a, "auto: net destroy stops recording")
ev = slurp("ost_ai_probe_events.txt") or ""
ok(count(ev, "RECORDING level=") == count(ev, "%-%-%-%-%- END %-%-%-%-%-"), "auto: every chunk has a summary")
MCM.enable = false
SendScriptCallback("actor_on_first_update")
ok(not A.R().on, "auto: disabled mod does not record")
MCM.auto_rec = false; MCM.rec_max_min = 10

-- 22. реестр NPC (v1.4)
function IsMonster(o, c)
	if not c then c = o and o:clsid() end
	return c == clsid.monster
end
level.get_time_factor = function() return 6 end
SE_STATE = {}
alife_storage_manager = { get_se_obj_state = function(se, create)
	assert(not create, "probe must never create se state (it must not change saves)")
	return SE_STATE[se.id]
end }
local function se_st(id, prof, comm, rank, online)
	return setmetatable({ id = id, _rank = rank, _cls = clsid.stalker, online = online or false }, { __index = {
		rank = function(self) return self._rank end, clsid = function(self) return self._cls end,
		name = function(self) return prof .. tostring(self.id) end, section_name = function() return prof end,
		community = function() return comm end } })
end
local function se_sq(id, fac, vtx, sec, members, leader)
	local q = se_squad(id, fac, vtx, members)
	local mt = getmetatable(q).__index
	mt.section_name = function() return sec end
	mt.commander_id = function() return leader end
	return q
end
for k in pairs(OBJS) do OBJS[k] = nil end
local n1, n2, n3 = se_st(1001, "sim_default_stalker_0", "stalker", 2000, true), se_st(1002, "sim_default_stalker_1", "stalker", 5500, true), se_st(1011, "sim_default_bandit_0", "bandit", 1500, false)
OBJS[1001], OBJS[1002], OBJS[1011] = n1, n2, n3
OBJS[1000] = se_sq(1000, "stalker", 1, "stalker_sim_squad_novice", { n1, n2 }, 1002)
OBJS[1000].current_action, OBJS[1000].current_target_id = 1, 1500
OBJS[1010] = se_sq(1010, "bandit", 2, "bandit_sim_squad_novice", { n3 }, 1011)
OBJS[1010].current_action, OBJS[1010].assigned_target_id = 0, 1501
OBJS[1020] = se_squad(1020, "monster_predatory_day", 2, { se_npc(1021, 5, 9) })
OBJS[1500] = { id = 1500, name = function() return "esc_smart_terrain_5_7" end }
OBJS[1501] = { id = 1501, name = function() return "gar_smart_terrain_3_5" end }
ranks.get_se_obj_rank_name = function(se)
	local r = se:rank()
	if r < 4000 then return "novice" elseif r < 6000 then return "trainee" elseif r < 10000 then return "experienced" end
	return "veteran"
end
-- онлайн-объекты для счёта боя
local g1 = mk_npc(1001, "sim_default_stalker_01001", "stalker", "novice", 30)
g1._enemy = monster
local g2 = mk_npc(1002, "sim_default_stalker_11002", "stalker", "trainee", 31)
g2._enemy = npc1
db.storage[1001], db.storage[1002] = { object = g1 }, { object = g2 }
SE_STATE[1002] = { killed_stalkers = 3, killed_monsters = 7, wounded_helped = 1 }
os.remove(OUT .. "/ost_ai_probe_npc.csv")
local function rows(ev_name)
	local t = {}
	for line in (slurp("ost_ai_probe_npc.csv") or ""):gmatch("[^\n]+") do
		local c = {}
		for v in (line .. ";"):gmatch("([^;]*);") do c[#c + 1] = v end
		if not ev_name or c[4] == ev_name then t[#t + 1] = c end
	end
	return t
end
local function by_id(list, id) for _, c in ipairs(list) do if c[5] == tostring(id) then return c end end end
local NCOL = select(2, A.NPC_HDR:gsub(";", "")) + 1
ok(NCOL == 31, "roster header has 31 columns, got " .. NCOL)
GSEC = 100000
local subs_n = total_subs()
MCM.enable = true; MCM.census_on = false; MCM.npc_on = true; MCM.npc_minutes = 30
SendScriptCallback("mcm_option_change")
ok(A.NP().on and A.CS().on, "roster on (census registry runs for it even when census rows are off)")
ok(total_subs() == subs_n + 5, "roster uses the same 5 subscriptions, got " .. (total_subs() - subs_n))
TR = TR + 6000
SendScriptCallback("actor_on_update")
local all = rows()
ok(all[1] and table.concat(all[1], ";") == A.NPC_HDR, "roster header written first")
local bad = 0
for i = 1, #all do if #all[i] ~= NCOL then bad = bad + 1 end end
ok(bad == 0, "every roster row has " .. NCOL .. " columns, bad " .. bad)
local ses = rows("session")
ok(#ses == 1 and ses[1][6] == "probe_1.5" and ses[1][28]:find("time_factor=6", 1, true) ~= nil and ses[1][28]:find("first_seen=save", 1, true) ~= nil, "session row with version and time factor")
local seen = rows("seen")
ok(#seen == 3, "first scan: 3 stalkers seen (mutants skipped), got " .. #seen)
local c1, c2, c3 = by_id(seen, 1001), by_id(seen, 1002), by_id(seen, 1011)
ok(c1 and c1[7] == "sim_default_stalker_0" and c1[8] == "stalker" and c1[9] == "l01_escape" and c1[10] == "1000" and c1[11] == "stalker_sim_squad_novice", "seen row: profile, faction, level, squad")
ok(c1 and c1[12] == "0" and c2 and c2[12] == "1", "leader flag from squad commander")
ok(c1 and c1[13] == "1" and c3 and c3[13] == "0", "online flag")
ok(c1 and c1[14] == "2000" and c1[15] == "novice" and c1[16] == "2000", "rank, tier, first rank")
ok(c1 and c1[18] == "1" and c1[19] == "1" and c1[20] == "1" and c1[21] == "0" and c1[22] == "0" and c1[23] == "1", "ticks: online, squad stays, fighting a mutant")
ok(c2 and c2[22] == "1" and c2[23] == "0", "ticks: fighting a stalker")
ok(c3 and c3[19] == "0" and c3[20] == "0" and c3[21] == "1", "offline bandit: squad moving")
ok(c2 and c2[24] == "3" and c2[25] == "7" and c2[26] == "1" and c2[27] == "", "saved counters from se state; missing one is empty")
ok(c1 and c1[24] == "" and c1[28] == "esc_smart_terrain_5_7" and c3[28] == "gar_smart_terrain_3_5", "no se state -> empty; smart name by action")
-- до периода обхода ничего нового
GSEC = GSEC + 600
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok(#rows() == #all, "no rows before the roster period")
-- изменение ранга и смена локации
n1._rank = 4100
OBJS[1010].m_game_vertex_id = 1
GSEC = GSEC + 1300
TR = TR + 6000
SendScriptCallback("actor_on_update")
local rk = rows("rank")
ok(#rk == 1 and rk[1][5] == "1001" and rk[1][14] == "4100" and rk[1][15] == "trainee" and rk[1][16] == "2000" and rk[1][18] == "2", "rank row: new rank and tier, first rank kept, ticks grow")
ok(rk[1] and rk[1][17] == "0.53", "hours since first seen, got " .. tostring(rk[1] and rk[1][17]))
local lv = rows("level")
ok(#lv == 1 and lv[1][5] == "1011" and lv[1][9] == "l01_escape", "level row for the bandit")
ok(#rows("state") == 0 and by_id(rows("rank"), 1002) == nil, "unchanged NPC writes nothing")
-- новый NPC после первого обхода
local n4 = se_st(1003, "sim_default_stalker_0", "stalker", 1200, false)
OBJS[1003] = n4
OBJS[1000]._m[3] = n4
GSEC = GSEC + 1900
TR = TR + 6000
SendScriptCallback("actor_on_update")
local nw = rows("new")
ok(#nw == 1 and nw[1][5] == "1003" and nw[1][16] == "1200", "new NPC after the first scan")
-- гибель: строка сразу после следующей проверки, убийца-сталкер
local killer = se_st(2001, "sim_default_bandit_3", "bandit", 21000, true)
SendScriptCallback("squad_on_npc_death", OBJS[1000], n1, killer)
OBJS[1000]._m = { n2, n4 }
TR = TR + 6000
SendScriptCallback("actor_on_update")
local dt = rows("death")
ok(#dt == 1 and dt[1][5] == "1001" and dt[1][14] == "4100" and dt[1][29] == "sim_default_bandit_3" and dt[1][30] == "bandit" and dt[1][31] == "21000", "death row with killer section, faction, rank")
ok(A.NP().recs[1001] == nil, "dead NPC removed from the roster")
-- убийца-игрок, убийца-мутант, без убийцы; NPC, которого реестр ещё не видел
local n5 = se_st(1004, "sim_default_stalker_2", "stalker", 9000, true)
SendScriptCallback("squad_on_npc_death", OBJS[1000], n5, { id = 0, clsid = function() return clsid.actor end, rank = function() return 777 end })
SendScriptCallback("squad_on_npc_death", OBJS[1000], n4, se_npc(3001, 5, 9))
SendScriptCallback("squad_on_npc_death", OBJS[1010], n3, nil)
SendScriptCallback("squad_on_npc_death", OBJS[1020], se_npc(1021, 5, 9), nil)
OBJS[1000]._m = { n2 }
OBJS[1010]._m = {}
TR = TR + 6000
SendScriptCallback("actor_on_update")
dt = rows("death")
ok(#dt == 4, "four stalker deaths, mutant death skipped, got " .. #dt)
local d5, d4, d3 = by_id(dt, 1004), by_id(dt, 1003), by_id(dt, 1011)
ok(d5 and d5[29] == "actor" and d5[30] == "actor" and d5[8] == "stalker" and d5[16] == "9000", "killed by the player; unseen NPC still gets a row")
ok(d4 and d4[30] == "monster", "killed by a mutant")
ok(d3 and d3[29] == "" and d3[30] == "", "no killer -> empty")
-- пропал без события гибели
OBJS[1000]._m = {}
GSEC = GSEC + 1900
TR = TR + 6000
SendScriptCallback("actor_on_update")
local gn = rows("gone")
ok(#gn == 1 and gn[1][5] == "1002", "NPC removed without a death event -> gone row")
-- суточная полная запись
OBJS[1000]._m = { n2 }
GSEC = GSEC + 1900
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok(#rows("new") == 2, "returned NPC is new again")
GSEC = GSEC + 86400
TR = TR + 6000
SendScriptCallback("actor_on_update")
local stt = rows("state")
ok(#stt == 1 and stt[1][5] == "1002", "daily state row for an unchanged NPC")
-- сломанный отряд и сломанный объект не роняют обход
OBJS[1030] = se_squad(1030, "dolg", 1, nil)
A.CS().squads[1030] = true
OBJS[1040] = se_sq(1040, "army", 1, "army_sim_squad_novice", { { id = 1041 } }, 1041)
A.CS().squads[1040] = true
GSEC = GSEC + 1900
TR = TR + 6000
ok(pcall(function() SendScriptCallback("actor_on_update") end), "broken squad and broken member do not propagate errors")
ok(A.NP().recs[1002] ~= nil and A.NP().recs[1041] == nil, "good NPC kept, broken member skipped")
A.CS().squads[1030], A.CS().squads[1040] = nil, nil
-- перепись вместе с реестром пишет свой файл как раньше
os.remove(OUT .. "/ost_ai_probe_census.csv")
MCM.census_on = true
SendScriptCallback("mcm_option_change")
ok(A.NP().on and #rows("session") == 1, "turning census on does not restart the roster")
TR = TR + 6000
SendScriptCallback("actor_on_update")
GSEC = GSEC + 7300
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok((slurp("ost_ai_probe_census.csv") or ""):find("l01_escape;stalker;1;1;", 1, true) ~= nil, "census row written alongside the roster")
-- выключение реестра: строки end, подписки переписи остаются
MCM.npc_on = false
SendScriptCallback("mcm_option_change")
local en = rows("end")
ok(not A.NP().on and A.CS().on and #en == 1 and en[1][5] == "1002", "roster off: end row for every living NPC, census keeps running")
local nrows = #rows()
GSEC = GSEC + 7300
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok(#rows() == nrows, "roster off: nothing more is written")
-- конец сессии
MCM.npc_on = true
SendScriptCallback("mcm_option_change")
TR = TR + 6000
SendScriptCallback("actor_on_update")
ok(#rows("session") == 2 and #rows("seen") == 4, "roster on again: new session row and a fresh first scan")
SendScriptCallback("actor_on_net_destroy")
ok(not A.NP().on and not A.CS().on and total_subs() == subs_n, "net destroy stops roster and census, subscriptions removed")
ok(#rows("end") == 2, "net destroy writes end rows")
-- v1.5: «первый вид» (ранг и игровое время) хранится в сохранении через Ost Core
local md = {}
SendScriptCallback("save_state", md)
local so = md.ost_core and md.ost_core.mods.ostprobe and md.ost_core.mods.ostprobe.d.obj or {}
ok(so[1002] and so[1002].n == "sim_default_stalker_11002" and type(so[1002].r) == "number" and type(so[1002].s) == "number",
	"first seen of a living NPC is in the save")
ok(so[1001] == nil and so[1004] == nil and so[1003] == nil and so[1011] == nil, "dead NPCs are not kept in the save")
-- новая загрузка: ранг и время первой встречи — из сохранения, а не с момента загрузки
so[1002].r, so[1002].s = 1234, GSEC - 7200
SendScriptCallback("load_state", { ost_core = md.ost_core })
SendScriptCallback("actor_on_first_update")
TR = TR + 6000
SendScriptCallback("actor_on_update")
local last_seen
for _, c in ipairs(rows("seen")) do if c[5] == "1002" then last_seen = c end end
ok(last_seen and last_seen[16] == "1234" and last_seen[17] == "2.00", "after load: first rank and hours since first seen come from the save, got "
	.. tostring(last_seen and last_seen[16]) .. " / " .. tostring(last_seen and last_seen[17]))
-- другой объект с тем же номером: «первый вид» не переносится
so = md.ost_core.mods.ostprobe.d.obj
so[1002].n = "someone_else"
SendScriptCallback("load_state", { ost_core = md.ost_core })
SendScriptCallback("actor_on_net_destroy")
SendScriptCallback("actor_on_first_update")
TR = TR + 6000
SendScriptCallback("actor_on_update")
for _, c in ipairs(rows("seen")) do if c[5] == "1002" then last_seen = c end end
ok(last_seen and last_seen[17] == "0.00", "same id, other NPC: first seen starts now")
SendScriptCallback("actor_on_net_destroy")
bad = 0
all = rows()
for i = 1, #all do if #all[i] ~= NCOL then bad = bad + 1 end end
ok(bad == 0, "all roster rows have " .. NCOL .. " columns at the end, bad " .. bad)
-- запись не удалась: файл не открывается
local io_open = io.open
io.open = function(pth, mode) if tostring(pth):find("ost_ai_probe_npc", 1, true) then return nil end return io_open(pth, mode) end
MCM.census_on = false
SendScriptCallback("actor_on_first_update")
TR = TR + 6000
ok(pcall(function() SendScriptCallback("actor_on_update") end) and #A.NP().buf == 0, "unwritable roster file: no error, buffer dropped")
io.open = io_open
SendScriptCallback("actor_on_net_destroy")
-- выключенный мод
MCM.enable = false
SendScriptCallback("actor_on_first_update")
ok(not A.NP().on and not A.CS().on and total_subs() == subs_n, "disabled mod: roster stays off, no subscriptions")
MCM.npc_on = false

print(string.format("checks passed: %d, failed: %d", PASS, FAIL))
RESULT_FAIL = FAIL
