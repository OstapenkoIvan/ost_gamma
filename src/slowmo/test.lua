local CLOCK=0
local TF=1
local log={}
CB={}
function time_continual() return CLOCK end
function get_console_cmd(_,n) assert(n=="time_factor"); return string.format("%f",TF) end
function exec_console_cmd(c) local v=tonumber(c:match("time_factor ([%d%.]+)")); assert(v, c); TF=v; table.insert(log,v) end
_GUIs={}
function next_gui() return next(_GUIs) end
WPN={sec="wpn_ak74", scope=false}
local actor={alive=function() return ALIVE end, active_item=function() return WPN.obj end}
ALIVE=true
WPN.rt=0.3; WPN.zoomed=false; WPN.id=101
WPN.obj={section=function() return WPN.sec end, weapon_is_scope=function() return WPN.scope end, id=function() return WPN.id end,
  cast_Weapon=function() return {GetZoomRotateTime=function() return WPN.rt end, IsZoomed=function() return WPN.zoomed end} end}
db={actor=actor}
function IsWeapon(o) return o~=nil end
SPD={}
speed={add_speed=function(k,m,sp,f) SPD[(sp and "s" or "r")]=m end, remove_speed=function(k) SPD={} end}
MCM={}
ui_mcm={get=function(p) return MCM[p:gsub("ostslowmo/","")] end, get_mod_key=function(v) return (MODKEY or 0)==v end, kb_mod_radio="radio_h"}
game={translate_string=function(s) return "S" end}
function RegisterScriptCallback(n,f) CB[n]=f end
local HUDS={}
function get_hud() return {AddDialogToRender=function(_,h) HUDS[h]=true end, RemoveDialogToRender=function(_,h) HUDS[h]=nil end} end
function CScriptXmlInit() return {ParseFile=function() end, InitTextWnd=function() return {SetText=function(self,t) self.t=t end, SetWndPos=function() end} end} end
function vector2() return {set=function(s,x,y) return s end} end
utils_xml={screen_ratio=function() return 0.75 end}
function class(name) return function(base) local c={} c.__index=c setmetatable(c,{__call=function(cls,...) local o=setmetatable({},cls) if o.__init then o:__init(...) end return o end}) _G[name]=c end end
function super() end
CUIScriptWnd={}
local chunk=assert(loadfile("mod/gamedata/scripts/ost_slowmo_mcm.script"))
chunk()
on_game_start()
local S=get_state()
local function step(ms) local e=CLOCK+ms; while CLOCK<e do CLOCK=CLOCK+10; CB.actor_on_update() end end
local function near(a,b) return math.abs(a-b)<0.006 end
local fails=0
local function check(c,msg) if not c then fails=fails+1; print("FAIL: "..msg.."  TF="..TF) else print("ok: "..msg) end end

MCM.ads_wait=false  -- старые сценарии: старт сразу; ожидание проверяется в блоке 13
-- 0: leftover from crash
TF=0.4
CB.actor_on_first_update()
check(near(TF,1),"first update resets leftover 0.4 -> 1")

-- 1: ADS defaults 0.5/3s/ramp300/cd10
CB.actor_on_weapon_zoom_in()
step(150); check(TF<1 and TF>0.5,"ramp in mid "..TF)
step(200); check(near(TF,0.5),"reached 0.5")
step(2500); check(near(TF,0.5),"still 0.5 at 2.85s "..TF)
step(500); check(near(TF,1) and not S.active,"after timer + ramp out back to 1")
-- cooldown
CB.actor_on_weapon_zoom_out(); CB.actor_on_weapon_zoom_in(); step(100)
check(near(TF,1) and not S.active,"cooldown blocks retrigger")
step(10000); CB.actor_on_weapon_zoom_out(); CB.actor_on_weapon_zoom_in(); step(400)
check(near(TF,0.5),"after cooldown triggers again")
-- zoom out cancels
CB.actor_on_weapon_zoom_out(); step(400)
check(near(TF,1) and not S.active,"zoom out cancels with ramp")
step(10100)

-- 2: binoc and scope_only
WPN.sec="wpn_binoc_inv"; CB.actor_on_weapon_zoom_in(); step(400); check(near(TF,1),"binoc ignored"); CB.actor_on_weapon_zoom_out()
WPN.sec="wpn_ak74"; MCM.ads_scope_only=true; CB.on_option_change()
CB.actor_on_weapon_zoom_in(); step(400); check(near(TF,1),"scope_only: no scope ignored"); CB.actor_on_weapon_zoom_out()
WPN.scope=true; CB.actor_on_weapon_zoom_in(); step(400); check(near(TF,0.5),"scope_only: scoped triggers")
CB.actor_on_weapon_zoom_out(); step(400); step(10100)
MCM.ads_scope_only=false; WPN.scope=false; CB.on_option_change()

