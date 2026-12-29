"""Thirty unique Free Skies pirate captains (six per jetstream layer).

Each captain uses the standard 22-bone crew skeleton and clips via story_characters.Hero,
with bespoke silhouette features bound cleanly to head/chest/pelvis/arms so every captain
reads immediately at phone size and stays well inside the hero mobile triangle budget
(HQ <= 4500, LQ <= 1500, 1 shared palette material).
"""
import math
from mathutils import Matrix, Vector

from story_characters import Hero, _at


def _q(ctx, high, low):
    return high if ctx.hq else low


def _torus(ctx, bone, center, major_r, minor_r, sides, r_sides, color, rx=0.0, ry=0.0, rz=0.0):
    xf = Matrix.Translation(_at(ctx, *center))
    if rx:
        xf = xf @ Matrix.Rotation(rx, 4, "X")
    if ry:
        xf = xf @ Matrix.Rotation(ry, 4, "Y")
    if rz:
        xf = xf @ Matrix.Rotation(rz, 4, "Z")
    s = ctx.s
    rings = []
    for i in range(sides):
        th = 2 * math.pi * i / sides
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(r_sides):
            ph = 2 * math.pi * j / r_sides
            r = (major_r + minor_r * math.cos(ph)) * s
            z = minor_r * math.sin(ph) * s
            ring.append((r * ct, r * st, z))
        rings.append(ring)
    rings.append(rings[0])
    with ctx.mb.bound_to(bone):
        with ctx.mb.xf(xf):
            ctx.mb.loft(rings, color, caps=(False, False), smooth=ctx.hq)


def _feather_wing(ctx, sign, root, span, height, back_y, count, col_a, col_b, spar_col="gold"):
    """Swept fan of angled feather plates bound to chest."""
    with ctx.mb.bound_to("chest"):
        rx, ry, rz = root
        ctx.mb.tube(
            _at(ctx, rx, ry, rz),
            _at(ctx, rx + sign * span * 0.85, ry + back_y * 0.8, rz + height * 0.65),
            0.032 * ctx.s, 0.015 * ctx.s, sides=4, color=spar_col,
        )
        n = count if ctx.hq else max(2, count // 2)
        for i in range(n):
            u = i / max(1, n - 1)
            tx = rx + sign * (span * (0.28 + 0.72 * u))
            ty = ry + back_y * (0.35 + 0.65 * u)
            tz = rz + height * (0.15 + 0.85 * u) - 0.14 * (1 - u)
            bx = rx + sign * (span * (0.18 + 0.35 * u))
            by = ry + back_y * 0.25
            bz = rz - 0.12 * (1 - u)
            c = col_a if i % 2 == 0 else col_b
            ctx.mb.plate(
                [
                    _at(ctx, bx, by, bz),
                    _at(ctx, bx + sign * 0.06, by, bz - 0.08),
                    _at(ctx, tx, ty, tz),
                    _at(ctx, tx - sign * 0.04, ty, tz + 0.07),
                ],
                0.025 * ctx.s, c,
            )


def _mantle(ctx, col_outer, col_inner="gold", length=0.66, spread=0.34, back=0.22):
    """Short angled shoulder-cape bound to chest."""
    rows = [
        (0.24 * ctx.w, -0.10, 0.18),
        (spread * ctx.w, -length * 0.55, back),
        (spread * 1.18 * ctx.w, -length, back + 0.08),
    ]
    sides = _q(ctx, 5, 3)
    rings = []
    for rx, dz, by in rows:
        ring = []
        for j in range(sides):
            a = math.pi * (0.08 + 0.84 * j / max(1, sides - 1))
            ring.append(_at(ctx, rx * math.cos(a), 0.10 + by * math.sin(a), dz))
        rings.append(ring)
    with ctx.mb.bound_to("chest"):
        ctx.mb.loft(rings, col_outer, caps=(False, False), smooth=ctx.hq, closed=False)
        if ctx.hq:
            ctx.mb.box(_at(ctx, 0, -0.02, -0.16), (0.38 * ctx.w * ctx.s, 0.06 * ctx.s, 0.06 * ctx.s), col_inner)


def _shoulder_pauldron(ctx, sign, r, col, trim=None):
    bone = "upper_arm.L" if sign > 0 else "upper_arm.R"
    with ctx.mb.bound_to(bone):
        ctx.mb.sphere(_at(ctx, sign * 0.25 * ctx.w, 0.0, -0.22), (r * ctx.s, r * 0.9 * ctx.s, r * 0.72 * ctx.s), _q(ctx, 6, 4), _q(ctx, 4, 3), col, smooth=ctx.hq)
        if trim and ctx.hq:
            ctx.mb.box(_at(ctx, sign * 0.28 * ctx.w, 0.0, -0.28), (r * 1.3 * ctx.s, r * 1.2 * ctx.s, 0.035 * ctx.s), trim)


def _hair_base(ctx, color=None):
    c = color or ctx.hero.hair
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.04, 0.06), 0.205 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), c, smooth=ctx.hq)


def _mask_plate(ctx, col, z=-0.04, w=0.14, h=0.13):
    with ctx.mb.bound_to("head"):
        ctx.mb.box(_at(ctx, 0, -0.175, z), (w * 2 * ctx.s, 0.05 * ctx.s, h * 2 * ctx.s), col, top_scale=0.88)


def _tall_hat(ctx, brim_r, crown_r0, crown_r1, height, hat_col, band_col=None):
    with ctx.mb.bound_to("head"):
        xf = Matrix.Translation(_at(ctx, 0, 0.01, 0.14))
        with ctx.mb.xf(xf):
            ctx.mb.lathe([(brim_r * ctx.s, 0.0), (brim_r * ctx.s, 0.03 * ctx.s), (crown_r0 * ctx.s, 0.035 * ctx.s)], _q(ctx, 8, 5), hat_col, smooth=False)
            ctx.mb.lathe([(crown_r0 * ctx.s, 0.03 * ctx.s), (crown_r1 * ctx.s, height * ctx.s)], _q(ctx, 8, 5), hat_col, smooth=ctx.hq)
            if band_col:
                ctx.mb.lathe([((crown_r0 + 0.012) * ctx.s, 0.035 * ctx.s), ((crown_r0 + 0.012) * ctx.s, 0.085 * ctx.s)], _q(ctx, 8, 5), band_col, smooth=False)


# ---- Layer 1: scrapwinds --------------------------------------------------------------------

def _kora_head(ctx):
    """Kora's face: warm golden-amber eyes with dark winged lashes, arched brows, a confident smirk, visible ears,
    and a thin scar on her left cheek."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    if not hq:
        # Pull shared LQ jaw forward so it never reads dark/bearded under her chin.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.25, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.035, 0.017, -0.155), (0.077, 0.035, 0.017, -0.186), (0.074, 0.020, 0.014, -0.1885), (0.074, 0.009, 0.009, -0.1905))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "amber" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.026, -0.190, 0.078), _at(ctx, sign * 0.128, -0.164, 0.088), 0.012 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.046, -0.092, -0.098), (0.0, -0.090, -0.114), (0.048, -0.082, -0.090)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.054), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.066, -0.166, 0.064), _at(ctx, x + sign * 0.036, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.007 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.199, 0.031), (0.021 * s, 0.008 * s, 0.017 * s), 7, 3, "amber", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.204, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 6, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.206, 0.036), (0.0045 * s, 0.003 * s, 0.0045 * s), 5, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.084), _at(ctx, sign * 0.130, -0.166, 0.095), 0.013 * s, 0.009 * s, sides=4, color="hair_black")
            # Confident slight smirk.
            sc._closed_lips(ctx, ((-0.048, -0.092, -0.096), (-0.024, -0.094, -0.114), (0.0, -0.090, -0.120), (0.024, -0.086, -0.114), (0.048, -0.080, -0.092)), ((-0.052, -0.092), (-0.024, -0.103), (0.0, -0.104), (0.024, -0.100), (0.052, -0.082)), "wood_red")
            # Subtle diagonal scar on her left cheek.
            mb.tube(_at(ctx, 0.090, -0.172, -0.028), _at(ctx, 0.132, -0.150, -0.076), 0.0045 * s, 0.0025 * s, sides=3, color="leather")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)


def _kora_hair(ctx):
    """Shaved sides with close-cropped stubble cap, and a thick jet-black braided mohawk crest threaded with chunky gold hex-nuts."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    # Subtle shaved stubble cap covering sides & back without bald glare.
    half = [(0, 0.172), (38, 0.148), (68, 0.082), (96, 0.012), (132, -0.095), (180, -0.145)] if hq else [(0, 0.170), (50, 0.125), (90, 0.030), (135, -0.095), (180, -0.145)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.005 if hq else 0.008, "faction_c")
    with mb.bound_to("head"):
        # Chunky braided mohawk path arching from brow over crown and down the nape.
        pts = [
            _at(ctx, 0.0, -0.150, 0.188),
            _at(ctx, 0.0, -0.055, 0.258),
            _at(ctx, 0.0, 0.075, 0.268),
            _at(ctx, 0.0, 0.195, 0.196),
            _at(ctx, 0.0, 0.236, 0.048),
            _at(ctx, 0.0, 0.220, -0.125),
            _at(ctx, 0.0, 0.205, -0.245),
        ]
        rads = [0.054 * s, 0.076 * s, 0.082 * s, 0.076 * s, 0.064 * s, 0.046 * s, 0.022 * s]
        mb.path(pts if hq else [pts[0], pts[1], pts[3], pts[4], pts[6]], rads if hq else [rads[0], rads[1], rads[3], rads[4], rads[6]], 8 if hq else 5, "hair_black", smooth=hq)
        if hq:
            # Side braided lobes for lush chunky mohawk volume.
            tones = ("hair_black", "cloth_black", "eye_dark")
            for sign in (1, -1):
                run = [
                    (sign * 0.052, -0.115, 0.182, 0.026),
                    (sign * 0.068, -0.015, 0.236, 0.036),
                    (sign * 0.066, 0.115, 0.226, 0.036),
                    (sign * 0.050, 0.205, 0.115, 0.028),
                    (sign * 0.030, 0.215, -0.060, 0.018),
                ]
                sc._vane_lock(ctx, run, 5, 0.030, int(sign > 0), sign, 1.2, tones)
        # Compact hexagonal gold/brass hex-nuts threaded around the mohawk so the black braid shows clearly between them.
        nut_indices = (1, 2, 3, 4, 5) if hq else (1, 2, 4)
        for idx in nut_indices:
            p = pts[idx]
            tangent = (pts[min(idx + 1, len(pts) - 1)] - pts[max(idx - 1, 0)]).normalized()
            r_nut = rads[idx] / s + 0.008
            with mb.xf(sc._scrap_facing(ctx, p, tangent)):
                mb.lathe(
                    [(r_nut * 0.68, -0.014), (r_nut * 0.96, -0.014), (r_nut * 0.96, 0.014), (r_nut * 0.68, 0.014)],
                    6,
                    "gold" if idx % 2 == 1 else "brass",
                    smooth=False,
                )


def _kora_pauldrons(ctx):
    """Heavy curved steel foundry pauldrons bordered in riveted brass with recessed glowing molten-orange vents."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.165, 0.132, 1.405, 1.320), (0.275, 0.168, 1.415, 1.280), (0.395, 0.184, 1.392, 1.236), (0.468, 0.178, 1.345, 1.195)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.024, low), (-deep, low + (top - low) * 0.66), (0.0, top), (deep, low + (top - low) * 0.66), (deep + 0.024, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.86, z - 0.024)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(ctx, ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings, rings, lambda i, j: "brass" if (hq and i == len(rows) - 2) or j in (0, 4, 7) else "iron_light" if j in (1, 3) else "steel")
        # Glowing molten-orange furnace vent slats seated clearly ON the upper outer curve of each pauldron.
        with mb.bound_to(f"upper_arm.{side}"):
            vents = (-0.072, 0.0, 0.072) if hq else (-0.048, 0.048)
            for vy in vents:
                at = Vector((sign * 0.345, vy, 1.392)) * s
                with mb.xf(sc._scrap_facing(ctx, at, (sign * 0.48, vy * 0.9, 0.88))):
                    mb.box((0, 0, 0.008), (0.042, 0.140 if hq else 0.125, 0.018), "iron")
                    mb.box((0, 0, 0.016), (0.028, 0.118 if hq else 0.105, 0.016), "ember")
                    mb.box((0, 0, 0.022), (0.014, 0.088 if hq else 0.074, 0.012), "lamp")


def _kora_stacks(ctx):
    """Twin tall riveted iron foundry smokestacks rising behind Kora's shoulders with glowing ember mouths."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        # Riveted back boiler pack anchoring both stacks cleanly.
        mb.box(Vector((0.0, 0.228, 1.24)) * s, (0.44 * s, 0.11 * s, 0.32 * s), "iron")
        if hq:
            mb.box(Vector((0.0, 0.286, 1.24)) * s, (0.36 * s, 0.025 * s, 0.24 * s), "steel")
        for sign in (1, -1):
            place = Matrix.Translation(Vector((sign * 0.285, 0.258, 1.18)) * s) @ Matrix.Rotation(math.radians(-sign * 11), 4, "Y") @ Matrix.Scale(s, 4)
            with mb.xf(place):
                wall = (
                    [(0.074, 0.0), (0.078, 0.045), (0.072, 0.055), (0.068, 0.24), (0.076, 0.248), (0.076, 0.282), (0.065, 0.292), (0.058, 0.50), (0.076, 0.525), (0.076, 0.565), (0.056, 0.565), (0.046, 0.515)]
                    if hq
                    else [(0.076, 0.0), (0.068, 0.26), (0.076, 0.285), (0.058, 0.50), (0.076, 0.56), (0.048, 0.52)]
                )
                tones = (
                    ("rust_dark", "brass", "iron", "steel", "brass", "rust_dark", "steel", "rust_dark", "brass", "iron", "ember")
                    if hq
                    else ("rust_dark", "steel", "brass", "steel", "rust_dark")
                )
                mb.lathe(wall, 10 if hq else 6, lambda i, _j: tones[i], smooth=False)
                # Glowing furnace ember core rising slightly at the mouth of each smokestack.
                mb.sphere((0, 0, 0.562), (0.052, 0.052, 0.028), 7 if hq else 4, 2, "ember", smooth=False)
                if hq:
                    mb.sphere((0, 0, 0.574), (0.030, 0.030, 0.018), 5, 2, "lamp", smooth=False)


def feat_kora_rivet(ctx):
    """Kora 'Rivet-Queen' Sledge, from her portrait: shaved sides with a thick jet-black braided mohawk threaded with gold
    hex-nuts, riveted steel gorget and cuirass with a glowing chest furnace grate, molten-vent pauldrons, leather chest
    straps, and twin iron foundry smokestacks."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"steel", "iron", "iron_light", "faction_c", "leather", "leather_dark", "hair_black", "cloth_black", "skin_dark"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Broad armored steel cuirass.
    chest = [(0.278, 0.200, 1.04), (0.312, 0.218, 1.15), (0.340, 0.214, 1.262), (0.268, 0.168, 1.335), (0.128, 0.114, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "steel")
    lower = sc._armada_shell(ctx, "spine", [(0.262, 0.194, 0.90), (0.276, 0.200, 1.10)], "steel")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # High riveted steel gorget bordered in brass trim.
    with mb.bound_to("chest"):
        gorget = [(0.205, 1.325), (0.208, 1.352), (0.148, 1.392), (0.144, 1.428), (0.132, 1.434)] if hq else [(0.208, 1.325), (0.148, 1.398), (0.138, 1.432)]
        with mb.xf(Matrix.Diagonal((1.05, 0.90, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in gorget], 10 if hq else 6, (lambda i, _j: ("brass", "steel", "brass", "iron_light")[i]) if hq else (lambda i, _j: ("brass", "steel")[i]), smooth=False)
        if hq:
            for az in range(-75, 76, 30):
                a = math.radians(az)
                mb.sphere(Vector((0.216 * math.sin(a), -0.196 * math.cos(a), 1.338)) * s, 0.011 * s, 4, 2, "gold", smooth=False)

    # Twin brown leather shoulder straps with small buckles descending from the gorget.
    for sign in (1, -1):
        run = [(sign * 34, 1.33), (sign * 30, 1.24), (sign * 28, 1.15)] if hq else [(sign * 34, 1.33), (sign * 28, 1.15)]
        pts = []
        for az, z in run:
            p, out = on(az, z, 0.0)
            pts.append((p + out * (0.018 + up) * s, out))
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.026 if hq else 0.030, 0.012, "leather", "leather_dark", 0.005)
            at, out = on(sign * 30, 1.245, 0.0)
            sc._cr_buckle(ctx, (at + out * (0.034 + up)) * s, 0, 0.068, 0.056, "iron_light", "leather")

    # Arched riveted glowing blast-furnace grate on front chest.
    with mb.bound_to("chest"):
        fy = -0.228 if hq else -0.242
        mb.box(Vector((0.0, fy, 1.152)) * s, (0.244 * s, 0.032 * s, 0.210 * s), "gold_dark")
        mb.box(Vector((0.0, fy - 0.008, 1.152)) * s, (0.206 * s, 0.030 * s, 0.172 * s), "ember")
        mb.box(Vector((0.0, fy - 0.013, 1.152)) * s, (0.170 * s, 0.026 * s, 0.120 * s), "lamp")
        bars = (-0.072, -0.036, 0.0, 0.036, 0.072) if hq else (-0.054, 0.0, 0.054)
        for bx in bars:
            mb.box(Vector((bx, fy - 0.020, 1.152)) * s, (0.016 * s, 0.024 * s, 0.184 * s), "iron")

    # Heavy leather waist belt, brass buckle, and split armored welder's tassets over dark trousers.
    sc._crew_belt(ctx, 0.292, 0.232, 0.232, 0.892, 0.955, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.242 if hq else -0.256, 0.923)) * s, (0.094 * s, 0.028 * s, 0.074 * s), "brass")
        if hq:
            mb.box(Vector((0.0, -0.248, 0.923)) * s, (0.052 * s, 0.024 * s, 0.042 * s), "leather_dark")
    tassets = [
        (0.268, 0.208, 0.208, 0.915, "hips", 22, 0.0),
        (0.304, 0.242, 0.248, 0.650, _stride_bone, 28, 0.006),
        (0.312, 0.250, 0.256, 0.595, _stride_bone, 30, 0.008),
    ]
    us = [0, 0.045, 0.28, 0.5, 0.72, 0.955, 1] if hq else [0, 0.06, 0.5, 0.94, 1]
    last = len(us) - 2
    t_rows = tassets if hq else [tassets[0], tassets[2]]
    sc._cloth_sheet(ctx, t_rows, us, 0.018, lambda i, j, side: "gold_dark" if side == "edge" or (hq and (j in (0, last) or i == 1)) else "faction_c" if side == "in" else "steel")

    # Heavy riveted steel/brass gauntlets & dark iron boot cuffs.
    for side in ("L", "R"):
        sc._crew_cuff(
            ctx,
            f"lower_arm.{side}",
            [(0.070, 0.03), (0.106, 0.04), (0.104, 0.072), (0.088, 0.145), (0.082, 0.215)],
            (lambda i, _j: ("gold_dark", "gold_dark", "iron_light", "steel")[i]) if hq else "steel",
            lq=(0.03, 0.20, 0.116, 0.102),
        )
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(
            ctx,
            f"shin.{side}",
            [(0.108, 0.06), (0.112, 0.11), (0.100, 0.27)],
            (lambda i, _j: ("gold_dark", "iron")[i]) if hq else "iron",
            lq=(0.06, 0.27, 0.130, 0.116),
        )

    _kora_pauldrons(ctx)
    _kora_stacks(ctx)
    _kora_head(ctx)
    _kora_hair(ctx)


def _burl_hat(ctx):
    """Burl's stovepipe: riveted iron plates, a torn, jagged mouth with embers inside, a brass band, a curled brim, all of
    it sat slightly crooked."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 12 if hq else 8
    tear = (0.0, -0.055, 0.012, -0.012, 0.02, -0.035, 0.015, 0.004, -0.02, 0.018, -0.03, 0.01) if hq else (-0.05, 0.012, -0.01, 0.02, -0.03, 0.015, 0.0, 0.02)
    place = Matrix.Translation(_at(ctx, 0, 0.014, 0.148)) @ Matrix.Rotation(math.radians(6), 4, "Y") @ Matrix.Rotation(math.radians(-3), 4, "X") @ Matrix.Scale(s, 4)

    def spot(r, k, z):
        a = 2 * math.pi * k / n
        return Vector((r * math.sin(a), -r * math.cos(a), z))
    with mb.bound_to("head"), mb.xf(place):
        walls = [(0.17, 0.0, 0), (0.172, 0.1, 0), (0.18, 0.23, 0), (0.202, 0.335, 1), (0.184, 0.331, 1), (0.164, 0.262, 0)]
        walls = walls if hq else [walls[i] for i in (0, 1, 3, 4, 5)]
        last = len(walls) - 2
        mb.loft([[spot(r, k, z + tear[k] * jag) for k in range(n)] for r, z, jag in walls], lambda i, j: "eye_dark" if i == last else "iron_light" if i == last - 1 else {0: "iron_light", 6: "rust_dark", 3: "iron_light"}.get(j, "iron") if i == 1 and not hq else "iron", caps=(False, False))  # LQ's plates are painted facets.
        mb.lathe([(0.15, 0.264), (0.09, 0.298)], n if hq else 3, "ember", smooth=False)
        # The brim: curled up at the sides, dipping a little at the front and back.
        brim = [(0.16, -0.014, 0.0), (0.262, -0.016, 0.45), (0.292, 0.006, 1.0), (0.284, 0.022, 1.0), (0.165, 0.014, 0.0)]
        brim = brim if hq else [brim[i] for i in (0, 2, 3, 4)]
        m = 15 if hq else 8
        mb.loft([[Vector((r * math.sin(a), -r * 0.98 * math.cos(a), z + lift * (0.062 * math.sin(a) ** 2 - 0.006))) for a in (2 * math.pi * k / m for k in range(m))] for r, z, lift in brim], lambda i, _j: "rock_dark" if i == (2 if hq else 1) else "iron", caps=(False, False))
        mb.lathe([(0.187, 0.018), (0.19, 0.09)] if hq else [(0.194, 0.018), (0.196, 0.09)], n, "brass", smooth=False, phase=-math.pi / 2)
        if not hq:
            return
        for k in range(0, n):
            if k in (3, 4, 5, 6, 7, 8, 9):
                continue
            p = spot(0.186, k, 0.055)
            mb.tube(p, p + Vector((p.x, p.y, 0)).normalized() * 0.014, 0.012, 0.007, sides=3, color="gold")
        # Overlapping plates: (first and last facet, bottom, top, how far it stands off, swatch).
        for k0, k1, low, high, off, color in ((0, 2, 0.115, 0.275, 0.006, "iron_light"), (10, 11, 0.12, 0.25, 0.007, "rust_dark"), (5, 7, 0.11, 0.24, 0.006, "iron_light")):
            def skin(k, z, out):
                return spot(0.172 + 0.008 * (z - 0.1) / 0.13 + (max(0.0, z - 0.23) * 0.2) + out, k, z)
            columns = []
            for k in range(k0, k1 + 1):
                nick = 0.012 if k % 2 else 0.0
                columns.append([skin(k, low + nick, off), skin(k, high - nick, off), skin(k, high - nick, -0.008), skin(k, low + nick, -0.008)])
            mb.loft(columns, color)
            for k in (k0, k1) if k0 == 0 else ():
                for z in (low + 0.024, high - 0.026):
                    q = skin(k + (0.12 if k == k0 else -0.12), z, off - 0.004)
                    mb.tube(q, q + Vector((q.x, q.y, 0)).normalized() * 0.013, 0.0105, 0.006, sides=3, color="rock")


def _burl_respirator(ctx):
    """The brass muzzle over his nose and mouth: a shaped, ridged shell, a slotted grille, a round valve under it, two grey
    filter canisters, and the leather straps that hold it on."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = [(0.0, 0.022), (0.034, 0.01), (0.078, -0.03), (0.112, -0.068), (0.104, -0.122), (0.058, -0.165)] if hq else [(0.0, 0.022), (0.08, -0.03), (0.112, -0.09), (0.056, -0.165)]
    outline = half + [(0.0, -0.18)] + [(-x, z) for x, z in half[:0:-1]]

    def ring(fx, fz, out, y=None):
        """The outline, shrunk towards the muzzle. It follows the face, out off the skin, unless y sets a flat front."""
        points = []
        for x, z in outline:
            x, z = x * fx, -0.088 + (z + 0.088) * fz
            skin = -0.2 * math.sqrt(max(0.02, 1 - (x / 0.2) ** 2 - (z / 0.22) ** 2))
            points.append(_at(ctx, x, skin - out if y is None else y - 0.012 * (abs(x) < 0.002), z))
        return points
    up = 0.0 if hq else 0.008
    rings = [ring(1, 1, -0.012), ring(1, 1, 0.012 + up), ring(0.9, 0.88, 0.02 + up), ring(0.66, 0.74, 0.05), ring(0.52, 0.6, 0, -0.268), ring(0.44, 0.5, 0, -0.288)] if hq else [ring(1, 1, -0.012), ring(1, 1, 0.014 + up), ring(0.62, 0.72, 0.05), ring(0.46, 0.54, 0, -0.286)]
    with mb.bound_to("head"):
        mb.loft(rings, lambda i, _j: "gold_dark" if i == 0 or (hq and i in (1, 4)) else "brass")
        for x in (-0.024, 0.0, 0.024) if hq else (-0.022, 0.022):
            mb.box(_at(ctx, x, -0.292, -0.074), ((0.011 if hq else 0.02) * s, 0.022 * s, (0.07 if hq else 0.08) * s), "eye_dark")
        if hq:
            # The ridge down the nose, and the round valve below the grille.
            mb.path([_at(ctx, 0, -0.208, 0.026), _at(ctx, 0, -0.246, -0.008), _at(ctx, 0, -0.283, -0.036)], [0.008 * s, 0.013 * s, 0.009 * s], 4, "gold")
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0, -0.262, -0.142), (0, -1, -0.45))):
                mb.lathe([(0.036, -0.03), (0.036, 0.012), (0.026, 0.02), (0.024, 0.012)], 8, lambda i, _j: "gold" if i < 2 else "gold_dark", smooth=False)
                mb.box((0, 0, 0.013), (0.036, 0.012, 0.014), "eye_dark")
            for sign in (1, -1):  # Rivets round the rim.
                for x, z in ((0.056, -0.018), (0.095, -0.06)):
                    p = sc._on_skull(ctx, sign * x, z, 0.014)
                    mb.tube(p, p + (p - ctx.centre).normalized() * 0.013 * s, 0.009 * s, 0.006 * s, sides=3, color="gold")
        for sign in (1, -1):
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * 0.146, -0.203, -0.112), (sign * 0.62, -0.78, -0.08))):
                if hq:
                    mb.lathe([(0.036, -0.07), (0.057, -0.036), (0.058, 0.008), (0.067, 0.012), (0.066, 0.036), (0.048, 0.022), (0.012, 0.03)], 8,
                             lambda i, _j: ("brass", "iron", "iron_light", "iron_light", "iron_light", "eye_dark")[i], smooth=False)
                    for turn in (45, 135):
                        with mb.xf(Matrix.Rotation(math.radians(turn), 4, "Z")):
                            mb.box((0, 0, 0.027), (0.1, 0.014, 0.014), "iron_light")
                else:
                    mb.lathe([(0.05, -0.05), (0.07, 0.028), (0.018, 0.034)], 6, lambda i, _j: "iron" if i else "iron_light", smooth=False)
            for run in ([(48, -0.042, 0.02), (66, -0.006, 0.02), (80, 0.045, 0.022), (92, 0.09, 0.026), (108, 0.13, 0.03)], [(60, -0.105, 0.03), (90, -0.1, 0.058), (128, -0.075, 0.07), (180, -0.066, 0.07)]) if hq else ([(50, -0.042, 0.02), (76, 0.045, 0.03), (96, 0.135, 0.03)],):
                sc._cr_band(ctx, [sc._cr_skull(ctx, sign * az, z, lift) for az, z, lift in run], [0.0135 if hq else 0.02] * len(run), 0.006, "leather", flat=True)


def _burl_hair(ctx):
    """Shaggy grey hair hanging out from under the hat, his ears, and a scruffy beard round the edges of the mask."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_gray", "hair_white", "rock") if hq else ("hair_gray", "hair_white", "hair_gray")
    mb.plain = set(mb.plain) | {"hair_gray", "hair_white", "rock"}

    def p(az, z, lift, w):
        return sc._groom_side(ctx, az, z, lift, w)
    locks = []
    for az, end, flare, lit, low in ((-74, -0.14, 0.055, 1, True), (-47, -0.19, 0.055, 0, False), (-18, -0.2, 0.05, 1, True), (18, -0.205, 0.055, 0, False), (72, -0.15, 0.055, 0, True)):
        near = 0.35 if not hq and abs(az) > 60 else 1.0  # LQ's side locks lie close, or they float beside his ears.
        flare *= near
        locks.append(([p(180 + az, 0.115, 0.01, 0.034), p(180 + az, 0.01, 0.036 * near, 0.052), p(180 + az * 1.05, end * 0.55, 0.046 * near, 0.046), p(180 + az * 1.12, end, flare, 0.004)], lit, 1 if az >= 0 else -1, low))
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.046, 0.01), ((0.207 if hq else 0.22) * s, (0.19 if hq else 0.2) * s, 0.195 * s), 8 if hq else 6, 4 if hq else 3, "hair_gray", smooth=hq)
        for sign in (1, -1):
            if hq:
                mb.sphere(_at(ctx, sign * 0.207, 0.006, -0.004), (0.024 * s, 0.038 * s, 0.056 * s), 5, 3, "skin_light")
            else:
                sc._cr_ear(ctx, sign)
            # The beard: a full layer from the sideburn round under the jaw, then ragged locks over its edge.
            columns = ((86, 0.1, -0.09), (74, 0.12, -0.14), (60, -0.03, -0.175), (42, -0.08, -0.2), (20, -0.12, -0.212), (0, -0.13, -0.214)) if hq else ((86, 0.1, -0.09), (56, -0.02, -0.19), (0, -0.12, -0.214))
            sc._cr_sheet(ctx, [[sc._cr_skull(ctx, sign * az, top + (low - top) * t, 0.012 if hq else 0.024) for t in (0, 1)] for az, top, low in columns], tones[0] if hq else "hair_gray", 0.03)
            locks += [
                ([p(sign * 74, 0.12, 0.01, 0.016), p(sign * 72, 0.04, 0.022, 0.024), p(sign * 70, -0.04, 0.026, 0.026), p(sign * 72, -0.11, 0.03, 0.004)], 1, -sign, hq),
                ([p(sign * 82, -0.03, 0.02, 0.022), p(sign * 76, -0.1, 0.034, 0.036), p(sign * 72, -0.16, 0.044, 0.028), p(sign * 76, -0.205, 0.075, 0.004)], 0, -sign, True),
                ([(sign * 0.058, -0.17, -0.13, 0.026), (sign * 0.066, -0.196, -0.19, 0.04), (sign * 0.056, -0.206, -0.236, 0.028), (sign * 0.066, -0.205, -0.278, 0.004)], 0, -sign, False)]
    locks.append(([(0.0, -0.17, -0.14, 0.03 if hq else 0.06), (0.004, -0.2, -0.198, 0.042 if hq else 0.075), (-0.004, -0.212, -0.246, 0.03 if hq else 0.045), (0.008, -0.212, -0.296, 0.004)], 1, 1, True))
    sc._wound_locks(ctx, locks, tones, 0.02, 1.3)


def feat_burl_chimney(ctx):
    """Burl Grime, the old chimney diver, from his portrait: a crooked, ember-venting stovepipe hat of riveted iron, a heavy
    brass respirator with two filter canisters, shaggy grey hair and a scruffy beard round it, and a long, soot-dark,
    double-breasted greatcoat with its collar turned up. Two copper pressure tanks ride on his back on leather straps."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    coat, dark, worn = "rock_dark", "faction_c", "rock"
    mb.plain = set(mb.plain) | {coat, dark, worn, "canvas_dark", "leather", "cloth_black", "skin_light", "skin_mid"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    hidden = sc._under_hair(ctx, -0.21)
    sc._shed(ctx, ("head", "neck"), lambda q: hidden(q) or q.z < ctx.centre.z - 0.1 * s)

    # ---- The coat: heavy round the middle, with wide dark lapels folded back over a dirty shirt.
    chest = [(0.292, 0.236, 1.04), (0.335, 0.25, 1.15), (0.366, 0.232, 1.262), (0.31, 0.175, 1.335), (0.145, 0.13, 1.4)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], coat)
    lower = sc._armada_shell(ctx, "spine", [(0.272, 0.224, 0.9), (0.29, 0.234, 1.1)], coat)

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.006
    cs._laid(ctx, "chest", upper, [(1.375, -34, 34), (1.33, -28, 28), (1.262, -16, 16), (1.19, -5, 5)] if hq else [(1.375, -34, 34), (1.262, -16, 16), (1.18, -4, 4)], 5 if hq else 3, "canvas_dark", 0.013 + up)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            # The points of the shirt collar.
            if hq:
                tip = [upper(sign * a, z, 0.026 + up)[0] for a, z in ((8, 1.375), (30, 1.372), (17, 1.27))]
                mb.plate(tip, 0.012 * s, "canvas")
            rows = [(1.372, 22, 52), (1.325, 16, 58), (1.305, 14, 44), (1.22, 4, 38), (1.13, -2, 8)] if hq else [(1.37, 22, 54), (1.31, 15, 54), (1.13, -2, 8)]
            cs._laid(ctx, "chest", upper, [(z, sign * a, sign * b) for z, a, b in rows], 3, dark, 0.03 + up + 0.002 * (sign > 0))
            if hq:
                edge = [upper(sign * b, z, 0.026)[0] for z, _a, b in rows]
                sc._syndicate_piping(ctx, edge, 0.0065, worn)
    # Turned up round his neck, wide open in front.
    sc._armada_collar(ctx, (0.165, 1.345), (0.256, 1.5), 36, coat, worn, dark, 0.03, 9 if hq else 5)
    first = len(mb.verts)
    lap = [(-4, 1.125), (-6, 1.05), (-6, 0.93)] if hq else [(-4, 1.12), (-6, 0.93)]
    with mb.bound_to("chest"):
        sc._syndicate_piping(ctx, [on(az, z, 0.004)[0] for az, z in lap], 0.0075, worn)
    cs._rebind(mb, first, lambda q: "chest" if q.z > 1.07 * s else "spine")
    for z, bone in ((1.165, "chest"), (1.09, "chest"), (1.0, "spine")) if hq else ((1.12, "chest"), (1.0, "spine")):
        for sign in (1, -1):
            at, out = on(sign * (25 if z > 1.05 else 23) - 2, z, 0.004 if z < 1.15 else 0.02)
            with mb.bound_to(bone), mb.xf(sc._scrap_facing(ctx, at, out)):
                if hq:
                    mb.lathe([(0.022, -0.012), (0.014, 0.014)], 6, "brass", smooth=False)
                else:
                    mb.box((0, 0, 0.006), (0.044, 0.044, 0.026), "brass")

    # ---- The skirts of the coat, open at the front so he can walk, and a belt.
    skirt = [(0.262, 0.216, 0.216, 0.95, "hips", 2, 0), (0.302, 0.256, 0.262, 0.78, "hips", 5, 0), (0.335, 0.286, 0.3, 0.56, sc._skirt_bone, 10, 0), (0.358, 0.306, 0.326, 0.36, sc._skirt_bone, 14, 0), (0.362, 0.31, 0.33, 0.325, sc._skirt_bone, 14, 0)]
    cols = 12 if hq else 7
    sc._draped(ctx, skirt if hq else [skirt[i] for i in (0, 2, 4)], cols, 0.022, lambda i, j, side: worn if side == "edge" or (hq and i == 3) else dark if side == "in" else coat, fold=0.014 if hq else 0.0)
    sc._crew_belt(ctx, 0.29, 0.243, 0.243, 0.888, 0.952, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.252 if hq else -0.262, 0.92)) * s, (0.085 * s, 0.024 * s, 0.076 * s), "brass")
        if hq:
            mb.box(Vector((0, -0.258, 0.92)) * s, (0.05 * s, 0.024 * s, 0.042 * s), "leather_dark")

    # ---- Sleeves with deep turned-back cuffs.
    for side in ("L", "R"):
        if hq:
            with mb.bound_to(f"upper_arm.{side}"):
                mb.sphere(Vector(ctx.joints[f"upper_arm.{side}"][0]), 0.124 * s, 7, 3, coat, smooth=False)
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.072, 0.085), (0.097, 0.092), (0.09, 0.21)], lambda i, _j: worn if i == 0 else dark, lq=(0.09, 0.21, 0.108, 0.104))

    # ---- The pressure tanks, their valves, and the straps over his shoulders.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            place = Matrix.Translation(Vector((sign * 0.225, 0.292, 1.31)) * s) @ Matrix.Rotation(sign * math.radians(7), 4, "Y") @ Matrix.Scale(s, 4)
            with mb.xf(place):
                if hq:
                    mb.lathe([(0.07, -0.2), (0.132, -0.11), (0.132, 0.05), (0.112, 0.132), (0.045, 0.188)], 8, "rust_dark", smooth=False)
                    mb.lathe([(0.138, 0.022), (0.138, 0.054)], 8, "brass", smooth=False)
                    mb.lathe([(0.036, 0.17), (0.026, 0.25)], 6, "brass", smooth=False)
                    mb.box((0, 0, 0.255), (0.09, 0.02, 0.02), "gold_dark")
                else:
                    mb.lathe([(0.08, -0.19), (0.14, 0.02), (0.136, 0.07), (0.05, 0.185)], 6, lambda i, _j: "brass" if i == 1 else "rust_dark", smooth=False)
                    mb.tube((0, 0, 0.17), (0, 0, 0.245), 0.036, 0.028, sides=4, color="brass")
            if hq:
                mb.path([Vector(q) * s for q in ((sign * 0.25, 0.29, 1.53), (sign * 0.2, 0.35, 1.575), (sign * 0.09, 0.35, 1.46), (sign * 0.06, 0.19, 1.27))], [0.018 * s] * 4, 4, "brass")
            front = [cs._on_at(ctx, upper, sign * 0.235, z, 0.028 + up) for z in ((1.05, 1.16, 1.26, 1.31) if hq else (1.05, 1.27))]
            over = [(Vector((sign * 0.24, -0.06, 1.392)) * s, Vector((0, -0.35, 1)).normalized()), (Vector((sign * 0.24, 0.06, 1.4)) * s, Vector((0, 0.2, 1)).normalized()), (Vector((sign * 0.23, 0.15, 1.35)) * s, Vector((0, 0.7, 0.7)))]
            sc._armada_strap(ctx, front + (over if hq else over[1:2] + over[2:]), 0.03 if hq else 0.034, 0.012, "leather", "leather_dark", 0.008)
            if hq:
                at, out = cs._on_at(ctx, upper, sign * 0.235, 1.2, 0.044)
                with mb.xf(sc._scrap_facing(ctx, at, out)):
                    mb.box((0, 0, 0), (0.082, 0.055, 0.022), "brass")
                    mb.box((0, 0, 0.005), (0.05, 0.03, 0.02), "leather_dark")

    # ---- The head.
    _burl_hair(ctx)
    _burl_respirator(ctx)
    _burl_hat(ctx)
    sc._vane_eyes(ctx, brow=((0.026, -0.197, 0.07), (0.136, -0.168, 0.094), 0.024))
    if hq:
        with mb.bound_to("head"):
            for sign in (1, -1):  # The bags under his eyes.
                mb.path([sc._on_skull(ctx, sign * x, z, 0.001) for x, z in ((0.05, -0.006), (0.09, -0.012), (0.126, 0.0))], [0.0012 * s, 0.004 * s, 0.0012 * s], 3, "skin_mid")


def _zara_head(ctx):
    """Zara's serene face: luminous pale cyan-ice eyes with dark winged lashes, arched brows, visible ears,
    and a calm slight smile."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so it never casts a dark beard-like shadow.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.25, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.035, 0.016, -0.155), (0.077, 0.035, 0.016, -0.185), (0.074, 0.021, 0.013, -0.188), (0.074, 0.010, 0.008, -0.1905))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "liftstone" if i == 2 else "wind", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.028, -0.190, 0.080), _at(ctx, sign * 0.128, -0.164, 0.090), 0.0105 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.090, -0.096), (0.0, -0.092, -0.116), (0.044, -0.090, -0.096)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.054), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.068, -0.166, 0.066), _at(ctx, x + sign * 0.036, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.007 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.028 * s, 0.008 * s, 0.018 * s), 7, 3, "liftstone", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.015 * s, 0.006 * s, 0.012 * s), 6, 2, "wind", smooth=True)
                mb.tube(_at(ctx, sign * 0.026, -0.198, 0.086), _at(ctx, sign * 0.130, -0.166, 0.095), 0.0105 * s, 0.0075 * s, sides=4, color="hair_black")
            sc._closed_lips(ctx, ((-0.046, -0.090, -0.094), (-0.024, -0.094, -0.114), (0.0, -0.090, -0.122), (0.024, -0.094, -0.114), (0.046, -0.090, -0.094)), ((-0.050, -0.090), (-0.024, -0.102), (0.0, -0.104), (0.024, -0.102), (0.050, -0.090)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)


def _zara_hair(ctx):
    """Cornrow braids swept back across the scalp into a textured low braided bun behind her neck."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_black", "cloth_black", "eye_dark") if hq else ("hair_black", "cloth_black", "hair_black")
    half = [(0, 0.170), (28, 0.148), (52, 0.108), (74, 0.044), (96, -0.030), (126, -0.105), (180, -0.155)] if hq else [(0, 0.168), (44, 0.118), (78, 0.025), (122, -0.105), (180, -0.155)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, u: (0.012 if hq else 0.018) + 0.024 * min(1.0, 3 * u), "hair_black")

    def lock(sign, *points):
        return [sc._groom_side(ctx, sign * az, z, lift, w) for az, z, lift, w in points]

    locks = []
    for sign in (1, -1):
        locks += [
            (lock(sign, (10, 0.172, 0.018, 0.018), (38, 0.148, 0.042, 0.028), (82, 0.105, 0.046, 0.032), (138, 0.02, 0.044, 0.032)), 0, -sign, True),
            (lock(sign, (26, 0.158, 0.018, 0.018), (62, 0.110, 0.042, 0.028), (108, 0.045, 0.044, 0.032), (154, -0.03, 0.042, 0.030)), 1, -sign, False),
            (lock(sign, (66, 0.055, 0.012, 0.018), (98, -0.01, 0.038, 0.030), (136, -0.075, 0.040, 0.032)), 0, -sign, False),
        ]
    sc._wound_locks(ctx, locks, tones, 0.024, 1.3)
    with mb.bound_to("head"):
        # Chunky braided low bun at the back of her head.
        mb.sphere(_at(ctx, 0.0, 0.228, -0.005), (0.112 * s, 0.104 * s, 0.102 * s), 8 if hq else 5, 5 if hq else 3, "hair_black", smooth=hq)
        if hq:
            bun_rings = [
                ([(-0.095, 0.195, -0.02, 0.018), (-0.058, 0.295, 0.055, 0.032), (0.045, 0.305, 0.050, 0.032), (0.095, 0.205, -0.025, 0.018)], 1, 1),
                ([(0.095, 0.205, 0.03, 0.018), (0.050, 0.308, -0.055, 0.032), (-0.055, 0.295, -0.060, 0.032), (-0.095, 0.198, 0.02, 0.016)], 0, -1),
            ]
            for run, lit, side in bun_rings:
                sc._vane_lock(ctx, run, 4, 0.024, lit, side, 1.25, tones)


def _zara_crown(ctx):
    """Riveted brass headband circlet hugging her hairline with 5 slender upright tuning-rod spires,
    cyan gem studs on the band, and glowing pale-cyan orb tips."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Riveted brass circlet wrapped tightly round the upper forehead/crown.
        m = 16 if hq else 10
        band = []
        for k in range(m + 1):
            a = 2 * math.pi * k / m
            r_x, r_y = 0.206, 0.204
            band.append(_at(ctx, r_x * math.sin(a), -r_y * math.cos(a) + 0.004, 0.118 + 0.018 * (1 - math.cos(a))))
        mb.path(band, [0.024 * s] * (m + 1), 4, "brass")
        # 5 slender upright tuning-rod spires across the front half (in both HQ and LQ!).
        spires = ((-0.74, 0.215, 0.0), (-0.36, 0.268, 0.0), (0.0, 0.312, 0.0), (0.36, 0.268, 0.0), (0.74, 0.215, 0.0))
        for ang, tall, _ in spires:
            sx = 0.208 * math.sin(ang)
            sy = -0.206 * math.cos(ang) + 0.004
            sz = 0.118 + 0.018 * (1 - math.cos(ang))
            # Base cyan gem stud mounted on the brass band.
            mb.sphere(_at(ctx, sx * 1.06, sy * 1.06, sz), (0.020 * s, 0.020 * s, 0.022 * s), 6 if hq else 4, 3 if hq else 2, "liftstone", smooth=hq)
            # Slender brass tuning rod fanning gently outward from the brow.
            tip_x = sx * 1.18
            tip_y = sy * 1.06 + 0.025
            tip_z = sz + tall
            mb.tube(_at(ctx, sx, sy, sz + 0.010), _at(ctx, tip_x, tip_y, tip_z), 0.0115 * s, 0.008 * s, 5 if hq else 3, "gold_dark")
            # Glowing cyan crystal orb tip matching the portrait.
            mb.sphere(_at(ctx, tip_x, tip_y, tip_z + 0.012), 0.026 * s, 6 if hq else 4, 3 if hq else 2, "liftstone", smooth=hq)
            if hq:
                mb.sphere(_at(ctx, tip_x, tip_y - 0.008, tip_z + 0.018), 0.012 * s, 5, 2, "wind", smooth=False)


def _zara_chimes(ctx):
    """Hanging wind-chime necklace across Zara's olive poncho: rope cord pinned by leather/iron tabs with
    graduated cylindrical brass chime tubes and a small scrap charm."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        pts = [
            Vector((-0.245, -0.095, 1.320)) * s,
            Vector((-0.185, -0.205, 1.258)) * s,
            Vector((-0.105, -0.256, 1.215)) * s,
            Vector((0.0, -0.270, 1.202)) * s,
            Vector((0.105, -0.256, 1.215)) * s,
            Vector((0.185, -0.205, 1.258)) * s,
            Vector((0.245, -0.095, 1.320)) * s,
        ]
        mb.path(pts if hq else pts[::2], [0.009 * s] * (7 if hq else 4), 4 if hq else 3, "rope")
        # Shoulder leather tabs holding the cord.
        for sign in (1, -1):
            mb.box(Vector((sign * 0.195, -0.190, 1.265)) * s, (0.032 * s, 0.018 * s, 0.056 * s), "leather")
        # Dangling cylindrical brass wind-chime tubes (graduated longest in center).
        tubes = (
            ((-0.175, -0.222, 1.245, 0.088), (-0.125, -0.252, 1.220, 0.108), (-0.064, -0.268, 1.206, 0.122), (0.0, -0.274, 1.200, 0.132), (0.064, -0.268, 1.206, 0.122), (0.125, -0.252, 1.220, 0.108), (0.175, -0.222, 1.245, 0.088))
            if hq
            else ((-0.150, -0.238, 1.232, 0.095), (-0.075, -0.266, 1.208, 0.118), (0.0, -0.274, 1.200, 0.130), (0.075, -0.266, 1.208, 0.118), (0.150, -0.238, 1.232, 0.095))
        )
        for tx, ty, tz, length in tubes:
            mb.tube(Vector((tx, ty, tz)) * s, Vector((tx, ty - 0.008, tz - length)) * s, 0.0125 * s, 0.0115 * s, 6 if hq else 4, "brass")
        if hq:
            # Tiny iron scrap charm between left tubes (straight from the portrait!).
            mb.box(Vector((-0.094, -0.262, 1.158)) * s, (0.022 * s, 0.010 * s, 0.036 * s), "iron_light")


def feat_zara_chime(ctx):
    """Zara of the Rust-Chime, from her portrait: a brass tuning-rod crown tipped with pale cyan orbs, cornrow braids
    and a low braided bun, luminous pale cyan eyes, a draped weathered olive cowl and ragged scrap poncho hung with
    brass wind-chime tubes, and a ragged wrap skirt over brown trousers."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    olive, brown = "faction_a", "cloth_brown"
    mb.plain = set(mb.plain) | {olive, "cloth_green", brown, "leather", "leather_dark", "hair_black", "cloth_black", "skin_dark"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Fitted warm brown tunic underneath the olive poncho.
    chest = [(0.228, 0.162, 1.04), (0.252, 0.178, 1.15), (0.270, 0.174, 1.262), (0.212, 0.138, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], brown)
    sc._armada_shell(ctx, "spine", [(0.220, 0.158, 0.90), (0.228, 0.162, 1.10)], brown)
    # Bare warm throat V inside the draped olive cowl.
    cs._laid(ctx, "chest", upper, [(1.383, -34, 34), (1.335, -22, 22), (1.280, -4, 4)] if hq else [(1.383, -34, 34), (1.280, -6, 6)], 5 if hq else 3, "skin_dark", 0.011 + (0.0 if hq else 0.006))

    # Draped olive cowl scarf around her neck/shoulders (sits cleanly over the poncho top seam).
    with mb.bound_to("chest"):
        cowl = [(0.242, 1.292), (0.252, 1.325), (0.222, 1.352), (0.168, 1.368), (0.136, 1.394), (0.118, 1.398)] if hq else [(0.246, 1.295), (0.205, 1.358), (0.132, 1.396)]
        with mb.xf(Matrix.Diagonal((1.06, 0.88, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in cowl], 12 if hq else 7, lambda i, _j: "cloth_green" if i == 1 else olive, smooth=hq)

    # Ragged weathered olive scrap-poncho draping over shoulders & chest (leaves bare forearms clear).
    tears = (0.0, 0.055, -0.025, 0.04, -0.03, 0.06, 0.015, -0.02)
    poncho = [
        (0.185, 0.158, 0.164, 1.352, "chest", 0, 0.0),
        (0.320, 0.224, 0.228, 1.280, "chest", 0, 0.006),
        (0.378, 0.248, 0.262, 1.155, sc._mantle_bone, 0, 0.012),
        (0.398, 0.256, 0.272, 1.075, sc._mantle_bone, 0, 0.015),
    ]
    n_p = 14 if hq else 8
    sc._cloth_sheet(ctx, poncho if hq else [poncho[0], poncho[1], poncho[3]], [k / (n_p - 1) for k in range(n_p)], 0.015, lambda _i, _j, side: brown if side == "in" else olive)
    _hem_tears(ctx, n_p, tears)

    # Wide leather waist sash/belt + brass buckle.
    sc._crew_belt(ctx, 0.244, 0.186, 0.186, 0.885, 0.960, "leather")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.196 if hq else -0.208, 0.922)) * s, (0.072 * s, 0.024 * s, 0.062 * s), "brass")
        if hq:
            mb.box(Vector((0.0, -0.202, 0.922)) * s, (0.040 * s, 0.024 * s, 0.034 * s), "leather_dark")

    # Ragged Nomad wrap skirt over brown trousers (closed inner layer prevents leg clipping in Hit/Attack/Walk).
    _inner_robe(ctx, [(0.272, 0.218, 0.44, True), (0.228, 0.168, 0.91, False)], 9 if hq else 6, brown)
    skirt = [
        (0.240, 0.178, 0.178, 0.915, "hips", 12, 0.0),
        (0.286, 0.224, 0.230, 0.680, "hips", 18, 0.008),
        (0.326, 0.264, 0.274, 0.430, _stride_bone, 22, 0.013),
    ]
    n_s = 12 if hq else 7
    sc._cloth_sheet(ctx, skirt if hq else [skirt[0], skirt[2]], [k / (n_s - 1) for k in range(n_s)], 0.015, lambda _i, _j, side: brown if side == "in" else olive)
    _hem_tears(ctx, n_s, tears[2:] + tears[:2])

    # Slim brass/leather wrist bangles & wrapped nomad boots.
    for side in ("L", "R"):
        sc._crew_cuff(
            ctx,
            f"lower_arm.{side}",
            [(0.062, 0.135), (0.080, 0.145), (0.080, 0.172), (0.064, 0.180)],
            "brass" if hq else "brass",
            lq=(0.135, 0.180, 0.088, 0.088),
        )
        sc._crew_cuff(
            ctx,
            f"shin.{side}",
            [(0.088, -0.02), (0.098, 0.01), (0.096, 0.08), (0.084, 0.22)],
            (lambda i, _j: ("leather", "leather_dark", "leather_dark")[i]) if hq else "leather_dark",
            lq=(-0.02, 0.22, 0.112, 0.102),
        )

    _zara_chimes(ctx)
    _zara_head(ctx)
    _zara_hair(ctx)
    _zara_crown(ctx)


def _barnaby_head(ctx):
    """Barnaby's weathered grinning face: sculpted bushy brown beard, swept moustache, toothy grin, fierce steel-grey
    eyes, nose scar, visible ears and shaggy nape hair."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Flush steel-grey eyes with heavy furrowed brows in LQ (no protruding blocks).
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.017, -0.155), (0.077, 0.034, 0.017, -0.186), (0.074, 0.019, 0.014, -0.1885), (0.074, 0.009, 0.009, -0.1905))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "steel" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.192, 0.072), _at(ctx, sign * 0.128, -0.164, 0.092), 0.016 * s, sides=3, color="hair_brown")
            sc._crew_nose(ctx)
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.007 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.032), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "steel", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.032), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.037), (0.0045 * s, 0.003 * s, 0.0045 * s), 5, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.022, -0.198, 0.074), _at(ctx, sign * 0.130, -0.166, 0.094), 0.016 * s, 0.011 * s, sides=4, color="hair_brown")
            # Subtle diagonal scar across the bridge of his nose.
            mb.tube(_at(ctx, -0.028, -0.214, 0.012), _at(ctx, 0.024, -0.216, -0.004), 0.0045 * s, 0.003 * s, sides=3, color="leather")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Sculpted bushy brown beard hugging cheeks and chin (not a square brick).
        beard = [
            (0.0, -0.118, -0.238, 0.135, 0.098, 0.088),
            (0.0, -0.138, -0.155, 0.166, 0.102, 0.092),
        ]
        for bx, by, bz, rx, ry, rz in (beard if hq else beard[:1]):
            mb.sphere(_at(ctx, bx, by, bz), (rx * s, ry * s, rz * s), 9 if hq else 6, 5 if hq else 3, "hair_brown", smooth=hq)
        if hq:
            # Side beard/jaw curls framing cheeks smoothly.
            for sign in (1, -1):
                run = [(sign * 0.168, -0.068, -0.025, 0.028), (sign * 0.162, -0.128, -0.105, 0.042), (sign * 0.108, -0.172, -0.195, 0.046), (sign * 0.022, -0.188, -0.245, 0.036)]
                sc._vane_lock(ctx, run, 4, 0.034, int(sign > 0), sign, 1.25, ("hair_brown", "wood_mid", "wood_dark"))
        else:
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.145, -0.085, -0.045), _at(ctx, sign * 0.115, -0.145, -0.175), 0.048 * s, 0.056 * s, sides=4, color="hair_brown")
        # Big boisterous toothy grin beneath a full swept moustache.
        mb.box(_at(ctx, 0.0, -0.198 if hq else -0.192, -0.112), (0.116 * s, 0.026 * s, 0.048 * s), "eye_dark")
        mb.box(_at(ctx, 0.0, -0.204 if hq else -0.198, -0.108), (0.098 * s, 0.022 * s, 0.028 * s), "enamel")
        for sign in (1, -1):
            m_pts = [
                _at(ctx, 0.0, -0.214 if hq else -0.206, -0.056),
                _at(ctx, sign * 0.058, -0.210 if hq else -0.202, -0.062),
                _at(ctx, sign * 0.118, -0.182 if hq else -0.176, -0.094),
                _at(ctx, sign * 0.148, -0.160 if hq else -0.156, -0.068),
            ]
            mb.path(m_pts if hq else m_pts[:3], [0.024 * s, 0.028 * s, 0.022 * s, 0.010 * s][:len(m_pts if hq else m_pts[:3])], 5 if hq else 4, "hair_brown", smooth=hq)
    # Full dark brown scalp & shaggy nape hair peeking beneath his tricorne.
    half = [(0, 0.155), (45, 0.125), (84, 0.045), (120, -0.085), (180, -0.145)] if hq else [(0, 0.152), (65, 0.075), (125, -0.095), (180, -0.145)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.010 if hq else 0.014, "hair_brown")
    if hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                run = [(sign * 0.168, 0.065, -0.015, 0.028), (sign * 0.215, 0.115, -0.085, 0.032), (sign * 0.225, 0.155, -0.155, 0.016)]
                sc._vane_lock(ctx, run, 4, 0.022, 0, sign, 1.2, ("hair_brown", "wood_mid", "wood_dark"))
            sc._vane_lock(ctx, [(0.0, 0.185, -0.025, 0.055), (0.0, 0.225, -0.115, 0.062), (0.0, 0.245, -0.195, 0.035)], 4, 0.024, 1, 1, 1.2, ("hair_brown", "wood_mid", "wood_dark"))


def _barnaby_hat(ctx):
    """Weathered leather whaler tricorne with twin huge curved ivory tusks clamped to the front upturned brim flaps."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Rounded low leather crown + upturned 3-lobed tricorne brim (head-relative!).
        crown = [(0.228, 0.115), (0.218, 0.195), (0.186, 0.258), (0.095, 0.292), (0.0, 0.296)] if hq else [(0.230, 0.115), (0.205, 0.240), (0.0, 0.292)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.05, 1.02, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in crown], 12 if hq else 7, "leather_dark", smooth=hq)
        m = 18 if hq else 9
        rings = []
        for k in range(m):
            a = 2 * math.pi * k / m
            # Tricorne 3-corner flare: wide left/right rear wings + crisp front point.
            lobe = 1.0 + 0.28 * math.cos(3 * a - math.pi)
            r_in, r_out = 0.212, 0.345 * lobe
            lift = 0.135 * max(0.0, math.cos(3 * a - math.pi)) + 0.055 * (1.0 - max(0.0, -math.cos(a)))
            p_in = _at(ctx, r_in * math.sin(a), -r_in * math.cos(a), 0.118)
            p_out = _at(ctx, r_out * math.sin(a), -r_out * math.cos(a), 0.145 + lift)
            p_top = p_out + Vector((0, 0, 0.018 * s))
            p_in_t = p_in + Vector((0, 0, 0.022 * s))
            rings.append([p_in, p_out, p_top, p_in_t])
        rings.append(rings[0])
        mb.loft(rings, lambda _i, j: "leather" if j in (1, 2) else "leather_dark", caps=(False, False), smooth=hq)
        # Twin huge curved ivory tusks sweeping up & out from the front brim flaps, clamped by iron brackets.
        for sign in (1, -1):
            tusk = [
                _at(ctx, sign * 0.105, -0.275, 0.195),
                _at(ctx, sign * 0.195, -0.292, 0.258),
                _at(ctx, sign * 0.245, -0.258, 0.352),
                _at(ctx, sign * 0.228, -0.220, 0.445),
            ]
            rads = [0.044 * s, 0.036 * s, 0.020 * s, 0.005 * s]
            mb.path(tusk if hq else [tusk[0], tusk[1], tusk[3]], rads if hq else [rads[0], rads[1], rads[3]], 8 if hq else 5, "enamel", smooth=hq)
            # Riveted iron clamp strap binding each tusk to the front leather flap.
            c_at = _at(ctx, sign * 0.165, -0.288, 0.238)
            c_dir = (tusk[2] - tusk[0]).normalized()
            with mb.xf(sc._scrap_facing(ctx, c_at, c_dir)):
                mb.lathe([(0.040, -0.024), (0.050, -0.024), (0.050, 0.024), (0.040, 0.024)], 8 if hq else 5, "iron_light", smooth=False)


def _barnaby_pauldron(ctx):
    """Heavy asymmetric riveted brown leather pauldron on Barnaby's right shoulder bristling with curved ivory bone spikes."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    rows = [(0.165, 0.135, 1.405, 1.320), (0.285, 0.172, 1.422, 1.280), (0.415, 0.188, 1.398, 1.225), (0.485, 0.178, 1.345, 1.180)]
    rows = rows if hq else [rows[0], rows[2], rows[3]]
    rings = []
    for x, deep, top, low in rows:
        arch = [(-deep - 0.024, low), (-deep, low + (top - low) * 0.66), (0.0, top), (deep, low + (top - low) * 0.66), (deep + 0.024, low)]
        rings.append([Vector((-x, y, z)) * s for y, z in arch] + [Vector((-x, y * 0.86, z - 0.024)) * s for y, z in (arch[4], arch[2], arch[0])])
    arm_rings = 2 if hq else 1
    _closed_solid(ctx, ["chest"] * (len(rows) - arm_rings) + ["upper_arm.R"] * arm_rings, rings, lambda i, j: "leather_dark" if (hq and i == len(rows) - 2) or j in (0, 4, 7) else "leather")
    with mb.bound_to("upper_arm.R"):
        # Curved ivory bone/tooth spikes sweeping up & outward off his right pauldron.
        spikes = (
            ((-0.30, -0.02, 1.41, -0.34, -0.04, 1.56, 0.026), (-0.42, -0.08, 1.34, -0.52, -0.14, 1.47, 0.022), (-0.40, 0.08, 1.35, -0.50, 0.14, 1.48, 0.022))
            if hq
            else ((-0.31, -0.02, 1.41, -0.36, -0.04, 1.56, 0.028), (-0.42, -0.06, 1.34, -0.52, -0.12, 1.47, 0.024))
        )
        for x0, y0, z0, x1, y1, z1, r0 in spikes:
            mb.tube(Vector((x0, y0, z0)) * s, Vector((x1, y1, z1)) * s, r0 * s, 0.005 * s, 6 if hq else 4, "enamel", smooth=hq)
        if hq:
            for ry in (-0.11, 0.0, 0.11):
                mb.sphere(Vector((-0.445, ry, 1.285)) * s, 0.012 * s, 4, 2, "iron_light", smooth=False)


def feat_barnaby_tusk(ctx):
    """Barnaby 'Bone-Hook' Tusk, from his portrait: tusk-trimmed leather tricorne with iron clamps, bushy beard and
    toothy grin, asymmetric spiked leather pauldron, open weathered coat with brass buttons over a linen shirt, and a
    thick coiled rope baldric."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"leather", "leather_dark", "faction_b", "faction_c", "canvas_dark", "cloth_brown", "hair_brown", "wood_dark", "wood_mid", "skin_mid", "enamel", "parchment"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Heavy weathered whaler coat shell.
    chest = [(0.282, 0.205, 1.04), (0.318, 0.224, 1.15), (0.346, 0.220, 1.262), (0.272, 0.172, 1.335), (0.130, 0.116, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "leather_dark")
    lower = sc._armada_shell(ctx, "spine", [(0.268, 0.200, 0.90), (0.282, 0.205, 1.10)], "leather_dark")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Rumpled cream/khaki open-collar shirt inside the open coat + bare throat V.
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731
    cs._laid(ctx, bone, on, [(1.33, -34, 34), (1.16, -28, 28), (0.94, -24, 24)] if hq else [(1.33, -36, 36), (0.94, -26, 26)], 3, "canvas_dark", 0.015 + up)
    cs._laid(ctx, "chest", upper, [(1.383, -28, 28), (1.28, -14, 14), (1.21, -4, 4)] if hq else [(1.383, -28, 28), (1.22, -6, 6)], 3, "skin_mid", 0.020 + up)
    # Brass coat buttons down both lapels.
    for sign in (1, -1):
        for z in ((1.22, 1.12, 1.02) if hq else (1.18, 1.04)):
            at, out = on(sign * 34, z, 0.018 + up)
            with mb.bound_to(bone(z)), mb.xf(sc._scrap_facing(ctx, at * s, out)):
                mb.lathe([(0.018, -0.006), (0.012, 0.010)], 5 if hq else 4, "brass", smooth=False)

    # Thick coiled rope baldric slung diagonally from his right shoulder (-X) to his left hip (+X).
    run = [(-44, 1.33), (-24, 1.24), (-4, 1.14), (16, 1.04), (36, 0.94)] if hq else [(-44, 1.33), (-6, 1.14), (36, 0.94)]
    pts = [on(az, z, 0.036 + up)[0] * s for az, z in run]
    with mb.bound_to("chest"):
        mb.path(pts, [0.034 * s] * len(pts), 7 if hq else 5, "rope", smooth=hq)
        if hq:
            # Companion brown leather strap alongside the rope baldric.
            lpts = [(on(az - 10, z, 0.022)[0] * s, on(az - 10, z, 0.0)[1]) for az, z in run]
            sc._armada_strap(ctx, lpts, 0.022, 0.010, "leather", "leather_dark", 0.004)

    # Wide leather & rope waist belt + brass buckle + ragged open-front coat tails.
    sc._crew_belt(ctx, 0.296, 0.238, 0.238, 0.892, 0.958, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.246 if hq else -0.260, 0.925)) * s, (0.092 * s, 0.028 * s, 0.072 * s), "brass")
        if hq:
            mb.box(Vector((0.0, -0.252, 0.925)) * s, (0.050 * s, 0.024 * s, 0.040 * s), "leather_dark")
    tails = [
        (0.278, 0.214, 0.214, 0.915, "hips", 18, 0.0),
        (0.320, 0.254, 0.260, 0.640, _stride_bone, 24, 0.008),
        (0.336, 0.272, 0.280, 0.440, _stride_bone, 28, 0.012),
    ]
    n_t = 11 if hq else 7
    sc._cloth_sheet(ctx, tails if hq else [tails[0], tails[2]], [k / (n_t - 1) for k in range(n_t)], 0.018, lambda _i, _j, side: "faction_c" if side == "in" else "leather_dark")
    _hem_tears(ctx, n_t, (0.0, 0.05, -0.02, 0.04, -0.025, 0.06))

    # Rolled-up dark leather sleeve cuffs & cuffed sea boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.088, -0.02), (0.106, 0.0), (0.106, 0.065), (0.084, 0.08)], "leather", lq=(-0.02, 0.075, 0.114, 0.106))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.108, 0.04), (0.114, 0.09), (0.100, 0.27)], "leather_dark", lq=(0.04, 0.27, 0.130, 0.116))

    _barnaby_pauldron(ctx)
    _barnaby_head(ctx)
    _barnaby_hat(ctx)


def _pip_gear(ctx, y, z, r):
    """The big clockwork gear on Pip's back: a toothed ring on four spokes, upright behind his shoulders."""
    mb, hq = ctx.mb, ctx.hq
    n, teeth = (14, 12) if hq else (9, 8)
    with mb.bound_to("chest"), mb.xf(Matrix.Translation(Vector((0, y, z)) * ctx.s) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(ctx.s, 4)):
        section = ((0.86, -0.02), (0.86, 0.02), (0.66, 0.02), (0.66, -0.02))
        mb.loft([[(r * u * math.cos(a), r * u * math.sin(a), h) for u, h in section] for a in (2 * math.pi * k / n for k in range(n + 1))], lambda _i, j: "gold_dark" if j == 2 else "brass")
        for k in range(teeth):
            a = 2 * math.pi * (k + 0.5) / teeth
            c, d = math.cos(a), math.sin(a)
            mb.tube((r * 0.83 * c, r * 0.83 * d, 0), (r * c, r * d, 0), 0.036 if hq else 0.044, 0.024 if hq else 0.03, sides=4 if hq else 3, color="brass")
        for k in range(4 if hq else 2):
            a = math.pi * (k / 2 + 0.25)
            mb.tube((r * (0.1 if hq else -0.72) * math.cos(a), r * (0.1 if hq else -0.72) * math.sin(a), 0), (r * 0.72 * math.cos(a), r * 0.72 * math.sin(a), 0), 0.03, 0.022, sides=4 if hq else 3, color="gold_dark")
        mb.lathe([(0.075, -0.034), (0.075, 0.05)], 8 if hq else 6, "brass", smooth=False)
        if hq:
            mb.lathe([(0.04, -0.056), (0.04, -0.03)], 5, "leather_dark", smooth=False)


def feat_pip_knuckle(ctx):
    """Pip Knuckle, the boy tinkerer, from his portrait: a stitched leather aviator cap with round ear cups and hanging
    straps, brass goggles with glowing lift-stone lenses pushed up on it, a shaggy blond fringe, freckles and a wide smile.
    A cream shirt, a brown neckerchief and a leather waistcoat, and a clockwork pack on his back: a great brass gear, a
    brass box and a coiled spring standing up at his right shoulder."""
    import story_characters as sc
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    mb.plain = {"canvas", "canvas_dark", "leather", "leather_dark", "wood_mid", "hair_blond", "parchment", "wood_deck", "cloth_brown", "rock_dark"}

    def p(az, z, lift, half=0.0):
        return sc._groom_side(ctx, az, z, lift, half)

    # ---- the cap, its seams and its edge.
    half = [(0, 0.15), (24, 0.146), (44, 0.12), (60, 0.066), (70, -0.02), (80, -0.09), (112, -0.105), (146, -0.1), (180, -0.1)] if hq else [(0, 0.146), (34, 0.132), (62, 0.05), (88, -0.09), (150, -0.1)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, u: (0.03 if hq else 0.044) + 0.012 * u, "leather")
    with mb.bound_to("head"):
        if hq:
            seam = [sc._groom_over(ctx, 0.0, t, 0.042 if 30 < t < 170 else 0.036)[:3] for t in (48, 74, 100, 126, 152, 178, 200)]
            sc._cr_band(ctx, [_at(ctx, *v) for v in seam], [0.009] * len(seam), 0.005, "leather_dark", flat=True)
            for sign in (1, -1):
                seam = [sc._groom_over(ctx, sign * x, t, 0.0385)[:3] for x, t in ((0.1, 56), (0.118, 88), (0.112, 122), (0.09, 156))]
                sc._cr_band(ctx, [_at(ctx, *v) for v in seam], [0.008] * len(seam), 0.005, "leather_dark", flat=True)
            edge = [p(a, z + 0.006, 0.0315)[:3] for a, z in sc._groom_mirror(half) if abs(a) < 75]
            edge = [_at(ctx, *v) for v in edge]
            sc._cr_band(ctx, edge, [0.011] * len(edge), 0.006, "leather_dark", flat=True)
        for sign in (1, -1):
            # A round ear cup, and the flap strap hanging from it with a brass buckle.
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * (0.212 if hq else 0.232), 0.004, -0.012), Vector((sign, -0.12, 0)))):
                mb.lathe([(0.07, -0.02), (0.074, 0.012), (0.054, 0.032)] if hq else [(0.074, -0.02), (0.064, 0.026)], 9 if hq else 5, lambda i, _j: "leather" if i != 1 else "leather_dark", smooth=False)
            flap = [(sign * 0.212, -0.035, -0.05), (sign * 0.21, -0.062, -0.12), (sign * 0.202, -0.085, -0.18), (sign * 0.2, -0.094, -0.235)]
            flap = flap if hq else [flap[0], flap[3]]
            sc._cr_band(ctx, [_at(ctx, *v) for v in flap], [0.036, 0.03, 0.02, 0.018] if hq else [0.038, 0.024], 0.009, "leather", lambda v: Vector((v.x * 0.5, 0.05 * s, v.z)), flat=True)
            mb.box(tuple(_at(ctx, sign * 0.203, -0.09, -0.205)), (0.05 * s, 0.03 * s, 0.03 * s), "brass")
    sc._crew_goggles(ctx, (0.068, -0.142, 0.2), (0.18, -1, 0.4), 0.05, "liftstone", "leather_dark", ((34, 0.176, 0.046), (62, 0.14, 0.044), (95, 0.1, 0.042), (135, 0.07, 0.042), (180, 0.055, 0.042)) if hq else ((34, 0.176, 0.062), (90, 0.1, 0.082), (180, 0.055, 0.082)))

    # ---- shaggy blond hair poking out all round.
    tones = ("hair_blond", "parchment", "wood_deck")
    tufts = [  # Azimuth at the cap's edge and at the tip, height of the edge and tip, half-width, streak, in LQ too.
        (-50, -58, 0.12, 0.0, 0.026, 0, True), (-36, -47, 0.14, 0.05, 0.028, 1, True), (-20, -30, 0.155, 0.088, 0.03, 0, True), (-5, -15, 0.16, 0.1, 0.03, 1, hq),
        (11, 2, 0.16, 0.096, 0.03, 0, True), (27, 22, 0.145, 0.09, 0.03, 0, hq), (43, 45, 0.13, 0.04, 0.028, 1, True), (54, 61, 0.11, -0.01, 0.024, 0, hq),
        (116, 112, -0.09, -0.16, 0.04, 0, hq), (150, 154, -0.085, -0.17, 0.046, 1, True), (-174, -180, -0.085, -0.175, 0.046, 0, hq), (-144, -150, -0.085, -0.165, 0.044, 1, hq), (-114, -108, -0.09, -0.155, 0.038, 0, hq)]
    with sc._vane_tones(ctx, *tones), mb.bound_to("head"):
        for a, b, top, tip, wide, streak, low_too in tufts:
            if low_too:
                run = [p(a, top, 0.004, wide * 0.8), p(a + (b - a) * 0.4, top + (tip - top) * 0.45, 0.024, wide), p(b, tip + 0.012, 0.026, wide * 0.55), p(b + (b - a) * 0.3, tip, 0.032, 0.003)]
                sc._vane_lock(ctx, run, 4 if hq else 3, 0.014, streak, 1 if b > a else -1, 1.15, tones)

    # ---- the face.
    sc._crew_grin(ctx, ((0.078, -0.066, -0.074), (0.046, -0.084, -0.114), (0.0, -0.09, -0.132)), ((0.066, -0.0715, -0.079), (0.044, -0.0855, -0.104), (0.0, -0.091, -0.116)) if hq else ((0.062, -0.07, -0.079), (0.034, -0.087, -0.106)))
    sc._vane_eyes(ctx, brow=((0.028, -0.193, 0.088), (0.13, -0.166, 0.086), 0.014))
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
    if hq:
        sc._crew_smudge(ctx, -0.112, -0.035, 0.028, 0.017, "rock_dark", 0.5)
        for x, z in ((0.05, -0.014), (0.072, -0.026), (0.092, -0.012), (0.056, -0.038), (-0.048, -0.014), (-0.068, -0.03), (-0.05, -0.04)):
            sc._crew_dot(ctx, x, z, 0.0052, "skin_mid")
        with mb.bound_to("head"):
            for sign in (1, -1):
                mb.path([sc._on_skull(ctx, sign * x, z, 0.001) for x, z in ((0.066, -0.042), (0.09, -0.062), (0.093, -0.09))], [0.001 * s, 0.0032 * s, 0.001 * s], 3, "skin_mid")

    # ---- the waistcoat, buttoned below a V, with the pack's straps over it.
    vest = sc._crew_waistcoat(ctx, (("spine", ((0.232, 0.168, 0, 0.93, 9), (0.254, 0.18, 0, 1.105, 5))), ("chest", ((0.252, 0.177, 0, 1.085, 5), (0.3, 0.186, 0, 1.19, 6), (0.314, 0.188, 0, 1.28, 26), (0.208, 0.146, 0, 1.337, 38)))), "leather", "leather_dark")
    for bone, z in (("chest", 1.18), ("chest", 1.12), ("spine", 1.05), ("spine", 0.985)) if hq else (("chest", 1.15),):
        at, out = vest(11, z, 0.0)
        with mb.bound_to(bone), mb.xf(sc._scrap_facing(ctx, at, out)):
            mb.lathe([(0.016, -0.004), (0.011, 0.01)] if hq else [(0.024, -0.004), (0.016, 0.012)], 5 if hq else 4, "brass", smooth=False)
    for sign in (1, -1):
        strap = sc._crew_strap(ctx, vest, sign * 0.165, 0.025, "leather_dark")
        with mb.bound_to("chest"):
            mb.box(tuple((strap[1] if hq else strap[0].lerp(strap[1], 0.6)) + Vector((0, -0.008 * s, 0))), (0.062 * s, 0.026 * s, 0.042 * s), "brass")

    # ---- the collar, and the neckerchief knotted inside it.
    sc._crew_shirt_collar(ctx, "canvas", "canvas_dark")
    with mb.bound_to("chest"):
        m = 10 if hq else 6
        rows = []
        for r, z, dip in ((0.105, 1.39, 0.0), (0.142, 1.35, 0.03), (0.12, 1.31, 0.085)) if hq else ((0.115, 1.385, 0.0), (0.142, 1.345, 0.045), (0.12, 1.31, 0.075)):
            ring = []
            for k in range(m):
                a = 2 * math.pi * k / m
                fore = max(0.0, math.cos(a)) ** 3
                ring.append(Vector((r * math.sin(a), -(r + 0.05 * fore * (dip > 0)) * math.cos(a), z - dip * fore)) * s)
            rows.append(ring)
        mb.loft(rows, "wood_mid")

    # ---- sleeves rolled over bare forearms.
    for side in ("L", "R"):
        rows = ((0.066, 0.2), (0.081, 0.21), (0.077, 0.288)) if hq else ((0.086, 0.2), (0.086, 0.286))
        sc._scrap_cloth(ctx, f"upper_arm.{side}", rows, "canvas", sides=8 if hq else 5)
        if hq:
            with mb.bound_to(f"upper_arm.{side}"):
                mb.sphere(ctx.joints[f"upper_arm.{side}"][0], 0.072 * s, 8, 3, "canvas")
            with mb.bound_to(f"lower_arm.{side}"), mb.xf(sc._scrap_along(ctx, f"lower_arm.{side}")):
                mb.lathe([(0.072, 0.15), (0.066, 0.222)], 8, "leather_dark", smooth=False)

    # ---- the clockwork pack.
    _pip_gear(ctx, 0.335, 1.235, 0.44)
    with mb.bound_to("chest"):
        def at(x, y, z):
            return Vector((x, y, z)) * s
        mb.box(at(0, 0.222, 1.2), (0.25 * s, 0.13 * s, 0.27 * s), "brass")
        if hq:
            mb.box(at(0, 0.222, 1.2), (0.262 * s, 0.136 * s, 0.035 * s), "gold_dark")
        # A brass drum at his right shoulder, with the spring standing on it.
        x, y = -0.275, 0.225
        mb.tube(at(-0.06, y, 1.335), at(x - 0.05, y, 1.335), 0.036 * s, sides=8 if hq else 5, color="brass")
        if hq:
            mb.tube(at(x, y, 1.355), at(x, y, 1.385), 0.046 * s, sides=6, color="gold_dark")
            turns, per = 4, 5
            coil = [at(x + 0.036 * math.cos(2 * math.pi * k / per), y + 0.036 * math.sin(2 * math.pi * k / per), 1.39 + 0.15 * k / (turns * per)) for k in range(turns * per + 1)]
            mb.path(coil, [0.0095 * s] * len(coil), 3, "gold")
            mb.tube(at(x, y, 1.38), at(x, y, 1.545), 0.014 * s, sides=4, color="gold_dark")
            mb.tube(at(x, y, 1.54), at(x, y, 1.565), 0.046 * s, 0.036 * s, sides=6, color="brass")
            pipe = [at(0.1, 0.24, 1.3), at(0.17, 0.24, 1.32), at(0.195, 0.24, 1.38), at(0.195, 0.24, 1.44)]
            mb.path(pipe, [0.018 * s] * 4, 4, "rust")
            mb.tube(at(0.195, 0.24, 1.43), at(0.195, 0.24, 1.465), 0.028 * s, sides=6, color="brass")
        else:
            with mb.xf(Matrix.Translation(at(x, y, 1.36))):
                mb.lathe([(r * s, z * s) for r, z in ((0.05, 0.0), (0.026, 0.045), (0.05, 0.075), (0.026, 0.11), (0.05, 0.145), (0.046, 0.195))], 4, "gold", smooth=False)

    # ---- belt pouch, a spanner in it, and the boots.
    with mb.bound_to("hips"):
        x, y = 0.185 * w, -0.125 * g - 0.03
        mb.box(at(x, y, 0.865), (0.095 * s, 0.07 * s, 0.11 * s), "leather")
        if hq:
            mb.box(at(x, y - 0.004, 0.905), (0.105 * s, 0.076 * s, 0.045 * s), "leather_dark")
        if hq:
            mb.box(at(x, y - 0.042, 0.888), (0.022 * s, 0.012 * s, 0.026 * s), "brass")
        if hq:
            mb.box(at(-0.19 * w, y, 0.85), (0.035 * s, 0.02 * s, 0.17 * s), "steel")
            mb.box(at(-0.19 * w - 0.018, y, 0.945), (0.018 * s, 0.022 * s, 0.045 * s), "steel")
            mb.box(at(-0.19 * w + 0.018, y, 0.945), (0.018 * s, 0.022 * s, 0.045 * s), "steel")
            mb.box(at(-0.19 * w, y - 0.012, 0.86), (0.07 * s, 0.018 * s, 0.045 * s), "leather_dark")
    if hq:
        sc._boot_cuffs(ctx, "leather_dark", 1.14)


def _mordo_head(ctx):
    """Mordo's gaunt upper face: sunken glowing green eyes under heavy furrowed brows, and a sculpted riveted iron
    respirator with a front copper grille and twin side filter canisters."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.10)
    sc._shed(ctx, ("head", "neck"), lambda q: hidden(q) or q.y < -0.12 * s)
    # Sculpted iron respirator over nose bridge, cheeks, mouth and chin (zero bare nose poking through).
    if hq:
        rows = [
            (0.014, 0.108, 0.022, 0.010, 0.002, 0.0),
            (-0.018, 0.146, 0.044, 0.028, 0.010, 0.002),
            (-0.068, 0.156, 0.062, 0.042, 0.020, 0.004),
            (-0.125, 0.144, 0.056, 0.036, 0.016, 0.002),
            (-0.175, 0.108, 0.036, 0.022, 0.008, 0.0),
            (-0.208, 0.058, 0.016, 0.010, 0.004, 0.0),
        ]
        _sculpted_mask(ctx, rows, (0.0, 0.34, 0.68, 1.0), lambda i, j: "rust_dark" if i in (1, 2) and j in (2, 3) else "iron_light" if j in (2, 3) else "iron", lift=0.016)
    else:
        rows = [
            (0.014, 0.116, 0.022, 0.004, 0.0),
            (-0.048, 0.156, 0.056, 0.024, 0.0),
            (-0.125, 0.146, 0.050, 0.020, 0.0),
            (-0.204, 0.062, 0.018, 0.006, 0.0),
        ]
        _sculpted_mask(ctx, rows, (0.0, 0.52, 1.0), lambda i, j: "iron_light" if j in (1, 2) else "iron", lift=0.018)

    with mb.bound_to("head"):
        # Visible worn upper face behind respirator & inside hood.
        if not hq:
            # Make sure cheeks/forehead read clearly pale worn skin without lower jaw poking out.
            mb.sphere(_at(ctx, 0, -0.04, 0.035), (0.16 * s, 0.15 * s, 0.15 * s), 6, 4, "skin_light", smooth=False)
        else:
            mb.sphere(_at(ctx, 0, -0.045, 0.038), (0.165 * s, 0.155 * s, 0.152 * s), 9, 5, "skin_light", smooth=True)

        # Heavy furrowed frown brows + sunken dark sockets + glowing green eyes.
        for sign in (1, -1):
            mb.tube(
                _at(ctx, sign * 0.016, -0.214, 0.058),
                _at(ctx, sign * 0.132, -0.172, 0.104),
                (0.021 if hq else 0.024) * s,
                (0.013 if hq else 0.016) * s,
                sides=4 if hq else 3,
                color="hair_black",
            )
            if hq:
                at = _at(ctx, sign * 0.074, _mask_y(0.074, 0.042, 0.004), 0.042)
                turn = [Vector((sign * p.x, p.y, p.z)) for p in _almond(0.052, 0.030, 8, 0.006)][::sign]
                with mb.xf(sc._scrap_facing(ctx, at, (sign * 0.30, -1, 0))):
                    mb.plate([Vector((p.x, p.y, 0.002)) for p in turn], 0.008, "eye_dark")
                    mb.sphere((0, 0, 0.005), (0.042, 0.020, 0.009), 8, 3, "toxic")
                    mb.sphere((-sign * 0.003, 0, 0.010), (0.020, 0.012, 0.006), 6, 2, "enamel")
            else:
                mb.box(_at(ctx, sign * 0.076, -0.194, 0.042), (0.080 * s, 0.022 * s, 0.050 * s), "eye_dark")
                mb.box(_at(ctx, sign * 0.074, -0.201, 0.042), (0.056 * s, 0.022 * s, 0.028 * s), "toxic")

        # Central front round copper/brass grille over the mouth.
        mouth_at = _at(ctx, 0, _mask_y(0.0, -0.122, 0.068), -0.122)
        with mb.xf(sc._scrap_facing(ctx, mouth_at, (0, -1, -0.14))):
            mb.lathe(
                [(0.064, -0.028), (0.066, 0.010), (0.056, 0.024), (0.044, 0.024), (0.042, 0.008)] if hq
                else [(0.066, -0.028), (0.062, 0.016), (0.046, 0.020)],
                10 if hq else 6,
                (lambda i, _j: ("iron", "rust_dark", "brass", "eye_dark")[i]) if hq else (lambda i, _j: ("rust_dark", "brass")[i]),
                smooth=False,
            )
            mb.sphere((0, 0, 0.006), (0.042, 0.042, 0.012), 8 if hq else 5, 2, "eye_dark", smooth=False)
            if hq:
                for gx in (-0.022, 0.0, 0.022):
                    mb.box((gx, 0, 0.018), (0.007, 0.070, 0.008), "brass")

        # Twin round side filter canisters + copper intake pipes curving into the hood.
        for sign in (1, -1):
            filt_at = _at(ctx, sign * 0.122, _mask_y(0.122, -0.095, 0.036), -0.095)
            with mb.xf(sc._scrap_facing(ctx, filt_at, (sign * 0.72, -1.0, -0.12))):
                mb.lathe(
                    [(0.056, -0.034), (0.060, 0.012), (0.052, 0.032), (0.040, 0.034)] if hq
                    else [(0.058, -0.030), (0.054, 0.024)],
                    8 if hq else 5,
                    (lambda i, _j: ("iron", "iron_light", "brass")[i]) if hq else "iron_light",
                    smooth=False,
                )
                mb.sphere((0, 0, 0.026 if hq else 0.020), (0.039, 0.039, 0.010), 7 if hq else 4, 2, "eye_dark", smooth=False)
            if hq:
                hose = [
                    _at(ctx, sign * 0.118, -0.175, -0.038),
                    _at(ctx, sign * 0.178, -0.140, -0.024),
                    _at(ctx, sign * 0.198, -0.060, -0.015),
                ]
                mb.path(hose, [0.016 * s, 0.015 * s, 0.014 * s], 5, "gold_dark")
                for rx, rz in ((0.034, -0.012), (0.058, -0.056), (0.026, -0.046)):
                    q = _at(ctx, sign * rx, _mask_y(rx, rz, 0.054), rz)
                    mb.tube(q, q + Vector((sign * 0.25, -1.0, 0.0)) * 0.012 * s, 0.009 * s, 0.005 * s, sides=3, color="iron_light")


def _mordo_hood(ctx):
    """Deep black alchemist hood with dull-green ragged edge and a drooping pointed tail behind the crown."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cowl = [
        (0.228, 0.232, 0.262, 1.78, "head", 40, 0.0),
        (0.252, 0.244, 0.282, 1.63, "head", 42, 0.004),
        (0.246, 0.236, 0.272, 1.47, "head", 42, 0.006),
        (0.242, 0.224, 0.244, 1.372, "chest", 32, 0.006),
        (0.312, 0.236, 0.248, 1.29, "chest", 18, 0.008),
    ]
    n = 14 if hq else 8
    us = ([0, 0.035] + [0.035 + 0.93 * k / (n - 3) for k in range(1, n - 3)] + [0.965, 1]) if hq else ([0, 0.06] + [0.06 + 0.88 * k / (n - 3) for k in range(1, n - 3)] + [0.94, 1])
    last = n - 2
    sc._cloth_sheet(
        ctx,
        cowl if hq else [cowl[0], cowl[1], cowl[2], cowl[4]],
        us,
        0.018,
        lambda i, j, side: "cloth_green" if side == "edge" or (side == "out" and j in (0, last)) else "cloth_black",
    )
    with mb.bound_to("head"):
        # Inner dark forehead shadow cap so bare skin/hair never shows at the top corners of the hood.
        mb.sphere(_at(ctx, 0.0, 0.01, 0.145), (0.205 * s, 0.20 * s, 0.125 * s), 8 if hq else 5, 4 if hq else 3, "cloth_black", smooth=hq)
        # Smooth arched hood crown tapering into a drooping pointed tail behind.
        crown = [
            _at(ctx, 0.0, 0.00, 0.175),
            _at(ctx, 0.0, 0.03, 0.258),
            _at(ctx, 0.0, 0.14, 0.305),
            _at(ctx, 0.02, 0.28, 0.278),
            _at(ctx, 0.04, 0.39, 0.195),
            _at(ctx, 0.05, 0.44, 0.112),
        ]
        radii = [0.212 * s, 0.188 * s, 0.148 * s, 0.102 * s, 0.052 * s, 0.015 * s]
        mb.path(crown if hq else [crown[0], crown[2], crown[3], crown[5]], radii if hq else [radii[0], radii[2], radii[3], radii[5]], 10 if hq else 6, "cloth_black", smooth=hq)
        # Forward peak overhang lip casting shadow over brow.
        peak = [
            _at(ctx, -0.175, -0.195, 0.132),
            _at(ctx, -0.095, -0.242, 0.205),
            _at(ctx, 0.0, -0.262, 0.232),
            _at(ctx, 0.095, -0.242, 0.205),
            _at(ctx, 0.175, -0.195, 0.132),
        ]
        mb.path(peak if hq else peak[::2], [0.018 * s] * (5 if hq else 3), 4 if hq else 3, "cloth_green")
        # Inner dark throat folds so the chest-to-head transition stays sealed.
        mb.lathe([(r * s, z * s) for r, z in ((0.24, 1.32), (0.19, 1.38), (0.12, 1.43))], 8 if hq else 5, "cloth_black", smooth=False)


def _mordo_vat(ctx):
    """Big round glass flask of glowing green liquid strapped to Mordo's back, offset over his right shoulder
    (viewer's left) so its bulb, brass neck, valve and curved siphon pipe define his front silhouette."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    fx, fy, fz = -0.21, 0.305, 1.18
    with mb.bound_to("chest"):
        place = Matrix.Translation(Vector((fx, fy, fz)) * s) @ Matrix.Rotation(math.radians(-6), 4, "Y") @ Matrix.Scale(s, 4)
        with mb.xf(place):
            # Lower riveted brass cradle ring + glowing green liquid belly.
            mb.lathe(
                [(0.06, -0.03), (0.145, -0.02), (0.178, 0.035), (0.190, 0.088), (0.170, 0.095)] if hq
                else [(0.06, -0.02), (0.155, -0.01), (0.192, 0.092)],
                12 if hq else 7,
                lambda i, _j: "gold_dark" if i == 0 else "brass",
                smooth=False,
            )
            # Round glowing green acid liquid (lower ~55% of bulb).
            mb.lathe(
                [(0.168, 0.082), (0.198, 0.145), (0.204, 0.215), (0.190, 0.268), (0.168, 0.272)] if hq
                else [(0.172, 0.082), (0.205, 0.205), (0.184, 0.270)],
                12 if hq else 7,
                "toxic",
                smooth=hq,
            )
            # Upper glass shoulder dome & tapered neck (above the liquid meniscus).
            mb.lathe(
                [(0.186, 0.268), (0.160, 0.328), (0.104, 0.378), (0.064, 0.408), (0.064, 0.448)] if hq
                else [(0.184, 0.268), (0.132, 0.352), (0.066, 0.415), (0.066, 0.448)],
                12 if hq else 7,
                "glass",
                smooth=hq,
            )
            # Brass collar, neck pipe & top stopcock valve wheel.
            mb.lathe(
                [(0.082, 0.436), (0.086, 0.464), (0.044, 0.474), (0.044, 0.525), (0.056, 0.532), (0.056, 0.556), (0.018, 0.562)] if hq
                else [(0.086, 0.436), (0.086, 0.468), (0.048, 0.478), (0.054, 0.555)],
                8 if hq else 6,
                lambda i, _j: "gold_dark" if i in (0, 4) else "brass",
                smooth=False,
            )
            if hq:
                # Top valve T-handle + base rivets.
                mb.tube((-0.056, 0, 0.542), (0.056, 0, 0.542), 0.012, sides=4, color="gold_dark")
                for k in range(8):
                    a = 2 * math.pi * k / 8
                    d = Vector((math.cos(a), math.sin(a), 0))
                    mb.tube(d * 0.175 + Vector((0, 0, 0.048)), d * 0.194 + Vector((0, 0, 0.048)), 0.010, 0.006, sides=3, color="gold_dark")
                # Floating meniscus bubbles.
                for bx, by, br in ((-0.05, -0.06, 0.022), (0.06, -0.04, 0.016), (-0.02, 0.06, 0.018)):
                    mb.sphere((bx, by, 0.278), br, 5, 3, "enamel", smooth=True)
            # Curved brass/copper siphon pipe arching out to his right (viewer's left) and back down to the cradle.
            pipe = [
                (0.0, 0.0, 0.515),
                (-0.145, -0.015, 0.525),
                (-0.245, -0.01, 0.425),
                (-0.265, 0.005, 0.275),
                (-0.235, 0.01, 0.125),
                (-0.165, 0.0, 0.035),
            ]
            mb.path(pipe if hq else [pipe[0], pipe[1], pipe[2], pipe[3], pipe[5]], [0.020] * (6 if hq else 5), 6 if hq else 4, "gold_dark" if hq else "brass")
        # Back leather frame plate anchoring the flask to his torso.
        mb.box(Vector((-0.09, 0.215, 1.24)) * s, (0.28 * s, 0.045 * s, 0.22 * s), "leather_dark")


def feat_mordo_vat(ctx):
    """Brother Mordo of the Vat, from his portrait: a deep black drooping hood with dull-green edges, glowing green eyes
    above a riveted iron respirator, a huge round glass vat flask over his right shoulder, and ragged robes with leather
    straps, brass buckles and toggle clasps."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cloth, trim = "cloth_black", "cloth_green"
    mb.plain = set(mb.plain) | {cloth, trim, "faction_a", "leather", "leather_dark", "skin_light"}
    sc._shed(ctx, ("chest", "spine", "thigh.L", "thigh.R"))
    sc._under_belt(ctx)
    chest = [(0.256, 0.188, 1.04), (0.286, 0.206, 1.15), (0.312, 0.202, 1.262), (0.242, 0.156, 1.335), (0.118, 0.108, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], cloth)
    lower = sc._armada_shell(ctx, "spine", [(0.248, 0.184, 0.9), (0.256, 0.188, 1.1)], cloth)

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Subtle recessed dull-green/slate tunic front panel visible inside the cape split.
    cs._laid(ctx, lambda z: "chest" if z > 1.07 else "spine", on, [(1.30, -24, 24), (1.16, -20, 20), (1.02, -18, 18), (0.93, -18, 18)] if hq else [(1.30, -24, 24), (1.10, -18, 18), (0.93, -18, 18)], 3, "faction_a", 0.006 + up)

    # Closed inner robe so strides never expose legs.
    _inner_robe(ctx, [(0.315, 0.262, 0.30, True), (0.242, 0.182, 0.92, False)], 10 if hq else 7, cloth)

    # Ragged lower robe skirt with narrow dull-green edge trim (stays mostly black in both HQ & LQ).
    tears = (0.0, 0.065, -0.02, 0.04, -0.03, 0.075, 0.015, -0.025, 0.05)
    skirt = [
        (0.258, 0.198, 0.198, 0.93, "hips", 8, 0.0),
        (0.304, 0.248, 0.254, 0.70, "hips", 12, 0.008),
        (0.344, 0.292, 0.308, 0.45, _stride_bone, 16, 0.014),
        (0.354, 0.302, 0.322, 0.33, _stride_bone, 18, 0.016),
        (0.358, 0.306, 0.326, 0.29, _stride_bone, 18, 0.016),
    ]
    us_s = ([0, 0.026] + [0.026 + 0.948 * k / 11 for k in range(1, 11)] + [0.974, 1]) if hq else [0, 0.045, 0.28, 0.5, 0.72, 0.955, 1]
    n_s = len(us_s)
    last_s = n_s - 2
    skirt_rows = skirt if hq else [skirt[0], skirt[3], skirt[4]]
    hem_i = len(skirt_rows) - 2
    sc._cloth_sheet(
        ctx,
        skirt_rows,
        us_s,
        0.016,
        lambda i, j, side: trim if side == "edge" or (side == "out" and (j in (0, last_s) or i == hem_i)) else cloth,
    )
    _hem_tears(ctx, n_s, tears)

    # Ragged black shoulder cape with narrow dull-green edge trim (stays mostly black in both HQ & LQ).
    cape = [
        (0.195, 0.168, 0.176, 1.368, "chest", 10, 0.0),
        (0.325, 0.224, 0.232, 1.29, "chest", 12, 0.005),
        (0.372, 0.244, 0.262, 1.155, sc._mantle_bone, 18, 0.011),
        (0.386, 0.248, 0.274, 1.105, sc._mantle_bone, 22, 0.013),
        (0.390, 0.250, 0.278, 1.075, sc._mantle_bone, 24, 0.014),
    ]
    us_c = ([0, 0.028] + [0.028 + 0.944 * k / 11 for k in range(1, 11)] + [0.972, 1]) if hq else [0, 0.045, 0.28, 0.5, 0.72, 0.955, 1]
    n_c = len(us_c)
    last_c = n_c - 2
    cape_rows = cape if hq else [cape[0], cape[3], cape[4]]
    chem_i = len(cape_rows) - 2
    sc._cloth_sheet(
        ctx,
        cape_rows,
        us_c,
        0.016,
        lambda i, j, side: trim if side == "edge" or (side == "out" and (j in (0, last_c) or i == chem_i)) else cloth,
    )
    _hem_tears(ctx, n_c, tears[2:] + tears[:2])

    # Two horizontal brass toggle clasps closing the front chest cape split.
    with mb.bound_to("chest"):
        for tz in (1.248, 1.202):
            p0, p1 = Vector((-0.056, -0.232 if hq else -0.248, tz)) * s, Vector((0.056, -0.232 if hq else -0.248, tz)) * s
            mb.tube(p0, p1, 0.0095 * s, sides=4 if hq else 3, color="brass")
            if hq:
                for p in (p0, p1):
                    mb.sphere(p, 0.013 * s, 5, 3, "gold_dark", smooth=False)

    # Twin brown leather backpack straps with brass rectangular buckles on front chest.
    for sign in (1, -1):
        run = [(sign * 26, 0.94), (sign * 27, 1.08), (sign * 28, 1.22), (sign * 30, 1.335)] if hq else [(sign * 27, 0.95), (sign * 28, 1.20), (sign * 30, 1.335)]
        first = len(mb.verts)
        pts = []
        for az, z in run:
            p, out = on(az, z, 0.0)
            pts.append((p + out * (0.026 + up + (0.022 if hq else 0.036) * max(0.0, (z - 1.12) / 0.22)) * s, out))
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.028 if hq else 0.032, 0.014, "leather", "leather_dark", 0.006)
        cs._rebind(mb, first, lambda q: "chest" if q.z > 1.06 * s else "spine")
        with mb.bound_to("chest"):
            at, out = on(sign * 28, 1.23, 0.0)
            bpos = (at + out * (0.052 + up)) * s
            sc._cr_buckle(ctx, bpos, 0, 0.082, 0.072, "brass", "leather")

    # Leather waist belt + brass buckle.
    sc._crew_belt(ctx, 0.278, 0.222, 0.222, 0.892, 0.95, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.230 if hq else -0.242, 0.921)) * s, (0.076 * s, 0.024 * s, 0.066 * s), "brass")
        if hq:
            mb.box(Vector((0, -0.236, 0.921)) * s, (0.044 * s, 0.024 * s, 0.036 * s), "leather_dark")

    # Sleeve cuffs (4-sided LQ tube with dark end face) & boot cuffs.
    for side in ("L", "R"):
        sc._crew_cuff(
            ctx,
            f"lower_arm.{side}",
            [(0.064, 0.02), (0.094, 0.03), (0.092, 0.062), (0.080, 0.145), (0.076, 0.215)],
            (lambda i, _j: ("cloth_green", "cloth_green", "cloth_black", "cloth_black")[i]) if hq else "cloth_green",
            lq=(0.03, 0.20, 0.105, 0.092),
        )
        if not hq:
            sc._crew_cuff(ctx, f"lower_arm.{side}", (), "cloth_black", lq=(0.18, 0.205, 0.102, 0.102))
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.102, 0.08), (0.098, 0.12), (0.088, 0.28)], "leather_dark", lq=(0.08, 0.28, 0.122, 0.108))

    _mordo_vat(ctx)
    _mordo_head(ctx)
    _mordo_hood(ctx)


# ---- Layer 2: jetstream ---------------------------------------------------------------------

def _diego_head(ctx):
    """Diego's handsome Castilian face: expressive dark eyes, neat arched brows, curled handlebar moustache,
    confident slight smile, sideburns, visible ears, and full black nape hair."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Flush dark eyes & calm smile in LQ.
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "wood_dark" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.024, -0.189, 0.076), _at(ctx, sign * 0.126, -0.163, 0.090), 0.012 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.042, -0.092, -0.098), (0.0, -0.094, -0.114), (0.044, -0.088, -0.094)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "wood_dark", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.080), _at(ctx, sign * 0.128, -0.166, 0.094), 0.0125 * s, 0.009 * s, sides=4, color="hair_black")
            sc._closed_lips(ctx, ((-0.044, -0.092, -0.096), (-0.022, -0.096, -0.114), (0.0, -0.092, -0.120), (0.022, -0.094, -0.114), (0.046, -0.086, -0.092)), ((-0.048, -0.092), (-0.022, -0.104), (0.0, -0.105), (0.022, -0.102), (0.048, -0.088)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Neat dark sideburns beside his ears.
            mb.box(_at(ctx, sign * 0.172, -0.068, 0.005), (0.028 * s, 0.036 * s, 0.082 * s), "hair_black")
            # Sleek curled Castilian handlebar moustache turning up at the tips.
            m_pts = [
                _at(ctx, 0.0, -0.214 if hq else -0.204, -0.068),
                _at(ctx, sign * 0.048, -0.212 if hq else -0.202, -0.072),
                _at(ctx, sign * 0.092, -0.192 if hq else -0.184, -0.080),
                _at(ctx, sign * 0.116, -0.174 if hq else -0.168, -0.056),
            ]
            mb.path(m_pts if hq else m_pts[:3], [0.011 * s, 0.012 * s, 0.008 * s, 0.004 * s][:len(m_pts if hq else m_pts[:3])], 5 if hq else 3, "hair_black", smooth=hq)
    half = [(0, 0.145), (48, 0.118), (86, 0.038), (122, -0.085), (180, -0.140)] if hq else [(0, 0.142), (70, 0.068), (128, -0.092), (180, -0.140)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.010 if hq else 0.014, "hair_black")


def _diego_hat(ctx):
    """Black matador montera hat: rounded domed crown with fine gold brow trim and two wide rounded curly side lobes
    hugging tightly down over the sides of the cap above his ears."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Rounded black velvet montera cap hugging his hairline (head-relative!).
        cap = [(0.214, 0.112), (0.212, 0.180), (0.186, 0.244), (0.115, 0.278), (0.0, 0.284)] if hq else [(0.216, 0.112), (0.196, 0.230), (0.0, 0.280)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.04, 1.02, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in cap], 14 if hq else 8, lambda i, _j: "gold" if i == 0 else "cloth_black", smooth=hq)
        # Fine gold embroidery piping tucked flush along front lower brow edge of the cap.
        trim = [
            _at(ctx, -0.188, -0.105, 0.118),
            _at(ctx, -0.102, -0.188, 0.115),
            _at(ctx, 0.0, -0.214, 0.113),
            _at(ctx, 0.102, -0.188, 0.115),
            _at(ctx, 0.188, -0.105, 0.118),
        ]
        mb.path(trim if hq else trim[::2], [0.0085 * s] * (5 if hq else 3), 4 if hq else 3, "gold")
        # Two wide lush rounded black curly side lobes seated firmly on the sides of the cap just above his ears.
        for sign in (1, -1):
            mb.sphere(_at(ctx, sign * 0.216, 0.005, 0.122), (0.110 * s, 0.140 * s, 0.090 * s), 9 if hq else 6, 5 if hq else 3, "cloth_black", smooth=hq)
            if hq:
                for ox, oy, oz, rr in ((0.062, -0.052, 0.020, 0.056), (0.068, 0.052, 0.014, 0.054), (0.032, 0.0, -0.048, 0.052), (0.046, -0.026, 0.048, 0.048)):
                    mb.sphere(_at(ctx, sign * (0.216 + ox), 0.005 + oy, 0.122 + oz), rr * s, 5, 3, "hair_black", smooth=False)


def _diego_epaulettes(ctx):
    """Ornate gilded shoulder epaulettes bordered with hanging gold fringe tassels on both shoulders."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.145, 0.105, 1.385, 1.335), (0.245, 0.130, 1.388, 1.305), (0.345, 0.140, 1.368, 1.275), (0.388, 0.136, 1.352, 1.260)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.018, low), (-deep, low + (top - low) * 0.68), (0.0, top), (deep, low + (top - low) * 0.68), (deep + 0.018, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.86, z - 0.020)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(ctx, ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings, rings, lambda i, j: "gold" if i == len(rows) - 2 or j in (0, 2, 4) else "gold_dark")
        # Hanging gold fringe tassels along the outer shoulder edge.
        with mb.bound_to(f"upper_arm.{side}"):
            tassels = (-0.115, -0.068, -0.022, 0.022, 0.068, 0.115) if hq else (-0.085, 0.0, 0.085)
            for ty in tassels:
                mb.tube(Vector((sign * 0.378, ty, 1.280)) * s, Vector((sign * 0.394, ty, 1.195)) * s, 0.014 * s, 0.010 * s, 4 if hq else 3, "gold")


def _diego_cape(ctx):
    """Asymmetric crimson velvet matador cape: soft draped chest fold sweeping from right shoulder to left,
    and flowing back cape sweeping gracefully away from his right rapier arm."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    # Draped crimson chest fold sweeping diagonally across his upper chest below the white collar & cravat.
    drape = [
        (0.215, 0.180, 0.165, 1.320, "chest", 14, 0.0),
        (0.282, 0.222, 0.205, 1.245, "chest", 4, 0.009),
        (0.295, 0.232, 0.215, 1.185, "chest", 24, 0.012),
    ]
    n_d = 11 if hq else 7
    sc._cloth_sheet(ctx, drape if hq else [drape[0], drape[2]], [k / (n_d - 1) for k in range(n_d)], 0.015, lambda _i, _j, side: "velvet" if side == "in" else "faction_a")
    # Flowing asymmetric back/left-flank crimson velvet cape (clears right rapier arm).
    back = [
        (0.242, 0.10, 0.182, 1.310, "chest", 112, 0.0),
        (0.282, 0.10, 0.238, 1.045, "chest", 104, 0.010),
        (0.328, 0.10, 0.292, 0.760, "hips", 96, 0.018),
        (0.368, 0.10, 0.340, 0.455, "hips", 88, 0.024),
    ]
    n_b = 10 if hq else 6
    sc._cloth_sheet(ctx, back if hq else [back[0], *back[2:]], [k / (n_b - 1) for k in range(n_b)], 0.016, lambda _i, _j, side: "velvet" if side == "in" else "faction_a")


def feat_diego_solano(ctx):
    """Don Diego 'Velvet-Edge' Solano, from his portrait: black lobed montera hat with gold brow trim, curled handlebar
    moustache and sideburns, gold-braided crimson bolero over a cream cravat, gilded fringed epaulettes, and a draped
    crimson velvet matador cape."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    crimson, cream, dark = "faction_a", "faction_b", "velvet"
    mb.plain = set(mb.plain) | {crimson, cream, dark, "cloth_black", "leather_dark", "hair_black", "skin_mid", "enamel"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Tailored crimson bolero jacket.
    chest = [(0.228, 0.162, 1.04), (0.252, 0.178, 1.15), (0.270, 0.174, 1.262), (0.212, 0.138, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], crimson)
    lower = sc._armada_shell(ctx, "spine", [(0.220, 0.158, 0.90), (0.228, 0.162, 1.10)], crimson)

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.006
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # Crisp white shirt V + knotted cream cravat + gold lapel piping & frog clasps.
    cs._laid(ctx, bone, on, [(1.36, -26, 26), (1.18, -18, 18), (0.94, -14, 14)] if hq else [(1.36, -28, 28), (0.94, -16, 16)], 3, "enamel", 0.009 + up)
    with mb.bound_to("chest"):
        mb.sphere(Vector((0.0, -0.178 if hq else -0.188, 1.275)) * s, (0.036 * s, 0.024 * s, 0.034 * s), 6 if hq else 4, 3 if hq else 2, cream, smooth=False)
    for sign in (1, -1):
        with mb.bound_to("chest"):
            sc._syndicate_piping(ctx, [on(sign * a, z, 0.011 + up)[0] * s for z, a in ((1.35, 28), (1.18, 20), (0.94, 16))], 0.0085, "gold")
        if hq:
            for z in (1.15, 1.07, 0.99):
                p0 = on(sign * 19, z, 0.013)[0] * s
                p1 = on(sign * 34, z, 0.013)[0] * s
                with mb.bound_to(bone(z)):
                    mb.tube(p0, p1, 0.0065 * s, sides=3, color="gold")

    # High gold-edged standing crimson collar.
    sc._armada_collar(ctx, (0.142, 1.345), (0.172, 1.445), 34, crimson, "gold", "enamel", -0.020, 9 if hq else 6)

    # Wide velvet waist sash + gold buckle.
    sc._crew_belt(ctx, 0.236, 0.178, 0.178, 0.892, 0.962, dark)
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.188 if hq else -0.198, 0.927)) * s, (0.072 * s, 0.024 * s, 0.056 * s), "gold")

    # Gold-braided crimson sleeve cuffs & sleek dark boots with gold top rims.
    for side in ("L", "R"):
        sc._crew_cuff(
            ctx,
            f"lower_arm.{side}",
            [(0.062, 0.06), (0.088, 0.075), (0.088, 0.10), (0.076, 0.195)],
            (lambda i, _j: ("gold", "gold", crimson)[i]) if hq else "gold",
            lq=(0.06, 0.17, 0.095, 0.092),
        )
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(
            ctx,
            f"shin.{side}",
            [(0.092, -0.02), (0.098, 0.01), (0.096, 0.05), (0.084, 0.22)],
            (lambda i, _j: ("gold", "gold", "leather_dark")[i]) if hq else "leather_dark",
            lq=(-0.02, 0.22, 0.114, 0.104),
        )

    _diego_cape(ctx)
    _diego_epaulettes(ctx)
    _diego_head(ctx)
    _diego_hat(ctx)


def _tariq_head(ctx):
    """Tariq's warm, dashing desert-corsair face: expressive dark eyes, arched brows, neatly trimmed short black
    beard and moustache, charming smile, and visible ears."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "wood_dark" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.024, -0.189, 0.076), _at(ctx, sign * 0.126, -0.163, 0.092), 0.013 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.094, -0.100), (0.0, -0.096, -0.116), (0.044, -0.094, -0.100)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "wood_dark", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.078), _at(ctx, sign * 0.128, -0.166, 0.094), 0.0135 * s, 0.009 * s, sides=4, color="hair_black")
            sc._closed_lips(ctx, ((-0.046, -0.094, -0.098), (-0.022, -0.098, -0.116), (0.0, -0.094, -0.122), (0.022, -0.098, -0.116), (0.046, -0.094, -0.098)), ((-0.050, -0.094), (-0.022, -0.106), (0.0, -0.107), (0.022, -0.106), (0.050, -0.094)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Neatly trimmed contoured short black beard & moustache (hugging jaw, no brick box).
        mb.sphere(_at(ctx, 0.0, -0.118, -0.212), (0.122 * s, 0.092 * s, 0.072 * s), 8 if hq else 6, 4 if hq else 3, "hair_black", smooth=hq)
        for sign in (1, -1):
            if hq:
                run = [(sign * 0.168, -0.068, -0.018, 0.022), (sign * 0.156, -0.126, -0.105, 0.030), (sign * 0.098, -0.172, -0.190, 0.030), (sign * 0.018, -0.188, -0.228, 0.024)]
                sc._vane_lock(ctx, run, 4, 0.024, 0, sign, 1.2, ("hair_black", "cloth_black", "eye_dark"))
            else:
                mb.tube(_at(ctx, sign * 0.145, -0.082, -0.040), _at(ctx, sign * 0.105, -0.145, -0.172), 0.032 * s, 0.038 * s, sides=4, color="hair_black")
            # Neat trimmed moustache framing his smile.
            m_pts = [
                _at(ctx, 0.0, -0.210 if hq else -0.200, -0.072),
                _at(ctx, sign * 0.048, -0.206 if hq else -0.198, -0.078),
                _at(ctx, sign * 0.084, -0.186 if hq else -0.178, -0.104),
            ]
            mb.path(m_pts, [0.014 * s, 0.016 * s, 0.012 * s], 4 if hq else 3, "hair_black", smooth=hq)
    half = [(0, 0.145), (48, 0.118), (86, 0.038), (122, -0.085), (180, -0.140)] if hq else [(0, 0.142), (70, 0.068), (128, -0.092), (180, -0.140)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.008 if hq else 0.012, "hair_black")


def _tariq_turban(ctx):
    """Layered saffron-and-gold wrapped turban over an ivory under-cap, trailing cloth tail, oval gold/ruby brooch,
    and tall curved white feather plume."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Ivory under-cap peeking cleanly at his forehead hairline (head-relative!).
        ucap = [(0.214, 0.098), (0.216, 0.155), (0.195, 0.195)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.03, 1.02, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in ucap], 12 if hq else 7, "enamel", smooth=hq)
        # Lush pleated saffron turban dome + overlapping cross-wrap folds with gold trim.
        mb.sphere(_at(ctx, 0.0, 0.015, 0.205), (0.270 * s, 0.268 * s, 0.185 * s), 12 if hq else 7, 6 if hq else 4, "amber", smooth=hq)
        for sign in (1, -1):
            wrap = [
                _at(ctx, -sign * 0.075, -0.242, 0.155),
                _at(ctx, sign * 0.055, -0.240, 0.228),
                _at(ctx, sign * 0.212, -0.110, 0.252),
                _at(ctx, sign * 0.226, 0.080, 0.228),
                _at(ctx, sign * 0.105, 0.242, 0.185),
            ]
            mb.path(wrap if hq else wrap[::2], [0.052 * s] * (5 if hq else 3), 6 if hq else 4, "amber", smooth=hq)
            if hq:
                gwrap = [p + Vector((0, -0.012 * s, 0.016 * s)) for p in wrap[:3]]
                mb.path(gwrap, [0.012 * s] * 3, 4, "gold")
        # Trailing saffron tail cloth falling behind his right ear/neck (straight from portrait!).
        tail = [
            _at(ctx, -0.145, 0.185, 0.125),
            _at(ctx, -0.168, 0.228, -0.025),
            _at(ctx, -0.185, 0.258, -0.185),
        ]
        mb.path(tail, [0.068 * s, 0.062 * s, 0.036 * s], 5 if hq else 4, "amber", smooth=hq)
        # Ornate oval gold brooch cradling a faceted red ruby proudly in front of the turban folds.
        b_at = _at(ctx, 0.0, -0.292, 0.212)
        with mb.xf(sc._scrap_facing(ctx, b_at, (0, -1, 0.18))):
            mb.sphere((0, 0, 0.004), (0.058, 0.074, 0.022), 8 if hq else 5, 4 if hq else 3, "gold", smooth=False)
            mb.sphere((0, 0, 0.020), (0.038, 0.050, 0.020), 6 if hq else 4, 3 if hq else 2, "gem_red", smooth=False)
        # Tall graceful curved white feather plume rising from behind the ruby brooch.
        plume = [
            _at(ctx, 0.0, -0.264, 0.278),
            _at(ctx, -0.018, -0.252, 0.388),
            _at(ctx, -0.055, -0.212, 0.505),
            _at(ctx, -0.095, -0.162, 0.578),
        ]
        rads = [0.028 * s, 0.056 * s, 0.044 * s, 0.008 * s]
        mb.path(plume if hq else [plume[0], plume[1], plume[3]], rads if hq else [rads[0], rads[1], rads[3]], 6 if hq else 4, "enamel", smooth=hq)
        if hq:
            mb.path([p + Vector((0, -0.008 * s, 0)) for p in plume], [0.006 * s] * 4, 3, "gold")


def _tariq_pauldrons(ctx):
    """Curved gilded corsair shoulder pauldrons in gold and antique bronze."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.150, 0.118, 1.385, 1.325), (0.255, 0.148, 1.390, 1.290), (0.365, 0.160, 1.365, 1.250), (0.415, 0.154, 1.340, 1.230)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.020, low), (-deep, low + (top - low) * 0.66), (0.0, top), (deep, low + (top - low) * 0.66), (deep + 0.020, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.86, z - 0.020)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(ctx, ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings, rings, lambda i, j: "gold_dark" if (hq and i == len(rows) - 2) or j in (0, 4, 7) else "gold")


def feat_tariq_saffron(ctx):
    """Sheikh Tariq of the Saffron Wind, from his portrait: saffron-and-gold wrapped turban with ruby brooch and white
    feather plume, neatly trimmed beard, draped ivory silk mantle, gilded pauldrons, and saffron coat with gold clasps
    over billowing ivory trousers."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    saffron, ivory = "amber", "enamel"
    mb.plain = set(mb.plain) | {saffron, ivory, "faction_b", "gold_dark", "hair_black", "cloth_black", "skin_mid", "leather", "leather_dark"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Tailored saffron corsair coat.
    chest = [(0.236, 0.170, 1.04), (0.262, 0.186, 1.15), (0.282, 0.182, 1.262), (0.220, 0.144, 1.335), (0.110, 0.102, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], saffron)
    lower = sc._armada_shell(ctx, "spine", [(0.228, 0.164, 0.90), (0.236, 0.170, 1.10)], saffron)

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.006
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # Open front ivory brocade vest panel + gold vertical lapel piping & horizontal toggle clasps.
    cs._laid(ctx, bone, on, [(1.34, -26, 26), (1.16, -20, 20), (0.94, -18, 18)] if hq else [(1.34, -28, 28), (0.94, -20, 20)], 3, ivory, 0.010 + up)
    for sign in (1, -1):
        with mb.bound_to("chest"):
            sc._syndicate_piping(ctx, [on(sign * a, z, 0.013 + up)[0] * s for z, a in ((1.34, 28), (1.16, 22), (0.94, 20))], 0.0085, "gold")
    with mb.bound_to("chest"):
        for tz in ((1.19, 1.11, 1.03) if hq else (1.16, 1.05)):
            p0, p1 = on(-16, tz, 0.018 + up)[0] * s, on(16, tz, 0.018 + up)[0] * s
            mb.tube(p0, p1, 0.008 * s, sides=4 if hq else 3, color="gold")

    # High gold-edged saffron standing collar.
    sc._armada_collar(ctx, (0.146, 1.348), (0.178, 1.448), 32, saffron, "gold", ivory, -0.020, 9 if hq else 6)

    # Draped ivory silk scarf/mantle visibly folded across his collarbone & flowing down his back.
    with mb.bound_to("chest"):
        scarf = [(0.268, 1.275), (0.282, 1.318), (0.236, 1.356), (0.172, 1.375)] if hq else [(0.274, 1.280), (0.220, 1.362)]
        with mb.xf(Matrix.Translation(Vector((0.0, -0.016, 0.0)) * s) @ Matrix.Diagonal((1.06, 0.92, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in scarf], 12 if hq else 7, lambda i, _j: "gold" if i == 0 else ivory, smooth=hq)
    back = [
        (0.252, 0.10, 0.186, 1.310, "chest", 112, 0.0),
        (0.292, 0.10, 0.244, 1.040, "chest", 104, 0.010),
        (0.340, 0.10, 0.296, 0.760, "hips", 98, 0.016),
        (0.376, 0.10, 0.340, 0.470, "hips", 94, 0.022),
    ]
    n_b = 10 if hq else 6
    sc._cloth_sheet(ctx, back if hq else [back[0], *back[2:]], [k / (n_b - 1) for k in range(n_b)], 0.016, lambda _i, j, side: "gold" if side == "edge" or (hq and j in (0, n_b - 2)) else "faction_b" if side == "in" else ivory)

    # Wide gold waist sash + ruby buckle + split saffron coat tails over billowing ivory trousers.
    sc._crew_belt(ctx, 0.246, 0.188, 0.188, 0.892, 0.962, "gold_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.198 if hq else -0.210, 0.927)) * s, (0.080 * s, 0.026 * s, 0.064 * s), "gold")
        if hq:
            mb.sphere(Vector((0.0, -0.214, 0.927)) * s, 0.020 * s, 5, 3, "gem_red", smooth=False)
    tails = [
        (0.242, 0.182, 0.182, 0.915, "hips", 18, 0.0),
        (0.286, 0.224, 0.230, 0.650, _stride_bone, 24, 0.008),
        (0.304, 0.242, 0.250, 0.460, _stride_bone, 28, 0.012),
    ]
    us_t = [0, 0.04, 0.28, 0.5, 0.72, 0.96, 1] if hq else [0, 0.06, 0.5, 0.94, 1]
    last_t = len(us_t) - 2
    t_rows = tails if hq else [tails[0], tails[2]]
    sc._cloth_sheet(ctx, t_rows, us_t, 0.016, lambda i, j, side: "gold" if side == "edge" or (hq and (j in (0, last_t) or i == 1)) else "faction_b" if side == "in" else saffron)

    # Gold-trimmed saffron cuffs & gilded-bronze desert boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.062, 0.06), (0.090, 0.075), (0.090, 0.102), (0.078, 0.195)], (lambda i, _j: ("gold", "gold", saffron)[i]) if hq else "gold", lq=(0.06, 0.17, 0.098, 0.094))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.098, -0.01), (0.104, 0.02), (0.100, 0.06), (0.088, 0.23)], (lambda i, _j: ("gold", "gold", "gold_dark")[i]) if hq else "gold_dark", lq=(-0.01, 0.23, 0.118, 0.106))

    _tariq_pauldrons(ctx)
    _tariq_head(ctx)
    _tariq_turban(ctx)


def _koa_head(ctx):
    """Koa's bright, friendly Polynesian wayfinder face: dark warm eyes, bold brows, broad open toothy smile,
    visible ears, and a geometric tribal cheek tattoo on his right cheek."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.016, -0.155), (0.077, 0.034, 0.016, -0.183), (0.074, 0.019, 0.013, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "wood_dark" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.024, -0.189, 0.076), _at(ctx, sign * 0.128, -0.163, 0.088), 0.013 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "wood_dark", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.078), _at(ctx, sign * 0.128, -0.166, 0.090), 0.0135 * s, 0.009 * s, sides=4, color="hair_black")
            # Geometric tribal cheek tattoo on his right cheek (-X, viewer's left).
            for dz, ln in ((0.0, 0.062), (-0.022, 0.052), (-0.044, 0.038)):
                mb.tube(_at(ctx, -0.155, -0.105, -0.022 + dz), _at(ctx, -0.155 + ln * 0.65, -0.105 - ln * 0.8, -0.042 + dz), 0.0055 * s, 0.0045 * s, sides=3, color="wood_dark")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Warm natural toothy grin (thin leather border + crisp white smile, no blocky red box).
        mb.box(_at(ctx, 0.0, -0.194 if hq else -0.186, -0.102), (0.088 * s, 0.018 * s, 0.028 * s), "leather")
        mb.box(_at(ctx, 0.0, -0.199 if hq else -0.191, -0.101), (0.076 * s, 0.016 * s, 0.017 * s), "enamel")


def _koa_hair(ctx):
    """Sleek swept-back black hair, woven teal headband, chunky high topknot wrapped with a teal tie, and two crossed
    carved ivory bone hairpins."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_black", "cloth_black", "eye_dark") if hq else ("hair_black", "cloth_black", "hair_black")
    half = [(0, 0.165), (36, 0.140), (68, 0.088), (94, 0.015), (126, -0.095), (180, -0.150)] if hq else [(0, 0.162), (55, 0.110), (96, 0.010), (140, -0.105), (180, -0.150)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, u: (0.012 if hq else 0.016) + 0.022 * min(1.0, 3 * u), "hair_black")
    if hq:
        locks = [
            ([sc._groom_side(ctx, sign * az, z, lift, w) for az, z, lift, w in ((8, 0.170, 0.018, 0.020), (38, 0.146, 0.042, 0.032), (82, 0.110, 0.046, 0.034), (132, 0.125, 0.044, 0.028))], int(sign > 0), -sign, False)
            for sign in (1, -1)
        ]
        sc._wound_locks(ctx, locks, tones, 0.024, 1.3)
    with mb.bound_to("head"):
        # Wide woven teal headband hugging his forehead hairline.
        m = 16 if hq else 10
        band = [_at(ctx, 0.210 * math.sin(2 * math.pi * k / m), -0.208 * math.cos(2 * math.pi * k / m) + 0.004, 0.102 + 0.016 * (1 - math.cos(2 * math.pi * k / m))) for k in range(m + 1)]
        mb.path(band, [0.028 * s] * (m + 1), 4, "liftstone_dark")
        # High chunky topknot bun wrapped with a woven teal tie.
        mb.sphere(_at(ctx, 0.0, 0.095, 0.285), (0.105 * s, 0.112 * s, 0.100 * s), 9 if hq else 6, 5 if hq else 3, "hair_black", smooth=hq)
        with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0.0, 0.088, 0.225), (0, 0.30, 0.95))):
            mb.lathe([(0.094, -0.024), (0.096, 0.024)], 9 if hq else 6, "liftstone_dark", smooth=False)
        # Two crossed carved ivory bone hairpins sticking cleanly through the topknot.
        pins = (
            ((-0.24, 0.075, 0.21, 0.22, 0.105, 0.36), (-0.21, 0.105, 0.35, 0.24, 0.075, 0.20))
        )
        for x0, y0, z0, x1, y1, z1 in pins:
            mb.tube(_at(ctx, x0, y0, z0), _at(ctx, x1, y1, z1), 0.015 * s, 0.008 * s, 5 if hq else 4, "enamel")
            # Bone knuckle knob at the thick end.
            mb.sphere(_at(ctx, x0, y0, z0), 0.024 * s, 5 if hq else 4, 3 if hq else 2, "parchment", smooth=False)


def _koa_harness(ctx):
    """Carved wooden/leather shoulder pads joined by woven teal straps with brass buckles, a chest cross-strap,
    and a curved ivory shark-tooth crescent necklace."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        # Carved wooden/leather shoulder harness pads over collarbones.
        for sign in (1, -1):
            pts = [
                Vector((sign * 0.185, -0.150, 1.335)) * s,
                Vector((sign * 0.220, 0.0, 1.390)) * s,
                Vector((sign * 0.185, 0.155, 1.320)) * s,
            ]
            mb.path(pts, [0.042 * s, 0.048 * s, 0.040 * s], 5 if hq else 4, "wood_mid", smooth=False)
            # Woven teal front straps descending to waist sash with brass buckles.
            strap = [
                Vector((sign * 0.168, -0.188 if hq else -0.198, 1.290)) * s,
                Vector((sign * 0.148, -0.198 if hq else -0.208, 1.120)) * s,
                Vector((sign * 0.138, -0.184 if hq else -0.194, 0.960)) * s,
            ]
            mb.path(strap, [0.028 * s] * 3, 4, "liftstone_dark")
            sc._cr_buckle(ctx, Vector((sign * 0.156, -0.204 if hq else -0.214, 1.190)) * s, 0, 0.068, 0.056, "brass", "liftstone_dark")
        # Horizontal woven teal chest cross-strap.
        mb.tube(Vector((-0.162, -0.202 if hq else -0.212, 1.128)) * s, Vector((0.162, -0.202 if hq else -0.212, 1.128)) * s, 0.026 * s, sides=4, color="liftstone_dark")
        # Curved ivory shark-tooth / whalebone crescent pendant on a rope necklace cord.
        cord = [
            Vector((-0.125, -0.165, 1.352)) * s,
            Vector((-0.075, -0.205, 1.275)) * s,
            Vector((0.0, -0.218, 1.245)) * s,
            Vector((0.075, -0.205, 1.275)) * s,
            Vector((0.125, -0.165, 1.352)) * s,
        ]
        mb.path(cord if hq else cord[::2], [0.008 * s] * (5 if hq else 3), 4 if hq else 3, "rope")
        tusk = [
            Vector((-0.088, -0.212, 1.268)) * s,
            Vector((-0.044, -0.228, 1.228)) * s,
            Vector((0.0, -0.232, 1.220)) * s,
            Vector((0.044, -0.228, 1.228)) * s,
            Vector((0.088, -0.212, 1.268)) * s,
        ]
        rads = [0.008 * s, 0.022 * s, 0.026 * s, 0.022 * s, 0.008 * s]
        mb.path(tusk if hq else [tusk[0], tusk[2], tusk[4]], rads if hq else [rads[0], rads[2], rads[4]], 6 if hq else 4, "enamel", smooth=hq)


def feat_koa_mako(ctx):
    """Navigator Koa 'Tide-Rider' Mako, from his portrait: woven teal headband, crossed bone-pinned topknot, bright
    toothy grin, tribal cheek and shoulder tattoos, bare muscular chest with carved wood-and-teal harness, crescent
    ivory necklace, and layered teal wayfinder wrap skirt."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    teal = "liftstone_dark"
    mb.plain = set(mb.plain) | {teal, "skin_mid", "leather", "leather_dark", "wood_mid", "wood_dark", "hair_black", "cloth_black", "enamel", "parchment", "rope"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Bare muscular torso.
    chest = [(0.242, 0.174, 1.04), (0.272, 0.194, 1.15), (0.296, 0.190, 1.262), (0.232, 0.150, 1.335), (0.114, 0.104, 1.385)]
    sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "skin_mid")
    sc._armada_shell(ctx, "spine", [(0.232, 0.168, 0.90), (0.242, 0.174, 1.10)], "skin_mid")

    # Dark tribal shoulder/arm and pectoral tattoo bands on his left side (+X) in HQ.
    if hq:
        with mb.bound_to("upper_arm.L"):
            for d, r in ((0.06, 0.088), (0.12, 0.084), (0.18, 0.078)):
                sc._crew_cuff(ctx, "upper_arm.L", [(r, d), (r, d + 0.025)], "wood_dark")
        with mb.bound_to("chest"):
            for dz in (0.0, -0.032):
                mb.path([Vector((0.065, -0.192, 1.215 + dz)) * s, Vector((0.145, -0.184, 1.245 + dz)) * s, Vector((0.230, -0.145, 1.258 + dz)) * s], [0.009 * s] * 3, 4, "wood_dark")

    # Wide woven teal waist sash + rope cord + bone clasp.
    sc._crew_belt(ctx, 0.254, 0.194, 0.194, 0.885, 0.968, teal)
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.204 if hq else -0.214, 0.926)) * s, (0.074 * s, 0.026 * s, 0.056 * s), "enamel")

    # Layered Polynesian wayfinder wrap skirt over dark leggings (closed inner layer prevents leg clipping).
    _inner_robe(ctx, [(0.282, 0.226, 0.44, True), (0.236, 0.176, 0.91, False)], 9 if hq else 6, "leather_dark")
    skirt = [
        (0.248, 0.186, 0.186, 0.915, "hips", 16, 0.0),
        (0.294, 0.232, 0.238, 0.680, "hips", 22, 0.008),
        (0.324, 0.262, 0.272, 0.440, _stride_bone, 26, 0.012),
    ]
    n_s = 12 if hq else 7
    sc._cloth_sheet(ctx, skirt if hq else [skirt[0], skirt[2]], [k / (n_s - 1) for k in range(n_s)], 0.015, lambda _i, _j, side: "parchment" if side == "edge" else "leather_dark" if side == "in" else teal)

    # Woven teal wrist wraps & strapped leather wayfinder boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.064, 0.125), (0.082, 0.135), (0.082, 0.180), (0.064, 0.188)], teal, lq=(0.125, 0.185, 0.090, 0.090))
        sc._crew_cuff(ctx, f"shin.{side}", [(0.092, -0.01), (0.102, 0.02), (0.100, 0.08), (0.088, 0.22)], (lambda i, _j: ("rope", "leather", "leather")[i]) if hq else "leather", lq=(-0.01, 0.22, 0.116, 0.104))

    _koa_harness(ctx)
    _koa_head(ctx)
    _koa_hair(ctx)


def _freya_head(ctx):
    """Freya's bright aviator face: sky-blue eyes with dark winged lashes, warm arched brows, confident smile,
    blonde fringe bangs, and twin chunky blonde braids draped forward over her shoulders."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so it never reads dark/bearded under her chin.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.25, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.016, -0.155), (0.077, 0.034, 0.016, -0.183), (0.074, 0.019, 0.013, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "gem_blue" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.026, -0.189, 0.078), _at(ctx, sign * 0.128, -0.163, 0.088), 0.0105 * s, sides=3, color="wood_mid")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.090, -0.096), (0.0, -0.092, -0.114), (0.044, -0.090, -0.096)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.066, -0.166, 0.064), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.020 * s, 0.008 * s, 0.017 * s), 7, 3, "gem_blue", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.080), _at(ctx, sign * 0.128, -0.166, 0.090), 0.010 * s, 0.0075 * s, sides=4, color="wood_mid")
            sc._closed_lips(ctx, ((-0.046, -0.090, -0.094), (-0.024, -0.094, -0.114), (0.0, -0.090, -0.120), (0.024, -0.094, -0.114), (0.046, -0.090, -0.094)), ((-0.050, -0.090), (-0.024, -0.102), (0.0, -0.104), (0.024, -0.102), (0.050, -0.090)), "wood_red")
    # Blonde fringe bangs peeking under the aviator cap + tucked nape hair (stays cleanly inside the cap).
    half = [(0, 0.132), (42, 0.105), (82, 0.032), (124, -0.095), (180, -0.145)] if hq else [(0, 0.130), (65, 0.058), (125, -0.095), (180, -0.145)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.004 if hq else 0.006, "hair_blond")
    with mb.bound_to("head"):
        for sign in (1, -1):
            if hq:
                mb.path([_at(ctx, sign * 0.025, -0.186, 0.132), _at(ctx, sign * 0.092, -0.178, 0.114), _at(ctx, sign * 0.145, -0.148, 0.088)], [0.016 * s, 0.020 * s, 0.010 * s], 4, "hair_blond", smooth=True)
    # Twin chunky blonde braids draped forward over her collarbone and flight jacket.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            b_pts = [
                Vector((sign * 0.178, -0.048, 1.445)) * s,
                Vector((sign * 0.168, -0.135, 1.335)) * s,
                Vector((sign * 0.155, -0.195, 1.215)) * s,
                Vector((sign * 0.150, -0.205, 1.115)) * s,
                Vector((sign * 0.152, -0.200, 1.045)) * s,
            ]
            rads = [0.036 * s, 0.038 * s, 0.034 * s, 0.020 * s, 0.032 * s]
            mb.path(b_pts if hq else [b_pts[0], b_pts[1], b_pts[2], b_pts[4]], rads if hq else [rads[0], rads[1], rads[2], rads[4]], 6 if hq else 4, "hair_blond", smooth=hq)
            # Small leather/gold hair tie binding the tip of each braid.
            mb.sphere(Vector((sign * 0.150, -0.205, 1.115)) * s, (0.026 * s, 0.026 * s, 0.016 * s), 6 if hq else 4, 2, "gold_dark", smooth=False)


def _freya_cap(ctx):
    """Brown leather winged aviator cap with ear-flaps, riveted ear-cups, twin oval brass goggles on her forehead,
    and gilded brass temple wings."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Rounded brown leather skullcap (head-relative, sized generously over scalp).
        cap = [(0.226, 0.088), (0.236, 0.155), (0.208, 0.225), (0.132, 0.268), (0.0, 0.280)] if hq else [(0.232, 0.090), (0.218, 0.218), (0.0, 0.275)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.06, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in cap], 12 if hq else 7, "leather", smooth=hq)
        # Rear leather aviator cap shell wrapping cleanly down behind the ear flaps to the nape.
        back_rows = [(0.105, 0.236, 0.248), (0.010, 0.236, 0.252), (-0.075, 0.218, 0.238), (-0.140, 0.180, 0.206)] if hq else [(0.105, 0.238, 0.250), (-0.015, 0.230, 0.248), (-0.135, 0.182, 0.208)]
        outer_az = (-92, -62, -31, 0, 31, 62, 92) if hq else (-92, -46, 0, 46, 92)
        inner_az = (92, 0, -92)
        back_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in outer_az]
            + [_at(ctx, rx * 0.78 * math.sin(math.radians(a)), ry * 0.78 * math.cos(math.radians(a)), z) for a in inner_az]
            for z, rx, ry in back_rows
        ]
        _closed_solid(ctx, "head", back_rings, "leather", smooth=hq)
        # Ear flaps & riveted round ear-cups + dark goggle strap.
        for sign in (1, -1):
            mb.sphere(_at(ctx, sign * 0.205, -0.008, 0.015), (0.048 * s, 0.088 * s, 0.118 * s), 7 if hq else 5, 4 if hq else 3, "leather", smooth=hq)
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * 0.242, -0.008, 0.008), (sign * 1.0, 0.0, 0.0))):
                mb.lathe([(0.056, -0.014), (0.054, 0.012), (0.028, 0.022)] if hq else [(0.056, -0.014), (0.046, 0.016)], 8 if hq else 5, lambda i, _j: "leather_dark" if i == 0 else "leather", smooth=False)
        # Goggle strap across brow & sides.
        m = 14 if hq else 9
        strap = [_at(ctx, 0.218 * math.sin(2 * math.pi * k / m), -0.220 * math.cos(2 * math.pi * k / m) + 0.008, 0.145) for k in range(m + 1)]
        mb.path(strap, [0.020 * s] * (m + 1), 4, "leather_dark")
        # Twin oval brass aviator goggles perched on her forehead with bright visible lenses.
        for sign in (1, -1):
            g_at = _at(ctx, sign * 0.082, -0.236, 0.150)
            with mb.xf(sc._scrap_facing(ctx, g_at, (sign * 0.28, -1.0, 0.10))):
                mb.lathe([(0.058, -0.024), (0.064, 0.008), (0.052, 0.026), (0.042, 0.026)] if hq else [(0.062, -0.020), (0.058, 0.020)], 10 if hq else 6, "brass", smooth=False)
                mb.sphere((0, 0, 0.024), (0.045, 0.041, 0.014), 8 if hq else 5, 2, "wind", smooth=hq)
        mb.box(_at(ctx, 0.0, -0.246, 0.150), (0.048 * s, 0.026 * s, 0.026 * s), "brass")
        # Twin sculpted gilded brass temple wings sweeping up & back from the cap sides.
        for sign in (1, -1):
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * 0.222, 0.005, 0.152), (sign * 1.0, 0.25, 0.0))):
                mb.sphere((0, 0, 0.008), (0.026, 0.026, 0.014), 6 if hq else 4, 2, "gold", smooth=False)
            feathers = (
                ((0.20, 0.01, 0.155, 0.34, 0.12, 0.32, 0.026), (0.21, 0.03, 0.145, 0.33, 0.16, 0.24, 0.022), (0.21, 0.04, 0.135, 0.30, 0.17, 0.17, 0.018))
                if hq
                else ((0.20, 0.01, 0.155, 0.34, 0.12, 0.32, 0.028), (0.21, 0.04, 0.138, 0.31, 0.17, 0.19, 0.022))
            )
            for x0, y0, z0, x1, y1, z1, r0 in feathers:
                mb.tube(_at(ctx, sign * x0, y0, z0), _at(ctx, sign * x1, y1, z1), r0 * s, 0.006 * s, 4, "gold" if r0 > 0.020 else "brass")


def _freya_wings(ctx):
    """Articulated mechanical brass ornithopter wing-pack with hinged arms, pivot joints and overlapping brass feathers."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        # Riveted back harness pack.
        mb.box(Vector((0.0, 0.210, 1.24)) * s, (0.28 * s, 0.095 * s, 0.28 * s), "iron")
        if hq:
            mb.box(Vector((0.0, 0.262, 1.24)) * s, (0.20 * s, 0.024 * s, 0.20 * s), "brass")
        for sign in (1, -1):
            # Hinged brass wing boom + pivot medallion.
            joint = Vector((sign * 0.28, 0.245, 1.32)) * s
            tip = Vector((sign * 0.56, 0.30, 1.48)) * s
            mb.tube(Vector((sign * 0.11, 0.225, 1.26)) * s, joint, 0.028 * s, 0.024 * s, 5 if hq else 4, "brass")
            mb.tube(joint, tip, 0.024 * s, 0.014 * s, 5 if hq else 4, "gold_dark")
            with mb.xf(sc._scrap_facing(ctx, joint, (sign * 0.2, 1.0, 0.1))):
                mb.lathe([(0.056, -0.022), (0.056, 0.022)], 8 if hq else 5, "gold", smooth=False)
                mb.sphere((0, 0, 0.024), 0.024, 5, 2, "iron", smooth=False)
            # Overlapping brass & gold feather blades fanning dramatically out from the boom.
            n = 6 if hq else 4
            for k in range(n):
                u = k / max(1, n - 1)
                base = joint.lerp(tip, 0.18 + 0.78 * u)
                out = Vector((sign * (0.34 + 0.08 * (1 - abs(u - 0.5))), 0.04 + 0.04 * u, 0.28 - 0.52 * u)) * s
                mb.tube(base, base + out, (0.046 - 0.010 * u) * s, 0.010 * s, 4, "gold" if k % 2 == 0 else "brass")


def feat_freya_lindholm(ctx):
    """Freya 'Brass-Feather' Lindholm, from her portrait: winged brown leather aviator cap with brass goggles,
    twin blonde braids draped forward, crimson neckerchief scarf with fluttering tails, brown leather flight jacket,
    and articulated mechanical brass feather wings."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"leather", "leather_dark", "navy", "velvet", "gem_red", "hair_blond", "wood_deck", "skin_light", "enamel"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Fitted brown leather flight jacket.
    chest = [(0.228, 0.162, 1.04), (0.252, 0.178, 1.15), (0.270, 0.174, 1.262), (0.212, 0.138, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "leather")
    lower = sc._armada_shell(ctx, "spine", [(0.220, 0.158, 0.90), (0.228, 0.162, 1.10)], "leather")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.006
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # Cream shirt V inside the jacket + dark leather wing-pack shoulder straps + brass buttons.
    cs._laid(ctx, bone, on, [(1.34, -24, 24), (1.16, -16, 16), (0.94, -10, 10)] if hq else [(1.34, -26, 26), (0.94, -12, 12)], 3, "enamel", 0.010 + up)
    for sign in (1, -1):
        run = [(sign * 34, 1.32), (sign * 32, 1.16), (sign * 30, 0.96)] if hq else [(sign * 34, 1.32), (sign * 30, 0.96)]
        pts = [(on(az, z, 0.022 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.022, 0.010, "leather_dark", "leather", 0.004)
        if hq:
            for z in (1.22, 1.12):
                at, out = on(sign * 20, z, 0.012)
                with mb.bound_to("chest"), mb.xf(sc._scrap_facing(ctx, at * s, out)):
                    mb.lathe([(0.014, -0.004), (0.010, 0.008)], 5, "brass", smooth=False)

    # Crimson neckerchief scarf wrapped tightly round her neck + fluttering red tails behind her right shoulder.
    with mb.bound_to("chest"):
        scarf = [(0.205, 1.298), (0.214, 1.335), (0.178, 1.368), (0.132, 1.392)] if hq else [(0.210, 1.302), (0.140, 1.388)]
        with mb.xf(Matrix.Diagonal((1.04, 0.94, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in scarf], 11 if hq else 7, lambda i, _j: "velvet" if i == 0 else "gem_red", smooth=hq)
        for dy, dz in ((0.06, 0.02), (0.11, -0.05)):
            mb.tube(Vector((-0.145, 0.115, 1.360)) * s, Vector((-0.265, 0.185 + dy, 1.370 + dz)) * s, 0.032 * s, 0.010 * s, 4, "gem_red")

    # Dark leather flight belt + brass buckle.
    sc._crew_belt(ctx, 0.238, 0.180, 0.180, 0.892, 0.954, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.188 if hq else -0.198, 0.923)) * s, (0.072 * s, 0.024 * s, 0.058 * s), "brass")

    # Cuffed leather flight sleeves & tall dark flight boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.062, 0.05), (0.088, 0.065), (0.088, 0.095), (0.076, 0.195)], (lambda i, _j: ("brass", "leather_dark", "leather")[i]) if hq else "leather_dark", lq=(0.05, 0.17, 0.095, 0.092))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.094, -0.02), (0.100, 0.01), (0.098, 0.05), (0.086, 0.22)], "leather_dark", lq=(-0.02, 0.22, 0.114, 0.104))

    _freya_wings(ctx)
    _freya_head(ctx)
    _freya_cap(ctx)


def _bjorn_head(ctx):
    """Bjorn's fierce grinning frost-raider face: ice-blue eyes, heavy furrowed white brows, toothy grin, visible ears,
    shaggy white nape hair, and a massive three-braid frost-white beard bound with gold rings."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.016, -0.155), (0.077, 0.034, 0.016, -0.183), (0.074, 0.019, 0.013, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "gem_blue" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.190, 0.074), _at(ctx, sign * 0.128, -0.163, 0.092), 0.016 * s, sides=3, color="hair_white")
            sc._crew_nose(ctx)
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.032), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "gem_blue", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.032), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.037), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.022, -0.198, 0.074), _at(ctx, sign * 0.130, -0.166, 0.094), 0.016 * s, 0.011 * s, sides=4, color="hair_white")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Boisterous toothy grin framed by sweeping white moustache.
        mb.box(_at(ctx, 0.0, -0.196 if hq else -0.188, -0.104), (0.108 * s, 0.024 * s, 0.040 * s), "eye_dark")
        mb.box(_at(ctx, 0.0, -0.202 if hq else -0.194, -0.102), (0.094 * s, 0.020 * s, 0.024 * s), "enamel")
        for sign in (1, -1):
            m_pts = [_at(ctx, 0.0, -0.214 if hq else -0.204, -0.062), _at(ctx, sign * 0.062, -0.210 if hq else -0.200, -0.070), _at(ctx, sign * 0.118, -0.184 if hq else -0.176, -0.118)]
            mb.path(m_pts, [0.024 * s, 0.026 * s, 0.018 * s], 5 if hq else 4, "hair_white", smooth=hq)
        # Full sculpted white beard mass.
        mb.sphere(_at(ctx, 0.0, -0.128, -0.215), (0.155 * s, 0.110 * s, 0.105 * s), 9 if hq else 6, 5 if hq else 3, "hair_white", smooth=hq)
    # Three distinct gold-banded white braids hanging down his chest (signature beard!).
    with mb.bound_to("chest"):
        braids = ((0.0, -0.244, 1.32, 0.99, 0.048, 1.07), (-0.102, -0.232, 1.34, 1.09, 0.032, 1.15), (0.102, -0.232, 1.34, 1.09, 0.032, 1.15))
        for bx, by, z0, z1, r0, rz in (braids if hq else braids[:1]):
            mb.path([Vector((bx, by, z0)) * s, Vector((bx, by - 0.014, (z0 + z1) * 0.5)) * s, Vector((bx, by - 0.008, rz)) * s, Vector((bx, by - 0.002, z1)) * s], [r0 * s, r0 * 0.92 * s, r0 * 0.55 * s, r0 * 0.85 * s], 6 if hq else 4, "hair_white", smooth=hq)
            mb.sphere(Vector((bx, by - 0.008, rz)) * s, (r0 * 0.84 * s, r0 * 0.84 * s, 0.024 * s), 6 if hq else 4, 2, "gold" if bx == 0.0 else "brass", smooth=False)
        if not hq:
            for sign in (1, -1):
                mb.tube(Vector((sign * 0.102, -0.232, 1.34)) * s, Vector((sign * 0.102, -0.238, 1.11)) * s, 0.030 * s, 0.016 * s, 4, "hair_white")
    # Shaggy white nape hair peeking under the viking helm (tucked safely inside the steel dome).
    half = [(0, 0.115), (48, 0.095), (86, 0.028), (122, -0.085), (180, -0.140)] if hq else [(0, 0.112), (70, 0.055), (128, -0.092), (180, -0.140)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.005 if hq else 0.007, "hair_white")


def _bjorn_helm(ctx):
    """Riveted steel Viking helm with brass brow band, nasal guard, cheek guards, and twin curved bone horns tipped
    with glowing cyan ice."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Rounded steel Viking dome with brass lower band (head-relative, generous over scalp hair).
        dome = [(0.228, 0.088), (0.236, 0.145), (0.208, 0.222), (0.132, 0.278), (0.0, 0.298)] if hq else [(0.234, 0.090), (0.218, 0.220), (0.0, 0.294)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.07, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in dome], 12 if hq else 7, lambda i, _j: "gold_dark" if i == 0 else "steel", smooth=hq)
        # Rear steel neck guard wrapping behind the cheek guards down above the shaggy white nape hair.
        back_rows = [(0.100, 0.240, 0.250), (0.015, 0.238, 0.250), (-0.062, 0.224, 0.238), (-0.095, 0.214, 0.228)] if hq else [(0.100, 0.242, 0.252), (0.000, 0.234, 0.246), (-0.090, 0.216, 0.230)]
        outer_az = (-94, -62, -31, 0, 31, 62, 94) if hq else (-94, -47, 0, 47, 94)
        inner_az = (94, 0, -94)
        back_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in outer_az]
            + [_at(ctx, rx * 0.78 * math.sin(math.radians(a)), ry * 0.78 * math.cos(math.radians(a)), z) for a in inner_az]
            for z, rx, ry in back_rows
        ]
        _closed_solid(ctx, "head", back_rings, lambda i, _j: "gold_dark" if hq and i == 2 else "steel", smooth=hq)
        # Center brass crest ridge + pointed nasal guard + angled cheek plates.
        ridge = [_at(ctx, 0.0, -0.220, 0.112), _at(ctx, 0.0, -0.135, 0.258), _at(ctx, 0.0, 0.0, 0.304), _at(ctx, 0.0, 0.145, 0.254), _at(ctx, 0.0, 0.220, 0.112)]
        mb.path(ridge if hq else ridge[::2], [0.022 * s] * (5 if hq else 3), 4, "gold_dark")
        mb.box(_at(ctx, 0.0, -0.226, 0.052), (0.048 * s, 0.028 * s, 0.118 * s), "steel")
        for sign in (1, -1):
            mb.box(_at(ctx, sign * 0.208, -0.048, -0.015), (0.036 * s, 0.115 * s, 0.185 * s), "steel")
        # Twin sweeping curved bone horns with glowing cyan-ice crystalline tips.
        for sign in (1, -1):
            socket = _at(ctx, sign * 0.212, -0.012, 0.155)
            with mb.xf(sc._scrap_facing(ctx, socket, (sign * 1.0, -0.15, 0.32))):
                mb.lathe([(0.056, -0.018), (0.058, 0.026)], 8 if hq else 5, "gold_dark", smooth=False)
            bone = [_at(ctx, sign * 0.224, -0.018, 0.160), _at(ctx, sign * 0.345, -0.035, 0.225), _at(ctx, sign * 0.388, -0.062, 0.328)]
            mb.path(bone, [0.052 * s, 0.040 * s, 0.028 * s], 7 if hq else 5, "enamel", smooth=hq)
            ice = [_at(ctx, sign * 0.388, -0.062, 0.322), _at(ctx, sign * 0.365, -0.088, 0.425), _at(ctx, sign * 0.312, -0.105, 0.495)]
            mb.path(ice, [0.030 * s, 0.018 * s, 0.004 * s], 6 if hq else 4, "liftstone", smooth=hq)
            if hq:
                mb.sphere(_at(ctx, sign * 0.362, -0.092, 0.432), 0.018 * s, 5, 2, "wind", smooth=False)


def _bjorn_pauldrons(ctx):
    """Heavy curved steel Viking pauldrons bordered in antique brass peeking below his shaggy wolf-fur mantle."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.195, 0.140, 1.385, 1.310), (0.315, 0.178, 1.390, 1.265), (0.435, 0.192, 1.360, 1.215), (0.505, 0.184, 1.310, 1.170)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.024, low), (-deep, low + (top - low) * 0.66), (0.0, top), (deep, low + (top - low) * 0.66), (deep + 0.024, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.86, z - 0.024)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(ctx, ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings, rings, lambda i, j: "gold_dark" if (hq and i == len(rows) - 2) or j in (0, 4, 7) else "iron_light" if j in (1, 3) else "steel")


def feat_bjorn_rime(ctx):
    """Jarl Bjorn 'Rime-Beard' Skald, from his portrait: riveted steel Viking helm with ice-tipped curved horns,
    massive three-braid frost-white beard with gold bands, shaggy white wolf-fur mantle with round brooches, heavy
    steel armor with crossed brown leather straps, and fur-trimmed war-kilt and boots."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"steel", "iron", "iron_light", "cloth_black", "leather", "leather_dark", "hair_white", "enamel", "cloud", "skin_light"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Broad muscular steel cuirass.
    chest = [(0.292, 0.212, 1.04), (0.330, 0.232, 1.15), (0.360, 0.228, 1.262), (0.285, 0.178, 1.335), (0.136, 0.120, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "steel")
    lower = sc._armada_shell(ctx, "spine", [(0.278, 0.206, 0.90), (0.292, 0.212, 1.10)], "steel")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Crossed brown leather chest harness straps with brass buckles.
    for sign in (1, -1):
        run = [(sign * 42, 1.32), (sign * 14, 1.18), (-sign * 14, 1.05), (-sign * 40, 0.93)] if hq else [(sign * 42, 1.32), (0, 1.12), (-sign * 40, 0.93)]
        pts = [(on(az, z, 0.022 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.032, 0.013, "leather", "leather_dark", 0.005)
            at, out = on(sign * 22, 1.22, 0.0)
            sc._cr_buckle(ctx, (at + out * (0.040 + up)) * s, 0, 0.072, 0.062, "brass", "leather")

    # Huge shaggy white wolf-fur mantle across shoulders & back + round shoulder brooches.
    mantle = [
        (0.215, 0.185, 0.195, 1.395, "chest", 16, 0.0),
        (0.365, 0.245, 0.258, 1.315, "chest", 14, 0.008),
        (0.425, 0.268, 0.285, 1.175, sc._mantle_bone, 24, 0.016),
        (0.445, 0.276, 0.298, 1.105, sc._mantle_bone, 28, 0.020),
    ]
    n_m = 13 if hq else 8
    sc._cloth_sheet(ctx, mantle if hq else [mantle[0], mantle[1], mantle[3]], [k / (n_m - 1) for k in range(n_m)], 0.022, lambda _i, _j, side: "cloud" if side == "in" else "enamel")
    _hem_tears(ctx, n_m, (0.0, -0.055, 0.025, -0.045, 0.03, -0.06, 0.015, -0.04))
    with mb.bound_to("chest"):
        for sign in (1, -1):
            with mb.xf(sc._scrap_facing(ctx, Vector((sign * 0.248, -0.228 if hq else -0.242, 1.305)) * s, (sign * 0.32, -1.0, 0.28))):
                mb.lathe([(0.052, -0.018), (0.056, 0.012), (0.036, 0.022)], 8 if hq else 5, lambda i, _j: "brass" if i == 0 else "iron_light", smooth=False)

    # Wide iron/leather belt + brass buckle + fur-edged dark war-kilt over dark trousers.
    sc._crew_belt(ctx, 0.304, 0.244, 0.244, 0.892, 0.960, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.252 if hq else -0.266, 0.926)) * s, (0.098 * s, 0.028 * s, 0.076 * s), "brass")
        if hq:
            mb.box(Vector((0.0, -0.258, 0.926)) * s, (0.054 * s, 0.024 * s, 0.044 * s), "iron")
    kilt = [
        (0.286, 0.224, 0.224, 0.915, "hips", 16, 0.0),
        (0.328, 0.264, 0.270, 0.640, _stride_bone, 22, 0.008),
        (0.340, 0.276, 0.282, 0.565, _stride_bone, 24, 0.012),
    ]
    n_k = 11 if hq else 7
    k_rows = kilt if hq else [kilt[0], kilt[2]]
    sc._cloth_sheet(ctx, k_rows, [k / (n_k - 1) for k in range(n_k)], 0.018, lambda i, _j, side: "enamel" if side == "edge" or (hq and i == 1) else "cloth_black")

    # Heavy iron vambraces & fur-trimmed dark leather boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.074, 0.03), (0.112, 0.04), (0.110, 0.075), (0.092, 0.215)], (lambda i, _j: ("gold_dark", "gold_dark", "iron")[i]) if hq else "iron", lq=(0.03, 0.20, 0.122, 0.106))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.112, 0.04), (0.122, 0.09), (0.106, 0.27)], (lambda i, _j: ("enamel", "leather_dark")[i]) if hq else "leather_dark", lq=(0.04, 0.27, 0.136, 0.120))

    _bjorn_pauldrons(ctx)
    _bjorn_head(ctx)
    _bjorn_helm(ctx)


def _kuroda_head(ctx):
    """Kuroda's fierce samurai face: stern dark eyes, heavy black brows, black hair tucked inside the kabuto,
    and a sculpted crimson demon menpo mask with bared fangs, upward tusks, and braided chin cord."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.032, 0.014, -0.155), (0.077, 0.032, 0.014, -0.183), (0.074, 0.018, 0.011, -0.1855), (0.074, 0.008, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) or i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.190, 0.074), _at(ctx, sign * 0.128, -0.163, 0.088), 0.015 * s, sides=3, color="hair_black")
    else:
        with mb.bound_to("head"):
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.034, -0.190, 0.044), _at(ctx, x, -0.196, 0.050), _at(ctx, x + sign * 0.036, -0.184, 0.044), _at(ctx, x + sign * 0.062, -0.166, 0.056), _at(ctx, x + sign * 0.036, -0.184, 0.036), _at(ctx, x, -0.196, 0.042), _at(ctx, x - sign * 0.034, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.017 * s, 0.008 * s, 0.014 * s), 6, 3, "eye_dark", smooth=True)
                mb.sphere(_at(ctx, sign * (0.075 - 0.005), -0.204, 0.035), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.020, -0.198, 0.072), _at(ctx, sign * 0.130, -0.166, 0.090), 0.015 * s, 0.011 * s, sides=4, color="hair_black")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Sculpted crimson demon menpo covering nose, cheeks and chin.
        rows = (
            [(0.010, 0.125, -0.212, -0.192), (-0.045, 0.158, -0.218, -0.172), (-0.118, 0.150, -0.220, -0.160), (-0.176, 0.105, -0.202, -0.128)]
            if hq
            else [(0.008, 0.132, -0.212, -0.184), (-0.068, 0.158, -0.218, -0.166), (-0.168, 0.112, -0.202, -0.130)]
        )
        xs = (-1.0, -0.55, 0.0, 0.55, 1.0) if hq else (-1.0, 0.0, 1.0)
        mask_rings = [
            [_at(ctx, hw * t, yf + 0.050 * (t * t), z) for t in xs]
            + [_at(ctx, hw * t, yb + 0.042 * (t * t), z) for t in reversed(xs)]
            for z, hw, yf, yb in rows
        ]
        _closed_solid(ctx, "head", mask_rings, lambda i, _j: "velvet" if i == len(rows) - 2 else "faction_b", smooth=hq)
        # Protruding demon nose ridge + flaring crimson cheek plates.
        mb.box(_at(ctx, 0.0, -0.232, -0.022), (0.054 * s, 0.046 * s, 0.072 * s), "gem_red", top_scale=0.65)
        # Snarling dark mouth interior + ivory teeth + upward tusks & upper fangs.
        mb.box(_at(ctx, 0.0, -0.222, -0.106), (0.128 * s, 0.026 * s, 0.046 * s), "eye_dark")
        mb.box(_at(ctx, 0.0, -0.226, -0.102), (0.108 * s, 0.018 * s, 0.016 * s), "enamel")
        for sign in (1, -1):
            # Prominent lower demon tusks curving upward.
            mb.tube(_at(ctx, sign * 0.054, -0.228, -0.126), _at(ctx, sign * 0.072, -0.242, -0.068), 0.016 * s, 0.004 * s, 4, "enamel")
            if hq:
                mb.tube(_at(ctx, sign * 0.036, -0.228, -0.088), _at(ctx, sign * 0.038, -0.234, -0.112), 0.010 * s, 0.003 * s, 4, "enamel")
            # Braided hemp/gold chin cord running from jaw up behind cheeks.
            mb.tube(_at(ctx, sign * 0.118, -0.180, -0.140), _at(ctx, sign * 0.194, -0.058, 0.030), 0.011 * s, 0.011 * s, 4 if hq else 3, "rope")
    # Black hair tucked cleanly inside the kabuto dome and neck guard.
    half = [(0, 0.118), (50, 0.095), (90, 0.025), (128, -0.085), (180, -0.135)] if hq else [(0, 0.115), (72, 0.050), (132, -0.088), (180, -0.135)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.004 if hq else 0.006, "hair_black")


def _kuroda_kabuto(ctx):
    """Indigo samurai kabuto helmet: ribbed hachi dome with gold finial, curved brow visor, ear flares,
    3-tier flared shikoro neck guard, and a giant forged golden crescent moon crest (maedate)."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Ribbed indigo hachi dome with gold finial & brow trim (head-relative).
        dome = [(0.228, 0.104), (0.238, 0.162), (0.205, 0.238), (0.128, 0.288), (0.0, 0.310)] if hq else [(0.234, 0.106), (0.214, 0.236), (0.0, 0.305)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.06, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in dome], 12 if hq else 7, lambda i, _j: "gold" if i == 0 else "navy" if i % 2 else "storm_dark", smooth=hq)
        # Crown finial (tehen).
        with mb.xf(Matrix.Translation(_at(ctx, 0.0, 0.0, 0.312))):
            mb.lathe([(0.052 * s, -0.012 * s), (0.044 * s, 0.018 * s), (0.020 * s, 0.032 * s)], 8 if hq else 5, "gold", smooth=False)
        # Curved front visor (mabisashi) raised cleanly above Kuroda's glaring eyes & brows!
        v_rows = [(-0.184, 0.116, 0.118), (-0.254, 0.096, 0.148), (-0.270, 0.088, 0.154)] if hq else [(-0.188, 0.116, 0.120), (-0.264, 0.092, 0.152)]
        v_az = (-58, -29, 0, 29, 58) if hq else (-56, 0, 56)
        v_rings = [
            [_at(ctx, ry * 1.18 * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z + 0.010) for a in v_az]
            + [_at(ctx, ry * 1.18 * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z - 0.012) for a in reversed(v_az)]
            for ry, z, _ in v_rows
        ]
        _closed_solid(ctx, "head", v_rings, lambda i, _j: "gold" if i == len(v_rows) - 2 else "storm_dark", smooth=False)
        # Flared layered shikoro neck guard wrapping cleanly around sides & back (indigo plates + thin gold bottom rim).
        sk_rows = (
            [(0.105, 0.242, 0.252), (0.018, 0.285, 0.292), (-0.068, 0.326, 0.328), (-0.132, 0.352, 0.350), (-0.158, 0.364, 0.360)]
            if hq
            else [(0.105, 0.244, 0.254), (-0.032, 0.308, 0.310), (-0.136, 0.352, 0.350), (-0.160, 0.362, 0.358)]
        )
        sk_az = (-104, -70, -35, 0, 35, 70, 104) if hq else (-104, -52, 0, 52, 104)
        sk_in = (104, 0, -104)
        sk_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in sk_az]
            + [_at(ctx, rx * 0.84 * math.sin(math.radians(a)), ry * 0.84 * math.cos(math.radians(a)), z) for a in sk_in]
            for z, rx, ry in sk_rows
        ]
        _closed_solid(ctx, "head", sk_rings, lambda i, _j: "gold" if i == len(sk_rows) - 2 else "storm" if i % 2 else "navy", smooth=False)
        # Swept-back side ear flares (fukigaeshi) with thin gold outer border.
        for sign in (1, -1):
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * 0.250, -0.064, 0.068), (sign * 0.85, -0.55, 0.15))):
                mb.box((0, 0, 0), (0.112 * s, 0.128 * s, 0.024 * s), "storm")
                mb.box((0, 0.054 * s, 0.006 * s), (0.118 * s, 0.022 * s, 0.024 * s), "gold")
        # Giant forged golden crescent moon crest (maedate) sweeping wide & pointed from the brow!
        with mb.xf(Matrix.Translation(_at(ctx, 0.0, -0.258, 0.205))):
            mb.lathe([(0.044 * s, -0.014 * s), (0.040 * s, 0.018 * s)], 6 if hq else 5, "gold_dark", smooth=False)
        cres_segs = 8 if hq else 5
        for sign in (1, -1):
            c_rings = []
            for k in range(cres_segs + 1):
                u = k / cres_segs
                ang = math.radians(u * 112)
                cx = sign * (0.03 + 0.37 * math.sin(ang))
                cz = 0.185 + 0.35 * (1.0 - math.cos(ang))
                cy = -0.256 + 0.046 * u
                hw = (0.056 * (1.0 - 0.82 * u) + (0.024 if k == cres_segs - 2 else 0.0)) * s
                nx, nz = math.sin(ang), -math.cos(ang)
                c_rings.append([
                    _at(ctx, cx - sign * nx * hw, cy - 0.012, cz - nz * hw),
                    _at(ctx, cx + sign * nx * hw, cy - 0.012, cz + nz * hw),
                    _at(ctx, cx + sign * nx * hw, cy + 0.012, cz + nz * hw),
                    _at(ctx, cx - sign * nx * hw, cy + 0.012, cz - nz * hw),
                ])
            _closed_solid(ctx, "head", c_rings, lambda i, _j: "gold" if i < cres_segs - 1 else "brass", smooth=False)


def _kuroda_sode(ctx):
    """Layered indigo lamellar samurai shoulder armor (sode) with gold top lip and crimson lacing hints."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.198, 0.145, 1.388, 1.298), (0.312, 0.178, 1.390, 1.240), (0.422, 0.192, 1.348, 1.168), (0.486, 0.186, 1.275, 1.095)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.016, low), (-deep, low + (top - low) * 0.68), (0.0, top), (deep, low + (top - low) * 0.68), (deep + 0.016, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.85, z - 0.022)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(
            ctx,
            ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings,
            rings,
            lambda i, j: "gold" if (i == 0 and j in (1, 2, 3)) or (hq and i == len(rows) - 2 and j == 0) else "faction_b" if hq and i == 1 and j in (1, 3) else "navy" if i % 2 else "storm",
        )


def feat_kuroda_moon(ctx):
    """Ronin Kuroda 'Moon-Wing', from his portrait: indigo kabuto helmet with giant golden crescent crest
    and tiered shikoro neck guard, crimson demon menpo with tusks, layered lamellar sode shoulder plates,
    indigo cuirass with white kimono V and crimson shoulder cords, obi sash, and armored kusazuri skirt."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"navy", "storm", "storm_dark", "cloth_black", "leather_dark", "velvet", "faction_b", "gem_red", "enamel", "rope", "skin_mid", "hair_black"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Indigo-slate samurai cuirass.
    chest = [(0.246, 0.178, 1.04), (0.278, 0.196, 1.15), (0.298, 0.192, 1.262), (0.236, 0.154, 1.335), (0.118, 0.106, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "storm_dark")
    lower = sc._armada_shell(ctx, "spine", [(0.234, 0.172, 0.90), (0.246, 0.178, 1.10)], "navy")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # White inner kimono V + crimson lapel border.
    cs._laid(ctx, bone, on, [(1.34, -26, 26), (1.20, -14, 14)] if hq else [(1.34, -26, 26), (1.18, -12, 12)], 3, "enamel", 0.010 + up)
    for sign in (1, -1):
        run = [(sign * 26, 1.34), (sign * 14, 1.20)]
        pts = [(on(az, z, 0.016 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.022, 0.010, "faction_b", "velvet", 0.004)
    # Gold-edged front chest breastplate + braided crimson shoulder cords anchored on gold studs.
    cs._laid(ctx, bone, on, [(1.22, -48, 48), (1.06, -42, 42), (0.94, -38, 38)] if hq else [(1.22, -48, 48), (0.94, -38, 38)], 5 if hq else 3, "navy", 0.016 + up)
    for sign in (1, -1):
        # Gold vertical chest trim + crimson braided shoulder cord.
        run = [(sign * 48, 1.24), (sign * 42, 1.06), (sign * 38, 0.94)] if hq else [(sign * 48, 1.24), (sign * 38, 0.94)]
        pts = [(on(az, z, 0.024 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.016, 0.010, "gold", "gold_dark", 0.004)
        cord_pts = [(on(sign * 36, 1.33, 0.010 + up)[0] * s, on(sign * 36, 1.33, 0.0)[1]), (on(sign * 32, 1.22, 0.016 + up)[0] * s, on(sign * 32, 1.22, 0.0)[1])]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, cord_pts, 0.018, 0.010, "faction_b", "velvet", 0.004)
            at, out = on(sign * 32, 1.21, 0.018 + up)
            with mb.xf(sc._scrap_facing(ctx, at * s, out)):
                mb.lathe([(0.020, -0.005), (0.016, 0.010)], 6 if hq else 4, "gold", smooth=False)

    # Crimson obi waist sash + gold knot fastener.
    sc._crew_belt(ctx, 0.256, 0.194, 0.194, 0.888, 0.960, "velvet")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.204 if hq else -0.214, 0.924)) * s, (0.088 * s, 0.028 * s, 0.068 * s), "gold")
    # Flared armored kusazuri tasset skirt with gold bottom trim.
    skirt = [
        (0.244, 0.184, 0.184, 0.910, "hips", 16, 0.0),
        (0.302, 0.228, 0.232, 0.650, _stride_bone, 22, 0.008),
        (0.318, 0.242, 0.248, 0.565, _stride_bone, 24, 0.012),
    ]
    n_k = 12 if hq else 8
    sk_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, sk_rows, [k / (n_k - 1) for k in range(n_k)], 0.018, lambda i, j, side: "gold" if side == "edge" or (hq and i == 1) else "faction_b" if hq and i == 0 and j % 3 == 0 else "navy" if side == "out" else "storm_dark")

    # Armored samurai vambraces & greaves.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.066, 0.04), (0.096, 0.055), (0.096, 0.085), (0.082, 0.205)], (lambda i, _j: ("gold", "faction_b", "storm_dark")[i]) if hq else "storm_dark", lq=(0.04, 0.19, 0.104, 0.096))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.098, -0.02), (0.106, 0.015), (0.104, 0.06), (0.092, 0.24)], (lambda i, _j: ("gold", "storm_dark", "navy")[i]) if hq else "leather_dark", lq=(-0.02, 0.24, 0.118, 0.106))

    _kuroda_sode(ctx)
    _kuroda_head(ctx)
    _kuroda_kabuto(ctx)


def _vespera_head(ctx):
    """Duchess Vespera's nocturnal aristocratic face: glowing violet eyes with dark winged lashes, plum lips,
    curly silver-white Victorian updo, side tendrils, and sweeping feathery violet moth antennae.
    Never uses faction_b (neon green in Sorcerer atlas)."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so it never reads shadowed under her chin.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.24, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "plasma" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.026, -0.189, 0.078), _at(ctx, sign * 0.128, -0.163, 0.088), 0.010 * s, sides=3, color="hair_gray")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.042, -0.090, -0.096), (0.0, -0.092, -0.112), (0.042, -0.090, -0.096)), "velvet")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.068, -0.166, 0.066), _at(ctx, x + sign * 0.036, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.020 * s, 0.008 * s, 0.017 * s), 7, 3, "plasma", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "faction_a", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "wind", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.080), _at(ctx, sign * 0.128, -0.166, 0.090), 0.0095 * s, 0.007 * s, sides=4, color="hair_gray")
            sc._closed_lips(ctx, ((-0.044, -0.090, -0.094), (-0.022, -0.094, -0.112), (0.0, -0.090, -0.118), (0.022, -0.094, -0.112), (0.044, -0.090, -0.094)), ((-0.048, -0.090), (-0.022, -0.102), (0.0, -0.104), (0.022, -0.102), (0.048, -0.090)), "velvet")
    # Silver-white aristocratic scalp + curly Victorian updo chignon & sculpted forehead waves.
    half = [(0, 0.132), (42, 0.108), (82, 0.030), (126, -0.092), (180, -0.145)] if hq else [(0, 0.130), (68, 0.056), (128, -0.095), (180, -0.145)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.012 if hq else 0.010, "hair_white")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Swept forehead wave curls & delicate temple tendril.
            mb.path([_at(ctx, sign * 0.022, -0.184, 0.158), _at(ctx, sign * 0.128, -0.158, 0.145), _at(ctx, sign * 0.194, -0.072, 0.098)], [0.044 * s, 0.052 * s, 0.040 * s], 5 if hq else 4, "hair_white", smooth=hq)
            if hq:
                mb.path([_at(ctx, sign * 0.168, -0.118, 0.052), _at(ctx, sign * 0.182, -0.112, -0.015), _at(ctx, sign * 0.166, -0.124, -0.072)], [0.016 * s, 0.012 * s, 0.006 * s], 4, "cloud_shade", smooth=True)
        # Coiled voluminous chignon bun crowning the top-back of her head.
        mb.sphere(_at(ctx, 0.0, 0.068, 0.242), (0.192 * s, 0.165 * s, 0.112 * s), 9 if hq else 6, 4 if hq else 3, "hair_white", smooth=hq)
        if hq:
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.145, 0.115, 0.148), (0.088 * s, 0.095 * s, 0.095 * s), 7, 4, "cloud_shade", smooth=True)
            mb.sphere(_at(ctx, 0.0, 0.182, 0.128), (0.110 * s, 0.092 * s, 0.096 * s), 7, 4, "hair_white", smooth=True)
        # Twin curved feathery violet moth antennae (deep violet core + glowing edges so they read as delicate plumes).
        for sign in (1, -1):
            p_specs = (
                [(0.07, -0.09, 0.20, 0.010, 0.010), (0.15, -0.08, 0.30, 0.024, 0.011), (0.27, -0.04, 0.38, 0.028, 0.010), (0.39, 0.02, 0.41, 0.008, 0.005)]
                if hq
                else [(0.07, -0.09, 0.20, 0.012, 0.010), (0.19, -0.07, 0.33, 0.026, 0.011), (0.37, 0.01, 0.41, 0.009, 0.005)]
            )
            p_rings = [
                [
                    _at(ctx, x * sign - sign * w * 0.45, y - th, z + w * 0.85),
                    _at(ctx, x * sign + sign * w * 0.55, y - th, z - w * 0.65),
                    _at(ctx, x * sign + sign * w * 0.55, y + th, z - w * 0.65),
                    _at(ctx, x * sign - sign * w * 0.45, y + th, z + w * 0.85),
                ]
                for x, y, z, w, th in p_specs
            ]
            _closed_solid(ctx, "head", p_rings, lambda _i, j: "plasma" if j in (0, 3) else "faction_a", smooth=False)


def _vespera_ruff(ctx):
    """Pleated ivory Elizabethan ruff collar cupping Vespera's chin regally."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        pleats = 16 if hq else 10
        segs = pleats * 2
        rings = []
        # Closed radial pleated disc hugging higher & closer under her chin.
        for r_base, r_amp, z_base, z_amp in ((0.122, 0.0, 1.392, 0.0), (0.244, 0.018, 1.384, 0.022), (0.130, 0.0, 1.320, 0.0)):
            ring = []
            for k in range(segs):
                a = 2 * math.pi * k / segs
                wave = 1.0 if k % 2 == 0 else -1.0
                r = r_base + r_amp * wave
                z = z_base + z_amp * wave
                ring.append(Vector((r * math.sin(a) * 1.06, -r * math.cos(a) * 0.94, z)) * s)
            rings.append(ring)
        rings.append([v.copy() for v in rings[0]])
        mb.loft(rings, lambda _i, j: "enamel" if j % 2 == 0 else "canvas_dark", caps=(False, False), smooth=False, closed=True)
        mb.lathe([(0.124 * s, 1.375 * s), (0.124 * s, 1.412 * s)], 10 if hq else 6, "abyss", smooth=False, caps=(False, False))


def _vespera_wings(ctx):
    """Giant 4-lobe iridescent luna-moth wings: graceful arched lavender-white blades, thin glowing violet
    leading vein, prominent double-sided oval eyespots, and long curved swallowtail hindwings."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        for sign in (1, -1):
            # Graceful arched upper forewing (delicate pale-iridescent wing body + thin purple border).
            fw_specs = (
                [(0.10, 0.21, 1.28, 0.05, 0.09), (0.34, 0.27, 1.40, 0.20, 0.18), (0.62, 0.33, 1.46, 0.28, 0.26), (0.88, 0.38, 1.48, 0.20, 0.22), (1.02, 0.42, 1.38, 0.06, 0.10)]
                if hq
                else [(0.10, 0.21, 1.28, 0.05, 0.09), (0.48, 0.30, 1.44, 0.24, 0.22), (0.94, 0.40, 1.42, 0.16, 0.16)]
            )
            fw_rings = [
                [
                    Vector((sign * x, y - 0.012, z + up)) * s,
                    Vector((sign * x, y - 0.018, z + up * 0.55)) * s,
                    Vector((sign * x, y - 0.018, z - dn * 0.35)) * s,
                    Vector((sign * x, y - 0.012, z - dn)) * s,
                    Vector((sign * x, y + 0.012, z - dn)) * s,
                    Vector((sign * x, y + 0.018, z - dn * 0.35)) * s,
                    Vector((sign * x, y + 0.018, z + up * 0.55)) * s,
                    Vector((sign * x, y + 0.012, z + up)) * s,
                ]
                for x, y, z, up, dn in fw_specs
            ]
            _closed_solid(
                ctx,
                "chest",
                fw_rings,
                lambda i, j: "faction_a" if j in (0, 7) else "lightning" if j in (1, 6) and i <= 1 else "cloud" if j in (1, 2, 5, 6) else "cloud_shade",
                smooth=False,
            )
            # Delicate glowing violet leading-edge vein along top edge of forewing.
            vein = [Vector((sign * x, y, z + up + 0.008)) * s for x, y, z, up, _ in fw_specs]
            mb.path(vein if hq else [vein[0], vein[1], vein[-1]], [0.011 * s] * (len(vein) if hq else 3), 4, "plasma", smooth=False)
            # Prominent rounded violet eyespot visible on both front & back of forewing.
            for fy_off in (-0.022, 0.022):
                eye_at = Vector((sign * 0.56, 0.315 + fy_off, 1.42)) * s
                mb.sphere(eye_at, (0.112 * s, 0.012 * s, 0.116 * s), 8 if hq else 6, 3 if hq else 2, "faction_a", smooth=False)
                mb.sphere(eye_at + Vector((0.0, fy_off * 0.25, 0.0)) * s, (0.072 * s, 0.010 * s, 0.076 * s), 7 if hq else 5, 2, "plasma", smooth=False)
                mb.sphere(eye_at + Vector((sign * 0.010, fy_off * 0.42, 0.014)) * s, (0.026 * s, 0.008 * s, 0.028 * s), 5 if hq else 4, 2, "wind", smooth=False)
            # Overlapping lower hindwing tapering into a delicate curved luna-moth swallowtail!
            hw_specs = (
                [(0.10, 0.21, 1.24, 0.12, 0.16), (0.36, 0.28, 1.12, 0.20, 0.28), (0.58, 0.34, 0.88, 0.10, 0.16), (0.50, 0.37, 0.58, 0.03, 0.04)]
                if hq
                else [(0.10, 0.21, 1.24, 0.12, 0.16), (0.44, 0.30, 1.00, 0.18, 0.24), (0.50, 0.37, 0.60, 0.03, 0.04)]
            )
            hw_rings = [
                [
                    Vector((sign * x, y - 0.012, z + up)) * s,
                    Vector((sign * x, y - 0.016, z - dn)) * s,
                    Vector((sign * x, y + 0.016, z - dn)) * s,
                    Vector((sign * x, y + 0.012, z + up)) * s,
                ]
                for x, y, z, up, dn in hw_specs
            ]
            _closed_solid(ctx, "chest", hw_rings, lambda i, _j: "faction_a" if i == len(hw_specs) - 2 else "cloud" if i == 0 else "cloud_shade", smooth=False)
            if hq:
                mb.sphere(Vector((sign * 0.50, 0.37, 0.58)) * s, (0.026 * s, 0.018 * s, 0.036 * s), 5, 2, "plasma", smooth=False)


def feat_vespera_moth(ctx):
    """Duchess Vespera of the Night-Moth, from her portrait: feathery violet moth antennae, coiled silver-white
    Victorian updo, glowing violet eyes, pleated ivory Elizabethan ruff, dark plum-black aristocratic coat with
    gold frog-clasps and fringed shoulder epaulettes, and huge 4-lobe iridescent luna-moth wings."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"faction_a", "faction_c", "abyss", "velvet", "enamel", "canvas_dark", "hair_white", "hair_gray", "cloud", "cloud_shade", "skin_light"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Dark plum-black tailored aristocratic coat.
    chest = [(0.216, 0.156, 1.04), (0.244, 0.172, 1.15), (0.262, 0.170, 1.262), (0.208, 0.136, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "faction_c")
    lower = sc._armada_shell(ctx, "spine", [(0.208, 0.152, 0.90), (0.216, 0.156, 1.10)], "faction_c")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # Ivory ruffled shirt V above royal-purple waistcoat bodice.
    cs._laid(ctx, bone, on, [(1.34, -22, 22), (1.20, -16, 16)], 3, "enamel", 0.010 + up)
    cs._laid(ctx, bone, on, [(1.20, -18, 18), (0.94, -14, 14)] if hq else [(1.20, -18, 18), (0.94, -14, 14)], 3, "faction_a", 0.012 + up)
    # Gold-bordered coat lapels + horizontal gold frog-clasp bars.
    for sign in (1, -1):
        run = [(sign * 26, 1.32), (sign * 22, 1.14), (sign * 18, 0.94)] if hq else [(sign * 26, 1.32), (sign * 18, 0.94)]
        pts = [(on(az, z, 0.020 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.018, 0.010, "gold", "gold_dark", 0.004)
        for z in ((1.20, 1.09, 0.99) if hq else (1.16, 1.00)):
            at, out = on(sign * 29, z, 0.016 + up)
            with mb.bound_to("chest"), mb.xf(sc._scrap_facing(ctx, at * s, out)):
                mb.box((0, 0, 0), (0.068 * s, 0.014 * s, 0.016 * s), "gold")

    # Gold-fringed aristocratic shoulder epaulettes.
    for sign in (1, -1):
        with mb.bound_to("chest"):
            mb.box(Vector((sign * 0.258, 0.0, 1.328)) * s, (0.145 * s, 0.140 * s, 0.042 * s), "faction_c")
            mb.box(Vector((sign * 0.305, 0.0, 1.318)) * s, (0.088 * s, 0.156 * s, 0.056 * s), "gold")
            mb.box(Vector((sign * 0.338, 0.0, 1.280)) * s, (0.030 * s, 0.148 * s, 0.062 * s), "gold_dark")

    # Waist belt & flared dark aristocratic coat-skirt with royal-purple lining & gold trim.
    sc._crew_belt(ctx, 0.228, 0.172, 0.172, 0.892, 0.952, "gold_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.180 if hq else -0.190, 0.922)) * s, (0.068 * s, 0.022 * s, 0.054 * s), "gold")
    skirt = [
        (0.220, 0.168, 0.168, 0.905, "hips", 16, 0.0),
        (0.296, 0.232, 0.242, 0.560, _stride_bone, 22, 0.010),
        (0.326, 0.258, 0.268, 0.440, _stride_bone, 26, 0.014),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, s_rows, [k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold_dark" if side == "edge" or (hq and i == 1) else "faction_a" if side == "in" else "faction_c")

    # Gold-trimmed coat cuffs & tall dark boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.058, 0.05), (0.084, 0.065), (0.082, 0.095), (0.072, 0.195)], (lambda i, _j: ("gold", "gold_dark", "faction_c")[i]) if hq else "gold_dark", lq=(0.05, 0.17, 0.090, 0.084))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.090, -0.02), (0.096, 0.01), (0.094, 0.05), (0.084, 0.22)], "faction_c", lq=(-0.02, 0.22, 0.106, 0.098))

    _vespera_ruff(ctx)
    _vespera_wings(ctx)
    _vespera_head(ctx)


def _kazimir_head(ctx):
    """Kazimir's determined winged-hussar face: dark eyes, heavy furrowed brows, sculpted nose, closed lips,
    and sweeping upturned dark handlebar moustache."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.032, 0.015, -0.155), (0.077, 0.032, 0.015, -0.183), (0.074, 0.018, 0.012, -0.1855), (0.074, 0.008, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "wood_dark" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.190, 0.074), _at(ctx, sign * 0.128, -0.163, 0.088), 0.015 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.042, -0.090, -0.104), (0.0, -0.092, -0.106), (0.042, -0.090, -0.104)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.050), _at(ctx, x + sign * 0.034, -0.184, 0.044), _at(ctx, x + sign * 0.060, -0.166, 0.054), _at(ctx, x + sign * 0.034, -0.184, 0.036), _at(ctx, x, -0.196, 0.042), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.030), (0.018 * s, 0.008 * s, 0.015 * s), 6, 3, "wood_dark", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.030), (0.007 * s, 0.005 * s, 0.007 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.005), -0.205, 0.034), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.020, -0.198, 0.072), _at(ctx, sign * 0.130, -0.166, 0.090), 0.015 * s, 0.011 * s, sides=4, color="hair_black")
            sc._closed_lips(ctx, ((-0.044, -0.090, -0.104), (-0.020, -0.092, -0.108), (0.0, -0.090, -0.110), (0.020, -0.092, -0.108), (0.044, -0.090, -0.104)), ((-0.046, -0.102), (-0.022, -0.106), (0.0, -0.107), (0.022, -0.106), (0.046, -0.102)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Sweeping dark handlebar moustache curling upward at the tips!
            m_pts = (
                [_at(ctx, 0.0, -0.214, -0.062), _at(ctx, sign * 0.062, -0.212, -0.070), _at(ctx, sign * 0.128, -0.184, -0.090), _at(ctx, sign * 0.158, -0.166, -0.064)]
                if hq
                else [_at(ctx, 0.0, -0.206, -0.062), _at(ctx, sign * 0.088, -0.198, -0.080), _at(ctx, sign * 0.152, -0.168, -0.062)]
            )
            mb.path(m_pts, [0.022 * s, 0.024 * s, 0.017 * s, 0.008 * s] if hq else [0.022 * s, 0.020 * s, 0.009 * s], 5 if hq else 4, "hair_black", smooth=hq)
    # Dark hair tucked cleanly under the burgonet helmet.
    half = [(0, 0.118), (50, 0.095), (90, 0.025), (128, -0.085), (180, -0.135)] if hq else [(0, 0.115), (72, 0.050), (132, -0.088), (180, -0.135)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.004 if hq else 0.006, "hair_black")


def _kazimir_helm(ctx):
    """Polished silver Winged-Hussar burgonet helm: domed bowl with center comb, raised brow peak, hinged cheek
    guards, flared lobster-tail neck guard wrapping the back, upright crimson brush crest, and flowing white plume."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Silver burgonet bowl (head-relative).
        dome = [(0.224, 0.114), (0.234, 0.170), (0.202, 0.244), (0.126, 0.292), (0.0, 0.312)] if hq else [(0.230, 0.116), (0.212, 0.240), (0.0, 0.308)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.06, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in dome], 12 if hq else 7, lambda i, _j: "iron_light" if i == 0 else "silver", smooth=hq)
        # Raised curved front visor peak sitting cleanly above his stern black brows.
        v_rows = [(-0.184, 0.126, 0.118), (-0.252, 0.108, 0.148), (-0.272, 0.098, 0.154)] if hq else [(-0.188, 0.126, 0.120), (-0.264, 0.104, 0.152)]
        v_az = (-58, -29, 0, 29, 58) if hq else (-56, 0, 56)
        v_rings = [
            [_at(ctx, ry * 1.18 * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z + 0.010) for a in v_az]
            + [_at(ctx, ry * 1.18 * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z - 0.012) for a in reversed(v_az)]
            for ry, z, _ in v_rows
        ]
        _closed_solid(ctx, "head", v_rings, lambda i, _j: "iron_light" if i == len(v_rows) - 2 else "silver", smooth=False)
        # Flared silver lobster-tail neck guard wrapping cleanly around sides & back (zero hair poke-through).
        nt_rows = (
            [(0.105, 0.238, 0.250), (0.018, 0.258, 0.274), (-0.068, 0.280, 0.302), (-0.138, 0.302, 0.326)]
            if hq
            else [(0.105, 0.240, 0.252), (-0.025, 0.268, 0.288), (-0.135, 0.300, 0.324)]
        )
        nt_az = (-100, -66, -33, 0, 33, 66, 100) if hq else (-100, -50, 0, 50, 100)
        nt_in = (100, 0, -100)
        nt_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in nt_az]
            + [_at(ctx, rx * 0.84 * math.sin(math.radians(a)), ry * 0.84 * math.cos(math.radians(a)), z) for a in nt_in]
            for z, rx, ry in nt_rows
        ]
        _closed_solid(ctx, "head", nt_rings, lambda i, _j: "iron_light" if i % 2 else "silver", smooth=False)
        # Hinged silver cheek-guards with round pivot bosses.
        for sign in (1, -1):
            mb.box(_at(ctx, sign * 0.208, -0.044, -0.018), (0.036 * s, 0.118 * s, 0.185 * s), "silver")
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * 0.228, -0.038, 0.088), (sign * 1.0, 0.0, 0.0))):
                mb.lathe([(0.028 * s, -0.010 * s), (0.026 * s, 0.012 * s)], 6 if hq else 4, "iron_light", smooth=False)
        # Raised silver center comb + upright crimson brush crest + flowing white horsehair plume!
        mb.box(_at(ctx, 0.0, 0.005, 0.312), (0.056 * s, 0.285 * s, 0.072 * s), "silver", top_scale=0.72)
        c_pts = [
            _at(ctx, 0.0, -0.145, 0.320),
            _at(ctx, 0.0, -0.030, 0.432),
            _at(ctx, 0.0, 0.125, 0.422),
            _at(ctx, 0.0, 0.215, 0.318),
        ]
        mb.path(c_pts if hq else [c_pts[0], c_pts[1], c_pts[3]], [0.038 * s, 0.048 * s, 0.042 * s, 0.028 * s] if hq else [0.040 * s, 0.050 * s, 0.030 * s], 5 if hq else 4, "faction_a", smooth=False)
        # Flowing white horsehair tail arching higher behind the crimson brush.
        p_pts = [
            _at(ctx, 0.0, 0.065, 0.435),
            _at(ctx, 0.0, 0.225, 0.495),
            _at(ctx, 0.0, 0.335, 0.340),
            _at(ctx, 0.0, 0.355, 0.125),
        ]
        mb.path(p_pts if hq else [p_pts[0], p_pts[1], p_pts[3]], [0.044 * s, 0.076 * s, 0.064 * s, 0.026 * s] if hq else [0.046 * s, 0.076 * s, 0.030 * s], 6 if hq else 4, "enamel", smooth=hq)


def _kazimir_wings(ctx):
    """Towering twin Winged-Hussar dorsal wings: arched gilded-brass frames rising high above his helmet,
    mounted to his back harness and lined with lush overlapping white eagle feathers."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        mb.box(Vector((0.0, 0.205, 1.24)) * s, (0.28 * s, 0.090 * s, 0.26 * s), "iron")
        for sign in (1, -1):
            frame = [
                Vector((sign * 0.14, 0.24, 1.18)) * s,
                Vector((sign * 0.29, 0.27, 1.44)) * s,
                Vector((sign * 0.40, 0.29, 1.72)) * s,
                Vector((sign * 0.43, 0.30, 1.98)) * s,
                Vector((sign * 0.38, 0.31, 2.12)) * s,
            ]
            mb.path(frame if hq else [frame[0], frame[2], frame[4]], [0.028 * s, 0.026 * s, 0.024 * s, 0.020 * s, 0.012 * s] if hq else [0.028 * s, 0.024 * s, 0.014 * s], 5 if hq else 4, "gold", smooth=False)
            n = 10 if hq else 6
            for k in range(n):
                u = k / max(1, n - 1)
                idx = min(3, int(u * 4))
                t = (u * 4) - idx
                base = frame[idx].lerp(frame[idx + 1], t)
                length = (0.30 + 0.24 * math.sin(math.pi * (0.22 + 0.70 * u))) * s
                tip = base + Vector((sign * 0.56, 0.18, 0.72 - 0.48 * (1.0 - u))).normalized() * length
                mb.tube(base, tip, (0.056 - 0.010 * u) * s, 0.012 * s, 4, "enamel" if k % 2 == 0 else "cloud_shade", flat=1.45)


def _kazimir_pauldrons(ctx):
    """Rounded polished silver-steel Winged-Hussar pauldrons bordered in subtle gold trim."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.195, 0.145, 1.388, 1.305), (0.310, 0.180, 1.392, 1.258), (0.425, 0.192, 1.356, 1.202), (0.488, 0.182, 1.298, 1.150)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.018, low), (-deep, low + (top - low) * 0.66), (0.0, top), (deep, low + (top - low) * 0.66), (deep + 0.018, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.85, z - 0.022)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(
            ctx,
            ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings,
            rings,
            lambda i, j: "gold_dark" if (i == 0 and j == 2) else "gold" if (hq and i == len(rows) - 2 and j in (0, 4)) else "iron_light" if i % 2 else "silver",
        )


def feat_kazimir_hussar(ctx):
    """Winged Captain Kazimir Varga, from his portrait: towering twin gilded-frame feathered dorsal wings,
    silver burgonet helm with crimson brush crest and flowing white plume, upturned handlebar moustache,
    polished steel cuirass with gold trim, diagonal crimson officer sash with gold brooch, and cavalry boots."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"silver", "iron", "iron_light", "faction_a", "velvet", "leather", "leather_dark", "enamel", "cloud_shade", "hair_black", "skin_light"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Polished steel cuirass.
    chest = [(0.252, 0.184, 1.04), (0.284, 0.200, 1.15), (0.304, 0.196, 1.262), (0.242, 0.156, 1.335), (0.120, 0.108, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "silver")
    lower = sc._armada_shell(ctx, "spine", [(0.238, 0.176, 0.90), (0.252, 0.184, 1.10)], "iron_light")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # High armored gorget with crimson collar trim + gold chest filigree V.
    cs._laid(ctx, bone, on, [(1.35, -36, 36), (1.27, -28, 28)], 4 if hq else 3, "iron_light", 0.012 + up)
    for sign in (1, -1):
        run = [(sign * 42, 1.26), (sign * 18, 1.19), (0, 1.17)] if hq else [(sign * 42, 1.26), (0, 1.17)]
        pts = [(on(az, z, 0.020 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.016, 0.009, "gold", "gold_dark", 0.004)

    # Diagonal crimson officer sash draped from left shoulder (+X) down to right hip (-X) + gold brooch.
    sash_run = [(42, 1.30), (14, 1.18), (-16, 1.06), (-42, 0.94)] if hq else [(42, 1.30), (0, 1.12), (-42, 0.94)]
    sash_pts = [(on(az, z, 0.024 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in sash_run]
    with mb.bound_to("chest"):
        sc._armada_strap(ctx, sash_pts, 0.048, 0.014, "faction_a", "velvet", 0.005)
        at, out = on(32, 1.25, 0.030 + up)
        with mb.xf(sc._scrap_facing(ctx, at * s, out)):
            mb.lathe([(0.036, -0.008), (0.032, 0.014)], 7 if hq else 5, "gold", smooth=False)
    # Brown leather right-shoulder harness strap.
    strap_pts = [(on(-36, 1.33, 0.020 + up)[0] * s, on(-36, 1.33, 0.0)[1]), (on(-32, 1.08, 0.018 + up)[0] * s, on(-32, 1.08, 0.0)[1])]
    with mb.bound_to("chest"):
        sc._armada_strap(ctx, strap_pts, 0.024, 0.010, "leather", "leather_dark", 0.004)

    # Dark leather belt with gold buckle + flared armored hussar tasset skirt.
    sc._crew_belt(ctx, 0.260, 0.198, 0.198, 0.892, 0.956, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.208 if hq else -0.218, 0.924)) * s, (0.082 * s, 0.026 * s, 0.064 * s), "gold")
    skirt = [
        (0.246, 0.186, 0.186, 0.910, "hips", 16, 0.0),
        (0.298, 0.228, 0.232, 0.680, _stride_bone, 22, 0.008),
        (0.312, 0.240, 0.244, 0.610, _stride_bone, 24, 0.012),
    ]
    n_k = 12 if hq else 8
    sk_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, sk_rows, [k / (n_k - 1) for k in range(n_k)], 0.018, lambda i, _j, side: "gold" if side == "edge" or (hq and i == 1) else "faction_a" if side == "in" else "silver")

    # Silver vambraces & tall dark cavalry boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.068, 0.04), (0.098, 0.055), (0.098, 0.085), (0.084, 0.205)], (lambda i, _j: ("gold", "iron_light", "silver")[i]) if hq else "silver", lq=(0.04, 0.19, 0.106, 0.098))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.098, -0.02), (0.106, 0.015), (0.104, 0.06), (0.092, 0.25)], "leather_dark", lq=(-0.02, 0.25, 0.118, 0.108))

    _kazimir_pauldrons(ctx)
    _kazimir_wings(ctx)
    _kazimir_head(ctx)
    _kazimir_helm(ctx)


def _greta_head(ctx):
    """Horologist Greta Voss's warm wise face, silver-grey swept hair & tidy nape bun, peaked Alpine navy
    officer cap with gold gear badge, and ornate brass magnifying monocle loupe over her LEFT eye (+X)."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so chin never reads dark under her smile.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.24, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.032, 0.015, -0.155), (0.077, 0.032, 0.015, -0.183), (0.074, 0.018, 0.012, -0.1855), (0.074, 0.008, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "steel" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.026, -0.189, 0.078), _at(ctx, sign * 0.128, -0.163, 0.088), 0.010 * s, sides=3, color="hair_gray")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.042, -0.090, -0.098), (0.0, -0.092, -0.112), (0.042, -0.090, -0.098)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.050), _at(ctx, x + sign * 0.034, -0.184, 0.044), _at(ctx, x + sign * 0.060, -0.166, 0.056), _at(ctx, x + sign * 0.034, -0.184, 0.036), _at(ctx, x, -0.196, 0.042), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "steel", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.007 * s, 0.005 * s, 0.007 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.005), -0.205, 0.035), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.080), _at(ctx, sign * 0.128, -0.166, 0.090), 0.0095 * s, 0.007 * s, sides=4, color="hair_gray")
            sc._closed_lips(ctx, ((-0.044, -0.090, -0.096), (-0.022, -0.094, -0.112), (0.0, -0.090, -0.116), (0.022, -0.094, -0.112), (0.044, -0.090, -0.096)), ((-0.046, -0.092), (-0.022, -0.104), (0.0, -0.106), (0.022, -0.104), (0.046, -0.092)), "wood_red")
    # Silver-grey scalp + swept side waves + tidy low coiled chignon bun at her nape!
    half = [(0, 0.125), (46, 0.098), (86, 0.028), (126, -0.090), (180, -0.145)] if hq else [(0, 0.122), (70, 0.052), (128, -0.092), (180, -0.145)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.006 if hq else 0.008, "hair_gray")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            if hq:
                mb.path([_at(ctx, sign * 0.145, -0.118, 0.098), _at(ctx, sign * 0.196, -0.015, 0.068), _at(ctx, sign * 0.175, 0.108, 0.018)], [0.026 * s, 0.032 * s, 0.024 * s], 5, "hair_white", smooth=True)
        # Tidy coiled silver-grey bun tucked at the back nape.
        mb.sphere(_at(ctx, 0.0, 0.212, -0.025), (0.112 * s, 0.092 * s, 0.096 * s), 8 if hq else 5, 4 if hq else 3, "hair_white", smooth=hq)
        if hq:
            mb.sphere(_at(ctx, 0.0, 0.242, -0.025), (0.072 * s, 0.056 * s, 0.062 * s), 6, 3, "hair_gray", smooth=True)
        # Peaked Alpine navy officer cap (head-relative).
        cap_prof = [(0.226, 0.104), (0.232, 0.150), (0.278, 0.228), (0.258, 0.258), (0.0, 0.276)] if hq else [(0.232, 0.106), (0.274, 0.230), (0.0, 0.274)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.07, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in cap_prof], 12 if hq else 7, lambda i, _j: "eye_dark" if i == 0 else "faction_a", smooth=hq)
        # Gold cap cord across brow band.
        m = 12 if hq else 8
        cord = [_at(ctx, 0.228 * math.sin(math.pi * (k / m - 0.5)), -0.232 * math.cos(math.pi * (k / m - 0.5)), 0.134) for k in range(m + 1)]
        mb.path(cord, [0.013 * s] * (m + 1), 4, "gold")
        # Shiny dark peaked visor sitting cleanly above her brows!
        v_rows = [(-0.184, 0.114), (-0.268, 0.096), (-0.292, 0.088)] if hq else [(-0.188, 0.114), (-0.284, 0.092)]
        v_az = (-58, -29, 0, 29, 58) if hq else (-56, 0, 56)
        v_rings = [
            [_at(ctx, ry * 1.16 * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z + 0.008) for a in v_az]
            + [_at(ctx, ry * 1.16 * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z - 0.010) for a in reversed(v_az)]
            for ry, z in v_rows
        ]
        _closed_solid(ctx, "head", v_rings, "eye_dark", smooth=False)
        # Rear dark navy cap skirt wrapping down slightly behind ears (leaving the silver bun neatly visible below!).
        b_rows = [(0.112, 0.236, 0.246), (0.045, 0.228, 0.240), (0.005, 0.214, 0.226)] if hq else [(0.112, 0.238, 0.248), (0.010, 0.218, 0.228)]
        b_az = (-92, -46, 0, 46, 92) if hq else (-92, 0, 92)
        b_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in b_az]
            + [_at(ctx, rx * 0.80 * math.sin(math.radians(a)), ry * 0.80 * math.cos(math.radians(a)), z) for a in reversed(b_az)]
            for z, rx, ry in b_rows
        ]
        _closed_solid(ctx, "head", b_rings, "faction_a", smooth=hq)
        # Prominent golden clockwork gear badge mounted cleanly on the front of the officer cap crown!
        with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0.0, -0.304, 0.212), (0.0, -1.0, 0.28))):
            mb.lathe([(0.050 * s, -0.012 * s), (0.050 * s, 0.014 * s)], 8 if hq else 6, "gold", smooth=False)
            mb.sphere((0, 0, 0.016 * s), 0.020 * s, 5, 2, "brass", smooth=False)
        # Ornate brass magnifying monocle loupe over her LEFT eye (+X, viewer's right matching portrait!).
        m_at = _at(ctx, 0.078, -0.228, 0.032)
        with mb.xf(sc._scrap_facing(ctx, m_at, (0.20, -1.0, 0.04))):
            mb.lathe([(0.062 * s, -0.022 * s), (0.066 * s, 0.008 * s), (0.056 * s, 0.022 * s), (0.046 * s, 0.022 * s)] if hq else [(0.064 * s, -0.018 * s), (0.058 * s, 0.018 * s)], 10 if hq else 6, "gold", smooth=False)
            mb.sphere((0, 0, 0.020 * s), (0.046 * s, 0.046 * s, 0.014 * s), 8 if hq else 5, 2, "liftstone", smooth=hq)
            if hq:
                mb.sphere((-0.014 * s, 0.016 * s, 0.028 * s), 0.012 * s, 5, 2, "wind", smooth=False)
        # Side focus knob & diagonal brass arm anchoring monocle cleanly to outer cap peak.
        mb.tube(_at(ctx, 0.136, -0.210, 0.032), _at(ctx, 0.172, -0.198, 0.096), 0.011 * s, 0.009 * s, 4, "brass")
        if hq:
            mb.sphere(_at(ctx, 0.150, -0.212, 0.018), 0.020 * s, 6, 2, "gold_dark", smooth=False)


def _greta_halo(ctx):
    """Giant vertical spoked golden clock-face halo behind Greta's shoulders, mounted cleanly to a brass back bracket."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        # Brass mounting bracket + twin support struts.
        mb.box(Vector((0.0, 0.215, 1.24)) * s, (0.24 * s, 0.085 * s, 0.22 * s), "brass")
        for sign in (1, -1):
            mb.tube(Vector((sign * 0.08, 0.24, 1.28)) * s, Vector((sign * 0.24, 0.28, 1.20)) * s, 0.022 * s, 0.018 * s, 4, "gold_dark")
        center = Vector((0.0, 0.285, 1.58)) * s
        # Outer golden clock-ring.
        n_ring = 18 if hq else 12
        outer = [center + Vector((0.52 * math.cos(2 * math.pi * k / n_ring), 0.0, 0.52 * math.sin(2 * math.pi * k / n_ring))) * s for k in range(n_ring + 1)]
        mb.path(outer, [0.032 * s] * (n_ring + 1), 5 if hq else 4, "gold", smooth=False)
        if hq:
            inner = [center + Vector((0.39 * math.cos(2 * math.pi * k / 14), 0.0, 0.39 * math.sin(2 * math.pi * k / 14))) * s for k in range(15)]
            mb.path(inner, [0.016 * s] * 15, 4, "brass", smooth=False)
        # Radial clockwork spokes.
        spokes = 8 if hq else 6
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            p_end = center + Vector((0.50 * math.cos(a), 0.0, 0.50 * math.sin(a))) * s
            mb.tube(center, p_end, 0.015 * s, 0.012 * s, 4, "brass")
        # Small decorative accent side gears on HQ.
        if hq:
            for sign in (1, -1):
                g_at = center + Vector((sign * 0.50, 0.0, -0.22)) * s
                with mb.xf(sc._scrap_facing(ctx, g_at, (0.0, -1.0, 0.0))):
                    mb.lathe([(0.105 * s, -0.014 * s), (0.105 * s, 0.014 * s)], 8, "gold_dark", smooth=False)
                    mb.sphere((0, 0, 0.016 * s), 0.036 * s, 5, 2, "brass", smooth=False)


def _greta_pauldrons(ctx):
    """Gleaming warm antique-brass layered Alpine horologist shoulder pauldrons."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.190, 0.140, 1.385, 1.308), (0.305, 0.174, 1.388, 1.262), (0.415, 0.184, 1.352, 1.208), (0.472, 0.174, 1.298, 1.162)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.018, low), (-deep, low + (top - low) * 0.68), (0.0, top), (deep, low + (top - low) * 0.68), (deep + 0.018, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.85, z - 0.022)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(
            ctx,
            ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings,
            rings,
            lambda i, j: "gold_dark" if i == len(rows) - 2 and j in (0, 4) else "faction_c" if i == 1 else "brass" if i % 2 else "gold",
        )


def feat_greta_voss(ctx):
    """Horologist Greta 'Tick-Tock' Voss, from her portrait: peaked Alpine navy officer cap with gold gear badge,
    glowing brass magnifying monocle loupe over her left eye, silver-grey swept hair and low bun, giant spoked
    golden clock-face halo, double-breasted navy coat with gold piping and brass buttons, and brass pauldrons."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"faction_a", "navy", "cloth_black", "leather", "leather_dark", "hair_gray", "hair_white", "skin_light", "steel"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Tailored Alpine navy double-breasted coat.
    chest = [(0.228, 0.162, 1.04), (0.252, 0.178, 1.15), (0.270, 0.174, 1.262), (0.214, 0.140, 1.335), (0.106, 0.100, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "faction_a")
    lower = sc._armada_shell(ctx, "spine", [(0.218, 0.158, 0.90), (0.228, 0.162, 1.10)], "faction_a")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # High navy officer collar with gold piping + double-breasted gold trim & brass buttons.
    cs._laid(ctx, bone, on, [(1.35, -34, 34), (1.26, -26, 26)], 4 if hq else 3, "navy", 0.012 + up)
    for sign in (1, -1):
        run = [(sign * 28, 1.34), (sign * 18, 1.18), (sign * 14, 0.94)] if hq else [(sign * 28, 1.34), (sign * 14, 0.94)]
        pts = [(on(az, z, 0.020 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.014, 0.008, "gold", "gold_dark", 0.004)
        for z in ((1.20, 1.10, 1.00) if hq else (1.16, 1.00)):
            at, out = on(sign * 20, z, 0.014 + up)
            with mb.bound_to("chest"), mb.xf(sc._scrap_facing(ctx, at * s, out)):
                mb.lathe([(0.015, -0.004), (0.012, 0.008)], 5 if hq else 4, "gold", smooth=False)
        # Brown leather backpack harness straps running over shoulders.
        h_pts = [(on(sign * 36, 1.32, 0.018 + up)[0] * s, on(sign * 36, 1.32, 0.0)[1]), (on(sign * 34, 0.96, 0.016 + up)[0] * s, on(sign * 34, 0.96, 0.0)[1])]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, h_pts, 0.020, 0.009, "leather", "leather_dark", 0.004)
    # Small brass gear pin on her right chest (-X).
    if hq:
        at, out = on(-18, 1.24, 0.018)
        with mb.bound_to("chest"), mb.xf(sc._scrap_facing(ctx, at * s, out)):
            mb.lathe([(0.028, -0.005), (0.028, 0.009)], 7, "gold", smooth=False)

    # Dark leather belt with gold buckle + flared navy coat-skirt with gold-dark hem.
    sc._crew_belt(ctx, 0.238, 0.180, 0.180, 0.892, 0.954, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.188 if hq else -0.198, 0.923)) * s, (0.074 * s, 0.024 * s, 0.058 * s), "gold")
    skirt = [
        (0.228, 0.174, 0.174, 0.908, "hips", 16, 0.0),
        (0.298, 0.236, 0.244, 0.600, _stride_bone, 22, 0.010),
        (0.318, 0.254, 0.264, 0.510, _stride_bone, 24, 0.014),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, s_rows, [k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold_dark" if side == "edge" or (hq and i == 1) else "navy" if side == "in" else "faction_a")

    # Brass-trimmed sleeve cuffs & dark leather boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.062, 0.05), (0.088, 0.065), (0.086, 0.095), (0.076, 0.195)], (lambda i, _j: ("gold", "brass", "faction_a")[i]) if hq else "brass", lq=(0.05, 0.17, 0.094, 0.090))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.094, -0.02), (0.100, 0.01), (0.098, 0.05), (0.086, 0.23)], (lambda i, _j: ("brass", "leather_dark", "leather_dark")[i]) if hq else "leather_dark", lq=(-0.02, 0.23, 0.112, 0.102))

    _greta_pauldrons(ctx)
    _greta_halo(ctx)
    _greta_head(ctx)


# ---- Vittoria, Mei Ling and Soren: shared helpers ----------------------------------------------

def _closed_solid(ctx, bone, rings, color, smooth=False):
    """A closed solid through rings of scaled points. bone may be one name, or one for each ring. Always faces outward."""
    import character_styles as cs
    faces, first = ctx.mb.faces, len(ctx.mb.faces)
    cs._rook_solid(ctx.mb, [(bone if isinstance(bone, str) else bone[i], ring) for i, ring in enumerate(rings)], color)
    if smooth:
        faces[first:-2] = [(face, swatch, True) for face, swatch, _ in faces[first:-2]]


def _mask_y(x, z, lift):
    """How far forward a mask stands at head-relative (x, z): the skull's curve, but fuller towards the chin."""
    return -0.2 * math.sqrt(max(0.05, 1 - (x / 0.205) ** 2 - (z / (0.3 if z < 0 else 0.24)) ** 2)) - lift


def _sculpted_mask(ctx, rows, cuts, color, lift=0.012, smooth=False):
    """A mask over the face, closed behind. rows run from the brow to the chin: (z, half-width, how far each cut stands out).
    cuts are fractions of the half-width from the middle to the edge, and are mirrored."""
    rings = []
    for z, half, *push in rows:
        side = [(u * half, out) for u, out in zip(cuts, push)]
        front = [(-x, out) for x, out in side[:0:-1]] + side
        points = [Vector((x, _mask_y(x, z, lift) - out, z)) for x, out in front]
        back = [Vector((p.x * 0.9, p.y + 0.05, p.z)) for p in (points[-1], points[0])]
        rings.append([_at(ctx, *p) for p in points + back])
    _closed_solid(ctx, "head", rings, color, smooth)


def _almond(half, tall, n=10, tip=0.006):
    """An eye-shaped outline in local XY for a character's left eye, its outer corner (+x) a little higher."""
    points = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c = math.cos(a)
        points.append(Vector((half * c, tall * math.sin(a) * (1 - 0.25 * abs(c) ** 3) + tip * c, -0.0085 * c * c)))
    return points


def _shaped_loop(ctx, points, r, color, sides=3):
    """A closed wire through local points that lie roughly in XY."""
    import story_characters as sc
    was, ctx.s = ctx.s, 1.0
    try:
        sc._wire(ctx, points + points[:1], r, color, (0, 0, 1), sides)
    finally:
        ctx.s = was


def _hem_tears(ctx, n, tears):
    """Tears the hem of the _cloth_sheet with n columns that was built last: tears lift or drop each column's end in turn."""
    verts = ctx.mb.verts
    for k in range(2 * n):
        column = k if k < n else 2 * n - 1 - k
        verts[len(verts) - 2 * n + k].z += tears[column % len(tears)] * ctx.s


def _stride_bone(turn):
    """The low part of a closed robe follows the legs all round, so a heel kicked back stays under it."""
    return "thigh.L" if turn < 180 else "thigh.R"


def _lashed_eyes(ctx, brow):
    """LQ's eyes and brows. Each eye is one block that steps in to the iris and the pupil, with a dark lash line on top.
    brow is the (inner point, outer point, radius) of his or her left brow."""
    mb, s = ctx.mb, ctx.s
    with mb.bound_to("head"):
        for sign in (1, -1):
            steps = ((0.077, 0.036, 0.027, -0.15), (0.077, 0.036, 0.027, -0.198), (0.072, 0.021, 0.024, -0.2005), (0.072, 0.0095, 0.014, -0.203))
            rings = [[_at(ctx, sign * x + a * w, y, 0.028 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
            mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else ctx.hero.iris if i == 2 else "eye_white", caps=(False, True))
            (x0, y0, z0), (x1, y1, z1), thick = brow
            mb.tube(_at(ctx, sign * x0, y0, z0), _at(ctx, sign * x1, y1, z1), thick * s, sides=3, color=ctx.hero.brow_color)


def _inner_robe(ctx, rows, n, color):
    """A robe closed all round, so a stride never shows a leg. rows run from the hem up: (half-width, half-depth, z,
    whether it follows the legs)."""
    mb, s, first, bones = ctx.mb, ctx.s, len(ctx.mb.verts), []
    turns = [360 * (k + 0.5) / n for k in range(n)]
    with mb.bound_to("hips"):
        mb.loft([[Vector((rx * math.sin(math.radians(a)), -ry * math.cos(math.radians(a)), z)) * s for a in turns] for rx, ry, z, _legs in rows], color)
    for _rx, _ry, _z, legs in rows:
        bones += [_stride_bone(a) if legs else "hips" for a in turns]
    mb.vert_bones[first:] = bones


# ---- Vittoria Masque ---------------------------------------------------------------------------

def _vittoria_head(ctx):
    """The porcelain mask with its gold-rimmed eyes, her ears, and dark brown hair drawn back into a knot."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    white = "eye_white"
    hidden = sc._under_hair(ctx)
    sc._shed(ctx, ("head", "neck"), lambda q: hidden(q) or q.y < -0.12 * s)
    if hq:
        rows = [
            (0.135, 0.150, 0, 0, 0, 0, 0, 0), (0.082, 0.159, 0.006, 0.01, 0.019, 0.019, 0.01, 0),
            (0.052, 0.162, 0.014, 0.008, -0.001, -0.003, 0, 0), (0.012, 0.160, 0.026, 0.015, -0.002, -0.005, 0.001, 0), (-0.014, 0.156, 0.037, 0.022, 0.002, 0.003, 0.007, 0),
            (-0.042, 0.148, 0.047, 0.032, 0.008, 0.008, 0.009, 0), (-0.060, 0.140, 0.022, 0.016, 0.005, 0.005, 0.005, 0), (-0.078, 0.131, 0.006, 0.004, 0.003, 0.003, 0.001, 0),
            (-0.104, 0.116, 0.011, 0.01, 0.006, 0.001, 0, 0), (-0.13, 0.099, 0.001, 0.001, 0.001, 0, 0, 0), (-0.165, 0.074, 0.014, 0.013, 0.008, 0.002, 0, 0), (-0.206, 0.034, 0.011, 0.01, 0.007, 0.003, 0, 0)]
        _sculpted_mask(ctx, rows, (0, 0.1, 0.24, 0.48, 0.74, 1), white, smooth=True)
        with mb.bound_to("head"):
            lips = ((-0.044, -0.096, -0.1), (-0.024, -0.092, -0.115), (-0.008, -0.0895, -0.1235), (0.008, -0.0895, -0.1235), (0.024, -0.092, -0.115), (0.044, -0.096, -0.1))
            stations = [[_at(ctx, x, _mask_y(x, z, 0.018) - 0.011 * (1 - (x / 0.05) ** 2), z) for z in (top, low)] for x, top, low in lips]
            sc._cr_sheet(ctx, stations, "hair_white", 0.016)
            seam = [_at(ctx, x, _mask_y(x, z, 0.02) - 0.0115 * (1 - (x / 0.05) ** 2), z) for x, z in ((-0.046, -0.098), (-0.022, -0.105), (0, -0.103), (0.022, -0.105), (0.046, -0.098))]
            sc._wire(ctx, seam, [0.0012, 0.0024, 0.0026, 0.0024, 0.0012], "rock", (0, -1, 0))
            for sign in (1, -1):
                at = _at(ctx, sign * 0.08, _mask_y(0.08, 0.03, 0.006), 0.03)
                turn = [Vector((sign * p.x, p.y, p.z)) for p in _almond(0.05, 0.0265, 8)][::sign]
                with mb.xf(sc._scrap_facing(ctx, at, (sign * 0.34, -1, 0))):
                    mb.plate([Vector((p.x, p.y, 0.001)) for p in turn], 0.006, "eye_dark")
                    mb.sphere((0, 0.001, 0.002), (0.043, 0.0205, 0.0115), 8, 3, "eye_white")
                    mb.sphere((-sign * 0.006, 0.001, 0.009), (0.0185, 0.0195, 0.0075), 7, 3, ctx.hero.iris)
                    mb.sphere((-sign * 0.006, 0.001, 0.0145), (0.009, 0.0105, 0.004), 6, 2, "eye_dark")
                    _shaped_loop(ctx, [p * 1.1 + Vector((0, 0, 0.005)) for p in turn], [0.0078] * 9, "gold")
    else:
        rows = [(0.135, 0.15, 0, 0, 0), (0.08, 0.158, 0.006, 0.008, 0), (0.01, 0.158, 0.008, 0, 0), (-0.05, 0.146, 0.008, 0.008, 0), (-0.13, 0.1, 0.008, 0.004, 0), (-0.206, 0.036, 0.01, 0.006, 0)]
        _sculpted_mask(ctx, rows, (0, 0.5, 1), white, 0.006)
        _lashed_eyes(ctx, ((0.03, -0.194, 0.078), (0.13, -0.163, 0.086), 0.012))
        with mb.bound_to("head"):
            for sign in (1, -1):
                mb.box(_at(ctx, sign * 0.079, -0.184, 0.029), (0.092 * s, 0.026 * s, 0.075 * s), "gold")
            mb.tube(_at(ctx, 0, -0.19, 0.05), _at(ctx, 0, -0.216, -0.05), 0.01 * s, 0.028 * s, sides=3, color=white)
            mb.box(_at(ctx, 0, -0.194, -0.106), (0.07 * s, 0.022 * s, 0.022 * s), "hair_white")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
    half = [(0, 0.15), (60, 0.13), (72, 0.062), (92, 0.056), (116, -0.05), (180, -0.13)] if hq else [(0, 0.15), (62, 0.1), (90, 0.056), (120, -0.06), (180, -0.13)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.01 if hq else 0.018) + 0.008 * min(1.0, 3 * u), "hair_brown")
    tones = ("hair_brown", "wood_mid", "wood_dark")
    side = lambda az, z, lift, w: sc._groom_side(ctx, az, z, lift, w)  # noqa: E731
    locks = [([side(sign * 72, 0.1, 0.008, 0.028), side(sign * 106, 0.07, 0.024, 0.042), side(sign * 146, 0.035, 0.028, 0.042), side(sign * 172, 0.01, 0.03, 0.02)], int(sign > 0), sign, False) for sign in (1, -1)]
    sc._wound_locks(ctx, locks, tones, 0.016, 1.3)
    with mb.bound_to("head"):
        if hq:
            mb.sphere(_at(ctx, 0, 0.222, 0.004), (0.074 * s, 0.05 * s, 0.062 * s), 7, 4, "hair_brown")
        else:
            mb.box(_at(ctx, 0, 0.225, 0.004), (0.11 * s, 0.08 * s, 0.1 * s), "hair_brown")


def _vittoria_plume(ctx, control, wide, tones):
    """One long, curling feather through head-relative points: two vanes of (left, right, back) colour either side of a pale
    quill, with a split, ragged edge."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 11 if hq else 5
    run = [_at(ctx, *p) for p in sc._cr_curve(control, n)]
    shape = (0.14, 0.66, 0.8, 1.06, 0.88, 1.12, 0.88, 1.0, 0.7, 0.4, 0.03) if hq else (0.2, 0.95, 1.1, 0.95, 0.05)
    left, right, back = tones
    rings, spine, facing = [], [], Vector((-0.5, -0.85, 0.3)).normalized()
    for i, p in enumerate(run):
        along = (run[min(i + 1, n - 1)] - run[max(i - 1, 0)]).normalized()
        out = (facing - along * facing.dot(along)).normalized()
        side = along.cross(out) * wide * shape[i] * s
        sweep = along * wide * shape[i] * 0.4 * s  # The barbs lean towards the tip.
        ridge = 0.018 * max(0.3, shape[i]) * s
        rings.append([p + side + sweep, p + out * ridge, p - side + sweep, p - out * ridge * 0.6])
        spine.append(p + out * ridge * 1.05)
    with mb.bound_to("head"):
        _closed_solid(ctx, "head", rings, lambda _i, j: (left, right, back, back)[j])
        if hq:
            sc._wire(ctx, spine[::2], [0.0075 * (1 - 0.18 * i) for i in range(6)], "canvas", facing)


def _vittoria_hat(ctx):
    """Her black tricorne: a soft round crown, a brim that curls up between three long corners with gold all along its edge,
    and a gold gear at the front right that pins three curling feathers."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    corners = ((30, 0.352, 0.15), (150, 0.35, 0.16), (266, 0.4, 0.14))
    walls = {90: 0.285, 208: 0.275, 328: 0.296}
    n = 18 if hq else 9
    rings = [[] for _ in range(7)]
    for k in range(n):
        az = 30 + k * 360 / n
        near = min(corners, key=lambda c: abs((az - c[0] + 180) % 360 - 180))
        top = walls[min(walls, key=lambda c: abs((az - c + 180) % 360 - 180))]
        c = abs(math.cos(math.radians(1.5 * (az - near[0])))) ** 1.5
        reach, high = 0.29 + (near[1] - 0.29) * c, top + (near[2] - top) * c
        a = math.radians(az)
        fold, low = 0.268 + 0.06 * c, 0.118 + 0.006 * c
        for ring, (r, z) in zip(rings, ((0.185, 0.112), (fold, low), (fold + 0.024, low + (high - low) * 0.42), (reach + 0.004, high - (0.022 if hq else 0.03)), (reach + 0.006, high), (reach - 0.018, high - 0.004) if hq else (reach - 0.03, high - 0.022), (0.18, 0.15))):
            ring.append(Vector((r * math.sin(a), 0.01 - r * math.cos(a), z)))
    tilt = Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, 0.12)) @ Matrix.Rotation(math.radians(-4), 4, "Y") @ Matrix.Rotation(math.radians(-3), 4, "X") @ Matrix.Translation((0, 0, -0.12))
    with mb.bound_to("head"), mb.xf(tilt):
        mb.loft(rings if hq else rings[:2] + rings[3:], lambda i, _j: "gold" if i in ((3, 4) if hq else (2, 3)) else "cloth_black", caps=(False, False))
        mb.lathe([(0.205, 0.13), (0.2, 0.22), (0.165, 0.288), (0.08, 0.322)] if hq else [(0.21, 0.13), (0.185, 0.25), (0.08, 0.32)], 11 if hq else 7, "cloth_black", smooth=hq)
    badge, out = tilt @ Vector((-0.168, -0.262, 0.2)), Vector((-0.55, -1, 0.12))
    with mb.bound_to("head"):
        sc._crown_gear(ctx, badge + out.normalized() * 0.008 * s, out, 0.064 if hq else 0.07, 9 if hq else 7, fine=hq)
        if not hq:  # The gear's dark hub, one flat facet.
            with mb.xf(sc._scrap_facing(ctx, badge + out.normalized() * 0.008 * s, out)):
                hub = [mb._push(Vector((x, y, 0.0145))) for x, y in ((0.03, 0), (0, 0.03), (-0.03, 0), (0, -0.03))]
                mb.faces += [((hub[0], hub[1], hub[2]), "leather", False), ((hub[0], hub[2], hub[3]), "leather", False)]
    for control, tones in (
            (((-0.13, -0.22, 0.24), (-0.17, -0.12, 0.38), (-0.26, 0.03, 0.485), (-0.385, 0.16, 0.47), (-0.47, 0.25, 0.345)), ("velvet", "faction_a", "velvet")),
            (((-0.19, -0.23, 0.2), (-0.32, -0.16, 0.255), (-0.455, -0.05, 0.2), (-0.53, 0.04, 0.04), (-0.505, 0.09, -0.13)), ("faction_a", "faction_c", "faction_c")),
            (((-0.17, -0.25, 0.22), (-0.26, -0.18, 0.355), (-0.39, -0.07, 0.405), (-0.52, 0.04, 0.32), (-0.575, 0.11, 0.15)), ("liftstone_dark", "liftstone_dark", "liftstone_dark"))):
        _vittoria_plume(ctx, control, 0.062, tones)


def feat_vittoria_masque(ctx):
    """Vittoria Masque, the Venetian duelist, from her portrait: a white porcelain face with gold-rimmed eyes, a gold-edged
    black tricorne with three curling feathers, and a deep burgundy cloak with a tall flared collar, clasped with a gold cord
    over a brocade doublet, a dark waistcoat and a gold-edged coat."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"velvet", "cloth_black", "leather_dark", "liftstone_dark", "faction_a", "faction_b", "faction_c", "skin_light", "hair_brown", "wood_mid", "wood_dark", "enamel"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # ---- The coat, the waistcoat and the doublet.
    chest = [(0.232, 0.168, 1.04), (0.258, 0.182, 1.15), (0.276, 0.178, 1.262), (0.215, 0.14, 1.335), (0.108, 0.1, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "velvet")
    lower = sc._armada_shell(ctx, "spine", [(0.222, 0.162, 0.9), (0.23, 0.166, 1.1)], "velvet")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.006
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731
    front = [(1.25, 38), (1.15, 34), (1.075, 32), (0.98, 30), (0.91, 28)] if hq else [(1.25, 40), (1.075, 34), (0.91, 30)]
    cs._laid(ctx, bone, on, [(z, -a, a) for z, a in front], 3, "leather_dark", 0.008 + up)
    cs._laid(ctx, "chest", upper, [(1.365, -46, 46), (1.29, -38, 38), (1.2, -22, 22), (1.115, -4, 4)] if hq else [(1.365, -46, 46), (1.27, -34, 34), (1.12, -4, 4)], 5 if hq else 3, "gold_dark", 0.016 + up)
    with mb.bound_to("chest"):
        # The doublet's standing collar.
        mb.lathe([(r * s, z * s) for r, z in ((0.118, 1.33), (0.106, 1.38), (0.112, 1.412)) if hq or r > 0.107], 9 if hq else 6, lambda i, _j: "gold" if i == 1 else "gold_dark", smooth=False)
    for sign in (1, -1):
        first = len(mb.verts)
        with mb.bound_to("chest"):
            sc._syndicate_piping(ctx, [on(sign * a, z, 0.008 + up)[0] for z, a in front], 0.0085, "gold")
        cs._rebind(mb, first, lambda q: "chest" if q.z > 1.07 * s else "spine")
        if hq:
            with mb.bound_to("chest"):
                sc._syndicate_piping(ctx, [upper(sign * a, z, 0.017)[0] for z, a in ((1.36, 46), (1.29, 38), (1.2, 22), (1.115, 4))], 0.006, "gold")
    buttons = ([(0, 1.085), (0, 1.02), (0, 0.96)] if hq else [(0, 1.04), (0, 0.97)]) + ([(-46, 1.13), (46, 1.13)] if hq else [])
    for az, z in buttons:
        at, out = on(az, z, 0.01 + up)
        with mb.bound_to(bone(z)), mb.xf(sc._scrap_facing(ctx, at, out)):
            mb.lathe([(0.0165, -0.006), (0.01, 0.011)], 5 if hq else 4, "gold", smooth=False)
    if hq:
        with mb.bound_to("chest"):
            for sign in (1, -1):
                at, out = upper(sign * 13, 1.285, 0.018)
                sc._filigree(ctx, at, out, ((0.0, 0.0, 0.036, 90 + sign * 90, sign),), 0.0055, 8)

    sc._shed(ctx, ("chest", "spine"), lambda q: q.y > 0.09 * s and q.z < 1.34 * s)  # The cloak covers her back.

    # ---- The skirts of the coat, her belt, cuffs and boot tops.
    coat = [(0.224, 0.166, 0.166, 0.95, "hips", 13, 0), (0.262, 0.2, 0.2, 0.78, "hips", 18, 0.006), (0.292, 0.228, 0.232, 0.6, sc._skirt_bone, 23, 0.01), (0.294, 0.23, 0.234, 0.58, sc._skirt_bone, 23, 0.01)]
    us = [0, 0.03] + [0.03 + 0.94 * k / 9 for k in range(1, 9)] + [0.97, 1] if hq else [0, 0.036, 0.34, 0.66, 0.964, 1]
    last = len(us) - 2
    coat = [coat[0], *coat[2:]]
    sc._cloth_sheet(ctx, coat, us, 0.016, lambda i, j, side: "gold" if side == "edge" or j in (0, last) or i == len(coat) - 2 else "velvet")
    sc._crew_belt(ctx, 0.238, 0.178, 0.178, 0.895, 0.94, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.186 if hq else -0.196, 0.917)) * s, (0.066 * s, 0.022 * s, 0.056 * s), "gold")
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.06, 0.085), (0.09, 0.09), (0.09, 0.108), (0.08, 0.2)], (lambda i, _j: "gold" if i < 2 else "velvet") if hq else "gold", lq=(0.08, 0.13, 0.093, 0.093))
        sc._crew_cuff(ctx, f"shin.{side}", [(0.08, -0.03), (0.1, -0.02), (0.086, 0.055)], "leather_dark")

    # ---- The cloak: a long fall down her back, and a layer over both shoulders that moves with her arms.
    back = [(0.25, 0.1, 0.185, 1.31, "chest", 122, 0), (0.285, 0.1, 0.236, 1.06, "chest", 114, 0.01), (0.33, 0.1, 0.285, 0.78, "hips", 110, 0.018), (0.372, 0.1, 0.33, 0.47, "hips", 106, 0.024)]
    n = 10 if hq else 6
    sc._cloth_sheet(ctx, back if hq else [back[0], *back[2:]], [k / (n - 1) for k in range(n)], 0.018, lambda _i, _j, _side: "velvet")
    cape = [(0.12, 0.112, 0.125, 1.39, "chest", 34, 0), (0.225, 0.17, 0.175, 1.365, "chest", 30, 0.002), (0.325, 0.206, 0.214, 1.285, sc._mantle_bone, 30, 0.006), (0.392, 0.232, 0.248, 1.16, sc._mantle_bone, 34, 0.012), (0.425, 0.24, 0.275, 1.02, sc._mantle_bone, 42, 0.018)]
    n = 14 if hq else 8
    sc._cloth_sheet(ctx, cape if hq else [cape[0], cape[1], cape[2], cape[4]], [k / (n - 1) for k in range(n)], 0.018, lambda _i, _j, _side: "velvet")
    sc._armada_collar(ctx, (0.15, 1.345), (0.285, 1.49), 37, "velvet", "gold", "velvet", -0.03, 10 if hq else 6)
    with mb.bound_to("chest"):
        clasps = [Vector((sign * 0.135, -0.208 if hq else -0.222, 1.292)) * s for sign in (1, -1)]
        for at, sign in zip(clasps, (1, -1)):
            with mb.xf(sc._scrap_facing(ctx, at, (sign * 0.3, -1, 0.25))):
                mb.lathe([(0.034, -0.02), (0.037, 0.008), (0.015, 0.026)] if hq else [(0.038, -0.02), (0.022, 0.024)], 7 if hq else 4, "gold", smooth=False)
        a, b = clasps
        for drop, r in ((0.045, 0.0095), (0.066, 0.008)) if hq else ((0.055, 0.012),):
            sag = [a, a.lerp(b, 0.22) + Vector((0, -0.016, -drop * 0.75)) * s, a.lerp(b, 0.5) + Vector((0, -0.022, -drop)) * s, a.lerp(b, 0.78) + Vector((0, -0.016, -drop * 0.75)) * s, b]
            sc._armada_cord(ctx, sag if hq else sag[::2], r, 9)
    _vittoria_head(ctx)
    _vittoria_hat(ctx)


# ---- Mei Ling ----------------------------------------------------------------------------------

def _mei_fans(ctx):
    """Two great paper fans standing open behind her head: real zigzag pleats, red and ivory, with a gold edge and gold end
    sticks. They sweep back a little towards their outer ends, so they show from the side too."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    pleats = 10 if hq else 6
    for sign in (1, -1):
        def spot(turn, r, push):
            a = math.radians(turn)
            x, z = 0.035 + r * math.sin(a), 0.03 + r * math.cos(a)
            return _at(ctx, sign * x, 0.135 + 0.2 * max(0.0, x - 0.1) + push, z)
        rings = []
        for k in range(pleats + 1):
            turn, fold = 7 + 91 * k / pleats, (0.019 if hq else 0.022) * (1 if k % 2 else -1)
            tip = 0.475 if k % 2 == 0 else 0.445
            reach = (tip, tip - 0.026, 0.33, 0.13) if hq else (tip, 0.14)
            front = [spot(turn, r, fold * min(1.0, r / 0.4) - 0.006) for r in reach]
            rings.append(front + [spot(turn, r, fold * min(1.0, r / 0.4) + 0.006) for r in (reach[-1], reach[0])])

        def paint(k, j):
            if hq and j in (0, 5):
                return "gold"
            swap = hq and j == 2
            return "faction_a" if (k + swap) % 2 == 0 else "enamel"
        _closed_solid(ctx, "head", rings, paint)
        with mb.bound_to("head"):
            for turn in (5, 100):
                mb.tube(spot(turn, 0.1, 0), spot(turn, 0.5, 0), 0.011 * s, 0.018 * s, sides=4, color="gold")


def _mei_hair(ctx):
    """Glossy black hair parted in the middle and swept up over full sides into a high bun with a gold band, with loose locks
    down to her jaw."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_black", "cloth_black", "eye_dark") if hq else ("hair_black", "cloth_black", "hair_black")
    half = [(0, 0.172), (24, 0.15), (44, 0.112), (60, 0.055), (76, -0.03), (108, -0.105), (180, -0.145)] if hq else [(0, 0.168), (40, 0.12), (70, 0.02), (110, -0.105), (180, -0.15)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.01 if hq else 0.02) + 0.03 * min(1.0, 3 * u), "hair_black")

    def lock(sign, *points):
        """Swept back from the parting or the temple, round the side of her head and up towards the bun."""
        return [sc._groom_side(ctx, sign * az, z, lift, w) for az, z, lift, w in points]
    locks = []
    for sign in (1, -1):
        locks += [
            (lock(sign, (3, 0.176, 0.014, 0.016), (36, 0.146, 0.05, 0.036), (78, 0.115, 0.058, 0.044), (128, 0.165, 0.05, 0.028)), 0, -sign, True),
            (lock(sign, (4, 0.199, 0.03, 0.018), (46, 0.182, 0.055, 0.034), (100, 0.176, 0.058, 0.036), (150, 0.2, 0.05, 0.02)), 1, -sign, False),
            (lock(sign, (54, 0.085, 0.01, 0.02), (82, 0.045, 0.054, 0.046), (116, 0.075, 0.056, 0.05), (152, 0.155, 0.048, 0.026)), 1, -sign, False),
            (lock(sign, (68, 0.005, 0.01, 0.022), (92, -0.03, 0.05, 0.048), (124, -0.005, 0.052, 0.054), (160, 0.1, 0.048, 0.03)), 0, -sign, True),
            (lock(sign, (96, -0.085, 0.012, 0.022), (122, -0.09, 0.04, 0.044), (150, -0.06, 0.046, 0.05), (172, 0.05, 0.046, 0.03)), 1, -sign, False)]
    if hq:
        locks.append((lock(1, (180, -0.135, 0.012, 0.05), (180, -0.05, 0.046, 0.07), (180, 0.08, 0.048, 0.06), (180, 0.17, 0.044, 0.03)), 0, 1, False))
    sc._wound_locks(ctx, locks, tones, 0.024, 1.3)
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.115, 0.298), (0.092 * s, 0.088 * s, 0.07 * s), 7 if hq else 5, 4 if hq else 3, "hair_black", smooth=hq)
        with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0, 0.104, 0.242), (0, 0.32, 0.95))):
            mb.lathe([(0.086, -0.018), (0.084, 0.018)], 9 if hq else 6, "gold", smooth=False)
        bun = [([(-0.092, 0.07, 0.27, 0.016), (-0.066, 0.05, 0.345, 0.034), (0.02, 0.07, 0.374, 0.04), (0.085, 0.135, 0.33, 0.026), (0.088, 0.18, 0.28, 0.008)], 1, 1),
               ([(0.09, 0.06, 0.27, 0.016), (0.056, 0.03, 0.33, 0.034), (-0.03, 0.03, 0.34, 0.034), (-0.092, 0.09, 0.3, 0.012)], 0, -1),
               ([(0.05, 0.19, 0.27, 0.014), (0.0, 0.205, 0.32, 0.036), (-0.07, 0.165, 0.335, 0.032), (-0.095, 0.1, 0.3, 0.01)], 0, 1)]
        for run, lit, side in bun if hq else ():
            sc._vane_lock(ctx, run, 5, 0.024, lit, side, 1.3, tones)
        loose = [([(0.118, -0.156, 0.108, 0.01), (0.178, -0.146, 0.045, 0.02), (0.2, -0.13, -0.045, 0.019), (0.178, -0.142, -0.13, 0.013), (0.206, -0.15, -0.2, 0.002)], 1, 1),
                 ([(-0.118, -0.156, 0.108, 0.01), (-0.182, -0.144, 0.04, 0.02), (-0.204, -0.128, -0.05, 0.019), (-0.184, -0.14, -0.14, 0.013), (-0.212, -0.148, -0.215, 0.002)], 0, -1),
                 ([(-0.205, -0.07, 0.0, 0.01), (-0.25, -0.066, -0.075, 0.012), (-0.234, -0.075, -0.15, 0.009), (-0.285, -0.08, -0.2, 0.002)], 0, -1)]
        for run, lit, side in loose if hq else loose[:2]:
            sc._vane_lock(ctx, run, 5 if hq else 4, 0.016, lit, side, 1.5, tones)


def _mei_face(ctx):
    """A calm, warm face: winged lashes over red-brown eyes and a slight smile."""
    import story_characters as sc
    mb, s = ctx.mb, ctx.s
    if not ctx.hq:
        # The shared LQ jaw slopes back under the mouth, and in its own shade looks like a beard. Bring her chin forward.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.3, -0.166 * s, 1.372 * s))
        _lashed_eyes(ctx, ((0.034, -0.194, 0.09), (0.128, -0.166, 0.095), 0.01))
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        if ctx.hq:
            for sign in (1, -1):
                x = sign * 0.078
                mb.plate([_at(ctx, x + sign * 0.028, -0.184, 0.056), _at(ctx, x + sign * 0.049, -0.178, 0.044), _at(ctx, x + sign * 0.072, -0.163, 0.072)], 0.006 * s, "eye_dark")
            sc._closed_lips(ctx, ((-0.045, -0.0885, -0.0925), (-0.025, -0.0925, -0.112), (-0.008, -0.0895, -0.1205), (0.008, -0.0895, -0.1205), (0.025, -0.0925, -0.112), (0.045, -0.0885, -0.0925)), ((-0.05, -0.0885), (-0.024, -0.1015), (0.0, -0.1035), (0.024, -0.1015), (0.05, -0.0885)), "wood_red")
        else:
            sc._armada_mouth(ctx, ((-0.042, -0.09, -0.096), (0.0, -0.094, -0.118), (0.042, -0.09, -0.096)), "wood_red")


def _mei_ornaments(ctx, upper):
    """The twisted gold cord across her chest: a flower knot and a tassel at her right, and a little lit lantern at her left."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    up = 0.03 if hq else 0.036
    knot, out = upper(-31, 1.215, up)
    hook = upper(33, 1.275, up)[0]
    with mb.bound_to("chest"):
        sc._armada_cord(ctx, [upper(a, z, up)[0] for a, z in ((-44, 1.365), (-39, 1.3), (-31, 1.215))] if hq else [upper(-44, 1.36, up)[0], knot], 0.0105 if hq else 0.013, 8)
        for drop in (0.0, 0.03) if hq else (0.012,):
            swag = [knot, upper(-14, 1.165 - drop, up)[0], upper(8, 1.155 - drop, up)[0], upper(24, 1.2 - drop * 0.6, up)[0], hook]
            sc._armada_cord(ctx, swag if hq else [knot, upper(0, 1.15, up)[0], hook], 0.0095 if hq else 0.013, 9)
        with mb.xf(sc._scrap_facing(ctx, knot + out * 0.008 * s, out)):
            if hq:
                for k in range(5):
                    a = math.radians(90 + 72 * k)
                    along, across = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
                    _shaped_loop(ctx, [along * r + across * w for r, w in ((0.004, 0), (0.026, 0.013), (0.04, 0), (0.026, -0.013))], [0.0058] * 5, "gold")
                mb.sphere((0, 0, 0.006), (0.012, 0.012, 0.009), 5, 2, "gold_dark", smooth=False)
            else:
                mb.lathe([(0.036, -0.006), (0.022, 0.016)], 5, "gold", smooth=False)
        end = knot + Vector((0, -0.006, -0.05)) * s
        if hq:
            mb.tube(end + Vector((0, 0, 0.018)) * s, end - Vector((0, 0, 0.012)) * s, 0.013 * s, 0.017 * s, sides=5, color="gold_dark")
        mb.tube(end - Vector((0, 0, 0.008)) * s, end - Vector((0, 0.004, 0.092)) * s, 0.012 * s, 0.024 * s, sides=6 if hq else 4, color="gold")
        # The lantern hangs clear of the robe.
        with mb.xf(Matrix.Translation(hook + Vector((0, -0.024, -0.062)) * s) @ Matrix.Scale(s, 4)):
            body = [(0.018, -0.052), (0.02, -0.042), (0.046, -0.018), (0.046, 0.018), (0.02, 0.042), (0.018, 0.052)] if hq else [(0.022, -0.046), (0.054, 0.0), (0.022, 0.046)]
            mb.lathe(body, 8 if hq else 6, lambda i, j: "gold" if hq and i in (0, 4) else "ember" if j % 2 else "gem_red", smooth=False)
            if hq:
                mb.tube((0, 0, 0.045), (0, 0.016, 0.075), 0.005, sides=3, color="gold")
            mb.tube((0, 0, -0.048), (0, 0, -0.088), 0.005, 0.012, sides=4 if hq else 3, color="gold")


def feat_mei_ling(ctx):
    """Mei Ling, the origami wind-mage, from her portrait: two great pleated paper fans behind a high black bun, a deep red
    robe with a tall, flared, gold-edged collar and jutting shoulder pieces over crossed white and gold, a wide brocade sash,
    and a gold cord with a knot, a tassel and a lit lantern."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    red, dark, gold = "faction_a", "velvet", "gold"
    mb.plain = set(mb.plain) | {red, dark, "enamel", "cloth_black", "skin_light", "wood_red", "leather_dark", "hair_black"}
    sc._shed(ctx, ("chest", "spine", "thigh.L", "thigh.R"))
    sc._under_belt(ctx)
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)

    # ---- The robe, the white one under it, and the crossed brocade lapels.
    chest = [(0.22, 0.158, 1.04), (0.246, 0.176, 1.15), (0.266, 0.172, 1.262), (0.205, 0.135, 1.335), (0.1, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], red)
    up = 0.0 if hq else 0.006
    cs._laid(ctx, "chest", upper, [(1.375, -50, 50), (1.335, -45, 45), (1.262, -38, 38), (1.15, -26, 26)] if hq else [(1.375, -52, 52), (1.262, -36, 36), (1.16, -18, 18)], 5 if hq else 3, "enamel", 0.007 + up)
    # Her bare throat.
    cs._laid(ctx, "chest", upper, [(1.383, -34, 34), (1.33, -20, 20), (1.275, -3, 3)] if hq else [(1.383, -34, 34), (1.275, -5, 5)], 5 if hq else 3, "skin_light", 0.011 + up)
    for sign, lift in ((-1, 0.016), (1, 0.023)) if hq else ((-1, 0.022), (1, 0.03)):  # Her left side closes over the right.
        rows = [(1.375, 34, 58), (1.335, 24, 51), (1.262, 9, 39), (1.15, -10, 22), (1.06, -24, 8)] if hq else [(1.375, 27, 58), (1.262, 5, 42), (1.06, -24, 14)]
        cs._laid(ctx, "chest", upper, [(z, sign * a, sign * b) for z, a, b in rows], 3, "gold_dark", lift + up)
        with mb.bound_to("chest"):
            for edge in (1, 2) if hq else ():
                sc._syndicate_piping(ctx, [upper(sign * row[edge], row[0], lift + up)[0] for row in rows], 0.006, gold)
            if hq:
                for (z, a, b), flip in zip(rows[2:3], (1,)):
                    at, out = upper(sign * (a + b) / 2, z - 0.035, lift + 0.002)
                    sc._filigree(ctx, at, out, ((0, 0, 0.024, 90, flip * sign),), 0.005, 8)

    # ---- The sash.
    sash = [(0.24, 0.178, 0.895), (0.243, 0.18, 0.917), (0.252, 0.187, 1.085), (0.25, 0.185, 1.107)]
    waist = sc._armada_shell(ctx, "spine", sash, lambda i, _az: "gold_dark" if i == 1 else gold)
    with mb.bound_to("spine"):
        band = [waist(a, 1.0, 0.004)[0] for a in (range(-90, 271, 30))] if hq else []
        if hq:
            sc._syndicate_piping(ctx, band, 0.01, dark)
        if hq:
            for az, start, flip in ((-22, 0, 1), (22, 180, -1)):
                at, out = waist(az, 1.045, 0.002)
                sc._filigree(ctx, at, out, ((0, 0, 0.026, start, flip),), 0.0055, 7)
        at, out = waist(0, 1.0, 0.012)
        with mb.xf(sc._scrap_facing(ctx, at, out)):
            mb.lathe([(0.032, -0.01), (0.018, 0.014)], 6 if hq else 4, dark, smooth=False)

    # ---- The split skirt over a closed ivory robe.
    n = 10 if hq else 7
    inner = [(0.318, 0.262, 0.15, True), (0.312, 0.256, 0.175, True), (0.285, 0.23, 0.42, True), (0.248, 0.19, 0.7, False), (0.222, 0.16, 0.92, False)] if hq else [(0.305, 0.25, 0.15, True), (0.262, 0.215, 0.42, True), (0.21, 0.155, 0.92, False)]
    # Ivory where the split opens; the red of the lining behind, where nothing pale should ever flash through.
    _inner_robe(ctx, inner, n, lambda i, j: gold if hq and i == 0 else "enamel" if abs((j + 1) / n - 0.5) > 0.24 else dark)
    skirt = [(0.248, 0.186, 0.186, 0.925, "hips", 12, 0.0), (0.296, 0.238, 0.246, 0.7, "hips", 18, 0.007), (0.348, 0.29, 0.306, 0.42, _stride_bone, 25, 0.013), (0.378, 0.322, 0.342, 0.205, _stride_bone, 30, 0.016), (0.382, 0.326, 0.346, 0.172, _stride_bone, 30, 0.016)]
    us = [0, 0.024] + [0.024 + 0.952 * k / 11 for k in range(1, 11)] + [0.976, 1] if hq else [0, 0.036, 0.25, 0.5, 0.75, 0.964, 1]
    last = len(us) - 2
    skirt = skirt if hq else [skirt[0], *skirt[2:]]
    sc._cloth_sheet(ctx, skirt, us, 0.016, lambda i, j, side: gold if side == "edge" or i == len(skirt) - 2 or (side == "out" and j in (0, last)) else dark if side == "in" else red)

    # ---- The shoulder pieces, the wide sleeves and the collar.
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.115, 0.118, 1.392, 1.34), (0.215, 0.148, 1.398, 1.3), (0.325, 0.16, 1.388, 1.272), (0.4, 0.168, 1.366, 1.246), (0.428, 0.168, 1.354, 1.238)]
        rows = [rows[0], rows[1], *rows[3:]] if hq else [rows[0], *rows[3:]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.026, low), (-deep, low + (top - low) * 0.66), (-deep * 0.5, top - 0.006), (deep * 0.5, top - 0.006), (deep, low + (top - low) * 0.66), (deep + 0.026, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.86, z - 0.02)) * s for y, z in (arch[5], arch[3], arch[2], arch[0])])
        arm = f"upper_arm.{side}"
        _closed_solid(ctx, ["chest"] * (len(rows) - 2) + [arm] * 2, rings, lambda i, j: gold if i == len(rows) - 2 or j in (5, 9) else red if j < 5 else dark)
        sleeve = [(0.066, -0.05), (0.088, 0.0), (0.116, 0.115), (0.134, 0.178), (0.138, 0.203), (0.07, 0.14)]
        sc._crew_cuff(ctx, f"lower_arm.{side}", sleeve, lambda i, _j: (red, red, red, gold, dark)[i], lq=(-0.03, 0.18, 0.1, 0.158))
        if not hq:
            sc._crew_cuff(ctx, f"lower_arm.{side}", (), gold, lq=(0.176, 0.205, 0.166, 0.17))
            mb.faces[-1] = (mb.faces[-1][0], dark, False)  # Look into the sleeve, not at a gold plate.
    sc._armada_collar(ctx, (0.142, 1.35), (0.31, 1.492), 33, red, gold, dark, -0.035, 10 if hq else 6)
    _mei_ornaments(ctx, upper)
    _mei_face(ctx)
    _mei_hair(ctx)
    _mei_fans(ctx)


# ---- Soren Belfry ------------------------------------------------------------------------------

def _soren_mitre(ctx):
    """His iron bishop's mitre: two tall pointed plates leaning together, an open gap between them at the sides, and riveted
    bronze round the base, along the edges and up the middle."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    base, peak = 0.125, 0.565

    def spot(face, az, z, lift):
        """A point on the front (face 1) or back (-1) plate."""
        t = max(0.0, (z - base) / (peak - base))
        a, r = math.radians(az), 0.222 + 0.016 * math.sin(math.pi * min(1.0, t * 1.2)) + lift
        return _at(ctx, r * (1 - 0.16 * t * t) * math.sin(a), 0.012 - face * r * (1 - 0.42 * t ** 1.6) * math.cos(a), z)

    def top(az):
        return peak - (peak - 0.2) * (abs(az) / 84) ** 1.12

    def rivet(face, az, z, lift):
        p, q = spot(face, az, z, lift - 0.004), spot(face, az, z, lift + 0.01)
        mb.tube(p, q, 0.0105 * s, 0.006 * s, sides=3, color="gold")
    turns = (-84, -62, -40, -20, 0, 20, 40, 62, 84) if hq else (-84, -42, 0, 42, 84)
    band = 0.056 if hq else 0.075
    for face in (1, -1):
        rings, edge = [], []
        for az in turns:
            h = top(az)
            low = max(base + 0.01, h - band)
            rings.append([spot(face, az, base, 0), spot(face, az, (base + low) / 2, 0), spot(face, az, low, 0), spot(face, az, h, 0), spot(face, az, h, -0.018), spot(face, az, base, -0.018)] if hq else [spot(face, az, base, 0), spot(face, az, low, 0), spot(face, az, h, 0), spot(face, az, h, -0.026), spot(face, az, base, -0.026)])
            edge.append([spot(face, az, low, 0.0), spot(face, az, low + 0.004, 0.01), spot(face, az, h + 0.007, 0.01), spot(face, az, h + 0.007, -0.024)])
        _closed_solid(ctx, "head", rings, (lambda _i, j: "faction_c" if j >= 3 else "iron") if hq else lambda _i, j: "brass" if j in (1, 2) else "faction_c" if j == 3 else "iron")
        if hq:
            _closed_solid(ctx, "head", edge, "brass")
        strip = []
        for z in (base, 0.28, 0.42, top(0) - 0.02) if hq else (base, peak - band, peak - 0.02):
            wide = math.degrees(0.026 / 0.22) * (1.0 if hq else 1.2)
            strip.append([spot(face, -wide, z, 0.0), spot(face, -wide, z, 0.016), spot(face, wide, z, 0.016), spot(face, wide, z, 0.0)])
        _closed_solid(ctx, "head", strip, "brass")
        if hq:
            with mb.bound_to("head"):
                for z in (0.23, 0.38):
                    rivet(face, 0, z, 0.016)
                for az in (-62, -30, 30, 62):
                    rivet(face, az, top(az) - 0.026, 0.01)
    with mb.bound_to("head"), mb.xf(Matrix.Translation(_at(ctx, 0, 0.012, 0)) @ Matrix.Scale(s, 4)):
        mb.lathe([(0.2, 0.082), (0.238, 0.084), (0.243, 0.15), (0.215, 0.153)] if hq else [(0.246, 0.08), (0.25, 0.152)], 14 if hq else 8, "brass", smooth=False)
        mb.lathe([(0.21, 0.14), (0.15, 0.25), (0.03, 0.29)] if hq else [(0.21, 0.14), (0.06, 0.27)], 8 if hq else 5, "faction_c", smooth=False)
        if hq:
            for k in range(9):
                a = 2 * math.pi * k / 9
                out = Vector((math.sin(a), -math.cos(a), 0))
                mb.tube(out * 0.23 + Vector((0, 0, 0.117)), out * 0.247 + Vector((0, 0, 0.117)), 0.0105, 0.006, sides=3, color="gold")


def _soren_mask(ctx):
    """The iron face: a heavy brow over deep, burning eyes, a hard nose, angled cheek plates and a riveted jaw plate, set in
    a black cowl that wraps his head and neck."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.12)
    sc._shed(ctx, ("head", "neck"), lambda q: hidden(q) or q.y < -0.12 * s)
    if hq:
        rows = [(0.13, 0.15, 0, 0, 0, 0, 0), (0.088, 0.16, 0.008, 0.012, 0.02, 0.016, 0), (0.055, 0.162, 0.02, 0.01, -0.006, 0, 0), (0.01, 0.158, 0.034, 0.018, -0.01, 0.006, 0),
                (-0.03, 0.15, 0.054, 0.032, 0.006, 0.022, 0), (-0.056, 0.142, 0.03, 0.022, 0.012, 0.016, 0), (-0.08, 0.128, 0.008, 0.008, 0.008, 0.004, 0), (-0.205, 0.05, 0, 0, 0, 0, 0)]
        _sculpted_mask(ctx, rows, (0, 0.13, 0.46, 0.76, 1), "iron_light")
        jaw = [(-0.066, 0.088, 0.02, 0.012, 0.0), (-0.105, 0.1, 0.026, 0.016, 0.002), (-0.165, 0.078, 0.028, 0.018, 0.004), (-0.212, 0.044, 0.024, 0.018, 0.006)]
    else:
        rows = [(0.13, 0.15, 0, 0, 0), (0.08, 0.16, 0.008, 0.012, 0), (0.02, 0.158, 0.006, -0.002, 0), (-0.045, 0.145, 0.012, 0.014, 0), (-0.2, 0.05, 0, 0, 0)]
        _sculpted_mask(ctx, rows, (0, 0.5, 1), "iron_light", 0.006)
        jaw = [(-0.066, 0.094, 0.018, 0.01, 0.002), (-0.13, 0.096, 0.026, 0.018, 0.004), (-0.212, 0.044, 0.024, 0.018, 0.006)]
    _sculpted_mask(ctx, jaw, (0, 0.55, 1), "iron", 0.018)
    with mb.bound_to("head"):
        for sign in (1, -1):
            # The brow, low and hard over the nose.
            mb.tube(_at(ctx, sign * 0.014, -0.216, 0.062), _at(ctx, sign * 0.142, -0.172, 0.1), 0.02 * s, 0.013 * s, sides=4 if hq else 3, color="iron")
            if hq:
                at = _at(ctx, sign * 0.08, _mask_y(0.08, 0.03, 0.0), 0.029)
                turn = [Vector((sign * p.x, p.y, p.z)) for p in _almond(0.056, 0.034, 8, 0.008)][::sign]
                with mb.xf(sc._scrap_facing(ctx, at, (sign * 0.34, -1, 0))):
                    mb.plate([Vector((p.x, p.y, 0.002)) for p in turn], 0.008, "eye_dark")
                    mb.sphere((0, 0, 0.004), (0.045, 0.024, 0.009), 8, 3, "ember")
                    mb.sphere((-sign * 0.003, 0, 0.008), (0.039, 0.0195, 0.0095), 8, 3, "lamp")
                for x, z in ((0.07, -0.09), (0.058, -0.16)):
                    q = _at(ctx, sign * x, _mask_y(x, z, 0.03), z)
                    mb.tube(q, q + Vector((sign * 0.3, -1, 0)) * 0.012 * s, 0.009 * s, 0.005 * s, sides=3, color="iron_light")
                q = _at(ctx, sign * 0.112, _mask_y(0.112, -0.03, 0.03), -0.03)
                mb.tube(q, q + Vector((sign * 0.5, -1, 0)) * 0.012 * s, 0.009 * s, 0.005 * s, sides=3, color="iron")
            else:
                mb.box(_at(ctx, sign * 0.08, -0.188, 0.028), (0.084 * s, 0.022 * s, 0.058 * s), "eye_dark")
                mb.box(_at(ctx, sign * 0.077, -0.195, 0.027), (0.064 * s, 0.022 * s, 0.036 * s), "lamp")
        if not hq:
            mb.tube(_at(ctx, 0, -0.19, 0.06), _at(ctx, 0, -0.214, -0.045), 0.012 * s, 0.032 * s, sides=3, color="iron_light")
    cowl = [(0.214, 0.2, 0.232, 1.7, "head", 44, 0), (0.232, 0.214, 0.246, 1.58, "head", 50, 0.003), (0.224, 0.212, 0.238, 1.45, "head", 50, 0.005), (0.212, 0.2, 0.215, 1.372, "chest", 34, 0.006), (0.292, 0.212, 0.226, 1.285, "chest", 16, 0.008)]
    n = 12 if hq else 8
    sc._cloth_sheet(ctx, cowl if hq else [cowl[0], *cowl[2:]], [k / (n - 1) for k in range(n)], 0.018, lambda _i, _j, side: "faction_a" if side == "edge" and hq else "cloth_black")
    with mb.bound_to("chest"):  # The folds at his throat.
        folds = ((0.27, 1.26), (0.236, 1.32), (0.205, 1.33), (0.19, 1.362), (0.16, 1.37), (0.1, 1.42)) if hq else ((0.27, 1.26), (0.2, 1.35), (0.1, 1.42))
        with mb.xf(Matrix.Diagonal((1.0, 0.86, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in folds], 10 if hq else 6, "cloth_black", smooth=False)


def _soren_bells(ctx):
    """A great bronze church bell on each shoulder, mouth down and tipped outwards, with a clapper peeping out."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    if hq:
        wall = [(0.1, 0.2), (0.182, -0.004), (0.212, 0.0), (0.206, 0.028), (0.174, 0.062), (0.174, 0.084), (0.158, 0.092), (0.142, 0.196), (0.15, 0.204), (0.144, 0.228), (0.108, 0.278), (0.046, 0.298), (0.036, 0.33)]
        tones = ("rust_dark", "brass", "brass", "gold_dark", "brass", "brass", "gold_dark", "brass", "brass", "gold_dark", "gold_dark", "brass")
    else:
        wall = [(0.1, 0.12), (0.22, -0.002), (0.17, 0.066), (0.162, 0.098), (0.146, 0.225), (0.1, 0.285), (0.036, 0.325)]
        tones = ("rust_dark", "brass", "rust_dark", "gold_dark", "brass", "gold_dark")
    for sign, side in ((1, "L"), (-1, "R")):
        place = Matrix.Translation(Vector((sign * 0.452, 0.0, 1.158)) * s) @ Matrix.Rotation(math.radians(-sign * 26), 4, "Y") @ Matrix.Scale(s, 4)
        with mb.bound_to(f"upper_arm.{side}"), mb.xf(place):
            mb.lathe(wall, 11 if hq else 7, lambda i, _j: tones[i], smooth=False)
            # The clapper swings out in front of his arm.
            if hq:
                mb.tube((sign * 0.02, -0.07, 0.1), (sign * 0.05, -0.1, -0.02), 0.011, sides=4, color="gold_dark")
                mb.sphere((sign * 0.052, -0.102, -0.03), 0.036, 6, 3, "gold_dark", smooth=False)
                for k in range(5):
                    a = 2 * math.pi * k / 5
                    out = Vector((math.cos(a), math.sin(a), 0))
                    mb.tube(out * 0.135 + Vector((0, 0, 0.145)), out * 0.163 + Vector((0, 0, 0.142)), 0.014, 0.008, sides=3, color="brass")
            else:
                mb.tube((sign * 0.05, -0.1, 0.03), (sign * 0.05, -0.1, -0.055), 0.028, 0.038, sides=3, color="gold_dark")


def _soren_chain(ctx, ends, sag):
    """A slack iron chain between two scaled points."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    a, b = ends
    count = 8 if hq else 6
    middle = a.lerp(b, 0.5) + Vector((0, sag[0], sag[1])) * s
    run = sc._cr_curve((a, a.lerp(middle, 0.5) + Vector((0, sag[0] * 0.3, sag[1] * 0.24)) * s, middle, b.lerp(middle, 0.5) + Vector((0, sag[0] * 0.3, sag[1] * 0.24)) * s, b), count + 1)
    with mb.bound_to("chest"):
        for k, (p, q) in enumerate(zip(run, run[1:])):
            along = (q - p).normalized()
            front = Vector((0, -1, 0))
            front = (front - along * front.dot(along)).normalized()
            across = along.cross(front)
            flat, normal = (across, front) if k % 2 == 0 else (front, across)
            if hq:
                long, wide = (q - p).length * 0.66, 0.021 * s
                loop = [p.lerp(q, 0.5) + along * long * u + flat * wide * v for u, v in ((-1, 0), (-0.6, 1), (0.6, 1), (1, 0), (0.6, -1), (-0.6, -1))]
                sc._wire(ctx, loop + loop[:1], 0.0085, "iron_light", normal)
            else:
                wide, thin = flat * 0.022 * s, normal * 0.009 * s
                _closed_solid(ctx, "chest", [[v + wide + thin, v - wide + thin, v - wide - thin, v + wide - thin] for v in (p - along * 0.004 * s, q + along * 0.004 * s)], "iron_light" if k % 2 == 0 else "iron")


def feat_soren_belfry(ctx):
    """Soren Belfry, the cathedral's bell-warden, from his portrait: a tall iron mitre over an iron mask with burning eyes, a
    great bronze bell on each shoulder with a slack chain between them, and layers of torn black robes."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cloth, deep, worn = "cloth_black", "faction_c", "faction_a"
    mb.plain = set(mb.plain) | {cloth, deep, worn, "leather", "leather_dark"}
    sc._shed(ctx, ("chest", "spine", "thigh.L", "thigh.R"))
    sc._under_belt(ctx)
    chest = [(0.262, 0.194, 1.04), (0.296, 0.21, 1.15), (0.322, 0.204, 1.262), (0.25, 0.16, 1.335), (0.12, 0.11, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], cloth)
    lower = sc._armada_shell(ctx, "spine", [(0.25, 0.19, 0.9), (0.26, 0.194, 1.1)], cloth)

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # ---- The robes, layer over layer, every hem torn.
    _inner_robe(ctx, [(0.325, 0.27, 0.3, True), (0.245, 0.185, 0.92, False)], 10 if hq else 7, deep)
    tears = (0.0, 0.07, -0.02, 0.045, -0.035, 0.085, 0.01, -0.03, 0.055)
    skirt = [(0.262, 0.202, 0.202, 0.93, "hips", 5, 0), (0.31, 0.256, 0.262, 0.7, "hips", 9, 0.008), (0.352, 0.3, 0.318, 0.45, _stride_bone, 13, 0.014), (0.368, 0.316, 0.338, 0.27, _stride_bone, 16, 0.016)]
    n = 13 if hq else 9
    sc._cloth_sheet(ctx, skirt if hq else skirt[::3], [k / (n - 1) for k in range(n)], 0.016, lambda _i, _j, side: worn if side == "edge" else deep if side == "in" else cloth)
    _hem_tears(ctx, n, tears)
    layer = [(0.276, 0.216, 0.216, 0.94, "hips", 20, 0), (0.328, 0.274, 0.282, 0.74, "hips", 26, 0.008), (0.358, 0.306, 0.32, 0.59, sc._skirt_bone, 32, 0.012)]
    n = 13 if hq else 8
    sc._cloth_sheet(ctx, layer if hq else layer[::2], [k / (n - 1) for k in range(n)], 0.016, lambda _i, _j, side: worn if side == "edge" else deep)
    _hem_tears(ctx, n, tears[3:] + tears[:3])
    shawl = [(0.2, 0.17, 0.18, 1.365, "chest", 6, 0), (0.33, 0.226, 0.232, 1.29, "chest", 8, 0.004), (0.37, 0.244, 0.26, 1.17, sc._mantle_bone, 16, 0.01), (0.392, 0.25, 0.276, 1.075, sc._mantle_bone, 24, 0.014)]
    n = 13 if hq else 9
    sc._cloth_sheet(ctx, shawl if hq else [shawl[i] for i in (0, 1, 3)], [k / (n - 1) for k in range(n)], 0.016, lambda _i, _j, side: worn if side == "edge" else deep if side == "in" else cloth)
    _hem_tears(ctx, n, tears[1:])

    # ---- The strap from his right hip to his left shoulder, and the belt.
    run = [(-46, 0.93), (-30, 1.0), (-14, 1.08), (2, 1.16), (18, 1.24), (32, 1.31)] if hq else [(-44, 0.93), (-14, 1.08), (10, 1.2), (32, 1.31)]
    first = len(mb.verts)
    points = []
    for az, z in run:
        p, out = on(az, z, 0.0)
        points.append((p + out * (0.02 + up + (0.026 if hq else 0.05) * max(0.0, min(1.0, (z - 1.05) / 0.16))) * s, out))
    with mb.bound_to("chest"):
        sc._armada_strap(ctx, points, 0.03 if hq else 0.034, 0.014, "leather", "leather_dark", 0.007)
    cs._rebind(mb, first, lambda q: "chest" if q.z > 1.06 * s else "spine")
    with mb.bound_to("chest"):
        at = points[2 if hq else 1][0].lerp(points[3 if hq else 1][0], 0.4) + points[1][1] * 0.012 * s
        sc._cr_buckle(ctx, at, -42, 0.088, 0.078, "iron_light", "leather")
    sc._crew_belt(ctx, 0.284, 0.226, 0.226, 0.892, 0.95, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.234 if hq else -0.246, 0.921)) * s, (0.08 * s, 0.024 * s, 0.07 * s), "brass")
        if hq:
            mb.box(Vector((0, -0.24, 0.921)) * s, (0.046 * s, 0.024 * s, 0.038 * s), "leather_dark")

    # ---- Gauntlets and greaves.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.07, 0.03), (0.106, 0.036), (0.098, 0.062), (0.078, 0.13), (0.076, 0.215)], (lambda i, _j: ("brass", "brass", "iron_light", "iron")[i]) if hq else "iron_light", lq=(0.03, 0.21, 0.116, 0.098))
        sc._crew_cuff(ctx, f"shin.{side}", [(0.106, 0.1), (0.1, 0.125), (0.09, 0.28)], (lambda i, _j: "iron" if i else "brass") if hq else "iron_light", lq=(0.1, 0.28, 0.128, 0.114))

    ends = [Vector((sign * 0.225, -0.236 if hq else -0.25, 1.292)) * s for sign in (1, -1)]
    _soren_chain(ctx, ends, (-0.03, -0.125))
    with mb.bound_to("chest"):
        for at in ends:
            with mb.xf(sc._scrap_facing(ctx, at, (at.x * 1.2, -1, 0.3))):
                mb.lathe([(0.026, -0.02), (0.016, 0.014)], 6 if hq else 4, "iron", smooth=False)
    _soren_bells(ctx)
    _soren_mask(ctx)
    _soren_mitre(ctx)


# ---- End of Vittoria, Mei Ling and Soren -------------------------------------------------------


# ---- Layer 4: maelstrom ---------------------------------------------------------------------

def _ignis_head(ctx):
    """Ignis Kaelen's enclosed volcanic obsidian demon helm: scowling V-brow over blazing molten eyes,
    jagged furnace-grin visor, full rear neck guard, and massive magma-tipped curved obsidian horns."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    with mb.bound_to("head"):
        # Enclosed obsidian helm dome + central ridge crest (head-relative).
        dome = [(0.232, 0.088), (0.242, 0.155), (0.210, 0.235), (0.132, 0.292), (0.0, 0.312)] if hq else [(0.238, 0.090), (0.220, 0.230), (0.0, 0.308)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.07, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in dome], 12 if hq else 7, lambda i, _j: "iron_light" if i == 0 else "iron" if i % 2 else "abyss", smooth=False)
        mb.box(_at(ctx, 0.0, -0.015, 0.305), (0.062 * s, 0.32 * s, 0.072 * s), "iron_light", top_scale=0.68)
        # Flared rear obsidian neck guard wrapping cleanly around sides & back (zero gaps!).
        b_rows = [(0.100, 0.246, 0.256), (0.005, 0.258, 0.268), (-0.090, 0.242, 0.254), (-0.148, 0.220, 0.232)] if hq else [(0.100, 0.248, 0.258), (-0.028, 0.258, 0.268), (-0.142, 0.224, 0.236)]
        b_az = (-104, -68, -34, 0, 34, 68, 104) if hq else (-104, -52, 0, 52, 104)
        b_in = (104, 0, -104)
        b_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in b_az]
            + [_at(ctx, rx * 0.80 * math.sin(math.radians(a)), ry * 0.80 * math.cos(math.radians(a)), z) for a in b_in]
            for z, rx, ry in b_rows
        ]
        _closed_solid(ctx, "head", b_rings, lambda i, _j: "ember" if hq and i == 1 else "abyss" if i % 2 else "iron", smooth=False)
        # Dark enclosed face plate + blazing molten ember eyes & hot lamp cores!
        mb.box(_at(ctx, 0.0, -0.175, -0.010), (0.285 * s, 0.085 * s, 0.295 * s), "abyss")
        for sign in (1, -1):
            mb.sphere(_at(ctx, sign * 0.076, -0.222, 0.036), (0.036 * s, 0.012 * s, 0.020 * s), 6 if hq else 4, 2, "ember", smooth=False)
            mb.sphere(_at(ctx, sign * 0.074, -0.230, 0.036), (0.018 * s, 0.008 * s, 0.012 * s), 5 if hq else 4, 2, "lamp", smooth=False)
            # Heavy scowling V-angled obsidian brow plate.
            mb.tube(_at(ctx, sign * 0.010, -0.238, 0.064), _at(ctx, sign * 0.148, -0.204, 0.118), 0.030 * s, 0.024 * s, 4, "iron_light")
            # Angular cheek-guards framing the furnace jaw.
            mb.box(_at(ctx, sign * 0.168, -0.125, -0.042), (0.086 * s, 0.165 * s, 0.225 * s), "iron")
        # Nose bridge + blazing jagged furnace-grin jaw!
        mb.box(_at(ctx, 0.0, -0.226, 0.036), (0.064 * s, 0.048 * s, 0.128 * s), "iron_light", top_scale=1.25)
        mb.box(_at(ctx, 0.0, -0.222, -0.095), (0.195 * s, 0.038 * s, 0.072 * s), "ember")
        mb.box(_at(ctx, 0.0, -0.232, -0.095), (0.145 * s, 0.024 * s, 0.038 * s), "lamp")
        # Lower chin guard with jagged iron teeth spikes across the furnace glow.
        mb.box(_at(ctx, 0.0, -0.228, -0.162), (0.215 * s, 0.068 * s, 0.068 * s), "iron")
        teeth_x = (-0.072, -0.024, 0.024, 0.072) if hq else (-0.060, 0.0, 0.060)
        for tx in teeth_x:
            mb.tube(_at(ctx, tx, -0.242, -0.132), _at(ctx, tx, -0.242, -0.092), 0.015 * s, 0.004 * s, 4, "iron_light")
        # Massive sweeping curved obsidian horns with jagged lower spur and blazing magma tips!
        for sign in (1, -1):
            base = _at(ctx, sign * 0.198, -0.018, 0.155)
            with mb.xf(sc._scrap_facing(ctx, base, (sign * 1.0, -0.10, 0.28))):
                mb.lathe([(0.078 * s, -0.020 * s), (0.080 * s, 0.028 * s)], 7 if hq else 5, "iron_light", smooth=False)
            h_pts = [
                _at(ctx, sign * 0.215, -0.018, 0.165),
                _at(ctx, sign * 0.365, -0.028, 0.245),
                _at(ctx, sign * 0.425, -0.045, 0.375),
                _at(ctx, sign * 0.375, -0.062, 0.505),
                _at(ctx, sign * 0.285, -0.072, 0.585),
            ]
            mb.path(h_pts if hq else [h_pts[0], h_pts[1], h_pts[2], h_pts[4]], [0.068 * s, 0.056 * s, 0.040 * s, 0.024 * s, 0.006 * s] if hq else [0.068 * s, 0.054 * s, 0.038 * s, 0.008 * s], 6 if hq else 4, "abyss", smooth=False)
            # Glowing molten magma tip cap!
            mb.path(h_pts[-3:] if hq else h_pts[-2:], [0.036 * s, 0.024 * s, 0.008 * s] if hq else [0.034 * s, 0.010 * s], 5 if hq else 4, "ember", smooth=False)
            mb.sphere(h_pts[-1], 0.024 * s, 5 if hq else 4, 2, "lamp", smooth=False)
            if hq:
                # Outer obsidian spur tooth & glowing lava crack running down horn.
                mb.tube(_at(ctx, sign * 0.365, -0.028, 0.238), _at(ctx, sign * 0.445, -0.020, 0.205), 0.028 * s, 0.006 * s, 4, "iron")
                mb.tube(_at(ctx, sign * 0.265, -0.075, 0.195), _at(ctx, sign * 0.388, -0.088, 0.355), 0.012 * s, 0.010 * s, 3, "ember")


def _ignis_pauldrons(ctx):
    """Massive spiked volcanic obsidian shoulder pauldrons laced with glowing magma crack veins."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.200, 0.155, 1.398, 1.305), (0.335, 0.198, 1.402, 1.250), (0.468, 0.214, 1.362, 1.185), (0.542, 0.202, 1.298, 1.130)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.022, low), (-deep, low + (top - low) * 0.68), (0.0, top), (deep, low + (top - low) * 0.68), (deep + 0.022, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.85, z - 0.024)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(
            ctx,
            ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings,
            rings,
            lambda i, j: "ember" if (hq and i == 1 and j in (1, 2)) or (not hq and i == 0 and j == 2) else "iron_light" if j in (0, 4) else "abyss" if i % 2 else "iron",
        )
        # Forged obsidian shoulder spikes erupting upward/outward.
        with mb.bound_to(f"upper_arm.{side}"):
            mb.tube(Vector((sign * 0.375, 0.0, 1.375)) * s, Vector((sign * 0.445, 0.01, 1.545)) * s, 0.042 * s, 0.008 * s, 4, "iron")
            if hq:
                mb.tube(Vector((sign * 0.465, -0.045, 1.325)) * s, Vector((sign * 0.595, -0.055, 1.415)) * s, 0.032 * s, 0.007 * s, 4, "abyss")
                mb.sphere(Vector((sign * 0.445, 0.01, 1.545)) * s, 0.016 * s, 4, 2, "ember", smooth=False)


def feat_ignis_kaelen(ctx):
    """Caldera-Lord Ignis Kaelen, from his portrait: magma-tipped obsidian horned demon helm with blazing eyes
    and jagged furnace-grin, massive spiked lava-cracked pauldrons, obsidian cuirass with blazing hexagonal
    ember core gem and radiating lava veins, leather shoulder straps, and dark volcanic war-tassets."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"iron", "iron_light", "abyss", "leather", "leather_dark", "rock_dark"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Broad muscular obsidian-iron cuirass.
    chest = [(0.292, 0.212, 1.04), (0.332, 0.232, 1.15), (0.362, 0.228, 1.262), (0.286, 0.178, 1.335), (0.136, 0.122, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "iron")
    lower = sc._armada_shell(ctx, "spine", [(0.278, 0.206, 0.90), (0.292, 0.212, 1.10)], "abyss")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # Heavy volcanic iron gorget collar + brown leather shoulder harness straps.
    cs._laid(ctx, bone, on, [(1.36, -42, 42), (1.27, -34, 34)], 4 if hq else 3, "iron_light", 0.014 + up)
    for sign in (1, -1):
        s_pts = [(on(sign * 42, 1.33, 0.022 + up)[0] * s, on(sign * 42, 1.33, 0.0)[1]), (on(sign * 36, 1.15, 0.022 + up)[0] * s, on(sign * 36, 1.15, 0.0)[1])]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, s_pts, 0.028, 0.012, "leather", "leather_dark", 0.004)
        # Radiating glowing lava-crack veins on chest!
        vein = [(sign * 10, 1.18), (sign * 26, 1.22), (sign * 44, 1.16)] if hq else [(sign * 10, 1.18), (sign * 42, 1.18)]
        v_pts = [(on(az, z, 0.018 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in vein]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, v_pts, 0.016, 0.008, "ember", "lamp", 0.003)
        if hq:
            low_v = [(sign * 12, 1.12), (sign * 22, 1.00)]
            lv_pts = [(on(az, z, 0.018)[0] * s, on(az, z, 0.0)[1]) for az, z in low_v]
            with mb.bound_to("chest"):
                sc._armada_strap(ctx, lv_pts, 0.014, 0.007, "ember", "lamp", 0.003)

    # Central blazing hexagonal ember core gem framed in iron!
    with mb.bound_to("chest"):
        at, out = on(0, 1.18, 0.024 + up)
        with mb.xf(sc._scrap_facing(ctx, at * s, out)):
            mb.lathe([(0.068 * s, -0.010 * s), (0.062 * s, 0.018 * s)], 6, "iron_light", smooth=False)
            mb.sphere((0, 0, 0.022 * s), (0.044 * s, 0.048 * s, 0.020 * s), 6, 2, "ember", smooth=False)
            mb.sphere((0, 0, 0.032 * s), (0.024 * s, 0.026 * s, 0.012 * s), 5, 2, "lamp", smooth=False)

    # Heavy iron belt with blazing ember buckle + dark volcanic war-tassets.
    sc._crew_belt(ctx, 0.304, 0.244, 0.244, 0.892, 0.960, "iron_light")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.252 if hq else -0.266, 0.926)) * s, (0.098 * s, 0.028 * s, 0.072 * s), "abyss")
        mb.box(Vector((0.0, -0.262 if hq else -0.274, 0.926)) * s, (0.056 * s, 0.018 * s, 0.042 * s), "ember")
    tassets = [
        (0.288, 0.226, 0.226, 0.912, "hips", 16, 0.0),
        (0.332, 0.266, 0.272, 0.650, _stride_bone, 22, 0.008),
        (0.344, 0.278, 0.284, 0.575, _stride_bone, 24, 0.012),
    ]
    n_t = 11 if hq else 7
    t_rows = tassets if hq else [tassets[0], tassets[2]]
    sc._cloth_sheet(ctx, t_rows, [k / (n_t - 1) for k in range(n_t)], 0.018, lambda i, _j, side: "ember" if side == "edge" or (hq and i == 1) else "abyss" if side == "in" else "iron")

    # Heavy volcanic iron vambraces & greaves.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.074, 0.03), (0.114, 0.04), (0.112, 0.075), (0.094, 0.215)], (lambda i, _j: ("ember", "iron_light", "iron")[i]) if hq else "iron", lq=(0.03, 0.20, 0.122, 0.106))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.110, -0.02), (0.120, 0.04), (0.120, 0.09), (0.106, 0.26)], (lambda i, _j: ("iron_light", "abyss", "iron")[i]) if hq else "iron", lq=(-0.02, 0.26, 0.136, 0.120))

    _ignis_pauldrons(ctx)
    _ignis_head(ctx)


def _orla_head(ctx):
    """Storm-Witch Orla's fierce smiling face, glowing electric-blue eyes, billowing windswept white hair,
    Celtic silver V-circlet crown, branching bone stag antlers with silver rings, and crackling lightning arcs.
    Never uses faction_b (neon green in Sorcerer atlas)."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so chin never reads dark under her smile.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.24, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "lightning" if i == 2 else "liftstone", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.024, -0.189, 0.078), _at(ctx, sign * 0.128, -0.163, 0.090), 0.011 * s, sides=3, color="hair_gray")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.090, -0.096), (0.0, -0.092, -0.114), (0.044, -0.090, -0.096)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.068, -0.166, 0.064), _at(ctx, x + sign * 0.036, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.022 * s, 0.009 * s, 0.018 * s), 7, 3, "liftstone", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.204, 0.031), (0.012 * s, 0.006 * s, 0.011 * s), 5, 2, "lightning", smooth=False)
                mb.tube(_at(ctx, sign * 0.022, -0.198, 0.080), _at(ctx, sign * 0.128, -0.166, 0.092), 0.010 * s, 0.0075 * s, sides=4, color="hair_gray")
            sc._closed_lips(ctx, ((-0.046, -0.090, -0.094), (-0.024, -0.094, -0.114), (0.0, -0.090, -0.120), (0.024, -0.094, -0.114), (0.046, -0.090, -0.094)), ((-0.050, -0.090), (-0.024, -0.104), (0.0, -0.106), (0.024, -0.104), (0.050, -0.090)), "wood_red")
    # Billowing wind-swept silver-white hair!
    half = [(0, 0.132), (42, 0.108), (82, 0.030), (126, -0.092), (180, -0.145)] if hq else [(0, 0.130), (68, 0.056), (128, -0.095), (180, -0.145)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.010 if hq else 0.010, "hair_white")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Swept-back billowing white hair framing cheeks & cascading over shoulders (no side-ear stick-out).
            mb.path(
                [_at(ctx, sign * 0.172, -0.025, 0.088), _at(ctx, sign * 0.220, 0.095, -0.055), _at(ctx, sign * 0.238, 0.175, -0.275)],
                [0.056 * s, 0.068 * s, 0.034 * s],
                5 if hq else 4,
                "hair_white",
                smooth=hq,
            )
            if hq:
                mb.path([_at(ctx, sign * 0.125, 0.135, 0.065), _at(ctx, sign * 0.185, 0.225, -0.105), _at(ctx, sign * 0.215, 0.275, -0.285)], [0.062 * s, 0.072 * s, 0.032 * s], 5, "cloud_shade", smooth=True)
        # Full central white back-hair cascade connecting both sides smoothly behind the neck.
        mb.path([_at(ctx, 0.0, 0.155, 0.075), _at(ctx, 0.0, 0.225, -0.105), _at(ctx, 0.0, 0.265, -0.295)], [0.095 * s, 0.115 * s, 0.055 * s], 6 if hq else 4, "hair_white", smooth=hq)
        # Ornate Celtic silver circlet crown dipping into a pointed V on her brow!
        m = 14 if hq else 8
        circ = []
        for k in range(m + 1):
            u = k / m
            a = 2 * math.pi * u
            z_dip = -0.052 * max(0.0, math.cos(a)) ** 2
            circ.append(_at(ctx, 0.222 * math.sin(a), -0.228 * math.cos(a), 0.132 + z_dip))
        mb.path(circ, [0.020 * s] * (m + 1), 4, "silver", smooth=False)
        # Substantial branching weathered-bone stag antlers with silver band rings & crackling lightning arcs!
        for sign in (1, -1):
            beam = [
                _at(ctx, sign * 0.125, -0.065, 0.145),
                _at(ctx, sign * 0.255, -0.035, 0.265),
                _at(ctx, sign * 0.365, -0.005, 0.415),
                _at(ctx, sign * 0.395, 0.020, 0.565),
            ]
            mb.path(beam if hq else [beam[0], beam[1], beam[3]], [0.040 * s, 0.032 * s, 0.022 * s, 0.008 * s] if hq else [0.040 * s, 0.030 * s, 0.010 * s], 5 if hq else 4, "canvas_dark", smooth=False)
            # Silver Celtic ring bands near antler base & mid-beam.
            mb.sphere(beam[0].lerp(beam[1], 0.42), (0.042 * s, 0.042 * s, 0.020 * s), 5 if hq else 4, 2, "silver", smooth=False)
            # Branching antler tines.
            mb.tube(beam[1], _at(ctx, sign * 0.185, -0.085, 0.445), 0.024 * s, 0.006 * s, 4, "enamel")
            mb.tube(beam[2], _at(ctx, sign * 0.485, 0.025, 0.495), 0.020 * s, 0.006 * s, 4, "enamel")
            if hq:
                mb.tube(beam[1].lerp(beam[2], 0.45), _at(ctx, sign * 0.265, -0.045, 0.515), 0.018 * s, 0.005 * s, 4, "enamel")
                # Crackling electric lightning bolt arcing across the antler crown!
                arc = [_at(ctx, sign * 0.185, -0.085, 0.445), _at(ctx, sign * 0.295, -0.015, 0.465), _at(ctx, sign * 0.395, 0.020, 0.565)]
                mb.path(arc, [0.010 * s] * 3, 3, "lightning", smooth=False)
            mb.sphere(beam[-1], 0.022 * s, 4, 2, "lightning", smooth=False)
            mb.sphere(_at(ctx, sign * 0.185, -0.085, 0.445), 0.016 * s, 4, 2, "liftstone", smooth=False)


def _orla_cloak(ctx):
    """Deep-purple storm-witch cloak with high flared collar, Celtic silver torc, square brooches,
    draped chest chain, and blue-trimmed swirling mantle."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    # High upright flared purple witch collar framing her neck!
    collar = [
        (0.188, 0.165, 0.175, 1.385, "chest", 16, 0.0),
        (0.295, 0.228, 0.242, 1.525, "chest", 20, 0.014),
    ]
    sc._cloth_sheet(ctx, collar, [0.16 + 0.68 * k / (7 if hq else 5) for k in range(8 if hq else 6)], 0.016, lambda i, _j, side: "gem_blue" if side == "edge" or (hq and i == 0 and side == "in") else "faction_a")
    # Celtic silver open-front torc collar around her throat.
    with mb.bound_to("chest"):
        m = 10 if hq else 7
        torc = [Vector((0.158 * math.sin(math.radians(-145 + 290 * k / m)), 0.145 * math.cos(math.radians(-145 + 290 * k / m)), 1.385)) * s for k in range(m + 1)]
        mb.path(torc, [0.026 * s] * (m + 1), 4, "silver", smooth=False)
        # Twin square Celtic silver brooches + draped chain across upper chest.
        for sign in (1, -1):
            mb.box(Vector((sign * 0.135, -0.195 if hq else -0.206, 1.298)) * s, (0.068 * s, 0.026 * s, 0.064 * s), "silver")
        mb.path([Vector((-0.135, -0.202, 1.298)) * s, Vector((0.0, -0.212, 1.268)) * s, Vector((0.135, -0.202, 1.298)) * s], [0.011 * s] * 3, 3, "silver")
    # Full-length swirling deep-purple storm-witch cloak with bright Celtic-blue trim!
    cloak = [
        (0.245, 0.192, 0.205, 1.365, "chest", 16, 0.0),
        (0.345, 0.248, 0.268, 1.150, sc._mantle_bone, 22, 0.010),
        (0.415, 0.295, 0.325, 0.620, sc._mantle_bone, 28, 0.018),
    ]
    n_c = 11 if hq else 7
    sc._cloth_sheet(ctx, cloak if hq else [cloak[0], cloak[2]], [0.14 + 0.72 * k / (n_c - 1) for k in range(n_c)], 0.018, lambda i, _j, side: "gem_blue" if side == "edge" else "storm_dark" if side == "in" else "faction_a")
    _hem_tears(ctx, n_c, (0.0, -0.065, 0.020, -0.055, 0.035, -0.075, 0.015, -0.045))


def feat_orla_banshee(ctx):
    """Storm-Witch Orla of the Banshee Squall, from her portrait: branching bone stag antlers with silver rings
    and crackling lightning arcs, Celtic silver V-circlet, billowing white hair, glowing electric-blue eyes,
    purple storm-witch cloak with Celtic blue trim, silver torc/brooches/chain, and dark-leather Celtic bodice."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"faction_a", "storm_dark", "leather_dark", "leather", "gem_blue", "hair_white", "cloud_shade", "hair_gray", "enamel", "canvas_dark", "skin_light", "silver"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Fitted dark-leather Celtic bodice.
    chest = [(0.218, 0.158, 1.04), (0.246, 0.174, 1.15), (0.264, 0.170, 1.262), (0.210, 0.136, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "leather_dark")
    lower = sc._armada_shell(ctx, "spine", [(0.210, 0.152, 0.90), (0.218, 0.158, 1.10)], "leather_dark")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Celtic-blue braided V-trim along bodice neckline.
    for sign in (1, -1):
        run = [(sign * 28, 1.32), (sign * 14, 1.16), (0, 1.02)] if hq else [(sign * 28, 1.32), (0, 1.02)]
        pts = [(on(az, z, 0.018 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.018, 0.008, "gem_blue", "storm_dark", 0.004)

    # Silver waist belt + glowing storm-gem buckle + flared storm_dark skirt with gem_blue trim.
    sc._crew_belt(ctx, 0.230, 0.174, 0.174, 0.892, 0.954, "silver")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.184 if hq else -0.194, 0.923)) * s, (0.072 * s, 0.024 * s, 0.058 * s), "silver")
        mb.sphere(Vector((0.0, -0.196 if hq else -0.204, 0.923)) * s, 0.022 * s, 5, 2, "liftstone", smooth=False)
    skirt = [
        (0.222, 0.170, 0.170, 0.906, "hips", 16, 0.0),
        (0.298, 0.234, 0.244, 0.560, _stride_bone, 22, 0.010),
        (0.328, 0.260, 0.270, 0.440, _stride_bone, 26, 0.014),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, s_rows, [k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gem_blue" if side == "edge" or (hq and i == 1) else "faction_a" if side == "in" else "storm_dark")

    # Engraved silver bracers & dark leather boots with silver cuffs.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.060, 0.05), (0.086, 0.065), (0.084, 0.095), (0.074, 0.195)], (lambda i, _j: ("gem_blue", "silver", "silver")[i]) if hq else "silver", lq=(0.05, 0.17, 0.092, 0.086))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.092, -0.02), (0.098, 0.01), (0.096, 0.05), (0.086, 0.22)], (lambda i, _j: ("silver", "leather_dark", "leather_dark")[i]) if hq else "leather_dark", lq=(-0.02, 0.22, 0.108, 0.098))

    _orla_cloak(ctx)
    _orla_head(ctx)


def _dante_head(ctx):
    """Dante Corvus's storm-reaper head: enclosed dark cowl, riveted iron plague-raven mask with fierce brows,
    glowing red eyes, long downward-hooking iron beak, and high-crowned wide-brimmed black reaper hat with
    pewter skull-studded band and silver front buckle."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    with mb.bound_to("head"):
        # Enclosed dark cowl covering back skull & neck seamlessly.
        cowl = [(0.214, -0.145), (0.228, -0.020), (0.224, 0.115), (0.140, 0.225), (0.0, 0.245)] if hq else [(0.218, -0.142), (0.226, 0.088), (0.0, 0.240)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.03, 1.08, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in cowl], 10 if hq else 6, "abyss", smooth=False)
        # Sculpted iron plague-raven face mask + leather side head-straps.
        mb.box(_at(ctx, 0.0, -0.178, -0.012), (0.258 * s, 0.082 * s, 0.255 * s), "iron")
        for sign in (1, -1):
            mb.tube(_at(ctx, sign * 0.125, -0.165, 0.032), _at(ctx, sign * 0.215, 0.020, 0.032), 0.022 * s, 0.020 * s, 4, "leather")
            # Deep dark socket + glowing crimson-red eyes!
            mb.sphere(_at(ctx, sign * 0.072, -0.220, 0.032), (0.038 * s, 0.014 * s, 0.028 * s), 6 if hq else 4, 2, "abyss", smooth=False)
            mb.sphere(_at(ctx, sign * 0.072, -0.230, 0.032), (0.024 * s, 0.010 * s, 0.016 * s), 6 if hq else 4, 2, "gem_red", smooth=False)
            mb.sphere(_at(ctx, sign * 0.070, -0.236, 0.032), (0.012 * s, 0.006 * s, 0.009 * s), 5 if hq else 4, 2, "ember", smooth=False)
            # Fierce angled iron brow ridge over each eye.
            mb.tube(_at(ctx, sign * 0.012, -0.232, 0.056), _at(ctx, sign * 0.138, -0.196, 0.098), 0.024 * s, 0.018 * s, 4, "iron_light")
        # Iconic long curved downward-hooking iron plague-raven beak!
        b_pts = (
            [_at(ctx, 0.0, -0.188, -0.005), _at(ctx, 0.0, -0.295, -0.025), _at(ctx, 0.0, -0.398, -0.072), _at(ctx, 0.0, -0.468, -0.165)]
            if hq
            else [_at(ctx, 0.0, -0.188, -0.005), _at(ctx, 0.0, -0.335, -0.040), _at(ctx, 0.0, -0.462, -0.158)]
        )
        mb.path(b_pts, [0.092 * s, 0.068 * s, 0.042 * s, 0.008 * s] if hq else [0.094 * s, 0.058 * s, 0.010 * s], 6 if hq else 4, "iron_light", smooth=False)
        if hq:
            # Riveted upper beak ridge & nostril slit shadows.
            mb.tube(_at(ctx, 0.0, -0.205, 0.058), _at(ctx, 0.0, -0.378, -0.030), 0.020 * s, 0.010 * s, 4, "faction_b")
        # Wide-brimmed high-crowned black storm-reaper hat (head-relative, brim clear above eyes).
        brim = [(0.212, 0.122), (0.405, 0.106), (0.422, 0.120), (0.216, 0.140)] if hq else [(0.215, 0.122), (0.415, 0.112), (0.216, 0.140)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.06, 1.14, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in brim], 14 if hq else 8, "cloth_black", smooth=False)
        crown = [(0.228, 0.132), (0.236, 0.195), (0.212, 0.345), (0.180, 0.398), (0.0, 0.412)] if hq else [(0.232, 0.132), (0.234, 0.195), (0.214, 0.348), (0.0, 0.408)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.02, 1.10, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in crown], 12 if hq else 7, lambda i, _j: "iron_light" if i == 0 else "cloth_black", smooth=False)
        # Bold square silver front hat buckle + pewter skull studs on hatband.
        mb.box(_at(ctx, 0.0, -0.268, 0.168), (0.088 * s, 0.028 * s, 0.078 * s), "silver")
        mb.box(_at(ctx, 0.0, -0.276, 0.168), (0.044 * s, 0.024 * s, 0.040 * s), "cloth_black")
        if hq:
            for az in (-46, -24, 24, 46):
                a = math.radians(az)
                mb.sphere(_at(ctx, 0.242 * math.sin(a), -0.264 * math.cos(a), 0.168), 0.018 * s, 4, 2, "enamel", smooth=False)


def _dante_feathers(ctx):
    """Huge jagged black raven-feather shoulder collar/mantle fanning dramatically around Dante's neck and shoulders."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        n = 14 if hq else 8
        for k in range(n):
            a = math.radians(-155 + 310 * k / (n - 1))
            sx, sy = math.sin(a), math.cos(a)
            base = Vector((0.20 * sx, 0.16 * sy, 1.32)) * s
            length = (0.28 + 0.10 * (1.0 - abs(sx) * 0.35)) * s
            lift = 0.42 if abs(sx) > 0.4 else 0.55
            tip = base + Vector((sx * 0.85, sy * 0.65, lift)).normalized() * length
            mb.tube(base, tip, 0.058 * s, 0.008 * s, 4, "abyss" if k % 2 else "faction_a", flat=1.4)
        # Second lower overlapping shoulder feather tier on HQ.
        if hq:
            for sign in (1, -1):
                for j in range(4):
                    u = j / 3
                    base = Vector((sign * (0.24 + 0.08 * u), -0.06 + 0.18 * u, 1.26)) * s
                    tip = base + Vector((sign * 0.30, -0.02 + 0.06 * u, -0.10 - 0.06 * u)) * s
                    mb.tube(base, tip, 0.054 * s, 0.008 * s, 4, "cloth_black" if j % 2 else "abyss", flat=1.4)


def feat_dante_corvus(ctx):
    """Captain Dante 'Black-Tide' Corvus, from his portrait: high-crowned wide-brimmed black reaper hat with
    pewter skull band and silver buckle, riveted iron plague-raven beak mask with glowing red eyes, jagged
    black feather shoulder mantle, storm-reaper coat with twin horizontal leather buckle straps, and tattered skirt."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"cloth_black", "abyss", "faction_a", "faction_b", "iron", "iron_light", "leather", "leather_dark", "enamel", "silver", "gem_red"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Dark storm-reaper coat.
    chest = [(0.228, 0.162, 1.04), (0.256, 0.180, 1.15), (0.276, 0.176, 1.262), (0.218, 0.140, 1.335), (0.108, 0.100, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "cloth_black")
    lower = sc._armada_shell(ctx, "spine", [(0.218, 0.158, 0.90), (0.228, 0.162, 1.10)], "abyss")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008
    bone = lambda z: "chest" if z > 1.07 else "spine"  # noqa: E731

    # Charcoal inner vest + twin horizontal brown leather chest-buckle straps!
    cs._laid(ctx, bone, on, [(1.30, -24, 24), (0.94, -18, 18)], 3, "faction_a", 0.010 + up)
    for z in (1.19, 1.07):
        pts = [(on(az, z, 0.020 + up)[0] * s, on(az, z, 0.0)[1]) for az in ((-30, 0, 30) if hq else (-28, 28))]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.026, 0.011, "leather", "leather_dark", 0.004)
            at, out = on(0, z, 0.026 + up)
            sc._cr_buckle(ctx, at * s, 0, 0.068, 0.056, "silver", "leather")

    # Flared dark storm-reaper coat-skirt with tattered hem + short dark back cape.
    sc._crew_belt(ctx, 0.240, 0.182, 0.182, 0.892, 0.954, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.192 if hq else -0.202, 0.923)) * s, (0.078 * s, 0.026 * s, 0.060 * s), "silver")
    skirt = [
        (0.228, 0.174, 0.174, 0.908, "hips", 16, 0.0),
        (0.308, 0.240, 0.248, 0.560, _stride_bone, 22, 0.010),
        (0.338, 0.264, 0.274, 0.420, _stride_bone, 26, 0.016),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, s_rows, [k / (n_s - 1) for k in range(n_s)], 0.016, lambda _i, _j, side: "faction_a" if side == "edge" else "abyss" if side == "in" else "cloth_black")
    _hem_tears(ctx, n_s, (0.0, -0.065, 0.020, -0.055, 0.030, -0.070, 0.015, -0.045))

    # Iron gauntlets & dark reaper boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.064, 0.045), (0.092, 0.065), (0.090, 0.095), (0.078, 0.205)], (lambda i, _j: ("silver", "iron_light", "iron")[i]) if hq else "iron", lq=(0.045, 0.185, 0.098, 0.090))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.094, -0.02), (0.102, 0.015), (0.100, 0.055), (0.088, 0.235)], "leather_dark", lq=(-0.02, 0.235, 0.114, 0.102))

    _dante_feathers(ctx)
    _dante_head(ctx)


def _sankara_head(ctx):
    """Sankara Raiden's boisterous thunder-warrior face: glowing electric-blue eyes, furrowed brows, wide white
    grin framed by a rugged dark beard, glowing electric headband with back ties, and wild spiky black hair."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.016, -0.155), (0.077, 0.034, 0.016, -0.183), (0.074, 0.019, 0.013, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "lightning" if i == 2 else "liftstone", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.190, 0.074), _at(ctx, sign * 0.128, -0.163, 0.092), 0.016 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.036, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.032), (0.022 * s, 0.009 * s, 0.017 * s), 6, 3, "liftstone", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.204, 0.032), (0.012 * s, 0.006 * s, 0.010 * s), 5, 2, "lightning", smooth=False)
                mb.tube(_at(ctx, sign * 0.022, -0.198, 0.074), _at(ctx, sign * 0.130, -0.166, 0.094), 0.016 * s, 0.011 * s, sides=4, color="hair_black")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Boisterous wide white grin framed by rugged short dark beard.
        mb.sphere(_at(ctx, 0.0, -0.118, -0.175), (0.162 * s, 0.118 * s, 0.092 * s), 8 if hq else 5, 4 if hq else 3, "hair_black", smooth=False)
        mb.box(_at(ctx, 0.0, -0.202 if hq else -0.194, -0.096), (0.142 * s, 0.028 * s, 0.056 * s), "eye_dark")
        mb.box(_at(ctx, 0.0, -0.210 if hq else -0.202, -0.086), (0.124 * s, 0.022 * s, 0.024 * s), "enamel")
        mb.box(_at(ctx, 0.0, -0.210 if hq else -0.202, -0.114), (0.112 * s, 0.018 * s, 0.014 * s), "enamel")
        # Full dark hair scalp + wild spiky swept-back thunder-crest hair!
        half = [(0, 0.135), (44, 0.110), (86, 0.032), (126, -0.092), (180, -0.145)] if hq else [(0, 0.132), (70, 0.056), (128, -0.095), (180, -0.145)]
        sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.010 if hq else 0.010, "hair_black")
        spikes = (
            ((-0.14, 0.02, 0.22, -0.25, 0.25, 0.34), (-0.07, -0.04, 0.24, -0.13, 0.22, 0.40), (0.0, -0.06, 0.25, 0.0, 0.20, 0.44), (0.07, -0.04, 0.24, 0.13, 0.22, 0.40), (0.14, 0.02, 0.22, 0.25, 0.25, 0.34), (-0.10, 0.12, 0.18, -0.18, 0.32, 0.26), (0.10, 0.12, 0.18, 0.18, 0.32, 0.26))
            if hq
            else ((-0.12, 0.0, 0.23, -0.23, 0.24, 0.36), (0.0, -0.05, 0.25, 0.0, 0.22, 0.43), (0.12, 0.0, 0.23, 0.23, 0.24, 0.36), (0.0, 0.14, 0.18, 0.0, 0.32, 0.24))
        )
        for x0, y0, z0, x1, y1, z1 in spikes:
            mb.tube(_at(ctx, x0, y0, z0), _at(ctx, x1, y1, z1), 0.056 * s, 0.010 * s, 4, "hair_black")
        # Glowing electric-blue/white headband + fluttering back ties!
        m = 14 if hq else 8
        band = [_at(ctx, 0.222 * math.sin(2 * math.pi * k / m), -0.232 * math.cos(2 * math.pi * k / m), 0.126) for k in range(m + 1)]
        mb.path(band, [0.032 * s] * (m + 1), 4, "lightning", smooth=False)
        for sign in (1, -1):
            mb.tube(_at(ctx, sign * 0.02, 0.235, 0.126), _at(ctx, sign * 0.11, 0.335, 0.015), 0.024 * s, 0.008 * s, 3, "liftstone")


def _sankara_drums(ctx):
    """Iconic arched golden taiko thunder-drum halo (7 drums HQ / 5 LQ) alternating electric blue and fiery orange."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        mb.box(Vector((0.0, 0.215, 1.24)) * s, (0.24 * s, 0.085 * s, 0.22 * s), "gold_dark")
        center = Vector((0.0, 0.275, 1.56)) * s
        # Arched golden ring frame connecting all drums.
        n_ring = 16 if hq else 10
        arc = [center + Vector((0.55 * math.cos(math.radians(-30 + 240 * k / n_ring)), 0.0, 0.55 * math.sin(math.radians(-30 + 240 * k / n_ring)))) * s for k in range(n_ring + 1)]
        mb.path(arc, [0.026 * s] * (n_ring + 1), 5 if hq else 4, "gold", smooth=False)
        for sign in (1, -1):
            mb.tube(Vector((sign * 0.09, 0.235, 1.28)) * s, arc[0 if sign > 0 else -1], 0.022 * s, 0.018 * s, 4, "gold_dark")
        # Taiko drums alternating electric blue (liftstone/lightning) and fire orange (ember/lamp).
        count = 7 if hq else 5
        for k in range(count):
            deg = -25 + 230 * k / (count - 1)
            a = math.radians(deg)
            pos = center + Vector((0.55 * math.cos(a), 0.0, 0.55 * math.sin(a))) * s
            is_blue = k % 2 == 1 if count == 7 else k % 2 == 0
            with mb.xf(sc._scrap_facing(ctx, pos, (0.0, -1.0, 0.0))):
                mb.lathe([(0.105 * s, -0.048 * s), (0.112 * s, 0.0), (0.105 * s, 0.048 * s)], 8 if hq else 5, lambda i, _j: "gold" if i in (0, 2) else "wood_red", smooth=False)
                if hq:
                    for z_face in (-0.050, 0.050):
                        mb.sphere((0, 0, z_face * s), (0.088 * s, 0.088 * s, 0.014 * s), 7, 2, "liftstone" if is_blue else "ember", smooth=False)
                        mb.sphere((0, 0, (z_face + (0.012 if z_face > 0 else -0.012)) * s), (0.044 * s, 0.044 * s, 0.010 * s), 5, 2, "lightning" if is_blue else "lamp", smooth=False)
                else:
                    mb.lathe([(0.084 * s, -0.056 * s), (0.084 * s, 0.056 * s)], 5, "liftstone" if is_blue else "ember", smooth=False)
                    mb.box((0, 0, 0), (0.072 * s, 0.072 * s, 0.128 * s), "lightning" if is_blue else "lamp")


def _sankara_pauldrons(ctx):
    """Broad black-iron warrior pauldrons bordered boldly in gold with lightning-bolt crest ridges."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.215, 0.150, 1.392, 1.308), (0.335, 0.188, 1.396, 1.258), (0.452, 0.200, 1.356, 1.198), (0.518, 0.188, 1.298, 1.148)]
        rows = rows if hq else [rows[0], rows[2], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.020, low), (-deep, low + (top - low) * 0.68), (0.0, top), (deep, low + (top - low) * 0.68), (deep + 0.020, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.85, z - 0.022)) * s for y, z in (arch[4], arch[2], arch[0])])
        arm_rings = 2 if hq else 1
        _closed_solid(
            ctx,
            ["chest"] * (len(rows) - arm_rings) + [f"upper_arm.{side}"] * arm_rings,
            rings,
            lambda i, j: "gold" if (hq and i == len(rows) - 2 and j in (0, 4)) or (not hq and i == 0 and j == 2) else "abyss" if i % 2 else "iron",
        )
        if hq:
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(Vector((sign * 0.355, -0.095, 1.358)) * s, Vector((sign * 0.485, -0.088, 1.268)) * s, 0.022 * s, 0.012 * s, 4, "gold")


def feat_sankara_raiden(ctx):
    """Raijin-Captain Sankara Raiden, from his portrait: arched golden taiko thunder-drum halo alternating
    electric-blue and fiery-orange drums, glowing headband and eyes, spiky dark hair, wide white grin and
    beard, bare muscular bronze torso with crossed leather straps and gold medallions, and gold-trimmed pauldrons."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"skin_mid", "hair_black", "abyss", "iron", "leather", "leather_dark", "enamel", "wood_red", "cloth_black"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Bare muscular bronze torso!
    chest = [(0.268, 0.194, 1.04), (0.306, 0.214, 1.15), (0.332, 0.210, 1.262), (0.264, 0.168, 1.335), (0.128, 0.114, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "skin_mid")
    lower = sc._armada_shell(ctx, "spine", [(0.252, 0.186, 0.90), (0.268, 0.194, 1.10)], "skin_mid")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Crossed brown leather warrior harness straps anchored at twin gold hexagonal chest medallions!
    for sign in (1, -1):
        run = [(sign * 42, 1.32), (sign * 14, 1.16), (-sign * 14, 1.04), (-sign * 38, 0.93)] if hq else [(sign * 42, 1.32), (0, 1.12), (-sign * 38, 0.93)]
        pts = [(on(az, z, 0.020 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.032, 0.012, "leather", "leather_dark", 0.005)
            at, out = on(sign * 30, 1.25, 0.026 + up)
            with mb.xf(sc._scrap_facing(ctx, at * s, out)):
                mb.lathe([(0.044, -0.008), (0.040, 0.016)], 6, "gold", smooth=False)
                mb.sphere((0, 0, 0.018), 0.020, 5, 2, "brass", smooth=False)

    # Wide black-and-gold obi belt + flared dark thunder-warrior war-kilt!
    sc._crew_belt(ctx, 0.278, 0.218, 0.218, 0.888, 0.962, "abyss")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.228 if hq else -0.240, 0.925)) * s, (0.094 * s, 0.028 * s, 0.072 * s), "gold")
    kilt = [
        (0.264, 0.204, 0.204, 0.908, "hips", 16, 0.0),
        (0.312, 0.246, 0.252, 0.640, _stride_bone, 22, 0.008),
        (0.326, 0.258, 0.264, 0.555, _stride_bone, 24, 0.012),
    ]
    n_k = 11 if hq else 7
    k_rows = kilt if hq else [kilt[0], kilt[2]]
    sc._cloth_sheet(ctx, k_rows, [k / (n_k - 1) for k in range(n_k)], 0.018, lambda i, _j, side: "gold" if side == "edge" or (hq and i == 1) else "cloth_black" if side == "in" else "abyss")

    # Gold-trimmed leather bracers & dark war-boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.070, 0.03), (0.106, 0.045), (0.106, 0.08), (0.090, 0.205)], (lambda i, _j: ("gold", "gold_dark", "leather_dark")[i]) if hq else "leather_dark", lq=(0.03, 0.19, 0.114, 0.102))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.106, -0.02), (0.114, 0.02), (0.114, 0.07), (0.100, 0.24)], (lambda i, _j: ("gold", "leather_dark", "abyss")[i]) if hq else "leather_dark", lq=(-0.02, 0.24, 0.128, 0.114))

    _sankara_pauldrons(ctx)
    _sankara_drums(ctx)
    _sankara_head(ctx)


def _zolt_helmet(ctx):
    """Zolt Baros's riveted copper bathysphere diving helmet: barred glowing teal front, side, and top
    portholes, brass neck flange, top grab handle, and side valve knob."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    with mb.bound_to("head"):
        # Heavy spherical burnished-copper diving helmet dome (head-relative).
        mb.sphere(_at(ctx, 0.0, 0.0, 0.055), (0.275 * s, 0.278 * s, 0.268 * s), 12 if hq else 8, 7 if hq else 5, "rust_dark", smooth=hq)
        # Heavy riveted brass neck-ring sealing helmet to corselet.
        with mb.xf(Matrix.Translation(_at(ctx, 0.0, 0.0, -0.155))):
            mb.lathe([(0.242 * s, -0.032 * s), (0.258 * s, 0.0), (0.242 * s, 0.032 * s)], 12 if hq else 8, "brass", smooth=False)
        # Giant front barred glowing teal porthole!
        with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0.0, -0.258, 0.045), (0.0, -1.0, 0.0))):
            mb.lathe([(0.146 * s, -0.028 * s), (0.152 * s, 0.014 * s), (0.132 * s, 0.032 * s), (0.114 * s, 0.032 * s)] if hq else [(0.148 * s, -0.022 * s), (0.142 * s, 0.026 * s)], 12 if hq else 7, "brass", smooth=False)
            mb.sphere((0, 0, 0.026 * s), (0.116 * s, 0.116 * s, 0.026 * s), 9 if hq else 6, 3 if hq else 2, "liftstone", smooth=hq)
            if hq:
                mb.sphere((-0.028 * s, 0.030 * s, 0.042 * s), (0.030 * s, 0.024 * s, 0.012 * s), 5, 2, "wind", smooth=False)
            # Crisscross brass guard bars over the glowing glass.
            for bar_off in ((-0.042, 0.042) if hq else (0.0,)):
                mb.tube((bar_off * s, -0.120 * s, 0.044 * s), (bar_off * s, 0.120 * s, 0.044 * s), 0.011 * s, 0.011 * s, 4, "gold_dark")
                mb.tube((-0.120 * s, bar_off * s, 0.044 * s), (0.120 * s, bar_off * s, 0.044 * s), 0.011 * s, 0.011 * s, 4, "gold_dark")
        # Left & right side barred glowing teal portholes!
        for sign in (1, -1):
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * 0.258, 0.0, 0.055), (sign * 1.0, 0.0, 0.0))):
                mb.lathe([(0.098 * s, -0.020 * s), (0.102 * s, 0.022 * s)], 9 if hq else 6, "brass", smooth=False)
                mb.sphere((0, 0, 0.020 * s), (0.078 * s, 0.078 * s, 0.018 * s), 7 if hq else 5, 2, "liftstone", smooth=False)
                if hq:
                    mb.tube((0.0, -0.080 * s, 0.034 * s), (0.0, 0.080 * s, 0.034 * s), 0.009 * s, 0.009 * s, 3, "gold_dark")
                    mb.tube((-0.080 * s, 0.0, 0.034 * s), (0.080 * s, 0.0, 0.034 * s), 0.009 * s, 0.009 * s, 3, "gold_dark")
        # Top skylight porthole + grab handle + side air-valve knob (HQ).
        with mb.xf(Matrix.Translation(_at(ctx, 0.0, -0.035, 0.302))):
            mb.lathe([(0.098 * s, -0.018 * s), (0.102 * s, 0.022 * s)], 9 if hq else 6, "brass", smooth=False)
            mb.sphere((0, 0, 0.020 * s), (0.076 * s, 0.076 * s, 0.018 * s), 6 if hq else 4, 2, "liftstone", smooth=False)
            if hq:
                mb.tube((0.0, -0.076 * s, 0.032 * s), (0.0, 0.076 * s, 0.032 * s), 0.009 * s, 0.009 * s, 3, "gold_dark")
                mb.tube((-0.076 * s, 0.0, 0.032 * s), (0.076 * s, 0.0, 0.032 * s), 0.009 * s, 0.009 * s, 3, "gold_dark")
        if hq:
            # Copper top grab handle + right-side brass exhaust valve.
            mb.path([_at(ctx, 0.145, 0.085, 0.235), _at(ctx, 0.165, 0.145, 0.305), _at(ctx, 0.095, 0.175, 0.265)], [0.016 * s] * 3, 4, "rust")
            mb.tube(_at(ctx, -0.205, -0.168, -0.095), _at(ctx, -0.245, -0.215, -0.115), 0.026 * s, 0.020 * s, 5, "brass")
            mb.sphere(_at(ctx, -0.248, -0.218, -0.118), 0.024 * s, 5, 2, "gold", smooth=False)


def _zolt_tanks(ctx):
    """Twin vertical copper/brass pressurized air-tanks on Zolt's back with curved air hoses feeding the helmet."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        for sign in (1, -1):
            with mb.xf(Matrix.Translation(Vector((sign * 0.135, 0.275, 1.18)) * s)):
                mb.lathe([(0.092 * s, -0.22 * s), (0.098 * s, 0.16 * s), (0.068 * s, 0.23 * s), (0.0, 0.25 * s)], 8 if hq else 5, lambda i, _j: "brass" if i == 0 else "rust_dark", smooth=False)
            if hq:
                mb.path(
                    [Vector((sign * 0.135, 0.275, 1.43)) * s, Vector((sign * 0.225, 0.235, 1.50)) * s, Vector((sign * 0.255, 0.105, 1.46)) * s],
                    [0.022 * s] * 3,
                    4,
                    "iron_light",
                    smooth=False,
                )


def feat_zolt_baros(ctx):
    """Deep-Diver Zolt 'Kraken-Hull' Baros, from his portrait: massive riveted copper bathysphere helmet
    with barred glowing teal portholes, twin pressurized back air-tanks and hoses, heavy bolted brass
    shoulder corselet, leather harness straps, ship-wheel chest medallion, and weighted brass diving boots."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"rust", "rust_dark", "leather", "leather_dark", "cloth_brown", "iron", "iron_light", "brass", "gold_dark", "silver"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Bulky deep-sea diving suit torso.
    chest = [(0.296, 0.216, 1.04), (0.336, 0.238, 1.15), (0.366, 0.232, 1.262), (0.292, 0.184, 1.335), (0.145, 0.128, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "cloth_brown")
    lower = sc._armada_shell(ctx, "spine", [(0.284, 0.210, 0.90), (0.296, 0.216, 1.10)], "cloth_brown")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Heavy bolted copper shoulder corselet + riveted brass collar flange ring!
    with mb.bound_to("chest"):
        corselet = [(0.345, 1.255), (0.312, 1.325), (0.242, 1.392)] if hq else [(0.345, 1.260), (0.248, 1.390)]
        with mb.xf(Matrix.Diagonal((1.06, 0.88, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in corselet], 12 if hq else 8, lambda i, _j: "brass" if i == 0 else "rust_dark", smooth=False)
        if hq:
            for az in (-60, -30, 0, 30, 60):
                a = math.radians(az)
                mb.sphere(Vector((0.338 * math.sin(a), -0.278 * math.cos(a), 1.285)) * s, 0.018 * s, 4, 2, "silver", smooth=False)
    # Twin vertical dark-leather harness straps with brass buckles!
    for sign in (1, -1):
        run = [(sign * 34, 1.26), (sign * 30, 1.09), (sign * 28, 0.94)] if hq else [(sign * 34, 1.26), (sign * 28, 0.94)]
        pts = [(on(az, z, 0.022 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in run]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.032, 0.012, "leather_dark", "leather", 0.005)
            at, out = on(sign * 31, 1.15, 0.028 + up)
            sc._cr_buckle(ctx, at * s, 0, 0.068, 0.056, "brass", "leather_dark")
    # Small brass ship-wheel medallion centered on chest!
    with mb.bound_to("chest"):
        at, out = on(0, 1.14, 0.024 + up)
        with mb.xf(sc._scrap_facing(ctx, at * s, out)):
            mb.lathe([(0.062 * s, -0.008 * s), (0.062 * s, 0.014 * s)], 8 if hq else 6, "brass", smooth=False)
            mb.sphere((0, 0, 0.016 * s), 0.026 * s, 5, 2, "gold_dark", smooth=False)

    # Heavy weighted brass diving belt + bulky copper-trimmed cuffs & weighted brass diving boots!
    sc._crew_belt(ctx, 0.308, 0.248, 0.248, 0.888, 0.962, "brass")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.256 if hq else -0.270, 0.925)) * s, (0.104 * s, 0.030 * s, 0.074 * s), "iron")
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.076, 0.03), (0.114, 0.045), (0.112, 0.08), (0.094, 0.205)], (lambda i, _j: ("brass", "rust_dark", "leather_dark")[i]) if hq else "brass", lq=(0.03, 0.19, 0.122, 0.108))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.118, -0.02), (0.128, 0.04), (0.124, 0.09), (0.110, 0.25)], (lambda i, _j: ("brass", "iron", "brass")[i]) if hq else "brass", lq=(-0.02, 0.25, 0.140, 0.124))

    _zolt_tanks(ctx)
    _zolt_helmet(ctx)


def _nyx_head(ctx):
    """Nyx's feminine face: violet glowing eyes with winged lashes and arched brows, visible ears, and a fitted black
    panelled half-mask hugging her nose bridge, cheeks and chin."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward under the mask so it never casts a dark beard-like shadow.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.25, -0.165 * s, 1.372 * s))
        # Narrow, intense glowing violet almond eyes with arched dark brows for LQ.
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.036, 0.020, -0.155), (0.077, 0.036, 0.020, -0.198), (0.074, 0.021, 0.017, -0.201), (0.074, 0.009, 0.011, -0.2035))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "plasma" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.026, -0.196, 0.082), _at(ctx, sign * 0.128, -0.166, 0.094), 0.0115 * s, sides=3, color="hair_black")
    else:
        with mb.bound_to("head"):
            for sign in (1, -1):
                # Intense narrowed violet eyes with winged upper lashes & arched brows (no startled bullseye dot).
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.034, -0.190, 0.044), _at(ctx, x, -0.196, 0.054), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.068, -0.166, 0.066), _at(ctx, x + sign * 0.038, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.034, -0.190, 0.038)], 0.007 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.199, 0.032), (0.022 * s, 0.008 * s, 0.018 * s), 7, 3, "plasma", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.204, 0.032), (0.009 * s, 0.005 * s, 0.009 * s), 6, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.007), -0.206, 0.038), (0.005 * s, 0.003 * s, 0.005 * s), 5, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.084), _at(ctx, sign * 0.130, -0.166, 0.095), 0.011 * s, 0.008 * s, sides=4, color="hair_black")
    # Visible ears.
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
    # Fitted black assassin half-mask covering nose bridge, cheeks, mouth and chin.
    if hq:
        rows = [
            (0.012, 0.118, 0.026, 0.012, 0.002, 0.0),
            (-0.022, 0.156, 0.042, 0.024, 0.008, 0.0),
            (-0.074, 0.154, 0.048, 0.028, 0.012, 0.0),
            (-0.132, 0.132, 0.042, 0.024, 0.010, 0.0),
            (-0.190, 0.078, 0.024, 0.014, 0.004, 0.0),
            (-0.214, 0.040, 0.014, 0.008, 0.002, 0.0),
        ]
        _sculpted_mask(ctx, rows, (0.0, 0.34, 0.68, 1.0), lambda i, j: "cloth_black" if j in (0, 1, 2, 3, 4, 5) else "abyss", lift=0.012)
        with mb.bound_to("head"):
            for sign in (1, -1):
                # Crisp slate-grey panel seams across each cheek + tiny cheek rivets.
                seam1 = [_at(ctx, sign * 0.042, _mask_y(0.042, -0.02, 0.042), -0.02), _at(ctx, sign * 0.102, _mask_y(0.102, -0.075, 0.036), -0.075), _at(ctx, sign * 0.088, _mask_y(0.088, -0.155, 0.028), -0.155)]
                sc._wire(ctx, seam1, [0.0038] * 3, "iron_light", (sign * 0.3, -1, 0))
                seam2 = [_at(ctx, sign * 0.088, _mask_y(0.088, -0.068, 0.036), -0.068), _at(ctx, sign * 0.146, _mask_y(0.146, -0.052, 0.024), -0.052)]
                sc._wire(ctx, seam2, [0.0035] * 2, "iron_light", (sign * 0.5, -1, 0))
                for rx, rz in ((0.068, -0.052), (0.056, -0.145)):
                    q = _at(ctx, sign * rx, _mask_y(rx, rz, 0.042), rz)
                    mb.tube(q, q + Vector((sign * 0.3, -1.0, 0.0)) * 0.010 * s, 0.007 * s, 0.004 * s, sides=3, color="iron_light")
    else:
        rows = [
            (0.012, 0.126, 0.028, 0.006, 0.0),
            (-0.088, 0.152, 0.048, 0.018, 0.0),
            (-0.208, 0.048, 0.016, 0.006, 0.0),
        ]
        _sculpted_mask(ctx, rows, (0.0, 0.52, 1.0), "cloth_black", lift=0.016)


def _nyx_hair(ctx):
    """Long loose black hair parted slightly off-center, tucked behind her visible ears, with full back/nape coverage
    cascading down past her shoulders."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_black", "cloth_black", "eye_dark") if hq else ("hair_black", "cloth_black", "hair_black")
    half = [(0, 0.168), (28, 0.146), (52, 0.106), (72, 0.042), (92, -0.03), (122, -0.115), (180, -0.165)] if hq else [(0, 0.164), (44, 0.118), (76, 0.025), (118, -0.115), (180, -0.165)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.012 if hq else 0.02) + 0.026 * min(1.0, 3 * u), "hair_black")

    def lock(sign, *points):
        return [sc._groom_side(ctx, sign * az, z, lift, w) for az, z, lift, w in points]

    locks = []
    for sign in (1, -1):
        locks += [
            (lock(sign, (6, 0.180, 0.016, 0.018), (42, 0.142, 0.046, 0.038), (82, 0.095, 0.052, 0.044), (124, -0.03, 0.048, 0.040)), 0, -sign, True),
            (lock(sign, (10, 0.200, 0.028, 0.020), (50, 0.175, 0.050, 0.038), (98, 0.125, 0.052, 0.042), (144, -0.01, 0.048, 0.040)), 1, -sign, False),
            (lock(sign, (66, 0.055, 0.012, 0.020), (96, -0.005, 0.044, 0.044), (128, -0.08, 0.048, 0.046), (156, -0.17, 0.042, 0.034)), 0, -sign, False),
        ]
    # Full back coverage so rear view never shows bald spots.
    locks.append((lock(1, (180, 0.175, 0.024, 0.068), (180, 0.07, 0.048, 0.082), (180, -0.06, 0.048, 0.086), (180, -0.20, 0.044, 0.062)), 0, 1, True))
    sc._wound_locks(ctx, locks, tones, 0.026, 1.32)

    # Flowing loose black strands falling behind her ears and past her collar/shoulders.
    with mb.bound_to("head"):
        curls = [
            ([(0.135, -0.135, 0.128, 0.012), (0.198, -0.085, 0.050, 0.024), (0.214, -0.050, -0.065, 0.024), (0.218, -0.035, -0.175, 0.018), (0.210, -0.025, -0.255, 0.005)], 1, 1),
            ([(-0.135, -0.135, 0.128, 0.012), (-0.198, -0.085, 0.050, 0.024), (-0.214, -0.050, -0.065, 0.024), (-0.218, -0.035, -0.175, 0.018), (-0.210, -0.025, -0.255, 0.005)], 0, -1),
            ([(0.145, 0.080, 0.020, 0.030), (0.175, 0.155, -0.095, 0.038), (0.165, 0.195, -0.220, 0.032), (0.145, 0.210, -0.320, 0.014)], 0, 1),
            ([(-0.145, 0.080, 0.020, 0.030), (-0.175, 0.155, -0.095, 0.038), (-0.165, 0.195, -0.220, 0.032), (-0.145, 0.210, -0.320, 0.014)], 0, -1),
            ([(0.0, 0.180, 0.030, 0.056), (0.0, 0.225, -0.105, 0.068), (0.0, 0.245, -0.240, 0.058), (0.0, 0.245, -0.355, 0.028)], 1, 1),
        ]
        for run, lit, side in (curls if hq else curls[2:]):
            sc._vane_lock(ctx, run, 5 if hq else 4, 0.022, lit, side, 1.4, tones)


def _nyx_tiara(ctx):
    """Dark metal V-shaped tiara hugging the forehead with one tall central violet crystal and shorter flanking crystals."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        band = [
            _at(ctx, -0.166, -0.106, 0.140),
            _at(ctx, -0.098, -0.172, 0.136),
            _at(ctx, 0.0, -0.204, 0.104),
            _at(ctx, 0.098, -0.172, 0.136),
            _at(ctx, 0.166, -0.106, 0.140),
        ]
        mb.path(band if hq else band[::2], [0.015 * s] * (5 if hq else 3), 4 if hq else 3, "iron")
        crystals = [(0.0, 0.232, 0.040, 0.0), (-0.068, 0.128, 0.026, 0.28), (0.068, 0.128, 0.026, -0.28)]
        if hq:
            crystals += [(-0.122, 0.078, 0.018, 0.48), (0.122, 0.078, 0.018, -0.48)]
        for cx, tall, wide, tilt in crystals:
            z0 = 0.120 + 0.28 * abs(cx)
            y0 = -0.202 + 1.9 * cx * cx
            place = Matrix.Translation(_at(ctx, cx, y0, z0)) @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Scale(s, 4)
            with mb.xf(place):
                mb.tube((0, 0, -0.018), (0, 0, 0.012), wide * 1.12, wide * 0.85, 4, "iron")
                mb.tube((0, 0, 0.008), (0, 0, tall), wide * 0.86, 0.004, 4, "plasma")
                if hq:
                    mb.tube((0, 0, 0.008), (0, 0, -0.022), wide * 0.80, 0.005, 4, "plasma")


def _nyx_rings(ctx):
    """Two crossed tilted glowing violet elliptical rings behind Nyx's head (her signature halo)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sides = 22 if hq else 12
    tube_r = (0.0155 if hq else 0.020) * s
    rx, rz = 0.43 * s, 0.245 * s
    center = Vector((0.0, 0.270, 1.59)) * s
    with mb.bound_to("chest"):
        for tilt_y, tilt_x in ((0.42, 0.20), (-0.42, -0.16)):
            rot = Matrix.Rotation(tilt_y, 4, "Y") @ Matrix.Rotation(tilt_x, 4, "X")
            pts = []
            for k in range(sides):
                a = 2 * math.pi * k / sides
                pts.append(center + (rot @ Vector((rx * math.cos(a), 0.0, rz * math.sin(a)))))
            rings = []
            for k in range(sides):
                p = pts[k]
                along = (pts[(k + 1) % sides] - pts[(k - 1) % sides]).normalized()
                out = (p - center).normalized()
                side = along.cross(out).normalized() * tube_r
                out = side.cross(along).normalized() * tube_r
                rings.append([p + out, p + side, p - out, p - side] if hq else [p + out, p + side * 0.86 - out * 0.5, p - side * 0.86 - out * 0.5])
            rings.append(rings[0])
            mb.loft(rings, "plasma", caps=(False, False), smooth=hq)


def feat_nyx_rift(ctx):
    """Corsair-Queen Nyx of the Void-Rift, from her portrait: twin crossed glowing violet eclipse rings, a dark metal
    crystal tiara, violet eyes over a fitted black half-mask, long loose black hair, high flared collar, draped cloak,
    bronze-trimmed pauldrons and leather straps with bronze clasps."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cloth, dark, bronze = "cloth_black", "abyss", "gold_dark"
    mb.plain = set(mb.plain) | {cloth, dark, "faction_a", "leather", "leather_dark", "hair_black", "skin_light"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Fitted dark jacket / bodice.
    chest = [(0.228, 0.162, 1.04), (0.252, 0.178, 1.15), (0.270, 0.174, 1.262), (0.212, 0.138, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], cloth)
    lower = sc._armada_shell(ctx, "spine", [(0.220, 0.158, 0.9), (0.228, 0.162, 1.1)], cloth)

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.006

    # Bare throat V inside the standing collar + subtle vertical slate center piping.
    cs._laid(ctx, "chest", upper, [(1.383, -32, 32), (1.335, -20, 20), (1.280, -4, 4)] if hq else [(1.383, -32, 32), (1.280, -6, 6)], 5 if hq else 3, "skin_light", 0.011 + up)
    with mb.bound_to("chest"):
        sc._syndicate_piping(ctx, [on(0, z, 0.009 + up)[0] for z in ((1.275, 1.16, 1.05, 0.93) if hq else (1.275, 1.09, 0.93))], 0.0065, "faction_a")

    # Tall flared black collar (open front V) with subtle slate edge trim and tiny bronze rivets.
    sc._armada_collar(ctx, (0.146, 1.350), (0.302, 1.508), 38, cloth, "iron_light", dark, -0.032, 10 if hq else 6)
    if hq:
        with mb.bound_to("chest"):
            for sign in (1, -1):
                mb.sphere(Vector((sign * 0.195, -0.205, 1.445)) * s, 0.011 * s, 5, 3, "gold_dark", smooth=False)

    # Draped black shoulder cloak wrap + flowing back cloak.
    back = [
        (0.242, 0.10, 0.178, 1.31, "chest", 120, 0.0),
        (0.278, 0.10, 0.232, 1.05, "chest", 112, 0.010),
        (0.322, 0.10, 0.282, 0.78, "hips", 108, 0.016),
        (0.365, 0.10, 0.326, 0.46, "hips", 104, 0.022),
    ]
    n = 9 if hq else 5
    sc._cloth_sheet(ctx, back if hq else [back[0], *back[2:]], [k / (n - 1) for k in range(n)], 0.018, lambda _i, _j, side: dark if side == "in" else cloth)
    drape = [
        (0.135, 0.125, 0.135, 1.385, "chest", 22, 0.0),
        (0.245, 0.195, 0.195, 1.320, "chest", 16, 0.004),
        (0.340, 0.220, 0.228, 1.240, sc._mantle_bone, 22, 0.008),
        (0.395, 0.232, 0.258, 1.135, sc._mantle_bone, 34, 0.012),
    ]
    n = 11 if hq else 6
    sc._cloth_sheet(ctx, drape if hq else [drape[0], drape[1], drape[3]], [k / (n - 1) for k in range(n)], 0.016, lambda _i, _j, side: dark if side == "in" else cloth)

    # Sleek split dark coat skirt over dark trousers (moves cleanly with legs; dark cloth with subtle bronze edge only).
    skirt = [
        (0.228, 0.168, 0.168, 0.945, "hips", 16, 0.0),
        (0.268, 0.206, 0.212, 0.72, "hips", 22, 0.006),
        (0.300, 0.238, 0.248, 0.51, _stride_bone, 25, 0.009),
        (0.304, 0.242, 0.252, 0.48, _stride_bone, 26, 0.010),
    ]
    us = [0, 0.032] + [0.032 + 0.936 * k / 7 for k in range(1, 7)] + [0.968, 1] if hq else [0, 0.04, 0.5, 0.96, 1]
    last = len(us) - 2
    skirt_rows = skirt if hq else [skirt[0], skirt[3]]
    sc._cloth_sheet(ctx, skirt_rows, us, 0.016, lambda i, j, side: bronze if side == "edge" or (hq and (j in (0, last) or i == len(skirt_rows) - 2)) else dark if side == "in" else cloth)

    # Dark shoulder pieces (pauldrons) bordered cleanly in bronze (gold_dark), not bright yellow brass.
    for sign, side in ((1, "L"), (-1, "R")):
        rows = [(0.145, 0.118, 1.385, 1.320), (0.245, 0.146, 1.382, 1.280), (0.355, 0.158, 1.358, 1.242), (0.405, 0.154, 1.335, 1.224)]
        rows = rows if hq else [rows[0], rows[3]]
        rings = []
        for x, deep, top, low in rows:
            arch = [(-deep - 0.02, low), (-deep, low + (top - low) * 0.65), (0.0, top), (deep, low + (top - low) * 0.65), (deep + 0.02, low)]
            rings.append([Vector((sign * x, y, z)) * s for y, z in arch] + [Vector((sign * x, y * 0.86, z - 0.02)) * s for y, z in (arch[4], arch[2], arch[0])])
        _closed_solid(ctx, ["chest"] * max(1, len(rows) - 2) + [f"upper_arm.{side}"] * (2 if hq else 1), rings, lambda i, j: bronze if (hq and i == len(rows) - 2) or j in (0, 3, 4, 7) else cloth)

    # Brown leather chest harness straps with bronze square/diamond clasps pinned at the collarbone cloak gathers.
    for sign in (1, -1):
        run = [(sign * 20, 0.94), (sign * 22, 1.07), (sign * 25, 1.20), (sign * 30, 1.30)] if hq else [(sign * 20, 0.95), (sign * 25, 1.18), (sign * 30, 1.30)]
        first = len(mb.verts)
        pts = []
        for az, z in run:
            p, out = on(az, z, 0.0)
            pts.append((p + out * (0.026 + up + (0.024 if hq else 0.038) * max(0.0, (z - 1.12) / 0.18)) * s, out))
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.024 if hq else 0.028, 0.013, "leather", "leather_dark", 0.005)
        cs._rebind(mb, first, lambda q: "chest" if q.z > 1.06 * s else "spine")
        with mb.bound_to("chest"):
            at, out = on(sign * 30, 1.298, 0.0)
            cpos = (at + out * (0.056 + up)) * s
            sc._cr_buckle(ctx, cpos, 45, 0.072, 0.072, bronze, "brass")

    # Dark leather waist belt + bronze diamond buckle.
    sc._crew_belt(ctx, 0.236, 0.178, 0.178, 0.895, 0.942, "leather_dark")
    with mb.bound_to("hips"):
        sc._cr_buckle(ctx, Vector((0, -0.188 if hq else -0.198, 0.918)) * s, 45, 0.064, 0.064, bronze, "brass")

    # Fitted dark sleeve cuffs (4-sided LQ tube with dark end face) & tall dark boots with bronze top bands.
    for side in ("L", "R"):
        sc._crew_cuff(
            ctx,
            f"lower_arm.{side}",
            [(0.060, 0.065), (0.088, 0.075), (0.088, 0.098), (0.076, 0.195)],
            (lambda i, _j: (bronze, bronze, cloth)[i]) if hq else bronze,
            lq=(0.065, 0.18, 0.096, 0.092),
        )
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.090, -0.02), (0.098, 0.01), (0.096, 0.06), (0.084, 0.22)], (lambda i, _j: (bronze, bronze, "leather_dark")[i]) if hq else "leather_dark", lq=(-0.02, 0.22, 0.114, 0.104))

    _nyx_rings(ctx)
    _nyx_head(ctx)
    _nyx_hair(ctx)
    _nyx_tiara(ctx)


# ---- Layer 5: stratum -----------------------------------------------------------------------

def _nefertari_head(ctx):
    """Nefertari Sol's regal bronze face: glowing golden-amber eyes with bold Egyptian winged kohl eyeliner,
    arched dark brows, warm confident smile, and visible ears."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so chin never casts a dark shadow.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.24, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.035, 0.015, -0.155), (0.077, 0.035, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.009, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.032 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "lamp" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.189, 0.080), _at(ctx, sign * 0.132, -0.163, 0.090), 0.012 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.090, -0.096), (0.0, -0.092, -0.114), (0.044, -0.090, -0.096)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                # Bold Egyptian winged kohl eyeliner + golden-amber glowing eyes!
                mb.plate([_at(ctx, x - sign * 0.034, -0.190, 0.044), _at(ctx, x, -0.196, 0.053), _at(ctx, x + sign * 0.038, -0.184, 0.046), _at(ctx, x + sign * 0.076, -0.164, 0.062), _at(ctx, x + sign * 0.038, -0.184, 0.036), _at(ctx, x, -0.196, 0.042), _at(ctx, x - sign * 0.034, -0.190, 0.036)], 0.007 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.021 * s, 0.008 * s, 0.017 * s), 7, 3, "amber", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.010 * s, 0.005 * s, 0.010 * s), 5, 2, "lamp", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.022, -0.198, 0.080), _at(ctx, sign * 0.132, -0.166, 0.092), 0.012 * s, 0.008 * s, sides=4, color="hair_black")
            sc._closed_lips(ctx, ((-0.046, -0.090, -0.094), (-0.024, -0.094, -0.114), (0.0, -0.090, -0.120), (0.024, -0.094, -0.114), (0.046, -0.090, -0.094)), ((-0.050, -0.090), (-0.024, -0.104), (0.0, -0.106), (0.024, -0.104), (0.050, -0.090)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)


def _nefertari_nemes(ctx):
    """Navy-and-gold striped Egyptian nemes headdress (head-relative crown, flaring front lappets, full back
    tail), golden brow fillet, cobra uraeus, and lyre-curved golden Hathor horns cradling a blazing sun disc."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Striped navy-and-gold nemes dome (head-relative).
        dome = [(0.232, 0.104), (0.244, 0.162), (0.228, 0.230), (0.158, 0.282), (0.0, 0.298)] if hq else [(0.236, 0.106), (0.232, 0.228), (0.0, 0.295)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.09, 1.12, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in dome], 12 if hq else 7, lambda i, _j: "gold" if i == 0 else "faction_a" if i % 2 else "gold", smooth=False)
        # Flared striped back curtain covering the entire back of her head cleanly!
        bk_rows = (
            [(0.125, 0.248, 0.248), (0.020, 0.298, 0.268), (-0.085, 0.312, 0.262), (-0.190, 0.278, 0.232), (-0.285, 0.195, 0.192)]
            if hq
            else [(0.125, 0.252, 0.252), (-0.045, 0.306, 0.266), (-0.220, 0.245, 0.215)]
        )
        bk_az = (-98, -65, -32, 0, 32, 65, 98) if hq else (-98, -49, 0, 49, 98)
        bk_in = (98, 0, -98)
        bk_rings = [
            [_at(ctx, rx * math.sin(math.radians(a)), ry * math.cos(math.radians(a)), z) for a in bk_az]
            + [_at(ctx, rx * 0.78 * math.sin(math.radians(a)), ry * 0.78 * math.cos(math.radians(a)), z) for a in bk_in]
            for z, rx, ry in bk_rows
        ]
        _closed_solid(ctx, "head", bk_rings, lambda i, _j: "gold" if i % 2 == 0 else "faction_a", smooth=False)
        # Sweeping flared navy-and-gold striped front lappets framing her face!
        for sign in (1, -1):
            lp_specs = (
                [(0.165, 0.085, -0.02, 0.155), (0.248, 0.115, -0.05, 0.015), (0.252, 0.112, -0.09, -0.135), (0.205, 0.095, -0.13, -0.295)]
                if hq
                else [(0.168, 0.088, -0.02, 0.155), (0.252, 0.115, -0.06, -0.045), (0.210, 0.098, -0.13, -0.285)]
            )
            lp_rings = [
                [
                    _at(ctx, sign * (x - w * 0.55), y - 0.024, z),
                    _at(ctx, sign * (x + w * 0.65), y - 0.020, z),
                    _at(ctx, sign * (x + w * 0.65), y + 0.026, z),
                    _at(ctx, sign * (x - w * 0.55), y + 0.026, z),
                ]
                for x, w, y, z in lp_specs
            ]
            _closed_solid(ctx, "head", lp_rings, lambda i, _j: "gold" if i % 2 == 0 else "faction_a", smooth=False)
        # Golden brow fillet + sculpted golden cobra uraeus!
        m = 12 if hq else 8
        band = [_at(ctx, 0.246 * math.sin(math.pi * (k / m - 0.5)), -0.254 * math.cos(math.pi * (k / m - 0.5)), 0.125) for k in range(m + 1)]
        mb.path(band, [0.022 * s] * (m + 1), 4, "gold", smooth=False)
        mb.path([_at(ctx, 0.0, -0.268, 0.145), _at(ctx, 0.0, -0.288, 0.228), _at(ctx, 0.0, -0.278, 0.288)], [0.028 * s, 0.042 * s, 0.022 * s], 5 if hq else 4, "gold", smooth=False)
        # Lyre-curved golden Hathor horns cradling the blazing sun disc!
        for sign in (1, -1):
            horn = (
                [_at(ctx, sign * 0.025, -0.248, 0.268), _at(ctx, sign * 0.145, -0.245, 0.345), _at(ctx, sign * 0.168, -0.238, 0.485), _at(ctx, sign * 0.135, -0.232, 0.615)]
                if hq
                else [_at(ctx, sign * 0.028, -0.248, 0.268), _at(ctx, sign * 0.165, -0.240, 0.425), _at(ctx, sign * 0.135, -0.232, 0.605)]
            )
            mb.path(horn, [0.028 * s, 0.024 * s, 0.018 * s, 0.006 * s] if hq else [0.028 * s, 0.022 * s, 0.008 * s], 5 if hq else 4, "gold", smooth=False)
        # Blazing solar disc (ember + glowing lamp core)!
        mb.sphere(_at(ctx, 0.0, -0.242, 0.445), (0.125 * s, 0.056 * s, 0.125 * s), 10 if hq else 6, 5 if hq else 3, "ember", smooth=hq)
        mb.sphere(_at(ctx, 0.0, -0.286, 0.445), (0.082 * s, 0.026 * s, 0.082 * s), 8 if hq else 6, 3 if hq else 2, "lamp", smooth=hq)


def feat_nefertari_sun(ctx):
    """Sun-Corsair Queen Nefertari Sol, from her portrait: navy-and-gold striped nemes headdress, golden Hathor
    horns cradling a blazing sun disc, cobra uraeus, glowing amber kohl eyes, jeweled Egyptian usekh collar,
    gold-fringed epaulettes, draped ivory royal gown with navy-and-gold shendyt apron, and golden bracers."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"enamel", "faction_a", "skin_mid", "hair_black", "liftstone", "gem_red"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Draped ivory royal linen gown bodice.
    chest = [(0.218, 0.158, 1.04), (0.246, 0.174, 1.15), (0.264, 0.170, 1.262), (0.210, 0.136, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "enamel")
    lower = sc._armada_shell(ctx, "spine", [(0.210, 0.152, 0.90), (0.218, 0.158, 1.10)], "enamel")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Diagonal golden royal sash across bodice.
    sash_pts = [(on(az, z, 0.018 + up)[0] * s, on(az, z, 0.0)[1]) for az, z in ((-30, 1.30), (0, 1.12), (24, 0.95))]
    with mb.bound_to("chest"):
        sc._armada_strap(ctx, sash_pts, 0.032, 0.010, "gold", "gold_dark", 0.004)
    # Broad jeweled Egyptian usekh collar (gold + royal navy + turquoise + carnelian gems)!
    with mb.bound_to("chest"):
        col = [(0.248, 1.298), (0.205, 1.362), (0.145, 1.392)] if hq else [(0.252, 1.302), (0.152, 1.390)]
        with mb.xf(Matrix.Diagonal((1.05, 0.94, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in col], 12 if hq else 8, lambda i, _j: "faction_a" if i == 0 else "gold", smooth=False)
        if hq:
            for idx, az in enumerate((-52, -26, 0, 26, 52)):
                a = math.radians(az)
                mb.sphere(Vector((0.232 * math.sin(a), -0.218 * math.cos(a), 1.335)) * s, 0.022 * s, 5, 2, "liftstone" if idx % 2 else "gem_red", smooth=False)
    # Gold-fringed royal shoulder epaulettes!
    for sign in (1, -1):
        with mb.bound_to("chest"):
            mb.box(Vector((sign * 0.258, 0.0, 1.328)) * s, (0.142 * s, 0.138 * s, 0.040 * s), "faction_a")
            mb.box(Vector((sign * 0.305, 0.0, 1.318)) * s, (0.088 * s, 0.152 * s, 0.056 * s), "gold")
            mb.box(Vector((sign * 0.338, 0.0, 1.280)) * s, (0.028 * s, 0.146 * s, 0.062 * s), "gold_dark")

    # Golden waist belt + flared ivory robe-skirt with gold & royal-navy border + front shendyt panel!
    sc._crew_belt(ctx, 0.230, 0.174, 0.174, 0.892, 0.954, "gold")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.184 if hq else -0.194, 0.923)) * s, (0.078 * s, 0.024 * s, 0.058 * s), "faction_a")
        mb.box(Vector((0.0, -0.196 if hq else -0.204, 0.740)) * s, (0.115 * s, 0.028 * s, 0.315 * s), "gold")
        mb.box(Vector((0.0, -0.206 if hq else -0.214, 0.740)) * s, (0.068 * s, 0.022 * s, 0.295 * s), "faction_a")
    skirt = [
        (0.222, 0.170, 0.170, 0.906, "hips", 16, 0.0),
        (0.298, 0.234, 0.244, 0.560, _stride_bone, 22, 0.010),
        (0.328, 0.260, 0.270, 0.440, _stride_bone, 26, 0.014),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2]]
    sc._cloth_sheet(ctx, s_rows, [k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold" if side == "edge" or (hq and i == 1) else "faction_a" if side == "in" else "enamel")

    # Wide golden Egyptian wrist bracers & golden greaves/sandals.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.058, 0.05), (0.084, 0.065), (0.082, 0.095), (0.072, 0.195)], (lambda i, _j: ("gold", "faction_a", "gold")[i]) if hq else "gold", lq=(0.05, 0.17, 0.090, 0.084))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.092, -0.02), (0.098, 0.01), (0.096, 0.05), (0.086, 0.22)], (lambda i, _j: ("gold", "gold_dark", "gold")[i]) if hq else "gold_dark", lq=(-0.02, 0.22, 0.108, 0.098))

    _nefertari_head(ctx)
    _nefertari_nemes(ctx)


def feat_aurelius_vance(ctx):
    """Greco-Roman marble rebel: gleaming golden laurel crown, sculpted bronze cuirass, red senator toga-cape."""
    import story_characters as sc
    sc._aurelius_hair(ctx)
    with ctx.mb.bound_to("head"):
        _torus(ctx, "head", (0, 0.01, 0.13), 0.215, 0.035, _q(ctx, 10, 6), 4, "gold")
        # Raised Roman plumed crest behind laurel for silhouette strength.
        ctx.mb.plate([_at(ctx, 0, -0.10, 0.20), _at(ctx, 0, 0.20, 0.38), _at(ctx, 0, 0.28, 0.14)], 0.06 * ctx.s, "gem_red")
    # Draped scarlet & marble senatorial toga-mantle.
    _mantle(ctx, "gem_red", "gold", length=0.76, spread=0.40, back=0.22)
    with ctx.mb.bound_to("chest"):
        ctx.mb.box(_at(ctx, 0, -0.15, -0.34), (0.38 * ctx.w * ctx.s, 0.10 * ctx.s, 0.38 * ctx.s), "enamel", top_scale=1.08)
        ctx.mb.box(_at(ctx, 0, -0.175, -0.34), (0.28 * ctx.w * ctx.s, 0.06 * ctx.s, 0.06 * ctx.s), "gold")
    _shoulder_pauldron(ctx, 1, 0.16, "gold", "enamel")
    _shoulder_pauldron(ctx, -1, 0.16, "gold", "enamel")


def _vikram_head(ctx):
    """Vikram Dev's Mughal sky-maharaja face: warm dark eyes, arched black brows, confident smile,
    curled upturned black handlebar moustache, trimmed goatee/soul patch, and visible ears."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.030 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "wood_dark" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.189, 0.078), _at(ctx, sign * 0.132, -0.163, 0.092), 0.0135 * s, sides=3, color="hair_black")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.094, -0.100), (0.0, -0.096, -0.114), (0.044, -0.094, -0.100)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.064, -0.166, 0.062), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.019 * s, 0.008 * s, 0.016 * s), 6, 3, "wood_dark", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.008 * s, 0.005 * s, 0.008 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.020, -0.198, 0.080), _at(ctx, sign * 0.132, -0.164, 0.094), 0.0145 * s, 0.0095 * s, sides=4, color="hair_black")
            sc._closed_lips(ctx, ((-0.048, -0.094, -0.098), (-0.024, -0.098, -0.114), (0.0, -0.094, -0.120), (0.024, -0.098, -0.114), (0.048, -0.094, -0.098)), ((-0.052, -0.094), (-0.024, -0.105), (0.0, -0.106), (0.024, -0.105), (0.052, -0.094)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Signature curled upturned black handlebar moustache!
            y0 = -0.210 if hq else -0.200
            if hq:
                m_pts = [
                    _at(ctx, 0.0, y0, -0.068),
                    _at(ctx, sign * 0.048, y0 + 0.006, -0.074),
                    _at(ctx, sign * 0.098, y0 + 0.028, -0.082),
                    _at(ctx, sign * 0.126, y0 + 0.048, -0.060),
                    _at(ctx, sign * 0.118, y0 + 0.046, -0.036),
                ]
                m_r = [0.015 * s, 0.018 * s, 0.015 * s, 0.010 * s, 0.005 * s]
                mb.path(m_pts, m_r, 4, "hair_black", smooth=True)
            else:
                m_pts = [
                    _at(ctx, 0.0, y0 - 0.003, -0.062),
                    _at(ctx, sign * 0.084, y0 + 0.018, -0.072),
                    _at(ctx, sign * 0.128, y0 + 0.042, -0.036),
                ]
                mb.path(m_pts, [0.019 * s, 0.021 * s, 0.009 * s], 3, "hair_black", smooth=False)
        # Trimmed black goatee & soul patch contoured closely to his chin.
        mb.sphere(_at(ctx, 0.0, -0.172, -0.146), (0.020 * s, 0.016 * s, 0.022 * s), 5 if hq else 4, 3 if hq else 2, "hair_black", smooth=False)
        mb.sphere(_at(ctx, 0.0, -0.132, -0.204), (0.092 * s, 0.078 * s, 0.056 * s), 8 if hq else 5, 4 if hq else 3, "hair_black", smooth=hq)
        if hq:
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.044, -0.168, -0.155), _at(ctx, sign * 0.066, -0.138, -0.214), 0.018 * s, 0.022 * s, 4, "hair_black")
    half = [(0, 0.138), (48, 0.112), (86, 0.036), (122, -0.082), (180, -0.138)] if hq else [(0, 0.136), (72, 0.064), (128, -0.090), (180, -0.138)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.008 if hq else 0.012, "hair_black")


def _vikram_turban(ctx):
    """Wrapped emerald-green silk Mughal turban with deep-teal under-fold, gold brocade cross-bands,
    draped pearl strands, large central gold-framed glowing cyan-teal brooch gem, and side pearl-drop gem."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Deep forest-teal base cuff wrapping full circumference around head (no exposed rear scalp).
        base = [(0.228, 0.088), (0.244, 0.145), (0.232, 0.195)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.05, 1.08, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in base], 12 if hq else 7, "faction_c", smooth=hq)
        # Lush emerald-green turban dome + overlapping diagonal wrapped silk folds.
        mb.sphere(_at(ctx, 0.0, 0.020, 0.214), (0.278 * s, 0.282 * s, 0.184 * s), 10 if hq else 8, 5 if hq else 4, "faction_a", smooth=hq)
        # Rear lower wrap cushion covering nape down behind ears.
        mb.sphere(_at(ctx, 0.0, 0.135, 0.082), (0.222 * s, 0.155 * s, 0.125 * s), 7 if hq else 5, 3 if hq else 2, "faction_c", smooth=hq)
        for sign in (1, -1):
            wrap = [
                _at(ctx, -sign * 0.068, -0.242, 0.142),
                _at(ctx, sign * 0.058, -0.252, 0.224),
                _at(ctx, sign * 0.222, -0.105, 0.240),
                _at(ctx, sign * 0.242, 0.095, 0.202),
                _at(ctx, sign * 0.095, 0.252, 0.155),
            ]
            if hq:
                mb.path(wrap, [0.052 * s] * 5, 5, "faction_a" if sign == 1 else "faction_c", smooth=True)
            else:
                mb.path([wrap[0], wrap[2], wrap[4]], [0.044 * s] * 3, 4, "faction_a" if sign == 1 else "faction_c", smooth=False)
            # Crisp gold brocade ribbon along the front brow V!
            gwrap = [
                _at(ctx, 0.0, -0.268, 0.238),
                _at(ctx, sign * 0.132, -0.238, 0.188),
                _at(ctx, sign * 0.238, -0.100, 0.128),
                _at(ctx, sign * 0.228, 0.075, 0.108),
            ]
            mb.path(gwrap if hq else gwrap[:3], [0.014 * s] * (4 if hq else 3), 4 if hq else 3, "gold", smooth=False)
        # Draped pearl strands across both sides of the turban in HQ.
        if hq:
            for sign in (1, -1):
                for dz, dip in ((0.010, 0.026), (-0.018, 0.036)):
                    for k in range(4):
                        t = k / 3.0
                        px = sign * (0.072 + 0.168 * t)
                        py = -0.266 + 0.160 * (t ** 1.55)
                        pz = 0.218 + dz - dip * math.sin(math.pi * t)
                        mb.sphere(_at(ctx, px, py, pz), 0.012 * s, 4, 2, "enamel", smooth=False)
        # Large ornate oval gold-framed glowing cyan-teal/emerald centerpiece brooch!
        b_at = _at(ctx, 0.0, -0.296, 0.222)
        with mb.xf(sc._scrap_facing(ctx, b_at, (0, -1, 0.16))):
            mb.sphere((0, 0, 0.004), (0.064, 0.088, 0.024), 8 if hq else 6, 4 if hq else 2, "gold", smooth=False)
            # Push inner glowing gem forward cleanly so LQ facets never z-intersect.
            mb.sphere((0, 0, 0.022 if hq else 0.028), (0.042, 0.060, 0.022), 6 if hq else 4, 3 if hq else 2, "liftstone", smooth=False)
            mb.sphere((0, -0.098, 0.008), (0.014, 0.020, 0.014), 5 if hq else 4, 3 if hq else 2, "enamel", smooth=False)
            if hq:
                mb.sphere((0, 0.096, 0.010), (0.022, 0.026, 0.016), 5, 3, "gold", smooth=False)
        # Smaller right-temple (viewer's left, -X) oval teal/gold gem + pearl drop from portrait!
        sb_at = _at(ctx, -0.176, -0.228, 0.225)
        with mb.xf(sc._scrap_facing(ctx, sb_at, (-0.75, -1, 0.16))):
            mb.sphere((0, 0, 0.004), (0.032, 0.044, 0.016), 6 if hq else 4, 3 if hq else 2, "gold", smooth=False)
            mb.sphere((0, 0, 0.018), (0.020, 0.028, 0.014), 5 if hq else 4, 2, "liftstone", smooth=False)
            if hq:
                mb.sphere((0, -0.056, 0.008), (0.010, 0.016, 0.010), 4, 2, "enamel", smooth=False)


def _vikram_peacock(ctx):
    """Giant fanned emerald-and-teal peacock-feather collar rising behind Vikram's shoulders, anchored to a
    gilded collar-crest spine at the upper back, with bold concentric gold/cobalt/liftstone eyespots."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        # Gilded back collar-mount arc anchoring all feather shafts cleanly (no floating plumes!).
        mount_pts = [
            Vector((math.sin(a) * 0.245, 0.195 + math.cos(a) * 0.015, 1.325 + 0.040 * math.cos(a))) * s
            for a in (-1.2, -0.6, 0.0, 0.6, 1.2)
        ]
        mb.path(mount_pts if hq else mount_pts[::2], [0.026 * s] * (5 if hq else 3), 4 if hq else 3, "gold", smooth=False)
        n = 9 if hq else 6
        for i in range(n):
            t = i / max(1, n - 1)
            a = -1.36 + 2.72 * t
            reach = (0.64 + 0.11 * math.sin(math.pi * t)) if hq else (0.58 + 0.06 * math.sin(math.pi * t))
            base_p = Vector((0.15 * math.sin(a), 0.205, 1.285)) * s
            tip_p = Vector((reach * math.sin(a), 0.260 + 0.045 * abs(math.sin(a)), 1.335 + (reach - 0.10) * math.cos(a))) * s
            # Gold shaft anchored inside the collar-mount arc.
            mb.tube(base_p, tip_p, 0.016 * s, 0.010 * s, 4 if hq else 3, "gold")
            # Lush emerald/teal feathered frond behind the eyespot (radial orientation facing forward).
            mid_p = base_p.lerp(tip_p, 0.72)
            out_dir = (tip_p - base_p).normalized()
            side_dir = out_dir.cross(Vector((0, 1, 0))).normalized()
            if hq:
                w = 0.112 * s
                mb.plate([
                    base_p.lerp(tip_p, 0.30),
                    mid_p - side_dir * w,
                    tip_p - side_dir * (w * 0.76) + out_dir * (0.048 * s),
                    tip_p + out_dir * (0.118 * s),
                    tip_p + side_dir * (w * 0.76) + out_dir * (0.048 * s),
                    mid_p + side_dir * w,
                ], 0.022 * s, "faction_a" if i % 2 == 0 else "faction_c")
                # Concentric peacock eyespot facing slightly outward/forward!
                eye_p = tip_p + Vector((0, -0.022 * s, 0))
                with mb.xf(sc._scrap_facing(ctx, eye_p, (0.25 * math.sin(a), -1.0, 0.08))):
                    mb.sphere((0, 0, 0.002), (0.068, 0.086, 0.018), 6, 2, "gold", smooth=False)
                    mb.sphere((0, -0.006, 0.014), (0.048, 0.060, 0.016), 6, 2, "gem_blue", smooth=False)
                    mb.sphere((0, -0.012, 0.026), (0.028, 0.036, 0.012), 5, 2, "liftstone", smooth=False)
                    mb.sphere((0, -0.016, 0.034), (0.013, 0.016, 0.008), 4, 2, "abyss", smooth=False)
            else:
                w = 0.118 * s
                mb.plate([
                    base_p.lerp(tip_p, 0.38),
                    mid_p - side_dir * w,
                    tip_p - side_dir * (w * 0.58) + out_dir * (0.052 * s),
                    tip_p + side_dir * (w * 0.58) + out_dir * (0.052 * s),
                    mid_p + side_dir * w,
                ], 0.024 * s, "faction_a" if i % 2 == 0 else "faction_c")
                eye_p = tip_p + Vector((0, -0.028 * s, 0))
                with mb.xf(sc._scrap_facing(ctx, eye_p, (0.25 * math.sin(a), -1.0, 0.08))):
                    mb.sphere((0, 0, 0.002), (0.068, 0.084, 0.018), 4, 2, "gold", smooth=False)
                    mb.sphere((0, -0.008, 0.024), (0.040, 0.050, 0.016), 3, 2, "gem_blue" if i % 2 else "liftstone", smooth=False)


def feat_vikram_dev(ctx):
    """Mughal sky-maharaja Vikram Dev, from his portrait: emerald-and-gold jeweled turban with pearl strands
    and cyan-teal brooch, curled black handlebar moustache and goatee, giant fanned peacock-feather collar,
    emerald sherwani with Mandarin collar, pearl chest medallion, and crossed brown leather harness straps."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"faction_a", "faction_c", "enamel", "leather", "leather_dark", "skin_mid", "hair_black", "abyss", "gem_blue", "liftstone"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Emerald silk Mughal sherwani bodice.
    chest = [(0.228, 0.166, 1.04), (0.256, 0.184, 1.15), (0.278, 0.180, 1.265), (0.222, 0.144, 1.338), (0.112, 0.104, 1.388)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "faction_a")
    lower = sc._armada_shell(ctx, "spine", [(0.222, 0.162, 0.90), (0.228, 0.166, 1.10)], "faction_a")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Standing gold-trimmed Mandarin collar in deep emerald teal!
    with mb.bound_to("chest"):
        mcol = [(0.146, 1.348), (0.138, 1.402), (0.132, 1.442)] if hq else [(0.148, 1.350), (0.135, 1.438)]
        with mb.xf(Matrix.Diagonal((1.06, 0.98, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in mcol], 12 if hq else 7, lambda i, _j: "gold" if i == (1 if hq else 0) else "faction_c", smooth=False)
        # Gold trim rim along top of Mandarin collar + vertical front gold placket!
        sc._syndicate_piping(ctx, [on(0, z, 0.010 + up)[0] for z in ((1.345, 1.22, 1.10, 0.95) if hq else (1.345, 1.15, 0.95))], 0.008, "gold")
        # Ornate gold & pearl chest medallion necklace!
        n_pts = [on(az, z, 0.015 + up)[0] for az, z in ((-34, 1.335), (-18, 1.245), (0, 1.205), (18, 1.245), (34, 1.335))]
        mb.path([p * s for p in n_pts], [0.010 * s] * 5, 4 if hq else 3, "enamel", smooth=False)
        med_p = on(0, 1.198, 0.024 + up)[0] * s
        with mb.xf(sc._scrap_facing(ctx, med_p, (0, -1, 0.12))):
            mb.sphere((0, 0, 0.002), (0.044, 0.052, 0.016), 7 if hq else 5, 3 if hq else 2, "gold", smooth=False)
            mb.sphere((0, 0, 0.016), (0.026, 0.032, 0.014), 5 if hq else 4, 2, "liftstone", smooth=False)

    # Crossed brown leather harness straps with brass/gold buckles (straight from portrait!).
    for sign in (1, -1):
        pts = [(on(sign * az, z, 0.020 + up)[0] * s, on(sign * az, z, 0.0)[1]) for az, z in ((42, 1.318), (18, 1.168), (2, 1.015))]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.028, 0.010, "leather", "gold", 0.005)
        # Gold-trimmed emerald shoulder caps.
        with mb.bound_to("chest"):
            mb.box(Vector((sign * 0.275, 0.0, 1.326)) * s, (0.145 * s, 0.142 * s, 0.042 * s), "faction_c")
            mb.box(Vector((sign * 0.312, 0.0, 1.322)) * s, (0.072 * s, 0.148 * s, 0.048 * s), "gold")
    if hq:
        with mb.bound_to("chest"):
            for sign in (1, -1):
                bp = on(sign * 32, 1.280, 0.026)[0] * s
                mb.sphere(bp, 0.018 * s, 5, 3, "gold", smooth=False)

    # Gilded waist sash + emerald centerpiece jewel.
    sc._crew_belt(ctx, 0.236, 0.178, 0.178, 0.892, 0.962, "gold")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.188 if hq else -0.198, 0.927)) * s, (0.074 * s, 0.026 * s, 0.064 * s), "faction_c")
        mb.sphere(Vector((0.0, -0.206 if hq else -0.214, 0.927)) * s, (0.022 * s, 0.014 * s, 0.028 * s), 5 if hq else 4, 2, "liftstone", smooth=False)

    # Flared knee-length Mughal sherwani coat-skirt with open front slit and dedicated narrow gold hem band!
    skirt = [
        (0.228, 0.174, 0.174, 0.908, "hips", 16, 0.0),
        (0.282, 0.218, 0.226, 0.620, _stride_bone, 22, 0.008),
        (0.304, 0.236, 0.244, 0.495, _stride_bone, 24, 0.010),
        (0.312, 0.242, 0.250, 0.452, _stride_bone, 25, 0.011),
    ]
    n_s = 12 if hq else 8
    # Keep dedicated hem band row in BOTH HQ and LQ so gold never floods the LQ skirt!
    s_rows = skirt if hq else [skirt[0], skirt[2], skirt[3]]
    last_band = len(s_rows) - 2
    sc._cloth_sheet(ctx, s_rows, [0.06 + 0.88 * k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold" if side == "edge" or i == last_band else "faction_c" if side == "in" else "faction_a")

    # Gilded wrist cuffs and royal Mughal boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.060, 0.05), (0.086, 0.065), (0.084, 0.105), (0.074, 0.195)], (lambda i, _j: ("gold", "faction_c", "gold")[i]) if hq else "gold", lq=(0.05, 0.17, 0.090, 0.084))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.094, -0.02), (0.100, 0.01), (0.098, 0.032), (0.088, 0.24)], (lambda i, _j: ("gold", "gold_dark", "gold_dark")[i]) if hq else "gold_dark", lq=(-0.02, 0.24, 0.108, 0.098))

    _vikram_head(ctx)
    _vikram_turban(ctx)
    _vikram_peacock(ctx)


def _celestine_head(ctx):
    """Celestine Orbis's celestial-cartographer face: bright sky-blue eyes with dark lashes, soft warm arched brows,
    knowing smile, wavy golden-blonde hair with low curly nape bun and delicate cheek tendrils, and LQ jaw fix."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so her chin never casts a dark beard-like shadow.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.24, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.031 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "gem_blue" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.024, -0.189, 0.078), _at(ctx, sign * 0.128, -0.163, 0.088), 0.0105 * s, sides=3, color="wood_mid")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.092, -0.096), (0.0, -0.094, -0.112), (0.044, -0.092, -0.096)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.068, -0.165, 0.062), _at(ctx, x + sign * 0.036, -0.184, 0.036), _at(ctx, x, -0.196, 0.042), _at(ctx, x - sign * 0.032, -0.190, 0.036)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.021 * s, 0.008 * s, 0.017 * s), 7, 3, "gem_blue", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.009 * s, 0.005 * s, 0.009 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.024, -0.198, 0.078), _at(ctx, sign * 0.128, -0.166, 0.088), 0.011 * s, 0.0075 * s, sides=4, color="wood_mid")
            sc._closed_lips(ctx, ((-0.046, -0.092, -0.096), (-0.022, -0.096, -0.112), (0.0, -0.092, -0.118), (0.022, -0.096, -0.112), (0.046, -0.092, -0.096)), ((-0.050, -0.092), (-0.022, -0.104), (0.0, -0.105), (0.022, -0.104), (0.050, -0.092)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Soft wavy golden-blonde cheek tendrils framing her face (straight from portrait!).
            tendril = [
                _at(ctx, sign * 0.158, -0.095, 0.095),
                _at(ctx, sign * 0.172, -0.108, 0.005),
                _at(ctx, sign * 0.162, -0.118, -0.095),
                _at(ctx, sign * 0.148, -0.122, -0.165),
            ]
            mb.path(tendril if hq else tendril[::2], [0.024 * s, 0.020 * s, 0.016 * s, 0.009 * s] if hq else [0.024 * s, 0.012 * s], 5 if hq else 3, "hair_blond", smooth=hq)
        # Full low curly golden-blonde nape bun wrapping the back of her head cleanly below the tricorne!
        mb.sphere(_at(ctx, 0.0, 0.188, -0.032), (0.195 * s, 0.145 * s, 0.132 * s), 10 if hq else 6, 5 if hq else 3, "hair_blond", smooth=hq)
        mb.sphere(_at(ctx, -0.095, 0.155, -0.072), (0.112 * s, 0.102 * s, 0.098 * s), 7 if hq else 5, 4 if hq else 3, "hair_blond", smooth=hq)
        mb.sphere(_at(ctx, 0.095, 0.155, -0.072), (0.112 * s, 0.102 * s, 0.098 * s), 7 if hq else 5, 4 if hq else 3, "hair_blond", smooth=hq)
    half = [(0, 0.136), (48, 0.108), (88, 0.036), (126, -0.088), (180, -0.142)] if hq else [(0, 0.136), (72, 0.062), (128, -0.094), (180, -0.142)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.012 if hq else 0.015, "hair_blond")


def _celestine_hat(ctx):
    """Celestine's navy-blue gold-trimmed Renaissance tricorne (head-relative crown + curling 3-corner brim),
    pinned on the front-left flap with a glowing cyan-white 8-point gold compass-star brooch."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    corners = ((30, 0.355, 0.15), (150, 0.355, 0.16), (268, 0.405, 0.14))
    walls = {90: 0.285, 208: 0.278, 328: 0.300}
    n = 18 if hq else 9
    rings = [[] for _ in range(7)]
    for k in range(n):
        az = 30 + k * 360 / n
        near = min(corners, key=lambda c: abs((az - c[0] + 180) % 360 - 180))
        top = walls[min(walls, key=lambda c: abs((az - c + 180) % 360 - 180))]
        c = abs(math.cos(math.radians(1.5 * (az - near[0])))) ** 1.5
        reach, high = 0.29 + (near[1] - 0.29) * c, top + (near[2] - top) * c
        a = math.radians(az)
        fold, low = 0.268 + 0.06 * c, 0.118 + 0.006 * c
        for ring, (r, z) in zip(rings, ((0.185, 0.112), (fold, low), (fold + 0.024, low + (high - low) * 0.42), (reach + 0.004, high - (0.022 if hq else 0.03)), (reach + 0.006, high), (reach - 0.018, high - 0.004) if hq else (reach - 0.03, high - 0.022), (0.18, 0.15))):
            ring.append(Vector((r * math.sin(a), 0.01 - r * math.cos(a), z)))
    tilt = Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, 0.135)) @ Matrix.Rotation(math.radians(-4), 4, "Y") @ Matrix.Rotation(math.radians(5), 4, "X") @ Matrix.Translation((0, 0, -0.12))
    with mb.bound_to("head"), mb.xf(tilt):
        # Dedicated gold trim band rows in both HQ and LQ so gold never floods the navy crown!
        mb.loft(rings if hq else rings[:2] + rings[3:], lambda i, _j: "gold" if i in ((3, 4) if hq else (2, 3)) else "navy", caps=(False, False))
        mb.lathe([(0.205, 0.13), (0.20, 0.22), (0.165, 0.288), (0.08, 0.322)] if hq else [(0.21, 0.13), (0.185, 0.25), (0.08, 0.32)], 11 if hq else 7, "navy", smooth=hq)
    # Glowing cyan-white gold compass-star brooch pinned prominently on the front-left flap!
    badge = tilt @ Vector((-0.168, -0.270, 0.228))
    out = Vector((-0.52, -1.0, 0.12))
    with mb.bound_to("head"), mb.xf(sc._scrap_facing(ctx, badge + out.normalized() * 0.010 * s, out)):
        pts = 8 if hq else 4
        r_long = 0.090 if hq else 0.106
        r_short = 0.058 if hq else 0.042
        r_in = 0.026
        poly = []
        for k in range(pts * 2):
            ang = math.pi * k / pts
            rad = (r_long if (k % 4 == 0) else r_short) if (k % 2 == 0) else r_in
            poly.append((rad * math.sin(ang), rad * math.cos(ang), 0.0))
        mb.plate(poly, 0.016, "gold")
        mb.sphere((0, 0, 0.018), (0.036, 0.036, 0.020), 6 if hq else 4, 3 if hq else 2, "liftstone", smooth=False)
        mb.sphere((0, 0, 0.028), (0.018, 0.018, 0.012), 5 if hq else 4, 2, "wind", smooth=False)


def _celestine_rings(ctx):
    """Two giant interlocking golden-brass armillary zodiac rings orbiting diagonally in an X around Celestine's
    shoulders and upper chest (clearing her arms in all poses), anchored to a compact brass back-harness hub."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sides = 24 if hq else 14
    tube_w = (0.022 if hq else 0.024) * s
    tube_t = (0.011 if hq else 0.015) * s
    center = Vector((0.0, 0.04, 1.375)) * s
    with mb.bound_to("chest"):
        # Compact brass astrolabe hub + short mounting struts on her upper back so the rings never float!
        hub = Vector((0.0, 0.215, 1.35)) * s
        mb.sphere(hub, (0.052 * s, 0.028 * s, 0.052 * s), 6 if hq else 4, 3 if hq else 2, "brass", smooth=False)
        for idx, (rx, ry_d, rz, tilt_y, tilt_x, mat) in enumerate((
            (0.455, 0.305, 0.215, 0.42, 0.28, "gold"),
            (0.435, 0.305, 0.215, -0.42, 0.26, "brass"),
        )):
            rot = Matrix.Rotation(tilt_y, 4, "Y") @ Matrix.Rotation(tilt_x, 4, "X")
            pts = []
            for k in range(sides):
                a = 2 * math.pi * k / sides
                pts.append(center + (rot @ Vector((rx * s * math.cos(a), ry_d * s * math.sin(a), rz * s * math.sin(a)))))
            # Keep clean rectangular brass band profile in HQ and lean 3-sided band in LQ!
            rings = []
            for k in range(sides):
                p = pts[k]
                along = (pts[(k + 1) % sides] - pts[(k - 1) % sides]).normalized()
                out = (p - center).normalized()
                side = along.cross(out).normalized() * tube_w
                thick = side.cross(along).normalized() * tube_t
                if hq:
                    rings.append([p + thick + side, p + thick - side, p - thick - side, p - thick + side])
                else:
                    rings.append([p + thick, p + side * 0.86 - thick * 0.5, p - side * 0.86 - thick * 0.5])
            rings.append(rings[0])
            mb.loft(rings, mat, caps=(False, False), smooth=False)
            # Short brass mounting strut connecting rear-most point on each ring to the back hub.
            back_p = max(pts, key=lambda q: q.y)
            mb.tube(hub, back_p, 0.014 * s, 0.010 * s, 4 if hq else 3, "brass")
            if hq:
                for k in range(0, sides, 4):
                    q = pts[k]
                    mb.sphere(q + (q - center).normalized() * (0.014 * s), 0.012 * s, 4, 2, "gold" if (k // 4) % 2 else "liftstone", smooth=False)


def feat_celestine_orbis(ctx):
    """Renaissance celestial-cartographer Celestine Orbis, from her portrait: navy-and-gold tricorne with glowing
    compass-star brooch, wavy blonde hair with low nape bun and cheek tendrils, bright blue eyes, two giant
    interlocking golden-brass armillary zodiac rings, ruffled ivory cravat, brown embroidered waistcoat, and
    high-collared navy astronomer's coat."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"navy", "faction_a", "faction_c", "enamel", "leather", "leather_dark", "hair_blond", "skin_light", "brass", "liftstone", "wind", "gem_blue"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Navy Renaissance astronomer's coat bodice.
    chest = [(0.218, 0.158, 1.04), (0.246, 0.174, 1.15), (0.264, 0.170, 1.262), (0.210, 0.136, 1.335), (0.104, 0.098, 1.385)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "navy")
    lower = sc._armada_shell(ctx, "spine", [(0.210, 0.152, 0.90), (0.218, 0.158, 1.10)], "navy")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Warm brown embroidered waistcoat peeking cleanly inside the open navy coat front!
    cs._laid(ctx, "chest", upper, [(1.345, -26, 26), (1.160, -24, 24), (1.035, -22, 22)] if hq else [(1.345, -26, 26), (1.035, -22, 22)], 5 if hq else 3, "leather", 0.011 + up)
    cs._laid(ctx, "spine", lower, [(1.060, -22, 22), (0.910, -20, 20)], 4 if hq else 3, "leather", 0.011 + up)
    # Ruffled ivory linen cravat / jabot tucked at her throat!
    cs._laid(ctx, "chest", upper, [(1.385, -18, 18), (1.290, -16, 16), (1.195, -10, 10)] if hq else [(1.385, -18, 18), (1.195, -11, 11)], 5 if hq else 3, "enamel", 0.020 + up)
    if hq:
        with mb.bound_to("chest"):
            for rz in (1.275, 1.225):
                rp = on(0, rz, 0.025)[0] * s
                mb.sphere(rp, (0.042 * s, 0.020 * s, 0.026 * s), 5, 3, "enamel", smooth=False)
            mb.sphere(on(0, 1.320, 0.028)[0] * s, 0.016 * s, 5, 2, "gold", smooth=False)
    # Gold lapel trim lines flanking the brown waistcoat.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            sc._syndicate_piping(ctx, [on(sign * az, z, 0.015 + up)[0] for az, z in ((30, 1.340), (26, 1.180), (23, 0.940))], 0.008, "gold")
            # Navy-and-gold shoulder epaulettes.
            mb.box(Vector((sign * 0.258, 0.0, 1.328)) * s, (0.128 * s, 0.126 * s, 0.036 * s), "navy")
            mb.box(Vector((sign * 0.296, 0.0, 1.324)) * s, (0.056 * s, 0.132 * s, 0.042 * s), "gold")

    # Tall upturned navy-and-gold Renaissance collar!
    sc._armada_collar(ctx, (0.144, 1.348), (0.285, 1.490), 38, "navy", "gold", "faction_c", -0.028, 10 if hq else 6)

    # Gold waist belt + brass astrolabe buckle.
    sc._crew_belt(ctx, 0.228, 0.172, 0.172, 0.892, 0.954, "gold")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.184 if hq else -0.194, 0.923)) * s, (0.072 * s, 0.024 * s, 0.056 * s), "brass")

    # Flared navy astronomer's coat-skirt with dedicated narrow gold hem band row in both HQ and LQ!
    skirt = [
        (0.222, 0.170, 0.170, 0.906, "hips", 16, 0.0),
        (0.286, 0.222, 0.232, 0.610, _stride_bone, 22, 0.008),
        (0.312, 0.244, 0.254, 0.485, _stride_bone, 25, 0.011),
        (0.320, 0.250, 0.260, 0.442, _stride_bone, 26, 0.012),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2], skirt[3]]
    last_band = len(s_rows) - 2
    sc._cloth_sheet(ctx, s_rows, [0.06 + 0.88 * k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold" if side == "edge" or i == last_band else "faction_c" if side == "in" else "navy")

    # Gold cuffs and dark leather tall boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.058, 0.05), (0.084, 0.065), (0.082, 0.105), (0.072, 0.195)], (lambda i, _j: ("gold", "navy", "gold")[i]) if hq else "gold", lq=(0.05, 0.17, 0.090, 0.084))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.092, -0.02), (0.098, 0.01), (0.096, 0.030), (0.086, 0.24)], (lambda i, _j: ("gold", "leather_dark", "leather_dark")[i]) if hq else "leather_dark", lq=(-0.02, 0.24, 0.108, 0.098))

    _celestine_head(ctx)
    _celestine_hat(ctx)
    _celestine_rings(ctx)


def _seraphina_head(ctx):
    """Seraphina Dawn's phoenix-marshal face: warm golden-amber eyes with dark winged lashes, arched copper-red brows,
    confident smile, LQ jaw fix, and lush fiery-red hair flowing behind her neck plus a tall swept high ponytail."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        # Pull shared LQ jaw forward so her chin never casts a dark shadow.
        for i, v in enumerate(mb.verts):
            if mb.vert_bones[i] == "head" and v.z < 1.37 * s and v.y < -0.05 * s:
                mb.verts[i] = Vector((v.x * 1.24, -0.165 * s, 1.372 * s))
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.031 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "amber" if i == 2 else "eye_white", caps=(False, True))
                mb.tube(_at(ctx, sign * 0.022, -0.189, 0.078), _at(ctx, sign * 0.128, -0.163, 0.090), 0.0115 * s, sides=3, color="hair_red")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.092, -0.096), (0.0, -0.094, -0.112), (0.044, -0.092, -0.096)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.036, -0.184, 0.046), _at(ctx, x + sign * 0.068, -0.165, 0.064), _at(ctx, x + sign * 0.036, -0.184, 0.036), _at(ctx, x, -0.196, 0.042), _at(ctx, x - sign * 0.032, -0.190, 0.036)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.021 * s, 0.008 * s, 0.017 * s), 6, 3, "amber", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.010 * s, 0.005 * s, 0.010 * s), 5, 2, "lamp", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                mb.tube(_at(ctx, sign * 0.022, -0.198, 0.080), _at(ctx, sign * 0.130, -0.166, 0.092), 0.012 * s, 0.008 * s, sides=4, color="hair_red")
            sc._closed_lips(ctx, ((-0.046, -0.092, -0.096), (-0.022, -0.096, -0.112), (0.0, -0.092, -0.118), (0.022, -0.096, -0.112), (0.046, -0.092, -0.096)), ((-0.050, -0.092), (-0.022, -0.104), (0.0, -0.105), (0.022, -0.104), (0.050, -0.092)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            # Swept-back fiery-red side curls fanning out behind her neck.
            lock = [
                _at(ctx, sign * 0.168, 0.045, 0.045),
                _at(ctx, sign * 0.215, 0.145, -0.068),
                _at(ctx, sign * 0.235, 0.195, -0.195),
            ]
            mb.path(lock if hq else [lock[0], lock[2]], [0.058 * s, 0.068 * s, 0.030 * s] if hq else [0.058 * s, 0.036 * s], 5 if hq else 3, "hair_red", smooth=hq)
        # Lush fiery-red flowing back cascade covering the entire rear of her head.
        mb.sphere(_at(ctx, 0.0, 0.148, 0.005), (0.215 * s, 0.148 * s, 0.185 * s), 8 if hq else 5, 4 if hq else 3, "hair_red", smooth=hq)
        mb.sphere(_at(ctx, 0.0, 0.175, -0.135), (0.205 * s, 0.132 * s, 0.115 * s), 7 if hq else 5, 3 if hq else 2, "hair_red", smooth=hq)
        # Signature tall fiery-red high ponytail/plume bursting up from the golden crest clasp!
        plume = [
            _at(ctx, 0.0, 0.025, 0.235),
            _at(ctx, 0.0, 0.095, 0.365),
            _at(ctx, 0.0, 0.215, 0.435),
            _at(ctx, 0.0, 0.315, 0.315),
        ]
        prads = [0.088 * s, 0.112 * s, 0.095 * s, 0.028 * s]
        mb.path(plume if hq else [plume[0], plume[1], plume[3]], prads if hq else [prads[0], prads[1], prads[3]], 6 if hq else 4, "hair_red", smooth=hq)
        if hq:
            # Side flare wisps in the fiery ponytail.
            for sign in (1, -1):
                wisp = [_at(ctx, sign * 0.045, 0.105, 0.345), _at(ctx, sign * 0.095, 0.205, 0.395), _at(ctx, sign * 0.105, 0.275, 0.295)]
                mb.path(wisp, [0.052 * s, 0.048 * s, 0.016 * s], 4, "hair_red", smooth=True)
    half = [(0, 0.138), (48, 0.108), (88, 0.036), (126, -0.088), (180, -0.142)] if hq else [(0, 0.138), (72, 0.062), (128, -0.094), (180, -0.142)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.012 if hq else 0.015, "hair_red")


def _seraphina_helm(ctx):
    """Open-faced golden winged Valkyrie/phoenix helm: V-pointed brow diadem, sleek cheek-guards,
    temple medallions anchoring twin swept-up golden wing-ears, and crest clasp around the red plume."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Contoured golden brow diadem band wrapping full circumference around her temples!
        band = [(0.228, 0.102), (0.236, 0.142), (0.226, 0.178)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Diagonal((1.05, 1.07, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in band], 12 if hq else 7, "gold", smooth=False)
        # Sculpted V-pointed golden brow shield over her nose bridge!
        mb.plate([
            _at(ctx, -0.118, -0.222, 0.172),
            _at(ctx, -0.045, -0.242, 0.195),
            _at(ctx, 0.0, -0.248, 0.232),
            _at(ctx, 0.045, -0.242, 0.195),
            _at(ctx, 0.118, -0.222, 0.172),
            _at(ctx, 0.065, -0.238, 0.108),
            _at(ctx, 0.0, -0.252, 0.064),
            _at(ctx, -0.065, -0.238, 0.108),
        ], 0.022 * s, "gold")
        if hq:
            mb.plate([
                _at(ctx, -0.048, -0.256, 0.148),
                _at(ctx, 0.0, -0.264, 0.195),
                _at(ctx, 0.048, -0.256, 0.148),
                _at(ctx, 0.0, -0.266, 0.098),
            ], 0.012 * s, "gold_dark")
        # Golden crest collar/clasp holding the base of her red high ponytail!
        clasp = [(0.118, 0.215), (0.105, 0.278), (0.088, 0.305)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Translation((0.0, 0.03 * s, 0.0)) @ Matrix.Rotation(math.radians(-14), 4, "X")):
            mb.lathe([(r * s, z * s) for r, z in clasp], 8 if hq else 6, "gold", smooth=False)
        # Twin sleek golden cheek-guards + temple medallions + dramatic swept-up golden wing-ears!
        for sign in (1, -1):
            mb.plate([
                _at(ctx, sign * 0.208, -0.095, 0.115),
                _at(ctx, sign * 0.228, -0.025, 0.108),
                _at(ctx, sign * 0.205, -0.032, -0.108),
                _at(ctx, sign * 0.172, -0.125, -0.132),
                _at(ctx, sign * 0.185, -0.138, 0.018),
            ], 0.020 * s, "gold")
            # Circular temple medallion anchoring the golden wing-ear.
            mb.sphere(_at(ctx, sign * 0.242, -0.035, 0.132), (0.026 * s, 0.048 * s, 0.048 * s), 6 if hq else 4, 3 if hq else 2, "gold_dark", smooth=False)
            # Swept-up multi-feather golden wing-ears!
            if hq:
                for k, (dy, dz, fw) in enumerate(((0.195, 0.375, 0.045), (0.228, 0.285, 0.040), (0.238, 0.195, 0.035))):
                    mb.plate([
                        _at(ctx, sign * 0.242, -0.020, 0.125),
                        _at(ctx, sign * (0.308 + (2 - k) * 0.030), dy * 0.62, dz * 0.72),
                        _at(ctx, sign * (0.352 + (2 - k) * 0.038), dy, dz),
                        _at(ctx, sign * (0.282 + (2 - k) * 0.025), dy * 0.80, dz - fw * 2.1),
                    ], 0.020 * s, "gold" if k != 1 else "gold_dark")
            else:
                mb.plate([
                    _at(ctx, sign * 0.240, -0.025, 0.122),
                    _at(ctx, sign * 0.382, 0.195, 0.365),
                    _at(ctx, sign * 0.352, 0.225, 0.205),
                    _at(ctx, sign * 0.248, 0.085, 0.102),
                ], 0.022 * s, "gold")


def _seraphina_wings(ctx):
    """Blazing swept phoenix wings anchored to a golden back wing-harness plate on the chest bone,
    layered in lamp-gold tips, ember-orange mid feathers, and amber-crimson coverts."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        # Central golden back wing-harness plate grounding both wings firmly to her armor!
        mb.box(Vector((0.0, 0.202, 1.255)) * s, (0.235 * s, 0.056 * s, 0.165 * s), "gold")
        mb.sphere(Vector((0.0, 0.228, 1.265)) * s, (0.045 * s, 0.028 * s, 0.055 * s), 6 if hq else 4, 2, "ember", smooth=False)
        for sign in (1, -1):
            # Rising golden inner wing spar tucked cleanly behind the top feather leading edge.
            spar = [
                Vector((sign * 0.095, 0.214, 1.275)) * s,
                Vector((sign * 0.305, 0.258, 1.425)) * s,
                Vector((sign * 0.495, 0.292, 1.565)) * s,
            ]
            mb.path(spar if hq else [spar[0], spar[2]], [0.026 * s, 0.018 * s, 0.010 * s] if hq else [0.026 * s, 0.012 * s], 4 if hq else 3, "gold", smooth=False)
            # Layered blazing feather blades sweeping upward and outward!
            feathers = (
                [
                    ((0.17, 0.23, 1.32), (0.68, 0.32, 1.78), 0.118, "lamp"),
                    ((0.19, 0.23, 1.28), (0.74, 0.32, 1.61), 0.114, "gold"),
                    ((0.18, 0.23, 1.24), (0.68, 0.30, 1.43), 0.108, "ember"),
                    ((0.16, 0.23, 1.20), (0.58, 0.28, 1.27), 0.102, "ember"),
                    ((0.13, 0.22, 1.16), (0.46, 0.26, 1.12), 0.094, "amber"),
                ]
                if hq
                else [
                    ((0.17, 0.23, 1.32), (0.66, 0.32, 1.76), 0.125, "lamp"),
                    ((0.19, 0.23, 1.27), (0.70, 0.31, 1.56), 0.122, "gold"),
                    ((0.18, 0.23, 1.22), (0.62, 0.29, 1.36), 0.118, "ember"),
                    ((0.14, 0.22, 1.17), (0.48, 0.27, 1.16), 0.108, "amber"),
                ]
            )
            for b, t, width, col in feathers:
                bp = Vector((sign * b[0], b[1], b[2])) * s
                tp = Vector((sign * t[0], t[1], t[2])) * s
                mid = bp.lerp(tp, 0.62)
                out_d = (tp - bp).normalized()
                side_d = out_d.cross(Vector((0, 1, 0))).normalized() * (width * s)
                mb.plate([
                    bp,
                    mid + side_d * 0.65,
                    tp + out_d * (0.045 * s),
                    mid - side_d * 0.85,
                ], 0.020 * s, col)
                if hq:
                    # Darker crimson covert overlap on lower feathers matching portrait warmth.
                    mb.plate([
                        bp,
                        bp.lerp(tp, 0.42) + side_d * 0.42,
                        bp.lerp(tp, 0.56),
                        bp.lerp(tp, 0.42) - side_d * 0.52,
                    ], 0.026 * s, "faction_a")


def feat_seraphina_dawn(ctx):
    """Phoenix Marshal Seraphina Dawn, from her portrait: open-faced golden winged phoenix helm with fiery-red
    high ponytail and flowing hair, blazing swept phoenix wings, ivory-and-gold paladin cuirass with brown leather
    shoulder straps, layered pauldrons, crimson-lined surcoat skirt, and armored boots."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"enamel", "faction_a", "faction_c", "leather", "hair_red", "skin_light", "amber", "ember", "lamp"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Ivory enamel paladin cuirass bodice.
    chest = [(0.220, 0.158, 1.04), (0.248, 0.174, 1.15), (0.268, 0.172, 1.264), (0.214, 0.138, 1.338), (0.106, 0.100, 1.388)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "enamel")
    lower = sc._armada_shell(ctx, "spine", [(0.212, 0.152, 0.90), (0.220, 0.158, 1.10)], "enamel")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Standing ivory-and-gold armored gorget/collar!
    with mb.bound_to("chest"):
        gor = [(0.148, 1.348), (0.138, 1.404), (0.132, 1.442)] if hq else [(0.150, 1.350), (0.136, 1.438)]
        with mb.xf(Matrix.Diagonal((1.06, 0.98, 1.0, 1.0))):
            mb.lathe([(r * s, z * s) for r, z in gor], 12 if hq else 7, lambda i, _j: "gold" if i == (1 if hq else 0) else "enamel", smooth=False)
        # Golden V-chest chevron & phoenix crest diamond on her ivory breastplate!
        for sign in (1, -1):
            sc._syndicate_piping(ctx, [on(sign * az, z, 0.015 + up)[0] for az, z in ((36, 1.332), (18, 1.272), (0, 1.232))], 0.009, "gold")
        crest_p = on(0, 1.158, 0.022 + up)[0] * s
        with mb.xf(sc._scrap_facing(ctx, crest_p, (0, -1, 0.10))):
            mb.plate([(0, 0.056, 0), (0.036, 0, 0), (0, -0.056, 0), (-0.036, 0, 0)], 0.014, "gold")
            if hq:
                for sign in (1, -1):
                    mb.plate([(sign * 0.030, 0.010, 0), (sign * 0.095, 0.052, 0), (sign * 0.072, 0.002, 0)], 0.010, "gold")
                    mb.plate([(sign * 0.028, -0.010, 0), (sign * 0.078, 0.014, 0), (sign * 0.058, -0.022, 0)], 0.008, "amber")

    # Twin vertical brown leather harness straps with brass buckles (directly from portrait!).
    for sign in (1, -1):
        pts = [(on(sign * az, z, (0.020 if hq else 0.026) + up)[0] * s, on(sign * az, z, 0.0)[1]) for az, z in ((36, 1.328), (34, 1.168), (28, 0.960))]
        with mb.bound_to("chest"):
            sc._armada_strap(ctx, pts, 0.028, 0.012, "leather", "gold", 0.005)
            # Layered ivory-and-gold paladin shoulder pauldrons!
            mb.sphere(Vector((sign * 0.285, 0.0, 1.305)) * s, (0.118 * s, 0.132 * s, 0.095 * s), 8 if hq else 5, 4 if hq else 2, "enamel", smooth=hq)
            mb.box(Vector((sign * 0.312, 0.0, 1.258)) * s, (0.105 * s, 0.142 * s, 0.036 * s), "gold")
            mb.box(Vector((sign * 0.325, 0.0, 1.218)) * s, (0.095 * s, 0.132 * s, 0.038 * s), "enamel")
            if hq:
                bp = on(sign * 34, 1.258, 0.028)[0] * s
                mb.box(bp, (0.038 * s, 0.022 * s, 0.038 * s), "gold")

    # Golden waist belt + flared ivory-and-crimson paladin surcoat skirt with dedicated narrow gold hem!
    sc._crew_belt(ctx, 0.228, 0.172, 0.172, 0.892, 0.958, "gold")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.184 if hq else -0.194, 0.925)) * s, (0.072 * s, 0.024 * s, 0.060 * s), "faction_a")
    skirt = [
        (0.222, 0.170, 0.170, 0.906, "hips", 16, 0.0),
        (0.288, 0.222, 0.232, 0.610, _stride_bone, 22, 0.008),
        (0.314, 0.244, 0.254, 0.488, _stride_bone, 25, 0.011),
        (0.322, 0.250, 0.260, 0.445, _stride_bone, 26, 0.012),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2], skirt[3]]
    last_band = len(s_rows) - 2
    sc._cloth_sheet(ctx, s_rows, [0.08 + 0.84 * k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold" if side == "edge" or i == last_band else "faction_a" if side == "in" else "enamel")

    # Plated gold/ivory gauntlets and gold_dark armored paladin boots with narrow gold knee rim!
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.058, 0.05), (0.084, 0.065), (0.082, 0.105), (0.072, 0.195)], (lambda i, _j: ("gold", "enamel", "gold")[i]) if hq else "gold", lq=(0.05, 0.17, 0.090, 0.084))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.094, -0.02), (0.100, 0.01), (0.098, 0.032), (0.088, 0.24)], (lambda i, _j: ("gold", "gold_dark", "gold_dark")[i]) if hq else "gold_dark", lq=(-0.02, 0.24, 0.108, 0.098))

    _seraphina_head(ctx)
    _seraphina_helm(ctx)
    _seraphina_wings(ctx)


def _maximilian_head(ctx):
    """Maximilian Glass's aristocratic face: olive-green eyes, grey left brow, sly confident smile, visible ears,
    and an asymmetric sculpted half-gold Baroque opera mask over his right eye/cheek (-X) with an open eye cutout."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hidden = sc._under_hair(ctx, -0.09)
    sc._shed(ctx, ("head", "neck"), hidden)
    if not hq:
        with mb.bound_to("head"):
            for sign in (1, -1):
                steps = ((0.077, 0.034, 0.015, -0.155), (0.077, 0.034, 0.015, -0.183), (0.074, 0.019, 0.012, -0.1855), (0.074, 0.009, 0.008, -0.1875))
                rings = [[_at(ctx, sign * x + a * w, y, 0.031 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, w, h, y in steps]
                mb.loft(rings, lambda i, j: "eye_dark" if (i, j) == (0, 0) else "toxic" if i == 2 else "eye_white", caps=(False, True))
                if sign == 1:
                    mb.tube(_at(ctx, 0.024, -0.189, 0.078), _at(ctx, 0.128, -0.163, 0.088), 0.0115 * s, sides=3, color="hair_gray")
            sc._crew_nose(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.092, -0.096), (0.0, -0.094, -0.112), (0.048, -0.088, -0.094)), "wood_red")
    else:
        with mb.bound_to("head"):
            sc._crew_nose(ctx)
            for sign in (1, -1):
                x = sign * 0.076
                mb.plate([_at(ctx, x - sign * 0.032, -0.190, 0.044), _at(ctx, x, -0.196, 0.052), _at(ctx, x + sign * 0.034, -0.184, 0.046), _at(ctx, x + sign * 0.062, -0.166, 0.060), _at(ctx, x + sign * 0.034, -0.184, 0.038), _at(ctx, x, -0.196, 0.044), _at(ctx, x - sign * 0.032, -0.190, 0.038)], 0.006 * s, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.075, -0.198, 0.031), (0.020 * s, 0.008 * s, 0.016 * s), 6, 3, "toxic", smooth=True)
                mb.sphere(_at(ctx, sign * 0.075, -0.203, 0.031), (0.009 * s, 0.005 * s, 0.009 * s), 5, 2, "eye_dark", smooth=False)
                mb.sphere(_at(ctx, sign * (0.075 - 0.006), -0.205, 0.036), (0.004 * s, 0.003 * s, 0.004 * s), 4, 2, "eye_white", smooth=False)
                if sign == 1:
                    mb.tube(_at(ctx, 0.024, -0.198, 0.078), _at(ctx, 0.130, -0.166, 0.088), 0.012 * s, 0.008 * s, sides=4, color="hair_gray")
            sc._closed_lips(ctx, ((-0.046, -0.092, -0.096), (-0.022, -0.096, -0.112), (0.0, -0.092, -0.118), (0.024, -0.096, -0.110), (0.050, -0.088, -0.092)), ((-0.050, -0.092), (-0.022, -0.104), (0.0, -0.105), (0.024, -0.102), (0.052, -0.088)), "wood_red")
    with mb.bound_to("head"):
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Asymmetric half-gold Baroque opera mask over his RIGHT eye/brow/cheek (-X, viewer's left!)
        # Built as 4 panels framing the right eye opening cleanly so his olive-green eye shines through!
        m_y = -0.194 if hq else -0.190
        thick = 0.014 * s
        # Upper brow plate curving over his right eye and sweeping down across the nose bridge.
        mb.plate([
            _at(ctx, 0.022, m_y, 0.108),
            _at(ctx, -0.032, m_y - 0.008, 0.125),
            _at(ctx, -0.128, m_y + 0.018, 0.116),
            _at(ctx, -0.184, m_y + 0.068, 0.072),
            _at(ctx, -0.124, m_y + 0.024, 0.060),
            _at(ctx, -0.038, m_y - 0.002, 0.060),
            _at(ctx, 0.014, m_y + 0.002, 0.064),
        ], thick, "gold")
        # Inner nose-bridge bar flanking the right eye toward center.
        mb.plate([
            _at(ctx, 0.014, m_y + 0.002, 0.064),
            _at(ctx, -0.034, m_y + 0.002, 0.060),
            _at(ctx, -0.034, m_y + 0.004, 0.006),
            _at(ctx, 0.018, m_y + 0.008, -0.028),
            _at(ctx, 0.024, m_y + 0.006, 0.022),
        ], thick, "gold")
        # Outer temple wing sweeping down behind the right eye.
        mb.plate([
            _at(ctx, -0.184, m_y + 0.068, 0.072),
            _at(ctx, -0.194, m_y + 0.088, -0.008),
            _at(ctx, -0.132, m_y + 0.038, -0.048),
            _at(ctx, -0.120, m_y + 0.024, 0.008),
            _at(ctx, -0.124, m_y + 0.024, 0.060),
        ], thick, "gold")
        # Sculpted cheekbone sweep under the right eye.
        mb.plate([
            _at(ctx, -0.120, m_y + 0.024, 0.008),
            _at(ctx, -0.132, m_y + 0.038, -0.048),
            _at(ctx, -0.052, m_y + 0.012, -0.056),
            _at(ctx, 0.018, m_y + 0.008, -0.028),
            _at(ctx, -0.034, m_y + 0.004, 0.006),
        ], thick, "gold")
        if hq:
            # Subtle antique-gold filigree rim along top/bottom cheek border.
            mb.path([_at(ctx, 0.020, m_y - 0.010, 0.106), _at(ctx, -0.062, m_y - 0.014, 0.126), _at(ctx, -0.158, m_y + 0.024, 0.104)], [0.006 * s] * 3, 4, "gold_dark", smooth=False)
            mb.path([_at(ctx, -0.172, m_y + 0.048, -0.016), _at(ctx, -0.095, m_y + 0.012, -0.054), _at(ctx, 0.014, m_y - 0.002, -0.028)], [0.006 * s] * 3, 4, "gold_dark", smooth=False)


def _maximilian_wig(ctx):
    """Towering Baroque curled powdered white wig: voluminous pompadour crown, stacked horizontal side rolls,
    and full wavy white cascade covering the entire back of his head down past his nape."""
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Towering Baroque pompadour crown!
        mb.sphere(_at(ctx, 0.0, 0.022, 0.195), (0.248 * s, 0.252 * s, 0.188 * s), 10 if hq else 8, 5 if hq else 4, "hair_white", smooth=hq)
        if hq:
            mb.sphere(_at(ctx, 0.0, -0.068, 0.274), (0.168 * s, 0.132 * s, 0.098 * s), 8, 4, "hair_white", smooth=True)
            mb.sphere(_at(ctx, -0.088, -0.062, 0.260), (0.105 * s, 0.115 * s, 0.088 * s), 7, 3, "hair_white", smooth=True)
            mb.sphere(_at(ctx, 0.088, -0.062, 0.260), (0.105 * s, 0.115 * s, 0.088 * s), 7, 3, "hair_white", smooth=True)
        else:
            mb.sphere(_at(ctx, 0.0, -0.055, 0.252), (0.178 * s, 0.136 * s, 0.102 * s), 6, 3, "hair_white", smooth=False)
        # Stacked horizontal curled white side rolls framing his temples and ears!
        roll_z = (0.095, 0.022, -0.052) if hq else (0.078, -0.028)
        for sign in (1, -1):
            for rz in roll_z:
                mb.sphere(_at(ctx, sign * 0.228, 0.018, rz), (0.076 * s, 0.118 * s, 0.048 * s), 6 if hq else 4, 3 if hq else 2, "hair_white", smooth=hq)
        # Full wavy curled white back wig cascade covering the entire rear of his head down past his nape!
        mb.sphere(_at(ctx, 0.0, 0.145, 0.025), (0.218 * s, 0.148 * s, 0.175 * s), 8 if hq else 5, 4 if hq else 3, "hair_white", smooth=hq)
        mb.sphere(_at(ctx, 0.0, 0.172, -0.135), (0.212 * s, 0.128 * s, 0.122 * s), 7 if hq else 5, 3 if hq else 2, "hair_white", smooth=hq)
        if hq:
            for sign in (1, -1):
                curl = [_at(ctx, sign * 0.145, 0.155, -0.065), _at(ctx, sign * 0.185, 0.182, -0.185), _at(ctx, sign * 0.165, 0.175, -0.265)]
                mb.path(curl, [0.056 * s, 0.060 * s, 0.028 * s], 4, "hair_white", smooth=True)
    half = [(0, 0.142), (48, 0.114), (86, 0.036), (122, -0.086), (180, -0.142)] if hq else [(0, 0.140), (72, 0.064), (128, -0.092), (180, -0.142)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda _az, _u: 0.012 if hq else 0.015, "hair_white")


def _maximilian_epaulets(ctx):
    """Ornate golden-brass Baroque oval shoulder epaulettes topped with a gleaming crystal jewel, dangling
    shimmering crystal-prism chandelier pendants cleanly around both shoulders."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("chest"):
        for sign in (1, -1):
            # Ornate golden-brass oval epaulette deck + top crystal jewel.
            ep_p = Vector((sign * 0.285, 0.0, 1.326)) * s
            mb.sphere(ep_p, (0.122 * s, 0.132 * s, 0.046 * s), 8 if hq else 5, 3 if hq else 2, "gold", smooth=False)
            mb.box(Vector((sign * 0.308, 0.0, 1.305)) * s, (0.095 * s, 0.138 * s, 0.028 * s), "brass")
            mb.sphere(Vector((sign * 0.292, -0.008, 1.368)) * s, (0.036 * s, 0.036 * s, 0.028 * s), 5 if hq else 4, 2, "lightning", smooth=False)
            # Dangling crystal-prism chandelier drops fanning along the curved epaulette rim!
            angles = (-1.15, -0.58, 0.0, 0.58, 1.15) if hq else (-0.85, 0.0, 0.85)
            for idx, ang in enumerate(angles):
                px = sign * ((0.295 + 0.078 * math.cos(ang)) if hq else (0.318 + 0.088 * math.cos(ang)))
                py = 0.095 * math.sin(ang)
                top_p = Vector((px, py, 1.302)) * s
                mid_p = Vector((px + sign * 0.018, py * 1.08, 1.242 - 0.022 * (1.0 - abs(ang) / 1.2))) * s
                bot_p = Vector((px + sign * 0.022, py * 1.10, (1.178 if hq else 1.148) - 0.032 * (1.0 - abs(ang) / 1.2))) * s
                mb.tube(top_p, mid_p, 0.008 * s, 0.006 * s, 3, "gold")
                mb.sphere(mid_p, 0.014 * s if hq else 0.018 * s, 4, 2, "wind", smooth=False)
                mb.tube(mid_p, bot_p, 0.018 * s if hq else 0.024 * s, 0.005 * s, 4, "lightning" if idx % 2 == 0 else "wind")


def feat_maximilian_glass(ctx):
    """Baroque Opera Baron Maximilian Glass, from his portrait: towering curled white powdered wig with stacked
    side rolls, asymmetric half-gold opera mask with open right eye cutout, olive-green eyes, crystal-prism
    chandelier epaulets, ruffled ivory lace cravat, gold-brocade waistcoat, and burgundy velvet Baroque coat."""
    import character_styles as cs
    import story_characters as sc
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"velvet", "abyss", "enamel", "brass", "hair_white", "hair_gray", "skin_light", "lightning", "wind", "toxic"}
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)

    # Rich burgundy velvet Baroque opera coat bodice.
    chest = [(0.222, 0.160, 1.04), (0.250, 0.178, 1.15), (0.270, 0.176, 1.264), (0.214, 0.138, 1.338), (0.106, 0.100, 1.388)]
    upper = sc._armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "velvet")
    lower = sc._armada_shell(ctx, "spine", [(0.214, 0.156, 0.90), (0.222, 0.160, 1.10)], "velvet")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.07 else lower)(az, z, lift)
    up = 0.0 if hq else 0.008

    # Gold-brocade waistcoat peeking beneath the ruffled ivory lace cravat!
    cs._laid(ctx, "chest", upper, [(1.345, -24, 24), (1.160, -22, 22), (1.035, -20, 20)] if hq else [(1.345, -24, 24), (1.035, -20, 20)], 5 if hq else 3, "brass", 0.011 + up)
    cs._laid(ctx, "spine", lower, [(1.060, -20, 20), (0.910, -18, 18)], 4 if hq else 3, "brass", 0.011 + up)
    # Lush ruffled ivory lace cravat / jabot tucked at his throat!
    cs._laid(ctx, "chest", upper, [(1.385, -20, 20), (1.285, -18, 18), (1.185, -12, 12)] if hq else [(1.385, -20, 20), (1.185, -12, 12)], 5 if hq else 3, "enamel", 0.021 + up)
    if hq:
        with mb.bound_to("chest"):
            for rz, rx in ((1.295, 0.046), (1.235, 0.052), (1.185, 0.036)):
                mb.sphere(on(0, rz, 0.027)[0] * s, (rx * s, 0.022 * s, 0.028 * s), 5, 3, "enamel", smooth=False)
            # Double-breasted gold coat buttons flanking the waistcoat!
            for sign in (1, -1):
                for bz in (1.205, 1.115, 1.025):
                    mb.sphere(on(sign * 34, bz, 0.018)[0] * s, 0.014 * s, 4, 2, "gold", smooth=False)
    # Gold-trimmed coat lapels flanking the waistcoat & cravat.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            sc._syndicate_piping(ctx, [on(sign * az, z, 0.015 + up)[0] for az, z in ((30, 1.340), (26, 1.180), (22, 0.940))], 0.0085, "gold")

    # Tall upturned burgundy velvet collar with crisp gold trim!
    sc._armada_collar(ctx, (0.146, 1.348), (0.288, 1.495), 38, "velvet", "gold", "abyss", -0.028, 10 if hq else 6)

    # Golden waist belt + ornate buckle.
    sc._crew_belt(ctx, 0.230, 0.174, 0.174, 0.892, 0.956, "gold")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.186 if hq else -0.196, 0.924)) * s, (0.072 * s, 0.024 * s, 0.058 * s), "brass")

    # Flared open-front burgundy velvet Baroque coat-skirt with dedicated narrow gold hem band!
    skirt = [
        (0.224, 0.172, 0.172, 0.906, "hips", 16, 0.0),
        (0.292, 0.226, 0.236, 0.610, _stride_bone, 22, 0.008),
        (0.320, 0.250, 0.260, 0.485, _stride_bone, 25, 0.011),
        (0.328, 0.256, 0.266, 0.442, _stride_bone, 26, 0.012),
    ]
    n_s = 12 if hq else 8
    s_rows = skirt if hq else [skirt[0], skirt[2], skirt[3]]
    last_band = len(s_rows) - 2
    sc._cloth_sheet(ctx, s_rows, [0.10 + 0.80 * k / (n_s - 1) for k in range(n_s)], 0.016, lambda i, _j, side: "gold" if side == "edge" or i == last_band else "abyss" if side == "in" else "velvet")

    # Folded velvet-and-gold cuffs and aristocratic dark leather boots with narrow gold rim.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.060, 0.05), (0.086, 0.065), (0.084, 0.105), (0.074, 0.195)], (lambda i, _j: ("gold", "velvet", "gold")[i]) if hq else "gold", lq=(0.05, 0.17, 0.090, 0.084))
        if not hq:
            mb.faces[-1] = (mb.faces[-1][0], "eye_dark", False)
        sc._crew_cuff(ctx, f"shin.{side}", [(0.094, -0.02), (0.100, 0.01), (0.098, 0.032), (0.088, 0.24)], (lambda i, _j: ("gold", "leather_dark", "leather_dark")[i]) if hq else "leather_dark", lq=(-0.02, 0.24, 0.108, 0.098))

    _maximilian_head(ctx)
    _maximilian_wig(ctx)
    _maximilian_epaulets(ctx)


PIRATE_FEATURES = {f.__name__: f for f in (
    feat_kora_rivet, feat_burl_chimney, feat_zara_chime, feat_barnaby_tusk, feat_pip_knuckle, feat_mordo_vat,
    feat_diego_solano, feat_mei_ling, feat_tariq_saffron, feat_vittoria_masque, feat_koa_mako, feat_freya_lindholm,
    feat_bjorn_rime, feat_soren_belfry, feat_kuroda_moon, feat_vespera_moth, feat_kazimir_hussar, feat_greta_voss,
    feat_ignis_kaelen, feat_orla_banshee, feat_dante_corvus, feat_sankara_raiden, feat_zolt_baros, feat_nyx_rift,
    feat_nefertari_sun, feat_aurelius_vance, feat_vikram_dev, feat_celestine_orbis, feat_seraphina_dawn, feat_maximilian_glass,
)}


PIRATE_CAST = {
    # Layer 1: scrapwinds
    "KoraRivet": Hero(mouth=False, lq_iris=False, skin="skin_dark", hair="hair_black", brow_color="hair_black", top="steel", legs="faction_c", boots="iron", belt="leather_dark", sleeve="steel", forearm="iron", glove="leather_dark", scale=1.08, width=1.22, girth=1.14, arm_bulk=1.26, iris="amber", brow=1, brow_weight=0.95, brow_arch=0.012, eye_scale=1.06, lash_arch=0.010, features=[("feat_kora_rivet",)]),
    "BurlGrime": Hero(skin="skin_light", hair="hair_gray", top="rock_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="rock_dark", forearm="rock_dark", glove="leather_dark", mouth=False, lq_iris=False, iris="steel", eye_scale=1.03, brow_color="hair_gray", brow_weight=1.7, brow_arch=0.01, nose=0.5, scale=1.02, width=1.16, girth=1.20, arm_bulk=1.08, brow=1, features=[("feat_burl_chimney",)]),
    "ZaraChime": Hero(mouth=False, lq_iris=False, skin="skin_dark", hair="hair_black", brow_color="hair_black", top="cloth_brown", legs="cloth_brown", boots="leather_dark", belt="leather", sleeve="skin_dark", forearm="skin_dark", scale=0.98, width=0.92, girth=0.90, iris="wind", brow=0, brow_weight=0.75, brow_arch=0.015, eye_scale=1.1, lash_arch=0.012, features=[("feat_zara_chime",)]),
    "BarnabyTusk": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_brown", brow_color="hair_brown", top="leather_dark", legs="cloth_brown", boots="leather_dark", belt="rope", sleeve="leather_dark", forearm="skin_mid", iris="steel", scale=1.10, width=1.24, girth=1.22, arm_bulk=1.25, brow=2, features=[("feat_barnaby_tusk",)]),
    "PipKnuckle": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_blond", brow_color="wood_mid", iris="wood_light", top="canvas", legs="cloth_brown", boots="leather", belt="leather_dark", sleeve="canvas", forearm="skin_light", glove="leather_dark", scale=0.90, width=0.94, girth=0.90, brow=0, brow_weight=0.8, brow_arch=0.014, nose=0.85, eye_scale=1.14, lash_arch=0.015, features=[("feat_pip_knuckle",)]),
    "MordoVat": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_black", brow_color="hair_black", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="cloth_black", glove="leather_dark", scale=1.05, width=1.02, girth=1.06, iris="toxic", brow=2, features=[("feat_mordo_vat",)]),

    # Layer 2: jetstream
    "DiegoSolano": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="faction_a", legs="cloth_black", boots="leather_dark", belt="gold", sleeve="faction_a", forearm="faction_a", glove="cloth_black", iris="wood_dark", scale=1.03, width=0.98, girth=0.90, brow=1, features=[("feat_diego_solano",)]),
    "MeiLing": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_black", brow_color="hair_black", top="faction_a", legs="enamel", boots="leather_dark", belt="gold", sleeve="faction_a", forearm="faction_a", scale=0.97, width=0.88, girth=0.86, arm_bulk=1.15, iris="wood_red", eye_scale=1.1, lash_arch=0.012, brow=0, brow_weight=0.72, brow_arch=0.015, nose=0.76, features=[("feat_mei_ling",)]),
    "TariqSaffron": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="amber", legs="enamel", boots="gold_dark", belt="gold", sleeve="amber", forearm="amber", iris="wood_dark", scale=1.05, width=1.04, girth=0.98, brow=1, features=[("feat_tariq_saffron",)]),
    "VittoriaMasque": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_brown", brow_color="eye_white", top="velvet", legs="cloth_black", boots="leather_dark", belt="gold", sleeve="velvet", forearm="velvet", glove="enamel", scale=1.00, width=0.92, girth=0.88, iris="faction_b", brow=1, features=[("feat_vittoria_masque",)]),
    "KoaMako": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="skin_mid", legs="leather_dark", boots="leather", belt="rope", sleeve="skin_mid", forearm="skin_mid", iris="wood_dark", scale=1.06, width=1.10, girth=1.00, arm_bulk=1.16, brow=0, features=[("feat_koa_mako",)]),
    "FreyaLindholm": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_blond", brow_color="wood_mid", top="leather", legs="navy", boots="leather_dark", belt="leather_dark", sleeve="leather", forearm="leather", glove="leather_dark", scale=1.00, width=0.94, girth=0.88, iris="gem_blue", brow=0, brow_weight=0.78, brow_arch=0.014, eye_scale=1.08, lash_arch=0.012, features=[("feat_freya_lindholm",)]),

    # Layer 3: citadel
    "BjornRime": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_white", brow_color="hair_white", top="steel", legs="cloth_black", boots="leather_dark", belt="iron", sleeve="steel", forearm="iron", glove="leather_dark", iris="gem_blue", scale=1.12, width=1.28, girth=1.24, arm_bulk=1.30, brow=2, features=[("feat_bjorn_rime",)]),
    "SorenBelfry": Hero(mouth=False, lq_iris=False, skin="cloth_black", hair="cloth_black", top="cloth_black", legs="cloth_black", boots="iron", belt="brass", sleeve="cloth_black", forearm="iron", glove="iron", scale=1.08, width=1.06, girth=1.04, iris="lamp", brow=2, features=[("feat_soren_belfry",)]),
    "KurodaMoon": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="storm_dark", legs="cloth_black", boots="leather_dark", belt="velvet", sleeve="cloth_black", forearm="storm_dark", glove="leather_dark", iris="eye_dark", scale=1.05, width=1.04, girth=0.96, brow=2, features=[("feat_kuroda_moon",)]),
    "VesperaMoth": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_white", brow_color="hair_gray", top="faction_c", legs="abyss", boots="faction_c", belt="gold_dark", sleeve="faction_c", forearm="faction_c", glove="abyss", iris="plasma", scale=1.01, width=0.90, girth=0.86, brow=0, brow_weight=0.72, brow_arch=0.014, eye_scale=1.08, lash_arch=0.014, features=[("feat_vespera_moth",)]),
    "KazimirVarga": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_black", brow_color="hair_black", top="silver", legs="faction_a", boots="leather_dark", belt="leather_dark", sleeve="faction_a", forearm="silver", glove="leather_dark", iris="wood_dark", scale=1.07, width=1.08, girth=1.00, arm_bulk=1.12, brow=2, features=[("feat_kazimir_hussar",)]),
    "GretaVoss": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_gray", brow_color="hair_gray", top="faction_a", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="faction_a", forearm="faction_a", glove="leather", iris="steel", scale=0.99, width=0.95, girth=0.92, brow=0, brow_weight=0.72, brow_arch=0.012, eye_scale=1.04, lash_arch=0.008, features=[("feat_greta_voss",)]),

    # Layer 4: maelstrom
    "IgnisKaelen": Hero(mouth=False, lq_iris=False, skin="iron", hair="abyss", brow_color="iron", top="iron", legs="abyss", boots="iron", belt="iron", sleeve="iron", forearm="iron", glove="iron", iris="ember", scale=1.12, width=1.24, girth=1.18, arm_bulk=1.26, brow=3, features=[("feat_ignis_kaelen",)]),
    "OrlaBanshee": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_white", brow_color="hair_gray", top="leather_dark", legs="storm_dark", boots="leather_dark", belt="silver", sleeve="leather_dark", forearm="silver", glove="leather_dark", iris="lightning", scale=1.02, width=0.92, girth=0.88, brow=1, brow_weight=0.76, brow_arch=0.015, eye_scale=1.08, lash_arch=0.014, features=[("feat_orla_banshee",)]),
    "DanteCorvus": Hero(mouth=False, lq_iris=False, skin="cloth_black", hair="cloth_black", brow_color="cloth_black", top="cloth_black", legs="abyss", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="iron", glove="cloth_black", iris="ember", scale=1.06, width=0.98, girth=0.92, brow=2, features=[("feat_dante_corvus",)]),
    "SankaraRaiden": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="skin_mid", legs="abyss", boots="leather_dark", belt="gold", sleeve="skin_mid", forearm="leather_dark", glove="leather_dark", iris="lightning", scale=1.08, width=1.18, girth=1.10, arm_bulk=1.24, brow=3, features=[("feat_sankara_raiden",)]),
    "ZoltBaros": Hero(mouth=False, lq_iris=False, skin="rust_dark", hair="rust_dark", brow_color="rust_dark", top="leather", legs="leather", boots="brass", belt="brass", sleeve="leather", forearm="brass", glove="iron", iris="liftstone", scale=1.10, width=1.26, girth=1.26, arm_bulk=1.22, brow=0, features=[("feat_zolt_baros",)]),
    "NyxRift": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_black", brow_color="hair_black", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="cloth_black", glove="leather_dark", scale=1.02, width=0.90, girth=0.86, iris="plasma", brow=0, brow_weight=0.72, brow_arch=0.015, eye_scale=1.1, lash_arch=0.012, features=[("feat_nyx_rift",)]),

    # Layer 5: stratum
    "NefertariSol": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="enamel", legs="enamel", boots="gold_dark", belt="gold", sleeve="skin_mid", forearm="gold", glove="skin_mid", iris="lamp", scale=1.04, width=0.94, girth=0.90, brow=1, brow_weight=0.76, brow_arch=0.015, eye_scale=1.10, lash_arch=0.018, features=[("feat_nefertari_sun",)]),
    "AureliusVance": Hero(skin="skin_light", hair="hair_gray", top="enamel", legs="enamel", boots="gold_dark", belt="gold", sleeve="enamel", forearm="gold", scale=1.07, width=1.10, girth=1.04, arm_bulk=1.12, brow=2, features=[("feat_aurelius_vance",)]),
    "VikramDev": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="faction_a", legs="enamel", boots="gold_dark", belt="gold", sleeve="faction_a", forearm="gold", glove="skin_mid", iris="wood_dark", scale=1.05, width=1.04, girth=1.00, brow=1, features=[("feat_vikram_dev",)]),
    "CelestineOrbis": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_blond", brow_color="wood_mid", top="navy", legs="navy", boots="leather_dark", belt="gold", sleeve="navy", forearm="gold", glove="enamel", iris="gem_blue", scale=1.01, width=0.94, girth=0.90, brow=0, brow_weight=0.72, brow_arch=0.014, eye_scale=1.10, lash_arch=0.014, features=[("feat_celestine_orbis",)]),
    "SeraphinaDawn": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_red", brow_color="hair_red", top="enamel", legs="faction_a", boots="gold_dark", belt="gold", sleeve="enamel", forearm="gold", glove="enamel", iris="amber", scale=1.05, width=0.98, girth=0.90, brow=1, brow_weight=0.76, brow_arch=0.015, eye_scale=1.10, lash_arch=0.014, features=[("feat_seraphina_dawn",)]),
    "MaximilianGlass": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_white", brow_color="hair_gray", top="velvet", legs="enamel", boots="leather_dark", belt="gold", sleeve="velvet", forearm="gold", glove="enamel", iris="toxic", scale=1.04, width=0.98, girth=0.94, brow=1, features=[("feat_maximilian_glass",)]),
}


PIRATE_FACTIONS = {
    "SK_KoraRivet": "Scrap",
    "SK_BurlGrime": "Scrap",
    "SK_ZaraChime": "Nomad",
    "SK_BarnabyTusk": "Scrap",
    "SK_PipKnuckle": "Scrap",
    "SK_MordoVat": "Shadow",
    "SK_DiegoSolano": "Crimson",
    "SK_MeiLing": "Crimson",
    "SK_TariqSaffron": "Gilded",
    "SK_VittoriaMasque": "Syndicate",
    "SK_KoaMako": "Azure",
    "SK_FreyaLindholm": "Azure",
    "SK_BjornRime": "Azure",
    "SK_SorenBelfry": "Warden",
    "SK_KurodaMoon": "Obsidian",
    "SK_VesperaMoth": "Sorcerer",
    "SK_KazimirVarga": "Crimson",
    "SK_GretaVoss": "Gilded",
    "SK_IgnisKaelen": "Obsidian",
    "SK_OrlaBanshee": "Sorcerer",
    "SK_DanteCorvus": "Shadow",
    "SK_SankaraRaiden": "Obsidian",
    "SK_ZoltBaros": "Obsidian",
    "SK_NyxRift": "Shadow",
    "SK_NefertariSol": "Gilded",
    "SK_AureliusVance": "Gilded",
    "SK_VikramDev": "Emerald",
    "SK_CelestineOrbis": "Azure",
    "SK_SeraphinaDawn": "Crimson",
    "SK_MaximilianGlass": "Gilded",
}


def register(features_dict, cast_dict):
    features_dict.update(PIRATE_FEATURES)
    cast_dict.update(PIRATE_CAST)
