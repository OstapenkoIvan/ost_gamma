# Снаряжение NPC по фракции и рангу — таблицы (сборка Ивана)

Сгенерировано `tools/scripts/npc_gear.py` из конфигов сборки (вид победителей `/tmp/win`, DLTX применены). Пояснения и цепочки — в `npc_progression.md`.

## 1. Профили появления: стартовый ранг, деньги, броня

Профиль `sim_default_<фракция>_<тир>` выбирается при создании NPC. Ранг и деньги — случайное число в диапазоне. Броня — по модели (визуалу): число = защита туловища из `damages.ltx` (второе число кости bip01_spine), та же шкала, что «нужное пробитие» в `docs/gear/ammo_armor.md` (×1000 = игровое число пробития патрона, которое её пробивает). Доли — по списку моделей профиля.

| Профиль | Ранг от–до | Деньги от–до | Моделей | Броня средняя | Распределение брони (значение: доля) |
|---|---|---|---|---|---|
| sim_default_bandit_0 | 1000–5000 | 500–1500 | 50 | 0.024 | 0.011: 90%, 0.1: 2%, 0.15: 8% |
| sim_default_bandit_1 | 2000–5000 | 500–2000 | 47 | 0.061 | 0.011: 64%, 0.1: 8%, 0.15: 19%, 0.2: 8% |
| sim_default_bandit_2 | 5000–9000 | 1000–3000 | 93 | 0.133 | 0.011: 14%, 0.1: 5%, 0.15: 72%, 0.2: 8%, 0.25: 1% |
| sim_default_bandit_3 | 9000–24000 | 1500–3500 | 92 | 0.158 | 0.011: 8%, 0.1: 4%, 0.15: 62%, 0.2: 12%, 0.25: 12%, 0.3: 2% |
| sim_default_bandit_4 | 18000–40000 | 2500–5000 | 74 | 0.289 | 0.011: 4%, 0.1: 3%, 0.15: 32%, 0.2: 8%, 0.25: 15%, 0.3: 11%, 0.55: 24%, 0.65: 3% |
| sim_default_csky_0 | 1000–5000 | 500–1500 | 30 | 0.029 | 0.011: 80%, 0.1: 20% |
| sim_default_csky_1 | 5000–9000 | 1000–2500 | 109 | 0.124 | 0.011: 1%, 0.1: 60%, 0.15: 28%, 0.2: 11% |
| sim_default_csky_2 | 9000–16000 | 1500–3500 | 111 | 0.150 | 0.1: 25%, 0.15: 50%, 0.2: 25% |
| sim_default_csky_3 | 16000–32000 | 2500–5000 | 105 | 0.196 | 0.011: 1%, 0.1: 2%, 0.125: 1%, 0.15: 28%, 0.2: 52%, 0.25: 9%, 0.3: 7%, 0.55: 1% |
| sim_default_csky_4 | 24000–40000 | 5000–10000 | 50 | 0.370 | 0.125: 2%, 0.15: 12%, 0.2: 20%, 0.25: 12%, 0.3: 12%, 0.55: 30%, 0.65: 12% |
| sim_default_duty_0 | 1800–5000 | 500–1500 | 53 | 0.123 | 0.011: 13%, 0.1: 17%, 0.15: 70% |
| sim_default_duty_1 | 5000–9000 | 1000–3000 | 86 | 0.139 | 0.011: 1%, 0.1: 22%, 0.15: 73%, 0.2: 4% |
| sim_default_duty_2 | 9000–16000 | 1500–3500 | 107 | 0.157 | 0.011: 1%, 0.1: 12%, 0.15: 66%, 0.2: 13%, 0.25: 8% |
| sim_default_duty_3 | 18000–36000 | 2500–5000 | 104 | 0.217 | 0.15: 29%, 0.2: 19%, 0.25: 40%, 0.3: 12% |
| sim_default_duty_4 | 36000–56000 | 5000–10000 | 61 | 0.394 | 0.1: 2%, 0.15: 5%, 0.2: 8%, 0.25: 20%, 0.3: 20%, 0.55: 38%, 0.65: 8% |
| sim_default_ecolog_0 | 2000–9000 | 1000–2000 | 10 | 0.107 | 0.075: 10%, 0.1: 70%, 0.15: 20% |
| sim_default_ecolog_01 | 2000–9000 | 1000–2000 | 6 | 0.075 | 0.075: 100% |
| sim_default_ecolog_1 | 5000–16000 | 1500–3000 | 53 | 0.124 | 0.075: 13%, 0.1: 32%, 0.15: 55% |
| sim_default_ecolog_2 | 9000–16000 | 1500–3500 | 107 | 0.129 | 0.1: 49%, 0.15: 46%, 0.2: 6% |
| sim_default_ecolog_3 | 16000–32000 | 2500–5000 | 66 | 0.156 | 0.075: 2%, 0.1: 12%, 0.15: 68%, 0.2: 14%, 0.3: 4% |
| sim_default_ecolog_4 | 24000–45000 | 2500–5000 | 52 | 0.329 | 0.15: 27%, 0.2: 21%, 0.3: 17%, 0.55: 31%, 0.65: 4% |
| sim_default_ecolog_5 | 22000–60000 | 2500–5000 | 4 | 0.400 | 0.2: 25%, 0.3: 25%, 0.55: 50% |
| sim_default_freedom_0 | 2000–5000 | 500–2000 | 52 | 0.118 | 0.011: 10%, 0.075: 6%, 0.1: 29%, 0.15: 56% |
| sim_default_freedom_1 | 5000–9000 | 1000–3000 | 103 | 0.136 | 0.011: 1%, 0.075: 2%, 0.1: 30%, 0.15: 59%, 0.2: 8% |
| sim_default_freedom_2 | 9000–18000 | 1500–3500 | 112 | 0.152 | 0.1: 18%, 0.15: 68%, 0.2: 7%, 0.25: 7% |
| sim_default_freedom_3 | 18000–42000 | 2500–5000 | 140 | 0.211 | 0.1: 3%, 0.15: 25%, 0.2: 40%, 0.25: 21%, 0.3: 9%, 0.55: 2% |
| sim_default_freedom_4 | 38000–60000 | 5000–10000 | 89 | 0.368 | 0.15: 3%, 0.2: 27%, 0.25: 15%, 0.3: 14%, 0.55: 38%, 0.65: 3% |
| sim_default_greh_0 | 2000–5000 | 1000–3000 | 23 | 0.015 | 0.011: 96%, 0.1: 4% |
| sim_default_greh_1 | 5000–9000 | 1000–3000 | 35 | 0.093 | 0.011: 29%, 0.1: 34%, 0.15: 37% |
| sim_default_greh_2 | 4000–18000 | 1500–3500 | 49 | 0.141 | 0.1: 24%, 0.15: 69%, 0.2: 6% |
| sim_default_greh_3 | 7000–16000 | 2500–5000 | 38 | 0.229 | 0.15: 47%, 0.2: 26%, 0.25: 5%, 0.3: 8%, 0.4: 3%, 0.55: 10% |
| sim_default_greh_4 | 18000–36000 | 5000–10000 | 21 | 0.333 | 0.2: 24%, 0.25: 29%, 0.3: 14%, 0.35: 5%, 0.4: 5%, 0.55: 19%, 0.65: 5% |
| sim_default_isg_0 | 500–2500 | 1000–3000 | 16 | 0.150 | 0.15: 100% |
| sim_default_isg_1 | 5000–16000 | 1000–3000 | 43 | 0.298 | 0.15: 51%, 0.2: 2%, 0.25: 12%, 0.3: 5%, 0.55: 23%, 0.65: 7% |
| sim_default_isg_2 | 9000–16000 | 1500–3500 | 59 | 0.316 | 0.15: 48%, 0.2: 2%, 0.25: 15%, 0.3: 2%, 0.55: 22%, 0.65: 12% |
| sim_default_isg_3 | 16000–32000 | 2500–5000 | 72 | 0.340 | 0.15: 32%, 0.2: 4%, 0.25: 15%, 0.3: 15%, 0.55: 17%, 0.65: 17% |
| sim_default_isg_4 | 36000–60000 | 5000–10000 | 55 | 0.447 | 0.15: 7%, 0.2: 4%, 0.25: 11%, 0.3: 20%, 0.55: 36%, 0.65: 22% |
| sim_default_isg_5 | 26000–30000 | 10000–30000 | 20 | 0.163 | 0.1: 15%, 0.15: 80%, 0.55: 5% |
| sim_default_killer_0 | 4000–8000 | 1000–3000 | 41 | 0.149 | 0.1: 2%, 0.15: 98% |
| sim_default_killer_1 | 5000–16000 | 1000–3000 | 92 | 0.151 | 0.1: 11%, 0.15: 76%, 0.2: 13% |
| sim_default_killer_2 | 9000–16000 | 1500–3500 | 109 | 0.151 | 0.1: 16%, 0.15: 72%, 0.2: 9%, 0.25: 1%, 0.55: 1% |
| sim_default_killer_3 | 16000–32000 | 2500–5000 | 86 | 0.234 | 0.1: 1%, 0.15: 24%, 0.2: 26%, 0.25: 27%, 0.3: 17%, 0.55: 5% |
| sim_default_killer_4 | 36000–56000 | 5000–10000 | 73 | 0.385 | 0.15: 6%, 0.2: 12%, 0.25: 15%, 0.3: 25%, 0.55: 36%, 0.65: 7% |
| sim_default_killer_5 | 26000–30000 | 5000–10000 | 12 | 0.150 | 0.15: 100% |
| sim_default_military_0 | 2000–9000 | 1000–2000 | 60 | 0.090 | 0.075: 78%, 0.1: 8%, 0.15: 8%, 0.2: 5% |
| sim_default_military_1 | 5000–16000 | 1000–3000 | 52 | 0.154 | 0.075: 10%, 0.1: 14%, 0.15: 40%, 0.2: 36% |
| sim_default_military_2 | 16000–24000 | 1500–3500 | 32 | 0.181 | 0.1: 19%, 0.2: 81% |
| sim_default_military_3 | 16000–32000 | 2500–5000 | 72 | 0.257 | 0.2: 67%, 0.25: 15%, 0.3: 6%, 0.55: 12% |
| sim_default_military_4 | 20000–40000 | 5000–10000 | 101 | 0.333 | 0.2: 8%, 0.25: 61%, 0.3: 4%, 0.55: 22%, 0.65: 5% |
| sim_default_military_5 | 26000–30000 | 15000–20000 | 15 | 0.253 | 0.25: 93%, 0.3: 7% |
| sim_default_monolith_0 | 4000–6000 | 1000–3000 | 39 | 0.132 | 0.011: 3%, 0.075: 5%, 0.1: 20%, 0.15: 72% |
| sim_default_monolith_1 | 5000–9000 | 1000–3000 | 60 | 0.133 | 0.011: 2%, 0.075: 5%, 0.1: 27%, 0.15: 62%, 0.2: 5% |
| sim_default_monolith_2 | 9000–16000 | 1500–3500 | 99 | 0.147 | 0.011: 1%, 0.075: 3%, 0.1: 20%, 0.15: 54%, 0.2: 22% |
| sim_default_monolith_3 | 18000–36000 | 2500–5000 | 96 | 0.220 | 0.011: 2%, 0.075: 1%, 0.1: 3%, 0.15: 26%, 0.2: 26%, 0.25: 21%, 0.3: 17%, 0.55: 4% |
| sim_default_monolith_4 | 38000–60000 | 5000–10000 | 98 | 0.363 | 0.011: 1%, 0.1: 1%, 0.15: 8%, 0.2: 8%, 0.25: 29%, 0.3: 14%, 0.55: 33%, 0.65: 6% |
| sim_default_renegade_0 | 1000–5000 | 500–1500 | 36 | 0.086 | 0.011: 33%, 0.075: 22%, 0.1: 3%, 0.15: 42% |
| sim_default_renegade_1 | 2000–5000 | 500–2000 | 40 | 0.108 | 0.011: 20%, 0.1: 28%, 0.15: 52% |
| sim_default_renegade_2 | 5000–9000 | 1000–3000 | 57 | 0.146 | 0.011: 4%, 0.1: 19%, 0.15: 56%, 0.2: 21% |
| sim_default_renegade_3 | 12000–20000 | 1500–3500 | 57 | 0.196 | 0.1: 5%, 0.15: 56%, 0.2: 19%, 0.25: 5%, 0.3: 9%, 0.55: 5% |
| sim_default_renegade_4 | 22000–30000 | 2500–5000 | 36 | 0.354 | 0.15: 14%, 0.2: 31%, 0.25: 3%, 0.3: 11%, 0.55: 39%, 0.65: 3% |
| sim_default_stalker_0 | 1000–5000 | 500–1500 | 64 | 0.013 | 0.011: 98%, 0.15: 2% |
| sim_default_stalker_1 | 5000–9000 | 1000–3000 | 182 | 0.104 | 0.011: 3%, 0.1: 86%, 0.15: 10%, 0.2: 1% |
| sim_default_stalker_2 | 9000–16000 | 1500–3500 | 196 | 0.116 | 0.011: 3%, 0.1: 67%, 0.15: 26%, 0.2: 3%, 0.4: 0% |
| sim_default_stalker_3 | 17000–34000 | 2500–5000 | 176 | 0.163 | 0.011: 1%, 0.1: 34%, 0.15: 32%, 0.2: 11%, 0.25: 14%, 0.3: 7%, 0.4: 1% |
| sim_default_stalker_4 | 38000–60000 | 5000–10000 | 65 | 0.389 | 0.15: 2%, 0.2: 14%, 0.25: 18%, 0.3: 22%, 0.55: 42%, 0.65: 3% |
| sim_default_zombied_0 | 500–2500 | 500–1500 | 56 | 0.150 | 0.15: 100% |
| sim_default_zombied_1 | 1000–5000 | 500–1500 | 67 | 0.159 | 0.15: 82%, 0.2: 18% |
| sim_default_zombied_2 | 5000–16000 | 1000–3000 | 137 | 0.195 | 0.15: 11%, 0.2: 89% |
| sim_default_zombied_3 | 16000–32000 | 2500–5000 | 79 | 0.220 | 0.15: 15%, 0.2: 34%, 0.25: 47%, 0.3: 4% |
| sim_default_zombied_4 | 24000–38000 | 5000–10000 | 59 | 0.323 | 0.15: 15%, 0.25: 12%, 0.3: 3%, 0.35: 61%, 0.55: 8% |

