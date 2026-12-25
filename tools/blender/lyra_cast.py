"""The people of Lyra's campaign, "Never Once": her own starting style and the family, friends and rivals around her.

Same 22-bone skeleton and clips as the rest of the cast, through story_characters.Hero. To add one: write a feature
function, list it in FEATURES, add the Hero to CAST and its default faction to CAST_FACTIONS.
"""
import math

from mathutils import Matrix, Vector

import lyra_props
import story_characters as sc
from story_characters import Hero, _at


# ---- Lyra, the Wind-Reader: what she wears at sixteen, on her mother's ship ----------------------

COAT, LINING, OCHRE, CREAM = "storm", "canvas_dark", "amber", "canvas"

# The storm-coat: (half-width, front depth, back depth, height, bone, half the front opening in degrees).
# Rows marked "legs" follow the thighs at the front and sides and hang from the hips behind.
_STORM_COAT = [
    (0.125, 0.105, 0.115, 1.385, "chest", 44),
    (0.215, 0.14, 0.145, 1.345, "chest", 32),
    (0.28, 0.168, 0.168, 1.265, "chest", 25),
    (0.272, 0.174, 0.172, 1.12, "chest", 24),
    (0.262, 0.176, 0.178, 1.0, "spine", 25),
    (0.266, 0.186, 0.202, 0.89, "hips", 28),
    (0.326, 0.232, 0.262, 0.66, "legs", 35),
    (0.36, 0.256, 0.292, 0.55, "legs", 38),
    (0.392, 0.28, 0.318, 0.45, "legs", 41),
]


def _coat_bone(row, az):
    if row == "cape":  # The sides of a shoulder cape lie on the arms, and lift with them.
        return "chest" if not 58 < abs(az) < 128 else "upper_arm.L" if az > 0 else "upper_arm.R"
    if row != "legs":
        return row
    return "hips" if abs(az) > 105 else "thigh.L" if az > 0 else "thigh.R"


def _storm_coat(ctx, rows=_STORM_COAT, lq_rows=(0, 1, 2, 3, 5, 6, 8), outer=COAT, lining=LINING):
    """One closed, lined shell from collar to hem, so nothing gaps at the waist when she bends. rows are as in
    _STORM_COAT and LQ keeps lq_rows of them. outer is a swatch or fn(row). Returns on(azimuth, height, lift): a scaled
    point on the real faceted surface, for patches and pockets."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    rows = rows if hq else [rows[i] for i in lq_rows]
    n, pad, wall = (15, 0.0, 0.022) if hq else (9, 0.02, 0.026)
    rings, bones, grid = [], [], []
    for i, (rx, front, back, z, bone, start) in enumerate(rows):
        turns = [start + (360 - 2 * start) * k / (n - 1) for k in range(n)]

        def arc(cut):
            out = []
            for k, a in enumerate(turns):
                # Heavy canvas falls in folds towards the hem.
                fold = (0.011 if k % 2 else -0.007) * max(0.0, (0.8 - z) / 0.35) if hq else 0.0
                c, r = math.cos(math.radians(a)), pad + fold - cut
                out.append(Vector(((rx + r) * math.sin(math.radians(a)), -((front if c > 0 else back) + r) * c, z)) * s)
            return out
        shell = arc(0.0)
        rings.append((_coat_bone(bone, 180), shell + arc(wall)[::-1]))
        side = [_coat_bone(bone, a if a <= 180 else a - 360) for a in turns]
        bones += side + side[::-1]
        grid.append((z, start, shell))
    first = len(mb.verts)
    cs._rook_solid(mb, rings, lambda i, j: lining if n <= j < 2 * n - 1 else outer(i) if callable(outer) else outer)
    mb.vert_bones[first:first + len(bones)] = bones

    def at(az, z):
        i = next((i for i in range(len(grid) - 1) if z >= grid[i + 1][0]), len(grid) - 2)
        ends = []
        for _z, start, pts in grid[i:i + 2]:
            u = min(max((az % 360 - start) / (360 - 2 * start), 0.0), 0.9999) * (n - 1)
            ends.append(pts[int(u)].lerp(pts[int(u) + 1], u - int(u)))
        return ends[0].lerp(ends[1], (grid[i][0] - z) / (grid[i][0] - grid[i + 1][0]))

    def on(az, z, lift=0.0):
        out = (at(az + 6, z) - at(az - 6, z)).cross(at(az, z + 0.02) - at(az, z - 0.02)).normalized()
        return at(az, z) + out * lift * s

    def folds(z):
        start = next((g[1] for g in reversed(grid) if g[0] >= z), grid[0][1])
        return [start + (360 - 2 * start) * k / (n - 1) for k in range(n)]
    on.folds, on.rows = folds, [g[0] for g in grid]
    return on


def _coat_patch(ctx, on, bone, az, top, low, color, skew=0.0, thick=0.011):
    """Cloth sewn on the coat between two azimuths and two heights. It bends at the coat's own folds, so it lies flat
    on every facet. skew tilts it, as if sewn on by hand."""
    import character_styles as cs
    a0, a1 = az
    cuts = [a0] + [a for a in on.folds(0.5 * (top + low)) if a0 + 2 < a < a1 - 2] + [a1]
    rings = []
    for a in cuts:
        tilt = skew * ((a - a0) / (a1 - a0) - 0.5)
        zs = [top + tilt] + [z for z in on.rows if low + 0.02 < z < top - 0.02] + [low + tilt]
        rings.append((bone, [on(a, z, thick) for z in zs] + [on(a, z, -0.005) for z in reversed(zs)]))
    cs._rook_solid(ctx.mb, rings, color)


def _storm_collar(ctx, rows=((0.128, 1.35, 0.0), (0.19, 1.395, 0.01), (0.236, 1.445, 0.035)), gap=46, y=0.012, outer=COAT, lining=LINING):
    """The collar, turned up against the wind: standing off the jaw, higher at the front corners than behind. rows are
    (radius, height, how far the front corners rise)."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 9 if hq else 6
    rings = []
    for r, z, tip in rows:
        def arc(cut):
            out = []
            for k in range(n):
                a = math.radians(gap + (360 - 2 * gap) * k / (n - 1))
                lift = tip * max(0.0, math.cos(a)) / math.cos(math.radians(gap))
                out.append(Vector(((r - cut) * math.sin(a), y - (r - cut) * math.cos(a), z + lift)) * s)
            return out
        rings.append(("chest", arc(0.0) + arc(0.02)[::-1]))
    cs._rook_solid(mb, rings, lambda i, j: lining if n <= j < 2 * n - 1 else outer)


def _wind_reader_hair(ctx):
    """Loose chestnut waves from a soft centre parting, gathered low at the nape in one ochre ribbon. The tail
    falls over the collar to her right, clear of the chart tube."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    with mb.bound_to("head"):
        # The scalp, and the full mass at the back of the head, down to the nape.
        n, m = (10, 6) if hq else (6, 4)
        if hq:
            mb.sphere(_at(ctx, 0, 0.04, 0.06), 0.21 * s, n, m, hair, smooth=True)
        else:
            # LQ's head is a hexagon: this one follows its corners, so no scalp shows at the temples.
            mb.sphere(_at(ctx, 0, 0.006, 0.075), (0.222 * s, 0.203 * s, 0.192 * s), n, m, hair)
        mb.sphere(_at(ctx, 0, 0.065 if hq else 0.05, 0.015), ((0.212 if hq else 0.228) * s, (0.182 if hq else 0.205) * s, 0.205 * s), n, m, hair, smooth=hq)
        for sign in (1, -1):
            # From the parting, across the temple and over the ear to the ribbon.
            sweeps = [
                ([(0.0, -0.135, 0.185, 0.03), (0.09, -0.17, 0.15, 0.045), (0.17, -0.115, 0.075, 0.05), (0.212, -0.01, -0.02, 0.066), (0.175, 0.13, -0.085, 0.056), (0.04, 0.235, -0.085, 0.03)], 0.034),
                ([(0.005, -0.06, 0.245, 0.035), (0.11, -0.06, 0.215, 0.05), (0.2, 0.0, 0.11, 0.055), (0.205, 0.1, 0.02, 0.05), (0.09, 0.22, -0.05, 0.035)], 0.032),
                ([(0.005, 0.03, 0.262, 0.035), (0.06, 0.12, 0.235, 0.06), (0.095, 0.205, 0.13, 0.068), (0.075, 0.24, 0.02, 0.055), (0.02, 0.25, -0.06, 0.03)], 0.03),
            ]
            for run, thick in sweeps if hq else sweeps[:1]:
                sc._cr_strand(ctx, [(sign * x, y, z, w) for x, y, z, w in run], 7 if hq else 5, thick, hair)
            # A loose wave that has escaped at the temple, curling past the jaw.
            wave = [(0.13, -0.155, 0.12, 0.02), (0.19, -0.135, 0.045, 0.03), (0.178, -0.15, -0.045, 0.03), (0.2, -0.135, -0.12, 0.024), (0.172, -0.155, -0.19, 0.004)]
            if sign < 0:
                wave = [(x, y, z * 0.85 + 0.018, w) for x, y, z, w in wave]
            sc._cr_strand(ctx, [(sign * x, y, z, w) for x, y, z, w in wave], 8 if hq else 5, 0.024, hair)
        # The tail: a wavy mass, full below the ribbon and thinning to the ends.
        tail = [(-0.01, 0.235, -0.06, 0.04), (-0.05, 0.285, -0.115, 0.05), (-0.13, 0.285, -0.2, 0.074), (-0.12, 0.27, -0.3, 0.07), (-0.175, 0.26, -0.4, 0.052), (-0.15, 0.27, -0.5, 0.012)]
        run = sc._cr_curve(tail, 8 if hq else 6)
        mb.path([_at(ctx, p[0], p[1], p[2]) for p in run], [p[3] * s for p in run], 6 if hq else 4, hair, smooth=hq)
        if hq:
            hub = _at(ctx, -0.13, 0.2, -0.3)
            for lock in (
                [(-0.07, 0.31, -0.13, 0.028), (-0.1, 0.35, -0.23, 0.034), (-0.075, 0.33, -0.33, 0.03), (-0.115, 0.31, -0.45, 0.004)],
                [(-0.1, 0.3, -0.12, 0.028), (-0.19, 0.3, -0.21, 0.034), (-0.175, 0.29, -0.31, 0.03), (-0.235, 0.27, -0.42, 0.004)],
                [(-0.09, 0.32, -0.14, 0.026), (-0.155, 0.345, -0.25, 0.034), (-0.14, 0.32, -0.37, 0.032), (-0.2, 0.31, -0.53, 0.004)],
            ):
                sc._cr_strand(ctx, lock, 7, 0.02, hair, hub=hub)
        # The ribbon: a wrapped tie, two loops and two long ends the wind has hold of.
        a, b = _at(ctx, -0.022, 0.25, -0.078), _at(ctx, -0.052, 0.288, -0.12)
        mb.tube(a, b, 0.056 * s, 0.06 * s, sides=8 if hq else 4, color=OCHRE)
        knot = Vector((-0.06, 0.33, -0.085))
        if hq:
            for x, z in ((0.055, 0.045), (-0.075, 0.035)):
                mb.plate([_at(ctx, *knot), _at(ctx, knot.x + x * 0.8, 0.345, knot.z + z * 1.5), _at(ctx, knot.x + x * 1.25, 0.335, knot.z + z * 0.5), _at(ctx, knot.x + x * 0.8, 0.345, knot.z - z * 0.35)], 0.014 * s, OCHRE)
            mb.sphere(_at(ctx, *knot), 0.02 * s, 6, 3, OCHRE, smooth=False)
        for end in (
            [(-0.06, 0.32, -0.09, 0.016), (-0.16, 0.345, -0.1, 0.021), (-0.26, 0.335, -0.075, 0.024), (-0.37, 0.35, -0.125, 0.028)],
            [(-0.06, 0.325, -0.095, 0.016), (-0.15, 0.36, -0.16, 0.021), (-0.24, 0.345, -0.2, 0.024), (-0.31, 0.365, -0.3, 0.028)],
        ):
            path = sc._cr_curve(end, 5 if hq else 4)
            sc._cr_band(ctx, [_at(ctx, p[0], p[1], p[2]) for p in path], [p[3] for p in path], 0.005 if hq else 0.008, OCHRE, hub=_at(ctx, -0.2, 0.0, -0.1), flat=True)


def _chart_tube(ctx):
    """Her long chart, rolled in a leather tube slung across her back and standing up over her left shoulder."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    low, high = Vector((-0.2, 0.243, 0.92)) * s, Vector((0.3, 0.222, 1.6)) * s
    way = high - low
    n = 8 if hq else 5

    def run(a, b, r0, r1, color):
        mb.tube(low + way * a, low + way * b, r0 * s, r1 * s, sides=n, color=color)
    with mb.bound_to("chest"):
        run(0.0, 1.0, 0.049, 0.049, "leather")
        run(-0.025, 0.05, 0.055, 0.055, "brass")
        run(0.94, 1.01, 0.056, 0.056, "brass")
        # The chart itself, too long for its tube.
        run(0.98, 1.17, 0.037, 0.037, "parchment")
        if hq:
            run(1.168, 1.176, 0.027, 0.027, LINING)
            run(1.17, 1.182, 0.013, 0.013, "parchment")
            for t in (0.24, 0.72):
                run(t, t + 0.045, 0.054, 0.054, "leather_dark")
        # The strap: over her left shoulder, across the shirt and under her right arm.
        strap = [(0.19, 0.2, 1.36), (0.2, 0.06, 1.385), (0.19, -0.09, 1.345), (0.13, -0.178, 1.25), (0.0, -0.205, 1.15), (-0.14, -0.182, 1.06), (-0.25, -0.08, 1.0), (-0.262, 0.08, 0.98), (-0.16, 0.21, 0.985)]
        out = 1.0 if hq else 1.07  # Clear of LQ's coarse coat when she twists.
        path = sc._cr_curve([(*p, 0) for p in strap], 13 if hq else 9)
        sc._cr_band(ctx, [Vector((p[0] * out, p[1] * out, p[2])) * s for p in path], [0.021] * len(path), 0.008, "leather", hub=lambda p: Vector((0, 0, 1.2 * s)) if p.z > 1.3 * s else Vector((0, 0, p.z)), flat=True)
        sc._cr_buckle(ctx, Vector((0.085, -0.2 * out, 1.212)) * s, 38, 0.05, 0.056, "brass")


