# Ost — Profiler

**Статус:** v1.3 собрана 19.12 вечером — переведена на Ost Core 0.1 (нужен мод Ost Core), **в игре ещё не запускалась**. v1.2 выдана 18.12 (автостарт, A/B). У Ивана работала v1.1/1.0 (отчёты 14.12 и 17.12).
**Исходники:** `src/prof/`. Тесты: с Perf — `src/perf/test/integ.lua` (384 проверки), с Core и зондом — `src/core/test/test_integ.lua`. MCM id `ostprof`. Архив `src/prof/Ost-Profiler-v1.3.zip`. `src/prof/test.lua` — старый тест v1.0–1.1 (ключи настроек устарели, не запускать).

## Что делает
На время замера подменяет `axr_main.make_callback`: те же обработчики в том же порядке, с таймером движка вокруг каждого. Каждые N минут (5) пишет `appdata/ost_profiler_report.txt` и дописывает `ost_profiler_history.txt`. Выключение возвращает оригинал.
v1.2:
- опция «Замер включён» (`on`, по умолчанию да) — стартует сам с загрузки сейва;
- «A/B-тест Ost Perf» (`ab`) — окна чередуются Perf выкл/вкл через `ost_perf_mcm.set_ab`, каждый отчёт подписан, сводка в `ost_profiler_ab.txt`. Настройки Perf в MCM не меняются.
v1.3 (на Ost Core):
- настройки, подписки и запись файлов — через Core; `actor_on_update` подписан только пока идёт замер;
- в отчёте новый раздел «OST CORE CONSUMERS»: вызовы, ошибки, среднее и наибольшее время каждого обработчика модов на Core и шагов (`measure`);
- Core выключен в MCM — замер останавливается, `make_callback` возвращается к оригиналу; без Core — сообщение «нужен Ost Core».

## Данные
- 14.12: `research/profiler_history_2026-12-14.txt`. 17.12: `ivan_in/prof_*_1217.txt` — ~59 FPS, Lua 1.25 мс/кадр (7.4 %), рассылка actor_on_update 0.18 мс при 114 подписчиках; Perf не был установлен.
- Главные по цене: guards_spawner.on_enemy_eval (до 0.1–0.16 мс/кадр на базах), zzz_player_injuries, modxml_tutorial_hooks, weapon_cover_tilt, ui_hud_dotmarks.
