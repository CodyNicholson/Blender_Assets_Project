"""Priority 1 characters and weapons for Sable's campaign, "Twelve Silvers".

Same 22-bone skeleton and clips as the rest of the cast, through story_characters.Hero.
Registered from catalog.py alongside lyra_cast.py.
"""
import math

from mathutils import Matrix, Vector

import story_characters as sc
from story_characters import Hero, _at, _body_ring


def _q(hq, high, low):
    return high if hq else low


def _cropped_hair(ctx, color, side_part=True, length=0.0):
    """Short cropped bob/cut hugging the head without hiding the face (no hood, mask, or hat)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Full crown dome slightly set back to hug the skull smoothly.
        mb.sphere(_at(ctx, 0, 0.032, 0.042), (0.214 * s, 0.216 * s, 0.205 * s), _q(hq, 12, 7), _q(hq, 7, 4), color, smooth=hq)
        # Tapered nape back hugging the neck.
        mb.loft([
            [_at(ctx, -0.175, 0.03, 0.02), _at(ctx, -0.15, 0.165, 0.02), _at(ctx, 0.15, 0.165, 0.02), _at(ctx, 0.175, 0.03, 0.02)],
            [_at(ctx, -0.16, 0.04, -0.10 - length), _at(ctx, -0.125, 0.14, -0.11 - length), _at(ctx, 0.125, 0.14, -0.11 - length), _at(ctx, 0.16, 0.04, -0.10 - length)],
        ], color, smooth=False)
        # Cheek-hugging side locks placed flush to the temples (no outward flare).
        for sign in (-1, 1):
            mb.plate([
                _at(ctx, sign * 0.165, 0.02, 0.07),
                _at(ctx, sign * 0.185, -0.05, 0.02),
                _at(ctx, sign * 0.165, -0.045, -0.11 - length * 0.5),
                _at(ctx, sign * 0.125, 0.03, -0.08),
            ], 0.024 * s, color)
        # Flush contoured side-parted fringe curved down onto the forehead (never sticking out).
        part_x = -0.03 if side_part else 0.0
        fringe = [
            [_at(ctx, -0.15, -0.10, 0.14), _at(ctx, part_x, -0.14, 0.155), _at(ctx, 0.15, -0.10, 0.14)],
            [_at(ctx, -0.135, -0.14, 0.085), _at(ctx, part_x + 0.02, -0.165, 0.075), _at(ctx, 0.135, -0.14, 0.09)],
        ]
        mb.loft(fringe, color, smooth=False)


def _forearm_wraps(ctx, color, stripe=None):
    """Cloth forearm wraps on both arms."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sides = _q(hq, 7, 4)
    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            turns = _q(hq, 4, 2)
            for k in range(turns):
                t0 = 0.18 + 0.62 * k / turns
                t1 = t0 + 0.13
                c = stripe if (stripe and k % 2 == 1) else color
                mb.tube(head.lerp(tail, t0), head.lerp(tail, t1), 0.068 * s, 0.064 * s, sides=sides, color=c)


def _shell_tunic(ctx, bone, rows, color):
    sides = ctx.q["torso"]
    with ctx.mb.bound_to(bone):
        ctx.mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=ctx.hq)


# ---- Sable Apprentice (Cellar Blade) ---------------------------------------------------------------