def lyra_wind_reader(ctx):
    """Lyra at sixteen: her mother's storm-coat, cut down and patched, over a cream shirt; loose waves tied with
    an ochre ribbon; a chart on her back, a wind-gauge on her belt and the four-knot cord on her wrist."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _wind_reader_hair(ctx)
    cs._tempest_face(ctx)
    if not hq:
        sc._crew_brows(ctx, (0.088, 0.1, 0.092), (0.088, 0.1, 0.092), 0.01, ctx.hero.hair, iris="amber")
    # Her shirt, open at the throat: bare skin that bends with the chest.
    rings = []
    for half, ry, z in ((0.07, 0.1144, 1.355), (0.04, 0.1685, 1.284), (0.004, 0.1645, 1.215)):
        y = -ry * ctx.g * (0.966 if hq else 1.0) * s
        back = 0.0 if hq else 0.5 * half * s
        rings.append(("chest", [Vector((x * half * s, y + d * s + back * abs(x), z * s)) for d in (-0.009, 0.01) for x in ((-1, 0, 1) if d < 0 else (1, 0, -1))]))
    cs._rook_solid(mb, rings, ctx.hero.skin)

    on = _storm_coat(ctx)
    _storm_collar(ctx)
    _coat_patch(ctx, on, "thigh.R", (276, 314), 0.645, 0.52, OCHRE, skew=0.02)
    _coat_patch(ctx, on, "thigh.L", (50, 86), 0.6, 0.485, CREAM, skew=0.025)
    _coat_patch(ctx, on, "hips", (150, 186), 0.635, 0.515, OCHRE, skew=-0.025)
    if hq:
        # Pocket flaps, and what's left of the brass buttons.
        for az in ((52, 90), (270, 308)):
            _coat_patch(ctx, on, "hips", az, 0.85, 0.79, "storm_dark")
        for z, bone in ((1.24, "chest"), (1.13, "chest"), (1.01, "spine"), (0.9, "hips")):
            with mb.bound_to(bone):
                mb.sphere(on(-34, z, 0.006), 0.014 * s, 5, 3, "brass", smooth=False)

    # Sleeves too big for her, rolled to the elbow in thick turns that show the lining.
    for side in ("L", "R"):
        bone = f"upper_arm.{side}"
        if hq:
            with mb.bound_to(bone):
                mb.sphere(Vector(ctx.joints[bone][0]), 0.067 * s, 7, 3, COAT, smooth=False)
        sc._crew_cuff(ctx, bone, [(0.06, -0.02), (0.073, 0.05), (0.077, 0.2)], COAT, lq=(-0.02, 0.2, 0.08, 0.084))
        sc._crew_cuff(ctx, bone, [(0.07, 0.185), (0.095, 0.2), (0.095, 0.228), (0.084, 0.24), (0.1, 0.252), (0.098, 0.292), (0.05, 0.296)], LINING, lq=(0.19, 0.295, 0.1, 0.104))

    _chart_tube(ctx)
    sc._boot_cuffs(ctx, "leather_dark", flare=1.24)
    if hq:
        for side in ("L", "R"):
            sc._crew_cuff(ctx, f"shin.{side}", [(0.074, 0.226), (0.072, 0.258)], "leather_dark")

    with mb.bound_to("hips"):
        # The wind-gauge: a brass case with a pale dial, hung from the belt where the coat opens.
        with mb.xf(sc._scrap_facing(ctx, Vector((0.078, -0.186, 0.845)) * s, (0.12, -1, 0.0))):
            n = 10 if hq else 6
            mb.lathe([(0.04, -0.016), (0.052, -0.008), (0.052, 0.01), (0.042, 0.016)], n, "brass", smooth=False) if hq else mb.lathe([(0.054, -0.014), (0.054, 0.012)], n, "brass", smooth=False)
            mb.lathe([(0.037, 0.0), (0.037, 0.02)], n, "enamel", smooth=False)
            mb.box((0.006, 0.008, 0.022), (0.009, 0.045, 0.008), "gem_red")
            mb.box((0, 0.058, 0), (0.026, 0.03, 0.016), "brass")

    # The cord on her left wrist, with its four knots.
    sc._crew_cuff(ctx, "lower_arm.L", [(0.036, 0.187), (0.049, 0.19), (0.049, 0.204), (0.036, 0.207)], "rope", lq=(0.18, 0.207, 0.056, 0.056))
    if hq:
        with mb.bound_to("lower_arm.L"), mb.xf(sc._scrap_along(ctx, "lower_arm.L")):
            for k in range(4):
                a = math.radians(-60 + 40 * k)
                mb.sphere((0.052 * math.cos(a), 0.052 * math.sin(a), 0.197), 0.015, 5, 3, "parchment", smooth=False)


def _coat_frame(ctx, on, az, z, lift):
    """Local Z points straight out of the coat and local Y up it, in unscaled metres."""
    return sc._scrap_facing(ctx, on(az, z, lift), on(az, z, 0.02) - on(az, z, 0.0))


# ---- Mistral, Lyra's mother: Captain of the Weather Eye ------------------------------------------

# The same storm-coat before it was cut down: whole, fitted, buttoned at the waist and long to mid-calf.
_MISTRAL_COAT = [
    (0.125, 0.105, 0.115, 1.385, "chest", 48),
    (0.2, 0.135, 0.142, 1.345, "chest", 32),
    (0.262, 0.157, 0.16, 1.265, "chest", 17),
    (0.246, 0.162, 0.162, 1.15, "chest", 2),
    (0.212, 0.15, 0.156, 1.0, "spine", 1.5),
    (0.222, 0.156, 0.172, 0.9, "hips", 1.5),
    (0.264, 0.192, 0.216, 0.77, "hips", 5),
    (0.322, 0.236, 0.282, 0.59, "legs", 14),
    (0.366, 0.274, 0.338, 0.43, "legs", 19),
    (0.396, 0.302, 0.384, 0.29, "legs", 22),
]
_MISTRAL_CAPE = [
    (0.16, 0.14, 0.15, 1.378, "chest", 48),
    (0.24, 0.176, 0.188, 1.345, "chest", 42),
    (0.318, 0.212, 0.224, 1.265, "chest", 38),
    (0.366, 0.236, 0.254, 1.15, "cape", 37),
    (0.374, 0.24, 0.26, 1.128, "cape", 37),
]


def _mistral_head(ctx):
    """Lyra's face with thirty years of weather on it, and her hair drawn back into one thick braid, wound up into
    a high knot at the back of the crown. One broad grey streak sweeps back from her forehead."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair, grey, deep = ctx.hero.hair, "hair_gray", "wood_dark"
    with sc._head_stretch(ctx), mb.bound_to("head"):
        if hq:
            for sign in (1, -1):
                x = sign * 0.078
                mb.plate([_at(ctx, x + sign * 0.032, -0.181, 0.058), _at(ctx, x + sign * 0.05, -0.178, 0.05), _at(ctx, x + sign * 0.06, -0.168, 0.063)], 0.006 * s, "eye_dark")
                # Crow's feet.
                for run in (((0.139, 0.032), (0.151, 0.037), (0.161, 0.045)), ((0.139, 0.02), (0.151, 0.017), (0.161, 0.017))):
                    mb.path([sc._on_skull(ctx, sign * px, z, 0.0) for px, z in run], [0.0008 * s, 0.0022 * s, 0.0008 * s], 3, "skin_dark")
            # A straight, dry mouth with one corner lifted.
            mb.path([sc._on_skull(ctx, x, z) for x, z in ((-0.038, -0.108), (-0.014, -0.105), (0.014, -0.1045), (0.042, -0.097))], [0.004 * s, 0.0075 * s, 0.0075 * s, 0.004 * s], 4, "velvet")
            mb.path([sc._on_skull(ctx, x, z) for x, z in ((-0.028, -0.115), (0.002, -0.118), (0.031, -0.111))], [0.005 * s, 0.009 * s, 0.005 * s], 4, "velvet")
        else:
            mb.box(tuple(_at(ctx, 0, -0.165, -0.107)), (0.056 * s, 0.02 * s, 0.013 * s), "velvet")
            sc._crew_brows(ctx, (0.09, 0.092, 0.09), (0.09, 0.092, 0.09), 0.01, hair, iris="amber")
        # Her hair in one combed mass, from a clear hairline all round up to the knot. The streak starts over her left eye.
        line = ((0, 0.152), (25, 0.148), (50, 0.115), (75, 0.066), (95, 0.034), (115, -0.045), (140, -0.115), (180, -0.15))
        n, steps = (24, ((0.0, -0.008), (0.05, 0.022), (0.2, 0.033), (0.42, 0.037), (0.66, 0.036), (0.88, 0.03))) if hq else (12, ((0.0, -0.008), (0.07, 0.032), (0.45, 0.044), (0.9, 0.034)))
        crown = Vector((0, 0.5, 0.866))
        rings = []
        for t, lift in steps:
            ring = []
            for k in range(n):
                az = 360 * k / n
                off = min(az, 360 - az)
                i = next(i for i in range(len(line) - 1) if off <= line[i + 1][0])
                z = line[i][1] + (line[i + 1][1] - line[i][1]) * (off - line[i][0]) / (line[i + 1][0] - line[i][0])
                around = math.sqrt(1 - (z / 0.22) ** 2)
                d = Vector((math.sin(math.radians(az)) * around, -math.cos(math.radians(az)) * around, z / 0.22)).slerp(crown, t)
                comb = 0.0 if not hq or not t else 0.008 if k == 1 else -0.008 if k % 2 else 0.0
                ring.append(_at(ctx, *(Vector((d.x * 0.2, d.y * 0.2, d.z * 0.22)) + d * (lift + comb))))
            rings.append(ring)
        mb.loft(rings, lambda _i, j: grey if j < (2 if hq else 1) else hair)
        # The braid, wound up on itself: fat plaits with a dark crease between each.
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.106, 0.201)) @ Matrix.Rotation(math.radians(-31), 4, "X") @ Matrix.Scale(s, 4)):
            if hq:
                count, turns = 25, 1.9
                points, radii = [], []
                for k in range(count):
                    u = k / (count - 1)
                    r, a = 0.098 - 0.078 * u ** 1.7, math.radians(-105) + 2 * math.pi * turns * u
                    points.append(Vector((r * math.cos(a), r * math.sin(a), 0.026 + 0.096 * u)))
                    radii.append((0.05 if k % 2 else 0.036) * (1 - 0.15 * u))
                mb.path(points, radii, 6, lambda i, j: grey if i < 4 else deep if (i + 2 * j) % 6 == 0 else hair)
            else:
                mb.lathe([(0.08, -0.01), (0.136, 0.03), (0.112, 0.066), (0.092, 0.07), (0.088, 0.112), (0.03, 0.142)], 7, lambda i, j: deep if i == 2 else grey if j == 5 and i < 2 else hair, smooth=False)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)


def _pocket_storm_glass(ctx, centre, size=1.0):
    """The storm-glass on its chain: a caged bulb of grey weather with a dark twist in it."""
    mb, hq = ctx.mb, ctx.hq
    with mb.xf(Matrix.Translation(centre) @ Matrix.Scale(ctx.s * size, 4)):
        lyra_props._storm_bulb(mb, 0.046, 0.054, 0.0, 8 if hq else 6, 6 if hq else 4)
        n = 8 if hq else 4
        turn = 0.0 if hq else math.pi / 4
        mb.lathe([(0.024, 0.046), (0.028, 0.052), (0.017, 0.068), (0.01, 0.08)] if hq else [(0.033, 0.045), (0.018, 0.076)], n, "brass", smooth=False, phase=turn)
        mb.lathe([(0.017, -0.07), (0.03, -0.06), (0.026, -0.044)] if hq else [(0.022, -0.068), (0.035, -0.044)], n, "brass", smooth=False, phase=turn)
        if hq:
            for k in range(4):
                a = math.pi / 4 + math.pi * k / 2
                mb.path([(r * math.cos(a), r * math.sin(a), z) for r, z in ((0.024, 0.052), (0.05, 0.022), (0.05, -0.022), (0.024, -0.052))], [0.005] * 4, 3, "brass")


def mistral_captain(ctx):
    """Mistral, about 45, who flies through storms with a cup of tea: a fitted slate storm-coat buttoned at the waist
    under a wide brass-edged shoulder cape, a high cream scarf, and the storm-glass on a chain at her chest."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _mistral_head(ctx)

    on = _storm_coat(ctx, _MISTRAL_COAT, (0, 1, 2, 3, 4, 6, 7, 9))
    cape = _storm_coat(ctx, _MISTRAL_CAPE, (0, 1, 3, 4), outer=lambda i: "brass" if i == (3 if hq else 2) else COAT)
    _storm_collar(ctx, ((0.18, 1.352, 0.0), (0.216, 1.395, 0.006), (0.238, 1.438, 0.018)), gap=52)

    # The scarf: wound twice, close under the jaw, so no throat shows.
    folds = [(0.15, 1.315), (0.186, 1.342), (0.176, 1.368), (0.19, 1.384), (0.172, 1.416), (0.13, 1.42)] if hq else [(0.15, 1.315), (0.176, 1.36), (0.182, 1.418)]
    n = 12 if hq else 6
    rings = []
    for i, (r, z) in enumerate(folds):
        turns = [2 * math.pi * (k + (0.0 if hq else 0.5)) / n for k in range(n)]
        rings.append(("chest", [Vector((r * math.cos(a), r * math.sin(a) + (0.004 if hq else -0.014), z + (0.012 * math.cos(a + i) if hq and 0 < i < 4 else 0.0))) * s for a in turns]))
    cs._rook_solid(mb, rings, CREAM)

    # The button panel down the front, over the coat's closing edge.
    rings = []
    for z, half, front, bone in ((1.235, 0.06, 0.158, "chest"), (1.15, 0.058, 0.162, "chest"), (1.0, 0.052, 0.15, "spine"), (0.9, 0.054, 0.156, "hips"), (0.81, 0.055, 0.18, "hips")):
        y = -(front + (0.012 if hq else 0.037))
        rings.append((bone, [Vector((x, yy, z)) * s for x, yy in ((-half, y + 0.004), (0, y), (half, y + 0.004), (half, y + 0.05), (-half, y + 0.05))]))
    cs._rook_solid(mb, rings, COAT)
    for z, front, bone in ((1.045, 0.153, "spine"), (0.995, 0.151, "spine"), (0.875, 0.165, "hips")) if hq else ((1.02, 0.178, "spine"), (0.865, 0.199, "hips")):
        for sign in (1, -1):
            with mb.bound_to(bone):
                spot = Vector((sign * 0.037, -(front + 0.014), z)) * s
                if hq:
                    mb.sphere(spot, 0.0135 * s, 5, 3, "brass", smooth=False)
                else:
                    mb.box(tuple(spot), (0.026 * s, 0.024 * s, 0.026 * s), "brass")

    # The belt over the coat, with her gloves folded through it.
    pad = 0.0 if hq else 0.012
    sc._crew_belt(ctx, 0.234 + pad, 0.182 + pad, 0.182 + pad, 0.915, 0.962, "leather_dark")
    with mb.bound_to("hips"):
        sc._cr_buckle(ctx, Vector((0, -0.19 - 2.2 * pad, 0.938)) * s, 0, 0.062, 0.058, "brass")
        for tilt, lift, color in ((7, 0.03, "leather"), (-9, 0.044, "wood_light")) if hq else ((5, 0.034, "leather"),):
            with mb.xf(_coat_frame(ctx, on, -40, 0.93, lift) @ Matrix.Rotation(math.radians(tilt), 4, "Z")):
                mb.plate([(-0.026, 0.066, 0), (-0.02, -0.02, 0), (0.02, -0.02, 0), (0.026, 0.066, 0)], 0.014, color)
                mb.plate([(-0.02, -0.02, 0), (-0.027, -0.06, 0), (-0.02, -0.116, 0), (0.02, -0.116, 0), (0.027, -0.06, 0), (0.02, -0.02, 0)], 0.014, color)
                if hq:
                    mb.tube((0.018, -0.045, 0), (0.044, -0.085, 0), 0.009, 0.006, sides=4, color=color)

    # The storm-glass, clear of the coat on a brass chain.
    with mb.bound_to("chest"):
        glass = Vector((0, -0.24 if hq else -0.254, 1.13)) * s
        _pocket_storm_glass(ctx, glass, 1.22 if hq else 1.36)
        ring = glass + Vector((0, 0, 0.095 if hq else 0.1)) * s
        for sign in (1, -1):
            run = sc._cr_curve([(sign * 0.115, -0.158, 1.34), (sign * 0.085, -0.205, 1.29), (sign * 0.04, -0.23, 1.255), tuple(ring / s)], 9 if hq else 3)
            mb.path([p * s for p in run], [(0.0085 if k % 2 else 0.005) * s if hq else 0.008 * s for k in range(len(run))], 4 if hq else 3, "gold")
        if hq:
            # Captain's bars, two on each side of the cape.
            for az in (50, -50):
                for z in (1.262, 1.232):
                    with mb.xf(_coat_frame(ctx, cape, az, z, 0.004)):
                        mb.box((0, 0, 0), (0.062, 0.016, 0.014), "gold")

    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        sc._crew_cuff(ctx, bone, [(0.05, 0.098), (0.071, 0.104), (0.069, 0.168), (0.045, 0.172)], LINING, lq=(0.1, 0.17, 0.07, 0.07))
        sc._crew_cuff(ctx, bone, [(0.048, 0.165), (0.047, 0.236)], ctx.hero.skin, lq=(0.165, 0.23, 0.045, 0.045))
    # The old cord round her left wrist.
    sc._crew_cuff(ctx, "lower_arm.L", [(0.04, 0.19), (0.057, 0.194), (0.057, 0.21), (0.04, 0.214)], "rope", lq=(0.186, 0.214, 0.058, 0.058))
    if hq:
        with mb.bound_to("lower_arm.L"), mb.xf(sc._scrap_along(ctx, "lower_arm.L")):
            for k in range(3):
                a = math.radians(-45 + 45 * k)
                mb.sphere((0.059 * math.cos(a), 0.059 * math.sin(a), 0.202), 0.014, 5, 3, "parchment", smooth=False)


# ---- Harl, the Weather Eye's navigator -----------------------------------------------------------

OILSKIN, OILSKIN_LINING, CORD, WOOL, KNIT, KNIT_ROLL = "hair_blond", "rope", "cloth_brown", "canvas", "cloth_blue", "navy"

# Big and round-backed: deepest behind the shoulders, then hanging open over his middle.
_HARL_COAT = [
    (0.17, 0.14, 0.225, 1.42, "chest", 62),
    (0.285, 0.19, 0.285, 1.37, "chest", 52),
    (0.382, 0.262, 0.318, 1.27, "chest", 44),
    (0.392, 0.302, 0.312, 1.14, "chest", 40),
    (0.372, 0.32, 0.288, 1.0, "spine", 40),
    (0.368, 0.32, 0.282, 0.88, "hips", 40),
    (0.402, 0.328, 0.316, 0.67, "legs", 43),
    (0.448, 0.348, 0.382, 0.33, "legs", 46),
]
# The jumper over his belly: (half-width, front depth, back depth, height, bone).
_HARL_JUMPER = [
    (0.285, 0.24, 0.19, 0.785, "hips"),
    (0.302, 0.27, 0.2, 0.86, "hips"),
    (0.316, 0.292, 0.21, 0.98, "spine"),
    (0.326, 0.284, 0.214, 1.12, "chest"),
    (0.33, 0.252, 0.214, 1.25, "chest"),
    (0.25, 0.2, 0.19, 1.345, "chest"),
    (0.15, 0.16, 0.16, 1.4, "chest"),
]


def _harl_cap(ctx):
    """A thick knitted cap with a rolled brim, sat back on his head, and his round spectacles pushed up on it."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    place = Matrix.Translation(_at(ctx, 0, 0.012, 0.108)) @ Matrix.Rotation(math.radians(-9), 4, "X") @ Matrix.Scale(s, 4)
    if hq:
        rows = [(0.2, -0.018, 0), (0.231, -0.006, 0), (0.235, 0.044, 0), (0.202, 0.064, 0), (0.212, 0.118, 0.016), (0.186, 0.196, 0.05), (0.11, 0.25, 0.094), (0.025, 0.264, 0.12)]
    else:
        rows = [(0.228, -0.018, 0), (0.248, 0.034, 0), (0.214, 0.064, 0), (0.206, 0.15, 0.03), (0.075, 0.26, 0.105)]
    n, brim = (16, 3) if hq else (8, 2)
    rings = []
    for i, (r, z, back) in enumerate(rows):
        # Knitted in thick ribs.
        ribs = [r * (0.94 if hq and k % 2 and 0 < i < 7 else 1.0) for k in range(n)]
        turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
        rings.append([Vector((q * math.cos(a), q * math.sin(a) + back, z)) for q, a in zip(ribs, turns)])
    with mb.xf(place):
        mb.loft(rings, lambda i, j: KNIT_ROLL if i < brim else KNIT)
        # The bobble, and the soft crown flopping back under it, say wool. Without them it looked like a helmet.
        mb.sphere((0, 0.135, 0.285), (0.062, 0.062, 0.055), 6 if hq else 4, 4 if hq else 2, KNIT, smooth=False)
        for sign in (1, -1):
            way = Vector((sign * 0.2, -1, 0.42)).to_track_quat("Z", "Y").to_matrix().to_4x4()
            with mb.xf(Matrix.Translation((sign * 0.068, -0.224 if hq else -0.228, 0.112)) @ way):
                m = 10 if hq else 6
                mb.lathe([(0.05, -0.01), (0.06, -0.002), (0.054, 0.01)] if hq else [(0.062, -0.01), (0.062, 0.008)], m, "brass", smooth=False)
                mb.lathe([(0.046, 0.0), (0.043, 0.015)], m, "cloud_shade", smooth=False)
            if hq:
                # The arms, hooked back along the brim.
                mb.path([(sign * 0.122, -0.2, 0.112), (sign * 0.196, -0.09, 0.098)], [0.0055] * 2, 4, "brass")
        mb.tube((-0.02, -0.244, 0.118), (0.02, -0.244, 0.118), 0.007, sides=4 if hq else 3, color="brass")


