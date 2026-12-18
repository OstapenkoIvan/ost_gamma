s=open('v2.script',encoding='utf-8',errors='surrogateescape').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)

rep("""	camo_enable = false, camo_light = 0.3, camo_medium = 0.15, camo_heavy = 0,
}""","""	camo_enable = false, camo_light = 0.3, camo_medium = 0.15, camo_heavy = 0,
	peri_enable = true, peri_start = 30, peri_min = 0.4,
	noise_enable = true, noise_min = 15, noise_max = 40,
	snd_enable = true, snd_small = 10, snd_medium = 15, snd_large = 20, snd_heavy = 30,
	snd_nopen_mult = 1.5, snd_head_mult = 0.8,
}""")

rep("""local outfit_kind = nil
""","""local outfit_kind = nil
local hits = {}                  -- [id жертвы] = {t, pos, r, head, pen}
local HALF_FOV = 87.5            -- половина eye_fov = 175 (GAMMA NPCs Faster Reactions)
""")

# peripheral factor inside total
rep("""--== NSF: ночной предел дальности ==""","""--== NSF: боковое зрение ==
	if C.peri_enable and npc and IsStalker(npc) and who and who:id() == AC_ID and npc.direction then
		local d = npc:direction()
		local np, ap = npc:position(), who:position()
		local vx, vz = ap.x - np.x, ap.z - np.z
		local l1 = math.sqrt(d.x * d.x + d.z * d.z)
		local l2 = math.sqrt(vx * vx + vz * vz)
		if l1 > 0.001 and l2 > 0.001 then
			local c = clamp((d.x * vx + d.z * vz) / (l1 * l2), -1, 1)
			local ang = math.deg(math.acos(c))
			if ang > C.peri_start then
				local k = clamp((ang - C.peri_start) / math.max(HALF_FOV - C.peri_start, 1), 0, 1)
				nsf_mult = nsf_mult * (1 - (1 - C.peri_min) * k)
			end
		end
	end

--== NSF: ночной предел дальности ==""")

