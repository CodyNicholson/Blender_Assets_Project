"""Two bespoke alternate styles for each of the 14 non-Vane playable crew members (28 models total).

Each style transforms BOTH hair/headgear AND clothing/gear silhouette (never just a palette swap),
retaining the character's proportions, facial traits, skeleton, and custom battle EXTRA_CLIPS.
"""
import math

from mathutils import Matrix, Vector

STYLE_FACTIONS = {
    "SK_RookArmada": "Gilded",
    "SK_RookFoundry": "Scrap",
    "SK_LyraTempest": "Azure",
    "SK_LyraStarweaver": "Syndicate",
    "SK_SableMasquerade": "Crimson",
    "SK_SableRonin": "Obsidian",
    "SK_ThorneAlchemist": "Emerald",
    "SK_ThorneArchmage": "Sorcerer",
    "SK_MorrowCorsair": "Crimson",
    "SK_MorrowAdmiral": "Gilded",
    "SK_BrillWhaler": "Azure",
    "SK_BrillDeckBoss": "Crimson",
    "SK_HaskIronclad": "Warden",
    "SK_HaskPrivateer": "Obsidian",
    "SK_WrenPlagueDoc": "Obsidian",
    "SK_WrenGentleman": "Emerald",
    "SK_IvoAetherMage": "Azure",
    "SK_IvoCoilRunner": "Scrap",
    "SK_Chad": "Crimson",
    "SK_RoxanneValkyrie": "Gilded",
    "SK_RoxanneSyndicate": "Syndicate",
    "SK_MayCenturion": "Gilded",
    "SK_MayRebel": "Crimson",
    "SK_MirrenBombardier": "Gilded",
    "SK_MirrenPyro": "Scrap",
    "SK_OdessaMachinist": "Scrap",
    "SK_OdessaMatron": "Azure",
    "SK_TobinNavigator": "Azure",
    "SK_TobinCastaway": "Scrap",
    "SK_RueGilded": "Gnome",
    "SK_RueWarden": "Gnome",
    "SK_VaneKnight": "Gilded",
    "SK_VaneThief": "Obsidian",
    "SK_VaneCowboy": "Crimson",
    "SK_VaneWarlord": "Obsidian",
}


# ---- shared silhouette helpers ------------------------------------------------------------------

def _sc():
    import story_characters as sc
    return sc


def _at(ctx, x, y, z):
    return ctx.centre + Vector((x, y, z)) * ctx.s


def _ring(ctx, rx, ry, z, sides):
    s, w, g = ctx.s, ctx.w, ctx.g
    return [
        (
            rx * w * s * math.cos(2 * math.pi * (j + 0.5) / sides),
            ry * g * s * math.sin(2 * math.pi * (j + 0.5) / sides),
            z * s,
        )
        for j in range(sides)
    ]


def _shell(ctx, bone, rows, color):
    sides = ctx.q["torso"]
    with ctx.mb.bound_to(bone):
        ctx.mb.loft([_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=ctx.hq)


def _cuffs(ctx, color, start=0.72, flare=1.45):
    s, g, hq = ctx.s, ctx.g, ctx.hq
    r1 = 0.05 * s * g * ctx.hero.arm_bulk
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        with ctx.mb.bound_to(f"lower_arm.{side}"):
            ctx.mb.tube(elbow.lerp(wrist, start), elbow.lerp(wrist, 0.98), r1 * 1.15, r1 * flare, sides=8 if hq else 4, color=color)


def _greaves(ctx, color, trim=None):
    s, g, hq = ctx.s, ctx.g, ctx.hq
    r0 = 0.085 * s * g * ctx.hero.leg_bulk
    r1 = 0.07 * s * g * ctx.hero.leg_bulk
    for side in ("L", "R"):
        knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
        with ctx.mb.bound_to(f"shin.{side}"):
            ctx.mb.tube(knee.lerp(ankle, 0.05), knee.lerp(ankle, 0.88), r0 * 1.16, r1 * 1.12, sides=8 if hq else 4, color=color)
            if trim and hq:
                ctx.mb.tube(knee.lerp(ankle, 0.03), knee.lerp(ankle, 0.14), r0 * 1.24, r0 * 1.22, sides=8, color=trim)


def _monocle(ctx, side=1, frame="gold", lens="glass"):
    s, hq = ctx.s, ctx.hq
    with ctx.mb.bound_to("head"):
        place = Matrix.Translation(_at(ctx, side * 0.078, -0.205, 0.03)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        with ctx.mb.xf(place):
            ctx.mb.lathe([(0.048 * s, -0.008), (0.048 * s, 0.008)], 8 if hq else 4, frame, smooth=False)
            if hq:
                ctx.mb.lathe([(0.036 * s, -0.004), (0.036 * s, 0.004)], 6, lens, smooth=False)
        if hq:
            ctx.mb.path([_at(ctx, side * 0.12, -0.19, 0.01), _at(ctx, side * 0.14, -0.14, -0.08), _at(ctx, side * 0.11, -0.12, -0.18)], [0.004 * s] * 3, 3, frame)


def _goggles_eyes(ctx, frame="brass", lens="liftstone", strap="leather_dark"):
    s, hq = ctx.s, ctx.hq
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            place = Matrix.Translation(_at(ctx, sign * 0.076, -0.195, 0.035)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            with ctx.mb.xf(place):
                ctx.mb.lathe([(0.054 * s, -0.018), (0.054 * s, 0.018)], 8 if hq else 4, frame, smooth=False)
                ctx.mb.lathe([(0.038 * s, -0.022), (0.038 * s, -0.014)], 6 if hq else 4, lens, smooth=False)
        ctx.mb.box(tuple(_at(ctx, 0, -0.205, 0.035)), (0.05 * s, 0.02 * s, 0.016 * s), frame)
        ctx.mb.tube(_at(ctx, -0.13, -0.15, 0.035), _at(ctx, -0.21, 0.06, 0.05), 0.012 * s, sides=4, color=strap)
        ctx.mb.tube(_at(ctx, 0.13, -0.15, 0.035), _at(ctx, 0.21, 0.06, 0.05), 0.012 * s, sides=4, color=strap)


def _dreads(ctx, count=5, length=0.34, beads="brass"):
    s, hq = ctx.s, ctx.hq
    xs = [(-0.14 + 0.28 * k / max(1, count - 1)) for k in range(count)] if hq else [-0.1, 0.0, 0.1]
    with ctx.mb.bound_to("head"):
        for k, x in enumerate(xs):
            drop = length + 0.04 * math.sin(k * 1.9)
            pts = [_at(ctx, x, 0.12, 0.12), _at(ctx, x * 1.2, 0.22, 0.02), _at(ctx, x * 1.25, 0.24, -drop)]
            ctx.mb.path(pts, [0.03 * s, 0.028 * s, 0.018 * s], 5 if hq else 3, ctx.hero.hair)
            if hq and k % 2 == 0:
                ctx.mb.tube(pts[1].lerp(pts[2], 0.45), pts[1].lerp(pts[2], 0.58), 0.03 * s, sides=5, color=beads)


def _twin_braids(ctx, color=None, band="gold", length=0.36):
    s, hq = ctx.s, ctx.hq
    hair = color or ctx.hero.hair
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            pts = [_at(ctx, sign * 0.16, -0.02, 0.12), _at(ctx, sign * 0.23, -0.05, -0.05), _at(ctx, sign * 0.22, -0.08, -length)]
            ctx.mb.path(pts, [0.04 * s, 0.034 * s, 0.014 * s], 5 if hq else 3, hair)
            if hq:
                for t in (0.35, 0.72):
                    ctx.mb.sphere(pts[1].lerp(pts[2], t), 0.04 * s, 5, 3, hair, smooth=False)
                ctx.mb.tube(pts[1].lerp(pts[2], 0.8), pts[1].lerp(pts[2], 0.9), 0.028 * s, sides=5, color=band)


def _topknot(ctx, pin_color="iron_light"):
    s, hq = ctx.s, ctx.hq
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.06, 0.28), (0.07 * s, 0.075 * s, 0.095 * s), 7 if hq else 4, 4 if hq else 2, ctx.hero.hair, smooth=hq)
        ctx.mb.tube(_at(ctx, 0, 0.06, 0.21), _at(ctx, 0, 0.06, 0.25), 0.05 * s, sides=6 if hq else 4, color=pin_color)
        if hq:
            ctx.mb.tube(_at(ctx, -0.14, 0.06, 0.29), _at(ctx, 0.14, 0.06, 0.26), 0.008 * s, sides=4, color=pin_color)


def _wide_hat(ctx, crown_c, band_c, brim_r=0.38, crown_h=0.22, sag=0.04):
    s, q, hq = ctx.s, ctx.q, ctx.hq
    sides = 14 if hq else 8
    with ctx.mb.bound_to("head"):
        with ctx.mb.xf(Matrix.Translation(_at(ctx, 0, 0.02, 0.13))):
            ctx.mb.lathe([(0.22 * s, 0.0), (0.205 * s, crown_h * 0.5 * s), (0.16 * s, crown_h * s), (0.04 * s, (crown_h + 0.02) * s)], q["head_s"], crown_c, smooth=hq)
            ctx.mb.lathe([(0.226 * s, 0.005 * s), (0.22 * s, 0.045 * s)], q["head_s"], band_c, smooth=False)
        rings = []
        for dz in (0.0, 0.018):
            ring = []
            for j in range(sides):
                a = 2 * math.pi * (j + 0.5) / sides
                drop = -sag * (math.cos(a) ** 2)
                ring.append(_at(ctx, brim_r * math.cos(a), 0.02 + brim_r * math.sin(a), 0.13 + dz + drop))
            rings.append(ring)
        inner = [_at(ctx, 0.2 * math.cos(2 * math.pi * (j + 0.5) / sides), 0.02 + 0.2 * math.sin(2 * math.pi * (j + 0.5) / sides), 0.13) for j in range(sides)]
        ctx.mb.loft([inner, rings[0], rings[1]], crown_c, smooth=False)


def _top_hat(ctx, color="cloth_black", band="faction_b"):
    s, q, hq = ctx.s, ctx.q, ctx.hq
    with ctx.mb.bound_to("head"):
        with ctx.mb.xf(Matrix.Translation(_at(ctx, 0, 0.02, 0.14))):
            ctx.mb.lathe([(0.3 * s, 0.0), (0.3 * s, 0.018 * s), (0.21 * s, 0.02 * s), (0.205 * s, 0.1 * s), (0.23 * s, 0.34 * s), (0.02 * s, 0.35 * s)], q["head_s"], color, smooth=False)
            ctx.mb.lathe([(0.214 * s, 0.022 * s), (0.218 * s, 0.07 * s)], q["head_s"], band, smooth=False)


def _pigtails(ctx, color=None, band="faction_b"):
    s, hq = ctx.s, ctx.hq
    c = color or ctx.hero.hair
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            pts = [_at(ctx, sign * 0.17, 0.02, 0.18), _at(ctx, sign * 0.29, 0.06, 0.22), _at(ctx, sign * 0.33, 0.08, -0.02), _at(ctx, sign * 0.29, 0.09, -0.2)]
            ctx.mb.path(pts, [0.05 * s, 0.068 * s, 0.052 * s, 0.014 * s], 6 if hq else 4, c)
            ctx.mb.sphere(_at(ctx, sign * 0.21, 0.03, 0.19), 0.034 * s, 5 if hq else 4, 3, band, smooth=False)


# ---- 1. Rook ------------------------------------------------------------------------------------

def _rook_stud(mb, at, way, profile, sides, color, cap=True):
    """A rivet, spike or stud standing on a surface: (radius, height) rows along way. Its hidden back is left open."""
    with mb.xf(Matrix.Translation(at) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4()):
        mb.lathe(profile, sides, color, smooth=False, caps=(False, cap), phase=math.pi / 4)


def _rook_belt(ctx, run, half):
    """An enamel belt with navy bevels through (bone, (point, normal)) stations. Each station follows its own bone, so one
    unbroken belt bends with the waist. Its underside, against the armour, is left open."""
    mb, s, ids = ctx.mb, ctx.s, []
    for i, (bone, (p, n)) in enumerate(run):
        side = (run[min(i + 1, len(run) - 1)][1][0] - run[max(i - 1, 0)][1][0]).cross(n).normalized() * s
        n = n * s
        with mb.bound_to(bone):
            ids.append([mb._push(q) for q in (p + side * half - n * 0.03, p + side * (half - 0.0095) + n * 0.012, p - side * (half - 0.0095) + n * 0.012, p - side * half - n * 0.03)])
    for low, high in zip(ids, ids[1:]):
        for j in range(3):
            mb.faces.append(((low[j], low[j + 1], high[j + 1], high[j]), "enamel" if j == 1 else "navy", False))
    mb.faces.append((tuple(reversed(ids[0])), "navy", False))
    mb.faces.append((tuple(ids[-1]), "navy", False))


def _rook_face(ctx, beard="full", scar=0.0065):
    """Rook's face, from his portraits: a level, unimpressed stare under heavy brows, a broad nose, a full short beard
    joined round the mouth (or a "circle" beard with bare cheeks), and claw scars on his right cheek. Needs Hero(mouth=False, brow_weight=0.05, eye_scale=0.86)."""
    sc, mb, s, hq = _sc(), ctx.mb, ctx.s, ctx.hq
    hair, skin = ctx.hero.hair, ctx.hero.skin

    def round_jaw(az, r, z):
        a = math.radians(az)
        return _at(ctx, r * math.sin(a), -r * math.cos(a), z)

    with mb.bound_to("head"):
        wide = 0.207 if hq else 0.221
        mb.sphere(_at(ctx, 0, 0.046, 0.022), (wide * s, wide * 0.92 * s, 0.182 * s), 9 if hq else 6, 5 if hq else 4, hair, smooth=False)
        for sign in (1, -1):
            if hq:
                mb.sphere(_at(ctx, sign * 0.206, 0.008, -0.004), (0.02 * s, 0.036 * s, 0.054 * s), 6, 4, skin)
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.026, -0.193, 0.074), (0.08, -0.181, 0.09), (0.132, -0.15, 0.09))], [0.0165 * s, 0.0175 * s, 0.009 * s], 4, hair)
            else:
                mb.tube(_at(ctx, sign * 0.022, -0.188, 0.068), _at(ctx, sign * 0.13, -0.15, 0.09), 0.021 * s, sides=3, color=hair)
                mb.box(tuple(_at(ctx, sign * 0.077, -0.178, 0.026)), (0.066 * s, 0.032 * s, 0.052 * s), "eye_white")
                mb.box(tuple(_at(ctx, sign * 0.072, -0.19, 0.028)), (0.03 * s, 0.022 * s, 0.046 * s), "eye_dark")
        if hq:
            for sign in (1, -1):  # Heavy lids, cutting straight across the eyes.
                mb.loft([[_at(ctx, sign * x, y, top), _at(ctx, sign * x, y - 0.006, low), _at(ctx, sign * x, y + 0.03, low), _at(ctx, sign * x, y + 0.03, top)] for x, y, top, low in ((0.036, -0.187, 0.068, 0.04), (0.077, -0.19, 0.072, 0.039), (0.114, -0.174, 0.066, 0.035), (0.134, -0.142, 0.06, 0.03))], skin)
            mb.sphere(_at(ctx, 0, -0.196, -0.042), (0.047 * s, 0.022 * s, 0.02 * s), 6, 3, skin)
        else:
            mb.tube(_at(ctx, 0, -0.17, 0.04), _at(ctx, 0, -0.2, -0.045), 0.012 * s, 0.036 * s, sides=3, color=skin)

        # The beard, as columns of (angle, top, jaw radius and height, bottom radius and height). It squares off his jaw.
        half = [(0, -0.137, 0.194, -0.17, 0.145, -0.208), (15, -0.137, 0.192, -0.168, 0.146, -0.207), (24, -0.086, 0.191, -0.145, 0.147, -0.205), (43, -0.085, 0.19, -0.135, 0.15, -0.198), (60, -0.048, 0.193, -0.115, 0.158, -0.178), (78, 0.13, 0.205, -0.05, 0.178, -0.13)]
        if not hq:
            half = [(0, -0.07, 0.212, -0.145, 0.15, -0.21), (26, -0.07, 0.212, -0.145, 0.155, -0.205), (50, -0.075, 0.21, -0.125, 0.165, -0.19), (76, 0.07, 0.212, -0.05, 0.185, -0.13)]
        if beard == "circle":
            half = half[:3] + [(36, -0.112, 0.19, -0.142, 0.158, -0.186)] if hq else half[:1] + [(33, -0.085, 0.212, -0.14, 0.165, -0.2)]
        columns = [(-az, *rest) for az, *rest in half[:0:-1]] + half
        mb.loft([[sc._cr_skull(ctx, az, top, 0.007 if hq else 0.012), round_jaw(az, r1, z1), round_jaw(az, r2, z2), round_jaw(az, 0.13, (top + z2) / 2)] for az, top, r1, z1, r2, z2 in columns], hair)
        if hq:
            sc._armada_mouth(ctx, ((-0.068, -0.09, -0.125), (-0.036, -0.064, -0.096), (0.0, -0.062, -0.084), (0.036, -0.064, -0.096), (0.068, -0.09, -0.125)), hair, 0.017)
            sc._armada_mouth(ctx, ((-0.044, -0.11, -0.117), (0.0, -0.09, -0.113), (0.044, -0.11, -0.117)), "rust_dark", 0.014)
            sc._armada_mouth(ctx, ((-0.037, -0.113, -0.119), (0.0, -0.107, -0.13), (0.037, -0.113, -0.119)), "rust", 0.018)
            for run in (((-0.172, 0.07), (-0.152, 0.052), (-0.134, 0.028)), ((-0.18, 0.018), (-0.15, -0.002), (-0.118, -0.03)), ((-0.17, -0.02), (-0.135, -0.038), (-0.092, -0.052)), ((-0.155, -0.052), (-0.125, -0.064), (-0.09, -0.074))):
                mb.path([sc._on_skull(ctx, x, z, 0.002) for x, z in run], [min(0.0025, scar / 2) * s, scar * s, min(0.0025, scar / 2) * s], 3, "skin_mid")
        else:
            mb.box(tuple(_at(ctx, 0, -0.205, -0.11)), (0.088 * s, 0.034 * s, 0.032 * s), "rust")


def _rook_crop(ctx, ridge):
    """The hair on top of Rook's head: a dome with a knobbly surface. ridge="curls" checkers the bumps into tight curls,
    "locks" runs them from crown to nape as rows of dreadlocks. Over the face it stops at a straight hairline, high
    enough to leave a forehead; the rows below that tuck inside the skull."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sides, rows = (18, (-12, 8, 26, 46, 66)) if hq else (10, (-12, 26, 56))
    rings = []
    for j, t in enumerate(rows):
        line = t == 26
        below, t, ring = t < 26, math.radians(t), []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            k = 1.0 if (i + (j if ridge == "curls" else 0)) % 2 else (0.93 if hq else 0.95)
            if math.cos(a) > 0.5:
                if below:
                    ring.append(_at(ctx, (0.13 + 0.01 * j) * math.sin(a), 0.04 - (0.13 + 0.01 * j) * math.cos(a), 0.13 + 0.01 * j))
                    continue
                k = 1.0 if line else k
            ring.append(_at(ctx, 0.226 * k * math.cos(t) * math.sin(a), 0.04 - 0.214 * k * math.cos(t) * math.cos(a), 0.07 + 0.196 * k * math.sin(t)))
        rings.append(ring)
    with mb.bound_to("head"):
        mb.loft(rings, ctx.hero.hair, caps=(False, True))


def rook_head(ctx):
    """Rook's everyday head, from his portrait: short tight curls over the shared face."""
    _rook_face(ctx, scar=0.0042)
    _rook_crop(ctx, "curls")


def _rook_solid(mb, rings, color, hidden=None):
    """A closed solid skinned through (bone, points) rings, each following its own bone. Always faces outward, whichever
    way the rings run. color is a swatch or fn(ring_index, side_index). hidden leaves out one side that lies on the body."""
    ids, n = [], len(rings[0][1])
    for bone, points in rings:
        with mb.bound_to(bone):
            ids.append([mb._push(p) for p in points])
    faces = [((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]), color(i, j) if callable(color) else color) for i, (a, b) in enumerate(zip(ids, ids[1:])) for j in range(n)]
    faces += [(tuple(reversed(ids[0])), faces[0][1]), (tuple(ids[-1]), faces[0][1])]
    v = mb.verts
    inside_out = sum(v[f[0]].dot(v[f[k]].cross(v[f[k + 1]])) for f, _ in faces for k in range(1, len(f) - 1)) < 0
    for k, (f, swatch) in enumerate(faces):
        if hidden is not None and k < len(faces) - 2 and k % n == hidden:
            continue
        mb.faces.append((tuple(reversed(f)) if inside_out else f, swatch, False))


def _rook_strip(ctx, run, half, thick, top, edge, bevel=0.009, closed=False):
    """A flat strap through (bone, (point, normal)) stations, bevelled in a second colour. LQ leaves its underside open
    unless closed is set."""
    s, rings = ctx.s, []
    for i, (bone, (p, n)) in enumerate(run):
        side = (run[min(i + 1, len(run) - 1)][1][0] - run[max(i - 1, 0)][1][0]).cross(n).normalized() * s
        n = n * s
        rings.append((bone, [p + side * half - n * 0.006, p + side * (half - bevel) + n * thick, p - side * (half - bevel) + n * thick, p - side * half - n * 0.006]))
    _rook_solid(ctx.mb, rings, lambda _i, j: top if j == 1 else edge, None if ctx.hq or closed else 3)


def _rook_shell(ctx, bone, rows, color, top=None):
    """A fitted body on one bone from (half-width, front depth, back depth, front z, side z, back z) rows, so its top can dip at
    the throat and climb over the shoulders. LQ is turned half a facet, for a flat slab front. color is fn(row, facet
    azimuth). top binds the last ring to another bone, so a waist stretches with the chest instead of poking out when he
    bends. Returns on(az, z, lift) -> (point, normal) on the real faceted surface."""
    s, n, turn, fit = ctx.s, *((16, 0.0, 1.0) if ctx.hq else (8, 0.5, 1.07))
    rings = []
    for rx, front, back, zf, zs, zb in rows:
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + turn) / n
            c = math.cos(a)
            deep, z = (front, zf) if c > 0 else (back, zb)
            ring.append(Vector((rx * fit * math.sin(a), -deep * fit * c, z * c * c + zs * (1 - c * c))))
        rings.append(ring)
    with ctx.mb.bound_to(bone):
        ctx.mb.loft([[p * s for p in ring] for ring in rings], lambda i, j: color(i, abs((j + 0.5 + turn + n / 2) * 360 / n % 360 - 180)), caps=(ctx.hq, ctx.hq))
        if top:
            ctx.mb.vert_bones[-n:] = [top] * n

    def at(az, z):
        u = (az / 360 * n - turn) % n
        k = int(u)
        column = [r[k].lerp(r[(k + 1) % n], u - k) for r in rings]
        z = max(column[0].z, min(column[-1].z, z))
        i = next((i for i in range(len(column) - 1) if z <= column[i + 1].z), len(column) - 2)
        return column[i].lerp(column[i + 1], (z - column[i].z) / (column[i + 1].z - column[i].z))

    def on(az, z, lift=0.0):
        normal = (at(az + 12, z) - at(az - 12, z)).cross(at(az, z + 0.03) - at(az, z - 0.03)).normalized()
        return (at(az, z) + normal * lift) * s, normal
    return on


def rook_vest(ctx):
    """Rook's everyday clothes, from his portrait: a navy sleeveless vest with a tall open collar over a bare chest, wide
    leather straps crossed at the back, and a leather tool apron with a split skirt."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, trim = ctx.hero.skin, "cloth_blue"
    up = lambda lift: lift if hq else lift + 0.01

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def spot(sign, x, y, z, *n):
        return p(sign * x, y, z), Vector((sign * n[0], n[1], n[2])).normalized()

    def stud(at, out, r=0.015):
        _rook_stud(mb, at, out, [(r * s, -0.004 * s), (r * 0.55 * s, 0.011 * s)], 5 if hq else 4, "brass")

    def buckle(at, wide, tall, strap, prong=True):
        with mb.xf(sc._scrap_facing(ctx, at, (at.x, at.y, 0))):
            mb.box((0, 0, 0), (wide, tall, 0.022), "iron_light")
            mb.box((0, 0, 0.003), (wide * 0.68, tall * 0.62, 0.022), strap)
            if hq and prong:
                mb.box((wide * 0.06, 0, 0.012), (wide * 0.84, tall * 0.09, 0.016), "iron")

    # ---- The vest: a slab of chest, open at the throat, climbing over the shoulders to the collar.
    rows = [(0.338, 0.268, 0.255, 1.045, 1.045, 1.045), (0.394, 0.286, 0.272, 1.14, 1.14, 1.14), (0.42, 0.278, 0.274, 1.235, 1.25, 1.26), (0.345, 0.205, 0.225, 1.305, 1.36, 1.357), (0.2, 0.137, 0.15, 1.355, 1.42, 1.41), (0.085, 0.085, 0.085, 1.39, 1.45, 1.44)]
    if not hq:
        del rows[1]
    bare = {2: 20, 3: 44, 4: 999} if hq else {1: 10, 2: 10, 3: 100}
    on = _rook_shell(ctx, "chest", rows, lambda i, az: skin if az < bare.get(i, -1) else "navy")
    waist = [(0.302, 0.268, 0.25, 0.922, 0.922, 0.922), (0.316, 0.27, 0.25, 1.0, 1.0, 1.0), (0.342, 0.266, 0.255, 1.09, 1.09, 1.09)]
    low = _rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: "navy", "chest")

    # The collar stands up round the back and folds out at the front into two lapels that run down to the neckline.
    half = [((0.2, 0, 1.41), (0.262, 0, 1.48)), ((0.19, -0.115, 1.375), (0.258, -0.16, 1.478)), ((0.166, -0.172, 1.335), (0.262, -0.226, 1.442)), ((0.15, -0.232, 1.285), (0.222, -0.243, 1.315)), ((0.148, -0.278, 1.218), (0.178, -0.274, 1.232))]
    if hq:
        half.insert(0, ((0.135, 0.11, 1.405), (0.187, 0.182, 1.487)))
    half.insert(0, ((0, 0.148, 1.4), (0, 0.256, 1.49)))
    columns = []
    for (x0, y0, z0), (x1, y1, z1) in half:
        inner = [Vector((x, y, 0)).normalized() * -0.019 for x, y in ((x1, y1), (x0, y0))]
        columns.append([Vector((x0, y0, z0)), Vector((x1, y1, z1)), Vector((x1, y1, z1)) + inner[0], Vector((x0, y0, z0)) + inner[1]])
    flip = Vector((-1, 1, 1))
    ring = [[q * flip for q in c] for c in columns[:0:-1]] + columns
    _rook_solid(mb, [("chest", [q * s for q in c]) for c in ring], lambda _i, j: trim if j == 1 else "navy")
    if hq:
        _rook_strip(ctx, [("chest", on(az, 1.222, 0.004)) for az in (-26, -13, 0, 13, 26)], 0.013, 0.01, "navy", trim)

    # ---- The apron bib, with the belt across it.
    bib = [("chest", on, 1.165, 38), ("chest", on, 1.085, 37), ("spine", low, 1.02, 38), ("spine", low, 0.926, 41)]
    if not hq:
        del bib[2]
    rings = []
    for bone, face, z, az in bib:
        across = [-az, -az / 2, 0, az / 2, az] if hq else [-az, -22.5, 22.5, az]
        rings.append((bone, [face(a, z, up(0.013))[0] for a in across] + [face(a, z, -0.008)[0] for a in (az, -az)]))
    _rook_solid(mb, rings, lambda _i, j: "leather" if j < (4 if hq else 3) else "wood_mid")
    wide = (-37, -18, 0, 18, 37) if hq else (-37, -22.5, 22.5, 37)
    _rook_strip(ctx, [("chest", on(az, 1.092, up(0.013))) for az in (wide if hq else wide[1:3])], 0.02 if hq else 0.022, 0.009, "leather_dark", "leather_dark", 0.004)
    _rook_strip(ctx, [("spine", low(az, 0.995, up(0.032))) for az in wide], 0.022 if hq else 0.026, 0.009, "leather_dark", "leather_dark", 0.004)
    with mb.bound_to("chest"):
        buckle(on(0, 1.092, up(0.026))[0], 0.1, 0.078, "leather_dark")

    # Tools, tucked behind the loops: a wrench each side of the buckle and plain shafts outside them.
    def tool(az, roll=0.0):
        a, b = low(az, 0.965, up(0.028))[0], on(az, 1.13, up(0.029))[0]
        y = (b - a).normalized()
        x = y.cross(Vector((math.sin(math.radians(az)), -math.cos(math.radians(az)), 0))).normalized()
        m = Matrix((x, y, x.cross(y))).transposed().to_4x4()
        return mb.xf(Matrix.Translation((a + b) / 2) @ m @ Matrix.Rotation(math.radians(roll), 4, "Z") @ Matrix.Scale(s, 4))

    wrench = [(-0.011, -0.09), (0.011, -0.09), (0.011, 0.03), (0.036, 0.055), (0.034, 0.093), (0.014, 0.107), (0.012, 0.07), (-0.012, 0.07), (-0.014, 0.107), (-0.034, 0.093), (-0.036, 0.055), (-0.011, 0.03)]
    grow = 1.0
    if not hq:
        grow, wrench = 1.2, wrench[:3] + [(0.036, 0.06), (0.028, 0.107), (0.01, 0.068), (-0.01, 0.068), (-0.028, 0.107), (-0.036, 0.06)] + wrench[-1:]
    with mb.bound_to("spine"):
        for az, roll in ((-16.5, 5), (17, -5)):
            with tool(az, roll):
                mb.plate([(x * grow, y, 0) for x, y in wrench], 0.013, "silver")
        for az, r, top, color in ((-29, 0.017, 0.07, "iron_light"), (26.5, 0.009, 0.085, "silver"), (33, 0.014, 0.055, "iron_light")) if hq else ((32, 0.019, 0.06, "iron_light"),):
            with tool(az):
                mb.box((0, (top - 0.08) / 2, 0), (2 * r, top + 0.08, 0.015), color)
                if hq:
                    mb.box((0, top - 0.006, 0), (2 * r + 0.007, 0.016, 0.019), color)
        if hq:
            at, out = low(0, 0.99, 0.02)
            with mb.xf(sc._scrap_facing(ctx, at, (0, -1, 0))):
                mb.box((0, -0.004, 0), (0.096, 0.082, 0.034), "leather")
                mb.box((0, 0.022, 0.012), (0.104, 0.038, 0.02), "leather_dark")
            stud(at + p(0, -0.021, 0.018), out, 0.01)

    # ---- Straps over both shoulders, crossed at the back; armhole rims; shoulder tabs.
    for sign in (1, -1):
        cross = 0.006 if sign > 0 else 0.02
        front = [on(sign * 30, 1.128, up(0.02)), on(sign * 31, 1.175, up(0.018)), on(sign * 36, 1.245, up(0.006))]
        over = [spot(sign, 0.27, -0.155, 1.33, 0.1, -0.75, 0.64), spot(sign, 0.272, -0.095, 1.386, 0, -0.5, 0.87), spot(sign, 0.268, 0, 1.411, 0, 0, 1), spot(sign, 0.262, 0.095, 1.394, 0, 0.5, 0.87), spot(sign, 0.245, 0.178 if hq else 0.19, 1.348, 0, 0.75, 0.65)]
        back = [on(sign * 153, 1.25, up(0.01)), on(180, 1.15, up(cross)), on(sign * -160, 1.07, up(cross))]
        if not hq:
            front, over, back = [front[0], front[2]], [over[1], over[2], over[4]], back[:2]
        run = [("chest", q) for q in front + over + back] + [("spine", low(sign * -152, 0.93, up(0.012)))]
        _rook_strip(ctx, run, 0.037 if hq else 0.042, 0.012, "leather", "wood_mid" if hq else "leather", 0.007)
        with mb.bound_to("chest"):
            buckle(on(sign * 31.5, 1.188, up(0.03))[0], 0.1, 0.054, "leather", False)
            stud(*on(sign * 21, 1.2, up(0.004)), 0.016 if hq else 0.02)
            if hq:
                stud(*on(sign * 30, 1.145, 0.033))
                stud(*on(sign * 35, 1.236, 0.019))
            for i in (-2, -3) if hq else (-3,):
                a, b, *_ = columns[i]
                c = columns[i - 1]
                out = (b - a).cross((c[0] + c[1]) - (a + b)).normalized()
                stud((a + b) / 2 * flip * s if sign < 0 else (a + b) / 2 * s, (out if out.y < 0 else -out) * (flip if sign < 0 else Vector((1, 1, 1))), 0.013 if hq else 0.018)
        deep = 0.16 if hq else 0.178
        rim = [spot(sign, 0.318, 0, 1.417, 0.3, 0, 0.95), spot(sign, 0.318, -0.09, 1.4, 0.2, -0.5, 0.84), spot(sign, 0.32, -deep, 1.328, 0.3, -0.8, 0.5), on(sign * 52, 1.25, up(0.007)), on(sign * 54, 1.17, 0.006), on(sign * 68, 1.1, 0.005), on(sign * 90, 1.085, 0.005)]
        rim += [on(sign * 112, 1.1, 0.005), on(sign * 126, 1.17, 0.006), on(sign * 128, 1.25, up(0.007)), spot(sign, 0.32, deep, 1.328, 0.3, 0.8, 0.5), spot(sign, 0.318, 0.09, 1.4, 0.2, 0.5, 0.84), rim[0]]
        if not hq:
            rim = [rim[k] for k in (0, 2, 3, 9, 10, 0)]
        _rook_strip(ctx, [("chest", q) for q in rim], 0.019 if hq else 0.022, 0.013, "navy", trim if hq else "navy", 0.008)
        tab = [spot(sign, 0.222, 0, 1.43, -0.05, 0, 1), spot(sign, 0.325, 0, 1.431, 0.12, 0, 1), spot(sign, 0.402, 0, 1.407, 0.4, 0, 1)]
        _rook_strip(ctx, [("chest", q) for q in tab], 0.052, 0.014, "navy", trim, closed=True)
        with mb.bound_to("chest"):
            for x, z in ((0.268, 1.443), (0.362, 1.432)):
                stud(p(sign * x, 0, z), Vector((sign * (x - 0.26) * 2.5, 0, 1)), 0.015 if hq else 0.02)

    # ---- Below the belt: an iron buckle, and the apron's skirt, split so that each half rides its own thigh.
    with mb.bound_to("hips"):
        buckle(p(0, -0.288 if hq else -0.262, 0.905), 0.11, 0.084, "leather_dark")
    for side, sign in (("L", 1), ("R", -1)):
        flap = [("hips", 0.89, 0.25 if hq else 0.225, 0), (f"thigh.{side}", 0.745, 0.262, 0), (f"thigh.{side}", 0.6, 0.246, 0.03)]
        across = ((0.01, 1.0), (0.1, 0.99), (0.19, 0.86), (0.262, 0.6)) if hq else ((0.01, 1.0), (0.15, 0.96), (0.262, 0.6))
        rings = []
        for bone, z, y, lift in flap:
            outer = [p(sign * x, -y * k, z + (lift if x > 0.2 else 0)) for x, k in across]
            rings.append((bone, outer + [outer[-1] + p(-sign * 0.012, 0.014, 0), outer[0] + p(0, 0.016, 0)]))
        _rook_solid(mb, rings, lambda _i, j: "leather" if j < len(across) - 1 else "wood_mid")

    # ---- Boots: a turned-down cuff, and a buckled strap round the ankle.
    if hq:
        sc._armada_cuffs(ctx, "shin", [(0.137, -0.006), (0.154, 0.01), (0.147, 0.085), (0.126, 0.096), (0.085, 0.07)], "leather", ((0.127, 0.2, 0.034),), "leather")
    else:  # Four-sided and square to the leg, whose corners would poke through any other shape.
        for side in ("L", "R"):
            knee, ankle = (Vector(q) for q in ctx.joints[f"shin.{side}"][:2])
            down = (ankle - knee).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(knee - down * 0.022, knee + down * 0.08, 0.166 * s, 0.154 * s, sides=4, color="leather")
    if hq:
        for side in ("L", "R"):
            knee, ankle = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            with mb.bound_to(f"shin.{side}"):
                mb.box(tuple(knee + (ankle - knee).normalized() * 0.217 * s + p(0, -0.124, 0)), (0.056 * s, 0.018 * s, 0.05 * s), "iron_light")


def _rook_locks(ctx):
    """Thick dreadlocks with copper rings, hanging round the back of the head and in front of both ears."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        for k, az in enumerate((62, 88, 112, 135, 158, 180, 202, 225, 248, 272, 298) if hq else (66, 110, 150, 210, 250, 294)):
            a = math.radians(az)
            x, y = math.sin(a), -math.cos(a)
            front = az < 70 or az > 290
            drop = (0.27 if front else 0.3) + 0.03 * math.sin(k * 2.3)
            pts = [_at(ctx, 0.2 * x, 0.04 + 0.19 * y, 0.08), _at(ctx, 0.238 * x, 0.04 + 0.226 * y, -0.03), _at(ctx, 0.25 * x, 0.04 + 0.25 * y, -drop)]
            mb.path(pts, [0.03 * s, 0.031 * s, 0.017 * s], 5 if hq else 3, ctx.hero.hair)
            if hq:
                u = 0.3 + 0.4 * (k % 3) / 2
                mb.tube(pts[1].lerp(pts[2], u), pts[1].lerp(pts[2], u + 0.12), 0.032 * s, sides=5, color="rust")


