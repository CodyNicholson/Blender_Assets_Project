"""Priority 1 characters and held weapon for Cassian's campaign, "One Last Job".

Same 22-bone skeleton and clips as the rest of the cast, through story_characters.Hero.
Registered from catalog.py alongside malakor_cast.py.
"""
import math

from mathutils import Vector

import story_characters as sc
from story_characters import Hero, _at, _body_ring


def _q(hq, high, low):
    return high if hq else low


def _shell_tunic(ctx, bone, rows, color):
    sides = ctx.q["torso"]
    with ctx.mb.bound_to(bone):
        ctx.mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=ctx.hq)


def _close_hair(ctx, color):
    """Short close-cropped hair hugging the skull."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.025, 0.048), (0.208 * s, 0.212 * s, 0.194 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)


def _swept_hair(ctx, color):
    """Combed-back sleek hair with a slightly swept crown."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.045, 0.052), (0.206 * s, 0.218 * s, 0.198 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)
        mb.plate([
            _at(ctx, -0.14, -0.06, 0.17),
            _at(ctx, 0.14, -0.06, 0.17),
            _at(ctx, 0.16, 0.14, 0.14),
            _at(ctx, -0.16, 0.14, 0.14),
        ], 0.045 * s, color)


def _messy_hair(ctx, color):
    """Tousled youthful hair with angled fringe."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.022, 0.046), (0.214 * s, 0.218 * s, 0.202 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)
        mb.plate([
            _at(ctx, -0.15, -0.08, 0.16),
            _at(ctx, 0.15, -0.08, 0.16),
            _at(ctx, 0.12, -0.16, 0.08),
            _at(ctx, -0.10, -0.155, 0.075),
        ], 0.028 * s, color)


# ---- Cassian Corsair (Dockhand Corsair, Act I) ----------------------------------------------------

def cassian_corsair(ctx):
    """Younger, leaner Cassian (22-28): soot-smudged dock-canvas coat with rolled sleeves,
    raw brass gauntlet on left forearm (+X), loose double-knotted crimson sash at waist,
    open cream shirt collar, tousled dark hair (no silver, no hat, no harness)."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "canvas_dark", inner="canvas", tail_len=0.32)
    sc.sash(ctx, "gem_red")

    # Open shirt V-collar and loose sash knot tail.
    with mb.bound_to("chest"):
        mb.plate([
            (-0.08 * w * s, -0.195 * g * s, 1.36 * s),
            (0.08 * w * s, -0.195 * g * s, 1.36 * s),
            (0.0, -0.19 * g * s, 1.18 * s),
        ], 0.022 * s, "canvas")

    with mb.bound_to("hips"):
        # Double-knotted crimson sash hanging tails off right front (-X).
        mb.sphere((-0.11 * w * s, -0.215 * g * s, 0.90 * s), (0.048 * s, 0.032 * s, 0.042 * s), 6, 4, "gem_red", smooth=False)
        mb.plate([
            (-0.14 * w * s, -0.215 * g * s, 0.89 * s),
            (-0.08 * w * s, -0.215 * g * s, 0.89 * s),
            (-0.09 * w * s, -0.22 * g * s, 0.62 * s),
            (-0.16 * w * s, -0.22 * g * s, 0.66 * s),
        ], 0.018 * s, "gem_red")

    # Raw brass harbor gauntlet on left forearm (+X).
    head, tail = (Vector(p) for p in ctx.joints["lower_arm.L"])
    with mb.bound_to("lower_arm.L"):
        mb.tube(head.lerp(tail, 0.25), head.lerp(tail, 0.94), 0.082 * s, 0.072 * s, sides=_q(hq, 8, 5), color="brass")
        if hq:
            mb.tube(head.lerp(tail, 0.50), head.lerp(tail, 0.62), 0.088 * s, 0.088 * s, sides=6, color="rust")

    _messy_hair(ctx, "hair_black")
    sc._boot_cuffs(ctx, "leather_dark", flare=1.08)


# ---- Captain Corin (Skipper of The Tin Swallow) ---------------------------------------------------

