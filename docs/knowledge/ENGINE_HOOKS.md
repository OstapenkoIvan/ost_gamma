# Точки входа в движок и каркасы, на которые может опираться наш код

Шпаргалка для проектирования модов Ost. Собрано 18.12 из исходников движка (xray-monolith, ветка `all-in-one-vs2022-wpo`; у Ивана exe «Modded Exes MT-TEST version 2026.11.27» — строка 10 его `xray_steamuser.log`), скриптов, идущих вместе с exe (71 файл в `anomaly/gamedata/scripts`, ниже **EXE/**), ванильных скриптов Anomaly (**ваниль/**) и файлов-победителей сборки. Число подписчиков — статический подсчёт `RegisterScriptCallback` по всем скриптам-победителям сборки без модов Ost. Частоты — счётчики зонда Ost AI Probe за 5714 секунд записи 18.12 (`ivan_in/ost_pack_1218_1816.tgz`).

Способов влиять на игру семь. Они перечислены от «самого чистого» к «самому грубому»; базовый мод должен пользоваться первыми и не трогать последние без нужды.

## 1. События (колбэки) — основной путь

### Как устроено
- Движок в нужный момент вызывает функцию Lua по имени. В исходниках xrGame/xrEngine таких имён 162 (поиск `functor("…")`): 23 для сталкеров, 9 для мутантов, 13 для оружия и пуль, 23 для игрока и худа, 7 для звука, 13 для A-Life и объектов, 74 для интерфейса, КПК и торговли. Ещё одна найдена в xrServerEntities: `_G.CSpecificCharacterInit` (`specific_character.cpp:293`) — эта часть исходников скачана выборочно, там могут быть и другие.
- Скрипт-приёмник (ваниль/`_g.script`, EXE/`callbacks_gameobject.script`) превращает вызов в событие: `SendScriptCallback(имя, …)` → `axr_main.make_callback` → все подписчики по очереди.
- Вторая ветка — события объекта (`callback.hit`, `callback.death`, `callback.sound`, `callback.weapon_fired` и др., всего 58 видов, `xrGame/script_game_object_script.cpp:97-178`). Их ставит «привязка» объекта: для сталкера ваниль/`xr_motivator.script:89-91, 127-130`, для мутанта EXE/`bind_monster.script:25-28`, и тоже пересылает в общие события (`npc_on_hit_callback`, `npc_on_death_callback`, `npc_on_hear_callback` …). У события объекта один получатель, поэтому ставить свой `set_callback` на чужой объект нельзя — он вытеснит ванильный. Исключение, которым мы уже пользуемся: `callback.weapon_fired` у NPC никто в сборке не занимает (запись в `research/KNOWLEDGE.md`).
- Всего имён событий в сборке 249: 140 в таблице EXE/`axr_main.script:49-233`, 81 добавляет EXE/`callbacks_gameobject.script`, 28 добавляют моды (`on_xml_read` — 27 подписчиков, `mcm_option_change`, `npc_on_silent_kill_callback` и др.).

### Правила подписки (EXE/`axr_main.script:497-625`, EXE/`_g_patches.script:473-485`)
- `RegisterScriptCallback(имя, функция, before, after, priority)` — порядок можно задать явно: списки «раньше этих» и «позже этих» подписчиков и ярус `CALLBACKS_PRE` (0), `CALLBACKS_NORMAL` (1), `CALLBACKS_POST` (2). Есть короткие формы `RegisterScriptCallbackPre` и `RegisterScriptCallbackPost`.
- Неизвестное имя события не роняет игру: печатается ошибка и стек (`axr_main.script:516-520`). Своё событие объявляется через `AddScriptCallback(имя)`.
- Рассылка не изолирует ошибки: подписчики вызываются без `pcall` (`:609-622`). Ошибка в одном обрывает остальных и уходит в движок.
- На каждую рассылку список подписчиков сортируется заново (`:611`, `spairs` → EXE/`_g_patches.script:1132`). Это измеренная нами нагрузка; её снимает Ost Perf (кэш порядка, `docs/mods/perf.md`).
- Событие с «ответом» устроено как таблица-флаг: подписчик меняет поле (`flags.ret_value`, `flags.allow`, `flags.body_state`, `t.dispersion`), приёмник возвращает его движку. Подписчиков может быть несколько, последний записавший выигрывает — поэтому порядок (ярусы выше) важен.

### События боя сталкеров (все из EXE/`callbacks_gameobject.script:380-590`, кроме отмеченных)
| событие | что даёт | параметры | подписчиков | частота в записи |
|---|---|---|---|---|
| `npc_shot_dispersion` (ваниль/`_g.script:1213-1217`) | изменить разброс каждого выстрела | NPC, оружие, поза, движение, `t.dispersion` | 0 | 0,2/с |
| `npc_on_combat_action_switch` | запретить смену действия боя (`flags.allow = false`); спрашивается снова на каждом обновлении, пока запрещено | NPC, из, в (числа `stalker_ids.action_*`) | 0 | 0,2/с |
| `npc_on_combat_action_changed` | узнать о смене действия | NPC, старое, новое | 0 | 0,2/с |
| `npc_on_get_min_combat_dist`, `npc_on_get_max_combat_dist` | задать дистанцию, на которой NPC согласен занять укрытие | NPC, значение движка, `flags.ret_value` | 0 | 0,1/с |
| `npc_on_best_cover_repick` | запретить смену укрытия | NPC, `flags.allow` | 0 | <0,1/с |
| `npc_on_best_cover_changed`, `npc_on_take_cover_destination` | узнать выбранное укрытие (позиция, умное укрытие, имя) | NPC, позиция, … | 0 | <0,1/с |
| `npc_on_combat_set_body_state` | заставить стоять или сидеть в бою | NPC, действие, поза, `flags.body_state` | 0 | 1/с |
| `npc_set_body_state` | то же вне боевого планировщика | NPC, поза, `flags.ret_value` | 0 | 0 за запись |
| `npc_on_should_throw`, `npc_on_missile_throw_force` | разрешить бросок гранаты, задать силу | NPC, `flags.ret_value` | 0 | 7 и 1 раз за запись |
| `npc_on_enemy_selected` | смена цели (nil — цель потеряна) | NPC, новый враг | 0 | 0,1/с |
| `npc_on_enemy_wounded_or_killed`, `npc_on_member_death_reaction` | враг ранен или убит; ранен или убит свой | NPC, жертва / свой, жив ли | 0 | 7 и 4 раза |
| `npc_on_weapon_shot_start/stop`, `npc_on_weapon_reload_start/stop` | начало и конец очереди и перезарядки | NPC, оружие | 0 | 0,2–0,3/с |
| `npc_on_critically_wounded` | тяжёлое ранение (один раз на переход) | NPC, попадание, кость | 0 | 6 раз |
| `npc_on_danger_location_add` | рядом зарегистрирована опасность; признаки «я на открытом месте» и «моё укрытие под угрозой» | NPC, позиция, радиус, 2 признака | 0 | **397/с** |
| `npc_on_eval_danger` (победитель G.A.M.M.A. AI Rework, `xr_danger.script:340`) | отменить опасность | NPC, флаги | 0 | **62/с** |
| `npc_on_hear_callback` | NPC услышал звук | NPC, кто, тип, позиция, сила | 1 | **31/с** |
| `on_enemy_eval` (победитель «45- Stealth Overhaul», `xr_combat_ignore.script:89`) | «враг / не враг» для пары | NPC, враг, флаги | 9 | не считалось |
| `npc_on_before_hit`, `npc_on_hit_callback`, `npc_on_death_callback` | попадание до расчёта (можно править), после, смерть | NPC, попадание, кость, флаги | 18 / 8 / 28 | <0,1/с |
| `npc_on_before_look_at_actor`, `npc_on_item_before_pickup`, `npc_on_game_path_build_fail` | взгляд на игрока, подбор предмета, сбой построения пути | — | 0 | не считалось |

Три события с жирной частотой нельзя слушать «просто так»: подписчик на `npc_on_danger_location_add` вызывается ~400 раз в секунду. Базовый мод должен подписываться на них только пока есть потребитель, и снимать подписку, когда он выключен.

### События симуляции
| событие | где вызывается | подписчиков | примечание |
|---|---|---|---|
| `on_try_respawn(точка, flags)` | ZCP `smart_terrain.script:1600-1605`, перед респауном | 0 | `flags.disabled = true` отменяет респаун |
| `squad_on_npc_creation`, `squad_on_add_npc` | создание отряда и бойца | 1 / 0 | |
| `squad_on_enter_smart`, `squad_on_leave_smart` | отряд приписан к точке / снят | 0 / 0 | 0,1/с |
| `squad_on_npc_death` | гибель бойца отряда | 7 | 71 раз за запись |
| `squad_on_update`, `squad_on_first_update` | обновление отряда | 4 / 1 | |
| `squad_on_after_game_vertex_change`, `squad_on_after_level_change` | отряд сменил узел графа / уровень | 0 / 0 | 0,6/с |
| `smart_terrain_on_update` | обновление точки | 2 | |
| `server_entity_on_register/unregister` | любой серверный объект создан / удалён | 2 / 28 | 0,1–0,2/с |
| `se_stalker_on_spawn`, `fill_start_position` | появление сталкера; расстановка стартовых отрядов | 1 / 1 | |
| `on_before_surge`, `on_before_psi_storm` | перед выбросом и пси-штормом (можно отменить) | 1 / 1 | |
| `save_state`, `load_state` | сохранение и загрузка таблицы данных модов | 135 / 127 | см. раздел 6 |

### Свободные события (0 подписчиков в сборке)
Из таблицы `axr_main`: `actor_on_weapon_no_ammo`, `actor_on_trade`, `actor_on_use_vehicle`, `actor_on_foot_step`, `actor_on_before_hit_belt`, `actor_on_frequency_change`, `actor_on_before_throwable_select`, `npc_on_item_take_from_box`, `npc_on_weapon_drop`, `npc_on_eval_danger`, `npc_shot_dispersion`, `squad_on_enter_smart`, `squad_on_leave_smart`, `squad_on_add_npc`, `squad_on_after_game_vertex_change`, `squad_on_after_level_change`, `on_try_respawn`, `se_actor_on_STATE_Write`, `se_actor_on_STATE_Read`, `on_before_key_hold`, `on_pstor_save_all`, `bullet_on_hit`.
Из событий exe свободны 66 из 81, в том числе все боевые события сталкеров из таблицы выше, события мутантов (`monster_on_combat_action`, `monster_on_run_attack_end`, `monster_on_melee_jump_end`, `burer_on_gravi`, три события псевдогиганта), пуль (`bullet_on_init`, `bullet_on_update`, `bullet_on_remove`), `explosive_item_on_explode`, `actor_on_death`, `on_luabind_fatal_error`, события окна ImGui.

## 2. Функции на один объект (exe, описаны в EXE/`lua_help_ex.script`)
- Сталкер (`:1100-1107`, `:1173-1197`): `set_aim_params` (скорость наведения, конус, упреждение), `set_fire_queue_scale` (длина очередей и паузы), `set_vision_speed`, `set_view_distance_factor`, `set_visible_enemy_bias`, `set_hit_redirect` (выбор цели), `set_movement_hold` (стоять, сохранив маршрут), `make_enemy_visible`, `best_cover_invalidate`, `affect_cover`, `can_kill_enemy`, `can_kill_member`, `fire_make_sense`, `rank_name`, `get_current_smart_cover_name`, `set_health_restore_boost`; в описании нет, но в движке есть `aim_bone_id` — кость, в которую целится NPC (`xrGame/script_game_object_script3.cpp:525-526`). Почти все не сохраняются и сбрасываются при выходе NPC из онлайна — выставлять заново на `npc_on_net_spawn`.
- Мутант (`:1109-1171`): чтение состояния (враг, дом, движение, мораль, фаза атаки) и настройка на один экземпляр: дистанции атаки и прыжка, параметры бюрера, контролёра, полтергейста, химеры, аур; команды `try_monster_jump`, `try_monster_run_attack`, `set_monster_dest`.
- A-Life (`:204-211`): `alife():iterate_objects`, `iterate_level_objects_of_clsid`, `object_count`, `force_update`, `objects_per_update`, `create_on_level(секция, уровень, позиция)`.
- Чтение конфигов с учётом правок DLTX (`:245-255`): `ini_file:dltx_get_filename_of_line`, `dltx_is_override`, `dltx_get_section` — можно узнать, какой мод задал строку.
- Прочее: `ray_pick` (лучи), `debug_render` (отладочные фигуры в мире), `get_console():get_variable_bounds`, `class_info(объект)`.

## 3. Консольные настройки
Действуют на всех NPC сразу, сохраняются в `user.ltx`. Полная таблица боевых настроек ИИ с текущими значениями Ивана — `research/ai_levers.md`, раздел 3.1; разброс — `NPC_ACCURACY.md`. Список и границы — EXE/`lua_help_ex.script:4-134`.

## 4. Конфиги без перекрытия файлов
- **DLTX** (описание — `README.md` exe, раздел «List of patches»): файл `mod_system_<имя>.ltx` или `mod_<имя файла>_<имя>.ltx`; `![секция]` правит существующую, `@[секция]` создаёт или правит, `>параметр = …` добавляет в список, `<параметр = …` убирает из списка.
- **DXML**: событие `on_xml_read` — правка любого XML перед разбором движком; скрипты `modxml_*.script` собираются автоматически (строки 1267+ журнала Ивана). 27 подписчиков в сборке.
- **Профиль персонажа**: `_G.CSpecificCharacterInit(имя, таблица)` — переписать имя, группировку, внешний вид, снаряжение, ранг, `hit_probability_factor`, порог паники при создании персонажа (`specific_character.cpp:292-331`). В сборке не используется.
- **Маршруты патрулей в LTX** (exe, PR 61 в репозитории xray-monolith) — новые пути без правки `all.spawn`.

## 5. Вмешательство в чужие скрипты (от мягкого к грубому)
1. **Снятие `local`** (exe): файл в `configs/unlocalizers/` со строками `[имя_скрипта]` и именами локальных переменных делает их доступными снаружи. В сборке 17 таких файлов от exe и 43 от включённых модов.
2. **Подмена функции при загрузке**: скрипт пишет `function чужой_скрипт.функция(...)` на верхнем уровне. Все `*.script` загружаются при старте игры (`axr_main.script:627-662`), поэтому подмена действует всегда, даже если у файла нет своего `on_game_start`. В сборке так подменено 1010 функций. Для симуляции и ИИ это:
   - `simulation_objects.evaluate_prior`, `simulation_board:get_squad_target` ← `target_prior.script` (G.A.M.M.A. Economy) — выбор цели отрядов, см. `SIMULATION.md`;
   - `xr_combat.evaluator_check_combat:evaluate`, `xr_combat.add_to_binder`, `xr_combat_ignore.is_enemy`, `xr_danger.is_danger`, `xr_danger.get_danger_time`, `xr_danger.npc_on_hear_callback`, `xr_danger.npc_on_hit_callback`, `state_mgr.set_state`, `rx_ff.evaluator_dont_shoot:evaluate`, `surge_manager…:pos_in_cover`, `…:kill_objects_at_pos` ← Useful Idiots (`illish/patches/*.lua`, подключаются через `require` из `z_idiots_patches.script`);
   - `xr_motivator.motivator_binder.net_destroy`, `smart_terrain.se_smart_terrain:task`, `axr_beh.*` ← скрипты exe;
   - `state_mgr_animation.animation.add_anim` ← G.A.M.M.A. AI Rework;
   - `smart_terrain.se_smart_terrain:try_respawn` ← отладочное меню (только если включён «стоп респауна»).
   Подмена не видна по списку файлов: у функции остаётся прежнее имя и прежний «файл-победитель». **Проверять каждую цепочку по `research/work/monkey.tsv` обязательно** — так 18.12 нашлась подмена выбора цели. Таблица строится только по файлам `*.script`; подмены из модулей `.lua` она не видит (в сборке такие модули есть только у Useful Idiots: 17 файлов `illish/patches/`), их читать отдельно.
3. **Перекрытие файла целиком** (приоритет MO2). По правилам Ost — только намеренно, с маркером и предупреждением.

## 6. Что уже дают Anomaly, exe и GAMMA
| каркас | где | что даёт |
|---|---|---|
| MCM 1.7.1 | `109- MCM…/gamedata/scripts/ui_mcm.script` | меню настроек: `on_mcm_load`, `ui_mcm.get(путь)` (`:704`), `ui_mcm.set` (`:758`), событие `on_option_change` (169 подписчиков); клавиши: `get_mod_key`, `double_tap`, `key_hold`, `simple_press` (`:500-566`) |
| журнал MCM | `mcm_log.script` | свой файл в `appdata/logs/mcm`, каналы с включением по отдельности |
| хранилище сохранений | `alife_storage_manager.script` (победитель — G.A.M.M.A. Alife fixes) | события `save_state(m_data)` / `load_state(m_data)`: своя подтаблица в общей таблице, пишется рядом с сохранением; `se_save_var` / `se_load_var` (ваниль/`_g.script:2647-2680`) — данные на серверный объект, `save_var` / `load_var` (`:2568`, `:2598`) — на объект в онлайне |
| таймеры | EXE/`_g_patches.script:1577-1750` | `CreateTimeEvent(id, действие, секунды, функция, …)`, `RemoveTimeEvent`, `ResetTimeEvent` (очередь на куче); `nextTick` (`:279`), `throttle` (`:292`), `doOnce` (`:313`) |
| утилиты | EXE/`_g_patches.script` | `try` (безопасный вызов, `:268`), `print_r`, `table_merge`, `MinHeap` (`:1285`), `OrderedTable` (`:1751`), чтение конфигов `ini_file_ex`, `SYS_GetParam` |
| отладка | exe | окно ImGui (`imgui_on_render`), отладочная отрисовка в мире, стек движка в журнале, автосохранение при вылете (`crash_save`), отладчик LuaPanda, событие `on_luabind_fatal_error` |
| схемы поведения | ваниль/`modules.script:17-106`, ваниль/`_g.script:592` `LoadScheme` | регистрация своей схемы NPC (оценщики и действия планировщика); свой тип боя — как у Useful Idiots (`idiots_combat_*.script`) |
| симуляция | ZCP | `SIMBOARD:create_squad(точка, секция)`, поле отряда `scripted_target`, `SIMBOARD.smarts[id]` |
| запись файлов | Lua `io.open` + `getFS():update_path("$app_data_root$", имя)` | так пишут зонд и профайлер Ost |

## 7. Что остаётся только в движке
- Выбор конкретной точки укрытия и построение пути (можно задать дистанции, запретить смену, сбросить выбор, но не указать точку).
- Согласование действий нескольких NPC: в движке его нет, только в скрипте.
- Расписание симуляции: 20 объектов за такт, скорость оффлайн-движения (см. `SIMULATION.md`); менять можно только числа (`alife():set_objects_per_update`, консоль).
- Полёт пули после вылета (кроме событий `bullet_on_*`) и расчёт попадания по костям.

Как из этого складывается наш базовый мод — `docs/concepts/ost-core.md`.