def _rook_visor(ctx):
    """A riveted welder's visor pushed up on the forehead, clear of the brows, on a strap round the head."""
    sc, mb, s, hq = _sc(), ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        with mb.xf(Matrix.Translation(_at(ctx, 0, -0.178, 0.178)) @ Matrix.Rotation(math.radians(-16), 4, "X")):
            mb.box((0, 0, 0), (0.31 * s, 0.075 * s, 0.115 * s), "iron")
            if hq:
                mb.box((0, -0.04 * s, 0.004 * s), (0.25 * s, 0.03 * s, 0.062 * s), "abyss")
            mb.box((0, -0.05 * s, 0.004 * s), (0.21 * s, 0.03 * s, 0.032 * s), "ember")
            if hq:
                for x in (-0.135, -0.045, 0.045, 0.135):
                    for z in (-0.045, 0.047):
                        mb.box((x * s, -0.039 * s, z * s), (0.014 * s, 0.01 * s, 0.014 * s), "iron_light")
        if hq:
            run = [math.radians(a) for a in (38, 65, 95, 130, 180, 230, 265, 295, 322)]
            mb.path([_at(ctx, 0.228 * math.sin(a), 0.04 - 0.216 * math.cos(a), 0.15 - 0.02 * (1 - math.cos(a))) for a in run], [0.017 * s] * len(run), 4, "iron")


def _rook_shako(ctx):
    """The grandest hat in the line: a flared navy shako with a wide ornate gold band, a gold crown band, a shield and
    laurel badge, a fan of gold feathers and a gold-edged peak."""
    sc, mb, s, hq = _sc(), ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        rows = [(0.214, 0.146), (0.229, 0.15), (0.232, 0.236), (0.221, 0.243), (0.266, 0.43), (0.28, 0.436), (0.286, 0.49), (0.264, 0.502)] if hq else [(0.224, 0.146), (0.236, 0.24), (0.268, 0.425), (0.292, 0.43), (0.294, 0.5)]
        colors = ("gold_dark", "gold", "gold_dark", "navy", "gold_dark", "gold", "gold") if hq else ("gold", "navy", "gold", "gold")
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4)):
            mb.lathe(rows, 12 if hq else 8, lambda i, _j: colors[i], smooth=False, caps=(False, True), phase=-math.pi / 2)
        sc._armada_peak(ctx, 0.217, 0.16, 0.1, 0.022)
        if hq:
            rim = []
            for k in range(9):
                az = -76 + 19 * k
                a, far = math.radians(az), math.sqrt(1 - (az / 84) ** 2)
                rim.append(_at(ctx, (0.217 + 0.1 * far) * math.sin(a), -(0.217 + 0.1 * far) * math.cos(a), 0.153 - 0.022 * far))
            mb.path(rim, [0.0095 * s] * 9, 3, "gold")
            for az in (-75, -45, -15, 15, 45, 75):  # Lozenges set into the band.
                a = math.radians(az)
                with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0.221 * math.sin(a), -0.221 * math.cos(a), 0.193), (math.sin(a), -math.cos(a), 0)) @ Matrix.Diagonal((1.5, 1, 1, 1))):
                    mb.lathe([(0.032, 0.0), (0.012, 0.014)], 4, "gold_dark", smooth=False, caps=(False, True))

        # The badge.
        half = [(0.0, -1.0), (0.62, -0.55), (0.92, 0.1), (0.95, 0.8), (0.45, 0.78)] if hq else [(0.0, -1.0), (0.9, -0.2), (0.9, 0.85)]
        shield = half + ([(0.0, 1.0)] if hq else []) + [(-x, y) for x, y in half[:0:-1]]
        with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0, -0.257, 0.325), (0, -1, -0.22))):
            if hq:
                mb.loft([[(x * 0.056 * k, y * 0.078 * k, z) for x, y in shield] for k, z in ((1.0, -0.016), (0.92, 0.016), (0.68, 0.008))], lambda i, _j: "gold" if i == 0 else "gold_dark")
                for sign in (1, -1):
                    for k in range(4):
                        a = math.radians(36 + 33 * k)
                        at = Vector((sign * 0.072 * math.sin(a), -0.01 - 0.08 * math.cos(a), 0.0))
                        way = Vector((sign * (math.cos(a) + 0.75 * math.sin(a)), math.sin(a) - 0.4 * math.cos(a), 0.12)).normalized()
                        mb.tube(at - way * 0.022, at + way * 0.04, 0.025, 0.003, sides=3, color="gold" if k % 2 else "gold_dark")
            else:
                mb.lathe([(0.1, -0.02), (0.09, 0.012)], 6, "gold_dark", smooth=False, caps=(False, True))
                mb.loft([[(x * 0.062 * k, y * 0.08 * k, z) for x, y in shield] for k, z in ((1.0, 0.0), (0.75, 0.036))], "gold")

        # The plume: feathers fanned out behind the badge.
        fan = [(-60, 0.18, "gold_dark"), (60, 0.18, "gold_dark"), (-22, 0.28, "gold_dark"), (22, 0.28, "gold_dark"), (-41, 0.235, "gold"), (41, 0.235, "gold"), (0, 0.31, "gold")] if hq else [(-34, 0.32, "gold_dark"), (34, 0.32, "gold_dark"), (0, 0.32, "gold")]
        behind = _at(ctx, 0, 2.0, 0.5)
        for angle, length, color in fan:
            a, y = math.radians(angle), -0.288 if color == "gold" else -0.272
            control = [(math.sin(a) * length * t * (1 + 0.2 * t), y + 0.03 * t * t, 0.42 + math.cos(a) * length * t - 0.05 * abs(math.sin(a)) * t * t, r) for t, r in ((0, 0.018), (0.4, 0.036), (0.76, 0.04), (1, 0.006))]
            if hq:
                sc._cr_strand(ctx, control, 4, 0.022, color, behind)
            else:
                sc._cr_strand(ctx, [(x, y, z, r * 1.7) for x, y, z, r in (control[0], control[2], control[3])], 3, 0.03, color, behind)


def _rook_pauldrons(ctx):
    """Riveted steel domes over a second plate, bristling with short spikes. They turn with the arms, and the spikes stay
    off the inner side, where his musket passes."""
    sc, mb, s, hq = _sc(), ctx.mb, ctx.s, ctx.hq
    k = 8 if hq else 6
    dome = [(0.055, 0.15), (0.128, 0.118), (0.172, 0.056), (0.182, 0.004), (0.194, 0.0), (0.192, -0.034)] if hq else [(0.085, 0.145), (0.178, 0.05), (0.2, 0.0), (0.2, -0.045)]
    # (polar angle from the dome's top, angle round it): 90 is up and in towards his neck, 270 out and down.
    spikes = ((24, 45), (24, 135), (30, 270), (64, 205), (64, 335)) if hq else ((20, 90), (36, 270), (58, 205))
    for side, sign in (("L", 1), ("R", -1)):
        arm, tilt = f"upper_arm.{side}", math.radians(50)
        axis = Vector((sign * math.cos(tilt), 0, math.sin(tilt)))
        with mb.bound_to(arm):
            with mb.xf(Matrix.Translation(Vector((sign * 0.395, 0, 1.283)) * s) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)):
                mb.lathe(dome, k, lambda i, _j: "gold" if i >= len(dome) - (3 if hq else 2) else "iron_light", smooth=False, caps=(True, False), phase=math.pi / k)
                for polar, turn in spikes:
                    if sign < 0:  # Mirror front to back, so both shoulders show the same spikes from the front.
                        turn = 180 - turn
                    a, b = math.radians(polar), math.radians(turn)
                    way = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
                    at = Vector((way.x * 0.178, way.y * 0.178, way.z * 0.148))
                    _rook_stud(mb, at, way, [(0.032, -0.02), (0.003, 0.08)] if hq else [(0.046, -0.025), (0.003, 0.105)], 5 if hq else 3, "silver", cap=False)
                for j in range(5) if hq else ():  # Along the front of the rim, and round to the outside.
                    b = math.radians((180 if sign > 0 else 0) + sign * (-22.5 + 45 * j))
                    out = Vector((math.cos(b), math.sin(b), 0))
                    _rook_stud(mb, out * 0.177 + Vector((0, 0, -0.017)), out, [(0.014, 0.0), (0.007, 0.012)], 4, "gold_dark")
            with mb.xf(sc._scrap_along(ctx, arm)):
                lame = [(0.15, 0.07), (0.17, 0.142), (0.178, 0.146), (0.177, 0.168)] if hq else [(0.158, 0.07), (0.178, 0.128), (0.182, 0.18)]
                mb.lathe(lame, k, lambda i, _j: "gold" if i > 0 else "iron_light", smooth=False, caps=(False, True))


def rook_armada(ctx):
    """Rook: Gilded Armada artillerist. A gilded, riveted cuirass under wide white cross-belts, spiked steel pauldrons, a navy
    coat with an open standing collar, a powder flask and cartridge pouch at his left hip, and the grandest shako in the line."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def rivet(at, out, r=0.014):
        _rook_stud(mb, at, out, [(r * s, 0.0), (r * 0.5 * s, 0.012 * s)], 4, "gold_dark")

    # ---- The cuirass: a ridged, swelling breast, drawn in and flared again at the waist.
    chest = [(0.325, 0.268, 1.045), (0.385, 0.304, 1.15), (0.41, 0.278, 1.262), (0.325, 0.214, 1.342), (0.18, 0.156, 1.385)] if hq else [(0.33, 0.276, 1.045), (0.415, 0.312, 1.2), (0.335, 0.222, 1.34), (0.185, 0.16, 1.385)]
    spine = [(0.332, 0.296, 0.912), (0.336, 0.3, 0.95), (0.306, 0.262, 0.992), (0.318, 0.265, 1.085)] if hq else [(0.345, 0.31, 0.91), (0.34, 0.304, 0.96), (0.31, 0.258, 1.11)]
    on = sc._armada_shell(ctx, "chest", chest, lambda i, az: "gold" if i == (2 if hq else 1) and 22 < az < 46 else "brass", 0.024)
    low = sc._armada_shell(ctx, "spine", spine, lambda i, _az: "gold" if i == 0 else "brass", 0.018)
    lift = 0.003 if hq else 0.012
    neck = lambda az: 1.362 - 0.062 * max(0.0, math.cos(math.radians(az))) ** 2
    with mb.bound_to("chest"):
        sc._armada_strap(ctx, [on(az, neck(az), lift) for az in ((-90, -67.5, -45, -22.5, 0, 22.5, 45, 67.5, 90) if hq else (-90, -45, 0, 45, 90))], 0.02 if hq else 0.023, 0.011, "gold", "gold", 0.007)
        # The bare throat inside it.
        sc._cr_sheet(ctx, [[on(az, z, 0.005 if hq else 0.021)[0] for z in ((1.385, 1.341, neck(az)) if hq else (1.385, neck(az)))] for az in ((-45, -22.5, 0, 22.5, 45) if hq else (-45, 0, 45))], ctx.hero.skin)
        if hq:
            with mb.xf(Matrix.Diagonal((1.1, 1, 1, 1)) @ Matrix.Scale(s, 4)):
                mb.lathe([(0.15, 1.375), (0.085, 1.404)], 8, ctx.hero.skin, smooth=False, caps=(False, True))
            for az in (-34, -12, 12, 34):
                rivet(*on(az, neck(az), 0.012))
            for sign in (1, -1):  # Round the arms.
                run = [(57, 1.335), (52, 1.262), (55, 1.17), (68, 1.1), (112, 1.1), (125, 1.17), (128, 1.262), (123, 1.335)]
                sc._armada_strap(ctx, [on(sign * az, z, lift) for az, z in run], 0.018, 0.01, "gold", "gold", 0.006)
                for az, z in ((53, 1.225), (60, 1.142)):
                    rivet(*on(sign * az, z, 0.011))
    if hq:
        with mb.bound_to("spine"):
            for k in range(4):
                at, out = low(-67.5 + 45 * k, 0.93, 0.0)
                rivet(at, out, 0.013)

    # ---- Cross-belts: from each hip, over the breast and the far shoulder and down the back, meeting at a plate.
    over = [(-50, 0.965), (-27, 1.025), (-12, 1.095), (0, 1.15), (14, 1.21), (30, 1.275), (52, 1.333), (90, 1.366)]
    if hq:
        over[6:7] = [(43, 1.314), (64, 1.35)]
    over += [(180 - az, z) for az, z in over[-2::-1]]
    for sign in (1, -1):
        up = (0.008 if hq else 0.018) + ((0.01 if hq else 0.015) if sign > 0 else 0.0)
        # Lifted over the neck rim at the shoulder, and over the breastplate's edge at the waist.
        _rook_belt(ctx, [("chest", on(sign * az, z, up + 0.012 * (z > 1.26))) if z > 1.05 else ("spine", low(sign * az, z, up + 0.012 * (z > 1.0))) for az, z in over], 0.05 if hq else 0.056)
    with mb.bound_to("chest"):
        at, out = on(0, 1.15, 0.03 if hq else 0.046)
        with mb.xf(sc._scrap_facing(ctx, at, out)):
            mb.box((0, 0, 0), (0.105, 0.115, 0.03), "gold", top_scale=0.82)
            if hq:  # A bursting shell: the gunner's badge.
                mb.lathe([(0.031, 0.012), (0.02, 0.032)], 7, "gold_dark", smooth=False, caps=(False, True))
                mb.tube((0, 0.016, 0.02), (0, 0.05, 0.02), 0.015, 0.003, sides=4, color="gold_dark")
    sc._armada_collar(ctx, (0.18, 1.366), (0.24, 1.455), 40, "navy", "gold", "navy", 0.03)
    _rook_pauldrons(ctx)

    # ---- Deep gold-ringed cuffs, and tall boots shaped to the calf.
    sc._armada_cuffs(ctx, "lower_arm", [(0.1, 0.086), (0.127, 0.09), (0.125, 0.124), (0.117, 0.128), (0.113, 0.222)] if hq else [(0.14, 0.08), (0.14, 0.125), (0.124, 0.235)], lambda i, _j: "gold" if i == (1 if hq else 0) else "navy")
    sc._armada_cuffs(ctx, "shin", [(0.152, -0.01), (0.16, 0.085), (0.133, 0.21), (0.121, 0.298)] if hq else [(0.162, -0.01), (0.135, 0.285)], "navy", ((0.166, -0.022, 0.042),) if hq else ((0.176, -0.025, 0.055),))

    # ---- Trousers, belt and the gunner's kit at his left hip.
    with mb.bound_to("hips"):
        n = 12 if hq else 8
        ring = lambda rx, ry, z: [p(rx * math.sin(2 * math.pi * k / n), -ry * math.cos(2 * math.pi * k / n), z) for k in range(n)]
        if hq:
            mb.loft([ring(0.3, 0.24, 0.755), ring(0.312, 0.274, 0.86)], ctx.hero.legs, caps=(True, False))
        mb.loft([ring(0.328, 0.294, 0.848), ring(0.328, 0.294, 0.922)], "leather_dark", caps=(True, False))
        mb.box(p(0, -0.302, 0.884), (0.115 * s, 0.034 * s, 0.09 * s), "gold")
        if hq:
            mb.box(p(0, -0.318, 0.884), (0.066 * s, 0.014 * s, 0.045 * s), "leather_dark")
            with mb.xf(Matrix.Translation(p(0.282, -0.205, 0.905)) @ Matrix.Rotation(math.radians(-10), 4, "Y") @ Matrix.Scale(s, 4)):
                mb.lathe([(0.022, 0.0), (0.02, -0.037), (0.055, -0.09), (0.035, -0.153)], 7, lambda i, _j: "gold" if i == 0 else "brass", smooth=False)
        with mb.xf(sc._scrap_facing(ctx, p(0.285, 0.185, 0.835), (0.8, 0.6, 0.0))):
            mb.box((0, 0, 0.02), (0.15, 0.13, 0.08), "leather")
            if hq:
                mb.box((0, 0.026, 0.036), (0.164, 0.09, 0.07), "leather_dark")
                mb.box((0, -0.006, 0.074), (0.04, 0.036, 0.014), "gold")

    _rook_face(ctx)
    _rook_shako(ctx)


def _rook_shed(mb, bones, belt):
    """Drops the base body drawn so far on these bones, and its belt (two swatches on the hips), for an outfit that redraws
    them outright. Saves hidden triangles."""
    kept = [f for f in mb.faces if mb.vert_bones[f[0][0]] not in bones and not (mb.vert_bones[f[0][0]] == "hips" and f[1] in belt)]
    used = sorted({i for f in kept for i in f[0]})
    new = {old: i for i, old in enumerate(used)}
    mb.verts, mb.vert_bones = [mb.verts[i] for i in used], [mb.vert_bones[i] for i in used]
    mb.faces = [(tuple(new[i] for i in ids), swatch, smooth) for ids, swatch, smooth in kept]


def _rook_chain(ctx, run, pitch=0.074):
    """A chain laid along closely spaced (bone, (point, normal)) stations. HQ has separate links, lying flat and on edge by
    turns. The link where the bones change stretches between them, so the chain never parts. LQ is one strip pinched between its links, wide pale ones and narrow dark ones by turns."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    pitch = (pitch if hq else 0.05) * s
    beads, left = [run[0]], pitch
    for (bone, (a, na)), (_, (b, nb)) in zip(run, run[1:]):
        gap, done = (b - a).length, 0.0
        while gap - done >= left:
            done += left
            left = pitch
            beads.append((bone, (a.lerp(b, done / gap), na.lerp(nb, done / gap).normalized())))
        left -= gap - done
    rings = []
    for i, (bone, (at, n)) in enumerate(beads):
        t = (beads[min(i + 1, len(beads) - 1)][1][0] - beads[max(i - 1, 0)][1][0]).normalized()
        b = t.cross(n).normalized()
        n = b.cross(t)
        ahead = beads[min(i + 1, len(beads) - 1)][0]
        if not hq:
            half, tall = ((0.008, 0.006), (0.036, 0.016), (0.008, 0.006), (0.019, 0.026))[i % 4]
            rings.append((bone, [at + (b * half - n * 0.012) * s, at + n * tall * s, at - (b * half + n * 0.012) * s]))
        elif i % 2:
            corners = [(b * x + n * y) * s for x, y in ((0.0085, -0.015), (0.0085, 0.015), (-0.0085, 0.015), (-0.0085, -0.015))]
            _rook_solid(mb, [(end, [at + t * k * s + c for c in corners]) for end, k in ((bone, -0.05), (ahead, 0.05))], "iron", 3)
        else:
            ids = []
            for x, y in ((0.047, 0), (0.025, 0.023), (-0.025, 0.023), (-0.047, 0), (-0.025, -0.023), (0.025, -0.023)):
                out = (t * x * 0.5 + b * y).normalized()
                mid = at + (t * x + b * y) * s
                with mb.bound_to(ahead if x > 0 else bone):
                    ids.append([mb._push(q) for q in (mid + out * 0.012 * s, mid + (n * 0.012 - out * 0.007) * s, mid - (n * 0.011 + out * 0.007) * s)])
            for k in range(6):
                a, c = ids[k], ids[(k + 1) % 6]
                mb.faces += [((a[j], a[(j + 1) % 3], c[(j + 1) % 3], c[j]), "iron_light", False) for j in range(2)]  # The underside, on his chest, stays open.
    if not hq:
        _rook_solid(mb, rings, lambda i, _j: "iron" if i % 4 > 1 else "iron_light", 2)


def _rook_stack(ctx):
    """The furnace on his left shoulder: a riveted iron plate over the muscle, a lower lame, and a flanged smokestack with
    fire in its mouth. All on the chest, so it stays put, clear of his locks, when the arm swings."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    shoulder, elbow = (Vector(q) for q in ctx.joints["upper_arm.L"][:2])
    hub = shoulder.lerp(elbow, 0.1)

    def at(fore, down, r):
        a, b = math.radians(fore), math.radians(down)
        return hub + Vector((math.sin(b), max(math.cos(b), 0.74) * math.sin(a), math.cos(b) * math.cos(a))) * r * s

    def lame(sweep, outer, wall):
        inner = [(d, r - wall) for d, r in (outer[-1], outer[0])]
        _rook_solid(mb, [("chest", [at(a, d, r) for d, r in outer + inner]) for a in sweep], lambda _i, j: "iron" if j < len(outer) - 1 else "iron_light")

    if hq:
        lame((-56, -20, 20, 56), [(60, 0.187), (82, 0.2), (104, 0.214)], 0.02)
    lame((-63, -24, 24, 63), [(-14, 0.199), (26, 0.206), (66, 0.21)] if hq else [(-14, 0.2), (36, 0.208), (88, 0.216)], 0.024)
    with mb.bound_to("chest"):
        for a, d, r in ((-54, -4, 0.2), (-55, 28, 0.206), (-55, 57, 0.208), (4, 58, 0.209), (-44, 94, 0.207)) if hq else ((-50, 46, 0.205),):
            q = at(a, d, r - 0.004 if hq else r - 0.002)
            _rook_stud(mb, q, q - hub, [(0.015 * s, -0.006 * s), (0.008 * s, 0.012 * s)] if hq else [(0.022 * s, -0.012 * s), (0.012 * s, 0.014 * s)], 4, "iron_light")
        with mb.xf(Matrix.Translation(hub) @ Matrix.Rotation(math.radians(13), 4, "Y") @ Matrix.Scale(s, 4)):
            rows = [(0.1, 0.17, "iron"), (0.1, 0.216, "iron_light"), (0.08, 0.222, "iron"), (0.086, 0.28, "iron_light"), (0.067, 0.292, "iron"), (0.065, 0.42, "rust_dark"), (0.086, 0.436, "iron"), (0.088, 0.49, "iron_light"), (0.066, 0.497, "")]
            if not hq:
                rows = [(0.105, 0.17, "iron"), (0.095, 0.27, "iron_light"), (0.07, 0.285, "iron"), (0.067, 0.42, "iron_light"), (0.092, 0.435, "iron"), (0.09, 0.495, "")]
            n = 8 if hq else 6
            mb.loft([[(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)] for r, z, _ in rows], lambda i, _j: rows[i][2])
            mb.lathe([(0.064, 0.485), (0.048, 0.512)] if hq else [(0.07, 0.48), (0.055, 0.512)], n, "ember", smooth=False)
            for x, y, r, tip, color in ((0.0, 0.012, 0.04, (0.012, 0.02, 0.635), "ember"), (-0.026, -0.012, 0.028, (-0.05, -0.016, 0.58), "ember"), (0.024, -0.02, 0.026, (0.046, -0.026, 0.568), "ember")) if hq else ((0.0, 0.0, 0.05, (0.0, 0.0, 0.63), "ember"),):
                mb.tube((x, y, 0.5), tip, r, 0.003, sides=4 if hq and r > 0.03 else 3, color=color)


def rook_foundry(ctx):
    """Rook the furnace stoker, from his portrait: ringed locks and a welder's visor, a bare and massive chest, a scorched
    leather apron on buckled straps, a chain slung across it, and a burning smokestack on his left shoulder. The iron_arm
    feature gives him the crane arm; this joins it to the shoulder."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, dark, worn = ctx.hero.skin, "leather_dark", "leather"
    up = lambda lift: lift if hq else lift + 0.01
    _rook_shed(mb, ("chest", "spine", "shin.L", "shin.R", "foot.L", "foot.R", "upper_arm.L"), (ctx.hero.belt, "brass"))
    _rook_face(ctx, beard="circle", scar=0.0042)
    _rook_crop(ctx, "locks")
    _rook_locks(ctx)
    _rook_visor(ctx)

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def spot(sign, x, y, z, *n):
        return p(sign * x, y, z), Vector((sign * n[0], n[1], n[2])).normalized()

    def stud(at, out, r=0.015):
        r = r if hq else r * 1.3
        _rook_stud(mb, at, out, [(r * s, -0.004 * s), (r * 0.55 * s, 0.011 * s)], 4, "iron_light")

    def buckle(at, wide, tall, strap):
        with mb.xf(sc._scrap_facing(ctx, at, (at.x, at.y, 0))):
            mb.box((0, 0, 0), (wide, tall, 0.024), "iron_light")
            mb.box((0, 0, 0.004), (wide * 0.68, tall * 0.56, 0.024), strap)

    def turned(rows, caps=(False, False)):
        # A piece turned about the current local Z from (radius, height, swatch of the band above) rows.
        mb.loft([[(r * math.cos(math.tau * k / 7), r * math.sin(math.tau * k / 7), z) for k in range(7)] for r, z, _ in rows], lambda i, _j: rows[i][2], caps=caps)

    # ---- The bare body: the same slab of chest as under his vest, with pecs and collarbones.
    rows = [(0.338, 0.268, 0.255, 1.045, 1.045, 1.045), (0.394, 0.286, 0.272, 1.14, 1.14, 1.14), (0.42, 0.278, 0.274, 1.235, 1.25, 1.26), (0.345, 0.205, 0.225, 1.305, 1.36, 1.357), (0.2, 0.137, 0.15, 1.355, 1.42, 1.41), (0.085, 0.085, 0.085, 1.39, 1.45, 1.44)]
    if not hq:
        del rows[1]
    on = _rook_shell(ctx, "chest", rows, lambda _i, _az: skin)
    if hq:
        del mb.faces[-2]  # Its underside, inside the waist.
    low = _rook_shell(ctx, "spine", [(0.302, 0.268, 0.25, 0.922, 0.922, 0.922), (0.342, 0.266, 0.255, 1.09, 1.09, 1.09)], lambda _i, _az: skin, "chest")
    if hq:
        del mb.faces[-2]  # The waist's underside, inside the belt.
        for sign in (1, -1):
            edge = [(2, 1.19), (3, 1.268), (24, 1.3), (45, 1.285), (47, 1.215), (26, 1.165)]
            crown = [(6, 1.205), (7, 1.254), (24, 1.276), (39, 1.264), (40, 1.222), (25, 1.19)]
            _rook_solid(mb, [("chest", [on(sign * az, z, lift)[0] for az, z in ring]) for ring, lift in ((edge, -0.004), (crown, 0.029))], skin)
            with mb.bound_to("chest"):
                mb.path([on(sign * 12, 1.335)[0], on(sign * 44, 1.368)[0], on(sign * 68, 1.392)[0]], [0.012 * s, 0.016 * s, 0.011 * s], 3, skin)

    # Boulder shoulders and biceps, as in big_guns, but no flesh below his left elbow.
    for side in ("L", "R"):
        shoulder, elbow = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"][:2])
        belly = shoulder.lerp(elbow, 0.55)
        with mb.bound_to(f"upper_arm.{side}"):
            mb.sphere(shoulder.lerp(elbow, 0.1), 0.17 * s, *((8, 4) if hq and side == "R" else (6, 3) if hq or side == "R" else (6, 2)), skin, smooth=hq)
            if hq:
                mb.sphere(belly + p(0, -0.01, 0), (0.132 * s, 0.158 * s, (0.145 if side == "R" else 0.13) * s), 7, 3, skin)
            else:
                mb.sphere(belly + p(0, -0.045, 0), 0.128 * s, 6, 3, skin, smooth=False)

    # ---- The apron's bib, wide enough to wrap his ribs, with a riveted pocket.
    bib = [("chest", on, 1.178, 38), ("chest", on, 1.1, 47), ("spine", low, 1.0, 52), ("spine", low, 0.93, 54)]
    if not hq:
        del bib[2]
    rings = []
    for bone, face, z, az in bib:
        across = [-az, -az / 2, 0, az / 2, az] if hq else [-az, -22.5, 22.5, az]
        rings.append((bone, [face(a, z, up(0.013))[0] for a in across] + [face(a, z, -0.008)[0] for a in (az, -az)]))
    _rook_solid(mb, rings, lambda _i, j: dark if j < (4 if hq else 3) else worn)
    _rook_strip(ctx, [("chest", on(az, 1.165, up(0.013))) for az in ((-37, -18, 0, 18, 37) if hq else (-37, -22.5, 22.5, 37))], 0.014 if hq else 0.018, 0.009, worn, worn, 0.004)
    for az, top, foot, lift, color in ((22, 1.105, 0.972, 0.023, worn), (19, 1.09, 0.984, 0.03, dark)):
        across = (-az, 0, az) if hq else (-az, az)
        _rook_solid(mb, [(bone, [face(a, z, up(lift))[0] for a in across] + [face(a, z, 0.008)[0] for a in (az, -az)]) for bone, face, z in (("chest", on, top), ("spine", low, foot))], color)
    for bone, face, az, z in (("chest", on, 15.5, 1.072), ("chest", on, -15.5, 1.072), ("spine", low, 15.5, 1.0), ("spine", low, -15.5, 1.0))[:4 if hq else 2]:
        with mb.bound_to(bone):
            stud(*face(az, z, up(0.03)), 0.013)
    if hq:
        for bone, face, az, z, k in (("chest", on, 36, 1.105, 1), ("chest", on, -31, 1.09, -1.1), ("spine", low, 36, 1.0, -0.9)):
            at, out = face(az, z, 0.014)
            with mb.bound_to(bone), mb.xf(sc._scrap_facing(ctx, at, out)):
                mb.plate([(-0.036 * k, -0.012, 0), (0.034 * k, 0.016, 0), (0.012 * k, -0.01, 0)], 0.005, worn)

    # ---- Wide straps over both shoulders, crossed on his bare back.
    for sign in (1, -1):
        cross = 0.009 if sign > 0 else 0.022
        front = [on(sign * 30, 1.12, up(0.018)), on(sign * 31, 1.18, up(0.026)), on(sign * 36, 1.25, up(0.014))]
        over = [spot(sign, 0.27, -0.155, 1.336, 0.1, -0.75, 0.64), spot(sign, 0.27, 0, 1.413, 0, 0, 1), spot(sign, 0.245, 0.178 if hq else 0.19, 1.35, 0, 0.75, 0.65)]
        back = [on(sign * 153, 1.25, up(0.01)), on(180, 1.15, up(cross))]
        if hq:
            over[1:2] = [spot(sign, 0.271, -0.085, 1.395, 0, -0.45, 0.89), spot(sign, 0.264, 0.075, 1.405, 0, 0.4, 0.92)]
        else:
            front, over, back = [front[0], front[2]], [spot(sign, 0.272, -0.1, 1.392, 0, -0.5, 0.87)] + over[1:], back
        run = [("chest", q) for q in front + over + back] + [("spine", low(sign * -152, 0.94, up(cross + 0.004)))]
        _rook_strip(ctx, run, 0.044 if hq else 0.048, 0.013, dark, worn, 0.009)
        with mb.bound_to("chest"):
            buckle(on(sign * 31.5, 1.196, up(0.038))[0], 0.118, 0.062, dark)
            if hq:
                stud(*on(sign * 30, 1.138, 0.034))
                stud(*on(sign * 35, 1.245, 0.027))

    # ---- The chain: hung round his neck, one end tucked into the bib, the other slung down to his right hip.
    def drape(a, b, count, lift=0.037, end=0.037):
        out = []
        for k in range(count + 1):
            az, z = (a[i] + (b[i] - a[i]) * k / count for i in (0, 1))
            high = up(lift + (end - lift) * k / count)
            out.append(("chest", on(az, z, high)) if z > 1.068 else ("spine", low(az, z, high)))
        return out

    neck = [spot(1, 0.15, -0.1, 1.41, 0.3, -0.6, 0.75), spot(1, 0.165, 0, 1.462, 0.3, 0, 0.95)]
    nape = [spot(1, 0.12, 0.13, 1.455, 0.4, 0.5, 0.75), spot(-1, 0.12, 0.13, 1.455, 0.4, 0.5, 0.75)]
    other = [spot(-1, 0.165, 0, 1.462, 0.3, 0, 0.95), spot(-1, 0.15, -0.1, 1.41, 0.3, -0.6, 0.75)]
    _rook_chain(ctx, [("chest", neck[1]), ("chest", neck[0])] + drape((24, 1.3), (14, 1.2), 4) + drape((14, 1.2), (-37, 0.99), 12)[1:] + drape((-37, 0.99), (-46, 0.94), 3, end=0.012)[1:])
    _rook_chain(ctx, [("chest", other[0]), ("chest", other[1])] + drape((-25, 1.3), (-7, 1.185), 5, 0.036, 0.03))
    if hq:
        _rook_strip(ctx, [("chest", q) for q in [neck[1]] + nape + [other[0]]], 0.02, 0.012, "iron_light", "iron", 0.012)

    # ---- The belt, over both the bib and the skirt, with an iron buckle.
    loop = [(az, 0.022) for az in (-90, -67.5, -45, -22.5, 0, 22.5, 45, 67.5, 90)] + [(135, 0.032), (180, 0.03), (225, 0.032), (270, 0.022)]
    if not hq:
        loop = [(az, 0.022) for az in range(-180, 181, 45)]
        loop = [(az + 22.5, lift) for az, lift in loop]
    level = lambda q: (q[0], Vector((q[1].x, q[1].y, 0)).normalized())  # Upright, or its corners flare into horns.
    _rook_strip(ctx, [("hips", level(low(az, 0.93, up(lift)))) for az, lift in loop], 0.034 if hq else 0.038, 0.011, worn, "wood_mid" if hq else worn, 0.007)
    with mb.bound_to("hips"):
        buckle(low(0, 0.93, up(0.042))[0], 0.13, 0.098, dark)

    # ---- The skirt, to the knee, split so that each half rides its own thigh, with a worn hem.
    for side, sign in (("L", 1), ("R", -1)):
        flap = [("hips", 0.905, 0.264, 0), (f"thigh.{side}", 0.52, 0.268, 0.012), (f"thigh.{side}", 0.478, 0.262, 0.024)]
        across = ((0.008, 1.0), (0.12, 0.98), (0.225, 0.8), (0.3, 0.38)) if hq else ((0.008, 1.0), (0.17, 0.95), (0.3, 0.42))
        rings = []
        for bone, z, y, lift in flap:
            outer = [p(sign * x, -y * k, z + (lift if x > 0.2 else 0)) for x, k in across]
            rings.append((bone, outer + [outer[-1] + p(-sign * 0.014, 0.01, 0), outer[0] + p(0, 0.018, 0)]))
        _rook_solid(mb, rings, lambda i, j: dark if i < len(flap) - 2 and j < len(across) - 1 else worn)
        if hq:
            for x, y, z, k in (((0.075, -0.274, 0.68, 1.2) if sign > 0 else (0.165, -0.25, 0.6, 1)),):
                with mb.bound_to(f"thigh.{side}"), mb.xf(sc._scrap_facing(ctx, p(sign * x, y + 0.004, z), (0.1 * sign if x < 0.1 else 0.45 * sign, -1, 0))):
                    mb.plate([(-0.04 * k * sign, -0.022, 0), (0.032 * k * sign, 0.026, 0), (0.014 * k * sign, -0.01, 0)], 0.007, worn)

    # ---- Trousers bloused into heavy boots: a rust collar and an iron toe.
    for side in ("L", "R"):
        knee, ankle = (Vector(q) for q in ctx.joints[f"shin.{side}"][:2])
        down = (ankle - knee).normalized() * s
        with mb.bound_to(f"shin.{side}"):
            if hq:
                with mb.xf(sc._scrap_along(ctx, f"shin.{side}")):
                    turned([(0.122, -0.045, ctx.hero.legs), (0.15, 0.04, ctx.hero.legs), (0.147, 0.12, "rust"), (0.17, 0.128, "rust"), (0.134, 0.18, dark), (0.118, 0.33, "")])
                with mb.xf(sc._scrap_facing(ctx, knee + p(0, -0.142, -0.03), (0, -1, 0.05))):
                    mb.box((0, 0, 0), (0.15, 0.12, 0.05), worn, top_scale=0.72)
            else:  # Four-sided along the bone: any other shape would show the leg's corners.
                mb.tube(knee - down * 0.05, knee + down * 0.14, 0.158 * s, 0.17 * s, sides=4, color=ctx.hero.legs)
                mb.tube(knee + down * 0.125, knee + down * 0.17, 0.188 * s, 0.184 * s, sides=4, color="rust")
                mb.tube(knee + down * 0.16, knee + down * 0.31, 0.156 * s, 0.14 * s, sides=4, color=dark)
        x = ankle.x / s
        sole = [(0.1, 0.075, 0.14), (0.02, 0.1, 0.19), (-0.08, 0.102, 0.145), (-0.135, 0.118, 0.124), (-0.232, 0.088, 0.068)]
        if not hq:
            sole = [(0.1, 0.092, 0.16), (-0.04, 0.108, 0.17), (-0.13, 0.12, 0.115), (-0.235, 0.09, 0.065)]
        toe = len(sole) - 2
        shape = ((-1, 0), (1, 0), (1, 0.55), (0.55, 1), (-0.55, 1), (-1, 0.55)) if hq else ((-1, 0), (1, 0), (0.75, 1), (-0.75, 1))
        _rook_solid(mb, [(f"foot.{side}", [p(x + w * u, y, h * v) for u, v in shape]) for y, w, h in sole], lambda i, _j: "iron_light" if i >= toe else dark)

    # ---- Arms: a riveted elbow joins flesh to iron on his left; a thick leather bracer on his right.
    if hq:
        with mb.bound_to("lower_arm.L"), mb.xf(sc._scrap_along(ctx, "lower_arm.L")):
            turned([(0.118, -0.082, "iron"), (0.142, -0.074, "iron"), (0.14, 0.018, "rust"), (0.125, 0.034, "iron_light"), (0.116, 0.202, "rust"), (0.09, 0.216, "")], (True, False))
            for k in range(3):
                a = math.tau / 7 * (2 * k + 0.5)
                out = Vector((math.cos(a), math.sin(a), 0))
                _rook_stud(mb, out * 0.126 + Vector((0, 0, -0.03)), out, [(0.016, 0.0), (0.009, 0.017)], 4, "iron_light")
        with mb.bound_to("lower_arm.R"), mb.xf(sc._scrap_along(ctx, "lower_arm.R")):
            mb.sphere((0, 0, 0.076), 0.115, 7, 3, skin)
            turned([(0.095, 0.095, worn), (0.129, 0.092, worn), (0.127, 0.12, dark), (0.116, 0.2, worn), (0.114, 0.226, "")])
    else:
        for side, a, b, r0, r1, color in (("L", -0.24, 0.36, 0.142, 0.13, "iron"), ("L", 0.8, 1.04, 0.112, 0.108, "rust"), ("R", 0.36, 0.92, 0.126, 0.114, dark)):
            elbow, wrist = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"][:2])
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(elbow + (wrist - elbow) * a, elbow + (wrist - elbow) * b, r0 * s, r1 * s, sides=4, color=color)
    _rook_stack(ctx)


