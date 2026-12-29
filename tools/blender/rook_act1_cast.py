"""Act I young and hooded cameo character models for Rook's campaign, "Page Forty".

- SK_RookYoung: Rook at age 9–14 as a convoy powder boy (compact sturdy boy, tight black curls,
  clean-shaven young Rook face with optional powder smudge, oversized cream convoy work shirt
  with rolled sleeves, hemp rope waist tie, patched navy breeches, scuffed leather boots).
- SK_VaneYoung: Vane at age 12 on Barge Nine and the Sovereign Gale's helm (skinny defiant boy,
  tousled golden-brown hair with NO red bandana yet, hazel-green eyes, ragged too-big canvas
  debtor shirt, dark iron wrist shackle cuffs, twine waist tie, patched dark breeches, worn boots).
- SK_ThorneHooded: Dr. Thorne as the hooded prisoner for Tartarus Aloft (tall slim frame in a
  thin pale linen prisoner shirt, dark trousers, black boots, iron wrist manacles, and a solid
  generously-sized draped burlap hood tied with hemp rope at the throat so zero face or eyes
  can ever poke through from any angle on HQ or LQ).

Registered from catalog.py. Never edits story_characters.py, character_styles.py, or pirate_captains.py.
"""
import math

from mathutils import Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

PLAIN = {
    "canvas", "canvas_dark", "enamel", "cloth_white", "cloth_black", "cloth_brown", "navy",
    "rock_dark", "rope", "leather", "leather_dark", "iron", "iron_light",
    "skin_dark", "skin_mid", "hair_black", "hair_brown", "hair_gray",
    "wood_light", "wood_deck", "wood_mid", "toxic_dark", "eye_white", "eye_dark",
}


# ---- Shared solid LQ eye helper (outward normals guaranteed on both sides) -------------------------

def _lq_eyes(ctx, iris="eye_dark", brow_color="hair_black", brow_z=0.072, eye_h=0.020, eye_z=0.028):
    """Solid closed outward-facing LQ eye & iris prisms so Unity never backface-culls."""
    mb, s = ctx.mb, ctx.s
    for sign in (1, -1):
        ex_in, ex_out = sign * 0.032, sign * 0.104
        y_in, y_out = -0.180, -0.154
        r0 = [
            _at(ctx, ex_in, y_in + 0.02, eye_z - eye_h),
            _at(ctx, ex_out, y_out + 0.02, eye_z - eye_h),
            _at(ctx, ex_out, y_out + 0.02, eye_z + eye_h),
            _at(ctx, ex_in, y_in + 0.02, eye_z + eye_h),
        ]
        r1 = [
            _at(ctx, ex_in, y_in - 0.004, eye_z - eye_h),
            _at(ctx, ex_out, y_out - 0.004, eye_z - eye_h),
            _at(ctx, ex_out, y_out - 0.004, eye_z + eye_h),
            _at(ctx, ex_in, y_in - 0.004, eye_z + eye_h),
        ]
        if sign < 0:
            r0, r1 = list(reversed(r0)), list(reversed(r1))
        mb.loft([r0, r1], "eye_white", caps=(False, True))

        px_in, px_out = sign * 0.044, sign * 0.090
        py_in, py_out = -0.176, -0.159
        ih = eye_h * 0.90
        p0 = [
            _at(ctx, px_in, py_in + 0.016, eye_z - ih),
            _at(ctx, px_out, py_out + 0.016, eye_z - ih),
            _at(ctx, px_out, py_out + 0.016, eye_z + ih),
            _at(ctx, px_in, py_in + 0.016, eye_z + ih),
        ]
        p1 = [
            _at(ctx, px_in, py_in - 0.013, eye_z - ih),
            _at(ctx, px_out, py_out - 0.013, eye_z - ih),
            _at(ctx, px_out, py_out - 0.013, eye_z + ih),
            _at(ctx, px_in, py_in - 0.013, eye_z + ih),
        ]
        if sign < 0:
            p0, p1 = list(reversed(p0)), list(reversed(p1))
        mb.loft([p0, p1], iris, caps=(False, True))
        mb.tube(_at(ctx, sign * 0.024, -0.184, brow_z), _at(ctx, sign * 0.120, -0.156, brow_z - 0.004), 0.011 * s, sides=3, color=brow_color)


