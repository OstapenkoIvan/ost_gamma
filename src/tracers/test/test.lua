-- Тесты Ost — Трассеры врагов на заглушках движка.
-- Путь загрузки как в игре: модуль со своим окружением, axr_main с local intercepts
-- (имена колбэков — из реальных файлов сборки, см. run.py), пуля приходит через _G.CBulletOnInit
-- так же, как в callbacks_gameobject.script GAMMA (SendScriptCallback("bullet_on_init", bullet)).
local PASS, FAIL = 0, 0
local function ok(c, m)
	if c then PASS = PASS + 1 else FAIL = FAIL + 1; print("FAIL: " .. m) end
end

-- ===== время, лог =====
local T, TC = 100000, 1000000
function time_global() return T end
function time_continual() return TC end
LOG = {}
function printf(...) LOG[#LOG + 1] = string.format(...) end
local function log_has(s) for _, l in ipairs(LOG) do if l:find(s, 1, true) then return true end end return false end

-- ===== вектор =====
local V = {}; V.__index = V
function vector() return setmetatable({ x = 0, y = 0, z = 0 }, V) end
function V:set(a, b, c)
	if type(a) == "table" then self.x, self.y, self.z = a.x, a.y, a.z else self.x, self.y, self.z = a, b, c end
	return self
end
function V:mad(v, k) self.x, self.y, self.z = self.x + v.x * k, self.y + v.y * k, self.z + v.z * k; return self end
function V:sub(v) self.x, self.y, self.z = self.x - v.x, self.y - v.y, self.z - v.z; return self end
function V:magnitude() return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z) end
function V:normalize() local m = self:magnitude(); self.x, self.y, self.z = self.x / m, self.y / m, self.z / m; return self end
local function vec(x, y, z) return vector():set(x, y, z) end
local function norm(x, y, z) local m = math.sqrt(x * x + y * y + z * z) return vec(x / m, y / m, z / m) end

local CAM = vec(0, 1.6, 0)
function device() return { cam_pos = CAM, cam_dir = vec(1, 0, 0) } end

