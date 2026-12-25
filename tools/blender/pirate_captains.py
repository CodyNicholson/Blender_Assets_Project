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
        mb.sphere(_at(ctx, 0.0, 0.018, 0.210), (0.285 * s, 0.278 * s, 0.185 * s), 12 if hq else 7, 6 if hq else 4, "amber", smooth=hq)
        for sign in (1, -1):
            wrap = [
                _at(ctx, -sign * 0.085, -0.258, 0.158),
                _at(ctx, sign * 0.065, -0.255, 0.235),
                _at(ctx, sign * 0.235, -0.120, 0.268),
                _at(ctx, sign * 0.255, 0.085, 0.238),
                _at(ctx, sign * 0.115, 0.258, 0.190),
            ]
            mb.path(wrap if hq else wrap[::2], [0.062 * s] * (5 if hq else 3), 6 if hq else 4, "amber", smooth=hq)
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
        # Ornate oval gold brooch cradling a faceted red ruby at front center.
        b_at = _at(ctx, 0.0, -0.278, 0.215)
        with mb.xf(sc._scrap_facing(ctx, b_at, (0, -1, 0.22))):
            mb.sphere((0, 0, 0.004), (0.056, 0.072, 0.022), 8 if hq else 5, 4 if hq else 3, "gold", smooth=False)
            mb.sphere((0, 0, 0.018), (0.036, 0.048, 0.020), 6 if hq else 4, 3 if hq else 2, "gem_red", smooth=False)
        # Tall graceful curved white feather plume rising from behind the ruby brooch.
        plume = [
            _at(ctx, 0.0, -0.252, 0.278),
            _at(ctx, -0.018, -0.242, 0.388),
            _at(ctx, -0.055, -0.205, 0.505),
            _at(ctx, -0.095, -0.155, 0.578),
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

    # Draped ivory silk scarf/mantle around collarbone & flowing down his back.
    with mb.bound_to("chest"):
        scarf = [(0.238, 1.288), (0.256, 1.322), (0.220, 1.352), (0.165, 1.368)] if hq else [(0.246, 1.292), (0.205, 1.358)]
        with mb.xf(Matrix.Diagonal((1.06, 0.90, 1.0, 1.0))):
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
        # Warm broad toothy grin.
        mb.box(_at(ctx, 0.0, -0.192 if hq else -0.186, -0.102), (0.108 * s, 0.024 * s, 0.042 * s), "wood_red")
        mb.box(_at(ctx, 0.0, -0.198 if hq else -0.192, -0.100), (0.092 * s, 0.020 * s, 0.024 * s), "enamel")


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

    # Dark tribal shoulder/arm tattoo bands on his left side (+X) in HQ.
    if hq:
        with mb.bound_to("upper_arm.L"):
            for d, r in ((0.06, 0.088), (0.12, 0.084), (0.18, 0.078)):
                sc._crew_cuff(ctx, "upper_arm.L", [(r, d), (r, d + 0.025)], "wood_dark")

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


def feat_freya_lindholm(ctx):
    """Nordic ornithopter ace: brass-rimmed winged aviator cap, folded brass wing-pack, crimson scarf."""
    _hair_base(ctx, "hair_blond")
    with ctx.mb.bound_to("head"):
        # Braided side locks.
        for sgn in (-1, 1):
            ctx.mb.tube(_at(ctx, sgn * 0.20, 0.04, 0.02), _at(ctx, sgn * 0.22, 0.08, -0.26), 0.042 * ctx.s, 0.024 * ctx.s, 4, "hair_blond")
        # Aviator helmet + brass wing fins on temples.
        ctx.mb.box(_at(ctx, 0, -0.14, 0.14), (0.32 * ctx.s, 0.08 * ctx.s, 0.07 * ctx.s), "brass")
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.20, 0.0, 0.10), _at(ctx, sgn * 0.38, 0.18, 0.24), _at(ctx, sgn * 0.32, 0.20, 0.08)], 0.028 * ctx.s, "gold")
    _feather_wing(ctx, 1, (0.14, 0.18, -0.34), 0.56, 0.34, 0.20, 4, "brass", "gold", "iron")
    _feather_wing(ctx, -1, (-0.14, 0.18, -0.34), 0.56, 0.34, 0.20, 4, "brass", "gold", "iron")
    with ctx.mb.bound_to("chest"):
        ctx.mb.box(_at(ctx, 0, -0.02, -0.14), (0.38 * ctx.s, 0.26 * ctx.s, 0.09 * ctx.s), "gem_red")