def _harl_head(ctx):
    """Harl's face: kind brown eyes under thick, worried brows, a round nose, and a full, soft grey beard."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    grey, pale = ctx.hero.hair, "hair_white"
    first = len(mb.verts)
    sc._crew_brows(ctx, (0.112, 0.102, 0.066), (0.112, 0.102, 0.066), 0.021, grey if hq else ctx.hero.skin, iris="leather")
    with mb.bound_to("head"):
        if not hq:
            for sign in (1, -1):  # Bushier than the shared LQ brow.
                mb.tube(_at(ctx, sign * 0.028, -0.202, 0.112), _at(ctx, sign * 0.136, -0.172, 0.072), 0.026 * s, sides=3, color=grey)
        # His hair, showing under the cap behind the ears.
        mb.sphere(_at(ctx, 0, 0.044, -0.004), (0.207 * s, 0.19 * s, 0.19 * s), 9 if hq else 6, 5 if hq else 3, grey, smooth=False)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            if hq:
                # Smile lines round the eyes.
                for run in (((0.137, 0.036), (0.152, 0.043), (0.166, 0.054)), ((0.138, 0.022), (0.154, 0.019), (0.168, 0.021))):
                    mb.path([sc._on_skull(ctx, sign * x, z, 0.001) for x, z in run], [0.001 * s, 0.0035 * s, 0.001 * s], 3, "skin_mid")
        if hq:
            sc._armada_mouth(ctx, ((-0.055, -0.108, -0.114), (-0.022, -0.113, -0.128), (0.022, -0.113, -0.128), (0.055, -0.108, -0.114)), "wood_red", 0.012)
        else:
            mb.tube(_at(ctx, 0, -0.17, 0.03), _at(ctx, 0, -0.205, -0.036), 0.012 * s, 0.038 * s, sides=4, color=ctx.hero.skin)
        # The beard: one rounded mass from ear to ear, down over his chest.
        top = ((0, -0.138), (20, -0.134), (38, -0.088), (60, -0.05), (90, 0.05))
        columns = []
        for k in range(9 if hq else 5):
            u = 2 * k / (8 if hq else 4) - 1
            az = abs(90 * u)
            i = next(i for i in range(len(top) - 1) if az <= top[i + 1][0])
            z = top[i][1] + (top[i + 1][1] - top[i][1]) * (az - top[i][0]) / (top[i + 1][0] - top[i][0])
            column = [cs._beard_point(ctx, 90 * u, z, 0.2 * math.sqrt(1 - (z / 0.22) ** 2) + (0.004 if hq else 0.012))]
            for wide, deep, turn, mid, side in ((0.228, 0.24, 90, -0.18, -0.07), (0.24, 0.288, 84, -0.265, -0.165), (0.208, 0.3, 76, -0.345, -0.265), (0.12, 0.28, 66, -0.4, -0.35)):
                a = math.radians(turn * u)
                column.append(_at(ctx, wide * math.sin(a), -deep * math.cos(a), mid + (side - mid) * u * u))
            columns.append(column if hq else [column[0], column[1], column[2], column[4]])
        sc._cr_sheet(ctx, columns, grey, 0.05)
        locks = [
            [(0.0, -0.2, -0.15, 0.022), (0.004, -0.262, -0.215, 0.046), (-0.004, -0.308, -0.31, 0.044), (0.006, -0.3, -0.415, 0.014)],
            [(0.075, -0.18, -0.14, 0.02), (0.1, -0.25, -0.21, 0.046), (0.092, -0.294, -0.305, 0.044), (0.062, -0.29, -0.4, 0.014)],
            [(0.135, -0.14, -0.09, 0.02), (0.18, -0.19, -0.17, 0.046), (0.176, -0.24, -0.265, 0.044), (0.135, -0.25, -0.36, 0.014)],
        ]
        for sign in (1, -1):
            for lock in locks if hq else ():
                if sign > 0 or lock[0][0]:
                    sc._cr_strand(ctx, [(sign * x, y, z, w) for x, y, z, w in lock], 5, 0.024, grey)
            # The moustache, drooping into it.
            run = [(0.004, -0.21, -0.072, 0.022), (0.05, -0.212, -0.082, 0.034), (0.105, -0.19, -0.112, 0.034), (0.15, -0.178, -0.158, 0.012)]
            sc._cr_strand(ctx, [(sign * x, y + (0.0 if hq else 0.022), z, w) for x, y, z, w in run], 5 if hq else 3, 0.036, pale)
        # The pencil behind his left ear.
        a, b = _at(ctx, 0.214, -0.15, 0.03), _at(ctx, 0.236, 0.085, 0.058)
        r = (0.0095 if hq else 0.014) * s
        mb.tube(a.lerp(b, 0.2), b, r, sides=5 if hq else 3, color="gem_red")
        mb.tube(a, a.lerp(b, 0.2), 0.002 * s, r, sides=5 if hq else 3, color="wood_deck")
        _harl_cap(ctx)
    # Below the collar the beard follows his chest, so it never cuts into him when his head drops.
    cs._rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z - 0.262 * s else None)


def _stoop(ctx, forward, drop):
    """Carries the finished head and beard forward and down, for a man who has ducked under beams all his life."""
    mb, s = ctx.mb, ctx.s
    way = Vector((0, -forward, -drop)) * s
    for i, bone in enumerate(mb.vert_bones):
        if bone in ("head", "neck"):
            mb.verts[i] = mb.verts[i] + way * (1.0 if bone == "head" else 0.6)


def harl_navigator(ctx):
    """Harl, about 60, the Weather Eye's navigator: a big, stooped, worried man in an ochre oilskin hanging open over a
    thick cream jumper, with his charts strapped at one hip and brass dividers swinging from his belt."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    first = len(mb.verts)
    _harl_head(ctx)
    # The part of the beard that hangs from the chest moves with the rest of the head.
    hung = [i for i in range(first, len(mb.verts)) if mb.vert_bones[i] == "chest"]
    for i in hung:
        mb.verts[i] = mb.verts[i] + Vector((0, -0.05, -0.035)) * s
    _stoop(ctx, 0.05, 0.035)

    # The jumper, in fat rows of knitting across the front.
    rows = [_HARL_JUMPER[i] for i in (0, 1, 3, 4, 5, 6)]
    if hq:
        rows = [_HARL_JUMPER[0]]
        for a, b in zip(_HARL_JUMPER[1:], _HARL_JUMPER[2:-1]):
            for k in range(2):
                u, puff = k / 2, 0.009 if (len(rows) % 2) else -0.004
                rows.append((*(a[q] + (b[q] - a[q]) * u + (puff if q < 3 else 0.0) for q in range(4)), a[4]))
        rows += _HARL_JUMPER[-2:]
    azs = (-80, -58, -38, -19, 0, 19, 38, 58, 80, 135, 225) if hq else (-75, -45, -15, 15, 45, 75, 140, 220)
    fit = 1.0 if hq else 1.03
    cs._rook_solid(mb, [(bone, [Vector((rx * fit * math.sin(math.radians(a)), -(front if math.cos(math.radians(a)) > 0 else back) * fit * math.cos(math.radians(a)), z)) * s for a in azs]) for rx, front, back, z, bone in rows], lambda i, _j: LINING if i == 0 else WOOL)

    on = _storm_coat(ctx, _HARL_COAT, (0, 1, 2, 3, 5, 7), OILSKIN, OILSKIN_LINING)
    _storm_collar(ctx, ((0.19, 1.372, 0.0), (0.262, 1.41, 0.0), (0.285, 1.475, 0.0)), gap=68, y=0.028, outer=CORD, lining=CORD)
    sc._crew_shoulders(ctx, 0.102, OILSKIN)
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.075, 0.12), (0.1, 0.126), (0.098, 0.205), (0.066, 0.212)], CORD, lq=(0.12, 0.21, 0.104, 0.1))
        # Mitts: his fingers come out of the end.
        sc._crew_cuff(ctx, f"hand.{side}", [(0.06, -0.024), (0.081, -0.018), (0.078, 0.06), (0.05, 0.066)], KNIT, lq=(-0.024, 0.066, 0.096, 0.094))
    if hq:
        # Wooden toggles down one edge, and deep pocket flaps.
        for z, bone in ((1.2, "chest"), (1.07, "chest"), (0.94, "hips")):
            with mb.bound_to(bone), mb.xf(_coat_frame(ctx, on, 48, z, 0.012)):
                mb.tube((-0.028, 0, 0), (0.028, 0, 0), 0.011, sides=5, color="wood_dark")
        _coat_patch(ctx, on, "hips", (62, 98), 0.84, 0.77, OILSKIN_LINING)

    # The belt under his belly, and what hangs from it.
    sc._crew_belt(ctx, 0.316, 0.29, 0.212, 0.845, 0.902, "leather")
    big = 1.2 if hq else 1.5
    with mb.bound_to("hips"):
        sc._cr_buckle(ctx, Vector((0, -0.296 if hq else -0.312, 0.874)) * s, 0, 0.075, 0.07, "brass", "leather")
        # The dividers: two long brass legs, half open, hung by their hinge.
        with mb.xf(Matrix.Translation(Vector((0.135, -0.312 if hq else -0.325, 0.79)) * s) @ Matrix.Rotation(math.radians(6), 4, "Y") @ Matrix.Scale(s, 4)):
            mb.box((0, 0.004, 0.06), (0.026, 0.014, 0.12), "leather_dark")
            for sign in (1, -1):
                knee, tip = Vector((sign * 0.046, 0, -0.165)), Vector((sign * 0.066, 0, -0.27))
                mb.tube((sign * 0.006, 0, 0), knee, 0.0135 * big, 0.0095 * big, sides=4 if hq else 3, color="brass")
                mb.tube(knee, tip, 0.0085 * big, 0.002, sides=4 if hq else 3, color="gold")
            with mb.xf(Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.lathe([(0.02, -0.016), (0.026, -0.01), (0.026, 0.01), (0.02, 0.016)] if hq else [(0.03, -0.018), (0.03, 0.018)], 8 if hq else 5, "gold", smooth=False)
            if hq:
                mb.box((0, 0, -0.085), (0.062, 0.01, 0.014), "gold_dark")
        # The small knife, sheathed.
        with mb.xf(Matrix.Translation(Vector((-0.115, -0.306 if hq else -0.32, 0.85)) * s) @ Matrix.Rotation(math.radians(14), 4, "Y") @ Matrix.Scale(s, 4)):
            mb.tube((0, 0, 0.012), (0, 0, -0.115), 0.022, 0.01, sides=4, color="leather_dark")
            mb.tube((0, 0, 0.012), (0, 0, 0.085), 0.013, 0.016, sides=5 if hq else 3, color="wood_light")
            if hq:
                mb.box((0, 0, 0.012), (0.044, 0.024, 0.01), "brass")

        # The charts: a fat bundle of rolls standing at his right hip.
        way = Vector((-0.16, -0.1, 1)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        with mb.xf(Matrix.Translation(Vector((-0.375, -0.305, 0.875)) * s) @ way @ Matrix.Scale(s, 4)):
            rolls = [(-0.05, 0.01, 0.052, -0.19, 0.19, "parchment"), (0.05, 0.02, 0.05, -0.16, 0.235, "canvas"), (0.002, -0.056, 0.053, -0.205, 0.165, "parchment"), (0.0, 0.08, 0.046, -0.17, 0.215, "enamel")]
            for x, y, r, low, high, color in rolls if hq else rolls[:3]:
                mb.tube((x, y, low), (x, y, high), r, sides=7 if hq else 5, color=color)
                if hq:
                    mb.tube((x, y, high - 0.004), (x, y, high + 0.002), r * 0.72, sides=5, color=LINING)
                    mb.tube((x, y, high), (x, y, high + 0.005), r * 0.4, sides=4, color=color)
            for z in (-0.075, 0.075) if hq else (0.0,):
                mb.lathe([(0.113, z - 0.018), (0.113, z + 0.018)], 9 if hq else 6, "leather", smooth=False)
    # The strap that carries them: over his left shoulder, across the jumper and round behind.
    start = len(mb.verts)
    out = lambda y: 1.0 if hq else 1.07 if y < 0 else 1.15  # Clear of LQ's coarser coat.
    strap = [(0.225, 0.2, 1.4), (0.235, 0.05, 1.42), (0.215, -0.14, 1.375), (0.14, -0.255, 1.27), (0.0, -0.312, 1.14), (-0.15, -0.318, 1.03), (-0.29, -0.275, 0.965), (-0.375, -0.1, 0.96), (-0.35, 0.128, 1.02), (-0.165, 0.292, 1.14), (0.06, 0.322, 1.27), (0.19, 0.235, 1.375)]
    path = sc._cr_curve([(*p, 0) for p in strap], 14 if hq else 9)
    with mb.bound_to("chest"):
        sc._cr_band(ctx, [Vector((p[0] * out(p[1]), p[1] * out(p[1]), p[2])) * s for p in path], [0.026] * len(path), 0.009, "leather", hub=lambda p: Vector((0, 0, 1.2 * s)) if p.z > 1.33 * s else Vector((0, 0, p.z)), flat=True)
    cs._rebind(mb, start, lambda p: "hips" if p.z < 1.0 * s else None)
    if hq:
        sc._boot_cuffs(ctx, "leather", flare=1.16)


# ---- Closed, ankle-length clothes, shared by Nan Wick and Pryce -----------------------------------

def _between(table, x):
    """Straight-line lookup in a table of (x, value, ...) rows, sorted either way. Returns the values."""
    rows = sorted(table)
    x = min(max(x, rows[0][0]), rows[-1][0])
    i = next(i for i in range(len(rows) - 1) if x <= rows[i + 1][0])
    a, b = rows[i], rows[i + 1]
    return [p + (q - p) * (x - a[0]) / (b[0] - a[0]) for p, q in zip(a[1:], b[1:])]


def _hidden_legs(ctx, shed, slim=0.85, tuck=0.0):
    """For clothes that reach the ankles: drops the covered body, narrows the feet, and swings each leg in one piece from
    the hip. A bent knee would kick its heel through the cloth. tuck draws the tops of the sleeves in, under a shawl."""
    import character_styles as cs
    mb = ctx.mb
    cs._rook_shed(mb, shed, (ctx.hero.belt, "brass"))
    for i, bone in enumerate(mb.vert_bones):
        if tuck and bone.startswith("upper_arm") and mb.verts[i].z > 1.2 * ctx.s:
            mb.verts[i] = mb.verts[i].lerp(Vector(ctx.joints[bone][0]) - Vector((0, 0, 0.03 * ctx.s)), tuck)
        if bone.startswith("foot"):
            mid = ctx.joints[bone][0][0]
            mb.verts[i] = Vector((mid + (mb.verts[i].x - mid) * slim, mb.verts[i].y, mb.verts[i].z))
        if bone.startswith(("shin", "foot")):
            mb.vert_bones[i] = "thigh" + bone[4:]


def _gown(ctx, rows, lq_rows, outer, lining, fold=0.0, n=20, lq_n=12, wall=0.02, core=(0.07, 0.05, 0.62), covered=None):
    """A skirt or coat closed all the way round. rows are as in _STORM_COAT without the opening. The lining runs
    from the hem straight in to a small ring between the thighs, so it's one closed solid and never crosses the cloth
    in a stride. Rows marked "legs" follow the thighs, apart from the middle of the
    front and the back, which hang from the hips. outer is a swatch or fn(row, azimuth from -180 to 180), and
    a lining of None matches it. core is that small ring's (half-width, half-depth, height). covered is the (degrees
    each side of the front, top, bottom) of a panel that replaces the cloth under it, so the two can't cut into each other.
    Returns on(azimuth, height, lift), as _storm_coat does."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    rows = rows if hq else [rows[i] for i in lq_rows]
    n, pad = (n, 0.0) if hq else (lq_n, 0.01)
    turns = [360 * k / n for k in range(n)]

    def bone_at(bone, az):
        az = (az + 180) % 360 - 180
        if bone != "legs":
            return bone
        return "hips" if abs(az) < 1 or abs(az) > 179 else "thigh.L" if az > 0 else "thigh.R"

    def ring(row, cut=0.0, up=0.0):
        rx, front, back, z, _bone = row
        out = []
        for k, a in enumerate(turns):
            c, deep = math.cos(math.radians(a)), (fold if k % 2 else -fold) * min(1.5, max(0.0, (0.85 - z) / 0.35)) if hq else 0.0
            r = pad + deep - cut
            out.append(Vector(((rx + r) * math.sin(math.radians(a)), -((front if c > 0 else back) + r) * c, z + up)) * s)
        return out
    grid = [(row[3], row[4], ring(row)) for row in rows]
    core = [Vector((core[0] * math.sin(math.radians(a)), -core[1] * math.cos(math.radians(a)), core[2])) * s for a in turns]
    rings = [(bone, pts) for _z, bone, pts in grid] + [(rows[-1][4], ring(rows[-1], wall, 0.004)), ("hips", core)]
    first = len(mb.verts)

    def paint(i, j):
        if i >= len(rows) - 1:
            if lining:
                return lining
            i = len(rows) - 2
        return outer(i, (turns[j] + 180 / n + 180) % 360 - 180) if callable(outer) else outer
    cs._rook_solid(mb, rings, paint)
    mb.vert_bones[first:first + n * len(rings)] = [bone_at(bone, a) for bone, _pts in rings for a in turns]
    if covered:
        side, top, low = covered
        under = {first + i * n + k for i, row in enumerate(rows) if low <= row[3] <= top for k, a in enumerate(turns) if min(a, 360 - a) <= side}
        mb.faces = [f for f in mb.faces if not under.issuperset(f[0])]

    def row_at(z):
        return next((i for i in range(len(grid) - 1) if z >= grid[i + 1][0]), len(grid) - 2)

    def at(az, z):
        i, u = row_at(z), (az % 360) / 360 * n
        k = int(u) % n
        ends = [pts[k].lerp(pts[(k + 1) % n], u - int(u)) for _z, _b, pts in grid[i:i + 2]]
        return ends[0].lerp(ends[1], (grid[i][0] - z) / (grid[i][0] - grid[i + 1][0]))

    def on(az, z, lift=0.0):
        out = (at(az + 6, z) - at(az - 6, z)).cross(at(az, z + 0.02) - at(az, z - 0.02)).normalized()
        return at(az, z) + out * lift * s

    def bone(az, z):
        i = row_at(z)
        return bone_at(grid[i if abs(grid[i][0] - z) <= abs(grid[i + 1][0] - z) else i + 1][1], az)
    on.folds, on.rows, on.bone = lambda _z: [360 * k / n for k in range(-n, n + 1)], [g[0] for g in grid], bone
    return on


def _gown_panel(ctx, on, az, top, low, color, thick=0.012, hem=None):
    """Cloth lying on a _gown, such as an apron. It bends and swings with every fold underneath. hem is the (height,
    swatch) of a band along its bottom edge."""
    import character_styles as cs
    mb, (a0, a1) = ctx.mb, az
    cuts = [a0] + [a for a in on.folds(low) if a0 + 2 < a < a1 - 2] + [a1]
    zs = [top] + [z for z in on.rows if low + 0.02 < z < top - 0.02] + [low]
    if hem:
        zs = sorted(zs + [hem[0]], reverse=True)
    first = len(mb.verts)
    cs._rook_solid(mb, [("hips", [on(a, z, thick) for z in zs] + [on(a, z, -0.006) for z in reversed(zs)]) for a in cuts], (lambda _i, j: hem[1] if zs[min(j, 2 * len(zs) - 2 - j)] <= hem[0] else color) if hem else color)
    mb.vert_bones[first:] = [on.bone(a, z) for a in cuts for z in zs + zs[::-1]]


def _combed(ctx, line, steps, n, color, crown=(0, 0.5, 0.866), comb=0.0, coil=0.0, jag=0.0):
    """Hair or a scarf drawn back over the skull from a hairline to the crown. line is (degrees from the front, height)
    and steps are (how far towards the crown, lift off the skull). coil dimples it all over, for tight curls, and jag
    chops the front of the hairline into a fringe."""
    crown, rings = Vector(crown).normalized(), []
    for i, (t, lift) in enumerate(steps):
        ring = []
        for k in range(n):
            az = 360 * k / n
            z = _between(line, min(az, 360 - az))[0]
            if jag and k % 2 and min(az, 360 - az) < 60:
                z -= jag
            around = math.sqrt(1 - (z / 0.22) ** 2)
            d = Vector((math.sin(math.radians(az)) * around, -math.cos(math.radians(az)) * around, z / 0.22)).slerp(crown, t)
            out = lift + (comb if k % 2 else -comb) * (1 if t else 0)
            if coil and i:
                out += coil if (i + k) % 2 else -coil
            ring.append(_at(ctx, *(Vector((d.x * 0.2, d.y * 0.2, d.z * 0.22)) + d * out)))
        rings.append(ring)
    ctx.mb.loft(rings, color, caps=(True, False))
    # The crown is closed in its own colour: loft would give it the hairline's.
    last = len(ctx.mb.verts)
    ctx.mb.faces.append((tuple(range(last - n, last)), color(len(steps) - 2, 0) if callable(color) else color, False))


def _face_lines(ctx, runs, r, color):
    """Creases in the skin, the same on both sides, through head-relative (x, z) points."""
    for run in runs:
        for sign in (1, -1):
            ctx.mb.path([sc._on_skull(ctx, sign * x, z, 0.001) for x, z in run], [0.3 * r * ctx.s] + [r * ctx.s] * (len(run) - 2) + [0.3 * r * ctx.s], 3, color)


# ---- Nan Wick, Lamp-Keeper of Lantern Reach --------------------------------------------------------

SHAWL, SHAWL_STRIPE, SKIRT, BLOUSE, APRON = "hair_blond", "canvas", "velvet", "cloth_blue", "wood_light"

_NAN_SKIRT = [
    (0.196, 0.166, 0.166, 1.02, "spine"),
    (0.206, 0.172, 0.17, 0.92, "hips"),
    (0.25, 0.206, 0.212, 0.8, "hips"),
    (0.298, 0.246, 0.262, 0.57, "legs"),
    (0.328, 0.272, 0.292, 0.36, "legs"),
    (0.342, 0.286, 0.306, 0.215, "legs"),
    (0.35, 0.292, 0.314, 0.15, "legs"),
]
# The shawl: (height, half-width, front depth, back depth), then its neckline and hem as (degrees from the front, height).
_NAN_SHAWL = [
    (1.415, 0.15, 0.14, 0.15), (1.36, 0.218, 0.168, 0.205), (1.285, 0.31, 0.19, 0.238), (1.19, 0.366, 0.212, 0.262),
    (1.08, 0.392, 0.226, 0.272), (0.9, 0.38, 0.244, 0.286), (0.6, 0.34, 0.27, 0.312),
]
_NAN_NECK = [(0, 1.235), (8, 1.25), (32, 1.36), (55, 1.41), (180, 1.41)]
_NAN_HEM = [(0, 1.1), (20, 1.045), (45, 1.05), (75, 1.085), (100, 1.06), (130, 0.95), (155, 0.8), (180, 0.61)]


def _nan_head(ctx):
    """Sharp eyes and deep smile lines, white hair combed into a low bun, and a flat blue headscarf tied above it."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    with mb.bound_to("head"):
        if hq:
            _face_lines(ctx, (((0.139, 0.034), (0.153, 0.042), (0.166, 0.055)), ((0.14, 0.022), (0.156, 0.021), (0.17, 0.024)), ((0.137, 0.01), (0.151, 0.002), (0.163, -0.004))), 0.003, "skin_mid")
            # From the nose round the corners of the mouth, and pouches under the eyes.
            _face_lines(ctx, (((0.034, -0.036), (0.056, -0.062), (0.069, -0.092), (0.066, -0.122)), ((0.044, -0.012), (0.078, -0.019), (0.11, -0.009))), 0.0042, "skin_mid")
            mb.path([sc._on_skull(ctx, x, z) for x, z in ((-0.05, -0.095), (-0.022, -0.106), (0.022, -0.106), (0.05, -0.095))], [0.004 * s, 0.0065 * s, 0.0065 * s, 0.004 * s], 4, "wood_red")
            mb.path([sc._on_skull(ctx, x, z, 0.002) for x, z in ((-0.026, -0.12), (0, -0.123), (0.026, -0.12))], [0.003 * s, 0.006 * s, 0.003 * s], 4, "skin_mid")
        else:
            mb.box(tuple(_at(ctx, 0, -0.173, -0.105)), (0.07 * s, 0.02 * s, 0.013 * s), "wood_red")
            sc._crew_brows(ctx, (0.088, 0.096, 0.086), (0.088, 0.096, 0.086), 0.01, "hair_gray", iris="liftstone_dark")
            sc._crew_nose(ctx)
        line = [(0, 0.122), (25, 0.112), (50, 0.074), (75, 0.03), (95, 0.0), (120, -0.075), (145, -0.12), (180, -0.14)]
        _combed(ctx, line, ((0, -0.008), (0.06, 0.026), (0.22, 0.036), (0.4, 0.036)) if hq else ((0, -0.008), (0.1, 0.034), (0.2, 0.03)), 20 if hq else 10, hair, crown=(0, 0.75, 0.66), comb=0.005 if hq else 0.0)
        # The bun, coiled small and tight at the nape.
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.2, -0.062)) @ Matrix.Rotation(math.radians(-104), 4, "X") @ Matrix.Scale(s, 4)):
            if hq:
                mb.lathe([(0.05, 0), (0.086, 0.022), (0.084, 0.044), (0.066, 0.05), (0.062, 0.068), (0.036, 0.074), (0.026, 0.09), (0.006, 0.094)], 8, lambda i, _j: "hair_gray" if i in (2, 4) else hair, smooth=False)
            else:
                mb.lathe([(0.07, 0), (0.086, 0.036), (0.034, 0.088)], 6, hair, smooth=False)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # The headscarf: flat over the crown, its back edge sitting on the bun.
        edge = [(0, 0.158), (25, 0.15), (50, 0.12), (75, 0.084), (95, 0.062), (120, 0.03), (150, 0.012), (180, 0.012)]
        steps = ((0, 0.032), (0.012, 0.047), (0.1, 0.052), (0.45, 0.05), (0.85, 0.044)) if hq else ((0, 0.03), (0.05, 0.056), (0.7, 0.05))
        _combed(ctx, edge, steps, 18 if hq else 10, lambda i, _j: SHAWL_STRIPE if hq and i < 2 else BLOUSE, crown=(0, 0.35, 0.94))
        mb.sphere(_at(ctx, 0, 0.256, 0.026), (0.034 * s, 0.026 * s, 0.026 * s), 6 if hq else 4, 3 if hq else 2, BLOUSE, smooth=False)
        for sign in (1, -1):
            run = [(sign * 0.01, 0.256, 0.024, 0.014), (sign * 0.07, 0.274, -0.004, 0.026), (sign * 0.125, 0.268, -0.062, 0.03), (sign * 0.15, 0.262, -0.12, 0.006)]
            path = sc._cr_curve(run, 5 if hq else 3)
            sc._cr_band(ctx, [_at(ctx, *p[:3]) for p in path], [p[3] for p in path], 0.008, BLOUSE, flat=True)


