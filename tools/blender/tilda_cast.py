"""Tilda, captain of the Lowbell fishing boat and keeper of the soup pot in "Page Forty", from the user's portrait.

About 55, broad and heavy-set, in a brick-red kerchief knotted behind her head, a thick white-streaked braid over her
left shoulder, an open mustard oilskin coat with two wooden toggles and a sailcloth patch on her right upper arm, a
cream cable-knit turtleneck darned in grey, heavy navy work trousers and sea boots. One model covers Act II and the
epilogue six years later. Registered from catalog.py, like dunmore_cast.py.
"""
import math

from mathutils import Matrix, Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

COAT, KERCHIEF, COAT_DARK = "faction_a", "faction_b", "faction_c"
SWEATER, SWEATER_RIB, DARN = "canvas", "enamel", "rock"
PATCH, PATCH_STITCH = "canvas_dark", "leather_dark"
TOGGLE, ROPE = "wood_mid", "rope"
TROUSERS, BOOTS, BOOT_CUFF = "navy", "leather_dark", "leather"
PLAIN = {
    COAT, KERCHIEF, COAT_DARK, SWEATER, SWEATER_RIB, DARN, PATCH, PATCH_STITCH,
    TOGGLE, ROPE, TROUSERS, BOOTS, BOOT_CUFF,
    "hair_black", "hair_gray", "hair_white", "skin_mid", "skin_dark", "skin_light",
}


# ---- Her head --------------------------------------------------------------------------------------

