# Моды, влияющие на ИИ, в сборке Ивана: что меняют, зачем, итог

Рабочий файл. Пишется по мере разбора; каждая строка — проверена по файлам (путь указан).
Правила: приоритет — /tmp/enabled.txt, первая строка = высший приоритет; DLTX-файлы `mod_*.ltx`
накладываются поверх победившего файла; скрипт-победитель — /home/claude/audit/work/resolved.tsv.
Ваниль Anomaly: /home/claude/anomaly_src/gamedata/configs, скрипты /home/claude/audit/vanilla/repo/gamedata/scripts.
Инструменты: mods_ai/scan.py (классификация файлов модов → scan.tsv, mods_list.txt), mods_ai/ltxdiff.py (сравнение ltx по ключам).

Статусы: ПРОВЕРЕНО (прочитан код/конфиг и найден победитель) · ЧАСТИЧНО · НЕ РАЗОБРАНО · НЕТ ФАЙЛОВ (локальная копия неполная).

## Пробелы в локальной копии (сверено с манифестом Ивана 17.12 19:12: /home/claude/ivan_in/mods_manifest.txt, разбор — ivan_in/manifest_gaps.json)
- Во включённых модах у Ивана 7974 файла gamedata (script/ltx/lua/xr/xml). У меня нет 1937, почти все — xml (1900: тексты, UI, И character_desc/npc_profile — профили NPC, ранги, снаряжение!). Скрипты и ltx почти полные: нет 2 script и 1 ltx (3DSS, к ИИ не относятся), 10 script и 6 ltx отличаются размером (3DSS, Anti Lag tasks_assault, Damage Balancer momopate_pba_tweaks, Artefacts perk_based_artefacts и craft.ltx, Doom inspection, И axr_options.ltx из «G.A.M.M.A. MCM values» — значения MCM у Ивана не те, что у меня).
- 450- Useful Idiots: нет 29 lua (scripts/illish/lib/* и scripts/illish/patches/*). В patches есть xr_danger, xr_combat, xr_combat_ignore, xr_conditions, xr_weapon_jam, xr_help_wounded, xr_corpse_detection, xr_gather_items, state_mgr, axr_beh, surge_manager и др. — Idiots ПАТЧИТ эти скрипты на лету. Значит, все выводы по ним (в т.ч. «мёртвая правка combat_ignore») НЕ окончательны до получения lua. Запрошен архив.
- G.A.M.M.A. Footsteps gamemtl.xr получен (ivan_in/gamemtl.xr): по vis/shoot/snd всех 65 материалов, которые читает наш парсер, идентичен ванильному → на зрение и пробиваемость не влияет. ПРОВЕРЕНО.

## 1. Зрение, слух, пороги — creatures/m_stalker.ltx
Победитель: «G.A.M.M.A. NPCs Faster Reactions» (приоритет 70). Его файл = файл Stealth Overhaul (587) + свои правки.
Сравнение (ваниль | Stealth Overhaul | Faster Reactions = итог):

| параметр | ваниль | SO | ИТОГ | смысл |
|---|---|---|---|---|
| vision_free visibility_threshold | 150 | 80 | 80 | сколько «очков заметности» надо набрать спокойному NPC, чтобы увидеть. Меньше = замечает быстрее |
| vision_free time_quant | 0.001 | 0.5 | 0.5 | шаг накопления (передаётся в visual_memory_manager.get_visible_value) |
| vision_free velocity_factor | 1.0 | 0.35 | 0.35 | вклад скорости цели |
| vision_free min/max_view_distance | 0.25/1.11 | 0.15/1.01 | 0.15/1.01 | множители дальности зрения по краю/центру |
| vision_free transparency_threshold | 0.73 | 0.73 | **0.85** | порог «прозрачности» на луче; ниже порога — не видит |
| vision_danger visibility_threshold | 75 | 35 | 35 | то же для встревоженного |
| vision_danger time_quant | 0.001 | 1.0 | 1.0 | |
| vision_danger transparency_threshold | 0.6 | 0.6 | **0.78** | |
| stalker eye_range | 150 | 160 | **220** | дальность зрения, м |
| stalker eye_fov | 160 | 175 | 175 | угол зрения, ° |
| stalker max_hear_dist | 250 | 250 | **300** | дальность слуха, м |
| critical_wound_threshold / decrease_quant | 0.5 / 0.2 | 0.35 / 0.08 | 0.35 / 0.08 | реже «спотыкается» от попаданий |
| danger_* скорости движения | 1.0–4.5 | 1.5–5.2 | 1.5–5.2 | встревоженные ходят/бегают в 1,2–1,8 раза быстрее |
| stalker_monolith eye_range | (150) | — | **275** | Монолит видит на 275 м |
| stalker_monolith critical_wound | 1.1 / 0 | — | 0.4 / 0.08 | Монолит стал «спотыкаться» (в ванили не спотыкался вовсе) |

Вывод: «Faster Reactions» по факту НЕ ускоряет реакцию. Порог и шаг заметности (то, что ускоряет обнаружение) пришли из Stealth Overhaul; FR добавляет дальность зрения 220/275 м, слух 300 м и строгий порог прозрачности (0.85/0.78 — от этого зависит, видно ли сквозь кусты). ПРОВЕРЕНО.
- ИСПРАВЛЕНО 18.12 ночью: строка ниже верна только для базовой секции `[stalker]`. У симуляционных NPC разброс задан в секциях `sim_default_*` файла `spawn_sections_general.ltx` (победитель — G.A.M.M.A. Actor Damage Balancer), множитель ранга в движке на деле не работает, полная цепочка — `docs/knowledge/NPC_ACCURACY.md`.
- Точность стрельбы NPC (disp_* в [stalker]) ни один мод не меняет: ваниль 5.1/3.6/6.3/4.8/2/1.5/0.42/0.24 (m_stalker.ltx:476-483). Движковый множитель ранга: game_relations [ranks_properties] dispersion_novice_k 1.0, dispersion_experienced_k 0.8. ПРОВЕРЕНО (конфиги); как движок смешивает disp_* с fire_dispersion оружия — ещё НЕ РАЗОБРАНО.
- Зомбированные (m_stalker_zombied, победитель SO): разброс 120 по всем стойкам (ваниль 3–45) — стреляют почти вслепую; порог прозрачности 0.98/0.96 (не видят сквозь кусты вообще); eye_range 150. ПРОВЕРЕНО.

## 2. Кусты — материалы
- «G.A.M.M.A. NPCs cannot see through foliage - Tosox Version» (68): materials/mod_materials_npcs_cannot_see_through_foliage.ltx: bush vis 0.2, bush_sux 0.1 (ваниль 0.7/0.35).
- Лог Ивана 17.12: «[materials.ltx] Changing existing material materials\bush, id 37», «...bush_sux, id 95», плюс objects\bolt (101) и 9 новых материалов (существа, болт-пуля, граната, бутылка, банка — 102–110, это звуковые моды). ПРОВЕРЕНО: правка Tosox применяется в игре Ивана.
- Связь с порогом: см. KNOWLEDGE.md (один треугольник куста 0.7 уже ниже порогов 0.85/0.78). Противоречие с наблюдением Ивана остаётся до замера зондом.

## 3. Реакция на опасность — ai_tweaks/xr_danger.ltx (+ скрипт xr_danger.script)
Победитель конфига: «G.A.M.M.A. AI Rework» (71); скрипта: тоже AI Rework (1000 строк, 227 изменённых строк против ванили — построчно НЕ РАЗОБРАНО). Сверху DLTX «Useful Idiots».
- Скрипт читает danger_object (расстояние², дальше которого опасность игнорируется) и danger_inertion (мс, сколько помнит) через condlist (xr_danger.script:204-206, :368-369).
- Итог AI Rework (ваниль → итог), danger_object, т.е. радиус реакции = √значения:
  grenade 40000 (200 м) → 400 (20 м); entity_corpse 120000 (346 м) → 10000 (100 м); bullet_ricochet 90000 (300 м) → **16 (4 м)**; hit 126000 → 22500 (150 м); attacked → 90000 (300 м);
  entity_attacked → ночью 900 (30 м), в сильный дождь 6; enemy_sound / attack_sound / sound → в сильный дождь 900 (30 м), в дождь 2500 (50 м), иначе **5 (2,2 м)**; entity_death → 225/400/100 (15/20/10 м); visual → ночью 2500 (50 м), в сильный дождь (значение обрезано — дочитать).
  Для игрока (danger_object_actor): bullet_ricochet {=actor_enemy} 250000 (500 м), иначе 10000; attack_sound и пр. — как выше.
- danger_inertion (память об опасности, мс): grenade 6 с, corpse 60 с, ricochet 250 с, attack_sound для врага игрока 45 с, иначе 3 с; и т.д.
- Семантика ПРОВЕРЕНА: is_danger → danger_in_radius (xr_danger.script:200-216, вызовы :241,:268,:282,:302) возвращает true («это опасность, реагировать»), если опасность ближе √значения; значение 0 = не реагировать вовсе.
- Смысл: скриптовое состояние «опасность» (укрыться, искать) запускается от звуков только с 2,2 м, от чужих рикошетов с 4 м, от рикошетов игрока — с 500 м (если NPC враг игрока); в дождь от звуков с 30–50 м (выглядит перепутанным — дождь должен глушить; так в конфиге). Это НЕ слух движка: обнаружение врага по звуку (max_hear_dist 300) идёт отдельно, в движке.
- Useful Idiots переписывает danger_inertion через {=is_gamma} (значения совпадают с AI Rework для GAMMA) и делает компаньонам короткую память. is_gamma, скорее всего, в illish/patches/xr_conditions.lua — НЕТ ФАЙЛОВ (запрошены). Там же illish/patches/xr_danger.lua — может менять сам скрипт.
- Stealth Overhaul (587) тоже имеет свой xr_danger.ltx и xr_danger.script — оба ПРОИГРЫВАЮТ AI Rework (не действуют).
ЧАСТИЧНО: нужно прочитать xr_danger.script целиком и понять, «значение меньше — игнор» или наоборот.

## 4. AI Rework — скрипты (71)
- schemes_ai_gamma.script, npc_on_update → smarter_behavior (для всех сталкеров, кроме Монолита, Греха, ИИГ, зомбированных и раненых):
  если враг не виден 3 с и ближе 40 м (+поправка оружия: дробовик −15, пистолет/ПП −10, винтовка 0, снайперка +10), NPC садится на корточки и «пережидает» (окно по рангу 15 с у новичка … 8 с у легенды), каждые 3 с смещается на 2,5 м; если снова увидел — выходит из режима; по окончании окна бросок кубика «рывок»: новичок 50 %, стажёр 42, опытный 36, профи 30, ветеран 24, эксперт 18, мастер 12, легенда 6 % — бежит на врага в полный рост и 30 с не возвращается в оборону (tactical_behavior.script).
  Итог: новички чаще «рашат», мастера сидят в засаде. ПРОВЕРЕНО.
- После того как враг ранен (xr_wounded), 10 с NPC не применяет эту логику (st.__wounded_execution_lockout). ПРОВЕРЕНО.
- dumb_npc / is_dumb / pure_enemy_distance / ranged: не вызываются ни одним скриптом сборки — мёртвый код. scheme_camper и scheme_cover всегда false → в combat_type ветки «cover» и «camper» никогда не выбираются. ПРОВЕРЕНО (grep по всем модам, patches и anomaly).
- scheme_mono (Монолит, Грех, ИИГ): combat_type = monolith (default_custom_data.ltx:15, победитель AI Rework; условие в xr_conditions «Vices are free», которое содержит функции AI Rework) включается, если враг виден, либо не виден и на расстоянии 15–40 м; ближе 15 м — пауза 3 с на обычный бой. Что делает «monolith» тип боя — НЕ РАЗОБРАНО (xr_combat/monolith).
- tactical_behavior.script: подменяет xrs_kill_wounded.act_kill_wounded.execute — добивание раненых: подходит, целится в позвоночник (bip01_spine), стреляет «threat_sniper_fire», только если видит. ПРОВЕРЕНО.
- xr_combat_camper, kill_wounded_aim, wounded_getup, xr_eat_medkit, xr_companion, animpoint_into_anchor, ph_minigun — НЕ РАЗОБРАНО.
- 58 логик смартов (configs/scripts/...): ставят combat_type cover/camper (а они всегда false, см. выше) — НЕ РАЗОБРАНО, что ещё меняют.

## 5. Лечение, заклинивание, добивание, сбор лута — ai_tweaks
| файл | победитель | итог |
|---|---|---|
| xr_eat_medkit.ltx | AI Rework (71) | лечатся при здоровье ниже 65 %; задержка 5–7 с у всех рангов (ваниль 10–13 с новичок … 5–7 с мастер; LSZ 0,5–2,5 с — проиграл) |
| xr_weapon_jam.ltx | LSZ (102) ставит enabled=false, НО DLTX Useful Idiots (`![settings] enabled = true`, clip_size_factor 0.8, шансы новичок 2 % … легенда 0,15 %, максимум 12 % …) включает обратно → ИТОГ: заклинивание у NPC ВКЛЮЧЕНО со значениями Idiots | ПРОВЕРЕНО (конфиги); читает ли скрипт xr_weapon_jam (победитель modpack_patches) эти ключи — проверить |
| xrs_kill_wounded.ltx | LSZ (102): enable=false; DLTX Minimodpack (196): actor_cause_surrender_chance 0.55 | добивание раненых по этому конфигу ВЫКЛЮЧЕНО? — но AI Rework подменяет execute; проверить, работает ли схема при enable=false |
| xr_help_wounded.ltx | LSZ (102), значения = ваниль; DLTX Idiots: help_in_combat = true, always_help_distance 50 (компаньон 216) | помогают раненым даже в бою |
| xr_gather_items.ltx | Modular Tweaks (513): max_detect_dist 2500; DLTX Idiots: 1024 | итог 1024 (32 м) |
| xr_corpse_detection.ltx | NPC Stop Looting (442): always_detect_dist 0; DLTX Idiots: 1024 | итог 1024 — Idiots ПЕРЕКРЫВАЕТ мод «не лутать трупы»! |
| xr_combat_ignore.ltx | DLTX Idiots: enemy_range, night_settings 18–21 ч и пр. | МЁРТВЫЙ: победитель скрипта xr_combat_ignore (Stealth Overhaul) этот ltx не читает. ПРОВЕРЕНО |
| xrs_facer (DLTX Idiots) | рукопашка: power, задержки по рангу | победитель скрипта xrs_facer = «108- Remove dropping weapons from damage» — читает ли ltx, проверить |

## 6. Прочее, проверено
- G.A.M.M.A. No NPC Friendly Fire (160): npc_on_before_hit — если стрелок и жертва из дружественных ИЛИ нейтральных фракций, урон обнуляется, и они делаются взаимно friend/neutral. Не касается игрока и мутантов. Побочный эффект: нейтральные NPC (300) не ранят друг друга шальной пулей. ПРОВЕРЕНО.
- G.A.M.M.A. Snipers Remover (152; официально в GAMMA выключен, у Ивана включён): на Лиманске, ЧАЭС (l12_stancia, _2), Припяти (l11_pripyat, pripyat) при назначении схемы camper удаляет из игры NPC, у которого в секции/пути/имени есть «sniper», кроме «isg» и «hall». То есть убирает снайперов Монолита на позициях-кемперах. ПРОВЕРЕНО. Связь с лором: в ТЧ Монолит держит Припять и ЧАЭС, его стрелки с гаусс-винтовками — часть обороны (stalker.fandom: Gauss gun, Operation Monolith). Решение, нужны ли они, за Иваном — он этого не просил.
- Ранги: пороги задаёт G.A.M.M.A. Economy (game_relations.ltx:8): novice <4000, trainee <6000, experienced <10000, professional <16000, veteran <24000, expert <35000, master <50000, legend ≥50000 (ваниль 3499/6499/8999/11999/14499/17499/26999 НЕ действует). ranks.script (ваниль) читает game_relations/rating. Мод 161 задаёт то же, но проигрывает. ПРОВЕРЕНО. → в плане и в зонде пороги были указаны неверно (ванильные) — исправить в документах.
- Отношения: game_relations.ltx победитель Economy (246): greh–dolg −2000 (в моде 161 — 0) и др. Отдельная таблица уже в ai_work/relations.json — сверить, что она из этого файла.

## НЕ РАЗОБРАНО (очередь)
Состояние на утро 19.12: разобраны и вынесены в `docs/knowledge/` — тип боя monolith (`COMBAT_TYPES.md`), точность NPC (`NPC_ACCURACY.md`), симуляция: ZCP, Squad Filler, NPC Spawns, Guards Spawner, Pathfinder, target_prior из Economy (`SIMULATION.md`, `ARMY_WAREHOUSES.md`), точки входа в движок (`ENGINE_HOOKS.md`). Остаются: урон (grok_bo из Close Quarter Combat, Actor Damage Balancer, GBOOBS) — прочитан только движковый `CAI_Stalker::Hit`; события (выбросы, отношения, мутанты); xr_danger построчно; xr_combat_ignore; 327 Semi Radiant AI; лоадауты.
Боевые: xr_danger.script (AI Rework) построчно против ванили; xr_combat_ignore.script (SO); тип боя monolith; xr_combat_camper; G.A.M.M.A. Close Quarter Combat (grok_bo.script 1010 строк — урон по NPC/броня; quickdraw); 181 GBOOBS (проигрывает CQC по grok_bo — что именно теряется); G.A.M.M.A. Actor Damage Balancer (урон по игроку от NPC, 1178 строк); 123 Modular Tweaks xr_wounded/xr_meet; Useful Idiots (компаньоны; нужны lua); Stealth Overhaul visual_memory_manager → сейчас победитель «290 Atmospherics», а у Ивана стоит наш NSF v3.5/3.6 поверх (проверить порядок); 126 Companions no headlamps; LSZ остальное; G.A.M.M.A. Close Quarter Combat mod_system_m_stalker (power_fx_factor); оружие: NPC-параметры в ltx оружия (fire_dispersion_base, hit_power для NPC, rpm, min/max_radius) — по паку оружия.
Симуляция: ZCP 1.4 Balanced Spawns, 327 Semi Radiant AI, 480 Squad Filler, NPC Spawns, Alife optimization/fixes, X10, Economy (sim_offline_combat, game_statistics), 296 Custom Companions Squad Size, 437 Weighted NPC Random Loadouts, NPC Loadouts, 156 No Exos South, Dux's kit.
События: 426 Dynamic Emission Cover, Idiots surge, 11 Preblowout Murder, Short Psi Storms, 160 Military not attacked by duty, Sin and Mutants are Allies, Killing Friends Reduces Goodwill, 248 Night Mutants, Mutants Overhaul, 291 Configurable Balanced Mutants.

## 7. Stealth Overhaul: ночная кривая освещённости (visual_memory_manager, сейчас в Ost NSF v3.5/3.6 — код SO сохранён как есть, стр. ~71-85)
- Освещённость цели x = (lum_игрока + √lum_игрока + свет_погоды) / 2.35. Днём заметность ∝ x. С 21:00 до 04:00 (Michiko: до 05:00) вместо x берётся (4x)^1.6 (Michiko: (7x)^3), с обрезкой 0.01…0.99. ПРОВЕРЕНО по коду.
- Таблица x → ночное значение (обычная / Michiko): 0.02 → 0.018/0.01; 0.05 → 0.076/0.043; 0.08 → 0.16/0.18; 0.10 → 0.23/0.34; 0.15 → 0.44/0.99; 0.20 → 0.70/0.99; 0.25 → 0.99/0.99.
- Следствие: ночная формула темнее дневной только при x < ~0.025 (обычная) / ~0.05 (Michiko), т.е. в почти полной тьме. При той же освещённости выше этого порога ночью заметность БОЛЬШЕ, чем днём при том же x; в момент 21:00 при одинаковом свете заметность скачком растёт (при x=0.1 — в 2,3 раза). Ночь всё равно темнее дня, потому что ночью сам x мал (свет погоды 0.00–0.18 против 0.3–0.96 днём), но кривая не «затемняет», а «растягивает контраст»: тьма темнее, любой свет (фонарь, костёр, ясная ночь) ярче.
- Какой x у игрока на самом деле ночью — не измерено: зависит от who:get_luminocity() (движок). Измерить: MCM Stealth Overhaul → debug (stealth_mcm debugx) печатает в лог «luminocity», «lights_lum()», «who:get_lum()» для NPC под прицелом; либо в зонд.

## 8. Настройки MCM Ивана (его axr_options.ltx получен 17.12 19:25, файл от 17.12 19:06; лежит в копии сборки, старая копия — ivan_in/axr_options_local_old.ltx)
- Архив Ивана (ivan_in/tgz, 379 файлов) разложен в /home/claude/user_gamma/gamma/mods: 29 lua Useful Idiots (scripts/illish/lib, scripts/illish/patches), xml профилей NPC (configs/gameplay), axr_options.ltx, momopate_pba_tweaks.script. Пробел по Idiots и профилям ЗАКРЫТ — разбирать по ним.
- Stealth Overhaul у Ивана: memory 1, luminocity 1, distance 1, velocity 1, weight 0.8. В файле GAMMA (репозиторий): memory 2, luminocity 1.2, distance 0.7, velocity 0.4, weight 0.1. Собственные значения мода по умолчанию (stealth_mcm.script:2-12): всё 1, crouch 0.4, low_crouch 0.25. Похоже на сброс к умолчаниям мода + weight 0.8 — СПРОСИТЬ Ивана, менял ли.
- Эффект по формуле (visual_memory_manager: step_incr = Luminocity·Velocity·eq_dist·weight·crouch·… + memory_factor, стр. ~257-260): Velocity = (1+0.35·скорость)·velocity → ×2.5 против GAMMA ВСЕГДА, даже стоя; eq_dist ∝ distance → ×1.43; Luminocity ∝ luminocity → ×0.83; итого заметность ≈ ×3 против настройки GAMMA. Вес: wnj = e^(вес/100)·(лёгкий 1.35/средний 2/тяжёлый 4.5)·max(0.01, 1.1−0.02·дистанция)·weight, не меньше 1 → на 76 м вес не влияет (множитель дистанции 0.01), на 20 м при 100 кг в среднем костюме 2.72·2·0.7·0.8 ≈ 3.0 (у GAMMA 0.38 → 1). memory 1 против 2 — память о виденном вдвое слабее.
- NSF у Ивана: night_range_danger 90 (умолч. 100), night_range_alert 130 (150), neighbor_delay 2.5 (3), neighbor_radius 80 (100), noise_max 30 (40), camo_enable true, dark_light true (v3.6 стоит). Ost Faction Balance: bandit_pen 1.1, isg 0.7/0.45/0.65, greh 0.3/0.3/0.9, monolith 0.8/0.8/0.9, zombied 0.6/0.6/1. Muzzle Flash preset 75.

## 9. Промежуточные находки 18.12 (тред «Разобрать моды ИИ», остановлен по просьбе Ивана, продолжить ночью)
- Useful Idiots ПЕРЕКРЫВАЕТ локальные функции xr_danger через unlocalizer модифицированных exe (configs/unlocalizers/unlocalizer_idiots.ltx: bd_types, is_danger, danger_in_radius, npc_on_hear_callback, npc_on_hit_callback; механизм — /tmp/xm/README.md:141, пример user_anom/.../unlocalizers/unlocalizer_test.ltx). axr_main.on_game_start сначала загружает все скрипты, потом вызывает on_game_start (user_anom axr_main.script:648-663) → патчи illish/patches/xr_danger.lua уже стоят, когда xr_danger регистрирует колбэки. ИТОГ: действует is_danger из Idiots (xr_danger.lua:43-128), а не AI Rework. ПРОВЕРЕНО по коду, в игре не проверено.
- Отличия is_danger Idiots от AI Rework: любое попадание (perceive hit) → сразу проверка радиуса; NPC с story_id опасность игнорируют; для игрока достаточно отношения «нейтрал» или хуже (AI Rework — любое отношение); типы 0/1 (рикошет, звук атаки) не требуют is_enemy.
- ИСПРАВЛЕНИЕ раздела 3: значения в xr_danger.ltx AI Rework (72 в enabled.txt) прочитаны заново: enemy_sound/attack_sound по умолчанию 5625 (75 м), не 5; entity_death 1000 (32 м); entity_attacked 2500 (50 м). Ключи sound/visual/hit больше не читаются: AI Rework убрал их из bd_types (в ванили они затирали типы 0,1,2 — xr_danger.script ваниль :31-33). Перечень типов движка: danger_object.h:18-25.
- eval_danger (AI Rework :334-402): опасность действует только пока time_global < время события + inertion. Труп: время = момент смерти, inertion 60 с → на труп реагируют лишь первую минуту; проверка «120000 игровых секунд» фактически лишняя.
- Труп (script_action_danger_corpse): 50 % NPC сразу пропускают подход к трупу (стадия 1→3); враждебность к игроку-убийце со стадии 2 и при отношении нейтрал/враг (ваниль: стадия 4, друг/нейтрал); друзьям игрок лишь «становится заметен».
- AI Rework отключил колбэк npc_on_hit (попадание больше не создаёт скриптовую опасность на 7 с); npc_on_update в xr_danger мёртв (xr_weight_torch_detection=false). configure_actions: добавлено условие property_anomaly=false.
- Idiots DLTX danger_inertion: при GAMMA ({=is_gamma} = есть grok_gamma_manual_on_startup) значения = AI Rework; компаньоны 4–8 с.
Остальная очередь (monolith, точность, урон, симуляция, события) — НЕ НАЧАТА.

## Поправка 18.12 (ночь): выбор цели отрядов
`G.A.M.M.A. Economy/gamedata/scripts/target_prior.script` при загрузке подменяет `simulation_objects.evaluate_prior` (:92-214) и `simulation_board:get_squad_target` (:221-314): лучшая из пяти точек берётся в 96 % решений, оценка для девяти группировок людей умножается на «ранг командира × уровень». Подменённые функции ZCP/RSB не выполняются. Подробно — `docs/knowledge/SIMULATION.md`, раздел 2; инструменты `sim_rank.py`, `sim_choice.py`.
