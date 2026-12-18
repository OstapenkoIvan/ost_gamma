-- универсальная заглушка
local function dummy() local t; t = setmetatable({}, {__index=function() return t end, __call=function() return t end}); return t end
local MCMSRC = arg_mcm
local SCRIPTS = arg_scripts -- { name = path }
local G = _G
setmetatable(G, {__index = function(t, k)
	local p = SCRIPTS[k]
	if p then
		local fh = io.open(p); local code = fh:read("*a"); fh:close()
		local f, e = loadstring(code, "@" .. k .. ".script"); assert(f, e)
		local env = setmetatable({}, {__index = G}); setfenv(f, env); f(); rawset(G, k, env); return env
	end
	return nil
end})
printf = function(...) end
printe = function(...) local ok, s = pcall(string.format, ...); print("PRINTE", s) end
bit_or = function(a,b) return 0 end
FS = { FS_ListFiles = 1, FS_RootOnly = 2 }
local files = {}
for name in pairs(SCRIPTS) do if name:match("mcm$") then files[#files+1] = name .. ".script" end end
getFS = function() return {
	file_list_open_ex = function(self, a, b, mask) return { Size = function() return #files end, GetAt = function(_, i) local n = files[i+1]; return { NameShort = function() return n end, Size = function() return 100 end } end } end,
	update_path = function() return "/tmp/x" end, exist = function() return nil end } end
ini_file_ex = function() return dummy() end
ini_file = function() return dummy() end
for _, k in ipairs({"game","level","alife","db","news_manager","xml_parser","utils_data","utils_xml","CScriptXmlInit","CUIScriptWnd","ui_events","DIK_keys","key_bindings","bind_to_dik","dik_to_bind","axr_main","device","get_console","exec_console_cmd","time_global","time_continual","DEV_DEBUG","get_console_cmd","marshal","utils_ui","clamp","round_idp","str_explode","is_not_empty","empty_table","copy_table","dup_table","spairs","RegisterScriptCallback","UnregisterScriptCallback","SendScriptCallback","AddScriptCallback","class","GetARGB","vector2","Frect","get_hud","main_menu","CUIMessageBoxEx","is_empty","trim","string_expl","get_device","dxml_core","mcm_log","print_tip","callstack","get_session_id"}) do rawset(G, k, rawget(G,k) or dummy()) end
-- sim2: свежая установка — в конфиге значений нет, get() отдаёт значения по умолчанию
axr_main = { config = { r_value = function() return nil end, w_value = function() end, save = function() end } }
local function real_ini() return { r_value = function(self, sec, key, typ, def) if def ~= nil then return def end return "K" .. tostring(key) end,
	section_exist = function() return true end, line_exist = function() return false end, w_value = function() end, save = function() end } end
ini_file_ex = function() return real_ini() end
ini_file = function() return real_ini() end
round_idp = function(v) return v end
clamp = function(v, a, b) if v < a then return a elseif v > b then return b end return v end
game = { translate_string = function(s) return s end, get_game_time = function() return dummy() end }
display_key = function() return "" end
rawset(G, "class", function(name) return function(base) rawset(G, name, setmetatable({}, {__call=function() return dummy() end})) end end)
str_explode = function(s, sep) local t = {}; for p in (s .. sep):gmatch("(.-)" .. sep:gsub("%p","%%%0")) do t[#t+1] = p end; return t end
is_not_empty = function(t) return t and next(t) ~= nil end
empty_table = function(t) for k in pairs(t) do t[k] = nil end end
copy_table = function(d, s) for k, v in pairs(s) do d[k] = v end end
dup_table = function(s) local d = {}; for k, v in pairs(s) do d[k] = v end; return d end
time_continual = function() return 0 end
local f = assert(loadstring(io.open(MCMSRC):read("*a"), "@ui_mcm.script"))
local env = setmetatable({}, {__index = G}); setfenv(f, env)
local ok, e = pcall(f); print("load ui_mcm:", ok, e)
rawset(G, "ui_mcm", env)
local ok2, e2 = pcall(env.init_opt_base); print("init_opt_base:", ok2, e2)
for _, p in ipairs(arg_paths) do print(p, pcall(env.get, p)) end