-- 3: key toggle, unbound by default
CB.on_key_press(45); step(400); check(near(TF,1),"unbound key does nothing")
MCM.key=45; MCM.key_factor=0.3; MCM.key_time=5; CB.on_option_change()
CB.on_key_press(45); step(400); check(near(TF,0.3),"key starts 0.3")
CB.on_key_press(45); step(400); check(near(TF,1) and not S.active,"second press ends")
step(10100)
CB.on_key_press(45); step(5000); step(400); check(near(TF,1) and not S.active,"key timer ends after 5s")
step(10100)
-- modifier
MCM.key_mod=1; CB.on_option_change(); MODKEY=0; CB.on_key_press(45); step(400); check(near(TF,1),"needs shift, not held")
MODKEY=1; CB.on_key_press(45); step(400); check(near(TF,0.3),"shift+key works"); CB.on_key_press(45); step(400); step(10100); MODKEY=0; MCM.key_mod=0; CB.on_option_change()

-- 4: QAW interplay: during our effect QAW opens (sets 0.5) and closes (sets 1)
CB.on_key_press(45); step(400)
_GUIs.UIHaruQAW=true; exec_console_cmd("time_factor 0.5"); step(200)
check(near(TF,0.5),"while QAW open we don't touch")
exec_console_cmd("time_factor 1"); _GUIs.UIHaruQAW=nil; step(100)
check(near(TF,0.3),"after QAW close our 0.3 re-applied")
-- effect ends while inventory open -> pending, restore after close
_GUIs.inv=true; step(5000); check(not S.active and near(TF,0.3),"ended while GUI open: time untouched")
_GUIs.inv=nil; step(50); check(near(TF,1),"restored after GUI close")
step(10100)
-- QAW closes after our effect ended while it was open
CB.on_key_press(45); step(400); _GUIs.UIHaruQAW=true; exec_console_cmd("time_factor 0.5"); CB.on_key_press(45) -- blocked, gui open
step(100); check(S.active,"key ignored while GUI open")
step(5000); exec_console_cmd("time_factor 1"); _GUIs.UIHaruQAW=nil; step(50); check(near(TF,1),"after QAW restore, stays 1")
step(10100)

-- 5: frozen time (NPE) not overridden
CB.on_key_press(45); step(100); exec_console_cmd("time_factor 0.0001"); step(300); check(TF<0.001,"frozen time not overridden")
exec_console_cmd("time_factor 1"); step(100); check(near(TF,0.3) or TF<1,"after unfreeze re-applied "..TF)
CB.on_key_press(45); step(400); step(10100)

-- 6: main menu pauses timer and writes 1
CB.on_key_press(45); step(1000)
CB.main_menu_on_init(); check(near(TF,1),"menu open -> 1"); local before=S.t_end
CLOCK=CLOCK+60000  -- minutes in menu, no updates
CB.main_menu_on_quit(); step(50); check(near(TF,0.3) and S.active,"menu close -> resumes")
step(3000); check(S.active,"timer was paused in menu")
step(1500); check(not S.active and near(TF,1),"then ends normally")
step(10100)

-- 7: death: restore if ours
CB.on_key_press(45); step(400); CB.actor_on_before_death(); check(near(TF,1) and not S.active,"death restores")
-- death when TFPD already changed time -> untouched
step(10100); CB.on_key_press(45); step(400); exec_console_cmd("time_factor 0.8"); CB.actor_on_before_death(); check(near(TF,0.8),"death: TFPD value kept")
exec_console_cmd("time_factor 1")
-- 8: net destroy mid-effect
step(10100); CB.on_key_press(45); step(400); CB.actor_on_net_destroy(); check(near(TF,1) and not S.active,"level change resets")
CB.actor_on_first_update()

-- 9: speed compensation
MCM.player_comp=100; CB.on_option_change()
CB.on_key_press(45); step(400); check(SPD.r and math.abs(SPD.r-1/0.3)<0.05 and SPD.s,"comp 100% -> x"..tostring(SPD.r))
CB.on_key_press(45); step(400); check(SPD.r==nil,"speed removed at end")
step(10100); MCM.player_comp=50; CB.on_option_change(); CB.on_key_press(45); step(400)
check(SPD.r and math.abs(SPD.r-(1+0.5*(1/0.3-1)))<0.05,"comp 50% -> x"..tostring(SPD.r))
CB.on_key_press(45); step(400); step(10100); MCM.player_comp=0; CB.on_option_change()

-- 10: manual console slowmo untouched when we are idle
exec_console_cmd("time_factor 0.7"); step(2000); check(near(TF,0.7),"idle: user value untouched"); exec_console_cmd("time_factor 1")

-- 11: ramp 0 instant; cooldown 0
MCM.ramp=0; MCM.cooldown=0; CB.on_option_change()
CB.on_key_press(45); step(10); check(near(TF,0.3),"ramp 0 instant"); CB.on_key_press(45); step(10); check(near(TF,1),"instant off"); CB.on_key_press(45); step(10); check(near(TF,0.3),"cooldown 0 allows immediate")
CB.on_key_press(45); step(20)

