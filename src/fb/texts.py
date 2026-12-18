from xml.sax.saxutils import escape
F=[("stalker","Сталкеры","Loners"),("bandit","Бандиты","Bandits"),("dolg","Долг","Duty"),("freedom","Свобода","Freedom"),("csky","Чистое небо","Clear Sky"),("ecolog","Учёные","Ecologists"),("killer","Наёмники","Mercenaries"),("army","Военные","Military"),("renegade","Ренегаты","Renegades"),("monolith","Монолит","Monolith"),("isg","ИИГ","UNISG"),("greh","Грех","Sin"),("zombied","Зомбированные","Zombified")]
G={"bandit":(1,1.1,1),"monolith":(0.8,0.9,0.8),"isg":(0.7,0.65,0.45),"greh":(0.3,0.9,0.3),"zombied":(0.6,1,0.6)}
def n(x): return f"{x:g}"
RU={'ui_mcm_menu_ostfb':'Ost — Баланс фракций','ui_mcm_ostfb_title':'Ost — Урон и пробитие по фракциям',
'ui_mcm_ostfb_enable':'Включить','ui_mcm_ostfb_enable_desc':'Выключено — урон и пробитие точно как в GAMMA. Включено — действуют ползунки ниже.',
'st_ostfb_not_active':'Ost — Баланс фракций не работает: файл grok_bo.script перекрыт другим модом. Поставьте Ost-мод ниже G.A.M.M.A. Close Quarter Combat в списке модов.'}
EN={'ui_mcm_menu_ostfb':'Ost — Faction Balance','ui_mcm_ostfb_title':'Ost — Damage and penetration by faction',
'ui_mcm_ostfb_enable':'Enable','ui_mcm_ostfb_enable_desc':'Off: damage and penetration exactly as in GAMMA. On: the sliders below apply.',
'st_ostfb_not_active':'Ost — Faction Balance is not active: grok_bo.script is overridden by another mod. Place the Ost mod below G.A.M.M.A. Close Quarter Combat in the mod list.'}
for f,ru,en in F:
    d,p,e=G.get(f,(1,1,1))
    RU[f'ui_mcm_ostfb_{f}_pen']=f'{ru}: пробитие'
    RU[f'ui_mcm_ostfb_{f}_pen_desc']=f'Множитель пробития пули по этой фракции. 1 — без изменений. В GAMMA: {n(p)}.'
    RU[f'ui_mcm_ostfb_{f}_dmg']=f'{ru}: урон по ним'
    RU[f'ui_mcm_ostfb_{f}_dmg_desc']=f'Множитель урона пуль. 0,5 — то же, что вдвое больше здоровья. В GAMMA: {n(d)}.'
    RU[f'ui_mcm_ostfb_{f}_expl']=f'{ru}: урон от взрывов'
    RU[f'ui_mcm_ostfb_{f}_expl_desc']=f'Множитель урона гранат и взрывов. В GAMMA: {n(e)}.'
    EN[f'ui_mcm_ostfb_{f}_pen']=f'{en}: penetration'
    EN[f'ui_mcm_ostfb_{f}_pen_desc']=f'Bullet penetration multiplier against this faction. 1 = unchanged. GAMMA: {n(p)}.'
    EN[f'ui_mcm_ostfb_{f}_dmg']=f'{en}: damage taken'
    EN[f'ui_mcm_ostfb_{f}_dmg_desc']=f'Bullet damage multiplier. 0.5 equals double health. GAMMA: {n(d)}.'
    EN[f'ui_mcm_ostfb_{f}_expl']=f'{en}: explosive damage'
    EN[f'ui_mcm_ostfb_{f}_expl_desc']=f'Grenade and explosion damage multiplier. GAMMA: {n(e)}.'
for lang,D in (('rus',RU),('eng',EN)):
    out='<?xml version="1.0" encoding="windows-1251"?>\n<string_table>\n'
    for k,v in D.items(): out+=f'\t<string id="{k}">\n\t\t<text>{escape(v)}</text>\n\t</string>\n'
    out+='</string_table>\n'
    open(f'mod/gamedata/configs/text/{lang}/ui_st_ostfb.xml','wb').write(out.encode('cp1251'))
print(len(RU))