# ---- Layer 3: citadel -----------------------------------------------------------------------

def feat_bjorn_rime(ctx):
    """Nordic frost-raider: horned iron viking helm with ice tips, shaggy white wolf-fur mantle, rime beard."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), 0.22 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "steel", smooth=ctx.hq)
        ctx.mb.box(_at(ctx, 0, -0.19, 0.06), (0.06 * ctx.s, 0.05 * ctx.s, 0.16 * ctx.s), "iron_light")
        # Twin sweeping curved horns tipped with liftstone ice.
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.19, 0.0, 0.12), _at(ctx, sgn * 0.36, -0.04, 0.24), _at(ctx, sgn * 0.32, -0.12, 0.44)], [0.055 * ctx.s, 0.038 * ctx.s, 0.015 * ctx.s], _q(ctx, 5, 4), "enamel")
            ctx.mb.sphere(_at(ctx, sgn * 0.32, -0.12, 0.44), 0.032 * ctx.s, 4, 3, "liftstone", smooth=False)
        # Massive braided frosted beard.
        ctx.mb.box(_at(ctx, 0, -0.12, -0.24), (0.28 * ctx.s, 0.18 * ctx.s, 0.26 * ctx.s), "hair_white", top_scale=0.75)
    # Huge white-fur mantle across broad shoulders.
    _mantle(ctx, "cloud", "liftstone", length=0.66, spread=0.44, back=0.24)
    _shoulder_pauldron(ctx, 1, 0.17, "cloud_shade", "steel")
    _shoulder_pauldron(ctx, -1, 0.17, "cloud_shade", "steel")


def feat_kuroda_moon(ctx):
    """Indigo-armored moon-ronin: samurai kabuto helmet with giant golden crescent crest, lacquer mask."""
    with ctx.mb.bound_to("head"):
        # Flared kabuto dome + neck-guard flaps.
        ctx.mb.sphere(_at(ctx, 0, 0.03, 0.10), 0.23 * ctx.s, _q(ctx, 8, 5), _q(ctx, 4, 3), "navy", smooth=False)
        ctx.mb.box(_at(ctx, 0, 0.12, -0.06), (0.44 * ctx.s, 0.22 * ctx.s, 0.18 * ctx.s), "navy", top_scale=0.80)
        # Massive sweeping golden crescent moon horns (maedate).
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, 0, -0.20, 0.20), _at(ctx, sgn * 0.26, -0.18, 0.34), _at(ctx, sgn * 0.34, -0.14, 0.56)], [0.045 * ctx.s, 0.055 * ctx.s, 0.012 * ctx.s], 4, "gold")
        _mask_plate(ctx, "gem_red", z=-0.05, w=0.13, h=0.09)
    # Layered lacquer samurai shoulder plates.
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.15, "navy", "gold")
    _mantle(ctx, "cloth_black", "gem_red", length=0.68, spread=0.38, back=0.22)


def feat_vespera_moth(ctx):
    """Nocturnal moth-aristocrat: feathery sweeping antennae, glowing giant luna-moth cloak wings."""
    _hair_base(ctx, "hair_white")
    with ctx.mb.bound_to("head"):
        # Sweeping feathery moth antennae.
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.08, -0.04, 0.20), _at(ctx, sgn * 0.26, -0.06, 0.38), _at(ctx, sgn * 0.34, 0.02, 0.54)], [0.028 * ctx.s, 0.048 * ctx.s, 0.016 * ctx.s], 4, "faction_b")
        # Violet aristocratic ruff collar.
        _torus(ctx, "chest", (0, 0.02, -0.14), 0.24, 0.055, _q(ctx, 8, 5), 4, "enamel", rx=0.18)
    # Huge pale-violet spread luna-moth wings on back!
    _feather_wing(ctx, 1, (0.12, 0.22, -0.26), 0.72, 0.44, 0.16, 4, "plasma", "faction_b", "cloth_black")
    _feather_wing(ctx, -1, (-0.12, 0.22, -0.26), 0.72, 0.44, 0.16, 4, "plasma", "faction_b", "cloth_black")
    with ctx.mb.bound_to("chest"):
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.10, 0.22, -0.34), _at(ctx, sgn * 0.56, 0.34, -0.78), _at(ctx, sgn * 0.40, 0.36, -0.96)], 0.025 * ctx.s, "plasma")


def feat_kazimir_hussar(ctx):
    """Eastern-European winged hussar: towering twin steel-and-white dorsal wings, plumed burgonet helm."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), 0.215 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "silver", smooth=ctx.hq)
        ctx.mb.box(_at(ctx, 0, 0.0, 0.24), (0.06 * ctx.s, 0.36 * ctx.s, 0.14 * ctx.s), "faction_a")
        ctx.mb.path([_at(ctx, 0, -0.02, 0.30), _at(ctx, 0, 0.18, 0.46), _at(ctx, 0, 0.34, 0.30)], [0.05 * ctx.s, 0.06 * ctx.s, 0.02 * ctx.s], 4, "enamel")
        ctx.mb.box(_at(ctx, 0, -0.19, -0.05), (0.20 * ctx.s, 0.03 * ctx.s, 0.035 * ctx.s), "hair_brown")
    # Towering arched Winged Hussar back-wings rising well above head!
    _feather_wing(ctx, 1, (0.14, 0.22, -0.22), 0.52, 0.88, 0.18, 5, "enamel", "silver", "gold")
    _feather_wing(ctx, -1, (-0.14, 0.22, -0.22), 0.52, 0.88, 0.18, 5, "enamel", "silver", "gold")
    _shoulder_pauldron(ctx, 1, 0.15, "steel", "gold")
    _shoulder_pauldron(ctx, -1, 0.15, "steel", "gold")


