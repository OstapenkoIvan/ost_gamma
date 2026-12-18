import json,re,math
t={x['sec']:x for x in json.load(open('/tmp/tasks.json'))}; d=json.load(open('/tmp/rus.json'))
E=1.1
bases=[('Кордон',0.7,[('Сидорович','esc_m_trader'),('Волк','esc_2_12_stalker_wolf'),('Фанат','esc_2_12_stalker_fanat')]),
('Болота',0.8,[('Холод (лидер ЧН)','mar_smart_terrain_base_stalker_leader_marsh'),('Библиотекарь','mar_base_stalker_barmen'),('Спора','mar_base_owl_stalker_trader')]),
('Бар',0.8,[('Бармен','bar_visitors_barman_stalker_trader'),('Генерал Воронин','bar_dolg_leader'),('Полковник Петренко','bar_dolg_general_petrenko_stalker')]),
('Янтарь',1.0,[('Профессор Сахаров','yan_stalker_sakharov'),('Доцент Семёнов','yan_ecolog_semenov')]),
('Армейские склады',1.25,[('Лукаш','mil_smart_terrain_7_7_freedom_leader_stalker'),('Скряга','mil_smart_terrain_7_10_freedom_trader_stalker')]),
('Затон',1.45,[('Борода','zat_a2_stalker_barmen')]),
('Юпитер',1.45,[('Гарин','jup_b6_scientist_tech'),('Зверобой','jup_b220_trapper')])]
def r50(v): return int(round(v/50.0))*50
def fmt(v): return f'{v:,}'.replace(',',' ')
rows=[]
for b,M,gs in bases:
    rows.append(f'| **{b} — ×{M}** | | | | |')
    for gn,pre in gs:
        for i in range(1,12):
            s=f'{pre}_task_{i}'
            if s not in t: continue
            x=t[s]; oc=x['oc']
            nm=d.get(s+'_name','без названия').replace('|','/')
            if '%s' in nm: nm=nm.split(':')[0]
            rep=x['rep']; rp='разово' if rep in (None,'0') else f'{int(rep)/3600:g} ч'
            m=re.search(r'reward_random_money\((\d+):(\d+)\)',oc) or re.search(r'reward_money\((\d+)\)',oc)
            if m:
                lo=int(m.group(1)); hi=int(m.group(len(m.groups())))
                mult=M if 'reward_random_money' in m.group(0) else 1
                rows.append(f'| {gn} | {nm} | {fmt(lo)}–{fmt(hi)} | **{fmt(r50(lo*E*mult))}–{fmt(r50(hi*E*mult))}** | {rp} |' if lo!=hi else f'| {gn} | {nm} | {fmt(lo)} | **{fmt(r50(lo*E*mult))}** | {rp} |')
                continue
            m=re.search(r'reward_random_money_by_dist\([^:]+:(\d+):(\d+):([\d.]+)\)',oc)
            if m:
                lo,hi,k=int(m.group(1)),int(m.group(2)),float(m.group(3))
                rows.append(f'| {gn} | {nm} (доставка) | {fmt(lo)}–{fmt(hi)} | {fmt(r50(lo*E))}–{fmt(r50(hi*E))} + {int(k*100)}% за каждый переход | {rp} |'); continue
            m=re.search(r'fetch_reward_and_remove\([^:)]+(?::([\d.]+))?\)',oc)
            if m and m.group(1):
                rows.append(f'| {gn} | {nm} (принести) | цена × сост.² × {m.group(1)} | см. формулу ниже | {rp} |')
open('/tmp/pay_rows.md','w').write('\n'.join(rows)); print(len(rows))
