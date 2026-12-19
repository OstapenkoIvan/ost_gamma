-- Связка «Ost Core 0.1 + AI Probe 1.5 + Profiler 1.3» на стенде «как в игре»: настоящий axr_main и его
-- on_game_start (порядок файлов по алфавиту: зонд грузится раньше Core), MCM-скан, события через
-- SendScriptCallback, сохранение и загрузка, выключение Core, установка без Core.
OUT = OUT or "/tmp/ostcore_test_integ"
SCRIPTS = {}
for _, n in ipairs({ "ost_core_mcm", "ost_core_events", "ost_core_log", "ost_core_store", "ost_ai_probe_mcm", "ost_profiler_mcm" }) do
	SCRIPTS[n] = ALL_SCRIPTS[n]
end
dofile(MOD_DIR .. "/core/test/harness.lua")
clear_out()

-- заглушки мира для зонда (запись и перепись работают с пустым миром)
function alife_object() return nil end
function alife() return { object = function() return nil end, level_name = function() return "l01_escape" end } end
stalker_ids = {}
game.get_game_time = function() return { diffSec = function() return GSEC end } end
GSEC = 1000
level.get_start_time = function() return 0 end
level.get_time_days = function() return 3 end
level.get_time_hours = function() return 12 end
level.get_time_minutes = function() return 5 end
level.get_time_factor = function() return 10 end
function device() return { cam_pos = { x = 0, y = 0, z = 0 } } end