def _nan_shawl(ctx):
    """A big triangle of knitting: over the shoulders and arms, knotted at the breastbone, down to a point behind. The
    sides lift with her arms; the point hangs from her waist, so it stays down when she leans."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = (5, 20, 36, 52, 68, 84, 100, 116, 132, 148, 164) if hq else (6, 40, 72, 104, 142)
    turns = list(half) + [180] + [360 - a for a in reversed(half)]
    pad = 0.0 if hq else 0.012

    def point(az, z, lift):
        rx, front, back = _between(_NAN_SHAWL, z)
        c = math.cos(math.radians(az))
        return Vector(((rx + lift) * math.sin(math.radians(az)), -((front if c > 0 else back) + lift) * c, z)) * s

    def bone(az, z):
        az = (az + 180) % 360 - 180
        if 58 < abs(az) < 128 and z < 1.24:
            return "upper_arm.L" if az > 0 else "upper_arm.R"
        return "hips" if z < 0.92 else "spine" if z < 1.05 else "chest"
    rings, bones, hems = [], [], []
    for k, az in enumerate(turns):
        off = min(az, 360 - az)
        top, low = _between(_NAN_NECK, off)[0], _between(_NAN_HEM, off)[0]
        yoke = min(1.2, top - 0.02)
        if hq:
            zs = [top, top + (yoke - top) * 0.32, top + (yoke - top) * 0.66, yoke, low + 0.066, low + 0.036, low]
        else:
            zs = [top, top + (yoke - top) * 0.5, yoke, low + 0.05, low]
        rib = pad + ((0.006 if k % 2 else -0.004) if hq else 0.0)
        rings.append(("chest", [point(az, z, rib) for z in zs] + [point(az, z, rib - 0.02) for z in reversed(zs)]))
        bones += [bone(az, z) for z in zs + zs[::-1]]
        hems.append((az, low, rib))
    m = len(rings[0][1]) // 2
    first = len(mb.verts)
    cs._rook_solid(mb, rings, lambda _i, j: SHAWL_STRIPE if j == (m - 3 if hq else m - 2) else SHAWL)
    mb.vert_bones[first:] = bones
    if hq:
        for az, low, rib in hems[2:-2]:  # The fringe.
            with mb.bound_to(bone(az, low)):
                mb.tube(point(az, low + 0.012, rib - 0.01), point(az, low - 0.042, rib - 0.004), 0.013 * s, 0.006 * s, sides=3, color=SHAWL_STRIPE)
    # The knot, and its two short ends.
    with mb.bound_to("chest"):
        knot = Vector((0, -0.24 - pad, 1.115)) * s
        mb.sphere(knot, (0.04 * s, 0.03 * s, 0.034 * s), 7 if hq else 4, 4 if hq else 2, SHAWL, smooth=False)
        for sign, drop in ((1, 0.115), (-1, 0.095)):
            run = sc._cr_curve([(sign * 0.01, -0.246 - pad, 1.11, 0.018), (sign * 0.036, -0.256 - pad, 1.05, 0.03), (sign * 0.05, -0.254 - pad, 1.11 - drop, 0.036)], 4 if hq else 3)
            sc._cr_band(ctx, [Vector(p[:3]) * s for p in run], [p[3] for p in run], 0.009, SHAWL, hub=Vector((0, 0, 1.05)) * s, flat=True)


def _nan_lamp_gear(ctx, on):
    """What a lamp-keeper carries: a ring of big brass keys, a wick-trimmer and two spare lamp chimneys."""
    mb, hq = ctx.mb, ctx.hq
    with mb.bound_to("thigh.R"):
        place = _coat_frame(ctx, on, -33, 0.89, 0.034)
        sc._syndicate_hoop(ctx, place @ Matrix.Translation((0, -0.04, 0)), 0.05, 0.009 if hq else 0.013, "brass", n=9 if hq else 6, sweep=350 if hq else 355)
        with mb.xf(place):
            for turn, long in ((-24, 0.14), (2, 0.165), (27, 0.145)) if hq else ((-20, 0.15), (18, 0.16)):
                with mb.xf(Matrix.Translation((0, -0.05, 0.004)) @ Matrix.Rotation(math.radians(turn), 4, "Z")):
                    if hq:
                        mb.lathe([(0.012, -0.007), (0.026, -0.005), (0.026, 0.005), (0.012, 0.007)], 8, "gold", smooth=False) if turn == 2 else mb.box((0, -0.036, 0), (0.046, 0.04, 0.012), "gold")
                    mb.tube((0, -0.03, 0), (0, -0.03 - long, 0), 0.0095 if hq else 0.013, sides=4 if hq else 3, color="brass")
                    mb.box((0.02, -0.02 - long, 0), (0.038, 0.034, 0.013), "gold" if hq else "brass")
    with mb.bound_to("hips"), mb.xf(_coat_frame(ctx, on, -2, 0.895, 0.03)):
        # The trimmer: scissors with a little tray to catch the burnt wick.
        for sign in (1, -1):
            mb.tube((sign * 0.024, -0.028, 0), (sign * -0.01, -0.16, 0.0), 0.008 if hq else 0.011, 0.004, sides=4 if hq else 3, color="iron_light")
        if hq:
            mb.box((0.0, -0.125, 0.008), (0.034, 0.042, 0.02), "iron")
            mb.sphere((0.004, -0.09, 0.008), 0.009, 5, 3, "brass", smooth=False)
    if hq:
        for sign in (1, -1):
            with mb.bound_to("hips"):
                sc._syndicate_hoop(ctx, _coat_frame(ctx, on, -2, 0.895, 0.03) @ Matrix.Translation((sign * 0.027, -0.012, 0)), 0.02, 0.006, "iron_light", n=8, sweep=360)
    with mb.bound_to("hips"):
        for az in (27, 50):
            with mb.xf(_coat_frame(ctx, on, az, 0.915, 0.064) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.box((0, -0.016, 0.02), (0.018, 0.02, 0.07), "leather_dark")
                if hq:
                    mb.lathe([(0.018, 0.034), (0.034, 0.04), (0.034, 0.058), (0.026, 0.064)], 8, "brass", smooth=False)
                    mb.lathe([(0.026, 0.06), (0.043, 0.085), (0.049, 0.108), (0.043, 0.132), (0.026, 0.164), (0.028, 0.23)], 8, "cloud_shade")
                    mb.lathe([(0.021, 0.226), (0.021, 0.233)], 8, "storm", smooth=False)
                else:
                    mb.tube((0, 0, 0.03), (0, 0, 0.062), 0.036, sides=5, color="brass")
                    mb.lathe([(0.03, 0.06), (0.052, 0.11), (0.026, 0.165), (0.028, 0.23)], 5, "cloud_shade", smooth=False)


def nan_wick(ctx):
    """Nan Wick, about 70, who counts the rafts at Lantern Reach every night: small and quick, in a big ochre shawl
    pointed at the back, a flat blue headscarf over a white bun, a long plum skirt, and an apron hung with lamp gear."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _hidden_legs(ctx, ("hips", "thigh.L", "thigh.R"), 0.92, tuck=0.45)
    _lq_jaw(ctx, 0.125)
    _nan_head(ctx)
    _stoop(ctx, 0.03, 0.02)

    # The blouse's soft collar, close under her jaw.
    n = 12 if hq else 6
    rings = []
    for r, z in ((0.13, 1.25), (0.158, 1.325), (0.15, 1.375), (0.12, 1.385)) if hq else ((0.14, 1.25), (0.17, 1.33), (0.17, 1.388), (0.12, 1.396)):
        rings.append(("chest", [Vector((r * math.cos(a), r * math.sin(a) - 0.024, z)) * s for a in (2 * math.pi * (k + 0.5) / n for k in range(n))]))
    cs._rook_solid(mb, rings, "canvas")

    # The apron takes the place of the skirt's own front, on the same columns and rows, so a stride can't cut one through
    # the other.
    side = 67.5 if hq else 60
    on = _gown(ctx, _NAN_SKIRT, range(7), lambda i, _az: BLOUSE if i == 5 else SKIRT, SKIRT, fold=0.013, n=16, covered=(side, 0.93, 0.33))
    _gown_panel(ctx, on, (-side, side), 0.93, 0.335, APRON, 0.016 if hq else 0.018, hem=(0.4, "leather") if hq else None)
    pad = 0.0 if hq else 0.008
    sc._crew_belt(ctx, 0.226 + pad, 0.19 + pad, 0.188 + pad, 0.89, 0.985, "leather_dark")
    with mb.bound_to("hips"):
        sc._cr_buckle(ctx, Vector((0, -0.196 - 2.4 * pad, 0.938)) * s, 0, 0.09, 0.085, "brass")
    _nan_lamp_gear(ctx, on)
    _nan_shawl(ctx)

    for arm in ("L", "R"):  # Sleeves pushed up, ready for work.
        sc._crew_cuff(ctx, f"lower_arm.{arm}", [(0.05, 0.03), (0.076, 0.036), (0.074, 0.062), (0.079, 0.07), (0.076, 0.098), (0.05, 0.102)], "canvas", lq=(0.03, 0.1, 0.078, 0.074))