# ---- 2. Lyra ------------------------------------------------------------------------------------

def lyra_tempest(ctx):
    """Lyra: Tempest sky-aviator — high wind-swept ponytail under leather aviator cap & glowing wind goggles, cropped flight jacket, storm collar, split waist sash & laced boots."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    _tempest_hair(ctx)
    with ctx.mb.bound_to("head"):
        # Aviator leather cap, snug over the crown only, so the hair shows round the face and nape.
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.1), (0.216 * s, 0.214 * s, 0.14 * s), ctx.q["head_s"], 4 if hq else 3, "leather_dark", smooth=ctx.hq)
        # Short ear-flaps, cut above the jaw.
        for sign in (1, -1):
            ctx.mb.plate([_at(ctx, sign * 0.195, -0.03, 0.06), _at(ctx, sign * 0.215, 0.07, 0.06), _at(ctx, sign * 0.205, 0.02, -0.07)], 0.02 * s, "leather_dark")
    _tempest_face(ctx)
    sc.goggles_up(ctx, "wind")
    sc.short_jacket(ctx, "navy", "cloth_white")
    with ctx.mb.bound_to("chest"):
        # Storm collar, stopping under the jaw so her chin and neck stay in view.
        ctx.mb.lathe([(0.15 * s, 1.31 * s), (0.155 * s, 1.36 * s)], ctx.q["limb"], "faction_b", smooth=False, caps=(False, False))
        # Wind scarf wrapped low round the throat, its tail streaming behind (sc.scarf, lowered).
        ctx.mb.lathe([(0.17 * s, 1.26 * s), (0.175 * s, 1.32 * s), (0.12 * s, 1.365 * s)], ctx.q["limb"], "wind", smooth=False)
        ctx.mb.plate([(0.08 * s, 0.16 * s, 1.33 * s), (-0.04 * s, 0.17 * s, 1.33 * s), (0.34 * s, 0.56 * s, 0.84 * s), (0.42 * s, 0.5 * s, 0.82 * s)], 0.02, "wind")
    sc.sash(ctx, "faction_a", tail=True)
    _boot_cuffs_wrap(ctx, "leather_dark", "wind")


def _tempest_hair(ctx):
    """Lyra's aviator hair: a side-swept fringe and face-framing locks under the cap, and a thick, high
    ponytail tied with a glowing wind cord that streams out behind and to her left, so it reads from the front."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    sc.hair_cap(ctx)
    sides = 6 if hq else 4
    with mb.bound_to("head"):
        # Side-swept fringe, from her right temple across the brow to her left.
        mb.plate([_at(ctx, -0.13, -0.15, 0.15), _at(ctx, 0.07, -0.2, 0.16), _at(ctx, 0.15, -0.14, 0.06), _at(ctx, 0.05, -0.2, 0.11)], 0.024 * s, hair)
        # Face-framing locks in front of the ear-flaps, down past the jaw.
        for sign in (1, -1):
            lock = [_at(ctx, sign * 0.15, -0.11, 0.1), _at(ctx, sign * 0.175, -0.125, 0.0), _at(ctx, sign * 0.17, -0.12, -0.11), _at(ctx, sign * 0.15, -0.1, -0.2)]
            mb.path(lock, [0.028 * s, 0.03 * s, 0.022 * s, 0.006 * s], 5 if hq else 3, hair)
        # The hair tie: a glowing wind cord, high on the back of the head.
        tie = Matrix.Translation(_at(ctx, 0.0, 0.235, 0.13)) @ Matrix.Rotation(math.radians(-60), 4, "X")
        with mb.xf(tie):
            mb.lathe([(0.05 * s, -0.018 * s), (0.05 * s, 0.018 * s)], sides, "wind", smooth=False)
        # The ponytail: full at the tie, streaming back and out to her left, tapering to the ends.
        tail = [(0.0, 0.24, 0.14), (0.02, 0.33, 0.14), (0.07, 0.41, 0.04), (0.13, 0.44, -0.1), (0.19, 0.42, -0.24), (0.24, 0.37, -0.36), (0.27, 0.32, -0.44)]
        radii = [0.048, 0.072, 0.078, 0.07, 0.055, 0.035, 0.01]
        if not hq:
            tail, radii = tail[::2], radii[::2]
        mb.path([_at(ctx, *p) for p in tail], [r * s for r in radii], sides, hair, smooth=hq)
        if hq:
            # Loose strands splitting off the tail, so it reads as hair and not one horn.
            for strand in (
                [(0.1, 0.43, -0.06), (0.08, 0.4, -0.22), (0.07, 0.35, -0.34), (0.08, 0.3, -0.42)],
                [(0.15, 0.46, -0.12), (0.25, 0.46, -0.2), (0.32, 0.42, -0.3)],
            ):
                mb.path([_at(ctx, *p) for p in strand], [0.03 * s] + [0.022 * s] * (len(strand) - 2) + [0.004 * s], 4, hair, smooth=True)


def _tempest_face(ctx):
    """Softer features for Lyra under the cap: winged lashes and full lips."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _on_skull = _sc()._on_skull
    with mb.bound_to("head"):
        if hq:
            for sign in (1, -1):
                # A dark winged flick at the outer corner of each upper lid.
                x = sign * 0.078
                mb.plate([_at(ctx, x + sign * 0.032, -0.181, 0.058), _at(ctx, x + sign * 0.05, -0.178, 0.05), _at(ctx, x + sign * 0.062, -0.168, 0.068)], 0.006 * s, "eye_dark")
            # Full lips: a slimmer upper lip over a fuller lower one, lifted at the corners in a small smile.
            mb.path([_on_skull(ctx, x, z) for x, z in ((-0.038, -0.1), (-0.015, -0.104), (0.015, -0.104), (0.038, -0.1))], [0.005 * s, 0.008 * s, 0.008 * s, 0.005 * s], 4, "velvet")
            mb.path([_on_skull(ctx, x, z) for x, z in ((-0.03, -0.112), (0.0, -0.118), (0.03, -0.112))], [0.007 * s, 0.011 * s, 0.007 * s], 4, "velvet")
        else:
            mb.box(tuple(_at(ctx, 0, -0.165, -0.11)), (0.05 * s, 0.02 * s, 0.014 * s), "velvet")


def _boot_cuffs_wrap(ctx, color, cords):
    _sc()._boot_cuffs(ctx, color, flare=1.18, cords=cords)


def lyra_starweaver(ctx):
    """Lyra: Syndicate starweaver — twin braids with silver crescent circlet, tiered velvet-and-gold celestial cape, glowing liftstone brooches, laced midnight tunic & gold cuffs."""
    sc = _sc()
    s, w, hq = ctx.s, ctx.w, ctx.hq
    sc.hair_cap(ctx)
    _twin_braids(ctx, band="silver", length=0.38)
    with ctx.mb.bound_to("head"):
        # Crescent silver circlet on forehead
        ctx.mb.path([_at(ctx, -0.14, -0.13, 0.12), _at(ctx, 0, -0.205, 0.11), _at(ctx, 0.14, -0.13, 0.12)], [0.009 * s, 0.012 * s, 0.009 * s], 4, "silver")
        ctx.mb.plate([_at(ctx, -0.035, -0.205, 0.12), _at(ctx, 0.035, -0.205, 0.12), _at(ctx, 0, -0.215, 0.21)], 0.01 * s, "liftstone")
    sc.long_coat(ctx, "faction_a", "cloth_black", tail_len=0.34)
    sc.high_collar(ctx, "gold")
    sc.cape(ctx, "velvet", length=0.28, lining="plasma")
    with ctx.mb.bound_to("chest"):
        for sign in (1, -1):
            ctx.mb.sphere((sign * 0.19 * w * s, -0.16 * s, 1.3 * s), 0.036 * s, 6 if hq else 4, 3, "liftstone", smooth=False)
    _cuffs(ctx, "gold", start=0.72, flare=1.42)
    sc.sash(ctx, "gold", tail=False)


# ---- 3. Sable -----------------------------------------------------------------------------------

def sable_masquerade(ctx):
    """Sable: Crimson masquerade infiltrator — hood off, sleek asymmetric bob with crimson ribbon, gilded half-face masquerade mask, velvet tailcoat, high collar & corset sash."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hair_side_shave(ctx, mirrored=False)
    with ctx.mb.bound_to("head"):
        # Ornate gold & ivory half-face masquerade mask over eyes
        ctx.mb.plate([_at(ctx, -0.15, -0.175, 0.08), _at(ctx, 0.15, -0.175, 0.08), _at(ctx, 0.12, -0.185, -0.01), _at(ctx, 0, -0.205, -0.04), _at(ctx, -0.12, -0.185, -0.01)], 0.012 * s, "gold")
        if hq:
            ctx.mb.plate([_at(ctx, 0.12, -0.18, 0.08), _at(ctx, 0.21, -0.16, 0.19), _at(ctx, 0.14, -0.17, 0.11)], 0.01 * s, "gem_red")
    sc.long_coat(ctx, "velvet", "cloth_black", tail_len=0.28)
    sc.high_collar(ctx, "velvet")
    sc.sash(ctx, "gold", tail=True)
    sc.dagger_sheaths(ctx)
    _cuffs(ctx, "gold", start=0.75, flare=1.3)


def sable_ronin(ctx):
    """Sable: Obsidian sky-ronin — high pinned topknot under wide conical kasa hat & black lower-face mask, layered lamellar pauldrons, split haori coat & shinobi leg wraps."""
    sc = _sc()
    s, w, hq = ctx.s, ctx.w, ctx.hq
    sc.hair_cap(ctx)
    _topknot(ctx, "silver")
    sc.face_mask(ctx, "cloth_black")
    with ctx.mb.bound_to("head"):
        # Wide conical kasa straw/lacquer hat
        with ctx.mb.xf(Matrix.Translation(_at(ctx, 0, 0.01, 0.12))):
            ctx.mb.lathe([(0.44 * s, 0.0), (0.3 * s, 0.11 * s), (0.14 * s, 0.21 * s), (0.02 * s, 0.26 * s)], 12 if hq else 6, "cloth_black", smooth=False)
            if hq:
                ctx.mb.lathe([(0.445 * s, -0.004 * s), (0.445 * s, 0.01 * s)], 12, "iron_light", smooth=False)
    sc.short_jacket(ctx, "cloth_black", "iron")
    sc.tabard(ctx, "cloth_black", "silver", length=0.4)
    sc.pauldrons(ctx, "iron", False, "silver")
    sc.cross_belt(ctx, "leather_dark")
    _greaves(ctx, "leather_dark", "iron_light")


def _side_tufts(ctx, color=None):
    """Low side-hair tufts tucked neatly below a hat brim."""
    s, hq = ctx.s, ctx.hq
    c = color or ctx.hero.hair
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            ctx.mb.sphere(_at(ctx, sign * 0.2, 0.04, 0.02), (0.065 * s, 0.09 * s, 0.08 * s), 6 if hq else 4, 3, c, smooth=False)


def _full_bandana(ctx, color="gem_red", tails=True):
    """Head-covering bandana that cleanly clears hair_cap underneath."""
    s, q, hq = ctx.s, ctx.q, ctx.hq
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.035, 0.095), (0.222 * s, 0.224 * s, 0.195 * s), q["head_s"], 5 if hq else 3, color, smooth=hq)
        if tails:
            y = 0.24
            ctx.mb.plate([_at(ctx, 0, y, 0.06), _at(ctx, 0.1, y + 0.2, -0.14), _at(ctx, -0.02, y + 0.13, -0.17)], 0.025 * s, color)


# ---- 4. Thorne ----------------------------------------------------------------------------------

def thorne_alchemist(ctx):
    """Dr. Thorne: Emerald plague-alchemist — hood off, wild grey side-tufts under tall buckled apothecary hat, brass spectacles & lower face respirator, buckled leather coat & glowing vial bandolier."""
    sc = _sc()
    s, g, w, hq = ctx.s, ctx.g, ctx.w, ctx.hq
    _side_tufts(ctx)
    _wide_hat(ctx, "leather_dark", "faction_b", brim_r=0.35, crown_h=0.26, sag=0.05)
    sc.spectacles(ctx)
    sc.face_mask(ctx, "leather_dark")
    sc.long_coat(ctx, "leather_dark", "cloth_black", tail_len=0.28)
    sc.bandolier(ctx, "liftstone")
    with ctx.mb.bound_to("hips"):
        # Glowing alchemical lantern flask at left hip
        ctx.mb.sphere((0.25 * w * s, -0.05 * s, 0.78 * s), 0.055 * s, 6 if hq else 4, 3, "faction_b", smooth=False)
        ctx.mb.tube((0.25 * w * s, -0.05 * s, 0.84 * s), (0.25 * w * s, -0.05 * s, 0.91 * s), 0.02 * s, sides=4, color="brass")
    _boot_cuffs_wrap(ctx, "leather", "brass")


def thorne_archmage(ctx):
    """Dr. Thorne: Sorcerer archmage — swept silver-black mane under jagged obsidian-and-plasma crown, wide standing wing-collar, sweeping plasma-lined cape, arcane breastplate & ritual tabard."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hair_long(ctx, 0.34)
    with ctx.mb.bound_to("head"):
        # Jagged obsidian & plasma crown
        spikes = 6 if hq else 4
        for k in range(spikes):
            a = 2 * math.pi * k / spikes
            base = _at(ctx, 0.19 * math.cos(a), 0.02 + 0.19 * math.sin(a), 0.14)
            tip = _at(ctx, 0.22 * math.cos(a), 0.02 + 0.22 * math.sin(a), 0.28 + (0.04 if k % 2 == 0 else 0.0))
            ctx.mb.tube(base, tip, 0.032 * s, 0.005 * s, sides=4, color="plasma" if k % 2 == 0 else "abyss")
    sc.cuirass(ctx, "abyss", "plasma")
    sc.pauldrons(ctx, "abyss", True, "plasma")
    sc.high_collar(ctx, "plasma")
    sc.cape(ctx, "abyss", length=0.3, lining="plasma")
    sc.tabard(ctx, "faction_a", "plasma", length=0.34)
    _cuffs(ctx, "plasma", start=0.72, flare=1.45)


# ---- 5. Morrow ----------------------------------------------------------------------------------

def morrow_corsair(ctx):
    """Morrow: Crimson sky-corsair — hat off, long rakish ponytail, crimson eyepatch & goatee, open laced shirt under embroidered bolero jacket, wide crimson sash, twin pistols & cavalier boots."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hair_ponytail(ctx)
    sc.eyepatch(ctx, side=1)
    sc.goatee(ctx)
    sc.short_jacket(ctx, "velvet", "cloth_white")
    sc._v_neck(ctx, sc._BASE_CHEST, ctx.hero.skin, depth=1.18)
    sc.sash(ctx, "gem_red", tail=True)
    with ctx.mb.bound_to("hips"):
        for sign in (1, -1):
            sc._pistol(ctx.mb, s, Vector((sign * 0.21 * w * s, -0.14 * g * s, 0.88 * s)), Vector((0, -0.05, -1)), Vector((0, -1, 0)), hq=hq)
    _cuffs(ctx, "cloth_white", start=0.72, flare=1.4)
    sc._boot_cuffs(ctx, "leather_dark", flare=1.28)


def morrow_admiral(ctx):
    """Morrow: Gilded grand admiral — plumed gilded bicorne & monocle, crisp white-and-navy naval dress greatcoat with gold braided epaulettes, medal cluster, scarlet sash & dress gloves."""
    sc = _sc()
    sc.hair_slick(ctx)
    _monocle(ctx, side=1, frame="gold", lens="glass")
    sc.bicorne(ctx, "navy", "gold")
    sc.long_coat(ctx, "enamel", "navy", tail_len=0.34)
    sc.epaulettes(ctx, "gold")
    sc.medals(ctx)
    sc.gold_buttons(ctx)
    sc.sash(ctx, "gem_red", tail=True)
    _cuffs(ctx, "gold", start=0.74, flare=1.36)
    sc._boot_cuffs(ctx, "navy", flare=1.15)


# ---- 6. Brill -----------------------------------------------------------------------------------

def _on_at(ctx, on, x, z, lift=0.0):
    """The point of a fitted garment, given by its on(az, z, lift), that is x to the side at height z, and its normal."""
    az = min(range(-88, 89, 2), key=lambda a: abs(on(a, z)[0].x - x * ctx.s))
    return on(az, z, lift)


def _laid(ctx, bone, on, rows, n, color, lift=0.012):
    """A closed panel lying on a garment: rows are (z, from azimuth, to azimuth). bone may be fn(z), for one that runs over
    the waist; color may be fn(row, column)."""
    rings = []
    for z, a0, a1 in rows:
        turns = [a0 + (a1 - a0) * k / (n - 1) for k in range(n)]
        rings.append((bone(z) if callable(bone) else bone, [on(a, z, lift)[0] for a in turns] + [on(a, z, -0.006)[0] for a in turns[::-1]]))
    _rook_solid(ctx.mb, rings, color)


def _brill_front(ctx, gaps, colors, inset=0.0):
    """What shows down the front of Brill's open coat or waistcoat, over the everyday barrel of a belly: gaps are
    (bone, ((z, half-width in degrees), ...)). Two colors make knitted ribs; inset sinks it further
    under a closer-fitting garment. Returns front(az, z, lift)."""
    rows = ((0.8, 0.25, 0.19, -0.02), (0.89, 0.29, 0.23, -0.05), (0.95, 0.31, 0.25, -0.06), (1.01, 0.31, 0.25, -0.05), (1.09, 0.29, 0.222, -0.02), (1.22, 0.33, 0.235, -0.01), (1.3, 0.32, 0.22, 0.0), (1.38, 0.2, 0.15, 0.0))
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq

    def front(az, z, lift=0.0):
        i = next((i for i in range(len(rows) - 2) if z <= rows[i + 1][0]), len(rows) - 2)
        t = max(0.0, min(1.0, (z - rows[i][0]) / (rows[i + 1][0] - rows[i][0])))
        rx, ry, dy = (a + (b - a) * t for a, b in zip(rows[i][1:], rows[i + 1][1:]))
        lift -= inset
        a = math.radians(az)
        out = Vector((math.sin(a), -math.cos(a), 0.0))
        return Vector((rx * w * out.x + out.x * lift, dy * g + (ry * g + lift) * out.y, z)) * s, out
    n = (9 if hq else 5) if len(colors) > 1 else (5 if hq else 3)
    for bone, gap in gaps:
        _laid(ctx, bone, front, [(z, -half, half) for z, half in gap], n, lambda _i, j: colors[j % len(colors)] if j < n - 1 else colors[0], lift=0.0)
    return front


def _brill_rope(ctx, on, inset=0.0):
    """The coil of rope on Brill's left shoulder: turns side by side, down the front, under the arm and up the back.
    on is the coat's surface; inset moves the coil out from the neck."""
    sc = _sc()
    s, hq = ctx.s, ctx.hq
    with ctx.mb.bound_to("chest"):
        for k in range(3 if hq else 2):
            x, low = (0.205 + inset + 0.046 * k, 1.1 - 0.014 * k) if hq else (0.215 + inset + 0.062 * k, 1.1)

            def turn(z, back, x=x):
                az = min((abs(on(a, z)[0].x / s - x), a) for a in range(34, 88, 3))[1]
                return on(180 - az if back else az, z, (0.034 if z > 1.12 else 0.026) if hq else 0.056)[0]
            fore = [turn(z, False) for z in ((low, 1.17, 1.26, 1.34) if hq else (low, 1.25))]
            over = [Vector((x * 0.98, y, (1.425 if hq else 1.44) - 0.15 * max(0.0, x - 0.23))) * s for y in ((-0.075, 0.075) if hq else (-0.06, 0.06))]
            aft = [turn(z, True) for z in ((1.31, 1.2, low) if hq else (1.25, low))]
            run = ([on(74, low - 0.01, 0.012)[0]] if hq else []) + fore + over + aft
            sc._cr_band(ctx, run, [0.022 if hq else 0.03] * len(run), 0.02, "rope" if k % 2 == 0 else "wood_deck", lambda p: Vector((p.x * 0.8, 0.0, min(p.z, 1.24 * s))))


def _brill_nape(ctx, rows=None):
    """Brill's own grey-brown hair at the back of his head, combed down from under a hat. rows are for _hair_fall."""
    turns = (98, 122, 150, 180, 210, 238, 262) if ctx.hq else (100, 150, 210, 260)
    rows = rows or ((0.222, 0.206, 0.02, 0.11), (0.232, 0.22, 0.022, -0.02), (0.205, 0.186, 0.03, -0.135)) if ctx.hq else ((0.232, 0.22, 0.022, 0.1), (0.218, 0.202, 0.026, -0.13))
    _sc()._hair_fall(ctx, turns, rows, 0.03, lambda i, _j: "rock_dark" if i % 2 else "rock", hem=(0.0, -0.02) if ctx.hq else (0.0,))


def _sou_wester(ctx, color, shade):
    """Brill's sou'wester: a tall domed crown in seamed panels, and a sloping brim that's short and high over his eyes and
    droops lower and longer all the way round to the back."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n, m = (18, 12) if hq else (8, 8)
    rings = [[] for _ in range(5 if hq else 4)]
    for k in range(n):
        az = 2 * math.pi * k / n
        u, side = (1 - math.cos(az)) / 2, math.sin(az) ** 2
        d = Vector((math.sin(az), -math.cos(az), 0))
        root, reach, drop = 0.172 - 0.05 * u, 0.262 + 0.128 * u + 0.022 * side, 0.144 - 0.2 * u - 0.03 * u * u
        rows = [(0.2, root), (0.226, root - 0.004), ((0.226 + reach) / 2 + 0.008, (root + drop) / 2 + 0.012), (reach, drop), (0.2, root - 0.03)]
        for ring, (r, z) in zip(rings, rows if hq else rows[:2] + rows[3:]):
            ring.append(_at(ctx, *(d * r + Vector((0, 0.014, z)))))
    last = len(rings) - 2
    _rook_solid(mb, [("head", ring) for ring in rings], lambda i, _j: shade if i == last else color)
    dome = ((0.232, 0.15), (0.21, 0.215), (0.182, 0.285), (0.118, 0.335), (0.035, 0.352)) if hq else ((0.238, 0.15), (0.2, 0.25), (0.09, 0.345))

    def crown(az, r, z):
        y = 0.014 - r * math.cos(az)
        return _at(ctx, r * math.sin(az), y, z - 0.1 * y)
    _rook_solid(mb, [("head", [crown(2 * math.pi * k / m, r, z) for k in range(m)]) for r, z in dome], color)
    for k in range(6 if hq else 0):  # The welted seams between the panels.
        az = math.radians(60 * k)
        side = Vector((math.cos(az), math.sin(az), 0)) * 0.0085 * s
        _rook_solid(mb, [("head", [crown(az, r - 0.002, z) + side, crown(az, r - 0.002, z) - side, crown(az, r + 0.009, z + 0.007)]) for r, z in dome], shade)


def brill_whaler(ctx):
    """Bosun Brill as a storm sailor, from his portrait: his own ruddy face, anchor and gold hoop under a yellow-ochre
    sou'wester; a long, full grey-brown beard with beaded braids; and a heavy navy storm coat with a turned-up collar,
    wide lapels and brass toggles, open over a dark ribbed jersey, with a coil of rope on his left shoulder."""
    sc = _sc()
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    coat, lining, edge = "navy", "storm_dark", "steel"
    mb.plain = {"navy", "storm_dark", "steel", "rock", "rock_dark", "hair_gray", "brass", "gold_dark", "rope", "wood_deck", "leather_dark", "cloth_black"}
    _brill_front(ctx, (("spine", ((0.87, 44), (0.95, 44), (1.1, 40))), ("chest", ((1.075, 40), (1.22, 39), (1.37, 46)))) if hq else (("spine", ((0.88, 44), (1.1, 40))), ("chest", ((1.075, 40), (1.35, 44)))), ("rock_dark", "leather_dark"))
    on = sc._crew_waistcoat(ctx, (("spine", ((0.305, 0.264, -0.028, 0.875, 38), (0.332, 0.277, -0.06, 0.97, 35), (0.302, 0.222, -0.02, 1.105, 31))), ("chest", ((0.298, 0.218, -0.02, 1.085, 31), (0.352, 0.258, -0.01, 1.215, 30), (0.338, 0.24, 0.0, 1.3, 32), (0.23, 0.175, 0.0, 1.39, 42)))), coat, edge, 0.024)
    sc._crew_skirt(ctx, ((0.358, 0.355, 0.24, 0.92, False), (0.41, 0.395, 0.32, 0.76, True), (0.43, 0.4, 0.345, 0.55, True)) if hq else ((0.372, 0.37, 0.25, 0.92, False), (0.44, 0.41, 0.355, 0.55, True)), 40, 10 if hq else 6, coat, lining)
    if hq:
        for side in ("L", "R"):
            with mb.bound_to(f"upper_arm.{side}"):
                mb.sphere(ctx.joints[f"upper_arm.{side}"][0], 0.133 * s, 8, 3, coat, smooth=False)
    # The turned-up collar and the wide lapels below it.
    columns = []
    m = 10 if hq else 6
    for k in range(m):
        az = math.radians(46 + 268 * k / (m - 1))
        front = max(0.0, math.cos(az))
        for_x, for_y = math.sin(az), -math.cos(az)
        top = 1.452 - 0.03 * front
        columns.append(("chest", [Vector((rx * for_x, ry * for_y, z)) * s for rx, ry, z in ((0.282, 0.236, 1.35), (0.322, 0.29, top), (0.302, 0.27, top + 0.004), (0.25, 0.205, 1.35))]))
    _rook_solid(mb, columns, lambda _i, j: (coat, edge, lining, lining)[j])
    for sign in (1, -1):
        rows = ((1.1, 30, 35), (1.215, 29, 55), (1.252, 30, 62), (1.264, 30, 52), (1.3, 31, 62), (1.385, 41, 62)) if hq else ((1.1, 30, 37), (1.215, 29, 62), (1.3, 31, 66), (1.385, 41, 66))
        _rook_solid(mb, [("chest", [on(sign * a, z, h)[0] for a, h in ((lo, 0.002), (lo, 0.03), (hi, 0.026 if sign > 0 else 0.044 if hq else 0.05), (hi, -0.004))]) for z, lo, hi in rows], lambda _i, j: edge if j == 1 else lining)
    sc._brill_face(ctx)
    if hq:
        _brill_nape(ctx, ((0.226, 0.21, 0.02, 0.08), (0.222, 0.208, 0.024, -0.12)))
    _sou_wester(ctx, "brass", "gold_dark")
    side_braids = (((0.152, -0.25, -0.17), (0.182, -0.33, -0.28), (0.178, -0.372, -0.4)), ((-0.15, -0.25, -0.17), (-0.18, -0.332, -0.27), (-0.174, -0.372, -0.38)), ((0.086, -0.37, -0.32), (0.094, -0.41, -0.42), (0.09, -0.41, -0.52)), ((-0.084, -0.37, -0.32), (-0.092, -0.41, -0.41), (-0.088, -0.41, -0.5)))
    sc._brill_beard(ctx, drop=0.1, braids=side_braids if hq else side_braids[:2], thick=1.4 if hq else 1.25)
    run = [(0.0, -0.375, -0.33), (0.002, -0.425, -0.42), (0.0, -0.425, -0.5), (0.0, -0.418, -0.56)]
    sc._groom_braid(ctx, run, 4 if hq else 2, 0.044, ("rock", "hair_gray", "rock_dark"), bone=lambda _u: "chest")
    with mb.bound_to("chest"):
        end = _at(ctx, *run[-1])
        mb.tube(end + Vector((0, 0, 0.022)) * s, end - Vector((0, 0, 0.014)) * s, 0.034 * s, sides=6 if hq else 4, color="brass")
        mb.path([end - Vector((0, 0, z)) * s for z in (0.01, 0.045, 0.082)], [0.024 * s, 0.032 * s, 0.01 * s], 5 if hq else 3, "rock")
    # Brass toggles across the front edges, on the side the rope leaves clear, and one low on the other.
    for az, z in ((-44, 1.14), (-45, 1.02), (-46, 0.92), (45, 0.97)) if hq else ((-45, 1.045), (-46, 0.93)):
        p, out = on(az, z, 0.02)
        along = Vector((0, 0, 1)).cross(out).normalized()
        with mb.bound_to("chest" if z > 1.09 else "spine"):
            mb.tube(p - along * 0.042 * s, p + along * 0.042 * s, (0.0135 if hq else 0.018) * s, sides=5 if hq else 3, color="brass")
            if hq:
                mb.box(tuple(p - out * 0.006 * s), (0.02 * s, 0.024 * s, 0.05 * s), "gold_dark")
    _brill_rope(ctx, on, 0.055)
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", ((0.09, 0.125), (0.121, 0.13), (0.112, 0.205), (0.08, 0.205)), lambda i, _j: edge if hq and i == 0 else coat, (0.125, 0.21, 0.118, 0.122))
    if hq:
        sc._boot_cuffs(ctx, "leather", flare=1.2)


def _curled_tricorn(ctx, color, trim):
    """Brill's black tricorn: long low corners out to the sides, a high back, and a front wall whose two points curl up
    either side of a dip in the middle, all edged in thick gold cord."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 24 if hq else 14
    # (degrees from the front, reach, height of the edge), and back again on the other side.
    shape = ((0, 0.272, 0.236), (24, 0.29, 0.345), (45, 0.285, 0.3), (66, 0.325, 0.185), (86, 0.4, 0.112), (108, 0.35, 0.16), (140, 0.285, 0.262), (180, 0.262, 0.292))

    def edge(az):
        az = min(az % 360, 360 - az % 360)
        i = next(i for i in range(len(shape) - 1) if az <= shape[i + 1][0])
        (a, r0, z0), (b, r1, z1) = shape[i], shape[i + 1]
        t = (az - a) / (b - a)
        t = t * t * (3 - 2 * t)
        return r0 + (r1 - r0) * t, z0 + (z1 - z0) * t
    turns = [360 * k / n for k in range(n)] if hq else [0, 24, 48, 72, 87, 110, 145, 180, 215, 250, 273, 288, 312, 336]
    rings = [[] for _ in range(6 if hq else 5)]
    for az in turns:
        reach, high = edge(az)
        a = math.radians(az)
        low = 0.134 - 0.034 * (1 - math.cos(a)) / 2 - 0.012 * abs(math.sin(a))
        fold = 0.228 + 0.42 * (reach - 0.262)

        def at(r, z):
            return _at(ctx, r * math.sin(a), 0.012 - r * math.cos(a), z)
        wall = [(0.19, low), (fold, low - 0.004), (fold + (reach - fold) * 0.45, low + (high - low) * 0.5), (reach, high), (fold + (reach - fold) * 0.45 - 0.02, low + (high - low) * 0.5 + 0.012), (0.18, low + 0.03)]
        if not hq:
            t = 0.78
            wall = [wall[0], wall[1], (fold + (reach - fold) * t + 0.004, low + (high - low) * t), (reach + 0.004, high + 0.006), wall[5]]
        for ring, (r, z) in zip(rings, wall):
            ring.append(at(r, z))
    _rook_solid(mb, [("head", ring) for ring in rings], color if hq else lambda i, _j: trim if i == 2 else color)
    with mb.bound_to("head"):
        if hq:
            mb.path(rings[3] + rings[3][:1], [0.0165 * s] * (n + 1), 3, trim)
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.012, 0)) @ Matrix.Scale(s, 4)):
            mb.lathe([(0.208, 0.12), (0.195, 0.2), (0.15, 0.255), (0.05, 0.275)] if hq else [(0.21, 0.12), (0.17, 0.24)], 10 if hq else 6, color, smooth=hq)


