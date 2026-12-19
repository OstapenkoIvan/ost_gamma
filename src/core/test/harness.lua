-- Стенд «как в игре» для Ost Core и его клиентов.
-- Настоящий axr_main.script из exe (user_anom) с local intercepts, ярусами и проверкой имён;
-- настоящий spairs (копия _g_patches из теста Ost Perf); имена событий — из файлов сборки (run.py).
-- Пространства имён скриптов грузятся лениво при первом обращении, как в движке; on_game_start зовёт
-- настоящий axr_main.on_game_start по списку файлов (по алфавиту).
-- Глобалы от run.py: REAL_CALLBACKS, AXR_PATH, SPAIRS_PATH, SCRIPTS (имя -> путь), OUT (папка appdata)

PASS, FAIL = 0, 0
function ok(c, m)
	if c then PASS = PASS + 1 else FAIL = FAIL + 1; print("FAIL: " .. tostring(m)) end
	return c
end

-- ===== время =====
T_GAME, T_REAL = 100000, 500000
function time_global() return T_GAME end
function time_continual() return T_REAL end
function advance(ms) T_GAME = T_GAME + ms; T_REAL = T_REAL + ms end

-- ===== таймер движка (микросекунды, накопительный, как profile_timer) =====
local clock = os.clock
local PT = {}
PT.__index = PT
function profile_timer() return setmetatable({ acc = 0, mark = 0, st = 0 }, PT) end
function PT:start() if self.mark > 0 then self.mark = self.mark + 1 return end self.mark = 1; self.st = clock() * 1e6 end
function PT:stop()
	if self.mark == 0 then return end
	self.mark = self.mark - 1
	if self.mark > 0 then return end
	local f = clock() * 1e6
	if f > self.st then self.acc = self.acc + (f - self.st) end
end
function PT:time() return self.acc end