## 2. Основное оружие по фракции и рангу

Доли посчитаны с учётом весов записей. «Прицел/ПГ/глушитель» — вероятность, что оружие появится с этим обвесом (если в записи шанс не указан, берётся шанс по умолчанию: прицел 20 %, подствольник 15 %, глушитель 25 % — это для индекса сложности экономики 1; для 2/3/4 прицел 15/10/10 %, см. `npc_progression.md`, раздел E1). Цена — средняя базовая `cost` оружия.

| Фракция | Ранг | Секция | Записей | Типы оружия, % | Блок калибров, % | Прицел % | ПГ % | Глушитель % | Средняя цена | Чаще всего (секции) |
|---|---|---|---|---|---|---|---|---|---|---|
| Одиночки | новичок | stalker_novice / novice_primary | 34 | smg 31, shotgun 27, pistol 21, sniper 19, rifle 1 | ОВД 50, дробь 27, 9x19 19, НАТО 3 | 2.2 | 0.0 | 3.2 | 17595 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 6%, wpn_mosin 6%, wpn_ppsh41 5% |
| Одиночки | стажёр | stalker_trainee / novice_primary | 34 | smg 31, shotgun 27, pistol 21, sniper 19, rifle 1 | ОВД 50, дробь 27, 9x19 19, НАТО 3 | 2.2 | 0.0 | 3.2 | 17595 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 6%, wpn_mosin 6%, wpn_ppsh41 5% |
| Одиночки | опытный | stalker_experienced / experienced_primary | 33 | rifle 28, smg 28, sniper 22, shotgun 22 | ОВД 60, дробь 22, 9x19 13, НАТО 5 | 5.2 | 0.0 | 6.1 | 23995 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_svd_m1 7%, wpn_ak74u 7% |
| Одиночки | профи | stalker_professional / stalker_professional_primary | 29 | rifle 46, shotgun 21, sniper 18, smg 15 | ОВД 65, дробь 20, 9x19 9, НАТО 5 | 6.9 | 0.0 | 7.7 | 29375 | wpn_ak74u 9%, wpn_ak74m 9%, wpn_ak74 9%, wpn_pp2000 7%, wpn_svd_m1 7% |
| Одиночки | ветеран | stalker_veteran / veteran_primary | 28 | rifle 44, smg 22, sniper 19, shotgun 14 | ОВД 75, дробь 12, 9x19 8, НАТО 5 | 6.5 | 0.0 | 7.1 | 30342 | wpn_ak74u 9%, wpn_ak74m 9%, wpn_ak74 9%, wpn_kiparis 8%, wpn_vityaz 8% |
| Одиночки | эксперт | stalker_expert / stalker_expert_primary | 33 | rifle 66, smg 16, sniper 12, shotgun 6 | ОВД 86, 9x19 6, дробь 4, НАТО 4 | 7.6 | 0.4 | 7.7 | 32901 | wpn_ak74u 7%, wpn_ak74m 7%, wpn_ak74 7%, wpn_kiparis 6%, wpn_vityaz 6% |
| Одиночки | мастер | stalker_master / master_primary | 39 | rifle 64, sniper 21, shotgun 11, smg 5 | ОВД 83, НАТО 12, дробь 4, прочее:pkm_100 2 | 8.3 | 0.6 | 8.1 | 48696 | wpn_svds 6%, wpn_ump45_custom 5%, wpn_akms_alt 5%, wpn_rpk74_16 5%, wpn_ak12_m1 5% |
| Одиночки | легенда | stalker_legend / master_primary | 39 | rifle 64, sniper 21, shotgun 11, smg 5 | ОВД 83, НАТО 12, дробь 4, прочее:pkm_100 2 | 8.3 | 0.6 | 8.1 | 48696 | wpn_svds 6%, wpn_ump45_custom 5%, wpn_akms_alt 5%, wpn_rpk74_16 5%, wpn_ak12_m1 5% |
| Бандиты | новичок | bandit_novice / bandit_novice_primary | 26 | smg 48, shotgun 24, pistol 23, sniper 5 | ОВД 45, дробь 24, 9x19 21, НАТО 10 | 0.1 | 0.0 | 0.0 | 15098 | wpn_kiparis 11%, wpn_vz61 11%, wpn_thompson_m1a1 8%, wpn_ppsh41 7%, wpn_vityaz 6% |
| Бандиты | стажёр | bandit_trainee / bandit_novice_primary | 26 | smg 48, shotgun 24, pistol 23, sniper 5 | ОВД 45, дробь 24, 9x19 21, НАТО 10 | 0.1 | 0.0 | 0.0 | 15098 | wpn_kiparis 11%, wpn_vz61 11%, wpn_thompson_m1a1 8%, wpn_ppsh41 7%, wpn_vityaz 6% |
| Бандиты | опытный | bandit_experienced / bandit_experienced_primary | 24 | smg 46, sniper 28, shotgun 22, pistol 3, rifle 2 | ОВД 56, дробь 22, 9x19 17, НАТО 5 | 0.0 | 0.0 | 0.1 | 18291 | wpn_sks_b 12%, wpn_ppsh41 11%, wpn_kiparis 11%, wpn_vz61 11%, wpn_mosin 9% |
| Бандиты | профи | bandit_professional / bandit_experienced_primary | 24 | smg 46, sniper 28, shotgun 22, pistol 3, rifle 2 | ОВД 56, дробь 22, 9x19 17, НАТО 5 | 0.0 | 0.0 | 0.1 | 18291 | wpn_sks_b 12%, wpn_ppsh41 11%, wpn_kiparis 11%, wpn_vz61 11%, wpn_mosin 9% |
| Бандиты | ветеран | bandit_veteran / bandit_veteran_primary | 34 | smg 35, rifle 27, sniper 23, shotgun 16 | ОВД 64, дробь 16, 9x19 15, НАТО 6 | 1.6 | 0.0 | 2.1 | 23246 | wpn_sks_b 9%, wpn_ak74u 9%, wpn_kiparis 8%, wpn_vz61 8%, wpn_vityaz 6% |
| Бандиты | эксперт | bandit_expert / bandit_veteran_primary | 34 | smg 35, rifle 27, sniper 23, shotgun 16 | ОВД 64, дробь 16, 9x19 15, НАТО 6 | 1.6 | 0.0 | 2.1 | 23246 | wpn_sks_b 9%, wpn_ak74u 9%, wpn_kiparis 8%, wpn_vz61 8%, wpn_vityaz 6% |
| Бандиты | мастер | bandit_master / bandit_master_primary | 30 | rifle 62, sniper 19, shotgun 14, smg 4 | ОВД 77, НАТО 12, дробь 10 | 9.9 | 0.9 | 8.3 | 40989 | wpn_rpk 11%, wpn_vintorez_n1 7%, wpn_svd_m1 7%, wpn_9a91 6%, wpn_mp155 5% |
| Бандиты | легенда | bandit_legend / bandit_master_primary | 30 | rifle 62, sniper 19, shotgun 14, smg 4 | ОВД 77, НАТО 12, дробь 10 | 9.9 | 0.9 | 8.3 | 40989 | wpn_rpk 11%, wpn_vintorez_n1 7%, wpn_svd_m1 7%, wpn_9a91 6%, wpn_mp155 5% |
| Чистое небо | новичок | csky_novice / csky_novice_primary | 35 | pistol 37, shotgun 22, smg 21, sniper 19 | НАТО 47, 9x19 26, дробь 22, ОВД 4 | 0.0 | 0.0 | 0.0 | 20320 | wpn_k98 14%, wpn_mp5 7%, wpn_ithacam37_stakeout_20x70 7%, wpn_fn57 5%, wpn_thompson_m1a1 5% |
| Чистое небо | стажёр | csky_trainee / novice_primary | 34 | smg 31, shotgun 27, pistol 21, sniper 19, rifle 1 | ОВД 50, дробь 27, 9x19 19, НАТО 3 | 2.2 | 0.0 | 3.2 | 17595 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 6%, wpn_mosin 6%, wpn_ppsh41 5% |
| Чистое небо | опытный | csky_experienced / csky_experienced_primary | 36 | rifle 42, smg 26, shotgun 17, sniper 15 | НАТО 69, дробь 17, 9x19 13, ОВД 1 | 0.8 | 0.0 | 0.1 | 33654 | wpn_p90_gs 8%, wpn_k98 8%, wpn_xm4 8%, wpn_aug 8%, wpn_mp5 6% |
| Чистое небо | профи | csky_professional / csky_experienced_primary | 36 | rifle 42, smg 26, shotgun 17, sniper 15 | НАТО 69, дробь 17, 9x19 13, ОВД 1 | 0.8 | 0.0 | 0.1 | 33654 | wpn_p90_gs 8%, wpn_k98 8%, wpn_xm4 8%, wpn_aug 8%, wpn_mp5 6% |
| Чистое небо | ветеран | csky_veteran / csky_veteran_primary | 40 | rifle 42, smg 24, sniper 20, shotgun 14 | НАТО 71, дробь 14, 9x19 13, ОВД 2 | 0.6 | 0.0 | 0.3 | 37741 | wpn_p90_gs 8%, wpn_k98_mod 6%, wpn_sig550 6%, wpn_mp9 5%, wpn_xm4 5% |
| Чистое небо | эксперт | csky_expert / csky_veteran_primary | 40 | rifle 42, smg 24, sniper 20, shotgun 14 | НАТО 71, дробь 14, 9x19 13, ОВД 2 | 0.6 | 0.0 | 0.3 | 37741 | wpn_p90_gs 8%, wpn_k98_mod 6%, wpn_sig550 6%, wpn_mp9 5%, wpn_xm4 5% |
| Чистое небо | мастер | csky_master / csky_master_primary | 42 | rifle 57, smg 21, shotgun 11, sniper 11 | НАТО 77, дробь 10, ОВД 7, 9x19 6 | 2.8 | 0.0 | 1.8 | 48019 | wpn_ump45_custom 8%, wpn_mp5sd 6%, wpn_sig550 6%, wpn_ak5c_bas 6%, wpn_m4_tac 6% |
| Чистое небо | легенда | csky_legend / csky_master_primary | 42 | rifle 57, smg 21, shotgun 11, sniper 11 | НАТО 77, дробь 10, ОВД 7, 9x19 6 | 2.8 | 0.0 | 1.8 | 48019 | wpn_ump45_custom 8%, wpn_mp5sd 6%, wpn_sig550 6%, wpn_ak5c_bas 6%, wpn_m4_tac 6% |
| Военные | новичок | army_novice / army_novice_primary | 25 | smg 42, shotgun 22, pistol 15, sniper 15, rifle 7 | ОВД 54, дробь 21, 9x19 20, НАТО 5 | 0.5 | 0.0 | 0.6 | 21130 | wpn_vityaz 10%, wpn_bizon 8%, wpn_kiparis 8%, wpn_vz61 8%, wpn_protecta 7% |
| Военные | стажёр | army_trainee / army_novice_primary | 25 | smg 42, shotgun 22, pistol 15, sniper 15, rifle 7 | ОВД 54, дробь 21, 9x19 20, НАТО 5 | 0.5 | 0.0 | 0.6 | 21130 | wpn_vityaz 10%, wpn_bizon 8%, wpn_kiparis 8%, wpn_vz61 8%, wpn_protecta 7% |
| Военные | опытный | army_experienced / army_experienced_primary | 38 | rifle 53, smg 23, shotgun 19, sniper 5 | ОВД 69, дробь 15, 9x19 10, НАТО 6 | 6.7 | 0.5 | 4.0 | 33874 | wpn_rpk 5%, wpn_vintorez_n1 5%, wpn_ak74m 5%, wpn_ak101 5%, wpn_pp2000 5% |
| Военные | профи | army_professional / army_experienced_primary | 38 | rifle 53, smg 23, shotgun 19, sniper 5 | ОВД 69, дробь 15, 9x19 10, НАТО 6 | 6.7 | 0.5 | 4.0 | 33874 | wpn_rpk 5%, wpn_vintorez_n1 5%, wpn_ak74m 5%, wpn_ak101 5%, wpn_pp2000 5% |
| Военные | ветеран | army_veteran / army_veteran_primary | 45 | rifle 63, sniper 16, shotgun 15, smg 7 | ОВД 77, дробь 11, НАТО 9, 9x19 2, прочее:pkm_100 1 | 21.0 | 0.5 | 4.2 | 41914 | wpn_svd_m1 6%, wpn_rpk 6%, wpn_val 6%, wpn_ak74m 6%, wpn_ak101 5% |
| Военные | эксперт | army_expert / army_veteran_primary | 45 | rifle 63, sniper 16, shotgun 15, smg 7 | ОВД 77, дробь 11, НАТО 9, 9x19 2, прочее:pkm_100 1 | 21.0 | 0.5 | 4.2 | 41914 | wpn_svd_m1 6%, wpn_rpk 6%, wpn_val 6%, wpn_ak74m 6%, wpn_ak101 5% |
| Военные | мастер | army_master / army_master_primary | 33 | rifle 74, sniper 14, shotgun 12 | ОВД 87, дробь 7, прочее:pkm_100 5 | 35.5 | 0.3 | 4.0 | 48176 | wpn_rpk 6%, wpn_val 6%, wpn_ak12_m1 6%, wpn_pkp_siber 5%, wpn_ks23 4% |
| Военные | легенда | army_legend / army_master_primary | 33 | rifle 74, sniper 14, shotgun 12 | ОВД 87, дробь 7, прочее:pkm_100 5 | 35.5 | 0.3 | 4.0 | 48176 | wpn_rpk 6%, wpn_val 6%, wpn_ak12_m1 6%, wpn_pkp_siber 5%, wpn_ks23 4% |
| Долг | новичок | dolg_novice / duty_novice_primary | 32 | smg 40, shotgun 23, sniper 22, pistol 12, rifle 4 | ОВД 51, дробь 22, 9x19 22, НАТО 5 | 0.9 | 0.0 | 1.5 | 20662 | wpn_sks_b 9%, wpn_vityaz 8%, wpn_ppsh41 8%, wpn_vz61 7%, wpn_pp2000 7% |
| Долг | стажёр | dolg_trainee / duty_novice_primary | 32 | smg 40, shotgun 23, sniper 22, pistol 12, rifle 4 | ОВД 51, дробь 22, 9x19 22, НАТО 5 | 0.9 | 0.0 | 1.5 | 20662 | wpn_sks_b 9%, wpn_vityaz 8%, wpn_ppsh41 8%, wpn_vz61 7%, wpn_pp2000 7% |
| Долг | опытный | dolg_experienced / duty_experienced_primary | 42 | rifle 50, smg 19, sniper 16, shotgun 15 | ОВД 70, дробь 12, 9x19 10, НАТО 7 | 6.0 | 0.4 | 3.7 | 32356 | wpn_rpk 6%, wpn_vintorez_n1 6%, wpn_ak74m 6%, wpn_ak101 6%, wpn_vityaz 5% |
| Долг | профи | dolg_professional / duty_experienced_primary | 42 | rifle 50, smg 19, sniper 16, shotgun 15 | ОВД 70, дробь 12, 9x19 10, НАТО 7 | 6.0 | 0.4 | 3.7 | 32356 | wpn_rpk 6%, wpn_vintorez_n1 6%, wpn_ak74m 6%, wpn_ak101 6%, wpn_vityaz 5% |
| Долг | ветеран | dolg_veteran / duty_veteran_primary | 48 | rifle 58, smg 14, shotgun 14, sniper 14 | ОВД 75, дробь 10, 9x19 8, НАТО 6, прочее:pkm_100 1 | 19.0 | 0.3 | 5.3 | 39649 | wpn_rpk 5%, wpn_val 5%, wpn_ak74m 5%, wpn_vityaz 4%, wpn_svd_m1 4% |
| Долг | эксперт | dolg_expert / duty_veteran_primary | 48 | rifle 58, smg 14, shotgun 14, sniper 14 | ОВД 75, дробь 10, 9x19 8, НАТО 6, прочее:pkm_100 1 | 19.0 | 0.3 | 5.3 | 39649 | wpn_rpk 5%, wpn_val 5%, wpn_ak74m 5%, wpn_vityaz 4%, wpn_svd_m1 4% |
| Долг | мастер | dolg_master / duty_master_primary | 36 | rifle 73, shotgun 15, sniper 12 | ОВД 88, дробь 7, прочее:pkm_100 5 | 32.6 | 0.3 | 3.6 | 47939 | wpn_rpd 7%, wpn_rpk 6%, wpn_ak103 6%, wpn_val 6%, wpn_ak12_m1 6% |
| Долг | легенда | dolg_legend / duty_master_primary | 36 | rifle 73, shotgun 15, sniper 12 | ОВД 88, дробь 7, прочее:pkm_100 5 | 32.6 | 0.3 | 3.6 | 47939 | wpn_rpd 7%, wpn_rpk 6%, wpn_ak103 6%, wpn_val 6%, wpn_ak12_m1 6% |
| Свобода | новичок | freedom_novice / freedom_novice_primary | 18 | smg 48, shotgun 28, sniper 23, rifle 1 | НАТО 42, 9x19 29, дробь 28, ОВД 1 | 0.0 | 0.0 | 0.1 | 26263 | wpn_mp5 15%, wpn_k98 15%, wpn_mp9 11%, wpn_ithacam37_trench 8%, wpn_winchester1873 8% |
| Свобода | стажёр | freedom_trainee / freedom_novice_primary | 18 | smg 48, shotgun 28, sniper 23, rifle 1 | НАТО 42, 9x19 29, дробь 28, ОВД 1 | 0.0 | 0.0 | 0.1 | 26263 | wpn_mp5 15%, wpn_k98 15%, wpn_mp9 11%, wpn_ithacam37_trench 8%, wpn_winchester1873 8% |
| Свобода | опытный | freedom_experienced / freedom_experienced_primary | 36 | rifle 50, smg 26, sniper 15, shotgun 9 | НАТО 76, 9x19 12, дробь 9, ОВД 2 | 0.6 | 0.0 | 0.6 | 36894 | wpn_xm4 8%, wpn_ak5c_bas 8%, wpn_m4a1_siber 5%, wpn_fal_aus 5%, wpn_p90_gs 5% |
| Свобода | профи | freedom_professional / freedom_experienced_primary | 36 | rifle 50, smg 26, sniper 15, shotgun 9 | НАТО 76, 9x19 12, дробь 9, ОВД 2 | 0.6 | 0.0 | 0.6 | 36894 | wpn_xm4 8%, wpn_ak5c_bas 8%, wpn_m4a1_siber 5%, wpn_fal_aus 5%, wpn_p90_gs 5% |
| Свобода | ветеран | freedom_veteran / freedom_veteran_primary | 41 | rifle 56, smg 19, shotgun 16, sniper 10 | НАТО 72, дробь 16, 9x19 11, ОВД 2 | 6.4 | 1.2 | 8.8 | 40804 | wpn_ak5c_bas 7%, wpn_m4a1_siber 6%, wpn_sig550 6%, wpn_g36ka4_rwap 5%, wpn_g36v_rwap 5% |
| Свобода | эксперт | freedom_expert / freedom_veteran_primary | 41 | rifle 56, smg 19, shotgun 16, sniper 10 | НАТО 72, дробь 16, 9x19 11, ОВД 2 | 6.4 | 1.2 | 8.8 | 40804 | wpn_ak5c_bas 7%, wpn_m4a1_siber 6%, wpn_sig550 6%, wpn_g36ka4_rwap 5%, wpn_g36v_rwap 5% |
| Свобода | мастер | freedom_master / freedom_master_primary | 33 | rifle 69, sniper 18, shotgun 7, smg 6 | НАТО 91, дробь 7, ОВД 2 | 6.7 | 1.7 | 12.0 | 55251 | wpn_ak5c_bas 8%, wpn_ace52 8%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4a1_siber 5% |
| Свобода | легенда | freedom_legend / freedom_master_primary | 33 | rifle 69, sniper 18, shotgun 7, smg 6 | НАТО 91, дробь 7, ОВД 2 | 6.7 | 1.7 | 12.0 | 55251 | wpn_ak5c_bas 8%, wpn_ace52 8%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4a1_siber 5% |
| Наёмники | новичок | killer_novice / killer_primary | 24 | smg 51, shotgun 44, sniper 4, rifle 1 | дробь 44, 9x19 29, НАТО 25, ОВД 1 | 0.4 | 0.0 | 0.5 | 26705 | wpn_mp5 17%, wpn_p90_gs 15%, wpn_mossberg590_rail 13%, wpn_ithacam37_trench 11%, wpn_mp9 7% |
| Наёмники | стажёр | killer_trainee / killer_primary | 24 | smg 51, shotgun 44, sniper 4, rifle 1 | дробь 44, 9x19 29, НАТО 25, ОВД 1 | 0.4 | 0.0 | 0.5 | 26705 | wpn_mp5 17%, wpn_p90_gs 15%, wpn_mossberg590_rail 13%, wpn_ithacam37_trench 11%, wpn_mp9 7% |
| Наёмники | опытный | killer_experienced / killer_veteran_primary | 43 | rifle 59, smg 15, shotgun 14, sniper 12 | НАТО 76, дробь 14, 9x19 7, ОВД 3 | 6.0 | 1.3 | 8.5 | 40799 | wpn_l85_m2 7%, wpn_m4a1_siber 7%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_tac 5% |
| Наёмники | профи | killer_professional / killer_veteran_primary | 43 | rifle 59, smg 15, shotgun 14, sniper 12 | НАТО 76, дробь 14, 9x19 7, ОВД 3 | 6.0 | 1.3 | 8.5 | 40799 | wpn_l85_m2 7%, wpn_m4a1_siber 7%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_tac 5% |
| Наёмники | ветеран | killer_veteran / killer_veteran_primary | 43 | rifle 59, smg 15, shotgun 14, sniper 12 | НАТО 76, дробь 14, 9x19 7, ОВД 3 | 6.0 | 1.3 | 8.5 | 40799 | wpn_l85_m2 7%, wpn_m4a1_siber 7%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_tac 5% |
| Наёмники | эксперт | killer_expert / killer_veteran_primary | 43 | rifle 59, smg 15, shotgun 14, sniper 12 | НАТО 76, дробь 14, 9x19 7, ОВД 3 | 6.0 | 1.3 | 8.5 | 40799 | wpn_l85_m2 7%, wpn_m4a1_siber 7%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_tac 5% |
| Наёмники | мастер | killer_master / killer_master_primary | 32 | rifle 70, sniper 17, shotgun 7, smg 6 | НАТО 90, дробь 7, ОВД 2 | 6.5 | 1.7 | 14.3 | 57803 | wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_ru556 6%, wpn_m249 6%, wpn_m4a1_siber 5% |
| Наёмники | легенда | killer_legend / killer_master_primary | 32 | rifle 70, sniper 17, shotgun 7, smg 6 | НАТО 90, дробь 7, ОВД 2 | 6.5 | 1.7 | 14.3 | 57803 | wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_ru556 6%, wpn_m249 6%, wpn_m4a1_siber 5% |
| Экологи | новичок | ecolog_novice / ecolog_stalker_primary | 30 | rifle 32, smg 29, sniper 22, shotgun 17 | ОВД 64, дробь 17, 9x19 14, НАТО 6 | 5.6 | 0.0 | 6.4 | 23874 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_svd_m1 7%, wpn_ak74u 7% |
| Экологи | стажёр | ecolog_trainee / ecolog_stalker_primary | 30 | rifle 32, smg 29, sniper 22, shotgun 17 | ОВД 64, дробь 17, 9x19 14, НАТО 6 | 5.6 | 0.0 | 6.4 | 23874 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_svd_m1 7%, wpn_ak74u 7% |
| Экологи | опытный | ecolog_experienced / ecolog_experienced_primary | 30 | rifle 32, smg 29, sniper 22, shotgun 17 | ОВД 64, дробь 17, 9x19 14, НАТО 6 | 5.6 | 0.0 | 6.4 | 23874 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_svd_m1 7%, wpn_ak74u 7% |
| Экологи | профи | ecolog_professional / ecolog_experienced_primary | 30 | rifle 32, smg 29, sniper 22, shotgun 17 | ОВД 64, дробь 17, 9x19 14, НАТО 6 | 5.6 | 0.0 | 6.4 | 23874 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_svd_m1 7%, wpn_ak74u 7% |
| Экологи | ветеран | ecolog_veteran / ecolog_merc_primary | 36 | rifle 56, smg 20, sniper 12, shotgun 12 | НАТО 77, дробь 12, 9x19 10, ОВД 1 | 6.1 | 1.3 | 8.6 | 39507 | wpn_l85_m2 7%, wpn_m4a1_siber 7%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_tac 5% |
| Экологи | эксперт | ecolog_expert / ecolog_merc_primary | 36 | rifle 56, smg 20, sniper 12, shotgun 12 | НАТО 77, дробь 12, 9x19 10, ОВД 1 | 6.1 | 1.3 | 8.6 | 39507 | wpn_l85_m2 7%, wpn_m4a1_siber 7%, wpn_g36ka4_rwap 6%, wpn_g36v_rwap 6%, wpn_m4_tac 5% |
| Экологи | мастер | ecolog_master / ecolog_master_primary | 71 | rifle 65, sniper 16, smg 10, shotgun 8 | НАТО 53, ОВД 38, дробь 5, 9x19 3, прочее:pkm_100 1 | 7.5 | 1.2 | 11.3 | 51308 | wpn_mp5sd 3%, wpn_g36ka4_rwap 3%, wpn_g36v_rwap 3%, wpn_m4_ru556 3%, wpn_m249 3% |
| Экологи | легенда | ecolog_legend / ecolog_master_primary | 71 | rifle 65, sniper 16, smg 10, shotgun 8 | НАТО 53, ОВД 38, дробь 5, 9x19 3, прочее:pkm_100 1 | 7.5 | 1.2 | 11.3 | 51308 | wpn_mp5sd 3%, wpn_g36ka4_rwap 3%, wpn_g36v_rwap 3%, wpn_m4_ru556 3%, wpn_m249 3% |
| Монолит | новичок | monolith_novice / monolith_novice_primary | 49 | rifle 58, smg 26, sniper 12, shotgun 4 | ОВД 43, НАТО 37, 9x19 15, дробь 4 | 3.9 | 0.3 | 3.6 | 38556 | wpn_svd_m1 5%, wpn_akms_alt 5%, wpn_pp2000 4%, wpn_p90_gs 4%, wpn_sig550 4% |
| Монолит | стажёр | monolith_trainee / monolith_novice_primary | 49 | rifle 58, smg 26, sniper 12, shotgun 4 | ОВД 43, НАТО 37, 9x19 15, дробь 4 | 3.9 | 0.3 | 3.6 | 38556 | wpn_svd_m1 5%, wpn_akms_alt 5%, wpn_pp2000 4%, wpn_p90_gs 4%, wpn_sig550 4% |
| Монолит | опытный | monolith_experienced / monolith_experienced_primary | 65 | rifle 69, smg 14, sniper 9, shotgun 8 | ОВД 50, НАТО 36, дробь 8, 9x19 5, прочее:pkm_100 1 | 4.8 | 0.5 | 5.1 | 41274 | wpn_m4a1_siber 4%, wpn_sig550 4%, wpn_ak74m 4%, wpn_ak105 4%, wpn_p90_gs 3% |
| Монолит | профи | monolith_professional / monolith_experienced_primary | 65 | rifle 69, smg 14, sniper 9, shotgun 8 | ОВД 50, НАТО 36, дробь 8, 9x19 5, прочее:pkm_100 1 | 4.8 | 0.5 | 5.1 | 41274 | wpn_m4a1_siber 4%, wpn_sig550 4%, wpn_ak74m 4%, wpn_ak105 4%, wpn_p90_gs 3% |
| Монолит | ветеран | monolith_veteran / monolith_veteran_primary | 65 | rifle 69, smg 14, sniper 9, shotgun 8 | ОВД 51, НАТО 35, дробь 7, 9x19 5, прочее:pkm_100 1 | 5.0 | 0.5 | 4.9 | 42284 | wpn_m4a1_siber 4%, wpn_sig550 4%, wpn_p90_gs 3%, wpn_svd_m1 3%, wpn_groza 3% |
| Монолит | эксперт | monolith_expert / monolith_veteran_primary | 65 | rifle 69, smg 14, sniper 9, shotgun 8 | ОВД 51, НАТО 35, дробь 7, 9x19 5, прочее:pkm_100 1 | 5.0 | 0.5 | 4.9 | 42284 | wpn_m4a1_siber 4%, wpn_sig550 4%, wpn_p90_gs 3%, wpn_svd_m1 3%, wpn_groza 3% |
| Монолит | мастер | monolith_master / monolith_master_primary | 62 | rifle 81, sniper 11, shotgun 7 | ОВД 56, НАТО 36, дробь 5, прочее:pkm_100 2 | 5.9 | 0.6 | 6.2 | 47336 | wpn_val 4%, wpn_m4a1_siber 4%, wpn_sig550 4%, wpn_svd_m1 3%, wpn_ak5c_bas 3% |
| Монолит | легенда | monolith_legend / monolith_legend_primary | 69 | rifle 74, sniper 20, shotgun 5, smg 1 | ОВД 48, НАТО 44, дробь 5, прочее:pkm_100 3, прочее:gauss 0 | 5.6 | 0.7 | 6.5 | 58403 | wpn_rpk74_16 4%, wpn_ak12_m1 4%, wpn_svd_m1 3%, wpn_l96a1m 3%, wpn_m98b 3% |
| Ренегаты | новичок | renegade_novice / renegade_novice_primary | 27 | smg 41, sniper 38, shotgun 18, rifle 3 | ОВД 52, дробь 18, 9x19 17, НАТО 13 | 5.5 | 0.0 | 7.7 | 23992 | wpn_mosin 9%, wpn_ppsh41 7%, wpn_kiparis 7%, wpn_vz61 7%, wpn_vityaz 7% |
| Ренегаты | стажёр | renegade_trainee / renegade_novice_primary | 27 | smg 41, sniper 38, shotgun 18, rifle 3 | ОВД 52, дробь 18, 9x19 17, НАТО 13 | 5.5 | 0.0 | 7.7 | 23992 | wpn_mosin 9%, wpn_ppsh41 7%, wpn_kiparis 7%, wpn_vz61 7%, wpn_vityaz 7% |
| Ренегаты | опытный | renegade_experienced / renegade_experienced_primary | 43 | rifle 33, sniper 29, smg 25, shotgun 11, pistol 2 | ОВД 50, НАТО 27, 9x19 12, дробь 11 | 6.4 | 0.0 | 7.5 | 32415 | wpn_vintorez_n1 5%, wpn_k98 5%, wpn_mosin 5%, wpn_ppsh41 4%, wpn_kiparis 4% |
| Ренегаты | профи | renegade_professional / renegade_experienced_primary | 43 | rifle 33, sniper 29, smg 25, shotgun 11, pistol 2 | ОВД 50, НАТО 27, 9x19 12, дробь 11 | 6.4 | 0.0 | 7.5 | 32415 | wpn_vintorez_n1 5%, wpn_k98 5%, wpn_mosin 5%, wpn_ppsh41 4%, wpn_kiparis 4% |
| Ренегаты | ветеран | renegade_veteran / renegade_veteran_primary | 39 | rifle 39, sniper 30, smg 20, shotgun 12 | ОВД 46, НАТО 31, дробь 12, 9x19 11 | 7.5 | 0.1 | 8.9 | 36072 | wpn_vintorez_n1 6%, wpn_k98 5%, wpn_mosin 5%, wpn_kiparis 4%, wpn_vz61 4% |
| Ренегаты | эксперт | renegade_expert / renegade_veteran_primary | 39 | rifle 39, sniper 30, smg 20, shotgun 12 | ОВД 46, НАТО 31, дробь 12, 9x19 11 | 7.5 | 0.1 | 8.9 | 36072 | wpn_vintorez_n1 6%, wpn_k98 5%, wpn_mosin 5%, wpn_kiparis 4%, wpn_vz61 4% |
| Ренегаты | мастер | renegade_master / renegade_master_primary | 31 | rifle 65, sniper 26, shotgun 10 | ОВД 61, НАТО 28, дробь 10, прочее:pkm_100 1 | 8.0 | 0.2 | 7.9 | 47589 | wpn_rpd 8%, wpn_brn180 7%, wpn_vintorez_n1 7%, wpn_k98 6%, wpn_ak74u_tac 5% |
| Ренегаты | легенда | renegade_legend / renegade_master_primary | 31 | rifle 65, sniper 26, shotgun 10 | ОВД 61, НАТО 28, дробь 10, прочее:pkm_100 1 | 8.0 | 0.2 | 7.9 | 47589 | wpn_rpd 8%, wpn_brn180 7%, wpn_vintorez_n1 7%, wpn_k98 6%, wpn_ak74u_tac 5% |
| Грех | новичок | greh_novice / greh_novice_primary | 16 | rifle 69, sniper 20, shotgun 11 | ОВД 94, дробь 6 | 7.9 | 0.6 | 6.5 | 40536 | wpn_svd_m1 11%, wpn_val 10%, wpn_rpd 10%, wpn_akms_alt 8%, wpn_rpk 8% |
| Грех | стажёр | greh_trainee / greh_trainee_primary | 24 | rifle 72, shotgun 15, sniper 11, smg 2 | ОВД 92, дробь 4, прочее:pkm_100 4 | 6.9 | 0.4 | 5.9 | 40005 | wpn_ak103 8%, wpn_val 7%, wpn_rpd 7%, wpn_ash12 7%, wpn_akms_alt 6% |
| Грех | опытный | greh_experienced / greh_experienced_primary | 25 | rifle 73, shotgun 14, sniper 12, smg 2 | ОВД 85, прочее:pkm_100 11, дробь 3 | 6.8 | 0.4 | 6.2 | 41286 | wpn_ak103 7%, wpn_rpd 7%, wpn_pkp_siber 7%, wpn_val 6%, wpn_ash12 6% |
| Грех | профи | greh_professional / greh_professional_primary | 26 | rifle 72, shotgun 14, sniper 12, smg 2 | ОВД 86, прочее:pkm_100 11, дробь 3 | 6.8 | 0.4 | 6.2 | 41578 | wpn_ak103 7%, wpn_rpd 7%, wpn_pkp_siber 7%, wpn_val 6%, wpn_ash12 6% |
| Грех | ветеран | greh_veteran / greh_veteran_primary | 27 | rifle 73, shotgun 14, sniper 12, smg 2 | ОВД 86, прочее:pkm_100 11, дробь 3 | 6.8 | 0.4 | 6.1 | 41528 | wpn_ak103 7%, wpn_rpd 7%, wpn_pkp_siber 7%, wpn_val 6%, wpn_ash12 6% |
| Грех | эксперт | greh_expert / greh_veteran_primary | 27 | rifle 73, shotgun 14, sniper 12, smg 2 | ОВД 86, прочее:pkm_100 11, дробь 3 | 6.8 | 0.4 | 6.1 | 41528 | wpn_ak103 7%, wpn_rpd 7%, wpn_pkp_siber 7%, wpn_val 6%, wpn_ash12 6% |
| Грех | мастер | greh_master / greh_master_primary | 30 | rifle 70, sniper 14, shotgun 14, smg 2 | ОВД 82, прочее:pkm_100 10, НАТО 4, дробь 3 | 6.6 | 0.4 | 6.0 | 43239 | wpn_ak103 6%, wpn_rpd 6%, wpn_pkp_siber 6%, wpn_val 6%, wpn_ash12 6% |
| Грех | легенда | greh_legend / greh_legend_primary | 36 | rifle 69, shotgun 17, sniper 13, smg 1 | ОВД 81, прочее:pkm_100 9, дробь 6, НАТО 4 | 6.6 | 0.4 | 6.9 | 50794 | wpn_ak103 6%, wpn_rpd 6%, wpn_pkp_siber 6%, wpn_val 5%, wpn_ash12 5% |
| ИИГ | новичок | isg_novice / isg_primary | 28 | rifle 69, smg 16, shotgun 8, sniper 7 | НАТО 71, ОВД 16, дробь 8, 9x19 5 | 8.9 | 1.0 | 8.5 | 51810 | wpn_m249 9%, wpn_fal_sa58_osw 9%, wpn_ace52 9%, wpn_scar_siber 7%, wpn_benelli_m1014 6% |
| ИИГ | стажёр | isg_trainee / isg_primary | 28 | rifle 69, smg 16, shotgun 8, sniper 7 | НАТО 71, ОВД 16, дробь 8, 9x19 5 | 8.9 | 1.0 | 8.5 | 51810 | wpn_m249 9%, wpn_fal_sa58_osw 9%, wpn_ace52 9%, wpn_scar_siber 7%, wpn_benelli_m1014 6% |
| ИИГ | опытный | isg_experienced / isg_primary | 28 | rifle 69, smg 16, shotgun 8, sniper 7 | НАТО 71, ОВД 16, дробь 8, 9x19 5 | 8.9 | 1.0 | 8.5 | 51810 | wpn_m249 9%, wpn_fal_sa58_osw 9%, wpn_ace52 9%, wpn_scar_siber 7%, wpn_benelli_m1014 6% |
| ИИГ | профи | isg_professional / isg_primary | 28 | rifle 69, smg 16, shotgun 8, sniper 7 | НАТО 71, ОВД 16, дробь 8, 9x19 5 | 8.9 | 1.0 | 8.5 | 51810 | wpn_m249 9%, wpn_fal_sa58_osw 9%, wpn_ace52 9%, wpn_scar_siber 7%, wpn_benelli_m1014 6% |
| ИИГ | ветеран | isg_veteran / isg_veteran_primary | 36 | rifle 70, smg 13, sniper 10, shotgun 7 | НАТО 67, ОВД 22, дробь 7, 9x19 4 | 9.7 | 0.9 | 8.8 | 58489 | wpn_m249 7%, wpn_fal_sa58_osw 7%, wpn_ace52 7%, wpn_scar_siber 6%, wpn_benelli_m1014 5% |
| ИИГ | эксперт | isg_expert / isg_veteran_primary | 36 | rifle 70, smg 13, sniper 10, shotgun 7 | НАТО 67, ОВД 22, дробь 7, 9x19 4 | 9.7 | 0.9 | 8.8 | 58489 | wpn_m249 7%, wpn_fal_sa58_osw 7%, wpn_ace52 7%, wpn_scar_siber 6%, wpn_benelli_m1014 5% |
| ИИГ | мастер | isg_master / isg_master_primary | 34 | rifle 74, sniper 15, smg 7, shotgun 4 | НАТО 65, ОВД 29, дробь 4, прочее:gauss 2 | 11.0 | 0.8 | 10.1 | 74097 | wpn_fal_sa58_osw 9%, wpn_ace52 9%, wpn_rpk74_16_drum 4%, wpn_m98b 4%, wpn_ash12 4% |
| ИИГ | легенда | isg_legend / isg_master_primary | 34 | rifle 74, sniper 15, smg 7, shotgun 4 | НАТО 65, ОВД 29, дробь 4, прочее:gauss 2 | 11.0 | 0.8 | 10.1 | 74097 | wpn_fal_sa58_osw 9%, wpn_ace52 9%, wpn_rpk74_16_drum 4%, wpn_m98b 4%, wpn_ash12 4% |
| Зомбированные | новичок | zombied_novice / zombied_novice_primary | 30 | smg 30, shotgun 27, pistol 22, sniper 19, rifle 2 | ОВД 51, дробь 27, 9x19 18, НАТО 4 | 2.1 | 0.0 | 3.0 | 17052 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_mosin 7%, wpn_ppsh41 5% |
| Зомбированные | стажёр | zombied_trainee / zombied_novice_primary | 30 | smg 30, shotgun 27, pistol 22, sniper 19, rifle 2 | ОВД 51, дробь 27, 9x19 18, НАТО 4 | 2.1 | 0.0 | 3.0 | 17052 | wpn_kiparis 8%, wpn_vityaz 8%, wpn_sks_b 7%, wpn_mosin 7%, wpn_ppsh41 5% |
| Зомбированные | опытный | zombied_experienced / zombied_experienced_primary | 65 | smg 29, shotgun 27, sniper 21, rifle 21, pistol 2 | ОВД 31, НАТО 28, дробь 27, 9x19 15 | 3.5 | 0.0 | 2.6 | 26264 | wpn_k98 6%, wpn_kiparis 5%, wpn_vityaz 5%, wpn_mossberg590_rail 5%, wpn_remington870 5% |
| Зомбированные | профи | zombied_professional / zombied_experienced_primary | 65 | smg 29, shotgun 27, sniper 21, rifle 21, pistol 2 | ОВД 31, НАТО 28, дробь 27, 9x19 15 | 3.5 | 0.0 | 2.6 | 26264 | wpn_k98 6%, wpn_kiparis 5%, wpn_vityaz 5%, wpn_mossberg590_rail 5%, wpn_remington870 5% |
| Зомбированные | ветеран | zombied_veteran / zombied_veteran_primary | 65 | rifle 33, smg 23, shotgun 23, sniper 19, pistol 1 | НАТО 35, ОВД 30, дробь 23, 9x19 12 | 3.4 | 0.0 | 2.9 | 27705 | wpn_xm4 6%, wpn_ithacam37_trench 5%, wpn_winchester1873 4%, wpn_k98 4%, wpn_kiparis 4% |
| Зомбированные | эксперт | zombied_expert / zombied_veteran_primary | 65 | rifle 33, smg 23, shotgun 23, sniper 19, pistol 1 | НАТО 35, ОВД 30, дробь 23, 9x19 12 | 3.4 | 0.0 | 2.9 | 27705 | wpn_xm4 6%, wpn_ithacam37_trench 5%, wpn_winchester1873 4%, wpn_k98 4%, wpn_kiparis 4% |
| Зомбированные | мастер | zombied_master / zombied_master_primary | 56 | rifle 39, smg 27, sniper 21, shotgun 13 | НАТО 37, ОВД 35, 9x19 15, дробь 13 | 3.2 | 0.0 | 3.7 | 29906 | wpn_k98 6%, wpn_kiparis 5%, wpn_vityaz 5%, wpn_sks_b 4%, wpn_svd_m1 4% |
| Зомбированные | легенда | zombied_legend / zombied_master_primary | 56 | rifle 39, smg 27, sniper 21, shotgun 13 | НАТО 37, ОВД 35, 9x19 15, дробь 13 | 3.2 | 0.0 | 3.7 | 29906 | wpn_k98 6%, wpn_kiparis 5%, wpn_vityaz 5%, wpn_sks_b 4%, wpn_svd_m1 4% |

