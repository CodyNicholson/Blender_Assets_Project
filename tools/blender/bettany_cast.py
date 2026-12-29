"""Bettany, cook of the Kettle Row soup kitchen in "Page Forty", from the user's portrait.

Warm, observant Black woman in her late 40s: deep-brown skin, dark eyes, gentle smile, large round gold hoop
earrings, patterned plum-and-ochre knotted headwrap with a high puff of thick jet-black braided locs above it,
plum-mulberry ribbed knit sweater over a cream undershirt tee, oatmeal-canvas bib apron with shoulder straps and
rear waist ties, blue-and-cream striped folded kitchen dish towel over her left shoulder (+X), leather cord
necklace holding a brass skeleton key on her bib, dark trousers, and sturdy brown work boots.
Registered from catalog.py.
"""
import math

from mathutils import Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

PLUM, GOLD_WRAP, PLUM_DARK = "faction_a", "faction_b", "faction_c"
APRON, TOWEL, STRIPE = "canvas", "cloth_white", "cloth_blue"
TROUSERS, BOOTS, BOOT_CUFF = "rock_dark", "leather_dark", "leather"
PLAIN = {
    PLUM, GOLD_WRAP, PLUM_DARK, APRON, TOWEL, STRIPE, TROUSERS, BOOTS, BOOT_CUFF,
    "hair_black", "skin_dark", "leather_dark", "gold", "eye_white", "eye_dark",
}


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _lq_eyes(ctx):
    """Solid closed outward-facing LQ eye & dark-iris prisms tucked inside the cheek curve so Unity never backface-culls."""
    mb, s = ctx.mb, ctx.s
    for sign in (1, -1):
        ex_in, ex_out = sign * 0.032, sign * 0.102
        y_in, y_out = -0.180, -0.154
        eye_z, eye_h = 0.028, 0.019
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

        px_in, px_out = sign * 0.046, sign * 0.088
        py_in, py_out = -0.175, -0.160
        ih = eye_h * 0.88
        p0 = [
            _at(ctx, px_in, py_in + 0.016, eye_z - ih),
            _at(ctx, px_out, py_out + 0.016, eye_z - ih),
            _at(ctx, px_out, py_out + 0.016, eye_z + ih),
            _at(ctx, px_in, py_in + 0.016, eye_z + ih),
        ]
        p1 = [
            _at(ctx, px_in, py_in - 0.009, eye_z - ih),
            _at(ctx, px_out, py_out - 0.009, eye_z - ih),
            _at(ctx, px_out, py_out - 0.009, eye_z + ih),
            _at(ctx, px_in, py_in - 0.009, eye_z + ih),
        ]
        if sign < 0:
            p0, p1 = list(reversed(p0)), list(reversed(p1))
        mb.loft([p0, p1], "eye_dark", caps=(False, True))
        mb.tube(_at(ctx, sign * 0.026, -0.184, 0.072), _at(ctx, sign * 0.120, -0.156, 0.068), 0.011 * s, sides=3, color="hair_black")


# ---- Her head --------------------------------------------------------------------------------------

def _face(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Large round gold hoop earrings hanging cleanly below both ears (closed solids).
            n = 8 if hq else 5
            hoop_r = 0.036
            wire_r = (0.006 if hq else 0.008) * s
            cx = sign * 0.204
            cy = -0.010
            cz = -0.068
            pts = [
                _at(ctx, cx + 0.006 * sign * math.cos(2 * math.pi * k / n), cy + hoop_r * math.cos(2 * math.pi * k / n), cz + hoop_r * math.sin(2 * math.pi * k / n))
                for k in range(n + 1)
            ]
            mb.path(pts, [wire_r] * len(pts), 4 if hq else 3, "gold")
        if not hq:
            _lq_eyes(ctx)
            sc._armada_mouth(ctx, ((-0.048, -0.102, -0.110), (0.0, -0.10, -0.106), (0.048, -0.102, -0.110)), "leather_dark")
            return
        # Soft warm chin.
        mb.sphere(_at(ctx, 0.0, -0.108, -0.144), (0.070 * s, 0.050 * s, 0.036 * s), 7, 4, skin)
        # Gently arched expressive dark brows.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.026, -0.194, 0.076), _at(ctx, sign * 0.076, -0.188, 0.088), _at(ctx, sign * 0.126, -0.164, 0.074)],
                [0.011 * s, 0.012 * s, 0.006 * s],
                4,
                "hair_black",
            )
        # Warm gentle closed smile.
        sc._closed_lips(
            ctx,
            ((-0.050, -0.102, -0.106), (-0.022, -0.098, -0.114), (0.0, -0.099, -0.116), (0.022, -0.098, -0.114), (0.050, -0.102, -0.106)),
            ((-0.052, -0.106), (-0.018, -0.106), (0.018, -0.106), (0.052, -0.106)),
            "leather_dark",
        )
        # Subtle warm laugh lines.
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.052, -0.056), (0.068, -0.082), (0.072, -0.104)),
                ((0.108, 0.010), (0.128, 0.004)),
            ),
            0.0022,
            "leather_dark",
        )