def captain_corin(ctx):
    """Weathered Scrap-Winds tug skipper: patched leather vest over faded blue work shirt,
    warm wool scarf, salt-grey full beard, brass cargo buckle belt."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.26, 0.185, 1.05), (0.305, 0.205, 1.28), (0.16, 0.125, 1.38)], "cloth_blue")
    _shell_tunic(ctx, "spine", [(0.24, 0.175, 0.90), (0.262, 0.185, 1.09)], "cloth_blue")

    with mb.bound_to("chest"):
        # Patched brown leather vest panels on both sides leaving shirt center visible.
        for sx in (-1, 1):
            mb.plate([
                (sx * 0.06 * w * s, -0.195 * g * s, 1.35 * s),
                (sx * 0.24 * w * s, -0.17 * g * s, 1.33 * s),
                (sx * 0.23 * w * s, -0.17 * g * s, 1.02 * s),
                (sx * 0.05 * w * s, -0.195 * g * s, 1.02 * s),
            ], 0.025 * s, "leather_dark")
        # Lighter leather repair patch on left chest (+X).
        mb.box((0.15 * w * s, -0.21 * g * s, 1.20 * s), (0.075 * s, 0.018 * s, 0.065 * s), "leather")

    sc.scarf(ctx, "canvas")

    with mb.bound_to("hips"):
        mb.box((0.0, -0.195 * g * s, 0.92 * s), (0.095 * s, 0.03 * s, 0.07 * s), "brass")

    sc.beard_full(ctx, length=0.30)
    _close_hair(ctx, "hair_gray")
    sc._boot_cuffs(ctx, "leather_dark", flare=1.08)


# ---- Petra (Quartermaster of The Tin Swallow) -----------------------------------------------------

def petra(ctx):
    """Sharp-jawed quartermaster: coal-stained linen work shirt with dark leather vest-straps,
    cross-body leather ledger satchel on right hip (-X), brass goggles pushed up on forehead,
    brass knuckles, tied-back chestnut hair."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.23, 0.16, 1.05), (0.27, 0.18, 1.27), (0.14, 0.11, 1.36)], "canvas")
    _shell_tunic(ctx, "spine", [(0.21, 0.15, 0.90), (0.232, 0.16, 1.09)], "canvas")

    with mb.bound_to("chest"):
        # Cross-body satchel strap from left shoulder (+X) to right hip (-X).
        strap = [
            Vector(((0.20 - 0.40 * k / 4) * w * s, -0.195 * g * s, (1.33 - 0.36 * k / 4) * s))
            for k in range(5)
        ]
        mb.path(strap, [0.024 * s] * 5, 4, "leather_dark")
        # Twin vertical leather vest-straps.
        for sx in (-1, 1):
            mb.box((sx * 0.14 * w * s, -0.175 * g * s, 1.18 * s), (0.042 * s, 0.024 * s, 0.30 * s), "leather_dark")

    # Leather ledger satchel on right hip (-X).
    with mb.bound_to("hips"):
        mb.box((-0.27 * w * s, -0.02 * s, 0.86 * s), (0.10 * s, 0.22 * s, 0.20 * s), "leather_dark")
        mb.box((-0.315 * w * s, -0.02 * s, 0.89 * s), (0.025 * s, 0.07 * s, 0.05 * s), "brass")

    # Brass knuckle bands on hands.
    for side in ("L", "R"):
        bone = f"hand.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.box(head.lerp(tail, 0.65), (0.068 * s, 0.046 * s, 0.032 * s), "brass")

    sc.goggles_up(ctx)
    _close_hair(ctx, "hair_brown")
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0.0, 0.21, 0.04), (0.08 * s, 0.095 * s, 0.085 * s), _q(hq, 8, 5), 4, "hair_brown", smooth=hq)

    sc._boot_cuffs(ctx, "leather_dark", flare=1.06)


# ---- Commodore Haldane (Cirrus Tax-Commodore) -----------------------------------------------------