# ---- Pryce, Surveyor-General, Imperial Office of Winds ---------------------------------------------

PEARL, PEARL_FRONT, GLOVE = "hair_gray", "cloud_shade", "cloud"

_PRYCE_COAT = [
    (0.115, 0.108, 0.115, 1.385, "chest"),
    (0.182, 0.134, 0.142, 1.35, "chest"),
    (0.246, 0.152, 0.156, 1.285, "chest"),
    (0.232, 0.162, 0.154, 1.18, "chest"),
    (0.196, 0.146, 0.138, 1.04, "spine"),
    (0.188, 0.142, 0.138, 0.95, "hips"),
    (0.212, 0.166, 0.174, 0.83, "hips"),
    (0.24, 0.196, 0.214, 0.6, "legs"),
    (0.264, 0.222, 0.246, 0.33, "legs"),
    (0.286, 0.246, 0.274, 0.075, "legs"),
]


def _pryce_head(ctx):
    """Iron-grey hair drawn into a tight flat roll, heavy tired lids, and gold half-moon spectacles low on her nose."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    with sc._head_stretch(ctx), mb.bound_to("head"):
        if hq:
            for sign in (1, -1):
                # The lid comes halfway down the eye, with the lashes along its edge.
                mb.sphere(_at(ctx, sign * 0.078, -0.172, 0.054), (0.05 * s, 0.027 * s, 0.018 * s), 8, 4, "skin_mid")
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.034, -0.192, 0.035), (0.078, -0.198, 0.038), (0.124, -0.176, 0.031))], [0.003 * s, 0.005 * s, 0.003 * s], 4, "eye_dark")
            _face_lines(ctx, (((0.04, 0.0), (0.078, -0.01), (0.114, -0.001)), ((0.036, -0.05), (0.057, -0.08), (0.062, -0.116))), 0.0036, "skin_mid")
            mb.path([sc._on_skull(ctx, x, z) for x, z in ((-0.04, -0.107), (-0.014, -0.103), (0.014, -0.103), (0.04, -0.107))], [0.003 * s, 0.006 * s, 0.006 * s, 0.003 * s], 4, "wood_red")
        else:
            sc._crew_brows(ctx, (0.1, 0.098, 0.082), (0.1, 0.098, 0.082), 0.009, hair, iris="steel")
            for sign in (1, -1):
                mb.box(tuple(_at(ctx, sign * 0.077, -0.184, 0.052)), (0.076 * s, 0.046 * s, 0.022 * s), "skin_mid")
            mb.box(tuple(_at(ctx, 0, -0.165, -0.107)), (0.056 * s, 0.02 * s, 0.011 * s), "wood_red")
            sc._crew_nose(ctx)
        # The spectacles: flat along the top, round below.
        front, top, r = -0.212, -0.014, 0.046
        m = 6 if hq else 3
        for sign in (1, -1):
            rim = [_at(ctx, sign * (0.078 + r * math.cos(math.pi * k / m)), front + 0.012 * (1 - math.cos(math.pi * k / m)) * 0.5, top - 0.034 * math.sin(math.pi * k / m)) for k in range(m + 1)]
            if hq:
                mb.plate(rim, 0.004 * s, "cloud_shade")
                mb.path(rim + [rim[0]], [0.0048 * s] * (m + 2), 4, "gold")
                mb.path([_at(ctx, sign * 0.122, front + 0.002, top), _at(ctx, sign * 0.196, -0.09, 0.006), _at(ctx, sign * 0.206, 0.0, 0.02)], [0.0045 * s] * 3, 3, "gold")
            else:
                mb.plate(rim, 0.014 * s, "gold")
                mid = _at(ctx, sign * 0.078, front, top - 0.013)
                mb.plate([mid + (q - mid) * 0.62 + Vector((0, -0.008, 0)) * s for q in rim], 0.01 * s, "cloud_shade")
        mb.path([_at(ctx, -0.034, front, top), _at(ctx, 0, -0.234 if hq else -0.222, top + 0.007), _at(ctx, 0.034, front, top)], [0.0048 * s if hq else 0.007 * s] * 3, 4 if hq else 3, "gold")
        # Her hair, combed straight back off a high hairline, paler at the temples.
        line = [(0, 0.146), (28, 0.138), (50, 0.104), (75, 0.052), (95, 0.018), (115, -0.05), (140, -0.105), (180, -0.13)]
        n = 24 if hq else 12
        pale = (3, 4, n - 5, n - 4) if hq else (1, n - 2)
        _combed(ctx, line, ((0, -0.008), (0.06, 0.018), (0.25, 0.028), (0.55, 0.031), (0.88, 0.03)) if hq else ((0, -0.008), (0.08, 0.028), (0.5, 0.036), (0.9, 0.032)), n, lambda _i, j: "hair_gray" if j in pale else hair, crown=(0, 0.93, 0.36), comb=0.004 if hq else 0.0)
        # One flat roll round the back, pinned from ear to ear.
        steps = 13 if hq else 7
        run, thick = [], []
        for k in range(steps):
            u = 2 * k / (steps - 1) - 1
            a = math.radians(84 * u)
            fat = 0.024 + 0.04 * math.sqrt(max(0.0, 1 - u * u))
            run.append(_at(ctx, 0.212 * math.sin(a), 0.02 + 0.2 * math.cos(a), -0.092 + 0.05 * u * u))
            thick.append(fat * s)
        mb.path(run, thick, 7 if hq else 5, lambda i, j: "hair_gray" if i in (0, steps - 2) or (hq and j == 3) else hair)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            if hq:  # Small gold ear-studs.
                mb.sphere(_at(ctx, sign * 0.222, -0.008, -0.05), 0.011 * s, 5, 3, "gold", smooth=False)


def _wind_rose(ctx, place, r):
    """The badge of the Office of Winds: a compass star with each point half in light. A closed solid."""
    mb, hq = ctx.mb, ctx.hq
    star = [r, 0.3 * r, 0.62 * r, 0.3 * r] * 4 if hq else [r, 0.42 * r] * 4
    n = len(star)
    with mb.xf(place):
        def ring(k, z):
            return [(q * k * math.sin(2 * math.pi * j / n), q * k * math.cos(2 * math.pi * j / n), z) for j, q in enumerate(star)]
        mb.loft([ring(1.0, -0.006), ring(1.0, 0.003), ring(0.12, 0.02)], lambda _i, j: "gold_dark" if j % 2 else "gold")


def pryce_surveyor(ctx):
    """Surveyor-General Pryce, about 60: tall, narrow and very tired, in a pearl-grey coat buttoned from a stiff collar
    to the floor, a thin gold sash of office, spotless white gloves, and a dark-red folder under her left arm."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _hidden_legs(ctx, ("hips", "spine", "thigh.L", "thigh.R"), 0.82)
    _pryce_head(ctx)

    face = 19 if hq else 31  # The front panel is one fold wide each side of the buttons.
    on = _gown(ctx, _PRYCE_COAT, (0, 1, 2, 3, 4, 5, 6, 7, 9), lambda _i, az: PEARL_FRONT if abs(az) < face else PEARL, None, fold=0.005)
    # The collar: stiff, closed and gold along the edge, a little lower under the chin.
    n = 16 if hq else 8
    rings = []
    for r, z, dip in ((0.128, 1.34, 0.0), (0.156, 1.375, 0.006), (0.17, 1.418, 0.016), (0.173, 1.432, 0.018), (0.152, 1.43, 0.018), (0.13, 1.385, 0.01)) if hq else ((0.13, 1.34, 0.0), (0.172, 1.41, 0.012), (0.177, 1.434, 0.014), (0.13, 1.40, 0.01)):
        rings.append(("chest", [Vector((r * math.sin(a), -r * math.cos(a) * 0.96, z - dip * math.cos(a))) * s for a in (2 * math.pi * k / n for k in range(n))]))
    edge = 2 if hq else 1
    cs._rook_solid(mb, rings, lambda i, j: "gold" if i == edge else PEARL_FRONT if i < edge and j in (0, n - 1) else PEARL if i < edge else "storm")

    # Buttons, all the way down.
    for z in [1.3 - 0.068 * k for k in range(13)] if hq else [1.24 - 0.15 * k for k in range(6)]:
        with mb.bound_to("chest" if z > 1.11 else "spine" if z > 0.995 else "hips"):
            if hq:
                mb.sphere(on(0, z, 0.003), (0.0135 * s, 0.01 * s, 0.0135 * s), 6, 3, "gold", smooth=False)
            else:
                mb.box(tuple(on(0, z, 0.004)), (0.026 * s, 0.022 * s, 0.026 * s), "gold")

    # The sash of office: over her right shoulder and down to the folder at her left hip.
    run = [(-88, 1.334), (-62, 1.308), (-40, 1.268), (-19, 1.2), (0, 1.135), (20, 1.075), (42, 1.02), (68, 0.975), (100, 0.965), (128, 1.0), (152, 1.055), (180, 1.13), (205, 1.21), (228, 1.28), (250, 1.318), (272, 1.334)]
    path = sc._cr_curve(run, 34 if hq else 18)
    first = len(mb.verts)
    lift = 0.009 if hq else 0.016
    sc._cr_band(ctx, [on(p[0], p[1], lift) for p in path], [0.017 if hq else 0.02] * len(path), 0.006, "gold", hub=lambda p: Vector((0, 0, 1.2 * s)) if p.z > 1.31 * s else Vector((0, 0, p.z)), flat=True)
    cs._rebind(mb, first, lambda p: "chest" if p.z > 1.11 * s else "spine" if p.z > 0.99 * s else "hips")
    with mb.bound_to("chest"):
        _wind_rose(ctx, _coat_frame(ctx, on, 33, 1.235, 0.012), 0.056 if hq else 0.062)

    # The folder, hung on the sash and lying along her side.
    with mb.bound_to("hips"), mb.xf(_coat_frame(ctx, on, 56, 0.9, 0.04) @ Matrix.Rotation(math.radians(-5), 4, "Z")):
        w, h = 0.29, 0.225
        mb.box((0, 0, 0.0), (w, h, 0.028), "velvet")
        if hq:
            mb.box((0, -0.004, 0.0), (w * 0.95, h * 1.02, 0.016), "parchment")
            mb.plate([(-w / 2, h / 2, 0.017), (-w * 0.36, -0.012, 0.017), (w * 0.36, -0.012, 0.017), (w / 2, h / 2, 0.017)], 0.01, "velvet")
            for x in (1, -1):
                mb.box((x * (w / 2 - 0.014), -h / 2 + 0.014, 0.0), (0.034, 0.034, 0.036), "gold")
        mb.box((0, -0.012, 0.021), (0.05, 0.05, 0.022), "gold")
        if hq:
            mb.box((0, -0.012, 0.031), (0.022, 0.022, 0.014), "gold_dark")

    sc._crew_shoulders(ctx, 0.07, PEARL)
    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        # A narrow dark cuff, so the white starts cleanly against the grey.
        sc._crew_cuff(ctx, bone, [(0.044, 0.062), (0.063, 0.066), (0.063, 0.09), (0.044, 0.094)], "storm", lq=(0.06, 0.096, 0.062, 0.062))
        sc._crew_cuff(ctx, bone, [(0.045, 0.088), (0.073, 0.092), (0.07, 0.112), (0.056, 0.165), (0.05, 0.225), (0.054, 0.25), (0.04, 0.254)], GLOVE, lq=(0.092, 0.25, 0.076, 0.058))


