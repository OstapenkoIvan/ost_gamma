# Баланс опыта: что найдено 18.12 (тред остановлен по слову Ивана, продолжить ночью)

Всё ниже — по коду победителей в сборке Ивана (порядок модов /tmp/enabled.txt). Модель на 60 дней ещё НЕ строилась.

## Откуда NPC берут опыт
- Онлайн: game_statistics.script (победитель G.A.M.M.A. Economy), таблица npc_statistics :141-154:
  artefacts_found 300, killed_monsters 150, wounded_helped 70, field_dressings 50, killed_stalkers_e 40 (враг), corpse_looted 30,
  items_sold 20, boxes_smashed 20, вертолёт 2500/1000; убийство друга/нейтрала — 0 опыта.
  Начисление: increment_npc_statistic :333 -> increment_npc_rank :285 (set_character_rank, потолок 1e9).
  Вызовы: npc_on_death_callback :194-218 (убийства людей), bind_monster.script:206 (EXES, мутанты), xr_gather_items:187 (арты),
  xr_corpse_detection:241,274 (перевязки, лут; победитель ваниль), xr_help_wounded:60, axr_trade_manager / aaaa_script_fixes_mp (продажи).
- Оффлайн: sim_offline_combat.script (ваниль, никем не перекрыт) set_battle_outcome :562-597 — за каждую смерть жертвы:
  случайному бойцу атакующего отряда +ceil(урон/250), где урон = сила отряда (сумма рангов) x (0.4..0.6); командиру +1..50.
  Пример: отряд 2x3000 -> ~+12 и +25; отряд 3x20000 -> ~+120 и +25.
- Оффлайн-бой у Ивана: alife/general/offline_combat = full (ivan_in/axr_options_local_old.ltx:3011). faction_power = 1 для всех (без Warfare).
- ВАЖНО: оффлайн-бой идёт только на локациях, где обычных отрядов больше ceil(30 x (stalker_pop 1 + mutant_pop 1.5)/2) = 38
  (sim_offline_combat.script:324-342, limit_by_level; в не-Warfare счёт стартует с MAX_SQUAD_COUNT_WARFARE=0). Проверить переписью зонда, сколько отрядов на Кордоне/Свалке/Болотах.
- Баг GAMMA (только игрок): increment_statistic :321-330 делит statistic.rank на 4 прямо в таблице при каждом вызове.

## Стартовые ранги (профили sim_default_*, победитель в основном мод 161 «Improved player and NPCs ranks»)
Пороги GAMMA Economy: 4000/6000/10000/16000/24000/35000/50000.
bandit 0:1000-5000 1:2000-5000 2:5000-9000 3:9000-24000 4:18000-40000
stalker 0:1000-5000 1:5000-9000 2:9000-16000 3:17000-34000 4:38000-60000
csky 0:1000-5000 1:5000-9000 2:9000-16000 3:16000-32000 4:24000-40000
duty 0:1800-5000 1:5000-9000 2:9000-16000 3:18000-36000 4:36000-56000
freedom 0:2000-5000 1:5000-9000 2:9000-18000 3:18000-42000 4:38000-60000
military 0:2000-9000 1:5000-16000 2:16000-24000 3:16000-32000 4:20000-40000
ecolog 0:2000-9000 1:5000-16000 2:9000-16000 3:16000-32000 4:24000-45000
renegade 0:1000-5000 1:2000-5000 2:5000-9000 3:12000-20000 4:22000-30000
killer 0:4000-8000 ... 4:36000-56000; monolith 0:4000-6000 ... 4:38000-60000; zombied 0:500-2500 ... 4:24000-38000
Отряды (squad_descr_default_stalkers.ltx, мод 29 Dux): novice = _0,_0,_1; advanced = _1,_1,_2; veteran = _2,_2,_3,_3,_4; 1-3 бойца.
Кордон, база военных esc_smart_terrain_3_16: отряды 3-4 бойца из military_0..4.

## Точки спавна Кордон/Свалка/Болота
research/ai_work/smarts.json (уровни esc/gar/mar): какие отряды, max_population, respawn_idle (обычно 86400 с = сутки).

## Вывод на сейчас (оценка, не модель)
Рост ранга у живого NPC медленный: убийство врага +40, мутанта +150, арт +300 при шагах ранга 2000-15000.
«Терминаторы» в основном не вырастают, а спавнятся (veteran-отряды с профилем _4 до 60000). Это проверить моделью и переписью.

## Дальше (ночью)
1. Модель 60 дней (python): спавн/респавн по smarts.json, частоты событий, оффлайн-бой с порогом 38 отрядов.
2. Правила по фракциям без «терминаторов» (потолок ветеранов на локацию, опыт за выходы).
3. Калибровка по переписи зонда (ost_ai_probe_census.csv) — данных пока нет.

## Дополнено 18.12 вечером
- Онлайн-радиус вокруг игрока: switch_distance 450 м (configs/alife.ltx, победитель G.A.M.M.A. Alife optimization:11). Игровое время: time_factor 6 (там же :7).
- Перепись 18.12 (день 10, 13:59), отрядов на локации вместе с мутантами: zaton 56, jupiter 54, k00_marsh 49, l03_agroprom 48, l01_escape 38, l07_military 31, l04_darkvalley 28, l05_bar 25, l02_garbage 24.
  Порог оффлайн-боя считает только common-отряды без story_id -> реальный счёт ниже; уточнить.
- Консоль: time_factor (Device, разгоняет и игровое время, и ИИ/физику; console_commands.cpp:1972, alife_time_manager_inline.h:25); g_god только с -dbg (console_commands.cpp:2765-2771);
  GodMode останавливает обновление состояния актора (ActorCondition.cpp:219), жажда/сон проверяют g_god (actor_status_thirst/sleep, G.A.M.M.A. Sleep Balance).
  level.set_time_factor сбрасывается surge_manager.script:66-68 (мод 11 Preblowout Murder) -> не использовать. Сон = level.change_game_time (ui_sleep_dialog:343, прыжок времени).
- Памятка Ивану по ночному прогону: https://claude.ai/artifact/4tH5NxXz89Rd1raGfn5GxS (исходник /mnt/project-files/xp/run_memo.html).
