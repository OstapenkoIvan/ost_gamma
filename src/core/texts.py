#!/usr/bin/env python3
# Тексты Ost Core: mod/gamedata/configs/text/{rus,eng}/ui_st_ostcore.xml (cp1251). Запуск из src/core.
from xml.sax.saxutils import escape
import os
RU = {
'ui_mcm_menu_ostcore': 'Ost — Core',
'ui_mcm_ostcore_title': 'Ost — Core: основа модов Ost',
'ui_mcm_ostcore_on': 'Core включён',
'ui_mcm_ostcore_on_desc': 'Общий выключатель. Выключено — все моды Ost, работающие на Core (зонд, профайлер), замолкают, их подписки на события снимаются. Сам Core ничего в игре не меняет.',
'ui_mcm_ostcore_notify': 'Оповещать об ошибках',
'ui_mcm_ostcore_notify_desc': 'Если в моде Ost случилась ошибка, на экране появится сообщение (не чаще раза в минуту на одно место), а подробности с полным стеком лягут в appdata/ost_core_log.txt. Пришлите этот файл.',
'ui_mcm_ostcore_timing': 'Замер времени обработчиков',
'ui_mcm_ostcore_timing_desc': 'Для каждого обработчика модов Ost считает среднее и наибольшее время вызова. Стоит около 0,3 мкс на вызов. Результат — в сводке журнала.',
'ui_mcm_ostcore_stats_min': 'Сводка в журнал, мин',
'ui_mcm_ostcore_stats_min_desc': 'Каждые N минут реального времени пишет в журнал сводку: вызовы, ошибки, время каждого обработчика и шага. 0 — только при выходе и по кнопке.',
'ui_mcm_ostcore_flush_sec': 'Запись файлов, сек',
'ui_mcm_ostcore_flush_sec_desc': 'Как часто накопленные строки модов Ost пишутся в файлы. Кроме того, всё пишется при сохранении, смене уровня, выходе и фатальной ошибке Lua.',
'ui_mcm_ostcore_err_off': 'Снимать после ошибок подряд',
'ui_mcm_ostcore_err_off_desc': 'Если обработчик ошибся столько раз подряд, Core перестаёт его вызывать до перезагрузки. 0 — не снимать никогда (по умолчанию).',
'ui_mcm_ostcore_debug': 'Подробный журнал',
'ui_mcm_ostcore_debug_desc': 'Пишет в журнал отладочные строки модов Ost. Для обычной игры не нужно.',
'ui_mcm_ostcore_btn_stats': 'Записать сводку сейчас',
'ui_mcm_ostcore_btn_stats_desc': 'Пишет сводку статистики в appdata/ost_core_log.txt.',
'ui_mcm_ostcore_btn_check': 'Самопроверка',
'ui_mcm_ostcore_btn_check_desc': 'Повторяет самопроверку и пишет её в журнал appdata/ost_core_log.txt: версии, моды Ost, события, чей код стоит в ключевых функциях, какие моды-режиссёры включены. Работает после загрузки сейва; итог — сообщение на экране после закрытия меню.',
'st_ostcore_handler_error': 'Ost Core: ошибка в «%s», событие %s (раз: %d). Журнал: appdata/ost_core_log.txt',
'st_ostcore_handler_off': 'Ost Core: обработчик «%s» (%s) снят после ошибок подряд',
'st_ostcore_check_warn': 'Ost Core: самопроверка — расхождений: %d. Подробно: appdata/ost_core_log.txt',
'st_ostcore_check_done': 'Ost Core: самопроверка записана, расхождений: %d',
'st_ostcore_stats_written': 'Ost Core: сводка записана в appdata/ost_core_log.txt',
'st_ostcore_iface': 'Ost Core: «%s» рассчитан на другую версию Core — мод выключен',
}
EN = {
'ui_mcm_menu_ostcore': 'Ost — Core',
'ui_mcm_ostcore_title': 'Ost — Core: foundation for Ost mods',
'ui_mcm_ostcore_on': 'Core enabled',
'ui_mcm_ostcore_on_desc': 'Master switch. Off: every Ost mod running on Core (probe, profiler) goes silent and its event subscriptions are removed. Core itself changes nothing in the game.',
'ui_mcm_ostcore_notify': 'Notify about errors',
'ui_mcm_ostcore_notify_desc': 'If an Ost mod hits an error, an on-screen message appears (at most once a minute per place) and the details with the full stack go to appdata/ost_core_log.txt. Send that file.',
'ui_mcm_ostcore_timing': 'Time the handlers',
'ui_mcm_ostcore_timing_desc': 'Measures the average and the largest call time of every Ost mod handler. Costs about 0.3 us per call. The result is in the log summary.',
'ui_mcm_ostcore_stats_min': 'Summary to the log, min',
'ui_mcm_ostcore_stats_min_desc': 'Every N minutes of real time writes a summary to the log: calls, errors, time of every handler and step. 0 = only on exit and by button.',
'ui_mcm_ostcore_flush_sec': 'File writes, s',
'ui_mcm_ostcore_flush_sec_desc': 'How often buffered lines of Ost mods are written to their files. Everything is also written on save, level change, exit and a fatal Lua error.',
'ui_mcm_ostcore_err_off': 'Remove after errors in a row',
'ui_mcm_ostcore_err_off_desc': 'If a handler fails this many times in a row, Core stops calling it until reload. 0 = never (default).',
'ui_mcm_ostcore_debug': 'Verbose log',
'ui_mcm_ostcore_debug_desc': 'Writes debug lines of Ost mods to the log. Not needed for normal play.',
'ui_mcm_ostcore_btn_stats': 'Write summary now',
'ui_mcm_ostcore_btn_stats_desc': 'Writes the statistics summary to appdata/ost_core_log.txt.',
'ui_mcm_ostcore_btn_check': 'Self-check',
'ui_mcm_ostcore_btn_check_desc': 'Repeats the self-check and writes it to appdata/ost_core_log.txt: versions, Ost mods, events, whose code sits in key functions, which director mods are on. Works after a save is loaded; the result is shown on screen once the menu is closed.',
'st_ostcore_handler_error': 'Ost Core: error in "%s", event %s (times: %d). Log: appdata/ost_core_log.txt',
'st_ostcore_handler_off': 'Ost Core: handler "%s" (%s) removed after errors in a row',
'st_ostcore_check_warn': 'Ost Core: self-check found %d mismatch(es). Details: appdata/ost_core_log.txt',
'st_ostcore_check_done': 'Ost Core: self-check written, mismatches: %d',
'st_ostcore_stats_written': 'Ost Core: summary written to appdata/ost_core_log.txt',
'st_ostcore_iface': 'Ost Core: "%s" is built for another Core version - the mod is off',
}
assert set(RU) == set(EN)
for lang, D in (('rus', RU), ('eng', EN)):
    d = f'mod/gamedata/configs/text/{lang}'
    os.makedirs(d, exist_ok=True)
    x = '<?xml version="1.0" encoding="windows-1251"?>\n<string_table>\n' + ''.join(
        f'\t<string id="{k}">\n\t\t<text>{escape(v)}</text>\n\t</string>\n' for k, v in D.items()) + '</string_table>\n'
    open(f'{d}/ui_st_ostcore.xml', 'wb').write(x.encode('cp1251'))
print(len(RU), len(EN))