# ---- Work clothes, shared by Juno Tack, Farmer Sill and Tilly ----------------------------------------

def _repaint(ctx, bones, color):
    """Recolours the body drawn so far on these bones, such as the shins of anyone whose boots stop at the ankle."""
    mb = ctx.mb
    mb.faces = [(ids, color if mb.vert_bones[ids[0]] in bones else swatch, smooth) for ids, swatch, smooth in mb.faces]


def _work_boots(ctx, color, sole, top, r, tread=0.045, ragged=0.0, grow=(1.0, 1.0)):
    """Boots that stop below the knee, over trousers. top is how far down the shin they start and r how wide they are
    there. The sole is a thick welt, or caked mud when ragged. grow makes the feet longer and taller. Call it first."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _repaint(ctx, ("shin.L", "shin.R"), ctx.hero.legs)
    for i, bone in enumerate(mb.vert_bones):
        if bone.startswith("foot"):
            v, mid = mb.verts[i], ctx.joints[bone][0][0]
            mb.verts[i] = Vector((mid + (v.x - mid) * grow[0], (v.y - 0.03 * s) * grow[0] + 0.03 * s, v.z * grow[1]))
    n = 10 if hq else 4
    fit = 1.0 if hq else 1.12
    for side in ("L", "R"):
        rows = [(r * 0.8, top + 0.004), (r * 1.1, top), (r * 1.12, top + 0.028), (r * 0.98, top + 0.034), (r * 0.94, 0.27), (r * 0.98, 0.33)]
        sc._crew_cuff(ctx, f"shin.{side}", rows, color, lq=(top, 0.33, r * 1.14, r * 1.06))
        x = ctx.joints[f"foot.{side}"][0][0] / s
        rings = []
        for wide, long, z in ((0.099, 0.16, 0.0), (0.102, 0.163, tread), (0.086, 0.146, tread + 0.012)):
            ring = []
            for k in range(n):
                a = 2 * math.pi * (k + 0.5) / n
                up = ragged * (1, -0.5, 0.45, -0.9, 0.2)[k % 5] if z and hq else 0.0
                y = -0.04 + long * fit * math.sin(a)
                ring.append(Vector((x + wide * fit * grow[0] * math.cos(a), (y - 0.03) * grow[0] + 0.03, max(0.0, z + up))) * s)
            rings.append((f"foot.{side}", ring))
        cs._rook_solid(mb, rings, sole)


def _limb_patch(ctx, bone, start, end, r, color, turn=46, skew=0.0):
    """A patch sewn on the front of a sleeve or a trouser leg. start and end are distances along the bone."""
    import character_styles as cs
    head, tail = (Vector(p) for p in ctx.joints[bone])
    way, s = (tail - head).normalized(), ctx.s
    n = 5 if ctx.hq else 2
    fit = r + 0.007 if ctx.hq else r * 0.707 / math.cos(math.radians(turn)) + 0.014
    rings = []
    for k in range(n):
        u = 2 * k / (n - 1) - 1
        a = math.radians(turn * u)
        out = Vector((math.sin(a), -math.cos(a), 0))
        rings.append((bone, [head + (way * (d + skew * u) + out * (fit - cut)) * s for d, cut in ((start, 0), (end, 0), (end, 0.024), (start, 0.024))]))
    cs._rook_solid(ctx.mb, rings, color)


def _lq_jaw(ctx, r=0.13):
    """LQ's head narrows so fast below the mouth that its jaw faces the ground and goes dark, like a beard. This fills
    the jaw out, so it faces forward, and a high collar hides what's left underneath. Call it before drawing the face."""
    mb, s = ctx.mb, ctx.s
    if ctx.hq:
        return
    x, y, z = ctx.hero.head_shape or (1.0, 1.0, 1.0)
    for i, bone in enumerate(mb.vert_bones):
        d = (mb.verts[i] - ctx.centre) / s
        if bone == "head" and d.z < -0.15:
            grow = r / math.hypot(d.x / x, d.y / y)
            mb.verts[i] = _at(ctx, d.x * grow, d.y * grow, d.z + 0.012 * z)


def _soft_collar(ctx, color, rows=((0.13, 1.25), (0.158, 1.325), (0.15, 1.375), (0.12, 1.385)), lq_rows=((0.14, 1.25), (0.17, 1.335), (0.164, 1.392), (0.12, 1.4))):
    """Cloth close under the jaw, so no bare throat goes dark there."""
    import character_styles as cs
    n = 12 if ctx.hq else 6
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    cs._rook_solid(ctx.mb, [("chest", [Vector((r * math.cos(a), r * math.sin(a) - 0.024, z)) * ctx.s for a in turns]) for r, z in (rows if ctx.hq else lq_rows)], color)


