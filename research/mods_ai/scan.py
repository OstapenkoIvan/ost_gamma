# Классифицирует файлы включённых модов по отношению к ИИ. Вывод: mods_ai/scan.tsv (mod, category, path)
import os,re,sys,json
MODS='/home/claude/user_gamma/gamma/mods'
enabled=[l.rstrip('\r\n') for l in open('/tmp/enabled.txt',encoding='utf-8')]
SCRIPT_AI=re.compile(r'^(xr_|sr_|state_|visual_memory|danger|combat|ai_|npc_|se_stalker|se_monster|sim_|smart_|squad|axr_beh|axr_turn|axr_trade|stalker|rx_|grok_|death_manager|release_body|bind_stalker|bind_monster|surge|psi_storm|game_relations|xrs_|wounded|heli|mob_|tasks_|dialogs|companion|guide|loot|grenade|gameplay|alife|txr_|tb_|warfare|dynamic_|faction|rank|ranks|lua_help|_g\.|callbacks|utils_obj|item_|weapon|wpn|bullet|ballist|hit|damage|armor|outfit)')
def cat(p):
    pl=p.lower(); b=os.path.basename(pl)
    if pl.endswith('.script'):
        return 'script' if SCRIPT_AI.match(b) else 'script_other'
    if '/creatures/' in pl or 'm_stalker' in b or 'ai_tweaks' in pl or '/ai/' in pl: return 'cfg_ai'
    if 'character_desc' in b or 'npc_profile' in b or 'specific_characters' in b: return 'cfg_chars'
    if 'loadout' in b: return 'cfg_loadout'
    if 'squad_descr' in b or 'smart_terrain' in pl or '/smart/' in pl or 'simulation' in b: return 'cfg_sim'
    if 'game_relations' in b or 'relations' in b: return 'cfg_rel'
    if '/weapons/' in pl and pl.endswith('.ltx'): return 'cfg_weapon'
    if '/items/' in pl and pl.endswith('.ltx'): return 'cfg_items'
    if '/scripts/' in pl and pl.endswith('.ltx'): return 'cfg_logic'
    if 'materials' in pl: return 'cfg_materials'
    if pl.endswith('.ltx') and ('gameplay' in pl or 'misc' in pl): return 'cfg_misc'
    return None
rows=[]
for prio,m in enumerate(enabled):
    g=os.path.join(MODS,m,'gamedata')
    if not os.path.isdir(g): continue
    for r,_,fs in os.walk(g):
        for f in fs:
            p=os.path.relpath(os.path.join(r,f),g)
            c=cat('/'+p)
            if c: rows.append((prio,m,c,p))
with open('/home/claude/audit/mods_ai/scan.tsv','w') as o:
    for r in rows: o.write('\t'.join(map(str,r))+'\n')
from collections import Counter,defaultdict
per=defaultdict(Counter)
for prio,m,c,p in rows: per[(prio,m)][c]+=1
for (prio,m),cn in sorted(per.items()):
    if any(k in cn for k in ('script','cfg_ai','cfg_logic','cfg_sim','cfg_rel','cfg_chars','cfg_loadout','cfg_materials','cfg_misc')):
        print(prio, m, dict(cn))
