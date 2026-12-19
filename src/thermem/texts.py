RU={
'ui_mcm_menu_ostthermem':'Ost — Память режима прицела',
'ui_mcm_ostthermem_title':'Ost — Память режима прицела (3DSS)',
'ui_mcm_ostthermem_enable':'Включено',
'ui_mcm_ostthermem_enable_desc':'Запоминает режим прицела (палитру тепловизора, режим ночного прицела, вариант сетки), выбранный клавишами переключения меток 3DSS, отдельно для каждого ствола. Если режим потом сменился без нажатия клавиш (например, после смены локации), возвращает выбранный. Если на ствол поставлен другой прицел, старый выбор забывается.',
'ui_mcm_ostthermem_log':'Журнал в файл',
'ui_mcm_ostthermem_log_desc':'Пишет в appdata/ost_thermal_memory.txt: какой режим выбран, когда он сбросился и что восстановлено. Запись только при событиях.',
'st_ostthermem_noapi':'Ost — Память режима прицела: в 3DSS нет нужных функций, мод выключен. Сообщите Claude.',
}
EN={
'ui_mcm_menu_ostthermem':'Ost — Sight Mode Memory',
'ui_mcm_ostthermem_title':'Ost — Sight Mode Memory (3DSS)',
'ui_mcm_ostthermem_enable':'Enabled',
'ui_mcm_ostthermem_enable_desc':'Remembers the sight mode (thermal palette, night scope mode, reticle variant) picked with the 3DSS mark switch keys, per weapon. If the mode later changes without a key press (for example after a level change), puts the picked one back. A different sight on the weapon forgets the old pick.',
'ui_mcm_ostthermem_log':'Log to file',
'ui_mcm_ostthermem_log_desc':'Writes appdata/ost_thermal_memory.txt: which mode was picked, when it reset and what was restored. Writes on events only.',
'st_ostthermem_noapi':'Ost — Sight Mode Memory: 3DSS lacks the needed functions, mod is off. Tell Claude.',
}
from xml.sax.saxutils import escape
for lang,D in (('rus',RU),('eng',EN)):
    out='<?xml version="1.0" encoding="windows-1251"?>\n<string_table>\n'
    for k,v in D.items(): out+=f'\t<string id="{k}">\n\t\t<text>{escape(v)}</text>\n\t</string>\n'
    out+='</string_table>\n'
    open(f'mod/gamedata/configs/text/{lang}/ui_st_ostthermem.xml','wb').write(out.encode('cp1251'))
print('ok')
