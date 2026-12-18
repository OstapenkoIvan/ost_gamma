# RAW NOTES (night AI analysis 2026-12-17) — facts with refs; source = /tmp/xm/src (commit 6082a14, 2026-11-27), scripts = user_anom (2026-12-11)

## Vision / foliage
- Feel_Vision.cpp:36-50 feel_vision_callback: vis *= mtl transp per crossed triangle; ray stops when vis <= vis_threshold. o_trace :186+. fuzzy_guaranteed = 0.001 m (feel_vision.h:15) => no "always visible at close range" on line-of-sight level.
- transparency: visual_memory_manager.cpp:629 feel_vision_mtl_transp = material fVisTransparencyFactor. Threshold = transparency_threshold of vision section (visual_memory_params.cpp:15), free/danger state (visual_memory_manager.cpp:180 current_state).
- vanilla gamemtl.xr: materials\bush vis=0.70, bush_sux vis=0.35, setka_rabica 0.95, water 0.80, objects\glass 1.0; tree_trunk 0.
- Tosox mod: gamedata/materials/mod_materials_npcs_cannot_see_through_foliage.ltx: bush 0.2, bush_sux 0.1. Loaded by GameMtlLib.cpp:117 (materials.ltx + DLTX mod_materials_*.ltx), key vis_transparency_factor :195.
- m_stalker.ltx winner = "G.A.M.M.A. NPCs Faster Reactions": free transparency_threshold 0.85 (vanilla Anomaly 0.73), danger 0.78 (vanilla 0.6). eye_fov 175 (160), eye_range 220 (150), max_hear_dist 300 (250).
  => vanilla bush: 1 triangle 0.70 < 0.85 => already blocks in free state in GAMMA config! In danger 0.70<0.78 blocks too. Hmm: so with GAMMA thresholds even one bush triangle blocks (0.7<0.78). CHECK semantic: callback returns (vis > threshold) to continue; visible if vis >= threshold (o_trace: if vis < threshold INVISIBLE).
- always_visible_distance (ltx 0.05? units) only inside get_visible_value (after LOS passed).

