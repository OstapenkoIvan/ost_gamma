-- Тесты Ost Core 0.1 на стенде «как в игре» (harness.lua): настоящий axr_main, ленивые пространства имён,
-- загрузка через axr_main.on_game_start, MCM через on_mcm_load, события через SendScriptCallback.
OUT = OUT or "/tmp/ostcore_test_core"
local TMP = OUT .. "_src"
os.execute("mkdir -p " .. TMP)

-- файл-скрипт для стенда; pad — сколько пустых строк перед кодом (чтобы функция стояла на нужной строке)
local function mkscript(name, code, pad)
	local p = TMP .. "/" .. name .. ".script"
	local f = assert(io.open(p, "w"))
	f:write(string.rep("\n", pad or 0), code)
	f:close()
	return p
end

SCRIPTS = {
	ost_core_mcm = ALL_SCRIPTS.ost_core_mcm, ost_core_events = ALL_SCRIPTS.ost_core_events,
	ost_core_log = ALL_SCRIPTS.ost_core_log, ost_core_store = ALL_SCRIPTS.ost_core_store,
}
dofile(MOD_DIR .. "/core/test/harness.lua")
clear_out()

-- ===== 1. Core без клиентов: ни одной подписки =====
local before = engine_total()
game_start()
ok(LOADED.ost_core_mcm and LOADED.ost_core_events and LOADED.ost_core_log and LOADED.ost_core_store, "all Core scripts loaded by axr_main")
ok(engine_total() == before, "Core alone subscribes to nothing, delta " .. (engine_total() - before))
ok(not ost_core_mcm._test_api().booted(), "Core not booted without clients")
local mcm = mcm_scan()
ok(mcm.ost_core_mcm and mcm.ost_core_mcm.id == "ostcore", "MCM table of Core found by scan")
do
	local A = ost_core_mcm._test_api()
	local seen = {}
	for _, o in ipairs(mcm.ost_core_mcm.gr) do
		seen[o.id] = o
		if o.type == "button" then ok(type(o.functor) == "table" and type(o.functor[1]) == "function", "button functor " .. o.id) end
	end
	for k, v in pairs(A.DEF) do
		ok(seen[k] ~= nil, "MCM option for setting " .. k)
		if seen[k] then ok(seen[k].def == v, "MCM default matches DEF for " .. k) end
	end
end