def _brill_chops(ctx):
    """Brill's moustache, swept out over the corners of his grin into big, bushy mutton chops that run down his jaw, round
    a bare, stubbled chin."""
    sc = _sc()
    hq, tones = ctx.hq, ("rock", "hair_gray", "rock_dark")
    locks = [
        # Down in front of the ear; along the jaw; and two that bush out behind, with blunt ends.
        ([(0.166, -0.1, 0.1, 0.022), (0.182, -0.086, 0.03, 0.036), (0.19, -0.094, -0.05, 0.044), (0.186, -0.124, -0.11, 0.036)], 0, True),
        ([(0.16, -0.126, -0.06, 0.02), (0.18, -0.142, -0.12, 0.042), (0.166, -0.166, -0.185, 0.046), (0.138, -0.176, -0.236, 0.024)], 1, True),
        ([(0.186, -0.08, -0.05, 0.022), (0.216, -0.088, -0.11, 0.042), (0.21, -0.112, -0.18, 0.044), (0.184, -0.13, -0.236, 0.022)], 0, True),
        ([(0.186, -0.04, -0.06, 0.02), (0.214, -0.04, -0.11, 0.034), (0.21, -0.06, -0.165, 0.034), (0.19, -0.076, -0.21, 0.016)], 0, False),
        ([(0.128, -0.156, -0.1, 0.014), (0.142, -0.176, -0.145, 0.03), (0.128, -0.186, -0.19, 0.03), (0.108, -0.176, -0.224, 0.014)], 0, False),
    ]
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            for run, streak, low_too in locks:
                if hq or low_too:
                    sc._vane_lock(ctx, [(sign * x, y - (0.0 if hq else 0.01), z, half) for x, y, z, half in run], 5 if hq else 3, 0.03, streak, sign, 1.2, tones)
            run = [(0.003, -0.224, -0.062, 0.013), (0.046, -0.234, -0.064, 0.024), (0.1, -0.212, -0.078, 0.03), (0.15, -0.186, -0.112, 0.028), (0.176, -0.18, -0.15, 0.01)]
            sc._vane_lock(ctx, [(sign * x, y, z, half) for x, y, z, half in run], 5 if hq else 3, 0.024, 1, sign, 1.1, tones)
    if hq:
        for x, z in ((-0.062, -0.166), (-0.044, -0.182), (-0.024, -0.17), (-0.006, -0.186), (0.014, -0.172), (0.034, -0.184), (0.054, -0.17), (-0.03, -0.196), (0.022, -0.198)):
            sc._crew_dot(ctx, x, z, 0.0085, "rock_dark")


def brill_deck_boss(ctx):
    """Bosun Brill as the deck boss, from his portrait: his own face, anchor and gold hoop between a big moustache and
    mutton chops, his chin bare and stubbled; a black, gold-edged tricorn; and a red waistcoat with gold buttons and dark
    edges over an open cream shirt with full rolled sleeves, an iron chain and a coil of rope on his left shoulder."""
    sc = _sc()
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    red, dark, shirt = "faction_a", "faction_c", "canvas"
    mb.plain = {red, dark, shirt, "canvas_dark", "cloth_black", "gold", "gold_dark", "rock", "rock_dark", "hair_gray", "rope", "wood_deck", "iron", "iron_light"}
    front = _brill_front(ctx, (("chest", ((1.12, 6), (1.215, 15), (1.3, 30), (1.375, 46)) if hq else ((1.12, 8), (1.36, 42))),), (shirt,), inset=0.014)
    # Red behind the waistcoat's waist, where it parts from the chest when he's knocked back.
    _laid(ctx, "spine", front, ((1.06, -75, 75), (1.2 if hq else 1.135, -75, 75)), 4, red, -0.001)
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.385 * s), 0.115 * s * g, 0.088 * s * g, sides=8 if hq else 5, color=ctx.hero.skin)
    _laid(ctx, "chest", front, ((1.2, -2, 2), (1.29, -13, 13), (1.375, -30, 30)) if hq else ((1.2, -2, 2), (1.36, -28, 28)), 5 if hq else 3, ctx.hero.skin, 0.008 if hq else 0.012)
    on = sc._crew_waistcoat(ctx, (("spine", ((0.305, 0.264, -0.028, 0.875, 5), (0.332, 0.277, -0.06, 0.97, 0.8), (0.306, 0.244, -0.02, 1.105, 0.8))), ("chest", ((0.302, 0.244, -0.02, 1.085, 0.8), (0.352, 0.264, -0.01, 1.215, 11), (0.338, 0.244, 0.0, 1.3, 25), (0.23, 0.175, 0.0, 1.39, 42)))), red, dark, 0.024)
    # The shirt's collar, folded out over the neck of the waistcoat, with a long point on each side.
    half = ((41, 33, 1.225), (46, 46, 1.27), (60, 60, 1.31), (76, 76, 1.325), (100, 98, 1.335), (138, 136, 1.34), (180, 180, 1.34)) if hq else ((42, 30, 1.235), (76, 76, 1.315), (128, 128, 1.33), (180, 180, 1.33))
    columns = []
    for turn, hem, low in [(-a, -b, z) for a, b, z in half[:-1]] + list(half[::-1]):
        d = Vector((math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0.0))
        fold = [(d * r + Vector((0, 0.01, z))) * s for r, z in ((0.15, 1.35), (0.172, 1.408))]
        columns.append(("chest", fold + [on(turn, 1.386, 0.03 if hq else 0.044)[0], on((turn + hem) / 2, max(low + 0.012, 1.302), 0.034 if hq else 0.052)[0], on(hem, low, 0.028 if hq else 0.044)[0], on(hem, low, -0.004)[0]]))
    _rook_solid(mb, columns, lambda _i, j: shirt if j in (1, 2, 3) else "canvas_dark")
    for z, x in ((1.2, 0.15), (1.115, 0.13), (1.0, 0.125), (0.92, 0.12)) if hq else ((1.17, 0.13), (0.98, 0.13)):
        for sign in (1, -1):
            p, out = _on_at(ctx, on, sign * x, z, 0.004)
            with mb.bound_to("chest" if z > 1.09 else "spine"):
                if hq:
                    sc._cassian_button(ctx, p, out, 0.023)
                else:
                    mb.box(tuple(p), (0.044 * s, 0.03 * s, 0.044 * s), "gold")
    sc._brill_face(ctx)
    _brill_nape(ctx)
    _brill_chops(ctx)
    _curled_tricorn(ctx, "cloth_black", "gold")
    for side in ("L", "R"):
        rows = ((0.05, -0.125), (0.12, -0.075), (0.15, 0.02), (0.16, 0.15), (0.134, 0.245), (0.15, 0.252), (0.145, 0.325)) if hq else ((0.07, -0.1), (0.16, 0.02), (0.15, 0.31))
        sc._scrap_cloth(ctx, f"upper_arm.{side}", rows, (lambda i, _j: "canvas_dark" if i == 4 else shirt) if hq else shirt)
    # The chain: from under the rope on his left shoulder down across his front to the sash.
    stops = [(0.2 - 0.315 * t, 1.345 - 0.4 * t) for t in ((k + 0.5) / 11 for k in range(11))] if hq else [(0.19 - 0.29 * t, 1.33 - 0.38 * t) for t in (k / 6 for k in range(7))]
    links = [_on_at(ctx, on, x, z, 0.02 if hq else 0.034) for x, z in stops]
    if hq:
        for k, ((p, out), (_x, z)) in enumerate(zip(links, stops)):
            ahead = links[min(k + 1, len(links) - 1)][0] - links[max(k - 1, 0)][0]
            along = (ahead - out * ahead.dot(out)).normalized()
            across = out.cross(along)
            with mb.bound_to("chest" if z > 1.09 else "spine"):
                if k % 2:
                    mb.tube(p - along * 0.03 * s, p + along * 0.03 * s, 0.013 * s, sides=4, color="iron_light")
                else:
                    ring = [p + (along * 0.034 * math.cos(t) + across * 0.022 * math.sin(t)) * s for t in (2 * math.pi * j / 6 for j in range(6))]
                    mb.path(ring + ring[:1], [0.009 * s] * 7, 3, "iron")
    else:
        for bone, part in (("chest", links[:5]), ("spine", links[4:])):
            with mb.bound_to(bone):
                mb.path([p for p, _out in part], [(0.026 if k % 2 else 0.013) * s for k in range(len(part))], 3, "iron")
    _brill_rope(ctx, on, 0.03)
    # The gold sash and its hanging end.
    sc._crew_belt(ctx, 0.31, 0.335, 0.26, 0.79, 0.9, "gold")
    if hq:
        _rook_solid(mb, [(bone, [Vector((x + a * half, -y - b * 0.012, z)) * s for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]) for bone, x, y, z, half in (("hips", -0.13, 0.318, 0.86, 0.035), ("thigh.R", -0.15, 0.31, 0.74, 0.05), ("thigh.R", -0.165, 0.275, 0.6, 0.062))], "gold")
        sc._boot_cuffs(ctx, "leather", flare=1.14)


# ---- 7. Hask ------------------------------------------------------------------------------------

def hask_ironclad(ctx):
    """Hask: Warden ironclad gunner — riveted steel half-helm with crest & braided back mohawk tail, full steel cuirass, spiked pauldrons, armored vambraces & steel tassets."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    with ctx.mb.bound_to("head"):
        # Steel half-helm bowl + noseguard + crest
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.1), (0.22 * s, 0.22 * s, 0.16 * s), ctx.q["head_s"], 4 if hq else 3, "iron_light", smooth=False)
        ctx.mb.box(tuple(_at(ctx, 0, -0.21, 0.04)), (0.04 * s, 0.025 * s, 0.11 * s), "iron")
        ctx.mb.plate([_at(ctx, 0, -0.18, 0.2), _at(ctx, 0, 0.18, 0.2), _at(ctx, 0, 0.08, 0.34), _at(ctx, 0, -0.12, 0.3)], 0.02 * s, "faction_b")
        # Braided mohawk tail out the back
        ctx.mb.path([_at(ctx, 0, 0.2, 0.08), _at(ctx, 0, 0.26, -0.06), _at(ctx, 0, 0.22, -0.22)], [0.045 * s, 0.036 * s, 0.015 * s], 5 if hq else 3, "hair_black")
    sc.scar(ctx, side=1)
    sc.cuirass(ctx, "iron", "faction_b")
    sc.pauldrons(ctx, "iron_light", True, "faction_b")
    sc.tabard(ctx, "faction_a", "faction_b", length=0.45)
    sc.chain_wrap(ctx)
    _cuffs(ctx, "iron_light", start=0.45, flare=1.22)
    _greaves(ctx, "iron", "iron_light")


def hask_privateer(ctx):
    """Hask: Obsidian deep-sky privateer — knotted crimson head-bandana with tails & braided chin-beard, sleeveless obsidian trenchcoat with upturned studded collar & dual brass bandoliers."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.bandana(ctx, "gem_red", tails=True)
    with ctx.mb.bound_to("head"):
        pts = [_at(ctx, 0, -0.17, -0.14), _at(ctx, 0, -0.19, -0.24), _at(ctx, 0, -0.17, -0.34)]
        ctx.mb.path(pts, [0.05 * s, 0.042 * s, 0.016 * s], 5 if hq else 3, "hair_black")
        if hq:
            ctx.mb.tube(pts[1], pts[1].lerp(pts[2], 0.4), 0.044 * s, sides=5, color="brass")
    sc.scar(ctx, side=1)
    sc.long_coat(ctx, "cloth_black", "leather_dark", tail_len=0.36)
    sc.high_collar(ctx, "cloth_black")
    sc.cross_belt(ctx, "brass")
    sc.sash(ctx, "gem_red", tail=True)
    _cuffs(ctx, "leather_dark", start=0.58, flare=1.18)


# ---- 8. Wren ------------------------------------------------------------------------------------

def wren_plague_doc(ctx):
    """Sawbones Wren: Obsidian plague doctor — wide dark slouch hat, long brass-and-leather plague beak mask with glowing green lenses, waxed shoulder capelet, buttoned trenchcoat & tonic flasks."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hood(ctx, "cloth_black")
    _wide_hat(ctx, "cloth_black", "iron_light", brim_r=0.36, crown_h=0.18, sag=0.05)
    with ctx.mb.bound_to("head"):
        # Plague beak projecting forward (-Y) + glowing emerald lenses
        ctx.mb.tube(_at(ctx, 0, -0.17, -0.02), _at(ctx, 0, -0.42, -0.1), 0.078 * s, 0.014 * s, sides=6 if hq else 4, color="leather_dark")
        if hq:
            ctx.mb.tube(_at(ctx, 0, -0.26, -0.045), _at(ctx, 0, -0.29, -0.055), 0.056 * s, sides=6, color="brass")
        for sign in (1, -1):
            ctx.mb.sphere(_at(ctx, sign * 0.075, -0.195, 0.03), 0.036 * s, 6 if hq else 4, 3, "glass", smooth=False)
    sc.long_coat(ctx, "leather_dark", "cloth_black", tail_len=0.28)
    sc.cape(ctx, "cloth_black", length=0.72)
    sc.bandolier(ctx, "glass")
    with ctx.mb.bound_to("hips"):
        for sign in (1, -1):
            ctx.mb.sphere((sign * 0.24 * w * s, -0.06 * s, 0.8 * s), 0.045 * s, 6 if hq else 4, 3, "toxic", smooth=False)


def wren_gentleman(ctx):
    """Sawbones Wren: Emerald Victorian gentleman-surgeon — tall silk stovepipe top hat with emerald band, swept silver side hair, brass monocle, emerald frock coat, cream cravat & watch chain."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    _side_tufts(ctx)
    _top_hat(ctx, "cloth_black", "faction_a")
    _monocle(ctx, side=-1, frame="gold", lens="glass")
    sc.long_coat(ctx, "faction_a", "cloth_white", tail_len=0.32)
    with ctx.mb.bound_to("chest"):
        # Cream cravat & gold lapel/watch trim
        ctx.mb.plate([(-0.06 * s, -0.19 * g * s, 1.36 * s), (0.06 * s, -0.19 * g * s, 1.36 * s), (0.04 * s, -0.205 * g * s, 1.15 * s), (-0.04 * s, -0.205 * g * s, 1.15 * s)], 0.02 * s, "cloth_white")
        if hq:
            ctx.mb.path([(-0.08 * s, -0.2 * g * s, 1.09 * s), (0.0, -0.215 * g * s, 1.03 * s), (0.12 * s, -0.195 * g * s, 1.08 * s)], [0.006 * s] * 3, 3, "gold")
    _cuffs(ctx, "cloth_white", start=0.74, flare=1.32)
    sc.tool_belt(ctx)


# ---- 9. Ivo -------------------------------------------------------------------------------------

def _ivo_tall_collar(ctx, color, lining, edge, lq_edge=True, half=None):
    """Ivo's tall standing collar: up round his jaw at the back and sides, with two points in front and an open V at the
    throat. edge pipes the top and the front; in LQ it's a band along the top, or nothing. half replaces its seven
    stations, back to front, each (base x, y, z, top x, y, z)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = half or [(0, 0.15, 1.365, 0, 0.236, 1.492), (0.11, 0.115, 1.368, 0.172, 0.174, 1.5), (0.155, 0.02, 1.37, 0.246, 0.02, 1.492), (0.15, -0.072, 1.355, 0.25, -0.112, 1.462), (0.112, -0.138, 1.325, 0.2, -0.208, 1.412), (0.078, -0.168, 1.285, 0.128, -0.218, 1.318), (0.034, -0.184, 1.236, 0.044, -0.198, 1.232)]
    if not hq:
        half = [(a * 1.04, b * 1.06, c, d * 1.02, e * 1.04, f) for a, b, c, d, e, f in (half[0], half[2], half[3], half[4], half[6])]
    rings, top = [], []
    for a, b, c, d, e, f in [(-p[0], p[1], p[2], -p[3], p[4], p[5]) for p in half[:0:-1]] + half:
        base, tip = Vector((a, b, c)), Vector((d, e, f))
        out = Vector((d, e, 0)).normalized() * 0.018
        rim = [tip + (base - tip) * 0.2 + out * 1.5] if lq_edge and not hq else []
        rings.append(("chest", [p * s for p in [base + out, *rim, tip + out * (1.5 if rim else 1), tip, base]]))
        top.append((tip + out * 0.5) * s)
    if hq:
        _rook_solid(mb, rings, lambda _i, j: lining if j == 2 else color)
        with mb.bound_to("chest"):
            mb.path(top, [0.013 * s] * len(top), 3, edge)
    else:
        _rook_solid(mb, rings, (lambda _i, j: edge if j in (1, 2) else color) if lq_edge else lambda _i, j: lining if j == 2 else color)


def _brow_goggles(ctx, x, y, z, lens, strap, wide, deep=0.034):
    """Brass goggles pushed up on the brow: thick rims round domed lenses at head-relative (+-x, y, z), a bridge, and a
    leather strap through strap's scaled points for his left side. The strap is mirrored, and joined if its last point is
    on the centre line."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    m = 9 if hq else 6
    flip = [Vector((-p.x, p.y, p.z)) for p in strap]
    runs = [flip + strap[-2::-1]] if abs(strap[-1].x - ctx.centre.x) < 1e-5 else [flip, strap]
    with mb.bound_to("head"):
        for run in runs:
            sc._cr_band(ctx, run, [wide] * len(run), 0.008, "leather", flat=True)
        for sign in (1, -1):
            with mb.xf(sc._scrap_facing(ctx, _at(ctx, sign * x, y, z), Vector((sign * 0.24, -1, 0.36)))):
                if hq:
                    mb.lathe([(0.054, -deep), (0.069, 0.012), (0.067, 0.031), (0.051, 0.034), (0.048, 0.018)], m, lambda i, _j: "gold_dark" if i == 0 else "brass", smooth=False)
                    mb.lathe([(0.051, 0.014), (0.031, 0.035)], m, lens, smooth=False)
                    mb.box((-0.016, 0.018, 0.034), (0.014, 0.022, 0.007), "cloud")
                else:
                    mb.lathe([(0.06, -deep), (0.069, 0.022)], m, "brass", smooth=False)
                    mb.lathe([(0.054, 0.014), (0.048, 0.034)], m, lens, smooth=False)
        mb.tube(_at(ctx, -0.028, y - 0.02, z), _at(ctx, 0.028, y - 0.02, z), 0.013 * s, sides=4, color="brass")


def _astrolabe(ctx, spot):
    """A gold ring with a cross inside, flat on the cloth at spot, a (point, normal) pair."""
    r0, r1, thick = (0.036, 0.053, 0.016) if ctx.hq else (0.045, 0.063, 0.016)
    with ctx.mb.xf(_sc()._scrap_facing(ctx, *spot)):
        if ctx.hq:
            ctx.mb.lathe([(r0, -0.004), (r1, -0.004), (r1, thick), (r0, thick), (r0, -0.004)], 12, "gold", smooth=False, caps=(False, False))
        else:
            ctx.mb.lathe([(r1, -0.004), (r1, thick)], 6, "gold", smooth=False)
            ctx.mb.lathe([(r0, 0.0), (r0, thick + 0.006)], 6, "navy", smooth=False)
        d = r1 * (0.66 if ctx.hq else 0.5)
        for a, b in (((-d, -d), (d, d)), ((-d, d), (d, -d))):
            ctx.mb.tube((*a, thick * (0.4 if ctx.hq else 1.4)), (*b, thick * (0.4 if ctx.hq else 1.4)), 0.0075 if ctx.hq else 0.012, sides=4 if ctx.hq else 3, color="gold")


def _wizard_hat(ctx):
    """Ivo's big cobalt wizard hat: a wide dipping brim tilted up off his face, a tall crown that bends over to his
    right at the tip, a leather band, and a glowing crystal on a gold mount at the front."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 16 if hq else 8
    place = Matrix.Translation(_at(ctx, 0, 0.014, 0.142)) @ Matrix.Rotation(math.radians(-13), 4, "X") @ Matrix.Scale(s, 4)

    def ring(centre, r, along=Vector((0, 0, 1)), shape=lambda a: (1.0, 0.0)):
        back = (Vector((0, 1, 0)) - along * along.y).normalized()
        side = back.cross(along)
        out = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            grow, up = shape(a)
            out.append(Vector(centre) + (side * math.cos(a) + back * math.sin(a)) * r * grow + Vector((0, 0, up)))
        return out

    def brim(drop):
        # Short and high over his eyes, long and dipping at the sides and back.
        def shape(a):
            front = max(0.0, -math.sin(a))
            return 1.0 - 0.17 * front ** 2, drop * (1 - 1.35 * front ** 2) + (0.012 * math.sin(3 * a + 0.6) * abs(drop) / 0.05 if hq else 0.0)
        return shape
    rings = [ring((0, 0, -0.012), 0.2), ring((0, 0, -0.016), 0.33, shape=brim(-0.012)), ring((0, 0, -0.012), 0.445, shape=brim(-0.05)), ring((0, 0, 0.008), 0.445, shape=brim(-0.05)), ring((0, 0, 0.012), 0.33, shape=brim(-0.01))]
    if not hq:
        rings = [rings[0], *rings[2:4]]
    crown = [((0, 0, 0.022), 0.216), ((0, 0.004, 0.09), 0.2), ((0.004, 0.012, 0.18), 0.162), ((0.004, 0.022, 0.268), 0.126), ((-0.012, 0.032, 0.335), 0.1), ((-0.055, 0.04, 0.392), 0.076), ((-0.118, 0.045, 0.412), 0.054), ((-0.178, 0.046, 0.388), 0.034), ((-0.218, 0.046, 0.335), 0.003)]
    if not hq:
        crown = [crown[k] for k in (0, 2, 4, 6, 8)]
    for i, (c, r) in enumerate(crown):
        way = Vector(crown[min(i + 1, len(crown) - 1)][0]) - Vector(crown[max(i - 1, 0)][0])
        along = way.normalized() if i > 1 else Vector((0, 0, 1))
        fold = (1.05 if i % 2 else 0.95) if hq and 2 < i < len(crown) - 1 else 1.0  # Slouched folds.
        rings.append(ring(c, r * fold, along))
    with mb.xf(place):
        _rook_solid(mb, [("head", r) for r in rings], "faction_a")
        with mb.bound_to("head"):
            _rook_solid(mb, [("head", ring((0, 0.002, z), r)) for z, r in (((0.02, 0.21), (0.022, 0.226), (0.088, 0.21), (0.09, 0.19)) if hq else ((0.015, 0.232), (0.095, 0.21)))], "leather_dark")
    with mb.bound_to("head"):
        tall = 1.14
        with mb.xf(place @ Matrix.Translation((0, -0.214, 0.097 if hq else 0.104)) @ Matrix.Rotation(math.radians(-14), 4, "X")):
            with mb.xf(Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Diagonal((0.8 * tall, 1.12 * tall, 1, 1))):
                mb.lathe([(0.066, -0.006), (0.066, 0.016), (0.052, 0.024)] if hq else [(0.068, -0.006), (0.062, 0.02)], 8 if hq else 6, "gold", smooth=False)
            with mb.xf(Matrix.Translation((0, -0.022, 0)) @ Matrix.Diagonal((1, 0.7, 1, 1))):
                rows = [(0.003, -0.092), (0.042, -0.044), (0.042, 0.044), (0.003, 0.092)]
                mb.lathe([(r * tall, z * tall) for r, z in rows], 6, lambda i, j: "lightning" if hq and (i + j) % 4 == 0 else "liftstone", smooth=False)


def ivo_aether_mage(ctx):
    """Ivo the academy aether-mage, from his portrait: a big cobalt wizard hat bent over at the tip with a glowing
    crystal on the band, brown waves and a hint of blue under the brim, and a gold-edged cobalt coat with a tall collar,
    two astrolabe rings joined by a sagging gold chain, and capped shoulders."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    coat, trim = "faction_a", "gold"
    up = 0.0 if hq else 0.012

    # ---- head: only the hair that shows below the hat.
    dark, warm = "hair_brown", "leather"
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.036, 0.01), (0.211 * s, 0.2 * s, 0.185 * s), 10 if hq else 6, 6 if hq else 4, dark, smooth=False)
        locks = [
            ([(0.02, -0.15, 0.185, 0.02), (0.085, -0.178, 0.165, 0.032), (0.15, -0.152, 0.128, 0.03), (0.196, -0.1, 0.08, 0.004)], dark),
            ([(-0.03, -0.15, 0.185, 0.02), (-0.09, -0.176, 0.162, 0.032), (-0.152, -0.15, 0.122, 0.03), (-0.196, -0.1, 0.07, 0.004)], warm),
            ([(0.175, -0.11, 0.15, 0.02), (0.212, -0.076, 0.07, 0.034), (0.218, -0.052, 0.0, 0.026), (0.206, -0.07, -0.055, 0.004)], dark),
            ([(-0.175, -0.11, 0.15, 0.02), (-0.212, -0.076, 0.07, 0.034), (-0.218, -0.052, 0.0, 0.026), (-0.206, -0.07, -0.055, 0.004)], dark),
            ([(0.196, 0.04, 0.11, 0.045), (0.226, 0.082, 0.03, 0.046), (0.216, 0.112, -0.05, 0.038), (0.245, 0.13, -0.11, 0.004)], warm),
            ([(-0.196, 0.04, 0.11, 0.045), (-0.226, 0.082, 0.03, 0.046), (-0.216, 0.112, -0.05, 0.038), (-0.245, 0.13, -0.11, 0.004)], warm),
            ([(0.1, 0.19, 0.09, 0.055), (0.118, 0.22, 0.0, 0.056), (0.105, 0.206, -0.08, 0.04), (0.135, 0.22, -0.13, 0.004)], dark),
            ([(-0.1, 0.19, 0.09, 0.055), (-0.118, 0.22, 0.0, 0.056), (-0.105, 0.206, -0.08, 0.04), (-0.13, 0.22, -0.125, 0.004)], dark),
            ([(0.0, 0.215, 0.09, 0.05), (0.0, 0.238, 0.0, 0.054), (0.012, 0.22, -0.08, 0.036), (-0.01, 0.232, -0.13, 0.004)], warm),
        ]
        for run, color in locks if hq else locks[:6]:
            sc._cr_strand(ctx, run if hq else [(x, y, z, w * 1.2 if w > 0.004 else w) for x, y, z, w in run], 6 if hq else 4, 0.032, color)
        # The blue streak starts at the hairline and goes up under the hat.
        sc._cr_strand(ctx, [(-0.018, -0.165, 0.195, 0.024), (-0.05, -0.196, 0.172, 0.024 if hq else 0.03), (-0.1, -0.194, 0.146, 0.018), (-0.136, -0.172, 0.118, 0.004)], 5 if hq else 3, 0.028, "gem_blue")
    sc._ivo_face(ctx)
    _wizard_hat(ctx)

    # ---- the coat, closed to a small V of bare throat.
    rows = [(0.235, 0.175, 0.169, *[1.045] * 3), (0.266, 0.194, 0.184, *[1.15] * 3), (0.274, 0.184, 0.182, *[1.265] * 3), (0.212, 0.146, 0.152, *[1.345] * 3), (0.1, 0.088, 0.09, *[1.395] * 3)]
    if not hq:
        del rows[1]
    throat = 2 if hq else 1
    on = _rook_shell(ctx, "chest", rows, lambda i, az: ctx.hero.skin if i > throat and az < 50 or i == throat and az < 24 else coat)
    waist = [(0.226, 0.17, 0.168, *[0.9] * 3), (0.232, 0.174, 0.17, *[1.0] * 3), (0.248, 0.184, 0.176, *[1.09] * 3)]
    low = _rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: coat, "chest")
    _ivo_tall_collar(ctx, coat, coat, trim)

    def line(run, half=0.009):
        _rook_strip(ctx, run, half if hq else half * 1.5, 0.011, trim, trim, 0.004)
    line([("chest", on(0, z, up + 0.003)) for z in ((1.235, 1.14, 1.06) if hq else (1.235, 1.06))] + [("spine", low(0, z, up + 0.003)) for z in ((0.99, 0.925) if hq else (0.925,))])
    for sign in (1, -1):  # The plastron's edges, running down from the rings.
        if hq:
            line([("chest", on(sign * az, z, 0.003)) for az, z in ((33, 1.215), (24, 1.13), (17, 1.06))] + [("spine", low(sign * 15, z, 0.003)) for z in (0.99, 0.925)], 0.008)
            line([("chest", on(sign * az, z, 0.004)) for az, z in ((38, 1.27), (67.5, 1.322))], 0.009)
            line([("chest", on(sign * az, z, 0.005)) for az, z in ((95, 1.33), (112.5, 1.318), (135, 1.29), (157.5, 1.25), (180, 1.2))], 0.009)

    # ---- the skirt to mid-thigh, hemmed and edged in gold.
    skirt = ((0.222, 0.17, 0.17, 0.93, False), (0.24, 0.192, 0.192, 0.8, False), (0.266, 0.22, 0.226, 0.61, True), (0.27, 0.224, 0.23, 0.578, True))
    if not hq:
        skirt = [(a + up, b + up, c + up, z, k) for a, b, c, z, k in (skirt[0], skirt[2], skirt[3])]
    last = len(skirt) - 2
    sc._crew_skirt(ctx, skirt, 7 if hq else 4, 13 if hq else 7, lambda i, _j: trim if i == last else coat, "navy", 0.02 if hq else 0.035)
    for sign in (1, -1) if hq else ():
        run = []
        for rx, front, _back, z, swings in skirt:
            a = math.radians(11)
            out = Vector((sign * math.sin(a) / rx, -math.cos(a) / front, 0)).normalized()
            run.append((("thigh.L" if sign > 0 else "thigh.R") if swings else "hips", ((Vector((sign * rx * math.sin(a), -front * math.cos(a), z)) + out * 0.004) * s, out)))
        line(run, 0.011)

    # ---- the astrolabe rings, and the chain that sags between them.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            _astrolabe(ctx, on(sign * 34, 1.246, up + 0.004))
        for sag, r in ((0.05, 0.0085), (0.088, 0.007)) if hq else ((0.066, 0.014),):
            n = 11 if hq else 5
            run = [on(27 * t, 1.243 - sag * (1 - t * t), up + 0.017)[0] for t in (2 * k / (n - 1) - 1 for k in range(n))]
            mb.path(run, [r * s * (1.3 if hq and k % 2 else 1.0) for k in range(n)], 4 if hq else 3, trim)

    # ---- capped shoulders and turned-back cuffs.
    for side in ("L", "R"):
        cap = [(0.02, -0.066), (0.074, -0.05), (0.1, -0.006), (0.106, 0.05), (0.118, 0.054), (0.112, 0.074)]
        sc._crew_cuff(ctx, f"upper_arm.{side}", cap, lambda i, _j: trim if i > 2 else coat, (-0.045, 0.06, 0.09, 0.112))
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.056, 0.13), (0.08, 0.138), (0.087, 0.198), (0.092, 0.214), (0.058, 0.226)], lambda i, _j: coat if i == 1 else trim, (0.13, 0.226, 0.082, 0.09))
        if not hq:
            sc._crew_cuff(ctx, f"upper_arm.{side}", None, trim, (0.045, 0.075, 0.118, 0.12))

    sc._crew_belt(ctx, 0.246, 0.194, 0.192, 0.872, 0.934, trim)
    with mb.bound_to("hips"):
        if hq:
            sc._cr_buckle(ctx, Vector((0, -0.198, 0.903)) * s, 0, 0.085, 0.076, "gold_dark", "leather_dark")
        else:
            mb.box((0, -0.212 * s, 0.903 * s), (0.08 * s, 0.03 * s, 0.07 * s), "leather_dark")
    if hq:
        sc._boot_cuffs(ctx, "leather", flare=1.22)


def _tesla_coil(ctx, base, tip):
    """A copper Tesla coil spire: a brass foot, ribbed coils tapering up a core, and a spike with a glowing tip."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    base, tip = Vector(base), Vector(tip)
    length, ribs = (tip - base).length, 5 if hq else 3
    r0, r1, start, stop = (0.056, 0.03, 0.1, length - 0.13) if hq else (0.064, 0.04, 0.09, length - 0.13)
    foot = [(0.046, 0.0), (0.055, 0.012), (0.055, 0.066), (0.034, 0.08)] if hq else [(0.055, 0.0), (0.05, 0.08)]
    rows, step = list(foot), (stop - start) / ribs
    for k in range(ribs):
        r = r0 + (r1 - r0) * k / (ribs - 1)
        rows += [(r * 0.5, start + step * k), (r, start + step * (k + 0.38))]
    rows += [(0.017, stop), (0.004, length)] if hq else [(0.022, stop), (0.03, length - 0.03), (0.003, length + 0.02)]  # LQ's spike swells into the glow.

    def paint(i, _j):
        if i < len(foot) - 1:
            return "brass"
        if i >= len(rows) - 2:
            return "brass" if hq else "liftstone"
        return "rust"
    with mb.xf(Matrix.Translation(base * s) @ (tip - base).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)):
        mb.lathe(rows, 6 if hq else 4, paint, smooth=False)
        if hq:
            mb.sphere((0, 0, length - 0.006), 0.022, 6, 3, "liftstone", smooth=False)


def ivo_coil_runner(ctx):
    """Ivo the coil-runner, from his portrait: wild brown hair with the blue streak, brass goggles with glowing cyan
    glass pushed up on his forehead, a brown flight jacket with a tall turned-up collar, two broad buckled harness
    straps, and two copper Tesla coils standing up behind his shoulders."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    jacket, strap = "leather", "leather_dark"
    up = 0.0 if hq else 0.012

    # ---- head: his everyday hair, blown about, with goggles holding it back.
    sc._ivo_head(ctx, streak=0.045, skip=(6,) if hq else (2, 3, 9))
    dark, warm = "hair_brown", "leather"
    with mb.bound_to("head"):
        locks = [
            ([(0.0, -0.14, 0.2, 0.03), (0.03, -0.17, 0.285, 0.046), (0.09, -0.15, 0.335, 0.036), (0.16, -0.11, 0.34, 0.004)], warm),
            ([(0.08, -0.1, 0.23, 0.035), (0.135, -0.09, 0.295, 0.046), (0.205, -0.05, 0.31, 0.03), (0.265, -0.02, 0.29, 0.004)], dark),
            ([(-0.13, -0.03, 0.23, 0.035), (-0.2, 0.0, 0.25, 0.042), (-0.26, 0.02, 0.232, 0.028), (-0.305, 0.04, 0.19, 0.004)], warm),
            ([(0.0, 0.02, 0.25, 0.04), (0.0, 0.07, 0.315, 0.05), (0.04, 0.13, 0.335, 0.035), (0.08, 0.2, 0.315, 0.004)], dark),
            ([(0.17, -0.05, 0.19, 0.035), (0.235, -0.03, 0.212, 0.04), (0.285, 0.0, 0.196, 0.025), (0.32, 0.02, 0.155, 0.004)], warm),
            ([(0.03, -0.14, 0.17, 0.02), (-0.035, -0.178, 0.228, 0.045), (-0.105, -0.14, 0.262, 0.048), (-0.17, -0.05, 0.24, 0.036), (-0.205, 0.03, 0.17, 0.004)], dark),  # Under the streak.
            ([(-0.07, 0.0, 0.25, 0.035), (-0.1, 0.03, 0.31, 0.045), (-0.155, 0.07, 0.32, 0.03), (-0.205, 0.1, 0.295, 0.004)], warm),
            ([(0.2, 0.03, 0.1, 0.035), (0.248, 0.05, 0.075, 0.036), (0.28, 0.07, 0.025, 0.02), (0.305, 0.08, -0.025, 0.004)], dark),
            ([(-0.19, 0.03, 0.13, 0.035), (-0.242, 0.05, 0.1, 0.036), (-0.275, 0.07, 0.05, 0.02), (-0.305, 0.075, 0.0, 0.004)], dark),
            ([(0.12, 0.19, -0.01, 0.036), (0.155, 0.22, -0.075, 0.034), (0.21, 0.24, -0.11, 0.004)], warm),
            ([(-0.12, 0.19, -0.01, 0.036), (-0.155, 0.22, -0.075, 0.034), (-0.21, 0.24, -0.105, 0.004)], warm),
        ]
        for run, color in locks if hq else (locks[0], locks[2], locks[4], locks[5]):
            sc._cr_strand(ctx, run if hq else [(x, y, z, w * 1.25 if w > 0.004 else w) for x, y, z, w in run], len(run) if hq else 4, 0.034, color)
    band = [(0.148, -0.2, 0.17), (0.224, -0.12, 0.125), (0.268, 0.0, 0.092), (0.254, 0.152, 0.07), (0.142, 0.268, 0.055), (0.0, 0.298, 0.05)]
    _brow_goggles(ctx, 0.081, -0.222, 0.182, "liftstone", [_at(ctx, *p) for p in (band if hq else (band[0], (0.264, 0.04, 0.088)))], 0.024, 0.06)

    # ---- the jacket, done up to the throat.
    rows = [(0.242, 0.18, 0.174, *[1.045] * 3), (0.27, 0.198, 0.188, *[1.15] * 3), (0.276, 0.186, 0.184, *[1.265] * 3), (0.212, 0.146, 0.152, *[1.345] * 3), (0.1, 0.088, 0.09, *[1.395] * 3)]
    if not hq:
        del rows[1]
    throat = 2 if hq else 1
    on = _rook_shell(ctx, "chest", rows, lambda i, az: ctx.hero.skin if i > throat and az < 50 or i == throat and az < 24 else jacket)
    waist = [(0.24, 0.184, 0.18, *[0.9] * 3), (0.248, 0.188, 0.182, *[0.98] * 3), (0.252, 0.188, 0.181, *[1.09] * 3)]
    low = _rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: jacket, "chest")
    sc._crew_shoulders(ctx, 0.074, jacket)
    _ivo_tall_collar(ctx, jacket, strap, "wood_mid", False)
    # The flap down the front, off centre, with its press studs.
    flap = [("chest", on(8, z, up + 0.003)) for z in ((1.235, 1.14, 1.06) if hq else (1.235, 1.06))] + [("spine", low(8, z, up + 0.003)) for z in ((0.99, 0.925) if hq else (0.925,))]
    _rook_strip(ctx, flap, 0.026, 0.011, jacket, strap, 0.007)
    if hq:
        for bone, face, z in (("chest", on, 1.2), ("chest", on, 1.09), ("spine", low, 0.98)):
            with mb.bound_to(bone), mb.xf(sc._scrap_facing(ctx, *face(8, z, 0.012))):
                mb.box((0, 0, 0.004), (0.02, 0.02, 0.01), "silver")

    # ---- two broad harness straps, over the shoulders to the pack.
    for sign in (1, -1):
        front = [(36, 1.06, 0.004), (36, 1.16, 0.004), (38, 1.25, 0.004), (46, 1.325, 0.006), (90, 1.356, 0.008), (150, 1.29, 0.006), (160, 1.18, 0.004)]
        run = [("chest", on(sign * az, z, up + lift)) for az, z, lift in (front if hq else (front[0], front[2], front[3], front[4]))]
        _rook_strip(ctx, [("spine", low(sign * 37, 0.925, up + 0.004))] + run, 0.036 if hq else 0.04, 0.014, strap, "wood_light" if hq else strap, 0.006)
        with mb.bound_to("chest"):
            sc._cr_buckle(ctx, on(sign * 36.5, 1.17, up + 0.03)[0], 0, 0.108, 0.092, "silver", strap)

    # ---- the pack and its two coils.
    with mb.bound_to("chest"):
        mb.box((0, 0.245 * s, 1.17 * s), ((0.27 if hq else 0.41) * s, 0.14 * s, 0.25 * s), strap)
        if hq:
            for z in (1.1, 1.235):
                mb.box((0, 0.247 * s, z * s), (0.28 * s, 0.15 * s, 0.026 * s), "brass")
        for sign in (1, -1):
            base, tip = Vector((sign * 0.215, 0.262, 1.2)), Vector((sign * 0.452, 0.262, 1.62))
            _tesla_coil(ctx, base, tip)
            if hq:  # A bracket, and a cable feeding each one.
                mb.tube(Vector((sign * 0.1, 0.25, 1.17)) * s, (base + Vector((sign * 0.02, 0, 0.03))) * s, 0.034 * s, sides=6, color="rust_dark")
                mb.path([Vector((sign * x, y, z)) * s for x, y, z in ((0.05, 0.31, 1.24), (0.09, 0.34, 1.31), (0.17, 0.34, 1.33), (0.242, 0.3, 1.265))], [0.011 * s] * 4, 3, "rust")

    # ---- cuffs, the jacket's waistband, trousers and boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.055, 0.15), (0.07, 0.154), (0.073, 0.21), (0.056, 0.224)], strap)
    sc._crew_belt(ctx, 0.25, 0.198, 0.194, 0.862, 0.932, strap)
    with mb.bound_to("hips"):
        if hq:
            sc._cr_buckle(ctx, Vector((0, -0.202, 0.897)) * s, 0, 0.085, 0.074, "silver", strap)
        else:
            mb.box((0, -0.216 * s, 0.897 * s), (0.08 * s, 0.03 * s, 0.06 * s), "silver")
    if hq:
        sc._boot_cuffs(ctx, "leather", flare=1.22)


