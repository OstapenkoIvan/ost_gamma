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
-- NPCs: victim 1 at (40,0); listener 2 at (52,0) (12 m from victim); listener 3 at (75,0) (35 m)
mk(1,"bandit",{x=40,z=0},V(-1,0,0)); mk(2,"bandit",{x=52,z=0},V(-1,0,0)); mk(3,"bandit",{x=75,z=0},V(-1,0,0))
for _,id in ipairs({1,2,3}) do db.OnlineStalkers[#db.OnlineStalkers+1]=id; db.storage[id]={object=objs[id]} end
WPN = { weapon_is_silencer=function() return true end, section=function() return "wpn_pm" end, id=function() return 99 end, get_ammo_type=function() return 0 end }
-- peripheral: NPC 2 faces actor (dir -x) vs sideways
local function vis(id) return get_visible_value(objs[id], actor, 0, 0.5, 0.5, 0.35, 0, 100, 40, 0.05) end
local front = vis(2); objs[2].dir = V(0,0,1); local side = vis(2); objs[2].dir = V(0.5,0,0.866); local a30 = vis(2); objs[2].dir=V(-1,0,0)
print(string.format("peri: front 1.00, 30deg %.2f, 90deg %.2f", a30/front, side/front))
-- 1) 9x18 headshot penetrating (armor low)
AMMO="ammo_9x18_fmj"; KAP=0.01
CB.npc_on_before_hit(objs[1], {draftsman=actor, type=7, weapon_id=99}, 15)
grok_bo.custom_bone_value["1_15"]=0.05; grok_bo.custom_bone_ap["1_15"]=1
CB.npc_on_hit_callback(objs[1], 0.0001, nil, actor, 15)
local pos=V(40,0,0)
xr_danger.set_script_danger(objs[2],7000,AC_ID,pos); xr_danger.set_script_danger(objs[3],7000,AC_ID,pos)
print("9x18 head pen (r=8m): npc@12m alarmed:", dangers[2]==true, " npc@35m:", dangers[3]==true)
-- 2) 9x18 no penetration (armor high) -> 15 m
dangers={}; T=T+100
CB.npc_on_before_hit(objs[1], {draftsman=actor, type=7, weapon_id=99}, 11)
grok_bo.custom_bone_value["1_11"]=0.5; grok_bo.custom_bone_ap["1_11"]=1
CB.npc_on_hit_callback(objs[1], 0.0001, nil, actor, 11)
xr_danger.set_script_danger(objs[2],7000,AC_ID,pos); xr_danger.set_script_danger(objs[3],7000,AC_ID,pos)
print("9x18 body no-pen (r=15m): npc@12m:", dangers[2]==true, " npc@35m:", dangers[3]==true)
-- engine ricochet eval
local function bd(o) return { type=function() return 5 end, object=function() return actor end, position=function() return pos end, time=function() return T end } end
objs[3].best_danger = bd; local fl={ret_value=true}; CB.npc_on_eval_danger(objs[3], fl); print("engine ricochet @35m allowed:", fl.ret_value)
objs[2].best_danger = bd; fl={ret_value=true}; CB.npc_on_eval_danger(objs[2], fl); print("engine ricochet @12m allowed:", fl.ret_value)
-- 3) 7.62x54 no-pen -> 30*1.5=45 m: hear callback beyond 30 m
dangers={}; T=T+100; AMMO="ammo_7.62x54_7h1"; KAP=0.02
CB.npc_on_before_hit(objs[1], {draftsman=actor, type=7, weapon_id=99}, 11)
CB.npc_on_hit_callback(objs[1], 0.0001, nil, actor, 11)
CB.npc_on_hear_callback(objs[3], AC_ID, "WPN_hit", 35*35, 1, pos)
print("7.62x54 no-pen (r=45m): npc@35m alarmed via hear:", dangers[3]==true)
-- unrelated danger (no record) passes
dangers={}; T=T+20000; xr_danger.set_script_danger(objs[3],7000,AC_ID,V(300,0,0)); print("no record -> pass:", dangers[3]==true)
-- 4) killer blur
db.storage[1].killer_last_known_position = V(0,0,0); objs[1].dead=true
CB.npc_on_death_callback(objs[1], actor); T=T+10; tick()
local p=db.storage[1].killer_last_known_position; print(string.format("blur offset %.1f m", math.sqrt(p.x^2+p.z^2)))
print("---- v3.5 miss tests")
local function reset_d() dangers={} end
local function C_(k,v) ui_mcm={get=function(p) if p=="nsf/"..k then return v end end}; nsf_load() end
-- listeners: 2 @ (52,0); miss impact at (60,0): npc2 is 8 m away, npc3 (75,0) is 15 m
local mp=V(60,0,0)
T=T+60000
AMMO="ammo_9x18_fmj"
local fire = CB.actor_on_weapon_fired or actor_on_weapon_fired
fire()
reset_d(); xr_danger.set_script_danger(objs[2],7000,AC_ID,mp); xr_danger.set_script_danger(objs[3],7000,AC_ID,mp)
print("9x18 miss r=10: npc@8m alarmed:", dangers[2]==true, " npc@15m:", dangers[3]==true, "(expect true,false)")
T=T+3500; reset_d(); xr_danger.set_script_danger(objs[3],7000,AC_ID,mp)
print("after 3.5 s -> GAMMA default (pass):", dangers[3]==true, "(expect true)")
-- engine ricochet with old danger time
fire(); local shotT=T; T=T+100
local function bdm(t0) return function() return { type=function() return 5 end, object=function() return actor end, position=function() return mp end, time=function() return t0 end } end end
objs[3].best_danger = bdm(T); local fl={ret_value=true}; CB.npc_on_eval_danger(objs[3], fl); print("ricochet miss @15m blocked:", fl.ret_value==false, "(expect true)")
objs[3].best_danger = bdm(shotT-5000); fl={ret_value=true}; CB.npc_on_eval_danger(objs[3], fl); print("ricochet from before the shot -> allowed:", fl.ret_value, "(expect true)")
-- multiplier 0
C_("snd_miss_mult",0); fire(); reset_d(); xr_danger.set_script_danger(objs[2],7000,AC_ID,mp); print("mult 0: npc@8m alarmed:", dangers[2]==true, "(expect false)")
-- disabled
C_("snd_miss_enable",false); fire(); reset_d(); xr_danger.set_script_danger(objs[3],7000,AC_ID,mp); print("miss disabled -> pass:", dangers[3]==true, "(expect true)")
C_("x",nil)
-- heavy miss r=30 -> hear callback beyond 30 m not extended (r must be >30)
AMMO="ammo_7.62x54_7h1"; fire(); reset_d(); CB.npc_on_hear_callback(objs[3], AC_ID, "WPN_hit", 35*35, 1, mp)
print("7.62x54 miss r=30, hear @35m:", dangers[3]==true, "(expect false)")
C_("snd_miss_mult",1.5); fire(); reset_d(); CB.npc_on_hear_callback(objs[3], AC_ID, "WPN_hit", 35*35, 1, mp)
print("7.62x54 miss x1.5=45m, hear @35m:", dangers[3]==true, "(expect true)"); C_("x",nil)
print("---- faction pen")
print("bandit:", nsf_faction_pen(objs[2]), "isg:", nsf_faction_pen({comm="isg"}), "(GAMMA 1.1 / 0.65)")
grok_bo.OST_FB_PATCHED=true; ost_faction_balance_mcm={get_pen=function(c) return 1 end}
print("with Ost FB:", nsf_faction_pen(objs[2]), "(expect 1)")
grok_bo.OST_FB_PATCHED=nil
