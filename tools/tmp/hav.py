src=open('/home/claude/scripts/armor2.py').read(); src=src[:src.rindex('res=[]')]
exec(src)
for s in ['merc_exolight_outfit','specops_merc_outfit','merc_scientific_outfit','nbc_merc_outfit','stalker_drought_outfit','ecolog_outfit_white']:
    k=ocoll(s); print(s, 'helmet_avaliable=',k.get('helmet_avaliable'), 'cost',k.get('cost'))
for s in ['helm_spartan','helm_metro','helm_exo','helm_battle','helm_tactic','helm_protective']:
    k=ocoll(s); print(s, k.get('cost'), k.get('upgrades','')[:60])