def feat_greta_voss(ctx):
    """Alpine master clockmaker: giant golden clock-gear halo behind head, monocle loupe, tidy bun."""
    _hair_base(ctx, "hair_gray")
    with ctx.mb.bound_to("head"):
        # Brass magnifying monocle over left eye.
        ctx.mb.tube(_at(ctx, 0.085, -0.17, 0.03), _at(ctx, 0.085, -0.24, 0.03), 0.068 * ctx.s, 0.062 * ctx.s, 6, "gold")
        ctx.mb.sphere(_at(ctx, 0.085, -0.24, 0.03), 0.044 * ctx.s, 5, 3, "liftstone", smooth=False)
        # Smart peaked alpine cap.
        ctx.mb.box(_at(ctx, 0, 0.0, 0.19), (0.34 * ctx.s, 0.30 * ctx.s, 0.10 * ctx.s), "navy", top_scale=0.84)
    # Signature giant vertical golden clock-face ring hovering behind shoulders!
    _torus(ctx, "chest", (0, 0.28, -0.02), 0.42, 0.038, _q(ctx, 12, 8), 4, "gold", rx=math.pi / 2)
    if ctx.hq:
        with ctx.mb.bound_to("chest"):
            for i in range(6):
                a = math.pi * i / 3
                ctx.mb.tube(_at(ctx, 0, 0.28, -0.02), _at(ctx, 0.40 * math.cos(a), 0.28, -0.02 + 0.40 * math.sin(a)), 0.016 * ctx.s, 0.012 * ctx.s, 4, "brass")
    _shoulder_pauldron(ctx, 1, 0.14, "brass", "gold")
    _shoulder_pauldron(ctx, -1, 0.14, "brass", "gold")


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

