#!/usr/bin/env python3
"""
Генератор частиц Ost — Трассеры врагов: mod/gamedata/particles/ost/tr_<пресет>_<класс>_<корзина>[s][n].pe

Как устроен эффект (всё проверено по исходнику движка MT, ветка all-in-one-vs2022-wpo-mt, см. research/KNOWLEDGE.md 18.12 ночь):
- одна частица (max_particles 1), рождается в точке, куда скрипт поставил эффект (move_to), со скоростью,
  которую скрипт передал вторым аргументом move_to: Source «Parent Motion» = 1 → vel += parent_vel
  (xrParticles/particle_actions_collection.cpp PASource::Execute, particle_manager.cpp Transform);
- рисуется вытянутым спрайтом вдоль скорости: флаги AlignToPath + VelocityScale, длина = size.y/2 + speed·vs.y
  в каждую сторону (Layers/xrRender/ParticleEffect.cpp, ParticleRenderStream) → у быстрых пуль трассер длиннее сам собой;
- порядок действий: KillOld, Move, Source, TargetColor — Move до Source, чтобы на первом шаге частица осталась у дула;
- TimeLimit 0.12 с: источник глушится после первого шага (ParticleEffect.cpp OnFrame → Stop(true)), повторных частиц нет;
  частица живёт KillOld = max(0.6, T+0.1) с (дольше TimeLimit, иначе источник успел бы выпустить вторую), а «видимая жизнь» T
  задаётся затуханием TargetColor к чёрному (шейдер particles\\add: чёрный = невидимо);
- size.z = 3 м не рисуется (спрайт берёт только size.x и size.y), но раздувает сферу видимости эффекта
  (ParticleEffect.cpp: p_size = max(size.x, size.y, size.z)), чтобы движок не отбрасывал трассер по экранному
  размеру (r__dsgraph_build.cpp: SSA = R²/d² < r_ssaDISCARD).
Текстура и шейдер как у ванильных искр попадания (amik\\hit_fx\\metal\\hit_sparks_*): particles\\add + pfx\\pfx_spark_01.

Числа ниже — первая прикидка, не проверены в игре. Менять здесь и пересобирать (python3 -I gen_pe.py).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "mod", "gamedata", "particles", "ost")

# корзины по дистанции до стрелка, м (должны совпадать с BUCKETS в ost_enemy_tracers_mcm.script)
BUCKETS = [15, 35, 60, 100, 150, 220, 320]          # границы; корзина i = [B[i], B[i+1]), последняя — всё дальше
MIDS = [25, 47.5, 80, 125, 185, 270]

# классы патронов: ширина (множитель), длина (vs.y, с/м → полудлина = скорость·vs.y), опорная скорость, цвет
CLASSES = {
    "p": dict(w=0.8, vs=0.0070, v=380, color=(1.00, 0.80, 0.45)),   # пистолеты, ПП, 9x39
    "r": dict(w=1.0, vs=0.0075, v=800, color=(1.00, 0.75, 0.40)),   # автоматы и винтовки
    "h": dict(w=1.4, vs=0.0090, v=830, color=(1.00, 0.70, 0.35)),   # крупный калибр, снайперские
    "g": dict(w=0.9, vs=0.0060, v=420, color=(1.00, 0.78, 0.42)),   # дробовики (одна черта на выстрел)
}
# пресеты заметности: ширина = k·дистанция·класс, длина ×, яркость ×
PRESETS = {   # v0.2: шире и ярче (в v0.1 Иван не увидел ни одной черты днём, 107 нарисовано по статистике)
    1: dict(k=0.0025, len=0.75, br=0.80),
    2: dict(k=0.0040, len=1.00, br=1.00),
    3: dict(k=0.0060, len=1.30, br=1.00),
}
# видимая часть пути до игрока (дальше трассер погашен): "" — 75 % (как просил Иван: гаснет к игроку),
# "n" — 95 % (почти до игрока: летящая на вас пуля видна «в торец», заметнее всего последние десятки метров)
FADES = {"": 0.75, "n": 0.95}
# скорость полёта трассера относительно пули: "" — настоящая, "s" — замедленная ×0.5 (скрипт передаёт скорость×0.5,
# здесь видимая жизнь ×2 и длина ×2, чтобы черта выглядела так же, но летела дольше)
SPEEDS = {"": 1.0, "s": 0.5}
# v0.2: минимальная видимая жизнь, с. С настоящей скоростью пули черта на 25–80 м жила 0.02–0.08 с (1–5 кадров).
# Теперь если пуля проходит видимую часть пути быстрее T_MIN, скрипт замедляет черту: скорость = доля_пути·дистанция / T_MIN
# (ost_enemy_tracers_mcm.script, T_MIN там же — числа должны совпадать).
T_MIN = 0.2
KILL_AGE_MIN = 0.6      # жизнь частицы, с (не меньше видимой жизни + 0.1)
TIME_LIMIT = 0.12       # источник работает только первый шаг (шаг = 33 мс × particle_update_mod)
SSA_SIZE_Z = 3.0
TEXTURE = "pfx\\pfx_spark_01"
SHADER = "particles\\add"

FLAGS = (1 << 0) | (1 << 14) | (1 << 15) | (1 << 18)   # Sprite | TimeLimit | AlignToPath | VelocityScale


def clamp(x, a, b):
    return max(a, min(b, x))


def params(preset, cls, bucket, speed="", fade=""):
    P, C = PRESETS[preset], CLASSES[cls]
    k = SPEEDS[speed]
    d = MIDS[bucket]
    w = clamp(P["k"] * d * C["w"], 0.04, 1.2)
    v_real = C["v"] * k
    T = clamp(max(T_MIN, FADES[fade] * d / v_real), 0.03, 0.8)
    v_eff = min(v_real, FADES[fade] * d / T_MIN)         # скорость черты в середине корзины (как считает скрипт)
    half = min(C["vs"] * P["len"] * C["v"], 0.15 * d)    # полудлина черты, м: как в v0.1, но не длиннее 0.15 дистанции
    vs = half / v_eff
    col = tuple(round(c * P["br"], 3) for c in C["color"])
    age = round(max(KILL_AGE_MIN, T + 0.1), 3)
    fade_from = round(0.55 * T / age, 4)
    scale = round(min(60.0, 6.67 / T), 3)
    return dict(w=round(w, 4), T=T, vs=round(vs, 5), col=col, fade_from=fade_from, scale=scale, age=age)


def pe_text(preset, cls, bucket, speed="", fade=""):
    p = params(preset, cls, bucket, speed, fade)
    w = p["w"]
    L = []
    a = L.append
    a("; Ost - Enemy Tracers: preset %d, class %s, bucket %d (%g m), speed x%g, visible %d%% of path. Generated by src/tracers/gen_pe.py, do not edit." % (preset, cls, bucket, MIDS[bucket], SPEEDS[speed], round(FADES[fade] * 100)))
    a("; visible life T = %.3f s, width %.3f m, half-length = speed * %.5f" % (p["T"], w, p["vs"]))
    a("[_effect]")
    a("version = 1")
    a("max_particles = 1")
    a("flags = %d" % FLAGS)
    a("action_count = 4")
    a("")
    a("[sprite]")
    a("shader = %s" % SHADER)
    a("texture = %s" % TEXTURE)
    a("")
    a("[timelimit]")
    a("value = %g" % TIME_LIMIT)
    a("")
    a("[velocity_scale]")
    a("value = 0, %g, 0" % p["vs"])
    a("")
    a("[align_to_path]")
    a("default_rotation = 0, 0, 0")
    # action 0: KillOld (floats: Age Limit; bools: Kill Less Than)
    a("")
    a("[action_0000]")
    a("action_name = killold")
    a("action_type = 10")
    a("flags = 1")
    a("version = 1")
    a("flt_0000 = %g ; Age Limit" % p["age"])
    a("bool_0000 = off ; Kill Less Than")
    # action 1: Move
    a("")
    a("[action_0001]")
    a("action_name = move")
    a("action_type = 12")
    a("flags = 1")
    a("version = 1")
    # action 2: Source. floats: Age Sigma, Color\Alpha, Parent Motion, Rate, Starting Age
    # domains: Color, Domain, Rotation, Size, Velocity; bools: Allow Rotate, Single Size
    a("")
    a("[action_0002]")
    a("action_name = source")
    a("action_type = 21")
    a("flags = 1")
    a("version = 1")
    a("flt_0000 = 0 ; Age Sigma")
    a("flt_0001 = 1 ; Color\\Alpha")
    a("flt_0002 = 1 ; Parent Motion")
    a("flt_0003 = 1000 ; Rate")
    a("flt_0004 = 0 ; Starting Age")
    a("bool_0000 = off ; Allow Rotate")
    a("bool_0001 = off ; Single Size")
    doms = [
        ("Color", 0, p["col"]),
        ("Domain", 0, (0, 0, 0)),
        ("Rotation", 0, (0, 0, 0)),
        ("Size", 0, (w, w, SSA_SIZE_Z)),
        ("Velocity", 0, (0, 0, 0)),
    ]
    for j, (nm, t, v0) in enumerate(doms):
        a("")
        a("[domain_action_0002_%04d] ; %s" % (j, nm))
        a("type = %d" % t)
        a("v0 = %g, %g, %g" % v0)
        a("v1 = 0, 0, 0")
        a("v2 = 0, 0, 0")
    # action 3: TargetColor. floats: Alpha, Scale, TimeFrom, TimeTo; vectors: Color
    a("")
    a("[action_0003]")
    a("action_name = targetcolor")
    a("action_type = 23")
    a("flags = 1")
    a("version = 1")
    a("flt_0000 = 0 ; Alpha")
    a("flt_0001 = %g ; Scale" % p["scale"])
    a("flt_0002 = %g ; TimeFrom (share of Age Limit)" % p["fade_from"])
    a("flt_0003 = 1 ; TimeTo")
    a("vec_0000 = 0, 0, 0 ; Color")
    return "\r\n".join(L) + "\r\n"


def names():
    for pr in PRESETS:
        for c in CLASSES:
            for b in range(len(MIDS)):
                for sp in SPEEDS:
                    for fd in FADES:
                        yield pr, c, b, sp, fd, "tr_%d_%s_%d%s%s" % (pr, c, b, sp, fd)


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".pe"):
            os.remove(os.path.join(OUT, f))
    n = 0
    for pr, c, b, sp, fd, nm in names():
        with open(os.path.join(OUT, nm + ".pe"), "w", encoding="cp1251", newline="") as fh:
            fh.write(pe_text(pr, c, b, sp, fd))
        n += 1
    print("written %d .pe to %s" % (n, OUT))
    if "-v" in sys.argv:
        for pr, c, b, sp, fd, nm in names():
            print(nm, params(pr, c, b, sp, fd))


if __name__ == "__main__":
    main()
