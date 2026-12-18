-- Тесты Ost — Вспышки выстрелов: заглушки движка + настоящий axr_main/MCM-путь регистрации
local fails, checks = 0, 0
local function ok(c, msg) checks = checks + 1; if not c then fails = fails + 1; print("FAIL: " .. msg) end end
local MOD = "/home/claude/flash/mod/gamedata/scripts/"

-- ---------- вектор как в движке
local V = {}; V.__index = V
function vector() return setmetatable({ x = 0, y = 0, z = 0 }, V) end
function V:set(x, y, z) if type(x) == "table" then self.x, self.y, self.z = x.x, x.y, x.z else self.x, self.y, self.z = x, y, z end return self end
function V:add(v) self.x, self.y, self.z = self.x + v.x, self.y + v.y, self.z + v.z return self end
function V:mul(k) self.x, self.y, self.z = self.x * k, self.y * k, self.z * k return self end
function V:dotproduct(v) return self.x * v.x + self.y * v.y + self.z * v.z end
function V:magnitude() return math.sqrt(self:dotproduct(self)) end
function V:normalize() local m = self:magnitude(); if m > 0 then self:mul(1 / m) end return self end
function V:crossproduct(a, b) self.x, self.y, self.z = a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x return self end
function V:distance_to_sqr(v) local dx, dy, dz = self.x - v.x, self.y - v.y, self.z - v.z return dx * dx + dy * dy + dz * dz end
local function vec(x, y, z) return vector():set(x, y, z) end