def feat_ignis_kaelen(ctx):
    """Obsidian volcano forge-lord: crown of jagged magma horns, glowing ember chest-core, massive pauldrons."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.09), 0.225 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "abyss", smooth=False)
        # Four obsidian horns erupting upward with glowing ember veins.
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.15, -0.02, 0.18), _at(ctx, sgn * 0.30, 0.04, 0.40), _at(ctx, sgn * 0.24, 0.10, 0.62)], [0.055 * ctx.s, 0.04 * ctx.s, 0.012 * ctx.s], 4, "abyss")
            ctx.mb.sphere(_at(ctx, sgn * 0.24, 0.10, 0.62), 0.036 * ctx.s, 4, 3, "ember", smooth=False)
        _mask_plate(ctx, "iron", z=-0.04, w=0.14, h=0.11)
        ctx.mb.box(_at(ctx, 0, -0.20, -0.03), (0.16 * ctx.s, 0.03 * ctx.s, 0.035 * ctx.s), "ember")
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.19, "abyss", "ember")
    with ctx.mb.bound_to("chest"):
        ctx.mb.sphere(_at(ctx, 0, -0.18, -0.34), (0.12 * ctx.s, 0.06 * ctx.s, 0.14 * ctx.s), 6, 4, "ember", smooth=False)
    _mantle(ctx, "abyss", "ember", length=0.72, spread=0.40, back=0.22)


def feat_orla_banshee(ctx):
    """Celtic tempest-seer: soaring lightning-antler crown, glowing storm mantle."""
    _hair_base(ctx, "hair_white")
    with ctx.mb.bound_to("head"):
        # Branching white-gold Celtic stag antlers with glowing lightning tips!
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.14, 0.0, 0.18), _at(ctx, sgn * 0.34, 0.02, 0.38), _at(ctx, sgn * 0.44, 0.06, 0.62)], [0.035 * ctx.s, 0.024 * ctx.s, 0.01 * ctx.s], 4, "silver")
            ctx.mb.tube(_at(ctx, sgn * 0.28, 0.02, 0.32), _at(ctx, sgn * 0.18, -0.04, 0.56), 0.022 * ctx.s, 0.01 * ctx.s, 4, "lightning")
            ctx.mb.sphere(_at(ctx, sgn * 0.44, 0.06, 0.62), 0.035 * ctx.s, 4, 3, "lightning", smooth=False)
        # Flowing windswept hair curtains.
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.16, 0.10, 0.06), _at(ctx, sgn * 0.28, 0.16, -0.26), _at(ctx, sgn * 0.18, 0.24, -0.44)], 0.04 * ctx.s, "hair_white")
    _mantle(ctx, "faction_a", "lightning", length=0.76, spread=0.42, back=0.24)
    _torus(ctx, "chest", (0, 0.0, -0.14), 0.25, 0.032, _q(ctx, 8, 5), 4, "lightning")


def feat_dante_corvus(ctx):
    """Raven-masked storm-reaper: long iron plague-raven beak mask, jagged black feathered mantle."""
    with ctx.mb.bound_to("head"):
        # High-crowned storm-reaper hat.
        _tall_hat(ctx, 0.34, 0.17, 0.12, 0.28, "cloth_black", "silver")
        # Iconic long curved raven beak projecting forward!
        ctx.mb.path([_at(ctx, 0, -0.14, 0.00), _at(ctx, 0, -0.32, -0.04), _at(ctx, 0, -0.46, -0.11)], [0.095 * ctx.s, 0.055 * ctx.s, 0.012 * ctx.s], _q(ctx, 6, 4), "iron_light")
    # Jagged raven feather collar & wings.
    _feather_wing(ctx, 1, (0.14, 0.20, -0.26), 0.58, 0.32, 0.20, 4, "cloth_black", "storm_dark", "silver")
    _feather_wing(ctx, -1, (-0.14, 0.20, -0.26), 0.58, 0.32, 0.20, 4, "cloth_black", "storm_dark", "silver")
    _mantle(ctx, "cloth_black", "silver", length=0.78, spread=0.42, back=0.24)


def feat_sankara_raiden(ctx):
    """Storm-drum sky-warrior: iconic ring of 6 floating golden taiko thunder-drums framing shoulders."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # Swept spiked thunder-crest hair & glowing headband.
        _torus(ctx, "head", (0, 0.01, 0.12), 0.21, 0.025, _q(ctx, 8, 5), 4, "lightning")
        for i in (-1, 0, 1):
            ctx.mb.plate([_at(ctx, i * 0.09 - 0.04, 0.0, 0.18), _at(ctx, i * 0.12 + 0.04, 0.02, 0.18), _at(ctx, i * 0.16, 0.16, 0.42)], 0.04 * ctx.s, "hair_black")
    # Iconic ring of 6 taiko thunder-drums hovering behind the captain!
    _torus(ctx, "chest", (0, 0.26, -0.02), 0.48, 0.022, _q(ctx, 12, 8), 4, "gold", rx=math.pi / 2)
    with ctx.mb.bound_to("chest"):
        for i in range(6):
            a = -math.pi * 0.12 + i * (math.pi * 1.24 / 5)
            dx, dz = 0.50 * math.cos(a), -0.02 + 0.50 * math.sin(a)
            xf = Matrix.Translation(_at(ctx, dx, 0.26, dz)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            with ctx.mb.xf(xf):
                ctx.mb.lathe([(0.095 * ctx.s, -0.05 * ctx.s), (0.095 * ctx.s, 0.05 * ctx.s)], _q(ctx, 6, 4), "gold", smooth=False)
                ctx.mb.sphere((0, 0, 0), (0.075 * ctx.s, 0.075 * ctx.s, 0.055 * ctx.s), 5, 3, "ember" if i % 2 else "lightning", smooth=False)
    _shoulder_pauldron(ctx, 1, 0.15, "cloth_black", "gold")
    _shoulder_pauldron(ctx, -1, 0.15, "cloth_black", "gold")


def feat_zolt_baros(ctx):
    """Copper diving-suit pirate: huge domed riveted copper bathysphere helmet with glowing viewport."""
    with ctx.mb.bound_to("head"):
        # Oversized spherical copper diving helmet completely replacing silhouette of head!
        ctx.mb.sphere(_at(ctx, 0, 0.0, 0.04), (0.28 * ctx.s, 0.28 * ctx.s, 0.28 * ctx.s), _q(ctx, 10, 6), _q(ctx, 6, 4), "brass", smooth=ctx.hq)
        # Front thick circular porthole + glowing teal glass + cross-bars.
        ctx.mb.tube(_at(ctx, 0, -0.20, 0.04), _at(ctx, 0, -0.30, 0.04), 0.14 * ctx.s, 0.13 * ctx.s, _q(ctx, 8, 5), "iron")
        ctx.mb.sphere(_at(ctx, 0, -0.29, 0.04), 0.105 * ctx.s, 6, 4, "liftstone", smooth=False)
        # Side ear portholes.
        for sgn in (-1, 1):
            ctx.mb.sphere(_at(ctx, sgn * 0.27, 0.0, 0.04), (0.05 * ctx.s, 0.09 * ctx.s, 0.09 * ctx.s), 5, 3, "liftstone", smooth=False)
    # Heavy bolted brass breast-collar.
    _torus(ctx, "chest", (0, 0.0, -0.18), 0.28, 0.075, _q(ctx, 10, 6), 4, "brass")
    _shoulder_pauldron(ctx, 1, 0.18, "rust", "brass")
    _shoulder_pauldron(ctx, -1, 0.18, "rust", "brass")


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

def feat_nefertari_sun(ctx):
    """Solar Egyptian sky-monarch: wide striped golden nemes headdress, horned glowing sun-disc crown."""
    with ctx.mb.bound_to("head"):
        # Wide flaring golden nemes hood framing shoulders.
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), (0.24 * ctx.s, 0.22 * ctx.s, 0.18 * ctx.s), _q(ctx, 8, 5), _q(ctx, 4, 3), "gold", smooth=False)
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.16, -0.02, 0.16), _at(ctx, sgn * 0.32, 0.04, 0.04), _at(ctx, sgn * 0.28, -0.02, -0.32), _at(ctx, sgn * 0.14, 0.0, -0.26)], 0.06 * ctx.s, "navy")
            # Golden Hathor horns cradling sun disc!
            ctx.mb.path([_at(ctx, sgn * 0.06, -0.02, 0.24), _at(ctx, sgn * 0.22, -0.02, 0.38), _at(ctx, sgn * 0.17, -0.02, 0.58)], [0.032 * ctx.s, 0.028 * ctx.s, 0.014 * ctx.s], 4, "gold")
        ctx.mb.sphere(_at(ctx, 0, -0.02, 0.42), (0.14 * ctx.s, 0.07 * ctx.s, 0.14 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "ember", smooth=False)
    # Broad jewel-banded Egyptian usekh collar.
    _torus(ctx, "chest", (0, -0.01, -0.18), 0.28, 0.065, _q(ctx, 10, 6), 4, "gold", rx=0.20)
    _mantle(ctx, "enamel", "gold", length=0.72, spread=0.38, back=0.20)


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


def feat_vikram_dev(ctx):
    """Mughal sky-maharaja: emerald jeweled turban, giant fanned peacock-tail collar behind shoulders."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.15), (0.29 * ctx.s, 0.29 * ctx.s, 0.19 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "faction_a", smooth=ctx.hq)
        _torus(ctx, "head", (0, 0.01, 0.10), 0.24, 0.04, _q(ctx, 8, 5), 4, "gold")
        ctx.mb.sphere(_at(ctx, 0, -0.25, 0.19), 0.06 * ctx.s, 5, 3, "liftstone", smooth=False)
        ctx.mb.box(_at(ctx, 0, -0.18, -0.06), (0.18 * ctx.s, 0.03 * ctx.s, 0.032 * ctx.s), "hair_black")
    # Signature fanned emerald-and-gold peacock tail crest behind shoulders!
    n = 7 if ctx.hq else 5
    with ctx.mb.bound_to("chest"):
        for i in range(n):
            a = -1.35 + 2.70 * i / max(1, n - 1)
            tx, tz = 0.62 * math.sin(a), -0.08 + 0.62 * math.cos(a)
            ctx.mb.tube(_at(ctx, 0, 0.22, -0.22), _at(ctx, tx, 0.26, tz), 0.024 * ctx.s, 0.014 * ctx.s, 4, "gold")
            ctx.mb.sphere(_at(ctx, tx, 0.26, tz), (0.095 * ctx.s, 0.035 * ctx.s, 0.11 * ctx.s), 5, 3, "faction_a", smooth=False)
            ctx.mb.sphere(_at(ctx, tx, 0.23, tz), 0.045 * ctx.s, 4, 3, "gem_blue" if i % 2 == 0 else "liftstone", smooth=False)


def feat_celestine_orbis(ctx):
    """Renaissance celestial-cartographer: interlocking brass armillary rings orbiting shoulders, star tricorne."""
    _hair_base(ctx, "hair_blond")
    with ctx.mb.bound_to("head"):
        _tall_hat(ctx, 0.36, 0.18, 0.16, 0.20, "navy", "gold")
        ctx.mb.sphere(_at(ctx, 0, -0.17, 0.24), 0.048 * ctx.s, 5, 3, "liftstone", smooth=False)
    # Two dramatic interlocking golden armillary rings around shoulders!
    _torus(ctx, "chest", (0, 0.10, -0.04), 0.46, 0.026, _q(ctx, 12, 7), 4, "gold", rx=0.65, ry=0.55)
    _torus(ctx, "chest", (0, 0.10, -0.04), 0.44, 0.026, _q(ctx, 12, 7), 4, "brass", rx=-0.65, ry=-0.55)
    _mantle(ctx, "navy", "gold", length=0.72, spread=0.38, back=0.22)


def feat_seraphina_dawn(ctx):
    """Phoenix-order sky-knight: blazing golden phoenix crest helmet, fiery swept wings, white-crimson mantle."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), 0.22 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "gold", smooth=ctx.hq)
        # Rising phoenix head-crest + twin flame wing-ears.
        ctx.mb.path([_at(ctx, 0, -0.18, 0.18), _at(ctx, 0, -0.10, 0.40), _at(ctx, 0, 0.10, 0.56)], [0.055 * ctx.s, 0.065 * ctx.s, 0.015 * ctx.s], 4, "ember")
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.18, 0.02, 0.12), _at(ctx, sgn * 0.36, 0.16, 0.38), _at(ctx, sgn * 0.30, 0.20, 0.12)], 0.03 * ctx.s, "gold")
    _feather_wing(ctx, 1, (0.14, 0.20, -0.24), 0.66, 0.54, 0.20, 5, "ember", "gold", "faction_a")
    _feather_wing(ctx, -1, (-0.14, 0.20, -0.24), 0.66, 0.54, 0.20, 5, "ember", "gold", "faction_a")
    _mantle(ctx, "enamel", "gold", length=0.70, spread=0.36, back=0.22)