def _rope_belt(ctx, z=0.88, rx=0.23, ry=0.175, knot_x=0.08):
    """Knotted hemp rope waist belt with short hanging tails."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 12 if hq else 8
    loop = [Vector((rx * math.sin(2 * math.pi * k / n), -ry * math.cos(2 * math.pi * k / n), z)) * s for k in range(n + 1)]
    with mb.bound_to("hips"):
        mb.path(loop, [0.016 * s] * (n + 1), 4 if hq else 3, "rope")
        knot = Vector((knot_x, -ry - 0.012, z)) * s
        mb.sphere(knot, 0.026 * s, 5 if hq else 4, 3, "rope", smooth=False)
        for dx in (-0.018, 0.020):
            mb.path([knot, knot + Vector((dx, -0.010, -0.085)) * s, knot + Vector((dx * 1.4, -0.005, -0.155)) * s],
                    [0.012 * s, 0.010 * s, 0.007 * s], 3, "rope")


def _boot_cuffs(ctx, r_bot=0.086, r_top=0.078, color="leather"):
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(r_bot - 0.008, -0.010), (r_bot + 0.004, 0.002), (r_bot, 0.082), (r_top, 0.095)], color, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.088, r_bot * s, (r_top + 0.004) * s, sides=4, color=color)


# ---- SK_RookYoung (Age 9–14 Powder Boy) ------------------------------------------------------------

def rook_young_boy(ctx):
    """Young Rook: compact sturdy convoy boy, tight black curls, clean-shaven face with a coal smudge,
    oversized cream work shirt with rolled sleeves, rope belt, patched navy breeches, scuffed boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Oversized rumpled convoy shirt torso (chest + spine) — unified cream canvas, softer shoulders.
    chest_rows = [
        (0.258, 0.192, 0.186, 1.04, 1.04, 1.04),
        (0.304, 0.214, 0.204, 1.18, 1.19, 1.19),
        (0.278, 0.178, 0.186, 1.31, 1.34, 1.34),
        (0.166, 0.120, 0.128, 1.36, 1.40, 1.39),
    ]
    def shirt_paint(i, az):
        if i == 3 and az < 38:
            return ctx.hero.skin
        return "canvas"
    cs._rook_shell(ctx, "chest", chest_rows, shirt_paint)

    waist_rows = [
        (0.242, 0.182, 0.174, 0.90, 0.90, 0.90),
        (0.258, 0.190, 0.184, 1.00, 1.00, 1.00),
        (0.264, 0.194, 0.188, 1.09, 1.09, 1.09),
    ]
    cs._rook_shell(ctx, "spine", waist_rows, lambda _i, _az: "canvas", "chest")

    # Loose rolled-open collar band.
    with mb.bound_to("chest"):
        mb.tube(Vector((-0.10, -0.09, 1.37)) * s, Vector((0.0, -0.145, 1.34)) * s, 0.022 * s, 0.020 * s, sides=5 if hq else 3, color="enamel")
        mb.tube(Vector((0.10, -0.09, 1.37)) * s, Vector((0.0, -0.145, 1.34)) * s, 0.022 * s, 0.020 * s, sides=5 if hq else 3, color="enamel")

    # Short rolled shirt sleeves above bare sturdy dark-skinned forearms.
    for side in ("L", "R"):
        upper, fore = f"upper_arm.{side}", f"lower_arm.{side}"
        a, b = (Vector(q) for q in ctx.joints[upper])
        way = (b - a).normalized() * s
        with mb.bound_to(upper):
            mb.tube(a - way * 0.075, a + way * 0.205, 0.118 * s, 0.106 * s, sides=7 if hq else 4, color="canvas")
            mb.tube(a + way * 0.19, a + way * 0.245, 0.118 * s, 0.116 * s, sides=7 if hq else 4, color="enamel")
        a, b = (Vector(q) for q in ctx.joints[fore])
        way = (b - a).normalized() * s
        with mb.bound_to(fore):
            mb.tube(a - way * 0.02, a + way * 0.21, 0.088 * s, 0.068 * s, sides=6 if hq else 4, color=ctx.hero.skin)

    # Hemp rope belt & hanging ends.
    _rope_belt(ctx, z=0.89, rx=0.256, ry=0.194, knot_x=-0.08)

    # Patched coarse navy breeches on knee (sits cleanly outside the left thigh).
    hip, knee = (Vector(q) for q in ctx.joints["thigh.L"][:2])
    with mb.bound_to("thigh.L"):
        mb.box(hip.lerp(knee, 0.62) + Vector((0.025 * s, -0.098 * s, 0.0)), (0.082 * s, 0.024 * s, 0.082 * s), "canvas_dark")

    _boot_cuffs(ctx, r_bot=0.090, r_top=0.082, color="leather")

    # Clean-shaven young face (no scars!), Rook's dark skin & tight black curls.
    with mb.bound_to("head"):
        if not hq:
            _lq_eyes(ctx, iris="leather", brow_color="hair_black", brow_z=0.072, eye_h=0.020, eye_z=0.028)
            sc._armada_mouth(ctx, ((-0.042, -0.104, -0.106), (0.0, -0.100, -0.106), (0.042, -0.104, -0.106)), "leather_dark")
        else:
            for sign in (1, -1):
                mb.path([_at(ctx, sign * 0.026, -0.192, 0.076), _at(ctx, sign * 0.078, -0.184, 0.082), _at(ctx, sign * 0.128, -0.156, 0.074)],
                        [0.011 * s, 0.012 * s, 0.006 * s], 4, "hair_black")
            sc._armada_mouth(ctx, ((-0.044, -0.105, -0.108), (0.0, -0.100, -0.110), (0.044, -0.105, -0.108)), "leather_dark", 0.008)
            # Subtle soot/powder smudge on his right cheek (-X).
            mb.path([sc._on_skull(ctx, -0.09, -0.03, 0.002), sc._on_skull(ctx, -0.135, -0.01, 0.002)],
                    [0.004 * s, 0.009 * s], 3, "rock_dark")
    cs._rook_crop(ctx, "curls")