def chad_vampire(ctx):
    """Chad: Ivo's evil vampire sorcerer twin — swept brown waves with prominent front-left silver-white lock,
    tall crimson-lined vampire collar with silver filigree, white ruffled cravat, dark tailored coat with crimson
    lapels, sweeping crimson cape, silver cuffs & tall boots."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hair_cap(ctx)
    with ctx.mb.bound_to("head"):
        # Swept brown wavy locks framing the forehead, temples, and nape
        waves = [
            (_at(ctx, -0.02, -0.15, 0.16), _at(ctx, -0.14, -0.12, 0.21), _at(ctx, -0.22, 0.02, 0.14), _at(ctx, -0.19, 0.14, -0.04)),
            (_at(ctx, 0.01, -0.16, 0.16), _at(ctx, 0.13, -0.13, 0.20), _at(ctx, 0.21, 0.02, 0.13), _at(ctx, 0.18, 0.14, -0.05)),
            (_at(ctx, -0.11, 0.04, 0.20), _at(ctx, 0.0, 0.14, 0.21), _at(ctx, 0.11, 0.04, 0.20), _at(ctx, 0.0, 0.21, 0.01)),
        ]
        for pts in (waves if hq else waves[:2]):
            ctx.mb.path(pts, [0.055 * s, 0.068 * s, 0.055 * s, 0.028 * s], 5 if hq else 3, ctx.hero.hair)
        # Signature swept white-silver lock (+X = character's left / viewer's right in portrait)
        ctx.mb.path(
            [_at(ctx, 0.0, -0.175, 0.145), _at(ctx, 0.09, -0.18, 0.165), _at(ctx, 0.165, -0.115, 0.13), _at(ctx, 0.18, 0.02, 0.07)],
            [0.032 * s, 0.044 * s, 0.036 * s, 0.015 * s],
            5 if hq else 3,
            "hair_white",
        )
        if hq:
            ctx.mb.path(
                [_at(ctx, 0.02, -0.18, 0.125), _at(ctx, 0.11, -0.165, 0.12), _at(ctx, 0.17, -0.07, 0.085)],
                [0.02 * s, 0.026 * s, 0.011 * s],
                4,
                "hair_white",
            )
    sc.long_coat(ctx, "cloth_black", "cloth_black", tail_len=0.36)
    sc.cape(ctx, "faction_a", length=0.68, lining="cloth_black")
    with ctx.mb.bound_to("chest"):
        # Tall flaring vampire collar (open at front -Y so face and cravat stay visible)
        cols = 8 if hq else 4
        outer_rings, inner_rings = [], []
        for r_idx, (rad_x, rad_y, z) in enumerate(((0.16, 0.16, 1.32), (0.24, 0.21, 1.54))):
            outer, inner = [], []
            for k in range(cols + 1):
                a = math.radians(-118 + 236 * k / cols)  # 0 rad is +Y (back), +/-118 deg leaves front open
                sx = math.sin(a)
                cy = math.cos(a)
                outer.append((rad_x * w * s * sx, rad_y * g * s * cy, z * s))
                inner.append(((rad_x - 0.018) * w * s * sx, (rad_y - 0.018) * g * s * cy, z * s))
            outer_rings.append(outer)
            inner_rings.append(inner)
        ctx.mb.loft([outer_rings[0] + list(reversed(inner_rings[0])), outer_rings[1] + list(reversed(inner_rings[1]))], "cloth_black", smooth=False)
        ctx.mb.loft(inner_rings, "gem_red", smooth=False)
        if hq:
            # Silver filigree trim along top rim of the vampire collar
            ctx.mb.path([(p[0] * 1.02, p[1] * 1.02, p[2] + 0.008 * s) for p in outer_rings[1]], [0.01 * s] * (cols + 1), 3, "silver")
        # White ruffled cravat & glowing crimson clasp at throat
        ctx.mb.plate([(-0.065 * s, -0.185 * g * s, 1.36 * s), (0.065 * s, -0.185 * g * s, 1.36 * s), (0.038 * s, -0.205 * g * s, 1.13 * s), (-0.038 * s, -0.205 * g * s, 1.13 * s)], 0.022 * s, "cloth_white")
        ctx.mb.sphere((0, -0.205 * g * s, 1.33 * s), (0.024 * s, 0.016 * s, 0.028 * s), 6 if hq else 4, 3, "ember", smooth=False)
        # Crimson & silver-trimmed vampire lapels
        for sign in (1, -1):
            ctx.mb.plate(
                [
                    (sign * 0.06 * s, -0.185 * g * s, 1.34 * s),
                    (sign * 0.18 * w * s, -0.175 * g * s, 1.32 * s),
                    (sign * 0.14 * w * s, -0.195 * g * s, 1.12 * s),
                    (sign * 0.04 * s, -0.20 * g * s, 1.14 * s),
                ],
                0.018 * s,
                "gem_red",
            )
            if hq:
                ctx.mb.tube((sign * 0.175 * w * s, -0.18 * g * s, 1.32 * s), (sign * 0.135 * w * s, -0.20 * g * s, 1.12 * s), 0.009 * s, sides=3, color="silver")
    _cuffs(ctx, "silver", start=0.72, flare=1.3)
    _greaves(ctx, "leather_dark", "silver")


# ---- 10. Roxanne --------------------------------------------------------------------------------

def roxanne_valkyrie(ctx):
    """Roxanne: Gilded sky-valkyrie — high braided war-ponytail, winged gilded circlet helm, sculpted ivory-and-gold cuirass with feathered wing-pauldrons, crimson cape & ornate greaves."""
    sc = _sc()
    s, w, hq = ctx.s, ctx.w, ctx.hq
    sc.hair_ponytail(ctx)
    with ctx.mb.bound_to("head"):
        # Winged Valkyrie circlet
        ctx.mb.path([_at(ctx, -0.17, -0.06, 0.12), _at(ctx, 0, -0.205, 0.14), _at(ctx, 0.17, -0.06, 0.12)], [0.015 * s, 0.02 * s, 0.015 * s], 4, "gold")
        for sign in (1, -1):
            ctx.mb.plate([_at(ctx, sign * 0.18, -0.04, 0.12), _at(ctx, sign * 0.22, 0.02, 0.12), _at(ctx, sign * 0.38, 0.16, 0.36), _at(ctx, sign * 0.26, 0.08, 0.26)], 0.016 * s, "enamel")
    sc.cuirass(ctx, "enamel", "gold")
    sc.pauldrons(ctx, "gold", False, "enamel")
    with ctx.mb.bound_to("chest"):
        # Sweeping wing-tips on shoulders
        for sign in (1, -1):
            ctx.mb.plate([(sign * 0.3 * w * s, 0.02 * s, 1.34 * s), (sign * 0.44 * w * s, 0.1 * s, 1.54 * s), (sign * 0.38 * w * s, 0.14 * s, 1.32 * s)], 0.018 * s, "enamel")
    sc.cape(ctx, "gem_red", length=0.4, lining="gold")
    sc.tabard(ctx, "faction_a", "gold", length=0.4)
    _greaves(ctx, "gold", "enamel")


def roxanne_syndicate(ctx):
    """Roxanne: Syndicate neon cyber-corsair — twin high punk pigtails, glowing cyan visor shades, cropped obsidian moto-corsair jacket with neon collar, asymmetric armored left shoulder & plasma hip rig."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hair_cap(ctx)
    _pigtails(ctx, "faction_b", "faction_a")
    with ctx.mb.bound_to("head"):
        # Glowing cyan visor shades
        ctx.mb.box(tuple(_at(ctx, 0, -0.21, 0.035)), (0.26 * s, 0.026 * s, 0.055 * s), "liftstone")
        ctx.mb.box(tuple(_at(ctx, 0, -0.205, 0.068)), (0.27 * s, 0.03 * s, 0.014 * s), "cloth_black")
    sc.short_jacket(ctx, "cloth_black", "faction_a")
    sc.high_collar(ctx, "liftstone")
    with ctx.mb.bound_to("chest"):
        # Asymmetric heavy Syndicate pauldron on left shoulder only
        ctx.mb.sphere((0.3 * w * s, 0, 1.31 * s), (0.18 * s, 0.18 * s, 0.12 * s), 7 if hq else 4, 3, "faction_a", smooth=False)
        ctx.mb.box((0.32 * w * s, -0.14 * s, 1.3 * s), (0.16 * s, 0.02 * s, 0.03 * s), "liftstone")
    with ctx.mb.bound_to("hips"):
        for sign in (1, -1):
            ctx.mb.box((sign * 0.25 * w * s, -0.02 * s, 0.82 * s), (0.06 * s, 0.1 * s, 0.16 * s), "plasma")
    _cuffs(ctx, "plasma", start=0.68, flare=1.3)


# ---- 11. May ------------------------------------------------------------------------------------

def may_centurion(ctx):
    """May: Gilded royal centurion — crested silver-and-crimson plumed morion helm with loose locks below, gilded ceremonial cuirass, scarlet legionary cape, twin matching pauldrons & war tabard."""
    sc = _sc()
    sc.hair_long(ctx, 0.28)
    sc.morion(ctx, "silver", "gem_red")
    sc.cuirass(ctx, "gold", "enamel")
    sc.pauldrons(ctx, "gold", False, "gem_red")
    sc.tabard(ctx, "gem_red", "gold", length=0.38)
    sc.cape(ctx, "gem_red", length=0.36, lining="gold")
    _cuffs(ctx, "gold", start=0.62, flare=1.25)
    _greaves(ctx, "gold", "gem_red")


def may_rebel(ctx):
    """May: Crimson sky-rebel — hair let completely down in long flowing black waves, red-and-gold headband with flying tails, cropped crimson leather jacket, single iron shoulder guard & rogue half-cape."""
    sc = _sc()
    s, w, g, hq = ctx.s, ctx.w, ctx.g, ctx.hq
    sc.hair_long(ctx, 0.44)
    _full_bandana(ctx, "gem_red", tails=True)
    sc.short_jacket(ctx, "gem_red", "cloth_white")
    sc.cross_belt(ctx, "leather_dark")
    with ctx.mb.bound_to("chest"):
        # Single salvaged iron shoulder guard on left shoulder + asymmetric half-cape
        ctx.mb.sphere((0.29 * w * s, 0, 1.3 * s), (0.16 * s, 0.16 * s, 0.1 * s), 7 if hq else 4, 3, "iron_light", smooth=False)
        ctx.mb.plate([(0.06 * w * s, 0.17 * g * s, 1.34 * s), (0.3 * w * s, 0.15 * g * s, 1.32 * s), (0.42 * w * s, 0.34 * g * s, 0.62 * s), (0.04 * w * s, 0.28 * g * s, 0.66 * s)], 0.02 * s, "cloth_black")
    sc.sash(ctx, "gold_dark", tail=True)
    _boot_cuffs_wrap(ctx, "leather_dark", "gold")


# ---- 12. Mirren ---------------------------------------------------------------------------------

_MIRREN_TONES = ("hair_red", "rust", "wood_red")


def _mirren_tunic(ctx, color):
    """A fitted tunic for Mirren. Returns on(az, z, lift) -> (point, normal) on its real surface, waist to neck."""
    sc = _sc()
    w, g, fit = ctx.w, ctx.g, 1.0 if ctx.hq else 1.075
    spine = sc._armada_shell(ctx, "spine", [(rx * w * fit, ry * g * fit, z) for rx, ry, z in ((0.218, 0.158, 0.91), (0.26, 0.182, 1.11))], color)
    rows = ((0.254, 0.178, 1.085), (0.316, 0.192, 1.265), (0.24, 0.158, 1.335), (0.12, 0.108, 1.385)) if ctx.hq else ((0.254, 0.178, 1.085), (0.316, 0.192, 1.27), (0.14, 0.115, 1.38))
    chest = sc._armada_shell(ctx, "chest", [(rx * w * fit, ry * g * fit, z) for rx, ry, z in rows], color)
    return lambda az, z, lift=0.0: (chest if z >= 1.09 else spine)(az, z, lift)


def _mirren_under(ctx, hem, color, top=0.16):
    """The solid layer of Mirren's hair that shows below a hat, down to a hem of (azimuth, z) points round her head."""
    sc = _sc()
    steps = ((0.0, -0.02), (0.02, 0.014), (0.45, 0.03), (1.0, 0.02)) if ctx.hq else ((0.0, -0.02), (0.03, 0.026), (0.55, 0.034), (1.0, 0.03))
    _rook_solid(ctx.mb, [("head", [_at(ctx, *sc._groom_side(ctx, az, z + (top - z) * u, lift)[:3]) for az, z in hem]) for u, lift in steps], color)


def _feather_plume(ctx, root, lean):
    """A full red feather plume standing on the front of a hat: overlapping fronds on a soft core, gold at its foot.
    root is head-relative."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    base = Vector(root)

    def at(side, up):
        return base + Vector((side + lean * up, 0.32 * up, up))
    with mb.bound_to("head"):
        mb.path([_at(ctx, *at(0, up)) for up in ((-0.03, 0.04, 0.12, 0.195, 0.255) if hq else (-0.03, 0.09, 0.19, 0.25))], [r * s for r in ((0.02, 0.05, 0.066, 0.052, 0.02) if hq else (0.028, 0.074, 0.068, 0.026))], 6 if hq else 5, "gem_red")
        mb.tube(_at(ctx, *at(0, -0.045)), _at(ctx, *at(0, 0.022)), 0.022 * s, 0.034 * s, sides=6 if hq else 4, color="gold")
        if hq:
            for foot, tip, out, wide, color in ((0.03, 0.16, 0.1, 0.044, "wood_red"), (0.1, 0.245, 0.082, 0.042, "gem_red")):
                for sign in (1, -1):
                    a, c = at(sign * 0.018, foot), at(sign * out, tip)
                    b = a.lerp(c, 0.55) + Vector((sign * 0.02, -0.02, 0.012))
                    sc._cr_strand(ctx, [(*a, 0.014), (*b, wide), (*c, 0.012)], 4, 0.026, color, _at(ctx, 0, 3.0, 0.4))
            a, b, c = at(0, 0.02), at(0.006, 0.1), at(0.012, 0.19)
            sc._cr_strand(ctx, [(a.x, a.y - 0.03, a.z, 0.014), (b.x, b.y - 0.05, b.z, 0.022), (c.x, c.y - 0.034, c.z, 0.006)], 4, 0.016, "amber", _at(ctx, 0, 3.0, 0.4))


def _parade_shako(ctx, color, trim):
    """Mirren's parade shako: a tall drum, wider at the top, with gold bands, a draped gold cord, a gold badge, a glossy
    black peak edged in gold and a red plume. It sits level over her brows and lower at the back."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 12 if hq else 8

    def spot(az, r, z):
        a = math.radians(az)
        y = 0.018 - r * math.cos(a)
        return _at(ctx, r * math.sin(a), y, z - 0.15 * y)
    rows = ((0.195, 0.112, trim), (0.224, 0.112, trim), (0.226, 0.152, trim), (0.214, 0.154, color), (0.236, 0.342, color), (0.25, 0.344, trim), (0.254, 0.386, trim), (0.226, 0.388, color)) if hq else ((0.226, 0.112, trim), (0.226, 0.156, color), (0.238, 0.34, trim), (0.256, 0.388, trim))
    _rook_solid(mb, [("head", [spot(360 * (k + 0.5) / n, r, z) for k in range(n)]) for r, z, _c in rows], lambda i, _j: rows[i][2])

    def wall(az, z, lift):
        return spot(az, 0.214 + 0.117 * (z - 0.154) + lift, z)
    with mb.bound_to("head"):
        sc._armada_peak(ctx, 0.212, 0.15, 0.098, 0.03)
        if hq:
            rim = []
            for k in range(8):
                az = -72 + 144 * k / 7
                far = 0.217 + 0.098 * math.sqrt(1 - (az / 84) ** 2)
                rim.append(_at(ctx, far * math.sin(math.radians(az)), -far * math.cos(math.radians(az)), 0.15 - 0.03 * math.sqrt(1 - (az / 84) ** 2) + 0.001))
            mb.path(rim, [0.0105 * s] * 8, 3, trim)
        # The cord hangs in a swag from a stud on each side, round the front below the badge and round the back.
        r = 0.013 if hq else 0.016
        run = ((-78, 0.312), (-58, 0.24), (-30, 0.208), (0, 0.2), (30, 0.208), (58, 0.24), (78, 0.312)) if hq else ((-67.5, 0.31), (-22.5, 0.205), (22.5, 0.205), (67.5, 0.31))
        sc._armada_cord(ctx, [wall(az, z, r * 0.7 + (0.0 if hq else 0.012)) for az, z in run], r, 13, trim)
        if hq:
            sc._armada_cord(ctx, [wall(az, z, r * 0.7) for az, z in ((78, 0.312), (105, 0.25), (135, 0.215), (165, 0.2), (195, 0.2), (225, 0.215), (255, 0.25), (282, 0.312))], r, 8, trim)
            for az in (78, -78):
                p = wall(az, 0.314, 0.004)
                sc._cassian_button(ctx, p, Vector((math.sin(math.radians(az)), -math.cos(math.radians(az)), 0)), 0.024)
        # The badge: a winged shield with a domed boss.
        shield = ((0, 0.224), (0.034, 0.252), (0.056, 0.322), (0.026, 0.304), (0, 0.33), (-0.026, 0.304), (-0.056, 0.322), (-0.034, 0.252)) if hq else ((0, 0.215), (0.056, 0.262), (0.05, 0.33), (-0.05, 0.33), (-0.056, 0.262))
        _rook_solid(mb, [("head", [wall(math.degrees(math.asin(x / 0.235)), z, h) for x, z in shield]) for h in (-0.01, 0.022 if hq else 0.034)], trim)
        if hq:
            sc._cassian_button(ctx, wall(0, 0.278, 0.03), Vector((0, -1, 0.05)), 0.024)
    top = wall(0, 0.35, 0.026)
    _feather_plume(ctx, (top - ctx.centre) / s, 0.1)


def _fringed_epaulette(ctx, sign):
    """A big gold epaulette: a rope-edged pad on the shoulder with thick bullion fringe all round its outer side."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    frame = Matrix.Translation(Vector((sign * (0.25 * ctx.w + 0.032), 0.0, 1.34)) * s) @ Matrix.Rotation(math.radians(sign * 14), 4, "Y") @ Matrix.Scale(s, 4)
    with mb.bound_to("chest"), mb.xf(frame):
        if not hq:
            mb.lathe([(0.122, -0.085), (0.108, 0.0), (0.06, 0.03)], 6, lambda i, _j: "gold" if i else "gold_dark", smooth=False)
            return
        mb.lathe([(0.1, -0.016), (0.108, 0.006), (0.092, 0.026), (0.072, 0.018), (0.02, 0.026)], 10, lambda i, _j: "gold_dark" if i == 2 else "gold", smooth=False)
        mb.box((-sign * 0.115, 0, 0.012), (0.1, 0.075, 0.02), "gold")
        for k in range(9):
            a = math.radians(-112 + 224 * k / 8)
            d = Vector((sign * math.cos(a), math.sin(a), 0))
            mb.tube(d * 0.095, d * 0.114 + Vector((0, 0, -0.096)), 0.017, 0.02, sides=3, color="gold_dark" if k % 2 else "gold")


def mirren_bombardier(ctx):
    """Mirren on parade, from her portrait: her own laughing, freckled face, two thick copper plaits over her chest, a navy
    shako with gold bands, cord and badge under a red plume, and a navy tunic with a gold-edged red front, a red standing
    collar, two rows of gold buttons, fringed epaulettes, red cuffs, white gloves and a gold sash."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    blue, red, gold = "navy", "gem_red", "gold"
    mb.plain = {blue, red, gold, "gold_dark", "enamel", "hair_red", "rust", "wood_red", "cloth_black"}
    on = _mirren_tunic(ctx, blue)
    # The red front, widest at the chest, edged in gold.
    rows, half = ((0.93, 22), (1.08, 27), (1.1, 28), (1.265, 37), (1.345, 40)), lambda z: "chest" if z > 1.09 else "spine"
    _laid(ctx, half, on, [(z, -a, a) for z, a in rows], 5 if hq else 3, red, 0.012 if hq else 0.016)
    first = len(mb.verts)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            sc._syndicate_piping(ctx, [on(sign * a, z, 0.012)[0] for z, a in rows], 0.0105, gold)
    _rebind(mb, first, lambda p: half(p.z / s))
    for z, az in ((1.255, 26), (1.155, 22), (1.04, 18)) if hq else ((1.24, 25), (1.13, 21)):
        for sign in (1, -1):
            p, out = on(sign * az, z, 0.018 if hq else 0.026)
            with mb.bound_to("chest" if z > 1.09 else "spine"):
                sc._cassian_button(ctx, p, out, 0.018 if hq else 0.024)
    sc._armada_collar(ctx, (0.142, 1.325), (0.156, 1.402), 15, red, gold, "wood_red", dip=0.024)
    for sign in (1, -1):
        _fringed_epaulette(ctx, sign)
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", ((0.046, 0.12), (0.071, 0.13), (0.064, 0.205), (0.04, 0.205)), lambda i, _j: gold if hq and i == 0 else red, (0.12, 0.205, 0.068, 0.072))
    sc._crew_skirt(ctx, ((0.198, 0.192, 0.192, 0.92, False), (0.232, 0.212, 0.222, 0.72, True)), 36, 9 if hq else 6, blue, red)
    sc._crew_belt(ctx, 0.206, 0.206, 0.206, 0.855, 0.945, gold)
    if hq:
        _rook_solid(mb, [(bone, [Vector((x + a * half, -y - b * 0.012, z)) * s for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]) for bone, x, y, z, half in (("hips", 0.1, 0.18, 0.9, 0.028), ("thigh.L", 0.11, 0.2, 0.74, 0.04), ("thigh.L", 0.12, 0.196, 0.63, 0.05))], gold)

    # ---- her hair, drawn down from under the hat into the plaits, open round her right ear.
    hem = ((-176, -0.17), (-142, -0.165), (-112, -0.1), (-104, 0.05), (-84, 0.065), (-68, 0.0), (-58, 0.07), (-36, 0.135), (0, 0.15), (36, 0.135), (56, 0.07), (66, -0.03), (84, -0.12), (112, -0.15), (146, -0.165)) if hq else ((180, -0.165), (-150, -0.16), (-120, -0.12), (-103, 0.0), (-68, 0.0), (-42, 0.13), (42, 0.13), (62, 0.02), (90, -0.12), (120, -0.15), (150, -0.16))
    _mirren_under(ctx, hem, "wood_red" if hq else "hair_red")
    sc._mirren_face(ctx, soot=False)
    with mb.bound_to("head"):
        sc._cr_ear(ctx, -1)
        combed = [(1, ((172, 0.1), (156, 0.0), (126, -0.09), (100, -0.13)), 0), (1, ((132, 0.1), (122, 0.02), (108, -0.06), (96, -0.13)), 1), (1, ((66, 0.11), (76, 0.03), (86, -0.06), (94, -0.13)), 0), (-1, ((168, 0.1), (154, 0.0), (128, -0.09), (102, -0.13)), 1)]
        for sign, run, streak in combed if hq else ():
            sc._vane_lock(ctx, [sc._groom_side(ctx, sign * az, z, 0.03, half) for (az, z), half in zip(run, (0.05, 0.068, 0.058, 0.034))], 5, 0.026, streak, sign, 1.2, _MIRREN_TONES)
        loose = [
            # A curl on her forehead, one hanging at each temple, and one behind on her left.
            ([(0.03, -0.165, 0.15, 0.012), (0.056, -0.196, 0.13, 0.019), (0.046, -0.206, 0.102, 0.018), (0.02, -0.208, 0.108, 0.006)], 1, 1, hq),
            ([(0.15, -0.125, 0.12, 0.016), (0.19, -0.115, 0.04, 0.026), (0.176, -0.13, -0.045, 0.026), (0.2, -0.122, -0.11, 0.02), (0.222, -0.12, -0.085, 0.006)], 1, 1, True),
            ([(-0.15, -0.125, 0.12, 0.014), (-0.182, -0.118, 0.045, 0.022), (-0.17, -0.128, -0.03, 0.022), (-0.19, -0.12, -0.09, 0.017), (-0.21, -0.116, -0.068, 0.006)], 0, -1, True),
        ]
        for run, streak, lit, shown in loose:
            if shown:
                sc._vane_lock(ctx, run, 6 if hq else 4, 0.016, streak, lit, 1.2, _MIRREN_TONES)
    _parade_shako(ctx, blue, gold)
    for sign in (1, -1):
        run = [(sign * 0.186, -0.012, -0.095), (sign * 0.212, -0.085, -0.19), (sign * 0.176, -0.196, -0.3), (sign * 0.148, -0.218, -0.41), (sign * 0.142, -0.205, -0.5)]
        sc._groom_braid(ctx, run, 5 if hq else 4, 0.05 if hq else 0.044, _MIRREN_TONES, bone=lambda u: "head" if u < 0.3 else "chest")
        end = _at(ctx, *run[-1])
        with mb.bound_to("chest"):
            mb.tube(end + Vector((0, 0, 0.02)) * s, end - Vector((0, 0, 0.012)) * s, 0.036 * s, sides=6 if hq else 4, color=gold)
            mb.path([end + Vector((0, y, -z)) * s for y, z in ((0, 0.01), (-0.004, 0.045), (0.004, 0.088))], [0.026 * s, 0.036 * s, 0.01 * s], 5 if hq else 3, "hair_red")


def _flame_lock(ctx, az, z, long, lean, sweep, wide, sway, streak):
    """A thick lock of hair that licks upwards like a flame from the scalp at (az, z): lean is how far it leans out, sweep how
    far it's blown back and sway which way it bends, all as parts of its length. Its tip is soft and hooked."""
    hq = ctx.hq
    a, r = math.radians(az), 0.2 * math.sqrt(max(0.0, 1 - (z / 0.22) ** 2))
    out = Vector((math.sin(a), -math.cos(a), 0.0))
    side, root = Vector((-out.y, out.x, 0.0)), out * r * 0.96 + Vector((0, 0, z))
    n, points, widths = 5 if hq else 4, [], []
    for t, half, bend in ((0.0, 0.75, 0.0), (0.3, 1.25, 0.15), (0.6, 1.12, 0.0), (0.86, 0.72, -0.2), (1.0, 0.24, -0.06)) if hq else ((0.0, 0.85, 0.0), (0.4, 1.35, 0.14), (0.78, 1.0, -0.12), (1.0, 0.34, -0.02)):
        p = root + out * (0.03 * math.sin(math.pi * t) + lean * long * t ** 1.2) + Vector((0, sweep * long * t ** 1.5, long * t * (1 - 0.12 * t))) + side * sway * bend * long * 1.6
        points.append(_at(ctx, *p))
        widths.append(half * wide * (1.0 if hq else 1.35) * ctx.s)
    rings = []
    for i, p in enumerate(points):
        along = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized()
        up = (out - along * out.dot(along)).normalized()
        across, up = along.cross(up) * widths[i], up * widths[i] * 0.62
        rings.append([p + across, p + across * 0.45 + up * 0.95, p - across * 0.55 + up * 0.85, p - across, p - up * 0.7] if hq else [p + across, p + up, p - across, p - up * 0.7])
    main, light, shade = _MIRREN_TONES
    tones = [main, light if streak else main, shade, shade, shade] if hq else [main, light if streak else main, shade, shade]
    with ctx.mb.bound_to("head"):
        ctx.mb.loft(rings, lambda _i, j: tones[j], smooth=hq)


def _mirren_flames(ctx):
    """Mirren's hair swept up and back in tall, flame-like locks, over a solid layer that covers her scalp and nape, with
    a few loose curls at her forehead, ears and nape."""
    sc = _sc()
    hq = ctx.hq
    hem = [(-140, -0.145), (-106, 0.04), (-84, 0.06), (-68, 0.0), (-56, 0.08), (-28, 0.147), (28, 0.147), (56, 0.08), (68, -0.04), (92, -0.1), (136, -0.15), (180, -0.16)] if hq else [(-140, -0.14), (-106, 0.0), (-66, 0.03), (-38, 0.135), (38, 0.135), (64, 0.0), (86, -0.09), (130, -0.14), (180, -0.15)]
    sc._groom_scalp(ctx, hem, lambda _az, u: 0.014 + 0.03 * math.sin(min(1.0, u * 1.6) * math.pi / 2), "wood_red" if hq else "hair_red")
    # (azimuth, z, length, lean, sweep, half-width, sway, streak, in LQ too), from the nape up to the crown.
    locks = [
        (112, -0.08, 0.17, 0.5, 0.35, 0.042, 1, 0, False), (-116, -0.08, 0.16, 0.52, 0.35, 0.042, -1, 1, False), (152, -0.1, 0.19, 0.42, 0.2, 0.06, -1, 1, False), (-156, -0.1, 0.18, 0.42, 0.2, 0.06, 1, 0, False),
        (98, 0.02, 0.21, 0.62, 0.45, 0.046, -1, 1, True), (-102, 0.03, 0.23, 0.66, 0.45, 0.048, 1, 0, True), (130, 0.0, 0.24, 0.5, 0.3, 0.054, 1, 0, False), (-132, 0.0, 0.23, 0.52, 0.3, 0.054, -1, 1, False), (164, -0.01, 0.25, 0.42, 0.15, 0.056, -1, 1, True), (-166, -0.01, 0.23, 0.42, 0.15, 0.056, 1, 0, True),
        (84, 0.12, 0.25, 0.5, 0.45, 0.05, 1, 0, True), (-86, 0.12, 0.27, 0.56, 0.45, 0.05, -1, 1, True), (138, 0.11, 0.27, 0.4, 0.3, 0.066, -1, 1, False), (-140, 0.11, 0.26, 0.4, 0.3, 0.066, 1, 0, False), (180, 0.1, 0.28, 0.34, 0.1, 0.062, 1, 0, True),
        (0, 0.178, 0.25, -0.05, 0.4, 0.052, 1, 1, True), (30, 0.176, 0.27, 0.12, 0.45, 0.05, -1, 0, False), (-30, 0.176, 0.24, 0.14, 0.45, 0.05, 1, 0, False), (58, 0.165, 0.26, 0.32, 0.45, 0.05, 1, 1, True), (-58, 0.165, 0.28, 0.36, 0.45, 0.05, -1, 1, True),
        (180, 0.19, 0.27, 0.15, 0.15, 0.07, -1, 1, False),
    ]
    for *lock, low_too in locks:
        if hq or low_too:
            _flame_lock(ctx, *lock)
    loose = [
        # Between the lenses; in front of each ear; and two at the nape.
        ([(0.0, -0.165, 0.175, 0.014), (0.034, -0.202, 0.142, 0.022), (0.034, -0.21, 0.106, 0.022), (0.0, -0.21, 0.09, 0.017), (-0.012, -0.21, 0.112, 0.006)], 1, 1, True),
        ([(0.158, -0.11, 0.1, 0.016), (0.194, -0.106, 0.03, 0.028), (0.18, -0.124, -0.05, 0.027), (0.204, -0.112, -0.12, 0.02), (0.226, -0.104, -0.096, 0.006)], 0, 1, True),
        ([(-0.158, -0.11, 0.1, 0.014), (-0.188, -0.108, 0.035, 0.022), (-0.174, -0.122, -0.035, 0.022), (-0.194, -0.112, -0.1, 0.017), (-0.214, -0.104, -0.078, 0.006)], 1, -1, True),
        ([(0.11, 0.15, -0.1, 0.024), (0.128, 0.176, -0.145, 0.032), (0.112, 0.17, -0.19, 0.026), (0.134, 0.176, -0.21, 0.008)], 0, 1, False),
        ([(-0.1, 0.158, -0.1, 0.024), (-0.116, 0.182, -0.145, 0.032), (-0.1, 0.176, -0.19, 0.026), (-0.122, 0.182, -0.21, 0.008)], 1, -1, False),
    ]
    with ctx.mb.bound_to("head"):
        for run, streak, lit, low_too in loose:
            if hq or low_too:
                sc._vane_lock(ctx, run, len(run) if hq else 4, 0.016, streak, lit, 1.2, _MIRREN_TONES)
        sc._cr_ear(ctx, -1)