def feat_maximilian_glass(ctx):
    """Baroque crystal-opera baron: towering curled powdered wig, golden mask, crystal chandelier epaulets."""
    with ctx.mb.bound_to("head"):
        # Towering Baroque powdered wig with side rolls.
        ctx.mb.sphere(_at(ctx, 0, 0.04, 0.16), (0.26 * ctx.s, 0.24 * ctx.s, 0.24 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "hair_white", smooth=ctx.hq)
        for sgn in (-1, 1):
            ctx.mb.sphere(_at(ctx, sgn * 0.23, 0.04, -0.02), (0.10 * ctx.s, 0.12 * ctx.s, 0.18 * ctx.s), _q(ctx, 6, 4), 3, "hair_white", smooth=False)
        # Half-golden opera mask.
        ctx.mb.box(_at(ctx, 0.06, -0.18, 0.02), (0.14 * ctx.s, 0.05 * ctx.s, 0.16 * ctx.s), "gold")
    # Crystal-prism chandelier shoulder epaulets dangling glowing prisms!
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.15, "gold", "liftstone")
        if ctx.hq:
            with ctx.mb.bound_to("chest"):
                for k in (-1, 0, 1):
                    ctx.mb.tube(_at(ctx, sgn * (0.26 + k * 0.05), 0.0, -0.28), _at(ctx, sgn * (0.26 + k * 0.05), 0.0, -0.44 - abs(k) * 0.03), 0.02 * ctx.s, 0.008 * ctx.s, 4, "lightning")
    _mantle(ctx, "velvet", "gold", length=0.76, spread=0.40, back=0.22)
    with ctx.mb.bound_to("chest"):
        ctx.mb.box(_at(ctx, 0, -0.17, -0.26), (0.20 * ctx.s, 0.06 * ctx.s, 0.24 * ctx.s), "enamel")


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
    "FreyaLindholm": Hero(skin="skin_light", hair="hair_blond", top="leather", legs="navy", boots="leather_dark", belt="brass", sleeve="leather", forearm="brass", glove="leather_dark", scale=1.00, width=0.94, girth=0.88, iris="gem_blue", brow=0, features=[("feat_freya_lindholm",)]),

    # Layer 3: citadel
    "BjornRime": Hero(skin="skin_light", hair="hair_white", top="steel", legs="cloth_black", boots="leather_dark", belt="iron", sleeve="steel", forearm="iron", glove="leather_dark", scale=1.12, width=1.28, girth=1.24, arm_bulk=1.30, brow=2, features=[("feat_bjorn_rime",)]),
    "SorenBelfry": Hero(mouth=False, lq_iris=False, skin="cloth_black", hair="cloth_black", top="cloth_black", legs="cloth_black", boots="iron", belt="brass", sleeve="cloth_black", forearm="iron", glove="iron", scale=1.08, width=1.06, girth=1.04, iris="lamp", brow=2, features=[("feat_soren_belfry",)]),
    "KurodaMoon": Hero(skin="skin_mid", hair="hair_black", top="navy", legs="cloth_black", boots="iron", belt="gold", sleeve="navy", forearm="steel", glove="cloth_black", mouth=False, scale=1.05, width=1.02, girth=0.94, brow=2, features=[("feat_kuroda_moon",)]),
    "VesperaMoth": Hero(skin="skin_light", hair="hair_white", top="cloth_black", legs="abyss", boots="cloth_black", belt="plasma", sleeve="faction_a", forearm="plasma", glove="cloth_black", scale=1.01, width=0.90, girth=0.86, iris="plasma", brow=0, features=[("feat_vespera_moth",)]),
    "KazimirVarga": Hero(skin="skin_light", hair="hair_brown", top="steel", legs="faction_a", boots="leather_dark", belt="gold", sleeve="steel", forearm="silver", glove="leather_dark", scale=1.07, width=1.08, girth=1.00, brow=2, features=[("feat_kazimir_hussar",)]),
    "GretaVoss": Hero(skin="skin_light", hair="hair_gray", top="navy", legs="cloth_black", boots="brass", belt="gold", sleeve="navy", forearm="brass", glove="leather", scale=0.99, width=0.96, girth=0.96, brow=0, features=[("feat_greta_voss",)]),

    # Layer 4: maelstrom
    "IgnisKaelen": Hero(skin="skin_dark", hair="hair_black", top="abyss", legs="abyss", boots="iron", belt="ember", sleeve="abyss", forearm="iron", glove="iron", mouth=False, scale=1.12, width=1.22, girth=1.16, arm_bulk=1.24, iris="ember", brow=3, features=[("feat_ignis_kaelen",)]),
    "OrlaBanshee": Hero(skin="skin_light", hair="hair_white", top="faction_a", legs="storm_dark", boots="silver", belt="lightning", sleeve="faction_a", forearm="silver", scale=1.02, width=0.92, girth=0.88, iris="lightning", brow=1, features=[("feat_orla_banshee",)]),
    "DanteCorvus": Hero(skin="skin_light", hair="hair_black", top="cloth_black", legs="abyss", boots="leather_dark", belt="silver", sleeve="cloth_black", forearm="iron", glove="cloth_black", mouth=False, scale=1.06, width=0.96, girth=0.90, iris="gem_red", brow=2, features=[("feat_dante_corvus",)]),
    "SankaraRaiden": Hero(skin="skin_dark", hair="hair_black", top="cloth_black", legs="abyss", boots="gold", belt="gold", sleeve="skin_dark", forearm="gold", scale=1.08, width=1.16, girth=1.08, arm_bulk=1.22, iris="lightning", brow=3, features=[("feat_sankara_raiden",)]),
    "ZoltBaros": Hero(skin="skin_mid", hair="hair_brown", top="rust", legs="iron", boots="brass", belt="brass", sleeve="rust_dark", forearm="brass", glove="iron", mouth=False, scale=1.10, width=1.26, girth=1.26, arm_bulk=1.20, brow=0, features=[("feat_zolt_baros",)]),
    "NyxRift": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_black", brow_color="hair_black", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="cloth_black", glove="leather_dark", scale=1.02, width=0.90, girth=0.86, iris="plasma", brow=0, brow_weight=0.72, brow_arch=0.015, eye_scale=1.1, lash_arch=0.012, features=[("feat_nyx_rift",)]),

    # Layer 5: stratum
    "NefertariSol": Hero(skin="skin_mid", hair="hair_black", top="enamel", legs="gold", boots="gold_dark", belt="gold", sleeve="gold", forearm="gold", scale=1.04, width=0.94, girth=0.90, iris="ember", brow=1, features=[("feat_nefertari_sun",)]),
    "AureliusVance": Hero(skin="skin_light", hair="hair_gray", top="enamel", legs="enamel", boots="gold_dark", belt="gold", sleeve="enamel", forearm="gold", scale=1.07, width=1.10, girth=1.04, arm_bulk=1.12, brow=2, features=[("feat_aurelius_vance",)]),
    "VikramDev": Hero(skin="skin_dark", hair="hair_black", top="faction_a", legs="enamel", boots="gold_dark", belt="gold", sleeve="faction_a", forearm="gold", scale=1.05, width=1.04, girth=1.00, brow=1, features=[("feat_vikram_dev",)]),
    "CelestineOrbis": Hero(skin="skin_light", hair="hair_blond", top="navy", legs="navy", boots="gold", belt="gold", sleeve="navy", forearm="gold", glove="enamel", scale=1.01, width=0.94, girth=0.90, iris="liftstone", brow=0, features=[("feat_celestine_orbis",)]),
    "SeraphinaDawn": Hero(skin="skin_light", hair="hair_red", top="enamel", legs="faction_a", boots="gold", belt="gold", sleeve="gold", forearm="gold", glove="enamel", scale=1.05, width=1.00, girth=0.92, iris="ember", brow=1, features=[("feat_seraphina_dawn",)]),
    "MaximilianGlass": Hero(skin="skin_light", hair="hair_white", top="velvet", legs="enamel", boots="gold", belt="gold", sleeve="velvet", forearm="gold", glove="enamel", scale=1.04, width=0.98, girth=0.96, brow=1, features=[("feat_maximilian_glass",)]),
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