def _hair_and_wrap(ctx):
    """Broad plum-and-ochre patterned headwrap with a pleated front knot slightly right-of-center, topped by a
    compact high puff of thick jet-black braided locs (keeping total height ~1.84 m for clean close-up headroom)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = [(0, 0.130), (36, 0.118), (72, 0.068), (105, -0.010), (140, -0.080), (180, -0.115)] if hq else [(0, 0.130), (54, 0.088), (106, -0.010), (148, -0.088), (180, -0.115)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.018 if hq else 0.022) + 0.014 * min(1.0, 2.2 * u), "hair_black")

    with mb.bound_to("head"):
        # Two delicate temple curls framing her cheeks.
        for sign in (1, -1):
            pts = [_at(ctx, sign * 0.160, -0.088, 0.085), _at(ctx, sign * 0.180, -0.065, 0.010), _at(ctx, sign * 0.168, -0.050, -0.045)]
            mb.path(pts if hq else (pts[0], pts[2]), [0.009 * s] * (3 if hq else 2), 4 if hq else 3, "hair_black")

        # Broad plum headwrap with warm golden-ochre woven stripe bands wrapped smoothly around her head.
        n = 16 if hq else 10
        wrap_rows = [
            (0.194, 0.204, 0.095),
            (0.214, 0.228, 0.140),
            (0.218, 0.232, 0.178),
            (0.208, 0.224, 0.214),
            (0.186, 0.204, 0.238),
        ] if hq else [
            (0.198, 0.208, 0.098),
            (0.218, 0.232, 0.165),
            (0.192, 0.210, 0.234),
        ]
        rings = []
        for rx, ry, z in wrap_rows:
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                sa, ca = math.sin(a), math.cos(a)
                # Slightly tilt the headwrap higher in back like a classic tied wrap.
                dz = -0.025 * ca
                ring.append(_at(ctx, rx * sa, -ry * ca + 0.020, z + dz))
            rings.append(ring)
        def wrap_paint(i, j):
            if hq:
                if i == 1:
                    return GOLD_WRAP if (j % 2 == 0) else PLUM_DARK
                if i == 2:
                    return GOLD_WRAP if (j % 3 == 0) else PLUM
                return PLUM_DARK if i == 0 else PLUM
            return GOLD_WRAP if (i == 1 and j % 2 == 0) else PLUM
        mb.loft(rings, wrap_paint, smooth=False, caps=(True, True))

        # Prominent pleated front knot slightly right-of-center (-X, viewer's left).
        knot = _at(ctx, -0.024, -0.204, 0.164)
        mb.sphere(knot, (0.056 * s, 0.042 * s, 0.044 * s), 7 if hq else 5, 5 if hq else 4, PLUM, smooth=False)
        for sx, col in ((-1, GOLD_WRAP), (1, PLUM_DARK)):
            mb.sphere(knot + Vector((sx * 0.048, 0.012, 0.010)) * s, (0.042 * s, 0.032 * s, 0.032 * s), 6 if hq else 4, 4 if hq else 3, col, smooth=False)

        # Compact high rounded puff of thick jet-black braided locs above and behind the wrap.
        puff_c = _at(ctx, 0.0, 0.055, 0.258)
        mb.sphere(puff_c, (0.158 * s, 0.162 * s, 0.095 * s), 9 if hq else 6, 6 if hq else 4, "hair_black", smooth=False)
        loc_offsets = (
            (-0.115, 0.025, 0.275), (-0.060, -0.015, 0.305), (0.010, -0.020, 0.312), (0.082, -0.005, 0.298),
            (0.125, 0.042, 0.268), (-0.090, 0.125, 0.278), (0.0, 0.145, 0.292), (0.092, 0.122, 0.276),
        ) if hq else (
            (-0.095, 0.020, 0.282), (0.0, -0.010, 0.306), (0.095, 0.025, 0.282), (0.0, 0.130, 0.284),
        )
        for lx, ly, lz in loc_offsets:
            mb.sphere(_at(ctx, lx, ly, lz), (0.048 * s, 0.048 * s, 0.044 * s), 6 if hq else 4, 4 if hq else 3, "hair_black", smooth=False)


# ---- Her outfit ------------------------------------------------------------------------------------

def kettle_row_cook(ctx):
    """Plum-mulberry ribbed knit sweater with cream V-neck peek, oatmeal-canvas bib apron with shoulder straps
    and rear waist ties, blue-and-cream striped dish towel draped over her left shoulder (+X), leather cord
    holding a brass skeleton key center-front, dark trousers, and worn brown work boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Plum-mulberry knit sweater torso with small cream undershirt peek at upper front neckline.
    rows = [
        (0.180, 0.142, 1.045),
        (0.204, 0.160, 1.145),
        (0.218, 0.164, 1.225),
        (0.224, 0.154, 1.295),
        (0.198, 0.134, 1.340),
        (0.110, 0.102, 1.385),
    ]
    def sweater_paint(i, az):
        # Small cream tee peek right under collarbone front.
        if i >= (4 if hq else 2) and abs(az) < 28:
            return TOWEL
        return PLUM
    on = sc._armada_shell(ctx, "chest", rows if hq else [rows[0], rows[2], rows[3], rows[5]], sweater_paint)
    low = sc._armada_shell(ctx, "spine", [(0.174, 0.138, 0.89), (0.184, 0.144, 1.11)], PLUM)
    face = lambda az, z, lift=0.0: (on if z >= 1.09 else low)(az, z, lift)

    # Oatmeal-canvas bib apron cleanly layered over sweater (split chest/spine with clear margin).
    for bone, zs in (("spine", ((0.92, 38), (1.095, 36))), ("chest", ((1.09, 36), (1.225, 32)))):
        rings = []
        cols = 7 if hq else 5
        for z, span in zs:
            outer = [face(-span + 2 * span * k / (cols - 1), z, 0.018)[0] for k in range(cols)]
            inner = [face(-span + 2 * span * k / (cols - 1), z, 0.004)[0] for k in range(cols)][::-1]
            rings.append(outer + inner)
        with mb.bound_to(bone):
            mb.loft(rings, APRON, smooth=False, caps=(True, True))

    # Parallel canvas shoulder straps from upper bib over shoulders to back waist.
    with mb.bound_to("chest"):
        for sign in (-1, 1):
            strap_pts = [
                face(sign * 27, 1.220, 0.018)[0],
                face(sign * 28, 1.300, 0.016)[0],
                face(sign * 34, 1.348, 0.018)[0],
                face(sign * 140, 1.340, 0.018)[0],
                face(sign * 150, 1.185, 0.018)[0],
                face(sign * 155, 0.960, 0.018)[0],
            ]
            first = len(mb.verts)
            mb.path(strap_pts if hq else (strap_pts[0], strap_pts[2], strap_pts[3], strap_pts[5]), [0.024 * s] * (6 if hq else 4), 4, APRON)
            cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")

    # Blue-and-cream striped folded kitchen dish towel draped over her LEFT shoulder (+X, viewer's right!).
    towel_az = (44, 52, 60)
    towel_zs = (1.16, 1.26, 1.345, 1.375, 1.335, 1.22, 1.06) if hq else (1.18, 1.34, 1.36, 1.20)
    towel_azs = (36, 48, 60)
    towel_back = (138, 128, 118)
    towel_pts = []
    # Front half over left shoulder + upper back (clear margin so zero sweater clipping).
    front_path = [(1.14, 0.034, 40), (1.26, 0.034, 42), (1.352, 0.034, 52), (1.340, 0.036, 130), (1.20, 0.036, 138), (1.06, 0.036, 140)]
    if not hq:
        front_path = [front_path[0], front_path[2], front_path[3], front_path[5]]
    for i in range(len(front_path) - 1):
        z0, l0, a0 = front_path[i]
        z1, l1, a1 = front_path[i + 1]
        col = STRIPE if (i % 2 == 0) else TOWEL
        p0, n0 = face(a0, z0, l0)
        p1, n1 = face(a1, z1, l1)
        side = Vector((-n0.z, 0, n0.x))
        # Build flat thick folded cloth strip along the shoulder tangent.
        tang = Vector((n0.y, -n0.x, 0)).normalized()
        tang1 = Vector((n1.y, -n1.x, 0)).normalized()
        hw = 0.044 * s
        ht = 0.012 * s
        r0 = [p0 - tang * hw + n0 * ht, p0 + tang * hw + n0 * ht, p0 + tang * hw - n0 * ht, p0 - tang * hw - n0 * ht]
        r1 = [p1 - tang1 * hw + n1 * ht, p1 + tang1 * hw + n1 * ht, p1 + tang1 * hw - n1 * ht, p1 - tang1 * hw - n1 * ht]
        first = len(mb.verts)
        with mb.bound_to("chest"):
            mb.loft([r0, r1], col, smooth=False, caps=(True, True))
        cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")

    # Leather cord necklace holding a gleaming brass skeleton key center-front on her apron bib.
    with mb.bound_to("chest"):
        cord_l = [face(az, z, 0.024)[0] for az, z in ((24, 1.345), (18, 1.28), (10, 1.22), (0, 1.175))]
        cord_r = [face(az, z, 0.024)[0] for az, z in ((-24, 1.345), (-18, 1.28), (-10, 1.22), (0, 1.175))]
        mb.path(cord_l, [0.0055 * s] * 4, 4 if hq else 3, "leather_dark")
        mb.path(cord_r, [0.0055 * s] * 4, 4 if hq else 3, "leather_dark")
        kp, kn = face(0, 1.168, 0.028)
        with mb.xf(sc._scrap_facing(ctx, kp, kn)):
            # Round bow ring, slender shank, and two notched key teeth hanging downward.
            kn_pts = [(0.018 * s * math.cos(2 * math.pi * k / 6), 0.018 * s * math.sin(2 * math.pi * k / 6), 0.006 * s) for k in range(7)]
            mb.path(kn_pts, [0.005 * s] * 7, 3, "gold")
            mb.tube((0.0, -0.016 * s, 0.006 * s), (0.0, -0.072 * s, 0.006 * s), 0.0055 * s, 0.005 * s, sides=4, color="gold")
            mb.box((0.010 * s, -0.056 * s, 0.006 * s), (0.018 * s, 0.009 * s, 0.008 * s), "gold")
            mb.box((0.012 * s, -0.068 * s, 0.006 * s), (0.022 * s, 0.009 * s, 0.008 * s), "gold")

    # Plum ribbed knit sleeves & deeper-plum rolled cuffs (4-sided tubes on LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.050, -0.045), (0.078, -0.012), (0.080, 0.055), (0.072, 0.145), (0.064, 0.258)], PLUM, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.062, -0.015), (0.064, 0.095), (0.066, 0.155), (0.070, 0.165), (0.060, 0.212)], lambda i, _j: PLUM_DARK if i >= 3 else PLUM, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, b + way * 0.01, 0.078 * s, 0.066 * s, sides=4, color=PLUM)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.155, 0.068 * s, 0.062 * s, sides=4, color=PLUM)
                mb.tube(a + way * 0.15, a + way * 0.212, 0.070 * s, 0.062 * s, sides=4, color=PLUM_DARK)

    # Canvas apron waistband, knotted rear waist ties only, and knee-length apron skirt over dark trousers.
    sc._crew_belt(ctx, 0.210, 0.172, 0.174, 0.892, 0.946, APRON)
    with mb.bound_to("hips"):
        knot = Vector((0, 0.184, 0.916)) * s
        mb.sphere(knot, (0.038 * s, 0.026 * s, 0.028 * s), 6 if hq else 4, 4 if hq else 3, APRON, smooth=False)
        for sx in (-1, 1):
            mb.tube(knot, knot + Vector((sx * 0.052, 0.026, -0.095)) * s, 0.015 * s, 0.008 * s, sides=4, color=APRON)

    n = 15 if hq else 8
    skirt = (
        (0.210, 0.172, 0.176, 0.93, False),
        (0.238, 0.196, 0.202, 0.76, True),
        (0.256, 0.212, 0.220, 0.56, True),
        (0.258, 0.214, 0.222, 0.52, True),
    )
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[2], skirt[3]), 0, n, APRON, "canvas_dark", 0.016 if hq else 0.024, 0)

    # Sturdy worn brown work boots with cuffs (4-sided in LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(0.068, -0.012), (0.074, 0.0), (0.072, 0.074), (0.066, 0.084)], BOOT_CUFF, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.080, 0.074 * s, 0.068 * s, sides=4, color=BOOT_CUFF)

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair_and_wrap(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"kettle_row_cook": kettle_row_cook}
CAST = {
    "Bettany": Hero(
        scale=0.99,
        width=1.02,
        girth=1.00,
        arm_bulk=0.98,
        leg_bulk=1.00,
        head_shape=(1.02, 1.01, 1.01),
        skin="skin_dark",
        hair="hair_black",
        brow_color="hair_black",
        brow=0,
        brow_weight=0.72,
        iris="eye_dark",
        eye_scale=1.00,
        nose=1.02,
        mouth=False,
        lq_iris=False,
        top=PLUM,
        sleeve=PLUM,
        forearm=PLUM,
        glove=None,
        legs=TROUSERS,
        boots=BOOTS,
        belt=BOOTS,
        features=[("kettle_row_cook",)],
    ),
}
FACTIONS = {"SK_Bettany": "KettleRow"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
