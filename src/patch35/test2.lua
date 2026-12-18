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
local objs = {}
function IsStalker(o) return o and o.stalker end
local function mk(id, comm, pos)
  local o = { _id=id, stalker=true, comm=comm, pos=pos, dead=false }
  function o:id() return self._id end
  function o:alive() return not self.dead end
  function o:get_luminocity() return 0.5 end
  function o:see() return false end
  function o:object() return nil end
  function o:position() local p=self.pos; return { distance_to_sqr=function(_,q) return (p.x-q.x)^2+(p.z-q.z)^2 end, x=p.x, z=p.z } end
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
function vector() return { set=function(_,p) return {x=p.x,z=p.z} end } end
local events = {}
function CreateTimeEvent(ev, act, t, f, ...) local k=ev..act; if events[k] then return end; events[k]={at=T+t*1000,f=f,p={...}} end
local function tick() for k,e in pairs(events) do if T>=e.at then if e.f(unpack(e.p)) then events[k]=nil end end end end
function RegisterScriptCallback() end
function IsWounded() return false end
function printf() end
dofile("visual_memory_manager.script")
on_game_start()
-- bandits: squad A (1,2,3) at ATP, squad B (4,5) 60 m away same smart 7, squad C (6) 250 m away other smart, stalker 8 nearby
local function squad(id, smart, members) local s={id=id, commander_id=members[1], smart_id=smart}; function s:squad_members() local i=0; return function() i=i+1; if members[i] then return {id=members[i]} end end end; for _,m in ipairs(members) do squads[m]=s end; return s end
for i,p in ipairs({{1,{x=0,z=0}},{2,{x=5,z=0}},{3,{x=8,z=3}},{4,{x=60,z=0}},{5,{x=62,z=0}},{6,{x=250,z=0}}}) do mk(p[1],"bandit",p[2]) end
mk(8,"stalker",{x=10,z=0})
squad(100,7,{1,2,3}); squad(101,7,{4,5}); squad(102,9,{6}); squad(103,7,{8})
for _,id in ipairs({1,2,3,4,5,6,8}) do db.OnlineStalkers[#db.OnlineStalkers+1]=id; db.storage[id]={object=objs[id]} end
local function vis(npcid, dist) return get_visible_value(objs[npcid], actor, 0, 0.5, 0.5, 0.35, 0, 100, dist, 0.05) end
local base = vis(2, 50)
print("base calm @50m", base)
-- hit victim 1 with silenced pistol
WPN = { weapon_is_silencer=function() return true end }
npc_on_before_hit(objs[1], {draftsman=actor}, 0, nil)
print("victim mult", vis(1,50)/base, "mate before delay", vis(2,50)/base)
T = 2900; tick(); print("t=2.9 mate", vis(2,50)/base)
T = 3000; tick(); print("t=3.0 mate", vis(2,50)/base, "neighbor B", vis(4,50)/base)
T = 6000; tick(); print("t=6 neighbor B", vis(4,50)/base, "far C", vis(6,50)/base, "stalker", vis(8,50)/base)
actor_on_weapon_fired(); print("after silenced shot mate", vis(2,50)/base)
WPN = { weapon_is_silencer=function() return false end }
T = 6100; actor_on_weapon_fired(); print("after loud shot mate", vis(2,50)/base)
T = 12000; tick(); print("t=12 mate (no shot)", vis(2,50)/base)
T = 3000+70000; print("t=73 vigilance mate", vis(2,50)/base)
T = 3000+370000; print("t=373 expired mate", vis(2,50)/base)
-- kill before delay
T = 1000000; npc_on_before_hit(objs[4], {draftsman=actor}, 0, nil); objs[4].dead=true; T=T+3500; tick(); print("killed victim: mate 5", vis(5,50)/base)
-- night
HOURS = 23; objs[2] = objs[2]; print("night calm 70m", vis(2,70), "night calm 50m", vis(2,50)>0)