def _firework_tubes(ctx, sign):
    """The brass launching tubes standing up behind one shoulder: a tall one with a collar and a short one with a valve wheel,
    leaning out clear of her head."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    def stand(foot, tip):
        foot, tip = (Vector((sign * p[0], p[1], p[2])) * s for p in (foot, tip))
        return Matrix.Translation(foot) @ (tip - foot).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4), (tip - foot).length / s
    with mb.bound_to("chest"):
        place, long = stand((0.17, 0.215, 1.14), (0.315, 0.225, 1.475))
        with mb.xf(place):
            tall = ((0.045, long * 0.2), (0.045, long * 0.6), (0.058, long * 0.61), (0.056, long * 0.73), (0.042, long * 0.74), (0.041, long * 0.91), (0.052, long * 0.92), (0.05, long)) if hq else ((0.052, 0.0), (0.05, long * 0.86), (0.062, long * 0.87), (0.06, long))
            mb.lathe(tall, 6 if hq else 5, lambda i, _j: "gold_dark" if i in ((1, 4) if hq else (1,)) else "brass", smooth=False)
            if hq:
                mb.lathe([(0.036, long - 0.01), (0.034, long + 0.003)], 6, "eye_dark", smooth=False)
        place, long = stand((0.245, 0.2, 1.14), (0.405, 0.2, 1.375))
        with mb.xf(place):
            short = ((0.034, long * 0.2), (0.034, long * 0.72), (0.044, long * 0.74), (0.043, long * 0.9), (0.014, long * 0.93), (0.012, long * 1.1)) if hq else ((0.042, 0.0), (0.04, long))
            mb.lathe(short, 5 if hq else 4, "brass", smooth=False)
            if hq:
                mb.lathe([(0.03, long * 1.1), (0.048, long * 1.1 + 0.007), (0.03, long * 1.1 + 0.014)], 6, "gold_dark", smooth=False)


def mirren_pyro(ctx):
    """Mirren the wild fireworks maker, from her portrait: her own grinning, freckled, sooty face, copper hair blown up and
    back like flames behind brass goggles, and a dark, high-necked tunic with soft folds under riveted copper pauldrons,
    with brass firework tubes standing up behind each shoulder from a tank on her back."""
    sc = _sc()
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    cloth, fold = ctx.hero.top, "faction_c"
    mb.plain = {cloth, fold, "leather", "leather_dark", "hair_red", "wood_red", "rock", "cloth_black"}
    _mirren_flames(ctx)
    sc._mirren_face(ctx)
    sc._crew_goggles(ctx, (0.073, -0.168, 0.176), (0.2, -1, 0.3), 0.054, ("iron_light", "glass") if hq else "iron_light", "leather_dark", ((36, 0.155, 0.04), (56, 0.13, 0.046), (74, 0.108, 0.046), (92, 0.09, 0.04), (180, 0.05, 0.03)) if hq else ((36, 0.155, 0.045), (74, 0.105, 0.06), (180, 0.05, 0.0)))

    # ---- the tunic: a tall collar open at the throat, and soft folds hanging across the chest from it.
    on = _mirren_tunic(ctx, cloth)
    columns, m = [], 11 if hq else 7
    for k in range(m):
        az = math.radians(20 + 320 * k / (m - 1))
        front = max(0.0, math.cos(az)) ** 2
        columns.append(("chest", [Vector((r * math.sin(az), 0.006 - r * math.cos(az), z)) * s for r, z in ((0.152, 1.305 - 0.02 * front), (0.176, 1.405 - 0.035 * front), (0.156, 1.408 - 0.035 * front), (0.126, 1.31))]))
    _rook_solid(mb, columns, lambda _i, j: fold if j in (2, 3) else cloth)
    _laid(ctx, "chest", on, ((1.27, -3, 3), (1.33, -13, 13), (1.375, -30, 30)) if hq else ((1.27, -4, 4), (1.37, -26, 26)), 3, ctx.hero.skin, 0.009 if hq else 0.016)
    with mb.bound_to("chest"):
        for dip, wide, high in ((1.225, 32, 1.31), (1.15, 30, 1.24)) if hq else ((1.21, 44, 1.31),):
            run = [on(wide * u, dip + (high - dip) * u * u, 0.007)[0] for u in ((-1, -0.6, -0.2, 0.2, 0.6, 1) if hq else (-1, 0, 1))]
            mb.path(run, [(0.004 if abs(k - (len(run) - 1) / 2) > (len(run) - 1) / 2 - 0.1 else 0.021 if hq else 0.026) * s for k in range(len(run))], 3, cloth)
    for sign in (1, -1):
        _laid(ctx, lambda z: "chest" if z > 1.09 else "spine", on, [(z, sign * a, sign * b) for z, a, b in ((0.93, 38, 53), (1.08, 34, 47), (1.1, 34, 47), (1.265, 29, 40), (1.34, 40, 58))], 2, "leather", 0.012 if hq else 0.018)

    # ---- riveted copper shoulder plates, the back tank and its tubes.
    for side in ("L", "R"):
        sc._plate_pauldron(ctx, side, (0.25 * w + 0.022, 0.0, 1.285), 24, 0.8, ("chest", f"upper_arm.{side}"), "rust", "rust_dark", [], rivets=((62, -60), (62, 0), (62, 60)), rivet="brass")
    for sign in (1, -1):
        _firework_tubes(ctx, sign)
    with mb.bound_to("chest"):
        mb.tube((-0.185 * s, 0.215 * s, 1.16 * s), (0.185 * s, 0.215 * s, 1.16 * s), 0.078 * s, sides=8 if hq else 5, color="rust")
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", ((0.066, 0.08), (0.06, 0.2)), "leather_dark", (0.09, 0.2, 0.066, 0.062))


# ---- 13. Odessa ---------------------------------------------------------------------------------

def odessa_machinist(ctx):
    """Odessa the chief machinist, from her portrait: a crimson headband knotted on top in front of her grey bun, brass
    goggles on it, a dark brown work shirt with rolled sleeves under slate overalls, and a copper boiler on her back
    whose white pressure gauge stands up over her left shoulder."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    red = "wood_red"
    sc._odessa_face(ctx)
    sc._odessa_hair(ctx)

    # ---- the headband: along her hairline, round under the bun, tied on top at the front.
    half = ((0, 0.146), (24, 0.142), (46, 0.124), (68, 0.104), (92, 0.09), (120, 0.066), (150, 0.05)) if hq else ((0, 0.146), (40, 0.13), (80, 0.096), (122, 0.064), (154, 0.05))
    lift = 0.034 if hq else 0.046
    with mb.bound_to("head"):
        points = [sc._cr_skull(ctx, -az, z, lift) for az, z in half[::-1]] + [sc._cr_skull(ctx, az, z, lift) for az, z in half[1:]] + [sc._cr_skull(ctx, 180, 0.046, lift)]
        points = [points[-1]] + points
        sc._cr_band(ctx, points, [0.044 if p.y < ctx.centre.y - 0.12 * s else 0.035 for p in points], 0.008 if hq else 0.01, red, flat=True)
        mb.sphere(_at(ctx, 0, -0.148, 0.236), (0.036 * s, 0.032 * s, 0.032 * s), 6 if hq else 5, 3, red, smooth=False)
        back = _at(ctx, 0, 0.7, 0.2)
        for run in ([(0.0, -0.145, 0.236, 0.014), (0.06, -0.158, 0.268, 0.036), (0.125, -0.15, 0.315, 0.036), (0.185, -0.13, 0.372, 0.004)], [(0.0, -0.145, 0.236, 0.014), (-0.065, -0.158, 0.262, 0.036), (-0.135, -0.15, 0.288, 0.036), (-0.205, -0.125, 0.306, 0.004)]):
            sc._cr_strand(ctx, run, 6 if hq else 4, 0.02, red, back)
    strap = [sc._cr_skull(ctx, az, z, lift + 0.015) for az, z in (((38, 0.142), (56, 0.122), (74, 0.106)) if hq else ((36, 0.142), (70, 0.106)))]
    _brow_goggles(ctx, 0.078, -0.194, 0.168, "steel", strap, 0.017)

    on, _low = sc._odessa_shirt_and_bib(ctx)
    sc._odessa_sleeves(ctx)

    # ---- the boiler on her back.
    up = 0.0 if hq else 0.012
    with mb.bound_to("chest"):
        tank = Vector((0.135, 0.362, 0.985))
        m = 12 if hq else 7
        with mb.xf(Matrix.Translation(tank * s) @ Matrix.Scale(s, 4)):
            mb.lathe([(0.11, 0.0), (0.152, 0.025), (0.152, 0.37), (0.138, 0.425), (0.098, 0.468), (0.04, 0.488)] if hq else [(0.12, 0.0), (0.152, 0.03), (0.152, 0.38), (0.1, 0.468)], m, "rust", smooth=False)
            for z in (0.085, 0.325):
                r = 0.163 if hq else 0.168
                mb.lathe([(r, z), (r, z + 0.042)], m, "iron_light", smooth=False)
            if hq:
                mb.lathe([(0.048, 0.47), (0.04, 0.505)], 6, "brass", smooth=False)
        for z in (1.06, 1.24) if hq else (1.15,):  # Brackets holding it to the harness.
            mb.box((0.07 * s, 0.232 * s, z * s), (0.2 * s, 0.06 * s, 0.045 * s), "leather_dark")
        # A bent steam pipe down one side, and the gauge on its stem on the other.
        pipe = [(0.05, 0.36, 1.43), (-0.01, 0.36, 1.48), (-0.065, 0.36, 1.44), (-0.07, 0.36, 1.32), (-0.07, 0.36, 1.12), (0.0, 0.36, 1.07)]
        if hq:
            mb.path([Vector(p) * s for p in pipe], [0.022 * s] * 6, 4, "brass")
        eye = Vector((0.43, 0.3, 1.56))
        stem = [(0.2, 0.36, 1.4), (0.31, 0.35, 1.425), (0.41, 0.33, 1.45), (0.432, 0.314, 1.51)] if hq else [(0.2, 0.36, 1.4), (0.42, 0.32, 1.445), (0.432, 0.312, 1.52)]
        mb.path([Vector(p) * s for p in stem], [0.025 * s] * len(stem), 6 if hq else 4, "brass")
        with mb.xf(sc._scrap_facing(ctx, eye * s, Vector((0.12, -1, 0.06)))):
            m = 12 if hq else 6
            mb.lathe([(0.06, -0.03), (0.084, -0.02), (0.087, 0.014), (0.072, 0.024)] if hq else [(0.076, -0.03), (0.09, 0.016)], m, "brass", smooth=False)
            mb.lathe([(0.073, 0.004), (0.069, 0.03 if hq else 0.028)], m, "enamel", smooth=False)
            face = 0.031
            mb.tube((-0.018, -0.022, face), (0.034, 0.042, face), 0.008 if hq else 0.012, 0.003, sides=4, color="eye_dark")
            if hq:
                for k in range(5):
                    a = math.radians(-30 + 60 * k)
                    mb.box((0.056 * math.cos(a), 0.056 * math.sin(a), face - 0.001), (0.009, 0.009, 0.005), "eye_dark")

    # ---- a plain work belt, and overalls into boots.
    sc._crew_belt(ctx, 0.29, 0.238, 0.224, 0.868, 0.936, "leather_dark")
    with mb.bound_to("hips"):
        if hq:
            sc._cr_buckle(ctx, Vector((0, -0.244, 0.902)) * s, 0, 0.098, 0.08, "brass", "leather_dark")
        else:
            mb.box((0, -0.262 * s, 0.902 * s), (0.09 * s, 0.03 * s, 0.07 * s), "brass")
    sc._boot_cuffs(ctx, "leather", flare=1.2)


def _rebind(mb, first, rule):
    """Moves vertices made since index first to the bone rule(point) names, so one piece of cloth or hair can span a
    joint and stretch there. None leaves a vertex alone."""
    for i in range(first, len(mb.verts)):
        bone = rule(mb.verts[i])
        if bone:
            mb.vert_bones[i] = bone


def _loop(rx, front, back, zf, zs, zb, n, tilt=0.0, turn=0.5):
    """A ring round the body with its own front, side and back depth and height. tilt lifts his left and lowers his right."""
    ring = []
    for k in range(n):
        a = 2 * math.pi * (k + turn) / n
        c = math.cos(a)
        ring.append(Vector((rx * math.sin(a), -(front if c > 0 else back) * c, (zf if c > 0 else zb) * c * c + zs * (1 - c * c) + tilt * math.sin(a))))
    return ring


# ---- 13b. Odessa the matron ------------------------------------------------------------------------

def _matron_veil(ctx):
    """Her white coif, close round the face from forehead to chin, a wrap folded round the neck, and the veil over
    both, falling behind her shoulders. The lower halves follow the chest, so nothing opens when her head moves."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    white, fold = "hair_white", "cloud_shade"
    n = 16 if hq else 10

    def edge(k, grow, lift):
        a = 2 * math.pi * k / n
        x, z = 0.158 * grow * math.sin(a), -0.015 + 0.15 * grow * math.cos(a)
        y = -0.2 * math.sqrt(max(0.0, 1 - (x / 0.2) ** 2 - (z / 0.22) ** 2))
        return _at(ctx, *(Vector((x, y, z)) + Vector((x / 0.04, y / 0.04, z / 0.0484)).normalized() * lift))
    loops = [[edge(k, *g) for k in range(n)] for g in (((1.0, -0.004), (1.0, 0.02), (1.1, 0.031), (1.22, 0.02)) if hq else ((1.0, -0.004), (1.03, 0.03), (1.22, 0.026)))]
    loops.append([_at(ctx, 0.224 * math.sin(2 * math.pi * k / n), 0.06, 0.236 * math.cos(2 * math.pi * k / n)) for k in range(n)])
    last = len(loops) - 2
    _rook_solid(mb, [("head", ring) for ring in loops], lambda i, _j: fold if i in (0, last) else white)

    wrap = [("chest", 0.212, 0.222, 0.2, 1.325, 1.365, 1.355, 0.0), ("chest", 0.228, 0.236, 0.21, 1.358, 1.405, 1.4, 0.012), ("chest", 0.2, 0.203, 0.19, 1.374, 1.422, 1.41, 0.012), ("head", 0.215, 0.212, 0.2, 1.386, 1.44, 1.43, -0.01), ("head", 0.185, 0.17, 0.18, 1.41, 1.468, 1.44, -0.008)]
    if not hq:
        wrap = [wrap[0], wrap[1], wrap[4]]
    _rook_solid(mb, [(bone, [p * s for p in _loop(*row, 14 if hq else 8, tilt)]) for bone, *row, tilt in wrap], lambda i, _j: fold if hq and i == 1 else white)

    # ---- the veil: closed over the crown, open round the face, then a loose fall down the back.
    m, wall = (15, 0.02) if hq else (8, 0.024)
    crown = [(0.005, 0.005, 0.005, 1.818, 0), (0.13, 0.125, 0.135, 1.794, 0), (0.18, 0.172, 0.186, 1.754, 0), (0.202, 0.189, 0.207, 1.726, 26), (0.222, 0.202, 0.226, 1.688, 43), (0.243, 0.215, 0.247, 1.62, 57), (0.254, 0.222, 0.262, 1.53, 67), (0.258, 0.222, 0.27, 1.452, 74)]
    fall = [(0.228, 0.276, 1.4), (0.25, 0.31, 1.3), (0.262, 0.32, 1.2), (0.25, 0.302, 1.075)]
    if not hq:
        crown = [(a + 0.012, b + 0.012, c + 0.012, z, k) for a, b, c, z, k in (crown[0], crown[2], (0.222, 0.2, 0.226, 1.695, 42), crown[6], crown[7])]
        fall = [(a, b + 0.022, z) for a, b, z in (fall[0], fall[2], fall[3])]
    rings = []
    for i, (rx, front, back, z, a0) in enumerate(crown):
        def arc(cut):
            out = []
            for k in range(m):
                a = math.radians(a0 + (360 - 2 * a0) * k / (m - 1))
                ripple = 0.007 * (k % 3 == 1) * (i > 5) * hq
                c = math.cos(a)
                out.append(Vector((max(0.002, rx - cut - ripple) * math.sin(a), -max(0.002, (front if c > 0 else back) - cut - ripple) * c, z - cut * (i == 0))) * s)
            return out
        rings.append(("head", arc(0.0) + arc(wall)[::-1]))
    for i, (half, back, z) in enumerate(fall):
        def arc(cut):
            return [Vector((half * t, back - cut - 0.05 * t * t - (0.017 if hq else 0.0) * (k % 3 == 1) * (i > 0), z - 0.03 * (1 - abs(t)) * (i == len(fall) - 1))) * s for k, t in ((k, 1 - 2 * k / (m - 1)) for k in range(m))]
        rings.append(("chest", arc(0.0) + arc(wall)[::-1]))
    dome = 5 if hq else 2

    def paint(i, j):
        if j >= m - 1:  # The lining and the edges.
            return fold if j < 2 * m - 1 else white
        return fold if i > dome and j % 6 == 4 else white
    _rook_solid(mb, rings, paint)


def _matron_lantern(ctx, top):
    """A pierced silver lantern with a pale-blue light, hung by its ring from top (unscaled)."""
    sc = _sc()
    mb, hq = ctx.mb, ctx.hq
    m = 6 if hq else 5
    with mb.xf(Matrix.Scale(ctx.s, 4) @ Matrix.Translation(top + Vector((0, 0, -0.335)))):
        mb.lathe([(0.05, 0.0), (0.078, 0.012), (0.078, 0.036), (0.06, 0.046)] if hq else [(0.066, 0.0), (0.078, 0.042)], m, "silver", smooth=False)
        mb.lathe([(0.055, 0.04), (0.061, 0.11), (0.055, 0.19)] if hq else [(0.062, 0.036), (0.06, 0.19)], m, "wind", smooth=False)
        mb.lathe([(0.06, 0.182), (0.08, 0.192), (0.076, 0.21), (0.05, 0.245), (0.028, 0.268), (0.012, 0.292)] if hq else [(0.082, 0.185), (0.07, 0.215), (0.014, 0.285)], m, "silver", smooth=False)
        if hq:
            for k in range(m):
                a = 2 * math.pi * k / m
                x, y = 0.064 * math.cos(a), 0.064 * math.sin(a)
                mb.tube((x, y, 0.036), (x, y, 0.194), 0.0095, sides=4, color="silver")
    ring = Matrix.Translation((top + Vector((0, 0, -0.026))) * ctx.s) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(ctx.s, 4)
    sc._syndicate_hoop(ctx, ring, 0.026, 0.0075 if hq else 0.01, "silver", 8 if hq else 5)


def odessa_matron(ctx):
    """Odessa the sanctuary matron, from her portrait: a full white veil and folded neck-wrap framing her face, a thick
    teal cowl over a teal healer's robe, a plain square-necked white apron, and a silver lantern glowing at her hip."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    teal, white, dark = ctx.hero.top, "hair_white", "faction_c"
    mb.plain = {teal, white}  # The only teal swatch is grained like stone, which looks patchy on cloth.
    up = 0.0 if hq else 0.012
    sc._odessa_face(ctx, ears=False)
    _matron_veil(ctx)

    # ---- the robe's body, and the cowl folded round her shoulders.
    rows = [(0.3, 0.222, 0.21, *[1.045] * 3), (0.325, 0.238, 0.216, *[1.15] * 3), (0.358, 0.226, 0.216, *[1.265] * 3), (0.272, 0.172, 0.18, *[1.35] * 3)]
    if not hq:
        del rows[1]
    on = _rook_shell(ctx, "chest", rows, lambda _i, _az: teal)
    waist = [(0.274, 0.21, 0.2, *[0.9] * 3), (0.284, 0.216, 0.204, *[1.0] * 3), (0.306, 0.225, 0.211, *[1.09] * 3)]
    low = _rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: teal, "chest")
    sc._crew_shoulders(ctx, 0.093, teal)
    cowl = [(0.34, 0.235, 0.222, 1.232, 1.3, 1.215), (0.39, 0.285, 0.262, 1.236, 1.33, 1.225), (0.376, 0.298, 0.268, 1.284, 1.392, 1.285), (0.315, 0.262, 0.238, 1.296, 1.405, 1.31), (0.318, 0.284, 0.252, 1.324, 1.43, 1.345), (0.25, 0.25, 0.228, 1.356, 1.425, 1.375), (0.2, 0.2, 0.19, 1.34, 1.39, 1.37)]
    _rook_shell(ctx, "chest", cowl if hq else [cowl[0], cowl[1], cowl[2], cowl[5]], lambda _i, _az: teal)
    if hq:
        with mb.bound_to("chest"):  # Two loose rolls lying across it, one falling each way.
            for rx, front, back, zf, zs, zb, tilt, r in ((0.356, 0.29, 0.258, 1.268, 1.374, 1.265, 0.022, 0.027), (0.29, 0.272, 0.242, 1.334, 1.432, 1.352, -0.02, 0.025)):
                loop = _loop(rx, front, back, zf, zs, zb, 14, tilt, 7.0)
                mb.path([p * s for p in loop + loop[:1]], [r * s * (1.0 if k % 2 else 0.74) for k in range(15)], 4, teal)

    # ---- the skirt of the robe, one closed piece to mid-shin that stretches with her stride.
    n = 16 if hq else 8
    pleat = (0.0, 0.0, 0.008, -0.012, 0.014, -0.012, 0.014, -0.012) if hq else (0.0,) * 4
    skirt = [(0.276, 0.215, 0.205, 0.93), (0.3, 0.242, 0.23, 0.8), (0.328, 0.275, 0.28, 0.56), (0.362, 0.308, 0.33, 0.28)]
    inside = [(0.336, 0.282, 0.304, 0.275), (0.31, 0.25, 0.26, 0.42)]
    if not hq:
        skirt, inside = [(a + 0.02, b + 0.02, c + 0.02, z) for a, b, c, z in (skirt[0], skirt[1], skirt[3])], inside[:1]

    def ring(rx, front, back, z, deep=0.0):
        out = []
        for k, p in enumerate(_loop(rx, front, back, z, z, z, n)):
            out.append(p * s + Vector((p.x, p.y, 0)).normalized() * pleat[min(k, n - 1 - k)] * deep * s)
        return out
    first = len(mb.verts)
    count = len(skirt)
    _rook_solid(mb, [("hips", ring(*row, min(1.0, i * 0.5))) for i, row in enumerate(skirt)] + [("hips", ring(*row, 1.0)) for row in inside], lambda i, _j: teal if i < count else dark)

    def stride(p):
        if p.z > 0.7 * s or p.y > 0 and abs(p.x) < 0.2 * s:
            return None
        return "thigh.L" if p.x > 0 else "thigh.R"
    _rebind(mb, first, stride)

    # ---- the apron: a square bib on two straps, then a panel to the knee lying on the robe.
    bib = [("chest", on, 1.182, 33), ("chest", on, 1.095, 35), ("spine", low, 1.02, 39), ("spine", low, 0.92, 44)]
    if not hq:
        del bib[2]
    rings = []
    for bone, face, z, az in bib:
        across = [-az, -az / 2, 0, az / 2, az] if hq else [-az, -22.5, 22.5, az]
        rings.append((bone, [face(a, z, up + (0.024 if 1 < z < 1.1 else 0.016))[0] for a in across] + [face(a, z, -0.008)[0] for a in (az, -az)]))
    _rook_solid(mb, rings, white)
    for sign in (1, -1):
        _rook_strip(ctx, [("chest", on(sign * az, z, up + 0.004)) for az, z in ((27, 1.16), (28, 1.22), (30, 1.275))], 0.03, 0.015, white, "cloud_shade", 0.005)
    if hq:  # A stitched hem along the square neckline.
        _rook_strip(ctx, [("chest", on(az, 1.17, 0.016)) for az in (-32, -16, 0, 16, 32)], 0.009, 0.008, "cloud_shade", "cloud_shade", 0.003)
    across = (-43, -33.75, -11.25, 11.25, 33.75, 43) if hq else (-43, -22.5, 22.5, 43)
    knee = [(a + (b - a) * 0.5) for a, b in zip(skirt[-2], skirt[-1])] if hq else [(a + (b - a) * 0.72) for a, b in zip(skirt[-2], skirt[-1])]
    rings = []
    for rx, front, _back, z in [*skirt[:-1], knee]:
        def arc(lift, turns):
            return [Vector(((rx + lift) * math.sin(math.radians(a)), -(front + lift) * math.cos(math.radians(a)), z)) * s for a in turns]
        rings.append(("hips", arc(0.02, across) + arc(-0.006, across[::-1])))
    first = len(mb.verts)
    _rook_solid(mb, rings, lambda _i, j: "cloud_shade" if hq and j in (0, 4) else white)
    _rebind(mb, first, stride)

    # ---- belt, sleeves and boots, and the lantern. It swings with her left leg, so the robe never swallows it.
    sc._crew_belt(ctx, 0.302, 0.256 if hq else 0.282, 0.24, 0.868, 0.93, "leather")
    with mb.bound_to("hips"):
        if hq:
            sc._cr_buckle(ctx, Vector((0, -0.264, 0.899)) * s, 0, 0.09, 0.076, "silver", "leather")
        else:
            mb.box((0, -0.288 * s, 0.899 * s), (0.085 * s, 0.03 * s, 0.066 * s), "silver")
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.076, 0.05), (0.09, 0.12), (0.112, 0.198), (0.104, 0.206), (0.07, 0.19)], lambda i, _j: teal if i < 3 else dark, (0.075, 0.195, 0.104, 0.118))
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.066, 0.18), (0.074, 0.186), (0.071, 0.228), (0.05, 0.234)], white, (0.19, 0.225, 0.082, 0.08))
    top = Vector((0.322, -0.225, 0.868))
    first = len(mb.verts)
    with mb.bound_to("hips"):
        mb.path([Vector(p) * s for p in ((0.232, -0.19, 0.9), (0.285, -0.232, 0.892), (0.322, -0.227, 0.855))], [0.013 * s] * 3, 4, "leather_dark")
    _rebind(mb, first, lambda p: "thigh.L" if p.x > 0.3 * s else None)
    with mb.bound_to("thigh.L"):
        _matron_lantern(ctx, top)


# ---- 14. Tobin ----------------------------------------------------------------------------------

def _star(ctx, spot, r, color="gold", short=True, bone="chest"):
    """A raised compass star flat on the cloth at spot, a (point, normal) pair: four long points, and four short ones in
    HQ unless short is off."""
    spikes = (1.0, 0.27, 0.6, 0.27) * 4 if ctx.hq and short else (1.0, 0.34) * 4
    n = len(spikes)
    with ctx.mb.bound_to(bone), ctx.mb.xf(_sc()._scrap_facing(ctx, *spot)):
        ctx.mb.loft([[(q * r * size * math.sin(2 * math.pi * k / n), q * r * size * math.cos(2 * math.pi * k / n), z) for k, q in enumerate(spikes)] for size, z in ((1.0, -0.004), (0.3, 0.016))][::-1], color)


def _tobin_ears(ctx):
    for sign in (1, -1) if ctx.hq else ():
        ctx.mb.sphere(_at(ctx, sign * 0.207, 0.008, -0.004), (0.022 * ctx.s, 0.036 * ctx.s, 0.054 * ctx.s), 6, 3, ctx.hero.skin)


def _beard_point(ctx, az, z, r):
    a = math.radians(az)
    return _at(ctx, r * math.sin(a), -r * math.cos(a), z)


def _tobin_trimmed_beard(ctx):
    """A full, trimmed beard from the sideburns along the jaw to just under the chin, clear of the smile."""
    sc = _sc()
    hq = ctx.hq
    edge = ((0, -0.15, -0.262), (18, -0.146, -0.258), (35, -0.11, -0.246), (55, -0.07, -0.216), (75, 0.0, -0.15), (95, 0.055, -0.06))

    def span(az):
        az = abs(az)
        i = next(i for i in range(len(edge) - 1) if az <= edge[i + 1][0])
        t = (az - edge[i][0]) / (edge[i + 1][0] - edge[i][0])
        return [a + (b - a) * t for a, b in zip(edge[i][1:], edge[i + 1][1:])]
    columns = []
    for az in (-95, -70, -45, -22, 0, 22, 45, 70, 95) if hq else (-92, -58, -24, 24, 58, 92):
        top, low = span(az)
        side = abs(az) / 95
        skull = 0.2 * math.sqrt(max(0.0, 1 - (top / 0.22) ** 2))
        pad = 0.0 if hq else 0.008
        columns.append([_beard_point(ctx, az, top, skull + 0.004 + pad), _beard_point(ctx, az, top + (low - top) * 0.3, 0.188 + 0.022 * side + pad), _beard_point(ctx, az, top + (low - top) * 0.72, 0.182 + 0.024 * side + pad), _beard_point(ctx, az, low, 0.13 + 0.06 * side + pad)])
    with ctx.mb.bound_to("head"):
        sc._cr_sheet(ctx, columns, "hair_gray" if hq else "cloud_shade", 0.03)
        for k, az in enumerate((-78, -58, -38, -19, 0, 19, 38, 58, 78) if hq else ()):
            top, low = span(az)
            side = abs(az) / 95
            points = [(az, top - 0.012, 0.2 * math.sqrt(1 - (top / 0.22) ** 2) + 0.01, 0.014), (az + 3, top + (low - top) * 0.38, 0.203 + 0.018 * side, 0.03), (az - 2, top + (low - top) * 0.76, 0.192 + 0.02 * side, 0.026), (az + 4, low - (0.012, 0.03, 0.018)[k % 3], 0.14 + 0.05 * side, 0.004)]
            run = [((_beard_point(ctx, a, z, r) - ctx.centre) / ctx.s, w) for a, z, r, w in points]
            sc._cr_strand(ctx, [(*p, w) for p, w in run], 4, 0.02, "hair_white" if k % 3 != 1 else "cloud_shade")


