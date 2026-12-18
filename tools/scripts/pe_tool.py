#!/usr/bin/env python3
"""
pe_tool.py — частицы X-Ray (Anomaly, движок xray-monolith): чтение particles.xr и запись .pe (текст).

Зачем: мод Ost Enemy Tracers кладёт свои эффекты в gamedata/particles/ost/*.pe. Движок модов-экзе
читает такие файлы при старте (Layers/xrRender/PSLibrary.cpp:194-235, CPSLibrary::Load: сначала
*.pe/*.pg из $game_particles$, потом particles.xr; одноимённые из .xr пропускаются).
Формат .pe = ini: CPEDef::Load2 (ParticleEffectDef.cpp:297-363), действия — EParticleAction::Load2
(ParticleEffectActions.cpp:140-185). Порядок полей flt_/vec_/domain_/bool_/int_ = порядок ключей
std::map<std::string> (по алфавиту, с учётом регистра), а не порядок append* в конструкторе.

Команды:
  pe_tool.py schema <ParticleEffectActions.cpp>          — схема полей всех действий (из исходника)
  pe_tool.py list <particles.xr> [фильтр]               — эффекты: имя, флаги, шейдер, текстура
  pe_tool.py dump <particles.xr> <имя> <ParticleEffectActions.cpp>  — эффект в виде .pe (если есть EDATA)
  pe_tool.py check <file.pe> <ParticleEffectActions.cpp|pe_schema.json> — проверить .pe так, как его читает движок
"""
import json, re, struct, sys

ACTION_ENUM = [  # xrParticles/psystem.h:170-233 (порядок = числовой id)
    "PAAvoidID", "PABounceID", "PACallActionListID_obsolette", "PACopyVertexBID", "PADampingID",
    "PAExplosionID", "PAFollowID", "PAGravitateID", "PAGravityID", "PAJetID", "PAKillOldID",
    "PAMatchVelocityID", "PAMoveID", "PAOrbitLineID", "PAOrbitPointID", "PARandomAccelID",
    "PARandomDisplaceID", "PARandomVelocityID", "PARestoreID", "PASinkID", "PASinkVelocityID",
    "PASourceID", "PASpeedLimitID", "PATargetColorID", "PATargetSizeID", "PATargetRotateID",
    "PATargetRotateDID", "PATargetVelocityID", "PATargetVelocityDID", "PAVortexID",
    "PATurbulenceID", "PAScatterID",
]
# id -> класс EPA (ParticleEffectActions.cpp:48-119; RotateD/VelocityD создают тот же класс)
ID2CLASS = {i: n[2:-2] for i, n in enumerate(ACTION_ENUM)}
ID2CLASS[26] = "TargetRotate"
ID2CLASS[28] = "TargetVelocity"

FLAGS = {  # ParticleEffectDef.h:58-76
    0: "Sprite", 10: "Framed", 11: "Animated", 12: "RandomFrame", 13: "RandomPlayback",
    14: "TimeLimit", 15: "AlignToPath", 16: "Collision", 17: "CollisionDel", 18: "VelocityScale",
    19: "CollisionDyn", 20: "WorldAlign", 21: "FaceAlign", 22: "Culling", 23: "CullCCW",
}


def schema(cpp_path):
    if cpp_path.endswith(".json"):   # сохранённая схема (tools/scripts/pe_schema.json), когда исходников движка нет
        return json.load(open(cpp_path, encoding="utf-8"))["actions"]
    """Класс -> {'float': [...], 'vector': [...], 'domain': [...], 'bool': [...], 'int': [...]} в порядке std::map."""
    src = open(cpp_path, encoding="utf-8", errors="replace").read()
    out = {}
    for m in re.finditer(r"EPA(\w+)::EPA\1\(\)\s*:\s*EParticleAction\([^)]*\)\s*\{(.*?)\n\}", src, re.S):
        cls, body = m.group(1), m.group(2)
        d = {"float": [], "vector": [], "domain": [], "bool": [], "int": []}
        for a in re.finditer(r'append(Float|Vector|Domain|Bool|Int)\("((?:[^"\\]|\\.)*)"', body):
            d[a.group(1).lower()].append(a.group(2).replace("\\\\", "\\"))
        for k in d:
            d[k] = sorted(d[k])  # std::map<std::string>: лексикографически по байтам
        out[cls] = d
    return out


class R:
    def __init__(self, b, p=0, e=None):
        self.b, self.p, self.e = b, p, len(b) if e is None else e

    def u32(self):
        v = struct.unpack_from("<I", self.b, self.p)[0]; self.p += 4; return v

    def s32(self):
        v = struct.unpack_from("<i", self.b, self.p)[0]; self.p += 4; return v

    def u16(self):
        v = struct.unpack_from("<H", self.b, self.p)[0]; self.p += 2; return v

    def u8(self):
        v = self.b[self.p]; self.p += 1; return v

    def f(self):
        v = struct.unpack_from("<f", self.b, self.p)[0]; self.p += 4; return v

    def v3(self):
        return (self.f(), self.f(), self.f())

    def sz(self):
        e = self.b.index(b"\0", self.p)
        s = self.b[self.p:e].decode("cp1251"); self.p = e + 1; return s