def commodore_haldane(ctx):
    """Cold high-collared Cirrus tax-commodore: slate-navy Armada greatcoat trimmed in gold,
    heavy iron-and-gold epaulettes, brass monocle over right eye (-X), clipped silver-grey hair."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "navy", inner="gold", tail_len=0.40)
    sc.high_collar(ctx, "navy")

    with mb.bound_to("chest"):
        # Gold double-breasted lapel bars.
        for rz in (1.26, 1.18, 1.10):
            mb.box((0.0, -0.205 * g * s, rz * s), (0.14 * w * s, 0.02 * s, 0.022 * s), "gold")
        # Heavy iron-and-gold epaulettes.
        for sign in (-1, 1):
            mb.box((sign * 0.27 * w * s, 0.0, 1.34 * s), (0.13 * s, 0.17 * s, 0.042 * s), "iron")
            mb.box((sign * 0.28 * w * s, 0.0, 1.365 * s), (0.10 * s, 0.14 * s, 0.018 * s), "gold")

    # Brass ledger monocle over right eye (-X).
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, -0.068, -0.185, 0.015), (0.042 * s, 0.012 * s, 0.042 * s), 6, 4, "gold", smooth=False)
        mb.sphere(_at(ctx, -0.068, -0.19, 0.015), (0.028 * s, 0.01 * s, 0.028 * s), 6, 3, "glass", smooth=False)

    _swept_hair(ctx, "hair_gray")
    sc._boot_cuffs(ctx, "cloth_black", flare=1.08)


# ---- Young Vane (12-year-old Barge Nine Orphan) ---------------------------------------------------

def young_vane(ctx):
    """Twelve-year-old Barge Nine orphan: undersized torn slate prison shift, snapped iron
    wrist cuffs on both forearms, oversized bright crimson sash looped twice round waist."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.24, 0.17, 1.05), (0.28, 0.19, 1.27), (0.145, 0.115, 1.37)], "canvas_dark")
    _shell_tunic(ctx, "spine", [(0.22, 0.16, 0.90), (0.242, 0.17, 1.09)], "canvas_dark")

    # Oversized ragged prison shift hem.
    with mb.bound_to("hips"):
        arc = _q(hq, 8, 5)
        mb.loft([
            _body_ring(ctx, 0.24, 0.17, 0.94, arc),
            _body_ring(ctx, 0.275, 0.195, 0.72, arc),
        ], lambda i, j: "canvas" if (i == 1 and j % 2 == 0) else "canvas_dark", smooth=hq)

    sc.sash(ctx, "gem_red")
    with mb.bound_to("hips"):
        mb.sphere((0.0, -0.21 * g * s, 0.92 * s), (0.052 * s, 0.036 * s, 0.044 * s), 6, 4, "gem_red", smooth=False)
        mb.plate([
            (-0.04 * s, -0.21 * g * s, 0.90 * s),
            (0.04 * s, -0.21 * g * s, 0.90 * s),
            (0.08 * s, -0.22 * g * s, 0.65 * s),
            (-0.02 * s, -0.22 * g * s, 0.68 * s),
        ], 0.02 * s, "gem_red")

    # Snapped iron wrist cuffs on both forearms.
    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.tube(head.lerp(tail, 0.74), head.lerp(tail, 0.93), 0.086 * s, 0.082 * s, sides=_q(hq, 7, 5), color="iron")

    _messy_hair(ctx, "hair_black")
    sc._boot_cuffs(ctx, "leather_dark", flare=1.05)


# ---- Commissar Darrow (Stratum Political Minder) --------------------------------------------------