def sable_apprentice(ctx):
    """Teenage Sable in an oversized soot-charcoal Guild tunic cinched with raw hemp rope,
    dye-stained forearm wraps, cropped hair (no cowl/mask/kasa), a crimson-waxed silk ribbon
    pinned at her hip, and a scarred leather shoulder sling."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    # Oversized tunic hanging past the hips.
    _shell_tunic(ctx, "chest", [(0.27, 0.185, 1.05), (0.33, 0.205, 1.27), (0.17, 0.125, 1.38)], "cloth_black")
    _shell_tunic(ctx, "spine", [(0.25, 0.18, 0.90), (0.275, 0.19, 1.09)], "cloth_black")
    # Slanted Guild tunic overlap hem and open V-neck undershirt.
    with mb.bound_to("chest"):
        mb.plate([
            (-0.075 * s, -0.195 * g * s, 1.36 * s),
            (0.075 * s, -0.195 * g * s, 1.36 * s),
            (0.0, -0.19 * g * s, 1.18 * s),
        ], 0.025 * s, "canvas_dark")
        # Low folded collar ring.
        mb.lathe([(0.135 * s, 1.34 * s), (0.165 * s, 1.40 * s), (0.145 * s, 1.425 * s)], _q(hq, 8, 5), "canvas_dark", smooth=False, caps=(False, False))
        # Scarred leather sling across the torso (right shoulder to left hip).
        strap = [
            Vector(((-0.24 + 0.48 * k / 5) * w * s, -(0.205 - 0.015 * k / 5) * g * s - 0.016 * s, (1.31 - 0.34 * k / 5) * s))
            for k in range(6)
        ]
        mb.path(strap, [0.024 * s] * 6, 4, "leather")
        # Small ash-chalk pouch at back of shoulder.
        mb.box((0.17 * w * s, -0.18 * g * s, 1.07 * s), (0.065 * s, 0.05 * s, 0.085 * s), "leather_dark")

    # Flared oversized tunic skirt hanging from hips.
    with mb.bound_to("hips"):
        arc = _q(hq, 10, 6)
        rows = [(0.26, 0.19, 0.94), (0.295, 0.215, 0.78), (0.33, 0.24, 0.64)]
        rings = []
        for rx, ry, z in rows:
            ring = []
            for j in range(arc):
                a = 2 * math.pi * j / arc
                ring.append((rx * s * w * math.cos(a), ry * g * s * math.sin(a), z * s))
            rings.append(ring)
        mb.loft(rings, lambda i, j: "canvas_dark" if i == 2 and j % 2 == 0 else "cloth_black", smooth=hq)

        # Raw hemp rope belt cinched twice around the waist.
        for dz in (0.945, 0.915):
            ring = [
                (0.282 * w * s * math.cos(2 * math.pi * j / _q(hq, 10, 6)),
                 0.206 * g * s * math.sin(2 * math.pi * j / _q(hq, 10, 6)),
                 dz * s)
                for j in range(_q(hq, 10, 6) + 1)
            ]
            mb.path(ring, [0.022 * s] * len(ring), 4, "rope")

        # Rope knot + crimson-waxed silk ribbon pinned at left hip (+X).
        mb.sphere((0.14 * w * s, -0.22 * g * s, 0.93 * s), 0.032 * s, 5, 3, "rope", smooth=False)
        mb.plate([
            (0.19 * w * s, -0.20 * g * s, 0.91 * s),
            (0.24 * w * s, -0.18 * g * s, 0.91 * s),
            (0.27 * w * s, -0.19 * g * s, 0.69 * s),
            (0.21 * w * s, -0.21 * g * s, 0.72 * s),
        ], 0.012 * s, "cloth_black")
        mb.sphere((0.215 * w * s, -0.215 * g * s, 0.895 * s), 0.026 * s, 6, 4, "gem_red", smooth=False)

    # Rolled oversized sleeves above the forearm wraps.
    for side in ("L", "R"):
        bone = f"upper_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.tube(head.lerp(tail, 0.0), head.lerp(tail, 0.95), 0.095 * s, 0.088 * s, sides=_q(hq, 7, 4), color="cloth_black")
            mb.tube(head.lerp(tail, 0.82), head.lerp(tail, 1.0), 0.096 * s, 0.092 * s, sides=_q(hq, 7, 4), color="canvas_dark")

    _forearm_wraps(ctx, "canvas", "canvas_dark")
    _cropped_hair(ctx, "hair_black", side_part=True, length=0.02)
    sc._boot_cuffs(ctx, "leather_dark", flare=1.1, cords="rope")


# ---- Master Veren (Keeper of the Cellar) -----------------------------------------------------------

def master_veren(ctx):
    """Tall, immaculate Keeper of the Cellar in a slate-black high-collared tailor coat,
    grey gloves, combed-back silver hair, and a silver clove-satchet fob on his chest."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "cloth_black", inner="navy", tail_len=0.36)
    sc.high_collar(ctx, "navy")

    with mb.bound_to("chest"):
        # Crisp double-breasted silver button rows & lapel trim.
        for sign in (-1, 1):
            for k in range(_q(hq, 4, 2)):
                z = (1.29 - k * _q(hq, 0.072, 0.14)) * s
                mb.sphere((sign * 0.068 * w * s, -0.196 * g * s, z), 0.013 * s, 5, 3, "silver", smooth=False)
            # Lapel edge.
            mb.tube((sign * 0.09 * w * s, -0.185 * g * s, 1.35 * s), (sign * 0.065 * w * s, -0.205 * g * s, 1.08 * s), 0.014 * s, 0.01 * s, sides=3, color="navy")
        # Silver clove-satchet fob draped from lapel to pocket.
        chain = [
            Vector(((-0.04 + 0.18 * k / 4) * w * s, -0.212 * g * s, (1.24 - 0.06 * math.sin(math.pi * k / 4)) * s))
            for k in range(5)
        ]
        mb.path(chain, [0.008 * s] * 5, 3, "silver")
        mb.sphere((0.14 * w * s, -0.21 * g * s, 1.18 * s), 0.022 * s, 5, 3, "silver", smooth=False)
        # Shoulder epaults (subtle tailored ridge).
        for sign in (-1, 1):
            mb.box((sign * 0.25 * w * s, 0.0, 1.34 * s), (0.11 * s, 0.16 * s, 0.032 * s), "navy")

    # Neat folded cuffs.
    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.tube(head.lerp(tail, 0.68), head.lerp(tail, 0.92), 0.072 * s, 0.068 * s, sides=_q(hq, 7, 4), color="navy")
            mb.sphere(head.lerp(tail, 0.78) + Vector((0.06 * s * (1 if side == "L" else -1), 0, 0)), 0.013 * s, 4, 3, "silver", smooth=False)

    # Combed-back silver hair sitting cleanly flush on the skull.
    sc.hair_slick(ctx)
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.05, 0.045), (0.205 * s, 0.21 * s, 0.192 * s), _q(hq, 10, 6), _q(hq, 6, 4), "hair_gray", smooth=hq)


