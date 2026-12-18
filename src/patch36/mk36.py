import sys
P='mod/gamedata/scripts/'
def edit(fn, pairs, enc='utf-8'):
    s=open(fn,encoding=enc,errors='surrogateescape').read()
    for a,b in pairs:
        assert s.count(a)==1,(fn,a[:60],s.count(a)); s=s.replace(a,b)
    open(fn,'w',encoding=enc,errors='surrogateescape',newline='').write(s)
edit(P+'visual_memory_manager.script',[
("--== Night Stealth Fix v3.5: настройки","--== Night Stealth Fix v3.6: настройки"),
("""	night_enable = true, night_from = 21, night_to = 5,
""","""	night_enable = true, night_from = 21, night_to = 5,
	dark_light = true, dark_lum = 0.15, dusk_from = 18, dawn_to = 8,
"""),
("""local HALF_FOV = 87.5            -- половина eye_fov = 175 (GAMMA NPCs Faster Reactions)
""","""local HALF_FOV = 87.5            -- половина eye_fov = 175 (GAMMA NPCs Faster Reactions)

-- NSF v3.6: сумерки по свету погоды. В часы между dusk_from и началом ночи (вечер)
-- и между концом ночи и dawn_to (утро) темно, если свет погоды (lights_lum) ниже dark_lum.
-- Днём и ночью по часам решают часы, как раньше. Значение света кэшируется на 1 с.
local dark_t, dark_v = -1000000, false
function nsf_twilight_dark(hrs)
	if not C.dark_light then return false end
	if level_weathers and level_weathers.bLevelUnderground then return false end
	if not (hrs >= C.dusk_from or hrs < C.dawn_to) then return false end
	local t = time_global()
	if t - dark_t >= 1000 then
		dark_t = t
		local ok, l = pcall(lights_lum)
		dark_v = ok and type(l) == "number" and l < C.dark_lum or false
	end
	return dark_v
end
"""),
("""	is_night = michiko_patch and is_night_michiko or is_night
""","""	is_night = michiko_patch and is_night_michiko or is_night
	is_night = is_night or nsf_twilight_dark(hrs)
"""),
("""		local hrs_d = level.get_time_hours()
		local dark = (C.night_from > C.night_to) and (hrs_d >= C.night_from or hrs_d < C.night_to) or (hrs_d >= C.night_from and hrs_d < C.night_to)
""","""		local hrs_d = level.get_time_hours()
		local dark = (C.night_from > C.night_to) and (hrs_d >= C.night_from or hrs_d < C.night_to) or (hrs_d >= C.night_from and hrs_d < C.night_to)
		dark = dark or nsf_twilight_dark(hrs_d + level.get_time_minutes() / 60)
"""),
])
edit(P+'nsf_mcm.script',[
("-- Night Stealth Fix v2:","-- Night Stealth Fix v3.6:"),
("""		{ id = "night_range_alert", type = "track", val = 2, min = 20, max = 300, step = 5, def = 150 },
""","""		{ id = "night_range_alert", type = "track", val = 2, min = 20, max = 300, step = 5, def = 150 },
		{ id = "hdr_dark", type = "desc", text = "ui_mcm_nsf_hdr_dark" },
		{ id = "dark_light", type = "check", val = 1, def = true },
		{ id = "dark_lum", type = "track", val = 2, min = 0.05, max = 0.4, step = 0.01, def = 0.15 },
		{ id = "dusk_from", type = "track", val = 2, min = 16, max = 21, step = 1, def = 18 },
		{ id = "dawn_to", type = "track", val = 2, min = 5, max = 10, step = 1, def = 8 },
"""),
])
T={'rus':[("hdr_dark","Сумерки: темно по свету погоды, а не по часам (вечер и утро; влияет и на ночную кривую, и на ночной предел)"),
 ("dark_light","Сумерки по свету погоды"),("dark_lum","Порог темноты (свет погоды ниже — темно)"),
 ("dusk_from","Вечерние сумерки с (час)"),("dawn_to","Утренние сумерки до (час)")],
 'eng':[("hdr_dark","Twilight: dark by weather light, not by clock (evening and morning; affects both the night curve and the night range cap)"),
 ("dark_light","Twilight by weather light"),("dark_lum","Darkness threshold (weather light below it = dark)"),
 ("dusk_from","Evening twilight from (hour)"),("dawn_to","Morning twilight until (hour)")]}
for lang,rows in T.items():
    fn=f'mod/gamedata/configs/text/{lang}/ui_st_nsf_mcm.xml'
    s=open(fn,encoding='cp1251').read()
    add=''.join(f'\t<string id="ui_mcm_nsf_{k}">\n\t\t<text>{v}</text>\n\t</string>\n' for k,v in rows)
    assert s.count('</string_table>')==1
    s=s.replace('</string_table>',add+'</string_table>')
    open(fn,'w',encoding='cp1251',newline='').write(s)
print('ok')