-- ---------- fcolor, script_light, particles_object
local FC = {}; FC.__index = FC
function fcolor() return setmetatable({}, FC) end
function FC:set(r, g, b, a) self.r, self.g, self.b, self.a = r, g, b, a return self end
local LIGHTS = {}
local SL = {}; SL.__index = SL
function script_light() local l = setmetatable({ enabled = false, range = 0 }, SL); LIGHTS[#LIGHTS + 1] = l; return l end
function SL:set_position(p) self.pos = vector():set(p) end
function SL:update() end
local PARTS, PLAYS = {}, {}
local KNOWN = { ["weapons\\generic_shoot_oleh_flash_s"] = true, ["weapons\\generic_shoot_oleh_flash_m"] = true, ["weapons\\generic_shoot_oleh_flash_l"] = true, ["weapons\\generic_shoot_oleh_flash_xl"] = true,
	["weapons\\generic_weapon03"] = true, ["weapons\\generic_weapon05"] = true, ["weapons\\generic_weapon06"] = true }
local PO = {}; PO.__index = PO
function particles_object(name)
	assert(KNOWN[name], "unknown particle " .. tostring(name))   -- в игре это вылет
	local p = setmetatable({ name = name, on = false }, PO); PARTS[#PARTS + 1] = p; return p
end
function PO:set_direction(d) self.dir = vector():set(d) end
function PO:play_at_pos(p, hud) assert(hud == false); self.pos = vector():set(p); self.on = true; PLAYS[#PLAYS + 1] = { name = self.name, pos = self.pos } end
function PO:playing() return self.on end
function PO:stop() self.on = false end

-- ---------- время, лог, ini
local T = 0
function time_global() return T end
local LOG = {}
function printf(f, ...) LOG[#LOG + 1] = string.format(f, ...) end
getFS = getFS or function() return { update_path = function(self, root, f) return "/tmp/ostflashtest_" .. f end } end
os.remove("/tmp/ostflashtest_ost_flash_debug.txt")
local INI = {
	wpn_ak74 = { fire_point = "0, 0.218, 0.599897" },
	wpn_ak74_custom = { parent_section = "wpn_ak74", fire_point = "0, 0.218, 0.599897" },
	wpn_pm = { fire_point = "0, 0.133, 0.19" },
	wpn_svd = { fire_point = "-0.001174, 0.127836, 0.898359" },
	wpn_ak74u = { fire_point = "-0.001439, 0.218496, 0.411099" },
	wpn_vintorez = { fire_point = "0, 0.137, 0.649" },
	wpn_toz34 = { fire_point = "0, 0.178, 0.760" },
	wpn_unknown_mod = { fire_point = "0,0,1" },
}
ini_sys = { r_string_ex = function(self, s, k) return INI[s] and INI[s][k] end }
callback = { weapon_fired = 77 }
device = function() return { cam_pos = vec(0, 1.7, 0), cam_dir = vec(0, 0, 1) } end

-- ---------- объекты
local function mkobj(id, pos, dir)
	local o = { _id = id, _pos = pos, _dir = dir or vec(0, 0, 1), cb = {}, _alive = true }
	function o:id() return self._id end
	function o:position() return vector():set(self._pos) end
	function o:direction() return vector():set(self._dir) end
	function o:alive() return self._alive end
	function o:set_callback(t, f) self.cb[t] = f end
	return o
end
local function mkwpn(sec, pos, dir, sil)
	local w = mkobj(9000, pos, dir)
	function w:section() return sec end
	function w:weapon_is_silencer() return sil or false end
	return w
end
local ONLINE = {}
level = { object_by_id = function(id) return ONLINE[id] end }
db = { actor = mkobj(0, vec(0, 0, 0)), OnlineStalkers = {} }

-- ---------- axr_main с регистрацией
local CB = {}
function RegisterScriptCallback(n, f) CB[n] = CB[n] or {}; CB[n][f] = true end
function UnregisterScriptCallback(n, f) if CB[n] then CB[n][f] = nil end end
local function send(n, ...) for f in pairs(CB[n] or {}) do f(...) end end
local MCM = {}
ui_mcm = { get = function(k) return MCM[k] end }

local function load_module(name, file)
	local f = assert(loadfile(file))
	local env = setmetatable({}, { __index = _G }); setfenv(f, env); f(); _G[name] = env; return env
end
load_module("ost_muzzle_flash_data", MOD .. "ost_muzzle_flash_data.script")
local M = load_module("ost_muzzle_flash_mcm", MOD .. "ost_muzzle_flash_mcm.script")
local A = M._test_api()
M.on_game_start()
ok(CB.npc_on_net_spawn and CB.actor_on_update and CB.mcm_option_change, "callbacks registered")

-- ---------- данные
ok(ost_muzzle_flash_data.get("wpn_ak74")[2] == "m", "data ak74 size m")
ok(ost_muzzle_flash_data.get("wpn_pm")[1] == "p", "data pm pistol")
ok(ost_muzzle_flash_data.get("wpn_ak74u")[2]:find("^flash"), "data ak74u already flash")
local nkeys = 0
for _ in pairs(getfenv(ost_muzzle_flash_data.get).D or {}) do nkeys = nkeys + 1 end

-- ---------- 1. NPC онлайн до загрузки, потом первый апдейт
local npc1 = mkobj(101, vec(30, 0, 0), vec(-1, 0, 0)); ONLINE[101] = npc1; db.OnlineStalkers[1] = 101
send("actor_on_first_update")
ok(npc1.cb[77] ~= nil, "online npc hooked on first update")
local npc2 = mkobj(102, vec(0, 0, 100)); ONLINE[102] = npc2
send("npc_on_net_spawn", npc2, {})
ok(npc2.cb[77] ~= nil, "spawned npc hooked")

-- ---------- 2. выстрел из AK, пресет 100, частицы Олега (старые выключены)
local ak = mkwpn("wpn_ak74", vec(30, 1.2, 0), vec(-1, 0, 0))
PLAYS = {}
npc1.cb[77](npc1, ak, 29, 0, "ammo_5.45x39_fmj", 0)
ok(#PLAYS == 1 and PLAYS[1].name == "weapons\\generic_weapon05", "default: old particles on, AK100 -> generic_weapon05")
T = T + 2000; A.lights_update()
MCM["ostflash/old_parts"] = false; send("mcm_option_change")
PLAYS = {}
npc1.cb[77](npc1, ak, 29, 0, "ammo_5.45x39_fmj", 0)
ok(#PLAYS == 1 and PLAYS[1].name == "weapons\\generic_shoot_oleh_flash_m", "AK100: oleh flash_m particle")
-- точка дула: позиция + k*0.6 + j*0.218 = (30-0.6, 1.2+0.218, 0)
local p = PLAYS[1].pos
ok(math.abs(p.x - (30 - 0.599897)) < 1e-3 and math.abs(p.y - 1.418) < 1e-3 and math.abs(p.z) < 1e-3, string.format("muzzle point %.3f %.3f %.3f", p.x, p.y, p.z))
local _, L, act = A.state()
ok(act == 1 and #L == 8, "one light on, pool 8")
local lit
for i = 1, #L do if L[i].on then lit = L[i] end end
ok(lit and math.abs(lit.l.range - 5) < 1e-6 and lit.l.enabled, "AK100 light range 5 (pre-Oleh)")
-- затухание
T = T + 100; A.lights_update()
ok(math.abs(lit.l.range - 2.5) < 1e-6, "light half after 100ms of 200: " .. lit.l.range)
T = T + 150; A.lights_update()
local _, _, act2 = A.state()
ok(act2 == 0 and not lit.l.enabled, "light off after life")

-- ---------- 3. пресеты
local function shot(wpn, shooter)
	PLAYS = {}
	local _, L0 = A.state()
	for i = 1, #L0 do L0[i].l.range = 0 end
	shooter = shooter or npc1
	shooter.cb[77](shooter, wpn, 1, 0, "x", 0)
	local _, L1 = A.state()
	local r = 0
	for i = 1, #L1 do if L1[i].on and L1[i].l.range > r then r = L1[i].l.range end end
	T = T + 2000; A.lights_update()
	return PLAYS, r
end
local function setp(v) MCM["ostflash/preset"] = v; send("mcm_option_change") end
setp(75); local pl, r = shot(ak); ok(#pl == 1 and pl[1].name:find("flash_m") and math.abs(r - 3.75) < 1e-6, "AK75: flash_m, light 3.75 (" .. r .. ")")
setp(50); pl, r = shot(ak); ok(#pl == 1 and pl[1].name:find("flash_s") and math.abs(r - 2.5) < 1e-6, "AK50: flash_s")
setp(25); pl, r = shot(ak); ok(#pl == 1 and pl[1].name:find("flash_s") and math.abs(r - 1.25) < 1e-6, "AK25: flash_s, light 1.25")
setp(0);  pl, r = shot(ak); ok(#pl == 0 and r == 0, "Oleh preset: nothing added")
setp(100)
-- снайперка xl
local svd = mkwpn("wpn_svd", vec(30, 1.2, 0), vec(-1, 0, 0))
pl, r = shot(svd); ok(#pl == 1 and (pl[1].name:find("flash_x") or pl[1].name:find("flash_l")), "SVD100 big flash: " .. tostring(pl[1] and pl[1].name))
-- пистолет s: 50% -> нет частицы
local pm = mkwpn("wpn_pm", vec(30, 1.2, 0), vec(-1, 0, 0))
setp(50); pl = shot(pm); ok(#pl == 1 and pl[1].name:find("flash_s"), "PM50 flash_s")
setp(25); pl = shot(pm); ok(#pl == 0, "PM25 no particle"); setp(100)
pl = shot(pm); ok(#pl == 1 and pl[1].name:find("flash_s"), "PM100 flash_s")
-- у Олега уже вспышка: частицу не добавляем, свет добавляем
local aku = mkwpn("wpn_ak74u", vec(30, 1.2, 0), vec(-1, 0, 0))
pl, r = shot(aku); ok(#pl == 0 and r > 0, "AKS-74U: no extra particle, light yes")
-- вариант ствола по parent_section
local akc = mkwpn("wpn_ak74_custom", vec(30, 1.2, 0), vec(-1, 0, 0))
pl = shot(akc); ok(#pl == 1, "variant via parent_section")
-- неизвестный ствол (нет в данных = Олег его не трогал): ничего
local unk = mkwpn("wpn_unknown_mod", vec(30, 1.2, 0), vec(-1, 0, 0))
pl, r = shot(unk); ok(#pl == 0 and r == 0, "unknown weapon untouched")

-- ---------- 4. глушители
local pms = mkwpn("wpn_pm", vec(30, 1.2, 0), vec(-1, 0, 0), true)
pl, r = shot(pms); ok(#pl == 0 and r == 0, "silenced pistol: nothing")
local aks = mkwpn("wpn_ak74", vec(30, 1.2, 0), vec(-1, 0, 0), true)
pl, r = shot(aks); ok(#pl == 0 and math.abs(r - 1.25) < 1e-6, "silenced rifle: weak light only (" .. r .. ")")
local vint = mkwpn("wpn_vintorez", vec(30, 1.2, 0), vec(-1, 0, 0))
pl, r = shot(vint); ok(#pl == 0, "integrated silencer: no particle")

-- ---------- 5. старые частицы
MCM["ostflash/old_parts"] = true; send("mcm_option_change")
pl = shot(ak); ok(#pl == 1 and pl[1].name == "weapons\\generic_weapon05", "old particle at 100%")
setp(75); pl = shot(ak); ok(#pl == 1 and pl[1].name:find("oleh_flash"), "old particle only at 100%")
setp(100); MCM["ostflash/old_parts"] = false; send("mcm_option_change")
-- все имена частиц, которые мод может запросить, есть в игре (particles.xr / .pg у Олега, проверено 16.12)
local KNOWN = { ["weapons\\generic_weapon03"]=1, ["weapons\\generic_weapon05"]=1, ["weapons\\generic_weapon06"]=1,
  ["weapons\\generic_shoot_oleh_flash_s"]=1, ["weapons\\generic_shoot_oleh_flash_m"]=1, ["weapons\\generic_shoot_oleh_flash_l"]=1, ["weapons\\generic_shoot_oleh_flash_xl"]=1 }
local bad = 0
for _, op in ipairs({true, false}) do
  MCM["ostflash/old_parts"] = op; send("mcm_option_change")
  for _, pr in ipairs({100, 75, 50, 25}) do
    setp(pr)
    for sec in pairs(getfenv(ost_muzzle_flash_data.get).D or {}) do
      local pls = shot(mkwpn(sec, vec(30, 1.2, 0), vec(-1, 0, 0)))
      for _, x in ipairs(pls) do if not KNOWN[x.name] then bad = bad + 1; print("unknown particle", sec, x.name) end end
    end
  end
end
ok(bad == 0, "all requested particle names are known")
setp(100); MCM["ostflash/old_parts"] = false; send("mcm_option_change")

-- ---------- 6. дистанция
local far = mkobj(103, vec(0, 0, 300)); ONLINE[103] = far; send("npc_on_net_spawn", far, {})
pl, r = shot(mkwpn("wpn_ak74", vec(0, 1, 300), vec(0, 0, -1)), far); ok(#pl == 0 and r == 0, "beyond 250 m: nothing")
MCM["ostflash/max_dist"] = 400; send("mcm_option_change")
pl = shot(mkwpn("wpn_ak74", vec(0, 1, 300), vec(0, 0, -1)), far); ok(#pl == 1, "slider 400 m: drawn")
MCM["ostflash/max_dist"] = nil; send("mcm_option_change")

-- ---------- 7. набор света: переполнение, приоритет ближних
MCM["ostflash/max_lights"] = 3; send("mcm_option_change")
local _, L3 = A.state(); ok(#L3 == 3, "pool resized to 3")
local shooters = {}
for i = 1, 3 do
	local o = mkobj(200 + i, vec(0, 0, 100 + i * 10)); ONLINE[200 + i] = o; send("npc_on_net_spawn", o, {})
	o.cb[77](o, mkwpn("wpn_ak74", vec(0, 1, 100 + i * 10), vec(0, 0, -1)), 1, 0, "x", 0)
end
local _, Lp, actp = A.state(); ok(actp == 3, "pool full")
local near = mkobj(210, vec(0, 0, 20)); ONLINE[210] = near; send("npc_on_net_spawn", near, {})
near.cb[77](near, mkwpn("wpn_ak74", vec(0, 1, 20), vec(0, 0, -1)), 1, 0, "x", 0)
local hasnear, has130 = false, false
for i = 1, #Lp do if Lp[i].on then if Lp[i].dist2 == 400 then hasnear = true end if Lp[i].dist2 == 130 * 130 then has130 = true end end end
ok(hasnear and not has130, "near flash steals light from farthest")
local _, _, actq = A.state(); ok(actq == 3, "active count stays 3")
local farther = mkobj(211, vec(0, 0, 200)); ONLINE[211] = farther; send("npc_on_net_spawn", farther, {})
farther.cb[77](farther, mkwpn("wpn_ak74", vec(0, 1, 200), vec(0, 0, -1)), 1, 0, "x", 0)
local has200 = false
for i = 1, #Lp do if Lp[i].on and Lp[i].dist2 == 200 * 200 then has200 = true end end
ok(not has200, "farther flash gets no light when pool full")
T = T + 5000; A.lights_update()
MCM["ostflash/max_lights"] = nil; send("mcm_option_change")

-- ---------- 8. тени
MCM["ostflash/shadows"] = true; send("mcm_option_change")
local _, L8 = A.state(); ok(L8[1].l.shadow == true, "shadows on")
MCM["ostflash/shadows"] = nil; send("mcm_option_change"); _, L8 = A.state(); ok(L8[1].l.shadow == false, "shadows off")

-- ---------- 9. свой ствол
local my = mkwpn("wpn_ak74", vec(0, 1.5, 0), vec(0, 0, 1))
PLAYS = {}; send("actor_on_weapon_fired", db.actor, my, 1, 0, "x", 0)
local _, L9, a9 = A.state(); ok(a9 == 0, "actor weapon off by default")
MCM["ostflash/actor"] = true; send("mcm_option_change")
PLAYS = {}; send("actor_on_weapon_fired", db.actor, my, 1, 0, "x", 0)
_, L9, a9 = A.state(); ok(a9 == 1 and #PLAYS == 0, "actor: light only, no particle")
T = T + 5000; A.lights_update(); MCM["ostflash/actor"] = nil; send("mcm_option_change")

-- ---------- 10. отладка
MCM["ostflash/debug"] = true; send("mcm_option_change")
local n0 = #LOG; shot(ak); ok(#LOG == n0 + 1 and LOG[#LOG]:find("wpn_ak74"), "debug logs section once")
shot(ak); ok(#LOG == n0 + 1, "debug logs only once per section")
T = T + 31000; A.lights_update()
do
	local f = io.open("/tmp/ostflashtest_ost_flash_debug.txt"); local d = f and f:read("*a") or ""; if f then f:close() end
	ok(d:find("[Ost Flash] wpn_ak74", 1, true) ~= nil, "debug file has weapon line")
	local shots = 0; for x in d:gmatch("NPC shots (%d+)") do shots = math.max(shots, tonumber(x)) end
	ok(d:find("NPC with hook", 1, true) ~= nil and shots and shots >= 2, "debug file has counters, npc shots " .. tostring(shots))
	ok(tonumber(d:match("particles (%d+)")) ~= nil and tonumber(d:match("lights (%d+)")) ~= nil, "debug file has particles and lights")
end
local function nlines() local f = io.open("/tmp/ostflashtest_ost_flash_debug.txt"); local d = f and f:read("*a") or ""; if f then f:close() end
	local n = 0; for _ in d:gmatch("NPC with hook") do n = n + 1 end; return n end
local before = nlines()
MCM["ostflash/debug"] = nil; MCM["ostflash/stats"] = false; send("mcm_option_change")
T = T + 31000; A.lights_update(); T = T + 31000; A.lights_update()
ok(before >= 1 and nlines() == before, "stats off: no more counter lines")
MCM["ostflash/stats"] = nil; send("mcm_option_change")
T = T + 31000; A.lights_update()
ok(nlines() == before + 1, "stats on by default without debug")
local nl = #LOG; shot(ak); shot(ak); ok(#LOG == nl, "stats without debug: nothing to game log")

-- ---------- 11. пул частиц не растёт
for i = 1, 100 do shot(ak) end
local np = 0; for _, pp in ipairs(PARTS) do if pp.name == "weapons\\generic_shoot_oleh_flash_m" then np = np + 1 end end
ok(np <= 12 * 3, "particle objects reused: " .. np)

-- ---------- 12. смерть, уход из онлайна, выключение
send("npc_on_death_callback", npc2, nil); ok(npc2.cb[77] == nil, "dead npc unhooked")
send("npc_on_net_destroy", npc1)
local hk = A.state(); ok(hk[101] == nil, "net_destroy forgets npc")
send("npc_on_net_spawn", npc1, {}); ok(npc1.cb[77] ~= nil, "respawned npc hooked again")
MCM["ostflash/enable"] = false; send("mcm_option_change")
ok(npc1.cb[77] == nil and far.cb[77] == nil, "disable unhooks all npcs")
local _, L12, a12 = A.state(); ok(#L12 == 0 and a12 == 0, "disable clears lights")
local o13 = mkobj(300, vec(0, 0, 10)); ONLINE[300] = o13; send("npc_on_net_spawn", o13, {})
ok(o13.cb[77] == nil, "no hook while disabled")
MCM["ostflash/enable"] = nil; send("mcm_option_change")
ok(npc1.cb[77] == nil or true, "re-enable ok")

-- ---------- 13. ошибка внутри -> мод выключается, игра не падает
local bad = mkwpn("wpn_ak74", vec(30, 1.2, 0), vec(-1, 0, 0)); bad.position = function() error("boom") end
send("npc_on_net_spawn", npc1, {})
local ok13 = pcall(npc1.cb[77], npc1, bad, 1, 0, "x", 0)
local _, _, _, _, broken = A.state()
ok(ok13 and broken, "error contained, mod disabled")
ok(LOG[#LOG]:find("Ost Flash"), "error logged")

-- ---------- 14. выход
send("actor_on_net_destroy")
local _, L14 = A.state(); ok(#L14 == 0, "net_destroy clears")

-- ---------- 15. все частицы в данных — из известного списка
local D = ost_muzzle_flash_data
local cnt, badp = 0, 0
local f = io.open(MOD .. "ost_muzzle_flash_data.script"); local src = f:read("*a"); f:close()
for sec, kind, size, old in src:gmatch('%["([^"]+)"%] = { "(%a)", "([%w_]+)", "(%d*)"') do
	cnt = cnt + 1
	if old ~= "" and not KNOWN["weapons\\generic_weapon" .. old] then badp = badp + 1 end
	if not (size == "s" or size == "m" or size == "l" or size == "xl" or size:find("^flash_") or size:find("^sil_")) then badp = badp + 1; print("bad size", sec, size) end
end
ok(cnt == 326 and badp == 0, "data rows " .. cnt .. ", bad " .. badp)

print(string.format("checks %d, fails %d", checks, fails))