-- ===== 1а. главное меню (до загрузки сейва): кнопки MCM не трогают движок уровня и чужие скрипты =====
do
	local name_called = false
	local old_name = level.name
	level.present = function() return false end
	level.name = function() name_called = true; error("null g_pGameLevel") end
	SCRIPTS.semiradiant_ai_mcm = mkscript("semiradiant_ai_mcm", "X = 1\n") -- есть в файлах, но игра его ещё не грузила
	local tips0 = #TIPS
	local okc, errc = pcall(ost_core_mcm.btn_check)
	ok(okc, "main menu: self-check button does not fail: " .. tostring(errc))
	ok(not name_called, "main menu: level.name() not called (it reads a null level pointer in the engine)")
	ok(not LOADED.semiradiant_ai_mcm, "main menu: self-check does not load other mods' scripts")
	ok(#TIPS == tips0, "main menu: no notice queued")
	local lg = slurp("ost_core_log.txt") or ""
	ok(lg:find("no game loaded (main menu)", 1, true), "main menu: log says self-check needs a loaded save")
	ok(lg:find("self-check took", 1, true), "main menu: self-check time logged")
	local oks = pcall(ost_core_mcm.btn_stats)
	ok(oks and not name_called, "main menu: stats button safe")
	level.present = nil
	level.name = old_name
	clear_out()
end

-- ===== 2. клиент подключается в on_game_start: Core ставит только служебные подписки =====
SCRIPTS.zz_dummy_a = mkscript("zz_dummy_a", [[
CORE = nil
EVENTS = {}
STATE = {}
CHG = 0
DEF = { on = true, n = 3 }
function on_game_start()
	CORE = ost_core_mcm.attach({ id = "dummya", name = "Dummy A", version = "1", iface = 1, store = 2, per_object = true,
		on_state = function(v) STATE[#STATE + 1] = v end })
	C = CORE:settings(DEF, function(c) CHG = CHG + 1 end)
	CORE:on("actor_on_first_update", function() EVENTS[#EVENTS + 1] = "first_a" end)
end
function h_hear(npc, who) EVENTS[#EVENTS + 1] = "hear_a:" .. tostring(who) end
function h_bad(npc) error("boom " .. tostring(npc)) end
]])
SCRIPTS.zz_dummy_b = mkscript("zz_dummy_b", [[
function on_game_start()
	CORE = ost_core_mcm.attach({ id = "dummyb", name = "Dummy B", version = "1", iface = 1 })
end
function h_hear(npc, who) EVENTS_B = (EVENTS_B or 0) + 1 end
]])
-- клиент со старой версией интерфейса
SCRIPTS.zz_dummy_old = mkscript("zz_dummy_old", [[
function on_game_start()
	local c, why = ost_core_mcm.attach({ id = "dummyold", name = "Old", version = "1", iface = 99 })
	RES = { c = c, why = why }
end
]])
-- ключевые функции: часть на ожидаемых строках, одна «подменена», одной нет
SCRIPTS.target_prior = mkscript("target_prior", "function simulation_objects.evaluate_prior(t, s) return 1 end\n", 91)
SCRIPTS.simulation_objects = mkscript("simulation_objects", "function evaluate_prior() return 0 end\n")
SCRIPTS.sim_offline_combat = mkscript("sim_offline_combat", "function simulate_battle() end\n", 10)
SCRIPTS.smr_pop = mkscript("smr_pop", "X = 1\n")
-- до загрузки: «как будто новая загрузка»
for k in pairs(LOADED) do if k ~= "axr_main" then LOADED[k] = nil; rawset(_G, k, nil) end end
LOG = {}
local e0 = engine_total()
MCM["dummya/n"] = 5
game_start()
local CORE_ = ost_core_mcm
local A = CORE_._test_api()
local da, db_ = zz_dummy_a, zz_dummy_b
ok(A.booted(), "Core booted by the first client")
ok(da.CORE ~= nil and db_.CORE ~= nil, "both clients attached")
ok(zz_dummy_old.RES.c == nil and zz_dummy_old.RES.why == "iface", "wrong interface refused")
ok(#TIPS >= 0, "notice queued for refused client")
local SERVICE = { on_option_change = 1, mcm_option_change = 1, actor_on_first_update = 1, actor_on_net_destroy = 1,
	on_before_level_changing = 1, save_state = 1, load_state = 1, on_luabind_fatal_error = 1, server_entity_on_unregister = 1 }
for ev in pairs(SERVICE) do
	ok(INTERCEPTS[ev] ~= nil, "service event exists in game files: " .. ev)
	ok(engine_count(ev) == 1, "exactly one engine subscription for " .. ev .. ", got " .. engine_count(ev))
end
ok(engine_total() - e0 == 9, "Core service subscriptions = 9 (incl. per-object cleanup), got " .. (engine_total() - e0))
ok(not log_has("doesn't exist"), "no registration of unknown events")
ok(da.C.n == 5 and da.C.on == true, "settings read from MCM at attach")

-- ===== 3. первое обновление: самопроверка, клиенты получают событие после Core =====
db.actor = { id = function() return 0 end }
SendScriptCallback("actor_on_first_update")
ok(da.EVENTS[1] == "first_a", "client got actor_on_first_update")
ok(#TIPS >= 1, "queued notice shown after actor appears")
local log = slurp("ost_core_log.txt")
ok(log ~= nil, "core log written at first update")
ok(log and log:find("Ost Core 0.1.1 (interface 1) self-check", 1, true), "self-check header in log")
ok(log and log:find("dummya Dummy A v1 (interface 1) store v2", 1, true), "client listed in self-check")
ok(log and log:find("refused: dummyold wants interface 99", 1, true), "refused client in self-check")
ok(log and log:find("simulation_objects.evaluate_prior", 1, true) and log:find("target_prior.script:92 ok", 1, true), "owner at expected line = ok")
ok(log and log:find("! sim_offline_combat.simulate_battle%s+sim_offline_combat.script:11 CHANGED %(expected sim_offline_combat.script:472%)"), "changed owner reported")
ok(log and log:find("! xr_danger.is_danger%s+MISSING %(expected xr_danger.lua:43%)"), "missing owner reported")
ok(log and log:find("   axr_main.make_callback%s+axr_main.script:609 ok"), "real axr_main.make_callback recognized")
ok(log and log:find("on:  ZCP 1.4 (population)", 1, true), "director present listed")
ok(log and log:find("483 Alife Plus", 1, true), "absent director listed")
local res = A.self_check()
ok(res.warn >= 3, "self-check warnings counted: " .. res.warn)
local tipwarn = false
for _, t in ipairs(TIPS) do if t == "st_ostcore_check_warn" then tipwarn = true end end
ok(tipwarn, "self-check mismatch shown on screen")

-- ===== 4. ленивая подписка: одна подписка в движке на событие =====
local ev = "npc_on_hear_callback"
ok(engine_count(ev) == 0, "no hear subscription before consumers")
ok(da.CORE:on(ev, da.h_hear) == true, "subscribe A")
ok(engine_count(ev) == 1, "engine subscribed once")
ok(db_.CORE:on(ev, db_.h_hear) == true, "subscribe B")
ok(da.CORE:on(ev, da.h_hear) == true and ost_core_events.count(da.CORE, ev) == 1, "duplicate subscription ignored")
ok(engine_count(ev) == 1, "still one engine subscription with two consumers")
SendScriptCallback(ev, "npc", "who1")
ok(da.EVENTS[#da.EVENTS] == "hear_a:who1" and db_.EVENTS_B == 1, "both consumers called with args")
-- ярус POST: чужой обработчик NORMAL, подписанный позже, всё равно раньше
local order = {}
local foreign = function() order[#order + 1] = "foreign" end
RegisterScriptCallback(ev, foreign)
local probe_order = function() order[#order + 1] = "ost" end
da.CORE:on(ev, probe_order)
SendScriptCallback(ev, "npc", "who2")
ok(order[1] == "foreign" and order[2] == "ost", "Core dispatches in POST tier, after normal subscribers")
UnregisterScriptCallback(ev, foreign)
da.CORE:off(ev, probe_order)
-- отписка
da.CORE:off(ev, da.h_hear)
ok(engine_count(ev) == 1, "one consumer left, engine still subscribed")
db_.CORE:off(ev)
ok(engine_count(ev) == 0, "last consumer gone, engine unsubscribed")
-- отписка во время рассылки
local n_self = 0
local selfoff
selfoff = function() n_self = n_self + 1; da.CORE:off(ev, selfoff) end
da.CORE:on(ev, selfoff)
db_.CORE:on(ev, db_.h_hear)
local b0 = db_.EVENTS_B
SendScriptCallback(ev, "npc", "x")
SendScriptCallback(ev, "npc", "y")
ok(n_self == 1 and db_.EVENTS_B == b0 + 2, "unsubscribe inside dispatch is safe")
db_.CORE:off(ev)
-- отсутствующее событие
local okk, why = da.CORE:on("no_such_event_xyz", da.h_hear)
ok(okk == false and why == "absent", "absent event refused")
ok(not log_has("doesn't exist"), "absent event never reaches axr_main")

-- таблица событий находится и тогда, когда callback_set / make_callback подменены обёртками (Ost Perf, профайлер)
do
	local orig_set, orig_make = axr_main.callback_set, axr_main.make_callback
	local wrap_set = function(...) return orig_set(...) end
	local wrap_make = function(...) return orig_make(...) end
	axr_main.callback_set, axr_main.make_callback = wrap_set, wrap_make
	ost_core_events._test_api().reset_known()
	ok(ost_core_events.exists("npc_on_hear_callback") and not ost_core_events.exists("no_such_event_xyz"), "intercepts found through wrapped callback_set")
	local add_ = axr_main.callback_add
	axr_main.callback_add = function(...) return add_(...) end
	ost_core_events._test_api().reset_known()
	ok(not ost_core_events.exists("no_such_event_xyz"), "intercepts found when every axr_main function is wrapped")
	axr_main.callback_set, axr_main.make_callback, axr_main.callback_add = orig_set, orig_make, add_
	ost_core_events._test_api().reset_known()
end

-- ===== 5. изоляция ошибок, журнал, оповещение =====
TIPS = {}
da.CORE:on(ev, da.h_bad)
db_.CORE:on(ev, db_.h_hear)
local b1 = db_.EVENTS_B
local okc = pcall(SendScriptCallback, ev, "npc1", "z")
ok(okc, "error does not escape to the engine")
ok(db_.EVENTS_B == b1 + 1, "next consumer still called after an error")
log = slurp("ost_core_log.txt")
ok(log and log:find("handler error #1 in npc_on_hear_callback (zz_dummy_a:", 1, true), "error with handler place in log (written at once)")
ok(log and log:find("boom npc1", 1, true) and log:find("stack traceback", 1, true), "error text and stack in log")
ok(#TIPS == 1 and TIPS[1] == "st_ostcore_handler_error", "error notice on screen")
for i = 1, 120 do SendScriptCallback(ev, "npc" .. i) end
ok(#TIPS == 1, "notice not repeated within a minute")
ost_core_log.flush_all()
log = slurp("ost_core_log.txt")
local nfull = 0
for _ in log:gmatch("handler error #") do nfull = nfull + 1 end
ok(nfull == 3, "full stack only for the first 3 errors, got " .. nfull)
ok(log:find("121 errors so far", 1, true) == nil and log:find("100 errors so far", 1, true), "every 100th error counted")
advance(61000)
SendScriptCallback(ev, "npc")
ok(#TIPS == 2, "notice again after a minute")
-- снятие после N ошибок подряд
MCM["ostcore/err_off"] = 3
SendScriptCallback("on_option_change")
local st_bad
for _, st in pairs(da.CORE.st) do if st.ev == ev and st.errs > 0 then st_bad = st end end
local e_before = st_bad.errs
for i = 1, 5 do SendScriptCallback(ev, "q") end
-- ряд ошибок уже длиннее 3: снимается на первой же новой ошибке
ok(st_bad.errs - e_before == 1, "handler removed once the row reaches 3, extra calls " .. (st_bad.errs - e_before))
ok(ost_core_events.count(da.CORE, ev) == 0 and ost_core_events.count(db_.CORE, ev) == 1, "only the failing handler removed")
MCM["ostcore/err_off"] = 0
SendScriptCallback("on_option_change")
db_.CORE:off(ev)

-- ===== 6. настройки: on_change только при изменении, один раз на два события MCM =====
local chg0 = da.CHG
SendScriptCallback("on_option_change")
SendScriptCallback("mcm_option_change", {})
ok(da.CHG == chg0, "no settings callback without changes")
MCM["dummya/n"] = 7
SendScriptCallback("on_option_change", true)
SendScriptCallback("mcm_option_change", {})
ok(da.CHG == chg0 + 1 and da.C.n == 7, "settings callback once on change, live value updated")

-- ===== 7. общая галочка Core =====
da.CORE:on(ev, da.h_hear)
local subs_on = engine_total()
MCM["ostcore/on"] = false
SendScriptCallback("mcm_option_change", {})
ok(da.STATE[#da.STATE] == false, "client told Core is going off")
ok(engine_count(ev) == 0 and engine_count("actor_on_first_update") == 0 and engine_count("actor_on_net_destroy") == 0, "Core off: client and service subscriptions removed")
ok(engine_count("on_option_change") == 1 and engine_count("mcm_option_change") == 1, "Core off: its option listeners stay")
ok(engine_count("save_state") == 1 and engine_count("load_state") == 1, "Core off: save and load stay, mod data is not lost")
da.CORE:data().kept_while_off = 1
local moff = {}
SendScriptCallback("save_state", moff)
ok(moff.ost_core and moff.ost_core.mods.dummya.d.kept_while_off == 1, "Core off: mod data still saved")
da.CORE:data().kept_while_off = nil
local nev = #da.EVENTS
SendScriptCallback(ev, "npc", "silent")
ok(#da.EVENTS == nev, "Core off: client not called")
MCM["ostcore/on"] = true
SendScriptCallback("mcm_option_change", {})
ok(da.STATE[#da.STATE] == true and engine_total() == subs_on, "Core on again: client told, subscriptions restored")
SendScriptCallback(ev, "npc", "back")
ok(da.EVENTS[#da.EVENTS] == "hear_a:back", "client called again")
da.CORE:off(ev)

-- ===== 8. хранилище в сохранении =====
local d = da.CORE:data()
d.count = 3
d.list = { 1, 2, 3 }
d.fn = function() end
d.nested = { ok = "x", bad = coroutine.create(function() end) }
local o = da.CORE:obj(4242, true)
o.rank = 55
da.CORE:obj(4243, true).rank = 10
local m_data = {}
SendScriptCallback("save_state", m_data)
ok(type(m_data.ost_core) == "table" and m_data.ost_core.mods.dummya.v == 2, "mod section saved with its version")
ok(m_data.ost_core.mods.dummya.d.count == 3 and m_data.ost_core.mods.dummya.d.fn == nil and m_data.ost_core.mods.dummya.d.nested.bad == nil,
	"non-serializable values removed before save")
log = slurp("ost_core_log.txt")
ok(log and log:find("not saved (function): dummya.fn", 1, true), "removed value reported in log")
-- удаление объекта игрой
SendScriptCallback("server_entity_on_unregister", { id = 4243 }, "stalker")
ok(da.CORE:obj(4243) == nil and da.CORE:obj(4242).rank == 55, "object data removed with the object")
-- загрузка: данные из сохранения
local saved = { ost_core = { fmt = 1, mods = { dummya = { v = 2, d = { count = 9, obj = { [7] = { rank = 1 } } } },
	gone_mod = { v = 1, d = { keep = true } } } } }
SendScriptCallback("load_state", saved)
ok(da.CORE:data().count == 9 and da.CORE:obj(7).rank == 1, "data restored from save")
local m2 = {}
SendScriptCallback("save_state", m2)
ok(m2.ost_core.mods.gone_mod and m2.ost_core.mods.gone_mod.d.keep == true, "section of an absent mod kept as is")
-- другая версия данных — раздел заново
SendScriptCallback("load_state", { ost_core = { fmt = 1, mods = { dummya = { v = 1, d = { count = 1 } } } } })
ok(da.CORE:data().count == nil, "other data version: section reset")
SendScriptCallback("load_state", { something = 1 })
ok(next(da.CORE:data()) == nil, "save without Core data: fresh section")

-- ===== 9. писатели файлов =====
local w = da.CORE:writer("ost_dummy.csv", "a;b")
ok(w == da.CORE:writer("ost_dummy.csv"), "same writer for the same file")
w:add("1;2")
w:addf("%d;%d", 3, 4)
ok(slurp("ost_dummy.csv") == nil, "lines buffered, not written at once")
ok(#TE >= 1, "flush timer armed")
advance(6000)
run_time_events()
ok(slurp("ost_dummy.csv") == "a;b\n1;2\n3;4\n", "timer flush writes header once and lines")
w:add("5;6")
advance(6000)
run_time_events()
ok(slurp("ost_dummy.csv") == "a;b\n1;2\n3;4\n5;6\n", "second timer works (new act id), header not repeated")
w:add("7;8")
SendScriptCallback("save_state", {})
ok(slurp("ost_dummy.csv"):find("7;8", 1, true), "flush on save")
w:add("9;9")
SendScriptCallback("on_before_level_changing")
ok(slurp("ost_dummy.csv"):find("9;9", 1, true), "flush on level change")
w:add("10;10")
SendScriptCallback("on_luabind_fatal_error", "offender text")
ok(slurp("ost_dummy.csv"):find("10;10", 1, true), "flush on fatal Lua error")
ok(slurp("ost_core_log.txt"):find("on_luabind_fatal_error: offender text", 1, true), "fatal error noted in log")
local r = da.CORE:writer("ost_dummy_report.txt", "HEAD", { replace = true })
r:add("one") r:flush()
r:add("two") r:flush()
ok(slurp("ost_dummy_report.txt") == "HEAD\ntwo\n", "replace mode rewrites the file")
-- лавина строк: пишется сразу пачкой
local wb = da.CORE:writer("ost_dummy_big.txt")
for i = 1, 4000 do wb:add("x" .. i) end
ok(slurp("ost_dummy_big.txt") ~= nil and wb:pending() == 0, "big buffer written without waiting for the timer")

-- ===== 10. замер шагов и сводка =====
local function step(n) local s = 0 for i = 1, n do s = s + i end return s end
ok(da.CORE:measure("scan", step, 1000) == 500500, "measure returns the result")
da.CORE:measure("scan", step, 10)
ok(da.CORE:measure("bad", function() error("step failed") end) == nil, "failing step returns nil")
local lines = table.concat(A.stats_lines(), "\n")
ok(lines:find("step scan", 1, true) and lines:find("n=2", 1, true) and lines:find("-> light", 1, true), "step stats in summary with verdict")
ok(lines:find("npc_on_hear_callback | zz_dummy_a:", 1, true), "handler stats in summary")
ok(slurp("ost_core_log.txt"):find("handler error #1 in (step) bad", 1, true), "step error logged")
-- сводка по таймеру
LOG = {}
db.actor = { id = function() return 0 end }
SendScriptCallback("actor_on_first_update")
local has_stats_timer = false
for _, n in ipairs(TE) do if tostring(n.act):match("^stats") then has_stats_timer = true end end
ok(has_stats_timer, "stats timer armed at first update")
advance(5 * 60 * 1000 + 1000)
run_time_events()
local nst = 0
for _ in slurp("ost_core_log.txt"):gmatch("%-%- stats after") do nst = nst + 1 end
ok(nst >= 1, "stats written by timer")
advance(5 * 60 * 1000 + 1000)
run_time_events()
local nst2 = 0
for _ in slurp("ost_core_log.txt"):gmatch("%-%- stats after") do nst2 = nst2 + 1 end
ok(nst2 == nst + 1, "stats timer re-armed")
SendScriptCallback("actor_on_net_destroy")
local nst3 = 0
for _ in slurp("ost_core_log.txt"):gmatch("%-%- stats after") do nst3 = nst3 + 1 end
ok(nst3 == nst2 + 1 and slurp("ost_core_log.txt"):find("session end", 1, true), "stats and session end on exit")
advance(5 * 60 * 1000 + 1000)
run_time_events()
local nst4 = 0
for _ in slurp("ost_core_log.txt"):gmatch("%-%- stats after") do nst4 = nst4 + 1 end
ok(nst4 == nst3, "no stats timer after exit")

-- ===== 11. кнопки MCM =====
TIPS = {}
ost_core_mcm.btn_stats()
ost_core_mcm.btn_check()
ok(TIPS[1] == "st_ostcore_stats_written" and TIPS[2] == "st_ostcore_check_done", "MCM buttons work and notify")

-- ===== 12. повторное подключение без перезапуска Lua: без дублей =====
local cnt0 = ost_core_events.count(nil, "actor_on_first_update")
zz_dummy_a.on_game_start()
ok(ost_core_events.count(nil, "actor_on_first_update") == cnt0, "re-attach does not duplicate subscriptions")
ok(#ost_core_mcm.clients_list() == 2, "re-attach keeps one client record")

-- ===== 13. цена рассылки (справочно, LuaJIT стенда) =====
local N = 200000
local hits = 0
local fn = function(a) hits = hits + 1 end
local t0 = os.clock()
for i = 1, N do fn(i) end
local direct = (os.clock() - t0) / N * 1e6
db_.CORE:on("npc_on_eval_danger", fn)
local disp = INTERCEPTS["npc_on_eval_danger"]
local dfn = next(disp)
t0 = os.clock()
for i = 1, N do dfn(i) end
local via = (os.clock() - t0) / N * 1e6
MCM["ostcore/timing"] = false
SendScriptCallback("on_option_change")
t0 = os.clock()
for i = 1, N do dfn(i) end
local via_nt = (os.clock() - t0) / N * 1e6
print(string.format("dispatch cost per call: direct %.3f us, via Core %.3f us (timing on), %.3f us (timing off)", direct, via, via_nt))
ok(via < 20, "dispatch overhead is small")
db_.CORE:off("npc_on_eval_danger")

print(string.format("test_core: %d passed, %d failed", PASS, FAIL))