def commissar_darrow(ctx):
    """Crisp white-and-crimson Stratum tribunal greatcoat, silver shoulder cord,
    high crimson collar, slicked black hair, pale severe features."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "cloth_white", inner="gem_red", tail_len=0.44)
    sc.high_collar(ctx, "gem_red")
    sc.sash(ctx, "gem_red")

    with mb.bound_to("chest"):
        # Braided silver shoulder cord across right chest (-X).
        cord = [
            Vector(((-0.24 + 0.22 * k / 4) * w * s, (-0.185 - 0.03 * math.sin(math.pi * k / 4)) * g * s, (1.33 - 0.16 * math.sin(math.pi * k / 4)) * s))
            for k in range(5)
        ]
        mb.path(cord, [0.018 * s] * 5, 4, "silver")
        for sign in (-1, 1):
            mb.box((sign * 0.26 * w * s, 0.0, 1.34 * s), (0.11 * s, 0.15 * s, 0.032 * s), "gem_red")

    _swept_hair(ctx, "hair_black")
    sc._boot_cuffs(ctx, "cloth_black", flare=1.08)


# ---- Held Weapon: Harbor Sabre --------------------------------------------------------------------

def harbor_sabre(mb, hq):
    """Heavy notched crane-blade boarding sabre with hemp grip and brass knuckle-bow."""
    sides = _q(hq, 8, 5)
    # Hemp-wrapped grip and pommel.
    mb.sphere((0, 0, -0.02), (0.036, 0.036, 0.034), 6, 4, "brass", smooth=False)
    mb.tube((0, 0, 0.0), (0, 0, 0.20), 0.026, 0.024, sides=sides, color="rope")
    # Guard plate and curved brass knuckle-bow.
    mb.box((0, -0.02, 0.21), (0.065, 0.16, 0.024), "brass")
    bow_pts = [
        (0.0, -0.09, 0.21),
        (0.0, -0.13, 0.14),
        (0.0, -0.12, 0.06),
        (0.0, -0.03, 0.00),
    ]
    mb.path(bow_pts, [0.014] * len(bow_pts), 4, "brass")
    # Broad curved crane-blade with distinct notched spine near tip.
    blade_pts = [
        (0.0, -0.04, 0.22),
        (0.0, 0.04, 0.22),
        (0.0, 0.055, 0.56),
        (0.0, 0.028, 0.59),   # notch cut in spine
        (0.0, 0.062, 0.65),
        (0.0, 0.025, 0.90),
        (0.0, -0.035, 0.97),  # clipped point
        (0.0, -0.068, 0.72),
        (0.0, -0.058, 0.44),
    ]
    mb.plate(blade_pts, 0.018, "iron")
    if hq:
        # Bright honed edge highlight strip.
        mb.plate([
            (0.0, -0.04, 0.22),
            (0.0, -0.025, 0.22),
            (0.0, -0.042, 0.70),
            (0.0, -0.035, 0.97),
            (0.0, -0.068, 0.72),
            (0.0, -0.058, 0.44),
        ], 0.020, "iron_light")
    mb.socket("grip", (0, 0, 0.10))
    mb.socket("trail_tip", (0, -0.02, 0.98))


# ---- Registration tables read by catalog.py -------------------------------------------------------

FEATURES = {
    "cassian_corsair": cassian_corsair,
    "captain_corin": captain_corin,
    "petra": petra,
    "commodore_haldane": commodore_haldane,
    "young_vane": young_vane,
    "commissar_darrow": commissar_darrow,
}

CAST = {
    "CassianCorsair": Hero(
        mouth=True, skin="skin_mid", hair="hair_black", top="canvas_dark", legs="leather_dark",
        boots="leather_dark", belt="gem_red", sleeve="canvas_dark", forearm="skin_mid", glove="skin_mid",
        scale=1.02, width=0.96, girth=0.94, arm_bulk=1.00, leg_bulk=0.98, brow=0, iris="amber",
        features=[("cassian_corsair",)],
    ),
    "CaptainCorin": Hero(
        mouth=True, skin="skin_mid", hair="hair_gray", top="cloth_blue", legs="canvas_dark",
        boots="leather_dark", belt="leather_dark", sleeve="cloth_blue", forearm="cloth_blue", glove="leather_dark",
        scale=1.00, width=1.02, girth=1.00, arm_bulk=1.04, leg_bulk=1.00, brow=0, iris="eye_dark",
        features=[("captain_corin",)],
    ),
    "Petra": Hero(
        mouth=True, skin="skin_light", hair="hair_brown", top="canvas", legs="leather_dark",
        boots="leather_dark", belt="leather_dark", sleeve="canvas", forearm="skin_light", glove="brass",
        scale=0.96, width=0.84, girth=0.82, arm_bulk=0.86, leg_bulk=0.88, brow=1, iris="amber",
        features=[("petra",)],
    ),
    "CommodoreHaldane": Hero(
        mouth=True, skin="skin_light", hair="hair_gray", top="navy", legs="cloth_black",
        boots="cloth_black", belt="gold", sleeve="navy", forearm="navy", glove="cloth_white",
        scale=1.03, width=0.92, girth=0.90, arm_bulk=0.92, leg_bulk=0.94, brow=1, iris="gem_blue",
        features=[("commodore_haldane",)],
    ),
    "YoungVane": Hero(
        mouth=True, skin="skin_light", hair="hair_black", top="canvas_dark", legs="canvas_dark",
        boots="leather_dark", belt="gem_red", sleeve="canvas_dark", forearm="skin_light", glove="skin_light",
        scale=0.78, width=0.82, girth=0.80, arm_bulk=0.82, leg_bulk=0.84, brow=1, iris="eye_dark",
        features=[("young_vane",)],
    ),
    "CommissarDarrow": Hero(
        mouth=True, skin="skin_light", hair="hair_black", top="cloth_white", legs="cloth_black",
        boots="cloth_black", belt="gem_red", sleeve="cloth_white", forearm="cloth_white", glove="cloth_black",
        scale=1.02, width=0.86, girth=0.82, arm_bulk=0.88, leg_bulk=0.90, brow=1, iris="gem_blue",
        features=[("commissar_darrow",)],
    ),
}

PROPS = {
    "SM_Prop_HarborSabre": harbor_sabre,
}

FACTIONS = {
    "SK_CassianCorsair": "Scrap",
    "SK_CaptainCorin": "Scrap",
    "SK_Petra": "Scrap",
    "SK_CommodoreHaldane": "Gilded",
    "SK_YoungVane": "Crimson",
    "SK_CommissarDarrow": "Gilded",
    "SM_Prop_HarborSabre": "Scrap",
}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
