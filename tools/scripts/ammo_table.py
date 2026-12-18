# Таблицы патронов для docs/gear/ammo_armor.md: множитель урона, пробитие (k_ap×1000), падение по дистанции (grok_bo.script:877).
exec(open('/home/claude/scripts/ures2.py').read())
R=[('9×18','ammo_9x18_fmj','ammo_9x18_ap','ammo_9x18_pmm'),('9×19','ammo_9x19_fmj','ammo_9x19_ap','ammo_9x19_pbp'),('9×21 СП-10',None,'ammo_9x21_sp10',None),
('7.62×25 П / ПС','ammo_7.62x25_p','ammo_7.62x25_ps',None),('.45 ACP FMJ / Hydra-shock','ammo_11.43x23_fmj',None,'ammo_11.43x23_hydro'),('.357',None,None,'ammo_357_hp_mag'),
('5.7×28 SS195 / SS190','ammo_5.7x28_ss195','ammo_5.7x28_ss190',None),('4.6×30','ammo_4.6x30_fmj',None,None),
('5.45×39','ammo_5.45x39_fmj','ammo_5.45x39_ap','ammo_5.45x39_ep'),('5.56×45 (AP = EPR)','ammo_5.56x45_fmj','ammo_5.56x45_ap','ammo_5.56x45_ss190'),
('7.62×39','ammo_7.62x39_fmj','ammo_7.62x39_ap',None),('9×39','ammo_9x39_pab9','ammo_9x39_ap',None),('7.62×51','ammo_7.62x51_fmj','ammo_7.62x51_ap',None),
('7.62×54R 7Н1 / 7Н14','ammo_7.62x54_7h1','ammo_7.62x54_7h14',None),('7.62×54R бронебойный',None,'ammo_7.62x54_ap',None),('7.62×54R лента ПКМ','ammo_pkm_100',None,None),
('7.92×57','ammo_7.92x33_fmj','ammo_7.92x33_ap',None),('12.7×55','ammo_12.7x55_fmj','ammo_12.7x55_ap',None),('.338 Lapua Magnum',None,'ammo_magnum_300',None),
('.338 Federal (охотничий)',None,None,'ammo_338_federal'),('.50 BMG',None,'ammo_50_bmg',None),
('12×70 картечь','ammo_12x70_buck',None,None),('12×76 жакан','ammo_12x76_zhekan',None,None),('12×76 дротик',None,'ammo_12x76_dart',None),('12×76 Bull',None,'ammo_12x76_bull',None)]
def fl(v):
    try: return float(str(v).split(',')[0])
    except: return 0.0
def kv(a): k=coll(a); return fl(k.get('k_hit')),fl(k.get('k_ap')),fl(k.get('k_air_resistance')),int(fl(k.get('buck_shot')) or 1)
def fall(air,d): K=air*0.5/(1-air+0.1); return 1/(1+d/200*K)
D=[0,25,50,75,100,150,200,250]
print('## Таблица 1. Урон и пробитие\n| Калибр | Тип | Множитель урона | Пробитие |\n|---|---|---|---|')
for n,f,a,h in R:
    for t,s in (('FMJ',f),('AP',a),('HP',h)):
        if not s: continue
        hit,ap,air,b=kv(s); print(f'| {n} | {t} | ×{hit:g}'+(f' ×{b} дробин' if b>1 else '')+f' | {ap*1000:g} |')
print('\n## Таблица 2. Пробитие FMJ и AP по дистанции (в скобках — сколько % осталось от пробития в упор)\n| Калибр | Тип | '+' | '.join(f'{d} м' for d in D)+' |\n|---|---|'+'---|'*len(D))
for n,f,a,h in R:
    for t,s in (('FMJ',f),('AP',a)):
        if not s: continue
        hit,ap,air,b=kv(s); print(f'| {n} | {t} | '+' | '.join((f'{ap*1000*fall(air,d):.0f}'+('' if d==0 else f' ({fall(air,d)*100:.0f}%)')) for d in D)+' |')