def _navigator_monocle(ctx):
    """A brass-rimmed monocle at his left eye: a ring of pale glass inside the rim and a glint across it, clear in the
    middle so the eye shows through, and a fine chain down to his lapel."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        with mb.xf(sc._scrap_facing(ctx, _at(ctx, 0.08, -0.206, 0.028), Vector((0.24, -1, 0.05)))):
            r0, r1 = (0.05, 0.062) if hq else (0.052, 0.07)
            mb.lathe([(r0, -0.01), (r1, -0.026), (r1, 0.008), (r0, 0.012), (r0, -0.01)], 11 if hq else 6, "brass", smooth=False, caps=(False, False))
            if hq:
                mb.lathe([(0.0435, -0.002), (0.052, -0.002), (0.052, 0.006), (0.0435, 0.004), (0.0435, -0.002)], 11, "cloud_shade", smooth=False, caps=(False, False))
                for x, w in ((-0.026, 0.006), (-0.014, 0.003)):
                    mb.tube((x - 0.012, 0.012, 0.004), (x + 0.014, 0.036, 0.004), w, sides=4, color="cloud", flat=0.5)
            else:
                mb.lathe([(0.055, -0.034), (0.055, -0.016)], 6, "cloud_shade", smooth=False)
    run = [("head", _at(ctx, 0.14, -0.196, 0.0)), ("head", _at(ctx, 0.163, -0.19, -0.055)), ("head", _at(ctx, 0.176, -0.2, -0.115)), ("chest", Vector((0.182, -0.226, 1.385)) * s), ("chest", Vector((0.17, -0.232, 1.33)) * s), ("chest", Vector((0.14, -0.216, 1.28)) * s)]
    if not hq:
        run = [run[0], run[2], run[5]]
    rings = []
    r = 0.0045 if hq else 0.007
    points = [(bone, p) for bone, p in run]
    if hq:  # Links: it swells and pinches between the bends.
        points = [q for (bone, a), (_b, b) in zip(run[:3] + run[4:], run[1:3] + run[4:]) for q in ((bone, a), (bone, a.lerp(b, 0.5)))] + [run[-1]]
    for k, (bone, p) in enumerate(points):
        t = (points[min(k + 1, len(points) - 1)][1] - points[max(k - 1, 0)][1]).normalized()
        side = t.cross(Vector((0, -1, 0))).normalized()
        out = side.cross(t).normalized()
        size = r * s * (1.35 if hq and k % 2 else 0.8 if hq else 1.0)
        rings.append((bone, [p + side * size, p + out * size, p - side * size]))
    _rook_solid(mb, rings, "gold")


def tobin_navigator(ctx):
    """Tobin the star-navigator, from his portrait: silver hair swept back, a trimmed beard under the handlebar
    moustache, a brass monocle on a chain, a midnight velvet coat with a tall gold-edged collar and gold stars, and a
    brass-capped chart tube slung on his back."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    coat, panel, trim = ctx.hero.sleeve, "cloth_blue", "gold"
    up = 0.0 if hq else 0.012

    # ---- head.
    sc._tobin_face(ctx)
    white, shade = "hair_white", "cloud_shade"
    with mb.bound_to("head"):
        _tobin_ears(ctx)
        mb.sphere(_at(ctx, 0, 0.03 if hq else 0.042, 0.05 if hq else 0.075), (0.21 * s, (0.2 if hq else 0.19) * s, 0.2 * s), 8 if hq else 6, 5 if hq else 3, white, smooth=False)
        locks = [
            ([(-0.055, -0.155, 0.135, 0.014), (-0.075, -0.188, 0.2, 0.04), (-0.03, -0.145, 0.278, 0.056), (0.06, -0.02, 0.3, 0.056), (0.12, 0.12, 0.225, 0.03)], white),
            ([(0.055, -0.155, 0.14, 0.014), (0.085, -0.17, 0.192, 0.04), (0.15, -0.105, 0.23, 0.046), (0.2, 0.02, 0.19, 0.042), (0.195, 0.13, 0.1, 0.014)], white),
            ([(-0.14, -0.12, 0.13, 0.014), (-0.186, -0.112, 0.168, 0.04), (-0.198, -0.02, 0.216, 0.048), (-0.14, 0.1, 0.232, 0.05), (-0.06, 0.2, 0.15, 0.03)], white),
            ([(0.185, -0.1, 0.12, 0.02), (0.224, -0.03, 0.1, 0.042), (0.23, 0.07, 0.06, 0.042), (0.195, 0.16, 0.0, 0.03), (0.16, 0.205, -0.06, 0.005)], white),
            ([(-0.185, -0.1, 0.12, 0.02), (-0.224, -0.03, 0.1, 0.042), (-0.23, 0.07, 0.06, 0.042), (-0.195, 0.16, 0.0, 0.03), (-0.16, 0.205, -0.06, 0.005)], white),
            ([(0.0, -0.16, 0.14, 0.014), (0.01, -0.184, 0.205, 0.04), (0.07, -0.13, 0.268, 0.05), (0.14, -0.01, 0.258, 0.048), (0.17, 0.12, 0.17, 0.02)], shade),
            ([(-0.1, -0.145, 0.14, 0.014), (-0.14, -0.158, 0.192, 0.04), (-0.13, -0.08, 0.262, 0.05), (-0.06, 0.05, 0.288, 0.054), (0.02, 0.17, 0.22, 0.03)], shade),
            ([(-0.02, -0.17, 0.2, 0.026), (-0.058, -0.202, 0.17, 0.027), (-0.06, -0.2, 0.128, 0.017), (-0.032, -0.202, 0.104, 0.004)], white),
            ([(0.2, 0.045, 0.06, 0.03), (0.226, 0.09, -0.01, 0.038), (0.2, 0.145, -0.09, 0.03), (0.195, 0.17, -0.15, 0.004)], "hair_gray"),
            ([(-0.2, 0.045, 0.06, 0.03), (-0.226, 0.09, -0.01, 0.038), (-0.2, 0.145, -0.09, 0.03), (-0.195, 0.17, -0.15, 0.004)], "hair_gray"),
            ([(0.0, 0.18, 0.2, 0.04), (0.0, 0.24, 0.1, 0.058), (0.0, 0.245, -0.02, 0.054), (0.01, 0.225, -0.13, 0.005)], white),
            ([(0.09, 0.17, 0.19, 0.04), (0.11, 0.222, 0.08, 0.055), (0.1, 0.228, -0.04, 0.045), (0.085, 0.215, -0.14, 0.005)], "hair_gray"),
            ([(-0.09, 0.17, 0.19, 0.04), (-0.11, 0.222, 0.08, 0.055), (-0.1, 0.228, -0.04, 0.045), (-0.085, 0.215, -0.14, 0.005)], "hair_gray"),
        ]
        for run, color in locks if hq else locks[:6]:
            sc._cr_strand(ctx, run if hq else [(x, y, z, w * 1.3 if w > 0.005 else w) for x, y, z, w in run], len(run) if hq else 4, 0.036, color)
    _tobin_trimmed_beard(ctx)
    _navigator_monocle(ctx)

    # ---- the coat, closed to the throat.
    rows = [(0.262, 0.2, 0.186, *[1.045] * 3), (0.288, 0.212, 0.194, *[1.15] * 3), (0.306, 0.202, 0.19, *[1.265] * 3), (0.222, 0.166, 0.16, *[1.345] * 3), (0.12, 0.11, 0.11, *[1.395] * 3)]
    if not hq:
        del rows[1]
    on = _rook_shell(ctx, "chest", rows, lambda _i, _az: coat)
    waist = [(0.248, 0.19, 0.178, *[0.9] * 3), (0.254, 0.194, 0.18, *[1.0] * 3), (0.27, 0.202, 0.187, *[1.09] * 3)]
    low = _rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: coat, "chest")
    sc._crew_shoulders(ctx, 0.078, coat)
    half = [(0, 0.155, 1.365, 0, 0.215, 1.5), (0.115, 0.118, 1.368, 0.165, 0.165, 1.502), (0.16, 0.02, 1.37, 0.234, 0.02, 1.49), (0.16, -0.08, 1.36, 0.24, -0.1, 1.466), (0.135, -0.15, 1.335, 0.204, -0.185, 1.43), (0.072, -0.192, 1.295, 0.1, -0.228, 1.38), (0.026, -0.208, 1.235, 0.036, -0.218, 1.262)]
    _ivo_tall_collar(ctx, coat, panel, trim, half=half)
    a, b = half[4], half[5] if hq else half[6]
    for sign in (1, -1):  # A star on each front wing of the collar.
        quad = [Vector((sign * p[k], p[k + 1], p[k + 2])) for p in (a, b) for k in (0, 3)]
        normal = (quad[1] - quad[0]).cross(quad[2] - quad[0]).normalized()
        normal = normal if normal.y < 0 else -normal
        middle = (quad[0] + quad[1]) * (0.27 if hq else 0.36) + (quad[2] + quad[3]) * (0.23 if hq else 0.14) + Vector((sign * 0.008, -0.018 if hq else -0.034, 0))
        _star(ctx, (middle * s, normal), 0.044 if hq else 0.05, trim, False)

    # Broad blue lapels edged in gold, a compass star on each, and a gold line down the middle.
    for sign in (1, -1):
        run = [("chest", on(sign * az, z, up + 0.002)) for az, z in (((23, 1.275), (27, 1.2), (28, 1.12), (24, 1.055)) if hq else ((25, 1.265), (26, 1.06)))]
        _rook_strip(ctx, run, 0.056 if hq else 0.06, 0.014, panel, trim, 0.012)
        _star(ctx, on(sign * 29, 1.118, up + 0.017), 0.05 if hq else 0.062, trim)
    line = [("chest", on(0, z, up + 0.003)) for z in ((1.235, 1.14, 1.06) if hq else (1.235, 1.06))] + [("spine", low(0, z, up + 0.003)) for z in ((0.99, 0.925) if hq else (0.925,))]
    _rook_strip(ctx, line, 0.008 if hq else 0.012, 0.012, trim, trim, 0.004)

    skirt = ((0.254, 0.198, 0.188, 0.93, False), (0.318, 0.266, 0.268, 0.6, True), (0.338, 0.288, 0.294, 0.44, True), (0.342, 0.292, 0.298, 0.415, True))
    if not hq:
        skirt = [(a + 0.014, b + 0.014, c + 0.014, z, k) for a, b, c, z, k in (skirt[0], (0.336, 0.286, 0.29, 0.455, True), skirt[3])]
    last = len(skirt) - 2
    sc._crew_skirt(ctx, skirt, 3 if hq else 1, 12 if hq else 7, lambda i, _j: trim if i == last else coat, panel, 0.02 if hq else 0.035)
    if hq:
        for sign in (1, -1):  # Gold down both front edges.
            run = []
            for rx, front, _back, z, swings in skirt[:-1]:
                turn = math.radians(7)
                out = Vector((sign * math.sin(turn) / rx, -math.cos(turn) / front, 0)).normalized()
                run.append((("thigh.L" if sign > 0 else "thigh.R") if swings else "hips", ((Vector((sign * rx * math.sin(turn), -front * math.cos(turn), z)) + out * 0.004) * s, out)))
            _rook_strip(ctx, run, 0.009, 0.011, trim, trim, 0.004)

    # ---- cuffs, belt and boots.
    for side in ("L", "R"):
        sc._crew_cuff(ctx, f"lower_arm.{side}", [(0.062, 0.122), (0.086, 0.13), (0.09, 0.216), (0.06, 0.23)], trim, (0.126, 0.224, 0.09, 0.094))
    sc._crew_belt(ctx, 0.272, 0.218, 0.208, 0.872, 0.934, trim)
    with mb.bound_to("hips"):
        mb.box((0, (-0.222 if hq else -0.236) * s, 0.903 * s), (0.09 * s, 0.03 * s, 0.078 * s), "gold_dark")
        if hq:
            _star(ctx, (Vector((0, -0.24, 0.903)) * s, Vector((0, -1, 0))), 0.038, trim, False, "hips")
    sc._boot_cuffs(ctx, "leather", flare=1.22)

    # ---- the strap over his right shoulder, and the chart tube it carries.
    front = [(170, 1.12), (-168, 1.2), (-146, 1.29), (-90, 1.338), (-52, 1.318), (-33, 1.262), (-14, 1.165), (3, 1.06)]
    if not hq:
        front = [front[k] for k in (0, 2, 3, 4, 6, 7)]
    run = [("chest", on(az, z, up + (0.02 if abs(az) < 60 else 0.008))) for az, z in front] + [("spine", low(22, 0.93, up + 0.012))]
    _rook_strip(ctx, run, 0.034 if hq else 0.04, 0.014, "leather", "leather_dark" if hq else "leather", 0.007)
    if hq:
        with mb.bound_to("chest"):
            sc._cr_buckle(ctx, on(-24, 1.215, 0.042)[0], -32, 0.1, 0.08, "brass", "leather")
    base, tip = Vector((0.07, 0.272, 1.0)), Vector((-0.345, 0.25, 1.62))
    with mb.bound_to("chest"):
        m = 8 if hq else 6
        at = lambda t: base.lerp(tip, t) * s
        mb.tube(at(0.05), at(0.72), 0.055 * s, sides=m, color="leather")
        if hq:
            for t0, t1, r, color in ((0.0, 0.1, 0.063, "brass"), (0.42, 0.46, 0.061, "leather_dark"), (0.69, 0.735, 0.068, "gold_dark"), (0.73, 0.94, 0.061, "brass"), (0.93, 1.0, 0.07, "gold_dark")):
                mb.tube(at(t0), at(t1), r * s, sides=m, color=color)
        else:
            for t0, t1, r, color in ((0.68, 0.94, 0.065, "brass"), (0.93, 1.0, 0.074, "gold_dark")):
                mb.tube(at(t0), at(t1), r * s, sides=m, color=color)


def _castaway_beard(ctx):
    """A huge wild beard to mid-chest in overlapping, wavy locks. Below the collar it follows the chest, so it never
    cuts into him when his head drops."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    white, shade = "hair_white", "cloud_shade"
    first = len(mb.verts)
    top = ((0, -0.15), (20, -0.146), (38, -0.1), (60, -0.055), (90, 0.04))

    def rim(az):
        az = abs(az)
        i = next(i for i in range(len(top) - 1) if az <= top[i + 1][0])
        return top[i][1] + (top[i + 1][1] - top[i][1]) * (az - top[i][0]) / (top[i + 1][0] - top[i][0])
    columns = []
    for k in range(7 if hq else 6):
        u = 2 * k / (6 if hq else 5) - 1
        z = rim(90 * u)
        column = [_beard_point(ctx, 90 * u, z, 0.2 * math.sqrt(1 - (z / 0.22) ** 2) + (0.004 if hq else 0.012))]
        for wide, deep, turn, mid, side in ((0.216, 0.226, 90, -0.185, -0.08), (0.206, 0.268, 82, -0.275, -0.21), (0.16, 0.284, 70, -0.35, -0.315), (0.085, 0.268, 60, -0.41, -0.385)):
            a = math.radians(turn * u)
            column.append(_at(ctx, wide * math.sin(a) + 0.02 * (mid < -0.3), -deep * math.cos(a), mid + (side - mid) * u * u))
        columns.append(column if hq else [column[j] for j in (0, 1, 2, 3)])
    locks = [
        ([(0.03, -0.165, -0.155, 0.014), (0.055, -0.235, -0.21, 0.042), (0.03, -0.288, -0.29, 0.046), (0.075, -0.312, -0.365, 0.034), (0.115, -0.3, -0.425, 0.004)], white),
        ([(-0.03, -0.165, -0.155, 0.014), (-0.058, -0.235, -0.21, 0.042), (-0.034, -0.288, -0.29, 0.046), (-0.08, -0.31, -0.36, 0.034), (-0.06, -0.3, -0.43, 0.004)], white),
        ([(0.1, -0.145, -0.115, 0.018), (0.14, -0.196, -0.185, 0.046), (0.115, -0.258, -0.27, 0.05), (0.165, -0.285, -0.345, 0.034), (0.225, -0.272, -0.38, 0.004)], white),
        ([(-0.1, -0.145, -0.115, 0.018), (-0.14, -0.196, -0.185, 0.046), (-0.118, -0.258, -0.27, 0.05), (-0.155, -0.285, -0.345, 0.034), (-0.135, -0.272, -0.41, 0.004)], white),
        ([(0.158, -0.09, -0.05, 0.02), (0.204, -0.13, -0.14, 0.046), (0.196, -0.196, -0.235, 0.046), (0.245, -0.232, -0.3, 0.03), (0.3, -0.225, -0.32, 0.004)], "hair_gray"),
        ([(-0.158, -0.09, -0.05, 0.02), (-0.204, -0.13, -0.14, 0.046), (-0.194, -0.196, -0.235, 0.046), (-0.225, -0.232, -0.31, 0.03), (-0.205, -0.225, -0.37, 0.004)], "hair_gray"),
        ([(0.0, -0.17, -0.165, 0.014), (0.0, -0.25, -0.225, 0.036), (0.018, -0.3, -0.31, 0.04), (-0.012, -0.314, -0.39, 0.03), (0.02, -0.3, -0.45, 0.004)], shade),
        ([(0.182, -0.05, 0.0, 0.016), (0.224, -0.064, -0.07, 0.036), (0.232, -0.1, -0.155, 0.036), (0.272, -0.122, -0.205, 0.022), (0.322, -0.12, -0.215, 0.004)], white),
        ([(-0.182, -0.05, 0.0, 0.016), (-0.224, -0.064, -0.07, 0.036), (-0.232, -0.1, -0.155, 0.036), (-0.262, -0.122, -0.21, 0.022), (-0.29, -0.12, -0.245, 0.004)], white),
        ([(0.07, -0.22, -0.25, 0.03), (0.09, -0.272, -0.33, 0.04), (0.14, -0.285, -0.4, 0.028), (0.165, -0.27, -0.445, 0.004)], "hair_gray"),
    ]
    with mb.bound_to("head"):
        sc._cr_sheet(ctx, columns, shade, 0.035)
        for run, color in locks if hq else (*locks[:4], locks[7]):
            sc._cr_strand(ctx, run if hq else [(x, y - 0.008, z, w * 1.2 if w > 0.004 else w) for x, y, z, w in run], 5 if hq else 3, 0.03, color)
    _rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z - 0.262 * s else None)


def _slung_rope(ctx, run, r, wide):
    """Three strands of laid rope side by side through (point, normal) stations round the body, joined into a loop whose
    first half is the front. Every joint slants and the colours alternate, so the twist shows. All on the chest: a
    joint across the waist would stretch one short length of it into a sheet."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    count = len(run)
    front, back = (15, 6) if hq else (5, 4)
    for k in (-1, 0, 1):
        points = []
        for i, (p, normal) in enumerate(run):
            along = (run[(i + 1) % count][0] - run[(i - 1) % count][0]).normalized()
            points.append(p + along.cross(normal).normalized() * k * wide * s + normal * (0.012 if k == 0 else 0.0) * s)
        fine = sc._cr_curve(points + points[:1], 193)
        path = [fine[round(96 * i / front)] for i in range(front)] + [fine[round(96 + 96 * i / back)] for i in range(back + 1)]
        rings = []
        for i, p in enumerate(path):
            ahead = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = ahead.cross(Vector((p.x, p.y, 0))).normalized()
            out = side.cross(ahead)
            slant = ahead * (0.7 * r * s if 0 < i < len(path) - 1 else 0.0)
            rings.append([p + side * r * s + slant, p + out * r * s, p - side * r * s - slant, p - out * r * s])
        with mb.bound_to("chest"):
            mb.loft(rings, lambda i, _j: "rope" if (i + k) % 2 else "wood_light", smooth=False)


def tobin_castaway(ctx):
    """Tobin the castaway, from his portrait: wild white hair bursting over a knotted rust headband, a huge wavy beard
    to mid-chest, a ragged canvas vest over a torn dark shirt, and a thick coil of rope slung across him."""
    sc = _sc()
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, shirt, vest, rust = ctx.hero.skin, ctx.hero.top, "canvas", "rust"
    up = 0.0 if hq else 0.012
    white, shade = "hair_white", "cloud_shade"

    # ---- head: hair, the headband round it, and the beard.
    sc._tobin_face(ctx)
    with mb.bound_to("head"):
        _tobin_ears(ctx)
        mb.sphere(_at(ctx, 0, 0.03, 0.075), (0.196 * s, 0.19 * s, 0.182 * s), 8 if hq else 6, 4 if hq else 3, shade, smooth=False)
        locks = [
            ([(0.0, -0.12, 0.2, 0.03), (0.02, -0.155, 0.265, 0.048), (0.06, -0.135, 0.322, 0.036), (0.125, -0.1, 0.342, 0.004)], white),
            ([(-0.06, -0.12, 0.195, 0.03), (-0.095, -0.145, 0.258, 0.048), (-0.085, -0.115, 0.325, 0.036), (-0.03, -0.07, 0.368, 0.004)], white),
            ([(0.09, -0.1, 0.19, 0.03), (0.145, -0.115, 0.235, 0.048), (0.2, -0.085, 0.268, 0.032), (0.268, -0.05, 0.258, 0.004)], white),
            ([(-0.12, -0.08, 0.19, 0.03), (-0.175, -0.095, 0.235, 0.048), (-0.226, -0.055, 0.276, 0.032), (-0.288, -0.02, 0.278, 0.004)], white),
            ([(0.0, 0.0, 0.24, 0.04), (0.01, 0.01, 0.315, 0.052), (0.06, 0.05, 0.362, 0.036), (0.125, 0.1, 0.366, 0.004)], shade),
            ([(0.06, 0.12, 0.2, 0.04), (0.09, 0.19, 0.245, 0.052), (0.1, 0.26, 0.25, 0.036), (0.13, 0.325, 0.215, 0.004)], white),
            ([(0.198, -0.03, 0.07, 0.025), (0.236, -0.01, 0.015, 0.036), (0.25, 0.01, -0.055, 0.028), (0.292, 0.02, -0.105, 0.004)], white),
            ([(-0.198, -0.03, 0.07, 0.025), (-0.236, -0.01, 0.015, 0.036), (-0.25, 0.01, -0.055, 0.028), (-0.288, 0.02, -0.11, 0.004)], white),
            ([(-0.06, 0.02, 0.23, 0.04), (-0.105, 0.04, 0.3, 0.052), (-0.125, 0.1, 0.346, 0.036), (-0.1, 0.17, 0.362, 0.004)], "hair_gray"),
            ([(0.1, 0.02, 0.22, 0.04), (0.165, 0.03, 0.265, 0.048), (0.222, 0.07, 0.282, 0.032), (0.29, 0.1, 0.258, 0.004)], "hair_gray"),
            ([(-0.14, 0.06, 0.18, 0.04), (-0.205, 0.08, 0.205, 0.048), (-0.262, 0.12, 0.196, 0.032), (-0.315, 0.16, 0.155, 0.004)], white),
            ([(0.12, 0.19, 0.05, 0.05), (0.14, 0.225, -0.02, 0.07), (0.145, 0.236, -0.1, 0.05), (0.195, 0.27, -0.165, 0.004)], white),
            ([(-0.12, 0.19, 0.05, 0.05), (-0.14, 0.225, -0.02, 0.07), (-0.145, 0.236, -0.1, 0.05), (-0.185, 0.27, -0.17, 0.004)], white),
            ([(0.0, 0.225, 0.05, 0.06), (0.0, 0.255, -0.03, 0.085), (0.01, 0.255, -0.11, 0.055), (-0.02, 0.28, -0.185, 0.004)], shade),
        ]
        for run, color in locks if hq else locks[:7]:
            sc._cr_strand(ctx, run if hq else [(x, y, z, w * 1.3 if w > 0.004 else w) for x, y, z, w in run], 4 if hq else 3, 0.036, color)
        if not hq:
            # The back hair, one piece ending in uneven points.
            back = [(-0.187, 0.05), (-0.18, 0.2), (-0.06, 0.245), (0.07, 0.245), (0.18, 0.2), (0.187, 0.05)]
            ends = [-0.12, -0.205, -0.115, -0.225, -0.13, -0.17]
            mb.loft([[_at(ctx, x, y, 0.07) for x, y in back], [_at(ctx, x, y + 0.02, z) for (x, y), z in zip(back, ends)]], lambda _i, j: shade if j % 2 else white)
        # The headband: two turns of cloth crossing slightly, so it looks wound on and not like a cap.
        half = ((0, 0.156), (28, 0.15), (56, 0.13), (86, 0.109), (118, 0.09), (150, 0.074)) if hq else ((0, 0.156), (45, 0.139), (90, 0.107), (140, 0.079))
        turns = [-az for az, _ in half[::-1]] + [az for az, _ in half[1:]]
        level = dict(half)
        for tilt, wide, lift in ((0.016, 0.034, 0.03), (-0.014, 0.034, 0.037)) if hq else ((0.0, 0.05, 0.042),):
            points = [sc._cr_skull(ctx, az, level[abs(az)] + tilt * math.cos(math.radians(az * 1.5 + 60)), lift + 0.012 * abs(az) / 180) for az in turns]
            points = [sc._cr_skull(ctx, 180, 0.07 - tilt, lift + 0.012)] + points + [sc._cr_skull(ctx, 180, 0.07 - tilt, lift + 0.012)]
            sc._cr_band(ctx, points, [wide] * len(points), 0.01, rust, flat=True)
        knot = sc._cr_skull(ctx, -98, 0.1, 0.056)
        if hq:
            mb.sphere(knot, (0.032 * s, 0.04 * s, 0.042 * s), 6, 3, rust, smooth=False)
        else:
            mb.box(tuple(knot), (0.06 * s, 0.07 * s, 0.075 * s), rust)
        behind = _at(ctx, 0, 0.8, 0.1)
        for run in ([(-0.245, 0.03, 0.1, 0.014), (-0.3, 0.05, 0.055, 0.042), (-0.35, 0.07, -0.01, 0.046), (-0.415, 0.06, -0.06, 0.012)], [(-0.24, 0.035, 0.09, 0.014), (-0.275, 0.06, 0.02, 0.04), (-0.3, 0.075, -0.07, 0.044), (-0.345, 0.06, -0.145, 0.012)]):
            sc._cr_strand(ctx, run, 5 if hq else 3, 0.02, rust, behind)
    _castaway_beard(ctx)

    # ---- the dark shirt, open at the neck, with short torn sleeves.
    rows = [(0.25, 0.19, 0.176, *[1.045] * 3), (0.272, 0.2, 0.184, *[1.15] * 3), (0.292, 0.19, 0.18, *[1.265] * 3), (0.214, 0.15, 0.154, *[1.345] * 3), (0.11, 0.1, 0.1, *[1.395] * 3)]
    del rows[1]
    throat = 1
    on = _rook_shell(ctx, "chest", rows, lambda i, az: skin if i > throat and az < 50 or i == throat and az < 24 else shirt if hq or az < 30 else vest)  # LQ's vest is painted on.
    waist = [(0.238, 0.18, 0.17, *[0.9] * 3), (0.244, 0.184, 0.172, *[1.0] * 3), (0.258, 0.192, 0.178, *[1.09] * 3)]
    low = _rook_shell(ctx, "spine", waist[::2], lambda _i, az: shirt if hq or az < 30 else vest, "chest")
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.084, -0.04), (0.1, 0.19)], shirt, 0.03)
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.05, -0.088), (0.1, -0.045), (0.116, 0.038)], vest, 0.024)
        else:
            sc._crew_cuff(ctx, f"upper_arm.{side}", None, shirt, (-0.03, 0.19, 0.086, 0.104))
            sc._crew_cuff(ctx, f"upper_arm.{side}", None, vest, (-0.06, 0.04, 0.098, 0.12))

    # ---- the ragged vest, open down the front.
    n = 12 if hq else 6
    torn = [0.0, 0.035, -0.02, 0.02, -0.03, 0.03, -0.01]
    if hq:
        with mb.bound_to("spine"):
            first = len(mb.verts)
            sc._cr_wrap(ctx, ((0.258, 0.202, 0.88, 30, 330), (0.282, 0.212, 1.1, 30, 330)), 11, 0.02, vest, "canvas_dark", fit=False)
            mb.vert_bones[first + 22:] = ["chest"] * 22
        with mb.bound_to("chest"):
            sc._cr_wrap(ctx, ((0.276, 0.21, 1.06, 30, 330), (0.32, 0.21, 1.265, 33, 327), (0.236, 0.17, 1.352, 48, 312), (0.15, 0.13, 1.392, 70, 290)), 11, 0.02, vest, "canvas_dark", fit=False)
    with mb.bound_to("hips"):
        sc._cr_wrap(ctx, ((0.262, 0.206, 0.9, 32, 328), (0.29, 0.236, 0.75, 38, 322)), n, 0.02 if hq else 0.03, vest, "canvas_dark", fit=False, hem=torn)
    if hq:
        for az, z0, z1 in ((44, 1.24, 1.12),):  # Rips showing the shirt, and a patch.
            _rook_strip(ctx, [("chest", on(az + 3 * k, z0 + (z1 - z0) * k / 2, 0.026)) for k in (0, 2)], 0.011, 0.008, shirt, "canvas_dark", 0.005)
        _rook_strip(ctx, [("chest", on(az, 1.1, 0.024)) for az in (172, 182, 192)], 0.042, 0.01, "canvas_dark", "rope", 0.006)

    # ---- the coil of rope: over his right shoulder, down to his left hip and up the back.
    stations = [("c", -92, 1.345), ("c", -50, 1.325), ("c", -30, 1.25), ("c", -10, 1.15), ("c", 12, 1.07), ("s", 36, 0.985), ("s", 66, 0.94), ("s", 105, 0.94), ("s", 140, 1.0), ("c", 166, 1.1), ("c", -168, 1.2), ("c", -140, 1.3)]
    if not hq:
        stations = [stations[k] for k in (0, 1, 3, 5, 6)] + [("s", 108, 0.945), ("c", 160, 1.08), ("c", -146, 1.27)]
    _slung_rope(ctx, [(on if b == "c" else low)(az, z, 0.05 if hq else 0.056 if abs(az) < 100 else 0.072) for b, az, z in stations], 0.031 if hq else 0.034, 0.056)

    # ---- the sash and its tails, and rope-bound boots.
    sc._crew_belt(ctx, 0.288, 0.23, 0.22, 0.862, 0.945, rust)
    with mb.bound_to("hips"):
        if hq:
            mb.sphere(Vector((-0.15, -0.222, 0.9)) * s, (0.045 * s, 0.035 * s, 0.045 * s), 6, 3, rust, smooth=False)
    for run in (((-0.155, -0.232, 0.89), (-0.185, -0.262, 0.77), (-0.19, -0.285, 0.63)), ((-0.16, -0.225, 0.89), (-0.25, -0.24, 0.72)))[: 2 if hq else 1]:
        _rook_strip(ctx, [("hips" if z > 0.7 else "thigh.R", (Vector((x, y, z)) * s, Vector((-0.3, -1, 0)).normalized())) for x, y, z in run], 0.038, 0.016, rust, "rust_dark" if hq else rust, 0.008, True)
    for side in ("L", "R"):
        coils = [(0.07, 0.03), (0.1, 0.055), (0.085, 0.1), (0.1, 0.145), (0.07, 0.17)]
        sc._crew_cuff(ctx, f"shin.{side}", coils, lambda i, _j: "rope" if i % 2 else "wood_light", (0.03, 0.18, 0.11, 0.104))


# ---- 15. Rue ------------------------------------------------------------------------------------

def rue_gilded(ctx):
    """Rue: Gilded Curio — curly dark brown bob with pearl-and-gold hairpins, round brass spectacles,
    burgundy-velvet hooded capelet with gold trim, gold astrolabe collar brooch, and velvet skirt."""
    sc = _sc()
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sc.rue_head_and_hair(ctx, holly=False)
    with mb.bound_to("head"):
        # Round brass botanical spectacles
        for sign in (1, -1):
            place = Matrix.Translation(_at(ctx, sign * 0.078, -0.20, 0.03)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            with mb.xf(place):
                mb.lathe([(0.048 * s, -0.006), (0.048 * s, 0.006)], 8 if hq else 4, "brass", smooth=False)
        mb.box(tuple(_at(ctx, 0, -0.202, 0.03)), (0.045 * s, 0.015 * s, 0.012 * s), "brass")
        # Pearl & gold hairpins tucked into curls
        if hq:
            for sign in (1, -1):
                for pz in (0.12, 0.16):
                    mb.sphere(_at(ctx, sign * 0.16, -0.06, pz), 0.015 * s, 5, 3, "enamel", smooth=False)
                    mb.tube(_at(ctx, sign * 0.12, -0.05, pz - 0.03), _at(ctx, sign * 0.16, -0.06, pz), 0.005 * s, sides=3, color="gold")

    # Burgundy velvet capelet, gold astrolabe brooch, and velvet pleated skirt
    sc.cape(ctx, "velvet", length=0.86, lining="gold")
    with mb.bound_to("chest"):
        mb.loft([_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.27, 0.205, 1.18), (0.34, 0.225, 1.29), (0.22, 0.165, 1.37))], "velvet", smooth=hq)
        # Rolled hood resting behind collar
        mb.sphere((0.0, 0.16 * g * s, 1.38 * s), (0.20 * s, 0.12 * s, 0.08 * s), 6 if hq else 4, 3, "velvet", smooth=hq)
        # Gold astrolabe collar brooch & cream jabot ruffle
        mb.sphere((0.0, -0.21 * g * s, 1.29 * s), (0.042 * s, 0.018 * s, 0.042 * s), 6 if hq else 4, 3, "gold", smooth=False)
        mb.plate([(-0.045 * s, -0.20 * g * s, 1.26 * s), (0.045 * s, -0.20 * g * s, 1.26 * s), (0.06 * s, -0.19 * g * s, 1.09 * s), (-0.06 * s, -0.19 * g * s, 1.09 * s)], 0.018 * s, "canvas")
    with mb.bound_to("hips"):
        mb.loft([_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.248, 0.202, 0.90), (0.35, 0.31, 0.66), (0.43, 0.39, 0.44))], "velvet", smooth=hq)
        mb.loft([_ring(ctx, 0.258, 0.214, z, q["torso"]) for z in (0.83, 0.93)], "faction_b", smooth=False)
    _cuffs(ctx, "canvas", start=0.72, flare=1.35)


def rue_warden(ctx):
    """Rue: Spore Warden — giant red-and-cream spotted toadstool mushroom cap hat over her curly bob,
    mossy green woodland cloak with brass leaf clasp, and glowing emerald alchemy bandolier."""
    sc = _sc()
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sc.rue_head_and_hair(ctx, holly=False)
    with mb.bound_to("head"):
        # Oversized red-and-cream spotted toadstool mushroom cap hat
        hat_sides = 12 if hq else 6
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.02, 0.16))):
            mb.lathe([(0.34 * s, 0.0), (0.32 * s, 0.06 * s), (0.24 * s, 0.15 * s), (0.12 * s, 0.22 * s), (0.0, 0.24 * s)], hat_sides, "gem_red", smooth=hq, caps=(False, True))
            mb.lathe([(0.335 * s, -0.005 * s), (0.18 * s, 0.02 * s)], hat_sides, "parchment", smooth=False, caps=(False, False))
            spots = ((0.18, -0.16, 0.12, 0.045), (-0.17, -0.17, 0.11, 0.045), (0.0, -0.22, 0.13, 0.05),
                     (0.22, 0.08, 0.10, 0.042), (-0.21, 0.10, 0.10, 0.042), (0.02, 0.18, 0.14, 0.048),
                     (0.06, -0.05, 0.21, 0.04)) if hq else ((0.18, -0.16, 0.12, 0.05), (-0.18, -0.16, 0.12, 0.05), (0.0, 0.14, 0.16, 0.05))
            for sx, sy, sz, sr in spots:
                mb.sphere((sx * s, sy * s, sz * s), (sr * s, sr * s, sr * 0.6 * s), 5 if hq else 4, 3, "canvas", smooth=False)

    # Moss-green woodland cloak hanging clear of her flared skirt, brass leaf clasp, bandolier of glowing emerald vials, and green-trimmed skirt
    with mb.bound_to("chest"):
        rows_c, cols_c = (3 if hq else 2), (6 if hq else 3)
        cloak_rings = []
        for r in range(rows_c + 1):
            k = r / rows_c
            z_c = (1.36 - (1.36 - 0.48) * k) * s
            half_c = (0.26 + 0.19 * k) * w * s
            back_c = (0.17 * g + 0.34 * k) * s
            front_c, rear_c = [], []
            for c in range(cols_c + 1):
                u = c / cols_c
                x_c = -half_c + 2 * half_c * u
                wave = 0.035 * s * math.sin(u * math.pi * 3) * k
                front_c.append((x_c, back_c + wave, z_c))
                rear_c.append((x_c, back_c + wave + 0.022 * s, z_c))
            cloak_rings.append(front_c + list(reversed(rear_c)))
        mb.loft(cloak_rings, lambda _i, j: "grass_dark" if j < cols_c else "cloth_green")
        mb.loft([_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.265, 0.20, 1.18), (0.34, 0.22, 1.29), (0.21, 0.16, 1.37))], "cloth_green", smooth=hq)
        mb.sphere((0.0, -0.205 * g * s, 1.29 * s), (0.04 * s, 0.02 * s, 0.045 * s), 5 if hq else 4, 3, "brass", smooth=False)
        # Crossed leather bandolier with glowing toxic-green vials
        mb.tube((-0.24 * w * s, -0.14 * g * s, 1.31 * s), (0.22 * w * s, -0.195 * g * s, 1.07 * s), 0.025 * s, sides=4, color="leather", flat=1.4)
        mb.tube((0.24 * w * s, -0.14 * g * s, 1.31 * s), (-0.22 * w * s, -0.195 * g * s, 1.07 * s), 0.025 * s, sides=4, color="leather", flat=1.4)
        for i in (range(4) if hq else (1, 2)):
            k = (i + 0.5) / 4
            vx = (-0.20 + 0.40 * k) * w * s
            vy = (-0.165 - 0.04 * k) * g * s
            vz = (1.28 - 0.19 * k) * s
            mb.tube((vx, vy, vz - 0.03 * s), (vx, vy, vz + 0.03 * s), 0.018 * s, 0.016 * s, sides=5 if hq else 4, color="toxic")
    with mb.bound_to("hips"):
        mb.loft([_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.248, 0.202, 0.90), (0.35, 0.31, 0.66), (0.43, 0.39, 0.44))], "cloth_brown", smooth=hq)
        mb.loft([_ring(ctx, 0.258, 0.214, z, q["torso"]) for z in (0.83, 0.93)], "leather", smooth=False)


# ---- 16. Vane (Store Wardrobe Styles) ------------------------------------------------------------

def _vane_marks(ctx, sc):
    """Vane's signature right-brow scar and crooked half-smile when wearing non-bandana headgear."""
    sc._vane_eyes(ctx)
    if not ctx.hq:
        return
    mb, s = ctx.mb, ctx.s
    with mb.bound_to("head"):
        mb.path(
            [sc._on_skull(ctx, -0.088, 0.15), _at(ctx, -0.083, -0.207, 0.09), sc._on_skull(ctx, -0.078, 0.055)],
            [0.003 * s, 0.005 * s, 0.003 * s], 3, "skin_light",
        )
        mb.path(
            [sc._on_skull(ctx, x, z) for x, z in ((-0.05, -0.1), (0.0, -0.104), (0.04, -0.097), (0.068, -0.077))],
            [0.004 * s, 0.0045 * s, 0.0045 * s, 0.003 * s], 3, "eye_dark",
        )


