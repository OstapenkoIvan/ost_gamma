T = {
 "menu_nsf": ("Night Stealth Fix", "Night Stealth Fix"),
 "nsf_title": ("Night Stealth Fix", "Night Stealth Fix"),
 "nsf_hdr_night": ("Ночь: предел дальности обнаружения (без фонаря и не у костра)", "Night: detection range cap (no torch, not near a campfire)"),
 "nsf_night_enable": ("Ночной предел включён", "Night cap enabled"),
 "nsf_night_from": ("Ночь с (час)", "Night from (hour)"),
 "nsf_night_to": ("Ночь до (час)", "Night until (hour)"),
 "nsf_night_range": ("Спокойный NPC, м", "Calm NPC, m"),
 "nsf_night_range_danger": ("NPC в тревоге, м", "Alarmed NPC, m"),
 "nsf_night_range_alert": ("NPC, знающий о стрелке, м", "NPC aware of shooter, m"),
 "nsf_hdr_alert": ("Попадание: раненый сразу знает о тебе, отряд и соседи — с задержкой", "Hit: the victim knows at once, squad and neighbours after a delay"),
 "nsf_squad_delay": ("Задержка оповещения отряда, с", "Squad alert delay, s"),
 "nsf_neighbor_delay": ("Задержка оповещения соседей, с", "Neighbour alert delay, s"),
 "nsf_neighbor_radius": ("Радиус соседей, м (плюс та же точка)", "Neighbour radius, m (plus same smart)"),
 "nsf_hot_time": ("Горячая фаза, с", "Hot phase, s"),
 "nsf_hot_mult": ("Горячая фаза: ускорение обнаружения", "Hot phase: detection speed-up"),
 "nsf_alert_time": ("Вся бдительность, с (включая горячую)", "Total vigilance, s (incl. hot)"),
 "nsf_alert_mult": ("Бдительность: ускорение обнаружения", "Vigilance: detection speed-up"),
 "nsf_hdr_shot": ("Выстрелы: выдают тебя насторожённым NPC", "Shots: reveal you to alerted NPCs"),
 "nsf_shot_window": ("Окно после выстрела, с", "Window after a shot, s"),
 "nsf_shot_mult_loud": ("Множитель: выстрел без глушителя", "Multiplier: unsuppressed shot"),
 "nsf_shot_mult_sil": ("Множитель: выстрел с глушителем", "Multiplier: suppressed shot"),
 "nsf_flash_loud": ("Вспышка без глушителя (+к свету)", "Muzzle flash, unsuppressed"),
 "nsf_flash_sil": ("Вспышка с глушителем (+к свету)", "Muzzle flash, suppressed"),
 "nsf_sentry_mult": ("Часовые и снайперы на посту: множитель", "Guards and snipers on post: multiplier"),
 "nsf_hdr_camo": ("Камуфляж по классу брони: стоишь на месте, дальше 30 м. Маскхалат работает всегда", "Camo by armor class: standing still, beyond 30 m. Ghillie always works"),
 "nsf_camo_enable": ("Камуфляж по классу брони включён", "Armor-class camo enabled"),
 "nsf_peri_min": ("1 = без ослабления. 0.4 = у края в 2.5 раза медленнее. Между 'прямым обзором' и краем меняется плавно.", "1 = no nerf."),
 "nsf_snd_heavy": ("ИИ GAMMA сам слышит попадания только в 30 м; больше 30 мод добавляет сам.", "GAMMA AI hears hits within 30 m; above that the mod adds it."),
 "nsf_camo_light": ("Лёгкая броня: сила (0–1)", "Light armor: strength (0-1)"),
 "nsf_camo_medium": ("Средняя и научная: сила (0–1)", "Medium/sci: strength (0-1)"),
 "nsf_camo_heavy": ("Тяжёлая: сила (0–1)", "Heavy: strength (0-1)"),

 "nsf_hdr_peri": ("Боковое зрение: к краю обзора NPC замечает медленнее", "Peripheral vision: slower detection towards the edge of view"),
 "nsf_peri_enable": ("Ослабление бокового зрения включено", "Peripheral nerf enabled"),
 "nsf_peri_start": ("Прямой обзор до, градусов", "Straight view up to, degrees"),
 "nsf_peri_min": ("Скорость у края обзора (87 градусов)", "Speed at the edge of view (87 deg)"),
 "nsf_hdr_noise": ("Убийство: напарники идут в район, а не в твою точку", "Kill: allies go to the area, not your exact spot"),
 "nsf_noise_enable": ("Шум в точке убийцы включён", "Killer position noise enabled"),
 "nsf_noise_min": ("Сдвиг от, м", "Offset from, m"),
 "nsf_noise_max": ("Сдвиг до, м", "Offset up to, m"),
 "nsf_hdr_snd": ("Звук попадания: на каком расстоянии от цели его слышат", "Hit sound: how far from the target it is heard"),
 "nsf_snd_enable": ("Громкость попаданий включена", "Hit loudness enabled"),
 "nsf_snd_small": ("9x18, 7.62x25, 9x39, м", "9x18, 7.62x25, 9x39, m"),
 "nsf_snd_medium": ("9x19, .45, 5.45, 5.56 и прочее, м", "9x19, .45, 5.45, 5.56 and other, m"),
 "nsf_snd_large": ("7.62x39, дробь, жакан, м", "7.62x39, buckshot, slugs, m"),
 "nsf_snd_heavy": ("7.62x51/54, .338, 12.7, м", "7.62x51/54, .338, 12.7, m"),
 "nsf_snd_nopen_mult": ("Не пробил броню: множитель", "No penetration: multiplier"),
 "nsf_snd_head_mult": ("Пробил голову: множитель", "Head penetrated: multiplier"),
}
D = {
 "nsf_squad_delay": ("Сколько секунд раненый «молчит». Убьёшь его за это время — отряд не узнает. По умолчанию 3.", "Default 3."),
 "nsf_neighbor_delay": ("Через сколько секунд после отряда узнают соседние отряды той же фракции. По умолчанию 3.", "Default 3."),
 "nsf_hot_mult": ("Во сколько раз быстрее заполняется шкала обнаружения тебя. 1 = как без тревоги. По умолчанию 3.", "Default 3."),
 "nsf_alert_mult": ("После горячей фазы и до конца бдительности. По умолчанию 1.75.", "Default 1.75."),
 "nsf_shot_mult_loud": ("Действует только на NPC, знающих о тебе, в окне после выстрела. Умножается на тревогу. По умолчанию 4.", "Default 4."),
 "nsf_shot_mult_sil": ("По умолчанию 2.5.", "Default 2.5."),
 "nsf_sentry_mult": ("В оригинале 0.5 (часовые хуже видят). По умолчанию здесь 1.5.", "Original 0.5. Default here 1.5."),
 "nsf_camo_light": ("Множитель обнаружения = 1 - сила x расстояние/100. 0.3 на 100 м = в 1.4 раза медленнее.", "Detection x (1 - strength x distance/100)."),
}
def esc(x): return x.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
for lang,i,enc in (('rus',0,'windows-1251'),('eng',1,'windows-1251')):
    out=['<?xml version="1.0" encoding="windows-1251"?>','<string_table>']
    for k,v in T.items():
        out.append(f'\t<string id="ui_mcm_{k}">\n\t\t<text>{esc(v[i])}</text>\n\t</string>')
    for k,v in D.items():
        out.append(f'\t<string id="ui_mcm_{k}_desc">\n\t\t<text>{esc(v[i])}</text>\n\t</string>')
    out.append('</string_table>')
    open(f'/home/claude/patch3/mod/gamedata/configs/text/{lang}/ui_st_nsf_mcm.xml','w',encoding='cp1251').write('\n'.join(out)+'\n')
print('ok')