# ---- Lark (Senior Apprentice) ----------------------------------------------------------------------

def lark(ctx):
    """Lean senior apprentice in a rolled-sleeve shirt, patched dark waistcoat, soot-stained cuffs,
    and a small brass desk key hanging on a neck cord."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    # Waistcoat over rolled linen shirt.
    _shell_tunic(ctx, "chest", [(0.24, 0.17, 1.06), (0.295, 0.19, 1.28), (0.15, 0.115, 1.38)], "leather")
    _shell_tunic(ctx, "spine", [(0.22, 0.16, 0.92), (0.245, 0.172, 1.1)], "leather")

    with mb.bound_to("chest"):
        # Pale shirt V-front.
        mb.plate([
            (-0.08 * s, -0.19 * g * s, 1.36 * s),
            (0.08 * s, -0.19 * g * s, 1.36 * s),
            (0.0, -0.185 * g * s, 1.14 * s),
        ], 0.022 * s, "canvas")
        # Canvas patch sewn on the left side (+X) of the waistcoat.
        mb.box((0.12 * w * s, -0.188 * g * s, 1.16 * s), (0.08 * s, 0.02 * s, 0.095 * s), "canvas_dark")
        # Neck cord holding the stolen brass desk key.
        cord = [
            Vector((-0.09 * s, -0.16 * g * s, 1.36 * s)),
            Vector((0.0, -0.215 * g * s, 1.19 * s)),
            Vector((0.09 * s, -0.16 * g * s, 1.36 * s)),
        ]
        mb.path(cord, [0.008 * s] * 3, 3, "rope")
        # Brass key ring and bit.
        mb.sphere((0.0, -0.22 * g * s, 1.16 * s), 0.022 * s, 5, 3, "brass", smooth=False)
        mb.tube((0.0, -0.22 * g * s, 1.15 * s), (0.0, -0.22 * g * s, 1.07 * s), 0.008 * s, sides=4, color="brass")
        mb.box((0.018 * s, -0.22 * g * s, 1.08 * s), (0.028 * s, 0.012 * s, 0.022 * s), "brass")

    # Rolled sleeves & soot-stained cuffs.
    for side in ("L", "R"):
        bone = f"upper_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.tube(head.lerp(tail, 0.0), head.lerp(tail, 0.92), 0.082 * s, 0.076 * s, sides=_q(hq, 6, 4), color="canvas")
            mb.tube(head.lerp(tail, 0.78), head.lerp(tail, 0.96), 0.088 * s, 0.084 * s, sides=_q(hq, 6, 4), color="canvas_dark")

    _forearm_wraps(ctx, "canvas_dark")
    _cropped_hair(ctx, "hair_brown", side_part=False, length=0.01)
    sc._boot_cuffs(ctx, "leather_dark", flare=1.08)


# ---- Nora (Sable's Younger Sister) -----------------------------------------------------------------

def nora(ctx):
    """Sixteen-year-old Nora: matches Sable's cropped black hair and silver eyes, wearing a
    smaller charcoal tunic brightened by a painted-blue Free Haven harbor scarf."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.23, 0.165, 1.06), (0.28, 0.185, 1.27), (0.14, 0.11, 1.37)], "canvas_dark")
    _shell_tunic(ctx, "spine", [(0.21, 0.155, 0.91), (0.235, 0.165, 1.09)], "canvas_dark")

    # Painted-blue harbor scarf wrapped at the neck with a trailing end.
    with mb.bound_to("chest"):
        mb.lathe([(0.155 * s, 1.30 * s), (0.185 * s, 1.36 * s), (0.145 * s, 1.425 * s)], _q(hq, 8, 5), "cloth_blue", smooth=False)
        mb.plate([
            (0.06 * s, -0.175 * g * s, 1.33 * s),
            (0.14 * s, -0.16 * g * s, 1.33 * s),
            (0.165 * s, -0.19 * g * s, 1.02 * s),
            (0.08 * s, -0.205 * g * s, 1.05 * s),
        ], 0.02 * s, "cloth_blue")
        # Small brass button on shoulder.
        mb.sphere((-0.11 * w * s, -0.16 * g * s, 1.33 * s), 0.015 * s, 5, 3, "brass", smooth=False)

    # Short flared tunic hem.
    with mb.bound_to("hips"):
        arc = _q(hq, 8, 5)
        rings = []
        for rx, ry, z in ((0.22, 0.165, 0.93), (0.265, 0.195, 0.72), (0.30, 0.22, 0.56)):
            rings.append([(rx * s * w * math.cos(2 * math.pi * j / arc), ry * g * s * math.sin(2 * math.pi * j / arc), z * s) for j in range(arc)])
        mb.loft(rings, lambda i, _j: "cloth_blue" if i == 2 else "canvas_dark", smooth=hq)

    _cropped_hair(ctx, "hair_black", side_part=True, length=0.04)
    sc._boot_cuffs(ctx, "leather", flare=1.06)