def _lips(ctx, line, r, color):
    """A mouth through head-relative (x, z) points, thickest in the middle. LQ gets one bar."""
    mb, s = ctx.mb, ctx.s
    if ctx.hq:
        mid = (len(line) - 1) / 2
        mb.path([sc._on_skull(ctx, x, z) for x, z in line], [r * s * (1 - 0.6 * abs(i / mid - 1)) for i in range(len(line))], 4, color)
    else:
        x, z = line[len(line) // 2]
        for end in (line[0], line[-1]):
            mb.tube(_at(ctx, x, -0.179, z), _at(ctx, end[0] * 0.8, -0.156, end[1]), 0.0095 * s, 0.006 * s, sides=3, color=color)


def _lq_eyes(ctx, brows, wide=0.07, tall=0.056):
    """LQ's eyes with their whites, a nose and fine brows. brows are (inner, outer) heights for her left and right."""
    mb, s = ctx.mb, ctx.s
    if ctx.hq:
        return
    for sign, (a, b) in zip((1, -1), brows):
        mb.tube(_at(ctx, sign * 0.034, -0.19, a), _at(ctx, sign * 0.126, -0.165, b), 0.0115 * s, sides=3, color=ctx.hero.hair)
        mb.box(tuple(_at(ctx, sign * 0.077, -0.181, 0.029)), (wide * s, 0.038 * s, tall * s), "eye_white")
        mb.box(tuple(_at(ctx, sign * 0.071, -0.19, 0.029)), (0.6 * wide * s, 0.03 * s, 0.86 * tall * s), "leather")
        mb.box(tuple(_at(ctx, sign * 0.071, -0.196, 0.029)), (0.28 * wide * s, 0.028 * s, 0.5 * tall * s), "eye_dark")
    sc._crew_nose(ctx)


# ---- Juno Tack, rigger of the Freedom Runner ---------------------------------------------------------

VEST, TROUSERS, WEBBING, LINE = "wood_light", "faction_c", "liftstone_dark", "canvas"

_JUNO_VEST = [
    (0.115, 0.1, 0.11, 1.395, "chest"),
    (0.205, 0.135, 0.145, 1.352, "chest"),
    (0.284, 0.166, 0.176, 1.285, "chest"),
    (0.29, 0.182, 0.174, 1.2, "chest"),
    (0.25, 0.168, 0.162, 1.085, "chest"),
    (0.23, 0.158, 0.158, 0.985, "spine"),
    (0.234, 0.166, 0.168, 0.9, "hips"),
    (0.252, 0.182, 0.186, 0.815, "hips"),
]


def _torso_bone(ctx):
    """For anything lying on a vest or a smock: the bone at each height, as the cloth itself has it."""
    return lambda p: "chest" if p.z > 1.05 * ctx.s else "spine" if p.z > 0.945 * ctx.s else "hips"


def _juno_head(ctx):
    """Cropped, tightly curled hair behind a thin rolled bandana, a level look and a mouth that's nearly smiling."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        _lips(ctx, ((-0.05, -0.104), (-0.026, -0.107), (0.0, -0.108), (0.027, -0.103), (0.056, -0.09)), 0.0085, "wood_red")
        if hq:
            mb.path([sc._on_skull(ctx, x, z) for x, z in ((0.064, -0.078), (0.071, -0.089), (0.069, -0.101))], [0.001 * s, 0.003 * s, 0.001 * s], 3, "leather_dark")
        else:
            _lq_eyes(ctx, ((0.094, 0.096), (0.082, 0.085)))
        line = [(0, 0.13), (28, 0.122), (50, 0.095), (62, 0.05), (74, -0.004), (90, -0.022), (106, -0.004), (124, -0.075), (150, -0.115), (180, -0.122)]
        steps = ((0, -0.008), (0.03, 0.012), (0.14, 0.023), (0.27, 0.033), (0.42, 0.041), (0.58, 0.046), (0.74, 0.046), (0.88, 0.043)) if hq else ((0, -0.008), (0.06, 0.03), (0.4, 0.046), (0.75, 0.044))
        _combed(ctx, line, steps, 18 if hq else 10, ctx.hero.hair, crown=(0, 0.2, 0.98), coil=0.008 if hq else 0.0)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign, "leather")
            if hq:
                mb.sphere(_at(ctx, sign * 0.219, -0.004, -0.058), 0.011 * s, 5, 2, "brass", smooth=False)
        # The bandana: rolled as thin as a pencil, knotted behind.
        n, points = 14 if hq else 8, []
        for k in range(n + 1):
            az = 180 + 360 * k / n
            off = abs(180 - az % 360)
            points.append(sc._cr_skull(ctx, az, 0.052 + 0.09 * (off / 180), 0.034 + 0.008 * (1 - off / 180)))
        mb.path(points, [(0.0165 if k % 2 or not hq else 0.0125) * s for k in range(n + 1)], 4 if hq else 3, WEBBING)
        knot = sc._cr_skull(ctx, 180, 0.052, 0.052)
        mb.sphere(knot, (0.026 * s, 0.02 * s, 0.022 * s), 6 if hq else 4, 3 if hq else 2, WEBBING, smooth=False)
        for sign, drop in ((1, 0.1), (-1, 0.075)):
            run = [knot, knot + Vector((sign * 0.03, 0.016, -drop * 0.5)) * s, knot + Vector((sign * 0.05, 0.004, -drop)) * s]
            sc._cr_band(ctx, run, [0.009, 0.016, 0.013], 0.006, WEBBING, flat=True)


def _juno_harness(ctx, on):
    """The climbing harness: webbing over both shoulders to a big iron ring at the front, crossed behind, with a loop
    round each thigh."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    lift = 0.013 if hq else 0.02
    first = len(mb.verts)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            run = [(3, 1.03), (13, 1.12), (28, 1.21), (44, 1.29), (68, 1.342), (92, 1.352), (118, 1.338), (142, 1.28), (160, 1.19), (174, 1.1), (184, 1.02), (200, 0.93)]
            run = sc._cr_curve(run, 12) if hq else [run[i] for i in (0, 2, 4, 6, 7, 9, 11)]
            sc._cr_band(ctx, [on(sign * az, z, lift + (0.004 if sign > 0 else 0.0)) for az, z in run], [0.027 if hq else 0.032] * len(run), 0.009, WEBBING, hub=Vector((0, 0, 1.12)) * s, flat=True)
            # A second, lower strap runs from the ring to the belt.
            run = [(sign * 3, 1.02), (sign * 12, 0.965), (sign * 24, 0.9)]
            sc._cr_band(ctx, [on(az, z, lift) for az, z in run], [0.024] * 3, 0.009, WEBBING, hub="axis", flat=True)
    cs._rebind(mb, first, _torso_bone(ctx))
    with mb.bound_to("spine"), mb.xf(_coat_frame(ctx, on, 0, 1.012, 0.058) @ Matrix.Diagonal((1.0, 1.25, 1.0, 1.0))):
        sc._syndicate_hoop(ctx, Matrix.Identity(4), 0.064, 0.016 if hq else 0.02, "iron_light", n=14 if hq else 8, sweep=360, m=4 if hq else 3)
        if hq:  # The gate of the carabiner, with its screw collar.
            mb.tube((0.064, -0.026, 0.0), (0.064, 0.026, 0.0), 0.023, sides=6, color="brass")
    if hq:
        with mb.bound_to("chest"), mb.xf(_coat_frame(ctx, on, 180, 1.11, 0.026)):
            mb.lathe([(0.038, -0.004), (0.036, 0.012)], 8, "iron_light", smooth=False)
    r = 0.1 * ctx.g * ctx.hero.leg_bulk
    for sign, side in ((1, "L"), (-1, "R")):
        sc._crew_cuff(ctx, f"thigh.{side}", [(r * 0.8, 0.11), (r + 0.011, 0.114), (r + 0.017, 0.138), (r + 0.015, 0.158), (r + 0.007, 0.182), (r * 0.8, 0.186)], lambda i, _j: LINE if i == 2 else WEBBING, lq=(0.115, 0.178, r * 1.12, r * 1.08))
        first = len(mb.verts)
        with mb.bound_to(f"thigh.{side}"):  # The riser from the belt.
            x = ctx.joints[f"thigh.{side}"][0][0]
            run = [on(sign * 27, 0.91, lift + 0.004), on(sign * 31, 0.812, lift + 0.004), Vector((x + sign * 0.022 * s, -(r + 0.014) * s, 0.655 * s))]
            sc._cr_band(ctx, run, [0.021] * 3, 0.008, WEBBING, hub="axis", flat=True)
        cs._rebind(mb, first, lambda p: "hips" if p.z > 0.78 * s else None)


def _juno_rope(ctx, on):
    """Her line, coiled and slung from the left shoulder to the right hip: three thick turns, whipped with dark cord."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n, sides = (17, 4) if hq else (9, 4)

    def turn(shift, lift):
        """A flat loop round her body, sloping up to the left shoulder."""
        points = []
        for k in range(n):
            az, low, high = 360 * (k + 0.3) / n, 0.83, 1.39
            for _ in range(18):
                z = (low + high) / 2
                low, high = (z, high) if z < 1.178 + shift + 1.12 * on(az, z).x / s else (low, z)
            points.append(on(az, low, lift))
        return points

    def frame(points, i):
        along = (points[(i + 1) % n] - points[i - 1]).normalized()
        out = (points[i] - Vector((0, 0, 1.12 * s))).normalized()
        out = (out - along * out.dot(along)).normalized()
        return along, out, along.cross(out)

    def strand(points, r, paint):
        ids = []
        for i, p in enumerate(points):
            _along, out, side = frame(points, i)
            ids.append([mb._push(p + (side * math.cos(a) + out * math.sin(a)) * r * s) for a in (2 * math.pi * (j + 0.5) / sides for j in range(sides))])
        for i in range(n):
            a, b = ids[i], ids[(i + 1) % n]
            for j in range(sides):
                mb.faces.append(((b[j], b[(j + 1) % sides], a[(j + 1) % sides], a[j]), paint(i, j), False))
    first = len(mb.verts)
    middle = turn(0.0, 0.05)
    with mb.bound_to("chest"):
        if hq:
            for shift in (-0.044, 0.0, 0.044):
                strand(turn(shift, 0.041) if shift else middle, 0.0235, lambda i, j: "canvas_dark" if (i + j) % 4 == 0 else LINE)
        else:
            strand(turn(-0.032, 0.045), 0.031, lambda _i, _j: LINE)
            strand(turn(0.036, 0.045), 0.031, lambda _i, j: "canvas_dark" if j == 0 else LINE)
        for k in (1, 7) if hq else (1,):  # The whipping that keeps the coil together.
            along, out, side = frame(middle, k)
            rings = [[middle[k] + (along * d + side * a * 0.08 + out * (b * 0.034 - 0.004)) * s for a, b in ((1, -0.6), (1, 0.5), (0.5, 1), (-0.5, 1), (-1, 0.5), (-1, -0.6))] for d in (-0.017, 0.017)]
            cs._rook_solid(mb, [("chest", ring) for ring in rings], "leather_dark")
    cs._rebind(mb, first, _torso_bone(ctx))


def _juno_tools(ctx, on):
    """The heavy belt, with everything hung on her left: her right side is for the big wrench."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    pad = 0.0 if hq else 0.008
    sc._crew_belt(ctx, 0.25 + pad, 0.184 + pad, 0.184 + pad, 0.872, 0.968, "leather_dark")
    lift = 0.034 if hq else 0.045
    with mb.bound_to("hips"):
        with mb.xf(_coat_frame(ctx, on, 92, 0.915, lift)):  # The spanner.
            if hq:
                mb.box((0, 0.0, 0), (0.062, 0.05, 0.036), "leather")
            mb.box((0, -0.085, 0), (0.034, 0.17, 0.018), "iron_light")
            for sign in (1, -1):
                mb.plate([(sign * 0.004, -0.158, 0), (sign * 0.044, -0.178, 0), (sign * 0.046, -0.226, 0), (sign * 0.022, -0.232, 0), (sign * 0.018, -0.196, 0), (sign * 0.004, -0.192, 0)] if hq else [(sign * 0.004, -0.158, 0), (sign * 0.048, -0.185, 0), (sign * 0.034, -0.234, 0)], 0.024, "iron_light")
        with mb.xf(_coat_frame(ctx, on, 62, 0.915, lift)):  # The marlinspike.
            mb.box((0, -0.004, 0), (0.054, 0.056, 0.036), "leather")
            mb.tube((0, 0.07, 0), (0, 0.0, 0), 0.02, 0.016, sides=6 if hq else 4, color="wood_red")
            mb.tube((0, -0.02, 0), (0, -0.205, 0.006), 0.018, 0.003, sides=6 if hq else 3, color="silver")
        if hq:
            with mb.xf(_coat_frame(ctx, on, 41, 0.915, lift)):  # The pliers, jaws down in their loop.
                mb.box((0, -0.004, 0), (0.06, 0.05, 0.036), "leather")
                for sign in (1, -1):
                    mb.path([(sign * 0.012, -0.03, 0), (sign * 0.034, 0.03, 0), (sign * 0.026, 0.088, 0)], [0.009, 0.012, 0.009], 4, "wood_red")
                    mb.tube((sign * 0.012, -0.02, 0), (sign * 0.004, -0.1, 0), 0.014, 0.006, sides=4, color="iron_light")
        with mb.xf(_coat_frame(ctx, on, 150, 0.895, lift + 0.012)):  # A pouch behind.
            mb.box((0, -0.03, 0), (0.115, 0.12, 0.062), "leather", top_scale=0.9)
            if hq:
                mb.box((0, 0.012, 0.012), (0.124, 0.05, 0.06), "leather_dark")


def juno_tack(ctx):
    """Juno Tack, rigger: cropped natural hair and a thin teal bandana, a bare-armed ochre canvas vest under a teal climbing
    harness with a big iron ring, a thick coil of pale rope from shoulder to hip, and a belt of tools."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cs._rook_shed(mb, ("chest", "spine"), (ctx.hero.belt, "brass"))
    _work_boots(ctx, "leather", "leather_dark", 0.175, 0.097)
    _lq_jaw(ctx)
    _juno_head(ctx)
    sc._crew_shoulders(ctx, 0.099, ctx.hero.skin)
    on = _gown(ctx, _JUNO_VEST, (0, 1, 2, 3, 4, 5, 7), VEST, "leather", n=16, core=(0.19, 0.13, 0.9))
    _soft_collar(ctx, WEBBING)
    with mb.bound_to("chest"):  # The kerchief's two short ends.
        for sign, drop in ((1, 0.12), (-1, 0.095)):
            run = [on(sign * 3, 1.315, 0.05), on(sign * 9, 1.27, 0.03), on(sign * 14, 1.315 - drop, 0.022)]
            sc._cr_band(ctx, run, [0.018, 0.03, 0.028], 0.009, WEBBING, hub="axis", flat=True)
        mb.sphere(on(0, 1.312, 0.045), (0.032 * s, 0.026 * s, 0.028 * s), 6 if hq else 4, 3 if hq else 2, WEBBING, smooth=False)
    if hq:
        for sign in (1, -1):  # Chest pockets with buttoned flaps.
            az = sorted((sign * 34, sign * 62))
            _coat_patch(ctx, on, "chest", az, 1.205, 1.115, "rope", 0.0, 0.01)
            _coat_patch(ctx, on, "chest", az, 1.215, 1.18, "leather", 0.0, 0.016)
    _juno_harness(ctx, on)
    _juno_tools(ctx, on)
    _juno_rope(ctx, on)
    r = 0.1 * ctx.g * ctx.hero.leg_bulk
    _limb_patch(ctx, "thigh.L", 0.262, 0.372, r * 0.86, WEBBING, skew=0.008)
    if hq:
        for side in ("L", "R"):  # Trousers bunched over the boots, and the laces.
            sc._crew_cuff(ctx, f"shin.{side}", [(0.08, 0.115), (0.113, 0.146), (0.084, 0.174)], TROUSERS)
            x = ctx.joints[f"foot.{side}"][0][0]
            with mb.bound_to(f"foot.{side}"):
                for k in range(2):
                    mb.tube((x - 0.04 * s, (-0.102 - 0.026 * k) * s, (0.165 - 0.02 * k) * s), (x + 0.04 * s, (-0.102 - 0.026 * k) * s, (0.158 - 0.02 * k) * s), 0.008 * s, sides=3, color=LINE)
    r = 0.062 * ctx.g * ctx.hero.arm_bulk
    for side in ("L", "R"):  # Forearms wrapped in strips of canvas.
        rows = [(r * 0.8, 0.035)]
        for k in range(3):
            fall = r * (1 - 0.06 * k)
            rows += [(fall + 0.013, 0.038 + 0.056 * k), (fall + 0.005, 0.09 + 0.056 * k)]
        sc._crew_cuff(ctx, f"lower_arm.{side}", rows + [(r * 0.7, 0.206)], lambda i, _j: "canvas_dark" if i % 4 == 3 else LINE, lq=(0.035, 0.206, r + 0.014, r * 0.86 + 0.012))


# ---- Farmer Sill and Tilly ---------------------------------------------------------------------------

SMOCK, SMOCK_TRIM, STRAW, PATCHES = "storm", "canvas", "hair_blond", ("hair_blond", "cloth_green", "canvas_dark")

_SILL_SMOCK = [
    (0.115, 0.1, 0.11, 1.39, "chest"),
    (0.18, 0.13, 0.14, 1.35, "chest"),
    (0.25, 0.155, 0.168, 1.285, "chest"),
    (0.262, 0.172, 0.172, 1.2, "chest"),
    (0.245, 0.168, 0.168, 1.08, "chest"),
    (0.235, 0.168, 0.17, 0.985, "spine"),
    (0.24, 0.178, 0.18, 0.91, "hips"),
    (0.264, 0.196, 0.205, 0.83, "hips"),
    (0.288, 0.217, 0.231, 0.74, "legs"),
    (0.32, 0.246, 0.264, 0.57, "legs"),
]
_TILLY_DRESS = [
    (0.115, 0.1, 0.11, 1.385, "chest"),
    (0.165, 0.125, 0.135, 1.345, "chest"),
    (0.226, 0.152, 0.162, 1.28, "chest"),
    (0.242, 0.17, 0.174, 1.19, "chest"),
    (0.256, 0.182, 0.186, 1.08, "chest"),
    (0.268, 0.194, 0.2, 0.97, "spine"),
    (0.29, 0.216, 0.226, 0.83, "hips"),
    (0.31, 0.234, 0.246, 0.735, "legs"),
    (0.358, 0.276, 0.292, 0.49, "legs"),
    (0.366, 0.282, 0.3, 0.435, "legs"),
]


def _smock_patches(ctx, on, patches):
    """Square patches, (from, to, top, bottom, swatch) each, with HQ's big stitches round their edges. Keep each one
    where the cloth under it follows a single bone."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for a0, a1, top, low, color in patches:
        _gown_panel(ctx, on, (a0, a1), top, low, color, 0.012 if hq else 0.02)
        if not hq:
            continue
        thread = "canvas" if color != "canvas_dark" else "leather"
        for u in (0.28, 0.72):
            az, z = a0 + (a1 - a0) * u, low + (top - low) * u
            for (a, b), (c, d) in (((az, top + 0.014), (az, top - 0.014)), ((az, low + 0.014), (az, low - 0.014)), ((a0 - 3, z), (a0 + 3, z)), ((a1 - 3, z), (a1 + 3, z))):
                with mb.bound_to(on.bone(az, z)):
                    mb.tube(on(a, b, 0.012), on(c, d, 0.012), 0.005 * s, sides=3, color=thread)


def _straw_hat(ctx):
    """A wide straw hat, one closed solid from the crown to under the brim, pushed back so her eyes show. The brim has
    sagged, and lost a bite at the back."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 20 if hq else 10
    wear = (0.0, 0.008, -0.006, 0.004, -0.01)

    def ring(r, z, brim, dent):
        out = []
        for k in range(n):
            az = 360 * k / n
            a, off = math.radians(az), min(az, 360 - az)
            wide = r + brim * (wear[k % 5] - 0.045 * max(0.0, 1 - off / 60) - 0.05 * (abs(az - 144) < 14))
            up = brim * (0.012 * math.sin(3 * a + 0.8) - 0.02 * math.sin(a) ** 2) - dent * max(0.0, 1 - abs(az - 50) / 40)
            out.append(mb._push(Vector((wide * math.sin(a), -wide * math.cos(a), z + up))))
        return out
    rows = [(0.09, 0.2, 0, 0.03), (0.158, 0.188, 0, 0.045), (0.192, 0.12, 0, 0.012), (0.202, 0.058, 0, 0), (0.21, 0.056, 0, 0), (0.213, 0.008, 0, 0), (0.3, 0.004, 0.5, 0), (0.385, -0.008, 1, 0), (0.383, -0.024, 1, 0), (0.19, -0.012, 0, 0)]
    colors = ("rope", STRAW, STRAW, "cloth_green", "cloth_green", STRAW, "rope", "rope", "rope")
    if not hq:
        rows, colors = [rows[i] for i in (1, 3, 5, 7, 8, 9)], (STRAW, "cloth_green", STRAW, "rope", "rope")
    with mb.bound_to("head"), mb.xf(Matrix.Translation(_at(ctx, 0, 0.012, 0.135)) @ Matrix.Rotation(math.radians(-9), 4, "X") @ Matrix.Scale(s, 4)):
        ids = [ring(*row) for row in rows]
        for a, b, color in zip(ids, ids[1:], colors):
            for j in range(n):
                mb.faces.append(((a[j], b[j], b[(j + 1) % n], a[(j + 1) % n]), color, False))
        mb.faces += [(tuple(ids[0]), STRAW, False), (tuple(reversed(ids[-1])), "rope", False)]
        if hq:
            for az, long in ((22, 0.05), (118, 0.045), (139, 0.06), (150, 0.05), (232, 0.05), (318, 0.045)):  # Broken straws.
                a = math.radians(az)
                out, r = Vector((math.sin(a), -math.cos(a), 0)), 0.32 if 130 < az < 158 or az < 60 or az > 300 else 0.36
                mb.tube(out * r + Vector((0, 0, -0.012)), out * (r + long) + Vector((0.02, 0, -0.03)), 0.007, 0.003, sides=3, color=STRAW)
            for sign in (1, -1):  # The band's loose ends.
                run = [Vector((0.216, 0.03, 0.03)), Vector((0.25, 0.05 + sign * 0.02, 0.016)), Vector((0.29, 0.06 + sign * 0.045, 0.012))]
                mb.loft([[p + Vector((0, w, 0.006)), p + Vector((0, -w, 0.006)), p + Vector((0, -w, -0.004)), p + Vector((0, w, -0.004))] for p, w in zip(run, (0.012, 0.018, 0.02))], "cloth_green")


def _sill_head(ctx):
    """Sun-worn and worn out: heavy lids, lines at the eyes and mouth, brown hair back into a braid over one shoulder."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    with mb.bound_to("head"):
        _lips(ctx, ((-0.048, -0.112), (-0.024, -0.105), (0.0, -0.103), (0.024, -0.105), (0.048, -0.112)), 0.0075, "wood_red")
        if hq:
            _face_lines(ctx, (((0.138, 0.032), (0.153, 0.039), (0.166, 0.05)), ((0.138, 0.02), (0.154, 0.016), (0.167, 0.014)), ((0.05, -0.008), (0.08, -0.016), (0.11, -0.006)), ((0.036, -0.042), (0.055, -0.066), (0.064, -0.094))), 0.0026, "skin_dark")
            for sign in (1, -1):  # Heavy lids.
                mb.sphere(_at(ctx, sign * 0.078, -0.177, 0.049), (0.048 * s, 0.018 * s, 0.013 * s), 8, 3, ctx.hero.skin)
        else:
            _lq_eyes(ctx, ((0.1, 0.082), (0.1, 0.082)), tall=0.05)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        line = [(0, 0.15), (22, 0.132), (46, 0.082), (66, 0.044), (90, 0.03), (112, -0.03), (140, -0.11), (180, -0.13)]
        _combed(ctx, line, ((0, -0.008), (0.06, 0.018), (0.3, 0.024), (0.6, 0.02)) if hq else ((0, -0.008), (0.1, 0.026), (0.5, 0.022)), 20 if hq else 10, hair, crown=(-0.2, 0.7, 0.68), comb=0.004 if hq else 0.0)
        if hq:  # Strands that have come loose at the temples.
            for sign in (1, -1):
                sc._cr_strand(ctx, [(sign * 0.13, -0.142, 0.1, 0.012), (sign * 0.17, -0.12, 0.03, 0.013), (sign * 0.172, -0.115, -0.06, 0.004)], 5, 0.01, hair)
    run = [(-0.07, 0.175, -0.1), (-0.165, 0.12, -0.165), (-0.195, 0.0, -0.205), (-0.172, -0.142, -0.262), (-0.15, -0.2, -0.36), (-0.142, -0.208, -0.5)]
    sc._groom_braid(ctx, run, 6 if hq else 4, 0.047, (hair, "leather", "wood_dark"), bone=lambda u: "head" if u < 0.3 else "chest", tail=0.1)


def _sill_gear(ctx, on):
    """A cord round the smock, with the seed-bag tied to it."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    pad = 0.0 if hq else 0.006
    sc._crew_belt(ctx, 0.247 + pad, 0.186 + pad, 0.188 + pad, 0.918, 0.95, "rope")
    with mb.bound_to("hips"):
        with mb.xf(Matrix.Translation(on(36, 0.9, 0.062)) @ Matrix.Scale(s, 4)):
            rows = [(0.03, -0.172), (0.064, -0.155), (0.076, -0.1), (0.058, -0.035), (0.024, -0.004), (0.026, 0.008), (0.046, 0.034), (0.03, 0.04)] if hq else [(0.058, -0.172), (0.086, -0.115), (0.07, -0.045), (0.026, 0.0), (0.05, 0.036)]
            mb.lathe(rows, 9 if hq else 5, lambda i, _j: "leather" if hq and i == 4 else SMOCK_TRIM, smooth=False)
        if hq:
            for sign in (1, -1):
                mb.path([on(4, 0.934, 0.02), on(4 + sign * 4, 0.88, 0.022), on(4 + sign * 5, 0.8, 0.02)], [0.009 * s, 0.009 * s, 0.006 * s], 4, "rope")
            mb.sphere(on(4, 0.934, 0.024), 0.019 * s, 6, 3, "rope", smooth=False)


def _smock_buttons(ctx, on, heights, r):
    for z in heights:
        with ctx.mb.bound_to(_torso_bone(ctx)(Vector((0, 0, z * ctx.s)))), ctx.mb.xf(_coat_frame(ctx, on, 0, z, 0.004)):
            ctx.mb.lathe([(r, 0.0), (r, 0.008), (r * 0.42, 0.011)], 6, SMOCK_TRIM, smooth=False)


def farmer_sill(ctx):
    """Farmer Sill, who grows food on a raft: a wide battered straw hat, a long loose blue-grey smock mended with odd squares,
    a brown braid over her right shoulder and a seed-bag at her hip."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cs._rook_shed(mb, ("chest", "spine", "hips"), (ctx.hero.belt, "brass"))
    _work_boots(ctx, "leather_dark", "cloth_brown", 0.13, 0.088, tread=0.085, ragged=0.03)
    _lq_jaw(ctx)
    sc._crew_shoulders(ctx, 0.074, SMOCK)
    on = _gown(ctx, _SILL_SMOCK, (0, 1, 2, 3, 4, 6, 7, 8, 9), SMOCK, None, fold=0.011, n=20, core=(0.07, 0.05, 0.68))
    _soft_collar(ctx, SMOCK_TRIM)
    _sill_head(ctx)
    _straw_hat(ctx)
    gold, green, pale = PATCHES
    _smock_patches(ctx, on, ((-62, -31, 0.74, 0.605, gold), (54, 86, 0.71, 0.59, green), (13, 40, 1.215, 1.12, green), (-150, -121, 0.735, 0.6, pale), (138, 170, 1.2, 1.09, gold)))
    _sill_gear(ctx, on)
    if hq:
        _smock_buttons(ctx, on, (1.255, 1.17, 1.09, 1.01), 0.014)
    for side in ("L", "R"):  # Sleeves rolled above the elbow, showing their pale inside.
        sc._crew_cuff(ctx, f"upper_arm.{side}", [(0.05, 0.236), (0.075, 0.24), (0.078, 0.268), (0.07, 0.274), (0.076, 0.28), (0.074, 0.314), (0.048, 0.318)], lambda i, _j: "canvas_dark" if i == 3 else SMOCK_TRIM, lq=(0.236, 0.318, 0.086, 0.084))


def _tilly_pinwheel(ctx, on):
    """Her paper pinwheel, stuck in a back pocket and standing up past her shoulder."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    foot, top = on(148, 0.85, 0.022), Vector((0.43, 0.215, 1.3)) * s
    with mb.bound_to("hips"):
        mb.tube(foot, top + (top - foot) * 0.03, (0.012 if hq else 0.016) * s, sides=5 if hq else 3, color="wood_deck")
        with mb.xf(Matrix.Translation(top + Vector((0, -0.028, 0)) * s) @ Matrix.Rotation(math.radians(12), 4, "Y") @ Matrix.Scale(s, 4)):
            for k in range(4):
                with mb.xf(Matrix.Rotation(math.radians(90 * k), 4, "Y")):
                    mb.plate([(0.0, 0, 0.0), (0.02, 0, 0.165), (0.112, 0, 0.118), (0.085, 0, 0.045)], 0.014 if hq else 0.02, "amber")
                    for y in (-0.014, 0.014) if hq else (-0.016, 0.016):  # The folded-over half shows the paper's white back.
                        mb.plate([(0.0, y, 0.0), (0.02, y, 0.165), (0.05, y, 0.07)], 0.012, "cloud")
            mb.sphere((0, -0.022, 0), (0.024, 0.016, 0.024), 7 if hq else 4, 3 if hq else 2, "gold_dark", smooth=False)


def _tilly_head(ctx):
    """A child's big round head: wide eyes, freckles, a chopped fringe and two pigtails that don't match."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    with sc._head_stretch(ctx), mb.bound_to("head"):
        _lips(ctx, ((-0.042, -0.092), (-0.022, -0.103), (0.0, -0.107), (0.022, -0.103), (0.042, -0.092)), 0.0075, "wood_red")
        if hq:
            for sign in (1, -1):
                for x, z in ((0.058, -0.03), (0.082, -0.04), (0.106, -0.028), (0.094, -0.056), (0.068, -0.055)):
                    mb.tube(sc._on_skull(ctx, sign * x, z, -0.004), sc._on_skull(ctx, sign * x, z, 0.002), 0.0062 * s, sides=4, color="skin_dark")
        if hq:
            for sign in (1, -1):  # Big round eyes, over the small ones underneath, and lifted brows.
                mb.sphere(_at(ctx, sign * 0.078, -0.17, 0.026), (0.049 * s, 0.028 * s, 0.045 * s), 10, 5, "eye_white")
                mb.sphere(_at(ctx, sign * 0.072, -0.194, 0.027), (0.029 * s, 0.013 * s, 0.034 * s), 9, 4, "leather")
                mb.sphere(_at(ctx, sign * 0.071, -0.203, 0.027), (0.016 * s, 0.007 * s, 0.02 * s), 7, 3, "eye_dark")
                mb.sphere(_at(ctx, sign * 0.071 + 0.009, -0.21, 0.039), (0.007 * s, 0.004 * s, 0.008 * s), 5, 2, "cloud")
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.03, -0.19, 0.051), (0.052, -0.194, 0.069), (0.083, -0.191, 0.075), (0.111, -0.178, 0.064), (0.13, -0.16, 0.044))], [r * s for r in (0.003, 0.0065, 0.0075, 0.007, 0.003)], 4, "eye_dark")
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.034, -0.187, 0.116), (0.074, -0.183, 0.125), (0.122, -0.16, 0.104))], [0.006 * s, 0.008 * s, 0.003 * s], 4, hair)
        _lq_eyes(ctx, ((0.112, 0.104), (0.112, 0.104)), 0.078, 0.074)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        line = [(0, 0.155), (30, 0.142), (52, 0.095), (68, 0.03), (90, 0.018), (112, -0.03), (140, -0.1), (180, -0.12)]
        _combed(ctx, line, ((0, -0.008), (0.03, 0.03), (0.25, 0.036), (0.55, 0.036), (0.86, 0.032)) if hq else ((0, -0.008), (0.08, 0.036), (0.5, 0.04), (0.84, 0.034)), 22 if hq else 10, hair, crown=(0, 0.1, 0.99), comb=0.004 if hq else 0.0, jag=0.022 if hq else 0.0)
        for sign, base, end, wide in ((1, (0.185, 0.045, 0.1), (0.37, 0.05, -0.02), 0.062), (-1, (0.188, 0.055, 0.03), (0.325, 0.05, -0.125), 0.052)):
            a = Vector((sign * base[0], base[1], base[2]))
            b = Vector((sign * end[0], end[1], end[2]))
            bend = a.lerp(b, 0.45) + Vector((sign * 0.035, 0, 0.045))
            tie = a.lerp(bend, 0.4)
            mb.path([_at(ctx, *p) for p in (a, tie)], [0.04 * s, 0.032 * s], 6 if hq else 4, hair)
            mb.path([_at(ctx, *p) for p in ((tie, a.lerp(bend, 0.75), bend, bend.lerp(b, 0.55), b) if hq else (tie, bend, b))], [r * s for r in ((0.03, wide * 0.85, wide, wide * 0.78, 0.008) if hq else (0.034, wide * 1.1, 0.012))], 7 if hq else 4, hair)
            way = (bend - a).normalized() * 0.013
            mb.tube(_at(ctx, *(tie - way)), _at(ctx, *(tie + way)), 0.041 * s, sides=7 if hq else 4, color="canvas")