-- ===== 1. загрузка: Core ставит только служебные подписки, моды — свои через Core =====
local e0 = engine_total()
MCM["ostprobe/enable"] = true
game_start()
local P, F = ost_ai_probe_mcm._test_api(), ost_profiler_mcm._test_api()
ok(P.core() ~= nil and F.core() ~= nil, "probe and profiler attached to Core during on_game_start")
ok(#ost_core_mcm.clients_list() == 2, "two clients")
ok(not log_has("doesn't exist"), "no unknown events registered")
-- служебные Core (8 + очистка данных объектов для зонда) + клавиши зонда и профайлера (одна подписка)
ok(engine_total() - e0 == 10, "engine subscriptions after load: 9 Core service + on_key_press, got " .. (engine_total() - e0))
ok(engine_count("actor_on_update") == 0, "no per-frame work before the actor appears")
local mcm = mcm_scan()
ok(mcm.ost_core_mcm and mcm.ost_ai_probe_mcm and mcm.ost_profiler_mcm, "MCM scan finds all three menus")

-- ===== 2. первое обновление: самопроверка, профайлер стартует, зонд пишет =====
db.actor = { id = function() return 0 end, position = function() return { x = 0, y = 0, z = 0 } end }
local real_make = axr_main.make_callback
SendScriptCallback("actor_on_first_update")
ok(F.active(), "profiler started at first update (default on)")
ok(axr_main.make_callback ~= real_make, "profiler measures make_callback")
ok(P.R().on, "probe recording started (auto record)")
ok(P.CS().on and P.NP().on, "census and roster started")
ok(engine_count("actor_on_update") == 1, "one engine subscription for actor_on_update shared by probe and profiler")
ok(ost_core_events.count(nil, "actor_on_update") == 3, "three consumers behind it (probe recording, probe census, profiler)")
local log = slurp("ost_core_log.txt")
ok(log and log:find("ostprobe Ost AI Probe v1.5 (interface 1) store v1", 1, true), "probe listed in self-check")
ok(log and log:find("ostprof Ost Profiler v1.3 (interface 1)", 1, true), "profiler listed in self-check")
-- самопроверка при загрузке идёт раньше старта профайлера; повторная (кнопка MCM) видит его подмену
ost_core_mcm.btn_check()
log = slurp("ost_core_log.txt")
ok(log and log:find("axr_main.make_callback%s+ost_profiler_mcm.script:%d+ %(Ost mod, expected%)"), "profiler's make_callback recognised as an Ost mod")

-- ===== 3. работа: события, кадры, отчёт профайлера с разделом Core =====
for i = 1, 30 do
	advance(16)
	SendScriptCallback("actor_on_update")
	SendScriptCallback("npc_on_hear_callback", nil, nil, 1, nil, 0.5)
end
SendScriptCallback("squad_on_npc_creation", { player_id = "stalker", m_game_vertex_id = 1 })
ok(P.R().counts.npc_on_hear_callback == 30, "probe counted hear events through Core")
F.write()
local rep = slurp("ost_profiler_report.txt")
ok(rep and rep:find("OST CORE CONSUMERS", 1, true), "profiler report has the Core section")
ok(rep and rep:find("ostprobe   npc_on_hear_callback | ost_ai_probe_mcm:", 1, true), "probe handler visible behind the Core dispatcher")
ok(rep and rep:find("ost_core_events", 1, true), "Core dispatcher measured by the profiler")
ok(slurp("ost_profiler_history.txt") ~= nil, "history appended")
local rep1 = rep
F.write()
rep = slurp("ost_profiler_report.txt")
ok(rep and rep ~= rep1 and select(2, rep:gsub("Ost Profiler %- report #", "")) == 1, "report file replaced, not appended")

-- ===== 4. сохранение: файлы дописаны, данные зонда в сохранении =====
local md = {}
SendScriptCallback("save_state", md)
ok(type(md.ost_core) == "table" and type(md.ost_core.mods) == "table", "Core table in the save (probe section appears with the first NPC)")
ok((slurp("ost_ai_probe_events.txt") or ""):find("RECORDING", 1, true), "events file written on save")
ok((slurp("ost_ai_probe_npc.csv") or ""):find("session", 1, true), "roster file has the session row")

-- ===== 5. выключение Core в MCM: всё замолкает и возвращается =====
TIPS = {}
MCM["ostcore/on"] = false
SendScriptCallback("on_option_change", true)
SendScriptCallback("mcm_option_change", {})
ok(not P.R().on and not P.CS().on, "Core off: probe stopped recording and census")
ok(not F.active() and axr_main.make_callback == real_make, "Core off: profiler stopped, make_callback restored")
ok(engine_total() - e0 == 4, "Core off: only Core option, save and load listeners left, got " .. (engine_total() - e0))
ok((slurp("ost_ai_probe_events.txt") or ""):find("----- END -----", 1, true), "probe summary written when Core goes off")
MCM["ostcore/on"] = true
SendScriptCallback("on_option_change", true)
ok(P.R().on and F.active(), "Core on again: probe and profiler resume")
ok(engine_count("actor_on_update") == 1, "per-frame subscription back")

-- ===== 6. выход в меню: итог записан, подписки модов сняты =====
SendScriptCallback("actor_on_net_destroy")
ok(not P.R().on and not F.active() and axr_main.make_callback == real_make, "net destroy stops both")
ok(engine_count("actor_on_update") == 0, "no per-frame subscription after exit")
log = slurp("ost_core_log.txt")
ok(log:find("session end", 1, true) and log:find("-- stats after", 1, true), "Core session end with stats")
ok(log:find("ostprobe   step census_scan_all", 1, true), "census scan step measured")
local ev = slurp("ost_ai_probe_events.txt")
local _, nend = ev:gsub("----- END -----", "")
ok(nend == 2, "probe wrote both chunk summaries, got " .. nend)

-- ===== 7. выключенный в MCM зонд ничего не слушает, кроме служебного =====
MCM["ostprobe/enable"] = false
SendScriptCallback("actor_on_first_update")
ok(not P.R().on and not P.CS().on, "probe off in MCM: nothing runs")
local pc = 0
for evn in pairs(ost_core_events._test_api().subs) do pc = pc + ost_core_events.count(P.core(), evn) end
ok(pc == 3, "probe off in MCM: only its 3 idle consumers, got " .. pc)
SendScriptCallback("actor_on_net_destroy")

-- ===== 8. установка без Core: моды выключены, одно оповещение, подписки не остаются =====
for k in pairs(LOADED) do if k ~= "axr_main" then LOADED[k] = nil; rawset(_G, k, nil) end end
SCRIPTS = { ost_ai_probe_mcm = ALL_SCRIPTS.ost_ai_probe_mcm, ost_profiler_mcm = ALL_SCRIPTS.ost_profiler_mcm }
TIPS = {}
local e1 = engine_total()
db.actor = nil
game_start()
ok(ost_ai_probe_mcm._test_api().core() == nil and ost_profiler_mcm._test_api().core() == nil, "no Core: clients not attached")
ok(engine_total() - e1 == 2 and engine_count("actor_on_first_update") >= 2, "no Core: one temporary subscription each")
db.actor = { id = function() return 0 end }
SendScriptCallback("actor_on_first_update")
ok(engine_total() == e1, "no Core: temporary subscriptions removed after the notice")
local nprobe, nprof = false, false
for _, t in ipairs(TIPS) do
	if t == "st_ostprobe_no_core" then nprobe = true end
	if t == "st_ostprof_no_core" then nprof = true end
end
ok(nprobe and nprof, "no Core: each mod shows one notice")
ok(log_has("Ost Core (interface 1) not found"), "no Core: line in the game log")

print(string.format("test_integ: %d passed, %d failed", PASS, FAIL))
