import os
R={
"ui_mcm_menu_ostperf":"Ost — Ускорение скриптов",
"ui_mcm_ostperf_title":"Ost — Ускорение скриптов",
"ui_mcm_ostperf_cache":"Кэш порядка обработчиков",
"ui_mcm_ostperf_cache_desc":"Игра при каждой рассылке события заново сортирует список обработчиков. С кэшем список сортируется один раз и пересобирается только при изменении. Порядок вызова тот же.",
"ui_mcm_ostperf_selfcheck":"Самопроверка кэша",
"ui_mcm_ostperf_selfcheck_desc":"Раз в две секунды сверяет кэш с настоящим списком. При расхождении кэш выключается до конца сессии и пишет строку в лог.",
"ui_mcm_ostperf_guards":"Быстрая проверка охранников баз",
"ui_mcm_ostperf_guards_desc":"Заменяет медленный перебор всех охранников в Guards Spawner на поиск по таблице. Поведение охранников то же.",
"ui_mcm_ostperf_speed":"Не пересчитывать ту же скорость",
"ui_mcm_ostperf_speed_desc":"Скорость игрока пересчитывается только когда множитель действительно изменился.",
}
E_={
"ui_mcm_menu_ostperf":"Ost - Script Speedups",
"ui_mcm_ostperf_title":"Ost - Script Speedups",
"ui_mcm_ostperf_cache":"Handler order cache",
"ui_mcm_ostperf_cache_desc":"The game re-sorts the handler list on every event dispatch. With the cache the list is sorted once and rebuilt only when it changes. Call order stays the same.",
"ui_mcm_ostperf_selfcheck":"Cache self-check",
"ui_mcm_ostperf_selfcheck_desc":"Every two seconds compares the cache with the real list. On a mismatch the cache turns itself off for the session and writes a log line.",
"ui_mcm_ostperf_guards":"Fast base guard check",
"ui_mcm_ostperf_guards_desc":"Replaces the slow scan over all guards in Guards Spawner with a table lookup. Guard behaviour stays the same.",
"ui_mcm_ostperf_speed":"Skip unchanged speed updates",
"ui_mcm_ostperf_speed_desc":"Player speed is recalculated only when a multiplier really changes.",
}
def w(lang,d):
    s='<?xml version="1.0" encoding="windows-1251"?>\n<string_table>\n'
    for k,v in d.items(): s+=f'\t<string id="{k}">\n\t\t<text>{v}</text>\n\t</string>\n'
    s+='</string_table>\n'
    p=f'ost_perf/gamedata/configs/text/{lang}/ui_st_ostperf.xml'
    open(p,'w',encoding='cp1251',newline='\r\n').write(s)
w('rus',R); w('eng',E_)
