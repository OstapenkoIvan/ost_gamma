MCM={}
ui_mcm={get=function(p) return MCM[p:gsub("ostfb/","")] end}
function RegisterScriptCallback() end
local env=setmetatable({},{__index=_G})
local ch=assert(loadfile("mod/gamedata/scripts/ost_faction_balance_mcm.script")); setfenv(ch,env); ch()
local M=env
local function eq(a,b,m) if math.abs(a-b)>1e-9 then error("FAIL "..m..": "..a.." vs "..b) else print("ok "..m) end end
M.load_cfg()
eq(M.get("bandit").pen,1,"bandit pen default 1"); eq(M.get("greh").dmg,0.3,"greh dmg default"); eq(M.get("isg").expl,0.45,"isg expl default"); eq(M.get("isg").pen,1,"isg pen default 1")
eq(M.get_pen("monolith"),1,"get_pen enabled")
assert(M.get("trader")==nil); print("ok unknown faction -> nil (GAMMA path)")
MCM.enable=false; M.load_cfg(); assert(M.get("greh")==nil); eq(M.get_pen("isg"),0.65,"disabled -> GAMMA pen"); eq(M.get_pen("bandit"),1.1,"disabled bandit 1.1")
MCM.enable=true; MCM.greh_dmg=0.5; MCM.isg_pen=0.8; M.load_cfg(); eq(M.get("greh").dmg,0.5,"slider greh dmg"); eq(M.get_pen("isg"),0.8,"slider isg pen")
local t=M.on_mcm_load(); print("mcm entries", #t.gr)
print("grok_bo compiles:", loadfile("mod/gamedata/scripts/grok_bo.script")~=nil)
-- apply_gamma
local store={}
ui_mcm.set=function(p,v) store[p]=v; MCM[p:gsub("ostfb/","")]=v end
local calls={}
local ui={OnButton_Reset=function() calls.reset=true end, Reset_opt=function(self,t,p) calls.refresh=(t=="T" and p=="P") end, last_curr_tree="T", last_path="P"}
MCM.greh_dmg=0.5; MCM.bandit_pen=1; M.load_cfg()
M.apply_gamma(ui)
eq(M.get("bandit").pen,1.1,"apply_gamma bandit pen"); eq(M.get("isg").pen,0.65,"apply_gamma isg pen"); eq(M.get("greh").dmg,0.3,"apply_gamma greh dmg"); eq(M.get("stalker").pen,1,"apply_gamma stalker")
assert(calls.reset and calls.refresh); print("ok page reset+refresh called")
local t=M.on_mcm_load(); assert(t.gr[3].id=="gamma_values" and t.gr[3].functor_ui[1]==M.apply_gamma); print("ok button wired")