def chunks(b, p, e):
    """Последовательность чанков X-Ray: u32 id, u32 size, данные."""
    res = {}
    order = []
    while p + 8 <= e:
        cid, size = struct.unpack_from("<II", b, p)
        if cid & 0x80000000:
            raise ValueError("сжатый чанк — не поддерживается")
        res.setdefault(cid, (p + 8, p + 8 + size))
        order.append((cid, p + 8, p + 8 + size))
        p += 8 + size
    return res, order


def read_xr(path):
    b = open(path, "rb").read()
    top, _ = chunks(b, 0, len(b))
    peds = []
    if 3 in top:  # PS_CHUNK_SECONDGEN
        s, e = top[3]
        _, subs = chunks(b, s, e)
        for _, ps, pe in subs:
            c, _ = chunks(b, ps, pe)
            d = {"_b": b, "_c": c}
            r = R(b, c[2][0]); d["name"] = r.sz()
            d["max"] = R(b, c[3][0]).u32()
            d["flags"] = R(b, c[5][0]).u32() if 5 in c else 0
            if d["flags"] & 1 and 7 in c:
                r = R(b, c[7][0]); d["shader"] = r.sz(); d["texture"] = r.sz()
            d["edata"] = 0x24 in c
            peds.append(d)
    return peds


def flag_names(f):
    return "|".join(n for bit, n in FLAGS.items() if f & (1 << bit)) or "0"


def ped_to_pe(d, sch):
    b, c = d["_b"], d["_c"]
    L = ["[_effect]", "version = 1", f"max_particles = {d['max']}", f"flags = {d['flags']}"]
    acts = []
    if d["edata"]:
        r = R(b, c[0x24][0])
        n = r.u32()
        for _ in range(n):
            t = r.u32()
            cls = ID2CLASS[t]
            s = sch[cls]
            ver = r.u32(); aname = r.sz(); fl = r.u32()
            a = {"type": t, "name": aname, "flags": fl, "float": {}, "vector": {}, "domain": {}, "bool": {}, "int": {}}
            for k in s["float"]: a["float"][k] = r.f()
            for k in s["vector"]: a["vector"][k] = r.v3()
            for k in s["domain"]: a["domain"][k] = (r.u32(), r.v3(), r.v3(), r.v3())
            for k in s["bool"]: a["bool"][k] = r.u8()
            for k in s["int"]: a["int"][k] = r.s32()
            acts.append(a)
    L.append(f"action_count = {len(acts)}")
    extra = []
    if d["flags"] & 1:
        extra += ["", "[sprite]", f"shader = {d.get('shader','')}", f"texture = {d.get('texture','')}"]
    if d["flags"] & (1 << 10) and 6 in c:
        r = R(b, c[6][0])
        tx, ty, rx, ry = r.f(), r.f(), r.f(), r.f(); dimx, cnt = r.s32(), r.s32(); spd = r.f()
        extra += ["", "[frame]", f"tex_size = {tx}, {ty}", f"reserved = {rx}, {ry}", f"dim_x = {dimx}",
                  f"frame_count = {cnt}", f"speed = {spd}"]
    if d["flags"] & (1 << 14) and 8 in c:
        extra += ["", "[timelimit]", f"value = {R(b, c[8][0]).f()}"]
    if d["flags"] & (1 << 18) and 0x22 in c:
        v = R(b, c[0x22][0]).v3(); extra += ["", "[velocity_scale]", "value = %g, %g, %g" % v]
    if d["flags"] & (1 << 15) and 0x25 in c:
        v = R(b, c[0x25][0]).v3(); extra += ["", "[align_to_path]", "default_rotation = %g, %g, %g" % v]
    L += extra
    for i, a in enumerate(acts):
        L += write_action(i, a, sch)
    return "\n".join(L) + "\n"


def write_action(i, a, sch):
    sect = "action_%04d" % i
    cls = ID2CLASS[a["type"]]
    s = sch[cls]
    L = ["", f"[{sect}]", f"action_name = {a['name']}", f"action_type = {a['type']}", f"flags = {a['flags']}", "version = 1"]
    for j, k in enumerate(s["float"]):
        L.append("flt_%04d = %.6g ; %s" % (j, a["float"][k], k))
    for j, k in enumerate(s["vector"]):
        L.append("vec_%04d = %g, %g, %g ; %s" % ((j,) + tuple(a["vector"][k]) + (k,)))
    for j, k in enumerate(s["bool"]):
        L.append("bool_%04d = %s ; %s" % (j, "on" if a["bool"][k] else "off", k))
    for j, k in enumerate(s["int"]):
        L.append("int_%04d = %d ; %s" % (j, a["int"][k], k))
    for j, k in enumerate(s["domain"]):
        t, v0, v1, v2 = a["domain"][k]
        L += ["", "[domain_%s_%04d] ; %s" % (sect, j, k), f"type = {t}",
              "v0 = %g, %g, %g" % v0, "v1 = %g, %g, %g" % v1, "v2 = %g, %g, %g" % v2]
    return L