## 3. Патроны основного оружия по фракции и рангу

| Фракция | Ранг | Патроны, % (секции) |
|---|---|---|
| Одиночки | новичок | ammo_9x18_fmj 23, ammo_12x76_zhekan 19, ammo_9x19_fmj 19, ammo_7.62x54_7h1 10, ammo_20x70_buck 8, ammo_7.62x39_fmj 6, ammo_7.62x25_ps 5, ammo_9x21_sp10 3 |
| Одиночки | стажёр | ammo_9x18_fmj 23, ammo_12x76_zhekan 19, ammo_9x19_fmj 19, ammo_7.62x54_7h1 10, ammo_20x70_buck 8, ammo_7.62x39_fmj 6, ammo_7.62x25_ps 5, ammo_9x21_sp10 3 |
| Одиночки | опытный | ammo_5.45x39_fmj 23, ammo_12x76_zhekan 17, ammo_9x19_fmj 13, ammo_7.62x54_7h1 13, ammo_9x18_fmj 11, ammo_7.62x39_fmj 8, ammo_20x70_buck 5, ammo_7.62x25_ps 4 |
| Одиночки | профи | ammo_5.45x39_fmj 37, ammo_12x76_zhekan 18, ammo_7.62x54_7h1 15, ammo_9x19_fmj 9, ammo_9x18_fmj 5, ammo_7.62x39_fmj 4, ammo_357_hp_mag 3, ammo_5.56x45_fmj 3 |
| Одиночки | ветеран | ammo_5.45x39_fmj 35, ammo_7.62x54_7h1 14, ammo_12x76_zhekan 12, ammo_9x18_fmj 10, ammo_9x19_fmj 8, ammo_7.62x39_fmj 6, ammo_357_hp_mag 3, ammo_5.56x45_fmj 3 |
| Одиночки | эксперт | ammo_5.45x39_fmj 37, ammo_7.62x39_fmj 17, ammo_9x39_pab9 11, ammo_7.62x54_7h1 10, ammo_9x18_fmj 8, ammo_9x19_fmj 6, ammo_12x76_zhekan 4, ammo_357_hp_mag 2 |
| Одиночки | мастер | ammo_5.45x39_ap 27, ammo_7.62x39_ap 16, ammo_7.62x54_7h14 12, ammo_9x39_ap 11, ammo_12.7x55_ap 7, ammo_23x75_barrikada 7, ammo_338_federal 6, ammo_11.43x23_fmj 5 |
| Одиночки | легенда | ammo_5.45x39_ap 27, ammo_7.62x39_ap 16, ammo_7.62x54_7h14 12, ammo_9x39_ap 11, ammo_12.7x55_ap 7, ammo_23x75_barrikada 7, ammo_338_federal 6, ammo_11.43x23_fmj 5 |
| Бандиты | новичок | ammo_9x18_fmj 28, ammo_9x19_fmj 21, ammo_12x76_zhekan 18, ammo_7.62x25_p 11, ammo_11.43x23_fmj 9, ammo_20x70_buck 6, ammo_7.62x54_7h1 3, ammo_7.62x39_fmj 2 |
| Бандиты | стажёр | ammo_9x18_fmj 28, ammo_9x19_fmj 21, ammo_12x76_zhekan 18, ammo_7.62x25_p 11, ammo_11.43x23_fmj 9, ammo_20x70_buck 6, ammo_7.62x54_7h1 3, ammo_7.62x39_fmj 2 |
| Бандиты | опытный | ammo_9x18_fmj 17, ammo_9x19_fmj 17, ammo_7.62x39_fmj 17, ammo_12x76_zhekan 13, ammo_7.62x54_7h1 11, ammo_7.62x25_p 11, ammo_20x70_buck 9, ammo_11.43x23_fmj 5 |
| Бандиты | профи | ammo_9x18_fmj 17, ammo_9x19_fmj 17, ammo_7.62x39_fmj 17, ammo_12x76_zhekan 13, ammo_7.62x54_7h1 11, ammo_7.62x25_p 11, ammo_20x70_buck 9, ammo_11.43x23_fmj 5 |
| Бандиты | ветеран | ammo_7.62x39_fmj 17, ammo_5.45x39_fmj 17, ammo_9x19_fmj 15, ammo_9x18_fmj 14, ammo_12x76_zhekan 13, ammo_7.62x54_7h1 11, ammo_7.62x25_p 5, ammo_5.56x45_fmj 5 |
| Бандиты | эксперт | ammo_7.62x39_fmj 17, ammo_5.45x39_fmj 17, ammo_9x19_fmj 15, ammo_9x18_fmj 14, ammo_12x76_zhekan 13, ammo_7.62x54_7h1 11, ammo_7.62x25_p 5, ammo_5.56x45_fmj 5 |
| Бандиты | мастер | ammo_5.45x39_ap 24, ammo_7.62x39_ap 18, ammo_9x39_ap 15, ammo_7.62x54_7h14 13, ammo_12x76_dart 10, ammo_5.56x45_ss190 6, ammo_9x21_sp10 4, ammo_23x75_barrikada 4 |
| Бандиты | легенда | ammo_5.45x39_ap 24, ammo_7.62x39_ap 18, ammo_9x39_ap 15, ammo_7.62x54_7h14 13, ammo_12x76_dart 10, ammo_5.56x45_ss190 6, ammo_9x21_sp10 4, ammo_23x75_barrikada 4 |
| Чистое небо | новичок | ammo_9x19_fmj 26, ammo_11.43x23_fmj 19, ammo_12x76_zhekan 16, ammo_7.92x33_fmj 14, ammo_5.7x28_ss190 9, ammo_20x70_buck 7, ammo_9x18_fmj 4, ammo_7.62x51_fmj 3 |
| Чистое небо | стажёр | ammo_9x18_fmj 23, ammo_12x76_zhekan 19, ammo_9x19_fmj 19, ammo_7.62x54_7h1 10, ammo_20x70_buck 8, ammo_7.62x39_fmj 6, ammo_7.62x25_ps 5, ammo_9x21_sp10 3 |
| Чистое небо | опытный | ammo_5.56x45_fmj 37, ammo_12x76_zhekan 14, ammo_9x19_fmj 13, ammo_7.92x33_fmj 12, ammo_5.7x28_ss190 8, ammo_7.62x51_fmj 7, ammo_11.43x23_fmj 4, ammo_20x70_buck 2 |
| Чистое небо | профи | ammo_5.56x45_fmj 37, ammo_12x76_zhekan 14, ammo_9x19_fmj 13, ammo_7.92x33_fmj 12, ammo_5.7x28_ss190 8, ammo_7.62x51_fmj 7, ammo_11.43x23_fmj 4, ammo_20x70_buck 2 |
| Чистое небо | ветеран | ammo_5.56x45_fmj 36, ammo_7.62x51_fmj 14, ammo_9x19_fmj 13, ammo_12x76_zhekan 12, ammo_7.92x33_fmj 9, ammo_5.7x28_ss190 8, ammo_12x76_dart 2, ammo_11.43x23_fmj 2 |
| Чистое небо | эксперт | ammo_5.56x45_fmj 36, ammo_7.62x51_fmj 14, ammo_9x19_fmj 13, ammo_12x76_zhekan 12, ammo_7.92x33_fmj 9, ammo_5.7x28_ss190 8, ammo_12x76_dart 2, ammo_11.43x23_fmj 2 |
| Чистое небо | мастер | ammo_5.56x45_ap 39, ammo_7.62x51_ap 21, ammo_11.43x23_fmj 11, ammo_12x76_dart 9, ammo_9x19_ap 6, ammo_7.62x39_ap 4, ammo_9x18_ap 2, ammo_5.56x45_fmj 2 |
| Чистое небо | легенда | ammo_5.56x45_ap 39, ammo_7.62x51_ap 21, ammo_11.43x23_fmj 11, ammo_12x76_dart 9, ammo_9x19_ap 6, ammo_7.62x39_ap 4, ammo_9x18_ap 2, ammo_5.56x45_fmj 2 |
| Военные | новичок | ammo_9x18_fmj 25, ammo_9x19_fmj 20, ammo_12x76_zhekan 18, ammo_7.62x39_fmj 11, ammo_9x21_sp10 7, ammo_7.62x54_7h1 5, ammo_357_hp_mag 3, ammo_7.62x25_p 3 |
| Военные | стажёр | ammo_9x18_fmj 25, ammo_9x19_fmj 20, ammo_12x76_zhekan 18, ammo_7.62x39_fmj 11, ammo_9x21_sp10 7, ammo_7.62x54_7h1 5, ammo_357_hp_mag 3, ammo_7.62x25_p 3 |
| Военные | опытный | ammo_5.45x39_fmj 20, ammo_9x39_pab9 16, ammo_12x76_zhekan 13, ammo_7.62x39_fmj 10, ammo_9x19_fmj 10, ammo_9x21_sp10 7, ammo_5.56x45_fmj 6, ammo_9x18_fmj 5 |
| Военные | профи | ammo_5.45x39_fmj 20, ammo_9x39_pab9 16, ammo_12x76_zhekan 13, ammo_7.62x39_fmj 10, ammo_9x19_fmj 10, ammo_9x21_sp10 7, ammo_5.56x45_fmj 6, ammo_9x18_fmj 5 |
| Военные | ветеран | ammo_5.45x39_fmj 28, ammo_9x39_pab9 16, ammo_12x76_zhekan 10, ammo_7.62x39_fmj 10, ammo_7.62x54_7h1 9, ammo_12.7x55_fmj 6, ammo_5.56x45_fmj 6, ammo_9x21_sp10 5 |
| Военные | эксперт | ammo_5.45x39_fmj 28, ammo_9x39_pab9 16, ammo_12x76_zhekan 10, ammo_7.62x39_fmj 10, ammo_7.62x54_7h1 9, ammo_12.7x55_fmj 6, ammo_5.56x45_fmj 6, ammo_9x21_sp10 5 |
| Военные | мастер | ammo_5.45x39_ap 31, ammo_7.62x39_ap 21, ammo_9x39_ap 13, ammo_7.62x54_7h14 10, ammo_12.7x55_ap 8, ammo_12x76_dart 7, ammo_pkm_100 5, ammo_23x75_barrikada 5 |
| Военные | легенда | ammo_5.45x39_ap 31, ammo_7.62x39_ap 21, ammo_9x39_ap 13, ammo_7.62x54_7h14 10, ammo_12.7x55_ap 8, ammo_12x76_dart 7, ammo_pkm_100 5, ammo_23x75_barrikada 5 |
| Долг | новичок | ammo_9x19_fmj 22, ammo_12x76_zhekan 20, ammo_7.62x39_fmj 15, ammo_9x18_fmj 13, ammo_7.62x25_p 8, ammo_7.62x54_7h1 7, ammo_9x21_sp10 6, ammo_357_hp_mag 3 |
| Долг | стажёр | ammo_9x19_fmj 22, ammo_12x76_zhekan 20, ammo_7.62x39_fmj 15, ammo_9x18_fmj 13, ammo_7.62x25_p 8, ammo_7.62x54_7h1 7, ammo_9x21_sp10 6, ammo_357_hp_mag 3 |
| Долг | опытный | ammo_5.45x39_fmj 18, ammo_7.62x39_fmj 16, ammo_9x39_pab9 15, ammo_12x76_zhekan 12, ammo_9x19_fmj 10, ammo_7.62x54_7h1 9, ammo_5.56x45_fmj 7, ammo_9x21_sp10 5 |
| Долг | профи | ammo_5.45x39_fmj 18, ammo_7.62x39_fmj 16, ammo_9x39_pab9 15, ammo_12x76_zhekan 12, ammo_9x19_fmj 10, ammo_7.62x54_7h1 9, ammo_5.56x45_fmj 7, ammo_9x21_sp10 5 |
| Долг | ветеран | ammo_5.45x39_fmj 24, ammo_9x39_pab9 15, ammo_7.62x39_fmj 13, ammo_12x76_zhekan 9, ammo_7.62x54_7h1 8, ammo_9x19_fmj 8, ammo_9x21_sp10 6, ammo_12.7x55_fmj 5 |
| Долг | эксперт | ammo_5.45x39_fmj 24, ammo_9x39_pab9 15, ammo_7.62x39_fmj 13, ammo_12x76_zhekan 9, ammo_7.62x54_7h1 8, ammo_9x19_fmj 8, ammo_9x21_sp10 6, ammo_12.7x55_fmj 5 |
| Долг | мастер | ammo_5.45x39_ap 29, ammo_7.62x39_ap 24, ammo_9x39_ap 12, ammo_7.62x54_7h14 8, ammo_12x76_dart 7, ammo_12.7x55_ap 7, ammo_23x75_barrikada 7, ammo_pkm_100 5 |
| Долг | легенда | ammo_5.45x39_ap 29, ammo_7.62x39_ap 24, ammo_9x39_ap 12, ammo_7.62x54_7h14 8, ammo_12x76_dart 7, ammo_12.7x55_ap 7, ammo_23x75_barrikada 7, ammo_pkm_100 5 |
| Свобода | новичок | ammo_9x19_fmj 29, ammo_12x76_zhekan 23, ammo_7.92x33_fmj 15, ammo_11.43x23_fmj 11, ammo_357_hp_mag 8, ammo_5.7x28_ss190 6, ammo_20x70_buck 4, ammo_9x18_fmj 1 |
| Свобода | стажёр | ammo_9x19_fmj 29, ammo_12x76_zhekan 23, ammo_7.92x33_fmj 15, ammo_11.43x23_fmj 11, ammo_357_hp_mag 8, ammo_5.7x28_ss190 6, ammo_20x70_buck 4, ammo_9x18_fmj 1 |
| Свобода | опытный | ammo_5.56x45_fmj 41, ammo_7.62x51_fmj 15, ammo_9x19_fmj 12, ammo_12x76_zhekan 8, ammo_11.43x23_fmj 8, ammo_5.7x28_ss190 5, ammo_357_hp_mag 4, ammo_7.92x33_fmj 3 |
| Свобода | профи | ammo_5.56x45_fmj 41, ammo_7.62x51_fmj 15, ammo_9x19_fmj 12, ammo_12x76_zhekan 8, ammo_11.43x23_fmj 8, ammo_5.7x28_ss190 5, ammo_357_hp_mag 4, ammo_7.92x33_fmj 3 |
| Свобода | ветеран | ammo_5.56x45_ap 41, ammo_7.62x51_ap 19, ammo_12x76_dart 14, ammo_9x19_ap 11, ammo_11.43x23_fmj 4, ammo_5.7x28_ss195 3, ammo_7.92x33_ap 2, ammo_20x70_buck 2 |
| Свобода | эксперт | ammo_5.56x45_ap 41, ammo_7.62x51_ap 19, ammo_12x76_dart 14, ammo_9x19_ap 11, ammo_11.43x23_fmj 4, ammo_5.7x28_ss195 3, ammo_7.92x33_ap 2, ammo_20x70_buck 2 |
| Свобода | мастер | ammo_5.56x45_ap 47, ammo_7.62x51_ap 28, ammo_12x76_dart 7, ammo_magnum_300 6, ammo_5.7x28_ss195 5, ammo_338_federal 4, ammo_7.62x39_ap 2, ammo_11.43x23_fmj 1 |
| Свобода | легенда | ammo_5.56x45_ap 47, ammo_7.62x51_ap 28, ammo_12x76_dart 7, ammo_magnum_300 6, ammo_5.7x28_ss195 5, ammo_338_federal 4, ammo_7.62x39_ap 2, ammo_11.43x23_fmj 1 |
| Наёмники | новичок | ammo_12x76_zhekan 39, ammo_9x19_fmj 29, ammo_5.7x28_ss190 15, ammo_11.43x23_fmj 6, ammo_20x70_buck 6, ammo_7.92x33_fmj 2, ammo_9x18_fmj 1, ammo_357_hp_mag 1 |
| Наёмники | стажёр | ammo_12x76_zhekan 39, ammo_9x19_fmj 29, ammo_5.7x28_ss190 15, ammo_11.43x23_fmj 6, ammo_20x70_buck 6, ammo_7.92x33_fmj 2, ammo_9x18_fmj 1, ammo_357_hp_mag 1 |
| Наёмники | опытный | ammo_5.56x45_ap 44, ammo_7.62x51_fmj 17, ammo_12x76_zhekan 14, ammo_9x19_ap 6, ammo_11.43x23_fmj 4, ammo_7.62x51_ap 4, ammo_5.7x28_ss195 3, ammo_7.92x33_fmj 2 |
| Наёмники | профи | ammo_5.56x45_ap 44, ammo_7.62x51_fmj 17, ammo_12x76_zhekan 14, ammo_9x19_ap 6, ammo_11.43x23_fmj 4, ammo_7.62x51_ap 4, ammo_5.7x28_ss195 3, ammo_7.92x33_fmj 2 |
| Наёмники | ветеран | ammo_5.56x45_ap 44, ammo_7.62x51_fmj 17, ammo_12x76_zhekan 14, ammo_9x19_ap 6, ammo_11.43x23_fmj 4, ammo_7.62x51_ap 4, ammo_5.7x28_ss195 3, ammo_7.92x33_fmj 2 |
| Наёмники | эксперт | ammo_5.56x45_ap 44, ammo_7.62x51_fmj 17, ammo_12x76_zhekan 14, ammo_9x19_ap 6, ammo_11.43x23_fmj 4, ammo_7.62x51_ap 4, ammo_5.7x28_ss195 3, ammo_7.92x33_fmj 2 |
| Наёмники | мастер | ammo_5.56x45_ap 50, ammo_7.62x51_ap 25, ammo_12x76_dart 7, ammo_magnum_300 6, ammo_5.7x28_ss195 5, ammo_338_federal 4, ammo_7.62x39_ap 2, ammo_11.43x23_fmj 1 |
| Наёмники | легенда | ammo_5.56x45_ap 50, ammo_7.62x51_ap 25, ammo_12x76_dart 7, ammo_magnum_300 6, ammo_5.7x28_ss195 5, ammo_338_federal 4, ammo_7.62x39_ap 2, ammo_11.43x23_fmj 1 |
| Экологи | новичок | ammo_5.45x39_fmj 24, ammo_9x19_fmj 14, ammo_7.62x54_7h1 12, ammo_12x76_zhekan 12, ammo_9x18_fmj 11, ammo_7.62x39_fmj 8, ammo_20x70_buck 4, ammo_7.62x25_ps 4 |
| Экологи | стажёр | ammo_5.45x39_fmj 24, ammo_9x19_fmj 14, ammo_7.62x54_7h1 12, ammo_12x76_zhekan 12, ammo_9x18_fmj 11, ammo_7.62x39_fmj 8, ammo_20x70_buck 4, ammo_7.62x25_ps 4 |
| Экологи | опытный | ammo_5.45x39_fmj 24, ammo_9x19_fmj 14, ammo_7.62x54_7h1 12, ammo_12x76_zhekan 12, ammo_9x18_fmj 11, ammo_7.62x39_fmj 8, ammo_20x70_buck 4, ammo_7.62x25_ps 4 |
| Экологи | профи | ammo_5.45x39_fmj 24, ammo_9x19_fmj 14, ammo_7.62x54_7h1 12, ammo_12x76_zhekan 12, ammo_9x18_fmj 11, ammo_7.62x39_fmj 8, ammo_20x70_buck 4, ammo_7.62x25_ps 4 |
| Экологи | ветеран | ammo_5.56x45_ap 43, ammo_7.62x51_fmj 18, ammo_12x76_zhekan 12, ammo_9x19_ap 10, ammo_11.43x23_fmj 5, ammo_5.7x28_ss195 4, ammo_7.62x51_ap 4, ammo_7.92x33_fmj 2 |
| Экологи | эксперт | ammo_5.56x45_ap 43, ammo_7.62x51_fmj 18, ammo_12x76_zhekan 12, ammo_9x19_ap 10, ammo_11.43x23_fmj 5, ammo_5.7x28_ss195 4, ammo_7.62x51_ap 4, ammo_7.92x33_fmj 2 |
| Экологи | мастер | ammo_5.56x45_ap 26, ammo_7.62x51_ap 14, ammo_5.45x39_fmj 12, ammo_7.62x39_fmj 8, ammo_7.62x54_7h1 5, ammo_9x39_pab9 5, ammo_12x76_dart 4, ammo_9x19_ap 3 |
| Экологи | легенда | ammo_5.56x45_ap 26, ammo_7.62x51_ap 14, ammo_5.45x39_fmj 12, ammo_7.62x39_fmj 8, ammo_7.62x54_7h1 5, ammo_9x39_pab9 5, ammo_12x76_dart 4, ammo_9x19_ap 3 |
| Монолит | новичок | ammo_5.56x45_ap 24, ammo_9x19_ap 15, ammo_9x39_ap 13, ammo_7.62x39_ap 11, ammo_7.62x51_ap 9, ammo_7.62x54_7h14 7, ammo_12x76_dart 4, ammo_9x21_sp10 4 |
| Монолит | стажёр | ammo_5.56x45_ap 24, ammo_9x19_ap 15, ammo_9x39_ap 13, ammo_7.62x39_ap 11, ammo_7.62x51_ap 9, ammo_7.62x54_7h14 7, ammo_12x76_dart 4, ammo_9x21_sp10 4 |
| Монолит | опытный | ammo_5.56x45_ap 27, ammo_5.45x39_ap 18, ammo_9x39_ap 10, ammo_7.62x39_ap 10, ammo_12x76_dart 8, ammo_9x19_ap 5, ammo_7.62x51_ap 5, ammo_7.62x54_7h14 5 |
| Монолит | профи | ammo_5.56x45_ap 27, ammo_5.45x39_ap 18, ammo_9x39_ap 10, ammo_7.62x39_ap 10, ammo_12x76_dart 8, ammo_9x19_ap 5, ammo_7.62x51_ap 5, ammo_7.62x54_7h14 5 |
| Монолит | ветеран | ammo_5.56x45_ap 26, ammo_5.45x39_ap 17, ammo_9x39_ap 10, ammo_7.62x39_ap 10, ammo_12x76_dart 7, ammo_7.62x54_7h14 6, ammo_9x19_ap 5, ammo_7.62x51_ap 5 |
| Монолит | эксперт | ammo_5.56x45_ap 26, ammo_5.45x39_ap 17, ammo_9x39_ap 10, ammo_7.62x39_ap 10, ammo_12x76_dart 7, ammo_7.62x54_7h14 6, ammo_9x19_ap 5, ammo_7.62x51_ap 5 |
| Монолит | мастер | ammo_5.56x45_ap 25, ammo_5.45x39_ap 21, ammo_7.62x39_ap 15, ammo_7.62x51_ap 11, ammo_9x39_ap 8, ammo_7.62x54_7h14 7, ammo_12x76_dart 5, ammo_12.7x55_ap 3 |
| Монолит | легенда | ammo_5.56x45_ap 22, ammo_5.45x39_ap 19, ammo_7.62x51_ap 11, ammo_7.62x39_ap 10, ammo_7.62x54_7h14 7, ammo_9x39_ap 6, ammo_magnum_300 5, ammo_12x76_dart 5 |
| Ренегаты | новичок | ammo_7.62x54_7h1 20, ammo_9x19_fmj 17, ammo_7.62x39_fmj 11, ammo_9x18_fmj 11, ammo_20x70_buck 10, ammo_12x76_zhekan 8, ammo_7.62x25_p 7, ammo_7.92x33_fmj 7 |
| Ренегаты | стажёр | ammo_7.62x54_7h1 20, ammo_9x19_fmj 17, ammo_7.62x39_fmj 11, ammo_9x18_fmj 11, ammo_20x70_buck 10, ammo_12x76_zhekan 8, ammo_7.62x25_p 7, ammo_7.92x33_fmj 7 |
| Ренегаты | опытный | ammo_5.56x45_fmj 13, ammo_7.62x54_7h1 13, ammo_9x19_fmj 12, ammo_5.45x39_fmj 11, ammo_7.62x39_fmj 9, ammo_9x18_fmj 7, ammo_12x76_zhekan 7, ammo_9x39_pab9 5 |
| Ренегаты | профи | ammo_5.56x45_fmj 13, ammo_7.62x54_7h1 13, ammo_9x19_fmj 12, ammo_5.45x39_fmj 11, ammo_7.62x39_fmj 9, ammo_9x18_fmj 7, ammo_12x76_zhekan 7, ammo_9x39_pab9 5 |
| Ренегаты | ветеран | ammo_5.56x45_fmj 17, ammo_5.45x39_fmj 13, ammo_7.62x54_7h1 12, ammo_12x76_zhekan 12, ammo_9x19_fmj 11, ammo_7.62x39_fmj 9, ammo_9x39_pab9 6, ammo_9x18_fmj 5 |
| Ренегаты | эксперт | ammo_5.56x45_fmj 17, ammo_5.45x39_fmj 13, ammo_7.62x54_7h1 12, ammo_12x76_zhekan 12, ammo_9x19_fmj 11, ammo_7.62x39_fmj 9, ammo_9x39_pab9 6, ammo_9x18_fmj 5 |
| Ренегаты | мастер | ammo_7.62x39_ap 21, ammo_5.45x39_ap 18, ammo_5.56x45_ap 17, ammo_7.62x54_7h14 11, ammo_12x76_dart 10, ammo_9x39_ap 7, ammo_7.92x33_ap 6, ammo_12.7x55_ap 4 |
| Ренегаты | легенда | ammo_7.62x39_ap 21, ammo_5.45x39_ap 18, ammo_5.56x45_ap 17, ammo_7.62x54_7h14 11, ammo_12x76_dart 10, ammo_9x39_ap 7, ammo_7.92x33_ap 6, ammo_12.7x55_ap 4 |
| Грех | новичок | ammo_7.62x39_ap 32, ammo_9x39_ap 24, ammo_7.62x54_7h14 17, ammo_5.45x39_ap 13, ammo_12x76_dart 6, ammo_23x75_barrikada 6, ammo_12.7x55_ap 3 |
| Грех | стажёр | ammo_7.62x39_ap 26, ammo_9x39_ap 21, ammo_5.45x39_ap 14, ammo_23x75_barrikada 12, ammo_7.62x54_7h14 9, ammo_12.7x55_ap 9, ammo_12x76_dart 4, ammo_pkm_100 4 |
| Грех | опытный | ammo_7.62x39_ap 24, ammo_9x39_ap 19, ammo_5.45x39_ap 13, ammo_7.62x54_7h14 12, ammo_pkm_100 11, ammo_23x75_barrikada 10, ammo_12.7x55_ap 6, ammo_12x76_dart 3 |
| Грех | профи | ammo_7.62x39_ap 24, ammo_9x39_ap 19, ammo_5.45x39_ap 13, ammo_7.62x54_7h14 12, ammo_pkm_100 11, ammo_23x75_barrikada 11, ammo_12.7x55_ap 6, ammo_12x76_dart 3 |
| Грех | ветеран | ammo_7.62x39_ap 23, ammo_9x39_ap 18, ammo_5.45x39_ap 14, ammo_7.62x54_7h14 12, ammo_pkm_100 11, ammo_23x75_barrikada 11, ammo_12.7x55_ap 6, ammo_12x76_dart 3 |
| Грех | эксперт | ammo_7.62x39_ap 23, ammo_9x39_ap 18, ammo_5.45x39_ap 14, ammo_7.62x54_7h14 12, ammo_pkm_100 11, ammo_23x75_barrikada 11, ammo_12.7x55_ap 6, ammo_12x76_dart 3 |
| Грех | мастер | ammo_7.62x39_ap 22, ammo_9x39_ap 18, ammo_5.45x39_ap 14, ammo_7.62x54_7h14 11, ammo_23x75_barrikada 11, ammo_pkm_100 10, ammo_12.7x55_ap 6, ammo_magnum_300 3 |
| Грех | легенда | ammo_7.62x39_ap 20, ammo_9x39_ap 18, ammo_5.45x39_ap 12, ammo_23x75_barrikada 11, ammo_7.62x54_7h14 10, ammo_pkm_100 9, ammo_12x76_dart 6, ammo_12.7x55_ap 5 |
| ИИГ | новичок | ammo_7.62x51_ap 30, ammo_5.56x45_ap 26, ammo_7.62x39_ap 7, ammo_5.7x28_ss195 7, ammo_12x76_zhekan 6, ammo_9x19_pbp 5, ammo_5.45x39_ap 4, ammo_12.7x55_ap 4 |
| ИИГ | стажёр | ammo_7.62x51_ap 30, ammo_5.56x45_ap 26, ammo_7.62x39_ap 7, ammo_5.7x28_ss195 7, ammo_12x76_zhekan 6, ammo_9x19_pbp 5, ammo_5.45x39_ap 4, ammo_12.7x55_ap 4 |
| ИИГ | опытный | ammo_7.62x51_ap 30, ammo_5.56x45_ap 26, ammo_7.62x39_ap 7, ammo_5.7x28_ss195 7, ammo_12x76_zhekan 6, ammo_9x19_pbp 5, ammo_5.45x39_ap 4, ammo_12.7x55_ap 4 |
| ИИГ | профи | ammo_7.62x51_ap 30, ammo_5.56x45_ap 26, ammo_7.62x39_ap 7, ammo_5.7x28_ss195 7, ammo_12x76_zhekan 6, ammo_9x19_pbp 5, ammo_5.45x39_ap 4, ammo_12.7x55_ap 4 |
| ИИГ | ветеран | ammo_7.62x51_ap 26, ammo_5.56x45_ap 25, ammo_7.62x39_ap 9, ammo_magnum_300 7, ammo_5.7x28_ss195 6, ammo_5.45x39_ap 5, ammo_12x76_zhekan 5, ammo_9x19_pbp 4 |
| ИИГ | эксперт | ammo_7.62x51_ap 26, ammo_5.56x45_ap 25, ammo_7.62x39_ap 9, ammo_magnum_300 7, ammo_5.7x28_ss195 6, ammo_5.45x39_ap 5, ammo_12x76_zhekan 5, ammo_9x19_pbp 4 |
| ИИГ | мастер | ammo_7.62x51_ap 26, ammo_5.56x45_ap 23, ammo_7.62x39_ap 10, ammo_magnum_300 8, ammo_5.45x39_ap 6, ammo_5.7x28_ss195 6, ammo_9x39_ap 5, ammo_12x76_dart 4 |
| ИИГ | легенда | ammo_7.62x51_ap 26, ammo_5.56x45_ap 23, ammo_7.62x39_ap 10, ammo_magnum_300 8, ammo_5.45x39_ap 6, ammo_5.7x28_ss195 6, ammo_9x39_ap 5, ammo_12x76_dart 4 |
| Зомбированные | новичок | ammo_9x18_fmj 25, ammo_12x76_zhekan 19, ammo_9x19_fmj 18, ammo_7.62x54_7h1 10, ammo_20x70_buck 8, ammo_7.62x39_fmj 7, ammo_7.62x25_ps 5, ammo_9x21_sp10 3 |
| Зомбированные | стажёр | ammo_9x18_fmj 25, ammo_12x76_zhekan 19, ammo_9x19_fmj 18, ammo_7.62x54_7h1 10, ammo_20x70_buck 8, ammo_7.62x39_fmj 7, ammo_7.62x25_ps 5, ammo_9x21_sp10 3 |
| Зомбированные | опытный | ammo_12x76_zhekan 21, ammo_9x19_fmj 15, ammo_5.56x45_fmj 11, ammo_9x18_fmj 8, ammo_7.62x54_7h1 7, ammo_7.92x33_fmj 6, ammo_5.45x39_fmj 6, ammo_20x70_buck 6 |
| Зомбированные | профи | ammo_12x76_zhekan 21, ammo_9x19_fmj 15, ammo_5.56x45_fmj 11, ammo_9x18_fmj 8, ammo_7.62x54_7h1 7, ammo_7.92x33_fmj 6, ammo_5.45x39_fmj 6, ammo_20x70_buck 6 |
| Зомбированные | ветеран | ammo_12x76_zhekan 19, ammo_5.56x45_fmj 17, ammo_9x19_fmj 12, ammo_5.45x39_fmj 11, ammo_9x18_fmj 6, ammo_7.62x54_7h1 6, ammo_7.62x39_fmj 5, ammo_7.92x33_fmj 5 |
| Зомбированные | эксперт | ammo_12x76_zhekan 19, ammo_5.56x45_fmj 17, ammo_9x19_fmj 12, ammo_5.45x39_fmj 11, ammo_9x18_fmj 6, ammo_7.62x54_7h1 6, ammo_7.62x39_fmj 5, ammo_7.92x33_fmj 5 |
| Зомбированные | мастер | ammo_5.56x45_ap 18, ammo_9x19_ap 15, ammo_5.45x39_ap 14, ammo_9x18_ap 6, ammo_12x76_zhekan 6, ammo_7.62x39_ap 6, ammo_7.92x33_ap 6, ammo_7.62x54_7h14 6 |
| Зомбированные | легенда | ammo_5.56x45_ap 18, ammo_9x19_ap 15, ammo_5.45x39_ap 14, ammo_9x18_ap 6, ammo_12x76_zhekan 6, ammo_7.62x39_ap 6, ammo_7.92x33_ap 6, ammo_7.62x54_7h14 6 |

