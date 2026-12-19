-- Тест Ost Thermal Memory: реальный z_mark_switch.script из 3DSS (клавиши, save/load), axr_main с local
-- intercepts (имена из файлов сборки), MCM через ui_mcm.get, сценарий «выбор -> смена локации -> сброс».
PASS, FAIL = 0, 0
local function check(c, msg) if c then PASS = PASS + 1 else FAIL = FAIL + 1; print("FAIL: " .. msg) end end
local function dummy() local t; t = setmetatable({}, {__index=function() return t end, __call=function() return t end}); return t end

-- ===== axr_main как в GAMMA =====
BAD_REG = {}
do
	local env = setmetatable({}, { __index = _G })
	local f = assert(loadstring([[
local intercepts = {}
for _, n in ipairs(REAL_CALLBACKS) do intercepts[n] = {} end
local nexti = {}
for k in pairs(intercepts) do nexti[k] = 1 end
function callback_set(name, f)
	if intercepts[name] then if not intercepts[name][f] then intercepts[name][f] = nexti[name]; nexti[name] = nexti[name] + 1 end
	else BAD_REG[#BAD_REG + 1] = name end
end
function callback_unset(name, f) if intercepts[name] then intercepts[name][f] = nil else BAD_REG[#BAD_REG + 1] = name end end
function make_callback(name, ...)
	if not intercepts[name] then return end
	local keys = {}
	for k in pairs(intercepts[name]) do keys[#keys + 1] = k end
	table.sort(keys, function(a, b) return intercepts[name][a] < intercepts[name][b] end)
	for _, f in ipairs(keys) do f(...) end
end
function _count(name) local n = 0 for _ in pairs(intercepts[name] or {}) do n = n + 1 end return n end
function _reset() for k in pairs(intercepts) do intercepts[k] = {} end end
]], "@axr_main.script"))
	setfenv(f, env); f(); axr_main = env
end
function RegisterScriptCallback(n, f) axr_main.callback_set(n, f) end
function UnregisterScriptCallback(n, f) axr_main.callback_unset(n, f) end
function SendScriptCallback(n, ...) axr_main.make_callback(n, ...) end

-- ===== окружение движка =====
CLOCK = 0
function time_global() return CLOCK end
function printf() end
DIK_keys = { DIK_EQUALS = 13, DIK_MINUS = 12 }
function sound_object() return { play = function() end } end
sound_object = setmetatable({ s2d = 0 }, { __call = function() return { play = function() end } end })
game = { play_hud_anm = function() end, translate_string = function(s) return s end,
	get_game_time = function() return { dateToString = function() return "19.12" end, timeToString = function() return "03:00" end } end,
	CTime = { DateToDay = 0, TimeToMinutes = 1 } }
LEVEL = "l08_yantar"
level = { name = function() return LEVEL end }
function getFS() return { update_path = function(_, root, f) return OUT_DIR .. "/" .. f end } end
TIPS = {}
news_manager = { send_tip = function(a, id) TIPS[#TIPS + 1] = id end }
ui_inventory = { UIInventory = { RMode_UpgradeYes = function() end } }
ui_workshop = { UIWorkshopUpgrade = { Upgrade = function() end } }
actor_menu = { is_hud_free = function() return true end }
MCM = {}
ui_mcm = { get = function(p) return MCM[p] end, get_mod_key = function(m) return m == 0 end }
z_3dss_shared = { ini_cache = function() local t = {} return function() return t end end,
	get = function(info, k, d) if info[k] ~= nil then return info[k] end return d end,
	effective_weapon_section = function(w) return w:section() end }
z_mark_switch_mcm = { get_config = function(k) return ({ keybind = 13, keybind_reverse = 12, modifier = 0, modifier_reverse = 0, press_type = 0, press_type_reverse = 0 })[k] end }
function IsWeapon(o) return o ~= nil end

-- оружие: MP5SD6 с T12W
local function make_wpn(id, sec, sight) return { _id = id, _sec = sec, _sight = sight,
	id = function(s) return s._id end, section = function(s) return s._sec end, cast_Weapon = function() return { GetZoomType = function() return 0 end } end } end
WPN = make_wpn(7001, "wpn_mp5sd_t12", "t12")
ACTOR = { alive = function() return true end, active_item = function() return WPN end }
db = { actor = ACTOR }
COUNT = 4          -- сколько режимов 3DSS считает у прицела сейчас
SENT = 0

-- ===== загрузка модулей как в движке: своё окружение с __index = _G =====
local function load_module(path, name)
	local fh = assert(io.open(path, "rb")); local src = fh:read("*a"); fh:close()
	local f = assert(loadstring(src, "@" .. name .. ".script"))
	local env = setmetatable({}, { __index = _G }); setfenv(f, env); f(); rawset(_G, name, env)
	return env
end

local saved_file = nil   -- m_data, как его пишет marshal (копия)
local function deep(t) if type(t) ~= "table" then return t end local r = {} for k, v in pairs(t) do r[k] = deep(v) end return r end

local function boot()    -- новая Lua-сессия: загрузка сейва
	axr_main._reset()
	load_module(MS_SCRIPT, "z_mark_switch")
	-- тяжёлые части 3DSS (чтение конфигов прицела) заменены моделью; ключи, метки и сейв — настоящие
	z_mark_switch.get_sight_section = function(w) return w._sight end
	z_mark_switch.update_shader = function() SENT = SENT + 1 end
	z_mark_switch.parse_parameters = function(w)
		return { ms_current = z_mark_switch.current_mark(w), ms_count = COUNT }
	end
	z_mark_switch.on_game_start = z_mark_switch.on_game_start  -- регистрирует настоящие колбэки
	z_mark_switch.init_bus = nil
	load_module(MOD_SCRIPT, "ost_thermal_memory_mcm")
	pcall(z_mark_switch.on_game_start)
	ost_thermal_memory_mcm.on_game_start()
	SendScriptCallback("load_state", deep(saved_file or {}))
	SendScriptCallback("actor_on_first_update")
end
local function save()
	local m = {}
	SendScriptCallback("save_state", m)
	saved_file = deep(m)
end
local function step(ms) local e = CLOCK + ms; while CLOCK < e do CLOCK = CLOCK + 50; SendScriptCallback("actor_on_update") end end
local function press(key) SendScriptCallback("on_key_release", key) end
local function mark() return z_mark_switch.current_mark(WPN) end
local function S() return ost_thermal_memory_mcm.get_state() end

-- 1. MCM: скан находит *_mcm.script, on_mcm_load отдаёт id и опции с колбэк-функциями модуля
boot()
local m = ost_thermal_memory_mcm.on_mcm_load()
check(m.id == "ostthermem" and #m.gr == 3, "on_mcm_load id/options")
check(#BAD_REG == 0, "all callback names exist in the build: " .. table.concat(BAD_REG, ","))
check(S().active, "active by default")
check(S().wrapped.apply_next_mark and S().wrapped.apply_previous_mark, "wrapped 3DSS key functions")
check(axr_main._count("actor_on_update") >= 2, "tick registered")

-- 2. игрок выбирает режим 2 клавишей «=» дважды
step(2000)
press(13); step(300); press(13); step(300)
check(mark() == 2, "3DSS mark after two presses = 2 (got " .. tostring(mark()) .. ")")
check(S().saved[7001] and S().saved[7001].mark == 2 and S().saved[7001].sight == "t12", "remembered mark 2 for t12")

-- 3. смена локации: автосейв -> новая сессия -> 3DSS на первых кадрах считает 2 режима и сбрасывает в 0
save()
COUNT = 2
boot()
z_mark_switch.set_mark(WPN, 0)          -- так делает clamp в parse_parameters 3DSS
step(500)
check(mark() == 0, "before start delay: no restore while 3DSS count is wrong")
step(1500)
check(mark() == 0, "count still 2: mark 2 not forced")
COUNT = 4                                -- 3DSS дочитал прицел
step(400)
check(mark() == 2, "restored to 2 after level change (got " .. tostring(mark()) .. ")")
local f = io.open(OUT_DIR .. "/ost_thermal_memory.txt"); local logtxt = f and f:read("*a") or ""; if f then f:close() end
check(logtxt:find(RESET_CP, 1, true) ~= nil, "log has reset line")
check(logtxt:find("l08_yantar") ~= nil, "log has level name")

-- 4. сброс без смены локации тоже чинится; повторные сбросы — не больше MAX_FIX за 10 с
z_mark_switch.set_mark(WPN, 0); step(300)
check(mark() == 2, "reset in session restored")
for i = 1, 8 do z_mark_switch.set_mark(WPN, 0); step(300) end
check(mark() == 0, "gives up after repeated resets (no fight with 3DSS)")
step(11000); z_mark_switch.set_mark(WPN, 0); step(300)
check(mark() == 2, "window passed: restores again")

-- 5. игрок сам выбирает режим «-» — это новый выбор, не сброс
press(12); step(300)
check(mark() == 1 and S().saved[7001].mark == 1, "reverse key = new pick 1")
step(3000)
check(mark() == 1, "pick 1 kept")

-- 6. другой прицел на том же стволе: старый выбор забывается
WPN._sight = "echo1"; z_mark_switch.set_mark(WPN, 0); step(300)
check(S().saved[7001] == nil and mark() == 0, "new sight: forget, no restore")
WPN._sight = "t12"

-- 7. ствол удалён: запись чистится
press(13); step(300)
check(S().saved[7001] ~= nil, "picked again")
SendScriptCallback("server_entity_on_unregister", { id = 7001 }, "se_weapon")
check(S().saved[7001] == nil, "unregister clears record")

-- 8. выключение в MCM: обёртки сняты, колбэки сняты, 3DSS как был
press(13); step(300)
local before = axr_main._count("actor_on_update")
MCM["ostthermem/enable"] = false
SendScriptCallback("mcm_option_change")
check(not S().active, "disabled")
check(z_mark_switch.apply_next_mark == S().wrapped.apply_next_mark or next(S().wrapped) == nil, "wrappers removed")
check(next(S().wrapped) == nil, "wrapped table empty")
check(axr_main._count("actor_on_update") == before - 1, "tick unregistered")
check(axr_main._count("save_state") == 1, "only 3DSS save_state left")
z_mark_switch.set_mark(WPN, 0); step(3000)
check(mark() == 0, "disabled: no restore")
local k = mark(); press(13); step(300)
check(mark() == (k + 1) % 4, "3DSS keys still work when disabled")
-- включить обратно
MCM["ostthermem/enable"] = true
SendScriptCallback("mcm_option_change")
check(S().active and S().wrapped.apply_next_mark, "re-enabled")

-- 9. без API 3DSS: мод не включается, предупреждение в игре
local keep = z_mark_switch.set_mark
MCM["ostthermem/enable"] = false; SendScriptCallback("mcm_option_change")
z_mark_switch.set_mark = nil
MCM["ostthermem/enable"] = true; SendScriptCallback("mcm_option_change")
check(not S().active and TIPS[1] == "st_ostthermem_noapi", "no API: stays off with in-game tip")
z_mark_switch.set_mark = keep

-- 10. журнал выключен — файл не пишется
MCM["ostthermem/enable"] = true; MCM["ostthermem/log"] = false; SendScriptCallback("mcm_option_change")
os.remove(OUT_DIR .. "/ost_thermal_memory.txt")
press(13); step(300); if mark() == 0 then press(13); step(300) end; z_mark_switch.set_mark(WPN, 0); step(300)
check(io.open(OUT_DIR .. "/ost_thermal_memory.txt") == nil, "log off: no file")
check(mark() ~= 0, "log off: restore still works")

-- 11. запасной путь: 3DSS вызывает другую функцию (обёртка не срабатывает), остаётся отпускание клавиши
MCM["ostthermem/log"] = true
local orig_next = S().wrapped.apply_next_mark
z_mark_switch.apply_next_mark = orig_next     -- обёртку обошли
press(13); step(300)
local picked = mark()
check(S().saved[7001] and S().saved[7001].mark == picked, "fallback: key release + change = pick " .. picked)
step(2000); z_mark_switch.set_mark(WPN, (picked + 1) % 4); step(500)
check(mark() == picked, "fallback: reset restored")