## Engine console AI levers (user.ltx of Ivan has all; console_commands.cpp:2795-2890)
ai_hold_position_inertia_base 1000 / random 2000 (stalker_combat_actions.cpp:854) -> hold_position lasts 1-3 s then detour
ai_enemy_inertia_time_to_somebody 3000, to_actor 0, from_actor 6000 (enemy_manager.cpp:30-32, :309-314)
ai_search_inertia_time 15000
ai_danger_*_mult (danger_manager.cpp:18-27, do_evaluate :205+): ricochet 3000, attack_sound 2500, entity_attacked 2000, entity_death 3000, corpse 2250, attacked 2000, grenade 1000, enemy_sound 1000; lower = more important (min selected)
ai_cover_pistol_max_dist 10, shotgun 5, sniper_min 20, default_max 20 (ai_stalker_cover.cpp:31-36, compute_enemy_distances :91)
ai_cover_search_near_radius 10, far 30
ai_cover_danger_radius 3 / time 120000; detour 5/120000; unknown 5/120000
ai_fire_make_sense_interval 10000, ai_fire_range_extension 2.5, ai_fire_min_dist 2.5, max_height_diff 2
ai_aim_inertia_time 500, ai_aim_queue_inertia_time 300, ai_aim_predict_time 0.4, ai_aim_use_smooth_aim 1, ai_aim_min/max_angle, ai_aim_fire_angle
ai_grenade_throw_delay_base 1000 / step 500
ai_move_to_cover_run 0, ai_crouch_look_out_delta 5000, ai_wait_in_smart_cover_time 30000, ai_close_move_distance 1.5
g_dispersion_base 2.0, g_dispersion_factor 2.2 (Ivan's user.ltx; engine default 1/1 ai_stalker_fire.cpp:72-73)
ai_vision_speed_boost 1, ai_enhanced_vision 0, ai_use_old_vision 0

## Lua hooks from engine (callbacks_gameobject.script:380-600 in user_anom) — NO subscribers in any mod of the build
npc_on_combat_action_switch(npc,from_op,to_op,flags.allow) veto; npc_on_combat_action_changed; npc_on_best_cover_repick(flags.allow); npc_on_best_cover_changed; npc_on_take_cover_destination;
npc_on_get_min_combat_dist / npc_on_get_max_combat_dist (flags.ret_value); npc_on_combat_set_body_state(npc,op,body,flags.body_state); npc_set_body_state;
npc_on_should_throw(flags.ret_value); npc_on_missile_throw_force; npc_on_member_death_reaction(npc,member,is_alive); npc_on_enemy_selected; npc_on_enemy_wounded_or_killed;
npc_on_danger_location_add(npc,pos,radius,in_open,cover_threatened); npc_on_weapon_shot_start/stop; npc_on_weapon_reload_start/stop; npc_on_critically_wounded; npc_on_before_look_at_actor; npc_on_game_path_build_fail
npc_shot_dispersion (vanilla _g.script:1213 CAI_Stalker__GetWeaponAccuracy -> callback, args obj,wpn,body_state,move_type,temp_disp.dispersion) — 0 subscribers
npc_on_eval_danger (xr_danger.script:340, flags.ret_value=false cancels danger) — 0 subscribers

## Accuracy
- ai_stalker_fire.cpp:75-143 GetWeaponAccuracy: base = PI/180 * m_fRankDisperison * (disp_X * g_dispersion_factor + g_dispersion_base), X by move/body/zoom; then Lua. Called from WeaponDispersion.cpp:45 GetFireDispersion (per shot) -> fire_disp = weapon base + owner accuracy.
- rank: ai_stalker.cpp:763-779: rank clamped 0..100 => rank_k=rank/100; dispersion k from [ranks_properties] dispersion_novice_k/experienced_k.
- MinMissDistance/MaxMissFactor/FireRandom*/NoFireTime* in m_stalker.ltx are NOT read by the engine (grep: no hits) -> dead params.
- m_stalker.ltx winner disp: walk_stand 5.1, walk_crouch 3.6, run_stand 6.3, run_crouch 4.8, stand_stand 2, stand_crouch 1.5, zoom 0.42/0.24

## Danger
- danger_manager.cpp: types & weights; corpse added when visible dead entity has killer_id != -1 (:256-262); add(): if NPC has selected enemy -> object ignored forever (:330-331, m_ignored saved :377); removal by time_line; time_line set at combat planner finalize +3000 (stalker_combat_planner.cpp:206), danger planner finalize (stalker_danger_planner.cpp:56)
- script gate xr_danger.script (winner G.A.M.M.A. AI Rework): evaluator :334-398, is_danger :222-297, radius danger_in_radius :203-220; config ai_tweaks/xr_danger.ltx (winner AI Rework)
  inertion (ms): grenade 6000, corpse 60000, entity_attacked 30000, attacked 120000, ricochet 250000 (actor: 5000), enemy_sound 45000, attack_sound 45000 (actor: {=actor_enemy} 45000, 3000), entity_death 30000
  ignore dist^2: corpse 10000 (actor 60000), attacked 90000, ricochet 16 (actor {=actor_enemy} 250000, 10000), attack_sound 5625 (75 m; rain 50 m; heavy rain 30 m), entity_death 1000 (31 m!), entity_attacked 2500 (50 m)
  corpse: requires same community, corpse_st.death_time & death_by_id, killer alive & relation>0 & other community, < 120000 game sec
- script_danger (set_script_danger 7 s) on hear WPN_hit/MST_attack/MST_damage within 30 m (:126-168)
- commented smart alarm hook at :385-391 (sim:object(smart):set_alarm())

## GAMMA AI Rework
- schemes_ai_gamma.script: smarter_behavior on npc_on_update :153-300: lost sight 3 s within (40+weapon offset) m -> crouch hold "bush_timer" for rank window 8-15 s (tactical_behavior.script:20-29), then rush roll novice 50%..legend 6% (:8-17); weapon offset shotgun -15, pistol/smg -10, sniper +10 (:31-44). Skips monolith/greh/isg/zombied. Global switch _G.GAMMA_AI.disabled.

## Vision thresholds vs foliage (verified)
- monsters transparency_threshold 0.1-0.4 (anomaly_src configs/creatures/m_*.ltx), zombied 0.35/0.55; stalkers in build 0.85/0.78 => for regular stalkers ONE bush plane (0.7 vanilla) already blocks; Tosox (0.2/0.1) changes things for mutants/zombied only. To get density-dependent foliage for stalkers: lower stalker thresholds below bush factor (n planes passable = floor(ln T / ln f)).
- vision ray goes to a random point on target bone shapes each update (entity_alive.cpp:848 get_new_local_point_on_mesh; old mode ai_use_old_vision).
- same threshold used for fire pick ray: ai_stalker_fire.cpp:745 (can_kill_entity) -> fire_make_sense :911-940.
- make_object_visible_somewhen: memory_manager.cpp:334 (script: npc:make_object_visible_somewhen(obj)) = fictitious visible object.
- [ranks_properties] (winner G.A.M.M.A. Economy game_relations.ltx:254): dispersion_novice_k 1.0, experienced_k 0.8; engine clamps rank to 0..100 (ai_stalker.cpp:773) while ranks are 0..50000+ => every NPC gets 0.8.

## xr_combat_ignore (winner "45- Stealth Overhaul - xcvb", scripts/xr_combat_ignore.script)
- is_enemy :66-262. Memory: rnd = math.random(180000,480000) once per game start (:63-65); actor forgotten when time_in_memory > rnd, others > rnd-10000, OR dist^2 > dist_rnd (18000-33000 => 134-182 m) and enemy does not see npc (:110-127). [combat_inertion] of ai_tweaks/xr_combat_ignore.ltx is NOT read by this script (grep) -> dead config in the build.
- actor: at night (19-04) or rain>=0.4 ignored beyond 100 m (:230-234). stalker v stalker: max 100 m, 75 m night/rain, 60 m story/surge (:245-262). monsters 70 m.
- overrides from logic: combat_ignore_cond, enemy_ignore, no_combat_job (:273-314); hit by actor disables combat_ignore for squad (:381-410)
- smart alarm hook commented (:364-374 "unused in coc")

## Grenades
- engine evaluator stalker_property_evaluators.cpp:460-530: needs grenade in GRENADE_SLOT, InCover or PositionHolded or EnemyDetoured, enemy human & NOT visible now, remembered pos >= 10 m, agent can_throw_grenade (agent_member_manager.cpp:259: group interval, no members within 5 m of target), trajectory clear, then Lua npc_on_should_throw.
- xr_motivator.script:179 npc:group_throw_time_interval(2000)
- loadouts: winner "G.A.M.M.A. NPC Loadouts" npc_loadouts_stalker.ltx:345-365: extras novice = none; experienced f1:3 rgd5:3 bolt:100 (weights) => ~5.7%; veteran 5/5/100 ~9%; master 7/7/100 ~12%. csky: no grenade lines. Vanilla Anomaly default: grenade_rgd5 chance 20.

## Squad coordination in engine
- agent manager per team/squad/group: can_detour (agent_member_manager.cpp:211: at most half of members detour at once), can_cry_noninfo_phrase, can_throw_grenade, member death reaction (ai_stalker_misc.cpp:150-170 -> Lua npc_on_member_death_reaction), process_enemies shares enemy only if sees ally right now (:183-221).
- team/squad/group set in sim_board (ZCP sim_board.script:289,294): group 0/1, squad = smart.squad_id.
- GOAP combat: stalker_combat_planner.cpp:215+ actions take_cover/look_out/hold_position/detour_enemy/search/kill; hold_position inertia = ai_hold_position_inertia_base + random (stalker_combat_actions.cpp:854) = 1-3 s by default.