# ---- Held Weapons ----------------------------------------------------------------------------------

def cellar_knife(mb, hq):
    """A single twine-wrapped rigging knife: matte dark iron blade with a slight clip point
    and worn oak grip wound tightly with hemp cord."""
    sides = _q(hq, 6, 4)
    # Pommel & worn oak grip.
    mb.tube((0, 0, 0.0), (0, 0, 0.03), 0.022, 0.026, sides=sides, color="iron")
    mb.tube((0, 0, 0.03), (0, 0, 0.22), 0.024, 0.022, sides=sides, color="wood_dark")
    # Hemp twine wrapping along the grip.
    if hq:
        mb.lathe([(0.025 + 0.004 * (k % 2), 0.045 + 0.155 * k / 8) for k in range(9)], 6, "rope", smooth=False)
    else:
        mb.tube((0, 0, 0.06), (0, 0, 0.19), 0.029, sides=4, color="rope")
    # Compact iron cross-collar guard.
    mb.box((0, 0, 0.232), (0.095, 0.032, 0.024), "iron")
    # Matte dark steel clip-point blade.
    blade_pts = [
        (0.0, 0.0, 0.244),
        (-0.028, 0.0, 0.244),
        (-0.032, 0.0, 0.50),
        (-0.004, 0.0, 0.65),
        (0.026, 0.0, 0.54),
        (0.028, 0.0, 0.244),
    ] if hq else [
        (-0.03, 0.0, 0.244),
        (-0.03, 0.0, 0.50),
        (0.0, 0.0, 0.65),
        (0.03, 0.0, 0.244),
    ]
    mb.plate(blade_pts, 0.016, "steel")
    if hq:
        mb.plate([(0.004, 0.0, 0.26), (0.024, 0.0, 0.26), (0.022, 0.0, 0.53), (0.0, 0.0, 0.64)], 0.012, "iron_light")
    mb.socket("grip", (0, 0, 0.12))
    mb.socket("trail_tip", (0, 0, 0.65))


