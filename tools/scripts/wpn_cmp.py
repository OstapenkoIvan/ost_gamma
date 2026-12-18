# Сравнение оружия по стандарту Ивана (docs/gear/weapons.md): база -> потолок прокачки (лучшее по каждому параметру в каждой развилке).
# Запуск: python3 -I wpn_cmp.py wpn_a wpn_b ...   (нужна среда bootstrap.sh: /home/claude/scripts/ures2.py, upres.py)
import sys,re,json
exec(open('/home/claude/scripts/ures2.py').read())
g={}; exec(open("/home/claude/scripts/upres.py").read().split("seen=set()")[0],g); ukv=g['kv']
def fl(v):
    try: return float(str(v).split(',')[0].strip().rstrip('f'))
    except: return None
# параметр: (ключ, лучше_больше)
P=[('hit_power',1),('fire_dispersion_base',0),('zoom_cam_dispersion',0),('cam_dispersion',0),('zoom_cam_step_angle_horz',0),('cam_step_angle_horz',0),
   ('cam_relax_speed',1),('crosshair_inertion',0),('PDM_disp_base',0),('PDM_disp_vel_factor',0),('rpm',1),('ammo_mag_size',1),('bullet_speed',1),
   ('fire_distance',1),('condition_shot_dec',0),('misfire_start_prob',0),('inv_weight',0)]
def tree(k):
    seen=set(); st=[x.strip() for x in k.get('upgrades','').split(',') if x.strip()]; groups=[]
    while st:
        gname=st.pop(0)
        if gname in seen: continue
        seen.add(gname); els=[e.strip() for e in ukv(gname).get('elements','').split(',') if e.strip()]
        groups.append([ukv(ukv(e).get('section','')) for e in els])
        for e in els: st+=[x.strip() for x in ukv(e).get('effects','').split(',') if x.strip()]
    return groups
AMMO_SKIP=re.compile(r'_bad|_verybad')
TIERS=[('Заря',0.1,0.8),('ур.1–2',0.15,0.8),('научн.',0.2,0.7),('тяжёлый',0.4,0.75)]
def pen(kap,sil):
    e=kap*10*0.8*(1.07 if sil else 1); best='—'
    for n,a,sc in TIERS:
        if e*sc>a: best=n
    return best
def stats(sec):
    k=coll(sec); b={p:fl(k.get(p)) for p,_ in P}
    if b['zoom_cam_dispersion'] is None: b['zoom_cam_dispersion']=b['cam_dispersion']
    mx=dict(b); extra=[]
    for grp in tree(k):
        for p,hi in P:
            if mx[p] is None: continue
            ds=[fl(V.get(p)) or 0 for V in grp]+[0]
            mx[p]+= max(ds) if hi else min(ds)
        for V in grp:
            for x in ('fire_modes','ammo_class','ammo_mag_size','silencer_status','scope_status','grenade_launcher_status'):
                if x in V: extra.append(f"{x}={V[x][:40]}")
    ammo=[a.strip() for a in k.get('ammo_class','').split(',') if a.strip() and not AMMO_SKIP.search(a)]
    A={a:(fl(coll(a).get('k_hit')) or 0,fl(coll(a).get('k_ap')) or 0) for a in ammo}
    bh=max(A.items(),key=lambda x:x[1][0]); ba=max(A.items(),key=lambda x:x[1][1])
    sil=k.get('silencer_status','0').strip()
    return dict(sec=sec,cost=k.get('cost'),modes=k.get('fire_modes'),sil=sil,sil_name=k.get('silencer_name'),scopes=k.get('scopes'),ret=k.get('cam_return','1'),
        base=b,max=mx,extra=sorted(set(extra)),ammo_hit=(bh[0],bh[1][0]),ammo_ap=(ba[0],ba[1][1]),
        pen=pen(ba[1][1],False),pen_sil=pen(ba[1][1],True))
if __name__=='__main__':
    for s in sys.argv[1:]: print(json.dumps(stats(s),ensure_ascii=False))