# ---- SK_VaneYoung (Age 12 on Barge Nine & Sovereign Gale helm) -------------------------------------

def vane_young_boy(ctx):
    """Young Vane: skinny defiant twelve-year-old, windswept golden-brown hair with NO bandana,
    ragged too-big canvas debtor shirt, iron wrist shackles, twine rope belt, patched dark breeches."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))

    # Face: adult Vane's skin_mid, hazel-green eyes (toxic_dark), defiant crooked half-smile, NO brow scar.
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            _lq_eyes(ctx, iris="toxic_dark", brow_color="hair_brown", brow_z=0.076, eye_h=0.021, eye_z=0.028)
        else:
            for sign in (1, -1):
                mb.path([_at(ctx, sign * 0.026, -0.194, 0.080), _at(ctx, sign * 0.078, -0.184, 0.084), _at(ctx, sign * 0.128, -0.158, 0.088)],
                        [0.011 * s, 0.011 * s, 0.006 * s], 4, "hair_brown")
            # Defiant crooked half-smile pulled up on his left (+X).
            mb.path([sc._on_skull(ctx, x, z) for x, z in ((-0.048, -0.104), (0.0, -0.108), (0.040, -0.100), (0.068, -0.082))],
                    [0.004 * s, 0.0045 * s, 0.0045 * s, 0.003 * s], 3, "eye_dark")

    # Full solid golden-brown scalp dome + windswept locks (pure "wood_light" on front crown so zero dark seams!).
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0.0, 0.030, 0.056), (0.214 * s, 0.214 * s, 0.194 * s), 10 if hq else 6, 6 if hq else 4, "wood_light", smooth=False)
        front_tones = ("wood_light", "wood_light", "wood_light")
        back_tones = ("wood_light", "wood_deck", "wood_mid")
        locks = [
            # Windswept front quiff locks sweeping up and to his right (-X) with no bandana.
            ([(0.095, -0.130, 0.155, 0.028), (0.068, -0.190, 0.228, 0.050), (0.018, -0.125, 0.292, 0.058), (-0.058, 0.005, 0.296, 0.052), (-0.122, 0.115, 0.248, 0.003)], front_tones),
            ([(0.042, -0.136, 0.150, 0.028), (0.008, -0.196, 0.214, 0.052), (-0.058, -0.145, 0.278, 0.056), (-0.132, -0.032, 0.276, 0.048), (-0.190, 0.072, 0.218, 0.003)], front_tones),
            ([(0.125, -0.110, 0.152, 0.026), (0.148, -0.148, 0.205, 0.044), (0.175, -0.048, 0.236, 0.048), (0.186, 0.078, 0.180, 0.003)], front_tones),
            # Short tousled lock falling casually over his left brow (+X).
            ([(0.045, -0.135, 0.210, 0.026), (0.075, -0.192, 0.195, 0.038), (0.105, -0.185, 0.136, 0.026), (0.088, -0.186, 0.102, 0.003)], front_tones),
            # Right temple side-sweep (-X) so the hair reads lush from all angles.
            ([(-0.115, -0.108, 0.155, 0.028), (-0.152, -0.136, 0.205, 0.046), (-0.182, -0.038, 0.232, 0.050), (-0.192, 0.080, 0.172, 0.003)], front_tones),
            # Tousled nape hair at back.
            ([(0.0, 0.055, 0.272, 0.042), (0.0, 0.142, 0.245, 0.068), (-0.008, 0.212, 0.176, 0.062), (-0.015, 0.238, 0.082, 0.003)], back_tones),
            ([(-0.085, 0.060, 0.260, 0.038), (-0.112, 0.142, 0.218, 0.062), (-0.132, 0.196, 0.135, 0.054), (-0.148, 0.212, 0.058, 0.003)], back_tones),
            ([(0.088, 0.060, 0.260, 0.038), (0.116, 0.142, 0.218, 0.062), (0.132, 0.196, 0.135, 0.054), (0.148, 0.212, 0.058, 0.003)], back_tones),
        ]
        for run, tones in locks:
            sc._vane_lock(ctx, run, len(run) + 1 if hq else 3, 0.024 if hq else 0.018, 0, 1, tones=tones)

    # Ragged, too-big patched canvas debtor shirt — unified off-white canvas (subtle hem tint).
    chest_rows = [
        (0.254, 0.184, 0.178, 1.04, 1.04, 1.04),
        (0.296, 0.206, 0.198, 1.20, 1.21, 1.21),
        (0.270, 0.174, 0.182, 1.32, 1.35, 1.35),
        (0.158, 0.116, 0.124, 1.37, 1.41, 1.40),
    ]
    cs._rook_shell(ctx, "chest", chest_rows, lambda i, az: ctx.hero.skin if (i == 3 and az < 45) else "canvas")
    waist_rows = [
        (0.232, 0.172, 0.168, 0.89, 0.89, 0.89),
        (0.250, 0.182, 0.176, 1.00, 1.00, 1.00),
        (0.256, 0.186, 0.180, 1.09, 1.09, 1.09),
    ]
    cs._rook_shell(ctx, "spine", waist_rows, lambda _i, _az: "canvas", "chest")

    # Sleeves rolled unevenly past skinny elbows + IRON WRIST SHACKLES!
    for side, sign in (("L", 1), ("R", -1)):
        upper, fore = f"upper_arm.{side}", f"lower_arm.{side}"
        a, b = (Vector(q) for q in ctx.joints[upper])
        way = (b - a).normalized() * s
        with mb.bound_to(upper):
            mb.tube(a - way * 0.06, a + way * 0.22, 0.104 * s, 0.094 * s, sides=6 if hq else 4, color="canvas")
            mb.tube(a + way * 0.20, a + way * 0.26, 0.104 * s, 0.102 * s, sides=6 if hq else 4, color="canvas_dark")
        a, b = (Vector(q) for q in ctx.joints[fore])
        way = (b - a).normalized() * s
        with mb.bound_to(fore):
            mb.tube(a - way * 0.02, a + way * 0.20, 0.072 * s, 0.056 * s, sides=6 if hq else 4, color=ctx.hero.skin)
            # Heavy dark iron wrist shackle cuff.
            mb.tube(a + way * 0.165, a + way * 0.225, 0.070 * s, 0.070 * s, sides=7 if hq else 5, color="iron")
            if hq and side == "L":
                # Short broken chain link stub hanging from his left cuff.
                c0 = a + way * 0.195 + Vector((0.0, -0.072 * s, 0.0))
                mb.tube(c0, c0 + Vector((0.0, -0.015, -0.055)) * s, 0.012 * s, 0.010 * s, sides=4, color="iron_light")

    # Frayed twine rope belt at waist.
    _rope_belt(ctx, z=0.88, rx=0.220, ry=0.166, knot_x=-0.07)

    # Patched dark breeches & scuffed ankle boots.
    hip, knee = (Vector(q) for q in ctx.joints["thigh.L"][:2])
    with mb.bound_to("thigh.L"):
        mb.box(hip.lerp(knee, 0.72) + Vector((0.0, -0.082 * s, 0.0)), (0.076 * s, 0.024 * s, 0.076 * s), "cloth_brown")
    _boot_cuffs(ctx, r_bot=0.074, r_top=0.068, color="leather")


# ---- SK_ThorneHooded (Hooded Dr. Thorne on prison skiff & Tartarus gate) ---------------------------

def thorne_hooded_prisoner(ctx):
    """Dr. Thorne as the hooded prisoner for Tartarus Aloft: thin pale linen prisoner shirt,
    iron wrist manacles, dark trousers & clean dark boots, and a solid generously-sized burlap
    hood completely enclosing the head and cinched with rope at the throat."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | PLAIN
    sc._shed(ctx, ("head", "chest", "spine"))
    sc._under_belt(ctx)

    # Generously-sized solid closed burlap/sackcloth prisoner hood enclosing the entire head & neck!
    # Radius ~0.235..0.265 * s guarantees zero underlying face/nose/eyes can ever poke through on HQ or LQ.
    hood_rows = [
        (0.145, 0.145, 0.015, -0.22),  # cinched tightly at the throat
        (0.210, 0.210, 0.006, -0.14),  # flared below chin
        (0.236, 0.244, 0.005, -0.02),  # draped across jaw/face
        (0.238, 0.248, 0.010,  0.10),  # across brow
        (0.204, 0.214, 0.022,  0.20),  # tapering gently to crown
        (0.116, 0.122, 0.048,  0.28),  # soft gathered peak tilted slightly back
        (0.030, 0.032, 0.088,  0.34),  # closed draped sack tip
    ]
    if not hq:
        hood_rows = [hood_rows[i] for i in (0, 2, 4, 6)]
    n = 12 if hq else 8
    rings = []
    for rx, ry, dy, z in hood_rows:
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            # Slight organic pleat ripple around the face cloth on HQ.
            ripple = 1.0 + (0.035 * math.sin(a * 3.0) if (hq and -0.16 < z < 0.20) else 0.0)
            ring.append(_at(ctx, rx * ripple * math.cos(a), dy + ry * ripple * math.sin(a), z))
        rings.append(ring)
    with mb.bound_to("head"):
        # Side seams at j=0 (+X) and j=6 (-X) — NEVER down the front/back midline!
        mb.loft(rings, lambda i, j: "cloth_brown" if (hq and j in (0, 6) and i < len(rings) - 1) else "canvas_dark",
                smooth=False, caps=(True, True))
        # Soft hood fabric drape collar spilling slightly over the neck base.
        mb.tube(_at(ctx, 0.0, 0.01, -0.25), _at(ctx, 0.0, 0.015, -0.18), 0.175 * s, 0.148 * s, sides=n, color="canvas_dark")
        # Hemp rope cord tied around the throat holding the hood shut, with short hanging ends in front.
        cord = [_at(ctx, 0.156 * math.cos(2 * math.pi * k / n), 0.015 + 0.156 * math.sin(2 * math.pi * k / n), -0.198) for k in range(n + 1)]
        mb.path(cord, [0.014 * s] * (n + 1), 4 if hq else 3, "rope")
        knot = _at(ctx, 0.0, -0.155, -0.202)
        mb.sphere(knot, 0.022 * s, 5 if hq else 4, 3, "rope", smooth=False)
        for dx in (-0.016, 0.018):
            mb.path([knot, knot + Vector((dx, -0.012, -0.068)) * s, knot + Vector((dx * 1.4, -0.008, -0.125)) * s],
                    [0.010 * s, 0.009 * s, 0.006 * s], 3, "rope")

    # Thin rumpled pale linen prisoner shirt over slim torso.
    chest_rows = [
        (0.244, 0.176, 0.172, 1.04, 1.04, 1.04),
        (0.296, 0.204, 0.196, 1.20, 1.21, 1.21),
        (0.276, 0.172, 0.180, 1.32, 1.35, 1.35),
        (0.156, 0.114, 0.122, 1.37, 1.41, 1.40),
    ]
    cs._rook_shell(ctx, "chest", chest_rows, lambda i, _az: "enamel" if i == 0 else "cloth_white")
    waist_rows = [
        (0.224, 0.164, 0.160, 0.86, 0.86, 0.86),
        (0.244, 0.178, 0.172, 0.99, 0.99, 0.99),
        (0.250, 0.180, 0.174, 1.09, 1.09, 1.09),
    ]
    cs._rook_shell(ctx, "spine", waist_rows, lambda i, _az: "enamel" if i == 0 else "cloth_white", "chest")

    # Long linen shirt sleeves with light iron prisoner manacles at the wrists.
    for side in ("L", "R"):
        upper, fore = f"upper_arm.{side}", f"lower_arm.{side}"
        a, b = (Vector(q) for q in ctx.joints[upper])
        way = (b - a).normalized() * s
        with mb.bound_to(upper):
            mb.tube(a - way * 0.06, a + way * 0.27, 0.098 * s, 0.086 * s, sides=6 if hq else 4, color="cloth_white")
        a, b = (Vector(q) for q in ctx.joints[fore])
        way = (b - a).normalized() * s
        with mb.bound_to(fore):
            mb.tube(a - way * 0.02, a + way * 0.19, 0.080 * s, 0.066 * s, sides=6 if hq else 4, color="cloth_white")
            # Iron prisoner wrist manacle.
            mb.tube(a + way * 0.17, a + way * 0.225, 0.072 * s, 0.072 * s, sides=7 if hq else 5, color="iron")

    # Plain dark prisoner belt wrapping cleanly outside the shirt on both HQ and LQ.
    nb = 12 if hq else 8
    belt_loop = [Vector((0.254 * math.sin(2 * math.pi * k / nb), -0.190 * math.cos(2 * math.pi * k / nb), 0.90)) * s for k in range(nb + 1)]
    with mb.bound_to("hips"):
        mb.path(belt_loop, [0.024 * s] * (nb + 1), 4 if hq else 3, "leather_dark")
        mb.box(Vector((0.0, -0.202, 0.90)) * s, (0.068 * s, 0.032 * s, 0.058 * s), "iron_light")