def tailor_shears(mb, hq):
    """Master Veren's weapon: long brass-hinged tailor shears sharpened like twin blades."""
    sides = _q(hq, 8, 5)
    # Twin brass finger loops at the base.
    loop_sides = _q(hq, 8, 6)
    for x_off, r in ((-0.052, 0.044), (0.052, 0.056)):
        ring = [(x_off + r * math.cos(2 * math.pi * k / loop_sides), 0.0, 0.06 + r * math.sin(2 * math.pi * k / loop_sides)) for k in range(loop_sides + 1)]
        mb.path(ring, [0.014] * len(ring), 4, "brass")
        mb.tube((x_off, 0.0, 0.06 + r), (x_off * 0.25, 0.0, 0.25), 0.016, 0.014, sides=4, color="brass")
    # Pivot rivet.
    mb.tube((0.0, -0.022, 0.285), (0.0, 0.022, 0.285), 0.024, sides=sides, color="brass")
    # Twin tapered scissor blades offset slightly across Y so they cross cleanly.
    mb.plate([(-0.026, -0.010, 0.26), (0.022, -0.010, 0.26), (0.006, -0.010, 0.86), (-0.012, -0.010, 0.82)], 0.012, "steel")
    mb.plate([(-0.022, 0.010, 0.26), (0.026, 0.010, 0.26), (0.012, 0.010, 0.82), (-0.006, 0.010, 0.86)], 0.012, "iron_light")
    if hq:
        mb.sphere((0.0, -0.026, 0.285), 0.012, 5, 3, "gold", smooth=False)
        mb.sphere((0.0, 0.026, 0.285), 0.012, 5, 3, "gold", smooth=False)
    mb.socket("grip", (0, 0, 0.16))
    mb.socket("trail_tip", (0, 0, 0.86))


# ---- Registration tables read by catalog.py --------------------------------------------------------

FEATURES = {
    "sable_apprentice": sable_apprentice,
    "master_veren": master_veren,
    "lark": lark,
    "nora": nora,
}

CAST = {
    "SableApprentice": Hero(
        mouth=False, skin="skin_light", hair="hair_black", top="cloth_black", legs="cloth_black",
        boots="leather_dark", belt="rope", sleeve="cloth_black", forearm="skin_light", glove="skin_light",
        scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=0, iris="silver",
        features=[("sable_apprentice",)],
    ),
    "MasterVeren": Hero(
        mouth=True, skin="skin_light", hair="hair_gray", top="cloth_black", legs="cloth_black",
        boots="cloth_black", belt="leather_dark", sleeve="cloth_black", forearm="cloth_black", glove="canvas_dark",
        scale=1.04, width=0.86, girth=0.82, arm_bulk=0.86, leg_bulk=0.92, brow=1, iris="eye_dark",
        features=[("master_veren",)],
    ),
    "Lark": Hero(
        mouth=True, skin="skin_mid", hair="hair_brown", top="leather", legs="canvas_dark",
        boots="leather_dark", belt="leather_dark", sleeve="canvas", forearm="skin_mid", glove="skin_mid",
        scale=0.98, width=0.82, girth=0.8, arm_bulk=0.85, leg_bulk=0.9, brow=-1, iris="leather",
        features=[("lark",)],
    ),
    "Nora": Hero(
        mouth=True, skin="skin_light", hair="hair_black", top="canvas_dark", legs="cloth_black",
        boots="leather", belt="cloth_blue", sleeve="canvas_dark", forearm="skin_light", glove="skin_light",
        scale=0.91, width=0.72, girth=0.74, arm_bulk=0.78, leg_bulk=0.84, brow=0, iris="silver",
        features=[("nora",)],
    ),
}

PROPS = {
    "SM_Prop_CellarKnife": cellar_knife,
    "SM_Prop_TailorShears": tailor_shears,
}

FACTIONS = {
    "SK_SableApprentice": "Shadow",
    "SK_MasterVeren": "Shadow",
    "SK_Lark": "Shadow",
    "SK_Nora": "Nomad",
    "SM_Prop_CellarKnife": "Shadow",
    "SM_Prop_TailorShears": "Shadow",
}

CLIPS = {
    "SableApprentice": sc.SABLE_CLIPS,
}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
    sc.EXTRA_CLIPS.update(CLIPS)