-- ===== частицы: только эффекты, которые реально лежат в архиве =====
KNOWN = KNOWN or {}  -- заполняется run.py из mod/gamedata/particles/ost/*.pe
local PARTS, PLAYS = {}, {}
local PO = {}; PO.__index = PO
function particles_object(name)
	assert(KNOWN[name], "unknown particle " .. tostring(name))   -- в игре: эффекта нет -> вылет
	local p = setmetatable({ name = name, on = false }, PO); PARTS[#PARTS + 1] = p; return p
end
function PO:move_to(pos, vel) self.pos = vec(pos.x, pos.y, pos.z); self.vel = vec(vel.x, vel.y, vel.z) end
function PO:play(hud)
	assert(hud == false, "play(false) expected")
	self.on = true
	PLAYS[#PLAYS + 1] = { name = self.name, pos = self.pos, vel = self.vel }
end
function PO:playing() return self.on end
function PO:stop() self.on = false end

-- ===== объекты =====
game_object = { friend = 0, neutral = 1, enemy = 2 }
clsid = { script_stalker = 1, script_actor = 2, monster = 9 }
function IsStalker(o, c)
	c = c or (o and o:clsid())
	return c == clsid.script_stalker or c == clsid.script_actor
end
local OBJ = {}; OBJ.__index = OBJ
local function obj(o) return setmetatable(o, OBJ) end
function OBJ:id() return self._id end
function OBJ:clsid() return self._cls end
function OBJ:relation(o) return self._rel end
function OBJ:weapon_is_silencer() return self._sil or false end

local actor = obj({ _id = 0, _cls = clsid.script_actor })
local ONLINE = {}
db = { actor = actor }
level = { object_by_id = function(id) return ONLINE[id] end }
local function npc(id, rel) local o = obj({ _id = id, _cls = clsid.script_stalker, _rel = rel or game_object.enemy }); ONLINE[id] = o; return o end
local function wpn(id, sil) local o = obj({ _id = id, _cls = 50, _sil = sil }); ONLINE[id] = o; return o end
local monster = obj({ _id = 300, _cls = clsid.monster, _rel = game_object.enemy }); ONLINE[300] = monster

-- ===== ini, fs, консоль, таймер =====
local AMMO_TRACER = { ["ammo_5.45x39_fmj"] = false, ["ammo_7.62x54_7h1"] = true }
local WHINE = "whine\\whine-01, whine\\whine-02,whine\\whine-missing"
ini_sys = { r_bool_ex = function(self, s, k, d) if k == "tracer" and AMMO_TRACER[s] ~= nil then return AMMO_TRACER[s] end return d end,
	r_string_ex = function(self, s, k) if s == "bullet_manager" and k == "whine_sounds" then return WHINE end end }
-- звук
local SOUNDS = { ["whine\\whine-01.ogg"] = true, ["whine\\whine-02.ogg"] = true }
local SNDPLAYS, SNDOBJ = {}, {}
local SO = {}; SO.__index = SO
sound_object = setmetatable({ s3d = 0, s2d = 2, looped = 1 }, { __call = function(_, path)
	assert(SOUNDS[path .. ".ogg"], "sound_object on missing file " .. path)
	local o = setmetatable({ path = path }, SO); SNDOBJ[#SNDOBJ + 1] = o; return o end })
function SO:play_no_feedback(obj, flags, delay, pos, vol, freq)
	assert(flags == 0 and type(delay) == "number" and pos and vol)
	SNDPLAYS[#SNDPLAYS + 1] = { path = self.path, delay = delay, pos = vec(pos.x, pos.y, pos.z), vol = vol, obj = obj }
end
-- стены для ray_pick: плоскости x = const
local WALLS = {}
local RP = {}; RP.__index = RP
function ray_pick() return setmetatable({}, RP) end
function RP:set_position(v) self.p = vec(v.x, v.y, v.z) end
function RP:set_direction(v) self.d = vec(v.x, v.y, v.z) end
function RP:set_range(r) self.r = r end
function RP:set_flags(f) assert(f == 2, "static only") end
function RP:query()
	for _, x in ipairs(WALLS) do
		if math.abs(self.d.x) > 1e-9 then
			local tt = (x - self.p.x) / self.d.x
			if tt > 0 and tt < self.r then return true end
		end
	end
	return false
end
local STATS = "/tmp/osttracertest_ost_tracers_stats.txt"
os.remove(STATS)
local FILES_GONE = false
getFS = function() return {
	update_path = function(self, root, f) assert(root == "$app_data_root$"); return "/tmp/osttracertest_" .. f end,
	exist = function(self, root, f)
		if root == "$game_sounds$" then return SOUNDS[f] and {} or nil end
		assert(root == "$game_particles$")
		local n = f:match("^(.*)%.pe$")
		if FILES_GONE or not (n and KNOWN[n]) then return nil end
		return {}
	end } end
local MSGS = {}
actor_menu = { set_msg = function(t, m, s) MSGS[#MSGS + 1] = m end }
local CT = {}; CT.__index = CT
function CT:timeToString(x) return "12:34" end
game = { get_game_time = function() return setmetatable({}, CT) end, CTime = { TimeToMinutes = 2 }, translate_string = function(s) return s end }
local PT = {}; PT.__index = PT
function profile_timer() return setmetatable({ t = 0 }, PT) end
function PT:start() self.s = os.clock() end
function PT:stop() self.t = self.t + (os.clock() - self.s) * 1e6 end
function PT:time() return self.t end
local CON = { g_use_tracers = true }
function get_console() return { get_bool = function(self, k) return CON[k] end } end
local CMDS = {}
function exec_console_cmd(s)
	CMDS[#CMDS + 1] = s
	local k, v = s:match("^(%S+)%s+(%S+)$")
	if k then CON[k] = (v == "on") end
end

-- ===== библиотека меток Catspaw (заглушка с тем же API) =====
local MARKS, ADD_CALLS = {}, {}
local HMM = {}
function HMM:AddMarker(a)
	assert(a.texture and (a.id or a.locked_world_pos), "AddMarker needs texture and id")
	ADD_CALLS[#ADD_CALLS + 1] = a
	local m = { expire_time = a.expire_time, id = a.id }
	MARKS[a.mark_id] = m
	return m, a.mark_id
end
function HMM:GetMarker(id) return MARKS[id] end
utils_catspaw_hudmarks = { get_hud_mark_manager = function() return HMM end }
ui_hud_dotmarks = {}

-- ===== MCM =====
local MCM = {}
ui_mcm = { get = function(k) return MCM[k] end }

-- ===== axr_main как в GAMMA: local intercepts, spairs по порядку регистрации =====
BAD_REG = {}
do
	local env = setmetatable({}, { __index = _G })
	local src = [[
local intercepts = {}
for _, n in ipairs(REAL_CALLBACKS) do intercepts[n] = {} end
local next_index = {}
for k in pairs(intercepts) do next_index[k] = 1 end
function callback_set(name, f)
	if f == nil then BAD_REG[#BAD_REG + 1] = "nil function for " .. name return end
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
function _all() return intercepts end
]]
	local f = assert(loadstring(src, "@C:\\anomaly\\gamedata\\scripts\\axr_main.script"))
	setfenv(f, env); f()
	axr_main = env
end
function RegisterScriptCallback(n, f) axr_main.callback_set(n, f) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
function SendScriptCallback(n, ...) axr_main.make_callback(n, ...) end
-- как в callbacks_gameobject.script GAMMA (строки 122–124)
_G.CBulletOnInit = function(bullet) SendScriptCallback("bullet_on_init", bullet) end
local function total_subs()
	local n = 0
	for name in pairs(axr_main._all()) do n = n + axr_main._count(name) end
	return n
end
local cnt = function(n) return axr_main._count(n) end

local function load_module(path, name)
	local fh = assert(io.open(path)); local code = fh:read("*a"); fh:close()
	local f = assert(loadstring(code, "@C:\\anomaly\\gamedata\\scripts\\" .. name .. ".script"))
	local env = setmetatable({}, { __index = _G })
	setfenv(f, env); f()
	_G[name] = env
	return env
end

-- пуля: стрелок в точке from, летит в точку to
local BID = 0
local function shoot(pid, wid, from, to, sec, speed)
	BID = BID + 1
	local d = norm(to.x - from.x, to.y - from.y, to.z - from.z)
	_G.CBulletOnInit({ position = vec(from.x, from.y, from.z), direction = d, speed = speed or 880, distance = 0,
		section = sec or "ammo_5.45x39_fmj", bullet_id = BID, weapon_id = wid, parent_id = pid, target_id = 65535, life_time = 0, element = -1 })
	return d
end
local function last() return PLAYS[#PLAYS] end
local function nplays() return #PLAYS end

-- ================= сценарий =================
local M = load_module(MOD_SCRIPT, "ost_enemy_tracers_mcm")
local A = M._test_api()
ok(total_subs() == 0, "no subscriptions before on_game_start")

M.on_game_start()
ok(#BAD_REG == 0, "base callbacks exist in game: " .. table.concat(BAD_REG, ","))
ok(cnt("actor_on_first_update") == 1 and cnt("actor_on_net_destroy") == 1 and cnt("on_option_change") == 1 and cnt("mcm_option_change") == 1, "base callbacks registered")
ok(cnt("bullet_on_init") == 0, "no bullet subscription before first update")
local BASE = total_subs()

SendScriptCallback("actor_on_first_update")
ok(cnt("bullet_on_init") == 1 and cnt("save_state") == 1, "bullet_on_init + save_state subscribed")
ok(#BAD_REG == 0, "no unknown callbacks after enable: " .. table.concat(BAD_REG, ","))
local fh = io.open(STATS); local st = fh and fh:read("*a") or ""; if fh then fh:close() end
ok(st:find("[start] Ost Tracers v0.2", 1, true) and st:find("size 6", 1, true), "stats start line written")

-- --- имена эффектов: каждая комбинация, которую может выбрать скрипт, есть в архиве
local missing = {}
for preset = 1, 3 do for _, cls in ipairs({ "p", "r", "h", "g" }) do for b = 0, #A.BUCKETS - 2 do for _, slow in ipairs({ false, true }) do for _, near in ipairs({ false, true }) do
	local n = A.pe_name(preset, cls, b, slow, near)
	if not KNOWN[n] then missing[#missing + 1] = n end
end end end end end
ok(#missing == 0, "all effect names exist: " .. table.concat(missing, ","))
local nk = 0; for _ in pairs(KNOWN) do nk = nk + 1 end
ok(nk == 3 * 4 * (#A.BUCKETS - 1) * 2 * 2, "no extra effects in archive: " .. nk)
ok(A.bucket(0) == 0 and A.bucket(34.9) == 0 and A.bucket(35) == 1 and A.bucket(99) == 2 and A.bucket(100) == 3 and A.bucket(219) == 4 and A.bucket(220) == 5 and A.bucket(1000) == 5, "bucket bounds")
ok(A.ammo_class("ammo_5.45x39_fmj") == "r" and A.ammo_class("ammo_9x19_fmj") == "p" and A.ammo_class("ammo_7.62x54_7h1") == "h"
	and A.ammo_class("ammo_12x70_buck") == "g" and A.ammo_class("ammo_9x39_pab9") == "p" and A.ammo_class("ammo_vog-25") == false, "ammo classes")

-- --- 1. враг в 100 м стреляет в меня: черта есть
local e1 = npc(101); local w1 = wpn(501)
local d = shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0.5))
ok(nplays() == 1, "enemy shot toward me drawn")
ok(last().name == "ost\\tr_2_r_3", "effect name preset2 rifle bucket3: " .. tostring(last() and last().name))
local dist1 = math.sqrt(100 * 100 + 0.1 * 0.1)
local v_exp = math.min(880, 0.75 * dist1 / A.T_MIN)
ok(math.abs(last().pos.x - 100) < 1e-6 and math.abs(last().vel.x - d.x * v_exp) < 1e-3, "effect at muzzle, 100 m: slowed to 75% path in T_MIN (" .. v_exp .. " m/s)")
ok(A.T_MIN == 0.2, "T_MIN matches gen_pe.py")
ok(cnt("actor_on_update") == 1, "marker deferred to next frame")
ok(#ADD_CALLS == 0, "no marker created inside bullet callback")
SendScriptCallback("actor_on_update")
ok(#ADD_CALLS == 1 and ADD_CALLS[1].id == 101 and ADD_CALLS[1].texture == "ui_catsy_marker_intdot", "marker added over shooter")
ok(ADD_CALLS[1].expire_time == T + 3000, "marker expires in 3 s")
local a1 = ADD_CALLS[1]
ok(a1.width == 6 and a1.height == 6 and not a1.skip_scale_by_dist and a1.scale_up_amt == 0 and a1.scale_dn_amt == 0, "marker size applied via zero-scale (skip_scale off)")
ok(cnt("actor_on_update") == 0, "actor_on_update unsubscribed after placing marks")
T = T + 1000
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0.5))
SendScriptCallback("actor_on_update")
ok(#ADD_CALLS == 1 and MARKS["ost_tracer_101"].expire_time == T + 3000, "second shot refreshes marker instead of new one")

-- --- 2. фильтры
local n0 = nplays()
shoot(101, 501, vec(100, 1.5, 0), vec(200, 1.5, 0)); ok(nplays() == n0, "bullet flying away skipped")
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 30)); ok(nplays() == n0, "wide miss (30 m) skipped")
shoot(101, 501, vec(10, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0, "shooter nearer than 20 m skipped")
shoot(101, 501, vec(350, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0, "shooter farther than 300 m skipped")
npc(102, game_object.neutral); wpn(502)
shoot(102, 502, vec(80, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0, "neutral shooter skipped")
shoot(300, 503, vec(80, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0, "non-stalker shooter skipped")
shoot(0, 504, CAM, vec(100, 1.6, 0)); ok(nplays() == n0, "own bullet skipped")
shoot(101, 501, vec(80, 1.5, 0), vec(0, 1.6, 0), "ammo_vog-25"); ok(nplays() == n0, "unknown ammo class skipped")
ok(A.state().ST.unk["ammo_vog-25"] == true, "unknown ammo section remembered for stats")
shoot(101, 501, vec(250, 1.6, 0), vec(0, 1.6, 0.5)); ok(nplays() == n0 + 1 and math.abs(math.sqrt(last().vel.x^2 + last().vel.y^2 + last().vel.z^2) - 880) < 1e-3, "250 m: real bullet speed (path takes longer than T_MIN)")
n0 = nplays()
npc(103); wpn(505, true)
shoot(103, 505, vec(80, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0, "silenced skipped by default")
local S = A.state().ST
ok(S.away == 1 and S.wide == 1 and S.near == 1 and S.far == 1 and S.not_enemy == 2 and S.own == 1 and S.no_class == 1 and S.silenced == 1, "skip counters")

MCM["osttracer/silenced"] = 1; SendScriptCallback("mcm_option_change")
shoot(103, 505, vec(80, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0 + 1 and last().name == "ost\\tr_1_r_2", "silenced -> weak preset")
MCM["osttracer/silenced"] = nil; SendScriptCallback("mcm_option_change")

-- дробовик: одна черта на выстрел, не на каждую дробину
npc(104); wpn(506)
n0 = nplays()
for i = 1, 8 do shoot(104, 506, vec(50, 1.5, 0), vec(0, 1.6, 0.2 * i), "ammo_12x70_buck", 420) end
ok(nplays() == n0 + 1 and last().name == "ost\\tr_2_g_1", "shotgun: one streak per shot")
T = T + 300
shoot(104, 506, vec(50, 1.5, 0), vec(0, 1.6, 0), "ammo_12x70_buck", 420)
ok(nplays() == n0 + 2, "next shotgun shot drawn")

-- режим «все»: пуля мимо тоже рисуется
MCM["osttracer/mode"] = 2; SendScriptCallback("mcm_option_change")
n0 = nplays()
shoot(101, 501, vec(100, 1.5, 0), vec(100, 1.5, 100)); ok(nplays() == n0 + 1, "mode 2 draws any direction")
MCM["osttracer/mode"] = nil; SendScriptCallback("mcm_option_change")

-- «только враги» выкл.
MCM["osttracer/enemies"] = false; SendScriptCallback("mcm_option_change")
n0 = nplays()
shoot(102, 502, vec(80, 1.5, 0), vec(0, 1.6, 0)); ok(nplays() == n0 + 1, "enemies off: neutral drawn")
MCM["osttracer/enemies"] = nil; SendScriptCallback("mcm_option_change")

-- каждая 2-я
MCM["osttracer/nth"] = 2; SendScriptCallback("mcm_option_change")
n0 = nplays()
for i = 1, 4 do shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0)) end
ok(nplays() == n0 + 2, "nth=2 draws every second bullet")
MCM["osttracer/nth"] = nil; SendScriptCallback("mcm_option_change")

-- только трассирующие
MCM["osttracer/tracer_ammo"] = true; SendScriptCallback("mcm_option_change")
n0 = nplays()
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0), "ammo_5.45x39_fmj")
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0), "ammo_7.62x54_7h1")
ok(nplays() == n0 + 1 and last().name == "ost\\tr_2_h_3", "tracer ammo only")
MCM["osttracer/tracer_ammo"] = nil; SendScriptCallback("mcm_option_change")

-- пресет 3, замедленная
MCM["osttracer/preset"] = 3; MCM["osttracer/speed"] = 2; MCM["osttracer/fade"] = 2; SendScriptCallback("mcm_option_change")
d = shoot(101, 501, vec(250, 1.5, 0), vec(0, 1.6, 0))
ok(last().name == "ost\\tr_3_r_5sn" and math.abs(last().vel.x - d.x * 440) < 1e-3, "preset 3 slowed, bucket 5")
MCM["osttracer/preset"] = nil; MCM["osttracer/speed"] = nil; MCM["osttracer/fade"] = nil; SendScriptCallback("mcm_option_change")

-- --- 3. пул и предел одновременных
for _, p in ipairs(PARTS) do p.on = false end
local before = #PARTS
for i = 1, 40 do shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0)) end
local playing = 0; for _, p in ipairs(PARTS) do if p.on then playing = playing + 1 end end
ok(#PARTS - before <= A.POOL_N, "pool per effect bounded: created " .. (#PARTS - before))
ok(playing <= 24, "not more than 24 at once: " .. playing)

-- --- 4. точка над стрелком без библиотеки: без ошибок, просто нет точки
local saved = utils_catspaw_hudmarks
utils_catspaw_hudmarks = nil
local M2 = load_module(MOD_SCRIPT, "ost_enemy_tracers_mcm2")
local A2 = M2._test_api()
A2.apply_cfg()
npc(110); wpn(510)
local ac = #ADD_CALLS
A2.bullet_on_init({ position = vec(100, 1.5, 0), direction = norm(-1, 0, 0), speed = 880, section = "ammo_5.45x39_fmj", weapon_id = 510, parent_id = 110 })
A2.place_marks()
ok(#ADD_CALLS == ac and log_has("HUD marks library not found"), "no marker library -> no marker, one log line")
ok(not A2.state().broken, "no library is not an error")
A2.on_net_destroy(); A2.C.enable = false
utils_catspaw_hudmarks = saved
-- убрать подписки второго экземпляра
MCM["osttracer/enable"] = false; A2.apply_cfg(); MCM["osttracer/enable"] = nil

-- --- 5. трассеры движка
CMDS = {}
MCM["osttracer/engine_off"] = true; SendScriptCallback("mcm_option_change")
ok(CMDS[1] == "g_use_tracers off" and CON.g_use_tracers == false, "engine tracers turned off by option")
MCM["osttracer/engine_off"] = nil; SendScriptCallback("mcm_option_change")
ok(CMDS[2] == "g_use_tracers on" and CON.g_use_tracers == true, "engine tracers restored when option off")
CON.g_use_tracers = false; CMDS = {}
MCM["osttracer/engine_off"] = true; SendScriptCallback("mcm_option_change")
ok(#CMDS == 0, "engine tracers already off by player: not touched")
MCM["osttracer/engine_off"] = nil; SendScriptCallback("mcm_option_change")
ok(#CMDS == 0 and CON.g_use_tracers == false, "and not turned on later")
CON.g_use_tracers = true

-- --- 6. статистика раз в 5 минут и при сохранении
TC = TC + 300001
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0))
fh = io.open(STATS); st = fh:read("*a"); fh:close()
ok(st:find("NPC bullets", 1, true) and st:find("handler avg", 1, true), "stats line after 5 min")
local lines0 = select(2, st:gsub("\n", ""))
SendScriptCallback("save_state", {})
fh = io.open(STATS); st = fh:read("*a"); fh:close()
ok(select(2, st:gsub("\n", "")) == lines0 + 1, "stats line on save")

-- --- 7. выключение в MCM: все подписки, кроме четырёх базовых, сняты; эффекты погашены
MCM["osttracer/engine_off"] = true; SendScriptCallback("mcm_option_change")
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0))
ok(cnt("actor_on_update") == 1, "marker pending before disable")
MCM["osttracer/enable"] = false; SendScriptCallback("mcm_option_change")
ok(total_subs() == BASE, "disabled: only base subscriptions remain (" .. total_subs() .. " vs " .. BASE .. ")")
local anyon = false; for _, p in ipairs(PARTS) do if p.on then anyon = true end end
ok(not anyon, "disabled: all effects stopped")
ok(CON.g_use_tracers == true, "disabled: engine tracers restored")
n0 = nplays()
_G.CBulletOnInit({ position = vec(100, 1.5, 0), direction = norm(-1, 0, 0), speed = 880, section = "ammo_5.45x39_fmj", weapon_id = 501, parent_id = 101 })
ok(nplays() == n0, "disabled: nothing drawn")
MCM["osttracer/enable"] = nil; MCM["osttracer/engine_off"] = nil; SendScriptCallback("mcm_option_change")
ok(cnt("bullet_on_init") == 1, "re-enabled")

-- --- 8. выход из игры / загрузка
MCM["osttracer/engine_off"] = true; SendScriptCallback("mcm_option_change")
SendScriptCallback("actor_on_net_destroy")
ok(cnt("bullet_on_init") == 0 and cnt("save_state") == 0 and cnt("actor_on_update") == 0, "net_destroy unsubscribes")
ok(CON.g_use_tracers == true, "net_destroy restores engine tracers")
MCM["osttracer/engine_off"] = nil
SendScriptCallback("actor_on_first_update")
ok(cnt("bullet_on_init") == 1, "next load subscribes again")

-- --- 9. ошибка внутри обработчика: мод отключается сам, одна строка в лог
local real = level.object_by_id
level.object_by_id = function() error("boom") end
_G.CBulletOnInit({ position = vec(100, 1.5, 0), direction = norm(-1, 0, 0), speed = 880, section = "ammo_5.45x39_fmj", weapon_id = 501, parent_id = 101 })
level.object_by_id = real
ok(A.state().broken and log_has("mod disabled until reload"), "error -> disabled, logged")
n0 = nplays()
shoot(101, 501, vec(100, 1.5, 0), vec(0, 1.6, 0))
ok(nplays() == n0, "after error nothing drawn")

-- --- 9b. звук пролёта (по умолчанию выкл.)
ok(#SNDPLAYS == 0 and #SNDOBJ == 0, "sound off by default: nothing loaded or played")
do
	-- новый экземпляр, чтобы не зависеть от «сломанного» после теста ошибки
	local M4 = load_module(MOD_SCRIPT, "ost_enemy_tracers_mcm4")
	local A4 = M4._test_api()
	MCM["osttracer/enable"] = false; SendScriptCallback("mcm_option_change"); MCM["osttracer/enable"] = nil -- первый экземпляр снят
	MCM["osttracer/snd"] = true
	A4.apply_cfg()
	local function sh(from, to, sec, speed)
		local d = norm(to.x - from.x, to.y - from.y, to.z - from.z)
		A4.bullet_on_init({ position = vec(from.x, from.y, from.z), direction = d, speed = speed or 880, section = sec or "ammo_5.45x39_fmj", weapon_id = 501, parent_id = 101 })
	end
	sh(vec(100, 1.6, 0), vec(0, 1.6, 2))        -- пройдёт в ~2 м от головы
	ok(#SNDPLAYS == 1, "near miss 2 m -> whine")
	local sp = SNDPLAYS[1]
	ok(sp and (sp.path == "whine\\whine-01" or sp.path == "whine\\whine-02"), "whine from engine list, missing file skipped")
	ok(#SNDOBJ == 2, "sound objects only for existing files: " .. #SNDOBJ)
	ok(sp and math.abs(sp.pos.x) < 0.2 and math.abs(sp.delay - 100 / 880) < 0.003, "whine at closest point with delay path/speed")
	ok(sp and math.abs(sp.vol - 0.8) < 1e-6 and sp.obj == ONLINE[101], "volume and owner = shooter")
	sh(vec(100, 1.6, 0), vec(0, 1.6, 0.1)); ok(#SNDPLAYS == 1, "bullet at the head (likely hit) -> engine's business")
	sh(vec(100, 1.6, 0), vec(0, 1.6, 10)); ok(#SNDPLAYS == 1, "10 m off -> no whine")
	sh(vec(100, 1.6, 0), vec(200, 1.6, 0)); ok(#SNDPLAYS == 1, "flying away -> no whine")
	sh(vec(5, 1.6, 0), vec(0, 1.6, 1)); ok(#SNDPLAYS == 1, "shooter 5 m -> no whine")
	WALLS = { 50 }
	sh(vec(100, 1.6, 0), vec(0, 1.6, 2)); ok(#SNDPLAYS == 1 and A4.state().ST.snd_blocked == 1, "wall between -> no whine")
	WALLS = {}
	npc(120, game_object.friend)
	A4.bullet_on_init({ position = vec(100, 1.6, 0), direction = norm(-100, 0, 2), speed = 880, section = "ammo_9x19_fmj", weapon_id = 520, parent_id = 120 })
	ok(#SNDPLAYS == 2, "friendly bullets whine too (sound is not an enemy marker)")
	MCM["osttracer/tracer_ammo"] = true; A4.apply_cfg()
	sh(vec(100, 1.6, 0), vec(0, 1.6, 2), "ammo_5.45x39_fmj"); ok(#SNDPLAYS == 3, "tracer-ammo filter does not mute the whine")
	MCM["osttracer/tracer_ammo"] = nil
	MCM["osttracer/snd"] = nil; MCM["osttracer/enable"] = false; A4.apply_cfg(); MCM["osttracer/enable"] = nil
end

-- --- 9b. кнопка «Тестовая черта»: после закрытия меню три черты, потом отписка
do
	local M5 = load_module(MOD_SCRIPT, "ost_enemy_tracers_mcm5")
	local A5 = M5._test_api()
	A5.apply_cfg()
	local n1, u0 = nplays(), cnt("actor_on_update")
	M5.test_tracer()
	ok(cnt("actor_on_update") == u0 + 1, "test button subscribes actor_on_update")
	SendScriptCallback("actor_on_update"); ok(nplays() == n1, "first update only starts the 1 s countdown")
	T = T + 1000; SendScriptCallback("actor_on_update"); ok(nplays() == n1 + 1, "test tracer 1 after 1 s")
	local p1 = last()
	ok(p1 and p1.pos.x > 50 and p1.vel.x < 0, "test tracer starts ahead and flies toward the camera")
	T = T + 700; SendScriptCallback("actor_on_update")
	T = T + 700; SendScriptCallback("actor_on_update")
	ok(nplays() == n1 + 3 and cnt("actor_on_update") == u0, "three test tracers, then unsubscribed")
	ok(A5.state().ST.test == 3, "test tracers counted in stats")
	MCM["osttracer/enable"] = false; A5.apply_cfg(); MCM["osttracer/enable"] = nil
end

-- --- 10. нет файлов частиц: мод не подписывается, сообщение в игре и в логе
do
	FILES_GONE = true
	local M3 = load_module(MOD_SCRIPT, "ost_enemy_tracers_mcm3")
	local A3 = M3._test_api()
	local b0 = cnt("bullet_on_init")
	A3.apply_cfg()
	ok(cnt("bullet_on_init") == b0, "files missing: not subscribed")
	ok(MSGS[#MSGS] == "ost_tracer_no_files" and log_has("particle files missing"), "files missing: message in game and log")
	FILES_GONE = false
end

-- --- 11. MCM: подписи всех пунктов есть в текстах (проверяется ost_check), ид совпадают
local mcm = M.on_mcm_load()
ok(mcm.id == "osttracer", "mcm id")
local ids = {}
for _, e in ipairs(mcm.gr) do ids[e.id] = e end
for k, v in pairs(A.C) do
	ok(ids[k] ~= nil, "MCM has option " .. k)
end

print(string.format("checks passed: %d, failed: %d", PASS, FAIL))
RESULT_FAIL = FAIL > 0