# ---- Exports read by catalog.py --------------------------------------------------------------------

FEATURES = {
    "rook_young_boy": rook_young_boy,
    "vane_young_boy": vane_young_boy,
    "thorne_hooded_prisoner": thorne_hooded_prisoner,
}

CAST = {
    "RookYoung": Hero(
        skin="skin_dark", hair="hair_black", top="canvas", legs="navy",
        boots="leather_dark", belt="rope", sleeve="canvas", forearm="skin_dark",
        scale=0.82, width=1.04, girth=1.00, arm_bulk=1.04, leg_bulk=1.02,
        mouth=False, lq_iris=False, iris="leather", brow_weight=0.05,
        eye_scale=0.98, nose=1.05, head_shape=(1.04, 1.02, 1.04),
        features=[("rook_young_boy",)],
    ),
    "VaneYoung": Hero(
        mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light",
        brow_color="hair_brown", iris="toxic_dark", top="canvas", legs="rock_dark",
        boots="leather", belt="rope", sleeve="canvas", forearm="skin_mid",
        scale=0.76, width=0.78, girth=0.74, arm_bulk=0.76, leg_bulk=0.82,
        brow=1, brow_weight=0.9, eye_scale=1.08, head_shape=(1.04, 1.02, 1.04),
        features=[("vane_young_boy",)],
    ),
    "ThorneHooded": Hero(
        mouth=False, lq_iris=False, skin="hair_gray", hair="hair_black",
        brow_color="hair_gray", top="cloth_white", legs="cloth_black",
        boots="cloth_black", belt="leather_dark", sleeve="cloth_white", forearm="cloth_white",
        scale=1.06, width=0.86, girth=0.80, arm_bulk=0.78, leg_bulk=0.88,
        brow=0, brow_weight=0.05, head_shape=(0.93, 0.98, 1.07),
        features=[("thorne_hooded_prisoner",)],
    ),
}

FACTIONS = {
    "SK_RookYoung": "Scrap",
    "SK_VaneYoung": "Scrap",
    "SK_ThorneHooded": "Warden",
}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
