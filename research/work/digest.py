import re,sys,json,collections
sys.path.insert(0,'/home/claude/audit/work')
import luafn
subs=json.load(open('subs.json'))
cb=sys.argv[1]; depth=int(sys.argv[2]) if len(sys.argv)>2 else 1
out=open(f'digest_{cb}.txt','w',encoding='utf-8')
cache={}
def P(path):
    if path not in cache: cache[path]=luafn.parse(path)
    return cache[path]
def findfn(funcs,name):
    name=name.split('.')[-1].split(':')[-1]
    c=[f for f in funcs if f['name'] and f['name'].split('.')[-1].split(':')[-1]==name]
    # prefer top-level
    c.sort(key=lambda f:f['depth'])
    return c
CALL=re.compile(r'(?<![\.\:\w])([A-Za-z_]\w*)\s*\(')
KW={'if','for','while','function','return','and','or','not','local','elseif','then','do','end','until','repeat','print','printf','pairs','ipairs','type','tostring','tonumber','math','string','table','time_global','alife','vector','level','game','db','device','get_hud','get_console','select','next','unpack','rawget','rawset','setmetatable','getmetatable','IsStalker','IsMonster','IsWeapon','ini_sys','SYS_GetParam','ini_file','alife_object','get_object_by_id','clamp','round','empty_table','is_empty','size_table','strformat','str_explode','parse_list','collect_section','utils_data','get_story_object','get_story_object_id','character_community','system_ini','RegisterScriptCallback','UnregisterScriptCallback','SendScriptCallback','CreateTimeEvent','RemoveTimeEvent','ResetTimeEvent','exec_console_cmd','IsMoveState','actor_menu','news_manager','xr_logic','utils_item','utils_obj','utils_xml','ui_mcm','ui_options','hide_hud_inventory','distance_between','distance_between_safe','random_choice','dup_table','copy_table','iempty_table','spairs','printe','callstack','assert','error','pcall','xpcall','require','bit_and','bit_or','bit','IsInvbox','IsArtefact','IsOutfit','IsHeadgear','IsItem','IsAmmo','IsGrenade','IsLauncher','IsMelee','IsPistol','IsRifle','IsShotgun','IsSniper','IsExplosive','IsBolt','IsKnife','IsBinocular','IsAnomaly','IsTrader','IsCar','IsHelicopter','IsRestrictor','IsFood','IsMedicine','IsDrink','IsSurvivalMode','IsWarfare','IsStoryMode','IsAzazelMode','IsHardcoreMode','IsAgonyMode','IsTimerMode','IsCampfireMode','IsTestMode','IsImportantSave','IsWounded','IsPlayerStash','IsNPC','GetEvent','SetEvent','has_alife_info','give_info','disable_info','save_var','load_var','se_save_var','se_load_var','get_time_elapsed','set_time_elapsed','FileExists','getFS','alife_create','alife_create_item','alife_release','alife_release_id','GetCursorPosition','GetFontSmall','GetFontMedium','GetARGB','Frect','vector2','fcolor','CScriptXmlInit','CUIScriptWnd','CUIStatic','ShowMessage','actor_stats','sim_board','sim_objects','game_relations','xr_conditions','xr_effects','z_item_icon_info','lower_string','trim','vec_to_str','str_to_vec','sound_object','particles_object','hit','color','fvector','GetFireDir','get_actor_true_community','get_player_level_id','start_game_timer_event','ui_item','SetHudMsg','actor_on_update','weather','level_weathers','surge_manager','psi_storm_manager','game_setup','axr_main','ctime_to_table','ctime_to_t','set_current_time','GetRealTime','MAX','MIN','demonized_time_events','nextTick','throttle','hud_adjust','bone_cam','Unbind_DIK','tg','gt','DEBUG','DBG','_G'}
total=0
for s in sorted(subs.get(cb,[]),key=lambda s:s['file']):
    lines,cl,funcs=P(s['path'])
    h=s['handler']
    out.write(f"\n{'='*100}\n## {s['file']}  [{s['mod']}]  reg@{s['line']}  handler={h}\n")
    if h=='self':
        cands=findfn(funcs,cb)
    else:
        cands=findfn(funcs,h)
    if not cands:
        out.write("!! handler body not found in file\n"); continue
    seen=set()
    def dump(f,d):
        global total
        key=(f['start'],f['end'])
        if key in seen: return
        seen.add(key)
        n=f['end']-f['start']+1
        out.write(f"--- {f['name']} L{f['start']}-{f['end']} ({n} lines)\n")
        body=lines[f['start']-1:f['end']]
        if n>140:
            body=body[:110]+[f'   ... [{n-130} lines cut] ...']+body[-20:]
        for i,b in enumerate(body): out.write(b.rstrip('\r')+'\n')
        total+=len(body)
        if d<=0: return
        txt='\n'.join(cl[f['start']:f['end']])
        for m in CALL.finditer(txt):
            nm=m.group(1)
            if nm in KW: continue
            for g in findfn(funcs,nm)[:1]:
                if g['depth']==0 and g is not f: dump(g,d-1)
    dump(cands[0],depth)
out.close(); print(cb,len(subs.get(cb,[])),'lines',total)