def _hair_and_kerchief(ctx):
    """Brick-red kerchief knotted behind her head with dangling tails, black hair streaked white peeking at the
    forehead and temples, loose wisps by her ears, and one thick braid draped forward over her left shoulder (+X)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_black", "hair_white", "hair_gray")

    # Hair peek under the kerchief along her forehead, temples and nape.
    half = [(0, 0.128), (32, 0.118), (62, 0.08), (94, 0.01), (132, -0.085), (180, -0.11)] if hq else [(0, 0.128), (44, 0.105), (88, 0.02), (140, -0.085), (180, -0.11)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.01 if hq else 0.018) + 0.012 * min(1.0, 3 * u), tones[0])

    # White-streaked front hairline peeks & loose strands at both temples.
    def over(sign, stations):
        run = []
        for az, z, lift, wide in stations:
            p = (sc._cr_skull(ctx, sign * az, z, lift + (0.0 if hq else 0.006)) - ctx.centre) / s
            run.append((p.x, p.y, p.z, wide))
        return run

    if hq:
        streaks = [
            (over(1, ((10, 0.132, 0.012, 0.018), (36, 0.118, 0.026, 0.028), (64, 0.088, 0.026, 0.026))), 1, 1, True),
            (over(1, ((18, 0.12, 0.01, 0.016), (48, 0.1, 0.024, 0.024), (78, 0.056, 0.022, 0.02))), 0, 1, True),
            (over(-1, ((12, 0.13, 0.012, 0.018), (40, 0.112, 0.026, 0.028), (68, 0.076, 0.024, 0.024))), 1, -1, True),
            (over(-1, ((24, 0.112, 0.01, 0.015), (56, 0.088, 0.022, 0.022), (84, 0.044, 0.02, 0.018))), 2, -1, False),
        ]
        sc._wound_locks(ctx, streaks, tones, 0.014, 1.25)

    # Loose temple wisps curving beside her ears.
    wisps = [
        ([(-0.14, -0.14, 0.105, 0.012), (-0.195, -0.115, 0.05, 0.016), (-0.214, -0.085, -0.03, 0.013), (-0.198, -0.092, -0.105, 0.003)], 1, -1),
        ([(-0.155, -0.115, 0.09, 0.01), (-0.212, -0.085, 0.02, 0.014), (-0.22, -0.065, -0.065, 0.01), (-0.205, -0.075, -0.13, 0.003)], 0, -1),
        ([(0.138, -0.142, 0.108, 0.013), (0.196, -0.115, 0.052, 0.018), (0.218, -0.082, -0.03, 0.015), (0.206, -0.082, -0.115, 0.004)], 1, 1),
        ([(0.155, -0.115, 0.09, 0.011), (0.212, -0.088, 0.015, 0.015), (0.222, -0.06, -0.065, 0.011), (0.208, -0.07, -0.14, 0.003)], 0, 1),
    ]
    with mb.bound_to("head"):
        for run, streak, lit in wisps if hq else (wisps[0], wisps[2]):
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.011, streak, lit, 1.4, tones)

        # Brick-red kerchief: snug rounded wrap over the crown and back, angled slightly up off her forehead.
        n = 16 if hq else 10
        cap_rows = [
            (0.228, 0.23, 0.05, 0.024),
            (0.238, 0.24, 0.105, 0.02),
            (0.224, 0.23, 0.172, 0.015),
            (0.17, 0.184, 0.23, 0.01),
            (0.075, 0.082, 0.258, 0.006),
            (0.0, 0.0, 0.264, 0.004),
        ] if hq else [
            (0.234, 0.238, 0.055, 0.022),
            (0.24, 0.244, 0.135, 0.016),
            (0.165, 0.178, 0.234, 0.01),
            (0.068, 0.074, 0.26, 0.006),
            (0.0, 0.0, 0.266, 0.004),
        ]
        rings = []
        for rx, ry, z, tilt_f in cap_rows:
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                sa, ca = math.sin(a), math.cos(a)  # ca > 0 is front (-Y)
                # Lift the front edge over her hairline & dip low over the nape.
                dz = (0.062 if z < 0.15 else 0.024) * max(0.0, ca) - (0.095 if z < 0.12 else 0.025) * max(0.0, -ca)
                ring.append(_at(ctx, rx * sa, -ry * ca + 0.032, z + dz + tilt_f * max(0.0, ca)))
            rings.append(ring)
        mb.loft(rings, KERCHIEF, smooth=hq, caps=(True, False))

        # Thick folded front rim band framing the kerchief.
        rim_pts = []
        rim_m = 11 if hq else 7
        for k in range(rim_m):
            az = -105 + 210 * k / (rim_m - 1)
            a = math.radians(az)
            ca, sa = math.cos(a), math.sin(a)
            r = 0.238 if hq else 0.246
            z = 0.095 + 0.044 * max(0.0, ca) - 0.03 * max(0.0, -ca)
            rim_pts.append(_at(ctx, r * sa, -r * ca + (0.028 if hq else 0.02), z))
        mb.path(rim_pts, [0.021 * s] * rim_m if hq else [0.028 * s] * rim_m, 4 if hq else 3, KERCHIEF)

        # Knot and two short kerchief tails tucked behind her right side/nape (-X, +Y).
        knot = _at(ctx, -0.145, 0.205, -0.055)
        mb.sphere(knot, (0.048 * s, 0.044 * s, 0.046 * s), 6 if hq else 4, 4 if hq else 3, KERCHIEF, smooth=False)
        for tail_pts, tail_r in (
            ([(-0.145, 0.215, -0.065), (-0.19, 0.25, -0.14), (-0.215, 0.245, -0.225)], [0.034 * s, 0.028 * s, 0.014 * s]),
            ([(-0.125, 0.22, -0.065), (-0.125, 0.285, -0.125), (-0.11, 0.28, -0.19)], [0.03 * s, 0.025 * s, 0.012 * s]),
        ):
            mb.path([_at(ctx, *p) for p in tail_pts], tail_r, 4 if hq else 3, KERCHIEF)


def _braid(ctx):
    """One thick black braid streaked white, coming forward over her left shoulder (+X, viewer's right).
    Upper anchor follows the head; the draped rest follows the chest so turning her head never pulls it through her coat."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    # Absolute (unscaled) points from behind her left ear (+X) down across her left collarbone & upper chest.
    pts_head = [
        Vector((0.185, 0.085, 1.49)),
        Vector((0.215, -0.03, 1.425)),
    ]
    pts_chest = [
        Vector((0.205, -0.13, 1.355)),
        Vector((0.175, -0.215, 1.27)),
        Vector((0.155, -0.252, 1.165)),
        Vector((0.162, -0.262, 1.07)),
    ]
    pts = [p * s for p in pts_head + pts_chest]
    first = len(mb.verts)
    if hq:
        # Compact plaited lobes alternating black, white, and grey snugly along the braid centerline.
        plait_colors = ("hair_black", "hair_white", "hair_black", "hair_gray", "hair_black", "hair_white", "hair_black", "hair_gray")
        with mb.bound_to("chest"):
            mb.path(pts, [0.042 * s, 0.046 * s, 0.048 * s, 0.045 * s, 0.04 * s, 0.03 * s], 6, "hair_black")
            for k in range(len(plait_colors)):
                t = (k + 0.5) / (len(plait_colors) + 0.4)
                idx = min(len(pts) - 2, int(t * (len(pts) - 1)))
                frac = t * (len(pts) - 1) - idx
                c = pts[idx].lerp(pts[idx + 1], frac)
                side = 0.011 * s * (1 if k % 2 == 0 else -1)
                mb.sphere(c + Vector((side, -0.011 * s, 0.0)), (0.032 * s, 0.032 * s, 0.03 * s), 5, 3, plait_colors[k], smooth=False)
            # Dark cord tie and tapered brush tip.
            tie = pts[-1] + Vector((0, -0.004 * s, 0.012 * s))
            mb.tube(tie + Vector((0, 0, 0.015 * s)), tie - Vector((0, 0, 0.014 * s)), 0.03 * s, 0.026 * s, sides=6, color="leather_dark")
            mb.path([tie - Vector((0, 0, 0.01 * s)), tie + Vector((0.008 * s, -0.008 * s, -0.068 * s)), tie + Vector((0.014 * s, -0.012 * s, -0.105 * s))], [0.026 * s, 0.018 * s, 0.005 * s], 5, "hair_black")
    else:
        with mb.bound_to("chest"):
            mb.path([pts[0], pts[2], pts[4], pts[5]], [0.048 * s, 0.052 * s, 0.046 * s, 0.024 * s], 4, "hair_black")
            mb.sphere(pts[3] + Vector((0.006 * s, -0.012 * s, 0.0)), (0.034 * s, 0.034 * s, 0.032 * s), 4, 3, "hair_white", smooth=False)
            mb.tube(pts[5], pts[5] + Vector((0.01 * s, -0.01 * s, -0.08 * s)), 0.026 * s, 0.008 * s, sides=4, color="hair_black")
    # Rebind top portion near ear to head; chest portion stays anchored to chest.
    cs._rebind(mb, first, lambda q: "head" if q.z > 1.43 * s else "chest")


def _face(ctx):
    """Wide square face, full cheeks, strong jaw, broad nose, heavy dark brows, level unimpressed mouth, weathered lines."""
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    # Heavy level dark brows + dark brown eyes.
    sc._vane_eyes(ctx, brow=((0.026, -0.193, 0.082), (0.132, -0.165, 0.086), 0.018))
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            sc._armada_mouth(ctx, ((-0.048, -0.102, -0.114), (0.0, -0.101, -0.113), (0.048, -0.102, -0.114)), "skin_dark")
            return
        # Heavy dark brows overriding the thinner default brow visual slightly lower/flatter.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.028, -0.195, 0.08), _at(ctx, sign * 0.08, -0.19, 0.089), _at(ctx, sign * 0.132, -0.164, 0.082)],
                [0.017 * s, 0.018 * s, 0.01 * s],
                4,
                "hair_black",
            )
            # Broad strong jawline corners (tucked smoothly; no protruding cheek spheres).
            mb.sphere(_at(ctx, sign * 0.08, -0.09, -0.118), (0.048 * s, 0.042 * s, 0.04 * s), 6, 3, skin)
        # Broad strong chin.
        mb.sphere(_at(ctx, 0.0, -0.112, -0.142), (0.072 * s, 0.048 * s, 0.034 * s), 7, 4, skin)
        # Broad rounded nose tip.
        mb.sphere(_at(ctx, 0.0, -0.208, -0.032), (0.034 * s, 0.026 * s, 0.024 * s), 6, 3, skin)
        # Level, unimpressed mouth.
        sc._closed_lips(
            ctx,
            ((-0.05, -0.104, -0.115), (-0.024, -0.1, -0.12), (0.0, -0.101, -0.123), (0.024, -0.1, -0.12), (0.05, -0.104, -0.115)),
            ((-0.052, -0.110), (-0.018, -0.109), (0.018, -0.109), (0.052, -0.110)),
            "skin_dark",
        )
        # Subtle weathered age lines (never rust for skin).
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.054, -0.058), (0.068, -0.084), (0.072, -0.108)),
                ((0.052, -0.008), (0.082, -0.012), (0.112, -0.002)),
            ),
            0.002,
            "skin_dark",
        )
        mb.path([sc._on_skull(ctx, x, 0.116, 0.001) for x in (-0.052, 0.0, 0.052)], [0.001 * s, 0.002 * s, 0.001 * s], 3, "skin_dark")


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _on_sleeve(ctx, side):
    """at(turn, t, r) on her upper arm: turn degrees round from outside toward front, t metres down the bone."""
    sign = 1 if side == "L" else -1
    a, b = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"])
    way = (b - a).normalized()
    out = Vector((-way.z * sign, 0, way.x * sign)).normalized()
    front = Vector((0, -1, 0))
    front = (front - way * front.dot(way)).normalized()

    def at(turn, t, r):
        c = math.radians(turn)
        return a + (way * t + (out * math.cos(c) + front * math.sin(c)) * r) * ctx.s
    return at


