local T = 0
function time_global() return T end
AC_ID = 0
function get_console_cmd() return "renderer_r4" end
function clamp(v,a,b) if v<a then return a elseif v>b then return b end return v end
stealth_mcm = { get_config = function(k) local d={memory=1,luminocity=1,distance=1,velocity=1,weight=1,crouch=0.4,low_crouch=0.25,michiko_patch=false,debugx=false}; return d[k] end }
HOURS = 14
level = { get_time_hours=function() return HOURS end, get_time_minutes=function() return 0 end }
weather = { get_value_vector=function() return {x=0.5,y=0.5,z=0.5} end }
camp_lum = { luminocity_inc = 0 }
level_weathers = { bLevelUnderground = false }
function IsMoveState() return false end
function IsWeapon() return true end
function IsMelee() return false end
function IsOutfit() return false end
function IsMonster() return false end
function IsWounded() return false end
hit = { fire_wound = 7 }
danger_object = { bullet_ricochet = 5 }
local objs = {}
function IsStalker(o) return o and o.stalker end
local function V(x,y,z) local v={x=x,y=y or 0,z=z}; function v:distance_to_sqr(q) return (self.x-q.x)^2+(self.z-q.z)^2 end; function v:set(a,b,c) if type(a)=="table" then return V(a.x,a.y,a.z) end return V(a,b,c) end; return v end
function vector() return V(0,0,0) end
local function mk(id, comm, pos, dir)
  local o = { _id=id, stalker=true, comm=comm, pos=V(pos.x,0,pos.z), dead=false, dir=dir or V(1,0,0), health=1 }
  function o:id() return self._id end
  function o:alive() return not self.dead end
  function o:get_luminocity() return 0.5 end
  function o:see() return false end
  function o:object() return nil end
  function o:position() return self.pos end
  function o:direction() return self.dir end
  function o:best_enemy() return nil end
  objs[id]=o; return o
end
actor = mk(0,"actor",{x=0,z=0}); actor.stalker=false
function actor:item_in_slot() return nil end
function actor:get_total_weight() return 30 end
function actor:active_item() return WPN end
db = { actor = actor, storage = {}, OnlineStalkers = {} }
function character_community(o) return o.comm end
local squads = {}
function get_object_squad(o) return squads[o._id] end
level.object_by_id = function(id) return objs[id] end
local events = {}
function CreateTimeEvent(ev, act, t, f, ...) local k=ev..act; if events[k] then return end; events[k]={at=T+t*1000,f=f,p={...}} end
local function tick() for k,e in pairs(events) do if T>=e.at then if e.f(unpack(e.p)) then events[k]=nil end end end end
local CB = {}
function RegisterScriptCallback(n,f) CB[n]=f end
function printf() end
utils_item = { get_ammo = function() return {AMMO} end }
ini_sys = { r_float_ex = function(_,sec,k) if k=="k_ap" then return KAP end end }
local dangers = {}
xr_danger = { set_script_danger = function(npc,time,who,pos) dangers[npc:id()] = true end, has_danger=function() return false end }
grok_bo = { custom_bone_value = {}, custom_bone_ap = {} }
dofile("visual_memory_manager.script")
on_game_start(); CB.actor_on_first_update()

mk(5,"killer",{x=76,z=0},V(-1,0,0))
LUM=0.07
weather.get_value_vector=function() return {x=LUM,y=LUM,z=LUM} end
local function at(h,m,lum,dist)
  HOURS=h; level.get_time_minutes=function() return m end; LUM=lum; T=T+2000
  objs[5].pos=V(dist,0,0)
  return get_visible_value(objs[5], actor, 0, 0.5, 0.5, 0.35, 0, 100, dist, 0.05)
end
FAILS=0
local function chk(name, got) print(string.format("%-62s %s", name, got and "OK" or "FAIL")) ; if not got then FAILS=FAILS+1 end end
chk("20:40, тёмная погода 0.07, 76 м -> не видит (предел 60 м)", at(20,40,0.07,76)==0)
chk("20:40, светло 0.35, 76 м -> видит, как раньше", at(20,40,0.35,76)>0)
chk("12:00, тёмная гроза 0.07, 76 м -> день, не трогаем", at(12,0,0.07,76)>0)
chk("17:30, тёмно 0.07 (до сумерек) -> день", at(17,30,0.07,76)>0)
chk("05:30, тёмно 0.10, 76 м -> не видит", at(5,30,0.10,76)==0)
chk("08:30, тёмно 0.10 (после сумерек) -> день", at(8,30,0.10,76)>0)
chk("22:00 ночь по часам, погода 0.18 -> ночь, как раньше", at(22,0,0.18,76)==0)
local on40 = at(20,40,0.07,40)
chk("порог: 0.149 -> темно, 0.151 -> светло", at(20,40,0.149,76)==0 and at(20,40,0.151,76)>0)
ui_mcm = { get=function(k) if k=="nsf/dark_light" then return false end end }; nsf_load()
chk("выключено в MCM: 20:40, тёмно, 76 м -> старое поведение", at(20,40,0.07,76)>0)
local off40 = at(20,40,0.07,40)
ui_mcm = nil; nsf_load()
chk("в пределе дальности (40 м) значение то же, что без сумерек", math.abs(off40-on40)<1e-12 and on40>0)
level_weathers.bLevelUnderground=true
chk("подземка: 20:40, тёмно -> по часам", at(20,40,0.07,76)>0)
level_weathers.bLevelUnderground=false
HOURS=20; level.get_time_minutes=function() return 40 end; LUM=0.07; T=T+5000; objs[5].pos=V(76,0,0)
local a=get_visible_value(objs[5], actor, 0, 0.5, 0.5, 0.35, 0, 100, 76, 0.05)
LUM=0.35; T=T+500; local b=get_visible_value(objs[5], actor, 0, 0.5, 0.5, 0.35, 0, 100, 76, 0.05)
T=T+600; local c=get_visible_value(objs[5], actor, 0, 0.5, 0.5, 0.35, 0, 100, 76, 0.05)
chk("кэш: через 0.5 с ещё темно, через 1.1 с уже светло", a==0 and b==0 and c>0)
camp_lum.luminocity_inc = 0.2
chk("у костра в сумерках предела нет (как ночью)", at(20,40,0.07,76)>0)
camp_lum.luminocity_inc = 0
print("FAILS", FAILS)