-- 12: hud text
MCM.ramp=300; MCM.cooldown=10; CB.on_option_change()
CB.on_key_press(45); step(1000)
CB.on_key_press(45); step(400); step(10100)

-- 13: ожидание прицела (по умолчанию включено): rt 0.3 c * 1 + 50 мс = 350 мс
MCM.ads_wait=nil; MCM.ramp=0; CB.on_option_change()
local function zin() WPN.zoomed=true; CB.actor_on_weapon_zoom_in() end
local function zout() WPN.zoomed=false; CB.actor_on_weapon_zoom_out() end
zin(); step(300); check(near(TF,1) and not S.active,"wait: no slow-mo before aim settles (300ms)")
step(60); check(near(TF,0.5) and S.active,"wait: starts after 350ms")
zout(); step(20); step(10100)
-- вышел из прицела до конца ожидания: не стартует и откат не тратится
zin(); step(200); zout(); step(400); check(near(TF,1) and not S.active and S.cd_until<=CLOCK,"wait: early zoom-out -> no start, no cooldown")
-- сменил оружие во время ожидания
zin(); step(100); WPN.id=202; step(300); check(near(TF,1) and not S.active,"wait: weapon switched -> no start"); WPN.id=101; zout(); step(20)
-- множитель и запас
MCM.ads_wait_mult=2; MCM.ads_wait_extra=0; CB.on_option_change()
zin(); step(550); check(not S.active,"wait x2: not yet at 550ms"); step(60); check(S.active,"wait x2: started by 610ms")
zout(); step(20); step(10100); MCM.ads_wait_mult=nil; MCM.ads_wait_extra=nil; CB.on_option_change()
-- зум во время отката не ставит ожидание
zin(); step(400); zout(); step(20); local cd=S.cd_until; zin(); step(400); check(not S.active and S.pend_at==nil,"wait: ignored during cooldown"); zout(); step(10100)
-- меню во время ожидания сбрасывает ожидание
zin(); step(100); CB.main_menu_on_init(); CLOCK=CLOCK+5000; CB.main_menu_on_quit(); step(50); check(not S.active and S.pend_at==nil,"wait: menu cancels pending"); zout(); step(20)

-- 14: возврат отката (refund 50% по умолчанию), cooldown 10 c, key_time 5 c
MCM.refund=nil; MCM.cooldown=10; CB.on_option_change()
CB.on_key_press(45); step(2000); local t_off=CLOCK; CB.on_key_press(45); step(10)
-- использовано 2 из 5 c -> осталось 60% -> откат короче на 30% -> 7 c
check(math.abs((S.cd_until - t_off) - 7000) < 30,"refund 50%: used 40% -> cooldown 7s, got "..(S.cd_until - t_off))
step(10100)
CB.on_key_press(45); step(5000); step(20); check(not S.active and math.abs(S.cd_until - (CLOCK-10) - 10000) < 40,"refund: full use -> full cooldown "..(S.cd_until-CLOCK))
step(10100)
MCM.refund=0; CB.on_option_change(); CB.on_key_press(45); step(1000); t_off=CLOCK; CB.on_key_press(45); step(10)
check(math.abs((S.cd_until - t_off) - 10000) < 30,"refund 0: full cooldown")
step(10100)
MCM.refund=100; CB.on_option_change(); CB.on_key_press(45); step(10); t_off=CLOCK; CB.on_key_press(45); step(10)
check((S.cd_until - t_off) < 100,"refund 100%, ended at once -> ~0 cooldown "..(S.cd_until - t_off))
step(200)
-- ADS: выход из прицела досрочно тоже даёт возврат
MCM.refund=50; MCM.ads_time=4; CB.on_option_change()
zin(); step(350); step(1000); t_off=CLOCK; zout(); step(10)
check(math.abs((S.cd_until - t_off) - 6250) < 60,"refund on ADS zoom-out: used ~1/4 -> 6.25s, got "..(S.cd_until - t_off))
step(10100)
-- смерть: без отката и без возврата
CB.on_key_press(45); step(500); CB.actor_on_before_death(); check(S.unused==0,"death resets refund state")
MCM.ramp=300; MCM.refund=nil; MCM.ads_time=nil; CB.on_option_change()

print("console writes total:", #log)
print(fails==0 and "ALL PASSED" or ("FAILED "..fails))
-- hud
local H
for h in pairs(HUDS) do H=h end
step(10100); CB.on_key_press(45); step(1000)
print("hud active:", H and H.txt.t)
CB.on_key_press(45); step(400); print("hud cooldown:", H.txt.t)
step(10100); print("hud idle:", "["..H.txt.t.."]")
MCM.hud_enable=false; CB.on_option_change(); CB.on_key_press(45); step(400); print("hud disabled:", "["..H.txt.t.."]")