# hit records + sound filter + killer noise, insert before npc_on_before_hit
rep("""function npc_on_before_hit(npc,shit,bone_id,flags)""","""-- NSF: громкость попадания по калибру
local function nsf_caliber_radius(ammo)
	if not ammo then return C.snd_medium end
	local a = ammo
	if a:find("9x18") or a:find("7.62x25") or a:find("9x39") then return C.snd_small end
	if a:find("7.62x51") or a:find("7.62x54") or a:find("338") or a:find("12.7") or a:find("magnum_300") or a:find("9.3x") or a:find("pkm") then return C.snd_heavy end
	if a:find("7.62x39") or a:find("12x70") or a:find("12x76") or a:find("20x70") or a:find("23x75") or a:find("7.92") or a:find("zhekan") or a:find("buck") then return C.snd_large end
	return C.snd_medium
end

local function nsf_actor_ammo(shit)
	local ok, ammo = pcall(function()
		local wid = shit.weapon_id
		local wpn = (wid and wid ~= 65535) and level.object_by_id(wid) or db.actor:active_item()
		if not (wpn and IsWeapon(wpn)) or IsMelee(wpn) then return nil end
		local list = utils_item.get_ammo(wpn:section(), wpn:id())
		return list and list[wpn:get_ammo_type() + 1]
	end)
	return ok and ammo or nil
end

local HEAD = { [14] = true, [15] = true, [16] = true, [17] = true, [18] = true, [19] = true }

local function nsf_record_hit(npc, shit, bone_id)
	if not C.snd_enable then return end
	if shit.type and hit and hit.fire_wound and shit.type ~= hit.fire_wound then return end
	local ammo = nsf_actor_ammo(shit)
	hits[npc:id()] = { t = time_global(), pos = vector():set(npc:position()), r = nsf_caliber_radius(ammo), head = HEAD[bone_id] or false, pen = true }
end

local function nsf_on_hit(npc, amount, dir, who, bone)
	if not (who and who:id() == AC_ID and npc) then return end
	local h = hits[npc:id()]
	if h and (time_global() - h.t) < 1000 then
		h.pen = (amount or 0) >= 0.02
	end
end

-- радиус, в котором слышно попадание рядом с pos (nil = нет свежего попадания)
local function nsf_hit_radius(pos)
	local now = time_global()
	for id, h in pairs(hits) do
		if (now - h.t) > 2000 then
			hits[id] = nil
		elseif pos and h.pos:distance_to_sqr(pos) <= 9 then
			local r = h.r
			if not h.pen then r = r * C.snd_nopen_mult
			elseif h.head then r = r * C.snd_head_mult end
			return r
		end
	end
	return nil
end

-- обёртка над xr_danger.set_script_danger: тихое попадание не будит дальних
local nsf_orig_danger = nil
local function nsf_hook_danger()
	if nsf_orig_danger or not (xr_danger and xr_danger.set_script_danger) then return end
	nsf_orig_danger = xr_danger.set_script_danger
	xr_danger.set_script_danger = function(npc, time, who_id, pos)
		if C.snd_enable and who_id == AC_ID and npc and pos then
			local r = nsf_hit_radius(pos)
			if r and npc:position():distance_to_sqr(pos) > r * r then
				return
			end
		end
		return nsf_orig_danger(npc, time, who_id, pos)
	end
end

-- громкое попадание (радиус > 30 м) слышно и дальше фильтра GAMMA
local function nsf_on_hear(npc, who_id, s_type, dist, power, pos)
	if not (C.snd_enable and nsf_orig_danger and who_id == AC_ID and s_type == "WPN_hit") then return end
	if not (dist and dist >= 900 and pos and IsStalker(npc) and npc:alive()) then return end
	local r = nsf_hit_radius(pos)
	if not (r and r > 30 and dist <= r * r) then return end
	if xr_danger.has_danger and xr_danger.has_danger(npc) then return end
	if npc:best_enemy() then return end
	if IsWounded and IsWounded(npc) then return end
	if character_community(npc) == "zombied" then return end
	nsf_orig_danger(npc, 7000, who_id, vector():set(pos))
end

-- шум в точке убийцы: напарники идут в район, а не в твою точку
local function nsf_blur_killer(id)
	local st = db.storage[id]
	local p = st and st.killer_last_known_position
	if not p or st.nsf_blurred then return true end
	local a = math.random() * 2 * math.pi
	local r = C.noise_min + math.random() * math.max(C.noise_max - C.noise_min, 0)
	st.killer_last_known_position = vector():set(p.x + math.cos(a) * r, p.y, p.z + math.sin(a) * r)
	st.nsf_blurred = true
	return true
end

function npc_on_before_hit(npc,shit,bone_id,flags)""")

rep("""	if not (npc and IsStalker(npc) and npc:alive()) then return end
	local id = npc:id()
	alert[id] = time_global()""","""	if not (npc and IsStalker(npc) and npc:alive()) then return end
	nsf_record_hit(npc, shit, bone_id)
	local id = npc:id()
	alert[id] = time_global()""")

rep("""local function nsf_on_death(npc, who)
	if npc then alert[npc:id()] = nil; pending[npc:id()] = nil end
end""","""local function nsf_on_death(npc, who)
	if not npc then return end
	alert[npc:id()] = nil; pending[npc:id()] = nil
	if C.noise_enable and who and who:id() == AC_ID and IsStalker(npc) then
		local id = npc:id()
		local st = db.storage[id]
		if st then st.nsf_blurred = nil end
		-- xr_danger записывает точку в своём колбэке смерти; сдвигаем после него
		CreateTimeEvent("nsf_blur", tostring(id), 0, nsf_blur_killer, id)
	end
end""")

rep("""local function nsf_first_update()
	nsf_load()
end""","""local function nsf_first_update()
	nsf_load()
	nsf_hook_danger()
end""")

rep("""	RegisterScriptCallback("mcm_option_change", nsf_load)
""","""	RegisterScriptCallback("mcm_option_change", nsf_load)
	RegisterScriptCallback("npc_on_hit_callback", nsf_on_hit)
	RegisterScriptCallback("npc_on_hear_callback", nsf_on_hear)
""")
open('visual_memory_manager.script','w',encoding='utf-8',errors='surrogateescape').write(s)
print('ok')