def tilly(ctx):
    """Tilly, about seven: a dress cut down from her mother's old smock, patches and all, over leggings and boots a size
    too big, two uneven pigtails, and a paper pinwheel standing up out of her back pocket."""
    import character_styles as cs
    mb, hq = ctx.mb, ctx.hq
    cs._rook_shed(mb, ("chest", "spine", "hips"), (ctx.hero.belt, "brass"))
    _work_boots(ctx, "leather", "leather_dark", 0.17, 0.112, tread=0.04, grow=(1.2, 1.12))
    _lq_jaw(ctx)
    sc._crew_shoulders(ctx, 0.078, SMOCK)
    on = _gown(ctx, _TILLY_DRESS, (0, 1, 2, 3, 5, 6, 7, 9), lambda i, _az: SMOCK_TRIM if hq and i == 8 else SMOCK, SMOCK, fold=0.012, n=20, core=(0.07, 0.05, 0.6))
    _soft_collar(ctx, SMOCK_TRIM, ((0.13, 1.24), (0.172, 1.31), (0.166, 1.352), (0.12, 1.365)), ((0.14, 1.24), (0.195, 1.32), (0.196, 1.37), (0.14, 1.38)))
    _tilly_head(ctx)
    gold, green, pale = PATCHES
    _smock_patches(ctx, on, ((-60, -31, 0.735, 0.59, gold), (24, 52, 0.68, 0.54, green), (-152, -122, 0.72, 0.57, pale), (134, 164, 0.93, 0.835, gold)))
    _tilly_pinwheel(ctx, on)
    if hq:
        _smock_buttons(ctx, on, (1.23, 1.14, 1.05), 0.017)
    for side in ("L", "R"):  # Her mother's sleeves, turned back twice.
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.05, 0.12), (0.078, 0.124), (0.08, 0.15), (0.072, 0.156), (0.077, 0.162), (0.074, 0.194), (0.045, 0.198)], lambda i, _j: "canvas_dark" if i == 3 else SMOCK_TRIM, lq=(0.12, 0.196, 0.084, 0.08))


FEATURES = {
    "lyra_wind_reader": lyra_wind_reader, "mistral_captain": mistral_captain, "harl_navigator": harl_navigator,
    "nan_wick": nan_wick, "pryce_surveyor": pryce_surveyor, "juno_tack": juno_tack,
    "farmer_sill": farmer_sill, "tilly": tilly,
}

CAST = {
    "LyraWindReader": Hero(skin="skin_mid", hair="hair_brown", top=CREAM, legs="cloth_black", boots="leather", belt="leather_dark", sleeve=COAT, forearm="skin_mid", width=0.84, girth=0.8, iris="amber", lq_iris=False, brow=0, brow_weight=0.6, brow_arch=0.012, nose=0.65, mouth=False, eye_scale=1.1, features=[("lyra_wind_reader",)]),
    "Mistral": Hero(scale=1.02, skin="skin_mid", hair="hair_brown", top=CREAM, legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve=COAT, forearm=COAT, width=0.82, girth=0.78, iris="amber", lq_iris=False, brow=0, brow_weight=0.75, brow_arch=0.005, nose=0.68, mouth=False, eye_scale=1.04, head_shape=(0.92, 0.97, 1.03), features=[("mistral_captain",)]),
    "HarlNavigator": Hero(scale=1.1, skin="skin_light", hair="hair_gray", top=WOOL, legs="cloth_brown", boots="leather_dark", belt="leather", sleeve=OILSKIN, forearm=OILSKIN, width=1.2, girth=1.3, iris="leather", lq_iris=False, brow=-1, brow_weight=0.05, nose=1.4, mouth=False, eye_scale=1.05, features=[("harl_navigator",)]),
    "NanWick": Hero(scale=0.88, skin="skin_light", hair="hair_white", top=BLOUSE, legs=SKIRT, boots="leather_dark", belt="leather_dark", sleeve=BLOUSE, forearm="skin_light", width=0.94, girth=0.95, iris="liftstone_dark", lq_iris=False, brow=0, brow_weight=0.7, brow_arch=0.012, nose=1.1, mouth=False, eye_scale=1.04, features=[("nan_wick",)]),
    "Pryce": Hero(scale=1.08, skin="skin_light", hair="iron_light", top=PEARL, legs=PEARL, boots="cloth_black", belt="leather_dark", sleeve=PEARL, forearm=PEARL, glove=GLOVE, width=0.78, girth=0.76, iris="steel", lq_iris=False, brow=-1, brow_weight=0.62, brow_arch=0.004, nose=0.85, mouth=False, eye_scale=1.0, head_shape=(0.9, 0.96, 1.05), features=[("pryce_surveyor",)]),
    "JunoTack": Hero(skin="skin_dark", hair="hair_black", top=VEST, legs=TROUSERS, boots="leather", belt="leather_dark", sleeve="skin_dark", forearm="skin_dark", width=0.98, girth=0.94, arm_bulk=1.2, leg_bulk=1.15, iris="leather", lq_iris=False, brow=0, brow_weight=0.75, brow_arch=0.008, nose=0.95, mouth=False, eye_scale=1.04, features=[("juno_tack",)]),
    "FarmerSill": Hero(skin="skin_mid", hair="hair_brown", top=SMOCK, legs="canvas_dark", boots="leather_dark", belt="leather_dark", sleeve=SMOCK, forearm="skin_mid", width=0.88, girth=0.82, iris="leather", lq_iris=False, brow=-1, brow_weight=0.7, brow_arch=0.004, nose=0.85, mouth=False, eye_scale=1.0, features=[("farmer_sill",)]),
    "Tilly": Hero(scale=0.62, skin="skin_mid", hair="hair_brown", top=SMOCK, legs="canvas_dark", boots="leather", belt="leather_dark", sleeve=SMOCK, forearm=SMOCK, width=0.8, girth=0.88, iris="leather", lq_iris=False, brow=0, brow_weight=0.05, nose=0.6, mouth=False, eye_scale=0.6, head_shape=(1.25, 1.21, 1.21), features=[("tilly",)]),
}

CAST_FACTIONS = {"SK_LyraWindReader": "Nomad", "SK_Mistral": "Nomad", "SK_HarlNavigator": "Nomad", "SK_NanWick": "Nomad", "SK_Pryce": "Gilded",
                 "SK_JunoTack": "Scrap", "SK_FarmerSill": "Scrap", "SK_Tilly": "Scrap"}

# Extra moves, by CAST name. Lyra's outfits all share sc.LYRA_CLIPS (PlayLyre).
CLIPS = {"LyraWindReader": sc.LYRA_CLIPS}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
    sc.EXTRA_CLIPS.update(CLIPS)
