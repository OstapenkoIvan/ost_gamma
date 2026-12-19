<!-- СГЕНЕРИРОВАНО tools/gear/gear_db.py — не править руками, правки вносить в генератор -->
# Броня NPC: какое пробитие нужно

Скрипт попаданий GAMMA (grok_bo.script, «G.A.M.M.A. Close Quarter Combat»). У каждой модели NPC свой профиль (grok_bo_models_capture.ltx → models/capture/*.ltx → grok_bo_bone_profiles.ltx), броня кости — 2-е число в damages.ltx; в таблице она ×100, чтобы сравнивать в одних единицах с пробитием. Пробитие патрона на попадании: P/100 × ap_scale × 0.8 × (остаток на дистанции) × (глушитель 1.07) × (сложность) × (фракция) × (ствол <69% — меньше). Колонки «голова» — для самой кости головы; шея, глаза, веки и челюсть делят с ней броню, но получают +4 к P (то есть им нужно на 4 меньше), grok_bo.script:85–101, 879–886. Бёдра, голени и стопы — броня низа тела и +7.5 к P (:870–877), таз — без бонуса.

- **Полный урон**: эффективное пробитие ≥ брони кости — урон идёт целиком.
- **Ослабленный**: больше брони/1.6 — броня кости проседает на 0.6×пробитие, урон × hit_fraction_npc (обычно 0.3). Следующие попадания в ту же кость уже пробивают.
- **Не пробил**: урон ≈ 0.25% × hit_fraction × случайно 0.25–1; броня кости всё равно проседает.

Колонки «P для …» — пробитие патрона из описания, вплотную, сложность ×1, без поправок фракций. Сложность умножает эффективное пробитие: 1.3 / 1.05 / 0.9 / 0.8 (grok_bo.script:51–56), то есть нужное P делится на это число. Фракции: «Монолит» и Грех ×0.9 (нужно на 11% больше), ИИГ ×0.65 (на 54% больше), бандиты ×1.1 (на 9% меньше), grok_bo.script:787–842.

| Профиль | Броня корпуса | ap_scale | hit_fraction | P для полного (корпус) | P для ослабленного | Броня головы | P для полного (голова) | P для ослабленного | Моделей | Примеры моделей |
|---|---|---|---|---|---|---|---|---|---|---|
| `stalker_bandit_1` | 1.1 | 0.9 | 0.9 | 1.5 | 1 | 0 | 0 | 0 | 2 | bandit1a_mask, stalker_bandit_tr |
| `stalker_bandit_3` | 1.1 | 0.9 | 0.85 | 1.5 | 1 | 0 | 0 | 0 | 31 | stalker_shram, stalker_plash_1, stalker_bandit_3_face_1, stalker_bandit_3_face_3, stalker_bandit_3_mask, stalker_bandit_mehan … (31) |
| `stalker_neutral_1` | 1.1 | 0.9 | 0.9 | 1.5 | 1 | 0 | 0 | 0 | 8 | barman, stalker_invisible, stalker_merc_novice, stalker_merc_novice_9, stalker_monolith_2_face_1, stalker_neutral_1_face_2 … (8) |
| `stalker_novice` | 1.1 | 0.9 | 0.9 | 1.5 | 1 | 0 | 0 | 0 | 119 | 1, 1_1, 1_11, 1_12, 1_13, 1_3 … (119) |
| `stalker_novice_1` | 1.1 | 0.9 | 0.9 | 1.5 | 1 | 0 | 0 | 0 | 35 | 1_10, 1_2, stalker_bandit1a_gas, stalker_bandit1b_gas, stalker_bandit1c_gas, stalker_bandit_1_gas … (35) |
| `stalker_novice_2` | 1.1 | 0.9 | 0.9 | 1.5 | 1 | 20 | 27.8 | 17.4 | 2 | stalker_nebo_r1_goggles_steel_helm, stalker_neutral_dynamic_rookie_12 |
| `stalker_novice_3` | 1.1 | 0.9 | 0.9 | 1.5 | 1 | 30 | 41.7 | 26 | 2 | stalker_nebo_r1_goggles_steel_helm_pbf, stalker_nebo_r2_goggles_steel_helm_ppm_nebo2_vest |
| `stalker_trenchcoat` | 1.1 | 0.85 | 0.7 | 1.6 | 1 | 0 | 0 | 0 | 51 | 3_2, 4_2, stalker_bandit3a, stalker_bandit3a_glasses_w_gear, stalker_bandit3a_glasses_w_gear_2, stalker_bandit3b … (51) |
| `stalker_trenchcoat_1` | 1.1 | 0.85 | 0.7 | 1.6 | 1 | 0 | 0 | 0 | 10 | stalker_plash_1, stalker_plash_2, stalker_bandit3c_geared, stalker_bandit4b_csvest_backpack_ppm, stalker_bandit4b_csvest_ppm, stalker_bandit4b_ppm … (10) |
| `stalker_army_uniform` | 7.5 | 0.85 | 0.6 | 11 | 6.9 | 0 | 0 | 0 | 47 | stalker_renegade_army_suit_1, stalker_renegade_army_suit_2, stalker_renegade_army_suit_3, stalker_renegade_army_suit_4, stalker_renegade_army_suit_5, stalker_renegade_army_suit_6 … (47) |
| `stalker_army_uniform_1` | 7.5 | 0.85 | 0.6 | 11 | 6.9 | 0 | 0 | 0 | 2 | stalker_soldier1c_w_b_mask, stalker_soldier_1_masked |
| `stalker_army_uniform_2` | 7.5 | 0.85 | 0.6 | 11 | 6.9 | 20 | 29.4 | 18.4 | 5 | soldier_balaklava_skat_tactic, stalker_soldier1c_w_mask_goggles, stalker_soldier_1_helm_battle_nogas, stalker_soldier_1_helm_tactic_nogas, stalker_soldier_pilot_3 |
| `stalker_army_uniform_3` | 7.5 | 0.85 | 0.6 | 11 | 6.9 | 30 | 44.1 | 27.6 | 6 | soldier_obichniy_alytn, stalker_soldier1d_skattactic, stalker_soldier1d_skattactic_2, stalker_soldier_1_helm_battle, stalker_soldier_2_altyn_5, stalker_soldier_2_altyn_6 |
| `stalker_bandit_4` | 7.5 | 0.85 | 0.7 | 11 | 6.9 | 0 | 0 | 0 | 4 | merc_grivon, meschanic_band_klatbiche, provodnik_mops, trader_band_klatbiche |
| `stalker_soldier_1` | 7.5 | 0.85 | 0.7 | 11 | 6.9 | 0 | 0 | 0 | 0 |  |
| `stalker_ssp` | 7.5 | 0.9 | 0.8 | 10.4 | 6.5 | 15 | 20.8 | 13 | 9 | stalker_ecolog, stalker_ecolog_black, stalker_ecolog_blue, stalker_ecolog_brown, stalker_ecolog_military, stalker_ecolog_military_ssp … (9) |
| `stalker_sts` | 7.5 | 0.85 | 0.4 | 11 | 6.9 | 0 | 0 | 0 | 6 | stalker_freedom1a, stalker_freedom_1, stalker_freedom_4_face_1, stalker_mo_head1, stalker_mo_head2, stalker_mo_head_1 |
| `stalker_freedom_1` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 1 | stalker_freedom_medic_1 |
| `stalker_nebo_1` | 10 | 0.75 | 0.5 | 16.7 | 10.4 | 20 | 33.3 | 20.8 | 13 | stalker_cs1_darker_gp5, stalker_nebo_1, stalker_nebo_1_backpack_helm_battle, stalker_nebo_1_backpack_helm_m40, stalker_nebo_1_backpack_helm_respirator, stalker_nebo_1_backpack_helm_tactic … (13) |
| `stalker_neutral_2` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 41 | bandit_trader_td, monolit_jupiter_mechanik, monolit_jupiter_trader, monolit_kbo_bariga, stalker_neytral_balon_6, stalker_neytral_hood_uzor … (41) |
| `stalker_neutral_2_antigas` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 0 |  |
| `stalker_neutral_2_helmet` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 20 | 31.2 | 19.5 | 0 |  |
| `stalker_oon_1` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 0 |  |
| `stalker_oon_2` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 0 |  |
| `stalker_sunrise` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 250 | stalker_bandit_2a, stalker_bandit_2a_merc, stalker_bondit_zara, stalker_dolg_dynamic_sunrise_1, stalker_dolg_dynamic_sunrise_2, stalker_dolg_dynamic_sunrise_3 … (250) |
| `stalker_sunrise_1` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 0 | 0 | 0 | 322 | stalker_bandit2a_old, stalker_bandit_sunrill_1, stalker_bandit_sunrill_2, stalker_bandit_sunrise_custom, stalker_merc_10, stalker_dolg_dynamic_sunrise_5 … (322) |
| `stalker_sunrise_2` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 20 | 31.2 | 19.5 | 11 | stalker_nebo_1_steel_helm_goggles_backpack, stalker_nebo_1_steel_helm_no_goggles, stalker_nebo_s2_mask_steel_helm1_backpack, stalker_neutral_2_backpack_helm_battle_nogas, stalker_neutral_2_backpack_helm_tactic_nogas, stalker_renegade_sun_head_5 … (11) |
| `stalker_sunrise_3` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 30 | 46.9 | 29.3 | 32 | stalker_dolg_guardian_1, stalker_dolg_guardian_2, stalker_dolg_guardian_3, stalker_dolg_nebo_1_5, stalker_dolg_sunrise_sts_4, stalker_dolg_sunrise_sts_gp10_1 … (32) |
| `stalker_sunrise_4` | 10 | 0.8 | 0.5 | 15.6 | 9.8 | 30 | 46.9 | 29.3 | 1 | stalker_neutral_8 |
| `stalker_nebo_3` | 12.5 | 0.8 | 0.4 | 19.5 | 12.2 | 20 | 31.2 | 19.5 | 1 | stalker_nebo3a |
| `stalker_bandit_2` | 15 | 0.8 | 0.4 | 23.4 | 14.6 | 0 | 0 | 0 | 1 | stalker_bandit_7 |
| `stalker_dolg_1` | 15 | 0.8 | 0.4 | 23.4 | 14.6 | 15 | 23.4 | 14.6 | 0 |  |
| `stalker_dolg_2` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 5 | stalker_do_balon_1, merc_rasvet, stalker_do_balon_3, stalker_dolg_2_face_2, stalker_dolg_2a_face_medicine |
| `stalker_dolg_2_helmet` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 20 | 31.2 | 19.5 | 1 | stalker_dolg2a _mas2 |
| `stalker_freedom_2` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 1 | stalker_freedom_ashot |
| `stalker_freedom_2_helmet` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 20 | 31.2 | 19.5 | 0 |  |
| `stalker_lcs` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 0 | 0 | 0 | 181 | 2, 2_0_1, 2_0_2, 2_0_3, 2_0_4, 2_0_5 … (181) |
| `stalker_lcs_1` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 0 | 0 | 0 | 141 | 2_0, 2_0_10, 2_0_11, 2_7, 2_8, 2_9 … (141) |
| `stalker_lcs_2` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 20 | 31.2 | 19.5 | 63 | stalker_bandit_dynamic_lc_battle_helm_1, stalker_bandit_dynamic_lc_battle_helm_2, stalker_bandit_dynamic_lc_battle_helm_3, stalker_greh_dynamic_lc_battle_helm_1, stalker_greh_dynamic_lc_battle_helm_2, stalker_isg_1_helm_battle_nogas … (63) |
| `stalker_lcs_3` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 30 | 46.9 | 29.3 | 144 | stalker_bandit2a_altyn, stalker_bandit2a_altyn_2, stalker_bandit_dynamic_lc_battle_helm_antigas, stalker_bandit_dynamic_lc_battle_helm_gp10, stalker_dolg_nebo3, stalker_ecolog_dynamic_lc_battle_helm_gp10 … (144) |
| `stalker_lcs_4` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 30 | 46.9 | 29.3 | 0 |  |
| `stalker_merc_1` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 0 | 0 | 0 | 0 |  |
| `stalker_merc_2` | 15 | 0.8 | 0.5 | 23.4 | 14.6 | 0 | 0 | 0 | 3 | stalker_ki_hero, stalker_ki_informator, stalker_merc_2_balloon_on_helm_battlle |
| `stalker_monolith_1` | 15 | 0.8 | 0.4 | 23.4 | 14.6 | 15 | 23.4 | 14.6 | 206 | merc_black, merc_meshanik, merc_tihiy, merc_trader, stalker_bandit_1a_sci_vest, stalker_bandit_seva_vested … (206) |
| `stalker_monolith_2` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 3 | stalker_ecolog_medic, stalker_monolith_2a_face_rabbit, stalker_osoznanie_2 |
| `stalker_nbc` | 15 | 0.85 | 0.7 | 22.1 | 13.8 | 0 | 0 | 0 | 19 | stalker_bandit_2a_gp5, stalker_dolg_2a_gp5, stalker_ecolog_guard1_gp5, stalker_ecolog_guard2_gp5, stalker_ecolog_guard3_gp5, stalker_freedom_2a_gp5 … (19) |
| `stalker_neutral_7` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 0 |  |
| `stalker_neutral_nauchniy` | 15 | 0.8 | 0.4 | 23.4 | 14.6 | 15 | 23.4 | 14.6 | 13 | stalker_bandit_seva1, stalker_ecologist_merc0, stalker_isg_1a_sci, stalker_isg_1b_sci, stalker_isg_1c_sci, stalker_merc_0 … (13) |
| `stalker_neutral_nauchniy_no_helmet` | 15 | 0.8 | 0.4 | 23.4 | 14.6 | 0 | 0 | 0 | 0 |  |
| `stalker_ps5` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 127 | leshui, 1_1, 2_1, 2_10, 2_11, 2_12 … (127) |
| `stalker_ps5_1` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 159 | stalker_bandit_eco_style_1, stalker_bandit_eco_style_2, stalker_bandit_eco_style_3, stalker_bandit_eco_style_4, stalker_bandit_eco_style_5, stalker_bandit_eco_style_6 … (159) |
| `stalker_ps5_2` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 20 | 31.2 | 19.5 | 17 | stalker_dolg_11_custom_1, stalker_dolg_11_custom_2, stalker_dolg_2_backpack_helm_battle_nogas, stalker_dolg_2_backpack_helm_tactic_nogas, stalker_dolg_2_balloon_helm_battle, stalker_dolg_2_balloon_helm_tactic … (17) |
| `stalker_ps5_3` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 30 | 46.9 | 29.3 | 137 | stalker_bandit_lc_ps5m_custom_1, stalker_bandit_light_veteran_1, stalker_dolg2_ps5m_w_newhelmet, stalker_dolg2a_ppm_2, stalker_dolg2a_ppm_backpack_vest, stalker_dolg_10 … (137) |
| `stalker_ps5_4` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 30 | 46.9 | 29.3 | 0 |  |
| `stalker_sts_1` | 15 | 0.85 | 0.4 | 22.1 | 13.8 | 0 | 0 | 0 | 159 | stalker_bandit_hood_backpacker_2, stalker_bandit_looted_eco_1, stalker_bandit_looted_eco_2, stalker_bandit_looted_eco_3, stalker_bandit_looted_eco_4, stalker_bandit_looted_eco_5 … (159) |
| `stalker_sts_2` | 15 | 0.85 | 0.4 | 22.1 | 13.8 | 20 | 29.4 | 18.4 | 11 | stalker_freedom_1_backpack_helm_battle_nogas, stalker_freedom_1_backpack_helm_tactic_nogas, stalker_freedom_1_helm_battle_nogas, stalker_freedom_1_helm_tactic_nogas, stalker_freedom_6_with_berill, stalker_freedom_6_with_berill_2 … (11) |
| `stalker_sts_3` | 15 | 0.85 | 0.4 | 22.1 | 13.8 | 30 | 44.1 | 27.6 | 73 | stalker_bandit_sts_gp10, stalker_bandit_sts_nos_head, stalker_ecolog_sunrise_sts_gp10_1, stalker_ecolog_sunrise_sts_gp10_2, stalker_ecolog_sunrise_sts_gp10_3, stalker_ecolog_sunrise_sts_gp10_4 … (73) |
| `stalker_sts_4` | 15 | 0.85 | 0.7 | 22.1 | 13.8 | 30 | 44.1 | 27.6 | 1 | stalker_freedom_7 |
| `stalker_trenchcoat_armor` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 45 | 3_1, 3_4, 3_5, 3_6, 3_7, 4 … (45) |
| `stalker_trenchcoat_armor_1` | 15 | 0.8 | 0.45 | 23.4 | 14.6 | 0 | 0 | 0 | 42 | 3, 3_3, 4_1, 4_3, stalker_bandit6a, stalker_bandit6b … (42) |
| `stalker_zombied_1` | 15 | 0.9 | 0.85 | 20.8 | 13 | 0 | 0 | 0 | 103 | stalker_zombied_ecolog_blue_1, stalker_zombied_ecolog_blue_2, stalker_zombied_ecolog_blue_3, stalker_zombied_ecolog_blue_4, stalker_zombied_ecolog_blue_5, stalker_zombied_ecolog_blue_6 … (103) |
| `stalker_berill` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 0 | 0 | 0 | 94 | stalker_bandit_berill_nohelm_1, stalker_bandit_berill_nohelm_2, stalker_bandit_berill_nohelm_3, stalker_bandit_fighter_1, stalker_dolg_barman, stalker_dolg_berill_5 … (94) |
| `stalker_berill_1` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 0 | 0 | 0 | 62 | stalker_dolg_veteran_gp21_custom, stalker_ps5m_berill_2, stalker_ps5m_berill_4, stalker_ps5m_berill_6, stalker_ps5m_berill_8, stalker_ecolog_guard_berill_1 … (62) |
| `stalker_berill_2` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 20 | 33.3 | 20.8 | 86 | stalker_bandit_5, stalker_bandit_fighter_2, stalker_bandit_heavy_scavenger_1, stalker_bandit_heavy_scavenger_2, stalker_bandit_heavy_scavenger_3, stalker_bandit_mechanic … (86) |
| `stalker_berill_3` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 30 | 50 | 31.2 | 175 | stalker_bandit_5_gasmask, stalker_bandit_5_gp5, stalker_bandit_berill_2_altyn_1, stalker_bandit_berill_altyn, stalker_bandit_berill_m150, stalker_bandit_fighter_3 … (175) |
| `stalker_berill_4` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 30 | 50 | 31.2 | 0 |  |
| `stalker_freedom_3` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 20 | 33.3 | 20.8 | 1 | stalker_freedom_3_face_1 |
| `stalker_nebo_2` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 20 | 33.3 | 20.8 | 9 | mar_tropnik, stalker_nebo2a, stalker_nebo2b, stalker_nebo_2, stalker_nebo_2_face_2, stalker_nebo_2_face_3 … (9) |
| `stalker_proto` | 20 | 0.7 | 0.45 | 35.7 | 22.3 | 0 | 0 | 0 | 1 | stalker_nebo_cs3_proto_1 |
| `stalker_proto_1` | 20 | 0.7 | 0.45 | 35.7 | 22.3 | 0 | 0 | 0 | 30 | stalker_dolg_4_proto, stalker_dolg_4_proto_2, stalker_ecologist_proto, stalker_ecologist_proto_stalker, stalker_ecologist_proto_stalker_pbf, stalker_ecologist_proto_with_glass … (30) |
| `stalker_proto_2` | 20 | 0.7 | 0.45 | 35.7 | 22.3 | 20 | 35.7 | 22.3 | 0 |  |
| `stalker_proto_3` | 20 | 0.7 | 0.45 | 35.7 | 22.3 | 30 | 53.6 | 33.5 | 6 | stalker_dolg_2_proto, stalker_ecolog_mobile_exo, stalker_ecologist_proto_stalker_exohead, stalker_ecologist_proto_stalker_exohead_half_seva, stalker_nebo_1_proto_2, stalker_soldier_9_proto |
| `stalker_seva` | 20 | 0.7 | 0.45 | 35.7 | 22.3 | 15 | 26.8 | 16.7 | 77 | stalker_bandit_berill_spp, stalker_bandit_lc_ssp_1, stalker_bandit_lc_ssp_2, stalker_bandit_lc_ssp_3, stalker_bandit_seva2, stalker_dolg1a … (77) |
| `stalker_soldier_2` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 20 | 33.3 | 20.8 | 4 | stalker_greh_prisoner, stalker_renegade_tech, esc_army_barmen, stalker_soldier_2_helm_battle |
| `stalker_soldier_2_helmet` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 20 | 33.3 | 20.8 | 0 |  |
| `stalker_soldier_3` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 30 | 50 | 31.2 | 1 | stalker_neutral_18 |
| `stalker_soldier_3_no_helmet` | 20 | 0.75 | 0.3 | 33.3 | 20.8 | 0 | 0 | 0 | 1 | stalker_neutral_5 |
| `stalker_zombied_2` | 20 | 0.85 | 0.6 | 29.4 | 18.4 | 0 | 0 | 0 | 160 | stalker_zombied2a, stalker_zombied2a_face1, stalker_zombied2a_face2, stalker_zombied2b, stalker_zombied2b_face1, stalker_zombied2b_face2 … (160) |
| `stalker_assault_vest` | 25 | 0.75 | 0.3 | 41.7 | 26 | 0 | 0 | 0 | 6 | stalker_dolg1b, stalker_dolg1c, stalker_dolg_5, light_isg_shades, stalker_merc_6, light_mono |
| `stalker_assault_vest_1` | 25 | 0.75 | 0.3 | 41.7 | 26 | 0 | 0 | 0 | 2 | light_bandit_ppm, light_free_ppm |
| `stalker_assault_vest_3` | 25 | 0.75 | 0.3 | 41.7 | 26 | 30 | 50 | 31.2 | 24 | light_bandit, light_bandit_backpacker, stalker_dolg_metro_light, light_free, light_free_commando, light_free_custom … (24) |
| `stalker_hero_1` | 25 | 0.6 | 0.25 | 52.1 | 32.6 | 15 | 31.2 | 19.5 | 9 | stalker_ecolog_tookarev, stalker_hero_1, sviter_3, stalker_ucheniy_1, stalker_ucheniy_1_face_1, stalker_ucheniy_1_face_2 … (9) |
| `stalker_skat` | 25 | 0.75 | 0.3 | 41.7 | 26 | 0 | 0 | 0 | 43 | stalker_band_brokenexolight, stalker_band_brokenexolight_2, stalker_band_brokenexolight_3, stalker_band_brokenexolight_4, stalker_bandit_warlord_1, stalker_bandit_warlord_2 … (43) |
| `stalker_skat_1` | 25 | 0.75 | 0.3 | 41.7 | 26 | 0 | 0 | 0 | 23 | stalker_bandit_warlord_4, stalker_dolg1b_hauler, stalker_dolg_8, stalker_dolg_light_gp10_gear, stalker_freedom_2_w_exo_vest, stalker_freedom_2_w_exo_vest_2 … (23) |
| `stalker_skat_2` | 25 | 0.75 | 0.3 | 41.7 | 26 | 20 | 33.3 | 20.8 | 58 | stalker_band_ha_glasses, stalker_band_ha_glasses_2, 5, 5_1, 5_2, stalker_dolg_3_backpack_helm_battle_nogas … (58) |
| `stalker_skat_3` | 25 | 0.75 | 0.3 | 41.7 | 26 | 30 | 50 | 31.2 | 259 | stalker_bandit_berill_w_skat_implants, stalker_bandit_seva_skat_armour_1, stalker_bandit_seva_skat_armour_2, stalker_bandit_skat9_ssp_mask, stalker_bandit_skat_dy_mask_1, stalker_bandit_skat_w_berill … (259) |
| `stalker_skat_4` | 25 | 0.75 | 0.3 | 41.7 | 26 | 30 | 50 | 31.2 | 2 | stalker_merc_4_skat, stalker_merc_military |
| `stalker_zombied_3` | 25 | 0.8 | 0.4 | 39.1 | 24.4 | 0 | 0 | 0 | 20 | stalker_zombied3a, stalker_zombied3a_face1, stalker_zombied3a_face2, stalker_zombied_3, stalker_zombied_3_face1, stalker_zombied_3_face2 … (20) |
| `stalker_exolight` | 30 | 0.7 | 0.3 | 53.6 | 33.5 | 30 | 53.6 | 33.5 | 209 | stalker_band_ha, stalker_band_ha_backpack, stalker_band_ha_pbf, stalker_band_ha_pbf_2, stalker_bandit_berill_2ndgen_1, stalker_bandit_exolight_dy_mask_1 … (209) |
| `stalker_soldier_4` | 35 | 0.75 | 0.2 | 58.3 | 36.5 | 30 | 50 | 31.2 | 6 | esc_army_secret_trader, stalker_mikluha, stalker_soldier_medic, stalker_greh_exolight_extrapadding, stalker_soldier_2_face_1, stalker_soldier_5 |
| `stalker_zombied_4` | 35 | 0.75 | 0.25 | 58.3 | 36.5 | 0 | 0 | 0 | 36 | stalker_zombied4a, stalker_zombied4a_face1, stalker_zombied4a_face2, stalker_zombied4b, stalker_zombied4b_face1, stalker_zombied4b_face2 … (36) |
| `stalker_dolg_3` | 40 | 0.75 | 0.2 | 66.7 | 41.7 | 30 | 50 | 31.2 | 4 | stalker_dushman_skat, sviblov, stalker_do_komandir, stalker_neutral_12 |
| `stalker_dolg_3_no_helmet` | 40 | 0.75 | 0.2 | 66.7 | 41.7 | 0 | 0 | 0 | 2 | stalker_greh_exolight_with_powered_arm, stalker_greh_exolight_with_powered_arm_2 |
| `stalker_merc_3` | 40 | 0.75 | 0.2 | 66.7 | 41.7 | 30 | 50 | 31.2 | 2 | killer_leshiy, stalker_ki_head_5 |
| `stalker_monolith_3` | 40 | 0.75 | 0.2 | 66.7 | 41.7 | 30 | 50 | 31.2 | 1 | stalker_osoznanie_3 |
| `stalker_neutral_3` | 40 | 0.75 | 0.2 | 66.7 | 41.7 | 30 | 50 | 31.2 | 2 | stalker_neutral_3_face_1, stalker_neutraltbearth |
| `stalker_freedom_4` | 43 | 0.7 | 0.15 | 76.8 | 48 | 30 | 53.6 | 33.5 | 1 | stalker_freedom_2_face_2 |
| `stalker_exo` | 55 | 0.7 | 0.15 | 98.2 | 61.4 | 30 | 53.6 | 33.5 | 272 | stalker_bandit_exo, stalker_bandit_exo_commando, stalker_bandit_exo_commando_2, stalker_bandit_exo_m150, stalker_bandit_exo_pbf, stalker_bandit_exo_pbf_2 … (272) |
| `stalker_exo_s` | 55 | 0.7 | 0.15 | 98.2 | 61.4 | 15 | 26.8 | 16.7 | 18 | stalker_dolg_4_goggles, stalker_dolg_exoseva, stalker_ecolog_exoseva, stalker_ecolog_experimental_sci_exolight, stalker_ecolog_experimental_sci_exolight_2, stalker_freedom4b_with_goggles … (18) |
| `stalker_merc_4` | 55 | 0.7 | 0.15 | 98.2 | 61.4 | 30 | 53.6 | 33.5 | 2 | stalker_bar_security, stalker_ki_head_2 |
| `stalker_monolith_4` | 55 | 0.7 | 0.15 | 98.2 | 61.4 | 30 | 53.6 | 33.5 | 7 | lazarus_dolg, lazarus_ecolog, lazarus_freedom, lazarus_merc, lazarus_nebo, lazarus_neutral … (7) |
| `stalker_neutral_4` | 55 | 0.7 | 0.15 | 98.2 | 61.4 | 30 | 53.6 | 33.5 | 12 | izgoy, bandit_mechanic_td, girl, stalker_bandit_3_face_2, stalker_isg_leader, loner_mechanic_stalker … (12) |
| `stalker_dolg_4` | 65 | 0.7 | 0.15 | 116.1 | 72.5 | 30 | 53.6 | 33.5 | 2 | stalker_dolg_mehanik, metro_neitral_shlem |
| `stalker_dolg_4_omon` | 65 | 0.7 | 0.15 | 116.1 | 72.5 | 35 | 62.5 | 39.1 | 0 |  |
| `stalker_exo_n` | 65 | 0.7 | 0.15 | 116.1 | 72.5 | 35 | 62.5 | 39.1 | 42 | stalker_bandit_nosorog_mk2, stalker_bandit_nosorog_mk2_2, stalker_dolg4nosorog, stalker_dolg_9b, stalker_dolg_9c, stalker_dolg_nosorog_mk2 … (42) |
