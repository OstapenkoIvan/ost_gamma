#!/usr/bin/env python3
# Тексты Ost Profiler: mod/gamedata/configs/text/{rus,eng}/ui_st_ostprof.xml (cp1251). Запуск из src/prof.
# v1.3: словари собраны из XML v1.2 (в старом texts.py не было строк on/ab) + строки Core.
from xml.sax.saxutils import escape
import os
RU = {
'ui_mcm_menu_ostprof': 'Ost — Профайлер',
'ui_mcm_ostprof_title': 'Ost — Профайлер скриптов',
'ui_mcm_ostprof_enable': 'Включить замер',
'ui_mcm_ostprof_enable_desc': 'Замеряет время каждого обработчика скриптовых колбэков и очередей таймер-событий. Пока включено, сам замер немного нагружает игру — для обычной игры держите выключенным. Выключение полностью возвращает оригинальный код.',
'ui_mcm_ostprof_report_min': 'Авто-отчёт, мин',
'ui_mcm_ostprof_report_min_desc': 'Каждые N минут реального времени пишет отчёт в файл ost_profiler_report.txt в папке appdata (рядом с логами) и дописывает его в ost_profiler_history.txt. 0 — только по кнопке.',
'ui_mcm_ostprof_top': 'Строк в отчёте',
'ui_mcm_ostprof_top_desc': 'Сколько самых тяжёлых обработчиков попадёт в файл отчёта.',
'ui_mcm_ostprof_log_top': 'Строк в логе',
'ui_mcm_ostprof_log_top_desc': 'Сколько строк краткой сводки дублировать в лог игры. 0 — только заголовок.',
'ui_mcm_ostprof_notify': 'Уведомления',
'ui_mcm_ostprof_notify_desc': 'Короткое сообщение на экране при включении, выключении и записи отчёта.',
'ui_mcm_ostprof_key': 'Кнопка «записать отчёт»',
'ui_mcm_ostprof_key_desc': 'Записывает отчёт сразу. По умолчанию не назначена.',
'ui_mcm_ostprof_btn_write': 'Записать отчёт сейчас',
'ui_mcm_ostprof_btn_write_desc': 'Пишет отчёт за время с начала замера или последнего сброса. Работает, только когда замер включён.',
'ui_mcm_ostprof_btn_reset': 'Сбросить статистику',
'ui_mcm_ostprof_btn_reset_desc': 'Начинает замер заново. Удобно сбросить после загрузки уровня, чтобы загрузочные всплески не попадали в отчёт.',
'st_ostprof_on': 'Профайлер: замер включён',
'st_ostprof_off': 'Профайлер: замер выключен',
'st_ostprof_written': 'Профайлер: отчёт записан (appdata/ost_profiler_report.txt)',
'st_ostprof_write_fail': 'Профайлер: не удалось записать файл, сводка в логе',
'st_ostprof_reset': 'Профайлер: статистика сброшена',
'ui_mcm_ostprof_on': 'Замер включён (стартует сам)',
'ui_mcm_ostprof_on_desc': 'Замер начинается сам при загрузке сейва и каждые N минут пишет отчёт в ost_profiler_report.txt и ost_profiler_history.txt (папка appdata). Сам замер добавляет около 0,05 мс на кадр. Выключение полностью возвращает оригинальный код.',
'ui_mcm_ostprof_ab': 'A/B-тест Ost Perf',
'ui_mcm_ostprof_ab_desc': 'Окна замера идут попеременно: Ost Perf выключен, потом включён, и так далее (длина окна - «отчёт каждые N минут»). Настройки Ost Perf в MCM при этом не трогаются, переключение временное. Сравнение средних пишется в ost_profiler_ab.txt. Выключите галку - Ost Perf вернётся к своим настройкам.',
}
EN = {
'ui_mcm_menu_ostprof': 'Ost — Profiler',
'ui_mcm_ostprof_title': 'Ost — Script profiler',
'ui_mcm_ostprof_enable': 'Enable profiling',
'ui_mcm_ostprof_enable_desc': 'Measures the time of every script callback handler and of the time event queues. Profiling itself adds a small load, keep it off for normal play. Turning it off fully restores the original code.',
'ui_mcm_ostprof_report_min': 'Auto report, min',
'ui_mcm_ostprof_report_min_desc': 'Every N minutes of real time writes a report to ost_profiler_report.txt in the appdata folder (next to the logs) and appends it to ost_profiler_history.txt. 0 = only on demand.',
'ui_mcm_ostprof_top': 'Report rows',
'ui_mcm_ostprof_top_desc': 'How many of the heaviest handlers go into the report file.',
'ui_mcm_ostprof_log_top': 'Log rows',
'ui_mcm_ostprof_log_top_desc': 'How many summary rows to copy into the game log. 0 = header only.',
'ui_mcm_ostprof_notify': 'Notifications',
'ui_mcm_ostprof_notify_desc': 'Short on-screen message when profiling starts, stops and a report is written.',
'ui_mcm_ostprof_key': '"Write report" key',
'ui_mcm_ostprof_key_desc': 'Writes a report immediately. Unbound by default.',
'ui_mcm_ostprof_btn_write': 'Write report now',
'ui_mcm_ostprof_btn_write_desc': 'Writes a report covering the time since profiling started or was last reset. Works only while profiling is on.',
'ui_mcm_ostprof_btn_reset': 'Reset statistics',
'ui_mcm_ostprof_btn_reset_desc': 'Starts measuring from scratch. Useful right after a level load so loading spikes stay out of the report.',
'st_ostprof_on': 'Profiler: on',
'st_ostprof_off': 'Profiler: off',
'st_ostprof_written': 'Profiler: report written (appdata/ost_profiler_report.txt)',
'st_ostprof_write_fail': 'Profiler: could not write the file, summary is in the log',
'st_ostprof_reset': 'Profiler: statistics reset',
'ui_mcm_ostprof_on': 'Profiling on (starts by itself)',
'ui_mcm_ostprof_on_desc': 'Profiling starts by itself on save load and every N minutes writes ost_profiler_report.txt and ost_profiler_history.txt (appdata folder). Profiling adds about 0.05 ms per frame. Turning it off fully restores the original code.',
'ui_mcm_ostprof_ab': 'Ost Perf A/B test',
'ui_mcm_ostprof_ab_desc': 'Measurement windows alternate: Ost Perf off, then on, and so on (window length = "report every N minutes"). Ost Perf MCM settings are not changed, the switch is temporary. The comparison of averages goes to ost_profiler_ab.txt. Untick to return Ost Perf to its own settings.',
}
RU.update({
'ui_mcm_ostprof_title': 'Ost — Профайлер скриптов (на Ost Core)',
'st_ostprof_no_core': 'Профайлер: нужен мод Ost Core 0.1 (интерфейс 1) — замер выключен',
})
EN.update({
'ui_mcm_ostprof_title': 'Ost — Script profiler (on Ost Core)',
'st_ostprof_no_core': 'Profiler: needs the Ost Core 0.1 mod (interface 1) - profiling is off',
})
assert set(RU) == set(EN)
for lang, D in (('rus', RU), ('eng', EN)):
    d = f'mod/gamedata/configs/text/{lang}'
    os.makedirs(d, exist_ok=True)
    x = '<?xml version="1.0" encoding="windows-1251"?>\n<string_table>\n' + ''.join(
        f'\t<string id="{k}">\n\t\t<text>{escape(v)}</text>\n\t</string>\n' for k, v in D.items()) + '</string_table>\n'
    open(f'{d}/ui_st_ostprof.xml', 'wb').write(x.encode('cp1251'))
print(len(RU), len(EN))
