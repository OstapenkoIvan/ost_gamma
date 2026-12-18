AC_ID=0; local T=0; function time_global() T=T+200; return T end
game={translate_string=function(s) return ({st_nsfhud_m="m",st_nsfhud_bullet="P",st_nsfhud_head="H",st_nsfhud_body="B"})[s] or s end}
local cbs={}; function RegisterScriptCallback(n,f) cbs[n]=f end
local function class(name) return function(base) local c={}; c.__index=c; _G[name]=setmetatable(c,{__call=function(cls) local o=setmetatable({},cls); o:__init(); return o end}) end end
_G.class=class; CUIScriptWnd={}; function super() end
local function wnd() local w={txt="",pos=nil}; function w:SetText(t) self.txt=t end; function w:SetWndPos(p) self.pos=p end; return w end
function CScriptXmlInit() return {ParseFile=function() end, InitTextWnd=function() return wnd() end} end
function vector2() return {set=function(_,x,y) return {x=x,y=y} end} end
HUDLIST={}; function get_hud() return {AddDialogToRender=function(_,h) HUDLIST[1]=h end, RemoveDialogToRender=function() HUDLIST[1]=nil end} end
utils_xml={screen_ratio=function() return 0.75 end}
function ini_file(n) return {
 section_exist=function() return true end,
 r_string_ex=function(_,sec,k)
   if k=="model_path" then return "x.ltx" elseif k=="bones_protection_sect" then return "stalker_bandit" elseif k=="head_profile" then return "head_damage_00"
   elseif k=="bone_profile" then return "body_damage_025" elseif k=="ap_scale" then return "0.75"
   elseif sec=="head_damage_00" then return "1, 0.0" elseif sec=="body_damage_025" then return "1, 0.25" end end } end
function str_explode(s,d) local t={} for p in s:gmatch("[^,]+") do t[#t+1]=p end return t end
ini_sys={r_float_ex=function(_,sec,k) return ({k_ap=0.014,k_air_resistance=0.05})[k] end, r_string_ex=function() return nil end}
utils_item={get_ammo=function() return {"ammo_9x18_fmj"} end}
function se_load_var() return nil end
alife_storage_manager={get_state=function() return {diff_game={type=2}} end}
function IsWeapon() return true end; function IsMelee() return false end
function IsStalker(o) return o and o.st end; function IsMonster(o) return o and o.mon end
function character_community(o) return o.comm end
local npc={st=true,comm="bandit"}; function npc:alive() return true end; function npc:id() return 5 end; npc.alive=npc.alive
function npc:get_visual_name() return "v1" end; function npc:position() return {} end
WPN={section=function() return "wpn_pm" end,id=function() return 9 end,get_ammo_type=function() return 0 end,weapon_is_silencer=function() return false end,name=function() return "w" end}
db={actor={active_item=function() return WPN end, position=function() return {distance_to=function() return 38 end} end}}
TARGET=npc; level={get_target_obj=function() return TARGET end, get_target_dist=function() return 38 end}
grok_bo={custom_bone_value={},snipers={},integrated_silencer={}}
dofile("mod/gamedata/scripts/ost_target_hud_mcm.script")
on_game_start(); cbs.actor_on_first_update()
local H=HUDLIST[1]
cbs.actor_on_update(); print("dist:", H.dist.txt, H.dist.pos and string.format("%.1f,%.1f",H.dist.pos.x,H.dist.pos.y)); print("info:", H.info.txt, H.info.pos and string.format("%.1f,%.1f",H.info.pos.x,H.info.pos.y))
grok_bo.custom_bone_value["5_11"]=0.12; cbs.actor_on_update(); print("after armor worn to 12:", H.info.txt)
TARGET={mon=true}; function TARGET:alive() return true end; function TARGET:id() return 6 end; TARGET.alive=TARGET.alive; TARGET.position=npc.position
cbs.actor_on_update(); print("mutant: dist",H.dist.txt,"info",H.info.txt)
TARGET=nil; cbs.actor_on_update(); print("no target:", "["..H.dist.txt.."]", "["..H.info.txt.."]")
TARGET=npc; grok_bo.custom_bone_value={}
MCMV={dist_pos=1, info_pos=1}; ui_mcm={get=function(k) return MCMV[k:gsub("nsfhud/","")] end}
cbs.mcm_option_change(); cbs.actor_on_update()
print("LEFT dist:", H.dist.txt, string.format("%.1f,%.1f",H.dist.pos.x,H.dist.pos.y)); print("LEFT info:", H.info.txt, string.format("%.1f,%.1f",H.info.pos.x,H.info.pos.y))
MCMV={dist_pos=0, info_pos=1, armor_enable=false}; cbs.mcm_option_change(); cbs.actor_on_update()
print("mixed, armor off: dist", string.format("%.1f,%.1f",H.dist.pos.x,H.dist.pos.y), "info", H.info.txt, string.format("%.1f,%.1f",H.info.pos.x,H.info.pos.y))
MCMV={color=false}; cbs.mcm_option_change(); cbs.actor_on_update(); print("no color:", "["..H.dist.txt.."]", "["..H.info.txt.."]")
MCMV={color=false, armor_enable=false}; cbs.mcm_option_change(); cbs.actor_on_update(); print("no color, no armor:", "["..H.info.txt.."]")