def vane_knight(ctx):
    """Vane: Silver Knight — open-faced silver-and-gold sallet helm with crimson crest plume,
    silver plate cuirass with gold trim, layered pauldrons, crimson gold-lined cape, faulds,
    armored vambraces and greaves, and a silver-and-gold scabbard."""
    sc = _sc()
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sc._vane_nape(ctx, helm=True)
    _vane_marks(ctx, sc)

    with mb.bound_to("head"):
        # Open-faced silver sallet helm so Vane's brow scar and smirk stay visible
        mb.sphere(_at(ctx, 0, 0.03, 0.095), (0.226 * s, 0.23 * s, 0.185 * s), q["head_s"], 5 if hq else 3, "silver", smooth=hq)
        # Gold brow trim & raised visor brow
        mb.path(
            [_at(ctx, -0.19, -0.11, 0.105), _at(ctx, -0.105, -0.215, 0.112), _at(ctx, 0, -0.238, 0.102),
             _at(ctx, 0.105, -0.215, 0.112), _at(ctx, 0.19, -0.11, 0.105)],
            [0.015 * s] * 5, 5 if hq else 3, "gold",
        )
        mb.plate(
            [_at(ctx, -0.17, -0.14, 0.13), _at(ctx, 0, -0.255, 0.145), _at(ctx, 0.17, -0.14, 0.13), _at(ctx, 0, -0.215, 0.235)],
            0.014 * s, "silver",
        )
        # Cheek guards and rear lobster-tail neck guard
        for sign in (1, -1):
            mb.plate(
                [_at(ctx, sign * 0.19, -0.02, 0.08), _at(ctx, sign * 0.215, -0.11, 0.02),
                 _at(ctx, sign * 0.18, -0.14, -0.12), _at(ctx, sign * 0.17, 0.06, -0.10)],
                0.016 * s, "silver",
            )
            if hq:
                mb.tube(_at(ctx, sign * 0.195, -0.11, 0.01), _at(ctx, sign * 0.18, -0.14, -0.11), 0.008 * s, sides=4, color="gold")
        mb.plate([_at(ctx, -0.17, 0.17, 0.065), _at(ctx, 0.17, 0.17, 0.065), _at(ctx, 0.21, 0.27, -0.13), _at(ctx, -0.21, 0.27, -0.13)], 0.018 * s, "silver")
        # Gold crest ridge and crimson plume
        mb.plate([_at(ctx, 0, -0.14, 0.22), _at(ctx, 0, 0.04, 0.305), _at(ctx, 0, 0.21, 0.22), _at(ctx, 0, 0.04, 0.24)], 0.016 * s, "gold")
        mb.path(
            [_at(ctx, 0, 0.02, 0.29), _at(ctx, 0, 0.16, 0.34), _at(ctx, 0, 0.30, 0.24), _at(ctx, 0, 0.34, 0.08)],
            [0.026 * s, 0.042 * s, 0.032 * s, 0.006 * s], 5 if hq else 3, "gem_red",
        )

    # Silver cuirass, gold trim, pauldrons, and crimson cape
    sc.cuirass(ctx, "silver", "gold")
    with mb.bound_to("chest"):
        mb.lathe([(0.165 * w * s, 1.35 * s), (0.175 * w * s, 1.40 * s)], q["limb"], "gold", smooth=False, caps=(False, False))
        if hq:
            for sign in (1, -1):
                mb.tube((0, -0.205 * g * s, 1.12 * s), (sign * 0.16 * w * s, -0.18 * g * s, 1.29 * s), 0.01 * s, sides=4, color="gold")
    sc.pauldrons(ctx, "silver", False, "gold")
    sc.cape(ctx, "gem_red", length=0.78, lining="gold")

    # Articulated waist belt and silver/gold tassets
    with mb.bound_to("hips"):
        mb.lathe([(0.23 * w * s * g ** 0.3, 0.84 * s), (0.23 * w * s * g ** 0.3, 0.94 * s)], q["torso"], "leather_dark", smooth=False)
        mb.box((0, -0.225 * g * s, 0.89 * s), (0.08 * s, 0.02 * s, 0.068 * s), "gold")
        for sign in (1, -1):
            mb.plate(
                [(sign * 0.08 * w * s, -0.19 * g * s, 0.84 * s), (sign * 0.24 * w * s, -0.12 * g * s, 0.84 * s),
                 (sign * 0.27 * w * s, -0.14 * g * s, 0.61 * s), (sign * 0.09 * w * s, -0.21 * g * s, 0.61 * s)],
                0.018 * s, "silver",
            )
            if hq:
                mb.tube((sign * 0.09 * w * s, -0.215 * g * s, 0.62 * s), (sign * 0.27 * w * s, -0.145 * g * s, 0.62 * s), 0.008 * s, sides=4, color="gold")

    _cuffs(ctx, "silver", start=0.38, flare=1.22)
    if hq:
        for side in ("L", "R"):
            elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
            r1 = 0.05 * s * g * ctx.hero.arm_bulk
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(elbow.lerp(wrist, 0.88), elbow.lerp(wrist, 0.98), r1 * 1.24, r1 * 1.26, sides=8, color="gold")
    _greaves(ctx, "silver", trim="gold")
    if hq:
        for side in ("L", "R"):
            knee = Vector(ctx.joints[f"shin.{side}"][0])
            with mb.bound_to(f"shin.{side}"):
                mb.sphere(knee + Vector((0, -0.08 * g * s, 0.02 * s)), (0.068 * s, 0.055 * s, 0.068 * s), 6, 3, "gold", smooth=False)
    sc._scabbard(ctx, "silver", "gold")


def vane_thief(ctx):
    """Vane: Shadow Thief — deep dark cowl hood over his hair, stealth tunic with dark leather harness
    and silver buckles, dark cloak, twin hip dagger sheaths, wrapped forearm bracers, and stealth boots."""
    sc = _sc()
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    _vane_marks(ctx, sc)
    sc.sorcerer_hood(ctx, lining="leather_dark", shell="cloth_black")

    # His hairline under the hood, and a tousled fringe swept towards his left
    with sc._vane_tones(ctx):
        sc._vane_crown(ctx, ((0.15, 0.045, 0.15), (0.158, 0.04, 0.2), (0.115, 0.03, 0.25), (0.045, 0.02, 0.272)))
        fringe = [
            ([(-0.045, -0.095, 0.21, 0.02), (0.02, -0.142, 0.22, 0.036), (0.085, -0.146, 0.186, 0.04), (0.14, -0.136, 0.115, 0.034), (0.158, -0.134, 0.012, 0.003)], -1, 1),
            ([(-0.045, -0.105, 0.205, 0.018), (0.01, -0.164, 0.204, 0.034), (0.07, -0.174, 0.168, 0.034), (0.117, -0.166, 0.11, 0.022), (0.136, -0.164, 0.066, 0.003)], 1, 1),
            ([(-0.025, -0.1, 0.21, 0.02), (-0.075, -0.146, 0.192, 0.036), (-0.126, -0.146, 0.138, 0.03), (-0.154, -0.136, 0.05, 0.003)], 0, -1),
        ]
        if hq:
            fringe.append(([(-0.04, -0.11, 0.2, 0.014), (-0.01, -0.176, 0.182, 0.028), (0.028, -0.188, 0.145, 0.022), (0.052, -0.192, 0.112, 0.003)], 0, 1))
        with mb.bound_to("head"):
            for run, streak, lit in fringe:
                if not hq:  # The LQ brow is flatter and stands further forward, and the lock on his right has to stay under the hood.
                    run = [(x * (0.86 if lit < 0 else 1.0), y - 0.022, z - (0.034 if lit < 0 else 0.01), half) for x, y, z, half in run]
                sc._vane_lock(ctx, run, len(run) + 1 if hq else 4, 0.018, streak if hq else min(streak, 0), lit, 1.3)

    _shell(ctx, "chest", [(0.245, 0.17, 1.06), (0.305, 0.18, 1.28), (0.15, 0.115, 1.38)], "cloth_black")
    _shell(ctx, "spine", [(0.215, 0.16, 0.92), (0.245, 0.17, 1.08)], "cloth_black")
    _shell(ctx, "hips", [(0.22, 0.165, 0.95), (0.245, 0.18, 0.78)], "cloth_black")

    # Leather chest harness with silver buckles and dark neck scarf
    with mb.bound_to("chest"):
        mb.lathe([(0.165 * w * s, 1.32 * s), (0.175 * w * s, 1.42 * s)], q["limb"], "leather_dark", smooth=False)
        for sign in (1, -1):
            mb.tube((sign * -0.23 * w * s, -0.14 * g * s, 1.31 * s), (sign * 0.21 * w * s, -0.185 * g * s, 1.07 * s), 0.022 * s, sides=4, color="leather_dark", flat=1.4)
        mb.box((0, -0.195 * g * s, 1.19 * s), (0.052 * s, 0.022 * s, 0.052 * s), "silver")
        if hq:
            for sign in (1, -1):
                mb.box((sign * 0.13 * w * s, -0.185 * g * s, 1.26 * s), (0.025 * s, 0.018 * s, 0.03 * s), "silver")

    sc.cape(ctx, "cloth_black", length=0.72, lining="abyss")

    # Utility belt with dark pouches & spare throwing dagger sheaths
    with mb.bound_to("hips"):
        mb.lathe([(0.228 * w * s * g ** 0.3, 0.84 * s), (0.228 * w * s * g ** 0.3, 0.93 * s)], q["torso"], "leather_dark", smooth=False)
        mb.box((0, -0.21 * g * s, 0.885 * s), (0.068 * s, 0.018 * s, 0.056 * s), "silver")
        for x, h in ((-0.2, 0.11), (0.19, 0.1)):
            mb.box((x * w * s, -0.13 * g * s, (0.84 - h / 2) * s), (0.08 * s, 0.058 * s, h * s), "leather_dark")
    sc.dagger_sheaths(ctx)

    _cuffs(ctx, "leather_dark", start=0.46, flare=1.18)
    if hq:
        for side in ("L", "R"):
            elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
            r1 = 0.05 * s * g * ctx.hero.arm_bulk
            with mb.bound_to(f"lower_arm.{side}"):
                mb.sphere(elbow.lerp(wrist, 0.72) + Vector((0, -r1 * 1.18, 0)), 0.014 * s, 4, 3, "silver", smooth=False)
    _boot_cuffs_wrap(ctx, "leather_dark", "cloth_black")


def vane_cowboy(ctx):
    """Vane: Crimson Outlaw — pirate captain's black-and-gold tricorn hat over his red bandana,
    tailored crimson coat modeled on Morrow's green coat with flared skirts and gold-edged lapels,
    red cowboy neckerchief, brass cartridge bandolier, twin gunbelt holsters, and spurred boots."""
    sc = _sc()
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sc._vane_head(ctx, 3)
    sc._vane_hat(ctx)

    # Tailored coat matching Morrow's green coat silhouette (story_characters.morrow_finery), in Crimson faction_a
    _shell(ctx, "chest", [(0.25, 0.175, 1.06), (0.315, 0.19, 1.28), (0.16, 0.12, 1.38)], "faction_a")
    _shell(ctx, "spine", [(0.22, 0.165, 0.92), (0.25, 0.175, 1.1)], "faction_a")
    _shell(ctx, "hips", [(0.235, 0.17, 0.96), (0.285, 0.21, 0.72)], "faction_a")
    columns = 6 if hq else 4
    for side, sign in (("L", 1), ("R", -1)):
        rings = []
        for rx, ry, z in ((0.26, 0.195, 0.78), (0.3, 0.235, 0.6), (0.36, 0.28, 0.42)):
            ring = []
            for k in range(columns):
                a = math.radians(-93 + 186 * k / (columns - 1))
                ring.append((sign * rx * w * s * math.cos(a), ry * g * s * math.sin(a), z * s))
            rings.append(ring if sign > 0 else ring[::-1])
        with mb.bound_to(f"thigh.{side}"):
            mb.loft(rings, "faction_a", smooth=False)

    def front_plate(bone, half_top, half_low, z_top, z_low, depth_top, depth_low, color, thick=0.024):
        with mb.bound_to(bone):
            mb.plate([(-half_top * s, -depth_top * g * s, z_top * s), (half_top * s, -depth_top * g * s, z_top * s),
                      (half_low * s, -depth_low * g * s, z_low * s), (-half_low * s, -depth_low * g * s, z_low * s)], thick * s, color)

    front_plate("chest", 0.06, 0.07, 1.33, 1.06, 0.185, 0.18, "cloth_black")
    front_plate("spine", 0.07, 0.07, 1.08, 0.94, 0.175, 0.165, "cloth_black")
    front_plate("hips", 0.07, 0.08, 0.92, 0.66, 0.17, 0.21, "cloth_black")

    with mb.bound_to("chest"):
        for sign in (1, -1):
            # Wide lapels with gold edge and polished brass/gold coat buttons, matching Morrow's coat
            mb.plate([(sign * 0.06 * s, -0.198 * g * s, 1.35 * s), (sign * 0.22 * w * s, -0.158 * g * s, 1.33 * s), (sign * 0.1 * s, -0.198 * g * s, 1.1 * s)], 0.02 * s, "faction_c")
            mb.plate([(sign * 0.215 * w * s, -0.166 * g * s, 1.335 * s), (sign * 0.235 * w * s, -0.158 * g * s, 1.33 * s), (sign * 0.105 * s, -0.206 * g * s, 1.09 * s), (sign * 0.09 * s, -0.206 * g * s, 1.09 * s)], 0.022 * s, "gold")
            for z in (1.2, 1.1) if hq else (1.14,):
                mb.sphere((sign * 0.1 * s, -0.208 * g * s, z * s), 0.018 * s, 5 if hq else 4, 3, "gold", smooth=False)
        # Cowboy neckerchief knotted at the throat
        mb.lathe([(0.155 * w * s, 1.34 * s), (0.165 * w * s, 1.40 * s)], q["limb"], "gem_red", smooth=False)
        mb.sphere((0, -0.155 * g * s, 1.35 * s), (0.055 * s, 0.04 * s, 0.04 * s), 6 if hq else 4, 3, "gem_red", smooth=False)
        mb.plate([(-0.045 * s, -0.198 * g * s, 1.34 * s), (0.045 * s, -0.198 * g * s, 1.34 * s), (0.0, -0.222 * g * s, 1.19 * s)], 0.018 * s, "gem_red")
        # Cartridge bandolier across the coat (bowed forward over chest and lapels)
        b0 = Vector((-0.26 * w * s, -0.145 * g * s, 1.32 * s))
        b1 = Vector((-0.02 * w * s, -0.222 * g * s, 1.195 * s))
        b2 = Vector((0.21 * w * s, -0.195 * g * s, 1.07 * s))
        mb.path([b0, b1, b2], [0.024 * s, 0.024 * s, 0.024 * s], 4, "leather")
        if hq:
            for i in range(5):
                k = (i + 0.5) / 5
                pos = b0.lerp(b1, k * 2) if k <= 0.5 else b1.lerp(b2, (k - 0.5) * 2)
                pos.y -= 0.014 * g * s
                mb.tube(pos - Vector((0, 0, 0.024 * s)), pos + Vector((0, 0, 0.024 * s)), 0.011 * s, 0.008 * s, sides=5, color="brass")

    # Flared gold-dark & white sleeve cuffs matching Morrow's coat
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"][:2])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow + (wrist - elbow) * 0.62, elbow + (wrist - elbow) * 0.82, 0.062 * s, 0.066 * s, sides=6 if hq else 4, color="gold_dark")
            mb.tube(elbow + (wrist - elbow) * 0.82, wrist + (wrist - elbow) * 0.08, 0.05 * s, 0.075 * s, sides=6 if hq else 4, color="cloth_white")

    # Western gunbelt with gold buckle and twin open revolver holsters on the hips
    with mb.bound_to("hips"):
        mb.lathe([(0.245 * w * s * g ** 0.3, 0.84 * s), (0.245 * w * s * g ** 0.3, 0.93 * s)], q["torso"], "leather_dark", smooth=False)
        mb.box((0, -0.235 * g * s, 0.885 * s), (0.092 * s, 0.02 * s, 0.076 * s), "gold")
        for sign in (1, -1):
            mb.tube((sign * 0.28 * w * s, -0.06 * g * s, 0.86 * s), (sign * 0.34 * w * s, -0.02 * g * s, 0.61 * s), 0.042 * s, 0.022 * s, sides=6 if hq else 4, color="leather_dark")
            if hq:
                mb.box((sign * 0.295 * w * s, -0.095 * g * s, 0.78 * s), (0.024 * s, 0.024 * s, 0.024 * s), "brass")

    # Spurred cowboy boots
    sc._boot_cuffs(ctx, "leather_dark", flare=1.28)
    for side in ("L", "R"):
        ankle = Vector(ctx.joints[f"foot.{side}"][0])
        with mb.bound_to(f"foot.{side}"):
            heel = Vector((ankle.x, 0.05 * s, 0.04 * s))
            mb.box(tuple(heel), (0.1 * s, 0.03 * s, 0.07 * s), "gold")
            if hq:
                mb.tube(heel + Vector((0, 0.01, 0.02)) * s, heel + Vector((0, 0.07, 0.03)) * s, 0.005 * s, sides=3, color="gold")
                mb.sphere(heel + Vector((0, 0.08, 0.03)) * s, (0.004 * s, 0.018 * s, 0.018 * s), 6, 3, "gold", smooth=False)


def vane_warlord(ctx):
    """Vane: Underworld Warlord — horned obsidian-and-iron crown-helm with glowing ember brow rune,
    spiked iron plate cuirass and pauldrons with ember trim, chest chain, crimson-lined abyss cape,
    ember-buckled warlord tassets, iron greaves, and dark scabbard."""
    sc = _sc()
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sc._vane_nape(ctx, helm=True)
    _vane_marks(ctx, sc)

    with mb.bound_to("head"):
        # Open-faced obsidian-and-iron warlord crown-helm leaving Vane's eyes, scar, and smirk clear
        mb.sphere(_at(ctx, 0, 0.03, 0.095), (0.228 * s, 0.232 * s, 0.185 * s), q["head_s"], 5 if hq else 3, "abyss", smooth=hq)
        # Jagged iron brow rim + glowing ember warlord rune at center brow
        mb.path(
            [_at(ctx, -0.195, -0.105, 0.105), _at(ctx, -0.11, -0.215, 0.115), _at(ctx, 0, -0.242, 0.095),
             _at(ctx, 0.11, -0.215, 0.115), _at(ctx, 0.195, -0.105, 0.105)],
            [0.018 * s] * 5, 5 if hq else 3, "iron_light",
        )
        mb.plate([_at(ctx, -0.045, -0.238, 0.12), _at(ctx, 0.045, -0.238, 0.12), _at(ctx, 0, -0.252, 0.22)], 0.012 * s, "ember")
        # Cheek plates and sweeping curved warlord horns
        for sign in (1, -1):
            mb.plate(
                [_at(ctx, sign * 0.19, -0.02, 0.08), _at(ctx, sign * 0.22, -0.115, 0.015),
                 _at(ctx, sign * 0.185, -0.145, -0.13), _at(ctx, sign * 0.17, 0.06, -0.10)],
                0.016 * s, "iron",
            )
            mb.path(
                [_at(ctx, sign * 0.18, -0.02, 0.14), _at(ctx, sign * 0.30, -0.06, 0.21),
                 _at(ctx, sign * 0.34, -0.12, 0.34), _at(ctx, sign * 0.26, -0.17, 0.45)],
                [0.046 * s, 0.036 * s, 0.022 * s, 0.004 * s], 6 if hq else 4, "enamel",
            )
            if hq:
                mb.tube(_at(ctx, sign * 0.18, -0.02, 0.14), _at(ctx, sign * 0.22, -0.035, 0.165), 0.05 * s, sides=6, color="iron_light")
        # Rear neck guard
        mb.plate([_at(ctx, -0.17, 0.17, 0.065), _at(ctx, 0.17, 0.17, 0.065), _at(ctx, 0.21, 0.27, -0.13), _at(ctx, -0.21, 0.27, -0.13)], 0.018 * s, "abyss")

    # Dark iron cuirass, ember trim, spiked pauldrons, iron chest chain, and crimson-lined abyss cape
    sc.cuirass(ctx, "iron", "ember")
    with mb.bound_to("chest"):
        mb.lathe([(0.165 * w * s, 1.35 * s), (0.18 * w * s, 1.42 * s)], q["limb"], "abyss", smooth=False, caps=(False, False))
        if hq:
            for sign in (1, -1):
                mb.tube((0, -0.205 * g * s, 1.12 * s), (sign * 0.16 * w * s, -0.18 * g * s, 1.29 * s), 0.011 * s, sides=4, color="ember")
    sc.pauldrons(ctx, "iron", True, "ember")
    sc.chain_wrap(ctx)
    sc.cape(ctx, "abyss", length=0.84, lining="gem_red")

    # Warlord belt, ember buckle, and dark spiked tassets
    with mb.bound_to("hips"):
        mb.lathe([(0.232 * w * s * g ** 0.3, 0.84 * s), (0.232 * w * s * g ** 0.3, 0.94 * s)], q["torso"], "leather_dark", smooth=False)
        mb.box((0, -0.228 * g * s, 0.89 * s), (0.086 * s, 0.022 * s, 0.072 * s), "ember")
        for sign in (1, -1):
            mb.plate(
                [(sign * 0.08 * w * s, -0.19 * g * s, 0.84 * s), (sign * 0.245 * w * s, -0.12 * g * s, 0.84 * s),
                 (sign * 0.275 * w * s, -0.14 * g * s, 0.59 * s), (sign * 0.09 * w * s, -0.21 * g * s, 0.59 * s)],
                0.018 * s, "abyss",
            )
            if hq:
                mb.tube((sign * 0.09 * w * s, -0.215 * g * s, 0.60 * s), (sign * 0.275 * w * s, -0.145 * g * s, 0.60 * s), 0.008 * s, sides=4, color="gem_red")

    _cuffs(ctx, "iron", start=0.38, flare=1.24)
    if hq:
        for side in ("L", "R"):
            elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
            r1 = 0.05 * s * g * ctx.hero.arm_bulk
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(elbow.lerp(wrist, 0.88), elbow.lerp(wrist, 0.98), r1 * 1.26, r1 * 1.28, sides=8, color="ember")
    _greaves(ctx, "iron", trim="ember")
    if hq:
        for side in ("L", "R"):
            knee = Vector(ctx.joints[f"shin.{side}"][0])
            with mb.bound_to(f"shin.{side}"):
                mb.sphere(knee + Vector((0, -0.082 * g * s, 0.02 * s)), (0.07 * s, 0.058 * s, 0.072 * s), 6, 3, "abyss", smooth=False)
                mb.tube(knee + Vector((0, -0.095 * g * s, 0.02 * s)), knee + Vector((0, -0.15 * g * s, 0.04 * s)), 0.02 * s, 0.003 * s, sides=4, color="iron_light")
    sc._scabbard(ctx, "abyss", "ember")


# ---- registration -------------------------------------------------------------------------------

STYLE_FEATURES = {
    fn.__name__: fn
    for fn in (
        rook_head, rook_vest, rook_armada, rook_foundry,
        lyra_tempest, lyra_starweaver,
        sable_masquerade, sable_ronin,
        thorne_alchemist, thorne_archmage,
        morrow_corsair, morrow_admiral,
        brill_whaler, brill_deck_boss,
        hask_ironclad, hask_privateer,
        wren_plague_doc, wren_gentleman,
        ivo_aether_mage, ivo_coil_runner, chad_vampire,
        roxanne_valkyrie, roxanne_syndicate,
        may_centurion, may_rebel,
        mirren_bombardier, mirren_pyro,
        odessa_machinist, odessa_matron,
        tobin_navigator, tobin_castaway,
        rue_gilded, rue_warden,
        vane_knight, vane_thief, vane_cowboy, vane_warlord,
    )
}


def register(features, cast, extra_clips, *, VANE_CLIPS, ROOK_CLIPS, LYRA_CLIPS, SABLE_CLIPS, IVO_CLIPS, MORROW_CLIPS, ROXANNE_CLIPS):
    sc = _sc()
    Hero = sc.Hero
    features.update(STYLE_FEATURES)

    cast.update({
        # 1. Rook
        "RookArmada": Hero(skin="skin_dark", hair="hair_black", top="navy", legs="enamel", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="enamel", scale=1.12, width=1.32, girth=1.28, arm_bulk=1.3, leg_bulk=1.2, mouth=False, iris="leather", brow_weight=0.05, eye_scale=0.86, nose=1.15, features=[("rook_armada",)]),
        "RookFoundry": Hero(skin="skin_dark", hair="hair_black", top="skin_dark", legs="cloth_brown", boots="leather_dark", belt="leather_dark", sleeve="skin_dark", forearm="skin_dark", scale=1.12, width=1.32, girth=1.28, arm_bulk=1.3, leg_bulk=1.2, mouth=False, iris="leather", brow_weight=0.05, eye_scale=0.86, nose=1.15, features=[("iron_arm", "L"), ("rook_foundry",)]),
        # 2. Lyra
        "LyraTempest": Hero(skin="skin_mid", hair="hair_brown", top="cloth_white", legs="navy", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="leather_dark", width=0.86, girth=0.82, iris="amber", brow=0, brow_weight=0.6, brow_arch=0.012, nose=0.65, mouth=False, eye_scale=1.08, features=[("lyra_tempest",)]),
        "LyraStarweaver": Hero(skin="skin_mid", hair="hair_brown", top="cloth_black", legs="cloth_black", boots="cloth_black", belt="gold", sleeve="faction_a", forearm="faction_a", glove="cloth_black", width=0.86, girth=0.82, iris="amber", brow=1, features=[("lyra_starweaver",)]),
        # 3. Sable
        "SableMasquerade": Hero(skin="skin_light", hair="hair_black", top="velvet", legs="cloth_black", boots="leather_dark", belt="gold", sleeve="velvet", forearm="velvet", glove="cloth_black", scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=0, iris="silver", features=[("sable_masquerade",)]),
        "SableRonin": Hero(mouth=False, skin="skin_light", hair="hair_black", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="cloth_black", glove="cloth_black", scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=1, iris="silver", features=[("sable_ronin",)]),
        # 4. Thorne
        "ThorneAlchemist": Hero(mouth=False, skin="enamel", hair="hair_gray", brow_color="hair_black", top="leather_dark", legs="cloth_black", boots="leather", belt="leather_dark", sleeve="leather_dark", forearm="leather_dark", glove="leather_dark", scale=1.06, brow=2, iris="faction_b", sclera="abyss", features=[("thorne_alchemist",)]),
        "ThorneArchmage": Hero(skin="enamel", hair="hair_white", brow_color="hair_black", top="abyss", legs="abyss", boots="cloth_black", belt="plasma", sleeve="abyss", forearm="abyss", glove="cloth_black", scale=1.06, brow=2, iris="plasma", sclera="abyss", features=[("thorne_archmage",)]),
        # 5. Morrow
        "MorrowCorsair": Hero(skin="skin_mid", hair="hair_black", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="gem_red", sleeve="cloth_white", forearm="cloth_white", glove="leather_dark", scale=1.05, width=0.88, girth=0.84, brow=0, iris="eye_dark", features=[("morrow_corsair",)]),
        "MorrowAdmiral": Hero(skin="skin_mid", hair="hair_black", top="navy", legs="enamel", boots="leather_dark", belt="gem_red", sleeve="enamel", forearm="enamel", glove="enamel", scale=1.05, width=0.88, girth=0.84, brow=1, iris="eye_dark", features=[("morrow_admiral",)]),
        # 6. Brill
        "BrillWhaler": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="rock", brow_color="rock_dark", top="rock_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", scale=0.95, width=1.3, girth=1.38, arm_bulk=1.25, leg_bulk=1.25, brow=0, brow_weight=1.5, brow_arch=0.012, nose=1.2, iris="leather_dark", lash_arch=0.012, features=[("brill_whaler",)]),
        "BrillDeckBoss": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="rock", brow_color="rock_dark", top="canvas", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="canvas", forearm="skin_mid", scale=0.95, width=1.3, girth=1.38, arm_bulk=1.25, leg_bulk=1.25, brow=0, brow_weight=1.5, brow_arch=0.012, nose=1.2, iris="leather_dark", lash_arch=0.012, features=[("brill_deck_boss",)]),
        # 7. Hask
        "HaskIronclad": Hero(skin="skin_mid", hair="rock_dark", top="iron", legs="cloth_black", boots="iron", belt="iron", sleeve="skin_mid", forearm="iron_light", scale=1.06, width=1.22, girth=1.12, arm_bulk=1.35, leg_bulk=1.12, brow=2, iris="steel", blind_eye=1, features=[("hask_ironclad",)]),
        "HaskPrivateer": Hero(skin="skin_mid", hair="rock_dark", top="leather_dark", legs="cloth_black", boots="leather_dark", belt="gem_red", sleeve="skin_mid", forearm="skin_mid", glove="leather_dark", scale=1.06, width=1.22, girth=1.12, arm_bulk=1.35, leg_bulk=1.12, brow=2, iris="steel", blind_eye=1, features=[("hask_privateer",)]),
        # 8. Wren
        "WrenPlagueDoc": Hero(mouth=False, skin="skin_light", hair="hair_black", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="leather_dark", forearm="leather_dark", glove="leather_dark", scale=1.1, width=0.86, girth=0.76, arm_bulk=0.72, leg_bulk=0.85, brow=0, iris="eye_dark", blind_eye=1, features=[("wren_plague_doc",)]),
        "WrenGentleman": Hero(skin="skin_light", hair="hair_gray", top="cloth_white", legs="cloth_black", boots="cloth_black", belt="gold", sleeve="faction_a", forearm="faction_a", glove="enamel", scale=1.1, width=0.86, girth=0.76, arm_bulk=0.72, leg_bulk=0.85, brow=0, iris="eye_dark", blind_eye=1, features=[("wren_gentleman",)]),
        # 9. Ivo
        "IvoAetherMage": Hero(mouth=False, scale=0.92, width=0.82, girth=0.78, skin="skin_light", hair="hair_brown", top="faction_a", legs="navy", boots="leather_dark", belt="gold", sleeve="faction_a", forearm="faction_a", glove="leather_dark", arm_bulk=1.08, leg_bulk=1.12, brow_weight=0.05, iris="gem_blue", eye_scale=1.15, features=[("ivo_aether_mage",)]),
        "IvoCoilRunner": Hero(mouth=False, scale=0.92, width=0.82, girth=0.78, skin="skin_light", hair="hair_brown", top="leather", legs="cloth_brown", boots="leather_dark", belt="leather_dark", sleeve="leather", forearm="leather", glove="leather_dark", arm_bulk=1.08, leg_bulk=1.12, brow_weight=0.05, iris="gem_blue", eye_scale=1.15, features=[("ivo_coil_runner",)]),
        "Chad": Hero(skin="skin_light", hair="hair_brown", brow_color="hair_black", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="silver", sleeve="cloth_black", forearm="cloth_black", glove="leather_dark", scale=1.04, width=1.02, girth=0.96, arm_bulk=1.06, leg_bulk=1.04, brow=1, iris="ember", eye_scale=1.08, features=[("chad_vampire",)]),
        # 10. Roxanne
        "RoxanneValkyrie": Hero(skin="skin_light", hair="hair_blond", iris="amber", top="enamel", legs="cloth_white", boots="gold", belt="gold", sleeve="enamel", forearm="gold", glove="enamel", width=0.92, girth=0.88, brow=1, features=[("roxanne_valkyrie",)]),
        "RoxanneSyndicate": Hero(skin="skin_light", hair="faction_b", iris="liftstone", top="cloth_black", legs="cloth_black", boots="cloth_black", belt="plasma", sleeve="cloth_black", forearm="cloth_black", glove="cloth_black", width=0.92, girth=0.88, brow=1, features=[("roxanne_syndicate",)]),
        # 11. May
        "MayCenturion": Hero(skin="skin_light", hair="hair_black", iris="amber", top="gold", legs="cloth_white", boots="gold", belt="gem_red", sleeve="gold", forearm="gold", glove="enamel", width=0.92, girth=0.88, arm_bulk=0.95, brow=1, features=[("may_centurion",)]),
        "MayRebel": Hero(skin="skin_light", hair="hair_black", iris="amber", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="gem_red", forearm="gem_red", glove="leather_dark", width=0.92, girth=0.88, arm_bulk=0.95, brow=1, features=[("may_rebel",)]),
        # 12. Mirren
        "MirrenBombardier": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_red", brow_color="wood_red", iris="leather", eye_scale=1.16, brow=0, brow_weight=0.85, brow_arch=0.018, nose=0.82, lash_arch=0.016, top="navy", legs="enamel", boots="leather_dark", belt="gold", sleeve="navy", forearm="navy", glove="enamel", scale=0.97, width=0.92, girth=0.88, arm_bulk=0.90, leg_bulk=0.94, features=[("mirren_bombardier",)]),
        "MirrenPyro": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_red", brow_color="wood_red", iris="leather", eye_scale=1.16, brow=0, brow_weight=0.85, brow_arch=0.018, nose=0.82, lash_arch=0.016, top="rock_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="rock_dark", forearm="rock_dark", glove="leather_dark", scale=0.97, width=0.92, girth=0.88, arm_bulk=0.90, leg_bulk=0.94, features=[("mirren_pyro",)]),
        # 13. Odessa
        "OdessaMachinist": Hero(mouth=False, scale=1.0, width=1.12, girth=1.14, skin="skin_dark", hair="hair_gray", brow_color="hair_gray", iris="leather_dark", top="faction_c", legs="storm", boots="leather_dark", belt="leather_dark", sleeve="faction_c", forearm="skin_dark", glove="leather", arm_bulk=1.05, leg_bulk=1.15, brow_weight=0.05, features=[("odessa_machinist",)]),
        "OdessaMatron": Hero(mouth=False, scale=1.0, width=1.12, girth=1.14, skin="skin_dark", hair="hair_gray", brow_color="hair_gray", iris="leather_dark", top="liftstone_dark", legs="liftstone_dark", boots="leather_dark", belt="leather", sleeve="liftstone_dark", forearm="liftstone_dark", arm_bulk=1.05, leg_bulk=1.15, brow_weight=0.05, features=[("odessa_matron",)]),
        # 14. Tobin
        "TobinNavigator": Hero(mouth=False, scale=1.08, width=0.95, girth=0.9, skin="skin_light", hair="hair_gray", iris="steel", top="faction_c", legs="navy", boots="leather_dark", belt="gold", sleeve="faction_c", forearm="faction_c", arm_bulk=1.1, leg_bulk=0.95, brow_weight=0.05, features=[("tobin_navigator",)]),
        "TobinCastaway": Hero(mouth=False, scale=1.08, width=0.95, girth=0.9, skin="skin_light", hair="hair_gray", iris="steel", top="rock_dark", legs="cloth_brown", boots="leather_dark", belt="rust", sleeve="skin_light", forearm="skin_light", arm_bulk=1.1, leg_bulk=0.95, brow_weight=0.05, features=[("tobin_castaway",)]),
        # 15. Rue
        "RueGilded": Hero(mouth=False, skin="faction_a", hair="hair_brown", brow_color="hair_black", top="canvas", legs="velvet", boots="leather_dark", belt="faction_b", sleeve="canvas", forearm="canvas", scale=0.52, width=1.16, girth=1.26, arm_bulk=0.96, leg_bulk=1.04, brow=-1, iris="hair_brown", eye_scale=1.22, features=[("rue_gilded",)]),
        "RueWarden": Hero(mouth=False, skin="faction_a", hair="hair_brown", brow_color="hair_black", top="canvas", legs="cloth_brown", boots="leather", belt="leather", sleeve="canvas", forearm="canvas", scale=0.52, width=1.16, girth=1.26, arm_bulk=0.96, leg_bulk=1.04, brow=-1, iris="hair_brown", eye_scale=1.22, features=[("rue_warden",)]),
        # 16. Vane (Store Wardrobe)
        "VaneKnight": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light", brow_color="hair_brown", iris="toxic_dark", top="silver", legs="cloth_black", boots="silver", belt="leather_dark", sleeve="silver", forearm="silver", glove="silver", width=0.96, girth=0.88, arm_bulk=0.95, features=[("vane_knight",)]),
        "VaneThief": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light", brow_color="hair_brown", iris="toxic_dark", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="leather_dark", glove="leather_dark", width=0.96, girth=0.88, arm_bulk=0.95, features=[("vane_thief",)]),
        "VaneCowboy": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light", brow_color="hair_brown", iris="toxic_dark", top="gold_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="faction_a", forearm="faction_a", glove="leather_dark", width=0.96, girth=0.88, arm_bulk=0.95, features=[("vane_cowboy",)]),
        "VaneWarlord": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light", brow_color="hair_brown", iris="ember", brow=2, top="iron", legs="cloth_black", boots="iron", belt="leather_dark", sleeve="iron", forearm="iron", glove="abyss", width=0.96, girth=0.88, arm_bulk=0.95, features=[("vane_warlord",)]),
    })

    extra_clips["VaneKnight"] = VANE_CLIPS
    extra_clips["VaneThief"] = VANE_CLIPS
    extra_clips["VaneCowboy"] = VANE_CLIPS
    extra_clips["VaneWarlord"] = VANE_CLIPS
    extra_clips["RookArmada"] = ROOK_CLIPS
    extra_clips["RookFoundry"] = ROOK_CLIPS
    extra_clips["LyraTempest"] = LYRA_CLIPS
    extra_clips["LyraStarweaver"] = LYRA_CLIPS
    extra_clips["SableMasquerade"] = SABLE_CLIPS
    extra_clips["SableRonin"] = SABLE_CLIPS
    extra_clips["IvoAetherMage"] = IVO_CLIPS
    extra_clips["IvoCoilRunner"] = IVO_CLIPS
    extra_clips["Chad"] = IVO_CLIPS
    extra_clips["MorrowCorsair"] = MORROW_CLIPS
    extra_clips["MorrowAdmiral"] = MORROW_CLIPS
    extra_clips["RoxanneValkyrie"] = ROXANNE_CLIPS
    extra_clips["RoxanneSyndicate"] = ROXANNE_CLIPS
    extra_clips["MayCenturion"] = ROXANNE_CLIPS
    extra_clips["MayRebel"] = ROXANNE_CLIPS