def _toggle(ctx, bone, left_pt, right_pt, normal):
    """A pair of horizontal wooden coat toggles on short rope loops flanking the front opening, matching the portrait."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = normal.normalized() * s
    with mb.bound_to(bone):
        for pt, side in ((left_pt, 1), (right_pt, -1)):
            base = pt + n * 0.016
            tip = pt + Vector((-side * 0.068 * s, 0, 0)) + n * 0.032
            mb.path([base, base.lerp(tip, 0.5) + n * 0.01, tip], [0.0075 * s, 0.008 * s, 0.0075 * s], 4 if hq else 3, ROPE)
            # Horizontal wooden barrel toggle resting across the rope loop.
            t0 = tip + Vector((side * 0.012 * s, 0, -0.008 * s))
            t1 = tip + Vector((-side * 0.042 * s, 0, 0.008 * s))
            mb.tube(t0, t1, 0.018 * s, 0.018 * s, sides=6 if hq else 4, color=TOGGLE)


# ---- Her outfit ------------------------------------------------------------------------------------

def tilda_captain(ctx):
    """Open mustard oilskin coat with wide collar, two wooden toggles on rope loops, stitched sailcloth patch on her
    right upper arm, cream cable-knit turtleneck sweater darned in grey, heavy navy trousers, sea boots, pale scar on
    her right hand."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Broad heavy-set torso shell sized to match width=1.18, girth=1.22.
    rows = [
        (0.246, 0.21, 1.045),
        (0.27, 0.232, 1.135),
        (0.288, 0.238, 1.21),
        (0.304, 0.214, 1.285),
        (0.27, 0.174, 1.335),
        (0.145, 0.132, 1.385),
    ]
    open_az = 34 if hq else 44
    on = sc._armada_shell(ctx, "chest", rows if hq else [rows[0], rows[2], rows[3], rows[5]], lambda _i, az: SWEATER if az < open_az else COAT)
    low = sc._armada_shell(ctx, "spine", [(0.242, 0.206, 0.89), (0.248, 0.212, 1.11)], lambda _i, az: SWEATER if az < open_az else COAT)
    face = lambda az, z, lift=0.0: (on if z >= 1.09 else low)(az, z, lift)

    # Cream cable-knit turtleneck sweater with rolled neck and grey darning patches.
    with mb.bound_to("chest"):
        neck_rows = (
            [(0.132, 1.345), (0.15, 1.385), (0.152, 1.432), (0.13, 1.456), (0.106, 1.44)]
            if hq
            else [(0.138, 1.35), (0.152, 1.415), (0.124, 1.452)]
        )
        with mb.xf(Matrix.Translation((0, 0.008 * s, 0))):
            mb.lathe([(r * s, z * s) for r, z in neck_rows], 12 if hq else 7, lambda i, _j: SWEATER_RIB if hq and i == 2 else SWEATER, smooth=hq)
        if hq:
            # Grey darning patches seated snugly on the front-right curve of the rolled turtleneck.
            mb.box(Vector((-0.056, -0.132, 1.396)) * s, (0.042 * s, 0.016 * s, 0.03 * s), DARN)
            mb.box(Vector((-0.03, -0.138, 1.356)) * s, (0.036 * s, 0.016 * s, 0.028 * s), DARN)
            # Raised cable-knit vertical ribs down the exposed sweater front.
            for az in (-20, -7, 7, 20):
                pts = [face(az, z, 0.01)[0] for z in (1.33, 1.24, 1.15, 1.06, 0.96)]
                first = len(mb.verts)
                sc._syndicate_piping(ctx, pts, 0.009 if abs(az) < 12 else 0.007, SWEATER_RIB)
                cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")

    # Wide oilskin coat collar/hood bulk & folded lapels.
    sc._armada_collar(ctx, (0.206, 1.335), (0.292, 1.452), 54, COAT, COAT_DARK, COAT_DARK, 0.055, 12 if hq else 6)
    for sign in (1, -1):
        lapel = (
            [(1.348, 38, 72), (1.295, 32, 78), (1.235, 30, 68), (1.14, 30, 52), (1.02, 30, 44)]
            if hq
            else [(1.34, 38, 76), (1.22, 34, 66), (1.04, 34, 52)]
        )
        cs._laid(ctx, "chest", on, [(z, sign * a, sign * b) for z, a, b in lapel], 4 if hq else 5, COAT, 0.018 if hq else 0.03)
        if hq:
            # Raised vertical open coat edges cleanly split across chest/spine.
            first = len(mb.verts)
            with mb.bound_to("chest"):
                sc._syndicate_piping(ctx, [face(sign * 34, z, 0.009)[0] for z in (1.335, 1.25, 1.16, 1.08, 0.99, 0.91)], 0.011, COAT_DARK)
            cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")

    # Single row of horizontal wooden toggles on rope loops at mid-chest (matching the portrait's pair).
    p_r, n_r = face(-33, 1.04 if hq else 1.02, 0.012)
    p_l, n_l = face(33, 1.04 if hq else 1.02, 0.012)
    _toggle(ctx, "spine", p_l, p_r, (n_l + n_r))

    # Heavy oilskin sleeves (sized to wrap her bulked arms cleanly).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.06, -0.05), (0.108, -0.018), (0.118, 0.035), (0.112, 0.14), (0.098, 0.275)], COAT, sides=9)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, b + way * 0.01, 0.114 * s, 0.096 * s, sides=4, color=COAT)
        # Lower sleeve + cream sweater cuff peeking out above bare hands.
        if hq:
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.092, -0.02), (0.094, 0.08), (0.098, 0.18), (0.074, 0.19)], COAT, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.075, 0.182), (0.08, 0.228)], SWEATER, sides=8)
        else:
            # LQ limbs are 4-sided: use 4-sided tubes so corners never float or poke through.
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.18, 0.095 * s, 0.091 * s, sides=4, color=COAT)
                mb.tube(a + way * 0.175, a + way * 0.225, 0.084 * s, 0.08 * s, sides=4, color=SWEATER)

    # Stitched sailcloth patch on her RIGHT upper arm (-X / upper_arm.R), matching the portrait.
    with mb.bound_to("upper_arm.R"):
        a, b = (Vector(q) for q in ctx.joints["upper_arm.R"])
        way = (b - a).normalized()
        out = Vector((-way.z * -1, 0, way.x * -1)).normalized()
        front = Vector((0, -1, 0))
        front = (front - way * front.dot(way)).normalized()
        normal = (out * 0.88 + front * 0.47).normalized()
        p_centre = a + way * (0.145 * s) + normal * (0.108 * s)
        with mb.xf(sc._scrap_facing(ctx, p_centre, normal)):
            mb.box((0, 0, 0.006 * s), (0.08 * s, 0.098 * s, 0.018 * s), PATCH)
            if hq:
                # Subtle stitch marks along the top and bottom edges of the patch face.
                for ox in (-0.028, -0.01, 0.01, 0.028):
                    mb.box((ox * s, 0.044 * s, 0.016 * s), (0.005 * s, 0.016 * s, 0.005 * s), PATCH_STITCH)
                    mb.box((ox * s, -0.044 * s, 0.016 * s), (0.005 * s, 0.016 * s, 0.005 * s), PATCH_STITCH)
        if hq:
            # Smaller worn ochre patch near her right shoulder seam.
            s_centre = a + way * (0.048 * s) + normal * (0.114 * s)
            with mb.xf(sc._scrap_facing(ctx, s_centre, normal)):
                mb.box((0, 0, 0.004 * s), (0.068 * s, 0.052 * s, 0.016 * s), COAT_DARK)

    # Pale scar across the back of her RIGHT hand (-X / hand.R).
    if hq:
        hw, ht = (Vector(q) for q in ctx.joints["hand.R"])
        h_mid = hw.lerp(ht, 0.55)
        with mb.bound_to("hand.R"):
            mb.path(
                [h_mid + Vector((-0.044 * s, -0.025 * s, 0.025 * s)), h_mid + Vector((-0.048 * s, 0.0, 0.0)), h_mid + Vector((-0.044 * s, 0.026 * s, -0.028 * s))],
                [0.004 * s, 0.006 * s, 0.004 * s],
                3,
                "skin_light",
            )

    # Heavy oilskin lower coat skirts (widened slightly so navy thighs never poke through during Walk).
    n = 15 if hq else 8
    skirt = (
        (0.256, 0.222, 0.222, 0.93, False),
        (0.296, 0.26, 0.264, 0.78, True),
        (0.324, 0.284, 0.292, 0.58, True),
        (0.326, 0.286, 0.294, 0.55, True),
    )
    sc._crew_skirt(
        ctx,
        skirt if hq else (skirt[0], skirt[2], skirt[3]),
        28,
        n,
        lambda i, j: COAT_DARK if (hq and i == 2) or j in (n - 1, 2 * n - 1) else COAT,
        COAT_DARK,
        0.018 if hq else 0.026,
        62,
    )

    # Heavy sea boots with turned-down cuffs on shin.L/R (4-sided in LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(0.118, -0.015), (0.132, 0.0), (0.128, 0.09), (0.116, 0.1)], BOOT_CUFF, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.09, 0.13 * s, 0.122 * s, sides=4, color=BOOT_CUFF)

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair_and_kerchief(ctx)
    _braid(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"tilda_captain": tilda_captain}
CAST = {
    "Tilda": Hero(
        scale=0.99,
        width=1.18,
        girth=1.22,
        arm_bulk=1.12,
        leg_bulk=1.14,
        head_shape=(1.08, 0.98, 0.96),
        skin="skin_mid",
        hair="hair_black",
        brow_color="hair_black",
        brow=0,
        brow_weight=1.1,
        iris="leather_dark",
        eye_scale=0.96,
        nose=1.15,
        mouth=False,
        lq_iris=False,
        top=SWEATER,
        sleeve=COAT,
        forearm=COAT,
        glove=None,
        legs=TROUSERS,
        boots=BOOTS,
        belt=BOOTS,
        features=[("tilda_captain",)],
    ),
}
FACTIONS = {"SK_Tilda": "Oilskin"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