-- ===== журнал игры =====
LOG = {}
function printf(fmt, ...)
	local okf, s = pcall(string.format, fmt, ...)
	LOG[#LOG + 1] = okf and s or tostring(fmt)
end
printe = printf
function callstack() LOG[#LOG + 1] = "<callstack>" end
function log_has(pat)
	for i = 1, #LOG do if LOG[i]:find(pat, 1, true) then return true end end
	return false
end

-- ===== таймер-события (поведение кучи из _g_patches: тот же id, пока он в очереди, — игнор; true — удалить) =====
TE = {}
function CreateTimeEvent(ev, act, sec, f, ...)
	for _, n in ipairs(TE) do if n.ev == ev and n.act == act then return end end
	TE[#TE + 1] = { ev = ev, act = act, t = time_global() + sec * 1000, f = f, p = { ... } }
end
function RemoveTimeEvent(ev, act)
	for i = #TE, 1, -1 do if TE[i].ev == ev and TE[i].act == act then table.remove(TE, i) end end
end
function run_time_events()
	local n = 0
	local again = true
	while again do
		again = false
		table.sort(TE, function(a, b) return a.t < b.t end)
		for i, node in ipairs(TE) do
			if node.t < time_global() then
				local r = node.f(unpack(node.p))
				n = n + 1
				if r == true then
					for j = #TE, 1, -1 do if TE[j] == node then table.remove(TE, j) end end
				end
				again = true
				break
			end
		end
	end
	return n
end

-- ===== файлы appdata =====
OUT = OUT or "/tmp/ostcore_test"
os.execute("mkdir -p " .. OUT)
function clear_out() os.execute("rm -f " .. OUT .. "/ost_*") end
function slurp(n)
	local f = io.open(OUT .. "/" .. n)
	if not f then return nil end
	local s = f:read("*a")
	f:close()
	return s
end

-- ===== прочие заглушки движка =====
db = { actor = nil, storage = {} }
TIPS = {}
news_manager = { send_tip = function(a, m, t, s, show) TIPS[#TIPS + 1] = m end }
game = { translate_string = function(s) return s end }
MCM = {}
ui_mcm = { get = function(k) return MCM[k] end, kb_mod_radio = "radio_h", get_mod_key = function() return true end }
level = { name = function() return "l01_escape" end }
GAME_VERSION = "1.5.3"
MODDED_EXES_VERSION = 20261127
FS = { FS_ListFiles = 1, FS_RootOnly = 2 }
function bit_or(a, b) return a + b end
function ini_file_ex() return { section_exist = function() return true end, w_value = function() end, save = function() end,
	r_value = function() return nil end } end
function get_console() return { execute = function() end } end
alife_storage_manager = { get_state = function() return nil end }
story_objects = { register = function() end, unregister = function() end, check_spawn_ini_for_story_id = function() end }
AC_ID = 0

-- список скриптов для axr_main.on_game_start (по алфавиту, как отдаёт файловая система)
function getFS()
	return {
		update_path = function(self, a, f) return OUT .. "/" .. f end,
		file_list_open_ex = function(self, root, flags, mask)
			local files = {}
			for name in pairs(SCRIPTS) do files[#files + 1] = name .. ".script" end
			table.sort(files)
			return { Size = function() return #files end,
				GetAt = function(_, i) local n = files[i + 1]; return { NameShort = function() return n end, Size = function() return 100 end } end }
		end,
	}
end

-- ===== ленивые пространства имён, как в движке =====
LOADED = {}
function load_script(name, path)
	local fh = assert(io.open(path), "no file " .. path)
	local code = fh:read("*a")
	fh:close()
	local f = assert(loadstring(code, "@E:\\gamma\\anomaly\\gamedata\\scripts\\" .. name .. ".script"))
	local env = setmetatable({}, { __index = _G })
	rawset(_G, name, env) -- имя видно уже во время загрузки (как в движке)
	setfenv(f, env)
	f()
	LOADED[name] = true
	return env
end
setmetatable(_G, { __index = function(t, k)
	local p = SCRIPTS and SCRIPTS[k]
	if p and not LOADED[k] then return load_script(k, p) end
	return nil
end })

-- ===== spairs и axr_main из файлов игры =====
dofile(SPAIRS_PATH)
CALLBACKS_PRE, CALLBACKS_NORMAL, CALLBACKS_POST = 0, 1, 2
load_script("axr_main", AXR_PATH)
local function ic()
	local i = 1
	while true do
		local n, v = debug.getupvalue(axr_main.callback_set, i)
		if not n then return nil end
		if n == "intercepts" then return v end
		i = i + 1
	end
end
INTERCEPTS = ic()
assert(INTERCEPTS, "intercepts upvalue in real axr_main")
local base = 0
for _ in pairs(INTERCEPTS) do base = base + 1 end
for _, n in ipairs(REAL_CALLBACKS) do if not INTERCEPTS[n] then axr_main.callback_add(n) end end
-- как _g.script (Log spam remover) + _g_patches.script
function RegisterScriptCallback(name, f, ...) axr_main.callback_set(name, f, ...) end
function RegisterScriptCallbackPost(name, f, before, after, ...) axr_main.callback_set(name, f, before, after, CALLBACKS_POST, ...) end
function UnregisterScriptCallback(name, f) axr_main.callback_unset(name, f) end
function SendScriptCallback(name, ...)
	axr_main.make_callback(name, ...)
	if axr_main[name] then axr_main[name](...) end
end
function AddScriptCallback(name) axr_main.callback_add(name) end

-- подписчиков на событие в движке
function engine_count(name)
	local n = 0
	for _ in pairs(INTERCEPTS[name] or {}) do n = n + 1 end
	return n
end
function engine_total(names)
	local n = 0
	for name, t in pairs(INTERCEPTS) do
		if not names or names[name] then for _ in pairs(t) do n = n + 1 end end
	end
	return n
end

-- загрузка игры: все скрипты, потом их on_game_start (настоящий axr_main.on_game_start)
function game_start()
	axr_main.on_game_start()
end

-- MCM: как ui_mcm — каждый *mcm.script с on_mcm_load
function mcm_scan()
	local res = {}
	local names = {}
	for name in pairs(SCRIPTS) do names[#names + 1] = name end
	table.sort(names)
	for _, name in ipairs(names) do
		if name:match("mcm$") and _G[name] and _G[name].on_mcm_load then res[name] = _G[name].on_mcm_load() end
	end
	return res
end

print(string.format("harness: real axr_main intercepts %d, with AddScriptCallback names %d", base, (function() local n = 0 for _ in pairs(INTERCEPTS) do n = n + 1 end return n end)()))