## 4. Второе оружие и дополнительные предметы (гранаты)

| Фракция | Ранг | Второе оружие: секция, записей, средняя цена, чаще всего | Дополнительно: секция, состав % |
|---|---|---|---|
| Одиночки | новичок | нет | нет |
| Одиночки | стажёр | нет | нет |
| Одиночки | опытный | experienced_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | extras_experienced: bolt 94%, grenade_f1 3%, grenade_rgd5 3% |
| Одиночки | профи | stalker_professional_secondary, 12, 13704, wpn_fort17 24%, wpn_sr1m 20%, wpn_pm_custom 14%, wpn_mp443 10% | extras_experienced: bolt 94%, grenade_f1 3%, grenade_rgd5 3% |
| Одиночки | ветеран | veteran_secondary, 13, 13513, wpn_fort17 26%, wpn_sr1m 20%, wpn_pm_custom 13%, wpn_mp443 10% | extras_veteran: bolt 91%, grenade_f1 5%, grenade_rgd5 5% |
| Одиночки | эксперт | stalker_expert_secondary, 10, 14129, wpn_sr1m 22%, wpn_fort17 18%, wpn_pm_custom 15%, wpn_mp443 11% | extras_veteran: bolt 91%, grenade_f1 5%, grenade_rgd5 5% |
| Одиночки | мастер | master_secondary, 11, 14770, wpn_sr1m 22%, wpn_fort17 18%, wpn_pm_custom 14%, wpn_mp443 11% | extras_master: bolt 88%, grenade_f1 6%, grenade_rgd5 6% |
| Одиночки | легенда | master_secondary, 11, 14770, wpn_sr1m 22%, wpn_fort17 18%, wpn_pm_custom 14%, wpn_mp443 11% | extras_master: bolt 88%, grenade_f1 6%, grenade_rgd5 6% |
| Бандиты | новичок | нет | нет |
| Бандиты | стажёр | нет | нет |
| Бандиты | опытный | bandit_experienced_secondary, 9, 8348, wpn_pm_custom 20%, wpn_pb 20%, wpn_tt33_modern 20%, wpn_fort17 15% | bandit_extras_experienced: bolt 97%, grenade_rgd5 3% |
| Бандиты | профи | bandit_experienced_secondary, 9, 8348, wpn_pm_custom 20%, wpn_pb 20%, wpn_tt33_modern 20%, wpn_fort17 15% | bandit_extras_experienced: bolt 97%, grenade_rgd5 3% |
| Бандиты | ветеран | bandit_veteran_secondary, 10, 9088, wpn_pm_custom 17%, wpn_pb 17%, wpn_tt33_modern 17%, wpn_fort17 17% | bandit_extras_veteran: bolt 94%, grenade_rgd5 6% |
| Бандиты | эксперт | bandit_veteran_secondary, 10, 9088, wpn_pm_custom 17%, wpn_pb 17%, wpn_tt33_modern 17%, wpn_fort17 17% | bandit_extras_veteran: bolt 94%, grenade_rgd5 6% |
| Бандиты | мастер | bandit_master_secondary, 13, 13973, wpn_fort17 19%, wpn_mp443 11%, wpn_aps 11%, wpn_pl15_tan 11% | bandit_extras_master: bolt 92%, grenade_rgd5 8% |
| Бандиты | легенда | bandit_master_secondary, 13, 13973, wpn_fort17 19%, wpn_mp443 11%, wpn_aps 11%, wpn_pl15_tan 11% | bandit_extras_master: bolt 92%, grenade_rgd5 8% |
| Чистое небо | новичок | нет | нет |
| Чистое небо | стажёр | нет | нет |
| Чистое небо | опытный | нет | нет |
| Чистое небо | профи | нет | нет |
| Чистое небо | ветеран | нет | нет |
| Чистое небо | эксперт | нет | нет |
| Чистое небо | мастер | нет | нет |
| Чистое небо | легенда | нет | нет |
| Военные | новичок | нет | нет |
| Военные | стажёр | нет | нет |
| Военные | опытный | army_experienced_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | army_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Военные | профи | army_experienced_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | army_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Военные | ветеран | army_veteran_secondary, 12, 14577, wpn_fort17 21%, wpn_sr1m 18%, wpn_pm_custom 12%, wpn_pl15_tan 10% | army_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Военные | эксперт | army_veteran_secondary, 12, 14577, wpn_fort17 21%, wpn_sr1m 18%, wpn_pm_custom 12%, wpn_pl15_tan 10% | army_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Военные | мастер | army_master_secondary, 12, 14440, wpn_fort17 19%, wpn_sr1m 16%, wpn_pm_custom 11%, wpn_pl15_tan 11% | army_rpg_extra: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, wpn_rpg7 1% |
| Военные | легенда | army_master_secondary, 12, 14440, wpn_fort17 19%, wpn_sr1m 16%, wpn_pm_custom 11%, wpn_pl15_tan 11% | army_rpg_extra: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, wpn_rpg7 1% |
| Долг | новичок | нет | нет |
| Долг | стажёр | нет | нет |
| Долг | опытный | duty_experienced_secondary, 12, 13704, wpn_sr1m 20%, wpn_fort17 20%, wpn_pm_custom 14%, wpn_mp443 10% | dolg_extras_experienced: bolt 94%, grenade_f1 3%, grenade_rgd5 3% |
| Долг | профи | duty_experienced_secondary, 12, 13704, wpn_sr1m 20%, wpn_fort17 20%, wpn_pm_custom 14%, wpn_mp443 10% | dolg_extras_experienced: bolt 94%, grenade_f1 3%, grenade_rgd5 3% |
| Долг | ветеран | duty_veteran_secondary, 13, 14887, wpn_fort17 23%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 10% | dolg_extras_veteran: bolt 91%, grenade_f1 5%, grenade_rgd5 5% |
| Долг | эксперт | duty_veteran_secondary, 13, 14887, wpn_fort17 23%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 10% | dolg_extras_veteran: bolt 91%, grenade_f1 5%, grenade_rgd5 5% |
| Долг | мастер | duty_master_secondary, 13, 14735, wpn_fort17 21%, wpn_sr1m 16%, wpn_pm_custom 11%, wpn_pl15_tan 11% | dolg_rpg_extra: bolt 87%, grenade_f1 6%, grenade_rgd5 6%, wpn_rpg7 1% |
| Долг | легенда | duty_master_secondary, 13, 14735, wpn_fort17 21%, wpn_sr1m 16%, wpn_pm_custom 11%, wpn_pl15_tan 11% | dolg_rpg_extra: bolt 87%, grenade_f1 6%, grenade_rgd5 6%, wpn_rpg7 1% |
| Свобода | новичок | нет | нет |
| Свобода | стажёр | нет | нет |
| Свобода | опытный | freedom_experienced_secondary, 15, 14797, wpn_colt1911_n 14%, wpn_walther_p99 14%, wpn_glock 14%, wpn_sig220_n 11% | freedom_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Свобода | профи | freedom_experienced_secondary, 15, 14797, wpn_colt1911_n 14%, wpn_walther_p99 14%, wpn_glock 14%, wpn_sig220_n 11% | freedom_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Свобода | ветеран | freedom_veteran_secondary, 16, 14907, wpn_colt1911_n 14%, wpn_walther_p99 14%, wpn_glock 14%, wpn_sig220_n 11% | freedom_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Свобода | эксперт | freedom_veteran_secondary, 16, 14907, wpn_colt1911_n 14%, wpn_walther_p99 14%, wpn_glock 14%, wpn_sig220_n 11% | freedom_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Свобода | мастер | freedom_master_secondary, 16, 21329, wpn_colt1911_n 10%, wpn_walther_p99 10%, wpn_glock 10%, wpn_fnx45_custom 10% | freedom_rpg_extra: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, wpn_rpg7 2% |
| Свобода | легенда | freedom_master_secondary, 16, 21329, wpn_colt1911_n 10%, wpn_walther_p99 10%, wpn_glock 10%, wpn_fnx45_custom 10% | freedom_rpg_extra: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, wpn_rpg7 2% |
| Наёмники | новичок | killer_secondary, 17, 14039, wpn_walther_p99 14%, wpn_fnp45 14%, wpn_fn57 14%, wpn_fort17 10% | killer_extras_novice: bolt 96%, grenade_f1 2%, grenade_rgd5 2% |
| Наёмники | стажёр | killer_secondary, 17, 14039, wpn_walther_p99 14%, wpn_fnp45 14%, wpn_fn57 14%, wpn_fort17 10% | killer_extras_novice: bolt 96%, grenade_f1 2%, grenade_rgd5 2% |
| Наёмники | опытный | killer_secondary, 17, 14039, wpn_walther_p99 14%, wpn_fnp45 14%, wpn_fn57 14%, wpn_fort17 10% | killer_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Наёмники | профи | killer_secondary, 17, 14039, wpn_walther_p99 14%, wpn_fnp45 14%, wpn_fn57 14%, wpn_fort17 10% | killer_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Наёмники | ветеран | killer_veteran_secondary, 19, 13981, wpn_walther_p99 14%, wpn_fnp45 14%, wpn_fn57 14%, wpn_fort17 12% | killer_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Наёмники | эксперт | killer_veteran_secondary, 19, 13981, wpn_walther_p99 14%, wpn_fnp45 14%, wpn_fn57 14%, wpn_fort17 12% | killer_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Наёмники | мастер | killer_master_secondary, 16, 20418, wpn_glock17_m1 16%, wpn_fnx45_custom 16%, wpn_walther_p99 8%, wpn_glock_modern 8% | killer_rpg_extra: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, wpn_rpg7 2% |
| Наёмники | легенда | killer_master_secondary, 16, 20418, wpn_glock17_m1 16%, wpn_fnx45_custom 16%, wpn_walther_p99 8%, wpn_glock_modern 8% | killer_rpg_extra: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, wpn_rpg7 2% |
| Экологи | новичок | ecolog_stalker_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | ecolog_extras_novice: bolt 96%, grenade_f1 2%, grenade_rgd5 2% |
| Экологи | стажёр | ecolog_stalker_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | ecolog_extras_novice: bolt 96%, grenade_f1 2%, grenade_rgd5 2% |
| Экологи | опытный | ecolog_experienced_secondary, 10, 14129, wpn_sr1m 22%, wpn_fort17 18%, wpn_pm_custom 15%, wpn_mp443 11% | ecolog_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Экологи | профи | ecolog_experienced_secondary, 10, 14129, wpn_sr1m 22%, wpn_fort17 18%, wpn_pm_custom 15%, wpn_mp443 11% | ecolog_extras_experienced: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Экологи | ветеран | ecolog_merc_secondary, 15, 14715, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | ecolog_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Экологи | эксперт | ecolog_merc_secondary, 15, 14715, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | ecolog_extras_veteran: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Экологи | мастер | ecolog_stalker_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | ecolog_extras_master: bolt 86%, grenade_f1 7%, grenade_rgd5 7% |
| Экологи | легенда | ecolog_stalker_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | ecolog_extras_master: bolt 86%, grenade_f1 7%, grenade_rgd5 7% |
| Монолит | новичок | monolith_veteran_secondary, 25, 14508, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_extras_novice: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Монолит | стажёр | monolith_veteran_secondary, 25, 14508, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_extras_novice: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Монолит | опытный | monolith_veteran_secondary, 25, 14508, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_extras_experienced: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Монолит | профи | monolith_veteran_secondary, 25, 14508, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_extras_experienced: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Монолит | ветеран | monolith_veteran_secondary, 25, 14508, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_extras_veteran: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, grenade_gd-05 2% |
| Монолит | эксперт | monolith_veteran_secondary, 25, 14508, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_extras_veteran: bolt 85%, grenade_f1 7%, grenade_rgd5 7%, grenade_gd-05 2% |
| Монолит | мастер | monolith_master_secondary, 27, 15092, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_rpg_extra: bolt 77%, grenade_f1 8%, grenade_rgd5 8%, wpn_rpg7 4%, grenade_gd-05 4% |
| Монолит | легенда | monolith_legend_secondary, 27, 15092, wpn_sr1m 9%, wpn_colt1911_n 8%, wpn_walther_p99 8%, wpn_glock 8% | monolith_rpg_extra: bolt 77%, grenade_f1 8%, grenade_rgd5 8%, wpn_rpg7 4%, grenade_gd-05 4% |
| Ренегаты | новичок | нет | нет |
| Ренегаты | стажёр | нет | нет |
| Ренегаты | опытный | experienced_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | extras_experienced: bolt 94%, grenade_f1 3%, grenade_rgd5 3% |
| Ренегаты | профи | experienced_secondary, 11, 13909, wpn_fort17 21%, wpn_sr1m 21%, wpn_pm_custom 14%, wpn_mp443 11% | extras_experienced: bolt 94%, grenade_f1 3%, grenade_rgd5 3% |
| Ренегаты | ветеран | renegade_veteran_secondary, 16, 12863, wpn_fort17 27%, wpn_sr1m 9%, wpn_sig226 6%, wpn_walther_p99 6% | renegade_extras_veteran: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Ренегаты | эксперт | renegade_veteran_secondary, 16, 12863, wpn_fort17 27%, wpn_sr1m 9%, wpn_sig226 6%, wpn_walther_p99 6% | renegade_extras_veteran: bolt 93%, grenade_f1 4%, grenade_rgd5 4% |
| Ренегаты | мастер | renegade_master_secondary, 17, 12205, wpn_fort17 37%, wpn_sr1m 8%, wpn_sig226 5%, wpn_walther_p99 5% | renegade_extras_master: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Ренегаты | легенда | renegade_master_secondary, 17, 12205, wpn_fort17 37%, wpn_sr1m 8%, wpn_sig226 5%, wpn_walther_p99 5% | renegade_extras_master: bolt 89%, grenade_f1 5%, grenade_rgd5 5% |
| Грех | новичок | greh_novice_secondary, 11, 13620, wpn_fort17 19%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_extras_novice: bolt 93%, grenade_f1 3%, grenade_rgd5 3%, grenade_gd-05 1% |
| Грех | стажёр | greh_trainee_secondary, 11, 13620, wpn_fort17 19%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_extras_novice: bolt 93%, grenade_f1 3%, grenade_rgd5 3%, grenade_gd-05 1% |
| Грех | опытный | greh_experienced_secondary, 11, 13620, wpn_fort17 19%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_extras_experienced: bolt 87%, grenade_f1 5%, grenade_rgd5 5%, grenade_gd-05 3% |
| Грех | профи | greh_experienced_secondary, 11, 13620, wpn_fort17 19%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_extras_experienced: bolt 87%, grenade_f1 5%, grenade_rgd5 5%, grenade_gd-05 3% |
| Грех | ветеран | greh_veteran_secondary, 10, 13785, wpn_fort17 17%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_extras_veteran: bolt 80%, grenade_f1 8%, grenade_rgd5 8%, grenade_gd-05 4% |
| Грех | эксперт | greh_veteran_secondary, 10, 13785, wpn_fort17 17%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_extras_veteran: bolt 80%, grenade_f1 8%, grenade_rgd5 8%, grenade_gd-05 4% |
| Грех | мастер | greh_master_secondary, 11, 15119, wpn_fort17 17%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_rpg_extra: bolt 69%, grenade_f1 10%, grenade_rgd5 10%, wpn_rpg7 5%, grenade_gd-05 5% |
| Грех | легенда | greh_legend_secondary, 11, 15119, wpn_fort17 17%, wpn_sr1m 17%, wpn_pm_custom 11%, wpn_pl15_tan 11% | greh_rpg_extra: bolt 69%, grenade_f1 10%, grenade_rgd5 10%, wpn_rpg7 5%, grenade_gd-05 5% |
| ИИГ | новичок | isg_secondary, 16, 14839, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | isg_extras_novice: bolt 83%, grenade_f1 7%, grenade_rgd5 7%, grenade_gd-05 3% |
| ИИГ | стажёр | isg_secondary, 16, 14839, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | isg_extras_novice: bolt 83%, grenade_f1 7%, grenade_rgd5 7%, grenade_gd-05 3% |
| ИИГ | опытный | isg_secondary, 16, 14839, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | isg_extras_experienced: bolt 77%, grenade_f1 9%, grenade_rgd5 9%, grenade_gd-05 5% |
| ИИГ | профи | isg_secondary, 16, 14839, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | isg_extras_experienced: bolt 77%, grenade_f1 9%, grenade_rgd5 9%, grenade_gd-05 5% |
| ИИГ | ветеран | isg_veteran_secondary, 16, 14839, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | isg_extras_veteran: bolt 71%, grenade_f1 11%, grenade_rgd5 11%, grenade_gd-05 6% |
| ИИГ | эксперт | isg_veteran_secondary, 16, 14839, wpn_walther_p99 16%, wpn_fnp45 16%, wpn_fn57 16%, wpn_desert_eagle 9% | isg_extras_veteran: bolt 71%, grenade_f1 11%, grenade_rgd5 11%, grenade_gd-05 6% |
| ИИГ | мастер | isg_master_secondary, 16, 15085, wpn_walther_p99 15%, wpn_fnp45 15%, wpn_fn57 15%, wpn_desert_eagle 9% | isg_extras_master: bolt 67%, grenade_f1 13%, grenade_rgd5 13%, grenade_gd-05 7% |
| ИИГ | легенда | isg_master_secondary, 16, 15085, wpn_walther_p99 15%, wpn_fnp45 15%, wpn_fn57 15%, wpn_desert_eagle 9% | isg_extras_master: bolt 67%, grenade_f1 13%, grenade_rgd5 13%, grenade_gd-05 7% |
| Зомбированные | новичок | нет | нет |
| Зомбированные | стажёр | нет | нет |
| Зомбированные | опытный | нет | нет |
| Зомбированные | профи | нет | нет |
| Зомбированные | ветеран | нет | нет |
| Зомбированные | эксперт | нет | нет |
| Зомбированные | мастер | нет | нет |
| Зомбированные | легенда | нет | нет |