def parse_ini(path):
    """Упрощённый CInifile: секции, ключ = значение, комментарии ';'."""
    secs, cur = {}, None
    for raw in open(path, encoding="cp1251"):
        line = raw.split(";")[0].strip()
        if not line:
            continue
        m = re.match(r"^\[([^\]]+)\]", line)
        if m:
            cur = m.group(1).lower(); secs.setdefault(cur, {}); continue
        if "=" in line and cur is not None:
            k, v = line.split("=", 1)
            secs[cur][k.strip().lower()] = v.strip()
    return secs


def check_pe(path, sch):
    """Повторяет порядок чтения CPEDef::Load2 + EParticleAction::Load2; r_* на отсутствующий ключ = вылет движка."""
    ini = parse_ini(path)
    errs = []

    def need(sec, key, kind):
        if sec not in ini or key not in ini[sec]:
            errs.append(f"нет [{sec}] {key}"); return None
        v = ini[sec][key]
        try:
            if kind == "u32":
                x = int(v); assert x >= 0
            elif kind == "s32":
                int(v)
            elif kind == "f":
                float(v.rstrip("f"))
            elif kind == "v3":
                p = [float(t) for t in v.split(",")]; assert len(p) == 3
            elif kind == "v2":
                p = [float(t) for t in v.split(",")]; assert len(p) == 2
            elif kind == "bool":
                assert v.lower() in ("on", "yes", "true", "1", "off", "no", "false", "0")
        except Exception:
            errs.append(f"[{sec}] {key} = {v!r}: не {kind}")
        return v

    need("_effect", "max_particles", "u32")
    fl = need("_effect", "flags", "u32")
    fl = int(fl) if fl and fl.isdigit() else 0
    if fl & 1:
        need("sprite", "shader", "str"); need("sprite", "texture", "str")
    if fl & (1 << 10):
        for k, t in (("tex_size", "v2"), ("reserved", "v2"), ("dim_x", "s32"), ("frame_count", "s32"), ("speed", "f")):
            need("frame", k, t)
    if fl & (1 << 14):
        need("timelimit", "value", "f")
    if fl & (1 << 16):
        for k in ("one_minus_friction", "collide_resilence", "collide_sqr_cutoff"):
            need("collision", k, "f")
    if fl & (1 << 18):
        need("velocity_scale", "value", "v3")
    if fl & (1 << 15):
        need("align_to_path", "default_rotation", "v3")
    n = need("_effect", "action_count", "u32")
    n = int(n) if n and n.isdigit() else 0
    for i in range(n):
        sect = "action_%04d" % i
        t = need(sect, "action_type", "u32")
        if t is None or not t.isdigit() or int(t) not in ID2CLASS or int(t) == 2:
            errs.append(f"[{sect}] неверный action_type {t}"); continue
        cls = ID2CLASS[int(t)]
        s = sch[cls]
        ver = need(sect, "version", "u32")
        need(sect, "action_name", "str"); need(sect, "flags", "u32")
        for j, k in enumerate(s["float"]):
            if ver != "0":
                need(sect, "flt_%04d" % j, "f")
        for j, k in enumerate(s["vector"]):
            need(sect, "vec_%04d" % j, "v3")
        for j, k in enumerate(s["domain"]):
            ds = ("domain_%s_%04d" % (sect, j))
            need(ds, "type", "u32"); need(ds, "v0", "v3"); need(ds, "v1", "v3"); need(ds, "v2", "v3")
        for j, k in enumerate(s["bool"]):
            need(sect, "bool_%04d" % j, "bool")
        for j, k in enumerate(s["int"]):
            need(sect, "int_%04d" % j, "s32")
    return errs


def main(a):
    if len(a) >= 2 and a[0] == "schema":
        for k, v in sorted(schema(a[1]).items()):
            print(k, v)
    elif len(a) >= 2 and a[0] == "list":
        flt = a[2].lower() if len(a) > 2 else ""
        for d in read_xr(a[1]):
            if flt in d["name"].lower():
                print("%-55s max=%-5d %-40s %s | %s edata=%d" % (d["name"], d["max"], flag_names(d["flags"]),
                      d.get("shader", ""), d.get("texture", ""), d["edata"]))
    elif len(a) >= 4 and a[0] == "dump":
        sch = schema(a[3])
        for d in read_xr(a[1]):
            if d["name"] == a[2]:
                sys.stdout.write(ped_to_pe(d, sch)); return 0
        print("нет такого эффекта", file=sys.stderr); return 1
    elif len(a) >= 3 and a[0] == "check":
        errs = check_pe(a[1], schema(a[2]))
        print("OK" if not errs else "\n".join(errs)); return 1 if errs else 0
    else:
        print(__doc__); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
