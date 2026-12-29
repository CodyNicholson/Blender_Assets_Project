"""Shattered Skies cast. Same skeleton and clips as the base crew, so every character can use every
animation, but each one is built to be recognised by silhouette alone at phone size.

A character is a Hero: body proportions plus an ordered list of (feature, *args) entries. Features
are small mesh functions bound to the bone they should follow.
"""
import contextlib
import dataclasses
import math
from dataclasses import dataclass, field

from mathutils import Matrix, Vector

import characters as base


@dataclass
class Hero:
    scale: float = 1.0
    width: float = 1.0
    girth: float = 1.0
    skin: str = "skin_mid"
    hair: str = "hair_brown"
    top: str = "cloth_white"
    legs: str = "cloth_brown"
    boots: str = "leather_dark"
    belt: str = "leather"
    sleeve: str = None  # Upper arm; None uses top.
    forearm: str = None  # None uses sleeve.
    glove: str = None  # None shows bare hands.
    brow: int = 0  # >0 angry, <0 worried.
    arm_bulk: float = 1.0  # Thicker arms than the body's girth alone gives.
    leg_bulk: float = 1.0
    mouth: bool = True  # False when a mask covers it.
    iris: str = None  # A coloured iris for characters whose eyes are the point. None uses plain dark pupils.
    lq_iris: bool = True  # False when the outfit draws its own LQ eyes, so the plain iris blocks are left out.
    sclera: str = "eye_white"
    eye_scale: float = 1.0  # Bigger for characters whose eyes carry the expression. Above 1 adds a dilated pupil.
    singed_brow: int = 0  # 1 or -1: that side's brow is half burnt away. 1 is the character's left.
    blind_eye: int = 0  # 1 or -1: that side's eye is milky and blind, no pupil. 1 is the character's left.
    brow_color: str = None  # Brows darker than the hair. None uses the hair colour.
    brow_weight: float = 1.0  # Brow thickness; below 1 for finer brows.
    brow_arch: float = 0.0  # Lifts the middle of each brow into an arch (head-relative metres).
    lash_arch: float = 0.0  # Curves the upper lash line up over the pupil (head-relative metres), for bright, open eyes.
    nose: float = 1.0  # Nose size.
    body: str = "human"  # "skeleton" draws bare bones in the skin colour in place of the body, head and hands.
    head_shape: tuple = None  # (x, y, z) stretch of the head and face, for a longer or narrower skull. None leaves it alone.
    features: list = field(default_factory=list)


class Ctx:
    def __init__(self, mb, hero, joints, hq, q):
        self.mb, self.hero, self.joints, self.hq, self.q = mb, hero, joints, hq, q
        self.s, self.w, self.g = hero.scale, hero.width, hero.girth
        self.centre = Vector((0, 0, 1.56 * self.s))


def _at(ctx, x, y, z):
    return ctx.centre + Vector((x, y, z)) * ctx.s


def _head_stretch(ctx):
    """Applies hero.head_shape to everything built inside it, so a feature's face parts match the stretched head."""
    if not ctx.hero.head_shape:
        return contextlib.nullcontext()
    x, y, z = ctx.hero.head_shape
    # Most of the extra height goes upwards, clear of the collar.
    return ctx.mb.xf(Matrix.Translation(_at(ctx, 0, 0, 0.12 * (z - 1))) @ Matrix.Diagonal((x, y, z, 1.0)) @ Matrix.Translation(-ctx.centre))


def _body_ring(ctx, rx, ry, z, sides):
    s, w, g = ctx.s, ctx.w, ctx.g
    ring = []
    for j in range(sides):
        a = 2 * math.pi * (j + 0.5) / sides
        ring.append((rx * w * s * math.cos(a), ry * g * s * math.sin(a), z * s))
    return ring


# ---- face and hair --------------------------------------------------------------------------

def hair_cap(ctx, _color=None):
    h = ctx.hq
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.04, 0.06), 0.208 * ctx.s, ctx.q["head_s"], ctx.q["head_r"], ctx.hero.hair, smooth=h)


def hair_wild(ctx):
    """Vane: swept-back shards, the shape of someone always in the wind."""
    hair_cap(ctx)
    n = 7 if ctx.hq else 3
    with ctx.mb.bound_to("head"):
        for i in range(n):
            a = -1.15 + 2.3 * (i / max(1, n - 1))
            x, z = 0.17 * math.sin(a), 0.17 * math.cos(a) + 0.1
            ctx.mb.plate([_at(ctx, x - 0.06, -0.02, z), _at(ctx, x + 0.06, -0.02, z), _at(ctx, x * 1.35, 0.34, z + 0.09)], 0.05 * ctx.s, ctx.hero.hair)


def hair_long(ctx, length=0.42):
    hair_cap(ctx)
    with ctx.mb.bound_to("chest"):
        rows = [(0.17, 0.0), (0.2, -0.2), (0.17, -length)]
        sides = 8 if ctx.hq else 4
        rings = []
        for rx, dz in rows:
            ring = []
            for j in range(sides):
                a = math.pi * j / (sides - 1)
                ring.append(_at(ctx, rx * math.cos(a), 0.11 + 0.1 * math.sin(a), dz))
            rings.append(ring)
        ctx.mb.loft(rings, ctx.hero.hair, smooth=ctx.hq)


def hair_braid(ctx):
    """Lyra: one long braid over the shoulder. Bound to the chest, so it doesn't clip when she turns."""
    hair_cap(ctx)
    points = [_at(ctx, 0.16, 0.06, -0.02), _at(ctx, 0.21, 0.02, -0.13), _at(ctx, 0.25, -0.03, -0.26), _at(ctx, 0.27, -0.08, -0.38), _at(ctx, 0.27, -0.11, -0.5), _at(ctx, 0.26, -0.13, -0.6)]
    with ctx.mb.bound_to("chest"):
        # Separate plaits, so it reads as a braid and not as one long blade.
        charm = _at(ctx, 0.26, -0.135, -0.68)
        ctx.mb.path(points + [charm], [0.026 * ctx.s] * (len(points) + 1), 4, ctx.hero.hair)  # The core that holds it together.
        for k, at in enumerate(points if ctx.hq else points[::2]):
            size = (0.058 - 0.005 * k * (1 if ctx.hq else 2)) * ctx.s
            ctx.mb.sphere(at, (size, size, size * 1.35), 6 if ctx.hq else 4, 3, ctx.hero.hair, smooth=False)
        ctx.mb.sphere(charm, 0.03 * ctx.s, 6 if ctx.hq else 4, 3, "gold", smooth=False)


def hair_ponytail(ctx):
    hair_cap(ctx)
    with ctx.mb.bound_to("head"):
        ctx.mb.path([_at(ctx, 0, 0.2, 0.09), _at(ctx, 0, 0.33, 0.05), _at(ctx, 0, 0.34, -0.2), _at(ctx, 0, 0.3, -0.34)], [0.05 * ctx.s, 0.06 * ctx.s, 0.05 * ctx.s, 0.012 * ctx.s], 6 if ctx.hq else 3, ctx.hero.hair)


def hair_slick(ctx):
    """Morrow: neat and combed back, with a sharp widow's peak."""
    hair_cap(ctx)
    with ctx.mb.bound_to("head"):
        ctx.mb.plate([_at(ctx, -0.1, -0.164, 0.12), _at(ctx, 0.1, -0.164, 0.12), _at(ctx, 0, -0.186, 0.05)], 0.025 * ctx.s, ctx.hero.hair)


def hair_side_shave(ctx, mirrored=False):
    """Vex & Vesper: mirrored undercuts so the twins read as a pair but never as one."""
    sign = -1 if mirrored else 1
    hair_cap(ctx)
    with ctx.mb.bound_to("head"):
        ctx.mb.path([_at(ctx, sign * 0.1, 0.0, 0.2), _at(ctx, sign * 0.23, 0.02, 0.1), _at(ctx, sign * 0.27, -0.02, -0.13), _at(ctx, sign * 0.24, -0.04, -0.32)], [0.06 * ctx.s, 0.08 * ctx.s, 0.06 * ctx.s, 0.012 * ctx.s], 6 if ctx.hq else 3, ctx.hero.hair)


def hair_multicolor_corsair(ctx):
    """Roxanne: multi-colored corsair hair with side undercut, swept crest, and teal/magenta streaks echoing Vex and Vesper."""
    hair_cap(ctx)
    with ctx.mb.bound_to("head"):
        ctx.mb.path([_at(ctx, 0.08, 0.02, 0.2), _at(ctx, 0.18, 0.04, 0.1), _at(ctx, 0.22, -0.02, -0.1), _at(ctx, 0.18, -0.04, -0.26)], [0.06 * ctx.s, 0.07 * ctx.s, 0.05 * ctx.s, 0.012 * ctx.s], 6 if ctx.hq else 3, "faction_b")
        ctx.mb.path([_at(ctx, -0.02, 0.05, 0.2), _at(ctx, 0.12, 0.08, 0.12), _at(ctx, 0.16, 0.02, -0.08)], [0.045 * ctx.s, 0.05 * ctx.s, 0.015 * ctx.s], 5 if ctx.hq else 3, "faction_a")
        if ctx.hq:
            ctx.mb.plate([_at(ctx, -0.08, -0.16, 0.14), _at(ctx, 0.04, -0.16, 0.15), _at(ctx, -0.02, -0.19, 0.04)], 0.025 * ctx.s, "faction_b")
            ctx.mb.plate([_at(ctx, 0.02, -0.16, 0.15), _at(ctx, 0.12, -0.15, 0.12), _at(ctx, 0.08, -0.18, 0.02)], 0.022 * ctx.s, "faction_a")
            ctx.mb.path([_at(ctx, 0.19, -0.06, 0.02), _at(ctx, 0.22, -0.08, -0.15), _at(ctx, 0.2, -0.09, -0.32)], [0.025 * ctx.s, 0.02 * ctx.s, 0.01 * ctx.s], 4, "hair_black")



def hair_gray_sides(ctx):
    """Thorne: wispy mad-scientist tufts around a bald crown."""
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            ctx.mb.sphere(_at(ctx, sign * 0.2, 0.04, 0.03), (0.07 * ctx.s, 0.1 * ctx.s, 0.09 * ctx.s), 6 if ctx.hq else 4, 3, ctx.hero.hair, smooth=False)
        if ctx.hq:
            for sign in (1, -1):
                ctx.mb.plate([_at(ctx, sign * 0.21, 0.08, 0.1), _at(ctx, sign * 0.3, 0.1, 0.19), _at(ctx, sign * 0.24, 0.0, 0.12)], 0.03 * ctx.s, ctx.hero.hair)


def beard_full(ctx, length=0.33):
    with ctx.mb.bound_to("head"):
        pts = [(-0.14, -0.1, -0.06), (0.14, -0.1, -0.06), (0.11, -0.16, -length * 0.72), (0, -0.19, -length), (-0.11, -0.16, -length * 0.72)]
        ctx.mb.plate([_at(ctx, *p) for p in pts], 0.09 * ctx.s, ctx.hero.hair)


def goatee(ctx):
    with ctx.mb.bound_to("head"):
        ctx.mb.plate([_at(ctx, -0.04, -0.17, -0.13), _at(ctx, 0.04, -0.17, -0.13), _at(ctx, 0, -0.17, -0.27)], 0.04 * ctx.s, ctx.hero.hair)


def moustache(ctx):
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            ctx.mb.plate([_at(ctx, 0.0, -0.21, -0.07), _at(ctx, sign * 0.1, -0.2, -0.1), _at(ctx, sign * 0.04, -0.21, -0.11)], 0.024 * ctx.s, ctx.hero.hair)


def eyepatch(ctx, side=1):
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, side * 0.075, -0.195, 0.03), (0.055 * ctx.s, 0.022 * ctx.s, 0.05 * ctx.s), 6 if ctx.hq else 4, 2, "cloth_black", smooth=False)
        if ctx.hq:
            ctx.mb.tube(_at(ctx, side * 0.11, -0.17, 0.07), _at(ctx, -side * 0.19, -0.06, 0.09), 0.008, sides=3, color="cloth_black")


def scar(ctx, side=-1):
    if not ctx.hq:
        return
    with ctx.mb.bound_to("head"):
        ctx.mb.tube(_at(ctx, side * 0.085, -0.19, 0.09), _at(ctx, side * 0.1, -0.175, -0.05), 0.007, sides=3, color="gem_red")


def spectacles(ctx):
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            place = Matrix.Translation(_at(ctx, sign * 0.075, -0.205, 0.03)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            with ctx.mb.xf(place):
                ctx.mb.lathe([(0.046 * ctx.s, -0.008), (0.046 * ctx.s, 0.008)], 8 if ctx.hq else 4, "brass", smooth=False)
        if ctx.hq:
            ctx.mb.tube(_at(ctx, -0.03, -0.205, 0.03), _at(ctx, 0.03, -0.205, 0.03), 0.006, sides=3, color="brass")


def goggles_up(ctx, lens="brass"):
    """Pushed up on the forehead: the sky-crew look."""
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            place = Matrix.Translation(_at(ctx, sign * 0.075, -0.15, 0.16)) @ Matrix.Rotation(math.radians(66), 4, "X")
            with ctx.mb.xf(place):
                ctx.mb.lathe([(0.052 * ctx.s, -0.022), (0.052 * ctx.s, 0.022)], 6 if ctx.hq else 4, "leather_dark", smooth=False)
                if ctx.hq:
                    ctx.mb.lathe([(0.036 * ctx.s, -0.026), (0.036 * ctx.s, -0.02)], 6, lens, smooth=False)


def face_mask(ctx, color="cloth_black"):
    """Sable: wrapped to the eyes."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, -0.012, -0.075), (0.185 * ctx.s, 0.195 * ctx.s, 0.13 * ctx.s), ctx.q["head_s"], 4 if ctx.hq else 3, color, smooth=ctx.hq)


def hood(ctx, color="cloth_black"):
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.055, 0.03), (0.245 * ctx.s, 0.245 * ctx.s, 0.26 * ctx.s), ctx.q["head_s"], ctx.q["head_r"], color, smooth=ctx.hq)
        ctx.mb.plate([_at(ctx, -0.1, 0.2, 0.1), _at(ctx, 0.1, 0.2, 0.1), _at(ctx, 0, 0.38, -0.17)], 0.05 * ctx.s, color)
    with ctx.mb.bound_to("chest"):
        ctx.mb.lathe([(0.22 * ctx.s, 1.24 * ctx.s), (0.17 * ctx.s, 1.4 * ctx.s)], ctx.q["torso"], color, smooth=False)


def _cloth_sheet(ctx, rows, us, wall, paint, pad=0.014):
    """Like _draped, but the columns sit where us says: fractions of the way round from one front edge to the other, so a
    border can be narrow and a fold wide. rows run from the top: (half-width, front depth, back depth, z, bone, opening each
    side of the front, fold depth). paint(row, column, side) names a swatch. Returns the outer points, row by row."""
    import character_styles as cs
    mb, s, lift, n = ctx.mb, ctx.s, 0.0 if ctx.hq else pad, len(us)
    wall *= 1.0 if ctx.hq else 1.8  # LQ's big twisted facets would let the lining through.
    rings, bones, outside = [], [], []
    for rx, front, back, z, bone, start, fold in rows:
        turns = [start + (360 - 2 * start) * u for u in us]

        def arc(cut):
            out = []
            for k, turn in enumerate(turns):
                a = math.radians(turn)
                r = lift - cut + (fold if k % 2 == 0 else -fold)
                out.append(Vector(((rx + r) * math.sin(a), -((front if math.cos(a) > 0 else back) + r) * math.cos(a), z)) * s)
            return out
        outside.append(arc(0.0))
        rings.append(("hips", outside[-1] + arc(wall)[::-1]))
        side = [bone(a) if callable(bone) else bone for a in turns]
        bones += side + side[::-1]
    first = len(mb.verts)
    cs._rook_solid(mb, rings, lambda i, j: paint(i, min(j, 2 * n - 2 - j), "out" if j < n - 1 else "in" if n <= j < 2 * n - 1 else "edge"))
    mb.vert_bones[first:first + len(bones)] = bones
    return outside


def _mantle_bone(turn):
    """Which bone each part of a short mantle follows: the arms at the sides, the chest in front and behind."""
    return "upper_arm.L" if 56 < turn < 126 else "upper_arm.R" if 234 < turn < 304 else "chest"


def sorcerer_amulet(ctx):
    """Thorne: a glowing green stone in a dark claw setting on a black cord, the only bright thing he wears."""
    s, mb, hq = ctx.s, ctx.mb, ctx.hq
    at = Vector((0, -0.232, 1.165)) * s
    with mb.bound_to("chest"):
        for sign in (1, -1):
            cord = [Vector((sign * 0.105, -0.15, 1.352)) * s, Vector((sign * 0.07, -0.214, 1.255)) * s, at + Vector((sign * 0.012, 0, 0.05)) * s]
            _wire(ctx, cord if hq else cord[::2], 0.0075 if hq else 0.01, "faction_c", (0, -1, 0))
        with mb.xf(_scrap_facing(ctx, at, (0, -1, 0.05)) @ Matrix.Diagonal((1, 1.35, 1, 1))):
            mb.lathe([(0.05, -0.03), (0.054, 0.0), (0.036, 0.012)] if hq else [(0.056, -0.03), (0.05, 0.004)], 8 if hq else 6, "iron_light", smooth=False)
            mb.lathe([(0.037, 0.0), (0.034, 0.018), (0.012, 0.034)] if hq else [(0.04, 0.0), (0.02, 0.03)], 6 if hq else 5, "faction_b", smooth=False)
            for turn in (45, 135, 225, 315) if hq else ():
                a = math.radians(turn)
                mb.path([(0.052 * math.cos(a), 0.052 * math.sin(a), 0.0), (0.04 * math.cos(a), 0.04 * math.sin(a), 0.024), (0.026 * math.cos(a), 0.026 * math.sin(a), 0.03)], [0.007, 0.006, 0.002], 3, "iron")


def sorcerer_cowl(ctx):
    """Thorne's hood, from his portrait: deep and pointed, leaning out over his brow, its lining nearly black, with a thin
    violet edge just inside. The bottom runs down under his mantle and follows his chest, so it creases as he turns his head."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    # Each row runs from the bottom of one side up to the peak: (x, y, z).
    rim = [(0.15, -0.212, -0.33), (0.186, -0.224, -0.24), (0.207, -0.23, -0.12), (0.21, -0.236, -0.01), (0.189, -0.25, 0.09), (0.138, -0.272, 0.162), (0.068, -0.292, 0.206), (0, -0.306, 0.23)]
    brow = [(0.2, -0.13, -0.33), (0.24, -0.11, -0.24), (0.262, -0.08, -0.12), (0.264, -0.07, 0.0), (0.246, -0.075, 0.12), (0.184, -0.085, 0.232), (0.088, -0.095, 0.31), (0, -0.105, 0.35)]
    crown = [(0.225, 0.08, -0.33), (0.256, 0.09, -0.24), (0.268, 0.1, -0.12), (0.262, 0.105, 0.0), (0.234, 0.105, 0.12), (0.17, 0.095, 0.22), (0.085, 0.085, 0.29), (0, 0.075, 0.325)]
    back = [(0.17, 0.21, -0.33), (0.182, 0.228, -0.24), (0.186, 0.238, -0.12), (0.18, 0.236, 0.0), (0.155, 0.224, 0.1), (0.108, 0.206, 0.172), (0.055, 0.19, 0.218), (0, 0.18, 0.24)]
    seam = [(0, y, z) for y, z in ((0.25, -0.33), (0.272, -0.24), (0.282, -0.12), (0.275, 0.0), (0.262, 0.07), (0.248, 0.12), (0.236, 0.155), (0.226, 0.172))]
    deep = [(x * (0.93 if hq else 0.84), y * 0.2, z * (0.92 if hq else 0.84) if z > 0 else z) for x, y, z in brow]
    violet = [(x * 0.87, y + 0.034, z * 0.9 if z > 0 else z) for x, y, z in rim]
    edge = [(x * 0.91, y - 0.002, z * 0.93 if z > 0 else z) for x, y, z in rim]
    rows = [rim, brow, crown, back, seam, deep, violet, edge] if hq else [rim, brow, back, seam, deep, violet, edge]
    if not hq:
        rows = [[row[i] for i in (0, 2, 4, 6, 7)] for row in rows]
    count, outer = len(rows), rows.index(seam) if hq else 3
    half = [[_at(ctx, *row[k]) for row in rows] for k in range(len(rim) if hq else 5)]
    other = [[_at(ctx, -row[k][0], row[k][1], row[k][2]) for row in rows] for k in range((len(rim) if hq else 5) - 1)]
    first = len(mb.verts)
    with mb.bound_to("head"):
        mb.loft(half + other[::-1], lambda _i, j: "cloth_black" if j < outer or j == count - 1 else "faction_a" if j == count - 2 else "faction_c")
    cs._rebind(mb, first, lambda q: "chest" if q.z < ctx.centre.z - 0.2 * s else None)
    if hq:  # Its stitched hem.
        first, run = len(mb.verts), rim + [(-x, y, z) for x, y, z in rim[-2::-1]]
        with mb.bound_to("head"):
            _wire(ctx, [_at(ctx, x * 1.02, y - 0.002, z + 0.004) for x, y, z in run], 0.0068, "iron", (0, -1, 0))
        cs._rebind(mb, first, lambda q: "chest" if q.z < ctx.centre.z - 0.2 * s else None)


def sorcerer_face(ctx):
    """Thorne's face, from his portrait: ashen and gaunt, with sharp cheekbones over hollow cheeks, a long straight nose, thin
    closed lips, no brows, and bright green eyes sunk in dark sockets."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, shade, deep = ctx.hero.skin, "iron_light", "rock_dark"
    mb.plain = set(mb.plain) | {skin, shade, deep, "hair_black"}
    with _head_stretch(ctx), mb.bound_to("head"):
        for sign in (1, -1):
            if hq:
                # The socket, darkest above the eye; the hollow under the cheekbone; and the cheekbone itself.
                _cr_sheet(ctx, [[_on_skull(ctx, sign * x, a, 0.0045), _on_skull(ctx, sign * x, b, 0.0035)] for x, a, b in ((0.024, 0.066, 0.012), (0.055, 0.08, -0.004), (0.095, 0.08, -0.004), (0.132, 0.062, 0.016))], deep, 0.02)
                mb.path([_on_skull(ctx, sign * x, z, 0.012) for x, z in ((0.03, 0.058), (0.078, 0.066), (0.126, 0.052))], [0.006 * s, 0.012 * s, 0.005 * s], 3, "hair_black")
                mb.path([_on_skull(ctx, sign * x, z, -0.017) for x, z in ((0.05, -0.03), (0.1, -0.03), (0.145, -0.012), (0.176, 0.016))], [0.01 * s, 0.026 * s, 0.026 * s, 0.01 * s], 6, skin, smooth=True)
                _cr_sheet(ctx, [[_on_skull(ctx, sign * x, a, 0.004), _on_skull(ctx, sign * x, b, 0.004)] for x, a, b in ((0.084, -0.074, -0.084), (0.108, -0.06, -0.1), (0.134, -0.05, -0.086), (0.152, -0.038, -0.05))], shade, 0.02)
                for line in (((0.03, -0.045), (0.05, -0.075), (0.058, -0.108)), ((0.014, 0.07), (0.019, 0.092), (0.014, 0.12)), ((0.012, 0.142), (0.045, 0.138), (0.082, 0.126)), ((0.04, -0.012), (0.075, -0.022), (0.112, -0.012))):
                    mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in line], [0.0012 * s, 0.0042 * s, 0.0012 * s], 3, deep)
            else:
                _cr_sheet(ctx, [[_on_skull(ctx, sign * x, a, 0.012), _on_skull(ctx, sign * x, b, 0.012)] for x, a, b in ((0.022, 0.07, 0.0), (0.075, 0.086, -0.012), (0.136, 0.064, 0.006))], deep, 0.03)
                _head_patch(ctx, [(sign * az, a, b) for az, a, b in ((30, -0.07, -0.084), (52, -0.045, -0.09))], shade, 0.004, 0.02)
                rings = [[_at(ctx, sign * x + a * w, y, 0.034 + b * h) for a, b in ((-1, -0.8), (1, -0.8), (1, 1), (-1, 1))] for x, w, h, y in ((0.077, 0.036, 0.022, -0.16), (0.077, 0.034, 0.02, -0.207))]
                mb.loft(rings, "faction_b", caps=(False, True))
                c, w, h = sign * 0.073, 0.0085, 0.016
                mb.loft([[_at(ctx, c - w, -0.2085, 0.036 - h), _at(ctx, c + w, -0.2085, 0.036 - h)], [_at(ctx, c - w, -0.2085, 0.036 + h), _at(ctx, c + w, -0.2085, 0.036 + h)]], "eye_dark", caps=(False, False), closed=False)
        if hq:
            nose = [(0.085, -0.18, 0.015, 0.008), (0.035, -0.196, 0.013, 0.016), (-0.025, -0.214, 0.017, 0.024), (-0.05, -0.22, 0.024, 0.024), (-0.063, -0.197, 0.021, 0.01)]
        else:
            nose = [(0.09, -0.18, 0.012, 0.01), (-0.045, -0.222, 0.024, 0.03), (-0.062, -0.19, 0.02, 0.01)]
        mb.loft([[_at(ctx, 0, y - d * 0.5, z), _at(ctx, w, y + d * 0.5, z), _at(ctx, 0, y + d + 0.012, z), _at(ctx, -w, y + d * 0.5, z)] for z, y, w, d in nose], skin)
        if hq:
            _closed_lips(ctx, ((-0.054, -0.114, -0.119), (-0.022, -0.103, -0.126), (0.0, -0.106, -0.129), (0.022, -0.103, -0.126), (0.054, -0.114, -0.119)), ((-0.06, -0.12), (-0.022, -0.1135), (0.022, -0.1135), (0.06, -0.12)), shade)
        else:
            _armada_mouth(ctx, ((-0.052, -0.11, -0.12), (0.0, -0.104, -0.118), (0.052, -0.11, -0.12)), deep, 0.01)


def sorcerer_hood(ctx, lining="faction_a", shell="cloth_black"):
    """Thorne: a deep cowl, open at the face. A thick shell, so the opening has a purple-lined edge."""
    s, mb = ctx.s, ctx.mb
    # Height from the head's centre, half-width, half-depth, and half-angle of the opening at that height.
    rows = [(-0.34, 0.2, 0.21, 6), (-0.27, 0.215, 0.225, 18), (-0.2, 0.24, 0.25, 40), (-0.08, 0.255, 0.265, 46), (0.04, 0.26, 0.27, 46),
            (0.13, 0.25, 0.26, 38), (0.2, 0.22, 0.235, 16), (0.27, 0.16, 0.175, 8), (0.31, 0.06, 0.08, 6)]
    if not ctx.hq:
        rows = [rows[i] for i in (0, 2, 3, 5, 6, 8)]
    points = 11 if ctx.hq else 7
    wall = 0.022
    centre_y = 0.03

    def arc(rx, ry, z, opening, backward):
        out = []
        for k in range(points):
            u = k / (points - 1)
            a = math.radians(270 + opening + (360 - 2 * opening) * u)
            out.append(_at(ctx, rx * math.cos(a), centre_y + ry * math.sin(a), z))
        return out[::-1] if backward else out

    rings = []
    for z, rx, ry, opening in rows:
        ring = arc(rx, ry, z, opening, False) + arc(max(0.02, rx - wall), max(0.02, ry - wall), z, opening, True)
        rings.append([tuple(p) for p in ring])
    outer_faces = points - 1

    with mb.bound_to("head"):
        mb.loft(rings, lambda _i, j: shell if j < outer_faces else lining, smooth=False)
    with mb.bound_to("chest"):
        # A mantle where the cowl falls onto the shoulders, following the body rather than a circle.
        sides = ctx.q["torso"]
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.335, 0.205, 1.25), (0.25, 0.175, 1.36), (0.15, 0.135, 1.46))], shell, smooth=ctx.hq)


def sorcerer_robe(ctx):
    """Thorne: a black robe to the floor, falling in deep folds, and a wide mantle over both shoulders. Between the mantle's edges
    he wears a tall collar and front panels of very dark green, worked all over with fine, paler swirls."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    black, fold, dark, green, swirl = "cloth_black", "hair_black", "faction_c", "cloth_green", "glass"
    mb.plain = set(mb.plain) | {black, fold, green, "faction_a", "faction_c", "leather_dark"}
    _shed(ctx, ("chest", "spine", "neck", "upper_arm.L", "upper_arm.R"))
    for side in ("L", "R"):  # The arms start just under the mantle, so their square tops never show through.
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.074, 0.05), (0.07, 0.3)], black, lq=(0.09, 0.3, 0.076, 0.076))
    _under_belt(ctx)
    hidden = _under_hair(ctx, -0.3)
    _shed(ctx, ("head",), lambda q: hidden(q) or q.z < ctx.centre.z - 0.19 * s)
    chest = [(0.222, 0.168, 1.045), (0.258, 0.186, 1.17), (0.29, 0.178, 1.27), (0.24, 0.14, 1.335), (0.11, 0.108, 1.392)]
    upper = _armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], black)
    lower = _armada_shell(ctx, "spine", [(0.208, 0.162, 0.9), (0.226, 0.172, 1.12)], black)

    # ---- the green panels and the collar.
    up = 0.0 if hq else 0.008

    def panel(_i, j):  # Nearly black, with a green border down the outer side.
        return green if j == (2 if hq else 1) else dark
    for sign in (1, -1):
        rows = [(1.352, 5, 40), (1.27, 3, 31), (1.16, 2, 27), (1.05, 2, 25)]
        cs._laid(ctx, "chest", upper, [(z, sign * a, sign * b) for z, a, b in (rows if hq else [*rows[:2], rows[3]])], 4 if hq else 3, panel, 0.013 + up)
        cs._laid(ctx, "spine", lower, [(1.09, sign * 2, sign * 25), (0.92, sign * 2, sign * 23)], 3 if hq else 2, (lambda _i, j: green if j == 1 else dark) if hq else dark, 0.011 + up)
        if hq:
            at, out = lower(sign * 13, 1.0, 0.014)
            with mb.bound_to("spine"):
                _filigree(ctx, at, out, [(0, 0, 0.027, -90, -sign)], 0.0055, 7, swirl)
        with mb.bound_to("chest"):
            if hq:
                _wire(ctx, [upper(sign * a, z, 0.015)[0] for z, a, _b in rows], 0.0055, swirl, (0, -1, 0))
                for z, az, r, start, flip in ((1.305, 21, 0.029, 80, 1), (1.225, 19, 0.027, -100, -1), (1.13, 16, 0.023, 90, 1)):
                    at, out = upper(sign * az, z, 0.016)
                    _filigree(ctx, at, out, [(0, 0, r, start if sign > 0 else 180 - start, flip * sign)], 0.0052, 7, swirl)
            else:
                for z, az, start, flip in ((1.285, 17, 90, 1), (1.12, 14, -90, -1)):
                    at, out = upper(sign * az, z, 0.028)
                    _filigree(ctx, at, out, [(0, 0, 0.042, start if sign > 0 else 180 - start, flip * sign)], 0.0075, 8, swirl)
    _armada_collar(ctx, (0.118, 1.35), (0.19, 1.462), 17, dark, green, "faction_c", 0.02, 9 if hq else 5)
    with mb.bound_to("chest"):
        for sign in (1, -1) if hq else ():
            for az, start, flip in ((38, 100, 1), (66, -80, -1)):
                a = math.radians(sign * az)
                out = Vector((math.sin(a), -math.cos(a), -0.55))
                _filigree(ctx, (Vector((math.sin(a), -math.cos(a), 0)) * 0.163 + Vector((0, 0.006, 1.405))) * s, out, [(0, 0, 0.026, start if sign > 0 else 180 - start, flip * sign)], 0.005, 7, swirl)

    # ---- the skirts, in folds, and a dark belt.
    n = 23 if hq else 11
    us = [k / (n - 1) for k in range(n)]
    skirt = [(0.206, 0.166, 0.166, 0.95, "hips", 1, 0.0), (0.236, 0.196, 0.202, 0.78, "hips", 2, 0.007), (0.282, 0.242, 0.26, 0.52, _skirt_bone, 4, 0.013), (0.328, 0.284, 0.31, 0.24, _skirt_bone, 6, 0.018), (0.36, 0.312, 0.34, 0.03, _skirt_bone, 7, 0.022)]
    _cloth_sheet(ctx, skirt if hq else [skirt[i] for i in (0, 2, 4)], us, 0.02, lambda i, j, side: "faction_c" if side == "in" else fold if j % 2 else black)
    # An inner robe, closed all the way round, so a long step shows cloth between the skirts and not his legs.
    k, m = (12, 1.0) if hq else (8, 0.93)
    first, bones = len(mb.verts), []
    rings = []
    for rx, front, back, z in (((0.33, 0.284, 0.305, 0.045), (0.252, 0.214, 0.23, 0.52), (0.19, 0.15, 0.15, 0.9)) if hq else ((0.33, 0.284, 0.305, 0.045), (0.2, 0.16, 0.16, 0.86))):
        turns = [360 * (c + 0.5) / k for c in range(k)]
        rings.append([Vector((rx * m * math.sin(math.radians(a)), -(front if math.cos(math.radians(a)) > 0 else back) * m * math.cos(math.radians(a)), z)) * s for a in turns])
        bones += ["hips" if z > 0.8 else _skirt_bone(a) for a in turns]
    with mb.bound_to("hips"):
        mb.loft(rings, lambda _i, j: black if j % 2 else fold, caps=(False, False))
    assert len(mb.verts) - first == len(bones)
    mb.vert_bones[first:] = bones
    _crew_belt(ctx, *((0.222, 0.184, 0.184) if hq else (0.236, 0.2, 0.2)), 0.88, 0.945, "leather_dark")
    with mb.bound_to("hips"):
        with mb.xf(_scrap_facing(ctx, Vector((0, -0.192 if hq else -0.216, 0.912)) * s, (0, -1, 0))):
            mb.lathe([(0.05, -0.014), (0.044, 0.01)], 8 if hq else 5, "iron_light", smooth=False)
            if hq:
                mb.lathe([(0.032, 0.004), (0.026, 0.014)], 8, "faction_c", smooth=False)

    # ---- the mantle, laid over the shoulders in folds.
    m = 17 if hq else 9
    us = [k / (m - 1) for k in range(m)]
    mantle = [(0.17, 0.172, 0.2, 1.372, "chest", 27, 0.0), (0.275, 0.206, 0.22, 1.352, "chest", 27, 0.003), (0.372, 0.226, 0.24, 1.285, _mantle_bone, 29, 0.005), (0.422, 0.246, 0.266, 1.14, _mantle_bone, 33, 0.01), (0.44, 0.256, 0.28, 1.03, _mantle_bone, 37, 0.015)]
    rows = mantle if hq else [mantle[0], (0.32, 0.216, 0.23, 1.345, _mantle_bone, 28, 0.0), (0.426, 0.246, 0.266, 1.17, _mantle_bone, 32, 0.004), mantle[4]]
    pts = _cloth_sheet(ctx, rows, us, 0.018, lambda i, j, side: "iron" if side == "edge" else "faction_c" if side == "in" else fold if j % 2 else black, pad=0.012)
    if hq:
        first = len(mb.verts)
        with mb.bound_to("chest"):
            _wire(ctx, pts[-1], 0.0065, "iron", lambda q: Vector((q.x, q.y, 0)))
        for k in range(m):
            for i in range(first + 3 * k, first + 3 * k + 3):
                mb.vert_bones[i] = _mantle_bone(37 + 286 * us[k])
    # A loose roll of cloth where the hood falls onto the mantle.
    roll = [(0.25, 0.205, 0.262, 1.408, "chest", 34, 0.004), (0.3, 0.232, 0.292, 1.388, "chest", 31, 0.006), (0.312, 0.24, 0.296, 1.35, "chest", 31, 0.006), (0.285, 0.225, 0.27, 1.315, "chest", 32, 0.004)]
    _cloth_sheet(ctx, roll if hq else roll[::2], us, 0.03, lambda i, j, side: fold if j % 2 else black)


def sorcerer_sleeves(ctx):
    """Thorne: long, wide sleeves that hang open at the wrist and show a violet lining. They fall behind his hands, clear of
    the staff."""
    s, mb, hq = ctx.s, ctx.mb, ctx.hq
    n = 12 if hq else 6
    for side, sign in (("L", 1), ("R", -1)):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        way = (wrist - elbow).normalized()
        back = (Vector((0, 1, 0)) - way * way.y).normalized()
        out = way.cross(back) * -sign
        rings = []
        # Distance down the arm, half-width, half-depth, how far it hangs back.
        end, drop = (0.236, 0.085) if sign > 0 else (0.2, 0.035)  # Shorter on the right, clear of the staff in his hand.
        rows = ((-0.04, 0.078, 0.078, 0.0), (0.1, 0.09, 0.102, 0.014), (end, 0.108, 0.15, 0.05), (end, 0.094, 0.135, 0.05), (0.1, 0.05, 0.06, 0.01))
        for d, wide, deep, shift in rows if hq else (rows[0], *rows[2:]):
            ring = []
            for k in range(n):
                a = 2 * math.pi * k / n
                # The back of the opening hangs lower than the front.
                hang = drop * max(0.0, math.cos(a)) if d == end else 0.0
                ring.append(elbow + (way * (d + hang) + back * (deep * math.cos(a) + shift) + out * wide * math.sin(a)) * s)
            rings.append(ring)
        last = len(rings) - 2
        with mb.bound_to(f"lower_arm.{side}"):
            mb.loft(rings, lambda i, j: "faction_a" if i >= last - 1 else "hair_black" if hq and j % 2 else "cloth_black")
            mb.faces[-1] = (mb.faces[-1][0], "faction_a", False)


def bandana(ctx, color="gem_red", tails=True):
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.03, 0.09), (0.213 * ctx.s, 0.215 * ctx.s, 0.17 * ctx.s), ctx.q["head_s"], 5 if ctx.hq else 3, color, smooth=ctx.hq)
        if tails:
            y = 0.23
            ctx.mb.plate([_at(ctx, 0, y, 0.06), _at(ctx, 0.1, y + 0.2, -0.14), _at(ctx, -0.02, y + 0.13, -0.17)], 0.025, color)


def tricorn(ctx):
    with ctx.mb.bound_to("head"):
        base._tricorn(ctx.mb, ctx.centre, ctx.s, ctx.hq)


def bicorne(ctx, color="navy", trim="gold"):
    """The Admiralty hat, worn fore-and-aft. Instantly different from the pirate tricorn."""
    z = 0.15
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.0, z), (0.2 * ctx.s, 0.21 * ctx.s, 0.1 * ctx.s), ctx.q["head_s"], 3 if ctx.hq else 2, color, smooth=False)
        for side in (1, -1):
            outline = [_at(ctx, -0.17, side * 0.02, z), _at(ctx, -0.46, side * 0.03, z + 0.05), _at(ctx, -0.36, side * 0.04, z + 0.18), _at(ctx, 0, side * 0.05, z + 0.3), _at(ctx, 0.36, side * 0.04, z + 0.18), _at(ctx, 0.46, side * 0.03, z + 0.05), _at(ctx, 0.17, side * 0.02, z)]
            ctx.mb.plate(outline, 0.022 * ctx.s, color)
        if ctx.hq:
            ctx.mb.box(tuple(_at(ctx, 0, -0.07, z + 0.15)), (0.68 * ctx.s, 0.01, 0.012), trim)
            ctx.mb.sphere(_at(ctx, 0.0, -0.075, z + 0.2), 0.04 * ctx.s, 6, 3, trim, smooth=False)
        ctx.mb.plate([_at(ctx, 0.0, -0.08, z + 0.26), _at(ctx, 0.05, -0.08, z + 0.5), _at(ctx, -0.05, -0.08, z + 0.42)], 0.015, "enamel")


def shako(ctx, color="navy", plume="enamel"):
    """Armada infantry: a tall hard cap that makes them read as one disciplined line."""
    with ctx.mb.bound_to("head"):
        place = Matrix.Translation(_at(ctx, 0, 0.0, 0.08))
        with ctx.mb.xf(place):
            ctx.mb.lathe([(0.21 * ctx.s, 0.0), (0.21 * ctx.s, 0.08 * ctx.s), (0.24 * ctx.s, 0.3 * ctx.s)], ctx.q["head_s"], color, smooth=False)
        ctx.mb.box(tuple(_at(ctx, 0, -0.17, 0.11)), (0.26 * ctx.s, 0.09 * ctx.s, 0.018), "leather_dark")
        ctx.mb.plate([_at(ctx, -0.055, -0.235, 0.24), _at(ctx, 0.055, -0.235, 0.24), _at(ctx, 0.04, -0.235, 0.34), _at(ctx, -0.04, -0.235, 0.34)], 0.012, "gold")
        ctx.mb.path([_at(ctx, 0, -0.17, 0.37), _at(ctx, 0, -0.17, 0.53), _at(ctx, 0, -0.1, 0.68)], [0.03 * ctx.s, 0.05 * ctx.s, 0.008], 5 if ctx.hq else 3, plume)


def morion(ctx, color="silver", crest="gem_red"):
    """Royal Guard: a crested helm with a boat-shaped brim. Instantly elite in silhouette."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0, 0.08), (0.225 * ctx.s, 0.225 * ctx.s, 0.2 * ctx.s), ctx.q["head_s"], 5 if ctx.hq else 3, color, smooth=ctx.hq)
        for sign in (1, -1):
            ctx.mb.plate([_at(ctx, -0.23, sign * 0.03, 0.08), _at(ctx, 0.23, sign * 0.03, 0.08), _at(ctx, 0.0, sign * 0.5, 0.2)], 0.018 * ctx.s, color)
        ctx.mb.plate([_at(ctx, 0, -0.3, 0.14), _at(ctx, 0, -0.14, 0.42), _at(ctx, 0, 0.15, 0.43), _at(ctx, 0, 0.33, 0.14)], 0.02 * ctx.s, crest)


def hat_officer(ctx, color="navy"):
    with ctx.mb.bound_to("head"):
        place = Matrix.Translation(_at(ctx, 0, 0.0, 0.1))
        with ctx.mb.xf(place):
            ctx.mb.lathe([(0.215 * ctx.s, 0.0), (0.215 * ctx.s, 0.04 * ctx.s), (0.27 * ctx.s, 0.13 * ctx.s), (0.2 * ctx.s, 0.16 * ctx.s)], ctx.q["head_s"], color, smooth=False)
        ctx.mb.box(tuple(_at(ctx, 0, -0.205, 0.11)), (0.25 * ctx.s, 0.1 * ctx.s, 0.018), "leather_dark")
        ctx.mb.box(tuple(_at(ctx, 0, -0.232, 0.16)), (0.07 * ctx.s, 0.012, 0.07 * ctx.s), "gold")


# ---- clothes --------------------------------------------------------------------------------

def long_coat(ctx, color, inner=None, tail_len=0.42):
    """Long coat with back tails. Lapels stay open at the front, showing the top underneath."""
    inner = inner or ctx.hero.top
    mb, q, s, w, g = ctx.mb, ctx.q, ctx.s, ctx.w, ctx.g
    sides = q["torso"]
    open_front = {j for j in range(sides) if math.sin(2 * math.pi * (j + 0.5) / sides) < -0.85}

    def shell(bone, rows):
        with mb.bound_to(bone):
            rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows]
            mb.loft(rings, lambda _i, j: inner if j in open_front else color, smooth=ctx.hq)

    shell("chest", [(0.25, 0.175, 1.06), (0.315, 0.185, 1.28), (0.15, 0.11, 1.38)])
    shell("spine", [(0.22, 0.165, 0.9), (0.25, 0.175, 1.1)])
    with mb.bound_to("hips"):
        arc = 8 if ctx.hq else 4
        rows = [(0.235, 0.17, 0.95), (0.27, 0.2, 0.74), (0.3, 0.23, tail_len)]
        rings = []
        for rx, ry, z in rows:
            outer, in_ = [], []
            for j in range(arc + 1):
                a = math.radians(-10 + 200 * j / arc)
                outer.append((rx * s * w * math.cos(a), ry * g * s * math.sin(a), z * s))
                in_.append((rx * 0.9 * s * w * math.cos(a), ry * 0.9 * g * s * math.sin(a), z * s))
            rings.append(outer + list(reversed(in_)))
        mb.loft(rings, color, smooth=False)


def short_jacket(ctx, color, inner=None):
    """Cropped at the waist: for characters who need their legs free."""
    inner = inner or ctx.hero.top
    mb, q = ctx.mb, ctx.q
    sides = q["torso"]
    open_front = {j for j in range(sides) if math.sin(2 * math.pi * (j + 0.5) / sides) < -0.85}
    with mb.bound_to("chest"):
        rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.245, 0.17, 1.06), (0.31, 0.18, 1.28), (0.15, 0.11, 1.38))]
        mb.loft(rings, lambda _i, j: inner if j in open_front else color, smooth=ctx.hq)
    with mb.bound_to("spine"):
        rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.225, 0.165, 0.97), (0.245, 0.172, 1.1))]
        mb.loft(rings, lambda _i, j: inner if j in open_front else color, smooth=ctx.hq)


def cuirass(ctx, color="silver", trim="gold"):
    mb, q = ctx.mb, ctx.q
    sides = q["torso"]
    with mb.bound_to("chest"):
        rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.26, 0.2, 1.06), (0.33, 0.21, 1.29), (0.16, 0.13, 1.38))]
        mb.loft(rings, color, smooth=ctx.hq)
        if ctx.hq:
            mb.box((0, -0.205 * ctx.g * ctx.s, 1.2 * ctx.s), (0.035 * ctx.s, 0.02, 0.28 * ctx.s), trim)
    with mb.bound_to("spine"):
        rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.235, 0.18, 0.93), (0.265, 0.2, 1.08))]
        mb.loft(rings, color, smooth=ctx.hq)


def pauldrons(ctx, color="iron_light", spiked=False, trim=None):
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("chest"):
        for sign in (1, -1):
            ctx.mb.sphere((sign * 0.3 * w * s, 0, 1.3 * s), (0.17 * s, 0.17 * s, 0.11 * s), 8 if ctx.hq else 4, 4 if ctx.hq else 2, color, smooth=ctx.hq)
            if spiked:
                ctx.mb.tube((sign * 0.34 * w * s, 0, 1.38 * s), (sign * 0.5 * w * s, 0, 1.62 * s), 0.055 * s, 0.004, sides=6 if ctx.hq else 3, color="iron")
            if trim and ctx.hq:
                ctx.mb.box((sign * 0.3 * w * s, -0.14 * s, 1.26 * s), (0.2 * s, 0.03, 0.03), trim)


def epaulettes(ctx, color="gold"):
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("chest"):
        for sign in (1, -1):
            ctx.mb.box((sign * 0.28 * w * s, 0, 1.33 * s), (0.2 * s, 0.17 * s, 0.05 * s), color, top_scale=0.8)
            if ctx.hq:
                for k in (-0.05, 0.0, 0.05):
                    ctx.mb.tube((sign * 0.38 * w * s, k * s, 1.32 * s), (sign * 0.4 * w * s, k * s, 1.24 * s), 0.012, sides=3, color=color)


def cape(ctx, color, length=0.34, lining=None):
    """Back-mounted. Bound to the chest: it follows the torso and doesn't cut through the legs."""
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("chest"):
        rows = 3 if ctx.hq else 2
        cols = 6 if ctx.hq else 3
        rings = []
        for r in range(rows + 1):
            k = r / rows
            z = (1.36 - (1.36 - length) * k) * s
            half = (0.26 + 0.18 * k) * w * s
            back = (0.17 + 0.16 * k) * s
            front, rear = [], []
            for c in range(cols + 1):
                u = c / cols
                x = -half + 2 * half * u
                wave = 0.04 * s * math.sin(u * math.pi * 3) * k
                front.append((x, back + wave, z))
                rear.append((x, back + wave + 0.025, z))
            rings.append(front + list(reversed(rear)))
        mb_color = (lambda _i, j: lining if lining and j < cols else color) if lining else color
        ctx.mb.loft(rings, mb_color)
    with ctx.mb.bound_to("chest"):
        ctx.mb.tube((-0.17 * w * s, -0.1 * s, 1.36 * s), (0.17 * w * s, -0.1 * s, 1.36 * s), 0.018 * s, sides=4 if ctx.hq else 3, color="gold" if ctx.hq else color)


def sash(ctx, color, tail=True):
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("hips"):
        ctx.mb.lathe([(0.215 * w * s * ctx.g ** 0.3, 0.84 * s), (0.215 * w * s * ctx.g ** 0.3, 0.93 * s)], ctx.q["torso"], color, smooth=False)
        if tail:
            ctx.mb.plate([(0.14 * s, -0.17 * ctx.g * s, 0.86 * s), (0.22 * s, -0.18 * ctx.g * s, 0.56 * s), (0.08 * s, -0.18 * ctx.g * s, 0.6 * s)], 0.02, color)


def cross_belt(ctx, color="enamel"):
    s, g = ctx.s, ctx.g
    with ctx.mb.bound_to("chest"):
        for sign in (1, -1):
            ctx.mb.tube((sign * -0.24 * s, -0.135 * g * s, 1.32 * s), (sign * 0.22 * s, -0.19 * g * s, 1.09 * s), 0.02 * s, sides=4, color=color, flat=1.4)


def bandolier(ctx, shells="brass"):
    s, g = ctx.s, ctx.g
    with ctx.mb.bound_to("chest"):
        ctx.mb.tube((-0.27 * s, -0.13 * g * s, 1.32 * s), (0.2 * s, -0.19 * g * s, 1.08 * s), 0.026 * s, sides=4, color="leather_dark", flat=1.4)
        if ctx.hq:
            for i in range(5):
                k = (i + 0.5) / 5
                ctx.mb.box(((-0.27 + 0.47 * k) * s, (-0.15 - 0.05 * k) * g * s, (1.32 - 0.24 * k) * s), (0.03, 0.03, 0.07), shells)


def apron(ctx, color="leather"):
    s, g = ctx.s, ctx.g
    with ctx.mb.bound_to("chest"):
        ctx.mb.plate([(-0.18 * s, -0.18 * g * s, 1.28 * s), (0.18 * s, -0.18 * g * s, 1.28 * s), (0.22 * s, -0.19 * g * s, 1.08 * s), (-0.22 * s, -0.19 * g * s, 1.08 * s)], 0.025, color)
    with ctx.mb.bound_to("hips"):
        ctx.mb.plate([(-0.22 * s, -0.17 * g * s, 0.98 * s), (0.22 * s, -0.17 * g * s, 0.98 * s), (0.25 * s, -0.19 * g * s, 0.5 * s), (-0.25 * s, -0.19 * g * s, 0.5 * s)], 0.025, color)


def tool_belt(ctx):
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("hips"):
        for x, h, c in ((0.22, 0.14, "leather"), (-0.2, 0.12, "brass"), (0.06, 0.09, "iron_light")) if ctx.hq else ((0.22, 0.14, "leather"),):
            ctx.mb.box((x * w * s, -0.13 * ctx.g * s, (0.85 - h / 2) * s), (0.1 * s, 0.07 * s, h * s), c)


def tabard(ctx, color, trim=None, length=0.36):
    s, g = ctx.s, ctx.g
    with ctx.mb.bound_to("hips"):
        for side in (1, -1):
            ctx.mb.plate([(-0.18 * s, side * 0.19 * g * s, 0.97 * s), (0.18 * s, side * 0.19 * g * s, 0.97 * s), (0.2 * s, side * 0.2 * g * s, length * s), (0, side * 0.2 * g * s, (length - 0.08) * s), (-0.2 * s, side * 0.2 * g * s, length * s)], 0.025, color)
        if trim and ctx.hq:
            ctx.mb.box((0, -0.22 * g * s, 0.65 * s), (0.08 * s, 0.015, 0.45 * s), trim)


def keyring(ctx):
    s = ctx.s
    with ctx.mb.bound_to("hips"):
        place = Matrix.Translation((-0.24 * s * ctx.w, -0.05 * s, 0.76 * s)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        with ctx.mb.xf(place):
            ctx.mb.lathe([(0.075, -0.012), (0.075, 0.012)], 8 if ctx.hq else 4, "brass", smooth=False)
        if ctx.hq:
            for i, dz in enumerate((-0.08, -0.1, -0.09)):
                ctx.mb.box(((-0.24 + 0.015 * i) * s * ctx.w, (-0.09 + i * 0.05) * s, (0.76 + dz) * s), (0.015, 0.02, 0.1), "brass")


def medals(ctx):
    s, g = ctx.s, ctx.g
    with ctx.mb.bound_to("chest"):
        for x, c in ((0.08, "gold"), (0.14, "gem_red"), (0.2, "gem_blue")) if ctx.hq else ((0.12, "gold"),):
            ctx.mb.box((x * s, -0.205 * g * s, 1.23 * s), (0.04 * s, 0.015, 0.06 * s), c)


def gold_buttons(ctx):
    if not ctx.hq:
        return
    with ctx.mb.bound_to("spine"):
        for sign in (1, -1):
            for z in (0.97, 1.05):
                ctx.mb.box((sign * 0.07 * ctx.s, -0.18 * ctx.g * ctx.s, z * ctx.s), (0.03, 0.02, 0.03), "gold")


def high_collar(ctx, color):
    s = ctx.s
    with ctx.mb.bound_to("chest"):
        ctx.mb.lathe([(0.15 * s, 1.33 * s), (0.17 * s, 1.47 * s)], ctx.q["limb"], color, smooth=False, caps=(False, False))


def scarf(ctx, color="faction_b"):
    """Long streaming scarf behind the neck: Lyra's and the wind's silhouette."""
    s = ctx.s
    with ctx.mb.bound_to("chest"):
        ctx.mb.lathe([(0.17 * s, 1.28 * s), (0.18 * s, 1.36 * s), (0.13 * s, 1.42 * s)], ctx.q["limb"], color, smooth=False)
        ctx.mb.plate([(0.08 * s, 0.16 * s, 1.36 * s), (-0.04 * s, 0.17 * s, 1.36 * s), (0.34 * s, 0.56 * s, 0.86 * s), (0.42 * s, 0.5 * s, 0.84 * s)], 0.02, color)


def grapple_gauntlet(ctx):
    """Vane's left arm: the launcher behind every boarding in the game. Always in view."""
    s = ctx.s
    head, tail = (Vector(p) for p in ctx.joints["lower_arm.L"])
    with ctx.mb.bound_to("lower_arm.L"):
        ctx.mb.tube(head.lerp(tail, 0.25), head.lerp(tail, 0.95), 0.08 * s, 0.075 * s, sides=8 if ctx.hq else 4, color="iron_light")
        tip = head.lerp(tail, 0.72)
        ctx.mb.tube(tip + Vector((0.05, -0.06, 0)) * s, tip + Vector((0.09, -0.23, -0.02)) * s, 0.032 * s, 0.024 * s, sides=6 if ctx.hq else 3, color="brass")
        if ctx.hq:
            for a in (0, 2.1, 4.2):
                base_ = tip + Vector((0.09, -0.23, -0.02)) * s
                ctx.mb.tube(base_, base_ + Vector((0.05 * math.cos(a), -0.05, 0.05 * math.sin(a))) * s, 0.012, 0.004, sides=3, color="iron")
            ctx.mb.box(tuple(head.lerp(tail, 0.5) + Vector((-0.07, 0, 0)) * s), (0.03, 0.06, 0.1), "lamp")


def iron_arm(ctx, side="L"):
    """Krag's prosthetic: a salvaged crane arm in place of a left hand. Ends in a three-fingered claw."""
    s = ctx.s
    head, tail = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
    hand_head, hand_tail = (Vector(p) for p in ctx.joints[f"hand.{side}"])
    with ctx.mb.bound_to(f"lower_arm.{side}"):
        ctx.mb.tube(head, tail, 0.098 * s, 0.09 * s, sides=8 if ctx.hq else 4, color="iron_light")
        if ctx.hq:
            for k in (0.25, 0.6):
                centre = head.lerp(tail, k)
                ctx.mb.tube(centre - Vector((0, 0, 0.02)), centre + Vector((0, 0, 0.02)), 0.105 * s, sides=8, color="rust")
    with ctx.mb.bound_to(f"hand.{side}"):
        ctx.mb.sphere(hand_head, 0.085 * s, 8 if ctx.hq else 4, 4 if ctx.hq else 2, "iron", smooth=False)
        for a in ((0, 2.1, 4.2) if ctx.hq else (0, 3.14)):
            ctx.mb.tube(hand_head, hand_tail + Vector((0.06 * math.cos(a), 0.06 * math.sin(a), -0.03)) * s, 0.03 * s, 0.005, sides=4 if ctx.hq else 3, color="iron_light")


def chain_wrap(ctx):
    s, g, w = ctx.s, ctx.g, ctx.w
    with ctx.mb.bound_to("chest"):
        pts = [(-0.3 * w, -0.2 * g, 1.3), (-0.05 * w, -0.25 * g, 1.2), (0.26 * w, -0.2 * g, 1.1)]
        ctx.mb.path([tuple(c * s for c in p) for p in pts], [0.04 * s] * 3, 5 if ctx.hq else 3, "iron")
        if ctx.hq:
            for k in range(5):
                u = k / 4
                ctx.mb.box(tuple(c * s for c in ((-0.3 + 0.56 * u) * w, -0.25 * g, 1.3 - 0.2 * u)), (0.05, 0.03, 0.07), "iron_light")


def dagger_sheaths(ctx):
    """Handles stay visible: she's never unarmed, even when her hands are empty."""
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("hips"):
        for sign in (1, -1):
            ctx.mb.tube((sign * 0.23 * w * s, 0.08 * s, 0.98 * s), (sign * 0.28 * w * s, 0.14 * s, 0.56 * s), 0.024 * s, 0.015 * s, sides=4 if ctx.hq else 3, color="leather_dark")
            ctx.mb.tube((sign * 0.23 * w * s, 0.08 * s, 0.98 * s), (sign * 0.21 * w * s, 0.06 * s, 1.1 * s), 0.016 * s, sides=4 if ctx.hq else 3, color="iron_light")


def navigator_case(ctx):
    """Morrow's chart case: a brass tube at the hip, always within reach."""
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("hips"):
        ctx.mb.tube((0.25 * w * s, 0.1 * s, 0.98 * s), (0.3 * w * s, 0.14 * s, 0.52 * s), 0.045 * s, sides=8 if ctx.hq else 4, color="brass")


def tool_harness(ctx):
    s, g = ctx.s, ctx.g
    with ctx.mb.bound_to("chest"):
        for sign in (1, -1):
            ctx.mb.tube((sign * 0.14 * s, -0.14 * g * s, 1.32 * s), (sign * 0.14 * s, -0.19 * g * s, 1.08 * s), 0.016 * s, sides=4, color="leather_dark")
    if ctx.hq:
        with ctx.mb.bound_to("chest"):
            ctx.mb.box((-0.13 * s, -0.2 * g * s, 1.2 * s), (0.09 * s, 0.03, 0.11 * s), "brass")
            ctx.mb.box((-0.13 * s, -0.215 * g * s, 1.21 * s), (0.05 * s, 0.01, 0.06 * s), "liftstone")


def ear_guards(ctx):
    """Rook's gunner's muffs, worn round the neck between shots."""
    with ctx.mb.bound_to("neck"):
        for sign in (1, -1):
            ctx.mb.sphere(_at(ctx, sign * 0.15, 0.02, -0.21), (0.05 * ctx.s, 0.06 * ctx.s, 0.07 * ctx.s), 6 if ctx.hq else 4, 3, "brass", smooth=False)


def _boot_cuffs(ctx, color, flare=1.12, cords=None):
    """A turned-down cuff at the top of each tall boot, and optionally a cord criss-crossed down the front."""
    mb, s, g, hq = ctx.mb, ctx.s, ctx.g, ctx.hq
    for side in ("L", "R"):
        knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
        r = 0.085 * s * g * ctx.hero.leg_bulk
        with mb.bound_to(f"shin.{side}"):
            mb.tube(knee + (ankle - knee) * 0.06, knee + (ankle - knee) * 0.2, r * flare, r * (flare - 0.06), sides=8 if hq else 4, color=color)
            if cords and hq:
                for k in range(3):
                    t0, t1 = 0.25 + 0.2 * k, 0.42 + 0.2 * k
                    top = knee + (ankle - knee) * t0 + Vector((0, -r * (1 - 0.18 * t0) * 0.97, 0))
                    low = knee + (ankle - knee) * t1 + Vector((0, -r * (1 - 0.18 * t1) * 0.97, 0))
                    mb.tube(top + Vector((0.04 * s, 0, 0)), low + Vector((-0.035 * s, 0, 0)), 0.006 * s, sides=3, color=cords)
                    mb.tube(top + Vector((-0.04 * s, 0, 0)), low + Vector((0.035 * s, 0, 0)), 0.006 * s, sides=3, color=cords)


def _draped(ctx, rows, n, wall, paint, shift=0.0, fold=0.0, pad=0.014):
    """One closed, lined sheet of cloth wrapped round the body and open at the front, so nothing gaps where bones meet.
    rows run from the top: (half-width, front depth, back depth, z, bone, opening each side of the front, rise at the
    front edges), in metres before scale. bone is a name or a function of the angle from the front, towards the character's left.
    paint(row, column, side) names a swatch; side is "out", "in" or "edge". fold ripples the hem. pad is LQ's clearance."""
    import character_styles as cs
    mb, s, lift = ctx.mb, ctx.s, 0.0 if ctx.hq else pad
    rings, bones = [], []
    for rx, front, back, z, bone, start, rise in rows:
        turns = [start + (360 - 2 * start) * k / (n - 1) for k in range(n)]

        def arc(cut):
            out = []
            for k, turn in enumerate(turns):
                a = math.radians(turn)
                c, r = math.cos(a), lift - cut + fold * (1 if k % 2 else -0.6) * max(0.0, (0.9 - z) / 0.5)
                out.append(Vector(((rx + r) * math.sin(a), shift - ((front if c > 0 else back) + r) * c, z + rise * max(0.0, c))) * s)
            return out
        rings.append(("hips", arc(0.0) + arc(wall)[::-1]))
        side = [bone(a) if callable(bone) else bone for a in turns]
        bones += side + side[::-1]
    first = len(mb.verts)
    cs._rook_solid(mb, rings, lambda i, j: paint(i, min(j, 2 * n - 2 - j), "out" if j < n - 1 else "in" if n <= j < 2 * n - 1 else "edge"))
    mb.vert_bones[first:first + len(bones)] = bones


def _skirt_bone(turn):
    """Which bone each part of a long skirt or coat tail follows: the legs at the front and sides, the hips behind."""
    return "hips" if abs(turn - 180) < 75 else "thigh.L" if turn < 180 else "thigh.R"


def _wire(ctx, points, radii, color, out, sides=3):
    """A cord along scaled points that never twists: out is the direction its first corner faces, or a function of the
    point. radii are unscaled, one for all or one each."""
    radii = radii if isinstance(radii, (list, tuple)) else [radii] * len(points)
    rings, last = [], len(points) - 1
    for i, p in enumerate(points):
        along = (points[min(i + 1, last)] - points[max(i - 1, 0)]).normalized()
        o = out(p) if callable(out) else Vector(out)
        o = (o - along * o.dot(along)).normalized()
        side = along.cross(o)
        rings.append([p + (o * math.cos(a) + side * math.sin(a)) * radii[i] * ctx.s for a in (2 * math.pi * j / sides for j in range(sides))])
    ctx.mb.loft(rings, color)


def _scroll(ctx, centre, right, r, wire, color, turns=1.35, start=0.0, n=9, flip=1):
    """A gold filigree spiral standing upright at a scaled point. right is the way the surface runs, to the viewer's
    right; start is where the outer end sits, in degrees from it; flip -1 winds it the other way."""
    u, v = Vector(right).normalized(), Vector((0, 0, 1))
    pts = []
    for k in range(n):
        t = k / (n - 1)
        a = math.radians(start) + flip * 2 * math.pi * turns * t
        pts.append(centre + (u * math.cos(a) + v * math.sin(a)) * r * (1 - 0.82 * t) * ctx.s)
    _wire(ctx, pts, [wire * (1.0 - 0.35 * k / (n - 1)) for k in range(n)], color, u.cross(v))


def _wound_locks(ctx, locks, tones, thick, wide, extra=0):
    """Locks as _groom_locks takes them, drawn with one ring for each control point and extra more in HQ."""
    with ctx.mb.bound_to("head"):
        for run, streak, lit, low_too in locks:
            if ctx.hq or low_too:
                _vane_lock(ctx, run, len(run) + extra if ctx.hq else 4, thick, streak, lit, wide, tones)


def _closed_lips(ctx, stations, parting, color):
    """HQ lips, closed: one sheet from head-relative (x, top, bottom) stations, with a dark line through (x, z) points."""
    _armada_mouth(ctx, stations, color, 0.009)
    points = [_on_skull(ctx, x, z, 0.0095) for x, z in parting]
    _wire(ctx, points, [0.0012] + [0.0026] * (len(points) - 2) + [0.0012], "eye_dark", (0, -1, 0))


_LYRA_TONES = ("hair_brown", "wood_mid", "wood_dark")


def _lyra_curl(ctx, top, end, sway, wide, n, lit=1, streak=0, phase=0.0, turns=1.15, low=-0.17):
    """One long, loose curl from top to end (head-relative), swinging from side to side as it falls. Past low it follows
    the chest, so turning her head never drags it through her shoulders."""
    import character_styles as cs
    first, run = len(ctx.mb.verts), []
    top, end = Vector(top), Vector(end)
    round_head = Vector((-(top.y + end.y) / 2 + 0.03, (top.x + end.x) / 2, 0)).normalized()
    for k in range(n):
        t = k / (n - 1)
        a = 2 * math.pi * turns * t + phase
        p = top.lerp(end, t) + round_head * sway * math.sin(a) * min(1.0, 3 * t)
        out = Vector((p.x, p.y - 0.03, 0)).normalized()
        p += out * sway * 0.55 * math.cos(a) * min(1.0, 3 * t)
        run.append((p.x, p.y, p.z, wide * (0.72 + 0.28 * math.sin(math.pi * min(1.0, 1.25 * t))) * (0.5 if k == n - 1 else 1.0)))
    with ctx.mb.bound_to("head"):
        _vane_lock(ctx, run, n, 0.026, streak, lit, 1.2, _LYRA_TONES)
    cs._rebind(ctx.mb, first, lambda p: "chest" if p.z < ctx.centre.z + low * ctx.s else None)


def _lyra_hair(ctx):
    """Lyra's hair, from her portrait: swept up off the brow into a full, coiled crown at the back of the head, with long, loose
    dark-brown curls falling past her shoulders at both sides and down her back."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | set(_LYRA_TONES)
    tones = _LYRA_TONES if hq else ("hair_brown", "wood_mid", "hair_brown")  # LQ's big dark facets read as holes.
    half = [(0, 0.15), (24, 0.137), (46, 0.112), (66, 0.07), (92, -0.05), (136, -0.135), (180, -0.145)] if hq else [(0, 0.15), (32, 0.13), (66, 0.07), (112, -0.1), (180, -0.14)]
    _groom_scalp(ctx, _groom_mirror(half), lambda az, u: (0.014 if hq else 0.03) + 0.012 * u, "wood_dark" if hq else "hair_brown")
    locks = []
    for sign in (1, -1):
        def m(*run):
            return [(sign * x, y, z, w) for x, y, z, w in run]
        locks += [
            # From the centre parting, across the temple and back over the ear.
            (m((0.006, -0.168, 0.158, 0.02), (0.078, -0.186, 0.142, 0.04), (0.152, -0.142, 0.104, 0.05), (0.2, -0.05, 0.066, 0.054), (0.206, 0.06, 0.06, 0.05), (0.15, 0.17, 0.09, 0.02)), 0, sign, True),
            # Above it, up and back into the crown.
            (m((0.006, -0.146, 0.186, 0.026), (0.07, -0.142, 0.2, 0.046), (0.142, -0.075, 0.186, 0.052), (0.17, 0.03, 0.176, 0.052), (0.12, 0.13, 0.19, 0.03)), 1, sign, hq),
        ]
    _wound_locks(ctx, locks, tones, 0.02, 1.12)
    with mb.bound_to("head"):
        # The crown: a full mass behind the tiara, wound over with thick strands.
        mb.sphere(_at(ctx, 0, 0.09, 0.2), (0.155 * s, 0.14 * s, 0.12 * s), 8 if hq else 6, 4 if hq else 3, "wood_dark" if hq else "hair_brown", smooth=hq)
    # Each strand sweeps up from one side and over to the other, like a loose twist.
    crown = [([(-0.12, -0.03, 0.222, 0.03), (-0.125, 0.04, 0.29, 0.05), (-0.05, 0.13, 0.335, 0.06), (0.04, 0.215, 0.27, 0.056), (0.075, 0.23, 0.14, 0.03)], 0, 1, True),
             ([(-0.03, -0.06, 0.246, 0.032), (-0.015, 0.01, 0.325, 0.052), (0.07, 0.1, 0.326, 0.058), (0.135, 0.18, 0.24, 0.052), (0.13, 0.19, 0.12, 0.028)], 1, 1, True),
             ([(0.07, -0.055, 0.234, 0.03), (0.115, 0.0, 0.286, 0.046), (0.168, 0.085, 0.254, 0.048), (0.17, 0.13, 0.15, 0.026)], 0, 1, False),
             ([(-0.15, 0.0, 0.19, 0.03), (-0.168, 0.07, 0.262, 0.05), (-0.115, 0.17, 0.29, 0.056), (-0.035, 0.235, 0.2, 0.052), (0.0, 0.225, 0.09, 0.028)], 1, 1, hq),
             ([(-0.17, 0.05, 0.13, 0.028), (-0.178, 0.12, 0.2, 0.048), (-0.12, 0.208, 0.19, 0.05), (-0.07, 0.21, 0.09, 0.026)], 0, 1, hq)]
    _wound_locks(ctx, crown, tones, 0.026, 1.35)

    # The loose length. A soft backing holds it together, and curls of different lengths fall over it.
    turns = (80, 113, 146, 180, 214, 247, 280) if hq else (82, 130, 180, 230, 278)
    rows = ((0.2, 0.2, 0.03, 0.05), (0.206, 0.212, 0.035, -0.1), (0.214, 0.215, 0.045, -0.25), (0.2, 0.205, 0.06, -0.33))
    with mb.bound_to("head"):
        _hair_fall(ctx, turns, rows if hq else (rows[0], rows[1], rows[3]), 0.03, "wood_dark", hem=(0.07, 0.0, -0.05, -0.02, -0.05, 0.0, 0.07) if hq else (0.06, -0.03, 0.0, -0.03, 0.06), low=-0.17)
    n = 6 if hq else 4
    # Behind: degrees from the middle of the back towards her left, length, and the way each swings.
    for k, (turn, end, streak) in enumerate(((-64, -0.38, 0), (-32, -0.45, 1), (0, -0.5, 0), (32, -0.47, 1), (64, -0.39, 0)) if hq else ((-46, -0.42, 0), (2, -0.49, 0), (46, -0.44, 0))):
        a = math.radians(turn)
        _lyra_curl(ctx, (0.19 * math.sin(a), 0.035 + 0.185 * math.cos(a), 0.1), (0.25 * math.sin(a), 0.055 + 0.22 * math.cos(a), end), 0.034 if hq else 0.026, 0.07 if hq else 0.078, n, 1 if turn > 0 else -1, streak, phase=k * 2.1, turns=1.35)
    for sign in (1, -1):
        # In front of the shoulder, and over the top of it.
        _lyra_curl(ctx, (sign * 0.196, -0.075, 0.075), (sign * 0.168, -0.218, -0.41 - 0.03 * sign), 0.026, 0.052, 8 if hq else 5, -sign, 1, phase=0.4 if sign > 0 else 3.3, turns=1.5)
        _lyra_curl(ctx, (sign * 0.2, 0.015, 0.075), (sign * 0.268, -0.09, -0.32), 0.03, 0.068, n, sign, 0, phase=2.2)


def _lyra_tiara(ctx):
    """The gold tiara: a band rising in scrolls to a green stone at the peak, a fine chain with a small green drop on the
    forehead, and pearls looped along the side of her hair."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = [(0.0, -0.206, 0.172), (0.058, -0.204, 0.171), (0.115, -0.182, 0.166), (0.168, -0.128, 0.154), (0.205, -0.055, 0.138), (0.214, 0.015, 0.124)]
    if not hq:
        half = [half[i] for i in (0, 1, 2, 4)]
    tall = (0.05, 0.036, 0.034, 0.03, 0.022, 0.012) if hq else (0.125, 0.06, 0.075, 0.03)
    points = [((-x, y, z), h) for (x, y, z), h in list(zip(half, tall))[:0:-1]] + list(zip(half, tall))
    with mb.bound_to("head"):
        rings = []
        for (x, y, z), h in points:
            out = Vector((x, y, 0)).normalized() * 0.009
            low, top = Vector((x, y, z)), Vector((x * 0.97, y * 0.97, z + h))
            rings.append([_at(ctx, *(p + o)) for p, o in ((low, out), (top, out * 0.5), (top, -out * 0.5), (low, -out))])
        mb.loft(rings, "gold")
        front = Vector((0, -1, 0))
        if hq:
            for sign in (1, -1):
                for x, y, z, r, start in ((0.055, -0.204, 0.237, 0.037, 215), (0.126, -0.172, 0.216, 0.031, 215)):
                    way = Vector((-y * sign, x, 0)) * sign
                    _scroll(ctx, _at(ctx, sign * x, y, z), way, r, 0.0085, "gold", 1.15, start if sign > 0 else 180 - start, 8, -sign)
            # The peak: a pointed gold leaf round the stone.
            rings = [[_at(ctx, x, -0.207 - d, z) for x, z in ((0, 0.196), (0.026, 0.246), (0, 0.325), (-0.026, 0.246))] for d in (-0.008, 0.008)]
            mb.loft(rings, "gold")
        mb.sphere(_at(ctx, 0, -0.216 if hq else -0.212, 0.243 if hq else 0.228), ((0.0135 if hq else 0.02) * s, 0.012 * s, (0.026 if hq else 0.032) * s), 6 if hq else 4, 4 if hq else 2, "faction_b", smooth=False)
        # The brow chain and its drop.
        chain = [(-0.142, -0.176, 0.15), (-0.08, -0.204, 0.132), (0, -0.211, 0.127), (0.08, -0.204, 0.132), (0.142, -0.176, 0.15)]
        _wire(ctx, [_at(ctx, *p) for p in (chain if hq else chain[1:4])], 0.0045 if hq else 0.006, "gold", front)
        mb.sphere(_at(ctx, 0, -0.212, 0.107), ((0.0095 if hq else 0.014) * s, 0.009 * s, (0.017 if hq else 0.02) * s), 5 if hq else 4, 3 if hq else 2, "faction_b", smooth=False)
        # Fine gold chains strung with pearls, looped from the ends of the band back into the crown.
        for sign in (1, -1) if hq else ():
            for loop, beads in (([(0.21, -0.03, 0.13), (0.236, 0.02, 0.083), (0.232, 0.085, 0.09), (0.176, 0.16, 0.16)], (3,)), ([(0.206, -0.055, 0.14), (0.242, -0.005, 0.05), (0.24, 0.09, 0.04), (0.18, 0.18, 0.12)], (1, 3, 4))):
                run = [_at(ctx, sign * p[0], p[1], p[2]) for p in _cr_curve(loop, 6)]
                _wire(ctx, run, 0.005, "gold", lambda p: p - ctx.centre)
                for k in beads:
                    mb.sphere(run[k], 0.0145 * s, 4, 2, "enamel", smooth=False)


def _lyra_face(ctx):
    """Lyra's face: the winged lashes and full lips she had at sixteen, closed in a gentle smile."""
    mb, s = ctx.mb, ctx.s
    mb.plain = set(mb.plain) | {"wood_red", "leather"}
    _vane_eyes(ctx, brow=((0.03, -0.193, 0.086), (0.128, -0.166, 0.092), 0.014))
    with mb.bound_to("head"):
        _crew_nose(ctx)
        if ctx.hq:
            for sign in (1, -1):
                x = sign * 0.078
                mb.plate([_at(ctx, x + sign * 0.032, -0.181, 0.058), _at(ctx, x + sign * 0.05, -0.178, 0.05), _at(ctx, x + sign * 0.062, -0.168, 0.068)], 0.006 * s, "eye_dark")
            _closed_lips(ctx, ((-0.052, -0.09, -0.094), (-0.03, -0.096, -0.114), (-0.011, -0.095, -0.123), (0.011, -0.095, -0.123), (0.03, -0.096, -0.114), (0.052, -0.09, -0.094)), ((-0.056, -0.0905), (-0.025, -0.1035), (0.025, -0.1035), (0.056, -0.0905)), "wood_red")
        else:
            _armada_mouth(ctx, ((-0.046, -0.09, -0.096), (0.0, -0.1, -0.117), (0.046, -0.09, -0.096)), "wood_red")


def royal_wind_reader(ctx):
    """Lyra, from her portrait: an ivory gown with a high gold-edged collar and gold wind-swirls, split so she can run and
    fight; a gold necklace with a green stone; full white sleeves; and an emerald mantle over both shoulders, edged in gold,
    held by two round gold brooches and falling as a cape behind her."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"enamel", "faction_b"}
    # Her sleeves and collar replace these.
    _shed(ctx, {"upper_arm.L", "upper_arm.R", "lower_arm.L", "lower_arm.R"} | (set() if hq else {"neck"}))
    _shed(ctx, {"head"}, _under_hair(ctx))
    _lyra_hair(ctx)
    _lyra_tiara(ctx)
    _lyra_face(ctx)

    def front(x, z, lift):
        return Vector((x * s, _body_y(ctx, _BASE_CHEST, x, z) - lift * s, z * s))
    forward = Vector((0, -1, 0))

    # ---- the gown: collar, embroidered bodice, belt and split skirt.
    with mb.bound_to("chest"):
        n = 8 if hq else 6
        up = 0.0 if hq else 0.012
        mb.lathe([((r + up) * s, z * s) for r, z in ((0.1, 1.325), (0.112, 1.388), (0.121, 1.39), (0.124, 1.412))], n, lambda i, _j: "gold" if i else "enamel", smooth=False)
        necklace = [(-0.092, 1.345), (-0.06, 1.305), (0.0, 1.278), (0.06, 1.305), (0.092, 1.345)]
        _wire(ctx, [front(x, z, 0.012) for x, z in (necklace if hq else necklace[::2])], 0.0065 if hq else 0.008, "gold", forward)
        mb.sphere(front(0, 1.255, 0.014), (0.02 * s, 0.012 * s, 0.026 * s), 6 if hq else 4, 3 if hq else 2, "faction_b", smooth=False)
        # The gold neckline running down to a point, with wind-swirls curling out of it.
        for sign in (1, -1):
            edge = [(0.082, 1.33), (0.062, 1.24), (0.0, 1.14)]
            _wire(ctx, [front(sign * x, z, 0.007) for x, z in (edge if hq else edge[::2])], 0.0075 if hq else 0.01, "gold", forward)
            if hq:
                _scroll(ctx, front(sign * 0.036, 1.115, 0.008), (1, 0, 0), 0.03, 0.006, "gold", 1.3, 90, 7, sign)
    if hq:
        with mb.bound_to("hips"):
            mb.sphere(Vector((0, -0.158, 0.905)) * s, (0.026 * s, 0.016 * s, 0.022 * s), 6, 2, "faction_b", smooth=False)
    skirt = [(0.188, 0.138, 0.14, 0.945, "hips", 6, 0), (0.222, 0.172, 0.186, 0.79, "hips", 11, 0), (0.262, 0.212, 0.232, 0.62, _skirt_bone, 19, 0), (0.29, 0.236, 0.262, 0.455, _skirt_bone, 27, 0), (0.294, 0.24, 0.266, 0.42, _skirt_bone, 28, 0)]
    _draped(ctx, skirt if hq else [skirt[0], *skirt[2:]], 10 if hq else 7, 0.018, lambda i, j, side: "gold" if side == "edge" or i == (3 if hq else 2) else "enamel", fold=0.012)
    if hq:
        # Wind-swirls on the front panels.
        for sign in (1, -1):
            with mb.bound_to("thigh.L" if sign > 0 else "thigh.R"):
                a = math.radians(41)
                for z, r, rx, ry in ((0.55, 0.055, 0.279, 0.23),):
                    _scroll(ctx, Vector((sign * rx * math.sin(a), -ry * math.cos(a), z)) * s, (math.cos(a) * ry, sign * math.sin(a) * rx * 0.7, 0), r, 0.0075, "gold", 1.4, 90 - sign * 60, 8, sign)

    # ---- full white sleeves, gathered into gold cuffs.
    for side in ("L", "R"):
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.05, -0.02), (0.082, 0.13), (0.062, 0.285)], "enamel", lq=(-0.01, 0.28, 0.066, 0.09))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.058, -0.02), (0.085, 0.13), (0.052, 0.18)], "enamel", lq=(-0.01, 0.17, 0.078, 0.1))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.058, 0.172), (0.062, 0.212)], "gold", lq=(0.165, 0.212, 0.074, 0.074))

    # ---- the mantle: over both shoulders, lifting with the arms, and falling behind as a cape.
    def cape_bone(turn):
        return "upper_arm.L" if 58 < turn < 128 else "upper_arm.R" if 232 < turn < 302 else "chest"
    mantle = [(0.122, 0.116, 0.125, 1.39, "chest", 24, 0), (0.205, 0.158, 0.17, 1.368, "chest", 27, 0), (0.3, 0.195, 0.205, 1.322, cape_bone, 30, 0), (0.338, 0.206, 0.226, 1.2, cape_bone, 40, 0), (0.344, 0.212, 0.232, 1.172, cape_bone, 41, 0)]
    _draped(ctx, mantle if hq else [mantle[i] for i in (0, 2, 3, 4)], 11 if hq else 8, 0.016, lambda i, j, side: "gold" if side == "edge" or i == (3 if hq else 2) else "faction_b", pad=0.012)
    across, rings = (-1, -0.88, -0.45, 0, 0.45, 0.88, 1) if hq else (-1, -0.84, 0.84, 1), []
    cols = len(across) - 1
    cape = [("chest", 1.29, 0.2, 0.185), ("chest", 1.1, 0.215, 0.215), ("hips", 0.86, 0.24, 0.262), ("hips", 0.52, 0.27, 0.332), ("hips", 0.485, 0.273, 0.338)]
    for bone, z, half, back in cape if hq else [cape[0], *cape[2:]]:
        sheet = []
        for c, u in enumerate(across):
            wave = (0.016 if c % 2 else -0.012) * (1.3 - z) / 0.8
            sheet.append(Vector((half * u, back - 0.05 * u * u + wave, z)) * s)
        rings.append((bone, sheet + [p + Vector((0, 0.016, 0)) * s for p in reversed(sheet)]))
    cs._rook_solid(mb, rings, lambda i, j: "gold" if j in (0, cols - 1, cols, cols + 1, 2 * cols, 2 * cols + 1) or i == len(rings) - 2 else "faction_b")
    with mb.bound_to("chest"):
        for sign in (1, -1):
            # A fold of the mantle hanging from each brooch down to the belt, edged in gold.
            fall = [(1.325, 0.09, 0.16), (1.2, 0.1, 0.2), (1.085, 0.1, 0.19)]
            _hug_panel(ctx, lambda x, z: _body_y(ctx, _BASE_CHEST, x, z), [(z, sign * a, sign * b) for z, a, b in (fall if hq else fall[::2])], "faction_b", lift=0.022, wall=0.026)
            _wire(ctx, [front(sign * a, z, 0.026) for z, a, _b in (fall if hq else fall[::2])], 0.0085 if hq else 0.011, "gold", forward)
            with mb.xf(_scrap_facing(ctx, Vector((sign * 0.112, -0.182, 1.318)) * s, (sign * 0.35, -1, 0.3))):
                if hq:
                    mb.lathe([(0.044, -0.014), (0.046, 0.006), (0.032, 0.01), (0.012, 0.007), (0.009, 0.018)], 7, lambda i, _j: "gold_dark" if i == 2 else "gold", smooth=False)
                else:
                    mb.lathe([(0.05, -0.012), (0.044, 0.014)], 6, "gold", smooth=False)

def _shed(ctx, bones, where=lambda p: True):
    """Takes away what has been built so far on these bones, for parts that hair, sleeves or armour hide completely. where
    narrows it to faces whose corners it accepts, given as scaled points."""
    mb = ctx.mb
    gone = [bone in bones and where(p) for bone, p in zip(mb.vert_bones, mb.verts)]
    mb.faces = [f for f in mb.faces if not all(gone[i] for i in f[0])]
    used = sorted({i for f in mb.faces for i in f[0]})
    index = {old: new for new, old in enumerate(used)}
    mb.verts, mb.vert_bones = [mb.verts[i] for i in used], [mb.vert_bones[i] for i in used]
    mb.faces = [(tuple(index[i] for i in face), color, smooth) for face, color, smooth in mb.faces]


def _under_hair(ctx, low=-0.07):
    """For _shed: the back of the skull down to the head-relative height low, and its top, which a head of hair covers."""
    return lambda p: (p - ctx.centre).z > low * ctx.s and ((p - ctx.centre).y > 0.02 * ctx.s or (p - ctx.centre).z > 0.17 * ctx.s)


def _warden_great_helm(ctx):
    """Malakor's great helm: tall, flat-topped and riveted, with a strip down the front, bands round the top and the eyes, and a
    flared lower edge. The eye slit is cut right through it: his head isn't built, only the fire inside, and a wisp of it
    escapes at one end."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    plate, trim = "faction_a", "iron_light"
    _shed(ctx, {"head"})
    slit = 50
    half = (15, 32, slit, 59, 66, 94, 122, 152) if hq else (slit, 64, 116)
    turns = [-a for a in half[::-1]] + [0] + list(half) + [180]
    # (radius, z, how far the band round the eyes stands out there)
    rows = [(0.292, -0.215, 0), (0.264, -0.165, 0), (0.256, -0.04, 0), (0.256, -0.028, 1), (0.254, 0.022, 1), (0.252, 0.084, 1), (0.25, 0.128, 1), (0.25, 0.14, 0), (0.234, 0.345, 0), (0.248, 0.352, 0), (0.244, 0.425, 0)]
    if not hq:
        rows = [rows[i] for i in (0, 1, 3, 4, 5, 6)] + [(0.24, 0.35, 0), (0.246, 0.425, 0)]
    lo = next(i for i, r in enumerate(rows) if r[1] == 0.022)
    raised = 59 if hq else slit

    def skin(turn, r, z, band=0.0):
        a = math.radians(turn)
        r += 0.014 * band * (abs(turn) <= raised) + 0.008 * (turn == 0)  # The plates meet in a slight ridge at the front.
        return _at(ctx, r * math.sin(a), -r * math.cos(a), z)
    count = len(turns)
    first = turns.index(-slit)
    last = turns.index(slit)
    with mb.bound_to("head"):
        ids = [[mb._push(skin(t, r, z, band)) for t in turns] for r, z, band in rows]
        for i in range(len(rows) - 1):
            for j in range(count):
                if i == lo and first <= j < last:
                    continue  # The slit.
                k = (j + 1) % count
                eyes = first - (1 if hq else 0) <= j < last + (1 if hq else 0) and lo - 1 <= i <= lo + 1
                color = trim if eyes or i == len(rows) - 2 or i == 0 else plate
                mb.faces.append(((ids[i][j], ids[i][k], ids[i + 1][k], ids[i + 1][j]), color, False))
        mb.faces.append((tuple(reversed(ids[0])), plate, False))
        mb.faces.append((tuple(ids[-1]), plate, False))
        # Inside the slit: warm-lit edges, and the fire set well back.
        inner = [[mb._push(skin(t * 0.97, 0.205, z)) for t in turns[first:last + 1]] for z in (0.026, 0.08)]
        low, top = ids[lo][first:last + 1], ids[lo + 1][first:last + 1]
        for k in range(last - first):
            mb.faces.append(((low[k], low[k + 1], inner[0][k + 1], inner[0][k]), "rust_dark", False))
            mb.faces.append(((inner[1][k], inner[1][k + 1], top[k + 1], top[k]), "rust_dark", False))
            mb.faces.append(((inner[0][k], inner[0][k + 1], inner[1][k + 1], inner[1][k]), "ember", False))
        mb.faces.append(((low[0], inner[0][0], inner[1][0], top[0]), "rust_dark", False))
        mb.faces.append(((inner[0][-1], low[-1], top[-1], inner[1][-1]), "rust_dark", False))
        if hq:
            # The heart of the fire: ragged yellow tongues in front of the orange.
            tongues = [(-42, 0.036, 0.05), (-28, 0.03, 0.062), (-14, 0.034, 0.05), (0, 0.03, 0.066), (14, 0.034, 0.05), (28, 0.03, 0.06), (42, 0.036, 0.052)]
            mb.loft([[skin(t, r, z) for r, z in ((0.213, a), (0.213, b), (0.203, b), (0.203, a))] for t, a, b in tongues], "lamp")

        # The strip down the front, above and below the slit, with a ridge like the plates under it.
        strips = ([(0.2645, 0.0845), (0.262, 0.13), (0.249, 0.15), (0.233, 0.348)], [(0.27, 0.0215), (0.27, -0.03), (0.256, -0.05), (0.264, -0.165)])
        for strip in strips:
            rings = []
            for r, z in strip if hq else (strip[0], (0.242, 0.35) if strip[0][1] > 0.05 else strip[-1]):
                ring = ((0.044, -0.01), (0.038, 0.012), (0.0, 0.022), (-0.038, 0.012), (-0.044, -0.01)) if hq else ((0.046, -0.01), (0.0, 0.026), (-0.046, -0.01))
                rings.append([_at(ctx, x, -(math.sqrt(r * r - x * x) + d), z) for x, d in ring])
            mb.loft(rings, trim)

        def rivet(turn, r, z, size=0.0125):
            mb.sphere(skin(turn, r, z), size * s, 4, 2, "silver", smooth=False)
        if hq:
            for z, r in ((0.17, 0.262), (0.24, 0.258), (0.31, 0.252), (-0.075, 0.27), (-0.13, 0.275)):
                for turn in (-6.5, 6.5):
                    rivet(turn, r, z)
            for turn in (-150, -110, -75, -45, -16, 16, 45, 75, 110, 150):
                rivet(turn, 0.247, 0.388)
            for turn in (-54.5, 54.5):
                for z in (0.0, 0.106):
                    rivet(turn, 0.266, z)
            for turn in (-28, 28):
                rivet(turn, 0.264, 0.106)
                rivet(turn, 0.268, -0.003)
            for turn in (-140, -95, -60, -25, 25, 60, 95, 140):
                rivet(turn, 0.277, -0.19)
            # Old blows, cut into the plate.
            for a, b in (((-36, 0.19), (-22, 0.29)), ((-24, 0.2), (-37, 0.27)), ((38, 0.24), (24, 0.31)), ((-40, -0.13), (-24, -0.06)), ((34, -0.07), (46, -0.14)), ((-100, 0.1), (-84, 0.22))):
                mb.tube(skin(a[0], 0.2445, a[1]) if a[1] > 0 else skin(a[0], 0.2595, a[1]), skin(b[0], 0.2415, b[1]) if b[1] > 0 else skin(b[0], 0.2575, b[1]), 0.004 * s, sides=3, color="iron")
        else:
            for z, r in ((0.2, 0.262), (0.31, 0.252), (-0.09, 0.27)):
                for turn in (-8, 8):
                    rivet(turn, r, z, 0.016)
            for turn in (-52, 52):
                rivet(turn, 0.25, 0.375, 0.018)
        # The wisp of flame, licking out of the end of the slit on his left.
        tongues = [[(0.188, -0.178, 0.05, 0.022), (0.238, -0.16, 0.056, 0.034), (0.266, -0.13, 0.1, 0.03), (0.25, -0.112, 0.15, 0.016), (0.278, -0.09, 0.2, 0.002)],
                   [(0.232, -0.158, 0.05, 0.016), (0.285, -0.13, 0.062, 0.023), (0.318, -0.1, 0.1, 0.016), (0.306, -0.088, 0.148, 0.002)]]
        for wisp in tongues:
            run = _cr_curve(wisp, 7 if hq else 4)
            _wire(ctx, [_at(ctx, *p[:3]) for p in run], [max(0.002, p[3]) for p in run], "ember", (0.3, -1, 0.2), 4 if hq else 3)
        if hq:
            core = _cr_curve([(0.19, -0.195, 0.052, 0.01), (0.238, -0.18, 0.058, 0.02), (0.264, -0.15, 0.098, 0.014), (0.255, -0.13, 0.14, 0.002)], 5)
            _wire(ctx, [_at(ctx, *p[:3]) for p in core], [p[3] for p in core], "lamp", (0.3, -1, 0.2), 3)
            for x, y, z, r in ((0.35, -0.09, 0.15, 0.012), (0.262, -0.09, 0.245, 0.01), (0.33, -0.06, 0.235, 0.009)):
                mb.tube(_at(ctx, x, y, z - r), _at(ctx, x + 0.006, y, z + 1.8 * r), r * s, 0.002 * s, sides=4, color="ember")
            # A riveted seam up the back.
            seam = [[_at(ctx, x, math.sqrt(r * r - x * x) + d, z) for x, d in ((0.04, -0.01), (0.034, 0.012), (-0.034, 0.012), (-0.04, -0.01))] for r, z in ((0.266, -0.16), (0.257, -0.04), (0.252, 0.14), (0.236, 0.346))]
            mb.loft(seam, trim)
            for z, r in ((-0.11, 0.277), (0.03, 0.27), (0.16, 0.264), (0.28, 0.255)):
                for turn in (174.5, 185.5):
                    rivet(turn, r, z)


def _warden_keys(ctx, hang, r):
    """The old brass keys on their iron ring, hung from the front of his collar at the scaled point hang."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    big = 1.0 if hq else 1.2
    with mb.bound_to("chest"):
        # The staple, and the ring.
        mb.box(tuple(hang + Vector((0, 0.004, 0.006)) * s), (0.05 * s, 0.04 * s, 0.036 * s), "iron_light")
        centre = hang + Vector((0, -0.022, -r)) * s
        _syndicate_hoop(ctx, Matrix.Translation(centre) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(s, 4), r, 0.0135 if hq else 0.017, "iron_light", n=12 if hq else 7, m=4 if hq else 3)
        for k, (turn, long, color) in enumerate(((-64, 0.135, "brass"), (-34, 0.16, "gold_dark"), (-4, 0.175, "brass"), (28, 0.155, "gold_dark"), (60, 0.14, "brass")) if hq else ((-66, 0.13, "brass"), (-34, 0.155, "gold_dark"), (0, 0.17, "brass"), (34, 0.155, "gold_dark"), (66, 0.13, "brass"))):
            a = math.radians(turn)
            on_ring = centre + Vector((r * math.sin(a), -0.012 - 0.007 * (k % 2), -r * math.cos(a))) * s
            swing = Matrix.Translation(on_ring) @ Matrix.Rotation(-math.radians(turn * 0.5), 4, "Y") @ Matrix.Scale(s * big, 4)
            if hq:
                _syndicate_hoop(ctx, swing @ Matrix.Translation((0, 0, -0.024)) @ Matrix.Rotation(math.pi / 2, 4, "X"), 0.026, 0.009, color, n=7)
            with mb.xf(swing):
                if not hq:
                    mb.box((0, 0, -0.02), (0.058, 0.02, 0.05), color)
                mb.tube((0, 0, -0.045), (0, 0, -long), 0.0095, sides=4, color=color)
                side = 1 if k % 2 else -1
                mb.box((side * 0.02, 0, -long + 0.014), (0.036, 0.013, 0.024 if hq else 0.044), color)
                if hq:
                    mb.box((side * 0.017, 0, -long + 0.044), (0.03, 0.013, 0.015), color)


def prison_warden(ctx):
    """Malakor, from his portrait: a riveted great helm with fire behind the eye slit, a wide plate collar carrying an iron
    ring of old brass keys on his chest, studded dark armour, and layered shoulder plates with short spikes."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    mb.plain = set(mb.plain) | {"faction_a", "faction_c", "leather_dark"}
    plate, trim = "faction_a", "iron_light"
    _warden_great_helm(ctx)

    # ---- the studded coat of plates, one dark shell per bone over the torso.
    chest = [(0.262, 0.2, 1.05), (0.33, 0.212, 1.28), (0.17, 0.14, 1.38)]
    spine = [(0.24, 0.182, 0.92), (0.262, 0.198, 1.075)]
    sides = ctx.q["torso"]
    for bone, rows in (("chest", chest), ("spine", spine)):
        with mb.bound_to(bone):
            mb.loft([_body_ring(ctx, *row, sides) for row in rows], "leather_dark")
            for x, z in ((-0.3, 1.2), (-0.2, 1.2), (0.2, 1.2), (0.3, 1.2), (-0.26, 1.1), (-0.15, 1.1), (0.15, 1.1), (0.26, 1.1)) if bone == "chest" else ((-0.22, 1.0), (-0.11, 1.0), (0.0, 1.0), (0.11, 1.0), (0.22, 1.0)):
                if hq or x:
                    mb.sphere((x * s, _body_y(ctx, rows, x, z) - 0.002 * s, z * s), (0.017 if hq else 0.024) * s, 4, 2, trim, smooth=False)

    # ---- the wide plate collar, and the keys.
    collar = [(0.19, 0.165, 1.372), (0.25, 0.212, 1.315), (0.3, 0.25, 1.262), (0.307, 0.257, 1.255), (0.307, 0.257, 1.225)]
    fit = 1.0 if hq else 1.05
    with mb.bound_to("chest"):
        rings = [_body_ring(ctx, rx * fit, ry * fit, z, sides) for rx, ry, z in (collar if hq else (collar[0], collar[2], collar[4]))]
        mb.loft(rings, lambda i, _j: trim if i >= (2 if hq else 1) else plate)
        for turn in (-78, -52, -27, 27, 52, 78) if hq else (-34, 34):
            a = math.radians(turn)
            mb.sphere(Vector((0.277 * w * fit * math.sin(a), -0.233 * g * fit * math.cos(a), 1.29)) * s, (0.0165 if hq else 0.022) * s, 4, 2, "silver", smooth=False)
    _warden_keys(ctx, Vector((0, -0.257 * g * fit * (1.0 if hq else 1.0) - 0.008, 1.242)) * s, 0.078 if hq else 0.085)

    # ---- layered shoulder plates, each with short spikes pointing up and out.
    for side in ("L", "R"):
        _plate_pauldron(ctx, side, (0.392, 0.0, 1.292), 26, 1.12, ("chest", "upper_arm." + side), plate, trim,
                        [(0.194, 0.214, -0.015, -0.085, 100), (0.2, 0.22, -0.09, -0.155, 84)] if hq else [(0.198, 0.22, -0.015, -0.085, 95), (0.2, 0.226, -0.08, -0.15, 80)],
                        [(74, -120), (74, -72), (74, -24), (74, 40)], [(34, -80, 0.13, 0.037), (18, 30, 0.13, 0.037), (56, -14, 0.14, 0.037)], rivet="silver")
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.094, 0.01), (0.122, 0.02), (0.104, 0.17), (0.118, 0.182), (0.116, 0.215)], lambda i, _j: trim if i in (0, 3) else plate, lq=(0.02, 0.21, 0.14, 0.125))
        _crew_cuff(ctx, f"shin.{side}", [(0.12, -0.03), (0.152, -0.01), (0.146, 0.05), (0.132, 0.06), (0.12, 0.26)], lambda i, _j: trim if i < 2 else plate, lq=(-0.03, 0.24, 0.17, 0.15))

    # ---- a plain dark tabard under a studded belt, so nothing competes with the keys, and the cape.
    tabard(ctx, "faction_c", length=0.4)
    with mb.bound_to("hips"):
        mb.box((0, -0.292 * s, 0.905 * s), (0.13 * s, 0.03 * s, 0.1 * s), trim)
        if hq:
            mb.box((0, -0.306 * s, 0.905 * s), (0.075 * s, 0.022 * s, 0.05 * s), "leather_dark")
            for turn in (-62, -38, 38, 62):
                a = math.radians(turn)
                mb.sphere(Vector((0.284 * math.sin(a), -0.284 * math.cos(a), 0.905)) * s, 0.017 * s, 4, 2, trim, smooth=False)
            for x in (-0.11, 0.0, 0.11):
                mb.sphere((x * s, -0.297 * s, 0.47 * s), 0.018 * s, 4, 2, trim, smooth=False)
    # The cape hangs from under the collar, clear of the back plates.
    rows, cols = 3 if hq else 2, 6 if hq else 3
    rings = []
    for r in range(rows + 1):
        k = r / rows
        z, half, back = 1.27 - 0.95 * k, 0.36 + 0.21 * k, 0.335 + 0.11 * k
        sheet = []
        for c in range(cols + 1):
            u = 2 * c / cols - 1
            sheet.append(Vector((half * u, back - 0.13 * (1 - 0.5 * k) * u * u + (0.022 if c % 2 else -0.014) * k, z)) * s)
        rings.append(sheet + [p + Vector((0, 0.02, 0)) * s for p in reversed(sheet)])
    with mb.bound_to("chest"):
        mb.loft(rings, "faction_c")


def assassin_gear(ctx):
    """Sable: a weathered double-breasted grey coat with pewter buttons over a dark vest, crossed leather
    bandoliers with a bone-handled dagger across her chest, twin daggers at her left hip, knife bracers,
    a steel-bracketed recurve bow and a quiver of green-fletched poison arrows, and a poison bottle."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sides = q["torso"]

    def shell(bone, rows, color):
        with mb.bound_to(bone):
            mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=hq)

    shell("chest", [(0.25, 0.175, 1.06), (0.31, 0.2, 1.24), (0.16, 0.12, 1.38)], "faction_a")
    shell("spine", [(0.22, 0.165, 0.95), (0.25, 0.175, 1.1)], "faction_a")
    with mb.bound_to("chest"):
        # The dark vest shows in a V at the throat; the coat's front laps over it, buttoned twice.
        mb.plate([(-0.06 * s, -0.2 * g * s, 1.35 * s), (0.06 * s, -0.2 * g * s, 1.35 * s), (0, -0.19 * g * s, 1.2 * s)], 0.024 * s, "cloth_black")
        for sign in (1, -1):
            for k in range(3 if hq else 2):
                z = 1.17 - k * (0.07 if hq else 0.1)
                depth = (0.175 + 0.025 * max(0.0, z - 1.06) / 0.18) * g * s + (0.006 if hq else -0.006) * s - (0.004 * s if z < 1.05 else 0.0)
                mb.sphere((sign * 0.055 * s, -depth, z * s), 0.014 * s, 5 if hq else 4, 3, "faction_b", smooth=False)

        def on_chest(u, flip):
            x = (0.27 - 0.52 * u) * w * s * (-1 if flip else 1)
            z = (1.3 - 0.24 * u) * s
            depth = (0.21 - 0.025 * u) * g * s
            return Vector((x, -depth * math.sqrt(max(0.05, 1 - (x / (0.31 * w * s)) ** 2)) - 0.014 * s, z))

        # Two bandoliers crossing her chest.
        for flip in (False, True):
            strap = [on_chest(k / 6, flip) for k in range(7)]
            mb.path(strap, [0.022 * s] * len(strap), 4, "leather")
        # The bone-handled dagger, sheathed diagonally along one strap.
        top, low = on_chest(0.2, False) + Vector((0, -0.018 * s, 0)), on_chest(0.72, False) + Vector((0, -0.02 * s, 0))
        mb.tube(top, low, 0.024 * s, 0.014 * s, sides=4, color="leather_dark")
        grip_end = top + (top - low).normalized() * 0.1 * s
        mb.tube(top, grip_end, 0.016 * s, sides=4 if hq else 3, color="enamel")
        if hq:
            mb.box(tuple(top), (0.07 * s, 0.02 * s, 0.02 * s), "iron_light")

    with mb.bound_to("hips"):
        # Hips wider than the waist: most of what makes her silhouette read as a woman's.
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.27, 0.185, 0.68), (0.33, 0.2, 0.8), (0.235, 0.165, 0.95))], "faction_a", smooth=hq)
        if not hq:
            # The base LQ belt's buckle would be a bright patch in the middle of a dark waist.
            mb.box((0, -0.18 * g * s, 0.93 * s), (0.11 * s, 0.04 * s, 0.09 * s), "leather_dark")
        # Twin curved daggers at her left hip.
        for dy in (0.06, 0.14):
            start = Vector((0.235 * w * s, dy * s - 0.04 * s, 0.98 * s))
            sheath = [start, start + Vector((0.05 * w * s, 0.02 * s, -0.2 * s)), start + Vector((0.07 * w * s, 0.05 * s, -0.36 * s))]
            mb.path(sheath, [0.022 * s, 0.02 * s, 0.01 * s], 4 if hq else 3, "leather_dark")
            mb.tube(start, start + Vector((-0.01 * s, -0.01 * s, 0.1 * s)), 0.014 * s, sides=4 if hq else 3, color="iron_light")
        # The poison bottle on her right hip.
        at = Vector((-0.2 * w * s, -0.165 * g * s, 0.82 * s))
        mb.sphere(at, (0.05 * s, 0.04 * s, 0.065 * s), 6 if hq else 4, 3, "grass", smooth=False)
        mb.tube(at + Vector((0, 0, 0.05 * s)), at + Vector((0.01 * s, 0.01 * s, 0.12 * s)), 0.02 * s, 0.024 * s, sides=4, color="leather")
    columns = 6 if hq else 4
    for side, sign in (("L", 1), ("R", -1)):
        # The coat's skirts, one panel per leg so they part when she moves.
        rings = []
        for rx, ry, z in ((0.27, 0.19, 0.74), (0.3, 0.235, 0.62), (0.33, 0.27, 0.52)):
            ring = []
            for k in range(columns):
                a = math.radians(-89 + 178 * k / (columns - 1))
                ring.append((sign * rx * w * s * math.cos(a), ry * g * s * math.sin(a), z * s))
            rings.append(ring if sign > 0 else ring[::-1])
        with mb.bound_to(f"thigh.{side}"):
            mb.loft(rings, "faction_a", smooth=False)
        # Leather bracers with throwing knives along the outside of each forearm.
        near, far = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"][:2])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(near + (far - near) * 0.3, far - (far - near) * 0.05, 0.058 * s, 0.05 * s, sides=6 if hq else 4, color="leather")
            for k in range(2 if hq else 1):
                out = Vector((sign * (0.056 if hq else 0.049) * s, (0.018 - 0.036 * k) * s, 0))
                mb.tube(near + (far - near) * 0.38 + out, near + (far - near) * 0.85 + out, 0.009 * s, sides=3, color="iron_light")
    # Bow and quiver on her back: a recurve with steel brackets, venom dripping from its upper limb.
    with mb.bound_to("chest"):
        back = 0.2 * g * s
        bow = [(0.2 * w * s, back + 0.02 * s, 1.47 * s), (0.14 * w * s, back, 1.42 * s), (0.34 * w * s, back + 0.015 * s, 1.2 * s), (0.28 * w * s, back + 0.015 * s, 0.98 * s), (0.06 * w * s, back, 0.82 * s), (0.02 * w * s, back + 0.02 * s, 0.86 * s)]
        mb.path([Vector(p) for p in bow], [0.012 * s, 0.016 * s, 0.03 * s, 0.03 * s, 0.016 * s, 0.012 * s], 4, "wood_light")
        mb.tube(Vector(bow[1]), Vector(bow[-2]), 0.005 * s, sides=3, color="canvas")
        if hq:
            for p in (bow[2], bow[3]):
                mb.box(p, (0.05 * s, 0.05 * s, 0.03 * s), "iron_light")
            mb.sphere((bow[0][0], bow[0][1] - 0.01 * s, bow[0][2] - 0.03 * s), (0.012 * s, 0.012 * s, 0.02 * s), 4, 3, "grass", smooth=False)
        mb.tube((-0.15 * w * s, back, 1.0 * s), (-0.25 * w * s, back - 0.004 * s, 1.34 * s), 0.05 * s, 0.056 * s, sides=6 if hq else 4, color="leather")
        for dx, h in ((0.0, 0.2), (0.035, 0.16), (-0.03, 0.14)) if hq else ((0.0, 0.18), (0.03, 0.14)):
            base = Vector(((-0.25 * w + dx) * s, back - 0.004 * s, 1.34 * s))
            tip = base + Vector((-0.02 * s, 0, h * s))
            mb.tube(base, tip, 0.006 * s, sides=3, color="wood_light")
            mb.tube(tip, tip + Vector((0, 0, 0.05 * s)), 0.02 * s, 0.002, sides=4, color="grass")
    with mb.bound_to("head"):
        # Salt-matted strands escaping the cowl, and thin beaded braids along her jaw.
        for sign in (1, -1):
            mb.path([_at(ctx, sign * 0.14, -0.13, 0.08), _at(ctx, sign * 0.175, -0.16, -0.12), _at(ctx, sign * 0.165, -0.15, -0.34)], [0.03 * s, 0.038 * s, 0.012 * s], 5 if hq else 4, ctx.hero.hair)
            mb.sphere(_at(ctx, sign * 0.168, -0.16, -0.24), 0.02 * s, 5 if hq else 4, 3, "faction_b", smooth=False)
        if hq:
            # Heavy black kohl round her pale eyes, and a jagged crimson scar on her left cheekbone.
            for sign in (1, -1):
                ctx.mb.sphere(_at(ctx, sign * 0.078, -0.168, 0.03), (0.054 * s, 0.014 * s, 0.036 * s), 8, 4, "cloth_black")
            mb.path([_at(ctx, 0.06, -0.188, -0.0), _at(ctx, 0.095, -0.18, -0.035), _at(ctx, 0.085, -0.182, -0.055), _at(ctx, 0.125, -0.165, -0.085)], [0.004 * s, 0.007 * s, 0.007 * s, 0.003 * s], 3, "faction_c")
    _boot_cuffs(ctx, ctx.hero.boots, 1.2)


def _brill_cap(ctx):
    """Brill's charcoal watch cap: ribbed, rounded, and pulled down over his head, with a thick folded cuff."""
    n = 22 if ctx.hq else 10

    def ring(r, z):  # Wide ribs with narrow grooves between them.
        out = []
        for k in range(n):
            a, d = 2 * math.pi * (k + (0.36 if ctx.hq and k % 2 else 0.0) + 0.82) / n, r
            y = 0.022 - d * math.cos(a)
            out.append(_at(ctx, d * math.sin(a), y, z + 0.014 - 0.2 * y))  # Low at the nape, clear of his brows.
        return out
    cuff = ((0.226, 0.07), (0.24, 0.094), (0.239, 0.15), (0.214, 0.174))
    crown = ((0.212, 0.135), (0.208, 0.225), (0.162, 0.296), (0.05, 0.328))
    if not ctx.hq:
        cuff, crown = [(r * 1.03, z) for r, z in (cuff[0], cuff[2])], [(r * 1.02, z) for r, z in (crown[0], crown[1], crown[3])]
    with ctx.mb.bound_to("head"):
        for rows in (cuff, crown):
            ctx.mb.loft([ring(*row) for row in rows], lambda _i, j: "hair_black" if j % 2 and ctx.hq else "faction_c")


def _brill_beard(ctx, drop=0.0, braids=None, thick=1.0):
    """Brill's beard: full, wide and rounded, running up into his sideburns, with a moustache swept clear of his grin and
    three thin braids with brass beads. Below the collar it follows the chest. drop makes it that much longer; braids and
    thick are another outfit's braids."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("rock", "hair_gray", "rock_dark")
    first = len(mb.verts)

    def fall(y, z):
        """Lengthens the beard: the lower a point is, the further it drops and the more it stands out over the chest."""
        more = drop * max(0.0, min(1.0, (-0.18 - z) / 0.16))
        return (y - 0.3 * more, z - more) if more else (y, z)
    top = ((0, -0.156), (16, -0.152), (32, -0.118), (54, -0.064), (90, 0.05))
    columns = []
    for k in range(7 if hq else 5):
        u = 2 * k / (6 if hq else 4) - 1
        az = abs(90 * u)
        i = next(i for i in range(len(top) - 1) if az <= top[i + 1][0])
        z = top[i][1] + (top[i + 1][1] - top[i][1]) * (az - top[i][0]) / (top[i + 1][0] - top[i][0])
        column = [cs._beard_point(ctx, 90 * u, z, 0.2 * math.sqrt(1 - (z / 0.22) ** 2) + (0.004 if hq else 0.012))]
        for wide, deep, turn, mid, side in ((0.228, 0.25, 90, -0.188, -0.09), (0.25, 0.318, 82, -0.25, -0.175), (0.222, 0.35, 72, -0.305, -0.245), (0.13, 0.348, 60, -0.345, -0.3)):
            a = math.radians(turn * u)
            column.append(_at(ctx, wide * math.sin(a), *fall(-deep * math.cos(a), mid + (side - mid) * u * u)))
        columns.append(column if hq else [column[i] for i in (0, 1, 2, 4)])
    locks = [
        # Fat, rounded locks down the front and out to the sides, tucking in at their tips, then the sideburns.
        ([(0.056, -0.194, -0.146, 0.036), (0.074, -0.284, -0.206, 0.058), (0.07, -0.35, -0.276, 0.056), (0.046, -0.33, -0.338, 0.03)], 0, True),
        ([(0.112, -0.166, -0.122, 0.028), (0.158, -0.234, -0.182, 0.056), (0.15, -0.306, -0.246, 0.056), (0.116, -0.296, -0.306, 0.03)], 1, hq),
        ([(0.164, -0.11, -0.05, 0.026), (0.206, -0.15, -0.112, 0.048), (0.208, -0.214, -0.18, 0.054), (0.174, -0.25, -0.246, 0.03)], 0, True),
        ([(0.17, -0.092, 0.09, 0.014), (0.184, -0.08, 0.04, 0.018), (0.186, -0.084, -0.02, 0.026), (0.186, -0.12, -0.09, 0.03)], 0, hq),
    ]
    with mb.bound_to("head"):
        _cr_sheet(ctx, columns, tones[0], 0.05)
        _vane_lock(ctx, [(x, *fall(y, z), half) for x, y, z, half in ((0.0, -0.2, -0.156, 0.044), (0.004, -0.29, -0.215, 0.062), (0.0, -0.36, -0.29, 0.056), (-0.004, -0.34, -0.356, 0.032))], 5 if hq else 3, 0.03, 1, 1, 1.2, tones)
        for sign in (1, -1):
            for run, streak, low_too in locks:
                if low_too:
                    _vane_lock(ctx, [(sign * x, *fall(y - (0.0 if hq else 0.012), z), half) for x, y, z, half in run], 4 if hq else 3, 0.036, streak, sign, 1.2, tones)
            # The moustache, parted under the nose and swept out over the corners of his mouth.
            run = [(0.003, -0.224, -0.062, 0.012), (0.046, -0.232, -0.063, 0.02), (0.1, -0.208, -0.076, 0.026), (0.144, -0.182, -0.116, 0.027), (0.158, -0.192, -0.18, 0.005)]
            _vane_lock(ctx, [(sign * x, y, z, half) for x, y, z, half in run], 5 if hq else 3, 0.022, 1, sign, 1.1, tones)
        braids = braids or (((0.15, -0.3, -0.22), (0.16, -0.352, -0.3), (0.156, -0.36, -0.395)), ((-0.146, -0.302, -0.22), (-0.158, -0.354, -0.29), (-0.154, -0.362, -0.38)), ((-0.03, -0.36, -0.28), (-0.034, -0.394, -0.355), (-0.032, -0.398, -0.44)))
        for run in braids:
            n = 6 if hq else 3
            radii = (0.012, 0.019, 0.013, 0.02, 0.017, 0.003) if hq else (0.02, 0.025, 0.004)
            bead = 3 if hq else 0
            mb.path([_at(ctx, *p) for p in _cr_curve(run, n)], [r * thick * s for r in radii], 4 if hq else 3, lambda i, _j: "brass" if i == bead else tones[2] if i % 2 else tones[0])
    cs._rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z - 0.262 * s else None)


def _brill_face(ctx):
    """Brill's face: a broad nose, creased eyes, a gap-toothed smile, an anchor on his left cheek and a gold hoop."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin = ctx.hero.skin
    _crew_grin(ctx, ((0.078, -0.082, -0.092), (0.046, -0.09, -0.132), (0.0, -0.09, -0.15)), ((0.06, -0.089, -0.1), (0.036, -0.0915, -0.1155), (0.0, -0.0915, -0.12)) if hq else ((0.056, -0.086, -0.101), (0.032, -0.092, -0.118)), "wood_red", gap=0.006)
    _vane_eyes(ctx, brow=((0.026, -0.196, 0.094), (0.134, -0.168, 0.086), 0.018))
    with mb.bound_to("head"):
        for sign in (1, -1) if hq else (1,):
            if hq:
                mb.sphere(_at(ctx, sign * 0.208, 0.004, -0.006), (0.024 * s, 0.038 * s, 0.056 * s), 6, 3, skin)
            else:
                _cr_ear(ctx, sign)
        mb.sphere(_at(ctx, 0, 0.044, -0.004), (0.207 * s, 0.19 * s, 0.185 * s), 8 if hq else 6, 4 if hq else 3, "rock_dark", smooth=False)
        if hq:
            mb.sphere(_at(ctx, 0, -0.212, -0.026), (0.042 * s, 0.042 * s, 0.038 * s), 7, 4, skin)
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.036, -0.2, -0.032), (0.024 * s, 0.026 * s, 0.022 * s), 5, 3, skin)
                for run in (((0.058, -0.03), (0.092, -0.042), (0.112, -0.066)),):
                    mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in run], [0.001 * s, 0.0035 * s, 0.001 * s], 3, "skin_dark")
        else:
            mb.tube(_at(ctx, 0, -0.165, 0.02), _at(ctx, 0, -0.2, -0.038), 0.018 * s, 0.05 * s, sides=4, color=skin)
        # The anchor: ring and shank, stock, and flukes.
        r = 0.0052 if hq else 0.009
        for run in (((41, 0.006), (41, -0.066)), ((34, -0.012), (48, -0.012)), ((31, -0.044), (36, -0.062), (41, -0.068), (46, -0.062), (51, -0.044)) if hq else ((32, -0.044), (41, -0.068), (50, -0.044))):
            _head_ink(ctx, run, r, "navy", 0.003 if hq else 0.006)
        if hq:
            _head_ink(ctx, ((41, 0.006), (38.5, 0.014), (41, 0.022), (43.5, 0.014), (41, 0.006)), 0.0038, "navy", 0.003)
        m = 7 if hq else 5
        hoop = [_at(ctx, 0.224 + 0.01 * math.cos(t), -0.004 + 0.027 * math.cos(t), -0.082 + 0.03 * math.sin(t)) for t in [2 * math.pi * k / m for k in range(m)]]
        mb.path(hoop + [hoop[0]], [(0.0095 if hq else 0.012) * s] * (m + 1), 3, "gold")


def bosun_build(ctx):
    """Bosun Brill, from his portrait: a big, jolly barrel of a man. A ribbed charcoal watch cap, a ruddy, weathered face
    with a broad nose and a gap-toothed grin, a full grey-brown beard with beaded braids, a blue anchor on his left cheek
    and a gold hoop. A white and navy striped shirt under an open, tar-stained navy waistcoat with wide lapels, a coil of
    rope slung on his left shoulder and a brass bosun's whistle on a cord. Rolled sleeves over tattooed forearms, huge
    hands, a sagging belt with a knife, a marlinspike and rusted keys, patched trousers and cord-bound sea boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sides = 10 if hq else 6
    white, blue, coat = "cloth_white", "navy", "steel"
    mb.plain = {white, blue, "rock", "rock_dark", "hair_gray", "canvas_dark", "faction_c", "hair_black", "steel", "liftstone_dark", "rope", "wood_deck"}

    def ring(rx, ry, z, dy=0.0):
        return [(x, y + dy * g * s, z_) for x, y, z_ in _body_ring(ctx, rx, ry, z, sides)]

    # ---- the shirt: even hoops of white and navy from belt to collar, in step across the waist.
    chest_rows = ((1.06, 0.27, 0.2, -0.02), (1.14, 0.31, 0.23, -0.02), (1.22, 0.33, 0.235, -0.01), (1.3, 0.32, 0.22, 0.0), (1.38, 0.2, 0.15, 0.0))
    belly_rows = ((0.8, 0.25, 0.19, -0.02), (0.89, 0.29, 0.23, -0.05), (0.95, 0.31, 0.25, -0.06), (1.01, 0.31, 0.25, -0.05), (1.11, 0.27, 0.2, -0.02))

    def size(rows, z):
        i = next((i for i in range(len(rows) - 2) if z <= rows[i + 1][0]), len(rows) - 2)
        t = max(0.0, min(1.0, (z - rows[i][0]) / (rows[i + 1][0] - rows[i][0])))
        return [a + (b - a) * t for a, b in zip(rows[i][1:], rows[i + 1][1:])]

    def front(x, z, lift=0.0):
        """On the front of the shirt's chest, x and z unscaled."""
        rx, ry, dy = size(chest_rows, z)
        return Vector((x, (dy - ry * math.sqrt(max(0.05, 1 - (x / (rx * w)) ** 2)) * (0.98 if hq else 0.94)) * g - lift, z)) * s
    step = 0.053 if hq else 0.1
    for bone, rows, count, start in (("chest", chest_rows, 6 if hq else 3, 0), ("spine", belly_rows, 4 if hq else 3, -3 if hq else -2)):
        levels = [1.06 + step * (start + k) for k in range(count + 1)]
        with mb.bound_to(bone):
            mb.loft([ring(*[size(rows, z)[k] for k in (0, 1)], z, size(rows, z)[2]) for z in levels], lambda i, _j, start=start: white if (start + i) % 2 else blue, smooth=False)

    # ---- the open waistcoat, with wide lapels and old tar on it.
    vest = _crew_waistcoat(ctx, (("spine", ((0.3, 0.245, -0.045, 0.875, 44), (0.332, 0.277, -0.06, 0.97, 40), (0.302, 0.222, -0.02, 1.105, 33))), ("chest", ((0.298, 0.218, -0.02, 1.085, 33), (0.352, 0.258, -0.01, 1.215, 31), (0.338, 0.24, 0.0, 1.3, 33), (0.23, 0.175, 0.0, 1.39, 42)))), coat, blue, 0.024)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            rows = ((1.105, 33, 36), (1.262, 32, 63), (1.268, 32, 52), (1.31, 34, 58), (1.375, 42, 66)) if hq else ((1.11, 32, 37), (1.25, 32, 62), (1.375, 41, 64))
            mb.loft([[vest(sign * a, z, h)[0] for a, h in ((lo, 0.002), (lo, 0.022), (hi, 0.02), (hi, -0.004))] for z, lo, hi in rows], lambda _i, j: coat if j == 1 else blue)
    stains = (("chest", 78, 1.16, 9, 0.045), ("chest", -74, 1.13, 8, 0.036), ("spine", -56, 0.96, 9, 0.042), ("spine", 60, 0.93, 7, 0.032), ("chest", 160, 1.22, 9, 0.05), ("spine", 205, 0.99, 8, 0.04))
    for bone, az, z, wide, tall in stains[:3] if hq else ():
        reach = (1.0, 0.6, 0.9, 1.1, 0.65, 0.95, 0.7) if hq else (1.0, 0.65, 1.0, 0.8, 0.95)
        spots = [(math.cos(a) * u, math.sin(a) * u) for u, a in ((u, 0.4 + 2 * math.pi * k / len(reach)) for k, u in enumerate(reach))]
        with mb.bound_to(bone):
            mb.loft([[vest(az + x * wide * f, z + y * tall * f, h)[0] for x, y in spots] for f, h in ((1.0, -0.004), (0.88, 0.007))], "leather_dark")

    # ---- a thick neck, the head, and the whistle hanging below his beard.
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.42 * s), 0.115 * s * g, 0.105 * s * g, sides=8 if hq else 5, color=ctx.hero.skin)
    _brill_face(ctx)
    _brill_cap(ctx)
    _brill_beard(ctx)
    with mb.bound_to("chest"):
        hang = (-0.012, 1.112)
        for sign in (1, -1):
            run = ((0.2, 1.36), (0.15, 1.27), (0.08, 1.18), hang) if hq else ((0.17, 1.33), hang)
            mb.path([front(sign * x if (x, z) != hang else x, z, 0.008) for x, z in run], [(0.008 if hq else 0.011) * s] * len(run), 3, "rope")
        at = front(*hang, 0.026)
        mb.tube(at + Vector((-0.012, 0, -0.034)) * s, at + Vector((0.1, 0.0, -0.024)) * s, 0.024 * s, 0.017 * s, sides=6 if hq else 4, color="brass")
        if hq:
            mb.sphere(at + Vector((-0.02, 0, -0.042)) * s, (0.041 * s, 0.028 * s, 0.041 * s), 6, 4, "brass", smooth=False)
        else:
            mb.box(tuple(at + Vector((-0.02, 0, -0.036)) * s), (0.066 * s, 0.044 * s, 0.07 * s), "brass")

    # ---- the coil of rope on his left shoulder: turns side by side, down the front, under the arm and up the back.
        for k in range(3 if hq else 2):
            x, low = (0.205 + 0.046 * k, 1.1 - 0.014 * k) if hq else (0.215 + 0.062 * k, 1.1)

            def turn(z, back, x=x):
                az = min((abs(vest(a, z)[0].x / s - x), a) for a in range(34, 88, 3))[1]
                return vest(180 - az if back else az, z, (0.034 if z > 1.12 else 0.026) if hq else 0.056)[0]
            fore = [turn(z, False) for z in ((low, 1.17, 1.26, 1.34) if hq else (low, 1.25))]
            over = [Vector((x * 0.98, y, (1.415 if hq else 1.475) - 0.15 * max(0.0, x - 0.23))) * s for y in ((-0.075, 0.075) if hq else (0.0,))]
            aft = [turn(z, True) for z in ((1.31, 1.2, low) if hq else (1.25, low))]
            _cr_band(ctx, ([vest(74, low - 0.01, 0.012)[0]] if hq else []) + fore + over + aft, [0.022 if hq else 0.03] * (len(fore) + len(over) + len(aft) + hq), 0.02, "rope" if k % 2 == 0 else "wood_deck", lambda p: Vector((p.x * 0.8, 0.0, min(p.z, 1.24 * s))))
    with mb.bound_to("hips"):
        # A wide, sagging leather belt with a brass buckle.
        mb.loft([ring(0.26, 0.2, 0.79, -0.02), ring(0.265, 0.205, 0.86, -0.02)], "leather", smooth=hq)
        front = (0.205 + 0.02) * g * s
        mb.box((0, -front - 0.005 * s, 0.83 * s), (0.11 * s, 0.03 * s, 0.08 * s), "brass")
        if hq:
            # A folding knife in its sheath on the right hip.
            mb.box((-0.24 * w * s, -0.17 * g * s, 0.8 * s), (0.05 * s, 0.05 * s, 0.13 * s), "leather_dark")
            mb.tube((-0.24 * w * s, -0.17 * g * s, 0.86 * s), (-0.24 * w * s, -0.17 * g * s, 0.92 * s), 0.014 * s, sides=4, color="wood_mid")
            # A steel marlinspike at the left hip.
            spike_x = 0.28 * w * s
            mb.tube((spike_x, -0.08 * g * s, 0.92 * s), (spike_x + 0.01 * s, -0.1 * g * s, 0.62 * s), 0.016 * s, 0.003 * s, sides=4, color="iron_light")
            # A ring of giant rusted keys hanging at the front of his left hip.
            at = Vector((0.18 * w * s, -0.2 * g * s + 0.01 * s, 0.785 * s))
            loop = [at + Vector((0.035 * s * math.cos(t), -0.01 * s * math.sin(t), 0.035 * s * math.sin(t))) for t in [2 * math.pi * k / 6 for k in range(6)]]
            mb.path(loop + [loop[0]], [0.008 * s] * 7, 3, "rust")
            for k, dx in enumerate((-0.016, 0.016)):
                top = at + Vector((dx * s, 0.0, -0.028 * s))
                mb.tube(top, top + Vector((dx * 0.4 * s, -0.005 * s, -0.11 * s)), 0.008 * s, sides=4, color="rust_dark")
                mb.box(tuple(top + Vector((dx * 0.4 * s + 0.012 * s, -0.005 * s, -0.1 * s))), (0.022 * s, 0.01 * s, 0.02 * s), "rust_dark")

    for side, sign in (("L", 1), ("R", -1)):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        wrist, tip = (Vector(p) for p in ctx.joints[f"hand.{side}"][:2])
        bulk = ctx.hero.arm_bulk
        # Striped sleeves over round, heavy shoulders, rolled at the elbow.
        rows = ((0.06, -0.104), (0.142, -0.05), (0.157, 0.003), (0.152, 0.056), (0.146, 0.109), (0.14, 0.162), (0.135, 0.215), (0.132, 0.235)) if hq else ((0.1, -0.1), (0.176, -0.02), (0.172, 0.08), (0.164, 0.18), (0.154, 0.315))
        n = 8 if hq else 5
        with mb.bound_to(f"upper_arm.{side}"), mb.xf(_scrap_along(ctx, f"upper_arm.{side}")):
            mb.lathe(rows, n, lambda i, _j: blue if i % 2 else white, smooth=False)
            if hq:
                mb.lathe([(0.153, 0.222), (0.147, 0.318)], n, white, smooth=False)
        if hq:  # Faded tattoos on his forearms.
            mid, r = elbow + (wrist - elbow) * 0.5, 0.058 * s * g * bulk
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(mid + Vector((sign * r * 0.5, -r * 0.88, 0.04 * s)), mid + Vector((sign * r * 0.5, -r * 0.88, -0.05 * s)), 0.006 * s, sides=3, color="liftstone_dark", flat=1.6)
        with mb.bound_to(f"hand.{side}"):
            # Huge calloused hands.
            if hq:
                mb.sphere((wrist + tip) / 2, (0.07 * s, 0.06 * s, 0.085 * s), 8, 4, ctx.hero.skin)
            else:
                mb.box(tuple((wrist + tip) / 2), (0.12 * s, 0.11 * s, 0.15 * s), ctx.hero.skin)
        # Patches on the baggy trousers.
        hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
        t = 0.45 if sign > 0 else 0.7
        r = (0.1 - 0.025 * t) * s * g * ctx.hero.leg_bulk * (0.97 if hq else 0.76)
        mid = hip + (knee - hip) * t
        with mb.bound_to(f"thigh.{side}"):
            if hq:
                mb.plate([mid + Vector((-0.05 * s, -r, 0.06 * s)), mid + Vector((0.05 * s, -r, 0.06 * s)), mid + Vector((0.05 * s, -r, -0.05 * s)), mid + Vector((-0.05 * s, -r, -0.05 * s))], 0.02 * s, "canvas_dark")
    if hq:
        _boot_cuffs(ctx, ctx.hero.boots, 1.18, cords="rope")


def morrow_finery(ctx):
    """Morrow: dark caged spectacles, a black tricorn, an emerald velvet coat with a flared hem, gold filigree,
    lace at the throat and wrists, a gold waistcoat, and skeleton keys on rings at the belt."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sides = q["torso"]

    def shell(bone, rows, color):
        with mb.bound_to(bone):
            mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=hq)

    def front_plate(bone, half_top, half_low, z_top, z_low, depth_top, depth_low, color, thick=0.024):
        with mb.bound_to(bone):
            mb.plate([(-half_top * s, -depth_top * g * s, z_top * s), (half_top * s, -depth_top * g * s, z_top * s),
                      (half_low * s, -depth_low * g * s, z_low * s), (-half_low * s, -depth_low * g * s, z_low * s)], thick * s, color)

    # The coat, closed over a gold waistcoat that shows down the middle.
    shell("chest", [(0.25, 0.175, 1.06), (0.315, 0.19, 1.28), (0.16, 0.12, 1.38)], "faction_a")
    shell("spine", [(0.22, 0.165, 0.92), (0.25, 0.175, 1.1)], "faction_a")
    shell("hips", [(0.235, 0.17, 0.96), (0.285, 0.21, 0.72)], "faction_a")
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
    front_plate("chest", 0.06, 0.07, 1.33, 1.06, 0.185, 0.18, "gold_dark")
    front_plate("spine", 0.07, 0.07, 1.08, 0.94, 0.175, 0.165, "gold_dark")
    front_plate("hips", 0.07, 0.08, 0.92, 0.66, 0.17, 0.21, "gold_dark")
    with mb.bound_to("chest"):
        for sign in (1, -1):
            # Wide lapels, with a gold edge and a row of polished buttons down each side.
            mb.plate([(sign * 0.06 * s, -0.19 * g * s, 1.35 * s), (sign * 0.22 * w * s, -0.15 * g * s, 1.33 * s), (sign * 0.1 * s, -0.19 * g * s, 1.1 * s)], 0.02 * s, "faction_c")
            mb.plate([(sign * 0.215 * w * s, -0.158 * g * s, 1.335 * s), (sign * 0.235 * w * s, -0.15 * g * s, 1.33 * s), (sign * 0.105 * s, -0.198 * g * s, 1.09 * s), (sign * 0.09 * s, -0.198 * g * s, 1.09 * s)], 0.022 * s, "gold")
            for z in (1.2, 1.1) if hq else (1.14,):
                mb.sphere((sign * 0.1 * s, -0.2 * g * s, z * s), 0.018 * s, 5 if hq else 4, 3, "gold", smooth=False)
        # A white cravat with lace at the throat.
        mb.sphere((0, -0.145 * g * s, 1.38 * s), (0.075 * s, 0.05 * s, 0.05 * s), 6 if hq else 4, 3, "cloth_white", smooth=False)
        mb.plate([(-0.05 * s, -0.19 * g * s, 1.37 * s), (0.05 * s, -0.19 * g * s, 1.37 * s), (0.075 * s, -0.205 * g * s, 1.2 * s), (-0.075 * s, -0.205 * g * s, 1.2 * s)], 0.02 * s, "cloth_white")
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"][:2])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow + (wrist - elbow) * 0.62, elbow + (wrist - elbow) * 0.82, 0.062 * s, 0.066 * s, sides=6 if hq else 4, color="gold_dark")
            mb.tube(elbow + (wrist - elbow) * 0.82, wrist + (wrist - elbow) * 0.08, 0.05 * s, 0.075 * s, sides=6 if hq else 4, color="cloth_white")
    with mb.bound_to("hips"):
        # Brass rings at the belt, hung with skeleton keys.
        for k, x in enumerate((0.09, 0.15, 0.21) if hq else (0.1, 0.16)):
            on_hip = 0.17 * g * s * math.sqrt(max(0.1, 1 - (x / 0.3) ** 2))
            top = Vector((x * w * s, -on_hip - 0.014 * s, 0.9 * s))
            low = top + Vector((0, -0.006 * s, -0.16 * s))
            mb.tube(top, low, 0.008 * s, sides=3, color="brass")
            mb.sphere(top, 0.022 * s, 5 if hq else 4, 3, "brass", smooth=False)
            mb.box(tuple(low + Vector((0.012 * s, 0, 0.018 * s))), (0.03 * s, 0.012 * s, 0.022 * s), "brass")
    with mb.bound_to("head"):
        # A black tricorn with gold braid, the hair tucked up under it. The brim turns up most at its three
        # corners, and the braid is only a thin band along the edge.
        z = ctx.centre.z + 0.12 * s
        ring_sides = 12 if hq else 6

        def brim_ring(scale_r, lift):
            ring = []
            for j in range(ring_sides):
                a = 2 * math.pi * (j + 0.5) / ring_sides
                corner = 0.5 + 0.5 * math.cos(3 * (a + math.pi / 2))
                lobe = 1.0 + 0.25 * corner
                ring.append((0.3 * s * scale_r * lobe * math.cos(a), 0.3 * s * scale_r * lobe * math.sin(a), z + (lift * (0.3 + 0.7 * corner)) * s))
            return ring

        mb.loft([brim_ring(0.62, 0.0), brim_ring(0.85, 0.03), brim_ring(1.0, 0.11)], "cloth_black")
        edge = [Vector(p) for p in brim_ring(1.0, 0.11)]
        mb.path(edge + [edge[0]], [0.011 * s] * (len(edge) + 1), 4, "gold")  # A braided cord along the very edge.
        with mb.xf(Matrix.Translation((0, 0, z))):
            mb.lathe([(0.2 * s, 0.0), (0.19 * s, 0.11 * s), (0.11 * s, 0.17 * s)], ring_sides, "cloth_black", smooth=hq)
        # Dark round lenses in brass rims, with brass side cages. His eyes never show.
        for sign in (1, -1):
            place = Matrix.Translation(_at(ctx, sign * 0.078, -0.2, 0.03)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            with mb.xf(place):
                mb.lathe([(0.058 * s, -0.012), (0.058 * s, 0.012)], 10 if hq else 5, "brass", smooth=False)
                mb.lathe([(0.046 * s, -0.016), (0.046 * s, 0.016)], 10 if hq else 5, "abyss", smooth=False)
            mb.box(tuple(_at(ctx, sign * 0.15, -0.14, 0.03)), (0.016 * s, 0.1 * s, 0.05 * s), "brass")
            mb.tube(_at(ctx, sign * 0.15, -0.09, 0.04), _at(ctx, sign * 0.2, 0.05, 0.04), 0.007 * s, sides=3, color="brass")
        mb.tube(_at(ctx, -0.03, -0.205, 0.04), _at(ctx, 0.03, -0.205, 0.04), 0.008 * s, sides=3, color="brass")
        # A square jaw, and a tight smirk that lifts on one side.
        mb.sphere(_at(ctx, 0, -0.07, -0.16), (0.15 * s, 0.11 * s, 0.075 * s), 6 if hq else 5, 3, ctx.hero.skin, smooth=hq)
        if hq:
            mb.tube(_at(ctx, -0.055, -0.183, -0.115), _at(ctx, 0.06, -0.178, -0.09), 0.007 * s, sides=3, color="skin_dark", flat=1.4)


def big_guns(ctx):
    """Rook: boulder shoulders and huge bare arms. His clothes are rook_vest, in character_styles.py."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin = ctx.hero.skin
    detail = (8, 5) if hq else (6, 3)
    for side in ("L", "R"):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        wrist = Vector(ctx.joints[f"lower_arm.{side}"][1])
        belly = shoulder + (elbow - shoulder) * 0.55
        with mb.bound_to(f"upper_arm.{side}"):
            mb.sphere(shoulder + (elbow - shoulder) * 0.1, 0.17 * s, detail[0], detail[1], skin, smooth=hq)
            mb.sphere(belly + Vector((0, -0.045, 0)) * s, 0.128 * s, detail[0], detail[1], skin, smooth=hq)  # Bicep.
            if hq:
                mb.sphere(belly + Vector((0, 0.04, 0)) * s, 0.112 * s, detail[0], detail[1], skin, smooth=True)  # Tricep.
        if hq:
            # On LQ a sphere this small shatters against the arm, and the thick limb reads better alone.
            with mb.bound_to(f"lower_arm.{side}"):
                mb.sphere(elbow + (wrist - elbow) * 0.32, 0.112 * s, detail[0], detail[1], skin, smooth=True)


def torn_shoulder(ctx, color="navy"):
    """Rook: an Armada coat with the rank ripped off one shoulder, loose threads and all."""
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("chest"):
        ctx.mb.box((0.28 * w * s, 0, 1.33 * s), (0.2 * s, 0.17 * s, 0.05 * s), "gold_dark", top_scale=0.8)
        ctx.mb.plate([(-0.31 * w * s, -0.1 * s, 1.34 * s), (-0.22 * w * s, -0.1 * s, 1.35 * s), (-0.31 * w * s, 0.06 * s, 1.3 * s)], 0.02, color)


# ---- Shared pieces for the crew rebuilt from their portraits ------------------------------------------------
def _crew_cuff(ctx, bone, rows, color, lq=None):
    """A cuff or gauntlet round a limb, from (radius, distance along the bone) rows. lq is (from, to, radius, radius):
    LQ limbs are four-sided, so theirs is a four-sided tube square to the limb."""
    mb, s = ctx.mb, ctx.s
    with mb.bound_to(bone):
        if ctx.hq:
            with mb.xf(_scrap_along(ctx, bone)):
                mb.lathe(rows, 8, color, smooth=False)
        elif lq:
            head, tail = (Vector(p) for p in ctx.joints[bone])
            way = (tail - head).normalized() * s
            mb.tube(head + way * lq[0], head + way * lq[1], lq[2] * s, lq[3] * s, sides=4, color=color if isinstance(color, str) else color(0, 0))


def _crew_brows(ctx, left, right, thick, color, iris="eye_dark"):
    """Brows as (inner, middle, outer) heights for his left and right, and LQ's eyes, which stand well clear of the
    plain ones underneath."""
    mb, s = ctx.mb, ctx.s
    with mb.bound_to("head"):
        if ctx.hq:
            _armada_brows(ctx, left, right, thick, color)
            return
        for sign, (a, _b, c) in ((1, left), (-1, right)):
            mb.tube(_at(ctx, sign * 0.026, -0.193, a), _at(ctx, sign * 0.132, -0.165, c), 0.018 * s, sides=3, color=color)
            mb.box(tuple(_at(ctx, sign * 0.077, -0.181, 0.028)), (0.07 * s, 0.038 * s, 0.056 * s), "eye_white")
            mb.box(tuple(_at(ctx, sign * 0.071, -0.19, 0.028)), ((0.03 if iris == "eye_dark" else 0.042) * s, 0.03 * s, 0.05 * s), iris)
            if iris != "eye_dark":
                mb.box(tuple(_at(ctx, sign * 0.071, -0.196, 0.028)), (0.018 * s, 0.028 * s, 0.028 * s), "eye_dark")


def _crew_nose(ctx):
    """LQ's nose. HQ has the one on the base face."""
    if not ctx.hq:
        ctx.mb.tube(_at(ctx, 0, -0.17, 0.03), _at(ctx, 0, -0.195, -0.04), 0.01 * ctx.s, 0.03 * ctx.s, sides=3, color=ctx.hero.skin)


def _crew_shoulders(ctx, r, color):
    """Rounds off the tops of the sleeves (HQ)."""
    if ctx.hq:
        for side in ("L", "R"):
            with ctx.mb.bound_to(f"upper_arm.{side}"):
                ctx.mb.sphere(Vector(ctx.joints[f"upper_arm.{side}"][0]), r * ctx.s, 8, 4, color, smooth=False)


def _crew_skirt(ctx, rows, start, n, outer, inner, wall=0.02, vent=75):
    """The lower part of an open coat, in one piece. rows are (half-width, front depth, back depth, z, swings). It's open
    by start degrees each side of the front. Rows that swing follow the legs at the front and sides; the back
    (within vent degrees) hangs from the hips, so a stride stretches the cloth and never splits it."""
    import character_styles as cs
    mb, s = ctx.mb, ctx.s
    turns = [start + (360 - 2 * start) * k / (n - 1) for k in range(n)]
    rings, bones = [], []
    for rx, front, back, z, swings in rows:
        def arc(cut):
            return [Vector(((rx - cut) * math.sin(math.radians(a)), -((front if math.cos(math.radians(a)) > 0 else back) - cut) * math.cos(math.radians(a)), z)) * s for a in turns]
        rings.append(("hips", arc(0.0) + arc(wall)[::-1]))
        side = ["hips" if not swings or abs(a - 180) < vent else "thigh.L" if a < 180 else "thigh.R" for a in turns]
        bones += side + side[::-1]
    first = len(mb.verts)
    cs._rook_solid(mb, rings, lambda i, j: inner if n <= j < 2 * n - 1 else outer(i, j) if callable(outer) else outer)
    mb.vert_bones[first:first + len(bones)] = bones


def _crew_belt(ctx, rx, front, back, low, high, color):
    """A belt round the hips."""
    n, s, fit = (16, ctx.s, 1.0) if ctx.hq else (8, ctx.s, 1.07)
    rings = []
    for z in (low, high):
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + (0.0 if ctx.hq else 0.5)) / n
            ring.append((rx * fit * math.cos(a) * s, (back if math.sin(a) > 0 else front) * fit * math.sin(a) * s, z * s))
        rings.append(ring)
    with ctx.mb.bound_to("hips"):
        ctx.mb.loft(rings, color, smooth=False)


# ---- Ivo, the trainee stormcaller --------------------------------------------------------------------------
def _ivo_streak(ctx, lift=0.0):
    """The electric-blue streak in Ivo's hair: up from the front hairline and back over the right side of his head,
    with a brown lock below it curling down to his right temple. lift raises the blue over wilder hair."""
    hq = ctx.hq
    runs = (
        [(0.012, -0.168, 0.135, 0.014), (-0.035, -0.192, 0.205, 0.024), (-0.1, -0.155, 0.245, 0.024), (-0.165, -0.06, 0.226, 0.02), (-0.2, 0.03, 0.16, 0.004)],
        [(-0.005, -0.17, 0.15, 0.012), (-0.065, -0.19, 0.178, 0.02), (-0.137, -0.16, 0.15, 0.02), (-0.192, -0.105, 0.082, 0.015), (-0.203, -0.078, 0.025, 0.004)],
    )
    with ctx.mb.bound_to("head"):
        if not hq:
            _cr_strand(ctx, [(0.03, -0.15, 0.13, 0.03), (-0.045, -0.176, 0.19, 0.05), (-0.13, -0.12, 0.21, 0.05), (-0.18, -0.03, 0.17, 0.03)], 4, 0.03, "hair_brown")
        for run, color in zip(runs, ("gem_blue", "hair_brown")):
            if not hq:
                run = [(x * 1.03, y * 1.03, z + 0.008, w * 1.25 if w > 0.004 else w) for x, y, z, w in run]
            if lift and color == "gem_blue":
                run = [(x, y, z + lift, w * 1.2) for x, y, z, w in run]
            _cr_strand(ctx, run, 7 if hq else 5, 0.03, color)
        if hq:  # A crackle of light along it.
            _cr_strand(ctx, [(x, y, z + lift, w) for x, y, z, w in ((-0.03, -0.21, 0.212, 0.003), (-0.075, -0.19, 0.25, 0.007), (-0.125, -0.13, 0.257, 0.006), (-0.17, -0.055, 0.236, 0.003))], 5, 0.012, "liftstone")


def _ivo_face(ctx):
    """Ivo's ears, grin, level brows and blue eyes, without his hair, for wearing under a hat."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        for sign in (1, -1):
            _cr_ear(ctx, sign)
        if hq:
            _armada_mouth(ctx, ((-0.076, -0.07, -0.077), (-0.044, -0.086, -0.12), (0.0, -0.091, -0.143), (0.044, -0.086, -0.12), (0.076, -0.07, -0.077)), "velvet", 0.007)
            _armada_mouth(ctx, ((-0.066, -0.0765, -0.0835), (-0.044, -0.0875, -0.107), (0.0, -0.0925, -0.119), (0.044, -0.0875, -0.107), (0.066, -0.0765, -0.0835)), "eye_white", 0.0105)
            for sign in (1, -1):  # The creases of the grin.
                mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in ((0.066, -0.045), (0.088, -0.066), (0.09, -0.09))], [0.001 * s, 0.0035 * s, 0.001 * s], 3, "skin_mid")
        else:
            # A grin: the corners turn up, and the teeth fill the top of it.
            for color, y, rows in (("velvet", -0.176, ((0.066, -0.066, -0.076), (0.034, -0.083, -0.128))), ("eye_white", -0.182, ((0.056, -0.073, -0.081), (0.032, -0.087, -0.107)))):
                rings = []
                for x, top, low in rows + tuple((-x, top, low) for x, top, low in rows[::-1]):
                    front = y + 0.18 * max(0.0, abs(x) - 0.034)
                    rings.append([_at(ctx, x, front, top), _at(ctx, x, front, low), _at(ctx, x, -0.14, low), _at(ctx, x, -0.14, top)])
                mb.loft(rings, color, smooth=False)
            _crew_nose(ctx)
        _crew_brows(ctx, (0.096, 0.111, 0.097), (0.096, 0.113, 0.1), 0.0125, "hair_brown", "gem_blue")


def _ivo_head(ctx, streak=0.0, skip=()):
    """Ivo's head, from his portrait: thick, wavy brown hair swept back off the forehead like his twin's, with an
    electric-blue streak; level brows, blue eyes and a wide open grin. Needs Hero(mouth=False, brow_weight=0.05).
    streak lifts the blue lock; skip leaves out locks that something else covers, by index."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    dark, warm = "hair_brown", "leather"
    with mb.bound_to("head"):
        wide = 0.211 if hq else 0.228
        mb.sphere(_at(ctx, 0, 0.036 if hq else 0.052, 0.036), (wide * s, wide * 0.95 * s, 0.21 * s), 10 if hq else 6, 6 if hq else 4, dark, smooth=False)
        locks = [
            # Swept over to his left from the front, in two tiers.
            ([(0.01, -0.165, 0.135, 0.018), (0.06, -0.195, 0.195, 0.042), (0.14, -0.158, 0.208, 0.048), (0.205, -0.08, 0.145, 0.044), (0.226, -0.01, 0.075, 0.03), (0.236, 0.03, 0.015, 0.004)], warm),
            ([(0.02, -0.14, 0.18, 0.025), (0.085, -0.115, 0.252, 0.05), (0.17, -0.045, 0.222, 0.055), (0.226, 0.04, 0.125, 0.05), (0.226, 0.1, 0.01, 0.034), (0.245, 0.12, -0.06, 0.004)], dark),
            # Over the crown and down the back.
            ([(-0.02, -0.13, 0.2, 0.03), (0.0, -0.06, 0.268, 0.055), (0.03, 0.05, 0.27, 0.06), (0.05, 0.155, 0.19, 0.06), (0.035, 0.222, 0.07, 0.05), (0.055, 0.226, -0.04, 0.034), (0.07, 0.225, -0.09, 0.004)], warm),
            ([(-0.1, -0.09, 0.225, 0.03), (-0.1, -0.01, 0.262, 0.052), (-0.12, 0.09, 0.222, 0.056), (-0.115, 0.17, 0.12, 0.055), (-0.085, 0.215, 0.01, 0.045), (-0.1, 0.222, -0.085, 0.004)], dark),
            ([(-0.17, -0.03, 0.175, 0.03), (-0.21, 0.05, 0.11, 0.045), (-0.196, 0.125, 0.02, 0.042), (-0.18, 0.165, -0.05, 0.03), (-0.2, 0.18, -0.1, 0.004)], warm),
            ([(0.13, 0.05, 0.225, 0.03), (0.175, 0.12, 0.14, 0.05), (0.158, 0.182, 0.03, 0.046), (0.15, 0.2, -0.05, 0.03), (0.17, 0.205, -0.1, 0.004)], warm),
            # Curls breaking up the hairline, and the temples.
            ([(0.02, -0.17, 0.145, 0.012), (0.075, -0.199, 0.158, 0.026), (0.13, -0.17, 0.125, 0.024), (0.168, -0.128, 0.09, 0.004)], dark),
            ([(0.17, -0.1, 0.12, 0.014), (0.203, -0.075, 0.06, 0.026), (0.206, -0.052, 0.0, 0.018), (0.198, -0.056, -0.045, 0.003)], dark),
            ([(-0.18, -0.07, 0.11, 0.014), (-0.207, -0.055, 0.05, 0.024), (-0.205, -0.045, 0.0, 0.016), (-0.198, -0.055, -0.045, 0.003)], dark),
            # The brown hair the streak lies over.
            ([(-0.015, -0.158, 0.15, 0.02), (-0.09, -0.155, 0.178, 0.04), (-0.16, -0.115, 0.13, 0.042), (-0.196, -0.06, 0.06, 0.03), (-0.202, -0.03, 0.0, 0.004)], dark),
            ([(-0.02, 0.215, 0.03, 0.026), (-0.02, 0.226, -0.05, 0.034), (-0.015, 0.2, -0.105, 0.004)], dark),
        ]
        for k in range(len(locks)) if hq else (0, 1, 2, 3, 4, 7, 9):
            if k in skip:
                continue
            run, color = locks[k]
            if not hq:
                near = 0.96 if run is locks[1][0] else 1.03  # The side lock lies close, or daylight shows behind it.
                run = [(x * near, y * near, z, w * 1.35 if w > 0.004 else w) for x, y, z, w in run]
            _cr_strand(ctx, run, (len(run) + 1) if hq else 4, 0.034, color)
    _ivo_face(ctx)
    _ivo_streak(ctx, streak)


def stormcaller_trainee(ctx):
    """Ivo, the trainee stormcaller, from his portrait: slight and wiry with wavy brown hair and a grin, in a brown
    leather flying jacket with a thick sheepskin collar over an open tan shirt. A leather chest harness carries one
    big glowing Leyden jar and a brass spyglass; two smaller jars hang on his belt. A coiled brass gauntlet on his right
    arm grounds his magic. Patched trousers and boots."""
    import character_styles as cs
    mb, s, hq, g = ctx.mb, ctx.s, ctx.hq, ctx.g
    jacket, shirt, strap = "leather", ctx.hero.top, "leather_dark"
    up = 0.0 if hq else 0.012
    _ivo_head(ctx)

    # ---- jacket and shirt: one body, the shirt showing down the open front.
    rows = [(0.24, 0.182, 0.175, *[1.045] * 3), (0.266, 0.194, 0.184, *[1.15] * 3), (0.274, 0.184, 0.182, *[1.265] * 3), (0.212, 0.146, 0.152, *[1.345] * 3), (0.1, 0.088, 0.09, *[1.395] * 3)]
    if not hq:
        del rows[1]
    skin_from = 2 if hq else 1

    def paint(i, az):
        if i >= skin_from and az < (20 if i == skin_from else 50):
            return ctx.hero.skin
        return shirt if az < (20 if i < skin_from else 42) else jacket
    on = cs._rook_shell(ctx, "chest", rows, paint)
    waist = [(0.226, 0.17, 0.168, *[0.9] * 3), (0.232, 0.174, 0.17, *[1.0] * 3), (0.248, 0.184, 0.176, *[1.09] * 3)]
    low = cs._rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, az: shirt if az < 20 else jacket, "chest")
    _crew_shoulders(ctx, 0.072, jacket)
    if hq:
        for sign in (1, -1):  # The jacket's front edges, and the shirt's collar.
            run = [("chest", on(sign * 23, z, 0.004)) for z in (1.27, 1.16, 1.06)] + [("spine", low(sign * 23, z, 0.004)) for z in (1.0, 0.93)]
            cs._rook_strip(ctx, run, 0.013, 0.012, "wood_mid", "wood_mid", 0.004)
            points = [on(sign * az, z, lift)[0] for az, z, lift in ((62, 1.375, 0.012), (30, 1.335, 0.014), (13, 1.262, 0.012))]
            with mb.bound_to("chest"):
                _cr_band(ctx, points, [0.02, 0.032, 0.006], 0.008, "canvas_dark", hub="axis", flat=True)

    # ---- the skirt of the jacket, to the top of the thigh.
    skirt = ((0.222, 0.17, 0.17, 0.93, False), (0.238, 0.19, 0.19, 0.82, False), (0.258, 0.212, 0.215, 0.665, True))
    if not hq:
        skirt = [(a + up, b + up, c + up, z, k) for a, b, c, z, k in (skirt[0], skirt[2])]
    _crew_skirt(ctx, skirt, 13, 11 if hq else 7, jacket, "wood_dark", 0.02 if hq else 0.035)

    # ---- the sheepskin collar: a fat, lumpy roll, standing behind his neck and folding down into lapels.
    half = [(0, 0.165, 1.365, 0, 0.25, 1.475), (0.115, 0.125, 1.37, 0.18, 0.185, 1.48), (0.17, 0.02, 1.37, 0.27, 0.03, 1.465), (0.158, -0.078, 1.352, 0.27, -0.108, 1.425), (0.12, -0.14, 1.325, 0.235, -0.18, 1.352), (0.088, -0.172, 1.28, 0.178, -0.212, 1.27), (0.07, -0.19, 1.232, 0.112, -0.206, 1.218)]
    full = [(-a, b, c, -d, e, f) for a, b, c, d, e, f in half[:0:-1]] + half
    n = 19 if hq else 9
    run = _cr_curve(full, n)
    rings = []
    for i, p in enumerate(run):
        a, b = Vector(p[:3]), Vector(p[3:])
        ahead, behind = run[min(i + 1, n - 1)], run[max(i - 1, 0)]
        out = (Vector(ahead[:3]) + Vector(ahead[3:]) - Vector(behind[:3]) - Vector(behind[3:])).cross(b - a).normalized()
        lump = (1.18 if i % 2 else 0.86) if hq else 1.0
        fat = 0.036 * lump * (0.55 if i in (0, n - 1) else 1.0)
        b = a + (b - a) * (1.05 if i % 2 and hq else 0.97)
        if hq:
            rings.append([a, a.lerp(b, 0.25) + out * fat, a.lerp(b, 0.75) + out * fat, b, a.lerp(b, 0.75) - out * fat, a.lerp(b, 0.25) - out * fat])
        else:
            rings.append([a, a.lerp(b, 0.55) + out * fat * 1.2, b, a.lerp(b, 0.55) - out * fat * 1.2])
    cs._rook_solid(mb, [("chest", [q * s for q in ring]) for ring in rings], lambda i, _j: "enamel" if hq and i % 3 == 1 else "canvas")

    # ---- the harness: a strap down from each shoulder, crossed at the back, and a buckled band across the chest.
    for sign in (1, -1):
        back = 0.004 if sign > 0 else 0.016
        run = [("chest", on(sign * az, z, up + lift)) for az, z, lift in ((40, 1.32, 0.004), (38, 1.22, 0.004), (37, 1.08, 0.004))] + [("spine", low(sign * 38, z, up + 0.004)) for z in (1.0, 0.92)]
        if hq:
            over = [("chest", on(sign * az, z, lift)) for az, z, lift in ((180, 1.12, back), (150, 1.27, 0.006), (90, 1.352, 0.004))]
            run = [("spine", low(sign * -155, 0.93, 0.004))] + over + run
        else:
            run = run[1:]
        cs._rook_strip(ctx, run, 0.028 if hq else 0.034, 0.013, strap, "wood_light" if hq else strap, 0.006)
    band = (-95, -65, -37, -18, 0, 18, 37, 65, 95) if hq else (-67.5, -22.5, 22.5, 67.5)
    cs._rook_strip(ctx, [("chest", on(az, 1.085, up + 0.016)) for az in band], 0.027 if hq else 0.032, 0.011, strap, "wood_light" if hq else strap, 0.006)
    with mb.bound_to("chest"):
        _cr_buckle(ctx, on(0, 1.085, up + 0.034)[0], 0, 0.1, 0.082, "iron_light" if hq else "silver", strap)

        # One big Leyden jar on his right: trapped lightning, brass-capped.
        at = on(-36, 1.12, up + 0.054)[0]
        with mb.xf(Matrix.Translation(at) @ Matrix.Rotation(math.radians(-9), 4, "Y") @ Matrix.Scale(s, 4)):
            m = 8 if hq else 6
            mb.lathe([(0.05, -0.035), (0.053, -0.01)], m, "iron_light" if hq else "brass", smooth=False)
            mb.lathe([(0.046, -0.012), (0.047, 0.095), (0.034, 0.115)] if hq else [(0.047, -0.012), (0.044, 0.11)], m, "liftstone", smooth=False)
            mb.lathe([(0.041, 0.108), (0.041, 0.138), (0.02, 0.148)] if hq else [(0.043, 0.105), (0.036, 0.145)], m, "brass", smooth=False)
            if hq:
                mb.lathe([(0.0505, 0.05), (0.0505, 0.062)], m, "iron_light", smooth=False)
                mb.path([(-0.02, -0.046, 0.0), (0.012, -0.05, 0.018), (-0.014, -0.05, 0.036), (0.01, -0.052, 0.048)], [0.004, 0.006, 0.006, 0.003], 3, "lightning")
                mb.path([(0.012, -0.05, 0.064), (-0.016, -0.05, 0.08), (0.004, -0.042, 0.1)], [0.004, 0.006, 0.003], 3, "lightning")
                mb.tube((0, 0, 0.145), (0, 0, 0.17), 0.007, sides=4, color="brass")
                mb.sphere((0, 0, 0.178), 0.013, 6, 3, "brass", smooth=False)
        # A brass spyglass beside it, clipped across the harness.
        a, b = on(-9, 1.172, up + 0.034)[0], on(36, 1.192, up + 0.044)[0]
        with mb.xf(Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)):
            if hq:
                glass = [(0.017, -0.012), (0.024, -0.008), (0.024, 0.006), (0.019, 0.01), (0.019, 0.052), (0.026, 0.056), (0.026, 0.074), (0.023, 0.078), (0.023, 0.126), (0.031, 0.13), (0.031, 0.158)]
                mb.lathe(glass, 8, lambda i, _j: "gold" if i in (1, 5, 9) else "brass", smooth=False)
                mb.lathe([(0.025, 0.15), (0.022, 0.163)], 8, "liftstone_dark", smooth=False)
            else:
                mb.tube((0, 0, -0.01), (0, 0, 0.155), 0.024, 0.032, sides=5, color="brass")

    # ---- sleeves: a sheepskin cuff on the left, and the coiled brass gauntlet on the right.
    _crew_cuff(ctx, "lower_arm.L", [(0.055, 0.168), (0.078, 0.176), (0.08, 0.214), (0.058, 0.23)], "canvas", (0.165, 0.23, 0.084, 0.084))
    coil = [(0.058, 0.024), (0.074, 0.03), (0.068, 0.05), (0.057, 0.056), (0.056, 0.078), (0.066, 0.083), (0.066, 0.099), (0.055, 0.104), (0.054, 0.126), (0.064, 0.131), (0.064, 0.147), (0.053, 0.152), (0.052, 0.174), (0.062, 0.179), (0.066, 0.216), (0.054, 0.226)]
    _crew_cuff(ctx, "lower_arm.R", coil, lambda i, _j: "rust" if i in (4, 5, 6, 8, 9, 10) else "brass", (0.03, 0.225, 0.074, 0.07))
    if not hq:
        _crew_cuff(ctx, "lower_arm.R", None, "rust", (0.1, 0.15, 0.082, 0.082))

    # ---- the belt, with a small jar each side.
    _crew_belt(ctx, 0.246, 0.194, 0.192, 0.875, 0.93, strap)
    with mb.bound_to("hips"):
        _cr_buckle(ctx, Vector((0, -0.198 - up, 0.9025)) * s, 0, 0.075, 0.066, "brass", strap)
        for az in (-46, 46):
            a = math.radians(az)
            at = Vector((0.27 * math.sin(a), -0.225 * math.cos(a), 0.845)) * (1.0 if hq else 1.04)
            at.z = 0.845
            m = 6 if hq else 4
            mb.tube((at + Vector((0, 0, -0.05))) * s, (at + Vector((0, 0, 0.03))) * s, 0.029 * s, 0.028 * s, sides=m, color="liftstone")
            mb.tube((at + Vector((0, 0, 0.028))) * s, (at + Vector((0, 0, 0.06))) * s, 0.031 * s, 0.022 * s, sides=m, color="brass")

    # ---- patched trousers into boots.
    _boot_cuffs(ctx, "leather", flare=1.22)
    if hq:
        for side in ("L", "R"):
            hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
            with mb.bound_to(f"thigh.{side}"):
                at = hip.lerp(knee, 0.68 if side == "L" else 0.8)
                mb.box(tuple(at + Vector((0, -0.088 * g * s * ctx.hero.leg_bulk, 0))), (0.072 * s, 0.014 * s, 0.08 * s), "canvas_dark" if side == "L" else "leather")


def _front_shell(ctx, rows, wall=0.02):
    """Loft rings for a thick panel over the front of the body, such as an apron. Each row is
    (rx, ry, z, half-angle in degrees): an arc centred on the front, given thickness inward."""
    s, w, g = ctx.s, ctx.w, ctx.g
    points = 9 if ctx.hq else 5
    out = []
    for rx, ry, z, half in rows:
        def arc(rx_, ry_, backward):
            pts = []
            for k in range(points):
                a = math.radians(270 - half + 2 * half * k / (points - 1))
                pts.append((rx_ * w * s * math.cos(a), ry_ * g * s * math.sin(a), z * s))
            return pts[::-1] if backward else pts
        out.append(arc(rx, ry, False) + arc(rx - wall, ry - wall, True))
    return out


def _front_y(ctx, rows, x, z):
    """The outer surface of a _front_shell panel at (x, z), both scaled, as a y value."""
    s, w, g = ctx.s, ctx.w, ctx.g
    rows = sorted(rows, key=lambda r: r[2])
    rx, ry = rows[0][0], rows[0][1]
    for (rx0, ry0, z0, _), (rx1, ry1, z1, _) in zip(rows, rows[1:]):
        if z0 * s <= z <= z1 * s:
            t = (z - z0 * s) / ((z1 - z0) * s)
            rx, ry = rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t
    if z > rows[-1][2] * s:
        rx, ry = rows[-1][0], rows[-1][1]
    return -ry * g * s * math.sqrt(max(0.05, 1 - (x / (rx * w * s)) ** 2))


def _tallies(mb, frame, groups, color, radius, gap=5.6):
    """Tally-mark tattoos: groups of four strokes struck through by a fifth. frame(u, v) -> a point on the
    skin, u running along the row one unit per stroke, v up the stroke from 0 to 1."""
    for k in range(groups):
        u0 = k * gap
        for j in range(4):
            mb.tube(frame(u0 + j, 0.0), frame(u0 + j, 1.0), radius, sides=3, color=color)
        mb.tube(frame(u0 - 0.5, 0.15), frame(u0 + 3.5, 0.85), radius, sides=3, color=color)


def _on_head(ctx, az, z, lift=0.004):
    """A point on the base head's real facets, so tattoos and hair lie flat on it in both tiers. az is in degrees from the
    front, towards his left; z is head-relative."""
    n, m = ctx.q["head_s"], ctx.q["head_r"]
    rings = [(0.2 * math.sin(math.pi * (i + 0.5) / m), -0.22 * math.cos(math.pi * (i + 0.5) / m)) for i in range(m)]
    z = max(rings[0][1], min(rings[-1][1], z))
    (r0, z0), (r1, z1) = next((a, b) for a, b in zip(rings, rings[1:]) if z <= b[1] + 1e-6)
    step, a = 2 * math.pi / n, math.radians(az - 90)
    r = (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) * math.cos(step / 2) / math.cos(a % step - step / 2)
    p = Vector((r * math.cos(a), r * math.sin(a), z))
    return _at(ctx, *(p + Vector((p.x / 0.04, p.y / 0.04, z / 0.0484)).normalized() * lift))


def _face_az(ctx, x, z):
    """The azimuth at which the head's surface is x to the side, for placing parts of the face by eye."""
    low, high = 0.0, 90.0
    for _ in range(14):
        mid = (low + high) / 2
        low, high = (mid, high) if (_on_head(ctx, mid, z, 0) - ctx.centre).x / ctx.s < abs(x) else (low, mid)
    return math.copysign(low, x)


def _head_ink(ctx, points, r, color="eye_dark", lift=0.002):
    """A tattoo line or stitch along the skin through (azimuth, z) points. r is one radius or one per point."""
    radii = r if isinstance(r, (list, tuple)) else [r] * len(points)
    run, widths = [points[0]], [radii[0]]
    for (a0, z0), (a1, z1), r0, r1 in zip(points, points[1:], radii, radii[1:]):
        steps = max(1, math.ceil(abs(a1 - a0) / 12), math.ceil(abs(z1 - z0) / 0.04)) if ctx.hq else 1
        for k in range(1, steps + 1):
            run.append((a0 + (a1 - a0) * k / steps, z0 + (z1 - z0) * k / steps))
            widths.append(r0 + (r1 - r0) * k / steps)
    ctx.mb.path([_on_head(ctx, a, z, lift) for a, z in run], [w * ctx.s for w in widths], 3, color)


def _head_patch(ctx, columns, color, lift=0.004, depth=0.014):
    """A thin panel hugging the head, from (azimuth, top z, bottom z) columns."""
    _cr_sheet(ctx, [[_on_head(ctx, az, a, lift), _on_head(ctx, az, b, lift)] for az, a, b in columns], color, depth)


def _body_y(ctx, rows, x, z, back=False):
    """Like _surface_y, but on the real facets of a _body_ring loft, front or back. x and z are unscaled."""
    i = 0
    while i < len(rows) - 2 and z > rows[i + 1][2]:
        i += 1
    (x0, y0, z0), (x1, y1, z1) = rows[i], rows[i + 1]
    t = max(0.0, min(1.0, (z - z0) / (z1 - z0)))
    ring = _body_ring(ctx, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, ctx.q["torso"])
    x = max(-0.97, min(0.97, x * ctx.s / max(p[0] for p in ring))) * max(p[0] for p in ring)
    hits = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(ring, ring[1:] + ring[:1]) if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]]
    return max(hits) if back else min(hits)


def _hug_panel(ctx, y_at, rows, color, lift=0.006, wall=0.016):
    """A closed panel lying on the front of the clothes, from (z, left x, right x) rows. y_at(x, z) gives the scaled y of
    the surface under it."""
    n, s, rings = 5 if ctx.hq else 3, ctx.s, []
    for z, x0, x1 in rows:
        front = [Vector((x * s, y_at(x, z) - lift * s, z * s)) for x in (x0 + (x1 - x0) * k / (n - 1) for k in range(n))]
        rings.append(front + [p + Vector((0, wall * s, 0)) for p in reversed(front)])
    ctx.mb.loft(rings, color)


def _splash(ctx, y_at, x, z, r, color, spin=0.0, drip=0.0, lift=0.006):
    """An irregular stain on the front of the clothes. drip pulls its lowest point down."""
    s = ctx.s
    reach = (1.0, 0.92, 0.62, 0.78, 1.1, 1.0, 0.7, 0.58, 0.9, 1.06, 0.76, 0.64) if ctx.hq else (1.0, 0.94, 0.62, 1.08, 0.86, 0.98, 0.64)
    n = len(reach)
    outline = [(r * reach[k] * math.cos(a), r * reach[k] * math.sin(a)) for k, a in ((k, spin + 2 * math.pi * k / n) for k in range(n))]
    low = min(range(n), key=lambda k: outline[k][1])
    outline[low] = (outline[low][0], outline[low][1] - drip)
    rings = [[Vector(((x + dx * f) * s, y_at(x + dx * f, z + dz * f) - h * s, (z + dz * f) * s)) for dx, dz in outline] for f, h in ((1.0, -0.004), (0.9, lift))]
    ctx.mb.loft(rings, color)


def master_gunner(ctx):
    """Hask, the pressed master gunner, from his portrait: broad, heavily muscled and utterly still. A shaved head with
    the shadow of cropped hair, heavy black brows that nearly meet over two dark eyes, and salt-and-pepper stubble on a
    square, frowning jaw. Black tally-mark tattoos in rows on his right temple, behind the jaw and down both bare
    forearms. A worn khaki canvas gunner's jacket, open at the throat under a tall collar, with padded, studded leather
    shoulders and thick cuffs rolled at the elbow. A wide bandolier packed with fat brass shells from his right shoulder
    to his left hip; a coil of slow-match over the left shoulder, its loose end burning. A wide belt with shot pouches,
    a riveted press-gang shackle on his right wrist, its chain snapped to a few links, dark breeches and heavy boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    skin, cloth, hide = hero.skin, hero.top, "leather"
    sides = q["torso"]
    detail = (8, 4) if hq else (6, 3)
    ink = "eye_dark"
    mb.plain = {cloth, hide, "hair_gray", "rock"}

    # ---- arms: heavy canvas sleeves under padded shoulders, rolled to thick cuffs at the elbow; big bare forearms.
    for side, sign in (("L", 1), ("R", -1)):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        wrist = Vector(ctx.joints[f"lower_arm.{side}"][1])
        with mb.bound_to(f"upper_arm.{side}"):
            mb.path([shoulder.lerp(elbow, t) for t in (-0.12, 0.1, 0.55, 1.05)], [0.1 * s, 0.142 * s, 0.13 * s, 0.112 * s], 8 if hq else 5, cloth)
            centre, rx, ry, rz = shoulder + Vector((sign * 0.045, 0, 0.012)) * s, 0.14, 0.175, 0.15

            def on_pad(tilt, turn, lift=0.0, centre=centre, sign=sign, rx=rx, ry=ry, rz=rz):
                a, b = math.radians(tilt), math.radians(turn)
                return centre + Vector((sign * (rx + lift) * math.sin(a), (ry + lift) * math.cos(a) * math.sin(b), (rz + lift) * math.cos(a) * math.cos(b))) * s
            # The pad is a thick quilted cap, open below.
            tilts, turns = ((-42, -4, 34, 74) if hq else (-42, 14, 72)), ((-88, -45, 0, 45, 88) if hq else (-80, 0, 80))
            mb.loft([[on_pad(t, u, 0.012) for u in turns] + [on_pad(t, u, -0.02) for u in reversed(turns)] for t in tilts], hide)
            if hq:
                for t in (-4, 34):
                    mb.path([on_pad(t, u, 0.013) for u in turns], [0.007 * s] * len(turns), 3, "leather_dark")
                for t, u in ((-23, -70), (15, -74), (54, -70), (15, 74)):
                    mb.sphere(on_pad(t, u, 0.012), 0.013 * s, 4, 3, "brass", smooth=False)
        with mb.bound_to(f"lower_arm.{side}"):
            r = 0.122 if hq else 0.138
            mb.path([elbow.lerp(wrist, t) for t in (-0.1, 0.03, 0.2)], [r * 0.95 * s, r * 1.04 * s, r * s], 8 if hq else 4, hide)
            if hq:
                mb.sphere(elbow.lerp(wrist, 0.3), 0.104 * s, *detail, skin, smooth=True)

    # ---- torso: traps climbing into a thick neck, and the heavy jacket open on bare skin.
    jacket = [(0.255, 0.19, 0.9), (0.272, 0.207, 1.1), (0.335, 0.222, 1.28), (0.185, 0.14, 1.385)]

    def front(x, z):
        return _body_y(ctx, jacket, x, z)

    def back(x, z, lift=0.0):
        return Vector((x * s, _body_y(ctx, jacket, x, z, True) + lift * s, z * s))

    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.45 * s), 0.112 * s * g, 0.1 * s * g, sides=8 if hq else 6, color=skin)
    with mb.bound_to("chest"):
        mb.loft([_body_ring(ctx, *row, sides) for row in [(0.27, 0.205, 1.085)] + jacket[2:]], cloth, smooth=False)
        _hug_panel(ctx, front, ((1.375, -0.145, 0.145), (1.28, -0.095, 0.095), (1.17, -0.012, 0.012)), hide, 0.006)
        _hug_panel(ctx, front, ((1.375, -0.11, 0.11), (1.28, -0.064, 0.064), (1.2, -0.006, 0.006)), skin, 0.012)
        if hq:
            # The front flap's edge, brass studs, and soot.
            mb.path([Vector((0.012 * s, front(0.012, z) - 0.004 * s, z * s)) for z in (1.17, 1.09)], [0.006 * s] * 2, 3, "leather_dark")
            for x, z in ((0.05, 1.14), (0.12, 1.25), (-0.155, 1.33)):
                mb.sphere((x * s, front(x, z) - 0.006 * s, z * s), 0.014 * s, 4, 3, "brass", smooth=False)
            _splash(ctx, front, -0.23, 1.15, 0.055, "leather_dark", 1.1, lift=0.012)
            # Across the back, the yoke's seam and one down the middle.
            mb.path([back(x, z, 0.002) for x, z in ((-0.33, 1.25), (-0.16, 1.22), (0.0, 1.2), (0.16, 1.22), (0.33, 1.25))], [0.008 * s] * 5, 3, "leather_dark")
            mb.path([back(0.0, z, 0.002) for z in (1.2, 1.1)], [0.006 * s] * 2, 3, "leather_dark")
    with mb.bound_to("spine"):
        mb.loft([_body_ring(ctx, *row, sides) for row in ((0.255, 0.19, 0.9), (0.268, 0.203, 1.1), (0.29, 0.2, 1.2))], cloth, smooth=False)
    with mb.bound_to("hips"):
        mb.loft([_body_ring(ctx, *row, sides) for row in ((0.262, 0.21, 0.95), (0.3, 0.25, 0.77))], cloth, smooth=False)
    _open_collar(ctx, hide, [(0.2, 1.35), (0.215, 1.41), (0.245, 1.49)], gap=96)

    # ---- the bandolier, right shoulder to left hip, packed with fat brass shells in leather loops.
    slope = Vector((0.43 * w, 0, -0.36)).normalized()
    across = Vector((-slope.z, 0, slope.x))

    def on_strap(u, lift):
        x, z = (-0.165 + 0.43 * u) * w, 1.325 - 0.36 * u
        return Vector((x * s, front(x, z) - lift * s, z * s))

    with mb.bound_to("chest"):
        run = [on_strap(k / 5, 0.014) for k in range(6)] if hq else [on_strap(u, 0.016) for u in (0.0, 0.5, 1.0)]
        over = [Vector((-0.165 * w * s, _body_y(ctx, jacket, -0.165 * w, 1.36, True) + 0.02 * s, 1.37 * s)), Vector((-0.17 * w * s, 0.0, 1.42 * s))]
        behind = [back(x * w, z, 0.014) for x, z in ((0.22, 1.0), (0.0, 1.2))]
        strap = behind + over + run
        _cr_band(ctx, strap, [0.062] * len(strap), 0.009, "leather_dark", hub="axis", flat=True)
        for k in range(7 if hq else 5):
            u = 0.1 + 0.135 * k if hq else 0.12 + 0.19 * k
            r = 0.035 if hq else 0.043
            at = on_strap(u, 0.022 + r * 0.8)
            # Each shell leans with the chest under it.
            up = across + Vector((0, (on_strap(u - 0.05, 0).y - on_strap(u + 0.05, 0).y) / s, 0)) * 0.6
            n = 6 if hq else 4
            if hq:
                mb.path([at - up * 0.082 * s, at + up * 0.05 * s, at + up * 0.088 * s], [r * s, r * s, r * 0.62 * s], n, "brass")
            else:
                mb.tube(at - up * 0.085 * s, at + up * 0.085 * s, r * s, sides=n, color="brass")
            mb.tube(at - up * 0.042 * s, at + up * 0.026 * s, r * 1.17 * s, sides=n, color="leather")

    # ---- a coil of slow-match over his left shoulder, its loose end still burning.
    twist = lambda i, j: "leather" if (i + j) % 2 else "rope"  # noqa: E731  The lay of the strands.
    with mb.bound_to("chest"):
        for k in range(2):
            d = 0.046 * k if hq else 0.056 * k
            hoop = [Vector((x * w * s, (front(x * w, z) - ((0.028 if hq else 0.022) + lift) * s) if face < 0 else (_body_y(ctx, jacket, x * w, z, True) + 0.02 * s) if face else 0.0, z * s))
                    for x, z, face, lift in ((0.17 - d, 1.425, 0, 0), (0.16 - d, 1.35, -1, 0.012), (0.16 - d, 1.275, -1, 0.012), (0.168 - d * 0.9, 1.18, -1, 0.004), (0.2 - d * 0.7, 1.1 - d * 0.6, -1, 0), (0.262, 1.06 - d, -1, 0),
                                             (0.255, 1.07 - d, 1, 0), (0.19 - d * 0.7, 1.13 - d * 0.6, 1, 0), (0.16 - d, 1.3, 1, 0))]
            hoop = _cr_curve(hoop + hoop[:1], 15) if hq else hoop + hoop[:1]
            mb.path(hoop, [(0.024 if hq else 0.028) * s] * len(hoop), 4 if hq else 3, twist)
        base_ = Vector((0.19 * w * s, front(0.19 * w, 1.24) - 0.035 * s, 1.24 * s))
        tail = [base_ + Vector(p) * s for p in ((0, 0, 0), (0.015, -0.05, 0.07), (0.06, -0.07, 0.14), (0.05, -0.075, 0.225))]
        tail = _cr_curve(tail, 5) if hq else tail
        mb.path(tail, [(0.021 if hq else 0.024) * s] * len(tail), 4 if hq else 3, twist)
        mb.sphere(tail[-1], 0.03 * s, 5 if hq else 4, 3, "ember", smooth=False)
        mb.tube(tail[-1], tail[-1] + Vector((0.012, 0, 0.075)) * s, 0.022 * s, 0.003 * s, sides=4 if hq else 3, color="ember")

    # ---- a wide, soot-darkened belt with canvas shot pouches.
    with mb.bound_to("hips"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.272, 0.24, 0.85), (0.272, 0.24, 0.96))], "leather_dark", smooth=False)
        mb.box((0, -0.27 * g * s, 0.905 * s), (0.1 * s, 0.024 * s, 0.085 * s), "iron_light")
        if hq:
            mb.box((0, -0.284 * g * s, 0.905 * s), (0.055 * s, 0.01 * s, 0.045 * s), "leather_dark")
        for x in (0.17, -0.19):
            px = x * w * s
            py = -0.235 * g * s * math.sqrt(max(0.05, 1 - (px / (0.26 * w * s)) ** 2)) - 0.04 * s
            mb.box((px, py, 0.82 * s), (0.1 * s, 0.07 * s, 0.11 * s), hide)
            if hq:
                mb.box((px, py - 0.005 * s, 0.86 * s), (0.107 * s, 0.075 * s, 0.035 * s), "leather_dark")

    # ---- the press-gang shackle, locked on his right wrist, its chain snapped to a few links.
    elbow_r, wrist_r = (Vector(p) for p in ctx.joints["lower_arm.R"])
    with mb.bound_to("lower_arm.R"):
        mb.tube(elbow_r.lerp(wrist_r, 0.78), elbow_r.lerp(wrist_r, 0.99), 0.1 * s, sides=8 if hq else 4, color="iron")
        axis = (wrist_r - elbow_r).normalized()
        out = Vector((-0.5, -1, 0)).normalized()
        out = (out - axis * out.dot(axis)).normalized()
        side_v = axis.cross(out)
        if hq:
            for k in range(2):
                a = math.pi * (k - 0.5) / 2
                at = elbow_r.lerp(wrist_r, 0.885) + (out * math.cos(a) + side_v * math.sin(a)) * 0.102 * s
                mb.sphere(at, 0.011 * s, 4, 3, "iron_light", smooth=False)
        link = elbow_r.lerp(wrist_r, 0.95) + out * 0.1 * s
        for k in range(3 if hq else 1):
            nxt = link + Vector((-0.004, -0.004, -0.042)) * s
            mb.tube(link, nxt, 0.013 * s if k < 2 else 0.009 * s, 0.013 * s if k < 2 else 0.003 * s, sides=4, color="iron_light", flat=0.45 if k % 2 else 2.2)
            link = nxt

    # ---- huge, rope-callused hands.
    for side in ("L", "R"):
        wrist, tip = (Vector(p) for p in ctx.joints[f"hand.{side}"])
        with mb.bound_to(f"hand.{side}"):
            if hq:
                mb.sphere(wrist.lerp(tip, 0.5), (0.074 * s, 0.064 * s, 0.09 * s), 8, 4, skin, smooth=True)
            else:
                mb.box(tuple(wrist.lerp(tip, 0.5)), (0.135 * s, 0.12 * s, 0.165 * s), skin)

    # ---- tar-stained breeches into heavy boots.
    _boot_cuffs(ctx, "leather", flare=1.16)

    # ---- the head: cropped, square-jawed, scowling, tattooed.
    _vane_eyes(ctx, brow=((0.012, -0.203, 0.07), (0.118, -0.166, 0.096), 0.02))
    with mb.bound_to("head"):
        _crew_nose(ctx)
        for sign in (1, -1):
            _cr_ear(ctx, sign)

        # The shadow of cropped hair, with a clear hairline. Its rows sit on the head's own edges, so nothing pokes through.
        if hq:
            line, edges = ((0, 0.138), (30, 0.146), (60, 0.128), (90, 0.03), (120, -0.03), (150, -0.1), (180, -0.115)), (-0.043, 0.043, 0.122, 0.183, 0.2157)
        else:
            line, edges = ((30, 0.13), (90, 0.07), (150, -0.08)), (0.084, 0.203)
        columns = [(sign * az, z) for sign in (1, -1) for az, z in (line if sign > 0 else line[::-1]) if sign > 0 or 0 < az < 180]
        rows = [[_on_head(ctx, az, z, lift) for az, z in columns] for lift in ((-0.006, 0.008) if hq else (0.012,))]
        rows += [[_on_head(ctx, az, max(edge, z + 0.004 * (k + 1)), 0.008 if hq else 0.012) for az, z in columns] for k, edge in enumerate(edges)]
        mb.loft(rows, "rock", caps=(False, True))

        # Salt-and-pepper stubble over a square jaw: up the cheeks into sideburns, thinning out at its top edge.
        half = [(86, 0.02, (0.186, 0.0, -0.1), (0.128, 0.0, -0.19)), (66, -0.02, (0.176, -0.07, -0.11), (0.13, -0.058, -0.2)), (47, -0.05, (0.146, -0.13, -0.128), (0.108, -0.108, -0.21)),
                (28, -0.09, (0.09, -0.168, -0.148), (0.076, -0.142, -0.218)), (13, -0.126, (0.044, -0.18, -0.154), (0.04, -0.156, -0.222))]
        if not hq:
            half = [half[0], half[2], half[4]]
        full = half + [(-az, z, (-m[0], *m[1:]), (-b[0], *b[1:])) for az, z, m, b in reversed(half)]
        jaw = [[_on_head(ctx, az, z, lift) for az, z, _m, _b in full] for lift in ((-0.012, 0.005) if hq else (0.012,))]
        if hq:
            jaw.append([_on_head(ctx, az, z + (m[2] - z) * 0.4, 0.011) for az, z, m, _b in full])
        jaw += [[_at(ctx, *p[2]) for p in full], [_at(ctx, *p[3]) for p in full]]
        mb.loft(jaw, lambda k, _j: "rock" if k == len(jaw) - 2 or (hq and k < 2) else "hair_gray", smooth=False)
        tache = ((-0.084, -0.086, -0.125), (-0.045, -0.068, -0.091), (0.0, -0.063, -0.082), (0.045, -0.068, -0.091), (0.084, -0.086, -0.125)) if hq else ((-0.084, -0.08, -0.12), (0.0, -0.052, -0.084), (0.084, -0.08, -0.12))
        _head_patch(ctx, [(_face_az(ctx, x, a), a, b) for x, a, b in tache], "hair_gray", 0.009 if hq else 0.026, 0.03)
        mouth = ((-0.046, -0.112), (0.0, -0.1), (0.046, -0.112))
        _head_ink(ctx, [(_face_az(ctx, x, z), z) for x, z in mouth], 0.005 if hq else 0.009, ink, 0.005 if hq else 0.03)
        if hq:
            # A crease between the brows that nearly meet.
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.012, -0.2, 0.074), _at(ctx, sign * 0.034, -0.2, 0.074), 0.016 * s, 0.018 * s, sides=4, color=hero.brow_color)

        # Tally marks: rows on his right temple, trailing back over the ear, and down behind the jaw.
        def skull_row(az, z, step, tall):
            return lambda u, v: _on_head(ctx, az - step * u, z + tall * v, 0.009 if hq else 0.016)

        if hq:
            for az, z, groups in ((-50, 0.13, 2), (-52, 0.056, 2), (-103, -0.075, 1)):
                _tallies(mb, skull_row(az, z, 6.2, 0.056), groups, ink, 0.0046 * s)
        else:
            for az, z in ((-54, 0.075), (-104, -0.09)):
                _tallies(mb, skull_row(az, z, 11, 0.085), 1, ink, 0.0085 * s)
    # And in clustered rows down both forearms.
    for side, sign in (("L", 1), ("R", -1)):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        axis = (wrist - elbow).normalized()
        n = Vector((sign * 0.7, -1, 0)).normalized()
        n = (n - axis * n.dot(axis)).normalized()
        b = axis.cross(n)
        length = (wrist - elbow).length
        limb0, limb1 = 0.062 * s * g * hero.arm_bulk, 0.05 * s * g * hero.arm_bulk

        def radius(t):
            r = limb0 + (limb1 - limb0) * t
            d = abs(t - 0.3) * length
            bulge = math.sqrt(max(0.0, (0.104 * s) ** 2 - d * d))
            return max(r, bulge) + 0.005 * s

        def arm_row(t0, elbow=elbow, wrist=wrist, n=n, b=b, radius=radius):
            def frame(u, v):
                t = t0 + 0.13 * v
                phi = (u - 2.0) * 0.17
                return elbow.lerp(wrist, t) + (n * math.cos(phi) + b * math.sin(phi)) * radius(t)
            return frame

        if hq:
            with mb.bound_to(f"lower_arm.{side}"):
                for t0 in (0.28, 0.52):
                    _tallies(mb, arm_row(t0), 1, ink, 0.0055 * s)


def _on_skull(ctx, x, z, lift=0.004):
    """A point on the front of the skull at head-relative (x, z), lifted off it."""
    y = -0.2 * math.sqrt(max(0.0, 1 - (x / 0.2) ** 2 - (z / 0.22) ** 2))
    return _at(ctx, x, y - lift, z)


def ship_surgeon(ctx):
    """Wren, the gaunt ship's surgeon, from his portrait: tall, nearly skeletal and corpse-pale. A long, bald, bony head
    with hollow cheeks and shadowed sockets, the right eye milky and blind, the left dark and unblinking. A faint, calm
    smile, and a row of black sutures running from its right corner up across the cheek. A black anchor tattooed on the
    right temple and a skull and crossbones behind the jaw. A dark charcoal, high-collared surgeon's coat, open at the
    throat, under a cream canvas apron splashed with blood, its straps crossed behind and tied in a bow at the waist.
    Leather holsters of scalpels on both straps, two green vials at a plain belt, dark breeches and boots, long stained
    fingers, and a curved silver suture needle trailing catgut in his left hand."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    skin, shade, cloth, canvas, blood, ink = hero.skin, "canvas_dark", hero.top, "cloth_white", "velvet", "eye_dark"
    mb.plain = {skin, shade, cloth, canvas, blood}

    # ---- a long, corded neck.
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.47 * s), 0.064 * s, 0.058 * s, sides=8 if hq else 5, color=skin)

    # ---- the head: bald and long, all cheekbone, sutured into a smile.
    with _head_stretch(ctx):
        _vane_eyes(ctx, blind=-1, brow=((0.034, -0.194, 0.092), (0.122, -0.172, 0.104), 0.009))
        with mb.bound_to("head"):
            _crew_nose(ctx)
            for sign in (1, -1):
                _cr_ear(ctx, sign, shade)
                if hq:  # Cheekbones over hollow cheeks.
                    bone = ((26, -0.034, 0.004), (40, -0.034, 0.024), (58, -0.022, 0.024), (80, 0.004, 0.006))
                    mb.path([_on_head(ctx, sign * az, z, -0.006) for az, z, _r in bone], [r * s for _az, _z, r in bone], 5, skin, smooth=True)
                hollow = ((30, -0.082, -0.098), (43, -0.056, -0.132), (56, -0.044, -0.138), (68, -0.034, -0.085)) if hq else ((31, -0.07, -0.1), (50, -0.045, -0.14), (68, -0.03, -0.08))
                _head_patch(ctx, [(sign * az, a, b) for az, a, b in hollow], shade)
            mb.sphere(_at(ctx, 0, -0.092, -0.156), (0.092 * s, 0.076 * s, 0.054 * s), 8 if hq else 5, 4 if hq else 3, skin, smooth=hq)  # A bony chin.
            if hq:
                for sign in (1, -1):
                    # Sunken sockets: shadow under the brow and below the eye.
                    for columns in (((0.024, 0.072, 0.056), (0.055, 0.086, 0.054), (0.1, 0.086, 0.054), (0.134, 0.062, 0.044)), ((0.034, 0.01, 0.004), (0.06, 0.004, -0.014), (0.1, 0.004, -0.014), (0.13, 0.02, 0.01))):
                        _head_patch(ctx, [(_face_az(ctx, sign * x, a), a, b) for x, a, b in columns], shade, 0.005)
                mb.path([_at(ctx, 0, -0.172, 0.085), _at(ctx, 0, -0.196, 0.03), _at(ctx, 0, -0.213, -0.032)], [0.014 * s, 0.015 * s, 0.021 * s], 5, skin)  # A sharp nose.
                # The blind eye's clouded iris.
                mb.sphere(_at(ctx, -0.078, -0.186, 0.03), (0.022 * s, 0.008 * s, 0.025 * s), 8, 3, "cloud_shade")
            # The faint smile...
            smile = ((-0.064, -0.098), (-0.03, -0.115), (0.0, -0.118), (0.032, -0.113), (0.06, -0.1)) if hq else ((-0.064, -0.1), (0.0, -0.118), (0.06, -0.103))
            lift = 0.003 if hq else 0.008
            _head_ink(ctx, [(_face_az(ctx, x, z), z) for x, z in smile], 0.0055 if hq else 0.009, ink, lift)
            # ...and the sutures that carry it up across the right cheek.
            a0, z0 = _face_az(ctx, -0.064, -0.098), -0.098
            a1, z1 = -66, -0.028
            _head_ink(ctx, [(a0, z0), ((a0 + a1) / 2, z0 + (z1 - z0) * 0.42), (a1, z1)], 0.006 if hq else 0.009, ink, lift + 0.002)
            stitches = 6 if hq else 3
            for k in range(stitches):
                t = (k + 0.6) / stitches
                a, z = a0 + (a1 - a0) * t, z0 + (z1 - z0) * (t - 0.32 * t * (1 - t))
                lean, tall = (3.5, 0.024) if hq else (3.0, 0.03)
                _head_ink(ctx, [(a - lean, z - tall), (a + lean, z + tall)], 0.0055 if hq else 0.008, ink, lift + 0.004)

            # The anchor on his right temple.
            def anchor(points):
                return [(-64 + x * 330, 0.1 + z * 0.92) for x, z in points]

            line = 0.0065 if hq else 0.011
            _head_ink(ctx, anchor(((0, 0.05), (0, -0.056))), line, ink, lift)
            _head_ink(ctx, anchor(((-0.032, 0.032), (0.032, 0.032))), line, ink, lift)
            arc = ((-0.056, 0.004), (-0.047, -0.018), (-0.032, -0.044), (0, -0.06), (0.032, -0.044), (0.047, -0.018), (0.056, 0.004)) if hq else ((-0.052, -0.012), (0, -0.06), (0.052, -0.012))
            _head_ink(ctx, anchor(arc), [0.002, 0.014, line, line, line, 0.014, 0.002] if hq else line, ink, lift)
            if hq:
                _head_ink(ctx, anchor([(0.015 * math.sin(a), 0.064 + 0.015 * math.cos(a)) for a in (2 * math.pi * k / 6 for k in range(7))]), 0.0045, ink, lift)
                # Behind the jaw, a small skull over crossed bones.
                for flip in (1, -1):
                    _head_ink(ctx, [(-90 - 16 * flip, -0.122), (-90 + 16 * flip, -0.072)], 0.0055, ink, 0.003)
                _head_patch(ctx, [(-98, -0.08, -0.096), (-94, -0.068, -0.116), (-86, -0.068, -0.116), (-82, -0.08, -0.096)], ink, 0.007)
                for az in (-92.5, -87.5):
                    mb.sphere(_on_head(ctx, az, -0.088, 0.008), 0.0065 * s, 4, 3, skin, smooth=False)

    # ---- the coat: fitted, high-collared, long in the sleeve, its skirts split behind.
    coat = [(0.236, 0.172, 0.9), (0.264, 0.186, 1.1), (0.318, 0.196, 1.28), (0.17, 0.125, 1.385)]
    sides = q["torso"]

    def front(x, z):
        return _body_y(ctx, coat, x, z)

    with mb.bound_to("chest"):
        mb.loft([_body_ring(ctx, *row, sides) for row in [(0.262, 0.185, 1.085)] + coat[2:]], cloth, smooth=False)
        _hug_panel(ctx, front, ((1.375, -0.062, 0.062), (1.33, -0.05, 0.03), (1.292, -0.012, -0.004)), skin, 0.008)
        if hq:
            # The front crosses over and buttons at the base of the throat, and again beside the apron.
            _hug_panel(ctx, front, ((1.36, 0.045, 0.085), (1.32, 0.006, 0.09), (1.27, -0.04, 0.09)), cloth, 0.014)
            for x, z in ((0.05, 1.305), (0.2, 1.115), (-0.2, 1.115)):
                mb.sphere((x * s, front(x, z) - (0.016 if x == 0.05 else 0.004) * s, z * s), 0.015 * s, 6, 3, "iron_light", smooth=False)
    with mb.bound_to("spine"):
        mb.loft([_body_ring(ctx, *row, sides) for row in ((0.236, 0.172, 0.9), (0.26, 0.183, 1.1), (0.275, 0.182, 1.19))], cloth, smooth=False)
    with mb.bound_to("hips"):
        for sign in (1, -1):
            _cr_wrap(ctx, ((0.236, 0.2, 0.95, 40, 182), (0.275, 0.245, 0.76, 42, 180), (0.305, 0.29, 0.55, 46, 173)) if hq else ((0.236, 0.2, 0.95, 50, 182), (0.305, 0.29, 0.55, 50, 173)), 8 if hq else 5, 0.018, cloth, sign=sign)
    _open_collar(ctx, cloth, [(0.15, 1.33), (0.154, 1.38), (0.172, 1.43)], gap=90)
    for side, sign in (("L", 1), ("R", -1)):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        shoulder, r1 = Vector(ctx.joints[f"upper_arm.{side}"][0]), 0.05 * s * g * hero.arm_bulk
        with mb.bound_to(f"upper_arm.{side}"):
            sleeve = [shoulder + Vector((-sign * 0.02, 0, 0.045)) * s, shoulder.lerp(elbow, 0.12), shoulder.lerp(elbow, 0.45), shoulder.lerp(elbow, 1.06)]
            mb.path(sleeve if hq else sleeve[1:], ([0.036 * s, 0.068 * s, 0.053 * s, 0.041 * s] if hq else [0.064 * s, 0.053 * s, 0.042 * s]), 8 if hq else 4, cloth)
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.7), elbow.lerp(wrist, 0.98), r1 * 1.45, r1 * 1.75, sides=8 if hq else 4, color=cloth)
        if hq:
            hand_w, hand_t = (Vector(p) for p in ctx.joints[f"hand.{side}"])
            along = (hand_t - hand_w).normalized()
            with mb.bound_to(f"hand.{side}"):
                for k in range(4):
                    root = hand_w.lerp(hand_t, 0.7) + Vector((-sign * 0.012, -0.03 + 0.02 * k, 0)) * s
                    knuckle = root + along * 0.06 * s + Vector((-sign * 0.012, 0, 0)) * s
                    tip = knuckle + along * 0.035 * s + Vector((-sign * 0.016, 0, 0)) * s
                    mb.tube(root, knuckle, 0.011 * s, 0.009 * s, sides=3, color=skin)
                    mb.tube(knuckle, tip, 0.009 * s, 0.007 * s, sides=3, color=blood if k in (1, 2) else skin)
    if hq:
        # The curved silver suture needle pinched in his left hand, trailing black catgut.
        hand_w, hand_t = (Vector(p) for p in ctx.joints["hand.L"])
        pinch = hand_w.lerp(hand_t, 1.1) + Vector((-0.02, -0.05, 0)) * s
        with mb.bound_to("hand.L"):
            arc = [pinch + Vector((0.025 * math.cos(a), -0.025 * math.sin(a), 0.01 * math.sin(a))) * s for a in (0.0, 0.8, 1.6, 2.4, 3.1)]
            mb.path(arc, [0.003 * s, 0.003 * s, 0.003 * s, 0.003 * s, 0.001 * s], 3, "silver")
            mb.path([arc[0], arc[0] + Vector((0.01, -0.01, -0.06)) * s, arc[0] + Vector((-0.005, -0.02, -0.13)) * s], [0.002 * s] * 3, 3, ink)

    # ---- the canvas apron, bib to knee, splashed with blood.
    bib = [(0.284, 0.205, 1.085, 44), (0.33, 0.216, 1.2, 35), (0.335, 0.212, 1.285, 30)]
    waist = [(0.25, 0.21, 0.93, 48), (0.283, 0.204, 1.1, 44), (0.3, 0.2, 1.18, 38)]
    skirt = [(0.25, 0.215, 0.95, 52), (0.292, 0.29, 0.75, 52), (0.32, 0.365, 0.49, 50)]  # Flared, to clear his knees as he walks.
    with mb.bound_to("spine"):
        mb.loft(_front_shell(ctx, waist, wall=0.014), canvas, smooth=False)
    stains = lambda rows: lambda x, z: _front_y(ctx, rows, x * s, z * s)  # noqa: E731
    lift = 0.006 if hq else 0.01
    with mb.bound_to("chest"):
        mb.loft(_front_shell(ctx, bib, wall=0.014), canvas, smooth=False)
        for x, z, r, spin, drip in (((-0.09, 1.185, 0.056, 0.3, 0.02), (0.088, 1.236, 0.05, 1.2, 0.04), (0.035, 1.125, 0.036, 2.2, 0.0)) if hq else ((-0.085, 1.18, 0.06, 0.3, 0.01), (0.08, 1.23, 0.06, 1.2, 0.01))):
            _splash(ctx, stains(bib), x, z, r, blood, spin, drip, lift)

        # Straps over the shoulders, crossed behind.
        def behind(x, z, lift):
            return Vector((x * s, _body_y(ctx, coat, x, z, True) + lift * s, z * s))

        edge = 0.335 * w * math.sin(math.radians(25))
        for sign in (1, -1):
            run = [Vector((sign * edge * s, _front_y(ctx, bib, edge * s, 1.27 * s) - 0.004 * s, 1.265 * s)), Vector((sign * 0.125 * s, front(0.125, 1.35) - 0.014 * s, 1.355 * s)), Vector((sign * 0.128 * s, 0.0, 1.41 * s)),
                   behind(sign * 0.115, 1.34, 0.014), behind(sign * 0.08, 1.27, 0.014 + 0.005 * sign), behind(0.0, 1.16, 0.014 + 0.005 * sign), behind(-sign * 0.09, 1.02, 0.014)]
            if not hq:
                run = [run[0], run[2]] + [p + Vector((0, 0.016 * s, 0)) for p in run[4:]]
            _cr_band(ctx, run, [0.02 if hq else 0.026] * len(run), 0.006, canvas, hub="axis", flat=True)

            # A leather holster of scalpels on each strap.
            x, z = sign * 0.188, 1.205
            with mb.xf(Matrix.Translation((x * s, front(x, z) - 0.014 * s, z * s)) @ Matrix.Rotation(sign * math.radians(30), 4, "Z") @ Matrix.Rotation(math.radians(-8), 4, "X")):
                mb.box((0, 0, 0), (0.09 * s, 0.032 * s, 0.092 * s), "leather")
                if hq:
                    mb.box((0, -0.004 * s, 0.012 * s), (0.096 * s, 0.032 * s, 0.022 * s), "leather_dark")
                    mb.box((0, -0.004 * s, -0.03 * s), (0.096 * s, 0.032 * s, 0.012 * s), "leather_dark")
                for k, dx in enumerate((-0.028, 0.0, 0.028) if hq else (-0.022, 0.022)):
                    up = 0.012 * (k % 2)
                    if hq:
                        mb.tube((dx * s, 0, 0.03 * s), (dx * s, 0, (0.074 + up) * s), 0.0085 * s, sides=4, color="iron_light")
                        mb.tube((dx * s, 0, (0.072 + up) * s), ((dx + 0.004) * s, 0, (0.138 + up) * s), 0.0125 * s, 0.002 * s, sides=4, color="silver")
                    else:
                        mb.tube((dx * s, 0, 0.03 * s), (dx * s, 0, 0.135 * s), 0.014 * s, 0.004 * s, sides=3, color="silver")

    with mb.bound_to("hips"):
        mb.loft(_front_shell(ctx, skirt, wall=0.014), canvas, smooth=False)
        for x, z, r, spin, drip in (((-0.12, 0.575, 0.074, 0.2, 0.0), (0.12, 0.6, 0.074, 1.0, 0.0), (0.135, 0.74, 0.034, 2.0, 0.04), (-0.095, 0.73, 0.04, 0.7, 0.04)) if hq else ((-0.115, 0.58, 0.08, 0.2, 0.0), (0.115, 0.62, 0.08, 1.0, 0.0))):
            _splash(ctx, stains(skirt), x, z, r, blood, spin, drip, 0.012)
        # A plain belt under them, clear of the base one.
        fit = 1.0 if hq else 1.1
        mb.loft([_body_ring(ctx, 0.224 * fit, 0.25 * fit, z, sides) for z in (0.868, 0.94)], "leather_dark", smooth=False)
        mb.box((0, -(0.25 * fit * g + 0.004) * s, 0.904 * s), (0.07 * s, 0.014 * s, 0.056 * s), "iron_light")
        # The apron's ties, round the waist over the coat and tied in a bow behind.
        mb.loft([_body_ring(ctx, 0.23 * fit, 0.256 * fit, z, sides) for z in (0.936, 0.968)], canvas, smooth=False)
        knot = Vector((0, 0.256 * fit * g + 0.012, 0.953)) * s
        for sign in (1, -1):
            loop = [knot, knot + Vector((sign * 0.06, 0.02, 0.04)) * s, knot + Vector((sign * 0.105, 0.012, 0.012)) * s, knot + Vector((sign * 0.055, 0.016, -0.016)) * s]
            mb.plate(loop, 0.018 * s, canvas)
            mb.plate([knot, knot + Vector((sign * 0.05, 0.03, -0.17)) * s, knot + Vector((sign * 0.088, 0.03, -0.155)) * s], 0.012 * s, canvas)
        mb.sphere(knot + Vector((0, 0.008, 0)) * s, 0.022 * s, 5 if hq else 4, 3, canvas, smooth=False)
        if hq:
            # Two corked vials of sedative at the belt.
            for x, y in ((0.165, -0.13), (0.193, -0.09)):
                at = Vector((x, y, 0.87)) * s
                mb.tube(at, at + Vector((0, 0, 0.055)) * s, 0.015 * s, sides=5, color="glass")
                mb.tube(at + Vector((0, 0, 0.055)) * s, at + Vector((0, 0, 0.072)) * s, 0.01 * s, sides=4, color="wood_light")

    # ---- dark fitted breeches tucked into plain boots.
    _boot_cuffs(ctx, "leather_dark", flare=1.1)


# ---- Vane, across the three acts ----------------------------------------------------------------

def _open_shell(ctx, rows, opening, wall=0.018):
    """Loft rings for a garment wrapped round the body but open down the front, such as a vest or jerkin.
    Each row is (rx, ry, z); opening is the half-angle of the front gap in degrees."""
    s, w, g = ctx.s, ctx.w, ctx.g
    points = 11 if ctx.hq else 8
    pad = 0.0 if ctx.hq else 0.014  # LQ bodies are coarse polygons: stand clear of their corners.
    out = []
    for rx, ry, z in rows:
        rx, ry = rx + pad, ry + pad

        def arc(rx_, ry_, backward):
            angles = [math.radians(270 + opening + (360 - 2 * opening) * k / (points - 1)) for k in range(points)]
            pts = [(rx_ * w * s * math.cos(a), ry_ * g * s * math.sin(a), z * s) for a in angles]
            return pts[::-1] if backward else pts
        out.append(arc(rx, ry, False) + arc(rx - wall, ry - wall, True))
    return out


def _surface_y(ctx, rows, x, z):
    """y of the front of a body loft at (x, z), both scaled. rows are (rx, ry, z) as given to _body_ring."""
    s, w, g = ctx.s, ctx.w, ctx.g
    rows = sorted(rows, key=lambda r: r[2])
    rx, ry = rows[0][0], rows[0][1]
    for (rx0, ry0, z0), (rx1, ry1, z1) in zip(rows, rows[1:]):
        if z0 * s <= z <= z1 * s:
            t = (z - z0 * s) / ((z1 - z0) * s)
            rx, ry = rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t
    if z > rows[-1][2] * s:
        rx, ry = rows[-1][0], rows[-1][1]
    return -ry * g * s * math.sqrt(max(0.05, 1 - (x / (rx * w * s)) ** 2))


_BASE_CHEST = [(0.235, 0.16, 1.08), (0.3, 0.17, 1.28), (0.14, 0.1, 1.37)]
_COAT_FRONT = [(0.22, 0.165, 0.9), (0.25, 0.175, 1.06), (0.315, 0.185, 1.28), (0.15, 0.11, 1.38)]


def _v_neck(ctx, rows, inner, outer=None, depth=1.18):
    """An open collar: a V of bare throat, optionally framed by a wider V of shirt."""
    mb, s, w = ctx.mb, ctx.s, ctx.w
    with mb.bound_to("chest"):
        for color, half, bottom, lift in ((outer, 0.1, depth - 0.03, 0.004), (inner, 0.065, depth, 0.008)):
            if color is None:
                continue
            top = 1.35
            pts = [(-half * w * s, top * s), (half * w * s, top * s), (0.0, bottom * s)]
            mb.plate([(x, _surface_y(ctx, rows, x, z) - lift * s, z) for x, z in pts], 0.004 * s, color)


@contextlib.contextmanager
def _vane_tones(ctx, *more):
    """Paints his hair colours in even tones, without the wood grain, and only while his hair is being built. more names
    another character's hair colours."""
    was = ctx.mb.plain
    ctx.mb.plain = set(was) | {ctx.hero.hair, "wood_mid", "wood_deck", *more}
    try:
        yield
    finally:
        ctx.mb.plain = was


def _vane_lock(ctx, control, n, thick, streak=0, lit=1, wide=1.35, tones=None):
    """One soft, rounded lock of Vane's hair through head-relative (x, y, z, half-width) points. streak 1 paints a light
    streak along its top; -1 leaves the whole lock in shadow. lit is the side the light catches: the other edge is
    darker. wide fattens it in LQ, where there are fewer of them. tones are another character's (main, light, shade)."""
    s, hq = ctx.s, ctx.hq
    main, light, shade = tones or (ctx.hero.hair, "wood_deck", "wood_mid")
    run = _cr_curve(control, n)
    widths = [max(0.003, p[3]) * (1.0 if hq or p[3] < 0.005 else wide) for p in run]
    points, widest, rings = [_at(ctx, p[0], p[1], p[2]) for p in run], max(widths), []
    for i, p in enumerate(points):
        along = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized()
        out = p - _at(ctx, 0, 0.03, 0.03)
        out = (out - along * out.dot(along)).normalized()
        side = along.cross(out) * widths[i] * s * lit
        out = out * thick * s * max(0.15, widths[i] / widest)
        ring = [p + side, p + side * 0.45 + out * 0.9, p - side * 0.55 + out * 0.85, p - side, p - out * 0.6] if hq else [p + side, p + out, p - side, p - out * 0.6]
        rings.append(ring if lit > 0 else ring[::-1])
    top = light if streak > 0 else shade if streak < 0 else main
    body = shade if streak < 0 else main
    tones = [body, top, shade, shade, shade] if hq else [body, top, shade, shade]
    if lit < 0:
        tones = tones[-2::-1] + tones[-1:]
    ctx.mb.loft(rings, lambda _i, j: tones[j], smooth=hq)


def _vane_crown(ctx, rows, color="wood_mid"):
    """The scalp above the band, as one closed dome. rows are head-relative (radius, shift back, z), bottom first."""
    n = 12 if ctx.hq else 8
    rings = [[_at(ctx, r * math.cos(2 * math.pi * k / n), dy + r * math.sin(2 * math.pi * k / n), z) for k in range(n)] for r, dy, z in rows]
    with ctx.mb.bound_to("head"):
        ctx.mb.loft(rings, color, smooth=ctx.hq)


def _vane_nape(ctx, helm=False, tones=None):
    """The short hair below his bandana or helm: a scalp from temple to temple, waves over and behind the ears, short
    sideburns, and layered tips at the nape, all ending about level with the bottom of the ears."""
    hq = ctx.hq
    shade = tones[2] if tones else "wood_mid"
    extra = tones if tones else ()

    def back(az, r, z, w):
        """Azimuth in degrees from the back of the head, towards his left."""
        a = math.radians(az)
        return r * math.sin(a), 0.036 + r * math.cos(a), z, w

    with _vane_tones(ctx, *extra):
        up = 0.0 if hq else 0.012
        if helm:
            _hair_fall(ctx, (82, 105, 130, 155, 180, 205, 230, 255, 278) if hq else (84, 120, 160, 200, 240, 276), [(r + up, r + up, dy, z) for r, dy, z in ((0.2, 0.03, 0.08), (0.203, 0.03, 0.02), (0.192, 0.02, -0.06), (0.165, 0.02, -0.12))], 0.022, shade)
        else:
            _hair_fall(ctx, (64, 84, 105, 130, 155, 180, 205, 230, 255, 276, 296) if hq else (66, 100, 140, 180, 220, 260, 294), [(r + up * (z < 0.1), r + up * (z < 0.1), 0.036, z) for r, z in ((0.172, 0.17), (0.2, 0.11), (0.206, 0.05))], 0.022, shade)
            low = [(0.204, 0.036, 0.07), (0.202, 0.034, -0.01), (0.17, 0.03, -0.1)]
            _hair_fall(ctx, (108, 132, 156, 180, 204, 228, 252) if hq else (108, 144, 180, 216, 252), [(r + up, r + up, dy, z) for r, dy, z in low], 0.022, shade)
        locks = []
        if helm:
            for sign in (1, -1):
                locks += [([back(sign * 82, 0.2, 0.075, 0.03), back(sign * 78, 0.212, 0.02, 0.036), back(sign * 72, 0.206, -0.04, 0.03), back(sign * 76, 0.206, -0.09, 0.003)], 0, sign, True),
                          ([back(sign * 58, 0.205, 0.075, 0.034), back(sign * 56, 0.214, 0.01, 0.04), back(sign * 50, 0.204, -0.055, 0.032), back(sign * 56, 0.2, -0.105, 0.003)], 1, sign, True),
                          ([back(sign * 27, 0.208, 0.085, 0.05), back(sign * 26, 0.212, 0.04, 0.056), back(sign * 23, 0.219, -0.015, 0.042), back(sign * 29, 0.246, -0.068, 0.003)], sign > 0, sign, True)]
            locks.append(([back(-3, 0.21, 0.085, 0.05), back(2, 0.217, 0.04, 0.06), back(-3, 0.214, -0.015, 0.044), back(4, 0.222, -0.08, 0.003)], 0, 1, True))
        else:
            for sign in (1, -1):
                locks += [
                    # Back over the top of the ear, from the temple.
                    ([(sign * 0.168, -0.092, 0.118, 0.018), (sign * 0.2, -0.05, 0.088, 0.03), (sign * 0.222, 0.012, 0.074, 0.032), (sign * 0.228, 0.066, 0.036, 0.03), (sign * 0.236, 0.098, -0.02, 0.003)], 1, sign, True),
                    # Behind the ear, flicking out under it.
                    ([(sign * 0.196, 0.075, 0.1, 0.024), (sign * 0.212, 0.098, 0.03, 0.038), (sign * 0.198, 0.106, -0.045, 0.034), (sign * 0.196, 0.09, -0.095, 0.003)], 0, sign, True),
                    # The sideburn.
                    ([(sign * 0.176, -0.082, 0.105, 0.012), (sign * 0.196, -0.05, 0.058, 0.02), (sign * 0.2, -0.042, 0.0, 0.015), (sign * 0.197, -0.05, -0.045, 0.003)], 0, -sign, hq),
                    # The nape, underneath.
                    ([back(sign * 54, 0.196, 0.01, 0.045), back(sign * 50, 0.198, -0.045, 0.056), back(sign * 43, 0.186, -0.09, 0.042), back(sign * 50, 0.186, -0.13, 0.003)], 0, sign, hq),
                    ([back(sign * 19, 0.196, 0.0, 0.05), back(sign * 18, 0.198, -0.05, 0.06), back(sign * 12, 0.184, -0.096, 0.046), back(sign * 20, 0.187, -0.136, 0.003)], 0 if hq else -1, sign, True),
                    # The layer over it, falling from the band.
                    ([back(sign * 36, 0.192, 0.112, 0.05), back(sign * 38, 0.212, 0.05, 0.068), back(sign * 34, 0.213, -0.01, 0.06), back(sign * 41, 0.206, -0.066, 0.003)], int(sign < 0), sign, True)]
            locks.append(([back(-3, 0.194, 0.112, 0.052), back(1, 0.216, 0.05, 0.072), back(-4, 0.216, -0.016, 0.062), back(5, 0.207, -0.08, 0.003)], 1, 1, True))
        with ctx.mb.bound_to("head"):
            for run, streak, lit, low_too in locks:
                if hq or low_too:
                    _vane_lock(ctx, run, len(run) + 1 if hq else 3, 0.012 if helm else 0.018, int(streak if hq else min(streak, 0)), lit, 1.05, tones=tones)


def _vane_quiff(ctx, tones=None):
    """The hair above his bandana: a full quiff rolled up off the forehead and back towards his right, one lock breaking
    forward over the band on his left, and layers down the back of the crown."""
    hq = ctx.hq
    shade = tones[2] if tones else "wood_mid"
    extra = tones if tones else ()
    with _vane_tones(ctx, *extra):
        rows = ((0.166, 0.035, 0.165), (0.192, 0.028, 0.2), (0.176, 0.012, 0.255), (0.115, 0.0, 0.292), (0.04, -0.01, 0.304))
        _vane_crown(ctx, rows if hq else [rows[i] for i in (0, 1, 2, 4)], color=shade)
        locks = [
            # Rolling up from the forehead and over towards his right, the highest at the front.
            ([(0.1, -0.12, 0.165, 0.028), (0.08, -0.176, 0.24, 0.05), (0.03, -0.105, 0.302, 0.06), (-0.045, 0.015, 0.304, 0.058), (-0.1, 0.12, 0.262, 0.045), (-0.13, 0.182, 0.196, 0.003)], 0, 1),
            ([(0.055, -0.13, 0.16, 0.03), (0.02, -0.196, 0.226, 0.052), (-0.045, -0.152, 0.29, 0.06), (-0.12, -0.04, 0.292, 0.054), (-0.175, 0.065, 0.246, 0.04), (-0.196, 0.125, 0.186, 0.003)], 1, 1),
            ([(0.0, -0.13, 0.155, 0.03), (-0.052, -0.188, 0.206, 0.048), (-0.118, -0.13, 0.262, 0.054), (-0.18, -0.02, 0.252, 0.046), (-0.214, 0.06, 0.196, 0.003)], 0, 1),
            ([(-0.055, -0.122, 0.152, 0.026), (-0.115, -0.152, 0.186, 0.042), (-0.172, -0.078, 0.216, 0.046), (-0.212, 0.012, 0.194, 0.034), (-0.232, 0.055, 0.156, 0.003)], int(hq), 1),
            # And round on his left.
            ([(0.105, -0.115, 0.165, 0.028), (0.142, -0.144, 0.225, 0.046), (0.168, -0.055, 0.262, 0.052), (0.178, 0.05, 0.236, 0.046), (0.196, 0.13, 0.166, 0.003)], int(hq), -1),
            ([(0.125, -0.095, 0.158, 0.024), (0.18, -0.09, 0.186, 0.038), (0.212, -0.01, 0.196, 0.04), (0.222, 0.055, 0.17, 0.028), (0.238, 0.095, 0.132, 0.003)], 0, -1),
            # The lock breaking forward over the band.
            ([(0.058, -0.135, 0.236, 0.024), (0.088, -0.19, 0.23, 0.04), (0.126, -0.18, 0.178, 0.04), (0.134, -0.164, 0.132, 0.028), (0.103, -0.18, 0.103, 0.003)], 1, 1),
            # Layers down the back of the crown, their tips lying on the band.
            ([(0.02, 0.03, 0.292, 0.04), (0.02, 0.128, 0.274, 0.07), (0.01, 0.198, 0.216, 0.068), (-0.02, 0.244, 0.14, 0.003)], int(hq), 1),
            ([(-0.07, 0.06, 0.28, 0.035), (-0.095, 0.14, 0.236, 0.064), (-0.112, 0.186, 0.186, 0.056), (-0.142, 0.206, 0.135, 0.003)], 0, 1),
            ([(0.1, 0.05, 0.272, 0.035), (0.122, 0.13, 0.23, 0.064), (0.126, 0.18, 0.182, 0.056), (0.114, 0.224, 0.135, 0.003)], 0, -1),
        ]
        if hq:
            # Thin strands between them, one pale and the others dark, so the locks read.
            locks += [([(0.075, -0.14, 0.165, 0.01), (0.052, -0.198, 0.236, 0.016), (-0.012, -0.128, 0.314, 0.018), (-0.085, -0.01, 0.316, 0.016), (-0.142, 0.09, 0.262, 0.003)], 1, 1),
                      ([(0.028, -0.14, 0.155, 0.01), (-0.018, -0.204, 0.212, 0.016), (-0.085, -0.148, 0.284, 0.018), (-0.158, -0.03, 0.288, 0.016), (-0.205, 0.07, 0.226, 0.003)], -1, 1),
                      ([(0.02, -0.135, 0.17, 0.012), (0.0, -0.2, 0.196, 0.024), (-0.02, -0.196, 0.15, 0.02), (0.002, -0.194, 0.128, 0.003)], 0, 1)]
        with ctx.mb.bound_to("head"):
            for run, streak, lit in locks:
                _vane_lock(ctx, run, len(run) + 1 if hq else 4 if len(run) > 4 and run[1][3] > 0.042 else 3, (0.028 if hq else 0.02) if run[1][3] > 0.03 else 0.014, streak, lit, tones=tones)


def _vane_eyes(ctx, blind=0, brow=((0.028, -0.193, 0.078), (0.13, -0.166, 0.08), 0.015)):
    """Vane's LQ eyes and brows, under every hat and helm. Each eye is one piece: a white block whose front steps in to
    the iris and then the pupil. HQ has the shared face. Others can borrow them: blind is the side (1 his left, -1 his
    right) whose eye is plain and milky, and brow is the (inner, outer, radius) of each brow."""
    if ctx.hq:
        return
    mb, s = ctx.mb, ctx.s
    with mb.bound_to("head"):
        for sign in (1, -1):
            steps = ((0.077, 0.035, 0.028, -0.15), (0.077, 0.035, 0.028, -0.198), (0.071, 0.021, 0.0245, -0.2005), (0.071, 0.009, 0.014, -0.2025))
            rings = [[_at(ctx, sign * x + a * w, y, 0.028 + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, w, h, y in steps]
            if sign == blind:
                mb.loft(rings[:2], "cloud_shade", caps=(False, True))
            else:
                mb.loft(rings, lambda i, _j: ctx.hero.iris if i == 2 else "eye_white", caps=(False, False))
                a, b, c, d = rings[-1]
                mb.loft([[a, b], [d, c]], "eye_dark", caps=(False, False), closed=False)  # The pupil fills the middle.
            (x0, y0, z0), (x1, y1, z1), thick = brow
            mb.tube(_at(ctx, sign * x0, y0, z0), _at(ctx, sign * x1, y1, z1), thick * s, sides=3, color=ctx.hero.brow_color)


def _vane_head(ctx, act, tones=None):
    """Vane's face and hair, constant across the acts, from his portraits: short, thick, wavy golden-brown hair, rolled up
    off the brow into a full quiff swept back towards his right, with one lock breaking over the bandana on his left,
    short waves round the ears and layered tips at the nape; hazel-green eyes under dark brows; a small scar through the
    right brow; a crooked half-smile pulled up on the left; and the red bandana across the forehead, knotted on the right
    with its tails streaming. The haircut never changes. From Act 2 the bandana has a gold-thread hem. In Act 3 a hat
    covers the crown, so only the hair below the band is built."""
    mb, s, hq, red = ctx.mb, ctx.s, ctx.hq, "gem_red"
    if act < 3:
        _vane_quiff(ctx, tones=tones)
    else:
        with _vane_tones(ctx, *(tones if tones else ())):
            _vane_crown(ctx, ((0.166, 0.035, 0.165), (0.1, 0.02, 0.194), (0.04, 0.01, 0.2)), color=tones[2] if tones else "wood_mid")  # Closes the band, inside the hat.
    _vane_nape(ctx, tones=tones)
    _vane_eyes(ctx)
    with mb.bound_to("head"):
        for sign in (1, -1):
            _cr_ear(ctx, sign)

        # The bandana: a band round the brow, above the eyebrows and hugging the hair at the back.
        n = 16 if hq else 12
        rings = []
        for z, pad in ((0.108, 0.012), (0.172, 0.01)):
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                ca, sa = math.cos(a), math.sin(a)
                skull = 0.2 * math.sqrt(max(0.0, 1 - (z / 0.22) ** 2))
                cap = 0.04 * sa + math.sqrt(max(0.0, 0.208 ** 2 - (z - 0.06) ** 2 - (0.04 * ca) ** 2))
                r = max(skull, cap) + pad
                ring.append(_at(ctx, r * ca, r * sa, z))
            rings.append(ring)
        mb.loft(rings, red, smooth=False, caps=(False, False))
        if act >= 2 and hq:
            for ring in rings:
                mb.path(ring + ring[:1], [0.004 * s] * (n + 1), 3, "gold")
        # The knot on the right, and two tails streaming back.
        knot = _at(ctx, -0.19, 0.08, 0.14)
        mb.sphere(knot, 0.032 * s, 6 if hq else 4, 3, red, smooth=False)
        tails = [[knot, knot + Vector((-0.09, 0.12, 0.03)) * s, knot + Vector((-0.17, 0.2, -0.02)) * s, knot + Vector((-0.11, 0.17, -0.05)) * s],
                 [knot, knot + Vector((-0.06, 0.1, -0.08)) * s, knot + Vector((-0.12, 0.17, -0.17)) * s, knot + Vector((-0.08, 0.13, -0.15)) * s]]
        for tail in (tails if hq else tails[:1]):
            if act == 1 and hq:
                # Frayed by sun and salt: a ragged end.
                a, b = tail[2], tail[3]
                tail = tail[:2] + [a, a.lerp(b, 0.35) + Vector((0, 0, -0.02)) * s, a.lerp(b, 0.6), a.lerp(b, 0.8) + Vector((0, 0, -0.02)) * s, b]
            mb.plate(tail, 0.012 * s, red)

        if hq:
            # A small scar through the right brow, and the crooked half-smile pulled up on the left.
            mb.path([_on_skull(ctx, -0.088, 0.15), _at(ctx, -0.083, -0.207, 0.09), _on_skull(ctx, -0.078, 0.055)], [0.003 * s, 0.005 * s, 0.003 * s], 3, "skin_light")
            mb.path([_on_skull(ctx, x, z) for x, z in ((-0.05, -0.1), (0.0, -0.104), (0.04, -0.097), (0.068, -0.077))], [0.004 * s, 0.0045 * s, 0.0045 * s, 0.003 * s], 3, "eye_dark")


def vane_deckhand(ctx):
    """Act 1, Vane's Night Variant / Deckhand heist outfit from the reference sheet: his red bandana, tousled
    golden-brown quiff, brow scar and crooked half-smile, over an open dark slate-navy jacket with an upturned
    collar, off-white V-neck undershirt, rolled mid-forearm sleeves, fingerless brown leather gloves, a studded
    diagonal brown leather baldric (right shoulder to left hip), utility belt with front/back pouches and a
    brass climbing D-ring, rappelling thigh harness with right-thigh pouch, coiled climbing rope at the back-left
    hip, 3-pronged steel grappling hook at the left hip, dark charcoal trousers, and tall cuffed brown boots."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    mb.plain = set(mb.plain) | {"navy", "cloth_white", "cloth_black", "leather", "leather_dark", "rope"}
    _vane_head(ctx, 1, tones=("wood_mid", "wood_light", "hair_brown"))

    # ---- open dark-navy jacket with upturned collar over the off-white V-neck undershirt.
    _v_neck(ctx, _BASE_CHEST, hero.skin, depth=1.2)
    jacket_chest = [(0.250, 0.178, 1.07), (0.312, 0.186, 1.28), (0.165, 0.118, 1.37)]
    jacket_spine = [(0.214, 0.158, 0.93), (0.250, 0.178, 1.08)]
    with mb.bound_to("chest"):
        mb.loft(_open_shell(ctx, jacket_chest, 26), "navy", smooth=False)
        if hq:
            # Small brass coat buttons along the right front edge (viewer's left) + lapel fold hints.
            for bz in (1.14, 1.08, 1.02):
                bx = -0.105 * w * s
                by = _surface_y(ctx, jacket_chest if bz >= 1.08 else jacket_spine, bx, bz * s) - 0.008 * s
                mb.sphere((bx, by, bz * s), 0.011 * s, 4, 2, "brass", smooth=False)
            for sign in (1, -1):
                y0 = _surface_y(ctx, _BASE_CHEST, sign * 0.068 * w * s, 1.35 * s)
                mb.plate([
                    (sign * 0.068 * w * s, y0 - 0.010 * s, 1.35 * s),
                    (sign * 0.132 * w * s, y0 - 0.022 * s, 1.335 * s),
                    (sign * 0.082 * w * s, _surface_y(ctx, _BASE_CHEST, sign * 0.082 * w * s, 1.25 * s) - 0.014 * s, 1.25 * s),
                ], 0.006 * s, "navy")
    with mb.bound_to("spine"):
        mb.loft(_open_shell(ctx, jacket_spine, 22), "navy", smooth=False)
    # Tall upturned navy jacket collar framing his neck and jawline (lean collar band in LQ).
    if hq:
        _armada_collar(ctx, (0.140, 1.345), (0.242, 1.462), 40, "navy", "navy", "storm_dark", -0.022, 9)
    else:
        cols = []
        for k in range(5):
            a = math.radians(40 + 280 * k / 4)
            d = Vector((math.sin(a), -math.cos(a), 0))
            cols.append([(d * r + Vector((0, 0.006, z))) * s for r, z in ((0.140, 1.345), (0.238, 1.455))])
        with mb.bound_to("chest"):
            mb.loft(cols, "navy", caps=(False, False), smooth=False)

    # ---- diagonal studded brown leather baldric: RIGHT shoulder (-X) to LEFT waist (+X), front and back.
    def _jacket_y(x, z, back=False):
        rows = jacket_chest if z >= 1.08 else jacket_spine
        y = _surface_y(ctx, rows, x * w * s, z * s)
        return (-y if back else y) + (0.012 if back else -0.012) * s

    with mb.bound_to("chest"):
        if hq:
            front_pts = [((-0.18 + 0.34 * t) * w * s, _jacket_y(-0.18 + 0.34 * t, 1.33 - 0.36 * t, False), (1.33 - 0.36 * t) * s) for t in (0.0, 0.33, 0.66, 1.0)]
            back_pts = [((-0.18 + 0.34 * t) * w * s, _jacket_y(-0.18 + 0.34 * t, 1.33 - 0.36 * t, True), (1.33 - 0.36 * t) * s) for t in (0.0, 0.33, 0.66, 1.0)]
            _armada_strap(ctx, [(Vector(p), Vector((0.0, -1.0, 0.0))) for p in front_pts], 0.028, 0.010, "leather", "brass", 0.004)
            _armada_strap(ctx, [(Vector(p), Vector((0.0, 1.0, 0.0))) for p in back_pts], 0.028, 0.010, "leather", "brass", 0.0)
            for t in (0.10, 0.24, 0.72, 0.86):
                sx, sz = -0.18 + 0.34 * t, 1.33 - 0.36 * t
                mb.sphere((sx * w * s, _jacket_y(sx, sz, False) - 0.010 * s, sz * s), 0.009 * s, 4, 2, "brass", smooth=False)
        else:
            p0 = Vector((-0.18 * w * s, _jacket_y(-0.18, 1.33, False) - 0.032 * s, 1.33 * s))
            p1 = Vector((0.16 * w * s, _jacket_y(0.16, 0.97, False) - 0.032 * s, 0.97 * s))
            mb.tube(p0, p1, 0.025 * s, 0.025 * s, 3, "leather")
            b0 = Vector((-0.18 * w * s, _jacket_y(-0.18, 1.33, True) + 0.052 * s, 1.33 * s))
            b1 = Vector((0.16 * w * s, _jacket_y(0.16, 0.97, True) + 0.052 * s, 0.97 * s))
            mb.tube(b0, b1, 0.025 * s, 0.025 * s, 3, "leather")
        # Bold brass baldric buckle at mid-chest!
        bx, bz = -0.045, 1.185
        mb.box((bx * w * s, _jacket_y(bx, bz, False) - (0.008 if hq else 0.028) * s, bz * s), (0.042 * s, 0.018 * s, 0.046 * s), "brass")

    # ---- rolled mid-forearm navy sleeves & cuffed fingerless brown leather gloves.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r0, r1 = 0.062 * s * g * hero.arm_bulk, 0.05 * s * g * hero.arm_bulk
        radius = lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t  # noqa: E731
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.0), elbow.lerp(wrist, 0.34), radius(0.0) * 1.24, radius(0.34) * 1.28, sides=8 if hq else 4, color="navy")
            # Crisp dark-brown wrist cuff of his fingerless glove.
            mb.tube(elbow.lerp(wrist, 0.82), elbow.lerp(wrist, 0.99), radius(0.82) * 1.16, radius(0.99) * 1.22, sides=6 if hq else 4, color="leather_dark")
        if hq:
            hand_w, hand_t = (Vector(p) for p in ctx.joints[f"hand.{side}"])
            with mb.bound_to(f"hand.{side}"):
                mb.tube(hand_w.lerp(hand_t, 0.78), hand_w.lerp(hand_t, 1.00), 0.046 * s, 0.036 * s, sides=5, color="skin_mid")

    # ---- utility belt: brass buckle + climbing D-ring, front/back pouches, coiled rope (back-left), 3-pronged grappling hook (left).
    with mb.bound_to("hips"):
        # Bold front brass buckle + hanging climbing D-ring!
        mb.box((0.0, -0.168 * g * s, 0.905 * s), (0.058 * s, 0.022 * s, 0.054 * s), "brass")
        mb.box((0.0, -0.175 * g * s, 0.858 * s), (0.042 * s, 0.016 * s, 0.046 * s), "brass")
        if hq:
            mb.box((0.0, -0.179 * g * s, 0.858 * s), (0.022 * s, 0.014 * s, 0.026 * s), "cloth_black")
        # Front leather utility pouches flanking the buckle + rear pouches (merged wide pack in LQ)!
        pouches = (
            (-0.132, -0.145, 0.885, 0.068, 0.048, 0.072),
            (0.132, -0.145, 0.885, 0.068, 0.048, 0.072),
            (-0.088, 0.162, 0.888, 0.072, 0.046, 0.074),
            (0.088, 0.162, 0.888, 0.072, 0.046, 0.074),
        ) if hq else (
            (-0.132, -0.145, 0.885, 0.068, 0.048, 0.072),
            (0.132, -0.145, 0.885, 0.068, 0.048, 0.072),
            (0.0, 0.162, 0.888, 0.165, 0.046, 0.074),
        )
        for px, py, pz, sx, sy, sz in pouches:
            mb.box((px * w * s, py * g * s, pz * s), (sx * s, sy * s, sz * s), "leather")
            if hq:
                mb.box((px * w * s, (py + (-0.008 if py < 0 else 0.008)) * g * s, (pz + 0.024) * s), ((sx + 0.006) * s, (sy + 0.006) * s, 0.024 * s), "leather_dark")
        # Coiled climbing rope hanging from a steel carabiner on his BACK-LEFT hip (+X, +Y)!
        rope_c = Vector((0.185 * w * s, 0.125 * g * s, 0.725 * s))
        if hq:
            mb.tube(Vector((0.185 * w * s, 0.125 * g * s, 0.875 * s)), rope_c + Vector((0.0, 0.0, 0.095 * s)), 0.010 * s, 0.008 * s, 3, "steel")
            for dr in (-0.014, 0.014):
                pts = [rope_c + Vector((dr, 0.056 * math.cos(a), 0.105 * math.sin(a))) * s for a in (2 * math.pi * k / 10 for k in range(11))]
                mb.path(pts, [0.012 * s] * 11, 4, "rope")
        else:
            mb.plate([
                rope_c + Vector((0.0, 0.0, 0.105)) * s,
                rope_c + Vector((0.0, 0.058, 0.0)) * s,
                rope_c + Vector((0.0, 0.0, -0.105)) * s,
                rope_c + Vector((0.0, -0.058, 0.0)) * s,
            ], 0.026 * s, "rope")
        # Iconic 3-pronged steel grappling hook hanging outboard on his LEFT hip (+X)!
        hk_top = Vector((0.258 * w * s, 0.018 * s, 0.865 * s))
        hk_bot = Vector((0.275 * w * s, 0.022 * s, 0.655 * s))
        if hq:
            mb.tube(Vector((0.228 * w * s, 0.015 * s, 0.885 * s)), hk_top, 0.009 * s, 0.009 * s, 3, "steel")
        mb.tube(hk_top, hk_bot, 0.012 * s, 0.010 * s, 4 if hq else 3, "steel")
        if hq:
            for ang in (0.0, 2.094, 4.188):
                dx, dy = 0.068 * math.cos(ang), 0.068 * math.sin(ang)
                elbow_p = hk_bot + Vector((dx * 0.55, dy * 0.55, -0.028)) * s
                tip_p = hk_bot + Vector((dx, dy, 0.032)) * s
                mb.path([hk_bot, elbow_p, tip_p], [0.010 * s, 0.009 * s, 0.003 * s], 3, "steel")
        else:
            mb.plate([
                hk_bot + Vector((-0.072, 0.0, 0.035)) * s,
                hk_bot + Vector((-0.035, 0.0, -0.028)) * s,
                hk_bot + Vector((0.0, 0.0, -0.010)) * s,
                hk_bot + Vector((0.035, 0.0, -0.028)) * s,
                hk_bot + Vector((0.072, 0.0, 0.035)) * s,
                hk_bot + Vector((0.0, 0.0, 0.010)) * s,
            ], 0.018 * s, "steel")

    # ---- climbing thigh harness loops + right-thigh brown leather holster/pouch.
    for side, sign in (("L", 1), ("R", -1)):
        hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
        rt = (0.10 - 0.025 * 0.36) * s * g * hero.leg_bulk
        with mb.bound_to(f"thigh.{side}"):
            mb.tube(hip.lerp(knee, 0.30), hip.lerp(knee, 0.42), rt * 1.18, rt * 1.16, sides=8 if hq else 4, color="leather_dark")
            # Front harness drop-strap from waist down to leg loop.
            if hq:
                mb.tube(hip + Vector((sign * 0.01, -rt * 1.08, 0.0)), hip.lerp(knee, 0.36) + Vector((0.0, -rt * 1.14, 0.0)), 0.014 * s, 0.014 * s, 3, "leather")
            if side == "R":
                # Sculpted brown leather thigh pouch/holster on outer RIGHT thigh (-X)!
                pouch_at = hip.lerp(knee, 0.36) + Vector((-rt * 1.18, 0.0, 0.0))
                mb.box(pouch_at, (0.044 * s, 0.072 * s, 0.118 * s), "leather")
                if hq:
                    mb.box(pouch_at + Vector((-0.006 * s, 0.0, 0.042 * s)), (0.048 * s, 0.076 * s, 0.036 * s), "leather_dark")

    # ---- tall cuffed brown leather boots over charcoal stealth trousers.
    for side in ("L", "R"):
        knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
        r0, r1 = 0.085 * s * g * hero.leg_bulk, 0.07 * s * g * hero.leg_bulk
        radius = lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t  # noqa: E731
        with mb.bound_to(f"shin.{side}"):
            mb.tube(knee.lerp(ankle, 0.18), knee.lerp(ankle, 0.42), radius(0.18) * 1.24, radius(0.42) * 1.16, sides=8 if hq else 4, color="leather")


def _pistol(mb, s, at, down, out, barrel="iron", grip="wood_dark", mount="brass", hq=True):
    """A flintlock pistol holstered against the body: barrel along down, grip kicked out sideways."""
    side = down.cross(out).normalized()
    mb.tube(at, at + down * 0.15 * s, 0.012 * s, 0.011 * s, sides=5 if hq else 3, color=barrel)
    mb.tube(at, at - down * 0.02 * s + side * 0.07 * s, 0.019 * s, 0.022 * s, sides=5 if hq else 3, color=grip)
    if hq:
        mb.sphere(at - down * 0.025 * s + side * 0.075 * s, 0.022 * s, 5, 3, mount, smooth=False)
        mb.tube(at + down * 0.13 * s, at + down * 0.155 * s, 0.015 * s, sides=5, color=mount)


def _scabbard(ctx, color, fitting):
    """An empty scabbard at the left hip: the sword is in his hand."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    top, bottom = Vector((0.235 * w * s, -0.04 * s, 0.9 * s)), Vector((0.31 * w * s, 0.17 * s, 0.34 * s))
    with mb.bound_to("hips"):
        mb.tube(top, bottom, 0.024 * s, 0.018 * s, sides=6 if hq else 3, color=color)
        mb.tube(top, top.lerp(bottom, 0.08), 0.028 * s, sides=6 if hq else 3, color=fitting)
        if hq:
            mb.tube(top.lerp(bottom, 0.9), bottom, 0.022 * s, 0.012 * s, sides=6, color=fitting)


def vane_captain(ctx):
    """Act 2, the rising captain: earned authority, battle-worn. A knee-length storm-navy captain's coat with
    dark oiled-leather lapels and upturned cuffs, structured shoulders and double rows of tarnished silver
    buttons, over a charcoal-and-silver brocade waistcoat and an open-collared cream shirt. A double-strapped
    tooled leather baldric carrying two brass-mounted flintlocks and a navigator's pocket watch on a chain.
    Fingerless duelling gloves, dark slate breeches into cuffed knee-high black sea-boots with brass buckles,
    and an empty tooled scabbard at the left hip."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    _vane_head(ctx, 2)
    long_coat(ctx, "navy", hero.top, tail_len=0.46)
    _v_neck(ctx, _COAT_FRONT, hero.skin, "canvas", depth=1.2)
    with mb.bound_to("chest"):
        # Oiled-leather lapels and structured shoulders.
        for sign in (1, -1):
            outline = [(0.07, 1.37), (0.17, 1.33), (0.15, 1.15), (0.1, 1.1)]
            mb.plate([(sign * x * w * s, _surface_y(ctx, _COAT_FRONT, x * w * s, z * s) - 0.012 * s, z * s) for x, z in outline], 0.008 * s, "leather_dark")
            mb.box((sign * 0.27 * w * s, 0.0, 1.325 * s), (0.13 * s, 0.15 * s, 0.035 * s), "navy", top_scale=0.8)
        # Double rows of tarnished silver buttons, and the waistcoat's own down the middle.
        for z in ((1.24, 1.16, 1.08) if hq else (1.2,)):
            for sign in (1, -1):
                x = sign * 0.2 * w * s
                mb.sphere((x, _surface_y(ctx, _COAT_FRONT, x, z * s) - 0.006 * s, z * s), 0.015 * s, 5 if hq else 4, 3, "silver", smooth=False)
        if hq:
            for z in (1.15, 1.08, 1.01):
                mb.sphere((0, _surface_y(ctx, _COAT_FRONT, 0, z * s) - 0.004 * s, z * s), 0.009 * s, 4, 3, "silver", smooth=False)

    # ---- upturned leather cuffs.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r1 = 0.05 * s * g * hero.arm_bulk
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.7), elbow.lerp(wrist, 0.97), r1 * 1.35, r1 * 1.6, sides=8 if hq else 4, color="leather_dark")

    # ---- the baldric, left shoulder to right hip: two flintlocks and the pocket watch.
    def on_front(u, dz=0.0):
        x = (0.2 - 0.46 * u) * w * s
        z = (1.32 - 0.38 * u + dz) * s
        return Vector((x, _surface_y(ctx, _COAT_FRONT, x, z) - 0.014 * s, z))

    with mb.bound_to("chest"):
        over = Vector((0.205 * w, 0.02, 1.37)) * s
        for dz in ((0.0, -0.05) if hq else (0.0,)):
            mb.path([over + Vector((0, 0, dz)) * s] + [on_front(k / 6, dz) for k in range(7)], [0.02 * s] * 8, 4 if hq else 3, "leather")
        if hq:
            mb.path([over, Vector((0.17 * w, 0.17 * g, 1.34)) * s, Vector((0.0, 0.2 * g, 1.18)) * s, Vector((-0.2 * w, 0.17 * g, 0.98)) * s], [0.02 * s] * 4, 4, "leather")
            for k in range(6):
                mb.sphere(on_front(0.1 + 0.15 * k, -0.025) + Vector((0, -0.008, 0)) * s, 0.008 * s, 4, 3, "brass", smooth=False)
        for u in ((0.3, 0.58) if hq else (0.45,)):
            at = on_front(u, -0.025) + Vector((0, -0.025, 0)) * s
            _pistol(mb, s, at, Vector((-0.3, -0.05, -1)).normalized(), Vector((0, -1, 0)), hq=hq)
        if hq:
            watch = on_front(0.86, -0.06) + Vector((0, -0.02, -0.06)) * s
            mb.path([on_front(0.8, -0.03), watch + Vector((0, 0, 0.035)) * s], [0.003 * s] * 2, 3, "gold_dark")
            with mb.xf(Matrix.Translation(watch) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.lathe([(0.034 * s, -0.01 * s), (0.034 * s, 0.01 * s)], 8, "brass", smooth=False)
            mb.box(tuple(watch + Vector((0, -0.011, 0)) * s), (0.045 * s, 0.003 * s, 0.045 * s), "parchment")

    _scabbard(ctx, "leather_dark", "brass")
    _boot_cuffs(ctx, "leather_dark", flare=1.2)
    if hq:
        for side, sign in (("L", 1), ("R", -1)):
            knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
            r = 0.085 * s * g * hero.leg_bulk * 1.2
            with mb.bound_to(f"shin.{side}"):
                at = knee.lerp(ankle, 0.13)
                mb.box(tuple(at + Vector((sign * r * 0.75, -r * 0.7, 0))), (0.03 * s, 0.03 * s, 0.026 * s), "brass")


def _vane_hat(ctx):
    """A grand, wide-brimmed black tricorn-cavalier hat, pinned up on the left with a silver-and-gold fleet crest
    and a sweeping storm-petrel plume, edged in heavy braided gold."""
    mb, q, s, hq = ctx.mb, ctx.q, ctx.s, ctx.hq
    z0 = 0.165
    n = 18 if hq else 8
    with mb.bound_to("head"):
        rings = []
        for dz in (0.0, 0.02):
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                r = 0.36 * (1.0 + 0.2 * math.cos(3 * (a + math.pi / 2)))
                up = 0.11 * max(0.0, math.cos(a)) ** 2
                ring.append(_at(ctx, r * math.cos(a), 0.02 + r * math.sin(a), z0 + dz + up))
            rings.append(ring)
        mb.loft(rings, "cloth_black", smooth=False)
        edge = [a.lerp(b, 0.5) for a, b in zip(*rings)]
        mb.path(edge + edge[:1], [0.012 * s] * (n + 1), 4 if hq else 3, "gold")
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.02, z0))):
            mb.lathe([(0.218 * s, 0.0), (0.205 * s, 0.1 * s), (0.15 * s, 0.165 * s), (0.04 * s, 0.18 * s)], q["head_s"], "cloth_black", smooth=hq)
        crest = _at(ctx, 0.215, -0.04, z0 + 0.07)
        mb.sphere(crest, (0.01 * s, 0.04 * s, 0.04 * s), 6 if hq else 4, 3, "silver", smooth=False)
        mb.sphere(crest + Vector((0.008, 0, 0)) * s, (0.008 * s, 0.022 * s, 0.022 * s), 5 if hq else 4, 3, "gold", smooth=False)
        plume = [crest, crest + Vector((0.04, 0.09, 0.12)) * s, crest + Vector((-0.04, 0.27, 0.16)) * s, crest + Vector((-0.17, 0.44, 0.06)) * s]
        mb.path(plume, [0.02 * s, 0.045 * s, 0.035 * s, 0.004 * s], 5 if hq else 3, "storm_dark")
        if hq:
            mb.path([p + Vector((0.0, -0.006, 0.022)) * s for p in plume[1:]], [0.025 * s, 0.02 * s, 0.003 * s], 3, "gem_blue")


def vane_king(ctx):
    """Act 4, Admiral of the Free Fleet: rebel naval regalia over the same rule-breaking deckhand.
    The red bandana still sits under a grand navy-and-gold Admiral's bicorne hat with a fleet crest and
    sweeping white-and-crimson plume. A calf-length admiral-navy dress greatcoat lined in crimson silk,
    a high gold-trimmed stand collar, heavy gold bullion epaulettes, gold aiguillette cord, medal ribbons,
    triple gold rank stripes on the cuffs, white dress gloves, a wide crimson command sash with gold buckle,
    an empty navy-and-gold scabbard, and cuffed sea-boots with gold buckles."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    _vane_head(ctx, 3)

    # ---- Admiral's navy-and-gold bicorne hat, worn wide side-to-side over the red bandana.
    z_hat = 0.165
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.0, z_hat), (0.205 * s, 0.215 * s, 0.105 * s), q["head_s"], 3 if hq else 2, "navy", smooth=False)
        for sign in (1, -1):
            outline = [
                _at(ctx, -0.18, sign * 0.02, z_hat),
                _at(ctx, -0.47, sign * 0.03, z_hat + 0.05),
                _at(ctx, -0.37, sign * 0.045, z_hat + 0.20),
                _at(ctx, 0.0, sign * 0.055, z_hat + 0.32),
                _at(ctx, 0.37, sign * 0.045, z_hat + 0.20),
                _at(ctx, 0.47, sign * 0.03, z_hat + 0.05),
                _at(ctx, 0.18, sign * 0.02, z_hat),
            ]
            mb.plate(outline, 0.022 * s, "navy")
        if hq:
            # Gold braid along the front crest and silver-and-gold anchor emblem.
            braid = [
                _at(ctx, -0.45, -0.045, z_hat + 0.055),
                _at(ctx, -0.36, -0.058, z_hat + 0.20),
                _at(ctx, 0.0, -0.068, z_hat + 0.32),
                _at(ctx, 0.36, -0.058, z_hat + 0.20),
                _at(ctx, 0.45, -0.045, z_hat + 0.055),
            ]
            mb.path(braid, [0.011 * s] * 5, 4, "gold")
        crest = _at(ctx, 0.0, -0.078, z_hat + 0.21)
        mb.sphere(crest, (0.04 * s, 0.014 * s, 0.044 * s), 6 if hq else 4, 3, "silver", smooth=False)
        mb.sphere(crest + Vector((0, -0.008, 0)) * s, (0.024 * s, 0.01 * s, 0.026 * s), 5 if hq else 4, 3, "gold", smooth=False)
        # Sweeping white-and-crimson admiral feather plume.
        plume = [_at(ctx, 0.0, -0.075, z_hat + 0.27), _at(ctx, 0.06, -0.05, z_hat + 0.46), _at(ctx, -0.06, 0.04, z_hat + 0.56), _at(ctx, -0.22, 0.14, z_hat + 0.45)]
        mb.path(plume, [0.024 * s, 0.048 * s, 0.038 * s, 0.006 * s], 5 if hq else 3, "enamel")
        if hq:
            mb.path([p + Vector((0.0, -0.01, 0.018)) * s for p in plume[1:]], [0.024 * s, 0.02 * s, 0.004 * s], 4, "gem_red")

    # ---- Admiral-navy dress greatcoat, white waistcoat, crimson command cape.
    long_coat(ctx, "navy", hero.top, tail_len=0.28)
    cape(ctx, "navy", length=0.92, lining="gem_red")
    _v_neck(ctx, _COAT_FRONT, hero.skin, "enamel", depth=1.2)
    epaulettes(ctx, "gold")
    medals(ctx)
    with mb.bound_to("chest"):
        # Crimson turned-back lapels edged in gold.
        for sign in (1, -1):
            outline = [(0.07, 1.37), (0.17, 1.33), (0.15, 1.1), (0.1, 1.04)]
            pts = [(sign * x * w * s, _surface_y(ctx, _COAT_FRONT, x * w * s, z * s) - 0.012 * s, z * s) for x, z in outline]
            mb.plate(pts, 0.008 * s, "gem_red")
            if hq:
                mb.path([Vector(p) + Vector((0, -0.006, 0)) * s for p in pts[1:3]], [0.006 * s] * 2, 3, "gold")
        # High flared navy stand collar trimmed in gold.
        mb.plate([(-0.16 * s, 0.06 * s, 1.36 * s), (0.16 * s, 0.06 * s, 1.36 * s), (0.22 * s, 0.1 * s, 1.54 * s), (-0.22 * s, 0.1 * s, 1.54 * s)], 0.025 * s, "navy")
        if hq:
            mb.tube((-0.22 * s, 0.085 * s, 1.54 * s), (0.22 * s, 0.085 * s, 1.54 * s), 0.008 * s, sides=4, color="gold")
        # Double row of polished gold naval buttons and braided gold aiguillette from right shoulder.
        if hq:
            for x in (-0.065, 0.065):
                for z in (1.22, 1.14, 1.06):
                    mb.sphere((x * s, _surface_y(ctx, _COAT_FRONT, x * s, z * s) - 0.006 * s, z * s), 0.011 * s, 4, 3, "gold", smooth=False)
            mb.path([
                Vector((-0.22 * w * s, -0.08 * g * s, 1.33 * s)),
                Vector((-0.14 * w * s, -0.18 * g * s, 1.20 * s)),
                Vector((-0.05 * w * s, -0.195 * g * s, 1.13 * s)),
                Vector((-0.10 * w * s, -0.185 * g * s, 1.28 * s)),
            ], [0.008 * s] * 4, 4, "gold")

    # ---- Wide admiral cuffs with triple gold rank-stripes.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r1 = 0.05 * s * g * hero.arm_bulk
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.64), elbow.lerp(wrist, 0.96), r1 * 1.42, r1 * 1.72, sides=8 if hq else 4, color="navy")
            if hq:
                for t in (0.72, 0.82, 0.92):
                    r_ring = r1 * (1.42 + (1.72 - 1.42) * ((t - 0.64) / 0.32)) + 0.004 * s
                    mb.tube(elbow.lerp(wrist, t - 0.015), elbow.lerp(wrist, t + 0.015), r_ring, sides=8, color="gold")

    # ---- Crimson command sash with gold buckle and empty navy-and-gold naval scabbard.
    sash(ctx, "gem_red", tail=True)
    with mb.bound_to("hips"):
        sash_r = 0.215 * w * s * g ** 0.3
        mb.box((0, -sash_r - 0.006 * s, 0.885 * s), (0.08 * s, 0.016 * s, 0.07 * s), "gold")
    _scabbard(ctx, "navy", "gold")

    # ---- Tall cuffed sea-boots with gold top trim and buckles.
    _boot_cuffs(ctx, "leather_dark", flare=1.28)
    if hq:
        for side, sign in (("L", 1), ("R", -1)):
            knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
            r = 0.085 * s * g * hero.leg_bulk * 1.24
            with mb.bound_to(f"shin.{side}"):
                mb.tube(knee.lerp(ankle, 0.02), knee.lerp(ankle, 0.08), r, sides=8, color="gold")
                at = knee.lerp(ankle, 0.14)
                mb.box(tuple(at + Vector((sign * r * 0.72, -r * 0.68, 0))), (0.03 * s, 0.03 * s, 0.026 * s), "gold")



def _slung(on, low, stations, lift=0.0):
    """Strap stations for _rook_strip on a chest shell ("c") and a waist shell ("s"): (shell, azimuth, height) and,
    if one has to tuck under a belt, its own extra lift."""
    return [("chest", on(az, z, lift + sum(own))) if b == "c" else ("spine", low(az, z, lift + sum(own))) for b, az, z, *own in stations]


def _shell_panel(ctx, bone, face, outline, thick, top, edge, lift=0.0):
    """A lapel or patch: a closed panel lying on a _rook_shell surface, from (azimuth, height) corners."""
    import character_styles as cs
    cs._rook_solid(ctx.mb, [(bone, [face(az, z, lift + h)[0] for az, z in outline]) for h in (-0.004, thick)], lambda _i, j: edge if j else top)


def _hair_fall(ctx, turns, rows, wall, color, hem=(0.0,), low=None):
    """Hair hanging round the back of the head as one closed sheet. rows are head-relative (side radius, back radius,
    shift back, z); hem drops each column's end in turn. Points below low follow the chest, so a nod never pushes long
    hair through the back."""
    import character_styles as cs
    mb, s = ctx.mb, ctx.s
    first, rings = len(mb.verts), []
    for k, az in enumerate(turns):
        a = math.radians(az)

        def column(cut):
            return [_at(ctx, (rx - cut) * math.sin(a), dy - (ry - cut) * math.cos(a), z + (hem[k % len(hem)] if i == len(rows) - 1 else 0.0)) for i, (rx, ry, dy, z) in enumerate(rows)]
        rings.append(column(0.0) + column(wall)[::-1])
    with mb.bound_to("head"):
        mb.loft(rings, color)
    if low is not None:
        cs._rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z + low * s else None)


def _plate_pauldron(ctx, side, at, turn, size, bones, color, rim, lames, rivets=(), spikes=(), rivet="iron"):
    """A layered shoulder plate: a dome tipped outwards by turn degrees, with lames under it. bones are the dome's and
    the lames'. lames are (top radius, low radius, top z, low z, half angle). rivets and spikes sit on the dome at (degrees
    from its top, degrees round from straight out, negative to the front); spikes add (length, base radius)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sign = 1 if side == "L" else -1
    frame = Matrix.Translation(Vector((sign * at[0], at[1], at[2])) * s) @ Matrix.Rotation(math.radians(sign * turn), 4, "Y") @ Matrix.Scale(size, 4)
    r, h = 0.198, 0.158

    def spot(theta, phi):
        t, p = math.radians(theta), math.radians(phi)
        at = Vector((sign * r * math.sin(t) * math.cos(p), 1.1 * r * math.sin(t) * math.sin(p), h * math.cos(t)))
        return at, Vector((at.x / r ** 2, at.y / (1.1 * r) ** 2, at.z / h ** 2)).normalized()
    with mb.bound_to(bones[0]), mb.xf(frame @ Matrix.Scale(s, 4)):
        dome = [(0.035, 0.156), (0.108, 0.133), (0.168, 0.083), (0.196, 0.014), (0.206, 0.008), (0.206, -0.022)] if hq else [(0.07, 0.15), (0.172, 0.085), (0.208, -0.022)]
        with mb.xf(Matrix.Diagonal((1.0, 1.1, 1.0, 1.0))):
            mb.lathe(dome, 9 if hq else 6, lambda i, j: rim if hq and i == 4 else color(i, j) if callable(color) else color, smooth=False)
        for theta, phi in rivets if hq else ():
            p, _n = spot(theta, phi)
            mb.sphere(p, 0.0135, 4, 2, rivet, smooth=False)
        for theta, phi, long, base in spikes:
            p, n = spot(theta, phi)
            mb.tube(p - n * 0.014, p + n * long, base * (1.08 if hq else 1.2), 0.003, sides=6 if hq else 4, color="iron_light")
    with mb.bound_to(bones[1]), mb.xf(frame):
        for a, b, top, low, half in lames:
            rows = [(a, a * 1.1, top, 90 - half, 90 + half), (b, b * 1.1, low, 90 - half, 90 + half), (b + 0.006, b * 1.1 + 0.006, low - 0.018, 90 - half, 90 + half)]
            _cr_wrap(ctx, rows if hq else rows[::2], 6 if hq else 3, 0.016, lambda i, j: rim if hq and i == 1 else color(i + 3, j) if callable(color) else color, "leather_dark", sign=sign, fit=False)
            for t in (-0.8, 0.0) if hq else ():  # The middle one on a flat, not a corner.
                az, d = math.radians(90 + half * t), b * 0.93
                mb.sphere(Vector((sign * d * math.sin(az), -d * 1.1 * math.cos(az), low + 0.016)) * s, 0.0135 * s, 4, 2, rivet, smooth=False)


def _plait(ctx, run, n, wide, tones, ring, tuft):
    """A braid down head-relative run points: overlapping chevrons of hair, a silver ring and a loose end tuft long."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    pts = [_at(ctx, *p) for p in _cr_curve(run, n + 1)]
    if hq and wide > 0.04:
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            w = wide * (1.0 - 0.3 * k / n) * s
            for side in (1, -1):
                lead = Vector((0, -0.004 * (side if k % 2 else -side), 0)) * s
                mb.tube(a + Vector((side * w * 0.62, 0, 0.012 * s)) + lead, b + Vector((-side * w * 0.12, 0, -0.012 * s)) + lead, w * 0.62, w * 0.46, sides=4, color=tones[(k + (side > 0)) % 2])
    else:
        mb.path(pts, [wide * (0.95 if k % 2 else 0.7) * s for k in range(n + 1)], 4, lambda i, _j: tones[i % 2])
    end = pts[-1]
    way = (pts[-1] - pts[-2]).normalized() * s
    mb.tube(end - way * ring * 0.3, end + way * ring * 0.7, wide * 0.78 * s, wide * 0.74 * s, sides=6 if hq else 4, color="silver")
    tip = end + way * (ring * 0.7 + tuft)
    mid = end + way * (ring * 0.7 + tuft * 0.4)
    if hq:
        mb.path([end + way * ring * 0.6, mid, tip], [wide * 0.5 * s, wide * 0.72 * s, 0.003 * s], 4, tones[0])
    else:
        mb.tube(end + way * ring * 0.6, tip, wide * 0.68 * s, 0.004 * s, sides=4, color=tones[0])


def _gorse_hat(ctx):
    """Gorse's battered tricorn: brim folded up into a tall notched front wall and two back walls between low, long
    corners at the sides, so nothing hangs over his eyes. Rust-stained, askew, over a head cloth, with a long barred
    feather swept back on his right."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hat, dark, worn = "rock_dark", "leather_dark", "cloth_brown"
    corners = ((80, 0.36, 0.17), (185, 0.33, 0.18), (290, 0.385, 0.165))
    walls = ((5, 0.36), (132, 0.29), (238, 0.3))
    nicks = {20: 0.1, 40: -0.05, 340: -0.02, 0: 0.012, 320: -0.012, 140: 0.03, 220: 0.028, 260: 0.02} if hq else {20: 0.09, 50: -0.05}
    n = 18 if hq else 12

    def gap(a, b):
        return abs((a - b + 180) % 360 - 180)

    def wall(az):
        near = min(corners, key=lambda c: gap(az, c[0]))
        c = max(0.0, math.cos(math.radians(min(90.0, gap(az, near[0]) * 90 / 56)))) ** 1.5
        top = min(walls, key=lambda w: gap(az, w[0]))[1]
        return c, 0.262 + (near[1] - 0.262) * c, top + (near[2] - top) * c - nicks.get(az, 0.0)

    def at(az, r, z):
        a = math.radians(az)
        return Vector((r * math.sin(a), 0.012 - r * math.cos(a), z))

    def face(az, t, lift=0.0):
        c, reach, high = wall(az)
        fold, low = 0.232 + 0.065 * c, 0.126 + 0.008 * c
        return at(az, fold + (reach - fold) * t + lift, low + (high - low) * t)
    rings = [[] for _ in range(6)]
    for k in range(n):
        az = (20 + 360 // n * k) % 360
        c, reach, high = wall(az)
        rings[0].append(at(az, 0.19, 0.116))
        rings[1].append(at(az, 0.232 + 0.065 * c, 0.118))
        rings[2].append(face(az, 0.86, 0.004))
        rings[3].append(at(az, reach + 0.008, high))
        rings[4].append(face(az, 0.86, -0.02))
        rings[5].append(at(az, 0.185, 0.15))
    tilt = Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, 0.12)) @ Matrix.Rotation(math.radians(6), 4, "Y") @ Matrix.Rotation(math.radians(-7), 4, "X") @ Matrix.Translation((0, 0, -0.12))
    with mb.bound_to("head"):
        # The head cloth, showing all round under the brim.
        cloth = [(0.19, 0.088), (0.203, 0.096), (0.2, 0.15)] if hq else [(0.208, 0.092), (0.208, 0.15)]
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4) @ Matrix.Rotation(math.radians(-4), 4, "X")):
            mb.lathe(cloth, 10 if hq else 6, "leather", smooth=False)
        with mb.xf(tilt):
            mb.loft(rings if hq else rings[:4] + rings[5:], lambda i, _j: worn if hq and i in (2, 3) else dark if i >= (4 if hq else 3) else hat)
            mb.lathe([(0.208, 0.125), (0.19, 0.235), (0.12, 0.29), (0.05, 0.3)] if hq else [(0.205, 0.125), (0.14, 0.285)], 10 if hq else 6, dark, smooth=False)
            stains = (((322, 0.3), (342, 0.24), (350, 0.5), (336, 0.66), (324, 0.52)), ((42, 0.2), (58, 0.26), (56, 0.52), (45, 0.5)), ((276, 0.3), (288, 0.22), (294, 0.56), (280, 0.6)))
            for spots in stains if hq else ((((330, 0.25), (350, 0.25), (350, 0.62), (330, 0.62)),)):
                mb.loft([[face(az, t, lift) for az, t in spots] for lift in (-0.01, 0.009 if hq else 0.014)], "rust_dark" if spots[0][0] != 42 else "rust")
        # The feather. Its broad side faces forward, so the bars show from the front and the back.
        far = _at(ctx, -0.35, 3.0, 0.2)
        run = [(-0.12, -0.13, 0.2, 0.012), (-0.19, -0.1, 0.32, 0.034), (-0.275, -0.03, 0.415, 0.056), (-0.375, 0.05, 0.475, 0.06), (-0.475, 0.13, 0.5, 0.044), (-0.56, 0.2, 0.495, 0.004)]
        bars = ("hair_brown", "canvas", "hair_brown", "parchment", "hair_brown", "canvas", "hair_brown", "parchment", "hair_brown", "leather_dark") if hq else ("canvas", "hair_brown", "canvas", "leather_dark")
        n = len(bars) + 1
        pts = _cr_curve(run, n)
        _cr_band(ctx, [_at(ctx, *p[:3]) for p in pts], [max(0.004, p[3] * (1.0 if hq else 1.25) * (1.0 if k % 2 else 0.82 if hq else 1.0)) for k, p in enumerate(pts)], 0.016, lambda i, _j: bars[i], far)


def scrap_captain(ctx):
    """Captain Gorse, the bellowing Scrap-brig rival, from his portrait: ruddy and red-nosed under a battered tricorn, with
    a ginger moustache running into huge mutton chops and a gap-toothed grin with one gold tooth; a patched brown coat
    with a ragged cream collar over cream sleeves; two studded bandoliers across a barrel of a belly; a riveted scrap plate
    on his left shoulder and a stitched patch on his right; a dull sash, a brass speaking-trumpet and cuffed boots."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair, skin, coat, vest = ctx.hero.hair, ctx.hero.skin, "cloth_brown", ctx.hero.top
    up = 0.0 if hq else 0.012
    mb.plain = {"wood_red"}

    # ---- the waistcoat over his belly, and the coat round it.
    rows = [(0.35, 0.315, 0.265, *[1.045] * 3), (0.375, 0.295, 0.262, *[1.15] * 3), (0.39, 0.262, 0.245, *[1.265] * 3), (0.27, 0.19, 0.19, *[1.35] * 3), (0.13, 0.11, 0.11, *[1.395] * 3)]
    if not hq:
        del rows[1]
    on = cs._rook_shell(ctx, "chest", rows, lambda i, az: "rock" if i >= len(rows) - 3 and az < 60 else vest if az < 40 else coat)
    waist = [(0.315, 0.32, 0.25, *[0.85] * 3), (0.345, 0.362, 0.262, *[0.96] * 3), (0.355, 0.325, 0.266, *[1.09] * 3)]
    low = cs._rook_shell(ctx, "spine", waist if hq else [waist[0], (0.355, 0.35, 0.266, *[1.06] * 3)], lambda _i, az: vest if az < 40 else coat, "chest")
    _crew_skirt(ctx, ((0.335, 0.33, 0.265, 0.9, False), (0.385, 0.345, 0.31, 0.72, True), (0.425, 0.365, 0.355, 0.5, True)), 42, 11 if hq else 6, lambda _i, j: "leather" if hq and j in (2, 7) else coat, "leather_dark", 0.022)
    for sign in (1, -1):  # The coat's thick front edges, folded back.
        edge = [("c", 45, 1.31), ("c", 45, 1.16), ("s", 45, 1.02), ("s", 45, 0.87)] if hq else [("c", 40, 1.31), ("c", 41, 1.06), ("s", 43, 0.86)]
        cs._rook_strip(ctx, _slung(on, low, [(b, sign * az, z) for b, az, z in edge], up if up else 0.01), 0.036, 0.02, "canvas_dark", "leather_dark" if hq else coat, 0.01)
    if hq:
        for z in (0.97,):  # Brass buttons, straining.
            face, bone = (low, "spine") if z < 1.05 else (on, "chest")
            with mb.bound_to(bone):
                mb.sphere(face(0, z, 0.004)[0], 0.018 * s, 5, 2, "brass", smooth=False)
    patches = [("chest", on, ((58, 1.19), (80, 1.2), (82, 1.09), (60, 1.075)), "rock_dark"), ("spine", low, ((-56, 1.0), (-76, 1.005), (-78, 0.93), (-58, 0.915)), "leather"), ("spine", low, ((-140, 1.01), (-166, 1.02), (-164, 0.92), (-142, 0.91)), "canvas_dark")]
    for bone, face, outline, color in patches if hq else ():
        _shell_panel(ctx, bone, face, outline, 0.02, color, "rope")

    # ---- the neck scarf and the big ragged collar.
    scarf = [(0.225, 0.316, 0.21, 1.165, 1.33, 1.34), (0.24, 0.304, 0.22, 1.24, 1.365, 1.37), (0.22, 0.252, 0.2, 1.31, 1.395, 1.4), (0.13, 0.14, 0.13, 1.345, 1.4, 1.41)]
    cs._rook_shell(ctx, "chest", scarf if hq else [scarf[0], scarf[2]], lambda i, _az: "rock" if not hq or i != 1 else "rock_dark")
    collar = [(0, 0.19, 1.36, 0, 0.29, 1.47), (0.12, 0.165, 1.365, 0.18, 0.255, 1.5), (0.19, 0.06, 1.365, 0.3, 0.085, 1.465), (0.2, -0.07, 1.355, 0.345, -0.1, 1.5), (0.18, -0.165, 1.33, 0.315, -0.255, 1.425), (0.155, -0.22, 1.29, 0.295, -0.315, 1.375), (0.11, -0.275, 1.2, 0.19, -0.325, 1.215)]
    cs._ivo_tall_collar(ctx, "parchment", "canvas_dark", "canvas_dark", False, half=collar)

    # ---- the crossed bandoliers.
    belts = [[("c", 62, 1.325), ("c", 40, 1.26), ("c", 18, 1.17), ("s", -2, 1.08), ("s", -22, 1.0), ("s", -45, 0.935), ("s", -67, 0.905), ("s", -112, 0.915), ("s", -154, 1.0), ("c", -177, 1.09), ("c", 150, 1.24), ("c", 112, 1.325)]]
    if not hq:  # Bends only on the coarse body's corners, so it lies flat between them.
        belts = [[("c", 67.5, 1.31), ("c", 22.5, 1.175), ("s", -22.5, 1.0), ("s", -67.5, 0.915, -0.024)], [("s", -112.5, 0.93, -0.024), ("s", -157.5, 1.02), ("c", 180, 1.12), ("c", 157.5, 1.22), ("c", 112.5, 1.32)]]
    for sign, lift, belt in [(sign, lift, belt) for sign, lift in ((1, 0.006), (-1, 0.022)) for belt in belts]:
        cs._rook_strip(ctx, _slung(on, low, [(b, sign * az, *rest) for b, az, *rest in belt], up + lift + (0.0 if hq else 0.008)), 0.042 if hq else 0.048, 0.014, "wood_red", "leather_dark" if hq else "wood_red", 0.007)
        for b, az, z in ([("c", 46, 1.278), ("c", 28, 1.213), ("s", -28, 0.98), ("s", -52, 0.924)] if hq else [("s", -34, 0.975)]) if belt is belts[0] else ():
            face, bone = (on, "chest") if b == "c" else (low, "spine")
            at = face(sign * az, z, up + lift + 0.016)[0]
            with mb.bound_to(bone):
                if hq:
                    mb.sphere(at, 0.0185 * s, 5, 2, "brass", smooth=False)
                else:
                    mb.box(tuple(at), (0.04 * s, 0.03 * s, 0.04 * s), "brass")

    # ---- shoulders: a riveted scrap plate on his left, a stitched patch on the coat's right.
    _plate_pauldron(ctx, "L", (0.325, 0.0, 1.295), 28, 0.95, ("upper_arm.L", "upper_arm.L"), lambda i, j: "rust" if (i, j) in ((1, 2), (2, 8), (3, 4), (4, 1)) and hq else "rust_dark" if not hq and i == 3 and j == 1 else "iron_light", "steel", [(0.196, 0.214, -0.01, -0.085, 95)], [(66, -140), (66, -60), (40, -100)], rivet="iron")
    joint = Vector(ctx.joints["upper_arm.R"][0])
    with mb.bound_to("upper_arm.R"):
        if hq:
            mb.sphere(joint + Vector((-0.004, 0, 0.004)) * s, (0.132 * s, 0.13 * s, 0.13 * s), 8, 4, coat, smooth=False)
        else:
            mb.box(tuple(joint + Vector((-0.05, -0.075, 0.055)) * s), (0.1 * s, 0.08 * s, 0.09 * s), "leather")
    _crew_cuff(ctx, "upper_arm.R", [(0.118, 0.0), (0.126, 0.03), (0.13, 0.11), (0.112, 0.118)], coat, (-0.045, 0.12, 0.128, 0.132))
    if hq:
        with mb.bound_to("upper_arm.R"), mb.xf(_scrap_facing(ctx, joint, (-0.52, -0.62, 0.58))):
            patch = [(-0.055, -0.06), (0.06, -0.055), (0.056, 0.058), (-0.05, 0.062)]
            mb.loft([[(x, y, z) for x, y in patch] for z in (0.09, 0.137)], "leather")
            for x, y, tall in ((-0.04, 0.0, 0), (0.044, 0.0, 0), (0.0, 0.046, 1), (0.0, -0.043, 1)):
                mb.box((x, y, 0.138), (0.009, 0.03, 0.01) if tall else (0.03, 0.009, 0.01), "parchment")
    for side in ("L", "R"):  # Big turned-back cuffs.
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.085, 0.125), (0.1, 0.13), (0.118, 0.205), (0.09, 0.215)], "leather", (0.12, 0.215, 0.096, 0.112))

    # ---- the sash, the belt and the dented brass speaking-trumpet.
    _crew_belt(ctx, 0.35, 0.352, 0.28, 0.775, 0.85, "rope")
    _crew_belt(ctx, 0.356, 0.372, 0.284, 0.845, 0.9, "leather_dark")
    with mb.bound_to("hips"):
        if hq:
            _cr_buckle(ctx, Vector((0, -0.374, 0.872)) * s, 0, 0.1, 0.082, "brass", "leather_dark")
            mb.sphere(Vector((-0.17, -0.31, 0.81)) * s, (0.045 * s, 0.04 * s, 0.045 * s), 6, 3, "rope", smooth=False)
        else:
            mb.box((0, -0.385 * s, 0.872 * s), (0.09 * s, 0.03 * s, 0.07 * s), "brass")
        horn = Vector((0.262, -0.278, 0.865)) * s
        with mb.xf(Matrix.Translation(horn) @ Matrix.Rotation(math.pi * 0.95, 4, "X") @ Matrix.Rotation(0.14, 4, "Y") @ Matrix.Scale(s, 4)):
            mb.lathe([(0.012, -0.03), (0.016, 0.09), (0.032, 0.17), (0.075, 0.23), (0.05, 0.215)] if hq else [(0.018, -0.02), (0.075, 0.22)], 7 if hq else 4, "brass", smooth=False)
    for run in (((-0.175, -0.33, 0.8), (-0.2, -0.35, 0.68), (-0.195, -0.355, 0.54)), ((-0.18, -0.32, 0.8), (-0.265, -0.33, 0.7), (-0.285, -0.325, 0.6)))[: 2 if hq else 1]:
        cs._rook_strip(ctx, [("hips" if z > 0.7 else "thigh.R", (Vector((x, y, z)) * s, Vector((-0.35, -1, 0)).normalized())) for x, y, z in run], 0.04, 0.014, "rope", "canvas_dark" if hq else "rope", 0.008, True)
    _boot_cuffs(ctx, "leather", flare=1.4)

    # ---- the head.
    _crew_brows(ctx, (0.078, 0.106, 0.092), (0.08, 0.11, 0.098), 0.0195, hair, "amber")
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.045, 0.01 if hq else -0.03), (0.208 * s, 0.2 * s, 0.17 * s), 8 if hq else 6, 4 if hq else 3, hair, smooth=False)
        for sign in (1, -1) if hq else ():
            mb.sphere(_at(ctx, sign * 0.21, 0.0, 0.0), (0.024 * s, 0.038 * s, 0.054 * s), 5, 2, skin, smooth=False)
        # Flushed cheeks, and the big, much-broken nose.
        red = "skin_mid"
        for sign in (1, -1) if hq else ():
            mb.sphere(_on_skull(ctx, sign * 0.105, -0.022, -0.004), (0.04 * s, 0.013 * s, 0.025 * s), 8, 3, red)
        mb.sphere(_at(ctx, 0.005, -0.226, -0.036), (0.05 * s, 0.049 * s, 0.045 * s), 7 if hq else 5, 4 if hq else 3, red, smooth=hq)
        if hq:
            mb.tube(_at(ctx, 0, -0.185, 0.05), _at(ctx, 0.004, -0.222, -0.02), 0.02 * s, 0.034 * s, sides=6, color=skin, smooth=True)
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.036 + 0.004, -0.208, -0.046), (0.025 * s, 0.029 * s, 0.025 * s), 5, 2, red)
        # The grin: a wide dark mouth, gappy teeth and one gold one.
        if hq:
            _armada_mouth(ctx, ((-0.108, -0.08, -0.1), (-0.07, -0.09, -0.156), (0.0, -0.09, -0.18), (0.07, -0.09, -0.156), (0.108, -0.08, -0.1)), "eye_dark", 0.013)
            for x0, x1, tall, color in ((-0.084, -0.053, 0.022, "enamel"), (-0.049, -0.019, 0.028, "gold"), (-0.015, 0.015, 0.03, "enamel"), (0.036, 0.062, 0.027, "enamel"), (0.066, 0.09, 0.02, "enamel")):
                _armada_mouth(ctx, ((x0, -0.1, -0.106 - tall), (x1, -0.1, -0.106 - tall)), color, 0.021)
            for x0, x1 in ((-0.044, -0.016), (0.012, 0.042)):
                _armada_mouth(ctx, ((x0, -0.146, -0.164), (x1, -0.146, -0.164)), "enamel", 0.02)
        else:
            mb.box(tuple(_at(ctx, 0, -0.156, -0.134)), (0.16 * s, 0.05 * s, 0.074 * s), "eye_dark")
            for x, wide, color in ((-0.044, 0.034, "gold"), (-0.005, 0.034, "enamel"), (0.049, 0.036, "enamel")):
                mb.box(tuple(_at(ctx, x, -0.166, -0.117)), (wide * s, 0.05 * s, 0.03 * s), color)
        # Mutton chops: a mass from each temple to the corner of the jaw, bristling outwards, with a bare chin between.
        half = [(38, -0.085, 0.192, -0.13, 0.162, -0.19), (52, -0.07, 0.216, -0.125, 0.205, -0.215), (68, -0.03, 0.234, -0.1, 0.242, -0.21), (82, 0.09, 0.232, -0.05, 0.236, -0.15), (98, 0.07, 0.215, -0.03, 0.205, -0.11)]
        if not hq:
            half = [(38, -0.07, 0.205, -0.13, 0.17, -0.2), (62, -0.03, 0.24, -0.11, 0.24, -0.23), (90, 0.08, 0.232, -0.03, 0.215, -0.13)]

        def out(az, r, z):
            a = math.radians(az)
            return _at(ctx, r * math.sin(a), -r * math.cos(a), z)
        for sign in (1, -1):
            mb.loft([[_cr_skull(ctx, sign * az, top, 0.006), out(sign * az, r1, z1), out(sign * az, r2, z2), out(sign * az, 0.13, (top + z2) / 2)] for az, top, r1, z1, r2, z2 in half], hair)
            locks = [
                ([(0.185, -0.055, 0.06, 0.022), (0.226, -0.06, -0.02, 0.036), (0.242, -0.075, -0.1, 0.036), (0.28, -0.07, -0.165, 0.004)], hair),
                ([(0.172, -0.1, 0.01, 0.018), (0.212, -0.118, -0.06, 0.034), (0.222, -0.13, -0.14, 0.034), (0.252, -0.125, -0.215, 0.004)], hair),
                ([(0.15, -0.135, -0.05, 0.018), (0.185, -0.165, -0.11, 0.034), (0.182, -0.17, -0.18, 0.032), (0.198, -0.17, -0.255, 0.004)], hair),
                ([(0.2, -0.01, 0.03, 0.022), (0.236, -0.015, -0.05, 0.034), (0.246, -0.02, -0.12, 0.028), (0.288, -0.01, -0.16, 0.004)], "wood_red"),
            ]
            for run, color in locks if hq else (locks[0], locks[2]):
                _cr_strand(ctx, [(sign * x, y, z, w if hq or w < 0.005 else w * 1.25) for x, y, z, w in run], 4 if hq else 3, 0.028, color)
            # The moustache, sweeping out to join them.
            run = [(0.004, -0.232, -0.07, 0.012), (0.05, -0.236, -0.07, 0.024), (0.105, -0.206, -0.066, 0.028), (0.158, -0.166, -0.05, 0.024), (0.21, -0.13, -0.012, 0.004)]
            _cr_strand(ctx, [(sign * x, y, z, w if hq or w < 0.005 else w * 1.1) for x, y, z, w in run], 6 if hq else 3, 0.026, hair)
        if hq:
            for x, dz in ((-0.08, 0.0), (0.075, -0.02)):  # Shaggy at the nape.
                _cr_strand(ctx, [(x, 0.2, -0.02, 0.03), (x * 1.1, 0.235, -0.1, 0.04), (x * 1.25, 0.265, -0.19 + dz, 0.004)], 3, 0.03, hair)
    _gorse_hat(ctx)


def krag_anchorlord(ctx):
    """Krag, from his portrait: flaming hair swept back and long behind, a black patch over his right eye on a slanting
    strap, a huge beard to mid-chest with a thick plait down the middle and a thin one each side, ringed in silver; layered
    iron pauldrons with steel spikes; a dark vest under crossed straps held by an iron ring; a wide belt, a short dark
    leather apron and one chain."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair, skin, deep, bright = ctx.hero.hair, ctx.hero.skin, "wood_red", ctx.hero.hair
    up = 0.0 if hq else 0.012
    mb.plain = {"wood_red"}

    # ---- the vest: dark brown in front, dark leather round the sides.
    rows = [(0.36, 0.282, 0.27, *[1.045] * 3), (0.41, 0.295, 0.28, *[1.15] * 3), (0.445, 0.288, 0.276, *[1.265] * 3), (0.3, 0.2, 0.2, *[1.355] * 3), (0.13, 0.12, 0.12, *[1.395] * 3)]
    del rows[1]
    on = cs._rook_shell(ctx, "chest", rows, lambda _i, az: "faction_c" if az < 46 else ctx.hero.top)
    waist = [(0.325, 0.262, 0.255, *[0.86] * 3), (0.335, 0.268, 0.258, *[0.97] * 3), (0.368, 0.287, 0.272, *[1.09] * 3)]
    low = cs._rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, az: "faction_c" if az < 46 else ctx.hero.top, "chest")

    # ---- crossed straps, meeting at an iron ring below the beard.
    front = [("c", 62, 1.33), ("c", 34, 1.215), ("c", 12, 1.085), ("s", -14, 0.985), ("s", -44, 0.91)]
    back = [("c", 118, 1.33), ("c", 156, 1.2), ("s", -168, 1.04), ("s", -128, 0.91)]
    if not hq:  # Bends only on the coarse body's corners, so they lie flat between them.
        front, back = [("c", 67.5, 1.31), ("c", 22.5, 1.14), ("s", -22.5, 0.96), ("s", -67.5, 0.9, -0.03)], [("c", 157.5, 1.23), ("c", 180, 1.1), ("s", -157.5, 0.99), ("s", -112.5, 0.91, -0.03)]
    for sign, lift in ((1, 0.004), (-1, 0.018)):
        for run in (front, back):
            cs._rook_strip(ctx, _slung(on, low, [(b, sign * az, *rest) for b, az, *rest in run], up + lift + (0.0 if hq else 0.008)), 0.044 if hq else 0.05, 0.014, "leather", "leather_dark" if hq else "leather", 0.007)
        for b, az, z in (("s", -30, 0.945),) if hq else ():
            with mb.bound_to("chest" if b == "c" else "spine"):
                mb.sphere((on if b == "c" else low)(sign * az, z, lift + 0.016)[0], 0.016 * s, 5, 2, "iron_light", smooth=False)
    with mb.bound_to("chest"), mb.xf(_scrap_facing(ctx, on(0, 1.05, up + 0.034)[0], (0, -1, 0.05))):
        n = 8 if hq else 5
        mb.loft([[(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in ((0.072, -0.012), (0.072, 0.014), (0.044, 0.014), (0.044, -0.012))] for k in range(n)] + [[(r, 0.0001, z) for r, z in ((0.072, -0.012), (0.072, 0.014), (0.044, 0.014), (0.044, -0.012))]], "iron_light", caps=(False, False))

    # ---- the pauldrons. The domes ride on the chest and the lames swing with the arms.
    spikes = [(26, -120, 0.2, 0.046), (58, -52, 0.19, 0.05), (34, 25, 0.2, 0.046), (56, 88, 0.17, 0.046)]
    for side in ("L", "R"):
        _plate_pauldron(ctx, side, (0.415, 0.0, 1.29), 24, 1.12, ("chest", "upper_arm." + side), "iron", "steel", [(0.194, 0.212, -0.015, -0.085, 100), (0.2, 0.218, -0.09, -0.16, 84)] if hq else [(0.198, 0.224, -0.015, -0.13, 95)], [(70, -140), (70, -88), (70, 130)], spikes if hq else spikes[:3], rivet="iron_light")

    # ---- a leather bracer, the belt, the short apron and the chain.
    _crew_cuff(ctx, "lower_arm.R", [(0.088, 0.045), (0.108, 0.05), (0.098, 0.19), (0.082, 0.198)], lambda i, _j: "leather_dark" if i == 1 else "iron_light", (0.05, 0.19, 0.11, 0.1))
    apron = ((0.33, 0.268, 0.262, 0.88, False), (0.37, 0.305, 0.29, 0.73, True), (0.385, 0.325, 0.305, 0.6, True))
    _crew_skirt(ctx, apron if hq else apron[::2], 10, 11 if hq else 7, "leather_dark", "leather_dark")
    _crew_belt(ctx, 0.345, 0.284, 0.276, 0.835, 0.93, "leather")
    with mb.bound_to("hips"):
        if hq:
            _cr_buckle(ctx, Vector((0, -0.288, 0.883)) * s, 0, 0.13, 0.115, "iron_light", "leather_dark")
        else:
            mb.box((0, -0.3 * s, 0.883 * s), (0.12 * s, 0.03 * s, 0.1 * s), "iron_light")
        n = 11 if hq else 4
        links = []
        for k in range(n):
            t = k / (n - 1)
            a = math.radians(-88 + 76 * t)
            links.append(Vector((0.385 * math.sin(a), -0.33 * math.cos(a), 0.87 - 0.11 * math.sin(math.pi * t))) * s)
        mb.path(links, [(0.026 if k % 2 else 0.013) * s for k in range(n)] if hq else [0.024 * s] * n, 4 if hq else 3, "iron_light")

    # ---- the face: one furious eye, the patch and its strap, a scowl.
    _crew_brows(ctx, (0.06, 0.083, 0.1), (0.066, 0.092, 0.106), 0.0215, hair)
    with mb.bound_to("head"):
        _crew_nose(ctx)
    with mb.bound_to("head"):
        if hq:
            mb.tube(_at(ctx, 0, -0.182, 0.06), _at(ctx, 0, -0.222, -0.02), 0.018 * s, 0.03 * s, sides=6, color=skin, smooth=True)
            mb.sphere(_at(ctx, -0.082, -0.182, 0.024), (0.062 * s, 0.028 * s, 0.054 * s), 8, 3, "cloth_black", smooth=False)
            mb.path([_at(ctx, x, y, z) for x, y, z in ((0.034, -0.192, 0.056), (0.08, -0.196, 0.056), (0.126, -0.168, 0.056))], [0.012 * s, 0.013 * s, 0.006 * s], 4, skin)  # A heavy lid.
        else:
            mb.box(tuple(_at(ctx, -0.08, -0.198, 0.024)), (0.112 * s, 0.056 * s, 0.092 * s), "cloth_black")
        lift = 0.011 if hq else 0.034
        slant = ((-24, 0.055), (-8, 0.092), (10, 0.13), (28, 0.158), (46, 0.17)) if hq else ((-20, 0.06), (10, 0.13), (42, 0.165))
        around = ((-26, 0.03), (-46, 0.026), (-68, 0.03), (-92, 0.045)) if hq else ((-30, 0.03), (-92, 0.045))
        for run in (slant, around):
            _cr_band(ctx, [_cr_skull(ctx, az, z, lift) for az, z in run], [0.0125 if hq else 0.02] * len(run), 0.007 if hq else 0.012, "cloth_black", flat=True)
        for sign in (1, -1) if hq else ():
            mb.sphere(_at(ctx, sign * 0.207, 0.0, -0.002), (0.024 * s, 0.038 * s, 0.056 * s), 5, 2, skin, smooth=False)
        if hq:
            _armada_mouth(ctx, ((-0.05, -0.122, -0.132), (0.0, -0.108, -0.124), (0.05, -0.122, -0.132)), "leather_dark", 0.014)
            _armada_mouth(ctx, ((-0.034, -0.13, -0.142), (0.0, -0.122, -0.146), (0.034, -0.13, -0.142)), "skin_dark", 0.02)
        else:
            mb.box(tuple(_at(ctx, 0, -0.178, -0.115)), (0.08 * s, 0.05 * s, 0.022 * s), "leather_dark")

        # ---- the hair, swept back off his forehead and long behind.
        mb.sphere(_at(ctx, 0, 0.043, 0.066), (0.21 * s, 0.206 * s, 0.186 * s), 8 if hq else 6, 4 if hq else 3, deep if hq else hair, smooth=False)
        locks = [
            ([(0.0, -0.13, 0.165, 0.03), (0.0, -0.15, 0.24, 0.056), (0.012, -0.05, 0.3, 0.058), (0.02, 0.08, 0.292, 0.048), (0.03, 0.19, 0.245, 0.004)], hair),
            ([(0.07, -0.13, 0.155, 0.03), (0.09, -0.132, 0.215, 0.05), (0.108, -0.03, 0.264, 0.052), (0.108, 0.09, 0.246, 0.044), (0.11, 0.21, 0.165, 0.004)], hair),
            ([(-0.07, -0.13, 0.155, 0.03), (-0.094, -0.132, 0.22, 0.05), (-0.1, -0.03, 0.27, 0.052), (-0.1, 0.09, 0.25, 0.044), (-0.105, 0.215, 0.18, 0.004)], hair),
            ([(0.125, -0.108, 0.135, 0.028), (0.16, -0.095, 0.176, 0.044), (0.188, 0.0, 0.196, 0.046), (0.19, 0.1, 0.145, 0.042), (0.215, 0.2, 0.05, 0.004)], deep),
            ([(-0.125, -0.108, 0.135, 0.028), (-0.16, -0.095, 0.18, 0.044), (-0.186, 0.0, 0.2, 0.046), (-0.19, 0.1, 0.15, 0.042), (-0.21, 0.205, 0.06, 0.004)], deep),
            ([(0.162, -0.09, 0.095, 0.024), (0.205, -0.05, 0.12, 0.038), (0.23, 0.04, 0.095, 0.042), (0.232, 0.11, -0.01, 0.042), (0.265, 0.14, -0.13, 0.004)], hair),
            ([(-0.162, -0.09, 0.095, 0.024), (-0.205, -0.05, 0.12, 0.038), (-0.23, 0.04, 0.095, 0.042), (-0.232, 0.11, -0.01, 0.042), (-0.26, 0.145, -0.12, 0.004)], hair),
            ([(0.034, -0.12, 0.19, 0.016), (0.05, -0.13, 0.25, 0.024), (0.062, -0.02, 0.298, 0.026), (0.07, 0.1, 0.285, 0.004)], bright),
            ([(0.08, 0.17, 0.12, 0.04), (0.095, 0.24, 0.0, 0.056), (0.095, 0.27, -0.13, 0.05), (0.125, 0.31, -0.27, 0.004)], hair),
            ([(-0.08, 0.17, 0.12, 0.04), (-0.095, 0.24, 0.0, 0.056), (-0.095, 0.27, -0.13, 0.05), (-0.12, 0.31, -0.255, 0.004)], hair),
            ([(0.0, 0.18, 0.14, 0.04), (0.0, 0.25, 0.01, 0.05), (0.005, 0.28, -0.13, 0.046), (-0.01, 0.31, -0.29, 0.004)], deep),
        ]
        for k in range(len(locks)) if hq else (0, 1, 2, 5, 6):
            run, color = locks[k]
            _cr_strand(ctx, run if hq else [(x * (1.0 if k < 3 else 0.93), y, z, w * 1.25 if w > 0.004 else w) for x, y, z, w in run], (4 if k > 7 else len(run)) if hq else 4 if k < 3 else 3, 0.036, color)
    fall = ((0.208, 0.2, 0.012, 0.1), (0.23, 0.222, 0.024, -0.02), (0.238, 0.232, 0.04, -0.14), (0.225, 0.215, 0.075, -0.255))
    _hair_fall(ctx, (98, 118, 139, 160, 180, 200, 221, 242, 262) if hq else (98, 126, 156, 184, 212, 238, 262), fall if hq else fall[::3], 0.03, lambda i, _j: deep if i % 2 else hair, (0.03, -0.02, 0.015, -0.03, 0.01, -0.025, 0.02))
    _krag_beard(ctx)


def _krag_beard(ctx):
    """Krag's beard: a full mass over the jaw and out over the chest, a moustache rolling into it, and three plaits. Below
    the collar it follows the chest, so it never cuts into him when his head drops."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair, deep = ctx.hero.hair, "wood_red"
    first = len(mb.verts)
    top = ((0, -0.15), (20, -0.148), (38, -0.1), (60, -0.055), (90, 0.05))
    columns = []
    for k in range(7 if hq else 5):
        u = 2 * k / (6 if hq else 4) - 1
        az = abs(90 * u)
        i = next(i for i in range(len(top) - 1) if az <= top[i + 1][0])
        z = top[i][1] + (top[i + 1][1] - top[i][1]) * (az - top[i][0]) / (top[i + 1][0] - top[i][0])
        column = [cs._beard_point(ctx, 90 * u, z, 0.2 * math.sqrt(1 - (z / 0.22) ** 2) + (0.004 if hq else 0.012))]
        for wide, deep_, turn, mid, side in ((0.224, 0.238, 90, -0.185, -0.09), (0.222, 0.3, 80, -0.28, -0.21), (0.18, 0.335, 68, -0.36, -0.31), (0.1, 0.33, 60, -0.43, -0.39)):
            a = math.radians(turn * u)
            column.append(_at(ctx, wide * math.sin(a), -deep_ * math.cos(a), mid + (side - mid) * u * u))
        columns.append(column if hq else column[:4])
    with mb.bound_to("head"):
        _cr_sheet(ctx, columns, deep if hq else hair, 0.05)
        locks = [
            ([(0.055, -0.185, -0.155, 0.016), (0.085, -0.262, -0.225, 0.042), (0.08, -0.335, -0.32, 0.044), (0.055, -0.36, -0.435, 0.004)], hair),
            ([(0.115, -0.158, -0.11, 0.02), (0.168, -0.225, -0.195, 0.046), (0.165, -0.3, -0.3, 0.044), (0.135, -0.325, -0.415, 0.004)], hair),
            ([(0.165, -0.09, -0.03, 0.02), (0.216, -0.135, -0.13, 0.044), (0.216, -0.215, -0.235, 0.044), (0.2, -0.265, -0.345, 0.004)], hair),
            ([(0.19, -0.045, 0.06, 0.018), (0.216, -0.06, -0.03, 0.034), (0.234, -0.085, -0.12, 0.034), (0.245, -0.13, -0.225, 0.004)], deep),
        ]
        for sign in (1, -1):
            for run, color in locks if hq else locks[2:3]:
                _cr_strand(ctx, [(sign * x, y - (0.0 if hq else 0.01), z, w if hq or w < 0.005 else w * 1.2) for x, y, z, w in run], 4 if hq else 3, 0.03, color)
            # The moustache.
            run = [(0.0, -0.226, -0.076, 0.014), (0.048, -0.24, -0.088, 0.032), (0.1, -0.226, -0.128, 0.036), (0.132, -0.228, -0.195, 0.026), (0.145, -0.262, -0.255, 0.004)]
            _cr_strand(ctx, [(sign * x, y, z, w) for x, y, z, w in run], 5 if hq else 3, 0.026, hair)
            _plait(ctx, [(sign * 0.15, -0.262, -0.2), (sign * 0.152, -0.33, -0.29), (sign * 0.146, -0.362, -0.375)], 5 if hq else 2, 0.032 if hq else 0.036, (hair, deep), 0.032, 0.075)
        _plait(ctx, [(0.0, -0.225, -0.165), (0.0, -0.325, -0.24), (0.0, -0.376, -0.325), (0.0, -0.385, -0.405)], 6 if hq else 4, 0.058 if hq else 0.064, (hair, deep), 0.045, 0.075)
    cs._rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z - 0.262 * s else None)


def vesper_twin(ctx):
    """Vesper, the cool twin, from her portrait: long, straight, glossy black hair with a side-swept fringe, a teal tear
    mark under her right eye, and a fitted dark teal leather jacket: a tall flared collar buckled on her right, studded
    lapels over a black shirt, harness straps with silver buckles, dark sleeves and a short split tail."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, black, gloss = ctx.hero.skin, ctx.hero.hair, "storm_dark"
    teal, dark, trim, strap = "liftstone_dark", "storm_dark", "steel", "leather_dark"
    up = 0.0 if hq else 0.012
    mb.plain = {teal}

    # ---- the hair. Below the collar it follows the chest, so it never cuts in when her head drops.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.03, 0.052), ((0.21 if hq else 0.216) * s, (0.206 if hq else 0.216) * s, 0.198 * s), 10 if hq else 6, 6 if hq else 4, black, smooth=False)
        first = len(mb.verts)
        locks = [
            # Framing her face: down in front of her left shoulder, and tucked behind the ear and forward on her right.
            ([(0.05, -0.115, 0.2, 0.02), (0.15, -0.142, 0.13, 0.042), (0.21, -0.095, 0.02, 0.044), (0.238, -0.06, -0.12, 0.05), (0.236, -0.115, -0.25, 0.05), (0.212, -0.16, -0.36, 0.038), (0.2, -0.178, -0.49, 0.003)], black),
            ([(-0.01, -0.13, 0.2, 0.02), (-0.105, -0.165, 0.155, 0.046), (-0.182, -0.105, 0.09, 0.046), (-0.222, -0.005, 0.05, 0.042), (-0.238, 0.055, -0.06, 0.042), (-0.24, 0.07, -0.18, 0.042), (-0.215, 0.135, -0.33, 0.038), (-0.2, 0.16, -0.48, 0.003)], black),
            ([(-0.215, 0.05, 0.03, 0.03), (-0.248, 0.035, -0.09, 0.042), (-0.25, -0.03, -0.18, 0.05), (-0.238, -0.115, -0.27, 0.05), (-0.215, -0.158, -0.37, 0.036), (-0.205, -0.175, -0.49, 0.003)], black),
            # The fringe, swept over from a parting on her left.
            ([(0.04, -0.12, 0.2, 0.02), (-0.03, -0.18, 0.168, 0.048), (-0.11, -0.178, 0.118, 0.046), (-0.172, -0.13, 0.062, 0.03), (-0.2, -0.09, 0.0, 0.003)], black),
            ([(0.045, -0.12, 0.195, 0.02), (0.108, -0.165, 0.145, 0.042), (0.152, -0.15, 0.09, 0.034), (0.18, -0.118, 0.035, 0.003)], black),
            ([(0.035, -0.128, 0.195, 0.02), (0.01, -0.192, 0.15, 0.042), (-0.035, -0.204, 0.108, 0.028), (-0.065, -0.198, 0.084, 0.003)], black),
            ([(0.04, -0.125, 0.195, 0.02), (0.056, -0.186, 0.15, 0.034), (0.04, -0.206, 0.112, 0.022), (0.022, -0.21, 0.086, 0.003)], black),
            ([(0.2, -0.02, 0.1, 0.03), (0.236, 0.01, 0.0, 0.044), (0.25, 0.025, -0.12, 0.044), (0.238, 0.085, -0.23, 0.042), (0.215, 0.14, -0.34, 0.036), (0.2, 0.16, -0.48, 0.003)], black),
            # Down her back.
            *[([(sign * x * 0.8, 0.12, 0.215 - x * 0.35, 0.03), (sign * x, 0.226 - x * 0.35, 0.09, 0.044), (sign * x * 1.05, 0.258 - x * 0.35, -0.1, 0.048), (sign * x, 0.266 - x * 0.35, -0.3, 0.044), (sign * x * 0.9, 0.262 - x * 0.35, end, 0.003)], black) for sign, x, end in ((1, 0.055, -0.6), (-1, 0.05, -0.55), (1, 0.145, -0.54), (-1, 0.15, -0.58))],
            # Gloss: thin blue-black strands lying on the rest.
            ([(0.03, -0.105, 0.218, 0.008), (-0.045, -0.168, 0.194, 0.018), (-0.128, -0.166, 0.142, 0.02), (-0.196, -0.105, 0.075, 0.003)], gloss),
            ([(0.07, -0.085, 0.222, 0.008), (0.165, -0.115, 0.148, 0.018), (0.232, -0.07, 0.025, 0.02), (0.258, -0.05, -0.12, 0.016), (0.254, -0.09, -0.235, 0.003)], gloss),
            ([(-0.02, -0.02, 0.252, 0.01), (-0.12, -0.01, 0.222, 0.022), (-0.205, 0.03, 0.115, 0.024), (-0.246, 0.07, -0.02, 0.02), (-0.256, 0.085, -0.16, 0.003)], gloss),
            ([(0.02, 0.0, 0.252, 0.01), (0.12, 0.02, 0.222, 0.022), (0.2, 0.06, 0.115, 0.024), (0.24, 0.085, -0.01, 0.02), (0.252, 0.09, -0.16, 0.003)], gloss),
        ]
        for k in range(len(locks)) if hq else (0, 1, 2, 3, 4, 5, 7):
            run, color = locks[k]
            _cr_strand(ctx, run if hq else [(x * (0.96 if k == 0 and z > 0 else 1.01), y * (0.96 if k == 0 and z > 0 else 1.02), z, w * 1.35 if w > 0.004 else w) for x, y, z, w in run], len(run) + (1 if len(run) > 5 else 0) if hq else 5 if len(run) > 5 else 3, 0.022 if color == gloss else 0.03, color)
        cs._rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z - 0.262 * s else None)
        if hq:
            _cr_ear(ctx, -1)
    fall = ((0.207, 0.198, 0.012, 0.11), (0.226, 0.222, 0.012, 0.0), (0.236, 0.224, 0.02, -0.12), (0.232, 0.19, 0.06, -0.25), (0.225, 0.14, 0.108, -0.38), (0.205, 0.11, 0.122, -0.5))
    _hair_fall(ctx, (94, 118, 140, 160, 180, 200, 219, 238, 256) if hq else (86, 130, 165, 195, 230, 260), fall if hq else (fall[0], fall[2], fall[3], fall[5]), 0.024, lambda i, _j: gloss if hq and i == 2 else black, (0.05, -0.02, 0.03, -0.045, 0.02), -0.262)

    # ---- the face: sharp brows, winged liner, a cool set mouth and the mark.
    _crew_brows(ctx, (0.07, 0.092, 0.108), (0.07, 0.092, 0.108), 0.0108, black, "liftstone_dark")
    with mb.bound_to("head"):
        _crew_nose(ctx)
    with mb.bound_to("head"):
        mark = ((-0.108, 0.004), (-0.113, -0.022), (-0.108, -0.05), (-0.09, -0.08)) if hq else ((-0.112, -0.004), (-0.104, -0.085))
        _cr_band(ctx, [_on_skull(ctx, x, z, 0.007 if hq else 0.012) for x, z in mark], (0.01, 0.0105, 0.0075, 0.002) if hq else (0.013, 0.005), 0.006 if hq else 0.014, teal, flat=True)
        if hq:
            for sign in (1, -1):
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.1, -0.183, 0.048), (0.124, -0.168, 0.052), (0.15, -0.145, 0.066))], [0.0065 * s, 0.0075 * s, 0.002 * s], 4, "eye_dark")
            _armada_mouth(ctx, ((-0.041, -0.108, -0.1125), (-0.016, -0.1, -0.1125), (0.0, -0.1025, -0.1125), (0.016, -0.1, -0.1125), (0.041, -0.108, -0.1125)), "skin_mid", 0.008)
            _armada_mouth(ctx, ((-0.03, -0.113, -0.119), (0.0, -0.113, -0.127), (0.03, -0.113, -0.119)), "skin_mid", 0.01)
            _armada_mouth(ctx, ((-0.044, -0.111, -0.1145), (0.0, -0.1105, -0.1145), (0.044, -0.111, -0.1145)), "skin_dark", 0.0115)
        else:
            mb.box(tuple(_at(ctx, 0, -0.158, -0.108)), (0.075 * s, 0.03 * s, 0.018 * s), "skin_dark")

    # ---- the jacket, over a black shirt open at the throat.
    rows = [(0.224, 0.168, 0.16, *[1.045] * 3), (0.248, 0.186, 0.164, *[1.16] * 3), (0.272, 0.17, 0.16, *[1.265] * 3), (0.2, 0.132, 0.136, *[1.345] * 3), (0.095, 0.084, 0.088, *[1.395] * 3)]
    if not hq:
        del rows[1]
    chest = 1 if hq else 0

    def paint(i, az):
        if i > chest + 1 and az < 60 or i == chest + 1 and az < 24:
            return skin
        return "cloth_black" if i == chest and az < 24 else dark if 68 < az < 112 else teal
    on = cs._rook_shell(ctx, "chest", rows, paint)
    waist = [(0.216, 0.17, 0.162, *[0.87] * 3), (0.206, 0.164, 0.156, *[0.98] * 3), (0.226, 0.169, 0.161, *[1.09] * 3)]
    low = cs._rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, az: dark if 68 < az < 112 else teal, "chest")
    collar = [(0, 0.132, 1.36, 0, 0.17, 1.44), (0.09, 0.108, 1.365, 0.13, 0.14, 1.445), (0.135, 0.02, 1.362, 0.2, 0.028, 1.462), (0.132, -0.068, 1.35, 0.226, -0.105, 1.475), (0.1, -0.128, 1.318, 0.2, -0.2, 1.468), (0.076, -0.158, 1.275, 0.135, -0.208, 1.345), (0.036, -0.176, 1.2, 0.05, -0.194, 1.2)]
    cs._ivo_tall_collar(ctx, teal, dark, trim, False, half=collar)
    for sign in (1, -1):  # Lapels, folded back, with their studs.
        lapel = [(14, 1.12), (20, 1.24), (34, 1.33), (56, 1.315), (62, 1.25), (46, 1.215), (44, 1.165)]
        if not hq:
            lapel = [(12, 1.1), (22, 1.27), (36, 1.325), (58, 1.28), (46, 1.2)]
        _shell_panel(ctx, "chest", on, [(sign * az, z) for az, z in lapel], 0.02, teal, trim, up + 0.002)
        for az, z in ((27, 1.205), (21, 1.15)) if hq else ((26, 1.185),):
            with mb.bound_to("chest"):
                at = on(sign * az, z, up + 0.026)[0]
                if hq:
                    mb.sphere(at, 0.0135 * s, 6, 2, "silver", smooth=False)
                else:
                    mb.box(tuple(at), (0.026 * s, 0.022 * s, 0.026 * s), "silver")
    zipper = _slung(on, low, [("c", 5, 1.125), ("c", 5, 1.05), ("s", 5, 0.97), ("s", 5, 0.88)] if hq else [("c", 5, 1.12), ("s", 5, 0.88)], up + 0.002)
    cs._rook_strip(ctx, zipper, 0.017, 0.009, trim, dark, 0.008)
    # Harness straps over the shoulders; the big buckle is on her right.
    front = [(40, 1.055), (41, 1.15), (44, 1.25), (52, 1.32), (92, 1.35), (140, 1.3), (158, 1.19)]
    for sign in (-1, 1) if hq else (-1,):
        run = [("c", sign * az, z) for az, z in (front if hq else (front[0], front[2], front[4], front[6]))]
        cs._rook_strip(ctx, _slung(on, low, [("s", sign * 40, 0.93)] + run, up + 0.024), 0.026 if hq else 0.034, 0.012, strap, "rock_dark" if hq else strap, 0.005)
        with mb.bound_to("chest"):
            _cr_buckle(ctx, on(sign * 40.5, 1.115, up + 0.046)[0], 0, 0.082 if sign < 0 else 0.062, 0.078 if sign < 0 else 0.056, "silver", strap)
    # The strap across the right side of the collar.
    ends = [[Vector((-p[0], p[1], p[2])).lerp(Vector((-p[3], p[4], p[5])), t) for t in (0.0, 0.52)] for p in collar[1:5]]
    run = [("chest", ((mid + out * 0.02) * s, out)) for (_a, mid) in ends for out in [Vector((mid.x, mid.y, -0.02)).normalized()]]
    if hq:
        cs._rook_strip(ctx, run, 0.019, 0.011, strap, "rock_dark", 0.004)
        with mb.bound_to("chest"):
            _cr_buckle(ctx, run[2][1][0].lerp(run[3][1][0], 0.45) + Vector((-0.009, -0.009, 0)) * s, -8, 0.056, 0.052, "silver", strap)
    else:
        with mb.bound_to("chest"):
            mb.box(tuple(run[2][1][0].lerp(run[3][1][0], 0.4)), (0.06 * s, 0.05 * s, 0.045 * s), "silver")

    # ---- shoulder caps over dark sleeves, turned-back cuffs, the belt, hem and split tail.
    _crew_shoulders(ctx, 0.077, teal)
    for side in ("L", "R"):
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.07, -0.01), (0.083, 0.0), (0.09, 0.07), (0.093, 0.078), (0.074, 0.084)], lambda i, _j: trim if i == 2 else teal, (-0.05, 0.075, 0.084, 0.092))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.05, 0.115), (0.066, 0.12), (0.074, 0.2), (0.077, 0.207), (0.05, 0.212)], lambda i, _j: trim if i == 2 else teal, (0.11, 0.21, 0.066, 0.076))
        if hq:
            _crew_cuff(ctx, f"shin.{side}", [(0.07, 0.17), (0.083, 0.174), (0.081, 0.204), (0.07, 0.208)], "rock_dark")
    _crew_skirt(ctx, ((0.222, 0.174, 0.166, 0.9, False), (0.25, 0.2, 0.192, 0.775, False)), 8, 14 if hq else 8, teal, dark)
    for sign in (1, -1):
        with mb.bound_to("hips"):
            _cr_wrap(ctx, ((0.236, 0.18, 0.88, 104, 178), (0.262, 0.212, 0.74, 106, 175), (0.28, 0.25, 0.54, 112, 168)), 4 if hq else 3, 0.018, teal, dark, sign=sign, fit=False)
    _crew_belt(ctx, 0.238, 0.19, 0.182, 0.865, 0.92, strap)
    with mb.bound_to("hips"):
        if hq:
            _cr_buckle(ctx, Vector((0, -0.194, 0.892)) * s, 0, 0.078, 0.066, "silver", strap)
        else:
            mb.box((0, -0.206 * s, 0.892 * s), (0.07 * s, 0.03 * s, 0.055 * s), "silver")
    _boot_cuffs(ctx, "leather_dark", flare=1.2)


def vex_twin(ctx):
    """Vex, Vesper's flamboyant twin, from his portrait: thick silver-white hair swept up and back into pointed locks, a
    violet tear mark under his right eye, a crooked grin, and a rich purple tailcoat: a tall flared collar, broad wine
    lapels, sharp shoulders and turned-back cuffs, all edged and scrolled in silver, over a shirt open at the chest."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, white, shade, grey = ctx.hero.skin, ctx.hero.hair, "cloud_shade", "hair_gray"
    coat, wine, trim, shirt, strap = "faction_a", "velvet", "silver", "storm", "leather_dark"
    up = 0.0 if hq else 0.012
    mb.plain = {coat, wine}

    # ---- the hair: a full scalp, and locks rising off the forehead and flicking out behind.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.045, 0.07), ((0.213 if hq else 0.24) * s, (0.208 if hq else 0.216) * s, 0.21 * s), 10 if hq else 6, 6 if hq else 4, shade if hq else white, smooth=False)
        locks = [
            # Up and over from the parting, towards his right.
            ([(0.035, -0.135, 0.145, 0.03), (0.02, -0.19, 0.225, 0.052), (-0.03, -0.125, 0.3, 0.058), (-0.09, 0.03, 0.303, 0.05), (-0.16, 0.2, 0.275, 0.003)], white),
            ([(-0.03, -0.14, 0.14, 0.03), (-0.075, -0.19, 0.205, 0.05), (-0.135, -0.115, 0.268, 0.054), (-0.205, 0.02, 0.28, 0.043), (-0.29, 0.15, 0.285, 0.003)], white),
            ([(-0.085, -0.13, 0.125, 0.028), (-0.147, -0.152, 0.165, 0.046), (-0.205, -0.07, 0.205, 0.05), (-0.25, 0.05, 0.2, 0.04), (-0.335, 0.16, 0.205, 0.003)], white),
            ([(-0.13, -0.112, 0.1, 0.024), (-0.19, -0.09, 0.115, 0.04), (-0.228, 0.0, 0.128, 0.046), (-0.255, 0.1, 0.11, 0.036), (-0.325, 0.2, 0.115, 0.003)], white),
            # And back on his left.
            ([(0.05, -0.135, 0.145, 0.03), (0.09, -0.185, 0.21, 0.05), (0.115, -0.1, 0.278, 0.054), (0.12, 0.05, 0.28, 0.05), (0.14, 0.215, 0.25, 0.003)], white),
            ([(0.09, -0.125, 0.13, 0.028), (0.157, -0.145, 0.165, 0.045), (0.203, -0.06, 0.208, 0.05), (0.232, 0.06, 0.205, 0.04), (0.3, 0.17, 0.215, 0.003)], white),
            ([(0.13, -0.108, 0.1, 0.024), (0.195, -0.08, 0.105, 0.04), (0.23, 0.01, 0.11, 0.044), (0.25, 0.1, 0.085, 0.034), (0.315, 0.19, 0.09, 0.003)], white),
            # Down the back, each tip flicking out.
            ([(0.0, 0.07, 0.29, 0.05), (-0.035, 0.205, 0.222, 0.07), (-0.05, 0.268, 0.12, 0.064), (-0.055, 0.295, 0.05, 0.045), (-0.075, 0.365, 0.03, 0.003)], white),
            ([(0.07, 0.07, 0.285, 0.05), (0.09, 0.2, 0.195, 0.062), (0.095, 0.25, 0.085, 0.058), (0.1, 0.268, 0.005, 0.042), (0.15, 0.335, -0.015, 0.003)], white),
            ([(-0.11, 0.07, 0.262, 0.045), (-0.152, 0.165, 0.165, 0.062), (-0.165, 0.205, 0.06, 0.058), (-0.17, 0.225, -0.015, 0.04), (-0.215, 0.295, -0.035, 0.003)], white),
            ([(0.14, 0.07, 0.235, 0.045), (0.185, 0.145, 0.145, 0.058), (0.19, 0.18, 0.05, 0.05), (0.195, 0.205, -0.02, 0.034), (0.24, 0.27, -0.035, 0.003)], white),
            # Behind the ears.
            ([(0.185, 0.03, 0.12, 0.026), (0.217, 0.075, 0.045, 0.036), (0.215, 0.115, -0.03, 0.034), (0.26, 0.17, -0.06, 0.003)], white),
            ([(-0.185, 0.03, 0.12, 0.026), (-0.217, 0.075, 0.045, 0.036), (-0.215, 0.115, -0.03, 0.034), (-0.265, 0.17, -0.055, 0.003)], white),
            # Loose at the temples.
            ([(0.105, -0.13, 0.135, 0.016), (0.168, -0.125, 0.1, 0.024), (0.198, -0.088, 0.035, 0.022), (0.196, -0.1, -0.045, 0.003)], white),
            ([(-0.12, -0.12, 0.12, 0.014), (-0.18, -0.108, 0.07, 0.022), (-0.202, -0.07, 0.012, 0.02), (-0.196, -0.088, -0.05, 0.003)], white),
            # Cool grey between them, so the locks read.
            ([(0.0, -0.15, 0.15, 0.01), (-0.028, -0.18, 0.215, 0.022), (-0.09, -0.11, 0.292, 0.026), (-0.155, 0.03, 0.303, 0.022), (-0.235, 0.18, 0.285, 0.003)], grey),
            ([(-0.06, -0.145, 0.135, 0.01), (-0.112, -0.17, 0.186, 0.022), (-0.175, -0.09, 0.243, 0.026), (-0.232, 0.04, 0.245, 0.022), (-0.31, 0.17, 0.245, 0.003)], grey),
            ([(0.075, -0.14, 0.14, 0.01), (0.126, -0.162, 0.188, 0.022), (0.166, -0.08, 0.25, 0.026), (0.185, 0.05, 0.262, 0.022), (0.215, 0.2, 0.26, 0.003)], grey),
            ([(0.045, 0.08, 0.283, 0.012), (0.03, 0.22, 0.2, 0.026), (0.03, 0.268, 0.09, 0.028), (0.035, 0.28, 0.0, 0.022), (0.04, 0.34, -0.035, 0.003)], grey),
        ]
        for k in range(len(locks)) if hq else (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10):
            run, color = locks[k]
            color = color if hq or k not in (2, 9) else shade
            _cr_strand(ctx, run if hq else [(x, y, z, w * (1.3 if k < 7 else 1.45) if w > 0.004 else w) for x, y, z, w in run], len(run) if hq else 4 if k in (0, 1, 4) else 3, 0.02 if color == grey else 0.034, color)
        for sign in (1, -1):
            _cr_ear(ctx, sign)
    nape = ((0.2, 0.19, 0.035, 0.08), (0.212, 0.196, 0.038, -0.03), (0.186, 0.156, 0.036, -0.105))
    _hair_fall(ctx, (106, 130, 155, 180, 205, 230, 254) if hq else (100, 135, 180, 225, 260), nape if hq else nape[::2], 0.024, white, (0.02, -0.02) if hq else (0.02, -0.015))

    # ---- the face: slanted brows, his left one raised, a crooked grin and the twins' mark in violet.
    _crew_brows(ctx, (0.081, 0.121, 0.119), (0.064, 0.088, 0.106), 0.0118, grey, coat)
    with mb.bound_to("head"):
        _crew_nose(ctx)
        mark = ((-0.108, 0.004), (-0.114, -0.022), (-0.108, -0.052), (-0.088, -0.086)) if hq else ((-0.112, -0.004), (-0.102, -0.09))
        _cr_band(ctx, [_on_skull(ctx, x, z, 0.007 if hq else 0.012) for x, z in mark], (0.0125, 0.0125, 0.0085, 0.002) if hq else (0.015, 0.005), 0.006 if hq else 0.014, coat, flat=True)
        if hq:
            for sign in (1, -1):
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.1, -0.183, 0.048), (0.124, -0.168, 0.051), (0.146, -0.148, 0.062))], [0.007 * s, 0.008 * s, 0.002 * s], 3, "eye_dark")
                mb.box(tuple(_at(ctx, sign * 0.072 + 0.007, -0.194, 0.04)), (0.009 * s, 0.006 * s, 0.009 * s), "eye_white")
            _armada_mouth(ctx, ((-0.046, -0.108, -0.111), (-0.015, -0.107, -0.123), (0.018, -0.101, -0.124), (0.046, -0.087, -0.109), (0.069, -0.071, -0.074)), "hair_brown", 0.008)
            _armada_mouth(ctx, ((-0.026, -0.1105, -0.1125), (-0.006, -0.11, -0.1165), (0.02, -0.105, -0.1145), (0.047, -0.0925, -0.098)), "eye_white", 0.0095)
            _armada_mouth(ctx, ((-0.022, -0.124, -0.126), (0.005, -0.1245, -0.1315), (0.034, -0.119, -0.122)), "skin_mid", 0.009)
        else:
            mb.path([_at(ctx, x, y, z) for x, y, z in ((-0.042, -0.161, -0.11), (0.022, -0.161, -0.11), (0.058, -0.158, -0.086))], [0.009 * s, 0.0115 * s, 0.006 * s], 4, "skin_dark")

    # ---- the coat, open over a shirt unbuttoned to the chest.
    rows = [(0.233, 0.174, 0.162, *[1.085] * 3), (0.248, 0.186, 0.164, *[1.16] * 3), (0.272, 0.17, 0.16, *[1.265] * 3), (0.2, 0.132, 0.136, *[1.345] * 3), (0.095, 0.084, 0.088, *[1.395] * 3)]
    if not hq:
        del rows[1]
    chest = 1 if hq else 0

    def paint(i, az):
        if i > chest + 1 and az < 60 or i == chest + 1 and az < (50 if hq else 24) or i <= chest and az < 24:
            return skin
        return coat
    on = cs._rook_shell(ctx, "chest", rows, paint)
    waist = [(0.216, 0.17, 0.162, *[0.87] * 3), (0.202, 0.162, 0.154, *[0.98] * 3), (0.24, 0.182, 0.17, *[1.09] * 3)]  # Its top closes over the chest, under the lapels.
    low = cs._rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: coat, "chest")

    def facing(sign, edges, lift, thick, top, edge, rim):
        """A turned-back front lying on the chest, from (azimuth, height) pairs along its inner and outer edges. The
        bevel round it is a second colour, rim degrees wide."""
        rings = []
        for (a0, z0), (a1, z1) in edges:
            span = [(a0, z0, -0.006), (a0 + rim, z0, thick), *([((a0 + a1) / 2, (z0 + z1) / 2, thick)] if hq else []), (a1 - rim, z1, thick), (a1, z1, -0.006)]
            rings.append(("chest", [on(sign * a, z, lift + up + h)[0] for a, z, h in span]))
        n = len(rings[0][1])
        cs._rook_solid(mb, rings, lambda _i, j: edge if j in (0, n - 2) else top, n - 1)

    def scroll(bone, place, size, wide=0.0105, leaf=True):
        """A curl of silver embroidery with a leaf. place maps (across, up) in metres to a scaled (point, normal)."""
        curl = ((-0.75, -1.05), (-0.3, -0.7), (0.05, -0.15), (0.6, 0.3), (0.5, 0.88), (-0.1, 0.92), (-0.28, 0.45), (0.12, 0.3))
        stems = [(_cr_curve([(x, y, 0) for x, y in curl], 9), (0.3, 0.7, 1, 1.05, 1.05, 1, 0.95, 0.95, 1.15))]
        if leaf:
            stems.append(([Vector(p) for p in ((0.0, -0.3, 0), (-0.5, -0.12, 0), (-0.72, 0.42, 0))], (0.6, 1.25, 0.12)))
        if not hq:
            stems = [([Vector((x, y, 0)) for x, y in ((-0.6, -1.0), (0.5, 0.1), (0.1, 0.95), (-0.45, 0.35))], (0.5, 1.2, 1.2, 0.4))]
        for run, widths in stems:
            spots = [place(p.x * size, p.y * size) for p in run]
            rings = []
            for i, (p, n) in enumerate(spots):
                side = (spots[min(i + 1, len(spots) - 1)][0] - spots[max(i - 1, 0)][0]).cross(n).normalized() * wide * widths[i] * s
                rings.append((bone, [p + side - n * 0.003 * s, p + n * 0.009 * s, p - side - n * 0.003 * s]))
            cs._rook_solid(mb, rings, trim, 2)

    collar = [(0, 0.145, 1.36, 0, 0.238, 1.478), (0.092, 0.118, 1.365, 0.162, 0.192, 1.484), (0.135, 0.02, 1.362, 0.24, 0.03, 1.5), (0.132, -0.068, 1.35, 0.266, -0.11, 1.512), (0.1, -0.128, 1.318, 0.236, -0.212, 1.49), (0.08, -0.156, 1.28, 0.165, -0.214, 1.37), (0.058, -0.174, 1.215, 0.074, -0.192, 1.222)]
    if hq:
        cs._ivo_tall_collar(ctx, coat, wine, trim, half=collar)
    else:
        few = [Vector(p) for p in (collar[0], collar[1], collar[2], collar[3], collar[4], collar[6])]
        rings = []
        for sign, p in [(-1, p) for p in few[:0:-1]] + [(1, p) for p in few]:
            base, tip = Vector((sign * p[0] * 1.04, p[1] * 1.06, p[2])), Vector((sign * p[3] * 1.02, p[4] * 1.04, p[5]))
            out = Vector((tip.x, tip.y, 0)).normalized() * 0.022
            rings.append(("chest", [q * s for q in (base + out, tip.lerp(base, 0.17) + out * 1.3, tip + out * 1.3, tip, base)]))
        cs._rook_solid(mb, rings, lambda _i, j: (coat, trim, trim, wine, coat)[j])
    for sign in (1, -1):
        opening = [((0.5, 1.09), (13, 1.085)), ((5, 1.16), (26, 1.15)), ((15, 1.25), (40, 1.24)), ((29, 1.33), (56, 1.32)), ((41, 1.372), (62, 1.365))]
        facing(sign, opening if hq else [((0.5, 1.09), (12, 1.085)), ((13, 1.22), (36, 1.22)), ((40, 1.36), (60, 1.36))], 0.002, 0.008, shirt, shirt, 2)
        lapel = [((2, 1.055), (7, 1.05)), ((9, 1.11), (34, 1.1)), ((19, 1.18), (61, 1.215)), ((23, 1.212), (47, 1.222)), ((35, 1.285), (64, 1.285)), ((52, 1.345), (68, 1.335))]
        if not hq:
            lapel = [((3, 1.06), (31, 1.075)), ((17, 1.17), (60, 1.2)), ((24, 1.215), (44, 1.225)), ((50, 1.34), (66, 1.33))]
        facing(sign, lapel, 0.013, 0.018, wine, trim, 3.2 if hq else 5)
        scroll("chest", lambda x, y: on(sign * (32 + math.degrees(x / 0.21)), 1.166 + y * 0.8, 0.036 + up), 0.045)
        if hq:
            scroll("chest", lambda x, y: on(sign * (147 - math.degrees(x / 0.21)), 1.225 + y, 0.005), 0.066, 0.013)

            def outside(x, y):
                k = 2.75 + x / 0.1
                a, b = (Vector(collar[i][:3]).lerp(Vector(collar[i][3:]), 0.56 + y / 0.17) for i in (int(k), int(k) + 1))
                p = a.lerp(b, k - int(k))
                n = Vector((sign * p.x, p.y, 0)).normalized()
                return (Vector((sign * p.x, p.y, p.z)) + n * 0.022) * s, n
            scroll("chest", outside, 0.05)
    # Its silver front edge, and buttons either side.
    cs._rook_strip(ctx, [("chest" if z > 1 else "spine", low(0, z, up + 0.002)) for z in ((1.085, 0.98, 0.88) if hq else (1.085, 0.88))], 0.011, 0.009, trim, trim, 0.004)
    if hq:
        for az, z in ((22, 1.035), (22, 0.965)):
            for sign in (1, -1):
                with mb.bound_to("spine"):
                    mb.sphere(low(sign * az, z, 0.006)[0], 0.0145 * s, 6, 2, trim, smooth=False)
    # A chain at his throat.
    chain = [on(az, z, 0.01 + up)[0] for az, z in ((-46, 1.352), (-32, 1.312), (-17, 1.276), (0, 1.258), (17, 1.276), (32, 1.312), (46, 1.352))]
    chain = [p for a, b in zip(chain, chain[1:]) for p in (a, (a + b) / 2)] + chain[-1:] if hq else [chain[0], chain[3], chain[6]]
    with mb.bound_to("chest"):
        mb.path(chain, [(0.0095 if k % 2 else 0.005) * s if hq else 0.009 * s for k in range(len(chain))], 3, trim)

    # ---- sharp shoulders, turned-back cuffs, the belt, and the split tails swinging behind him.
    for side, sign in (("L", 1), ("R", -1)):
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.03, -0.066), (0.096, -0.044), (0.101, -0.03), (0.08, 0.075)], lambda i, _j: trim if i == 1 else coat, (-0.055, 0.075, 0.105, 0.082))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.05, 0.1), (0.086, 0.092), (0.09, 0.103), (0.074, 0.2), (0.077, 0.21), (0.05, 0.214)], lambda i, _j: trim if i in (1, 3) else wine, (0.095, 0.21, 0.092, 0.074))
        head, tail = (Vector(p) / s for p in ctx.joints[f"upper_arm.{side}"])
        way = (tail - head).normalized()
        fore = (Vector((0, -1, 0)) + way * way.y).normalized()
        out = way.cross(fore) * (1 if way.cross(fore).x * sign > 0 else -1)

        def sleeve(x, y):
            a = math.radians(24) + x / 0.09
            n = fore * math.cos(a) + out * math.sin(a)
            return (head + way * (0.026 - y) + n * (0.092 + (0.004 if hq else 0.012))) * s, n
        scroll(f"upper_arm.{side}", sleeve, 0.04, 0.0095, False)
    _crew_skirt(ctx, ((0.222, 0.174, 0.166, 0.9, False), (0.252, 0.202, 0.194, 0.775, False)), 16, 12 if hq else 8, coat, wine)
    tails = ((0.236, 0.18, 0.885, 66, 177), (0.262, 0.216, 0.74, 74, 176), (0.292, 0.28, 0.58, 86, 173), (0.312, 0.345, 0.42, 100, 168))
    if not hq:
        tails = (tails[0], tails[1], tails[3])
    for sign in (1, -1):
        with mb.bound_to("hips"):
            rings = _cr_wrap(ctx, tails, 5 if hq else 3, 0.018 if hq else 0.05, coat, wine, sign=sign, fit=False, hem=(0.1, 0.04, 0.0, 0.01, 0.05) if hq else (0.09, 0.0, 0.05))
            _syndicate_piping(ctx, [r[0] for r in rings] + rings[-1][1:-1] + [r[-1] for r in rings[::-1]], 0.0105, trim)
        if hq:
            def hung(x, y):
                z, az = 0.575 + y, 134 - math.degrees(x / 0.28)
                (rx, ry, z0, *_a), (qx, qy, z1, *_b) = (tails[1], tails[2]) if z > tails[2][2] else (tails[2], tails[3])
                t, a = (z0 - z) / (z0 - z1), math.radians(az)
                n = Vector((sign * math.sin(a), -math.cos(a), 0))
                return Vector((sign * (rx + (qx - rx) * t) * math.sin(a), -(ry + (qy - ry) * t) * math.cos(a), z)) * s + n * 0.006 * s, n
            scroll("hips", hung, 0.068, 0.014)
    _crew_belt(ctx, 0.238, 0.19, 0.182, 0.865, 0.92, strap)
    with mb.bound_to("hips"):
        if hq:
            _cr_buckle(ctx, Vector((0, -0.194, 0.892)) * s, 0, 0.084, 0.07, trim, strap)
        else:
            mb.box((0, -0.206 * s, 0.892 * s), (0.07 * s, 0.03 * s, 0.055 * s), trim)
    _boot_cuffs(ctx, strap, flare=1.32)


def syndicate_lord(ctx):
    """Lord Ashgrave, the pinched Syndicate toll-lord: tall, narrow-shouldered and brittle-thin. A long, pinched
    face powdered chalk-white, a beauty mark high on the left cheek, thin pursed lips, pale violet eyes in
    shadowed, sleepless sockets behind a gold-rimmed monocle on a fine chain, and a tight grey-powdered queue
    tied with black ribbon. A towering starched collar rising past the jaw, a lace jabot, a deep plum frock coat
    frogged in tarnished silver with the Syndicate cipher-case bulging from its inner pocket, a ring of toll-keys
    on a silver chatelaine at the hip, knee breeches, silk stockings and buckled shoes."""
    import copy
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero

    # ---- the frock coat, tailored tight, frogged in tarnished silver, the cipher-case peeking from inside.
    long_coat(ctx, "faction_a", hero.top, tail_len=0.5)
    with mb.bound_to("chest"):
        # Close the coat's off-centre opening, then show a narrow, centred strip of shirt.
        for bone, coat_rows in (("chest", [(0.25, 0.175, 1.06), (0.315, 0.185, 1.28), (0.15, 0.11, 1.38)]), ("spine", [(0.22, 0.165, 0.9), (0.252, 0.176, 1.08)])):
            with mb.bound_to(bone):
                mb.loft(_front_shell(ctx, [(rx + 0.006, ry + 0.006, z, 48) for rx, ry, z in coat_rows], wall=0.01), "faction_a", smooth=False)
                mb.loft(_front_shell(ctx, [(rx + 0.012, ry + 0.012, z, 17) for rx, ry, z in coat_rows], wall=0.01), hero.top, smooth=False)
        for z in ((1.27, 1.2, 1.13, 1.06) if hq else (1.22, 1.1)):
            for sign in (1, -1):
                x0, x1 = sign * 0.05 * w * s, sign * 0.16 * w * s
                y0, y1 = (_surface_y(ctx, _COAT_FRONT, x, z * s) - 0.006 * s for x in (x0, x1))
                mb.tube((x0, y0, z * s), (x1, y1, z * s), 0.007 * s, sides=4 if hq else 3, color="silver")
                if hq:
                    mb.sphere((x1, y1 - 0.002 * s, z * s), 0.011 * s, 4, 3, "silver", smooth=False)
        case = Vector((0.11 * w * s, _surface_y(ctx, _COAT_FRONT, 0.11 * w * s, 1.22 * s) - 0.005 * s, 1.22 * s))
        mb.tube(case + Vector((0, 0, -0.05)) * s, case + Vector((0.008, 0, 0.06)) * s, 0.021 * s, sides=6 if hq else 4, color="brass")
        if hq:
            mb.sphere(case + Vector((0.008, 0, 0.065)) * s, 0.021 * s, 6, 3, "faction_b", smooth=False)
        # The lace jabot, spilling down the throat in tiers.
        for k, z in enumerate((1.33, 1.27, 1.21) if hq else (1.3,)):
            half = (0.035 + 0.015 * k) * s
            y = _surface_y(ctx, _COAT_FRONT, 0, z * s) - (0.01 + 0.004 * k) * s
            mb.plate([(-half, y, z * s), (half, y, z * s), (half * 0.6, y - 0.012 * s, (z - 0.07) * s), (-half * 0.6, y - 0.012 * s, (z - 0.07) * s)], 0.008 * s, "cloth_white")

    # ---- the towering starched collar, rising past the jaw, open at the throat.
    flat = copy.copy(ctx)
    flat.w = flat.g = 1.0
    with mb.bound_to("neck"):
        mb.loft(_open_shell(flat, [(0.1, 0.1, 1.31), (0.19, 0.19, 1.47)], 32, wall=0.012), "cloth_white", smooth=False)
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.44 * s), 0.06 * s, 0.055 * s, sides=8 if hq else 5, color=hero.skin)

    # ---- the chatelaine at the left hip: a silver chain and a ring of toll-keys.
    with mb.bound_to("hips"):
        hook = Vector((0.18 * w * s, -0.15 * g * s, 0.9 * s))
        ring = hook + Vector((0.03, -0.01, -0.17)) * s
        mb.path([hook, hook.lerp(ring, 0.5) + Vector((0.01, -0.005, 0)) * s, ring + Vector((0, 0, 0.03)) * s], [0.004 * s] * 3, 3, "silver")
        loop = [ring + Vector((0.03 * math.cos(a), -0.005, 0.03 * math.sin(a))) * s for a in [2 * math.pi * k / 6 for k in range(7)]]
        mb.path(loop, [0.005 * s] * 7, 3, "silver")
        for k in range(4 if hq else 1):
            top = ring + Vector((-0.02 + 0.013 * k, -0.008, -0.025)) * s
            mb.tube(top, top + Vector((0.004 * (k - 1.5), 0, -0.07)) * s, 0.005 * s, sides=3, color="iron_light")
            if hq:
                mb.box(tuple(top + Vector((0.008, 0, -0.065)) * s), (0.014 * s, 0.004 * s, 0.012 * s), "iron_light")

    # ---- knee breeches gartered over silk stockings, and buckled shoes.
    for side in ("L", "R"):
        knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
        r = 0.085 * s * g * hero.leg_bulk
        with mb.bound_to(f"shin.{side}"):
            mb.tube(knee.lerp(ankle, -0.05), knee.lerp(ankle, 0.08), r * 1.12, r * 1.08, sides=8 if hq else 4, color=hero.legs)
            if hq:
                mb.tube(knee.lerp(ankle, 0.08), knee.lerp(ankle, 0.11), r * 1.1, sides=8, color="silver")
        ankle = Vector(ctx.joints[f"foot.{side}"][0])
        with mb.bound_to(f"foot.{side}"):
            sides = 8 if hq else 4
            rings = []
            for rx, ry, z in ((0.096, 0.16, -0.004), (0.096, 0.15, 0.09), (0.081, 0.066, 0.172)):
                rings.append([(ankle.x + rx * s * math.cos(2 * math.pi * (j + 0.5) / sides), -0.04 * s + ry * s * math.sin(2 * math.pi * (j + 0.5) / sides), z * s) for j in range(sides)])
            mb.loft(rings, "cloth_black", smooth=hq)
            mb.box((ankle.x, -0.16 * s, 0.1 * s), (0.05 * s, 0.012 * s, 0.035 * s), "silver")

    # ---- the head: a long, pinched, powdered face, the monocle, the queue.
    hair_cap(ctx)
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, -0.06, -0.19), (0.075 * s, 0.09 * s, 0.07 * s), 6 if hq else 4, 3, hero.skin, smooth=hq)  # The long chin.
        mb.sphere(_at(ctx, 0, -0.205, -0.035), (0.022 * s, 0.034 * s, 0.055 * s), 6 if hq else 4, 3, hero.skin, smooth=hq)
        # Thin, pursed lips.
        mb.sphere(_at(ctx, 0, -0.183, -0.115), (0.02 * s, 0.008 * s, 0.009 * s), 6 if hq else 4, 3, "wood_red", smooth=False)
        if hq:
            # Shadowed, sleepless sockets, and the beauty mark high on the left cheek.
            for sign in (1, -1):
                mb.sphere(_on_skull(ctx, sign * 0.08, -0.015, 0.0), (0.04 * s, 0.004 * s, 0.012 * s), 6, 3, "storm", smooth=False)
            mb.sphere(_on_skull(ctx, 0.11, -0.03, 0.002), 0.006 * s, 4, 3, "eye_dark", smooth=False)
        # The gold-rimmed monocle over the right eye, on a fine chain to the collar.
        rim = [_at(ctx, -0.078 + 0.042 * math.cos(a), -0.2, 0.03 + 0.042 * math.sin(a)) for a in [2 * math.pi * k / (10 if hq else 6) for k in range(11 if hq else 7)]]
        mb.path(rim, [0.006 * s] * len(rim), 3, "gold")
        if hq:
            mb.path([rim[7], _at(ctx, -0.11, -0.19, -0.12), _at(ctx, -0.09, -0.15, -0.26)], [0.002 * s] * 3, 3, "gold")
        # The tight, powdered queue, tied with a black ribbon.
        queue = [_at(ctx, 0, 0.19, -0.06), _at(ctx, 0, 0.235, -0.18), _at(ctx, 0, 0.225, -0.3)]
        mb.path(queue, [0.04 * s, 0.032 * s, 0.012 * s], 5 if hq else 3, hero.hair, smooth=hq)
        bow = queue[0].lerp(queue[1], 0.4)
        mb.sphere(bow, (0.03 * s, 0.03 * s, 0.025 * s), 5 if hq else 4, 3, "cloth_black", smooth=False)
        for sign in ((1, -1) if hq else (1,)):
            mb.plate([bow, bow + Vector((sign * 0.06, 0.01, 0.03)) * s, bow + Vector((sign * 0.06, 0.01, -0.03)) * s], 0.006 * s, "cloth_black")
        if hq:
            # A single tight roll above each ear.
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.19, -0.06, 0.04), _at(ctx, sign * 0.195, 0.08, 0.04), 0.032 * s, sides=6, color=hero.hair)



_THRACE_TONES = ("velvet", "velvet", "hair_black")


def _thrace_hair(ctx):
    """Thrace's hair, from her portrait: dark red, rolled up off a clear hairline into a high pompadour that leans to her left,
    drawn up over the ears and off a clean nape into a coiled bun high at the back, with one loose curl by her left cheek."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | set(_THRACE_TONES)
    half = [(0, 0.118), (22, 0.128), (44, 0.118), (60, 0.078), (74, 0.04), (92, 0.05), (112, 0.01), (140, -0.045), (180, -0.06)] if hq else [(0, 0.12), (30, 0.122), (64, 0.07), (92, 0.05), (130, -0.03), (180, -0.06)]
    _groom_scalp(ctx, _groom_mirror(half), lambda az, u: 0.01 + 0.014 * min(1.0, 3 * u), "velvet")
    with mb.bound_to("head"):
        # What the rolls and the coil are wound over.
        mb.sphere(_at(ctx, 0.02 if hq else 0.014, -0.058, 0.222), ((0.204 if hq else 0.21) * s, (0.178 if hq else 0.195) * s, 0.128 * s), 10 if hq else 6, 5 if hq else 4, "velvet", smooth=hq)
        mb.sphere(_at(ctx, -0.055, 0.165, 0.29), (0.112 * s, 0.105 * s, 0.13 * s), 7 if hq else 5, 4 if hq else 3, "velvet", smooth=hq)
    locks = []
    for x, streak, low_too in ((-0.135, 0, True), (-0.07, 0, False), (-0.005, 0, True), (0.06, 0, False), (0.128, 0, True)):
        f, high = math.sqrt(1 - (x / 0.19) ** 2), 1 + 0.35 * x
        locks.append(([(x, -0.172 * f, 0.122 - 0.1 * max(0.0, abs(x) - 0.09), 0.03), (x * 1.14 + 0.006, -0.252 * f, 0.18, 0.046), (x * 1.3 + 0.012, -0.25 * f, 0.275 * high, 0.054),
                       (x * 1.25 + 0.012, -0.13 * f, 0.345 * high, 0.056), (x * 1.02, 0.01, 0.338 * high, 0.052), (x * 0.6 - 0.012, 0.12, 0.27, 0.03)], streak, 1 if x > 0 else -1, low_too))
        if abs(x) > 0.1:  # Straighter rolls: the outer ones sink into the mass, so they never stand off it like handles.
            locks[-1][0][:] = [(px * 0.93, py * 0.9 + 0.004, pz - 0.022, pw * 1.15) for px, py, pz, pw in locks[-1][0]]
    for sign in (1, -1):
        def m(*run):
            return [(sign * x, y, z, w) for x, y, z, w in run]
        locks += [
            # Up from the temple, over the top of the ear, into the bun.
            (m((0.166, -0.098, 0.082, 0.018), (0.207, -0.045, 0.118, 0.04), (0.214, 0.045, 0.165, 0.052), (0.15, 0.14, 0.22, 0.05), (0.07, 0.2, 0.26, 0.02)), 0, sign, True),
            (m((0.15, -0.115, 0.118, 0.02), (0.198, -0.07, 0.185, 0.042), (0.196, 0.02, 0.235, 0.05), (0.11, 0.12, 0.27, 0.03)), 0, sign, hq),
            # And up from the nape.
            (m((0.172, 0.11, -0.012, 0.022), (0.19, 0.12, 0.05, 0.046), (0.155, 0.17, 0.135, 0.05), (0.07, 0.21, 0.21, 0.03)), 0, sign, True),
            (m((0.075, 0.186, -0.05, 0.026), (0.088, 0.213, 0.015, 0.05), (0.075, 0.232, 0.1, 0.052), (0.03, 0.232, 0.18, 0.03)), 0, sign, True),
        ]
    locks.append(([(0.0, 0.202, -0.054, 0.022), (0.0, 0.226, 0.01, 0.045), (0.0, 0.24, 0.09, 0.045), (-0.01, 0.235, 0.18, 0.03)], 0, 1, False))
    _wound_locks(ctx, locks, _THRACE_TONES, 0.024 if hq else 0.036, 1.4)
    # The coil: one thick rope of hair wound round and up to a rounded end.
    axis = Vector((-0.16, 0.42, 0.9)).normalized()
    u = axis.cross(Vector((1, 0, 0))).normalized()
    v = axis.cross(u)
    n, rings, middle = 17 if hq else 9, [], Vector((-0.055, 0.165, 0.25))
    sides = 5 if hq else 4
    for k in range(n):
        t = k / (n - 1)
        a = 2 * math.pi * 2.1 * t - 1.0
        out = u * math.cos(a) + v * math.sin(a)
        r = (0.118 + 0.012 * math.sin(math.pi * t)) * (1 - 0.86 * t ** 2.2)
        p, wide = middle + out * r + axis * (0.205 * t), (0.053 - 0.012 * t) * (0.55 if k in (0, n - 1) else 1.0) * (1.0 if hq else 1.18)
        rings.append([_at(ctx, *(p + (out * math.cos(b) + axis * math.sin(b)) * wide)) for b in (2 * math.pi * j / sides + 0.5 for j in range(sides))])
    with mb.bound_to("head"):
        mb.loft(rings, lambda i, j: _THRACE_TONES[(0, 2, 2, 2, 0)[j] if hq else (0, 2, 2, 0)[j]], smooth=hq)
        # The loose curl.
        curl = [(0.172, -0.108, 0.1, 0.016), (0.208, -0.112, 0.03, 0.025), (0.202, -0.13, -0.05, 0.025), (0.182, -0.15, -0.115, 0.022), (0.196, -0.155, -0.165, 0.018), (0.23, -0.145, -0.16, 0.014), (0.232, -0.14, -0.126, 0.008)]
        _vane_lock(ctx, curl if hq else [curl[i] for i in (0, 2, 3, 5)], 9 if hq else 4, 0.014, 0, 1, 1.35, _THRACE_TONES)


def _thrace_comb(ctx):
    """The jewelled gold comb in the right side of her hair, its fan standing clear of it and its teeth running in."""
    mb, hq = ctx.mb, ctx.hq
    with mb.bound_to("head"), mb.xf(_scrap_facing(ctx, _at(ctx, -0.224, -0.02, 0.288), (-0.84, -0.48, 0.24)) @ Matrix.Rotation(math.radians(26), 4, "Z") @ Matrix.Scale(1.0 if hq else 1.12, 4)):
        def arc(radius, rise, turns):
            return [Vector((radius * math.cos(math.radians(d)), rise * math.sin(math.radians(d)), 0.0)) for d in turns]
        if hq:
            # An openwork arch set with red stones, on a bar, with a jewelled flower in the middle and long teeth.
            mb.path(arc(0.094, 0.108, range(0, 181, 20)), [0.0125] * 10, 4, "gold_dark")
            mb.path([Vector((x, 0, 0)) for x in (-0.106, 0.0, 0.106)], [0.011] * 3, 4, "gold_dark")
            for q in arc(0.094, 0.108, (12, 38, 64, 90, 116, 142, 168)):
                mb.sphere(q + Vector((0, 0, 0.011)), (0.0145, 0.0145, 0.01), 4, 2, "gem_red", smooth=False)
            for d in (40, 65, 90, 115, 140):
                mb.tube(Vector((0, 0.0, -0.002)), arc(0.094, 0.108, (d,))[0], 0.006, 0.006, sides=3, color="gold")
            mb.sphere((0, 0.026, 0.006), (0.032, 0.032, 0.011), 6, 2, "gold", smooth=False)
            mb.sphere((0, 0.026, 0.016), (0.017, 0.017, 0.011), 5, 2, "gem_red", smooth=False)
            for x in (-0.075, -0.045, -0.015, 0.015, 0.045, 0.075):
                mb.tube((x, 0.0, 0.0), (x * 0.92, -0.075, -0.03), 0.0075, 0.004, sides=3, color="gold_dark")
        else:
            fan = arc(0.088, 0.09, range(0, 181, 45))
            mb.loft([[q + Vector((0, 0, d)) for q in fan] for d in (-0.012, 0.012)], "gold_dark")
            for q, r in ((arc(0.05, 0.05, (90,))[0], 0.026), (arc(0.05, 0.03, (0,))[0], 0.017), (arc(0.05, 0.03, (180,))[0], 0.017)):
                mb.sphere(q + Vector((0, 0.008, 0.012)), (r, r, 0.012), 4, 2, "gem_red", smooth=False)
            mb.box((0, -0.026, -0.006), (0.15, 0.05, 0.012), "gold_dark")


def _thrace_face(ctx):
    """A cool, confident look: lined green eyes, dark-red lips with the left corner just lifted, and small ears."""
    mb, s = ctx.mb, ctx.s
    _vane_eyes(ctx, brow=((0.03, -0.193, 0.08), (0.13, -0.166, 0.1), 0.012))
    with mb.bound_to("head"):
        _crew_nose(ctx)
        for sign in (1, -1):
            _cr_ear(ctx, sign)
        if ctx.hq:
            for sign in (1, -1):
                x = sign * 0.078
                mb.plate([_at(ctx, x + sign * 0.03, -0.182, 0.056), _at(ctx, x + sign * 0.048, -0.178, 0.047), _at(ctx, x + sign * 0.068, -0.165, 0.07)], 0.006 * s, "eye_dark")
            _closed_lips(ctx, ((-0.044, -0.098, -0.103), (-0.026, -0.093, -0.115), (-0.009, -0.093, -0.123), (0.01, -0.093, -0.122), (0.028, -0.091, -0.112), (0.05, -0.087, -0.092)), ((-0.047, -0.1015), (-0.02, -0.105), (0.02, -0.103), (0.054, -0.0885)), "velvet")
        else:
            _armada_mouth(ctx, ((-0.04, -0.095, -0.101), (0.0, -0.096, -0.117), (0.046, -0.086, -0.093)), "velvet")


def sky_duelist(ctx):
    """Lady Thrace, the untouchable sky-lounge duelist, from her portrait: dark-red hair rolled high under a jewelled comb;
    a long dark-red coat with black lapels and shoulders and a tall, gold-edged collar; a laced silver corset with a black
    lace edge; black breeches, tall boots with silver heels, long black gloves, and a black lace fan open in the left hand."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"velvet", "cloth_black", "silver", "skin_light"}
    _shed(ctx, {"head"}, _under_hair(ctx, 0.04))
    _thrace_hair(ctx)
    _thrace_comb(ctx)
    _thrace_face(ctx)

    # ---- the coat: one lined piece from shoulders to hem, black over the shoulders and down the lapels.
    coat = [(0.12, 0.105, 0.112, 1.392, "chest", 30, 0), (0.272, 0.148, 0.156, 1.3, "chest", 29, 0), (0.264, 0.156, 0.156, 1.2, "chest", 29, 0), (0.222, 0.146, 0.142, 1.075, "spine", 30, 0), (0.205, 0.142, 0.14, 0.97, "spine", 33, 0),
            (0.225, 0.16, 0.17, 0.87, "hips", 40, 0), (0.262, 0.196, 0.222, 0.7, _skirt_bone, 52, 0), (0.295, 0.226, 0.272, 0.5, _skirt_bone, 62, 0), (0.325, 0.25, 0.32, 0.32, _skirt_bone, 70, 0)]
    n, lapel = 14 if hq else 8, 5 if hq else 3

    def paint(i, j, side):
        if side == "edge" and hq and i < lapel:
            return "gold"
        return "cloth_black" if i == 0 or side == "in" or (i < lapel and j in (0, n - 2)) else "velvet"
    _draped(ctx, coat if hq else [coat[0], coat[1], coat[3], coat[5], (0.286, 0.22, 0.236, 0.68, _skirt_bone, 52, 0), coat[8]], n, 0.018, paint, fold=0.012, pad=0.016)
    # The collar: standing tall off the neck, open at the throat, its points rising beside the jaw.
    collar = [(0.135, 0.12, 0.125, 1.358, "chest", 40, 0), (0.208, 0.194, 0.192, 1.405, "chest", 44, 0.012), (0.236, 0.224, 0.222, 1.468, "chest", 47, 0.03), (0.243, 0.231, 0.229, 1.482, "chest", 47.5, 0.033)]
    _draped(ctx, collar if hq else [collar[0], collar[2], (0.25, 0.236, 0.234, 1.49, "chest", 47, 0.033)], 10 if hq else 7, 0.014, lambda i, _j, side: "gold" if i == (2 if hq else 1) or (hq and side == "edge") else "cloth_black" if side == "in" else "velvet", shift=0.015, pad=0.008)

    def front(x, z, lift):
        rows = _BASE_CHEST if z > 1.09 else [(0.2, 0.14, 0.92), (0.24, 0.16, 1.1)]
        return Vector((x * s, _body_y(ctx, rows, x, z) - lift * s, z * s))
    forward = Vector((0, -1, 0))
    # ---- bare shoulders at the open collar, the lace, and the laced corset under it.
    with mb.bound_to("chest"):
        def y_at(x, z):
            return _body_y(ctx, _BASE_CHEST, x, z)
        _hug_panel(ctx, y_at, [(1.368, -0.06, 0.06), (1.28, -0.13, 0.13), (1.238, -0.13, 0.13)], ctx.hero.skin, lift=0.007 if hq else 0.011, wall=0.015)
        if hq:
            for sign in (1, -1):
                mb.sphere(Vector((sign * 0.054, -0.11, 1.18)) * s, (0.078 * s, 0.037 * s, 0.07 * s), 8, 4, "silver", smooth=True)
            # The lace: a scalloped black edge.
            run = [(-0.128, 1.226), (-0.096, 1.248), (-0.064, 1.25), (-0.03, 1.24), (0.0, 1.226), (0.03, 1.24), (0.064, 1.25), (0.096, 1.248), (0.128, 1.226)]
            rings = []
            for k, (x, z) in enumerate(run):
                p, bust = front(x, z, 0.012), 0.012 * (1 - abs(abs(x) - 0.06) / 0.07)
                rings.append([p + Vector((0, y - bust, dz)) * s for y, dz in ((0, 0.012 if k % 2 else 0.004), (-0.012, -0.016), (0.01, -0.03 if k % 2 else -0.02), (0.014, 0))])
            mb.loft(rings, "cloth_black")
        else:
            _hug_panel(ctx, y_at, [(1.25, -0.12, 0.12), (1.212, -0.12, 0.12)], "cloth_black", lift=0.014, wall=0.02)
    laces = [("chest", 1.17, 1.125), ("spine", 1.075, 1.03), ("spine", 1.03, 0.985), ("spine", 0.985, 0.94)] if hq else [("spine", 1.07, 0.96)]
    for bone, z0, z1 in laces:
        with mb.bound_to(bone):
            for sign in (1, -1):
                lift = 0.006 + 0.002 * sign
                mb.tube(front(sign * 0.03, z0, lift), front(-sign * 0.03, z1, lift), (0.0052 if hq else 0.009) * s, sides=3, color="cloth_black")
    if hq:
        for sign in (1, -1):
            # The corset's boning, either side of the laces.
            with mb.bound_to("spine"):
                _wire(ctx, [front(sign * 0.05, 1.08, 0.003), front(sign * 0.042, 0.945, 0.003)], 0.006, "iron_light", forward)

    # ---- black shoulders, slim sleeves and long gloves.
    _crew_shoulders(ctx, 0.066, "cloth_black")
    for side in ("L", "R"):
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.056, 0.03), (0.062, 0.07), (0.052, 0.2), (0.064, 0.262)], "velvet", lq=(0.0, 0.262, 0.07, 0.076))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.05, 0.004), (0.058, 0.01), (0.053, 0.05)], "cloth_black", lq=(0.0, 0.05, 0.068, 0.06))

    # ---- the lace fan snapped open in her left hand.
    hand_w, hand_t = (Vector(p) for p in ctx.joints["hand.L"])
    pivot = hand_w.lerp(hand_t, 0.9) + Vector((-0.02, -0.04, 0)) * s
    with mb.bound_to("hand.L"):
        fan = [pivot] + [pivot + Vector((0.17 * math.sin(a), -0.05, -0.17 * math.cos(a))) * s for a in [math.radians(-55 + 110 * k / (8 if hq else 4)) for k in range(9 if hq else 5)]]
        mb.plate(fan, 0.006 * s, "cloth_black")
        mb.sphere(pivot, 0.012 * s, 4, 2, "gold", smooth=False)
        if hq:
            for p_ in fan[1::2]:
                mb.tube(pivot + Vector((0, -0.006, 0)) * s, pivot.lerp(p_, 0.95) + Vector((0, -0.006, 0)) * s, 0.003 * s, sides=3, color="silver")

    # ---- tall polished boots on silver heels.
    _boot_cuffs(ctx, "cloth_black", flare=1.08)
    for side in ("L", "R"):
        ankle = Vector(ctx.joints[f"foot.{side}"][0])
        with mb.bound_to(f"foot.{side}"):
            mb.box((ankle.x, 0.06 * s, 0.035 * s), (0.06 * s, 0.05 * s, 0.07 * s), "silver")


def free_fleet_flyer(ctx):
    """Captain Ria, the joyful free-fleet wingmate: compact, wiry and quick. Sun-browned and freckled, dark hair
    cropped short and wind-tousled on top and shaved close at the sides, bright amber eyes, an enormous open toothy
    grin, a burst of gold earrings climbing the right ear and a thin white scar on the chin. A sleeveless, faded
    sky-blue flight jacket with a sheepskin collar, open over a rust-orange shirt, the free fleet's sigil (a broken
    chain sprouting wings) painted on its back, and a crossed pair of signal-flag tubes slung behind. Brass flight
    goggles with amber lenses pushed up into the hair, fingerless leather gloves, a belt of brass grapple clips,
    patched canvas trousers and lace-up flight boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    jacket = "cloud_shade"

    # ---- the sleeveless flight jacket, open over the shirt, centred (the helper's opening sits off to one side).
    short_jacket(ctx, jacket, hero.top)
    for bone, rows in (("chest", [(0.245, 0.17, 1.06), (0.31, 0.18, 1.28), (0.15, 0.11, 1.38)]), ("spine", [(0.225, 0.165, 0.97), (0.247, 0.173, 1.09)])):
        with mb.bound_to(bone):
            mb.loft(_front_shell(ctx, [(rx + 0.006, ry + 0.006, z, 50) for rx, ry, z in rows], wall=0.01), jacket, smooth=False)
            mb.loft(_front_shell(ctx, [(rx + 0.012, ry + 0.012, z, 24) for rx, ry, z in rows], wall=0.01), hero.top, smooth=False)
    with mb.bound_to("chest"):
        # The sheepskin-lined collar, turned out round the neck.
        mb.lathe([(0.12 * s, 1.33 * s), (0.17 * s, 1.37 * s), (0.15 * s, 1.42 * s)], 10 if hq else 6, "canvas", smooth=hq, caps=(False, False))
        # The free fleet's sigil on the back: a broken chain sprouting wings.
        back = Vector((0, 0.18 * g * s + 0.006 * s, 1.16 * s))
        for sign in (1, -1):
            link = [back + Vector((sign * (0.03 + 0.02 * math.cos(a)), 0, 0.03 * math.sin(a))) * s for a in [2 * math.pi * k / 6 for k in range(6)]]
            mb.path(link + ([link[0]] if hq else []), [0.006 * s] * (len(link) + (1 if hq else 0)), 3, "iron_light")
            wing = [back + Vector((sign * 0.05, 0.002, 0.0)) * s, back + Vector((sign * 0.17, 0.004, 0.09)) * s, back + Vector((sign * 0.15, 0.004, 0.02)) * s, back + Vector((sign * 0.12, 0.004, -0.04)) * s]
            mb.plate(wing, 0.006 * s, "cloud")
        # A crossed pair of signal-flag tubes slung across the back, flags poking out the top.
        for sign in (1, -1):
            top = Vector((sign * 0.2 * w * s, 0.21 * g * s, 1.44 * s))
            bottom = Vector((-sign * 0.16 * w * s, 0.22 * g * s, 1.0 * s))
            mb.tube(top, bottom, 0.026 * s, sides=6 if hq else 4, color="leather")
            mb.tube(top, top + (top - bottom).normalized() * 0.02 * s, 0.03 * s, sides=6 if hq else 4, color="brass")
            if hq:
                flag = top + Vector((0, 0, 0.02)) * s
                mb.plate([flag, flag + Vector((sign * 0.08, 0.0, 0.04)) * s, flag + Vector((0.0, 0.0, 0.1)) * s], 0.005 * s, "gem_red" if sign > 0 else "amber")

    # ---- a belt of brass grapple clips, and patches on the canvas trousers.
    with mb.bound_to("hips"):
        belt_r = 0.205 * w * s * 1.03
        for a in ([-70, -40, -10, 200, 230] if hq else [-50, 210]):
            ra = math.radians(a)
            at = Vector((belt_r * math.cos(ra), belt_r * math.sin(ra), 0.89 * s)) * 1.03
            mb.tube(at, at + Vector((0, 0, -0.06)) * s, 0.008 * s, sides=4, color="brass")
            if hq:
                mb.box(tuple(at + Vector((0, 0, -0.065)) * s), (0.03 * s, 0.03 * s, 0.012 * s), "brass")
    if hq:
        for side, sign, c in (("L", 1, "cloth_brown"), ("R", -1, "canvas")):
            hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
            r = (0.1 - 0.025 * 0.5) * s * g * hero.leg_bulk
            with mb.bound_to(f"thigh.{side}"):
                mb.sphere(hip.lerp(knee, 0.5) + Vector((sign * 0.02, -r, 0)) * s / s, (0.04 * s, 0.006 * s, 0.05 * s), 6, 3, c, smooth=False)

    # ---- fingerless gloves: bare fingers past the leather.
    if hq:
        for side, sign in (("L", 1), ("R", -1)):
            hand_w, hand_t = (Vector(p) for p in ctx.joints[f"hand.{side}"])
            with mb.bound_to(f"hand.{side}"):
                mb.sphere(hand_w.lerp(hand_t, 0.85), (0.05 * s, 0.045 * s, 0.032 * s), 6, 3, hero.skin, smooth=False)

    # ---- lace-up flight boots.
    _boot_cuffs(ctx, "leather_dark", flare=1.08, cords="rope")

    # ---- the head: cropped and tousled on top, shaved at the sides, goggles up, the grin, the earrings.
    hair = hero.hair
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.03, 0.1), (0.19 * s, 0.205 * s, 0.15 * s), q["head_s"], 4 if hq else 3, hair, smooth=hq)
        for k in range(7 if hq else 0):  # On LQ a few tufts read as ears: the cropped cap alone is cleaner.
            a = -1.0 + 2.0 * k / 6
            root = _at(ctx, 0.14 * math.sin(a), -0.02 + 0.06 * math.cos(k * 2.3), 0.2)
            mb.tube(root, root + Vector((0.04 * math.sin(a) + 0.02 * math.cos(k * 1.7), 0.05, 0.07)) * s, 0.04 * s, 0.004 * s, sides=4 if hq else 3, color=hair)
    goggles_up(ctx, lens="amber")
    with mb.bound_to("head"):
        if hq:
            # The enormous open grin, top teeth showing.
            mb.box(tuple(_at(ctx, 0, -0.176, -0.11)), (0.11 * s, 0.02 * s, 0.04 * s), "eye_dark")
            mb.box(tuple(_at(ctx, 0, -0.188, -0.096)), (0.085 * s, 0.008 * s, 0.014 * s), "enamel")
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.052, -0.18, -0.115), _at(ctx, sign * 0.075, -0.172, -0.088), 0.006 * s, sides=3, color="eye_dark")
            # Freckles from open-air flying, and the thin white scar on the chin.
            for x, z in ((-0.1, -0.03), (-0.07, -0.05), (-0.12, -0.06), (0.1, -0.03), (0.07, -0.05), (0.12, -0.06), (-0.02, -0.02), (0.02, -0.025)):
                mb.sphere(_on_skull(ctx, x, z, 0.003), 0.005 * s, 4, 3, "skin_dark", smooth=False)
            mb.path([_on_skull(ctx, 0.025, -0.16), _on_skull(ctx, 0.03, -0.2)], [0.003 * s, 0.002 * s], 3, "skin_light")
        else:
            mb.box(tuple(_at(ctx, 0, -0.165, -0.11)), (0.1 * s, 0.04 * s, 0.04 * s), "eye_dark")
        # A burst of gold earrings climbing the right ear.
        for k, z in enumerate((-0.07, -0.03, 0.01, 0.05) if hq else (-0.05,)):
            hoop = [_at(ctx, -0.205 - 0.018 * math.cos(a) - 0.005 * k, -0.01, z + 0.018 * math.sin(a)) for a in [2 * math.pi * j / 6 for j in range(7)]]
            mb.path(hoop, [0.004 * s] * 7, 3, "gold")



# ---- Mirren, Brill and Pip Knuckle: parts they share ------------------------------------------------------
def _crew_waistcoat(ctx, parts, color, edge=None, wall=0.02):
    """An open waistcoat. parts are (bone, rows), waist first, with rows of (half-width, half-depth, shift, z, half-angle of
    the front gap) from the bottom up. Returns on(az, z, lift) -> (scaled point, outward normal) on its real facets."""
    s, w, g, n = ctx.s, ctx.w, ctx.g, 10 if ctx.hq else 7
    pad = 0.0 if ctx.hq else 0.022
    levels = []

    def arc(row, cut):
        rx, ry, dy, z, gap = row
        turns = [math.radians(gap + (360 - 2 * gap) * k / (n - 1)) for k in range(n)]
        return [Vector(((rx * w + pad - cut) * math.sin(a), dy * g - (ry * g + pad - cut) * math.cos(a), z)) for a in turns]
    for bone, rows in parts:
        rings = [arc(row, 0.0) + arc(row, wall)[::-1] for row in rows]
        with ctx.mb.bound_to(bone):
            ctx.mb.loft([[p * s for p in ring] for ring in rings], lambda _i, j: edge if edge and j in (n - 1, 2 * n - 1) else color)
        levels += [(row, ring[:n]) for row, ring in zip(rows, rings)]
    levels.sort(key=lambda level: level[0][3])

    def on(az, z, lift=0.0):
        i = next((i for i in range(len(levels) - 2) if z <= levels[i + 1][0][3]), len(levels) - 2)
        (low, a), (high, b) = levels[i], levels[i + 1]
        spots = []
        for row, ring in ((low, a), (high, b)):
            u = max(0.0, min(n - 1.001, ((az % 360) - row[4]) / (360 - 2 * row[4]) * (n - 1)))
            spots.append(ring[int(u)].lerp(ring[int(u) + 1], u - int(u)))
        p = spots[0].lerp(spots[1], max(0.0, min(1.0, (z - low[3]) / max(1e-4, high[3] - low[3]))))
        out = Vector((p.x / (low[0] * w) ** 2, (p.y - low[2] * g) / (low[1] * g) ** 2, 0.0)).normalized()
        return (p + out * lift) * s, out
    return on


def _crew_strap(ctx, on, x, half, color, low=1.1):
    """A flat strap on the chest bone: up the front and back of a waistcoat, x to the side, to meet under the collar."""
    s, hq = ctx.s, ctx.hq

    def spot(z, back):
        side = min((abs((on(az, z)[0].x) / s - abs(x)), az) for az in range(8, 88, 4))[1]
        return on(math.copysign(180 - side if back else side, x), z, 0.004)[0]
    heights = (low, 1.2, 1.27, 1.32) if hq else (low, 1.262)
    points = [spot(z, False) for z in heights]
    with ctx.mb.bound_to("chest"):
        for run in (points, [spot(z, True) for z in heights]):
            _cr_band(ctx, run, [half] * len(run), 0.009, color, "axis", flat=True)
    return points


def _crew_shirt_collar(ctx, color, shade, lift=None):
    """A shirt's folded collar, open at the throat, with a long point on each side lying on the chest."""
    s, hq = ctx.s, ctx.hq
    # Clear of the waistcoat and straps under it; the coarser LQ facets need more room.
    lift = lift or (0.064 if hq else 0.088)
    # Azimuth and height of its fold, then of its hem.
    half = ((34, 1.368, 23, 1.238), (44, 1.374, 42, 1.3), (90, 1.386, 92, 1.332), (180, 1.392, 180, 1.342)) if hq else ((36, 1.37, 26, 1.24), (70, 1.38, 70, 1.322), (180, 1.39, 180, 1.338))
    columns = []
    for a, top, b, low in [(-a, t, -b, z) for a, t, b, z in half[:-1]] + list(half[::-1]):
        d = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.0))
        up = Vector((0, 0, 1))
        columns.append([(d * 0.086 + up * (top - 0.045)) * s, (d * 0.102 + up * top) * s, (d * 0.128 + up * (top - 0.002)) * s, _cr_body(ctx, _BASE_CHEST, b, low, lift), _cr_body(ctx, _BASE_CHEST, b, low, lift - 0.016)])
    order = sorted(range(len(columns)), key=lambda k: ([-a for a, *_ in half[:-1]] + [a for a, *_ in half[::-1]])[k])
    with ctx.mb.bound_to("chest"):
        # From the left point round the back to the right one.
        left = [columns[k] for k in order if k >= len(half) - 1]
        right = [columns[k] for k in order if k < len(half) - 1]
        ctx.mb.loft(left + right, lambda _i, j: color if j in (1, 2) else shade)


def _crew_goggles(ctx, at, facing, r, glass, strap, half):
    """Brass goggles pushed up off the face. at and facing are his left lens's head-relative centre and direction; strap is its
    colour, and half its left side as (azimuth, z, lift off the skull) points running to the back of the head."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    m = 8 if hq else 5
    points = [_cr_skull(ctx, -az, z, lift) for az, z, lift in half if az < 180] + [_cr_skull(ctx, az, z, lift) for az, z, lift in half[::-1]]
    with mb.bound_to("head"):
        _cr_band(ctx, points, [0.02 if hq else 0.024] * len(points), 0.008, strap, "axis", flat=True)
        for sign in (1, -1):
            x, y, z = at
            with mb.xf(_scrap_facing(ctx, _at(ctx, sign * x, y, z), Vector((sign * facing[0], facing[1], facing[2])))):
                body = [(0.84 * r, -0.036), (r, -0.004), (1.12 * r, 0.004), (1.1 * r, 0.026), (0.8 * r, 0.029)] if hq else [(0.95 * r, -0.036), (1.14 * r, 0.026)]
                mb.lathe(body, m, lambda i, _j: "gold_dark" if hq and i == 0 else "brass", smooth=False)
                mb.lathe([(0.8 * r, 0.018), (0.74 * r, 0.036), (0.38 * r, 0.044)] if hq else [(0.86 * r, 0.018), (0.74 * r, 0.038)], m, (lambda i, _j: glass[i]) if isinstance(glass, tuple) else glass, smooth=False)
        x, y, z = at[0] - r * 0.8, at[1] - 0.012, at[2]
        mb.tube(_at(ctx, -x, y, z), _at(ctx, x, y, z), 0.011 * s, sides=4, color="brass")


def _crew_grin(ctx, cavity, teeth, inside="velvet", tongue=None, gap=0.0):
    """An open smile from (x, top, bottom) stations, corner first and middle last. gap parts the front teeth."""
    mb = ctx.mb

    def mirror(half):
        return [(-x, a, b) for x, a, b in half] + [(x, a, b) for x, a, b in half[::-1] if x]
    with mb.bound_to("head"):
        if ctx.hq:
            _armada_mouth(ctx, mirror(cavity), inside, 0.007)
            if tongue:
                _armada_mouth(ctx, mirror(tongue), "wood_red", 0.009)
            if gap:
                (x1, a1, b1), (_x, a, b) = teeth[-2:]
                for sign in (1, -1):
                    side = [(sign * x, t, u) for x, t, u in teeth[:-1]] + [(sign * gap, a, b)]
                    _armada_mouth(ctx, side if sign < 0 else side[::-1], "eye_white", 0.0115)
            else:
                _armada_mouth(ctx, mirror(teeth), "eye_white", 0.0115)
            return
        for color, y, half in ((inside, -0.176, cavity), ("eye_white", -0.182, teeth)):
            rings = []
            for x, top, low in mirror((half[0], half[-1])) if not half[-1][0] else mirror(half):
                front = y + 0.18 * max(0.0, abs(x) - 0.034)
                rings.append([_at(ctx, x, front, top), _at(ctx, x, front, low), _at(ctx, x, -0.14, low), _at(ctx, x, -0.14, top)])
            mb.loft(rings, color)


def _crew_dot(ctx, x, z, r, color):
    """A freckle: a closed, very low stud on the skin at head-relative (x, z)."""
    p = _on_head(ctx, _face_az(ctx, x, z), z, 0.0)
    out = p - ctx.centre
    with ctx.mb.bound_to("head"), ctx.mb.xf(_scrap_facing(ctx, p, Vector((out.x, out.y, out.z * 0.83)))):
        ctx.mb.lathe([(r, -0.005), (r * 0.7, 0.0035)], 3, color, smooth=False)


def _crew_smudge(ctx, x, z, wide, tall, color, spin=0.0, lift=0.005):
    """A ragged smear of soot following the skin, centred on head-relative (x, z)."""
    reach = (1.0, 0.62, 0.95, 0.7, 1.05, 0.6, 0.9) if ctx.hq else (1.0, 0.65, 0.95, 0.7, 0.9)
    rings = []
    for f, h in ((1.0, -0.004), (0.82, lift if ctx.hq else lift + 0.003)):
        ring = []
        for k, u in enumerate(reach):
            a = spin + 2 * math.pi * k / len(reach)
            px, pz = x + math.cos(a) * u * wide * f, z + math.sin(a) * u * tall * f
            ring.append(_on_head(ctx, _face_az(ctx, px, pz), pz, h))
        rings.append(ring)
    with ctx.mb.bound_to("head"):
        ctx.mb.loft(rings, color)


# ---- Mirren ----------------------------------------------------------------------------------------------
def _mirren_hair(ctx):
    """Mirren's hair, from her portrait: a big, wild mass of copper-red curls, widest beside her cheeks, tumbling past her
    shoulders behind and furthest on her right, with loose curls on her forehead and round her right ear. A solid layer
    underneath covers the scalp and nape."""
    import character_styles as cs
    mb, hq = ctx.mb, ctx.hq
    tones = ("hair_red", "rust", "wood_red")
    first = len(mb.verts)

    def at(az, phi, lift, w=0.0):
        """On the outside of the mass: phi is 0 on top, 90 at its widest, and carries straight on down below that."""
        a, f = math.radians(az), math.radians(phi)
        r, z = (math.sin(f), 0.265 * math.cos(f)) if phi < 90 else (1 - 0.1 * ((phi - 90) / 50) ** 2, -0.27 * (f - math.pi / 2))
        deep = 0.205 if math.cos(a) > 0 else 0.245
        return (0.288 + lift) * r * math.sin(a), 0.045 - (deep + lift) * r * math.cos(a), 0.04 + z + lift * max(0.0, math.cos(f)), w

    def curl(az, phi, size, turn, w, flick):
        """A fat lock that swings out to one side, back across, and hooks up at its tip."""
        run = []
        for u, v, h, k in ((0.0, 0.0, -0.03, 0.6), (0.3, 0.28, 0.004, 1.05), (0.18, 0.7, 0.014, 1.12), (-0.18, 1.0, 0.012, 0.85), (-0.38, 0.86, 0.006, 0.2)):
            f = phi + math.degrees(v * size / 0.27)
            h += 0.045 * flick * max(0.0, v - 0.6) / 0.4
            run.append(at(az + turn * math.degrees(u * size / (0.27 * max(0.35, math.sin(math.radians(min(f, 90)))))), f, h, k * w))
        return run

    # The solid layer: up to a hairline round her face, open round her right ear.
    hem = [(-150, -0.13), (-118, -0.05), (-104, 0.05), (-86, 0.06), (-70, 0.0), (-62, 0.05), (-46, 0.115), (-22, 0.15), (0, 0.156), (24, 0.15), (46, 0.115), (59, 0.055), (68, -0.06), (84, -0.12), (116, -0.13), (150, -0.133), (180, -0.133)]
    if not hq:
        hem = [(-140, -0.12), (-108, 0.0), (-68, 0.03), (-42, 0.125), (0, 0.15), (42, 0.125), (62, 0.02), (76, -0.1), (120, -0.12), (180, -0.12)]

    def lift(az, u):
        side = max(0.0, min(1.0, (abs(az) - 40) / 45))
        return 0.012 + 0.036 * side * (1 - u) + (0.03 + 0.036 * max(side, u) + 0.02 * side * (1 - u)) * math.sin(u * math.pi / 2)
    _groom_scalp(ctx, hem, lift, "wood_red" if hq else "hair_red")
    turns = (84, 108, 136, 165, 195, 224, 248) if hq else (86, 124, 162, 200, 246)
    drop = (0.05, 0.02, 0.0, -0.02, -0.01, 0.0, 0.02) if hq else (0.04, 0.01, -0.02, 0.0, 0.02)
    _hair_fall(ctx, turns, ((0.24, 0.21, 0.045, 0.02), (0.268, 0.238, 0.045, -0.11), (0.266, 0.242, 0.045, -0.21), (0.225, 0.212, 0.05, -0.31)) if hq else ((0.24, 0.21, 0.045, 0.02), (0.272, 0.245, 0.045, -0.14), (0.23, 0.215, 0.05, -0.31)), 0.06, "wood_red" if hq else "hair_red", hem=drop)

    # (azimuth, phi, size, which way it swings, half-width, streak, in LQ too). Uneven on purpose.
    curls = [
        (28, 10, 0.17, 1, 0.056, 1, True), (-40, 16, 0.17, -1, 0.056, 0, False), (180, 10, 0.19, 1, 0.07, 1, False),
        (58, 42, 0.18, 1, 0.056, 0, True), (-60, 46, 0.17, -1, 0.056, 1, True), (96, 38, 0.19, -1, 0.06, 1, False), (-98, 40, 0.18, 1, 0.062, 0, False), (138, 44, 0.19, 1, 0.064, 0, True), (-142, 44, 0.19, -1, 0.064, 1, True), (178, 40, 0.19, 1, 0.064, 0, False),
        (72, 72, 0.18, 1, 0.056, 1, True), (108, 76, 0.19, 1, 0.062, 0, False), (-114, 74, 0.18, -1, 0.06, 1, True), (146, 78, 0.19, -1, 0.066, 1, False), (-150, 78, 0.19, 1, 0.066, 0, False), (180, 76, 0.19, 1, 0.066, 1, True),
        (80, 104, 0.18, -1, 0.054, 0, False), (-116, 104, 0.19, 1, 0.06, 0, False), (122, 110, 0.2, 1, 0.07, 1, True), (178, 110, 0.2, -1, 0.074, 0, False),
        (-112, 134, 0.2, -1, 0.06, 1, True), (138, 140, 0.18, 1, 0.062, 0, False), (-146, 140, 0.19, 1, 0.062, 0, True), (178, 144, 0.18, -1, 0.064, 1, False),
    ]
    with mb.bound_to("head"):
        for az, phi, size, turn, w, streak, low_too in curls:
            if not hq and low_too:  # Round clumps: too few triangles for real curls, but the same lumpy outline.
                x, y, z, _w = at(az + turn * 6, phi + 20, -0.026 - 0.03 * (phi < 20))
                with mb.xf(Matrix.Translation(_at(ctx, x, y, z)) @ Matrix.Rotation(math.radians(az * 2.3), 4, "Z") @ Matrix.Rotation(0.5 * turn, 4, "X")):
                    mb.sphere((0, 0, 0), (w * 1.75 * ctx.s, w * 1.6 * ctx.s, w * 1.85 * ctx.s), 5, 3, tones[1] if streak else tones[0])
            elif hq:
                _vane_lock(ctx, curl(az, phi, size, turn, w * 1.2, streak), 5, 0.052, streak, turn, 1.25, tones)
        loose = [
            # One curl between the lenses, one at each temple, and one down each cheek.
            ([(0.0, -0.165, 0.175, 0.014), (0.034, -0.202, 0.142, 0.022), (0.034, -0.21, 0.106, 0.022), (0.0, -0.21, 0.09, 0.017), (-0.012, -0.21, 0.112, 0.003)], 1, 1, True),
            ([(0.098, -0.13, 0.165, 0.02), (0.146, -0.138, 0.142, 0.032), (0.182, -0.106, 0.088, 0.032), (0.17, -0.12, 0.044, 0.022), (0.148, -0.14, 0.066, 0.003)], 1, 1, True),
            ([(-0.095, -0.13, 0.165, 0.02), (-0.138, -0.142, 0.15, 0.03), (-0.18, -0.108, 0.1, 0.03), (-0.176, -0.112, 0.056, 0.022), (-0.15, -0.138, 0.072, 0.003)], 0, -1, True),
            ([(0.186, -0.07, 0.07, 0.02), (0.222, -0.066, -0.01, 0.036), (0.202, -0.1, -0.085, 0.034), (0.216, -0.092, -0.155, 0.028), (0.246, -0.08, -0.128, 0.003)], 0, 1, True),
            ([(-0.178, -0.085, 0.07, 0.014), (-0.202, -0.08, 0.0, 0.021), (-0.188, -0.1, -0.075, 0.021), (-0.198, -0.095, -0.14, 0.017), (-0.218, -0.086, -0.12, 0.003)], 0, -1, hq)]
        for run, streak, lit, low_too in loose:
            if low_too:
                _vane_lock(ctx, run, 6 if hq else 4 if run[1][3] < 0.03 else 3, 0.016, streak, lit, 1.15, tones)
        _cr_ear(ctx, -1)
    cs._rebind(mb, first, lambda p: "chest" if p.z < ctx.centre.z - 0.2 * ctx.s else None)


def _mirren_face(ctx, soot=True):
    """Mirren's laughing face: a wide, open grin, freckles, and gun soot on her cheeks and forehead
    unless soot is False."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _crew_grin(ctx, ((0.079, -0.058, -0.067), (0.046, -0.076, -0.128), (0.0, -0.082, -0.152)), ((0.068, -0.0645, -0.0735), (0.044, -0.0775, -0.1), (0.0, -0.083, -0.11)) if hq else ((0.064, -0.062, -0.072), (0.034, -0.08, -0.104)), "velvet", ((0.03, -0.128, -0.137), (0.0, -0.124, -0.146)))
    _vane_eyes(ctx, brow=((0.028, -0.193, 0.086), (0.13, -0.166, 0.092), 0.014))
    with mb.bound_to("head"):
        _crew_nose(ctx)
    for x, z, wide, tall, spin in ((-0.108, -0.036, 0.034, 0.02, 0.5), (0.124, -0.03, 0.027, 0.021, -0.4), (-0.056, 0.126, 0.026, 0.012, 0.3), (-0.088, -0.112, 0.018, 0.024, 0.9))[:(4 if hq else 1) if soot else 0]:
        _crew_smudge(ctx, x, z, wide, tall, "rock", spin)
    if hq:
        for x, z in ((0.046, -0.012), (0.068, -0.026), (0.088, -0.01), (0.054, -0.04), (0.016, 0.006), (-0.046, -0.012), (-0.066, -0.026), (-0.05, -0.04)):
            _crew_dot(ctx, x, z, 0.0055, "skin_mid")
        with mb.bound_to("head"):
            for sign in (1, -1):  # The creases of the grin.
                mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in ((0.062, -0.036), (0.09, -0.055), (0.095, -0.086))], [0.001 * s, 0.0035 * s, 0.001 * s], 3, "skin_mid")


def gale_gunner(ctx):
    """Mirren, the laughing master gunner of the old crew, from her portrait: a huge mass of copper-red curls, brass
    goggles with grey-green lenses pushed up into it, a wide open grin, freckles and gun soot. A cream work shirt with an
    open, pointed collar and rolled sleeves, a brown leather vest under buckled shoulder straps, a powder horn and shot
    pouch at the belt, dark work trousers and cuffed leather sea boots."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    mb.plain = {"canvas", "canvas_dark", "leather", "leather_dark", "hair_red", "rust", "wood_red", "rock"}
    _mirren_hair(ctx)
    _mirren_face(ctx)
    _crew_goggles(ctx, (0.073, -0.158, 0.186), (0.2, -1, 0.36), 0.054, ("iron_light", "glass") if hq else "iron_light", "leather_dark", ((36, 0.16, 0.045), (56, 0.13, 0.064), (74, 0.105, 0.06), (92, 0.09, 0.02), (180, 0.05, 0.0)) if hq else ((36, 0.16, 0.05), (74, 0.105, 0.07), (180, 0.05, 0.0)))

    # ---- the vest over an open-necked shirt, and the harness straps over both.
    vest = _crew_waistcoat(ctx, (("spine", ((0.226, 0.166, 0, 0.945, 26), (0.252, 0.176, 0, 1.1, 22))), ("chest", ((0.25, 0.174, 0, 1.085, 22), (0.314, 0.186, 0, 1.27, 25), (0.208, 0.143, 0, 1.337, 34)))), "leather", "leather_dark")
    with mb.bound_to("chest"):
        _hug_panel(ctx, lambda x, z: _body_y(ctx, _BASE_CHEST, x, z), ((1.35, -0.066, 0.066), (1.29, -0.045, 0.045), (1.205, -0.006, 0.006)), hero.skin)
    _crew_shirt_collar(ctx, "canvas", "canvas_dark")
    for sign in (1, -1):
        strap = _crew_strap(ctx, vest, sign * 0.148, 0.027, "leather_dark")
        with mb.bound_to("chest"):
            at = strap[1] if hq else strap[0].lerp(strap[1], 0.5)
            if hq:
                _cr_buckle(ctx, at + Vector((0, -0.01 * s, 0)), 0, 0.082, 0.07, "brass", "leather_dark")
            else:
                mb.box(tuple(at + Vector((0, -0.01 * s, 0))), (0.076 * s, 0.03 * s, 0.056 * s), "brass")

    # ---- sleeves rolled above the elbow.
    for side in ("L", "R"):
        rows = ((0.066, 0.2), (0.08, 0.21), (0.076, 0.286)) if hq else ((0.084, 0.2), (0.084, 0.285))
        _scrap_cloth(ctx, f"upper_arm.{side}", rows, "canvas", sides=8 if hq else 5)
        if hq:
            with mb.bound_to(f"upper_arm.{side}"):
                mb.sphere(ctx.joints[f"upper_arm.{side}"][0], 0.072 * s, 8, 3, "canvas")

    # ---- dark leather belt with brass buckle, powder horn, and shot pouch.
    with mb.bound_to("hips"):
        mb.box((0.0, -0.19 * g * s, 0.89 * s), (0.072 * s, 0.03 * s, 0.06 * s), "brass")
        horn = [
            Vector((-0.16 * w * s, -0.18 * g * s, 0.91 * s)),
            Vector((-0.08 * w * s, -0.205 * g * s, 0.86 * s)),
            Vector((0.01 * w * s, -0.205 * g * s, 0.84 * s)),
        ]
        if hq:
            mb.path(horn, [0.024 * s, 0.018 * s, 0.006 * s], 5, "parchment")
            mb.sphere(horn[0], 0.026 * s, 5, 3, "brass", smooth=False)
        bag = Vector((0.23 * w * s, -0.04 * s, 0.81 * s))
        mb.box(tuple(bag), (0.065 * s, 0.105 * s, 0.105 * s), "canvas_dark")
        if hq:
            mb.box(tuple(bag + Vector((0, 0, 0.045)) * s), (0.07 * s, 0.11 * s, 0.03 * s), "leather_dark")

    if hq:
        _boot_cuffs(ctx, "leather", flare=1.12)


# ---- Odessa, keeper of the Lift-Core -----------------------------------------------------------------------
def _odessa_hair(ctx):
    """Odessa's grey hair: drawn back in combed strands from a clear hairline, over the tops of her ears, into a big
    round bun high on the back of her head, with two steel tools stuck through it for hairpins."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    line = ((0, 0.142), (24, 0.136), (44, 0.108), (60, 0.055), (72, 0.01), (84, 0.026), (98, 0.026), (112, -0.045), (138, -0.1), (180, -0.122))
    pole = Vector((0, 0.42, 0.907)).normalized()
    n = 22 if hq else 10
    stations = ((0.0, -0.014), (0.015, 0.012), (0.28, 0.026), (0.6, 0.03), (0.92, 0.03)) if hq else ((0.0, -0.012), (0.03, 0.012), (0.5, 0.034), (0.92, 0.03))
    rings = []
    for i, (t, lift) in enumerate(stations):
        ring = []
        for k in range(n):
            az = 360 * k / n
            turn = min(az, 360 - az)
            (a0, z0), (a1, z1) = next((p, q) for p, q in zip(line, line[1:]) if turn <= q[0])
            z = z0 + (z1 - z0) * (turn - a0) / (a1 - a0)
            r = math.sqrt(1 - (z / 0.22) ** 2)
            u = Vector((r * math.sin(math.radians(az)), -r * math.cos(math.radians(az)), z / 0.22)).slerp(pole, t)
            normal = Vector((u.x / 0.2, u.y / 0.2, u.z / 0.22)).normalized()
            comb = (0.006 if k % 2 else -0.004) if hq and i > 1 else 0.0
            ring.append(_at(ctx, *(Vector((u.x * 0.2, u.y * 0.2, u.z * 0.22)) + normal * (lift + comb))))
        rings.append(("head", ring))
    tones = ("hair_gray", "rock", "hair_gray", "hair_gray", "rock") if hq else ("hair_gray",)
    cs._rook_solid(mb, rings, lambda _i, j: tones[j % len(tones)] if j < n - 1 else "hair_gray")

    bun = Vector((0, 0.112, 0.262))
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, *bun), (0.114 * s, 0.108 * s, 0.096 * s), 10 if hq else 7, 6 if hq else 4, "hair_gray", smooth=False)
        if hq:  # Coiled strands wound round it.
            for j in range(4):
                run = []
                for polar, turn, wide in ((112, 0, 0.008), (84, 36, 0.024), (54, 78, 0.026), (24, 130, 0.008)):
                    p, a = math.radians(polar), math.radians(90 * j + turn)
                    d = Vector((math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p)))
                    run.append((*(bun + Vector((d.x * 0.114, d.y * 0.108, d.z * 0.096))), wide))
                _cr_strand(ctx, run, 5, 0.012, ("hair_gray", "rock", "hair_gray", "rock")[j], _at(ctx, *bun))
        # The hairpins cross through the bun: a driver with a flat tip, and a socket key.
        r = 0.0105 if hq else 0.013
        for a, b, head in (((-0.175, 0.04, 0.335), (0.16, 0.165, 0.2), 0.015), ((0.16, 0.035, 0.375), (-0.15, 0.17, 0.18), 0.011)):
            a, b = _at(ctx, *a), _at(ctx, *b)
            mb.tube(a, b, r * s, r * 0.7 * s, sides=4, color="steel")
            mb.tube(a + (a - b).normalized() * 0.03 * s, a + (b - a).normalized() * 0.014 * s, head * s, (head if head > 0.012 else r) * s, sides=6 if hq else 4, color="brass")


def _odessa_goggles(ctx):
    """Brass goggles with dark glass, pushed up on the forehead on a leather strap."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        half = ((38, 0.158), (62, 0.128), (92, 0.1), (125, 0.08), (155, 0.068)) if hq else ((36, 0.158), (75, 0.115), (125, 0.08))
        lift = 0.037 if hq else 0.041
        points = [_cr_skull(ctx, -az, z, lift) for az, z in half] + [_cr_skull(ctx, 180, 0.064, lift)] + [_cr_skull(ctx, az, z, lift) for az, z in half[::-1]]
        _cr_band(ctx, points, [0.021] * len(points), 0.008, "leather", flat=True)
        m = 10 if hq else 6
        for sign in (1, -1):
            with mb.xf(_scrap_facing(ctx, _at(ctx, sign * 0.077, -0.142, 0.172), Vector((sign * 0.24, -1, 0.42)))):
                if hq:
                    mb.lathe([(0.05, -0.034), (0.06, -0.022), (0.06, 0.012), (0.068, 0.016), (0.066, 0.032), (0.048, 0.034), (0.045, 0.02)], m, lambda i, _j: "gold_dark" if i in (0, 1) else "brass", smooth=False)
                    mb.lathe([(0.049, 0.012), (0.046, 0.026), (0.024, 0.032)], m, "steel", smooth=False)
                    mb.box((-0.016, 0.016, 0.031), (0.012, 0.02, 0.005), "cloud_shade")
                else:
                    mb.lathe([(0.06, -0.034), (0.067, 0.022)], m, "brass", smooth=False)
                    mb.lathe([(0.05, 0.014), (0.044, 0.032)], m, "steel", smooth=False)
        mb.tube(_at(ctx, -0.024, -0.168, 0.172), _at(ctx, 0.024, -0.168, 0.172), 0.012 * s, sides=4, color="brass")


def _odessa_face(ctx, ears=True):
    """Odessa's face, from her portrait: heavy lids and lined eyes under grey brows, and a set mouth.
    Needs Hero(mouth=False, brow_weight=0.05). ears=False leaves them out, for wearing under a veil."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    skin, line = ctx.hero.skin, "wood_dark"
    _crew_brows(ctx, (0.081, 0.095, 0.077), (0.077, 0.092, 0.077), 0.0145, "hair_gray")
    with mb.bound_to("head"):
        for sign in (1, -1) if ears else ():
            _cr_ear(ctx, sign)
        if not hq:
            mb.box(tuple(_at(ctx, 0, -0.16, -0.106)), (0.078 * s, 0.032 * s, 0.014 * s), "wood_red")
            _crew_nose(ctx)
            for sign in (1, -1):
                mb.box(tuple(_at(ctx, sign * 0.077, -0.19, 0.052)), (0.078 * s, 0.042 * s, 0.018 * s), skin)
            return
        for sign in (1, -1):
            # Heavy upper lids, tired lower ones, and the lines round them.
            mb.loft([[_at(ctx, sign * x, y, top), _at(ctx, sign * x, y - 0.006, low), _at(ctx, sign * x, y + 0.03, low), _at(ctx, sign * x, y + 0.03, top)] for x, y, top, low in ((0.034, -0.188, 0.066, 0.04), (0.077, -0.192, 0.07, 0.0385), (0.114, -0.175, 0.064, 0.034), (0.134, -0.143, 0.058, 0.028))], skin)
            for run, r in ((((0.045, 0.0), (0.082, -0.01), (0.118, 0.002)), 0.0036), (((0.134, 0.034), (0.15, 0.04), (0.165, 0.052)), 0.003), (((0.136, 0.018), (0.152, 0.014), (0.166, 0.016)), 0.003), (((0.048, -0.048), (0.07, -0.075), (0.074, -0.108)), 0.0036)):
                mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in run], [0.001 * s, r * s, 0.001 * s], 3, line)
        mb.sphere(_at(ctx, 0, -0.197, -0.04), (0.042 * s, 0.022 * s, 0.018 * s), 6, 3, skin)
        _armada_mouth(ctx, ((-0.05, -0.108, -0.113), (-0.02, -0.098, -0.119), (0.0, -0.1, -0.124), (0.02, -0.098, -0.119), (0.05, -0.108, -0.113)), "wood_red", 0.007)
        mb.path([_on_skull(ctx, x, z, 0.013) for x, z in ((-0.05, -0.112), (0.0, -0.109), (0.05, -0.112))], [0.002 * s, 0.003 * s, 0.002 * s], 3, "wood_dark")


def _odessa_shirt_and_bib(ctx):
    """Odessa's open-necked work shirt with its folded collar, and bib overalls on buckled leather straps, in her top and
    legs colours. Returns the chest's and the waist's on(az, z, lift)."""
    import character_styles as cs
    mb, hq, s = ctx.mb, ctx.hq, ctx.s
    shirt, denim, skin = ctx.hero.top, ctx.hero.legs, ctx.hero.skin
    up = 0.0 if hq else 0.012
    # ---- the shirt, open at the throat.
    rows = [(0.3, 0.222, 0.21, *[1.045] * 3), (0.325, 0.238, 0.216, *[1.15] * 3), (0.358, 0.226, 0.216, *[1.265] * 3), (0.272, 0.172, 0.18, *[1.35] * 3), (0.115, 0.1, 0.105, *[1.41] * 3)]
    if not hq:
        del rows[1]
    throat = 2 if hq else 1
    on = cs._rook_shell(ctx, "chest", rows, lambda i, az: skin if i > throat and az < 50 or hq and i == throat and az < 20 else shirt)
    waist = [(0.274, 0.21, 0.2, *[0.9] * 3), (0.284, 0.216, 0.204, *[1.0] * 3), (0.306, 0.225, 0.211, *[1.09] * 3)]
    low = cs._rook_shell(ctx, "spine", waist if hq else waist[::2], lambda _i, _az: shirt, "chest")
    _crew_shoulders(ctx, 0.093, shirt)
    # Its collar: standing at the back, with two points folded down in front.
    for sign in (1, -1):
        turned = [(180, 0.13, 1.385, 0.185, 1.435), (125, 0.135, 1.385, 0.195, 1.43), (75, 0.14, 1.375, 0.21, 1.412), (50, 0.142, 1.36, 0.236, 1.368), (27, 0.166, 1.33, 0.25, 1.258)]
        rings = []
        for az, r0, z0, r1, z1 in turned if hq else (turned[0], turned[2], turned[3]):
            a = math.radians(sign * az)
            d = Vector((math.sin(a), -math.cos(a), 0))
            rings.append(("chest", [q * s for q in (d * r0 + Vector((0, 0, z0)), d * r1 + Vector((0, 0, z1 + 0.012)), d * (r1 + 0.006) + Vector((0, 0, z1 - 0.012)), d * r0 + Vector((0, 0, z0 - 0.03)))]))
        cs._rook_solid(mb, rings, shirt)

    # ---- the bib, its pocket, and the straps over her shoulders.
    bib = [("chest", on, 1.205, 31), ("chest", on, 1.095, 36), ("spine", low, 1.02, 41), ("spine", low, 0.92, 50)]
    if not hq:
        del bib[2]
    rings = []
    for bone, face, z, az in bib:
        across = [-az, -az / 2, 0, az / 2, az] if hq else [-az, -22.5, 22.5, az]
        rings.append((bone, [face(a, z, up + 0.014)[0] for a in across] + [face(a, z, -0.008)[0] for a in (az, -az)]))
    cs._rook_solid(mb, rings, denim)
    if hq:
        cs._rook_strip(ctx, [("chest", on(az, 1.198, 0.014)) for az in (-30, -15, 0, 15, 30)], 0.013, 0.01, "leather", "leather", 0.004)
        cs._rook_strip(ctx, [("chest", on(az, 1.115, 0.013)) for az in (-15, 0, 15)], 0.04, 0.01, denim, "wood_dark", 0.005)
        cs._rook_strip(ctx, [("chest", on(az, 1.148, 0.02)) for az in (-16, 0, 16)], 0.011, 0.01, "leather", "leather", 0.004)
    for sign in (1, -1):
        cross = 0.006 if sign > 0 else 0.019
        front = [(27, 1.17, 0.018), (29, 1.235, 0.01), (38, 1.32, 0.008), (90, 1.375, 0.006), (142, 1.32, 0.008), (157, 1.235, 0.008), (180, 1.11, cross)]
        if not hq:
            front = [(az, z, lift + 0.006) for az, z, lift in (front[k] for k in (0, 2, 3, 4, 5, 6))]
        run = [("chest", on(sign * az, z, up + lift)) for az, z, lift in front] + [("spine", low(sign * -152, 0.93, up + 0.012))]
        cs._rook_strip(ctx, run, 0.03 if hq else 0.034, 0.013, "leather", "rust_dark" if hq else "leather", 0.007)
        with mb.bound_to("chest"):
            _cr_buckle(ctx, on(sign * 27.5, 1.192, up + 0.037)[0], 0, 0.094, 0.07, "brass", "leather")
    return on, low


def _odessa_sleeves(ctx):
    """Her shirt sleeves, rolled to the elbow, and heavy leather gloves."""
    shirt = ctx.hero.top
    for side in ("L", "R"):
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.084, 0.222), (0.105, 0.23), (0.1, 0.258), (0.106, 0.265), (0.1, 0.308), (0.076, 0.318)], shirt, (0.222, 0.32, 0.107, 0.103))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.07, 0.146), (0.1, 0.138), (0.093, 0.166), (0.078, 0.215), (0.068, 0.262)], lambda i, _j: "leather_dark" if i == 1 else "leather", (0.142, 0.262, 0.1, 0.08))


def core_keeper(ctx):
    """Odessa, the weary keeper of the Lift-Core, from her portrait: grey hair in a high bun, brass goggles on her
    forehead, a khaki work shirt with the sleeves rolled up, brown bib overalls on buckled leather straps, a coil of
    copper cable over her right shoulder, heavy leather gloves and her belt of pressure gauges."""
    mb, s, hq, g = ctx.mb, ctx.s, ctx.hq, ctx.g
    up = 0.0 if hq else 0.012
    _odessa_face(ctx)
    _odessa_hair(ctx)
    _odessa_goggles(ctx)

    _odessa_shirt_and_bib(ctx)

    # ---- the coil of cable over her right shoulder.
    with mb.bound_to("chest"):
        loops = ((0.15, 0.185, 0.0, 0.012, "rust"), (0.137, 0.2, 0.022, 0.0125, "leather_dark"), (0.152, 0.168, 0.044, 0.012, "rust")) if hq else ((0.15, 0.19, 0.0, 0.02, "rust"), (0.142, 0.18, 0.045, 0.02, "leather_dark"))
        m = 11 if hq else 7
        for k, (rx, ry, lift, r, color) in enumerate(loops):
            points = []
            for i in range(m + 1):
                a = 2 * math.pi * i / m + 0.4
                x, y = 0.24 + rx * math.cos(a), 0.005 + ry * math.sin(a) + 0.008 * (k - 1)
                points.append(Vector((-x, y, 1.4 - 0.42 * max(0.0, x - 0.13) - 1.1 * y * y + lift)) * s)
            mb.path(points, [r * s] * (m + 1), 4 if hq else 3, color)

    # ---- sleeves rolled to the elbow, and heavy gloves.
    _odessa_sleeves(ctx)

    # ---- the belt of pressure gauges.
    _crew_belt(ctx, 0.29, 0.238, 0.224, 0.865, 0.94, "leather_dark")
    with mb.bound_to("hips"):
        for az, r in ((-30, 0.045), (4, 0.034), (34, 0.047)) if hq else ((-26, 0.05), (26, 0.05)):
            a = math.radians(az)
            at = Vector((0.29 * math.sin(a), -0.238 * math.cos(a), 0.9)) * s
            out = Vector((math.sin(a) / 0.29, -math.cos(a) / 0.238, 0)).normalized()
            with mb.xf(_scrap_facing(ctx, at, out)):
                m = 8 if hq else 5
                mb.lathe([(r, -0.012), (r, 0.024 + up), (r * 0.85, 0.032 + up)], m, "brass", smooth=False)
                mb.lathe([(r * 0.78, 0.02 + up), (r * 0.74, 0.037 + up)], m, "enamel", smooth=False)
                if hq:
                    mb.box((r * 0.2, r * 0.16, 0.038), (r * 0.62, 0.007, 0.005), "gem_red")

    # ---- overalls into engine-room boots.
    _boot_cuffs(ctx, "leather", flare=1.2)
    if hq:
        for side in ("L", "R"):
            hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
            with mb.bound_to(f"thigh.{side}"):
                at = hip.lerp(knee, 0.72)
                mb.box(tuple(at + Vector((0, -0.08 * g * s * ctx.hero.leg_bulk, 0))), (0.105 * s, 0.024 * s, 0.12 * s), "leather")



# ---- Tobin, the old helmsman -------------------------------------------------------------------------------
def _tobin_face(ctx):
    """Tobin's face, from his portrait: kind eyes with crow's feet under level grey brows, a big neat handlebar
    moustache over a slight smile, and grey hair at the temples. Needs Hero(mouth=False, brow_weight=0.05)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    gray, pale, line = "hair_gray", "hair_white", "skin_mid"
    _crew_brows(ctx, (0.084, 0.096, 0.079), (0.084, 0.096, 0.079), 0.0155, "silver" if hq else gray)
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.044, -0.004), (0.207 * s, 0.19 * s, 0.19 * s), 9 if hq else 6, 5 if hq else 3, gray, smooth=False)
        for sign in (1, -1):
            if hq:
                _cr_strand(ctx, [(sign * 0.152, -0.12, 0.13, 0.02), (sign * 0.178, -0.105, 0.06, 0.026), (sign * 0.188, -0.082, 0.0, 0.02), (sign * 0.19, -0.07, -0.05, 0.004)], 4, 0.014, gray)
            else:
                mb.box(tuple(_at(ctx, sign * 0.172, -0.085, 0.04)), (0.03 * s, 0.06 * s, 0.12 * s), gray)
            # The moustache: full under the nose, tapering out to upturned points.
            run = ((0.004, -0.21, -0.069, 0.026), (0.048, -0.214, -0.077, 0.034), (0.098, -0.197, -0.094, 0.028), (0.143, -0.166, -0.084, 0.017), (0.166, -0.148, -0.044, 0.004))
            run = run if hq else ((0.0, -0.205, -0.076, 0.026), (0.055, -0.208, -0.088, 0.036), (0.115, -0.182, -0.098, 0.024), (0.155, -0.155, -0.056, 0.004))
            points = [_at(ctx, sign * x, y, z) for x, y, z, _ in run]
            mb.path(points, [r * s for *_, r in run], 6 if hq else 4, pale, smooth=False)
            if hq:
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.012, -0.213, -0.088), (0.052, -0.216, -0.103), (0.1, -0.198, -0.114), (0.135, -0.172, -0.103))], [0.006 * s, 0.011 * s, 0.009 * s, 0.002 * s], 4, gray)
                for run in (((0.134, 0.036), (0.15, 0.044), (0.166, 0.058)), ((0.137, 0.022), (0.154, 0.02), (0.17, 0.024)), ((0.05, -0.002), (0.082, -0.01), (0.112, -0.002)), ((0.05, -0.04), (0.08, -0.052), (0.1, -0.074))):
                    mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in run], [0.001 * s, 0.0035 * s, 0.001 * s], 3, line)
        if hq:
            _armada_mouth(ctx, ((-0.056, -0.112, -0.116), (-0.028, -0.113, -0.133), (0.0, -0.114, -0.139), (0.028, -0.113, -0.133), (0.056, -0.112, -0.116)), "wood_red", 0.006)
            _armada_mouth(ctx, ((-0.038, -0.114, -0.12), (0.0, -0.115, -0.129), (0.038, -0.114, -0.12)), "eye_white", 0.011)
        else:
            mb.box(tuple(_at(ctx, 0, -0.153, -0.13)), (0.07 * s, 0.03 * s, 0.018 * s), "wood_red")
            _crew_nose(ctx)


def _tobin_hat(ctx):
    """His blue sou'wester: a round, seamed crown; a brim that's narrow and high over the eyes and dips long at the
    back; ear flaps; and a cord tied in a bow under the chin."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    blue, dark = "cloth_blue", "navy"
    n = 18 if hq else 8
    rings = [[] for _ in range(5)]
    for k in range(n):
        az = 2 * math.pi * k / n
        u = (1 - math.cos(az)) / 2  # 0 at the front, 1 at the back.
        d = Vector((math.sin(az), -math.cos(az), 0))
        reach, drop = 0.228 + 0.172 * u, 0.148 - 0.15 * u - 0.05 * u * u
        for ring, r, z in zip(rings, (0.2, 0.222, reach, reach - 0.004, 0.19), (0.17, 0.142 - 0.012 * u, drop, drop - 0.016, 0.128 - 0.02 * u)):
            ring.append(_at(ctx, *(d * r + Vector((0, 0.012, z)))))
    cs._rook_solid(mb, [("head", ring) for ring in rings], lambda i, _j: blue if i < 3 else dark)
    dome = ((0.214, 0.138), (0.212, 0.19), (0.188, 0.252), (0.13, 0.303), (0.05, 0.33)) if hq else ((0.222, 0.138), (0.2, 0.235), (0.1, 0.32))
    m = 16 if hq else 8

    def crown(az, r, z):
        return _at(ctx, r * math.sin(az), 0.012 - r * math.cos(az), z)
    with mb.bound_to("head"):
        cs._rook_solid(mb, [("head", [crown(2 * math.pi * k / m, r, z) for k in range(m)]) for r, z in dome], blue)
        for k in range(8 if hq else 4):  # Welted seams between the panels.
            az = math.radians(45 * k if hq else 45 + 90 * k)
            mb.path([crown(az, r + 0.002, z + 0.002) for r, z in dome], [(0.008 if hq else 0.012) * s] * len(dome), 3, dark)
        if hq:
            mb.sphere(_at(ctx, 0, 0.012, 0.331), (0.03 * s, 0.03 * s, 0.012 * s), 6, 3, dark, smooth=False)
        for sign in (1, -1):
            flap = ((70, -0.01), (80, -0.085), (92, -0.12), (105, -0.1), (118, -0.02)) if hq else ((66, 0.0), (92, -0.125), (118, -0.02))
            lift = 0.027 if hq else 0.034
            columns = [[_cr_skull(ctx, sign * az, top + (low - top) * t, lift) for t, top in ((0.0, 0.13), (0.5, 0.13), (1.0, 0.13))] for az, low in flap]
            _cr_sheet(ctx, columns if sign > 0 else columns[::-1], blue, depth=0.022)
            r = (0.0085 if hq else 0.012) * s
            run = ((0.196, -0.01, -0.11), (0.17, -0.095, -0.13), (0.105, -0.17, -0.152), (0.035, -0.21, -0.172), (0.0, -0.217, -0.178))
            mb.path([_at(ctx, sign * x, y, z) for x, y, z in (run if hq else (run[0], run[2], run[4]))], [r] * (5 if hq else 3), 4 if hq else 3, blue)
            # The bow: a loop and a tail each side of the knot.
            loop = ((0.004, -0.222, -0.18), (0.034, -0.23, -0.158), (0.066, -0.226, -0.166), (0.058, -0.224, -0.19), (0.004, -0.222, -0.184))
            if hq:
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in loop], [r] * 5, 4, blue)
            else:
                _cr_strand(ctx, [(sign * 0.0, -0.222, -0.18, 0.006), (sign * 0.04, -0.23, -0.172, 0.024), (sign * 0.07, -0.226, -0.176, 0.004)], 3, 0.012, blue)
            mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.002, -0.222, -0.184), (0.02, -0.228, -0.22), (0.026, -0.228, -0.262))], [r, r, r * 0.8], 4 if hq else 3, blue)
        mb.sphere(_at(ctx, 0, -0.226, -0.18), (0.015 * s, 0.013 * s, 0.015 * s), 6 if hq else 4, 3, blue, smooth=False)


def old_helmsman(ctx):
    """Tobin, the old helmsman who doesn't trust luck, from his portrait: a blue sou'wester tied under the chin, a big
    white handlebar moustache, and a chunky cream cable-knit sweater with a thick roll-neck, under a long navy
    greatcoat worn wide open. Rolled sea-boots."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    coat, facing, wool, groove = "navy", "cloth_blue", ctx.hero.top, "canvas_dark"
    _tobin_face(ctx)
    _tobin_hat(ctx)

    # ---- the sweater. Under the coat it's coat-coloured, so nothing cream can show through.
    knit = lambda _i, az: wool if az < 60 else coat
    rows = [(0.252, 0.196, 0.178, *[1.045] * 3), (0.272, 0.21, 0.184, *[1.15] * 3), (0.3, 0.2, 0.182, *[1.265] * 3), (0.215, 0.158, 0.155, *[1.345] * 3), (0.12, 0.11, 0.11, *[1.395] * 3)]
    if not hq:
        del rows[1]
    on = cs._rook_shell(ctx, "chest", rows, knit)
    waist = [(0.236, 0.184, 0.17, *[0.9] * 3), (0.24, 0.19, 0.172, *[1.0] * 3), (0.256, 0.199, 0.179, *[1.09] * 3)]
    low = cs._rook_shell(ctx, "spine", waist if hq else waist[::2], knit, "chest")

    def face(z):
        return ("chest", on) if z > 1.07 else ("spine", low)
    # Cables: pairs of thick strands twisting round each other, with a sunk line each side.
    if hq:
        levels = [1.325 - 0.046 * k for k in range(10)]
        for mid, spread in ((0, 5.2), (30, 4.6), (-30, 4.6)):
            for twist in (1, -1):
                points = []
                for k, z in enumerate(levels):
                    bone, at = face(z)
                    swing = math.sin(math.pi * (k + 0.5) / 2) * twist
                    points.append((bone, at(mid + spread * swing, z, 0.007 + 0.007 * (math.cos(math.pi * (k + 0.5) / 2) * twist > 0))))
                rings = []
                for i, (bone, (p, normal)) in enumerate(points):
                    side = (points[min(i + 1, 9)][1][0] - points[max(i - 1, 0)][1][0]).cross(normal).normalized()
                    rings.append((bone, [p + side * 0.0135 * s, p + normal * 0.0125 * s, p - side * 0.0135 * s, p - normal * 0.012 * s]))
                cs._rook_solid(mb, rings, wool)
        for az in (-30, 0, 30):  # Shadow behind each cable.
            run = [(face(z)[0], face(z)[1](az, z, 0.0)) for z in (1.33, 1.265, 1.07, 0.92)]
            cs._rook_strip(ctx, run, 0.036, 0.005, groove, groove, 0.003)
    else:
        for az in (-14, 14):
            run = [(face(z)[0], face(z)[1](az, z, 0.004)) for z in (1.3, 1.1, 0.92)]
            cs._rook_strip(ctx, run, 0.012, 0.012, groove, groove, 0.005)

    # The thick, ribbed roll-neck, and the ribbed hem.
    def ribbed(bone, rows, ribs, deep=1.0):
        rings = []
        for rx, ry, z in rows:
            ring = []
            for k in range(ribs):
                for turn in (-0.33, 0.33) if hq else (0.5,):
                    a = 2 * math.pi * (k + turn) / ribs
                    ring.append(Vector((rx * math.sin(a), -(min(ry, deep) if math.cos(a) < 0 else ry) * math.cos(a), z)) * s)
            rings.append((bone, ring))
        cs._rook_solid(mb, rings, lambda _i, j: coat if deep < 1 and ring[j].y > 0.03 else groove if hq and j % 2 else wool)
    neck = ((0.188, 0.188, 1.338), (0.2, 0.2, 1.372), (0.19, 0.19, 1.404), (0.16, 0.16, 1.41))
    ribbed("chest", neck if hq else ((0.18, 0.18, 1.31), (0.21, 0.21, 1.362), (0.19, 0.19, 1.41)), 13 if hq else 8)
    ribbed("hips", ((0.236, 0.216, 0.8), (0.247, 0.228, 0.815), (0.24, 0.222, 0.94)) if hq else ((0.236, 0.24, 0.805), (0.236, 0.24, 0.935)), 13 if hq else 8, 0.165)

    # ---- the greatcoat, wide open.
    n = 10 if hq else 8
    wall = 0.02 if hq else 0.04
    with mb.bound_to("spine"):
        _cr_wrap(ctx, ((0.268, 0.212, 0.88, 46, 314), (0.29, 0.222, 1.1, 46, 314)), n, wall, coat, facing, fit=False)
        mb.vert_bones[-2 * n:] = ["chest"] * (2 * n)
    with mb.bound_to("chest"):
        _cr_wrap(ctx, ((0.286, 0.22, 1.06, 46, 314), (0.34, 0.226, 1.27, 50, 310), (0.244, 0.182, 1.358, 64, 296), (0.16, 0.14, 1.4, 80, 280)), n, wall, coat, facing, fit=False)
        for sign in (1, -1):
            _cr_wrap(ctx, ((0.215, 0.2, 1.392, 64, 100), (0.36, 0.25, 1.275, 43, 76), (0.302, 0.24, 1.045, 43, 56)), 3 if hq else 2, 0.02, facing, sign=sign, fit=False)
        _cr_wrap(ctx, ((0.215, 0.205, 1.355, 82, 278), (0.268, 0.262, 1.47, 84, 276)), 8 if hq else 5, 0.02, coat, facing, fit=False)
    skirt = ((0.244, 0.19, 0.184, 0.93, False), (0.278, 0.22, 0.216, 0.82, False), (0.322, 0.266, 0.268, 0.56, True), (0.352, 0.296, 0.306, 0.34, True))
    if not hq:
        skirt = [(a + 0.014, b + 0.014, c + 0.014, z, k) for a, b, c, z, k in (skirt[0], skirt[1], skirt[3])]
    _crew_skirt(ctx, skirt, 46, 11 if hq else 7, coat, facing, wall)
    for side in ("L", "R"):
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.064, 0.134), (0.088, 0.14), (0.084, 0.226), (0.062, 0.236)], facing, (0.14, 0.232, 0.092, 0.088))

    # ---- worn sea-boots, their tops rolled down.
    _boot_cuffs(ctx, "leather", flare=1.24)


def _skeleton_body(ctx):
    """Bare bones on the shared rig, in the hero's skin colour: a grinning skull with glowing eyes deep in
    its sockets, a ribcage on a spine, bony arms, hands, legs and feet. Clothes go on as features."""
    mb, q, s, w, hq = ctx.mb, ctx.q, ctx.s, ctx.w, ctx.hq
    hero = ctx.hero
    bone, dark, glow = hero.skin, "eye_dark", hero.iris or "faction_b"
    sides = 5 if hq else 3
    knob = (6, 4) if hq else (4, 3)

    def joint(name, end):
        return Vector(ctx.joints[name][end])

    # ---- skull: cranium, cheekbones and upper jaw, a jaw hanging a little open, teeth, a nose hole.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.015, 0.035), (0.16 * s, 0.175 * s, 0.165 * s), q["head_s"], q["head_r"], bone, smooth=hq)
        mb.box(tuple(_at(ctx, 0, -0.055, -0.085)), (0.2 * s, 0.17 * s, 0.09 * s), bone, top_scale=1.12)
        mb.box(tuple(_at(ctx, 0, -0.07, -0.15)), (0.12 * s, 0.12 * s, 0.04 * s), dark)
        mb.box(tuple(_at(ctx, 0, -0.06, -0.185)), (0.15 * s, 0.15 * s, 0.045 * s), bone, top_scale=1.15)
        for sign in (1, -1):
            mb.tube(_at(ctx, sign * 0.09, 0.0, -0.06), _at(ctx, sign * 0.07, -0.04, -0.18), 0.018 * s, sides=sides, color=bone)
            mb.sphere(_at(ctx, sign * 0.062, -0.128, 0.005), (0.05 * s, 0.032 * s, 0.047 * s), *knob, dark, smooth=False)
            mb.sphere(_at(ctx, sign * 0.062, -0.158, 0.005), (0.018 * s, 0.01 * s, 0.018 * s), *knob, glow, smooth=False)
        mb.plate([_at(ctx, 0, -0.157, -0.03), _at(ctx, 0.026, -0.157, -0.085), _at(ctx, -0.026, -0.157, -0.085)], 0.01 * s, dark)
        if hq:
            for k in range(6):
                x = (k - 2.5) * 0.024
                mb.box(tuple(_at(ctx, x, -0.137, -0.142)), (0.018 * s, 0.012 * s, 0.03 * s), "enamel")
                mb.box(tuple(_at(ctx, x, -0.14, -0.178)), (0.018 * s, 0.012 * s, 0.026 * s), "enamel")
        else:
            mb.box(tuple(_at(ctx, 0, -0.137, -0.15)), (0.13 * s, 0.012 * s, 0.05 * s), "enamel")

    # ---- neck and spine, near the back as a real spine is.
    with mb.bound_to("neck"):
        mb.tube((0, 0.02 * s, 1.3 * s), (0, 0.02 * s, 1.46 * s), 0.028 * s, sides=sides, color=bone)
        if hq:
            for z in (1.35, 1.41):
                mb.tube((0, 0.02 * s, (z - 0.01) * s), (0, 0.02 * s, (z + 0.01) * s), 0.042 * s, sides=sides, color=bone)
    with mb.bound_to("spine"):
        mb.tube((0, 0.06 * s, 0.84 * s), (0, 0.07 * s, 1.1 * s), 0.026 * s, sides=sides, color=bone)
        if hq:
            for z in (0.9, 0.97, 1.04):
                mb.tube((0, 0.065 * s, (z - 0.012) * s), (0, 0.065 * s, (z + 0.012) * s), 0.042 * s, sides=sides, color=bone)
    with mb.bound_to("chest"):
        mb.tube((0, 0.07 * s, 1.08 * s), (0, 0.04 * s, 1.32 * s), 0.026 * s, sides=sides, color=bone)

        # Ribs curve from the spine round each side and droop towards the breastbone.
        rows = [(1.12, 0.175), (1.16, 0.195), (1.2, 0.2), (1.24, 0.195), (1.28, 0.165)] if hq else [(1.13, 0.185), (1.2, 0.2), (1.27, 0.17)]
        arc = (90, 45, 5, -40, -78) if hq else (90, 5, -70)
        for z, rx in rows:
            for sign in (1, -1):
                points = []
                for k, degrees in enumerate(arc):
                    a = math.radians(degrees)
                    t = k / (len(arc) - 1)
                    points.append((sign * rx * w * s * math.cos(a), (-0.02 + 0.115 * math.sin(a)) * s, (z - 0.05 * t) * s))
                mb.path(points, [(0.014 if hq else 0.018) * s] * len(points), 4 if hq else 3, bone)
        mb.box((0, -0.125 * s, 1.19 * s), (0.045 * s, 0.025 * s, 0.17 * s), bone, top_scale=0.8)
        for sign in (1, -1):
            mb.tube((sign * 0.03 * s, -0.1 * s, 1.33 * s), (sign * 0.24 * w * s, 0.0, 1.3 * s), 0.016 * s, sides=sides, color=bone)

    # ---- pelvis, under whatever is worn over it.
    with mb.bound_to("hips"):
        with mb.xf(Matrix.Diagonal((w, 0.7, 1.0, 1.0))):
            mb.lathe([(0.05 * s, 0.8 * s), (0.15 * s, 0.84 * s), (0.18 * s, 0.93 * s)], 8 if hq else 4, bone, smooth=hq)

    # ---- arms and legs.
    for side in ("L", "R"):
        shoulder, elbow = joint(f"upper_arm.{side}", 0), joint(f"upper_arm.{side}", 1)
        wrist, tip = joint(f"lower_arm.{side}", 1), joint(f"hand.{side}", 1)
        with mb.bound_to(f"upper_arm.{side}"):
            mb.tube(shoulder, elbow, 0.026 * s, 0.022 * s, sides=4 if hq else 3, color=bone)
            if hq:
                mb.sphere(shoulder, 0.036 * s, *knob, bone, smooth=False)
        with mb.bound_to(f"lower_arm.{side}"):
            if hq:
                mb.sphere(elbow, 0.03 * s, *knob, bone, smooth=False)
                across = (wrist - elbow).cross(Vector((0, 1, 0))).normalized() * 0.014 * s
                mb.tube(elbow + across, wrist + across, 0.014 * s, 0.012 * s, sides=4, color=bone)
                mb.tube(elbow - across, wrist - across, 0.012 * s, 0.014 * s, sides=4, color=bone)
            else:
                mb.tube(elbow, wrist, 0.02 * s, sides=3, color=bone)
        with mb.bound_to(f"hand.{side}"):
            along = tip - wrist
            palm = wrist + along * 0.35
            mb.box(tuple(palm), (0.05 * s, 0.035 * s, 0.07 * s), bone)
            if hq:
                # Fingers curl forward round whatever the hand holds.
                for k in (-1, 0, 1):
                    base_point = wrist + along * 0.62 + Vector((k * 0.016, 0, 0)) * s
                    middle = base_point + along * 0.3 + Vector((0, -0.025, 0)) * s
                    end = middle + Vector((0, -0.03, 0.02)) * s
                    mb.path([base_point, middle, end], [0.009 * s, 0.008 * s, 0.007 * s], 3, bone)
        hip, knee = joint(f"thigh.{side}", 0), joint(f"thigh.{side}", 1)
        ankle, toe = joint(f"shin.{side}", 1), joint(f"foot.{side}", 1)
        with mb.bound_to(f"thigh.{side}"):
            mb.tube(hip, knee, 0.03 * s, 0.026 * s, sides=4 if hq else 3, color=bone)
        with mb.bound_to(f"shin.{side}"):
            mb.sphere(knee + Vector((0, -0.02, 0)) * s, 0.038 * s, *knob, bone, smooth=False)
            mb.tube(knee, ankle - Vector((0, 0, 0.04)) * s, 0.026 * s, 0.02 * s, sides=4 if hq else 3, color=bone)
            if hq:
                out = Vector((0.025 if side == "L" else -0.025, 0.01, 0)) * s
                mb.tube(knee + out, ankle + out, 0.011 * s, sides=3, color=bone)
        with mb.bound_to(f"foot.{side}"):
            mb.sphere(ankle - Vector((0, 0, 0.03)) * s, 0.034 * s, *knob, bone, smooth=False)
            mb.box((ankle.x, -0.045 * s, 0.04 * s), (0.08 * s, 0.2 * s, 0.08 * s), bone, top_scale=0.7)
            if hq:
                for k in (-1, 0, 1):
                    x = ankle.x + k * 0.025 * s
                    mb.tube((x, -0.15 * s, 0.025 * s), (x, -0.2 * s, 0.015 * s), 0.011 * s, 0.008 * s, sides=3, color=bone)


def cocked_tricorn(ctx, color="faction_c", trim="gold_dark"):
    """A tricorn with its brim cocked up into three walls between three low corners, one over the nose,
    so it reads as a tricorn from the front and not as a round hat."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sides = 18 if hq else 9
    z = ctx.centre.z + 0.12 * s
    inner_low, outer_low, outer_high, inner_high = [], [], [], []
    for j in range(sides):
        a = 2 * math.pi * j / sides - math.pi / 2
        lobe = 1.0 + 0.3 * math.cos(3 * (a + math.pi / 2))
        rise = (0.12 - 0.1 * (lobe - 0.7) / 0.6) * s
        r_out = 0.31 * s * lobe
        c, d = math.cos(a), math.sin(a)
        inner_low.append((0.19 * s * c, 0.19 * s * d, z - 0.01 * s))
        outer_low.append((r_out * c, r_out * d, z + rise - 0.012 * s))
        outer_high.append((r_out * c, r_out * d, z + rise + 0.012 * s))
        inner_high.append((0.19 * s * c, 0.19 * s * d, z + 0.02 * s))
    with mb.bound_to("head"):
        mb.loft([inner_low, outer_low, outer_high, inner_high], color, smooth=False)
        with mb.xf(Matrix.Translation((0, 0, z))):
            mb.lathe([(0.2 * s, -0.01 * s), (0.19 * s, 0.11 * s), (0.11 * s, 0.18 * s)], 12 if hq else 6, color, smooth=hq)
        if hq:
            edge = [(x, y, zz + 0.012 * s) for x, y, zz in outer_high]
            mb.path(edge + edge[:1], [0.01 * s] * (len(edge) + 1), 3, trim)
        mb.box((0, -0.23 * s, z + 0.06 * s), (0.06 * s, 0.02 * s, 0.06 * s), "parchment")


def skeleton_pirate(ctx, coat="velvet", trim="gold_dark", sash_color="canvas_dark"):
    """A dead pirate's rags on a skeleton: a long coat, cut open down the front so the ribs show, with a
    turned-up collar, gilt edging and buttons, and tails torn ragged at the hem. Sleeves end at the elbow
    in wide cuffs over bare forearm bones. Ragged black breeches, a faded sash, bare shins and feet."""
    mb, q, s, w, g, hq = ctx.mb, ctx.q, ctx.s, ctx.w, ctx.g, ctx.hq
    hero = ctx.hero
    n = 10 if hq else 4

    def arc_ring(rx, ry, z, a0, a1, zig=0.0, thick=0.88):
        outer, inner = [], []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            dz = (zig if k % 2 else -zig) * s
            outer.append((rx * s * w * math.cos(a), ry * s * g * math.sin(a), z * s + dz))
            inner.append((rx * thick * s * w * math.cos(a), ry * thick * s * g * math.sin(a), z * s + dz))
        return outer + list(reversed(inner))

    # ---- breeches and sash.
    with mb.bound_to("hips"):
        mb.loft([_body_ring(ctx, 0.19, 0.13, z, q["torso"]) for z in (0.74, 0.94)], hero.legs, smooth=False)
    for side in ("L", "R"):
        hip, knee = Vector(ctx.joints[f"thigh.{side}"][0]), Vector(ctx.joints[f"thigh.{side}"][1])
        hem = hip + (knee - hip) * 0.82
        with mb.bound_to(f"thigh.{side}"):
            mb.tube(hip + Vector((0, 0, 0.04)) * s, hem, 0.095 * s, 0.085 * s, sides=q["limb"], color=hero.legs)
            if hq:
                for k in range(3):
                    a = math.radians(-60 + k * 120)
                    x, y = 0.08 * s * math.cos(a), 0.08 * s * math.sin(a)
                    mb.plate([hem + Vector((x - 0.02 * s, y, 0)), hem + Vector((x + 0.02 * s, y, 0)), hem + Vector((x, y, -0.06 * s))], 0.01 * s, hero.legs)
    sash(ctx, sash_color)

    # ---- the coat: open arcs round the back and sides, tails to the knee.
    front_open = (-48, 228)
    with mb.bound_to("chest"):
        mb.loft([arc_ring(rx, ry, z, *front_open) for rx, ry, z in [(0.25, 0.175, 1.06), (0.315, 0.19, 1.28), (0.17, 0.125, 1.39)]], coat)
        # A collar turned up behind the skull.
        mb.loft([arc_ring(0.17, 0.125, 1.38, 0, 180), arc_ring(0.21, 0.16, 1.52, -10, 190)], coat)
    with mb.bound_to("spine"):
        mb.loft([arc_ring(rx, ry, z, *front_open) for rx, ry, z in [(0.225, 0.165, 0.9), (0.25, 0.175, 1.08)]], coat)
    with mb.bound_to("hips"):
        mb.loft([arc_ring(0.235, 0.17, 0.95, -20, 200), arc_ring(0.27, 0.2, 0.72, -20, 200), arc_ring(0.3, 0.23, 0.44, -20, 200, zig=0.035 if hq else 0.0)], coat)

    # Gilt edging down each side of the opening, and brass buttons.
    edge_rows = [(0.225, 0.165, 0.9), (0.25, 0.175, 1.06), (0.315, 0.19, 1.28), (0.17, 0.125, 1.39)]
    with mb.bound_to("chest"):
        for degrees in front_open:
            a = math.radians(degrees)
            points = [(rx * s * w * math.cos(a), ry * s * g * math.sin(a) - 0.005, z * s) for rx, ry, z in edge_rows]
            mb.path(points, [0.013 * s] * len(points), 4 if hq else 3, trim)
            if hq:
                for z, rx, ry in ((1.0, 0.24, 0.17), (1.1, 0.255, 0.178), (1.2, 0.29, 0.185)):
                    mb.sphere((rx * 0.92 * s * w * math.cos(a), ry * 0.92 * s * g * math.sin(a) - 0.012 * s, z * s), 0.017 * s, 5, 3, "brass", smooth=False)

    # ---- sleeves to the elbow with wide cuffs; the forearm bones show below.
    for side in ("L", "R"):
        shoulder, elbow = Vector(ctx.joints[f"upper_arm.{side}"][0]), Vector(ctx.joints[f"upper_arm.{side}"][1])
        wrist = Vector(ctx.joints[f"lower_arm.{side}"][1])
        down = (elbow - shoulder).normalized()
        with mb.bound_to(f"upper_arm.{side}"):
            mb.tube(shoulder - down * 0.03 * s, elbow, 0.08 * s, 0.072 * s, sides=q["limb"], color=coat)
        with mb.bound_to(f"lower_arm.{side}"):
            cuff = elbow + (wrist - elbow) * 0.4
            mb.tube(elbow, cuff, 0.072 * s, 0.088 * s, sides=q["limb"], color=coat)
            mb.tube(elbow + (wrist - elbow) * 0.3, cuff + (wrist - elbow) * 0.04, 0.09 * s, 0.094 * s, sides=q["limb"], color=trim)


def bomb_suit(ctx):
    """Rook's fireproof bomb suit, pulled on over everything for his Bomb Charge: silver aluminised cloth padded
    thick at the shoulders and arms, quilted bands at the elbows, wrists, waist and knees, a domed silver hood
    with a broad gold visor and a skirt over the shoulders, twin air tanks on his back, silver gauntlets and
    heavy silver boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    suit, band = "silver", "iron_light"
    sides = q["torso"]
    detail = (8, 5) if hq else (6, 3)
    limb = q["limb"]
    for side in ("L", "R"):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        wrist = Vector(ctx.joints[f"lower_arm.{side}"][1])
        along = (wrist - elbow).normalized()
        with mb.bound_to(f"upper_arm.{side}"):
            mb.sphere(shoulder + (elbow - shoulder) * 0.1, 0.185 * s, detail[0], detail[1], suit, smooth=hq)
            mb.sphere(shoulder + (elbow - shoulder) * 0.55, 0.14 * s, detail[0], detail[1], suit, smooth=hq)
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow - along * 0.03 * s, elbow + along * 0.06 * s, 0.1 * s, sides=limb, color=band)
            mb.tube(wrist - along * 0.1 * s, wrist, 0.085 * s, 0.09 * s, sides=limb, color=band)
        hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
        down = (knee - hip).normalized()
        with mb.bound_to(f"shin.{side}"):
            mb.tube(knee - down * 0.04 * s, knee + down * 0.05 * s, 0.11 * s * ctx.hero.leg_bulk, sides=limb, color=band)
    with mb.bound_to("chest"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.27, 0.2, 1.06), (0.34, 0.22, 1.28), (0.18, 0.14, 1.4))], suit, smooth=hq)
        # The hood's skirt over the shoulders.
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.2, 0.16, 1.43), (0.3, 0.22, 1.36), (0.37, 0.25, 1.27))], suit, smooth=hq)
        mb.box((0, -0.222 * g * s, 1.16 * s), (0.05 * s, 0.02 * s, 0.3 * s), band)
        for sign in (1, -1):
            mb.tube((sign * 0.1 * s, 0.24 * g * s, 0.98 * s), (sign * 0.1 * s, 0.24 * g * s, 1.34 * s), 0.075 * s, sides=_q8(hq), color=band)
            mb.sphere((sign * 0.1 * s, 0.24 * g * s, 1.34 * s), 0.075 * s, _q8(hq), 3, band, smooth=hq)
        mb.box((0, 0.2 * g * s, 1.12 * s), (0.3 * s, 0.05 * s, 0.06 * s), "leather_dark")
    with mb.bound_to("spine"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.245, 0.185, 0.9), (0.275, 0.2, 1.1))], suit, smooth=hq)
    with mb.bound_to("hips"):
        mb.lathe([(0.25 * w * s, 0.86 * s), (0.25 * w * s, 0.94 * s)], sides, band, smooth=False)
        mb.box((0, -0.255 * g * s, 0.9 * s), (0.1 * s, 0.03 * s, 0.07 * s), "brass")
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.0, 0.03), (0.265 * s, 0.255 * s, 0.285 * s), q["head_s"], q["head_r"], suit, smooth=hq)
        mb.box(tuple(_at(ctx, 0, -0.232, 0.04)), (0.36 * s, 0.05 * s, 0.21 * s), band)
        mb.box(tuple(_at(ctx, 0, -0.25, 0.04)), (0.31 * s, 0.04 * s, 0.165 * s), "gold", top_scale=0.92)
        if hq:
            mb.box(tuple(_at(ctx, -0.07, -0.272, 0.08)), (0.06 * s, 0.006 * s, 0.03 * s), "cloud")
    _boot_cuffs(ctx, suit)


def _q8(hq):
    return 8 if hq else 5


def hood_drawn(ctx, color="cloth_black"):
    """Sable with her hood pulled forward over her face for the Dagger Dance: a pointed peak hanging over her
    brow and the sides of the cowl brought in, so her face sits in shadow."""
    mb, s = ctx.mb, ctx.s
    with mb.bound_to("head"):
        mb.plate([_at(ctx, -0.17, -0.2, 0.2), _at(ctx, 0.17, -0.2, 0.2), _at(ctx, 0.0, -0.31, 0.06)], 0.03 * s, color)
        mb.plate([_at(ctx, -0.16, -0.18, 0.27), _at(ctx, 0.16, -0.18, 0.27), _at(ctx, 0.0, -0.3, 0.14)], 0.03 * s, color)
        for sign in (1, -1):
            mb.plate([_at(ctx, sign * 0.2, -0.1, 0.22), _at(ctx, sign * 0.15, -0.24, 0.1), _at(ctx, sign * 0.17, -0.2, -0.16), _at(ctx, sign * 0.22, -0.06, -0.2)], 0.025 * s, color)


def _raised_flower(ctx, at, normal, r, back=None):
    """A gold flower in relief: five petals round a darker boss, on a disc of the swatch back names, if any."""
    mb, hq = ctx.mb, ctx.hq
    n = 20 if hq else 10
    with mb.xf(_scrap_facing(ctx, at, normal)):
        if back:
            mb.lathe([(r * 1.22, -0.016), (r * 1.14, 0.004)], 10 if hq else 5, back, smooth=False)
        petals = [r * ((0.6 if hq else 0.8) + (0.4 if hq else 0.2) * abs(math.cos(math.pi * 5 * k / n))) for k in range(n)]
        mb.loft([[(q * size * math.sin(2 * math.pi * k / n), q * size * math.cos(2 * math.pi * k / n), z) for k, q in enumerate(petals)] for size, z in ((1.0, -0.012), (0.8, 0.014))], "gold")
        if hq:
            mb.lathe([(r * 0.36, 0.006), (r * 0.2, 0.026)], 6, "gold_dark", smooth=False)


def _under_belt(ctx):
    """Takes away the plain belt and buckle of the base body, for outfits with their own belt over them."""
    _shed(ctx, ("hips",), lambda q: q.z > 0.862 * ctx.s)


def _filigree(ctx, at, normal, curls, wire=0.0055, n=7, color="gold"):
    """Gold curls lying flat on a surface: (x, y, radius, start in degrees, flip) from a scaled point, x to the viewer's right."""
    with ctx.mb.xf(_scrap_facing(ctx, at, normal)):
        for x, y, r, start, flip in curls:
            run = []
            for k in range(n):
                t = k / (n - 1)
                a, q = math.radians(start) + flip * 2 * math.pi * 1.2 * t, r * (1 - 0.8 * t)
                run.append(Vector((x + q * math.cos(a), y + q * math.sin(a), 0.0)))
            _wire(ctx, run, [wire * (1 - 0.35 * k / (n - 1)) for k in range(n)], color, (0, 0, 1))


# ---- Commodore Hale --------------------------------------------------------------------------------------
_HALE_TONES = ("hair_gray", "hair_white", "rock")


def _hale_cap(ctx):
    """His peaked cap: a wide, soft navy crown standing up at the front, a gold braid with a button at each end, a black
    peak, and the badge: an anchor in a laurel wreath under a crown."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 16 if hq else 8
    rows = [(0.209, 0.0, 0.148, 0.0), (0.213, 0.002, 0.206, 0.006), (0.292, 0.022, 0.276, 0.066), (0.304, 0.026, 0.306, 0.07), (0.28, 0.026, 0.342, 0.072), (0.15, 0.03, 0.356, 0.054)]
    rows = rows if hq else [rows[i] for i in (0, 1, 3, 4)]
    mb.loft([[_at(ctx, r * math.sin(a), back - r * math.cos(a), z + tilt * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))] for r, back, z, tilt in rows], lambda i, _j: "storm_dark" if i == 0 else "navy", smooth=False)
    _armada_peak(ctx, 0.208, 0.166, 0.108, 0.02)
    turns = (-88, -58, -29, 0, 29, 58, 88) if hq else (-84, -42, 0, 42, 84)
    lift = 0.216 if hq else 0.222
    _armada_cord(ctx, [_at(ctx, lift * math.sin(math.radians(az)), -lift * math.cos(math.radians(az)), 0.186) for az in turns], 0.0145 if hq else 0.02, 15)
    for sign in (1, -1) if hq else ():
        _cassian_button(ctx, _at(ctx, sign * 0.217, 0.0, 0.186), (sign, 0, 0), 0.021)

    with mb.xf(_scrap_facing(ctx, _at(ctx, 0, -0.262, 0.292), (0, -1, -0.42))):
        if hq:
            with mb.xf(Matrix.Diagonal((1, 1.12, 1, 1))):
                mb.lathe([(0.05, -0.016), (0.046, 0.006)], 10, "cloth_black", smooth=False)
            for sign in (1, -1):  # The wreath: two sprays of leaves, meeting at the bottom.
                spray = [Vector((sign * 0.058 * math.sin(math.radians(a)), -0.066 * math.cos(math.radians(a)), 0.006)) for a in (-4, 28, 56, 84, 112, 138)]
                mb.path(spray, [0.008, 0.016, 0.0105, 0.0165, 0.0105, 0.004], 4, "gold")
            # The anchor.
            mb.box((0, 0.0, 0.012), (0.012, 0.074, 0.012), "gold")
            mb.box((0, 0.02, 0.013), (0.042, 0.01, 0.012), "gold")
            mb.path([(x, y, 0.012) for x, y in ((-0.032, -0.012), (-0.022, -0.032), (0, -0.04), (0.022, -0.032), (0.032, -0.012))], [0.003, 0.007, 0.008, 0.007, 0.003], 4, "gold")
            # The crown over it.
            mb.box((0, 0.062, 0.006), (0.056, 0.013, 0.024), "gold_dark")
            mb.loft([[(x, y, z) for x, y in ((-0.026, 0.066), (0.026, 0.066), (0.036, 0.094), (0.016, 0.084), (0, 0.102), (-0.016, 0.084), (-0.036, 0.094))] for z in (-0.004, 0.014)], "gold")
        else:
            with mb.xf(Matrix.Diagonal((1, 1.1, 1, 1))):
                mb.lathe([(0.074, -0.02), (0.07, 0.012)], 8, "gold", smooth=False)
                mb.lathe([(0.048, 0.0), (0.046, 0.017)], 6, "cloth_black", smooth=False)
            mb.box((0, 0, 0.018), (0.02, 0.072, 0.018), "gold")
            mb.loft([[(x, y, z) for x, y in ((-0.038, -0.01), (-0.034, -0.03), (0, -0.044), (0.034, -0.03), (0.038, -0.01), (0, -0.026))] for z in (0.008, 0.027)], "gold")
            mb.loft([[(x, y, z) for x, y in ((-0.032, 0.07), (0.032, 0.07), (0.046, 0.112), (0, 0.096), (-0.046, 0.112))] for z in (-0.02, 0.016)], "gold")


def _hale_head(ctx):
    """His face, from his portrait: a heavy frown over pale eyes, a grey handlebar moustache, full mutton chops that stop
    short of a clean-shaven chin, and grey hair down to the nape below the cap."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = _HALE_TONES if hq else ("hair_gray", "hair_white", "hair_gray")
    _armada_hair(ctx, low=-0.175)
    for sign in (1, -1):
        _cr_ear(ctx, sign)
    _crew_nose(ctx)
    _vane_eyes(ctx, brow=((0.022, -0.198, 0.066), (0.134, -0.168, 0.1), 0.021))

    def p(az, z, lift, w):
        return _groom_side(ctx, az, z, lift, w)
    locks = [([p(180 + az, 0.105, 0.012, 0.03), p(180 + az * 1.02, 0.0, 0.034, 0.05), p(180 + az * 1.05, -0.095, 0.03, 0.044), p(180 + az * 1.14, -0.165 + 0.016 * lit, 0.022, 0.004)], lit, 1 if az >= 0 else -1, low_too)
             for az, lit, low_too in ((-70, 0, True), (-50, 0, False), (-30, 1, False), (-10, 0, True), (11, 0, False), (31, 0, True), (51, 1, False), (71, 0, False))]
    for sign in (1, -1):
        # The chops: a full layer down the cheek, then locks sweeping forward over it to ragged ends.
        columns = ((88, 0.12, -0.07), (77, 0.145, -0.115), (66, 0.01, -0.145), (55, -0.05, -0.15), (45, -0.088, -0.13)) if hq else ((88, 0.13, -0.08), (70, 0.14, -0.145), (45, -0.075, -0.135))
        _cr_sheet(ctx, [[_cr_skull(ctx, sign * az, top + (low - top) * t, 0.015 if hq else 0.03) for t in ((0, 0.5, 1) if hq else (0, 1))] for az, top, low in columns], tones[2], 0.03)
        locks += [
            ([p(sign * 80, 0.15, 0.008, 0.018), p(sign * 77, 0.045, 0.02, 0.026), p(sign * 67, -0.045, 0.027, 0.03), p(sign * 54, -0.095, 0.024, 0.024), p(sign * 41, -0.112, 0.018, 0.004)], 0, -sign, True),
            ([p(sign * 88, 0.04, 0.012, 0.016), p(sign * 81, -0.035, 0.026, 0.03), p(sign * 69, -0.1, 0.03, 0.032), p(sign * 51, -0.146, 0.02, 0.004)], 1, -sign, True),
            ([p(sign * 93, -0.05, 0.014, 0.018), p(sign * 86, -0.1, 0.028, 0.03), p(sign * 72, -0.148, 0.026, 0.026), p(sign * 60, -0.182, 0.02, 0.004)], 0, -sign, hq)]
    _wound_locks(ctx, locks, tones, 0.018, 1.25)
    for sign in (1, -1):
        curl = [(sign * 0.001, -0.216, -0.062, 0.015), (sign * 0.042, -0.223, -0.07, 0.027), (sign * 0.09, -0.199, -0.092, 0.024), (sign * 0.13, -0.17, -0.094, 0.016), (sign * 0.155, -0.156, -0.068, 0.011), (sign * 0.147, -0.164, -0.038, 0.004)]
        _vane_lock(ctx, curl if hq else [curl[i] for i in (0, 1, 3, 5)], 8 if hq else 4, 0.021, 1, sign, 1.3, tones)
    if hq:
        _armada_brows(ctx, (0.066, 0.092, 0.1), (0.066, 0.092, 0.1), 0.0185, "hair_gray")
        _closed_lips(ctx, ((-0.042, -0.126, -0.131), (0.0, -0.117, -0.134), (0.042, -0.126, -0.131)), ((-0.046, -0.131), (-0.02, -0.123), (0.02, -0.123), (0.046, -0.131)), "skin_mid")
        for sign in (1, -1):  # The furrow between his brows, the bags under his eyes and the lines down his cheeks.
            for line in (((0.011, 0.07), (0.016, 0.088), (0.013, 0.108)), ((0.042, -0.01), (0.08, -0.017), (0.116, -0.008)), ((0.034, -0.03), (0.064, -0.044), (0.084, -0.068))):
                mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in line], [0.0012 * s, 0.0038 * s, 0.0012 * s], 3, "skin_mid")


def drill_commodore(ctx):
    """Commodore Hale, who wrote the Armada's gun drills and signed Rook's court-martial: tall and rigid as a ramrod, an
    old man who has never once been wrong in his own opinion. From his portrait: a peaked cap with the anchor and wreath
    polished to a mirror, grey mutton chops and a handlebar moustache, and a buttoned navy tailcoat with a tall gold-edged
    collar and heavy fringed epaulettes. The red drill book, page forty marked, hangs from his belt."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    mb.plain = set(mb.plain) | {"navy", "gold", "gold_dark", "enamel", "cloth_black", "storm_dark", "hair_gray", "hair_white", "rock", "leather_dark", "gem_red"}
    _shed(ctx, ("chest", "spine"))
    _under_belt(ctx)
    _shed(ctx, ("head",), _under_hair(ctx))

    # ---- The coat, closed, with one edge lapped over to his right under two rows of buttons.
    chest = [(0.214, 0.178, 1.045), (0.25, 0.2, 1.17), (0.276, 0.19, 1.27), (0.254, 0.15, 1.33), (0.12, 0.112, 1.392)]
    upper = _armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], "navy")
    lower = _armada_shell(ctx, "spine", [(0.2, 0.172, 0.9), (0.217, 0.181, 1.11)], "navy")

    def on(az, z, lift=0.0):
        return (upper if z >= 1.09 else lower)(az, z, lift)
    first = len(mb.verts)
    edge = ((3, 1.388), (1, 1.335), (-9, 1.305), (-24, 1.288), (-31, 1.262), (-30, 1.17), (-27, 1.091), (-26, 1.03), (-24, 0.93)) if hq else ((2, 1.388), (0, 1.32), (-29, 1.272), (-27, 1.095), (-24, 0.93))
    with mb.bound_to("chest"):
        _syndicate_piping(ctx, [on(az, z, 0.005 if hq else 0.01)[0] for az, z in edge], 0.0115, "gold")
    cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")
    for z, az in ((1.235, 19), (1.15, 18), (1.055, 17), (0.98, 16)) if hq else ((1.22, 19), (1.12, 18), (1.0, 17)):
        for sign in (1, -1):
            at, out = on(sign * az, z, 0.004)
            with mb.bound_to("chest" if z > 1.09 else "spine"):
                if hq:
                    _cassian_button(ctx, at, out, 0.019)
                else:
                    with mb.xf(_scrap_facing(ctx, at, out)):
                        mb.box((0, 0, 0.008), (0.042, 0.042, 0.03), "gold")
    _armada_collar(ctx, (0.142, 1.362), (0.192, 1.458), 6, "navy", "gold", "storm_dark", 0.034, None if hq else 5)
    for sign in (1, -1):
        cs._fringed_epaulette(ctx, sign)
        with mb.bound_to("chest"):  # The board, up to a button by the collar.
            up = Vector((sign * 0.34, 0, 1)).normalized()
            _armada_strap(ctx, [(Vector((sign * x, 0, z)) * s, up) for x, z in ((0.15, 1.402), (0.25, 1.366))], [0.036, 0.05], 0.022, "gold", "gold_dark", 0.011)
            if hq:
                _cassian_button(ctx, Vector((sign * 0.172, 0, 1.42)) * s, up, 0.016)
    with mb.bound_to("chest"):  # Three medal ribbons.
        at, out = on(48, 1.2, 0.004 if hq else 0.012)
        with mb.xf(_scrap_facing(ctx, at, (out.x, out.y, 0))):
            if hq:
                mb.box((0, 0, 0), (0.1, 0.044, 0.018), "cloth_black")
            for k, color in enumerate(("gem_red", "enamel", "gem_blue")):
                mb.box((-0.03 + 0.03 * k, 0, 0.01), (0.026, 0.03, 0.014), color)

    # ---- The tails, cut away over white breeches, and a gold belt with the drill book hung from it.
    n = 13 if hq else 7
    _crew_skirt(ctx, ((0.205, 0.178, 0.178, 0.935, False), (0.232, 0.2, 0.215, 0.77, True), (0.246, 0.215, 0.25, 0.5, True)), 48, n, lambda _i, j: "gold" if j in (n - 1, 2 * n - 1) else "navy", "enamel", 0.02 if hq else 0.03)
    _crew_belt(ctx, 0.224, 0.19, 0.19, 0.878, 0.942, "gold_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.196, 0.91)) * s, (0.092 * s, 0.026 * s, 0.084 * s), "gold")
        if hq:
            mb.box(Vector((0, -0.206, 0.91)) * s, (0.058 * s, 0.02 * s, 0.05 * s), "navy")
        with mb.xf(_scrap_facing(ctx, Vector((0.232, -0.03, 0.8)) * s, (1, -0.12, 0.12))):
            mb.box((0, 0, 0.012), (0.12, 0.155, 0.044), "gem_red")
            mb.box((0, -0.004, 0.012), (0.126, 0.152, 0.028), "parchment")
            if hq:
                mb.box((0, 0.086, 0.02), (0.022, 0.1, 0.05), "leather_dark")

    _armada_cuffs(ctx, "lower_arm", [(0.06, 0.1), (0.074, 0.11), (0.069, 0.215)] if hq else [(0.08, 0.1), (0.078, 0.215)], "navy", ((0.079, 0.108, 0.018), (0.076, 0.15, 0.013)) if hq else ((0.092, 0.11, 0.035),))
    _armada_cuffs(ctx, "shin", [(0.084, -0.012), (0.1, -0.008), (0.088, 0.07)] if hq else [(0.106, -0.01), (0.094, 0.07)], "cloth_black")

    with mb.bound_to("head"):
        _hale_head(ctx)
        _hale_cap(ctx)


# ---- May -------------------------------------------------------------------------------------------------
def _may_hair(ctx):
    """May's hair, from her portrait: black, swept up off a clear hairline, bare ears and a covered nape into a high, full
    ponytail blown back over her right shoulder; a beaded gold tie, loose strands round her face and thin beaded braids."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_black", "cloth_black", "eye_dark") if hq else ("hair_black", "cloth_black", "hair_black")
    mb.plain = set(mb.plain) | {"cloth_black"}
    half = [(0, 0.13), (28, 0.138), (54, 0.095), (74, 0.048), (98, 0.044), (124, -0.08), (150, -0.125), (180, -0.138)] if hq else [(0, 0.13), (36, 0.134), (78, 0.052), (118, -0.075), (180, -0.15)]
    _groom_scalp(ctx, _groom_mirror(half), lambda az, u: (0.01 if hq else 0.02) + 0.016 * min(1.0, 3 * u), "hair_black")
    pole = Vector((0, 0.5, 0.866))

    def sweep(az, z, wide, lift):
        r = math.sqrt(1 - (z / 0.22) ** 2)
        start, run = Vector((r * math.sin(math.radians(az)), -r * math.cos(math.radians(az)), z / 0.22)), []
        for t, up, w in ((0.0, 0.007, 0.6), (0.25, lift * 0.78, 1.0), (0.62, lift, 1.0), (1.0, 0.034, 0.5)):
            u = start.slerp(pole, t)
            q = Vector((u.x * 0.2, u.y * 0.2, u.z * 0.22)) + Vector((u.x / 0.2, u.y / 0.2, u.z / 0.22)).normalized() * (up + (0.0 if hq else 0.008))
            run.append((q.x, q.y, q.z, wide * w))
        return run
    locks = [(sweep(az, z, wide, lift), lit, 1 if az >= 0 else -1, low_too) for az, z, wide, lift, lit, low_too in (
        (-14, 0.134, 0.042, 0.042, 1, True), (20, 0.136, 0.042, 0.042, 0, False), (-47, 0.112, 0.042, 0.038, 0, False), (53, 0.098, 0.044, 0.038, 1, True), (-84, 0.05, 0.048, 0.032, 0, True),
        (90, 0.046, 0.05, 0.032, 0, True), (-124, -0.075, 0.054, 0.03, 0, False), (128, -0.09, 0.054, 0.03, 0, False), (180, -0.134, 0.056, 0.03, 1, False))]
    _wound_locks(ctx, locks, tones, 0.022, 1.35)
    # The tail: a plume thrown up and back, falling to ragged ends.
    tail = [
        ([(0.0, 0.13, 0.24, 0.045), (-0.03, 0.19, 0.345, 0.078), (-0.09, 0.29, 0.36, 0.086), (-0.165, 0.365, 0.275, 0.06), (-0.225, 0.39, 0.15, 0.003)], 1, 1, True),
        ([(-0.03, 0.13, 0.23, 0.04), (-0.1, 0.175, 0.31, 0.068), (-0.185, 0.24, 0.25, 0.076), (-0.23, 0.285, 0.1, 0.06), (-0.285, 0.29, -0.05, 0.003)], 0, -1, True),
        ([(0.03, 0.13, 0.24, 0.042), (0.085, 0.185, 0.33, 0.07), (0.112, 0.275, 0.27, 0.078), (0.09, 0.34, 0.11, 0.062), (0.135, 0.36, -0.04, 0.003)], 0, 1, True),
        ([(0.0, 0.15, 0.24, 0.045), (0.0, 0.25, 0.345, 0.08), (-0.035, 0.365, 0.26, 0.09), (-0.06, 0.4, 0.08, 0.07), (-0.02, 0.39, -0.12, 0.003)], 0, 1, hq),
        ([(-0.02, 0.15, 0.225, 0.04), (-0.09, 0.26, 0.25, 0.072), (-0.155, 0.335, 0.1, 0.08), (-0.165, 0.335, -0.08, 0.06), (-0.23, 0.32, -0.23, 0.003)], 1, -1, hq),
        ([(0.0, 0.16, 0.2, 0.04), (0.02, 0.25, 0.2, 0.066), (0.02, 0.31, 0.04, 0.076), (-0.02, 0.31, -0.12, 0.06), (0.03, 0.29, -0.29, 0.003)], 0, 1, True),
        ([(0.015, 0.11, 0.245, 0.03), (0.05, 0.12, 0.32, 0.044), (0.1, 0.165, 0.355, 0.036), (0.165, 0.21, 0.325, 0.003)], 0, 1, hq)]
    _wound_locks(ctx, tail, tones, 0.036, 1.15)
    # Loose strands: one down each cheek, and one breaking over her forehead.
    loose = [
        ([(-0.142, -0.13, 0.105, 0.012), (-0.188, -0.126, 0.035, 0.02), (-0.2, -0.12, -0.055, 0.019), (-0.18, -0.138, -0.135, 0.013), (-0.2, -0.142, -0.2, 0.003)], 0, -1),
        ([(0.142, -0.13, 0.105, 0.012), (0.19, -0.124, 0.04, 0.02), (0.204, -0.116, -0.04, 0.018), (0.19, -0.13, -0.11, 0.012), (0.214, -0.128, -0.165, 0.003)], 1, 1),
        ([(0.015, -0.168, 0.14, 0.01), (0.068, -0.205, 0.152, 0.018), (0.128, -0.186, 0.106, 0.016), (0.158, -0.166, 0.045, 0.003)], 0, 1)]
    with mb.bound_to("head"):
        for run, lit, side in loose if hq else loose[:2]:
            _vane_lock(ctx, run, len(run) if hq else 3, 0.018, lit, side, 1.5, tones)
    with mb.bound_to("head"):
        core = [(0.0, 0.13, 0.225), (-0.03, 0.2, 0.32), (-0.055, 0.285, 0.27), (-0.075, 0.325, 0.12), (-0.085, 0.315, -0.05), (-0.075, 0.29, -0.2)]
        mb.path([_at(ctx, *v) for v in (core if hq else core[:1] + core[2:])], [r * s for r in ((0.046, 0.088, 0.104, 0.092, 0.062, 0.004) if hq else (0.06, 0.112, 0.105, 0.07, 0.004))], 5 if hq else 4, "hair_black")
        # The tie, notched all round into beads.
        n = 10 if hq else 6
        with mb.xf(_scrap_facing(ctx, _at(ctx, -0.004, 0.142, 0.248), (-0.1, 0.55, 0.83))):
            mb.loft([[(r * (0.86 if hq and k % 2 else 1.0) * math.sin(2 * math.pi * k / n), r * (0.86 if hq and k % 2 else 1.0) * math.cos(2 * math.pi * k / n), z) for k in range(n)] for r, z in (((0.05, -0.024), (0.062, -0.008), (0.062, 0.008), (0.05, 0.022)) if hq else ((0.062, -0.022), (0.062, 0.02)))], "gold")
        # A thin braid with gold beads, falling behind her right ear.
        m, beads = (11, (4, 6, 9)) if hq else (6, (2, 4))
        run = _cr_curve(((-0.06, 0.13, 0.215), (-0.172, 0.1, 0.135), (-0.228, 0.085, 0.01), (-0.228, 0.1, -0.12), (-0.215, 0.105, -0.225)), m)
        mb.path([_at(ctx, *v) for v in run], [(0.021 if k in beads else 0.004 if k == m - 1 else 0.017 if k % 2 else 0.012) * (1.0 if hq else 1.35) * s for k in range(m)], 4 if hq else 3, lambda i, _j: "gold" if i in beads else "cloth_black" if hq and i % 2 else "hair_black")


def _may_pauldron(ctx):
    """The great shoulder guard on her right arm: a domed plate engraved with a gold flower and curls, and gold-edged lames
    stepping down the upper arm."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    frame = Matrix.Translation(Vector((-0.258, 0.004, 1.268)) * s) @ Matrix.Rotation(math.radians(-12), 4, "Y") @ Matrix.Scale(0.84, 4)
    r, h = 0.196, 0.158
    with mb.xf(frame):
        with mb.bound_to("chest"), mb.xf(Matrix.Scale(s, 4) @ Matrix.Diagonal((1.0, 1.1, 1.0, 1.0))):
            dome = [(0.05, 0.152), (0.118, 0.128), (0.172, 0.08), (0.198, 0.012), (0.208, 0.006), (0.208, -0.022)] if hq else [(0.08, 0.148), (0.178, 0.078), (0.204, 0.01), (0.212, -0.026)]
            last = len(dome) - 2
            mb.lathe(dome, 10 if hq else 6, lambda i, _j: "gold" if i == last else "iron" if i == 0 else "cloth_black", smooth=False)
        with mb.bound_to("upper_arm.R"):
            for a, b, top, low, half in ((0.19, 0.204, 0.0, -0.072, 80), (0.18, 0.192, -0.06, -0.13, 74), (0.168, 0.178, -0.118, -0.188, 66)) if hq else ((0.19, 0.204, 0.0, -0.085, 80), (0.172, 0.184, -0.07, -0.18, 76)):
                rows = [(a, a * 1.1, top, 90 - half, 90 + half), (b, b * 1.1, low, 90 - half, 90 + half), (b + 0.006, b * 1.1 + 0.006, low - 0.02, 90 - half, 90 + half)]
                _cr_wrap(ctx, rows, 5 if hq else 3, 0.016, lambda i, _j: "gold" if i == 1 else "cloth_black", "leather_dark", sign=-1, fit=False)
        with mb.bound_to("chest"):
            def spot(theta, phi, lift=0.0):
                t, q = math.radians(theta), math.radians(phi)
                at = Vector((-r * math.sin(t) * math.cos(q), 1.1 * r * math.sin(t) * math.sin(q), h * math.cos(t)))
                out = Vector((at.x / r ** 2, at.y / (1.1 * r) ** 2, at.z / h ** 2)).normalized()
                return (at + out * lift) * s, out
            _raised_flower(ctx, *spot(62, -38, 0.003 if hq else 0.012), 0.062 if hq else 0.075)
            if hq:
                _filigree(ctx, *spot(64, 10, 0.004), [(0.0, 0.004, 0.04, 200, 1)], 0.0075)
                _filigree(ctx, *spot(64, -84, 0.004), [(0.0, 0.004, 0.036, -20, -1)], 0.0075)


def _may_mantle(ctx):
    """The grey-brown fur over her left shoulder, from her breast round to the middle of her back: one shaggy, closed sheet
    with tufts over it."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    turns = [20 + 178 * k / 8 for k in range(9)] if hq else [20 + 178 * k / 4 for k in range(5)]

    def p(az, rx, ry, z):
        a = math.radians(az)
        return Vector((rx * math.sin(a), 0.006 - ry * math.cos(a), z)) * s
    with mb.bound_to("chest"):
        rows = ((0.13, 0.126, 1.37), (0.172, 0.16, 1.41), (0.268, 0.19, 1.378), (0.325, 0.222, 1.3), (0.33, 0.232, 1.215), (0.29, 0.2, 1.235))
        mb.loft([[p(az, rx, ry, z + ((0.018 if k % 2 else -0.022) if i == 4 else 0.0)) for i, (rx, ry, z) in enumerate(rows)] for k, az in enumerate(turns)], lambda i, j: ("rock_dark", "rock", "rock_dark", "rock", "leather_dark", "leather_dark")[j] if not hq else ("rock_dark", "rock", "rock_dark", "rock_dark", "leather_dark", "leather_dark")[j])
        layers = ((9, 28, 19, (0.262, 0.182, 1.385), (0.352, 0.246, 1.3), 0.038), (9, 24, 19.6, (0.32, 0.215, 1.29), (0.345, 0.25, 1.17), 0.038)) if hq else ((2, 60, 75, (0.27, 0.185, 1.375), (0.36, 0.25, 1.265), 0.055),)
        for row, (count, start, step, top, tip, wide) in enumerate(layers):
            for k in range(count):
                az = start + step * k
                mb.tube(p(az, *top), p(az + (7 if k % 2 else -5), *tip), wide * s, 0.004 * s, sides=3, color=("rock", "rock_dark", "canvas_dark" if hq and row == 0 and k % 6 == 2 else "rock")[k % 3])


def may_soldier(ctx):
    """May: a proud young royal soldier, from her portrait. Near-black plate edged in gold: a tall gorget, a big engraved
    guard stepping down her right arm, bracers and a short plated skirt; an ivory breastplate with gold scrollwork; and a
    fur mantle on her left shoulder, held by a gold flower and a buckled strap."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    plate = "cloth_black"
    mb.plain = set(mb.plain) | {plate, "iron", "enamel", "gold", "gold_dark", "leather", "leather_dark", "rock", "rock_dark", "canvas_dark", "storm_dark", "hair_black"}
    _shed(ctx, ("chest", "spine"))
    _under_belt(ctx)
    _shed(ctx, ("head",), _under_hair(ctx))
    up = 0.0 if hq else 0.008

    chest = [(0.19, 0.152, 1.045), (0.216, 0.188, 1.14), (0.236, 0.194, 1.21), (0.25, 0.164, 1.288), (0.224, 0.132, 1.338), (0.11, 0.104, 1.388)]
    on = _armada_shell(ctx, "chest", chest if hq else [chest[i] for i in (0, 2, 3, 5)], lambda i, az: "enamel" if az < 66 and i < (3 if hq else 2) else plate)
    low = _armada_shell(ctx, "spine", [(0.172, 0.142, 0.9), (0.187, 0.151, 1.11)], plate)
    # The gorget's breast plate, coming to a point over the ivory.
    bib = ((1.232, 5), (1.256, 26), (1.292, 47), (1.336, 62), (1.38, 70)) if hq else ((1.225, 6), (1.29, 50), (1.38, 70))
    cs._laid(ctx, "chest", on, [(z, -half, half) for z, half in bib], 5 if hq else 3, lambda i, _j: "iron" if i == len(bib) - 2 else plate, 0.012 + up)
    with mb.bound_to("chest"):
        rim = [on(-half, z, 0.012 + up)[0] for z, half in bib[:0:-1]] + [on(0, bib[0][0] - 0.004, 0.014 + up)[0]] + [on(half, z, 0.012 + up)[0] for z, half in bib[1:]]
        _syndicate_piping(ctx, rim, 0.0095, "gold")
        hem = (-80, -45, 0, 45, 80) if hq else (-70, 0, 70)
        _syndicate_piping(ctx, [on(az, 1.052, 0.004)[0] for az in hem], 0.0095, "gold")
        if hq:
            for sign in (1, -1):
                _filigree(ctx, *on(sign * 29, 1.17, 0.005), [(0.0, 0.01, 0.04, -100, sign)], 0.0068)
                _filigree(ctx, *on(sign * 25, 1.095, 0.005), [(0.0, 0.0, 0.028, 90, -sign)], 0.006)
        else:
            for sign in (1, -1):
                _wire(ctx, [on(sign * az, z, 0.02)[0] for az, z in ((10, 1.075), (32, 1.13), (18, 1.19))], [0.008, 0.014, 0.008], "gold", (0, -1, 0))
    _armada_collar(ctx, (0.13, 1.366), (0.176, 1.446), 15, plate, "gold", "leather_dark", 0.034, None if hq else 5)

    # ---- The strap from the clasp to her right hip and up her back, and its buckle.
    lift = 0.012 + up
    front = [("chest", on(az, z, lift)) for az, z in (((24, 1.258), (10, 1.2), (-6, 1.14), (-20, 1.07)) if hq else ((24, 1.258), (0, 1.16), (-20, 1.07)))] + [("spine", low(az, z, lift)) for az, z in ((-36, 1.0), (-52, 0.93))]
    cs._rook_strip(ctx, front, 0.024 if hq else 0.03, 0.013, "leather", "leather_dark")
    back = [("chest", on(az, z, lift)) for az, z in ((158, 1.27), (186, 1.165), (206, 1.07))] + [("spine", low(226, 0.95, lift))]
    if hq:
        cs._rook_strip(ctx, back, 0.024, 0.013, "leather", "leather_dark")
    with mb.bound_to("chest"):
        _cr_buckle(ctx, on(-1, 1.16, lift + 0.012)[0], 45, 0.07, 0.074, "gold", "leather")

    _may_pauldron(ctx)
    _may_mantle(ctx)
    with mb.bound_to("chest"):
        clasp = Vector((0.094, -0.226, 1.272)) * s, (0.32, -1, 0.12)
        if hq:
            _raised_flower(ctx, *clasp, 0.044, "gold_dark")
        else:
            with mb.xf(_scrap_facing(ctx, *clasp)):
                mb.lathe([(0.055, -0.02), (0.03, 0.02)], 6, "gold", smooth=False)

    # ---- Belt, plated skirt, bracers and greaves.
    n = 9 if hq else 6
    skirt = ((0.19, 0.158, 0.158, 0.925, False), (0.22, 0.192, 0.196, 0.83, True), (0.242, 0.214, 0.222, 0.715, True), (0.245, 0.217, 0.225, 0.693, True))
    skirt = skirt if hq else (skirt[0], (0.238, 0.21, 0.216, 0.735, True), skirt[3])
    _crew_skirt(ctx, skirt, 14, n, lambda i, j: "gold" if i == len(skirt) - 2 or j in (n - 1, 2 * n - 1) else "iron" if min(j, n - 2 - j) % 2 else plate, "leather_dark", 0.016 if hq else 0.026, 60)
    _crew_belt(ctx, 0.2, 0.17, 0.17, 0.885, 0.942, "leather")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.174, 0.913)) * s, (0.074 * s, 0.024 * s, 0.07 * s), "gold")
        if hq:
            mb.box(Vector((0, -0.183, 0.913)) * s, (0.044 * s, 0.018 * s, 0.04 * s), "leather_dark")
    _armada_cuffs(ctx, "lower_arm", [(0.076, 0.03), (0.063, 0.19)] if hq else [(0.086, 0.03), (0.072, 0.19)], plate, ((0.081, 0.03, 0.02),) if hq else ((0.094, 0.03, 0.03),))
    if hq:
        _armada_cuffs(ctx, "shin", [(0.1, -0.012), (0.086, 0.09)], plate, ((0.104, -0.014, 0.018),))

    # ---- The face: dark, steady eyes and calm, closed lips.
    _vane_eyes(ctx, brow=((0.03, -0.193, 0.084), (0.128, -0.166, 0.094), 0.0125))
    with mb.bound_to("head"):
        _crew_nose(ctx)
        for sign in (1, -1):
            _cr_ear(ctx, sign)
        if hq:
            _closed_lips(ctx, ((-0.043, -0.099, -0.104), (-0.024, -0.094, -0.115), (0.0, -0.096, -0.123), (0.024, -0.094, -0.115), (0.043, -0.099, -0.104)), ((-0.046, -0.1025), (-0.018, -0.1055), (0.018, -0.1055), (0.046, -0.1025)), "skin_mid")
        else:
            mb.box(tuple(_at(ctx, 0, -0.168, -0.106)), (0.078 * s, 0.03 * s, 0.018 * s), "skin_mid")
    _may_hair(ctx)


# ---- Gimble ----------------------------------------------------------------------------------------------
def _gimble_hat(ctx):
    """His battered brown tricorn, tipped over the eyepatch: three folded walls with worn, nicked edges, and stitches where
    it has been mended. No trim: nobody ever gave him any."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 18 if hq else 9
    nick = {4: -0.05, 5: -0.012, 10: -0.035, 14: -0.04} if hq else {}
    rings = [[], [], [], [], [], []]
    for j in range(n):
        a = 2 * math.pi * j / n
        c = (1 + math.cos(3 * a)) / 2  # 1 at the three corners, 0 in the middle of each wall.
        rise = 0.17 - 0.125 * c ** 0.8 + nick.get(j, 0.0)
        far, fold = 0.262 + 0.138 * c, 0.272 + 0.04 * c
        for ring, (r, z) in zip(rings, ((0.19, -0.016), (fold, 0.012 + 0.012 * c), (far, rise), (far - 0.016, rise + 0.016), (fold - 0.026, 0.044 + 0.008 * c), (0.19, 0.03))):
            ring.append((r * math.sin(a), -r * math.cos(a), z))
    rings = rings if hq else [rings[i] for i in (0, 1, 2, 3, 5)]
    frame = Matrix.Translation(_at(ctx, 0, 0.004, 0.128)) @ Matrix.Rotation(math.radians(6), 4, "Y") @ Matrix.Rotation(math.radians(-7), 4, "X") @ Matrix.Scale(s, 4)
    with mb.bound_to("head"), mb.xf(frame):
        mb.loft(rings, lambda i, _j: "leather" if i == 2 else "leather_dark" if i > 2 else "wood_dark")
        mb.lathe([(0.203, 0.0), (0.2, 0.1), (0.17, 0.175), (0.08, 0.2)] if hq else [(0.203, 0.0), (0.186, 0.14), (0.09, 0.2)], 12 if hq else 7, "wood_dark", smooth=False)
        for az in (-60, 56) if hq else ():  # A cross of thread, and a row of stitches beside it.
            a = math.radians(az)
            out = Vector((math.sin(a), -math.cos(a), 0.1))
            with mb.xf(Matrix.Translation(Vector((0.274 * math.sin(a), -0.274 * math.cos(a), 0.084)) if az < 0 else Vector((0.275 * math.sin(a), -0.275 * math.cos(a), 0.078))) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4()):
                for (x0, y0), (x1, y1) in (((-0.02, -0.02), (0.02, 0.02)), ((-0.02, 0.02), (0.02, -0.02))) if az < 0 else (((-0.016, 0.026), (0.016, 0.022)), ((-0.016, 0.004), (0.016, 0.0)), ((-0.016, -0.018), (0.016, -0.022))):
                    mb.tube((x0, y0, 0), (x1, y1, 0), 0.0065, sides=3, color="canvas_dark")


def _gimble_head(ctx):
    """His face and hair, from his portrait: shaggy, chin-length copper hair blown towards his left from under the hat, a
    studded patch over his left eye, a bright amber right one, a thin scar on that cheek, and a sly, lopsided grin."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_red", "amber", "wood_red") if hq else ("hair_red", "amber", "hair_red")
    # ---- Hair: a ragged layer round the sides and back, then pointed locks over it.
    turns = (62, 80, 100, 122, 150, 180, 210, 238, 260, 280, 298) if hq else (64, 100, 140, 180, 220, 260, 296)
    _hair_fall(ctx, turns, [(0.196, 0.196, 0.02, 0.15), (0.212, 0.212, 0.022, 0.05), (0.21, 0.212, 0.026, -0.05), (0.196, 0.2, 0.028, -0.11)] if hq else [(0.204, 0.204, 0.02, 0.15), (0.222, 0.222, 0.024, 0.02), (0.204, 0.208, 0.028, -0.11)], 0.03, tones[2], hem=(0.0, -0.035, 0.012))
    locks = []
    for k, (az, long, wide, lit, low_too) in enumerate((
            (-55, 0.16, 0.042, 0, True), (-70, 0.225, 0.05, 0, False), (-90, 0.17, 0.056, 0, True), (-112, 0.24, 0.058, 0, True), (-136, 0.18, 0.058, 1, False), (-159, 0.25, 0.06, 0, True),
            (177, 0.19, 0.06, 0, False), (156, 0.25, 0.06, 0, True), (134, 0.18, 0.058, 0, False), (112, 0.24, 0.058, 0, True), (91, 0.175, 0.056, 1, True), (72, 0.235, 0.05, 0, False), (55, 0.17, 0.042, 0, True))):
        run = []
        for t, r, blow, w in ((0.0, 0.196, 0.0, 0.75), (0.34, 0.232, 0.0, 1.0), (0.68, 0.236, 0.01, 0.68), (1.0, 0.285 if k % 2 else 0.26, 0.046, 0.05)):
            a = math.radians(az + 13 * math.sin(k * 2.1) * t)
            run.append((r * math.sin(a) + blow, 0.022 - r * math.cos(a), 0.125 - (long + 0.125) * t, wide * w))
        locks.append((run, lit, 1 if az > 0 else -1, low_too))
    # Shorter ones flicking out over the ears, and the fringe escaping over his forehead.
    locks += [
        ([(-0.19, 0.03, 0.125, 0.024), (-0.238, 0.03, 0.07, 0.034), (-0.262, 0.04, 0.0, 0.026), (-0.312, 0.05, -0.05, 0.003)], 0, -1, hq),
        ([(0.19, 0.03, 0.125, 0.024), (0.24, 0.025, 0.07, 0.034), (0.268, 0.03, 0.005, 0.028), (0.33, 0.04, -0.03, 0.003)], 1, 1, True),
        ([(0.17, -0.09, 0.13, 0.022), (0.212, -0.09, 0.07, 0.032), (0.238, -0.085, 0.0, 0.026), (0.29, -0.09, -0.045, 0.003)], 0, 1, hq),
        ([(0.12, 0.17, 0.12, 0.028), (0.156, 0.236, 0.04, 0.05), (0.17, 0.256, -0.03, 0.036), (0.225, 0.268, -0.085, 0.003)], 0, 1, hq),
        ([(-0.08, 0.19, 0.12, 0.028), (-0.082, 0.264, 0.04, 0.05), (-0.06, 0.28, -0.03, 0.036), (0.0, 0.285, -0.1, 0.003)], 1, -1, hq),
        ([(-0.18, 0.09, 0.12, 0.028), (-0.234, 0.136, 0.05, 0.046), (-0.242, 0.158, -0.02, 0.034), (-0.262, 0.185, -0.085, 0.003)], 0, -1, hq),
        ([(0.03, 0.2, 0.12, 0.028), (0.04, 0.272, 0.05, 0.046), (0.055, 0.284, -0.02, 0.034), (0.105, 0.31, -0.075, 0.003)], 0, 1, hq),
        ([(-0.1, -0.15, 0.14, 0.018), (-0.128, -0.17, 0.098, 0.022), (-0.15, -0.158, 0.052, 0.003)], 1, -1, hq),
        ([(0.055, -0.175, 0.15, 0.018), (0.088, -0.196, 0.118, 0.022), (0.128, -0.186, 0.085, 0.003)], 0, 1, hq)]
    _wound_locks(ctx, locks, tones, 0.02, 1.25)

    _vane_eyes(ctx, blind=1, brow=((0.028, -0.194, 0.07), (0.13, -0.168, 0.1), 0.016))
    with mb.bound_to("head"):
        _crew_nose(ctx)
        if hq:  # The glow in his eye, between the iris and the pupil.
            mb.sphere(_at(ctx, -0.072, -0.1885, 0.029), (0.0145 * s, 0.0045 * s, 0.018 * s), 8, 3, "lamp")
        # ---- The patch, its studs and its strap.
        patch = ((0.02, -0.204, 0.062, 0.018), (0.046, -0.213, 0.08, -0.018), (0.08, -0.213, 0.084, -0.036), (0.113, -0.203, 0.079, -0.02), (0.139, -0.183, 0.062, 0.008)) if hq else ((0.022, -0.212, 0.074, 0.006), (0.08, -0.216, 0.086, -0.04), (0.138, -0.198, 0.072, 0.0))
        mb.loft([[_at(ctx, x, y, a), _at(ctx, x, y, b), _at(ctx, x, y + 0.036, b), _at(ctx, x, y + 0.036, a)] for x, y, a, b in patch], "leather")
        for x, y, z in ((0.046, -0.213, 0.06), (0.08, -0.213, 0.066), (0.113, -0.204, 0.06), (0.05, -0.213, 0.006), (0.08, -0.213, -0.014), (0.108, -0.205, 0.004)) if hq else ():
            with mb.xf(_scrap_facing(ctx, _at(ctx, x, y, z), (0.1, -1, 0))):
                mb.lathe([(0.0085, -0.004), (0.004, 0.006)], 5, "brass", smooth=False)
        for strap in (((14, 0.078, 0.016), (-6, 0.1, 0.011), (-28, 0.122, 0.01), (-48, 0.142, 0.01)), ((41, 0.05, 0.02), (56, 0.066, 0.014), (74, 0.085, 0.018))) if hq else (((10, 0.082, 0.024), (-20, 0.114, 0.012), (-46, 0.142, 0.01)),):
            _cr_band(ctx, [_cr_skull(ctx, az, z, lift + (0.0 if hq else 0.008)) for az, z, lift in strap], [0.012 if hq else 0.015] * len(strap), 0.006, "leather_dark", flat=True)
        # ---- The scar.
        for scar_line in (((-0.05, -0.012), (-0.088, -0.034), (-0.128, -0.066)), ((-0.104, -0.012), (-0.112, -0.04), (-0.108, -0.07))) if hq else ():
            mb.path([_on_skull(ctx, x, z, 0.001) for x, z in scar_line], [0.0015 * s, 0.0042 * s, 0.0015 * s], 3, "skin_mid")
        # ---- The grin, pulled up at his left.
        if hq:
            _armada_mouth(ctx, ((-0.05, -0.1, -0.106), (-0.026, -0.1, -0.12), (0.006, -0.099, -0.129), (0.042, -0.09, -0.122), (0.07, -0.074, -0.1), (0.088, -0.055, -0.064)), "velvet", 0.007)
            _armada_mouth(ctx, ((-0.04, -0.103, -0.108), (-0.02, -0.103, -0.114), (0.008, -0.102, -0.1185), (0.042, -0.0935, -0.111), (0.066, -0.079, -0.093), (0.08, -0.064, -0.069)), "eye_white", 0.0115)
            for line in (((0.07, -0.028), (0.099, -0.046), (0.105, -0.07)), ((-0.052, -0.05), (-0.07, -0.072), (-0.068, -0.098))):
                mb.path([_on_skull(ctx, x, z, 0.001) for x, z in line], [0.0012 * s, 0.004 * s, 0.0012 * s], 3, "skin_mid")
        else:
            for color, y, stations in (("velvet", -0.178, ((-0.05, -0.098, -0.108), (-0.01, -0.098, -0.13), (0.04, -0.086, -0.124), (0.084, -0.055, -0.068))), ("eye_white", -0.185, ((-0.038, -0.102, -0.109), (-0.01, -0.102, -0.117), (0.04, -0.091, -0.109), (0.072, -0.066, -0.076)))):
                mb.loft([[_at(ctx, x, y + 0.2 * max(0.0, abs(x) - 0.03), a), _at(ctx, x, y + 0.2 * max(0.0, abs(x) - 0.03), b), _at(ctx, x, -0.13, b), _at(ctx, x, -0.13, a)] for x, a, b in stations], color)
    _gimble_hat(ctx)


def gimble_raider(ctx):
    """Gimble, the small, cocky pirate who leads the glider boardings, from his portrait: a torn leather vest with its
    collar up over an open grey shirt, sleeves rolled above bare forearms, a wide belt with two brass buckles and throwing
    knives across his chest, and a ragged red scarf knotted at his left shoulder."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    vest, shirt, red = "wood_dark", "rock_dark", "velvet"
    mb.plain = set(mb.plain) | {vest, shirt, red, "gem_red", "rock", "leather", "leather_dark", "cloth_black", "canvas_dark", "hair_red", "wood_red", "brass", "gold_dark"}
    _under_belt(ctx)
    _shed(ctx, ("head",), _under_hair(ctx))
    up = 0.0 if hq else 0.012
    # His open shirt: bare throat down to the breastbone, and the turned-back edges beside it.
    with mb.bound_to("chest"):
        def front(x, z):
            return _body_y(ctx, _BASE_CHEST, x, z)
        _hug_panel(ctx, front, ((1.185, -0.005, 0.005), (1.28, -0.045, 0.045), (1.366, -0.078, 0.078)), ctx.hero.skin, 0.011 if hq else 0.012)
        for sign in (1, -1) if hq else ():
            _wire(ctx, [Vector((sign * x * s, front(x, z) - 0.008 * s, z * s)) for x, z in ((0.004, 1.176), (0.05, 1.28), (0.088, 1.366))], 0.013, "rock", (0, -1, 0))

    # ---- The vest, its hem torn, its collar up and its armholes ragged.
    first = len(mb.verts)
    skirt = [(0.236, 0.185, 0.0, 0.815, 26), (0.23, 0.174, 0.0, 0.92, 19), (0.262, 0.184, 0.0, 1.11, 20)]
    body = [(0.258, 0.182, 0.0, 1.07, 20), (0.318, 0.192, 0.0, 1.27, 25), (0.2, 0.14, 0.01, 1.375, 40)]
    _crew_waistcoat(ctx, (("spine", skirt if hq else skirt[::2]), ("chest", body)), vest, "leather" if hq else None)
    m = 10 if hq else 7
    for k in range(m):  # Inner and outer corners of the hem together.
        tear = (0.0, -0.03, 0.022, -0.012, 0.03, -0.026, 0.012, -0.034, 0.026, 0.0)[k] * s
        for i in (k, 2 * m - 1 - k):
            mb.verts[first + i].z += tear
    _open_collar(ctx, vest, [(0.155, 1.335), (0.178, 1.38), (0.212, 1.452)] if hq else [(0.16, 1.335), (0.214, 1.45)], 86, "leather")
    for side in ("L", "R"):
        _scrap_cloth(ctx, f"upper_arm.{side}", [(0.074, -0.045), (0.098, -0.01), (0.104, 0.05)] if hq else [(0.092, -0.035), (0.112, 0.05)], vest, jag=0.016)
        _scrap_cloth(ctx, f"upper_arm.{side}", [(0.062, 0.196), (0.077, 0.204), (0.08, 0.246), (0.064, 0.262)] if hq else [(0.078, 0.19), (0.084, 0.26)], "rock")
        if hq:
            _scrap_cloth(ctx, f"lower_arm.{side}", [(0.053, 0.145), (0.055, 0.2)], "leather")

    rows = ((0.236, 0.185, 0.815), (0.23, 0.174, 0.92), (0.262, 0.184, 1.09), (0.318, 0.192, 1.27), (0.2, 0.14, 1.375))

    def on(az, z, lift):
        a = math.radians(az)
        return _cr_body(ctx, rows, az, z, lift + up), Vector((math.sin(a) / 0.3, -math.cos(a) / 0.19, 0.0)).normalized()

    def run(spots, lift):
        return [("chest" if z >= 1.08 else "spine", on(az, z, lift)) for az, z in spots]
    if hq:  # A mended tear in the back of the vest.
        with mb.bound_to("chest"):
            for k in range(4):
                a, b = on(196 + 3 * k, 1.255 - 0.03 * k, 0.002)[0], on(206 + 3 * k, 1.248 - 0.03 * k, 0.002)[0]
                mb.tube(a, b, 0.0055 * s, sides=3, color="canvas_dark")

    # ---- The scarf: over his left shoulder and down across his back to the sash, knotted in front with two loose ends.
    drape = ((38, 1.262), (56, 1.322), (92, 1.345), (128, 1.32), (160, 1.235), (188, 1.12), (212, 1.02), (232, 0.93)) if hq else ((38, 1.262), (92, 1.345), (150, 1.26), (195, 1.1), (232, 0.93))
    cs._rook_strip(ctx, run(drape, 0.012), 0.042, 0.018, red, "wood_red", 0.016)
    knot, out = on(35, 1.25, 0.03)
    with mb.bound_to("chest"):
        with mb.xf(_scrap_facing(ctx, knot, out)):
            mb.sphere((0, 0, 0), (0.054, 0.044, 0.038), 7 if hq else 5, 4 if hq else 3, "velvet", smooth=False)
        k0 = knot / s
        for i, tail in enumerate((((0.0, 0.0, 0.0, 0.022), (0.045, -0.022, -0.06, 0.042), (0.062, -0.026, -0.15, 0.052), (0.1, -0.03, -0.225, 0.048)), ((0.0, 0.0, -0.01, 0.018), (-0.004, -0.026, -0.08, 0.036), (0.004, -0.024, -0.17, 0.042)))[:2 if hq else 1]):
            points = [(k0 + Vector(t[:3])) * s for t in tail]
            _cr_band(ctx, points, [t[3] for t in tail], 0.008, red, lambda q: q + Vector((-0.3, 1, 0)), flat=True)
            end, way = points[-1], (points[-1] - points[-2]).normalized()
            for x, long in ((-0.026, 0.05), (0.022, 0.08)):  # Torn into points.
                root = end + Vector((x, 0, 0)) * s
                mb.tube(root - way * 0.01 * s, root + (way + Vector((x * 6, 0, 0))) * long * s, 0.027 * s, 0.003 * s, sides=3, color=red)

    # ---- The belt from his right shoulder to his left hip, two big buckles, and the knives between them.
    belt = ((-96, 1.34), (-62, 1.335), (-42, 1.285), (-22, 1.21), (0, 1.135), (16, 1.08), (36, 1.0), (62, 0.92)) if hq else ((-90, 1.34), (-46, 1.295), (-10, 1.17), (16, 1.08), (62, 0.92))
    cs._rook_strip(ctx, run(belt, 0.026), 0.036, 0.014, "leather", "leather_dark")
    cs._rook_strip(ctx, run(((-96, 1.34), (-132, 1.3), (-170, 1.18), (-205, 1.08), (-235, 0.95)) if hq else ((-90, 1.34), (-140, 1.28), (-205, 1.08), (-235, 0.95)), 0.012), 0.036, 0.014, "leather", "leather_dark")
    with mb.bound_to("chest"):
        _cr_buckle(ctx, on(-37, 1.262, 0.046)[0], -48, 0.082, 0.104, "brass", "leather_dark")
        for az, z in ((-20, 1.196), (-8, 1.157), (4, 1.118)):
            p = on(az, z, 0.05)[0]
            way = Vector((0.36, -0.02, 0.93)).normalized() * s
            mb.tube(p + way * 0.016, p + way * 0.078, 0.013 * s, 0.017 * s, sides=4 if hq else 3, color="gold_dark")
            mb.tube(p - way * 0.012, p - way * 0.098, 0.018 * s, 0.003 * s, sides=4 if hq else 3, color="silver")
            if hq:
                mb.tube(p + way * 0.012 - Vector((0.024, 0, -0.008)) * s, p + way * 0.012 + Vector((0.024, 0, -0.008)) * s, 0.0075 * s, sides=4, color="brass")
    with mb.bound_to("spine"):
        _cr_buckle(ctx, on(29, 1.025, 0.046)[0], -48, 0.082, 0.104, "brass", "leather_dark")

    # ---- The sash, with its end at his right hip, and turned-down boots.
    _crew_belt(ctx, 0.222 if hq else 0.234, 0.17, 0.17 if hq else 0.196, 0.872, 0.95, "gem_red")
    with mb.bound_to("hips"):
        a = [Vector(v) * s for v in ((-0.12, -0.166, 0.905), (-0.142, -0.186, 0.8), (-0.128, -0.186, 0.68))]
        _cr_band(ctx, a, [0.024, 0.036, 0.042], 0.008, "gem_red", "axis", flat=True)
        for x, long in ((-0.022, 0.05), (0.02, 0.08)):
            mb.tube(a[-1] + Vector((x, 0, 0.01)) * s, a[-1] + Vector((x * 1.5, 0, -long)) * s, 0.024 * s, 0.003 * s, sides=3, color="gem_red")
        if hq:
            mb.sphere(Vector((-0.12, -0.178, 0.912)) * s, (0.036 * s, 0.026 * s, 0.032 * s), 7, 4, "gem_red", smooth=False)
    _boot_cuffs(ctx, "leather", 1.16)
    for side in ("L", "R") if hq else ():  # A buckled strap round each ankle.
        _scrap_cloth(ctx, f"shin.{side}", [(0.07, 0.235), (0.07, 0.262)], "leather")
        ankle = Vector(ctx.joints[f"shin.{side}"][1])
        with mb.bound_to(f"shin.{side}"):
            mb.box(ankle + Vector((0, -0.072, 0.074)) * s, (0.042 * s, 0.02 * s, 0.044 * s), "brass")
    _gimble_head(ctx)


def cassian_unleashed(ctx):
    """Grand Admiral Cassian in Phase 2: redesigned from T_Portrait_CassianUnleashed_HQ.png —
    swept-back wild long grey-and-cobalt hair, silver goatee, furious snarling teeth, forked crimson
    right-eye scar, high gold-trimmed navy collar, gold gorget with imperial star-cross medallion,
    royal-blue gold-trimmed lapels with ribbons and medals, grand fringed epaulettes + aiguillette."""
    mb, q, s, w, g, hq = ctx.mb, ctx.q, ctx.s, ctx.w, ctx.g, ctx.hq

    def surf(x, z, offset=0.0):
        return _surface_y(ctx, _COAT_FRONT, abs(x), z) - offset * s

    # 1. White imperial captain's coat, navy waist sash, white trousers, navy-cuffed boots.
    long_coat(ctx, "cloth_white", "cloth_white", tail_len=0.30)
    sash(ctx, "navy", tail=True)
    _boot_cuffs(ctx, "navy", flare=1.16, cords="gold")

    with mb.bound_to("hips"):
        sash_r = 0.215 * w * s * (g ** 0.3)
        mb.box((0, -sash_r - 0.008 * s, 0.885 * s), (0.075 * s, 0.018 * s, 0.068 * s), "gold")
        if hq:
            # Gold trim along the actual front edges of the open coat tails (angle -10 deg / 190 deg).
            for sign in (1, -1):
                a_hem = math.radians(-10 if sign == 1 else 190)
                ca_h, sa_h = math.cos(a_hem), math.sin(a_hem)
                mb.tube(
                    (0.235 * s * w * ca_h, 0.17 * g * s * sa_h, 0.93 * s),
                    (0.30 * s * w * ca_h, 0.23 * g * s * sa_h, 0.31 * s),
                    0.008 * s, sides=4, color="gold",
                )

    # 2. Ornate chest: high gold-rimmed navy collar, gold gorget + star cross, royal-blue lapels, ribbons & medals.
    with mb.bound_to("chest"):
        # High flared upturned navy collar wrapping behind and around the neck (open at front under goatee).
        collar_segs = 10 if hq else 6
        bot_ring, top_ring, in_bot, in_top = [], [], [], []
        for j in range(collar_segs + 1):
            a = math.radians(-24 + 228 * (j / collar_segs))
            ca, sa = math.cos(a), math.sin(a)
            r_b, r_t = 0.155 * w * s, 0.205 * w * s
            z_b, z_t = 1.32 * s, 1.50 * s
            bot_ring.append((r_b * ca, r_b * 0.82 * sa + 0.02 * s, z_b))
            top_ring.append((r_t * ca, r_t * 0.82 * sa + 0.02 * s, z_t))
            in_top.append((r_t * 0.88 * ca, r_t * 0.72 * sa + 0.02 * s, z_t))
            in_bot.append((r_b * 0.88 * ca, r_b * 0.72 * sa + 0.02 * s, z_b))
        mb.loft([bot_ring + list(reversed(in_bot)), top_ring + list(reversed(in_top))], "navy", smooth=False)
        # Gold rim tracing the top and open front edges of the collar.
        mb.path(top_ring, [0.011 * s] * len(top_ring), 4 if hq else 3, "gold")
        for end_idx in (0, -1):
            mb.tube(bot_ring[end_idx], top_ring[end_idx], 0.010 * s, sides=4 if hq else 3, color="gold")
        if hq:
            # Gold filigree scrollwork accents on the side flaps of the upturned collar.
            for sign in (1, -1):
                mb.path([
                    (sign * 0.15 * w * s, -0.04 * s, 1.36 * s),
                    (sign * 0.178 * w * s, 0.0, 1.42 * s),
                    (sign * 0.19 * w * s, 0.06 * s, 1.45 * s),
                ], [0.008 * s, 0.010 * s, 0.007 * s], 3, "gold")

        # Curved gleaming gold neck gorget across upper chest over the crisp white shirt.
        gorget_pts = []
        for k in range(7 if hq else 5):
            u = -1.0 + 2.0 * (k / (6 if hq else 4))
            gx = u * 0.125 * w * s
            gz = (1.30 + 0.045 * (u * u)) * s
            gorget_pts.append((gx, surf(gx, gz, 0.018), gz))
        mb.path(gorget_pts, [0.020 * s] * len(gorget_pts), 5 if hq else 3, "gold")

        # Imperial gold Maltese star-cross medallion hanging center-chest right beneath the gorget.
        mx, mz = 0.0, 1.21 * s
        my = surf(mx, mz, 0.022)
        mb.box((mx, my, mz), (0.075 * s, 0.016 * s, 0.022 * s), "gold")
        mb.box((mx, my, mz), (0.022 * s, 0.016 * s, 0.075 * s), "gold")
        if hq:
            mb.sphere((mx, my - 0.006 * s, mz), 0.018 * s, 6, 3, "gold_dark", smooth=False)
            mb.tube((mx, surf(mx, 1.29 * s, 0.019), 1.29 * s), (mx, my, mz + 0.03 * s), 0.007 * s, sides=3, color="gold")

        # Wide royal-blue turned-back lapels flanking the open white shirt, sitting cleanly proud of the coat.
        for sign in (1, -1):
            lapel_pts = [
                (sign * 0.08 * w * s, surf(0.08 * w * s, 1.34 * s, 0.016), 1.34 * s),
                (sign * 0.21 * w * s, surf(0.21 * w * s, 1.30 * s, 0.018), 1.30 * s),
                (sign * 0.175 * w * s, surf(0.175 * w * s, 1.07 * s, 0.018), 1.07 * s),
                (sign * 0.068 * w * s, surf(0.068 * w * s, 1.07 * s, 0.016), 1.07 * s),
            ]
            if sign == -1:
                lapel_pts_wound = list(reversed(lapel_pts))
            else:
                lapel_pts_wound = lapel_pts
            mb.plate(lapel_pts_wound, 0.016 * s, "navy")
            # Gold outer lapel trim + top corner gold button.
            mb.path([
                Vector(lapel_pts[0]) + Vector((0, -0.008 * s, 0)),
                Vector(lapel_pts[1]) + Vector((0, -0.009 * s, 0)),
                Vector(lapel_pts[2]) + Vector((0, -0.009 * s, 0)),
            ], [0.007 * s] * 3, 4 if hq else 3, "gold")
            mb.sphere(Vector(lapel_pts[1]) + Vector((-sign * 0.028 * s, -0.014 * s, -0.03 * s)), 0.015 * s, 6 if hq else 4, 3, "gold", smooth=False)

        # Military ribbon bars on right lapel (-X, viewer's left in portrait).
        for row_i, gz in enumerate((1.17, 1.13)):
            rx = -0.12 * w * s
            ry = surf(rx, gz * s, 0.028)
            cols = ("gem_blue", "gold", "gem_red") if row_i == 0 else ("grass", "gold", "cloth_blue")
            if hq:
                for k, c in enumerate(cols):
                    mb.box((rx + (k - 1) * 0.022 * s, ry, gz * s), (0.020 * s, 0.012 * s, 0.018 * s), c)
            else:
                mb.box((rx, ry, gz * s), (0.06 * s, 0.012 * s, 0.018 * s), cols[0])

        # Hanging imperial medals on left lapel (+X, viewer's right in portrait).
        for k, c in enumerate(("gem_red", "grass", "gem_blue") if hq else ("gem_red", "gem_blue")):
            lx = (0.095 + k * 0.026) * w * s
            ly = surf(lx, 1.15 * s, 0.028)
            mb.box((lx, ly, 1.155 * s), (0.020 * s, 0.012 * s, 0.032 * s), c)
            mb.sphere((lx, ly - 0.004 * s, 1.128 * s), 0.011 * s, 5 if hq else 3, 2, "gold", smooth=False)

        # Grand oversized gold fringed epaulettes + braided gold aiguillette cord on right shoulder (-X).
        for sign in (1, -1):
            mb.box((sign * 0.30 * w * s, 0, 1.335 * s), (0.23 * s, 0.19 * s, 0.058 * s), "gold", top_scale=0.82)
            mb.box((sign * 0.25 * w * s, 0, 1.365 * s), (0.14 * s, 0.13 * s, 0.024 * s), "gold_dark", top_scale=0.85)
            tassels = 5 if hq else 3
            for k in range(tassels):
                ty = (-0.065 + 0.13 * (k / max(1, tassels - 1))) * s
                mb.tube((sign * 0.41 * w * s, ty, 1.325 * s), (sign * 0.43 * w * s, ty, 1.21 * s), 0.014 * s, sides=4 if hq else 3, color="gold")
        # Braided gold aiguillette cord sweeping from right epaulette (-X) across chest.
        mb.path([
            (-0.31 * w * s, -0.05 * s, 1.32 * s),
            (-0.27 * w * s, -0.14 * g * s, 1.22 * s),
            (-0.19 * w * s, -0.18 * g * s, 1.13 * s),
            (-0.14 * w * s, -0.185 * g * s, 1.20 * s),
        ], [0.014 * s, 0.018 * s, 0.015 * s, 0.010 * s], 4 if hq else 3, "gold")

    # Wide flared navy sleeve cuffs trimmed in gold.
    for side, sign in (("L", 1), ("R", -1)):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r1 = 0.05 * s * g * ctx.hero.arm_bulk
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.66), elbow.lerp(wrist, 0.96), r1 * 1.38, r1 * 1.65, sides=8 if hq else 4, color="navy")
            mb.tube(elbow.lerp(wrist, 0.94), elbow.lerp(wrist, 0.98), r1 * 1.70, sides=8 if hq else 4, color="gold")
            if hq:
                mb.sphere(elbow.lerp(wrist, 0.80) + Vector((sign * 0.35, -1, 0)).normalized() * r1 * 1.56, 0.012 * s, 4, 3, "gold", smooth=False)

    # 3. Wild long swept-back grey and cobalt-blue hair (matching portrait silhouette).
    hair_cap(ctx)
    with mb.bound_to("head"):
        # Swept-back wave locks arching off the hairline and temples (no stiff vertical crown spikes).
        crown_waves = (
            (-0.13, 0.14, "hair_gray"),
            (-0.07, 0.17, "hair_white"),
            (-0.01, 0.19, "hair_gray"),
            (0.06, 0.18, "gem_blue"),
            (0.13, 0.14, "hair_white"),
        ) if hq else (
            (-0.10, 0.15, "hair_gray"),
            (0.0, 0.18, "hair_white"),
            (0.09, 0.16, "gem_blue"),
        )
        for ox, z_top, col in crown_waves:
            mb.path([
                _at(ctx, ox * 0.8, -0.10, 0.14),
                _at(ctx, ox * 1.1, 0.02, z_top + 0.03),
                _at(ctx, ox * 1.4, 0.18, z_top),
                _at(ctx, ox * 1.65, 0.31, z_top - 0.12),
            ], [0.032 * s, 0.050 * s, 0.044 * s, 0.012 * s], 5 if hq else 3, col)

        # Signature swept-forward & arched silver-white forelock curving down over right temple (-X).
        mb.path([
            _at(ctx, 0.02, -0.06, 0.19),
            _at(ctx, -0.08, -0.16, 0.16),
            _at(ctx, -0.18, -0.12, 0.08),
            _at(ctx, -0.22, 0.04, -0.02),
        ], [0.028 * s, 0.038 * s, 0.032 * s, 0.012 * s], 5 if hq else 3, "hair_white")

        # Swept side-locks arching dramatically outward past temples & ears.
        for sign in (1, -1):
            mb.path([
                _at(ctx, sign * 0.14, -0.07, 0.11),
                _at(ctx, sign * 0.24, 0.04, 0.05),
                _at(ctx, sign * 0.30, 0.18, -0.04),
            ], [0.040 * s, 0.050 * s, 0.015 * s], 5 if hq else 3, "gem_blue")

    # Windswept shoulder-and-back mane bound to chest: fans outward around high collar & cascades down back.
    with mb.bound_to("chest"):
        mane = (
            (-0.22, -0.36, 0.08, 0.20, -0.32, "hair_white"),
            (-0.18, -0.32, 0.14, 0.25, -0.44, "gem_blue"),
            (-0.11, -0.20, 0.18, 0.28, -0.56, "hair_gray"),
            (0.00, 0.00, 0.20, 0.30, -0.60, "hair_white"),
            (0.11, 0.20, 0.18, 0.28, -0.56, "cloth_blue"),
            (0.18, 0.32, 0.14, 0.25, -0.44, "hair_gray"),
            (0.22, 0.36, 0.08, 0.20, -0.32, "gem_blue"),
        ) if hq else (
            (-0.19, -0.33, 0.10, 0.22, -0.36, "hair_white"),
            (-0.09, -0.16, 0.18, 0.27, -0.54, "gem_blue"),
            (0.09, 0.16, 0.18, 0.27, -0.54, "hair_gray"),
            (0.19, 0.33, 0.10, 0.22, -0.36, "cloth_blue"),
        )
        for x0, x1, y0, y1, z_end, col in mane:
            mb.path([
                _at(ctx, x0, y0, 0.04),
                _at(ctx, (x0 + x1) * 0.55, (y0 + y1) * 0.52, z_end * 0.42),
                _at(ctx, x1, y1, z_end * 0.78),
                _at(ctx, x1 * 1.08, y1 * 0.92, z_end),
            ], [0.046 * s, 0.060 * s, 0.048 * s, 0.012 * s], 5 if hq else 3, col)

    # 4. Sculpted silver chin goatee (clean tan jawline), snarling teeth, furrowed brows, and forked crimson scar.
    with mb.bound_to("head"):
        # Pointed silver-white goatee strictly on the chin (no full beard covering cheeks).
        mb.plate([
            _at(ctx, -0.068, -0.155, -0.135),
            _at(ctx, 0.068, -0.155, -0.135),
            _at(ctx, 0.052, -0.175, -0.195),
            _at(ctx, 0.0, -0.185, -0.245),
            _at(ctx, -0.052, -0.175, -0.195),
        ], 0.045 * s, "hair_white")
        if hq:
            mb.plate([
                _at(ctx, -0.032, -0.176, -0.145),
                _at(ctx, 0.032, -0.176, -0.145),
                _at(ctx, 0.0, -0.195, -0.235),
            ], 0.024 * s, "hair_gray")

        # Exaggerated forked crimson scar across right forehead, eye, and cheek (visible in HQ and LQ).
        mb.path([
            _at(ctx, -0.042, -0.198, 0.145),
            _at(ctx, -0.078, -0.212, 0.045),
            _at(ctx, -0.088, -0.208, -0.035),
            _at(ctx, -0.102, -0.195, -0.115),
        ], [0.007 * s, 0.014 * s, 0.012 * s, 0.005 * s], 4 if hq else 3, "gem_red")
        # Secondary outer fork down right cheek.
        mb.path([
            _at(ctx, -0.082, -0.208, 0.015),
            _at(ctx, -0.125, -0.196, -0.045),
            _at(ctx, -0.148, -0.178, -0.115),
        ], [0.006 * s, 0.011 * s, 0.005 * s], 4 if hq else 3, "gem_red")

        # Furious snarling mouth with clenched white teeth & heavy angry silver-grey brows.
        if hq:
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.025, -0.198, 0.056), _at(ctx, sign * 0.122, -0.174, 0.092), 0.013 * s, sides=4, color="hair_gray")
            mb.box(tuple(_at(ctx, 0.0, -0.184, -0.098)), (0.096 * s, 0.024 * s, 0.038 * s), "abyss")
            mb.box(tuple(_at(ctx, 0.0, -0.190, -0.098)), (0.082 * s, 0.016 * s, 0.024 * s), "eye_white")
            mb.box(tuple(_at(ctx, 0.0, -0.196, -0.098)), (0.082 * s, 0.008 * s, 0.005 * s), "abyss")
        else:
            mb.box(tuple(_at(ctx, 0.0, -0.176, -0.098)), (0.086 * s, 0.024 * s, 0.030 * s), "abyss")
            mb.box(tuple(_at(ctx, 0.0, -0.184, -0.098)), (0.072 * s, 0.014 * s, 0.018 * s), "eye_white")


def _groom_side(ctx, az, z, lift, w=0.0):
    """A head-relative (x, y, z, half-width) lock point, lifted off the skull at az degrees from the front, towards the
    character's left, and height z. LQ's straighter locks stand a little higher."""
    a, r = math.radians(az), 0.2 * math.sqrt(max(0.0, 1 - (z / 0.22) ** 2))
    p = Vector((math.sin(a) * r, -math.cos(a) * r, z))
    p += Vector((p.x / 0.04, p.y / 0.04, p.z / 0.0484)).normalized() * (lift + (0.0 if ctx.hq else 0.008))
    return p.x, p.y, p.z, w


def _groom_over(ctx, x, turn, lift, w=0.0):
    """Like _groom_side, but for locks running from front to back: turn is 0 at the face, 90 on top and 180 behind."""
    k, t = math.sqrt(max(0.0, 1 - (x / 0.2) ** 2)), math.radians(turn)
    p = Vector((x, -0.2 * k * math.cos(t), 0.22 * k * math.sin(t)))
    p += Vector((p.x / 0.04, p.y / 0.04, p.z / 0.0484)).normalized() * (lift + (0.0 if ctx.hq else 0.008))
    return p.x, p.y, p.z, w


def _groom_mirror(half):
    """A whole hairline from its left half, given as (azimuth, z) from the middle of the forehead to the nape at 180."""
    return [(-a, z) for a, z in half[::-1] if 0 < a < 180] + list(half)


def _groom_scalp(ctx, hem, lift, color):
    """The closed layer of hair under the locks: it covers the whole skull down to hem, a hairline of (azimuth, z) points
    running once round the head, and turns under at the edge. lift(azimuth, u) is its height off the skull, with u 0 at
    the hairline and 1 at the crown."""
    hem, rows, rings = hem[::-1], 6 if ctx.hq else 4, []
    for i in range(rows + 1):
        u, ring = 1 - i / rows, []
        for az, z in hem:
            low = math.asin(z / 0.22)
            ring.append(_at(ctx, *_groom_side(ctx, az, 0.22 * math.sin(low + (math.radians(78) - low) * u), lift(az, u))[:3]))
        rings.append(ring)
    rings.append([_at(ctx, *_groom_side(ctx, az, z + 0.012, -0.03)[:3]) for az, z in hem])
    with ctx.mb.bound_to("head"):
        ctx.mb.loft(rings, color, smooth=ctx.hq)


def _groom_locks(ctx, locks, tones, thick=0.018, wide=1.25):
    """Locks over a _groom_scalp. Each is (points, streak, lit side, whether LQ has it too); see _vane_lock."""
    with ctx.mb.bound_to("head"):
        for run, streak, lit, low_too in locks:
            if ctx.hq or low_too:
                _vane_lock(ctx, run, len(run) + 2 if ctx.hq else 5 if len(run) > 5 else 4, thick, streak, lit, wide, tones)


def _groom_braid(ctx, run, n, wide, tones, bone=lambda _u: "head", tail=0.0):
    """A plait of n segments down head-relative run points: plump strands crossing in from each side over a solid core.
    bone(u) names the bone each part follows, so a long braid bends between head and chest instead of tearing. tail
    ends it in a tie and a loose tuft that long. tones are (main, light, shade)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    fine = [_at(ctx, *p[:3]) for p in _cr_curve(run, n * 8 + 1)]
    size = wide * s

    def at(u):
        """Position, direction, and the outward and sideways directions at u, from 0 to 1."""
        f = max(0.0, min(1.0, u)) * (len(fine) - 1)
        i = min(int(f), len(fine) - 2)
        along = (fine[min(i + 2, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
        p = fine[i].lerp(fine[i + 1], f - i)
        out = Vector((p.x, p.y - 0.02 * s, 0.0))
        out = (out - along * out.dot(along)).normalized()
        return p, along, out, along.cross(out)

    def tube(stations, sides, color, flat=1.0):
        """Rings of (u, sideways, outward, radius), each on its own bone."""
        first, rings = len(mb.verts), []
        for u, across, up, r in stations:
            p, _along, out, side = at(u)
            rings.append([p + side * (across + r * math.cos(a)) * size + out * (up + r * flat * math.sin(a)) * size for a in (2 * math.pi * (j + 0.5) / sides for j in range(sides))])
        mb.loft(rings, color, smooth=hq)
        for i, station in enumerate(stations):
            mb.vert_bones[first + i * sides:first + (i + 1) * sides] = [bone(station[0])] * sides

    with mb.bound_to("head"):
        if hq:
            tube([(k / n, 0, 0, 0.62) for k in range(n + 1)], 4, tones[2])
            for k in range(2 * n - 1):
                u, sign, thin = k / (2 * n), 1 if k % 2 else -1, 1 - 0.2 * k / (2 * n)
                tube([(u - 0.15 / n, sign * 0.74, 0.1, 0.26 * thin), (u + 0.4 / n, sign * 0.56, 0.34, 0.52 * thin), (u + 1.1 / n, -sign * 0.2, 0.42, 0.2 * thin)], 4, tones[1] if k % 6 == 1 else tones[0])
        else:
            tube([(k / (2 * n), 0, 0.15, 1.15 if k % 2 else 0.68) for k in range(2 * n + 1)], 4, lambda i, _j: tones[0] if i % 4 < 2 else tones[2])
        if tail:
            with mb.bound_to(bone(1.0)):
                end, along, _out, _side = at(1.0)
                mb.tube(end - along * 0.012 * s, end + along * 0.022 * s, size * 0.8, size * 0.8, sides=6 if hq else 4, color="leather_dark")
                mb.path([end + along * 0.015 * s, end + along * tail * 0.45 * s, end + along * tail * s], [size * 0.6, size * 0.85, 0.004 * s], 5 if hq else 4, tones[0], smooth=hq)


def _groom_short_sides(ctx, tones, thick=0.014, nape=-0.112, extra=0.0):
    """Short, tapered sides and nape combed back over and behind the ears, with a sideburn in front of each, and the ears."""
    hq, locks = ctx.hq, []

    def p(az, z, lift, w):
        return _groom_side(ctx, az, z, lift + extra, w)
    for sign in (1, -1):
        locks += [
            ([p(sign * 56, 0.1, 0.007, 0.007), p(sign * 76, 0.104, 0.018, 0.026), p(sign * 102, 0.092, 0.021, 0.032), p(sign * 130, 0.045, 0.02, 0.035), p(sign * 152, -0.02, 0.018, 0.03), p(sign * 162, -0.075, 0.014, 0.006)], 0, sign, True),
            ([p(sign * 68, 0.066, 0.006, 0.006), p(sign * 84, 0.072, 0.017, 0.018), p(sign * 106, 0.058, 0.019, 0.026), p(sign * 124, 0.005, 0.018, 0.032), p(sign * 134, -0.05, 0.015, 0.024), p(sign * 139, nape + 0.012, 0.012, 0.004)], 0, sign, True),
            ([p(sign * 68, 0.09, 0.01, 0.018), p(sign * 70, 0.035, 0.014, 0.025), p(sign * 70, -0.005, 0.013, 0.02), p(sign * 69, -0.05, 0.01, 0.004)], 0, -sign, hq),
            ([p(sign * 164, 0.02, 0.016, 0.03), p(sign * 161, -0.03, 0.018, 0.036), p(sign * 158, -0.075, 0.014, 0.026), p(sign * 160, nape - 0.002, 0.011, 0.004)], 0, sign, True)]
    locks.append(([p(180, 0.03, 0.017, 0.03), p(181, -0.03, 0.02, 0.036), p(179, -0.08, 0.016, 0.026), p(181, nape - 0.006, 0.012, 0.004)], 0, 1, hq))
    _groom_locks(ctx, locks, tones, thick)
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            _cr_ear(ctx, sign)


def _vaelen_hair(ctx):
    """Vaelen's hair, from his portrait: silver-grey, combed straight back in ridges from a high hairline with a slight
    peak, over short, darker sides."""
    top, sides = (ctx.hero.hair, "hair_gray", "rock_dark"), ("rock_dark", "hair_gray", "hair_black")
    half = [(0, 0.12), (18, 0.144), (38, 0.14), (54, 0.105), (62, 0.04), (66, -0.034), (73, -0.034), (79, 0.03), (84, 0.056), (104, 0.056), (117, -0.025), (136, -0.1), (158, -0.128), (180, -0.133)]
    if not ctx.hq:
        half = [(0, 0.12), (30, 0.142), (57, 0.1), (64, -0.035), (79, -0.03), (86, 0.05), (108, 0.04), (140, -0.09), (180, -0.106)]
    with _vane_tones(ctx, "rock_dark", "hair_white", "hair_black"):
        _groom_scalp(ctx, _groom_mirror(half), lambda az, u: 0.012 + (0.016 if ctx.hq else 0.002) * math.sin(u * math.pi / 2), "rock_dark")
        _groom_short_sides(ctx, sides, nape=-0.136 if ctx.hq else -0.112)
        locks = []
        for x, start, streak in ((-0.122, 45, 0), (0.122, 45, 0), (-0.083, 46, 0), (0.083, 46, 0), (0.042, 42, 0), (-0.042, 42, 1), (0.0, 34, 0)):
            locks.append(([_groom_over(ctx, x, start, 0.01, 0.018), _groom_over(ctx, x * 1.04, start + 20, 0.032, 0.025), _groom_over(ctx, x * 1.03, 95, 0.036, 0.029), _groom_over(ctx, x * 0.93, 130, 0.03, 0.028), _groom_over(ctx, x * 0.75, 162, 0.024, 0.021), _groom_over(ctx, x * 0.6, 186, 0.016, 0.005)], streak, 1 if x >= 0 else -1, abs(x) < 0.1))
        _groom_locks(ctx, locks, top, 0.018, 1.05)


def _marshal_hair(ctx):
    """Aurelia Vance's hair, from her portrait: thick and platinum white, swept up off the forehead and back in tall
    waves, over short, tapered sides. It ends at the nape."""
    tones = (ctx.hero.hair, "cloud", "cloud_shade")
    half = [(0, 0.126), (20, 0.136), (40, 0.128), (55, 0.095), (62, 0.04), (66, -0.034), (73, -0.034), (79, 0.03), (84, 0.056), (104, 0.056), (117, -0.02), (136, -0.085), (158, -0.104), (180, -0.108)]
    if not ctx.hq:
        half = [(0, 0.126), (30, 0.134), (57, 0.09), (65, -0.02), (79, -0.02), (86, 0.05), (108, 0.04), (140, -0.09), (180, -0.106)]
    with _vane_tones(ctx, *tones):
        _groom_scalp(ctx, _groom_mirror(half), lambda az, u: 0.012 + (0.058 if ctx.hq else 0.04) * u ** 1.4, "cloud_shade")
        _groom_short_sides(ctx, tones)
        locks = []
        for x, start, tall, w, streak, low_too in ((-0.142, 44, 0.7, 0.036, 0, True), (0.142, 44, 0.75, 0.036, 0, True), (-0.098, 45, 0.88, 0.04, 0, True), (0.1, 45, 0.92, 0.04, 1, True), (-0.05, 41, 1.0, 0.04, 1, True), (0.052, 41, 1.1, 0.041, 0, True), (0.0, 36, 1.16, 0.038, 0, True)):
            locks.append(([_groom_over(ctx, x, start, 0.008, w * 0.65), _groom_over(ctx, x * 1.04 + 0.008, start + 13, 0.045 * tall, w * 0.95), _groom_over(ctx, x * 1.06 + 0.008, 76, 0.074 * tall, w), _groom_over(ctx, x * 1.02 - 0.008, 106, 0.068 * tall, w), _groom_over(ctx, x * 0.9 - 0.01, 138, 0.045 * tall, w * 0.92), _groom_over(ctx, x * 0.68, 168, 0.028, w * 0.7), _groom_over(ctx, x * 0.5 + 0.006, 192, 0.016, 0.005)], streak, 1 if x >= 0 else -1, low_too))
        _groom_locks(ctx, locks, tones, 0.03, 1.08)


def _tessa_hair(ctx):
    """Tessa's dark auburn hair, from her portrait: parted on her left, with a long fringe swept across and down past her
    right cheek; her left side drawn tight into a small braid above the ear; and a long braid from the back of her head,
    forward over her right shoulder."""
    hq = ctx.hq
    tones = ("wood_red", "wood_red", "velvet")
    hem = [(-160, -0.133), (-135, -0.13), (-110, -0.125), (-90, -0.12), (-72, -0.105), (-60, 0.02), (-45, 0.1), (-22, 0.142), (0, 0.15), (22, 0.15), (42, 0.136), (57, 0.1), (63, 0.04), (67, -0.03), (73, -0.03), (79, 0.03), (84, 0.056), (104, 0.056), (117, -0.025), (136, -0.1), (158, -0.128), (180, -0.133)]
    if not hq:
        hem = [(-140, -0.104), (-105, -0.1), (-74, -0.09), (-58, 0.03), (-32, 0.13), (0, 0.15), (32, 0.144), (58, 0.095), (66, 0.0), (78, 0.0), (86, 0.05), (108, 0.04), (140, -0.09), (180, -0.106)]

    def p(az, z, lift, w):
        return _groom_side(ctx, az, z, lift, w)

    def o(x, turn, lift, w):
        return _groom_over(ctx, x, turn, lift, w)

    locks = [
        # Her left: drawn back tight from the hairline and round the back towards the braid.
        ([p(68, 0.09, 0.01, 0.018), p(70, 0.035, 0.014, 0.024), p(70, -0.005, 0.013, 0.019), p(69, -0.047, 0.01, 0.004)], 0, -1, hq),
        ([p(104, 0.066, 0.01, 0.012), p(126, 0.015, 0.018, 0.034), p(146, -0.05, 0.02, 0.038), p(168, -0.093, 0.02, 0.032), p(194, -0.112, 0.02, 0.01)], 0, 1, True),
        ([p(38, 0.146, 0.01, 0.014), p(62, 0.13, 0.018, 0.026), p(92, 0.12, 0.022, 0.032), p(126, 0.075, 0.024, 0.038), p(156, 0.01, 0.026, 0.038), p(186, -0.05, 0.028, 0.032), p(208, -0.095, 0.028, 0.012)], 0, 1, True),
        ([o(0.074, 54, 0.012, 0.018), o(0.105, 74, 0.028, 0.03), o(0.112, 104, 0.034, 0.036), o(0.08, 138, 0.034, 0.04), p(172, 0.045, 0.034, 0.042), p(194, -0.03, 0.034, 0.036), p(212, -0.09, 0.032, 0.014)], 0, 1, True),
        # From the parting over the top and down her right side, back to front.
        ([o(0.066, 128, 0.016, 0.012), o(0.01, 136, 0.042, 0.04), p(-166, 0.09, 0.042, 0.046), p(-158, 0.01, 0.036, 0.044), p(-150, -0.055, 0.032, 0.034), p(-146, -0.104, 0.028, 0.012)], 0, -1, True),
        ([o(0.064, 116, 0.016, 0.012), o(-0.01, 121, 0.046, 0.04), p(-146, 0.115, 0.044, 0.046), p(-145, 0.03, 0.034, 0.042), p(-145, -0.045, 0.028, 0.034), p(-145, -0.115, 0.024, 0.012)], 0, -1, hq),
        ([o(0.066, 104, 0.016, 0.012), o(-0.02, 108, 0.05, 0.042), o(-0.095, 116, 0.05, 0.048), p(-126, 0.07, 0.042, 0.048), p(-134, -0.01, 0.036, 0.042), p(-140, -0.075, 0.032, 0.03), p(-142, -0.124, 0.026, 0.01)], 0, -1, True),
        ([o(0.066, 82, 0.016, 0.012), o(-0.02, 82, 0.054, 0.042), o(-0.1, 84, 0.054, 0.048), p(-94, 0.095, 0.046, 0.05), p(-99, 0.02, 0.038, 0.048), p(-108, -0.055, 0.034, 0.038), p(-120, -0.128, 0.03, 0.01)], 0, -1, True),
        ([o(0.066, 66, 0.016, 0.012), o(-0.005, 65, 0.052, 0.038), o(-0.08, 64, 0.056, 0.046), p(-68, 0.105, 0.05, 0.05), p(-74, 0.025, 0.04, 0.048), p(-76, -0.055, 0.036, 0.038), p(-70, -0.135, 0.036, 0.004)], 1, -1, True),
        ([o(0.06, 50, 0.014, 0.02), o(0.008, 50, 0.042, 0.034), o(-0.06, 48, 0.052, 0.042), p(-45, 0.1, 0.048, 0.044), p(-51, 0.025, 0.04, 0.04), p(-55, -0.06, 0.038, 0.034), p(-47, -0.16, 0.036, 0.004)], 0, -1, True)]

    def bone(u):
        return "head" if u < 0.2 else "neck" if u < 0.34 else "chest"
    with _vane_tones(ctx, *tones):
        _groom_scalp(ctx, hem, lambda az, u: 0.012 + (0.014 if 0 < az < 150 else 0.024) * math.sin(u * math.pi / 2), "wood_red")
        _groom_locks(ctx, locks, tones, 0.02, 1.1)
        side = [p(az, z, lift if hq else lift * 0.7, 0) for az, z, lift in ((56, 0.106, 0.008), (74, 0.095, 0.026), (96, 0.088, 0.032), (120, 0.055, 0.034), (142, 0.0, 0.034), (166, -0.06, 0.028))]
        _groom_braid(ctx, side, 7 if hq else 5, 0.027, tones)
        long = [(-0.115, 0.168, -0.06), (-0.186, 0.1, -0.105), (-0.222, 0.01, -0.14), (-0.212, -0.085, -0.185), (-0.186, -0.165, -0.27), (-0.165, -0.196, -0.38), (-0.158, -0.2, -0.49)]
        _groom_braid(ctx, long, 9 if hq else 5, 0.038, tones, bone, 0.085)
    with ctx.mb.bound_to("head"):
        _cr_ear(ctx, 1)


def _aurelius_hair(ctx):
    """Aurelius Vance's cropped grey hair, from his portrait: combed forward to a short, choppy fringe under the laurel,
    with short sideburns, and hair right round under the crest."""
    hq, tones = ctx.hq, (ctx.hero.hair, "hair_white", "rock_dark")
    half = [(0, 0.098), (20, 0.1), (38, 0.096), (50, 0.07), (62, 0.03), (66, -0.03), (73, -0.03), (79, 0.03), (84, 0.056), (104, 0.056), (117, -0.02), (136, -0.09), (158, -0.12), (180, -0.126)]
    if not hq:
        half = [(0, 0.088), (30, 0.09), (52, 0.07), (62, -0.03), (79, -0.025), (86, 0.05), (108, 0.04), (140, -0.095), (180, -0.122)]

    def p(az, z, lift, w):
        return _groom_side(ctx, az, z, lift, w)

    def o(x, turn, lift, w):
        return _groom_over(ctx, x, turn, lift, w)

    locks = []
    # The crown, inside the wreath: short locks forward to its front edge and back to its rear, either side of the crest.
    for x, streak, low_too in ((-0.115, 0, True), (0.115, 1, True), (-0.062, 1, True), (0.062, 0, True)):
        side = 1 if x > 0 else -1
        locks += [([o(x, 112, 0.026, 0.03), o(x * 1.02, 88, 0.032, 0.034), o(x, 66, 0.032, 0.03), (x * 0.94, -0.186 + 0.4 * abs(x), 0.158, 0.004)], streak, side, low_too),
                  ([o(x, 100, 0.022, 0.03), o(x * 1.02, 120, 0.028, 0.034), o(x, 138, 0.026, 0.026), o(x * 0.95, 152, 0.022, 0.006)], 0, side, hq)]
    locks.append(([o(0.0, 100, 0.028, 0.05), o(0.0, 82, 0.034, 0.055), o(0.0, 64, 0.034, 0.045), (0.006, -0.188, 0.158, 0.004)], 0, 1, True))
    # Below it: the fringe, the temples, and cropped layers down to the nape.
    fringe = ((-3.8, 0.058, 0.015, 1), (4.2, 0.066, 0.015, 0)) if hq else ((-32, 0.066, 0.026, 0), (-11, 0.056, 0.026, 1), (11, 0.064, 0.026, 0), (32, 0.058, 0.026, 0))
    for az, z, w, streak in fringe:
        locks.append(([p(az * 1.1, 0.125, 0.016, w), p(az * 1.1, 0.1, 0.018, w), p(az, z + 0.02, 0.016 if hq else -0.002, w * 0.8), p(az * 0.8, z, 0.014 if hq else -0.022, 0.003)], streak, 1, True))
    for sign in (1, -1):
        locks += [([p(sign * 47, 0.115, 0.014, 0.018), p(sign * 51, 0.08, 0.017, 0.022), p(sign * 54, 0.045, 0.015, 0.016), p(sign * 50, 0.012, 0.012, 0.003)], int(sign > 0), sign, hq),
                  ([p(sign * 69, 0.1, 0.014, 0.024), p(sign * 69, 0.045, 0.016, 0.028), p(sign * 70, 0.0, 0.014, 0.022), p(sign * 68, -0.045, 0.011, 0.004)], 0, -sign, True),
                  ([p(sign * 88, 0.115, 0.015, 0.026), p(sign * 92, 0.09, 0.019, 0.03), p(sign * 97, 0.07, 0.019, 0.022), p(sign * 104, 0.05, 0.016, 0.004)], 0, sign, hq),
                  ([p(sign * 112, 0.1, 0.018, 0.034), p(sign * 116, 0.05, 0.022, 0.038), p(sign * 119, 0.005, 0.018, 0.026), p(sign * 122, -0.045, 0.012, 0.004)], 0, sign, True),
                  ([p(sign * 138, 0.02, 0.016, 0.034), p(sign * 140, -0.03, 0.02, 0.036), p(sign * 142, -0.07, 0.016, 0.024), p(sign * 146, -0.112, 0.011, 0.004)], 0, sign, True),
                  ([p(sign * 166, 0.0, 0.016, 0.034), p(sign * 164, -0.05, 0.02, 0.036), p(sign * 166, -0.09, 0.016, 0.026), p(sign * 162, -0.136, 0.011, 0.004)], 0, sign, True),
                  ([p(sign * 148, 0.1, 0.02, 0.036), p(sign * 150, 0.05, 0.026, 0.042), p(sign * 152, 0.005, 0.022, 0.03), p(sign * 156, -0.042, 0.016, 0.004)], int(sign < 0), sign, True)]
    locks.append(([p(180, 0.1, 0.02, 0.036), p(181, 0.045, 0.026, 0.042), p(179, -0.005, 0.022, 0.032), p(183, -0.058, 0.016, 0.004)], 0, 1, True))
    with _vane_tones(ctx, *tones):
        _groom_scalp(ctx, _groom_mirror(half), lambda az, u: 0.013 + 0.01 * u, "rock_dark")
        _groom_locks(ctx, locks, tones, 0.016, 1.1)
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            _cr_ear(ctx, sign)


def exchequer_vaelen(ctx):
    """Lord-Exchequer Vaelen: slim aristocratic Arch-Treasurer in velvet-and-gold coat,
    slicked silver hair, gold monocle on chain, treasury ledger medallion, and high starched collar."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    long_coat(ctx, "velvet", "gold_dark", tail_len=0.46)
    sash(ctx, "gold", tail=False)
    with mb.bound_to("chest"):
        high_collar(ctx, "gold")
        for sign in (1, -1):
            mb.box((sign * 0.25 * w * s, 0, 1.33 * s), (0.14 * s, 0.14 * s, 0.036 * s), "gold", top_scale=0.82)
        for z in ((1.28, 1.21, 1.14, 1.07) if hq else (1.24, 1.12)):
            for sign in (1, -1):
                x = sign * 0.11 * w * s
                y = _surface_y(ctx, _COAT_FRONT, x, z * s) - 0.01 * s
                mb.sphere((x, y, z * s), 0.013 * s, 5 if hq else 3, 3, "gold", smooth=False)
        # Treasury seal medallion at chest center.
        my = _surface_y(ctx, _COAT_FRONT, 0.0, 1.25 * s) - 0.018 * s
        mb.box((0.0, my, 1.25 * s), (0.065 * s, 0.016 * s, 0.065 * s), "gold")
        mb.sphere((0.0, my - 0.01 * s, 1.25 * s), 0.018 * s, 6 if hq else 4, 3, "gem_red", smooth=False)
    _boot_cuffs(ctx, "gold_dark", flare=1.08)
    _vaelen_hair(ctx)
    with mb.bound_to("head"):
        # Gold-rimmed monocle over right eye (-X) with chain.
        rim = [_at(ctx, -0.078 + 0.042 * math.cos(a), -0.20, 0.03 + 0.042 * math.sin(a)) for a in [2 * math.pi * k / (10 if hq else 6) for k in range(11 if hq else 7)]]
        mb.path(rim, [0.006 * s] * len(rim), 4 if hq else 3, "gold")
        if hq:
            mb.path([rim[7], _at(ctx, -0.11, -0.19, -0.11), _at(ctx, -0.10, -0.15, -0.24)], [0.003 * s] * 3, 3, "gold")
        mb.sphere(_at(ctx, 0, -0.184, -0.11), (0.024 * s, 0.008 * s, 0.009 * s), 5 if hq else 3, 2, "skin_dark", smooth=False)


def regulator_brask(ctx):
    """Regulator Brask, the Crown's pressure engineer and Odessa's old jailer: portly, florid and pleased with
    himself. Ginger mutton-chop sideburns and a waxed moustache under a navy peaked cap with a brass gear badge,
    a brass jeweller's loupe clamped over his right eye. A navy-and-gold frock coat strained over a round belly,
    gold epaulettes, a gaudy row of medals and a brass pressure gauge pinned on like an order of merit. A tool
    belt of gauges and, at his hip, an iron ring of keys: one of them still opens the chain he kept on Odessa."""
    mb, q, s, w, g, hq = ctx.mb, ctx.q, ctx.s, ctx.w, ctx.g, ctx.hq
    long_coat(ctx, "navy", "navy", tail_len=0.36)
    epaulettes(ctx, "gold")
    medals(ctx)
    tool_belt(ctx)
    keyring(ctx)
    _boot_cuffs(ctx, "navy", flare=1.06)
    with mb.bound_to("chest"):
        high_collar(ctx, "navy")
        # Brass buttons straining down the coat front.
        for z in ((1.27, 1.19, 1.11, 1.03) if hq else (1.15,)):
            y = _surface_y(ctx, _COAT_FRONT, 0.0, z * s) - 0.008 * s
            mb.sphere((0.0, y, z * s), 0.014 * s, 5 if hq else 3, 3, "brass", smooth=False)
        # The pressure gauge he wears like a medal: a brass bezel round a glass face, a red needle.
        gx, gz = -0.13, 1.2
        gy = _surface_y(ctx, _COAT_FRONT, gx * s, gz * s) - 0.012 * s
        with mb.xf(Matrix.Translation((gx * w * s, gy, gz * s)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.05 * s, -0.012 * s), (0.05 * s, 0.012 * s)], 10 if hq else 6, "brass", smooth=False)
            mb.lathe([(0.038 * s, 0.0), (0.038 * s, 0.016 * s)], 10 if hq else 6, "cloth_white", smooth=False)
        if hq:
            mb.box((gx * w * s + 0.012 * s, gy - 0.018 * s, gz * s + 0.01 * s), (0.006 * s, 0.004 * s, 0.032 * s), "gem_red")
    with mb.bound_to("head"):
        # Bald crown: a fringe of ginger round the back and sides, under the cap.
        for sign in (1, -1):
            mb.sphere(_at(ctx, sign * 0.175, 0.05, 0.0), (0.04 * s, 0.11 * s, 0.07 * s), 6 if hq else 4, 3, ctx.hero.hair, smooth=False)
            # Mutton chops: thick ginger wedges down each cheek to the jaw.
            mb.plate([_at(ctx, sign * 0.185, -0.04, 0.02), _at(ctx, sign * 0.19, -0.1, -0.06),
                      _at(ctx, sign * 0.13, -0.16, -0.13), _at(ctx, sign * 0.1, -0.17, -0.05)], 0.05 * s, ctx.hero.hair)
        mb.sphere(_at(ctx, 0.0, 0.15, -0.02), (0.15 * s, 0.06 * s, 0.07 * s), 6 if hq else 4, 3, ctx.hero.hair, smooth=False)
        # A waxed moustache with upturned tips.
        for sign in (1, -1):
            mb.path([_at(ctx, 0.0, -0.215, -0.075), _at(ctx, sign * 0.07, -0.21, -0.085),
                     _at(ctx, sign * 0.12, -0.19, -0.06)], [0.022 * s, 0.018 * s, 0.006 * s], 5 if hq else 3, ctx.hero.hair)
        # Brass jeweller's loupe over the right eye (-X).
        with mb.xf(Matrix.Translation(_at(ctx, -0.075, -0.215, 0.03)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.04 * s, 0.0), (0.032 * s, 0.05 * s)], 10 if hq else 6, "brass", smooth=False)
            mb.lathe([(0.028 * s, 0.05 * s), (0.028 * s, 0.055 * s)], 10 if hq else 6, "glass", smooth=False)
        if hq:
            mb.tube(_at(ctx, -0.11, -0.2, 0.05), _at(ctx, -0.2, -0.04, 0.06), 0.006 * s, sides=3, color="leather_dark")
    hat_officer(ctx, "navy")
    with mb.bound_to("head"):
        # Gear badge over the cap's gold plate.
        with mb.xf(Matrix.Translation(_at(ctx, 0, -0.245, 0.16)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            teeth = 8 if hq else 5
            mb.lathe([(0.04 * s, -0.006 * s), (0.04 * s, 0.006 * s)], teeth * 2, "brass", smooth=False)
        if hq:
            for i in range(8):
                a = 2 * math.pi * i / 8
                mb.box(tuple(_at(ctx, 0.047 * math.cos(a), -0.245, 0.16 + 0.047 * math.sin(a))), (0.014 * s, 0.012 * s, 0.014 * s), "brass")


def marshal_vance(ctx):
    """High-Marshal Aurelia Vance: ivory-and-gold Praetorian cuirass, layered pauldrons,
    crimson-lined cape, high collar, platinum hair swept up and back, and imperial star crest."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    cuirass(ctx, "cloth_white", "gold")
    pauldrons(ctx, "gold", spiked=False, trim="gem_red")
    cape(ctx, "velvet", length=0.38, lining="cloth_white")
    sash(ctx, "gold", tail=True)
    _boot_cuffs(ctx, "cloth_white", flare=1.12, cords="gold")
    with mb.bound_to("chest"):
        high_collar(ctx, "gold")
        my = _surface_y(ctx, _COAT_FRONT, 0.0, 1.24 * s) - 0.026 * s
        mb.box((0.0, my, 1.24 * s), (0.068 * s, 0.015 * s, 0.022 * s), "gold")
        mb.box((0.0, my, 1.24 * s), (0.022 * s, 0.015 * s, 0.068 * s), "gold")
    _marshal_hair(ctx)


def _emperor_crown(ctx, cracked=False):
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        sides = 10 if hq else 6
        with mb.xf(Matrix.Translation(ctx.centre)):
            mb.lathe([(0.19 * s, 0.11 * s), (0.21 * s, 0.19 * s), (0.19 * s, 0.20 * s)], sides, "gold", smooth=False)
        spikes = 6 if hq else 4
        for i in range(spikes):
            a = 2 * math.pi * i / spikes + 0.25
            px, py = 0.19 * s * math.cos(a), 0.19 * s * math.sin(a)
            lift = (0.04 if cracked and i % 2 == 1 else 0.0)
            mb.tube(_at(ctx, px / s, py / s, 0.17 + lift), _at(ctx, px * 1.1 / s, py * 1.1 / s, 0.28 + lift), 0.024 * s, 0.005 * s, sides=4 if hq else 3, color="liftstone" if cracked and i == 0 else "gold")
        mb.sphere(_at(ctx, 0.0, -0.20, 0.16), 0.024 * s, 6 if hq else 4, 3, "liftstone", smooth=False)


def _leaf(ctx, root, tip, out, wide, thick, color):
    """One laurel leaf: a closed, ridged diamond from root to tip (scaled points), its ridge facing out."""
    mb, s = ctx.mb, ctx.s
    along, middle = (tip - root).normalized(), root.lerp(tip, 0.45)
    out = (out - along * out.dot(along)).normalized()
    side = along.cross(out) * wide * s
    rim = [mb._push(p) for p in (root, middle + side, tip, middle - side)]
    top, under = mb._push(middle + out * thick * s), mb._push(middle - out * thick * 0.6 * s)
    for k in range(4):
        a, b = rim[k], rim[(k + 1) % 4]
        mb.faces += [((a, b, top), color, False), ((b, a, under), color, False)]


def _crown_gear(ctx, at, normal, r, teeth, fine=True):
    """A gold gear standing on a surface at a scaled point: teeth, a sunk ring with spokes across it, and a hub."""
    mb = ctx.mb
    shape = ((0.0, 0.8), (0.13, 1), (0.45, 1), (0.58, 0.8)) if ctx.hq else ((0.25, 1), (0.75, 0.76))
    rim = [(2 * math.pi * (k + t) / teeth, u * r) for k in range(teeth) for t, u in shape]
    with mb.xf(_scrap_facing(ctx, at, normal)):
        mb.loft([[(q * math.cos(a), q * math.sin(a), z) for a, q in rim] for z in (-0.012, 0.012)], "gold")
        if ctx.hq and fine:
            mb.lathe([(r * 0.62, 0.0), (r * 0.6, 0.0138)], 8, "leather", smooth=False)
            for turn in (45, 135):
                with mb.xf(Matrix.Rotation(math.radians(turn), 4, "Z")):
                    mb.box((0, 0, 0.012), (r * 1.24, r * 0.13, 0.013), "gold_dark")
        if ctx.hq or fine:
            mb.lathe([(r * (0.3 if fine else 0.46), 0.008), (r * 0.16, 0.026)], (6 if fine else 5) if ctx.hq else 4, "gold" if fine and ctx.hq else "leather", smooth=False)


def _corvus_crown(ctx):
    """The crown of Aurelius Corvus: a broad band with a great gear at the front and a smaller one each side of it, and a
    laurel branch rising from each temple in separate gold leaves."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 12 if hq else 8

    def on(az, up, lift=0.0):
        """A point on the band: up runs from 0 at its lower edge to 1 at its upper one."""
        a = math.radians(az)
        front = max(0.0, math.cos(a)) ** 2
        low, high = 0.086 + 0.02 * front, 0.156 + 0.04 * front
        r = 0.224 - 0.022 * front + 0.004 * up + lift + (0.0 if hq else 0.006)
        return _at(ctx, r * math.sin(a), 0.004 - r * math.cos(a), low + (high - low) * up)
    section = ((0, 0.006), (0.24, 0.002), (0.78, 0.002), (1, 0.006), (1, -0.016), (0, -0.016)) if hq else ((0, 0), (1, 0), (1, -0.02), (0, -0.02))
    with mb.bound_to("head"):
        mb.loft([[on(360 * k / n, up, lift) for k in range(n)] for up, lift in section + section[:1]], lambda i, _j: "gold_dark" if i == (1 if hq else 9) else "gold", caps=(False, False))
        _crown_gear(ctx, on(0, 0.92, 0.012), (0, -1, 0.06), 0.072, 8 if hq else 6)
        for sign in (1, -1):
            a = math.radians(sign * 27)
            _crown_gear(ctx, on(sign * 27, 0.66, 0.012), (math.sin(a), -math.cos(a), 0.05), 0.045, 5, False)
            # The branch: from behind the ear forward and up, past the side of the great gear.
            count = 6 if hq else 3
            def stem(t):
                az = math.radians(sign * (112 - 70 * t))
                r = 0.243 - 0.018 * t + (0.0 if hq else 0.006)
                return _at(ctx, r * math.sin(az), 0.004 - r * math.cos(az), 0.105 + (0.19 if hq else 0.16) * t ** 1.2)
            for k in range(count):
                t = (k + 0.2) / count
                root, ahead = stem(t), stem(t + 0.06)
                along = (ahead - root).normalized()
                out = Vector((root.x, root.y, 0)).normalized()
                up = along.cross(out).normalized()
                up = up if up.z > 0 else -up
                size = (0.1 if hq else 0.135) * s * (1 - 0.2 * t)
                for way in (0.6, -0.5) if hq else (0.32, -0.34):  # LQ's few leaves lie along the branch, or they read as horns.
                    tip = root + (along + up * way + out * 0.12).normalized() * size
                    _leaf(ctx, root, tip, out, 0.0245 if hq else 0.04, 0.012 if hq else 0.016, "gold" if way > 0 else "gold_dark")
            end = stem(0.96)
            if hq:
                _leaf(ctx, end, end + (stem(1.0) - stem(0.94)).normalized() * 0.08 * s, Vector((end.x, end.y, 0)), 0.022, 0.011, "gold")


_CORVUS_TONES = ("hair_white", "cloud", "cloud_shade")


def _corvus_head(ctx):
    """The Emperor's face and hair, from his portrait: silver-white hair swept straight back over the scalp and temples, a
    full, short, shaped beard, a separate moustache over a set mouth, grey brows, and the lines of a cold old man."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = _CORVUS_TONES
    mb.plain = set(mb.plain) | {"hair_white", "hair_gray", "skin_light", "skin_mid"}

    def p(az, z, lift, w=0.0):
        return _groom_side(ctx, az, z, lift, w)
    half = [(0, 0.15), (44, 0.135), (68, 0.03), (97, 0.01), (112, -0.08), (180, -0.135)] if hq else [(0, 0.15), (62, 0.08), (112, -0.02), (180, -0.13)]
    _groom_scalp(ctx, _groom_mirror(half), lambda az, u: 0.013 + 0.014 * u, "hair_gray" if hq else tones[0])
    over = [([_groom_over(ctx, x, 52, 0.012, 0.022), _groom_over(ctx, x * 1.12, 84, 0.036, 0.042), _groom_over(ctx, x * 1.14, 140, 0.036, 0.04), _groom_over(ctx, x * 0.9, 196, 0.02, 0.006)], lit, 1 if x > 0 else -1, low)
            for x, lit, low in ((-0.105, 0, False), (-0.038, 1, False), (0.038, 0, False), (0.105, 1, False))]
    if not hq:
        over = [([_groom_over(ctx, 0.0, a, h, w) for a, h, w in ((56, 0.01, 0.04), (88, 0.026, 0.066), (140, 0.026, 0.07), (196, 0.018, 0.045))], 1, 1, True)]
    for sign in (1, -1):
        over += [
            # Back over the ear to the nape, and the sideburn that runs down into the beard.
            ([p(sign * 58, 0.085, 0.01, 0.014), p(sign * 92, 0.07, 0.027, 0.034), p(sign * 132, 0.0, 0.028, 0.038), p(sign * 158, -0.095, 0.02, 0.005)], 1, sign, True),
            ([p(sign * 160, -0.0, 0.02, 0.034), p(sign * 158, -0.05, 0.026, 0.042), p(sign * 162, -0.09, 0.022, 0.03), p(sign * 168, -0.128, 0.012, 0.005)], int(sign > 0), sign, False)]
    _wound_locks(ctx, over, tones, 0.016, 1.3)

    def jaw(az, z, lift):
        """A point on the beard: it follows the skull, then runs down past the chin instead of under it."""
        a, low = math.radians(az), max(-0.1, z)
        r = 0.2 * math.sqrt(1 - (low / 0.22) ** 2) - max(0.0, -0.1 - z) * 0.42 + lift + (0.0 if hq else 0.008)
        return Vector((r * math.sin(a), -r * math.cos(a), z))
    with mb.bound_to("head"):
        for sign in (1, -1):
            _cr_ear(ctx, sign) if not hq else mb.sphere(_at(ctx, sign * 0.207, 0.008, -0.004), (0.022 * s, 0.037 * s, 0.056 * s), 5, 3, "skin_light")
        side = ((80, 0.07, -0.1), (62, 0.02, -0.165), (42, -0.078, -0.212), (18, -0.124, -0.246)) if hq else ((80, 0.06, -0.1), (56, -0.04, -0.185), (22, -0.118, -0.228))
        columns = [(-a, h, l) for a, h, l in side] + [(0, -0.126, -0.252)] + list(side[::-1])
        steps = ((0, 0.008), (0.5, 0.04), (1, 0.024)) if hq else ((0, 0.018), (1, 0.034))
        _cr_sheet(ctx, [[_at(ctx, *jaw(a, h + (l - h) * u, lift)) for u, lift in steps] for a, h, l in columns], lambda i, j: tones[0] if j < len(steps) - 1 else tones[2], 0.035)
        locks = []
        for az, top, low, lit in ((38, -0.09, -0.235, 1), (13, -0.132, -0.268, 0)):
            for sign in (1, -1):
                run = [(top, 0.012, 0.02), (top + (low - top) * 0.4, 0.04, 0.034), (top + (low - top) * 0.78, 0.042, 0.03), (low, 0.026, 0.013)]
                if hq or az == 13:
                    _vane_lock(ctx, [(*jaw(sign * (az - 7 * k * (az > 20)), z, lift), w) for k, (z, lift, w) in enumerate(run)], 4, 0.014, lit, -sign, 1.4, tones)
        for sign in (1, -1):
            curl = [(sign * 0.001, -0.219, -0.064, 0.013), (sign * 0.034, -0.227, -0.07, 0.023), (sign * 0.07, -0.209, -0.089, 0.021), (sign * 0.1, -0.186, -0.118, 0.012), (sign * 0.11, -0.178, -0.142, 0.004)]
            _vane_lock(ctx, curl if hq else [curl[i] for i in (0, 1, 2, 4)], 5 if hq else 4, 0.017, 1, sign, 1.15, tones)
        if hq:
            _closed_lips(ctx, ((-0.04, -0.106, -0.111), (0.0, -0.097, -0.119), (0.04, -0.106, -0.111)), ((-0.044, -0.111), (-0.018, -0.1035), (0.018, -0.1035), (0.044, -0.111)), "skin_mid")
            for sign in (1, -1):  # The furrow between his brows, the bags under his eyes, and the lines down his cheeks.
                for line in (((0.012, 0.066), (0.017, 0.084), (0.013, 0.102)), ((0.044, -0.006), (0.082, -0.013), (0.118, -0.002)), ((0.036, -0.026), (0.062, -0.043), (0.078, -0.072))):
                    mb.path([_on_skull(ctx, sign * x, z, 0.001) for x, z in line], [0.0012 * s, 0.004 * s, 0.0012 * s], 3, "skin_mid")
        else:
            _armada_mouth(ctx, ((-0.036, -0.104, -0.114), (0.0, -0.096, -0.114), (0.036, -0.104, -0.114)), "skin_mid", 0.012)
    _crew_nose(ctx)
    _vane_eyes(ctx, brow=((0.026, -0.197, 0.066), (0.136, -0.168, 0.1), 0.02))


def emperor_sovereign(ctx):
    """Emperor Aurelius Corvus, from his portrait: a floor-length ivory robe with broad gold borders, an ivory mantle worked with
    gold scrolls and joined at the throat by a great pale crystal in gold, a tall embroidered collar, a trailing cape with
    his gear and laurel on the back, and the crown to match."""
    import character_styles as cs
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    cloth, trim, aged = "enamel", "gold", "gold_dark"
    mb.plain = set(mb.plain) | {cloth, trim, aged, "cloud_shade"}
    _shed(ctx, ("lower_arm.L", "lower_arm.R", "upper_arm.L", "upper_arm.R") + (() if hq else ("neck", "thigh.L", "thigh.R")))
    _under_belt(ctx)
    hidden = _under_hair(ctx, -0.21)
    _shed(ctx, ("head",), lambda q: hidden(q) or q.z < ctx.centre.z - 0.15 * s)

    def front(x, z, lift=0.0):
        rows = _BASE_CHEST if z > 1.085 else ((0.2, 0.14, 0.92), (0.24, 0.16, 1.1))
        return Vector((x * s, _body_y(ctx, rows, x, z) - lift * s, z * s)), Vector((0, -1, 0))

    # ---- the gold borders down the front of the robe, with raised scrolls.
    up = 0.0 if hq else 0.008
    for sign in (1, -1):
        rows = [(1.34, 0.012, 0.115), (1.22, 0.008, 0.095), (1.09, 0.008, 0.085), (0.92, 0.008, 0.08)]
        paint = (lambda _i, j: aged if j == 1 else trim) if hq else trim
        cs._laid(ctx, lambda z: "chest" if z > 1.085 else "spine", front, [(z, sign * a, sign * b) for z, a, b in (rows if hq else rows[::3])], 4 if hq else 2, paint, 0.014 + up)
        for bone, z, start, flip in (("chest", 1.17, 90, 1), ("spine", 1.02, -90, -1)) if hq else ():
            with mb.bound_to(bone):
                _filigree(ctx, front(sign * 0.047, z, 0.017)[0], (0, -1, 0), [(0, 0, 0.032, start if sign > 0 else 180 - start, flip * sign)], 0.0068, 7, trim)

    # ---- the robe, to the floor: gold down both front edges and round the hem.
    us = [0, 0.034, 0.13, 0.25, 0.37, 0.5, 0.63, 0.75, 0.87, 0.966, 1] if hq else [0, 0.045, 0.25, 0.5, 0.75, 0.955, 1]
    robe = [(0.212, 0.172, 0.172, 0.95, "hips", 1, 0.0), (0.256, 0.206, 0.212, 0.78, "hips", 2, 0.003), (0.29, 0.25, 0.268, 0.5, _skirt_bone, 5, 0.007), (0.342, 0.294, 0.322, 0.17, _skirt_bone, 7, 0.01), (0.355, 0.306, 0.336, 0.05, _skirt_bone, 8, 0.011)]
    last, cols = 3 if hq else 1, len(us) - 2
    _cloth_sheet(ctx, robe if hq else [robe[i] for i in (0, 3, 4)], us, 0.02, lambda i, j, side: aged if side == "in" else trim if side == "edge" or j in (0, cols) or i == last else cloth)
    _crew_belt(ctx, 0.228, 0.19, 0.19, 0.878, 0.948, aged)
    with mb.bound_to("hips"), mb.xf(_scrap_facing(ctx, Vector((0, -0.196 if hq else -0.206, 0.912)) * s, (0, -1, 0))):
        mb.lathe([(0.056, -0.014), (0.05, 0.012)], 8 if hq else 5, trim, smooth=False)
        if hq:
            mb.lathe([(0.03, 0.004), (0.014, 0.024)], 6, "liftstone", smooth=False)

    # ---- wide sleeves with gold cuffs.
    for side in ("L", "R"):
        # The arm starts just under the mantle, so its square top never shows through, and LQ's thigh inside the robe.
        _crew_cuff(ctx, f"upper_arm.{side}", [(0.08, 0.05), (0.074, 0.3)], cloth, lq=(0.13, 0.3, 0.06, 0.07))
        if not hq:
            _crew_cuff(ctx, f"thigh.{side}", (), cloth, lq=(0.14, 0.38, 0.07, 0.08))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.076, -0.03), (0.098, 0.175)], cloth, lq=(-0.02, 0.17, 0.072, 0.112))
        _crew_cuff(ctx, f"lower_arm.{side}", [(0.104, 0.165), (0.108, 0.222)], trim, lq=(0.16, 0.222, 0.12, 0.122))

    # ---- the cape, falling from under the mantle to the floor.
    across = (-1, -0.89, -0.45, 0, 0.45, 0.89, 1) if hq else (-1, -0.84, 0.84, 1)
    fall = [("chest", 1.25, 0.24, 0.2), ("chest", 1.09, 0.31, 0.262), ("hips", 0.86, 0.352, 0.32), ("hips", 0.14, 0.44, 0.455), ("hips", 0.05, 0.445, 0.465)]
    rings, m = [], len(across) - 1
    for bone, z, wide, back in fall if hq else [("chest", 1.16, 0.27, 0.212), *fall[2:]]:
        sheet = [Vector((wide * u, back - (0.085 if hq else 0.05) * u * u + (0.014 if c % 2 else -0.004) * (1.25 - z) * hq, z)) * s for c, u in enumerate(across)]
        rings.append((bone, sheet + [q - Vector((0, 0.018, 0)) * s for q in reversed(sheet)]))
    end = len(rings) - 2
    cs._rook_solid(mb, rings, lambda i, j: trim if j in (0, m - 1, m, 2 * m + 1) or (i == end and j < m) else cloth if j < m else aged)
    with mb.bound_to("hips"):
        at = Vector((0, 0.352 if hq else 0.338, 0.735)) * s
        _crown_gear(ctx, at, (0, 1, 0.2), 0.09 if hq else 0.12, 8 if hq else 6, False)
        if not hq:  # LQ's laurel and the gear's hub are flat, one facet deep, lying just off the cape.
            def flat(points, color):
                ids = [mb._push(at + Vector((x, 0.016 - 0.21 * z, z)) * s) for x, z in points]
                mb.faces += [((ids[0], ids[1], ids[2]), color, False), ((ids[0], ids[2], ids[3]), color, False)]
            flat([(0.045, 0), (0, 0.045), (-0.045, 0), (0, -0.045)], "leather")
            for sign in (1, -1):
                for deg in (-48, 0, 48):
                    a, b = math.radians(deg), math.radians(deg + 72)
                    x, z, dx, dz = 0.15 * math.cos(a), 0.15 * math.sin(a), 0.062 * math.cos(b), 0.062 * math.sin(b)
                    leaf = [(sign * (x + dx), z + dz), (sign * (x - dz * 0.42), z + dx * 0.42), (sign * (x - dx), z - dz), (sign * (x + dz * 0.42), z - dx * 0.42)]
                    flat(leaf if sign > 0 else leaf[::-1], trim)
        for sign in (1, -1):  # The laurel round the gear.
            for k in range(3 if hq else 0):
                a = math.radians(-60 + 100 * k / 2)
                root = at + Vector((sign * 0.125 * math.cos(a), 0.004, 0.125 * math.sin(a))) * s
                root.y -= 0.21 * (root.z - at.z)
                b = a + math.radians(66 if k % 2 else 100)
                tip = root + Vector((sign * math.cos(b), 0.05 - 0.21 * math.sin(b), math.sin(b))) * 0.105 * s
                _leaf(ctx, root, tip, Vector((0, 1, 0.2)), 0.029, 0.01, trim)

    # ---- the mantle over his shoulders, edged in gold and embroidered.
    us = [0, 0.05, 0.16, 0.27, 0.38, 0.5, 0.62, 0.73, 0.84, 0.95, 1] if hq else [0, 0.06, 0.235, 0.5, 0.765, 0.94, 1]  # LQ's side corners stand over the arms.
    mantle = [(0.145, 0.135, 0.15, 1.396, "chest", 17, 0.0), (0.275, 0.196, 0.205, 1.368, "chest", 15, 0.0), (0.382, 0.222, 0.232, 1.298, _mantle_bone, 17, 0.0), (0.43, 0.242, 0.272, 1.155, _mantle_bone, 24, 0.002), (0.445, 0.25, 0.286, 1.095, _mantle_bone, 27, 0.003)]
    cols = len(us) - 2
    pts = _cloth_sheet(ctx, mantle if hq else [mantle[0], (0.32, 0.214, 0.222, 1.36, _mantle_bone, 16, 0.0), *((r[0] * 1.09, r[1] * 1.2, r[2] * 1.05, *r[3:]) for r in mantle[3:])], us, 0.018, lambda i, j, side: aged if side == "in" else trim if side == "edge" or j in (0, cols) or i == (3 if hq else 2) else cloth, pad=0.012)
    if hq:
        for k, share, r, bone in ((1, 0.46, 0.05, "chest"), (2, 0.5, 0.05, "upper_arm.L"), (7, 0.5, 0.05, "upper_arm.R"), (8, 0.54, 0.05, "chest")):
            # In the middle of one flat facet, so the whole curl stands clear of the cloth.
            a, b, c, d = pts[2][k], pts[2][k + 1], pts[3][k], pts[3][k + 1]
            at, out = a.lerp(b, share).lerp(c.lerp(d, share), 0.52), (d - a).cross(b - c)
            out = (out if out.dot(Vector((at.x, at.y, 0))) > 0 else -out).normalized()
            flip = 1 if k < 5 else -1
            with mb.bound_to(bone):
                _filigree(ctx, at + out * 0.017 * s, out, [(0, 0, r, 200 if flip > 0 else -20, flip)], 0.0085, 7, trim)

    # ---- the collar and the crystal clasp.
    _armada_collar(ctx, (0.142, 1.36), (0.236, 1.492), 50 if hq else 66, cloth, trim, aged, 0.05, 8 if hq else 5)
    with mb.bound_to("chest"):
        for sign in (1, -1) if hq else ():
            for az, z, start, flip in ((69, 1.418, 100, 1), (106, 1.424, -80, -1)):
                a = math.radians(sign * az)
                d = Vector((math.sin(a), -math.cos(a), 0))
                r = 0.142 + 0.09 * (z - 1.36) / 0.13
                _filigree(ctx, (d * (r + 0.004) + Vector((0, 0.006, z))) * s, d + Vector((0, 0, -0.65)), [(0, 0, 0.032, start if sign > 0 else 180 - start, flip * sign)], 0.006, 7, trim)
        at = Vector((0, -0.232 if hq else -0.24, 1.292)) * s
        with mb.xf(_scrap_facing(ctx, at, (0, -1, 0.18))):
            wing = [(0.0, 0.03), (0.055, 0.034), (0.088, 0.014), (0.125, 0.03), (0.135, 0.0), (0.12, -0.026), (0.088, -0.012), (0.055, -0.034), (0.0, -0.03)] if hq else [(0.0, 0.034), (0.12, 0.03), (0.12, -0.03), (0.0, -0.034)]
            outline = wing + [(-x, y) for x, y in wing[-2:0:-1]]
            mb.loft([[(x, y, -0.018) for x, y in outline], [(x * 0.95, y * 0.88, 0.01) for x, y in outline]], trim)
            gem = [(0, 1), (0.72, 0.5), (0.72, -0.5), (0, -1), (-0.72, -0.5), (-0.72, 0.5)]
            for size, low, small, high, color in ((0.066, -0.016, 0.056, 0.022, aged), (0.05, 0.012, 0.024, 0.044, "liftstone")) if hq else ((0.062, -0.01, 0.028, 0.04, "liftstone"),):
                mb.loft([[(x * r, y * r, z) for x, y in gem] for r, z in ((size, low), (small, high))], color)

    _corvus_head(ctx)
    _corvus_crown(ctx)


def emperor_ascendant(ctx):
    """Emperor Corvus, Ascendant: colossal unleashed sovereign channeling the Prime Lift-Core —
    cracked golden crown, blazing golden-white eyes, wild long storm-white hair, and a swirling
    vortex of blue Lift-Stones and crackling energy ribs."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    long_coat(ctx, "cloth_white", "gold", tail_len=0.30)
    cuirass(ctx, "cloth_white", "gold")
    pauldrons(ctx, "cloth_white", trim="gold")
    epaulettes(ctx, "gold")
    cape(ctx, "cloth_white", length=0.32, lining="gold")
    sash(ctx, "gold", tail=True)
    _boot_cuffs(ctx, "gold", flare=1.18)

    with mb.bound_to("chest"):
        high_collar(ctx, "gold")
        # Larger glowing Prime-Core chest clasp framed in gold, plus shoulder gear emblems.
        my = _surface_y(ctx, _COAT_FRONT, 0.0, 1.26 * s) - 0.032 * s
        mb.sphere((0.0, my, 1.26 * s), 0.052 * s, 6 if hq else 4, 3, "liftstone", smooth=False)
        mb.tube((0.0, my + 0.01 * s, 1.26 * s), (0.0, my - 0.01 * s, 1.26 * s), 0.070 * s, 0.068 * s, sides=8 if hq else 4, color="gold")
        if hq:
            for sign in (1, -1):
                gy = _surface_y(ctx, _COAT_FRONT, sign * 0.14 * w * s, 1.18 * s) - 0.025 * s
                mb.tube((sign * 0.14 * w * s, gy + 0.01 * s, 1.18 * s), (sign * 0.14 * w * s, gy - 0.01 * s, 1.18 * s), 0.044 * s, 0.042 * s, sides=6, color="gold")

    # Wild, long storm-white hair surging out of his crown and cascading down his back.
    hair_cap(ctx)
    beard_full(ctx, length=0.20)
    with mb.bound_to("head"):
        # Blazing golden-white eyes with inner hot-white core (no pupil, matching portrait).
        for sign in (1, -1):
            ex = sign * 0.078
            mb.sphere(_at(ctx, ex - sign * 0.004, -0.184, 0.032), (0.022 * s, 0.011 * s, 0.014 * s), 6 if hq else 4, 3, "lightning", smooth=False)

        # Swept-back storm-white crown locks billowing upward and backward like his portrait.
        crown_waves = (
            (-0.14, 0.25, -0.02, "hair_white"),
            (-0.08, 0.31, 0.05, "hair_white"),
            (-0.02, 0.35, 0.08, "lightning"),
            (0.04, 0.34, 0.07, "hair_white"),
            (0.10, 0.30, 0.03, "hair_white"),
            (0.15, 0.24, -0.03, "lightning"),
            (0.00, 0.28, 0.12, "hair_white"),
        ) if hq else (
            (-0.11, 0.26, 0.00, "hair_white"),
            (-0.03, 0.33, 0.07, "hair_white"),
            (0.06, 0.31, 0.05, "lightning"),
            (0.12, 0.25, -0.02, "hair_white"),
        )
        for ox, z_peak, z_tail, col in crown_waves:
            mb.path([
                _at(ctx, ox * 0.75, -0.10, 0.14),
                _at(ctx, ox * 1.15, 0.03, z_peak),
                _at(ctx, ox * 1.55, 0.24, z_peak - 0.04),
                _at(ctx, ox * 1.90, 0.44, z_tail),
            ], [0.036 * s, 0.056 * s, 0.048 * s, 0.010 * s], 5 if hq else 3, col)

        # Swept side-locks flaring wide past his temples and ears.
        for sign in (1, -1):
            mb.path([
                _at(ctx, sign * 0.14, -0.07, 0.11),
                _at(ctx, sign * 0.27, 0.06, 0.07),
                _at(ctx, sign * 0.38, 0.25, -0.04),
            ], [0.042 * s, 0.054 * s, 0.012 * s], 5 if hq else 3, "hair_white")

        # Energy bolts surging upward out of his cracked crown.
        mb.path([
            _at(ctx, 0.00, -0.12, 0.18),
            _at(ctx, -0.05, -0.04, 0.31),
            _at(ctx, -0.02, 0.08, 0.44),
        ], [0.014 * s, 0.018 * s, 0.005 * s], 4 if hq else 3, "liftstone")
        mb.path([
            _at(ctx, 0.09, -0.06, 0.17),
            _at(ctx, 0.17, 0.03, 0.29),
            _at(ctx, 0.22, 0.14, 0.41),
        ], [0.012 * s, 0.016 * s, 0.005 * s], 4 if hq else 3, "lamp")

    # Long billowing storm-white mane cascading cleanly behind his shoulders and cape.
    with mb.bound_to("chest"):
        mane = (
            (-0.24, -0.44, 0.10, 0.28, -0.34, "hair_white"),
            (-0.18, -0.36, 0.16, 0.34, -0.46, "hair_gray"),
            (-0.10, -0.22, 0.21, 0.38, -0.56, "hair_white"),
            (0.00, 0.00, 0.23, 0.41, -0.62, "hair_white"),
            (0.10, 0.22, 0.21, 0.38, -0.56, "hair_gray"),
            (0.18, 0.36, 0.16, 0.34, -0.46, "hair_white"),
            (0.24, 0.44, 0.10, 0.28, -0.34, "hair_white"),
        ) if hq else (
            (-0.20, -0.38, 0.12, 0.30, -0.38, "hair_white"),
            (-0.08, -0.18, 0.20, 0.36, -0.54, "hair_gray"),
            (0.08, 0.18, 0.20, 0.36, -0.54, "hair_white"),
            (0.20, 0.38, 0.12, 0.30, -0.38, "hair_white"),
        )
        for x0, x1, y0, y1, z_end, col in mane:
            mb.path([
                _at(ctx, x0, y0, 0.04),
                _at(ctx, (x0 + x1) * 0.56, (y0 + y1) * 0.54, z_end * 0.40),
                _at(ctx, x1, y1, z_end * 0.78),
                _at(ctx, x1 * 1.12, y1 * 1.06, z_end),
            ], [0.050 * s, 0.066 * s, 0.050 * s, 0.010 * s], 5 if hq else 3, col)

        # Radiant Lift-Stone & lightning energy ribs flaring wide behind his shoulders.
        for sign in (1, -1):
            mb.path([
                (sign * 0.24 * w * s, 0.14 * s, 1.28 * s),
                (sign * 0.52 * w * s, 0.22 * s, 1.52 * s),
                (sign * 0.68 * w * s, 0.14 * s, 1.84 * s),
            ], [0.028 * s, 0.036 * s, 0.008 * s], 5 if hq else 3, "liftstone")
            mb.path([
                (sign * 0.22 * w * s, 0.14 * s, 1.14 * s),
                (sign * 0.56 * w * s, 0.24 * s, 1.20 * s),
                (sign * 0.74 * w * s, 0.16 * s, 1.44 * s),
            ], [0.022 * s, 0.030 * s, 0.008 * s], 4 if hq else 3, "lightning")

        # Large floating faceted blue Lift-Stone crystals swirling around his flanks and back.
        stones = (
            (-0.62, -0.18, 0.62, 0.14, 0.055),
            (0.64, -0.14, 0.74, 0.15, 0.058),
            (-0.74, 0.16, 0.96, 0.16, 0.062),
            (0.76, 0.18, 1.08, 0.16, 0.062),
            (-0.66, 0.36, 1.32, 0.15, 0.058),
            (0.68, 0.34, 1.42, 0.15, 0.058),
            (-0.48, -0.34, 1.48, 0.13, 0.050),
            (0.50, -0.32, 1.58, 0.13, 0.050),
        ) if hq else (
            (-0.62, -0.12, 0.68, 0.15, 0.060),
            (0.64, -0.10, 0.80, 0.15, 0.060),
            (-0.74, 0.22, 1.08, 0.16, 0.064),
            (0.76, 0.24, 1.20, 0.16, 0.064),
            (0.00, 0.44, 1.54, 0.15, 0.058),
        )
        for sx, sy, sz, h_len, cr in stones:
            center = Vector((sx * w * s, sy * s, sz * s))
            tilt = Vector((-sy * 0.45, sx * 0.45, 0.85)).normalized()
            sides = 5 if hq else 4
            mb.tube(center, center + tilt * (h_len * s), cr * s, 0.006 * s, sides=sides, color="liftstone")
            mb.tube(center, center - tilt * (h_len * s), cr * s, 0.006 * s, sides=sides, color="liftstone_dark" if hq else "liftstone")

        # Smooth crescent energy vortex ribbons coiling around his flanks & lower torso (keeping face clear).
        swirls = (
            (-0.35, 1.15, "liftstone", 0.56, 0.80, 0.48, 1.52),
            (2.80, 1.15, "liftstone", 0.56, 0.80, 0.58, 1.60),
            (0.20, 1.05, "lightning", 0.50, 0.72, 0.74, 1.38),
            (3.34, 1.05, "lamp", 0.52, 0.74, 0.42, 1.18),
        ) if hq else (
            (-0.30, 1.15, "liftstone", 0.58, 0.80, 0.52, 1.54),
            (2.84, 1.15, "lightning", 0.58, 0.80, 0.60, 1.60),
        )
        steps = 8 if hq else 5
        for a0, arc, col, r0, r1, z0, z1 in swirls:
            pts, rads = [], []
            for k in range(steps):
                t = k / (steps - 1)
                a = a0 + t * arc
                rr = (r0 + (r1 - r0) * math.sin(t * math.pi)) * w * s
                zz = (z0 + t * (z1 - z0)) * s
                pts.append((rr * math.cos(a), rr * 0.85 * math.sin(a), zz))
                rads.append((0.022 if 0 < k < steps - 1 else 0.006) * s)
            mb.path(pts, rads, 4 if hq else 3, col)

    _emperor_crown(ctx, cracked=True)


def rue_head_and_hair(ctx, holly=True):
    """Rue's shared gnome head traits: pointed ears, warm rosy freckled cheeks, gentle smile,
    and thick curly dark brown shoulder-length bob hair."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair
    skin = ctx.hero.skin
    with mb.bound_to("head"):
        # Pointed gnome ears sticking out beneath the curls
        for sign in (1, -1):
            ear = [
                _at(ctx, sign * 0.175, -0.01, 0.02),
                _at(ctx, sign * 0.255, 0.02, 0.045),
                _at(ctx, sign * 0.21, 0.03, -0.045),
            ]
            mb.plate(ear, 0.024 * s, skin)

        # Curly brown bob hair cap and voluminous wavy curls framing her cheeks and shoulders
        hair_cap(ctx)
        curls = [
            (-0.18, 0.03, 0.11, 0.08), (0.18, 0.03, 0.11, 0.08),
            (-0.21, -0.01, -0.01, 0.085), (0.21, -0.01, -0.01, 0.085),
            (-0.19, 0.01, -0.13, 0.082), (0.19, 0.01, -0.13, 0.082),
            (-0.14, 0.13, 0.06, 0.085), (0.14, 0.13, 0.06, 0.085),
            (0.0, 0.19, 0.08, 0.09),
            (-0.10, 0.17, -0.10, 0.085), (0.10, 0.17, -0.10, 0.085),
            (0.0, 0.18, -0.16, 0.08),
            (-0.08, -0.08, 0.18, 0.075), (0.08, -0.08, 0.18, 0.075),
        ] if hq else [
            (-0.19, 0.01, 0.02, 0.09), (0.19, 0.01, 0.02, 0.09),
            (-0.17, 0.02, -0.12, 0.085), (0.17, 0.02, -0.12, 0.085),
            (0.0, 0.18, 0.02, 0.095), (0.0, 0.17, -0.14, 0.085),
        ]
        for x, y, z, r in curls:
            mb.sphere(_at(ctx, x, y, z), r * s, 6 if hq else 4, 4 if hq else 3, hair, smooth=hq)

        # Two parted wavy bangs framing her forehead
        for sign in (1, -1):
            mb.path([
                _at(ctx, sign * 0.01, -0.11, 0.19),
                _at(ctx, sign * 0.09, -0.15, 0.15),
                _at(ctx, sign * 0.16, -0.11, 0.08),
            ], [0.028 * s, 0.036 * s, 0.024 * s], 5 if hq else 3, hair)

        if holly:
            # Small green leaves tucked in her curls and holly sprig with red berries on upper-left (+X)
            if hq:
                for lx, ly, lz, dx in ((-0.19, -0.05, 0.13, -0.05), (-0.17, -0.06, -0.06, -0.04), (0.20, -0.04, -0.05, 0.045)):
                    mb.plate([_at(ctx, lx, ly, lz), _at(ctx, lx + dx, ly - 0.02, lz + 0.03), _at(ctx, lx + dx * 0.4, ly - 0.01, lz - 0.02)], 0.008 * s, "grass")
            # Holly twig + red berries on crown left (+X)
            mb.tube(_at(ctx, 0.11, -0.06, 0.17), _at(ctx, 0.18, -0.08, 0.27), 0.009 * s, 0.005 * s, sides=4, color="wood_dark")
            mb.plate([_at(ctx, 0.11, -0.08, 0.19), _at(ctx, 0.06, -0.11, 0.25), _at(ctx, 0.15, -0.09, 0.23)], 0.01 * s, "grass_dark")
            mb.plate([_at(ctx, 0.13, -0.08, 0.18), _at(ctx, 0.21, -0.10, 0.20), _at(ctx, 0.16, -0.09, 0.14)], 0.01 * s, "grass_dark")
            for bx, bz in ((0.125, 0.195), (0.145, 0.185)):
                mb.sphere(_at(ctx, bx, -0.105, bz), 0.016 * s, 5 if hq else 4, 3, "gem_red", smooth=False)

        # Rosy cheeks, freckles, and friendly smile
        if hq:
            for sign in (1, -1):
                mb.sphere(_on_skull(ctx, sign * 0.105, -0.045, -0.001), (0.042 * s, 0.006 * s, 0.025 * s), 6, 3, "wood_red", smooth=False)
            for fx, fz in ((-0.08, -0.035), (-0.04, -0.03), (0.04, -0.03), (0.08, -0.035), (0.0, -0.025)):
                mb.sphere(_on_skull(ctx, fx, fz, 0.003), 0.005 * s, 4, 3, "rust", smooth=False)
            mb.path([
                _at(ctx, -0.045, -0.18, -0.098),
                _at(ctx, 0.0, -0.186, -0.108),
                _at(ctx, 0.045, -0.18, -0.098),
            ], [0.009 * s, 0.012 * s, 0.009 * s], 4, "wood_red")
        else:
            mb.box(tuple(_at(ctx, 0, -0.175, -0.1)), (0.07 * s, 0.02 * s, 0.016 * s), "wood_red")


def rue_forager(ctx):
    """Rue: tiny sage-green gnome herbalist with curly dark brown bob, holly sprig, mahogany quilted vest over
    a cream blouse, plum utility belt with brass buckle and alchemy vials, flared tan skirt, and wicker pack
    overflowing with red-capped mushrooms and a corked blue bottle."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    rue_head_and_hair(ctx, holly=True)

    # Quilted mahogany-rust bodice vest over cream blouse + backpack straps
    with mb.bound_to("chest"):
        mb.loft([_body_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.258, 0.190, 1.06), (0.315, 0.195, 1.28), (0.155, 0.118, 1.38))], "canvas", smooth=hq)
        # Symmetric open waistcoat panels on left and right + full back
        sides_t = q["torso"]
        mb.loft([_body_ring(ctx, rx, ry, z, sides_t) for rx, ry, z in ((0.265, 0.197, 1.06), (0.322, 0.202, 1.28), (0.162, 0.124, 1.38))],
                lambda _i, j: "canvas" if (math.cos(2 * math.pi * (j + 1) / sides_t) > -0.45 and math.cos(2 * math.pi * (j + 1) / sides_t) < 0.45 and math.sin(2 * math.pi * (j + 1) / sides_t) < 0) else "faction_c", smooth=hq)
    with mb.bound_to("spine"):
        mb.loft([_body_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.248, 0.198, 0.96), (0.260, 0.195, 1.10))], "canvas", smooth=hq)
        sides_t = q["torso"]
        mb.loft([_body_ring(ctx, rx, ry, z, sides_t) for rx, ry, z in ((0.255, 0.205, 0.96), (0.267, 0.202, 1.10))],
                lambda _i, j: "canvas" if (math.cos(2 * math.pi * (j + 1) / sides_t) > -0.45 and math.cos(2 * math.pi * (j + 1) / sides_t) < 0.45 and math.sin(2 * math.pi * (j + 1) / sides_t) < 0) else "faction_c", smooth=hq)
    with mb.bound_to("chest"):
        # Cream puffed upper sleeves
        for sign in (1, -1):
            shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{sign == 1 and 'L' or 'R'}"][:2])
            r = 0.075 * s * g * ctx.hero.arm_bulk
            with mb.bound_to(f"upper_arm.{sign == 1 and 'L' or 'R'}"):
                mb.sphere(shoulder.lerp(elbow, 0.45), (r * 1.25, r * 1.25, r * 1.45), 6 if hq else 4, 4 if hq else 3, "canvas", smooth=hq)
        # Leather backpack shoulder straps down front of chest
        for sign in (1, -1):
            mb.tube((sign * 0.14 * w * s, -0.155 * g * s, 1.32 * s), (sign * 0.16 * w * s, -0.198 * g * s, 1.07 * s), 0.022 * s, sides=4, color="leather", flat=1.4)
        # Front bodice lacing
        if hq:
            for z in (1.23, 1.17, 1.11):
                mb.tube((-0.03 * s, -0.200 * g * s, z * s), (0.03 * s, -0.200 * g * s, (z - 0.02) * s), 0.005 * s, sides=3, color="leather_dark")
                mb.tube((0.03 * s, -0.200 * g * s, z * s), (-0.03 * s, -0.200 * g * s, (z - 0.02) * s), 0.005 * s, sides=3, color="leather_dark")

        # Wicker mushroom basket & lower leather pack on her back
        mb.box((0.0, 0.275 * g * s, 1.18 * s), (0.36 * s, 0.22 * s, 0.28 * s), "wood_light", top_scale=1.18)
        if hq:
            mb.box((0.0, 0.275 * g * s, 1.31 * s), (0.42 * s, 0.26 * s, 0.045 * s), "rope")
        # Lower leather rucksack pouch + corked blue bottle on right side (-X)
        mb.sphere((0.0, 0.245 * g * s, 1.0 * s), (0.18 * s, 0.135 * s, 0.14 * s), 6 if hq else 4, 4 if hq else 3, "leather", smooth=hq)
        mb.tube((-0.16 * s, 0.225 * g * s, 0.96 * s), (-0.17 * s, 0.225 * g * s, 1.11 * s), 0.045 * s, 0.03 * s, sides=6 if hq else 4, color="gem_blue")
        mb.tube((-0.17 * s, 0.225 * g * s, 1.11 * s), (-0.17 * s, 0.225 * g * s, 1.15 * s), 0.022 * s, 0.024 * s, sides=5 if hq else 4, color="leather")
        # Mushrooms & leafy sprigs poking out of the wicker basket
        mush = [
            (-0.08, 0.285, 1.40, 0.105, "gem_red"),
            (0.06, 0.315, 1.37, 0.068, "wood_red"),
            (0.12, 0.245, 1.35, 0.055, "canvas"),
        ] if hq else [
            (-0.06, 0.285, 1.40, 0.11, "gem_red"),
            (0.08, 0.275, 1.36, 0.07, "canvas"),
        ]
        for mx, my, mz, mr, mc in mush:
            mb.tube((mx * s, my * g * s, 1.28 * s), (mx * s, my * g * s, mz * s), mr * 0.35 * s, mr * 0.28 * s, sides=5 if hq else 4, color="canvas")
            mb.sphere((mx * s, my * g * s, (mz + mr * 0.25) * s), (mr * s, mr * s, mr * 0.55 * s), 7 if hq else 5, 4 if hq else 3, mc, smooth=False)
            if hq and mc != "canvas":
                mb.sphere(((mx - mr * 0.35) * s, (my - mr * 0.4) * g * s, (mz + mr * 0.55) * s), 0.018 * s, 4, 3, "canvas", smooth=False)
                mb.sphere(((mx + mr * 0.3) * s, (my - mr * 0.3) * g * s, (mz + mr * 0.65) * s), 0.015 * s, 4, 3, "canvas", smooth=False)
        for lx in (-0.14, 0.0, 0.13):
            mb.plate([(lx * s, 0.275 * g * s, 1.30 * s), ((lx - 0.05) * s, 0.315 * g * s, 1.48 * s), ((lx + 0.05) * s, 0.305 * g * s, 1.44 * s)], 0.012 * s, "grass")

    # Plum utility belt with big brass buckle, hanging pouch, herb bundle, and green vials + flared tan skirt
    with mb.bound_to("hips"):
        # Flared tan skirt (wide enough for walk stride without thigh clipping)
        mb.loft([_body_ring(ctx, rx, ry, z, q["torso"]) for rx, ry, z in ((0.248, 0.202, 0.90), (0.35, 0.31, 0.68), (0.43, 0.39, 0.44))], "parchment", smooth=hq)
        # Wide plum belt & brass buckle
        mb.loft([_body_ring(ctx, 0.258, 0.214, z, q["torso"]) for z in (0.83, 0.94)], "faction_b", smooth=False)
        mb.box((0.0, -0.218 * g * s, 0.885 * s), (0.095 * s, 0.03 * s, 0.105 * s), "brass")
        # Round leather canteen pouch on right hip (-X)
        mb.sphere((-0.265 * w * s, -0.06 * g * s, 0.80 * s), (0.08 * s, 0.085 * s, 0.095 * s), 6 if hq else 4, 4 if hq else 3, "wood_red", smooth=hq)
        # Herb sprig & alchemy vials at belt front
        mb.plate([(0.10 * s, -0.22 * g * s, 0.86 * s), (0.16 * s, -0.235 * g * s, 0.68 * s), (0.06 * s, -0.235 * g * s, 0.70 * s)], 0.014 * s, "grass_dark")
        if hq:
            for vx in (0.055, 0.095):
                mb.tube((vx * s, -0.235 * g * s, 0.76 * s), (vx * s, -0.235 * g * s, 0.85 * s), 0.018 * s, 0.015 * s, sides=5, color="toxic")
                mb.tube((vx * s, -0.235 * g * s, 0.85 * s), (vx * s, -0.235 * g * s, 0.88 * s), 0.012 * s, 0.014 * s, sides=5, color="leather")


def _open_collar(ctx, color, rows, gap=70, trim=None):
    """A tall standing collar, open in a V at the throat so it never cuts through a chin or a beard.
    rows: (radius, height) pairs from the bottom up, unscaled. A trim colour pipes the top edge (HQ)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    arc = 10 if hq else 5
    start, span = math.radians(-90 + gap / 2), math.radians(360 - gap)
    rings = []
    for r, z in rows:
        outer = [(r * s * math.cos(start + span * j / arc), r * s * math.sin(start + span * j / arc), z * s) for j in range(arc + 1)]
        inner = [(x * 0.88, y * 0.88, z_) for x, y, z_ in outer]
        rings.append(outer + list(reversed(inner)))
    with mb.bound_to("chest"):
        mb.loft(rings, color, smooth=False)
        if trim and hq:
            r, z = rows[-1]
            mb.path([(r * s * math.cos(start + span * j / arc), r * s * math.sin(start + span * j / arc), z * s) for j in range(arc + 1)], [0.012 * s] * (arc + 1), 3, trim)


def _on_front(ctx, x, z, rx, ry, lift=0.006):
    """A point on the front of an elliptical body section (rx, ry unscaled half-widths at height z)."""
    s, w, g = ctx.s, ctx.w, ctx.g
    u = min(0.95, abs(x) / (rx * w))
    return Vector((x * s, -(ry * g * math.sqrt(1 - u * u) + lift) * s, z * s))


def _rachit_waves(ctx, waves_only=False):
    """Rachit's thick black waves: each rises from the scalp, swells and curls over at a rounded tip."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    if not waves_only:
        hair_cap(ctx)
    waves = (
        ((-0.05, -0.1, 0.19), (-0.1, -0.16, 0.27), (-0.18, -0.14, 0.25), 0.075),
        ((0.05, -0.1, 0.2), (0.11, -0.16, 0.28), (0.2, -0.13, 0.24), 0.075),
        ((0.13, -0.05, 0.17), (0.23, -0.06, 0.21), (0.28, -0.03, 0.12), 0.07),
        ((-0.13, -0.05, 0.17), (-0.23, -0.05, 0.19), (-0.28, -0.02, 0.1), 0.07),
        ((0.0, 0.0, 0.24), (0.03, 0.1, 0.31), (0.06, 0.2, 0.24), 0.08),
        ((-0.15, 0.06, 0.12), (-0.25, 0.12, 0.05), (-0.25, 0.16, -0.08), 0.07),
        ((0.15, 0.06, 0.12), (0.25, 0.13, 0.05), (0.25, 0.17, -0.07), 0.07),
        ((-0.07, 0.14, 0.12), (-0.13, 0.24, 0.0), (-0.12, 0.25, -0.14), 0.075),
        ((0.07, 0.14, 0.12), (0.14, 0.24, -0.01), (0.12, 0.25, -0.15), 0.075),
    )
    with mb.bound_to("head"):
        for root, mid, tip, r in (waves if hq else waves[:5]):
            mb.path([_at(ctx, *root), _at(ctx, *mid), _at(ctx, *tip)], [r * s, r * 0.8 * s, 0.032 * s], 5 if hq else 3, ctx.hero.hair)


def _rachit_beard(ctx):
    """Sideburns running down into a trimmed full beard, rounded over the jaw, and a moustache."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        for sign in (1, -1):
            mb.tube(_at(ctx, sign * 0.175, -0.05, 0.08), _at(ctx, sign * 0.16, -0.09, -0.07), 0.035 * s, 0.03 * s, sides=4 if hq else 3, color=ctx.hero.hair)
        mb.sphere(_at(ctx, 0, -0.1, -0.13), (0.15 * s, 0.1 * s, 0.14 * s), 8 if hq else 5, 4 if hq else 3, ctx.hero.hair, smooth=hq)
    moustache(ctx)


def rachit_artificer(ctx):
    """Rachit, the artificer, from the Rachit portrait: thick black waves and a trimmed full beard, steady
    brown eyes, brass goggles with amber lenses pushed up on a crimson strap. A crimson brocade coat with a
    tall open collar and gold scrollwork over a dark waistcoat, a leather harness with brass buckles, a breast
    pocket of pens and spanners, and on his back a brass-caged glass tank of crackling lightning whose pipe
    climbs over his left shoulder to a pressure gauge."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    trim = "gold"

    # ---- hair: a thick, tousled mop of waves, swept up at the front and falling to the collar behind.
    _rachit_waves(ctx)
    _rachit_beard(ctx)

    # ---- goggles: a strap hugging the skull, tilted high at the brow, with two big brass-rimmed amber lenses.
    cap = _at(ctx, 0, 0.04, 0.06)
    tilt = math.radians(30)
    front = Vector((0, -math.cos(tilt), math.sin(tilt)))
    radius = 0.216 * s
    with mb.bound_to("head"):
        with mb.xf(Matrix.Translation(cap) @ Matrix.Rotation(-tilt, 4, "X")):
            mb.lathe([(radius, -0.02 * s), (radius, 0.02 * s)], 12 if hq else 6, "faction_a", smooth=False, caps=(False, False))
        lenses = [(0.4, 0.062, "amber"), (-0.4, 0.062, "amber")] + ([(-0.86, 0.034, "gem_red")] if hq else [])
        for psi, r, glass in lenses:
            out = (front * math.cos(psi) + Vector((1, 0, 0)) * math.sin(psi)).normalized()
            place = Matrix.Translation(cap + out * radius) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4()
            with mb.xf(place):
                mb.lathe([(r * s, 0.0), (r * s, 0.04 * s), (r * 0.78 * s, 0.046 * s)], 8 if hq else 5, "brass", smooth=False)
                mb.lathe([(r * 0.74 * s, 0.03 * s), (r * 0.74 * s, 0.05 * s)], 8 if hq else 5, glass, smooth=False)
                if hq and r > 0.05:
                    mb.sphere((0.016 * s, 0.018 * s, 0.052 * s), 0.008 * s, 4, 2, "lamp", smooth=False)  # A glint.
        if hq:
            a, b = (cap + (front * math.cos(p) + Vector((1, 0, 0)) * math.sin(p)).normalized() * (radius + 0.03 * s) for p in (0.18, -0.18))
            mb.tube(a, b, 0.012 * s, sides=4, color="brass")
            for sign in (1, -1):  # Little adjusting gears on the outer rims.
                out = (front * math.cos(sign * 0.7) + Vector((1, 0, 0)) * math.sin(sign * 0.7)).normalized()
                with mb.xf(Matrix.Translation(cap + out * radius) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4()):
                    mb.lathe([(0.03 * s, 0.0), (0.03 * s, 0.022 * s)], 8, "gold_dark", smooth=False)

    # ---- a white shirt collar under a tall crimson collar, open at the throat and piped in gold.
    with mb.bound_to("chest"):
        mb.lathe([(0.105 * s, 1.33 * s), (0.1 * s, 1.4 * s)], q["limb"], "cloth_white", smooth=False, caps=(False, False))
    _open_collar(ctx, hero.top, ((0.15, 1.3), (0.175, 1.39), (0.21, 1.47)), gap=74, trim=trim)

    # ---- the brocade coat over a dark waistcoat, gold scrollwork on the breast panels and gold buttons.
    long_coat(ctx, hero.top, "faction_c", tail_len=0.36)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            mb.sphere((sign * 0.29 * w * s, 0.0, 1.31 * s), (0.12 * s, 0.14 * g * s, 0.065 * s), 6 if hq else 4, 3, hero.top, smooth=False)
        if hq:
            for z in (1.24, 1.16, 1.08):
                mb.sphere(_on_front(ctx, 0.0, z, 0.27, 0.18, 0.012), 0.014 * s, 4, 2, trim, smooth=False)
            for sign in (1, -1):
                scroll = [(0.11, 1.27), (0.17, 1.24), (0.18, 1.17), (0.13, 1.14), (0.12, 1.19), (0.15, 1.2)]
                mb.path([_on_front(ctx, sign * x, z, 0.3, 0.18, 0.016) for x, z in scroll], [0.009 * s] * len(scroll), 3, trim)
                mb.box(tuple(_on_front(ctx, sign * 0.1, 1.31, 0.3, 0.18, 0.012)), (0.012 * s, 0.012 * s, 0.24 * s), trim)  # Front edge trim.

    # ---- the harness: shoulder straps with brass buckles and a chest strap, holding the tank on.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            top = Vector((sign * 0.17 * w * s, -0.12 * g * s, 1.37 * s))
            low = _on_front(ctx, sign * 0.15, 1.04, 0.27, 0.18, 0.02)
            mb.tube(top, low, 0.022 * s, sides=4, color="leather", flat=2.2)
            mb.tube(top, Vector((sign * 0.17 * w * s, 0.2 * g * s, 1.3 * s)), 0.022 * s, sides=4, color="leather", flat=2.2)
            buckle = _on_front(ctx, sign * 0.155, 1.22, 0.29, 0.18, 0.03)
            mb.box(tuple(buckle), (0.06 * s, 0.014 * s, 0.05 * s), "brass")
        mb.tube(_on_front(ctx, -0.2, 1.15, 0.28, 0.18, 0.018), _on_front(ctx, 0.2, 1.15, 0.28, 0.18, 0.018), 0.018 * s, sides=4, color="leather", flat=2.0)
        if hq:
            # Coloured capsules clipped to the left strap.
            for k, c in enumerate(("gem_red", "gold", "gem_red")):
                at = _on_front(ctx, 0.2 - 0.015 * k, 1.3 - 0.045 * k, 0.3, 0.17, 0.04)
                mb.tube(at + Vector((-0.025, 0, 0)) * s, at + Vector((0.025, 0, 0)) * s, 0.013 * s, sides=4, color=c)
            # A breast pocket of tools on the right: pens, a screwdriver and a spanner.
            pocket = _on_front(ctx, -0.11, 1.05, 0.26, 0.18, 0.02)
            mb.box(tuple(pocket), (0.11 * s, 0.03 * s, 0.09 * s), "leather")
            for dx, h, c in ((-0.035, 0.08, "brass"), (-0.01, 0.1, "silver"), (0.015, 0.07, "gold")):
                mb.tube(pocket + Vector((dx, 0, 0.03)) * s, pocket + Vector((dx, -0.004, 0.03 + h)) * s, 0.008 * s, sides=4, color=c)
            spanner = pocket + Vector((0.04, -0.004, 0.03)) * s
            mb.tube(spanner, spanner + Vector((0.005, 0, 0.09)) * s, 0.009 * s, sides=4, color="iron_light", flat=2.0)
            mb.box(tuple(spanner + Vector((0.005, 0, 0.1)) * s), (0.035 * s, 0.01 * s, 0.025 * s), "iron_light")

    # ---- the lightning tank on his back, its pipe climbing over the left shoulder to a pressure gauge.
    with mb.bound_to("chest"):
        back = 0.19 * g * s
        mb.box((0.0, back + 0.03 * s, 1.17 * s), (0.3 * w * s, 0.05 * s, 0.32 * s), "leather_dark")
        base_ = Vector((0.08 * s, back + 0.12 * s, 0.98 * s))
        top_ = Vector((0.08 * s, back + 0.12 * s, 1.42 * s))
        mb.tube(base_, top_, 0.068 * s, sides=8 if hq else 5, color="lightning")
        mb.tube(base_ - Vector((0, 0, 0.04)) * s, base_ + Vector((0, 0, 0.04)) * s, 0.08 * s, sides=8 if hq else 5, color="brass")
        mb.tube(top_ - Vector((0, 0, 0.04)) * s, top_ + Vector((0, 0, 0.04)) * s, 0.08 * s, sides=8 if hq else 5, color="brass")
        mb.tube(top_ - Vector((0, 0, 0.08)) * s, top_ - Vector((0, 0, 0.045)) * s, 0.074 * s, sides=8 if hq else 5, color="gem_red")
        pipe = [top_ + Vector((0, 0, 0.04)) * s, top_ + Vector((0, 0, 0.18)) * s, top_ + Vector((0.07, -0.04, 0.22)) * s, Vector((0.24 * w * s, 0.02 * s, 1.6 * s))]
        mb.path(pipe, [0.02 * s] * len(pipe), 6 if hq else 3, "brass")
        if hq:
            for k in range(4):  # A brass cage round the glass.
                a = math.pi / 4 + k * math.pi / 2
                off = Vector((math.cos(a), math.sin(a), 0)) * 0.072 * s
                mb.tube(base_ + off, top_ + off, 0.008 * s, sides=3, color="brass")
            # The pressure gauge where the pipe turns, facing forward.
            gauge = top_ + Vector((0.07, -0.08, 0.2)) * s
            with mb.xf(Matrix.Translation(gauge) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.lathe([(0.038 * s, -0.012 * s), (0.038 * s, 0.012 * s)], 8, "brass", smooth=False)
            mb.box(tuple(gauge + Vector((0, -0.013, 0)) * s), (0.055 * s, 0.004 * s, 0.055 * s), "parchment")
            mb.box(tuple(gauge + Vector((0.006, -0.016, 0.008)) * s), (0.005 * s, 0.003 * s, 0.03 * s), "eye_dark")
            # A copper canister beside the tank.
            can = Vector((-0.1 * s, back + 0.09 * s, 1.05 * s))
            mb.tube(can, can + Vector((0, 0, 0.18)) * s, 0.04 * s, sides=6, color="rust")
            mb.tube(can + Vector((0, 0, 0.18)) * s, can + Vector((0, 0, 0.21)) * s, 0.045 * s, sides=6, color="brass")

    # ---- crimson sleeves with gold-banded cuffs and a white shirt cuff at the wrist.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.7), elbow.lerp(wrist, 0.98), 0.07 * s, 0.075 * s, sides=8 if hq else 4, color=hero.top)
            if hq:
                mb.tube(elbow.lerp(wrist, 0.8), elbow.lerp(wrist, 0.86), 0.077 * s, 0.078 * s, sides=8, color=trim)
                mb.tube(elbow.lerp(wrist, 0.97), elbow.lerp(wrist, 1.03), 0.058 * s, 0.056 * s, sides=6, color="cloth_white")

    # ---- vials on the belt, and tall boots with turned-down cuffs.
    if hq:
        with mb.bound_to("hips"):
            for x, c in ((0.19, "gem_red"), (0.23, "gold")):
                at = Vector((x * w * s, -0.1 * g * s, 0.8 * s))
                mb.tube(at, at + Vector((0, 0, 0.08)) * s, 0.016 * s, sides=4, color=c)
                mb.tube(at + Vector((0, 0, 0.08)) * s, at + Vector((0, 0, 0.1)) * s, 0.018 * s, sides=4, color="brass")
    _boot_cuffs(ctx, "leather", flare=1.12)


def _seraphyne_head(ctx):
    """Seraphyne's head, shared by every style: dark skin, the calm knowing look, full lips, winged liner,
    and tight cornrows swept back over the crown into a coiled knot at the nape."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hero = ctx.hero
    # ---- hair: rows of tight braids from the brow back over the crown into a knot at the nape. Her own cap
    # sits higher and further back than the shared one, so it never comes down the cheeks like a beard.
    cap, reach = Vector((0, 0.05, 0.075)), 0.203
    knot = Vector((0, 0.22, -0.03))
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, *cap), 0.2 * s, ctx.q["head_s"], ctx.q["head_r"], hero.hair, smooth=hq)
        mb.sphere(_at(ctx, *knot), (0.095 * s, 0.075 * s, 0.085 * s), 8 if hq else 5, 4 if hq else 3, hero.hair, smooth=hq)
        if hq:
            rows = 9
            for k in range(rows):
                th = -0.66 + 1.32 * k / (rows - 1)
                pts = []
                for phi in (24, 58, 92, 126, 160, 188):
                    p = math.radians(phi)
                    d = Vector((math.sin(th), -math.cos(p) * math.cos(th), math.sin(p) * math.cos(th)))
                    pts.append(_at(ctx, *(cap + d * reach)))
                pts.append(_at(ctx, *(knot + Vector((0.06 * math.sin(th), 0.0, 0.05)))))
                mb.path(pts, [0.014 * s] * len(pts), 4, "storm_dark")
            coil = [knot + Vector((0.07 * math.cos(a), 0.065, 0.065 * math.sin(a))) for a in (2 * math.pi * k / 8 for k in range(9))]
            mb.path([_at(ctx, *p) for p in coil], [0.018 * s] * 9, 3, "storm_dark")
            # Full, softly shaded lips, and a winged flick of liner at the outer corner of each eye.
            mb.sphere(_at(ctx, 0, -0.178, -0.105), (0.042 * s, 0.012 * s, 0.017 * s), 6, 3, "hair_brown", smooth=False)
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.115, -0.176, 0.048), _at(ctx, sign * 0.14, -0.162, 0.064), 0.006 * s, 0.002 * s, sides=3, color="eye_dark")


def seraphyne_star_knight(ctx):
    """Seraphyne, the star knight, from the Seraphyne portrait: dark skin, fine arched brows and a calm,
    knowing look, her hair in tight cornrows swept back into a coiled knot at the nape. A tall flared violet
    collar piped in silver over a robe of night-violet scattered with stars and constellations, silver bands
    crossing her chest to a star clasp, and dark steel pauldrons in two lames, silver-edged and strapped in
    leather."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero

    _seraphyne_head(ctx)

    # ---- the flared violet collar, piped in silver, with silver scrollwork on its flanks.
    _open_collar(ctx, hero.top, ((0.15, 1.3), (0.19, 1.41), (0.25, 1.53)), gap=84, trim="silver")
    if hq:
        with mb.bound_to("chest"):
            for sign in (1, -1):
                swirl = [(0.2, -0.1, 1.38), (0.215, -0.06, 1.44), (0.2, -0.02, 1.42), (0.19, -0.05, 1.4)]
                mb.path([(sign * x * s, y * s, z * s) for x, y, z in swirl], [0.008 * s] * 4, 3, "silver")

    # ---- the star robe: a long violet coat cut to the knee behind.
    long_coat(ctx, hero.top, hero.top, tail_len=0.46)

    # ---- silver bands crossing the chest to a star clasp, and a silver belt.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            top = Vector((sign * 0.18 * w * s, -0.13 * g * s, 1.37 * s))
            mb.tube(top, _on_front(ctx, -sign * 0.09, 0.98, 0.25, 0.18, 0.016), 0.022 * s, sides=4, color="silver", flat=2.4)
        clasp = _on_front(ctx, 0.0, 1.18, 0.29, 0.18, 0.03)
        with mb.xf(Matrix.Translation(clasp) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.04 * s, -0.01 * s), (0.04 * s, 0.01 * s)], 8 if hq else 5, "silver", smooth=False)
        if hq:
            for size in ((0.075, 0.01, 0.018), (0.018, 0.01, 0.075)):  # A four-pointed star.
                mb.box(tuple(clasp + Vector((0, -0.014, 0)) * s), tuple(v * s for v in size), "lightning", top_scale=0.3)
    with mb.bound_to("hips"):
        mb.lathe([(0.21 * w * s, 0.88 * s), (0.21 * w * s, 0.92 * s)], q["torso"], "silver", smooth=False, caps=(False, False))
        mb.sphere(Vector((0, -0.17 * g * s, 0.9 * s)), (0.03 * s, 0.015 * s, 0.03 * s), 6 if hq else 4, 3, "plasma", smooth=False)

    # ---- stars and constellations across the robe, front and back.
    if hq:
        with mb.bound_to("chest"):
            front_stars = [(-0.13, 1.27), (0.06, 1.3), (0.15, 1.2), (-0.07, 1.11), (0.11, 1.06), (-0.17, 1.03), (0.03, 0.99)]
            pts = [_on_front(ctx, x, z, 0.29, 0.18, 0.012) for x, z in front_stars]
            for i, p in enumerate(pts):
                mb.sphere(p, (0.011 + 0.005 * (i % 2)) * s, 4, 2, "lightning", smooth=False)
            for a, b in ((0, 3), (3, 5), (1, 2), (2, 4)):
                mb.tube(pts[a], pts[b], 0.003 * s, sides=3, color="silver")
            for x, z in ((-0.12, 1.25), (0.1, 1.18), (0.0, 1.08), (-0.16, 1.12)):
                p = _on_front(ctx, x, z, 0.29, 0.18, 0.01)
                mb.sphere(Vector((p.x, -p.y, p.z)), 0.012 * s, 4, 2, "lightning", smooth=False)
        with mb.bound_to("hips"):
            for x, z, ry in ((0.1, 0.86, 0.19), (-0.12, 0.78, 0.2), (0.02, 0.68, 0.21), (0.18, 0.62, 0.22), (-0.06, 0.56, 0.225), (-0.2, 0.66, 0.21)):
                p = _on_front(ctx, x, z, 0.29, ry, 0.012)
                mb.sphere(Vector((p.x, -p.y, p.z)), 0.013 * s, 4, 2, "lightning", smooth=False)

    # ---- dark steel pauldrons in two lames, silver-edged, each with a leather strap and silver rivets.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            c = Vector((sign * 0.31 * w * s, 0.0, 1.31 * s))
            mb.sphere(c, (0.16 * s, 0.17 * s, 0.1 * s), 8 if hq else 4, 4 if hq else 2, "iron", smooth=hq)
            mb.tube(c + Vector((sign * 0.02, 0, -0.04)) * s, c + Vector((sign * 0.05, 0, -0.12)) * s, 0.155 * s, 0.145 * s, sides=8 if hq else 4, color="iron")
            mb.box(tuple(c + Vector((sign * 0.0, -0.06, 0.07)) * s), (0.05 * s, 0.1 * s, 0.03 * s), "leather")
            if hq:
                mb.tube(c + Vector((sign * 0.047, 0, -0.112)) * s, c + Vector((sign * 0.05, 0, -0.125)) * s, 0.15 * s, 0.148 * s, sides=8, color="silver")
                mb.tube(c + Vector((sign * 0.01, 0, -0.03)) * s, c + Vector((sign * 0.02, 0, -0.045)) * s, 0.163 * s, 0.16 * s, sides=8, color="silver")
                for dy in (-0.12, 0.12):
                    mb.sphere(c + Vector((sign * 0.03, dy, -0.06)) * s, 0.012 * s, 4, 2, "silver", smooth=False)

    # ---- silver vambraces and silver-cuffed steel boots.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.3), elbow.lerp(wrist, 0.92), 0.06 * s, 0.052 * s, sides=8 if hq else 4, color="silver")
            if hq:
                mb.tube(elbow.lerp(wrist, 0.58), elbow.lerp(wrist, 0.64), 0.062 * s, 0.06 * s, sides=8, color="iron")
    _boot_cuffs(ctx, "silver", flare=1.12)


def _seraphyne_pauldrons(ctx, color, trim, lames=2, z=1.31, size=1.0):
    """Rounded shoulder plates in layered lames, edged in a trim colour."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    k_s = s * size
    with mb.bound_to("chest"):
        for sign in (1, -1):
            c = Vector((sign * 0.3 * w * s, 0.0, z * s))
            mb.sphere(c, (0.15 * k_s, 0.16 * k_s, 0.095 * k_s), 8 if hq else 4, 4 if hq else 2, color, smooth=hq)
            for k in range(lames):
                a = c + Vector((sign * (0.015 + 0.025 * k), 0, -0.045 - 0.05 * k)) * k_s
                b = c + Vector((sign * (0.03 + 0.025 * k), 0, -0.085 - 0.05 * k)) * k_s
                mb.tube(a, b, (0.145 - 0.012 * k) * k_s, (0.138 - 0.012 * k) * k_s, sides=8 if hq else 4, color=color)
                if hq:
                    mb.tube(b, b + Vector((sign * 0.003, 0, -0.01)) * k_s, (0.14 - 0.012 * k) * k_s, (0.138 - 0.012 * k) * k_s, sides=8, color=trim)


def seraphyne_technologist(ctx):
    """Seraphyne, Star Technologist, from the SeraphyneTechnologist portrait: a researcher of her peaceful
    cosmic people. A wraparound visor glowing cyan across her eyes with a silver ear-piece on her left ear, a
    tall flared white collar embroidered with silver swirls, a long white coat over a white tunic, layered
    grey shoulder plates edged in dark steel, a silver belt, and a glowing holographic slate in her right hand."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    _seraphyne_head(ctx)

    # ---- the wraparound visor: a thin glowing band round the front of the head at eye height.
    with mb.bound_to("head"):
        rings = []
        for k in range(9 if hq else 5):
            a = math.radians(-82 + 164 * k / (8 if hq else 4))
            ring = []
            for r, z in ((1.0, 0.05), (1.0, -0.008), (0.93, -0.008), (0.93, 0.05)):
                ring.append(_at(ctx, 0.198 * r * math.sin(a), -0.212 * r * math.cos(a) + 0.01, z))
            rings.append(ring)
        mb.loft(rings, "liftstone", smooth=False)
        # The silver ear-piece and its glowing ring over her left ear.
        mb.sphere(_at(ctx, 0.19, 0.01, 0.02), (0.022 * s, 0.03 * s, 0.035 * s), 6 if hq else 4, 3, "silver", smooth=False)
        if hq:
            mb.path([_at(ctx, 0.205, -0.01 + 0.035 * math.cos(t), 0.02 + 0.045 * math.sin(t)) for t in (0.6, 1.6, 2.6, 3.6, 4.6)],
                    [0.006 * s] * 5, 3, "liftstone")

    # ---- the tall flared white collar with silver swirls, the long white coat and the tunic beneath.
    _open_collar(ctx, hero.top, ((0.15, 1.3), (0.18, 1.39), (0.225, 1.48)), gap=96, trim="silver")
    long_coat(ctx, hero.top, "enamel", tail_len=0.4)
    if hq:
        with mb.bound_to("chest"):
            for sign in (1, -1):
                for swirl in ([(0.17, -0.1, 1.37), (0.19, -0.06, 1.43), (0.175, -0.03, 1.41), (0.165, -0.06, 1.39)],
                              [(0.08, -0.17, 1.28), (0.12, -0.17, 1.24), (0.1, -0.18, 1.2), (0.07, -0.18, 1.22)]):
                    mb.path([(sign * x * s, y * g * s, z * s) for x, y, z in swirl], [0.007 * s] * 4, 3, "silver")
                # Dark steel piping down the coat front.
                mb.tube(_on_front(ctx, sign * 0.07, 1.34, 0.29, 0.18, 0.012), _on_front(ctx, sign * 0.04, 1.02, 0.27, 0.17, 0.012),
                        0.008 * s, sides=3, color="steel")

    # ---- layered grey shoulder plates edged in dark steel, the silver belt.
    _seraphyne_pauldrons(ctx, "iron_light", "steel", lames=2, size=0.92)
    with mb.bound_to("hips"):
        mb.lathe([(0.21 * w * s, 0.88 * s), (0.21 * w * s, 0.92 * s)], q["torso"], "silver", smooth=False, caps=(False, False))
        mb.sphere(Vector((0, -0.17 * g * s, 0.9 * s)), (0.03 * s, 0.015 * s, 0.03 * s), 6 if hq else 4, 3, "liftstone", smooth=False)

    # ---- the holographic slate, held in her right hand: a glowing pane framed in silver.
    head_j, tail_j = (Vector(v) for v in ctx.joints["hand.R"])
    with mb.bound_to("hand.R"):
        c = tail_j + Vector((0.0, -0.07, 0.02)) * s
        mb.box(tuple(c), (0.012 * s, 0.17 * s, 0.12 * s), "liftstone")
        if hq:
            mb.box(tuple(c + Vector((0, 0, 0.064)) * s), (0.016 * s, 0.174 * s, 0.008 * s), "silver")
            mb.box(tuple(c + Vector((0, 0, -0.064)) * s), (0.016 * s, 0.174 * s, 0.008 * s), "silver")

    # ---- white sleeves with silver cuffs, silver-cuffed boots.
    for side in ("L", "R"):
        elbow, wrist = (Vector(v) for v in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.82), elbow.lerp(wrist, 0.94), 0.058 * s, 0.056 * s, sides=8 if hq else 4, color="silver")
    _boot_cuffs(ctx, "silver", flare=1.08)


def seraphyne_bioengineer(ctx):
    """Seraphyne, Bioengineer, from the SeraphyneBioengineer portrait: the keeper of her people's sky-gardens.
    A fitted emerald suit with a high collar piped in silver, silver seams sweeping down the body, pale-green
    circuit lines that end in little nodes, a silver leaf brooch at the throat, polished rounded silver
    pauldrons over dark-green underplates, a small green stud in her left ear, and silver-cuffed boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    _seraphyne_head(ctx)
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0.196, -0.005, -0.03), 0.012 * s, 4, 2, "glass", smooth=False)

    # ---- the high collar, closed nearly to the throat, piped in silver.
    _open_collar(ctx, hero.top, ((0.13, 1.32), (0.13, 1.4), (0.14, 1.47)), gap=44, trim="silver")
    with mb.bound_to("chest"):
        # Silver seams sweeping from the collar down and out across the chest, and the pale-green circuits.
        for sign in (1, -1) if hq else ():
            seam = [_on_front(ctx, sign * x, z, 0.29, 0.18, 0.012) for x, z in ((0.05, 1.32), (0.1, 1.24), (0.17, 1.14), (0.2, 1.04))]
            mb.path(seam, [0.011 * s] * len(seam), 3, "silver")
            if hq:
                for (x0, z0), (x1, z1) in (((0.09, 1.22), (0.12, 1.1)), ((0.14, 1.27), (0.22, 1.18)), ((0.04, 1.16), (0.06, 1.04))):
                    a = _on_front(ctx, sign * x0, z0, 0.29, 0.18, 0.01)
                    b = _on_front(ctx, sign * x1, z1, 0.29, 0.18, 0.01)
                    mb.tube(a, b, 0.005 * s, sides=3, color="glass")
                    mb.sphere(b, 0.011 * s, 4, 2, "glass", smooth=False)
        # The silver leaf brooch: five pointed leaves fanned at the throat.
        c = _on_front(ctx, 0.0, 1.3, 0.2, 0.15, 0.02)
        for k in range(5 if hq else 3):
            ang = math.radians(-60 + 120 * k / (4 if hq else 2))
            tip = c + Vector((math.sin(ang) * 0.045, -0.004, math.cos(ang) * 0.04)) * s
            mb.tube(c, tip, 0.013 * s, 0.002 * s, sides=4, color="silver", flat=2.5)
    with mb.bound_to("spine"):
        if hq:
            for sign in (1, -1):
                seam = [_on_front(ctx, sign * x, z, 0.25, 0.17, 0.01) for x, z in ((0.2, 1.04), (0.15, 0.97), (0.09, 0.9))]
                mb.path(seam, [0.009 * s] * len(seam), 3, "silver")

    # ---- polished silver pauldrons over a dark-green underplate, and a silver-edged belt line.
    _seraphyne_pauldrons(ctx, "silver", "faction_c", lames=1)
    with mb.bound_to("hips"):
        mb.lathe([(0.205 * w * s, 0.885 * s), (0.205 * w * s, 0.905 * s)], q["torso"], "silver", smooth=False, caps=(False, False))
    for side in ("L", "R"):
        elbow, wrist = (Vector(v) for v in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.3), elbow.lerp(wrist, 0.92), 0.056 * s, 0.05 * s, sides=8 if hq else 4, color="faction_c")
            if hq:
                mb.tube(elbow.lerp(wrist, 0.86), elbow.lerp(wrist, 0.92), 0.058 * s, 0.056 * s, sides=8, color="silver")
    _boot_cuffs(ctx, "silver", flare=1.08)


def rachit_noble(ctx):
    """Rachit, Court Noble, from the RachitNoble portrait: his black waves and full beard without the goggles,
    a royal-blue doublet with a tall collar and gold frogging, a white lace jabot pinned by a sapphire brooch,
    a green sash with gold edging across the chest, a heavy gold chain of office hung between two jewelled
    shoulder brooches, and a blue mantle with a thick white fur collar falling down both sides of his chest."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    _rachit_waves(ctx)
    _rachit_beard(ctx)

    # ---- a white neck stock under a tall blue collar piped in gold, and the long doublet.
    with mb.bound_to("chest"):
        mb.lathe([(0.105 * s, 1.33 * s), (0.1 * s, 1.41 * s)], q["limb"], "cloth_white", smooth=False, caps=(False, False))
    _open_collar(ctx, hero.top, ((0.15, 1.3), (0.18, 1.4), (0.22, 1.49)), gap=80, trim="gold")
    long_coat(ctx, hero.top, "faction_c", tail_len=0.4)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            mb.sphere((sign * 0.29 * w * s, 0.0, 1.31 * s), (0.12 * s, 0.14 * g * s, 0.065 * s), 6 if hq else 4, 3, hero.top, smooth=False)
        if hq:  # Gold frogging: three bars on each side, each ending in a knot.
            for z in (1.2, 1.12, 1.04):
                for sign in (1, -1):
                    a = _on_front(ctx, sign * 0.07, z, 0.27, 0.18, 0.014)
                    b = _on_front(ctx, sign * 0.17, z, 0.27, 0.18, 0.014)
                    mb.tube(a, b, 0.011 * s, sides=4, color="gold")
                    mb.sphere(b, 0.02 * s, 4, 2, "gold", smooth=False)

    # ---- the green sash, from his left shoulder across the chest to his right hip, edged in gold.
    with mb.bound_to("chest"):
        run = [(0.2, 1.33), (0.08, 1.21), (-0.06, 1.08), (-0.18, 0.96)]
        pts = [_on_front(ctx, x, z, 0.28, 0.185, 0.022) for x, z in run]
        mb.path(pts, [0.042 * s] * len(pts), 4 if hq else 3, "cloth_green")
        if hq:
            for dz in (0.038, -0.038):
                edge = [_on_front(ctx, x, z + dz, 0.28, 0.185, 0.03) for x, z in run]
                mb.path(edge, [0.007 * s] * len(edge), 3, "gold")

    # ---- the lace jabot: tiers of white lace widening down the chest, under a sapphire brooch.
    with mb.bound_to("chest"):
        tiers = ((1.33, 0.035, 0.06), (1.26, 0.05, 0.075), (1.19, 0.06, 0.09)) if hq else ((1.31, 0.04, 0.08),)
        for k, (z, top_half, low_half) in enumerate(tiers):
            y = _on_front(ctx, 0.0, z, 0.27, 0.18, 0.04 + 0.01 * k).y
            mb.plate([(-top_half * s, y, z * s), (top_half * s, y, z * s), (low_half * s, y, (z - 0.09) * s), (-low_half * s, y, (z - 0.09) * s)], 0.014 * s, "cloth_white")
        brooch = _on_front(ctx, 0.0, 1.345, 0.27, 0.18, 0.07)
        with mb.xf(Matrix.Translation(brooch) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.03 * s, -0.008 * s), (0.03 * s, 0.008 * s)], 8 if hq else 5, "gold", smooth=False)
        mb.sphere(brooch + Vector((0, -0.012, 0)) * s, 0.018 * s, 6 if hq else 4, 3 if hq else 2, "gem_blue", smooth=False)

    # ---- the gold chain of office, slung between two jewelled brooches on the shoulders.
    with mb.bound_to("chest"):
        n = 12 if hq else 5
        chain = []
        for k in range(n + 1):
            x = -0.22 + 0.44 * k / n
            z = 1.33 - 0.21 * (1 - (x / 0.22) ** 2)
            chain.append(_on_front(ctx, x, z, 0.3, 0.19, 0.055))
        if hq:
            for k, at in enumerate(chain):
                mb.sphere(at, (0.02 * s, 0.014 * s, 0.016 * s), 4, 2, "gold" if k % 2 else "gold_dark", smooth=False)
        else:
            mb.path(chain, [0.014 * s] * len(chain), 3, "gold")
        for sign in (1, -1):
            at = _on_front(ctx, sign * 0.22, 1.33, 0.3, 0.19, 0.07)
            mb.sphere(at, (0.035 * s, 0.015 * s, 0.035 * s), 6 if hq else 4, 2, "gold", smooth=False)
            if hq:
                mb.sphere(at + Vector((0, -0.014, 0)) * s, 0.017 * s, 5, 2, "gem_blue", smooth=False)

    # ---- the mantle: blue behind, with a thick white fur collar that falls down both sides of the chest.
    cape(ctx, hero.top, length=0.3)
    with mb.bound_to("chest"):
        lumps = 14 if hq else 6
        for k in range(lumps):  # The fur collar round the back of the neck and the shoulders.
            a = math.pi * (0.05 + 0.9 * k / (lumps - 1))
            x, y = -math.cos(a) * 0.3 * w * s, math.sin(a) * 0.2 * g * s
            r = (0.08 if k % 2 else 0.07) * s
            mb.sphere((x, y, 1.39 * s), (r, r * 0.9, r * 0.8), 6 if hq else 4, 3 if hq else 2, "faction_b", smooth=False)
        for sign in (1, -1):  # The fur edges running down the front, outside the chain.
            down = [_on_front(ctx, sign * x, z, 0.33, 0.2, 0.03) for x, z in ((0.27, 1.36), (0.28, 1.22), (0.29, 1.08), (0.29, 0.98))]
            mb.path(down, [0.05 * s, 0.05 * s, 0.045 * s, 0.035 * s], 6 if hq else 3, "faction_b")
            if hq:
                for at in down[1:3]:  # Tufts so it reads as fur and not as a pipe.
                    mb.sphere(at + Vector((sign * 0.025, -0.02, -0.03)) * s, 0.034 * s, 5, 2, "faction_b", smooth=False)

    # ---- blue sleeves with gold cuffs and lace ruffles at the wrist.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.72), elbow.lerp(wrist, 0.96), 0.072 * s, 0.08 * s, sides=8 if hq else 4, color=hero.top)
            if hq:
                mb.tube(elbow.lerp(wrist, 0.8), elbow.lerp(wrist, 0.88), 0.081 * s, 0.083 * s, sides=8, color="gold")
            mb.tube(elbow.lerp(wrist, 0.95), elbow.lerp(wrist, 1.04), 0.06 * s, 0.075 * s, sides=8 if hq else 4, color="cloth_white")
    _boot_cuffs(ctx, "leather_dark", flare=1.1)


def rachit_swordsman(ctx):
    """Rachit, Storm Swordsman, from the RachitSwordsman portrait: a gold-edged dark tricorn over long black
    hair that streams out behind him, his full beard, a slate-blue long coat open at the throat and piped in
    rust red down the front and round the hem, sleeves ending in wide rust cuffs, forearms bound in linen
    wraps to the knuckles, a brass-buckled brown belt with a powder horn, and a strap round one thigh."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    hair = hero.hair
    hair_cap(ctx)
    cocked_tricorn(ctx, "storm_dark", "gold_dark")
    _rachit_beard(ctx)

    # ---- long hair: thick locks from under the brim to the jaw, and a mane falling down his back that
    # sweeps out to his right as if the wind had it.
    with mb.bound_to("head"):
        for sign in (1, -1):
            mb.path([_at(ctx, sign * 0.19, -0.05, 0.1), _at(ctx, sign * 0.24, -0.02, -0.04), _at(ctx, sign * 0.25, 0.03, -0.18)], [0.06 * s, 0.055 * s, 0.03 * s], 5 if hq else 3, hair)
        mb.sphere(_at(ctx, 0, 0.12, 0.0), (0.2 * s, 0.12 * s, 0.18 * s), 6 if hq else 4, 3, hair, smooth=hq)
    with mb.bound_to("chest"):
        locks = (-0.16, -0.08, 0.0, 0.08, 0.16, -0.2, 0.2) if hq else (-0.12, 0.0, 0.12)
        for k, x in enumerate(locks):
            sweep = -0.06 - 0.05 * (x + 0.2)  # Every lock blows out toward his right (-X).
            pts = [Vector((x * w * s, 0.13 * g * s, 1.52 * s)),
                   Vector(((x * 1.2 + sweep * 0.5) * w * s, 0.22 * g * s, 1.36 * s)),
                   Vector(((x * 1.35 + sweep) * w * s, 0.27 * g * s, 1.2 * s)),
                   Vector(((x * 1.4 + sweep * 2.2) * w * s, 0.3 * g * s, (1.07 + 0.03 * (k % 2)) * s))]
            mb.path(pts, [0.055 * s, 0.06 * s, 0.045 * s, 0.015 * s], 5 if hq else 3, hair)
        for sign in (1, -1):  # A lock over each shoulder.
            pts = [Vector((sign * 0.17 * w * s, 0.04 * s, 1.5 * s)), Vector((sign * 0.24 * w * s, 0.0, 1.38 * s)), Vector((sign * 0.27 * w * s, 0.05 * s, 1.24 * s))]
            mb.path(pts, [0.045 * s, 0.045 * s, 0.015 * s], 5 if hq else 3, hair)

    # ---- the coat: open in a V at the throat over bare chest, piped in rust down the front.
    _open_collar(ctx, hero.top, ((0.15, 1.3), (0.175, 1.39), (0.2, 1.46)), gap=96, trim="rust")
    long_coat(ctx, hero.top, hero.top, tail_len=0.3)
    with mb.bound_to("chest"):
        for sign in (1, -1):
            mb.sphere((sign * 0.29 * w * s, 0.0, 1.31 * s), (0.12 * s, 0.14 * g * s, 0.065 * s), 6 if hq else 4, 3, hero.top, smooth=False)
        v = [_on_front(ctx, x, z, 0.27, 0.18, 0.01) for x, z in ((-0.07, 1.37), (0.07, 1.37), (0.0, 1.2))]
        y = min(p.y for p in v)
        mb.plate([Vector((p.x, y, p.z)) for p in v], 0.01 * s, "skin_mid")
        if hq:
            for sign in (1, -1):
                trim = [_on_front(ctx, sign * x, z, 0.27, 0.18, 0.012) for x, z in ((0.07, 1.37), (0.0, 1.2), (0.0, 1.04))]
                mb.path(trim, [0.01 * s] * len(trim), 3, "rust")
    if hq:
        with mb.bound_to("hips"):  # Rust edging down both front edges of the skirts and round the hem.
            for sign in (1, -1):
                a = math.radians(-10 if sign > 0 else 190)
                edge = [Vector((rx * s * w * math.cos(a), ry * g * s * math.sin(a) - 0.01 * s, z * s)) for rx, ry, z in ((0.235, 0.17, 0.95), (0.27, 0.2, 0.74), (0.3, 0.23, 0.3))]
                mb.path(edge, [0.014 * s] * len(edge), 3, "rust")
            hem = [Vector((0.305 * s * w * math.cos(math.radians(-10 + 200 * j / 10)), 0.235 * g * s * math.sin(math.radians(-10 + 200 * j / 10)), 0.31 * s)) for j in range(11)]
            mb.path(hem, [0.014 * s] * len(hem), 3, "rust")

    # ---- belt, buckle and powder horn, and a strap round the left thigh.
    with mb.bound_to("hips"):
        mb.box(tuple(_on_front(ctx, 0.0, 0.88, 0.235, 0.17, 0.02)), (0.07 * s, 0.02 * s, 0.06 * s), "brass")
        horn = [Vector((0.24 * w * s, -0.08 * g * s, 0.84 * s)), Vector((0.28 * w * s, -0.06 * g * s, 0.74 * s)), Vector((0.26 * w * s, 0.0, 0.66 * s))]
        mb.path(horn, [0.035 * s, 0.028 * s, 0.012 * s], 6 if hq else 3, "enamel")
        if hq:
            mb.tube(horn[0], horn[0] + Vector((0, 0, 0.03)) * s, 0.038 * s, sides=6, color="brass")
            mb.tube(Vector((-0.22 * w * s, -0.15 * g * s, 0.93 * s)), Vector((0.2 * w * s, -0.17 * g * s, 0.79 * s)), 0.02 * s, sides=4, color="leather_dark", flat=2.0)
    if hq:
        hip, knee = (Vector(p) for p in ctx.joints["thigh.L"])
        with mb.bound_to("thigh.L"):
            at = hip.lerp(knee, 0.62)
            mb.tube(at - Vector((0, 0, 0.025)) * s, at + Vector((0, 0, 0.025)) * s, 0.098 * s, sides=8, color="leather")
            mb.box((at.x, at.y - 0.098 * s, at.z), (0.045 * s, 0.015 * s, 0.045 * s), "brass")

    # ---- sleeves to mid-forearm with wide rust cuffs, linen wraps below them to the knuckles.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, -0.05), elbow.lerp(wrist, 0.42), 0.074 * s, 0.08 * s, sides=8 if hq else 4, color=hero.top)
            mb.tube(elbow.lerp(wrist, 0.36), elbow.lerp(wrist, 0.5), 0.086 * s, 0.092 * s, sides=8 if hq else 4, color="rust")
            if hq:
                for t in (0.6, 0.75, 0.9):  # The wraps' crossing turns.
                    mb.tube(elbow.lerp(wrist, t), elbow.lerp(wrist, t + 0.05), 0.058 * s, 0.058 * s, sides=6, color="canvas_dark")
    _boot_cuffs(ctx, "leather_dark", flare=1.1)


def draven_hunter(ctx):
    """Draven Cross: slick black hair with a silver-white forelock streak, trimmed goatee, high-collared
    weathered charcoal trench coat with bone clasps, neck scarf, and crossed chest bandoliers with twin daggers."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hair_slick(ctx)
    goatee(ctx)
    moustache(ctx)
    with mb.bound_to("head"):
        # Silver-white forelock streak sweeping neatly across the upper hairline.
        mb.path([
            _at(ctx, -0.02, -0.13, 0.22),
            _at(ctx, -0.06, -0.175, 0.17),
            _at(ctx, -0.09, -0.185, 0.12),
        ], [0.020 * s, 0.016 * s, 0.008 * s], 4 if hq else 3, "hair_white")
    long_coat(ctx, "iron", inner="cloth_black", tail_len=0.45)
    high_collar(ctx, "iron")
    scarf(ctx, "cloth_black")
    with mb.bound_to("chest"):
        # Bone clasps on collar and lapels.
        for dx, dz in ((-0.10, 1.38), (-0.10, 1.34), (0.14, 1.24), (-0.14, 1.24)) if hq else ((-0.10, 1.36),):
            mb.box((dx * w * s, -0.18 * g * s, dz * s), (0.045 * s, 0.02 * s, 0.018 * s), "parchment")
        # Crossed leather bandoliers + twin curved daggers tucked in across the chest.
        for sign in (1, -1):
            strap = [
                Vector((sign * 0.22 * w * s, -0.17 * g * s, 1.32 * s)),
                Vector((0, -0.22 * g * s, 1.18 * s)),
                Vector((-sign * 0.22 * w * s, -0.17 * g * s, 1.04 * s)),
            ]
            mb.path(strap, [0.022 * s] * 3, 4 if hq else 3, "leather_dark")
        for off in ((0.0, 0.0), (0.04, -0.04)) if hq else ((0.0, 0.0),):
            t = Vector((-0.09 * w * s, -0.22 * g * s, (1.20 + off[1]) * s))
            b = Vector(((0.10 + off[0]) * w * s, -0.20 * g * s, (1.06 + off[1]) * s))
            mb.tube(t, b, 0.016 * s, 0.008 * s, sides=4 if hq else 3, color="silver")
            mb.tube(t, t + Vector((-0.04 * s, -0.01 * s, 0.05 * s)), 0.014 * s, sides=4 if hq else 3, color="leather_dark")
    _boot_cuffs(ctx, "leather_dark", flare=1.05)


def tessa_sharpshooter(ctx):
    """Tessa Rhyne: dark auburn side-swept hair with a long shoulder braid, buckled dark leather vest with
    rolled sleeves, wide brass-cartridge bandolier, and hip pistol holster."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
    _tessa_hair(ctx)
    with mb.bound_to("chest"):
        # Buckled leather vest and twin brass front clasps.
        for dz in ((1.25, 1.17) if hq else (1.21,)):
            mb.box((0, -0.20 * g * s, dz * s), (0.14 * w * s, 0.025 * s, 0.025 * s), "leather_dark")
            mb.box((0, -0.215 * g * s, dz * s), (0.045 * s, 0.016 * s, 0.034 * s), "brass")
    short_jacket(ctx, "iron", inner="cloth_black")
    high_collar(ctx, "iron")
    bandolier(ctx, shells="brass")
    # Rolled short-sleeve cuffs on upper arms.
    for side in ("L", "R"):
        sh, el = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"])
        with mb.bound_to(f"upper_arm.{side}"):
            mb.tube(sh, sh.lerp(el, 0.55), 0.085 * s, 0.075 * s, sides=6 if hq else 4, color="iron")
    with mb.bound_to("hips"):
        _pistol(mb, s, Vector((-0.24 * w * s, -0.06 * g * s, 0.86 * s)), Vector((0, -0.05, -1)), Vector((-1, 0, 0)), hq=hq)
    _boot_cuffs(ctx, "leather_dark", flare=1.05)


def old_maren(ctx):
    """Old Maren: soot-streaked Scrap-Winds boiler engineer in heavy leather apron, welding goggles, and tool belt."""
    hair_wild(ctx)
    goggles_up(ctx, lens="amber")
    apron(ctx, "leather")
    tool_belt(ctx)
    _boot_cuffs(ctx, "iron", flare=1.05)


def veyra_mentor(ctx):
    """Mistress Veyra: Sable's Syndicate guild mentor in crimson-lined hood, dark velvet coat, gold trim, and knife bracers."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
    sorcerer_hood(ctx, lining="velvet", shell="cloth_black")
    long_coat(ctx, "cloth_black", inner="velvet", tail_len=0.46)
    high_collar(ctx, "velvet")
    sash(ctx, "gold_dark", tail=True)
    for side, sign in (("L", 1), ("R", -1)):
        near, far = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"][:2])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(near.lerp(far, 0.35), far, 0.058 * s, 0.052 * s, sides=6 if hq else 4, color="leather_dark")
            out = Vector((sign * 0.052 * s, 0, 0))
            mb.tube(near.lerp(far, 0.4) + out, far + out, 0.009 * s, sides=3, color="silver")
    _boot_cuffs(ctx, "cloth_black", flare=1.0)


def lt_sera(ctx):
    """Lieutenant Sera: May's former Armada squadmate in silver-trimmed cuirass, single left pauldron, and cracked right guard."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    hair_ponytail(ctx)
    cuirass(ctx, "silver", "gold")
    sash(ctx, "gem_red", tail=True)
    with mb.bound_to("chest"):
        # Intact gilded left pauldron, and a dark cracked iron shoulder guard on the right.
        mb.sphere((0.30 * w * s, 0, 1.32 * s), (0.14 * s, 0.16 * s, 0.10 * s), 6 if hq else 4, 3, "silver", smooth=False)
        mb.sphere((-0.30 * w * s, 0, 1.31 * s), (0.12 * s, 0.14 * s, 0.08 * s), 6 if hq else 4, 3, "iron", smooth=False)
        if hq:
            mb.box((-0.30 * w * s, -0.09 * s, 1.34 * s), (0.10 * s, 0.02 * s, 0.02 * s), "abyss")
    _boot_cuffs(ctx, "leather_dark", flare=1.05)


def subject_zero(ctx):
    """Subject Zero (Captain Veyne): Rachit's first infused Armada captain, scorched greatcoat over glowing
    cyan-gold Lift-Core veins and a heavy brass collar clamp."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
    hair_wild(ctx)
    long_coat(ctx, "iron", inner="abyss", tail_len=0.44)
    torn_shoulder(ctx)
    with mb.bound_to("chest"):
        # Brass collar clamp & glowing Lift-Core veins radiating across chest.
        mb.tube((-0.18 * w * s, -0.14 * g * s, 1.35 * s), (0.18 * w * s, -0.14 * g * s, 1.35 * s), 0.032 * s, sides=6 if hq else 4, color="brass")
        mb.sphere((0, -0.21 * g * s, 1.24 * s), (0.065 * s, 0.03 * s, 0.065 * s), 6 if hq else 4, 3, "liftstone", smooth=False)
        for dx, dz in ((-0.12, 1.15), (0.13, 1.14), (-0.08, 1.06)):
            mb.path([Vector((0, -0.20 * g * s, 1.24 * s)), Vector((dx * w * s, -0.19 * g * s, dz * s))], [0.012 * s, 0.006 * s], 3, "lightning")
    _boot_cuffs(ctx, "iron", flare=1.05)


def marquis_orlov(ctx):
    """Marquis Orlov: Stratum trophy collector in crimson velvet coat, gold cape, moustache, and brass monocle."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair_slick(ctx)
    moustache(ctx)
    with mb.bound_to("head"):
        eye = _at(ctx, -0.075, -0.185, 0.03)
        mb.sphere(eye, (0.042 * s, 0.012 * s, 0.042 * s), 8 if hq else 5, 3, "gold", smooth=False)
        mb.sphere(eye + Vector((0, -0.004 * s, 0)), (0.028 * s, 0.008 * s, 0.028 * s), 6 if hq else 4, 3, "glass", smooth=False)
    long_coat(ctx, "velvet", inner="gold", tail_len=0.44)
    high_collar(ctx, "velvet")
    gold_buttons(ctx)
    sash(ctx, "gold", tail=True)
    cape(ctx, "velvet", length=0.40, lining="gold")
    _boot_cuffs(ctx, "cloth_black", flare=1.0)


def scrap_bruiser(ctx):
    """The Scrap-Winds' heavy: a boiler-room thug in salvaged plate. A cast-iron furnace door for a breastplate,
    its grille still burning; a right arm cased in stacked pipe under a domed tank-end shoulder with a valve
    wheel on it; a bare, sooty left arm; a boiler and two bent exhausts on his back. A broad, stubbled jaw and
    a broken nose under a welding mask shoved up on his forehead. Leather apron, patched trousers, iron toes."""
    mb, s, g, w, hq, j = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq, ctx.joints
    skin, soot = ctx.hero.skin, "skin_mid"
    sides = ctx.q["torso"]

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def along(bone):
        """Local Z runs down the bone, in unscaled metres."""
        head, tail = (Vector(v) for v in j[bone])
        return Matrix.Translation(head) @ (tail - head).to_track_quat("Z", "X").to_matrix().to_4x4() @ Matrix.Scale(s, 4)

    def facing(centre, normal):
        return Matrix.Translation(p(*centre)) @ Vector(normal).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)

    def rings(rows):
        return [[(x, y + (row[3] if len(row) > 3 else 0) * s, z) for x, y, z in _body_ring(ctx, *row[:3], sides)] for row in rows]

    # ---- The bulk: a wedge of a torso, sloping up into the neck.
    with mb.bound_to("chest"):
        rows = [(0.255, 0.17, 1.05), (0.33, 0.225, 1.19), (0.335, 0.205, 1.3, 0.02), (0.2, 0.115, 1.4, 0.075)]
        mb.loft(rings(rows), "leather_dark", smooth=hq)
    with mb.bound_to("spine"):
        mb.loft(rings([(0.225, 0.165, 0.89), (0.25, 0.195, 0.97), (0.25, 0.175, 1.1)]), "leather_dark", smooth=hq)
    with mb.bound_to("neck"):
        mb.tube(p(0, 0.05, 1.3), p(0, 0.02, 1.48), 0.175 * s, 0.15 * s, sides=8 if hq else 6, color=skin, smooth=hq)

    # ---- The furnace door.
    def arch(half, z0, z1, rise, y):
        top = [(1, 0), (0.88, 0.55), (0.55, 0.9), (-0.55, 0.9), (-0.88, 0.55), (-1, 0)] if hq else [(1, 0), (0.65, 0.9), (-0.65, 0.9), (-1, 0)]
        return [p(-half, y, z0), p(half, y, z0)] + [p(half * u, y, z1 + rise * v) for u, v in top]

    with mb.bound_to("chest"):
        mb.plate(arch(0.265, 1.05, 1.265, 0.1, -0.315), 0.12 * s, "rust")
        mb.plate(arch(0.215, 1.085, 1.25, 0.08, -0.37), 0.05 * s, "iron")
        mb.box(p(0, -0.385, 1.195), (0.29 * s, 0.03 * s, 0.2 * s), "ember")
        bars = (1.1, 1.147, 1.195, 1.243, 1.29) if hq else (1.105, 1.195, 1.285)
        for z in bars:
            mb.box(p(0, -0.397, z), (0.31 * s, 0.036 * s, (0.017 if hq else 0.028) * s), "iron")
        for sign in (1, -1):
            mb.box(p(sign * 0.152, -0.396, 1.195), (0.026 * s, 0.038 * s, 0.215 * s), "iron_light")
        # Two strap hinges on his left, a latch lever on his right.
        for z in (1.115, 1.27):
            mb.box(p(0.215, -0.392, z), (0.12 * s, 0.03 * s, 0.036 * s), "iron_light")
        if hq:
            mb.box(p(-0.205, -0.39, 1.19), (0.06 * s, 0.045 * s, 0.06 * s), "iron_light")
            mb.tube(p(-0.215, -0.42, 1.21), p(-0.235, -0.43, 1.105), 0.016 * s, 0.021 * s, sides=5, color="iron_light")
            for x, z in ((-0.22, 1.067), (0, 1.067), (0.22, 1.067), (-0.241, 1.13), (-0.241, 1.255), (0.241, 1.19), (-0.1, 1.338), (0.1, 1.338)):
                mb.sphere(p(x, -0.376, z), (0.015 * s, 0.011 * s, 0.015 * s), 4, 2, "iron_light", smooth=False)
        # The harness: over the left shoulder from the door to the boiler, and round the right ribs.
        strap = [p(0.22, -0.29, 1.29), p(0.26, -0.15, 1.385), p(0.26, 0.09, 1.405), p(0.16, 0.32, 1.33)]
        strap = strap if hq else strap[:1] + strap[2:]
        mb.path(strap, [0.036 * s] * len(strap), 4 if hq else 3, "leather")

    # ---- The back: a boiler with a burning vent, and two bent exhausts well clear of the head.
    with mb.bound_to("chest"):
        with mb.xf(Matrix.Translation(p(0, 0.44, 0)) @ Matrix.Scale(s, 4)):
            tank = [(0.08, 0.93), (0.15, 0.965), (0.18, 1.02), (0.18, 1.33), (0.145, 1.395), (0.06, 1.42)] if hq else [(0.1, 0.94), (0.18, 1.02), (0.18, 1.33), (0.08, 1.41)]
            mb.lathe(tank, 10 if hq else 6, "rust", smooth=hq)
            if hq:
                mb.lathe([(0.19, 1.285), (0.19, 1.325)], 10, "iron", smooth=False)
            mb.box((0, 0.165, 1.17), (0.21, 0.07, 0.19), "iron")
            mb.box((0, 0.19, 1.17), (0.155, 0.03, 0.135), "ember")
            for z in ((1.135, 1.17, 1.205) if hq else ()):
                mb.box((0, 0.2, z), (0.17, 0.026, 0.014 if hq else 0.03), "iron_light")
        for sign, top in ((1, 1.74), (-1, 1.6)):
            pts = [p(sign * 0.1, 0.44, 1.31), p(sign * 0.29, 0.43, 1.35), p(sign * 0.35, 0.42, 1.44), p(sign * 0.35, 0.42, top - 0.06), p(sign * 0.42, 0.45, top + 0.03)]
            if not hq:
                pts = [pts[0], pts[2], pts[4]]
            mb.path(pts, [0.054 * s] * len(pts), 6 if hq else 4, "iron")
            out = (pts[-1] - pts[-2]).normalized() * s
            mb.tube(pts[-1] - out * 0.03, pts[-1] + out * 0.018, (0.052 if hq else 0.066) * s, sides=6 if hq else 4, color="ember")
            if hq:
                mb.tube(pts[-1] - out * 0.035, pts[-1] + out * 0.01, 0.07 * s, sides=6, color="rust")

    # ---- The right arm: a domed tank end for a shoulder, then pipe sections stacked flange on flange.
    n = 10 if hq else 6
    dome = (-0.425, 0.0, 1.3)
    with mb.bound_to("chest"):
        with mb.xf(Matrix.Translation(p(*dome)) @ Matrix.Rotation(math.radians(-16), 4, "Y") @ Matrix.Scale(s, 4)):
            cap = [(0.235, -0.05), (0.235, 0.0), (0.205, 0.0), (0.195, 0.07), (0.145, 0.145), (0.06, 0.18)] if hq else [(0.225, -0.05), (0.21, 0.03), (0.08, 0.18)]
            mb.lathe(cap, 10 if hq else 6, (lambda i, _k: "iron" if i < 2 else "rust") if hq else "rust", smooth=False)
            if hq:
                for k in range(5):
                    a = math.pi * (0.95 + 0.25 * k)
                    mb.sphere((0.217 * math.cos(a), 0.217 * math.sin(a), 0.004), 0.017, 4, 2, "iron_light", smooth=False)
        # The valve wheel, facing the enemy.
        normal = Vector((-0.4, -0.8, 0.45)).normalized()
        centre = Vector(dome) + normal * 0.245
        with mb.xf(facing(centre, normal)):
            count = 10 if hq else 6
            hoop = [(0.115 * math.cos(2 * math.pi * k / count), 0.115 * math.sin(2 * math.pi * k / count), 0) for k in range(count)]
            mb.path(hoop + [hoop[0]], [0.02] * (count + 1), 4 if hq else 3, "iron_light")
            mb.tube((0, 0, -0.1), (0, 0, 0.02), 0.032, sides=6 if hq else 4, color="iron")
            for a in ((0.3, 1.35, 2.4) if hq else (0.6,)):
                c, d = 0.112 * math.cos(a), 0.112 * math.sin(a)
                mb.tube((-c, -d, 0), (c, d, 0), 0.012, sides=4 if hq else 3, color="iron_light")
    if hq:
        upper = [(0.13, 0.0), (0.135, 0.12), (0.168, 0.12), (0.168, 0.16), (0.135, 0.16), (0.135, 0.235), (0.168, 0.235), (0.168, 0.275), (0.12, 0.3)]
        fore = [(0.115, -0.02), (0.15, 0.04), (0.17, 0.165), (0.2, 0.165), (0.2, 0.215), (0.14, 0.235)]
        shade = lambda i, _k: "iron" if i in (1, 2, 3, 5, 6, 7) else "rust"
        cuff = lambda i, _k: "iron" if i > 1 else "rust"
    else:
        upper = [(0.13, 0.0), (0.14, 0.2), (0.168, 0.22), (0.15, 0.29)]
        fore = [(0.13, 0.0), (0.16, 0.14), (0.2, 0.16), (0.18, 0.235)]
        shade = cuff = lambda i, _k: "iron" if i else "rust"
    with mb.bound_to("upper_arm.R"):
        with mb.xf(along("upper_arm.R")):
            mb.lathe(upper, n, shade, smooth=False)
    with mb.bound_to("lower_arm.R"):
        with mb.xf(along("lower_arm.R")):
            if hq:
                mb.sphere((0, 0, -0.005), 0.145, 8, 3, "iron", smooth=False)
            mb.lathe(fore, n, cuff, smooth=False)
            if hq:
                front = min(range(16), key=lambda k: (along("lower_arm.R").to_3x3() @ Vector((math.cos(k * math.pi / 8), math.sin(k * math.pi / 8), 0))).y)
                for k in range(-2, 3):
                    a = front * math.pi / 8 + k * math.pi / 4.5
                    mb.sphere((0.185 * math.cos(a), 0.185 * math.sin(a), 0.16), 0.016, 4, 2, "iron_light", smooth=False)
    # The gauntlet: a slab of a fist closed round the hand bone, where the maul's haft sits.
    palm = (Vector(j["hand.R"][0]) + Vector(j["hand.R"][1])) / 2
    with mb.bound_to("hand.R"):
        with mb.xf(Matrix.Translation(palm) @ Matrix.Scale(s, 4)):
            mb.lathe([(0.1, -0.125), (0.145, -0.085), (0.155, 0.03), (0.12, 0.09)], 8 if hq else 6, "iron", smooth=False, phase=math.pi / 8)
            if hq:
                for k in range(4):
                    x = -0.093 + 0.062 * k
                    y = -0.135 if k in (0, 3) else -0.15
                    mb.box((x, y, 0.0), (0.054, 0.05, 0.085), "iron_light")
                mb.box((0, -0.128, -0.075), (0.225, 0.05, 0.06), "rust")
                mb.tube((0.13, -0.03, 0.05), (0.1, -0.15, -0.03), 0.034, 0.028, sides=6, color="rust")
            else:
                mb.box((0, -0.135, -0.01), (0.23, 0.06, 0.11), "iron_light")

    # ---- The left arm: bare, brawny and sooty, with a leather wrap at the wrist.
    grime = {(2, 3), (3, 2), (3, 3), (3, 4), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (4, 7), (4, 8)}
    streaks = (lambda i, k: soot if (i, k) in grime else skin) if hq else skin
    m = 10 if hq else 5
    with mb.bound_to("upper_arm.L"):
        with mb.xf(along("upper_arm.L")):
            arm = [(0.08, -0.13), (0.155, -0.07), (0.175, 0.01), (0.15, 0.09), (0.152, 0.17), (0.115, 0.29)] if hq else [(0.1, -0.12), (0.175, 0.0), (0.15, 0.16), (0.11, 0.29)]
            mb.lathe(arm, m, streaks, smooth=hq)
    with mb.bound_to("lower_arm.L"):
        with mb.xf(along("lower_arm.L")):
            mb.lathe([(0.1, -0.03), (0.138, 0.05), (0.12, 0.13)] if hq else [(0.1, -0.02), (0.13, 0.1)], m, soot, smooth=hq)
            mb.lathe([(0.126, 0.1), (0.108, 0.235)], m, "leather", smooth=False)
            if hq:
                mb.lathe([(0.129, 0.15), (0.126, 0.18)], m, "leather_dark", smooth=False)
    wrist, tip = (Vector(v) for v in j["hand.L"])
    with mb.bound_to("hand.L"):
        mid = wrist.lerp(tip, 0.6)
        if hq:
            with mb.xf(Matrix.Translation(mid) @ Matrix.Scale(s, 4)):
                mb.lathe([(0.06, -0.095), (0.09, -0.06), (0.095, 0.03), (0.065, 0.085)], 8, soot, smooth=False, phase=math.pi / 8)
                mb.box((0, -0.075, -0.02), (0.14, 0.055, 0.085), soot)
            mb.tube(wrist + Vector((-0.03, -0.05, 0)) * s, mid + Vector((-0.06, -0.09, -0.04)) * s, 0.034 * s, 0.028 * s, sides=5, color=soot)
        else:
            mb.box(tuple(mid), (0.15 * s, 0.14 * s, 0.18 * s), soot)

    # ---- The head: all jaw and scowl.
    def jaw_ring(rx, ry, z, y):
        count, turn = (12, 0.5) if hq else (8, 0.5)
        return [_at(ctx, rx * math.cos(2 * math.pi * (k + turn) / count), y + ry * math.sin(2 * math.pi * (k + turn) / count), z) for k in range(count)]

    with mb.bound_to("head"):
        jaw = [(0.125, 0.12, -0.235, -0.055), (0.185, 0.165, -0.19, -0.04), (0.2, 0.178, -0.12, -0.025), (0.2, 0.185, -0.05, -0.01), (0.17, 0.16, 0.01, 0.0)]
        if not hq:
            jaw = [jaw[0], jaw[1], jaw[2], (0.21, 0.205, 0.0, 0.0), (0.17, 0.17, 0.12, 0.0)]
        # Singed stubble up to the lip and the sideburns, bare skin above.
        mb.loft([jaw_ring(*row) for row in jaw], lambda i, k: skin if i > 2 or k < (6 if hq else 4) else ctx.hero.hair if i < 2 else soot if hq else skin, smooth=False)
        if hq:
            mb.sphere(_at(ctx, 0, -0.165, 0.082), (0.15 * s, 0.045 * s, 0.03 * s), 8, 3, skin, smooth=False)
            for sign in (1, -1):
                mb.path([_at(ctx, sign * 0.018, -0.214, 0.056), _at(ctx, sign * 0.08, -0.205, 0.084), _at(ctx, sign * 0.15, -0.155, 0.096)], [0.021 * s, 0.021 * s, 0.01 * s], 4, ctx.hero.hair)
            # A nose broken twice, so the bridge and the tip no longer line up.
            mb.sphere(_at(ctx, 0.016, -0.2, 0.018), (0.026 * s, 0.032 * s, 0.036 * s), 6, 4, skin)
            mb.sphere(_at(ctx, -0.008, -0.215, -0.034), (0.046 * s, 0.042 * s, 0.032 * s), 8, 4, skin)
            # A downturned mouth with a heavy lower lip.
            mb.path([_at(ctx, -0.075, -0.185, -0.118), _at(ctx, -0.02, -0.206, -0.096), _at(ctx, 0.03, -0.206, -0.096), _at(ctx, 0.08, -0.183, -0.122)], [0.008 * s, 0.012 * s, 0.012 * s, 0.008 * s], 4, "eye_dark")
            mb.box(_at(ctx, 0.003, -0.2, -0.122), (0.085 * s, 0.026 * s, 0.022 * s), "skin_dark")
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.205, 0.01, -0.005), (0.024 * s, 0.036 * s, 0.05 * s), 5, 2, skin, smooth=False)
        else:
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.01, -0.21, 0.056), _at(ctx, sign * 0.15, -0.17, 0.095), 0.024 * s, sides=3, color=ctx.hero.hair)
            mb.box(_at(ctx, 0.006, -0.2, -0.02), (0.07 * s, 0.09 * s, 0.075 * s), skin)
            mb.box(_at(ctx, 0, -0.19, -0.105), (0.13 * s, 0.03 * s, 0.02 * s), "hair_black")

        # The welding mask, hinged at the temples and shoved up over the forehead.
        facets = ((-0.24, 0.0), (-0.215, -0.17), (-0.14, -0.245), (0.14, -0.245), (0.215, -0.17), (0.24, 0.0))
        shell = []
        for wide, deep, z in ((0.62, 0.95, -0.2), (1.0, 1.0, -0.09), (1.0, 1.0, 0.12), (0.8, 0.86, 0.19)) if hq else ((0.68, 0.95, -0.2), (1.0, 1.0, -0.07), (0.9, 0.93, 0.18)):
            shell.append([(x * wide, y * deep, z) for x, y in facets] + [(x * wide * 0.9, y * deep * 0.88, z) for x, y in reversed(facets)])
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.03 if hq else 0.055, 0.155 if hq else 0.145)) @ Matrix.Rotation(math.radians(-47), 4, "X") @ Matrix.Scale(s * 0.92, 4)):
            mb.loft(shell, "iron", smooth=False)
            mb.box((0, -0.24, 0.035), (0.27, 0.05, 0.145), "rust")
            mb.box((0, -0.25, 0.035), (0.215, 0.044, 0.08), "eye_dark")
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.0, 0.065)) @ Matrix.Rotation(math.radians(6), 4, "X") @ Matrix.Scale(s, 4)):
            if hq:
                mb.lathe([(0.207, -0.02), (0.207, 0.02)], 12, "leather", smooth=False)
        for sign in (1, -1) if hq else ():
            mb.tube(_at(ctx, sign * 0.19, 0, 0.1), _at(ctx, sign * 0.262, 0, 0.1), 0.042 * s, sides=6, color="iron_light")

    # ---- Below the belt: a stiff leather apron, flared so the knees stay behind it when he walks.
    panel = [(0.228, 0.205, 0.9, 74), (0.25, 0.25, 0.72, 74), (0.268, 0.295, 0.56, 72), (0.274, 0.312, 0.5, 71)]
    with mb.bound_to("hips"):
        rows = panel if hq else [panel[0], panel[2], panel[3]]
        last = len(rows) - 2
        mb.loft(_front_shell(ctx, rows), lambda i, _k: "leather_dark" if i == last else "leather", smooth=False)
        mb.loft(rings([(0.255, 0.236, 0.855), (0.25, 0.234, 0.94)]), "leather_dark", smooth=False)
        mb.box(p(0, -0.326, 0.897), (0.15 * s, 0.035 * s, 0.1 * s), "iron_light")
        if hq:
            mb.box(p(0, -0.333, 0.897), (0.095 * s, 0.036 * s, 0.05 * s), "leather_dark")
            for x, z in ((-0.25, 0.8), (0.25, 0.8), (-0.26, 0.6), (0.26, 0.6)):
                mb.sphere((x * s, _front_y(ctx, panel, x * s, z * s) - 0.002 * s, z * s), 0.018 * s, 4, 2, "iron_light", smooth=False)
            # A scorched hide patch riveted on.
            patch = [(-0.17, 0.74), (-0.03, 0.75), (-0.02, 0.62), (-0.15, 0.6)]
            mb.plate([(x * s, _front_y(ctx, panel, x * s, 0.67 * s) - 0.012 * s - (0.67 - z) * 0.37 * s, z * s) for x, z in patch], 0.018 * s, "rust_dark")

    for side, sign in (("L", 1), ("R", -1)):
        with mb.bound_to(f"shin.{side}"):
            with mb.xf(along(f"shin.{side}")):
                # Trousers bunched over the boot tops.
                mb.lathe([(0.12, -0.07), (0.158, 0.0), (0.165, 0.09), (0.125, 0.14)] if hq else [(0.158, -0.03), (0.166, 0.14)], 8 if hq else 6, ctx.hero.legs, smooth=False, phase=math.pi / 8)
            if side == "L" or hq:
                x = j[f"shin.{side}"][0][0] / s
                mb.box(p(x + sign * 0.012, -0.16, 0.4 if side == "L" else 0.37), (0.12 * s, 0.03 * s, 0.1 * s), "canvas_dark" if side == "L" else "rust_dark")
        with mb.bound_to(f"foot.{side}"):
            x = j[f"foot.{side}"][0][0] / s
            count = 8 if hq else 5

            def oval(rx, ry, z, y):
                return [p(x + rx * math.cos(2 * math.pi * (k + 0.5) / count), y + ry * math.sin(2 * math.pi * (k + 0.5) / count), z) for k in range(count)]
            mb.loft([oval(0.13, 0.2, 0.0, -0.05), oval(0.13, 0.195, 0.09, -0.05), oval(0.128, 0.13, 0.2, 0.0)], "leather_dark", smooth=False)
            mb.loft([oval(0.138, 0.11, -0.002, -0.165), oval(0.138, 0.108, 0.075, -0.165), oval(0.09, 0.07, 0.128, -0.15)], "iron_light", smooth=False)


# ---- the Scrap-Winds' rank and file ---------------------------------------------------------------
# The Bruiser's crew, met several to a deck. The helpers are private to the two of them.

def _scrap_along(ctx, bone):
    """Local Z runs down the bone, in unscaled metres."""
    head, tail = (Vector(v) for v in ctx.joints[bone])
    return Matrix.Translation(head) @ (tail - head).to_track_quat("Z", "X").to_matrix().to_4x4() @ Matrix.Scale(ctx.s, 4)


def _scrap_facing(ctx, centre, normal):
    """Local Z points along normal and local Y as near up as it can, in unscaled metres."""
    return Matrix.Translation(Vector(centre)) @ Vector(normal).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(ctx.s, 4)


def _scrap_ribbon(ctx, pairs, color, thick=0.014):
    """A thin curved panel facing the front. pairs are (top, bottom) points, running from his right to his left."""
    back = Vector((0, thick * ctx.s, 0))
    ctx.mb.loft([[top, low, low + back, top + back] for top, low in pairs], color)


def _scrap_smudge(ctx, stations, color="skin_dark"):
    """Soot on the skin: stations are head-relative (x, top z, bottom z)."""
    _scrap_ribbon(ctx, [(_on_skull(ctx, x, a, 0.011), _on_skull(ctx, x, b, 0.011)) for x, a, b in stations], color)


def _scrap_cloth(ctx, bone, rows, color, jag=0.0, sides=None):
    """A loose tube of cloth round a limb, from (radius, distance along the bone) rows. jag tears the last edge."""
    n = sides or (8 if ctx.hq else 5)
    rings = []
    for i, (r, z) in enumerate(rows):
        tear = jag if i == len(rows) - 1 else 0.0
        rings.append([(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z + tear * (1, -0.7, 0.35, -1)[k % 4]) for k in range(n)])
    with ctx.mb.bound_to(bone), ctx.mb.xf(_scrap_along(ctx, bone)):
        ctx.mb.loft(rings, color, caps=(False, True), smooth=False)


def _scrap_boot(ctx, side, rows, color):
    """Foot loft from (half width, half length, height, y) rows."""
    x, n = ctx.joints[f"foot.{side}"][0][0] / ctx.s, 8 if ctx.hq else 4
    if not ctx.hq:  # Four-sided like the base foot, and big enough to swallow it.
        rows = [(rx * 1.26, ry * 1.2, z, y) for rx, ry, z, y in rows]
    rings = [[Vector((x + rx * math.cos(2 * math.pi * (k + 0.5) / n), y + ry * math.sin(2 * math.pi * (k + 0.5) / n), z)) * ctx.s for k in range(n)] for rx, ry, z, y in rows]
    with ctx.mb.bound_to(f"foot.{side}"):
        ctx.mb.loft(rings, color, smooth=False)


def _scrap_cog(ctx, r, thick, color, bend=0.0, hole="eye_dark"):
    """A gear lying in local XY. bend folds its top and bottom back, as if hammered over something."""
    mb, hq = ctx.mb, ctx.hq
    teeth, shape = (7, ((0, 0.76), (0.13, 1), (0.48, 1), (0.61, 0.76))) if hq else (6, ((0.25, 1), (0.75, 0.7)))

    def ring(points, z):
        return [(r * u * math.cos(a), r * u * math.sin(a), z - bend * (r * u * math.sin(a)) ** 2) for a, u in points]
    rim = [(2 * math.pi * (k + t) / teeth, u) for k in range(teeth) for t, u in shape]
    mb.loft([ring(rim, 0), ring(rim, thick)], color)
    if hq:
        mb.lathe([(r * 0.5, thick * 0.5), (r * 0.42, thick * 1.7)], 7, "iron", smooth=False, caps=(False, True))
    # A solid stud, like every lens and gauge here: a lone disc has no outside, so the exporter can face it backwards.
    mb.lathe([(r * 0.24, thick * z) for z in ((1.0, 1.75) if hq else (0.6, 1.1))], 6 if hq else 4, hole, smooth=False)


def _scrap_locks(ctx, locks, r0=0.05):
    """Shaggy locks: (angle, start radius, start z, end radius, end z), head-relative; 270 degrees is the front."""
    for i, (angle, r1, z1, r2, z2) in enumerate(locks):
        def at(r, z, turn=0.0):
            a = math.radians(angle + turn)
            return _at(ctx, r * math.cos(a), 0.02 + r * math.sin(a), z)
        turn = 9 if i % 2 else -9
        if ctx.hq:
            ctx.mb.path([at(r1, z1), at(r1 + (r2 - r1) * 0.35, z1 + (z2 - z1) * 0.6), at(r2, z2, turn)], [r0 * ctx.s, r0 * 0.8 * ctx.s, 0.004 * ctx.s], 4, ctx.hero.hair)
        else:
            ctx.mb.tube(at(r1, z1), at(r2, z2, turn), r0 * 1.15 * ctx.s, 0.004 * ctx.s, sides=3, color=ctx.hero.hair)


def scrap_hand(ctx, grim=False):
    """The Scrap-Winds' looter, after his portrait: a wiry chancer in a baggy, grimy cap with brass goggles pushed
    up on it, straw hair everywhere and a gap in his grin. A riveted vest over a torn shirt, a gear hammered into
    a pauldron on his left shoulder, odd boots, and a sack of loot bigger than he is with a pipe and a cog
    sticking out of it: the sack is what tells him apart on a crowded deck. grim shuts the grin, for the dawn scene."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    skin, shirt = ctx.hero.skin, ctx.hero.top

    def p(x, y, z):
        return Vector((x, y, z)) * s

    # ---- The sack.
    def lump(rx, ry, z, x, y, i):
        n = 10 if hq else 7
        out = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            swell = 1 + 0.09 * math.sin(3 * a + i * 1.9) + 0.05 * math.sin(2 * a - i * 2.3)
            out.append(p(x + rx * swell * math.cos(a), y + ry * swell * math.sin(a), z + 0.09 * rx * math.sin(2 * a + i) - 0.1 * (x + rx * math.cos(a))))
        return out
    bag = [(0.17, 0.11, 0.8, 0.05, 0.37), (0.33, 0.21, 0.88, 0.04, 0.4), (0.375, 0.26, 1.03, 0.02, 0.42), (0.365, 0.235, 1.2, -0.02, 0.4), (0.3, 0.18, 1.34, -0.05, 0.36), (0.2, 0.125, 1.43, -0.06, 0.34), (0.23, 0.15, 1.485, -0.06, 0.34)]
    if not hq:
        bag = [bag[0], bag[2], bag[3], bag[5], bag[6]]
    with mb.bound_to("chest"):
        mb.loft([lump(*row, i) for i, row in enumerate(bag)], lambda i, k: "cloth_brown" if i == 0 or (i, k) in ((1, 3), (3, 1), (3, 5), (2, 7)) else "canvas_dark", smooth=False) if hq else mb.loft([lump(*row, i) for i, row in enumerate(bag)], "canvas_dark")
        if hq:
            mb.loft([lump(0.225, 0.145, 1.412, -0.06, 0.34, 5), lump(0.22, 0.142, 1.447, -0.06, 0.34, 5)], "rope", caps=(False, False))
            # A stitched patch on the back of it.
            mb.plate([p(-0.14, 0.655, 1.13), p(0.05, 0.675, 1.15), p(0.07, 0.675, 0.99), p(-0.11, 0.655, 0.96)][::-1], 0.03 * s, "faction_a")
        # The pipe, up over his right shoulder, with a flanged elbow.
        pipe = [p(-0.15, 0.34, 1.36), p(-0.33, 0.35, 1.73), p(-0.39, 0.33, 1.8), p(-0.5, 0.3, 1.8)] if hq else [p(-0.15, 0.34, 1.4), p(-0.35, 0.35, 1.78), p(-0.5, 0.3, 1.8)]
        mb.path(pipe, [0.046 * s] * len(pipe), 6 if hq else 4, "iron_light")
        if hq:
            out = (pipe[-1] - pipe[-2]).normalized() * s
            mb.tube(pipe[-1] - out * 0.02, pipe[-1] + out * 0.015, 0.066 * s, sides=6, color="rust")
            up = (pipe[1] - pipe[0]).normalized() * s
            mb.tube(pipe[1] - up * 0.06, pipe[1] - up * 0.02, 0.062 * s, sides=6, color="rust")
        with mb.xf(_scrap_facing(ctx, p(0.19, 0.33, 1.51), (0.25, -0.95, 0.2))):
            _scrap_cog(ctx, 0.155, 0.035, "brass")
        # Its rope strap, over the right shoulder and round under the left arm.
        strap = [p(-0.17, 0.2, 1.36), p(-0.175, 0.02, 1.395), p(-0.13, -0.165, 1.27), p(0.06, -0.2, 1.1), p(0.215, -0.12, 0.98), p(0.25, 0.17, 0.95)]
        strap = strap if hq else strap[1:5]
        mb.path(strap, [0.022 * s] * len(strap), 4 if hq else 3, "rope")

    # ---- The vest.
    if hq:
        with mb.bound_to("chest"):
            mb.loft(_open_shell(ctx, [(0.258, 0.18, 1.06), (0.318, 0.192, 1.27), (0.19, 0.145, 1.37)], 27), "leather")
            for z, rx, ry in ((1.12, 0.277, 0.185), (1.23, 0.306, 0.191)):
                for a in (232, 308):
                    a = math.radians(a)
                    mb.sphere(p(rx * w * math.cos(a), ry * g * math.sin(a), z), 0.014 * s, 4, 2, "iron_light", smooth=False)
            for x in (-0.21, 0.13):
                mb.sphere(p(x, -0.135, 1.325), 0.014 * s, 4, 2, "iron_light", smooth=False)
        with mb.bound_to("spine"):
            mb.loft(_open_shell(ctx, [(0.226, 0.164, 0.9), (0.264, 0.183, 1.1)], 24), "leather")
            mb.box(p(0.05, -0.15, 1.0), (0.085 * s, 0.018 * s, 0.075 * s), "canvas_dark")
    else:
        front = lambda _i, k: shirt if k in (5, 6) else "leather"
        with mb.bound_to("chest"):
            mb.loft([_body_ring(ctx, *row, 8) for row in ((0.265, 0.19, 1.05), (0.325, 0.2, 1.27), (0.18, 0.14, 1.37))], front)
        with mb.bound_to("spine"):
            mb.loft([_body_ring(ctx, *row, 8) for row in ((0.23, 0.175, 0.9), (0.268, 0.19, 1.09))], front, caps=(False, False))
    # A stand collar, tipped up behind, open on a bare throat.
    with mb.bound_to("chest"):
        if hq:
            collar = _open_shell(ctx, [(0.135, 0.12, 1.33), (0.18, 0.155, 1.41)], 42, wall=0.014)
            mb.loft([[(x, y, z + 0.16 * y) for x, y, z in ring] for ring in collar], shirt)
        out = 0 if hq else -0.022
        _scrap_ribbon(ctx, [(p(-0.06, -0.12, 1.355), p(-0.05, -0.135, 1.33)), (p(0, -0.14 + out, 1.355), p(0, -0.168 + out, 1.215)), (p(0.06, -0.12, 1.355), p(0.05, -0.135, 1.33))], skin, thick=0.03)

    # ---- The bent gear on his left shoulder.
    with mb.bound_to("chest"):
        with mb.xf(_scrap_facing(ctx, p(0.295, -0.035, 1.335), (0.62, -0.42, 0.66))):
            # A leather pad under it, so it sits on the shoulder instead of hovering.
            mb.lathe([(0.1, -0.12), (0.135, -0.05), (0.1, 0.0)] if hq else [(0.12, -0.11), (0.12, -0.02)], 8 if hq else 5, "leather_dark", smooth=False)
            _scrap_cog(ctx, 0.18, 0.03, "rust", bend=3.4, hole="iron_light")

    # ---- Torn sleeves: the left gone at the elbow, the right hanging to mid-forearm.
    _scrap_cloth(ctx, "upper_arm.L", [(0.076, 0.02), (0.084, 0.15), (0.1, 0.25)], shirt, jag=0.035)
    _scrap_cloth(ctx, "lower_arm.R", [(0.068, -0.03), (0.072, 0.07), (0.088, 0.145)], shirt, jag=0.03)
    if hq:
        with mb.bound_to("upper_arm.R"), mb.xf(_scrap_along(ctx, "upper_arm.R")):
            mb.lathe([(0.073, 0.12), (0.07, 0.2)], 8, "leather", smooth=False)
        with mb.bound_to("lower_arm.L"), mb.xf(_scrap_along(ctx, "lower_arm.L")):
            mb.lathe([(0.06, 0.13), (0.056, 0.2)], 8, "faction_a", smooth=False)

    # ---- Rope belt, patched trousers, odd boots.
    with mb.bound_to("hips"):
        mb.box(p(0.07, -0.205, 0.905), (0.075 * s, 0.05 * s, 0.07 * s), "rope")
        for x, z in ((0.05, 0.74), (0.11, 0.78)) if hq else ((0.09, 0.75),):
            mb.tube(p(0.07, -0.215, 0.9), p(x, -0.235, z), 0.015 * s, 0.024 * s, sides=4 if hq else 3, color="rope")
    lx, rx = ctx.joints["shin.L"][0][0] / s, ctx.joints["shin.R"][0][0] / s
    with mb.bound_to("thigh.R"):
        _scrap_ribbon(ctx, [(p(rx + x, y, 0.66), p(rx + x + 0.012, y + 0.005, 0.53)) for x, y in ((-0.055, -0.07), (0, -0.098), (0.05, -0.08))], "faction_a", thick=0.03)
    _scrap_cloth(ctx, "shin.L", [(0.082, -0.03), (0.09, 0.08), (0.108, 0.19)], ctx.hero.legs, jag=0.03)
    if hq:
        with mb.bound_to("shin.L"):
            _scrap_ribbon(ctx, [(p(lx + x, y, 0.47), p(lx + x, y - 0.006, 0.36)) for x, y in ((-0.05, -0.085), (0, -0.105), (0.055, -0.085))], "canvas_dark", thick=0.03)
        with mb.bound_to("shin.R"), mb.xf(_scrap_along(ctx, "shin.R")):
            mb.lathe([(0.084, 0.0), (0.098, 0.03), (0.092, 0.085)], 8, "rust_dark", smooth=False)
    _scrap_boot(ctx, "L", [(0.098, 0.16, 0.0, -0.045), (0.096, 0.15, 0.09, -0.045), (0.08, 0.075, 0.18, 0.0)], "leather")
    _scrap_boot(ctx, "R", [(0.103, 0.09, -0.002, -0.13), (0.103, 0.088, 0.075, -0.13), (0.065, 0.055, 0.12, -0.115)], "iron_light")

    # ---- The head: straw hair, soot and a gappy grin.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.045, -0.01), (0.212 * s, 0.203 * s, 0.195 * s), 8 if hq else 6, 5 if hq else 4, ctx.hero.hair, smooth=hq)
        locks = [(-24, 0.19, 0.06, 0.235, -0.15), (2, 0.18, 0.03, 0.31, -0.13), (30, 0.18, 0.0, 0.29, -0.2), (62, 0.18, 0.0, 0.3, -0.17), (118, 0.18, 0.0, 0.3, -0.17), (150, 0.18, 0.0, 0.29, -0.2), (178, 0.18, 0.03, 0.31, -0.13), (204, 0.19, 0.06, 0.235, -0.15)]
        _scrap_locks(ctx, locks if hq else [locks[0], locks[1], locks[3], locks[4], locks[6], locks[7]])
        if hq:
            for x0, x1, z1 in ((-0.12, -0.135, 0.055), (-0.02, 0.015, 0.075), (0.09, 0.125, 0.06)):
                mb.tube(_at(ctx, x0, -0.165, 0.14), _on_skull(ctx, x1, z1, 0.02), 0.032 * s, 0.004 * s, sides=4, color=ctx.hero.hair)
            if grim:
                # Shut tight, barely turned down at the corners, with a shadow under the lower lip.
                line = lambda x: -0.1 - 0.9 * x * x + 0.03 * x
                _scrap_ribbon(ctx, [(_on_skull(ctx, x, line(x) + t, 0.013), _on_skull(ctx, x, line(x) - t, 0.013)) for x, t in ((-0.06, 0.003), (-0.03, 0.005), (0, 0.0055), (0.03, 0.005), (0.06, 0.003))], "eye_dark")
                _scrap_ribbon(ctx, [(_on_skull(ctx, x, z, 0.011), _on_skull(ctx, x, z - t, 0.011)) for x, z, t in ((-0.026, -0.126, 0.004), (0, -0.127, 0.01), (0.026, -0.126, 0.004))], "skin_dark")
            else:
                smile = lambda x: -0.086 + 2.6 * x * x + 0.1 * x
                fat = lambda x: 1 - (x / 0.093) ** 2
                _scrap_ribbon(ctx, [(_on_skull(ctx, x, smile(x) + 0.006, 0.013), _on_skull(ctx, x, smile(x) - 0.004 - 0.05 * fat(x), 0.013)) for x in (-0.088, -0.05, 0, 0.05, 0.088)], "eye_dark")
                for span in ((-0.072, -0.05, -0.03), (-0.004, 0.025, 0.05, 0.076)):
                    _scrap_ribbon(ctx, [(_on_skull(ctx, x, smile(x), 0.018), _on_skull(ctx, x, smile(x) - 0.036 * fat(x), 0.018)) for x in span], "cloth_white")
            _scrap_smudge(ctx, [(-0.15, -0.005, -0.03), (-0.115, -0.005, -0.055), (-0.085, -0.025, -0.045)])
            _scrap_smudge(ctx, [(0.07, -0.13, -0.14), (0.1, -0.105, -0.14), (0.125, -0.09, -0.11)])
            _scrap_smudge(ctx, [(0.1, -0.012, -0.022), (0.125, 0.0, -0.03), (0.15, 0.01, -0.01)])
        else:
            if grim:
                _scrap_ribbon(ctx, [(_at(ctx, x, -0.182, a), _at(ctx, x, -0.182, c)) for x, a, c in ((-0.052, -0.095, -0.106), (0, -0.092, -0.105), (0.052, -0.094, -0.105))], "eye_dark", thick=0.05)
            else:
                _scrap_ribbon(ctx, [(_at(ctx, x, -0.182, a), _at(ctx, x, -0.182, c)) for x, a, c in ((-0.084, -0.066, -0.074), (0, -0.08, -0.128), (0.09, -0.052, -0.062))], "eye_dark", thick=0.05)
                for tooth in (((-0.066, -0.074, -0.084), (-0.026, -0.082, -0.108)), ((-0.002, -0.084, -0.12), (0.076, -0.06, -0.076))):
                    _scrap_ribbon(ctx, [(_at(ctx, x, -0.188, a), _at(ctx, x, -0.188, c)) for x, a, c in tooth], "cloth_white", thick=0.02)

        # The cap: a baggy eight-panel crown on a strap, tipped back so the peak clears his eyes.
        n = 10 if hq else 7

        def crown(rx, ry, z, y):
            return [(rx * math.cos(2 * math.pi * (k + 0.5) / n), y + ry * math.sin(2 * math.pi * (k + 0.5) / n), z) for k in range(n)]
        rows = [(0.216, 0.218, -0.005, 0), (0.22, 0.224, 0.04, 0), (0.268, 0.268, 0.07, 0.01), (0.27, 0.27, 0.125, 0.025), (0.2, 0.2, 0.19, 0.035), (0.05, 0.05, 0.215, 0.02)]
        grime = {(2, 1), (3, 1), (2, 6), (3, 4), (1, 8), (2, 9), (3, 8)}
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.012, 0.09)) @ Matrix.Rotation(math.radians(-9), 4, "X") @ Matrix.Scale(s, 4)):
            mb.loft([crown(*row) for row in (rows if hq else [rows[0], rows[2], rows[3], (0.1, 0.1, 0.21, 0.03)])],
                    lambda i, k: ("leather_dark" if i == 0 else "rock_dark" if (i, k) in grime else ctx.hero.top) if hq else ctx.hero.top, smooth=False, caps=(True, False))
            mb.lathe([(0.055, 0.21), (0.045, 0.232)] if hq else [(0.11, 0.208)], 6 if hq else n, "rock_dark" if hq else ctx.hero.top, smooth=False, caps=(False, True))
            peak = []
            for k in range(7 if hq else 4):
                a = math.radians(203 + 134 * k / (6 if hq else 3))
                c, d = math.cos(a), math.sin(a)
                near, far = Vector((0.205 * c, 0.205 * d, 0.022)), Vector((0.235 * c, 0.2 * d - 0.175 * abs(d) ** 1.5, -0.012))
                lip = Vector((0, 0, 0.022))
                peak.append([far + lip, far, near, near + lip])
            mb.loft(peak, lambda _i, k: "rock_dark" if k == 1 else "rock")
            for sign in (1, -1):
                with mb.xf(Matrix.Translation((sign * 0.083, -0.25, 0.1)) @ Vector((sign * 0.22, -1, 0.3)).to_track_quat("Z", "Y").to_matrix().to_4x4()):
                    if hq:
                        mb.lathe([(0.064, -0.02), (0.078, 0.0), (0.078, 0.03), (0.06, 0.046)], 8, "brass", smooth=False, caps=(False, True))
                        mb.lathe([(0.052, 0.03), (0.052, 0.048)], 8, "glass", smooth=False)
                    else:
                        mb.lathe([(0.08, -0.02), (0.074, 0.04)], 6, "brass", smooth=False, caps=(False, True))
                        mb.lathe([(0.05, 0.03), (0.05, 0.043)], 5, "glass", smooth=False)
            if hq:
                mb.box((0, -0.285, 0.105), (0.05, 0.03, 0.025), "brass")
                mb.loft([crown(0.276, 0.276, 0.08, 0.013), crown(0.278, 0.278, 0.118, 0.022)], "leather", caps=(False, False))


def scrap_gunner(ctx):
    """The Scrap-Winds' shooter: a stocky, broad-hipped woman under a dented bucket of a helmet, a brass loupe
    over her aiming eye and a soot scarf at her throat. Her coat is long on the left and has no right sleeve, so
    the gun arm is bare under a padded recoil plate. Fat shells across her chest, and a powder drum slung
    crossways behind her shoulders with a glowing gauge: the drum's ends are what tell her apart in a crowd."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq
    skin = ctx.hero.skin
    sides = 12 if hq else 8

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def rings(rows):
        return [_body_ring(ctx, *row, sides) for row in rows]

    # ---- The powder drum, lying across her back.
    n = 10 if hq else 7
    with mb.bound_to("chest"):
        with mb.xf(Matrix.Translation(p(0, 0.41, 1.29)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Scale(s, 4)):
            mb.lathe([(0.13, -0.46), (0.18, -0.435), (0.18, 0.435), (0.13, 0.46)] if hq else [(0.175, -0.45), (0.175, 0.45)], n, "rust", smooth=False)
            for z in (-0.29, 0.29):
                mb.lathe([(0.196, z - 0.025), (0.196, z + 0.025)], n, "iron", smooth=False)
            if hq:
                for sign in (1, -1):
                    mb.tube((0, 0, sign * 0.45), (0, 0, sign * 0.49), 0.05, sides=6, color="iron_light")
        if hq:
            mb.box(p(0, 0.6, 1.29), (0.2 * s, 0.03 * s, 0.14 * s), "iron")
            mb.tube(p(0, 0.4, 1.45), p(0, 0.41, 1.53), 0.055 * s, sides=6, color="iron_light")
        # The gauge, on a stalk above her left shoulder.
        mb.tube(p(0.33, 0.37, 1.43), p(0.33, 0.33, 1.53), 0.034 * s, sides=5 if hq else 3, color="brass")
        with mb.xf(_scrap_facing(ctx, p(0.33, 0.3, 1.545), (0.15, -1, 0.15))):
            mb.lathe([(0.045, -0.04), (0.066, -0.015), (0.066, 0.02)] if hq else [(0.066, -0.03), (0.066, 0.02)], 8 if hq else 6, "brass", smooth=False)
            mb.lathe([(0.047, 0.008), (0.047, 0.023)], 8 if hq else 6, "ember", smooth=False)
            if hq:
                mb.tube((0.012, -0.02, 0.024), (-0.022, 0.03, 0.024), 0.006, sides=3, color="eye_dark")

    # ---- The coat: closed across the body, then a skirt split at the right and longest at the left.
    with mb.bound_to("chest"):
        rows = [(0.258, 0.185, 1.05), (0.318, 0.205, 1.2), (0.322, 0.192, 1.29), (0.17, 0.125, 1.39)]
        mb.loft(rings(rows if hq else [rows[0], rows[2], rows[3]]), "leather", smooth=hq)
    with mb.bound_to("spine"):
        mb.loft(rings([(0.24, 0.178, 0.92), (0.232, 0.17, 0.99), (0.264, 0.187, 1.1)] if hq else [(0.248, 0.182, 0.92), (0.268, 0.19, 1.09)]), "leather", smooth=hq, caps=(False, False))
        if hq:
            # The overlapped front edge, buckled down her right side.
            _scrap_ribbon(ctx, [(p(x, y, 1.12), p(x, y + 0.012, 0.95)) for x, y in ((-0.12, -0.2), (-0.085, -0.213))], "faction_a", thick=0.03)
    count = 12 if hq else 7
    skirt = []
    for rx, ry, z, slant in ((0.238, 0.178, 0.92, 0), (0.352, 0.252, 0.76, 0.04), (0.39, 0.29, 0.53, 0.15)) if hq else ((0.225, 0.17, 0.93, 0), (0.34, 0.25, 0.78, 0.03), (0.4, 0.295, 0.53, 0.15)):
        arc = [math.radians(276 + 316 * k / (count - 1)) for k in range(count)]
        ring = [p(rx * u * w * math.cos(a), ry * u * g * math.sin(a), z - slant * math.cos(a)) for u, run in ((1, arc), (0.92, arc[::-1])) for a in run]
        skirt.append(ring)
    with mb.bound_to("hips"):
        mb.loft(skirt, "leather", smooth=False)
        if hq:
            # A rust-red binding along the hem.
            low = skirt[2]
            mb.loft([[low[k] + (skirt[1][k] - low[k]) * t + Vector((low[k].x, low[k].y, 0)) * 0.02 for k in range(count)] for t in (-0.02, 0.17)], "faction_a", caps=(False, False), closed=False)
        mb.loft(rings([(0.265, 0.203, 0.895), (0.262, 0.2, 0.965)]), "leather_dark")
        mb.box(p(-0.04, -0.245, 0.93), (0.095 * s, 0.03 * s, 0.085 * s), "iron_light")
        if hq:
            mb.box(p(0.2, -0.17, 0.885), (0.11 * s, 0.07 * s, 0.11 * s), "leather_dark")

    # ---- Arms: a heavy cuffed sleeve on the left; on the right a torn armhole, bare skin and a wrapped forearm.
    _scrap_cloth(ctx, "upper_arm.L", [(0.1, -0.07), (0.113, 0.04), (0.1, 0.3)] if hq else [(0.112, -0.05), (0.1, 0.3)], "leather")
    _scrap_cloth(ctx, "lower_arm.L", [(0.098, -0.03), (0.09, 0.11)] if hq else [(0.118, -0.05), (0.11, 0.11)], "leather")
    _scrap_cloth(ctx, "lower_arm.L", [(0.108, 0.08), (0.124, 0.19)] if hq else [(0.125, 0.08), (0.138, 0.21)], "faction_a")
    _scrap_cloth(ctx, "lower_arm.R", [(0.08, 0.03), (0.088, 0.075), (0.074, 0.08), (0.084, 0.13), (0.07, 0.135), (0.076, 0.2)] if hq else [(0.104, -0.03), (0.092, 0.215)], "canvas_dark")

    # ---- The recoil plate on her right shoulder.
    def slab(half, tall, z, bend):
        points = ((1, -0.55), (1, 0.55), (0.6, 1), (-0.6, 1), (-1, 0.55), (-1, -0.55), (-0.6, -1), (0.6, -1)) if hq else ((1, -0.8), (0.8, 1), (-0.8, 1), (-1, -0.8))
        return [(half * x, tall * y, z - bend * (tall * y) ** 2) for x, y in points]
    with mb.bound_to("upper_arm.R"):
        with mb.xf(_scrap_facing(ctx, p(-0.3, -0.05, 1.37), (-0.5, -0.48, 0.72))):
            mb.loft([slab(0.15, 0.155, -0.05, 2.5), slab(0.165, 0.17, -0.01, 2.5), slab(0.15, 0.155, 0.03, 2.5)] if hq else [slab(0.165, 0.17, -0.04, 2.5), slab(0.16, 0.165, 0.03, 2.5)], "canvas_dark")
            mb.loft([slab(0.122, 0.125, 0.02, 2.5), slab(0.115, 0.118, 0.055, 2.5)], "iron_light")
            if hq:
                mb.box((0, 0, 0.056), (0.06, 0.17, 0.02), "rust")
                for x in (-0.085, 0.085):
                    for y in (-0.06, 0.06):
                        mb.sphere((x, y, 0.047), 0.015, 4, 2, "iron", smooth=False)

    # ---- The bandolier, from her left shoulder to her right hip.
    with mb.bound_to("chest"):
        run = [p(0.17, 0.13, 1.39), p(0.215, -0.09, 1.37), p(0.13, -0.235, 1.24), p(-0.05, -0.255, 1.1), p(-0.2, -0.19, 0.985)]
        mb.path(run if hq else run[1:], [0.036 * s] * (5 if hq else 4), 4 if hq else 3, "leather_dark")
        for k in range(6 if hq else 4):
            t = (k + 0.5) / (6 if hq else 4) * 2.7 + 0.25
            a, b = run[1 + int(t)], run[2 + int(t)]
            mid = a.lerp(b, t % 1) + Vector((0, -0.036, 0)) * s
            up = (b - a).cross(Vector((0, 1, 0))).normalized() * s
            up = up if up.z > 0 else -up
            if hq:
                mb.path([mid - up * 0.06, mid + up * 0.035, mid + up * 0.07], [0.03 * s, 0.03 * s, 0.013 * s], 5, lambda i, _k: "brass" if i == 0 else "rust")
            else:
                mb.tube(mid - up * 0.06, mid + up * 0.06, 0.038 * s, 0.03 * s, sides=4, color="brass")

    # ---- Below: scrap knee plates and heavy boots.
    for side, sign in (("L", 1), ("R", -1)):
        x = ctx.joints[f"shin.{side}"][0][0] / s
        with mb.bound_to(f"shin.{side}"):
            span = ((-0.105, -0.075, 0.05), (-0.055, -0.14, 0.085), (0.055, -0.14, 0.085), (0.105, -0.075, 0.05)) if hq else ((-0.112, -0.1, 0.06), (0, -0.165, 0.095), (0.112, -0.1, 0.06))
            _scrap_ribbon(ctx, [(p(x + dx, y, 0.455 + tall), p(x + dx, y - 0.008, 0.44 - tall)) for dx, y, tall in span], "iron_light" if side == "L" else "rust", thick=0.03)
            if hq:
                for dz in (0.045,):
                    mb.sphere(p(x, -0.148, 0.447 + dz), 0.015 * s, 4, 2, "iron", smooth=False)
        _scrap_boot(ctx, side, [(0.125, 0.185, 0.0, -0.055), (0.125, 0.178, 0.085, -0.055), (0.105, 0.105, 0.19, 0.0)] if hq else [(0.125, 0.185, 0.0, -0.055), (0.12, 0.17, 0.09, -0.055), (0.1, 0.1, 0.19, 0.0)],
                    "leather_dark")
    _boot_cuffs(ctx, "leather_dark", flare=1.16)

    # ---- The scarf, wound twice.
    with mb.bound_to("chest"):
        m = 10 if hq else 7
        wind = [(0.18, 1.295), (0.225, 1.335), (0.196, 1.37), (0.205, 1.4), (0.15, 1.42)] if hq else [(0.19, 1.3), (0.225, 1.35), (0.16, 1.425)]
        coils = [[p(r * (1 + 0.05 * math.sin(2 * a + i)) * math.cos(a), 0.01 + r * math.sin(a), z + 0.012 * math.sin(a + i)) for a in (2 * math.pi * (k + 0.5) / m for k in range(m))] for i, (r, z) in enumerate(wind)]
        mb.loft(coils, "faction_c", smooth=False)
        if hq:
            _scrap_ribbon(ctx, [(p(0.0, -0.205, 1.35), p(-0.03, -0.268, 1.14)), (p(0.09, -0.195, 1.35), p(0.07, -0.268, 1.1))], "faction_c", thick=0.03)

    # ---- The head: a blunt red bob under the bucket.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.045, -0.01), (0.22 * s, 0.206 * s, 0.19 * s), 8 if hq else 6, 5 if hq else 4, ctx.hero.hair, smooth=hq)
        locks = [(-20 if hq else -8, 0.195, 0.06, 0.235, -0.16), (12 if hq else 25, 0.19, 0.04, 0.28, -0.15), (50, 0.18, 0.02, 0.27, -0.14), (90, 0.18, 0.02, 0.27, -0.14), (130, 0.18, 0.02, 0.27, -0.14), (168 if hq else 155, 0.19, 0.04, 0.28, -0.15), (200 if hq else 188, 0.195, 0.06, 0.235, -0.16)]
        _scrap_locks(ctx, locks if hq else [locks[0], locks[1], locks[5], locks[6]], r0=0.064)
        if hq:
            mb.tube(_at(ctx, 0.03, -0.17, 0.15), _on_skull(ctx, 0.14, 0.07, 0.018), 0.04 * s, 0.006 * s, sides=4, color=ctx.hero.hair)
            mb.path([_on_skull(ctx, x, z, 0.012) for x, z in ((-0.055, -0.094), (0.0, -0.1), (0.07, -0.072))], [0.008 * s, 0.019 * s, 0.007 * s], 4, "hair_red")
            _scrap_smudge(ctx, [(0.08, -0.03, -0.045), (0.115, -0.01, -0.055), (0.15, -0.005, -0.02)])
        else:
            mb.box(_at(ctx, 0.005, -0.172, -0.08), (0.1 * s, 0.045 * s, 0.026 * s), "hair_red")

        # The bucket.
        m = 12 if hq else 8
        rows = [(0.235, -0.012), (0.288, -0.03), (0.292, -0.01), (0.248, 0.014), (0.22, 0.09), (0.19, 0.172)] if hq else [(0.29, -0.028), (0.29, -0.006), (0.248, 0.014), (0.19, 0.172)]
        dents = {(4, 9): 0.86, (4, 10): 0.84, (5, 10): 0.88, (5, 9): 0.94, (4, 4): 0.86, (5, 4): 0.9}
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.012, 0.135)) @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Rotation(math.radians(4), 4, "Y") @ Matrix.Scale(s, 4)):
            pail = [[(r * dents.get((i, k), 1) * math.cos(2 * math.pi * (k + 0.5) / m), r * dents.get((i, k), 1) * math.sin(2 * math.pi * (k + 0.5) / m), z) for k in range(m)] for i, (r, z) in enumerate(rows)]
            brim = 3 if hq else 2
            mb.loft(pail, lambda i, k: "rust" if i < brim or (i, k) in ((3, 6), (3, 7), (4, 6), (3, 1)) else "iron_light", smooth=False, caps=(True, False))
            mb.loft([pail[-1]], "iron_light", caps=(False, True))
            if hq:
                for k in range(5):
                    a = math.radians(210 + 30 * k)
                    mb.sphere((0.27 * math.cos(a), 0.27 * math.sin(a), 0.004), 0.015, 4, 2, "brass", smooth=False)
                # The bail handle, flopped back over the brim.
                hoop = [(0.262 * math.cos(a), 0.3 * math.sin(a), 0.05 - 0.02 * math.sin(a)) for a in (math.pi * k / 5 for k in range(6))]
                mb.path(hoop, [0.013] * 6, 4, "iron")

        # The loupe over her aiming eye, hinged from the brim.
        with mb.xf(_scrap_facing(ctx, _at(ctx, -0.082, -0.185, 0.03), (-0.12, -1, 0.0))):
            if hq:
                mb.lathe([(0.066, -0.03), (0.066, 0.012), (0.054, 0.018), (0.054, 0.05), (0.064, 0.052), (0.06, 0.068)], 8, "brass", smooth=False, caps=(False, True))
                mb.lathe([(0.046, 0.05), (0.046, 0.07)], 8, "glass", smooth=False)
                mb.tube((0, 0.05, 0.02), (0, 0.105, 0.015), 0.014, sides=4, color="iron")
            else:
                mb.lathe([(0.07, -0.02), (0.062, 0.06)], 6, "brass", smooth=False, caps=(False, True))
                mb.lathe([(0.043, 0.045), (0.043, 0.063)], 5, "glass", smooth=False)
        if hq:
            mb.path([_at(ctx, -0.135, -0.165, 0.03), _at(ctx, -0.205, -0.05, 0.035), _at(ctx, -0.225, 0.05, 0.035)], [0.018 * s] * 3, 4, "leather_dark")


def _syndicate_panel(ctx, stations, sign, outer, inner):
    """One skirt or tail of a tailored coat, hung on the current bone. stations are (rx, ry, z, from, to): an arc in
    degrees, 0 at his left hip, 90 at the middle of his back. sign -1 mirrors it. Teal piping runs down one edge,
    along the hem and back up the other."""
    n = 6 if ctx.hq else 4
    wall = 0.018 if ctx.hq else 0.05  # LQ's big facets would let the lining show through.
    rings = []
    for rx, ry, z, a0, a1 in stations:
        arc = [math.radians(a0 + (a1 - a0) * k / (n - 1)) for k in range(n)]
        out = [Vector((sign * rx * math.cos(a), ry * math.sin(a), z)) * ctx.s for a in arc]
        back = [Vector((sign * (rx - wall) * math.cos(a), (ry - wall) * math.sin(a), z)) * ctx.s for a in arc]
        rings.append(out + back[::-1])
    ctx.mb.loft(rings, lambda _i, j: inner if n <= j < 2 * n - 1 else outer, caps=(False, True))
    hem = rings[-1][1:n - 1] if stations[-1][4] - stations[-1][3] > 20 else []
    _syndicate_piping(ctx, [r[0] for r in rings] + hem + [r[n - 1] for r in rings[::-1]])


def _syndicate_piping(ctx, points, r=0.011, color="faction_b"):
    """A raised cord along a garment's edge. LQ makes it thicker, so it still shows."""
    ctx.mb.path(points, [(r if ctx.hq else r * 1.4) * ctx.s] * len(points), 3, color)


def _syndicate_mask(ctx, rows, color, ridge=1.0):
    """Cloth over the lower face. rows are (radius, head-relative z); ridge lifts the middle over the nose."""
    n = 7 if ctx.hq else 5
    rings = []
    for r, z in rows:
        arc = [math.radians(270 + 108 * (2 * k / (n - 1) - 1)) for k in range(n)]
        rings.append([_at(ctx, r * math.cos(a), r * math.sin(a) * (ridge if k == n // 2 else 1), z) for k, a in enumerate(arc)])
    with ctx.mb.bound_to("head"):
        ctx.mb.loft(rings, color, smooth=False)


def _syndicate_boot(ctx, side, color, heel=None):
    """A slim boot with a pointed toe over the base foot. heel names a colour for a small raised heel."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    x, n = ctx.joints[f"foot.{side}"][0][0] / s, 8 if hq else 4
    rows = ((0.094, 0.19, -0.002, -0.05), (0.093, 0.175, 0.055, -0.05), (0.086, 0.1, 0.125, -0.01), (0.078, 0.076, 0.2, 0.004))
    rings = []
    for rx, ry, z, y in rows if hq else (rows[0], rows[1], rows[3]):
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            grow = 1.0 if hq else 1.22
            ring.append(Vector((x + rx * grow * math.cos(a) * (1 + 0.3 * min(0, math.sin(a))), y + ry * (1.0 if hq else 1.15) * math.sin(a), z)) * s)
        rings.append(ring)
    with mb.bound_to(f"foot.{side}"):
        mb.loft(rings, color, smooth=False)
        if heel:
            mb.tube(Vector((x, 0.07, 0.02)) * s, Vector((x, 0.09, -0.045)) * s, 0.056 * s, 0.03 * s, sides=6 if hq else 4, color=heel)
            sole = [(-0.082, -0.06), (0.082, -0.06), (0.078, -0.13), (0.036, -0.232), (-0.036, -0.232), (-0.078, -0.13)] if hq else [(-0.088, -0.06), (0.088, -0.06), (0.06, -0.21), (-0.06, -0.21)]
            mb.loft([[Vector((x + dx, y, z)) * s for dx, y in sole] for z in (-0.045, 0.004)], color)


def syndicate_hand(ctx):
    """The Syndicate's hired blade: lean and upright under a deep pointed hood, a half-mask to the eyes. A fitted
    indigo tailcoat piped in teal, its two long tails sweeping back to points below the knee; a short purple cape
    over the left shoulder only, held by a coin; a purple sash, and a strap of smuggled vials across his chest."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    sides = 12 if hq else 8

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def rings(rows):
        return [_body_ring(ctx, *row, sides) for row in rows]

    # ---- The coat: a fitted body, a teal front edge, and the tails.
    chest = [(0.248, 0.178, 1.05), (0.312, 0.203, 1.22), (0.308, 0.188, 1.3), (0.15, 0.115, 1.385)]
    spine = [(0.226, 0.212, 0.9), (0.212, 0.163, 0.99), (0.252, 0.18, 1.08)]
    front = [spine[0], spine[1], *chest]

    def on(x, z, lift=0.004):
        return p(x, _surface_y(ctx, front, x * s, z * s) / s - lift, z)

    with mb.bound_to("chest"):
        mb.loft(rings(chest if hq else [(0.25, 0.19, 1.05), (0.322, 0.21, 1.29), (0.165, 0.13, 1.39)]), "faction_c", smooth=hq)
        _syndicate_piping(ctx, [on(-0.085, 1.345), on(-0.07, 1.22), on(-0.05, 1.05)], r=0.012)
    with mb.bound_to("spine"):
        mb.loft(rings(spine if hq else [spine[0], spine[2]]), "faction_c", smooth=hq, caps=(False, False))
        _syndicate_piping(ctx, [on(-0.052, 1.1, 0.012), on(-0.042, 0.99), on(-0.03, 0.93)], r=0.012)
    with mb.bound_to("hips"):
        tail = [(0.205, 0.185, 0.91, -38, 88), (0.28, 0.24, 0.74, -14, 84), (0.335, 0.33, 0.56, 12, 77), (0.365, 0.415, 0.42, 30, 69), (0.41, 0.49, 0.23, 49, 51)]
        for sign in (1, -1):
            _syndicate_panel(ctx, tail if hq else [tail[0], tail[2], tail[4]], sign, "faction_c", "faction_a")
        # The sash, over the base belt, and its knot.
        mb.loft(rings([(0.222, 0.212, 0.85), (0.236, 0.228, 0.885), (0.226, 0.216, 0.945)] if hq else [(0.232, 0.224, 0.85), (0.232, 0.224, 0.945)]), "faction_a")
        if hq:
            mb.sphere(p(0.1, -0.195, 0.895), (0.045 * s, 0.032 * s, 0.045 * s), 6, 3, "faction_a", smooth=False)
    with mb.bound_to("thigh.L"):
        _scrap_ribbon(ctx, [(p(0.055, -0.175, 0.89), p(0.05, -0.15, 0.6)), (p(0.1, -0.198, 0.89), p(0.105, -0.168, 0.53)), (p(0.14, -0.17, 0.89), p(0.155, -0.14, 0.6))] if hq else
                      [(p(0.055, -0.185, 0.89), p(0.055, -0.155, 0.56)), (p(0.14, -0.175, 0.89), p(0.155, -0.15, 0.56))], "faction_a", thick=0.02)
        if hq:
            _scrap_ribbon(ctx, [(p(0.048, -0.157, 0.632), p(0.048, -0.154, 0.605)), (p(0.105, -0.176, 0.565), p(0.105, -0.173, 0.538)), (p(0.157, -0.147, 0.632), p(0.157, -0.144, 0.605))], "faction_b", thick=0.02)

    # ---- Turned purple cuffs on the sleeves, and cuffed boots.
    for side in ("L", "R"):
        _scrap_cloth(ctx, f"lower_arm.{side}", [(0.062, 0.1), (0.084, 0.12), (0.09, 0.2)] if hq else [(0.085, 0.1), (0.095, 0.2)], "faction_a")
        if hq:
            _scrap_cloth(ctx, f"lower_arm.{side}", [(0.094, 0.19), (0.095, 0.207)], "faction_b")
        _syndicate_boot(ctx, side, ctx.hero.boots)
        if hq:
            knee, ankle = (Vector(v) for v in ctx.joints[f"shin.{side}"])
            with mb.bound_to(f"shin.{side}"):
                mb.tube(knee.lerp(ankle, 0.19), knee.lerp(ankle, 0.23), 0.094 * s, sides=8, color="silver")
    _boot_cuffs(ctx, "faction_a", flare=1.26)

    # ---- The vial strap, from his right shoulder to his left hip.
    with mb.bound_to("chest"):
        run = [p(-0.15, 0.06, 1.375), p(-0.165, -0.09, 1.355), on(-0.115, 1.25, 0.014), on(0.03, 1.12, 0.016), on(0.155, 1.0, 0.014)]
        mb.path(run if hq else run[1:], [0.026 * s] * (5 if hq else 4), 4 if hq else 3, "leather")
        for k in range(5 if hq else 3):
            t = 0.12 + (k + 0.5) / (5 if hq else 3) * 1.5
            at = run[2 + int(t)].lerp(run[3 + int(t)], t % 1) + p(0, -0.026, 0)
            glow = "plasma" if k == (2 if hq else 1) else "faction_b"
            mb.tube(at + p(-0.012, 0, -0.045), at + p(0.006, 0, 0.022), 0.018 * s, sides=4 if hq else 3, color=glow)
            mb.tube(at + p(0.006, 0, 0.022), at + p(0.012, 0, 0.044), 0.02 * s, sides=4 if hq else 3, color="silver")

    # ---- The half cape: its front and back edges stay on the chest, the rest rides the arm.
    n = 9 if hq else 5
    cape = [(0.075, 0.06, 0.11, 1.405, 0), (0.14, 0.15, 0.155, 1.365, 0), (0.15, 0.2, 0.205, 1.26, 0.02), (0.155, 0.26, 0.24, 1.09, 0.1)]
    start = len(mb.verts)
    rows, riders = [], []
    for i, (cx, rx, ry, z, dip) in enumerate(cape if hq else [cape[0], cape[1], cape[3]]):
        arc = [math.radians(-104 + 212 * k / (n - 1)) for k in range(n)]
        out = [p(cx + rx * math.cos(a), ry * math.sin(a), z - dip * max(0.0, math.cos(a))) for a in arc]
        lining = [p(cx + (rx - 0.016) * math.cos(a), (ry - 0.016) * math.sin(a), z - 0.006 - dip * max(0.0, math.cos(a))) for a in arc]
        rows.append(out + lining[::-1])
        riders += [i >= 2 or (not hq and i == 2) for a in arc]  # Reversed copies match: the arc's middle rides the arm.
        riders += riders[-n:]
    with mb.bound_to("chest"):
        mb.loft(rows, lambda _i, j: "faction_c" if n <= j < 2 * n - 1 else "faction_a")
        for v, ride in enumerate(riders):
            k = v % (2 * n)
            k = k if k < n else 2 * n - 1 - k
            if ride and 0.25 < k / (n - 1) < 0.75:
                mb.vert_bones[start + v] = "upper_arm.L"
        start = len(mb.verts)
        hem = [v + Vector((0, 0, 0.004)) * s for v in rows[-1][:n]]
        _syndicate_piping(ctx, hem, r=0.012)
        for v in range(len(mb.verts) - start):
            if 0.25 < (v // 3) / (n - 1) < 0.75:
                mb.vert_bones[start + v] = "upper_arm.L"
        # The coin that holds it.
        with mb.xf(_scrap_facing(ctx, rows[1][0] + p(-0.012, -0.012, -0.01), (0.05, -1, 0.35))):
            mb.lathe([(0.046, -0.015), (0.046, 0.012), (0.034, 0.018)] if hq else [(0.048, -0.015), (0.044, 0.016)], 10 if hq else 6, "brass", smooth=False)
            if hq:
                mb.box((0, 0, 0.02), (0.014, 0.036, 0.008), "gold_dark")

        # ---- The high collar, standing open round the base of the hood.
        m = 10 if hq else 7
        collar = []
        for r, z in ((0.15, 1.325), (0.232, 1.365), (0.282, 1.45)) if hq else ((0.17, 1.325), (0.292, 1.45)):
            arc = [math.radians(-90 + 38 + 284 * k / (m - 1)) for k in range(m)]
            rise = 0.055 if z > 1.4 else 0.0  # Tallest at the back.
            collar.append([p(q * math.cos(a), 0.01 + q * math.sin(a), z + rise * math.sin(a)) for q, run in ((r, arc), (r - 0.018, arc[::-1])) for a in run])
        mb.loft(collar, "faction_c")
        _syndicate_piping(ctx, [c[0] for c in collar] + collar[-1][1:m - 1] + [c[m - 1] for c in collar[::-1]])

    # ---- The hood: a gothic-arched opening under a tall point that leans back.
    m = 10 if hq else 7
    levels = [(0.165, 0.17, 0.02, -0.235, 44), (0.212, 0.235, 0.01, -0.12, 44), (0.243, 0.272, 0.0, 0.02, 43), (0.236, 0.285, 0.0, 0.125, 32), (0.192, 0.262, 0.01, 0.215, 8), (0.133, 0.175, 0.055, 0.3, 0.4), (0.074, 0.09, 0.125, 0.375, 0.4), (0.014, 0.016, 0.215, 0.44, 0.4)]
    levels = levels if hq else [levels[i] for i in (0, 2, 3, 4, 5, 7)]
    shell = []
    for rx, ry, y, z, gap in levels:
        arc = [math.radians(270 + gap + (360 - 2 * gap) * k / (m - 1)) for k in range(m)]
        wall = min(0.022, rx * 0.5)
        shell.append([_at(ctx, rx * math.cos(a), y + ry * math.sin(a), z) for a in arc] + [_at(ctx, (rx - wall) * math.cos(a), y + (ry - wall) * math.sin(a), z) for a in arc[::-1]])
    with mb.bound_to("head"):
        mb.loft(shell, lambda i, j: "abyss" if m <= j < 2 * m - 1 else "faction_c", smooth=False)
        top = 5 if hq else 4
        _syndicate_piping(ctx, [r[0] for r in shell[:top]] + [r[m - 1] for r in shell[:top][::-1]], r=0.013)
        # The shadow under it, down to his brows.
        mb.sphere(_at(ctx, 0, 0.006, 0.09), (0.207 * s, 0.203 * s, 0.14 * s), 8 if hq else 6, 4 if hq else 3, "abyss", smooth=False)
    _syndicate_mask(ctx, [(0.085, -0.23), (0.155, -0.17), (0.205, -0.09), (0.214, -0.005), (0.19, 0.004)] if hq else [(0.1, -0.23), (0.21, -0.12), (0.222, -0.002)], "storm_dark", ridge=1.17)


def syndicate_gunner(ctx):
    """The Syndicate's shooter: a tall, slim woman under a wide flat hat, tilted low on her left with one long
    swept feather. A glowing teal sight over her aiming eye, a dark scarf to the nose and a long braid down her
    left side. An open indigo duster lined in purple, nipped at the waist, over a purple waistcoat; long purple
    gloves, a holster on her left thigh, a tube of stolen charts across her back and heeled boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    def p(x, y, z):
        return Vector((x, y, z)) * s

    # ---- The waistcoat and its teal buttons.
    vest = [(0.236, 0.162, 1.05), (0.278, 0.21, 1.185), (0.285, 0.18, 1.29), (0.15, 0.112, 1.375)]
    with mb.bound_to("chest"):
        if hq:
            mb.loft([_body_ring(ctx, *row, 10) for row in vest], "faction_a", smooth=True)
        for z in (1.24, 1.16, 1.08) if hq else (1.21, 1.08):
            if hq:
                mb.sphere(p(0, _surface_y(ctx, vest, 0, z * s) / s - 0.004, z), 0.018 * s, 4, 3, "faction_b", smooth=False)
            else:
                mb.box(p(0, -0.192, z), (0.034 * s, 0.03 * s, 0.034 * s), "faction_b")
    if hq:
        with mb.bound_to("spine"):
            mb.sphere(p(0, -0.14, 1.0), 0.018 * s, 4, 3, "faction_b", smooth=False)
    with mb.bound_to("hips"):
        # Its two points, below a silver-buckled belt.
        for sign in (1, -1):
            mb.plate([p(sign * 0.004, -0.172, 0.89), p(sign * 0.15, -0.135, 0.89), p(sign * 0.135, -0.14, 0.85), p(sign * 0.055, -0.168, 0.775)], 0.02 * s, "faction_a")
        mb.box(p(0, -0.185, 0.905), (0.075 * s, 0.025 * s, 0.06 * s), "silver")

    # ---- The duster, open from the collar to the hem.
    chest = [(0.262, 0.205, 1.04), (0.312, 0.236, 1.19), (0.318, 0.212, 1.29), (0.17, 0.137, 1.388)]
    spine = [(0.238, 0.228, 0.92), (0.222, 0.17, 0.995), (0.268, 0.212, 1.075)]
    for bone, rows in (("chest", chest if hq else [chest[0], chest[2], chest[3]]), ("spine", spine if hq else [spine[0], spine[2]])):
        with mb.bound_to(bone):
            if hq:
                shell, edges = _open_shell(ctx, rows, 33), (0, 10)
                mb.loft(shell, lambda _i, j: "faction_a" if 10 < j < 21 else "faction_c", smooth=False, caps=(False, bone == "chest"))
            else:  # One solid body, its front facet the waistcoat.
                shell, edges = [_body_ring(ctx, *row, 8) for row in rows], (5, 6)
                mb.loft(shell, lambda _i, j: "faction_a" if j == 5 else "faction_c", caps=(False, bone == "chest"))
            for k in edges:
                _syndicate_piping(ctx, [Vector(r[k]) for r in shell])
    with mb.bound_to("hips"):
        skirt = [(0.206, 0.2, 0.945, -57, 89), (0.285, 0.262, 0.74, -50, 87), (0.335, 0.36, 0.53, -38, 84), (0.37, 0.47, 0.34, -24, 80)]
        for sign in (1, -1):
            _syndicate_panel(ctx, skirt if hq else [skirt[0], skirt[1], skirt[3]], sign, "faction_c", "faction_a")

    # ---- Long gloves with flared, teal-edged tops, and heeled boots.
    for side in ("L", "R"):
        _scrap_cloth(ctx, f"lower_arm.{side}", [(0.088, -0.025), (0.07, 0.07), (0.058, 0.13)] if hq else [(0.095, -0.03), (0.066, 0.12)], "faction_a")
        if hq:
            _scrap_cloth(ctx, f"lower_arm.{side}", [(0.093, -0.032), (0.09, -0.012)], "faction_b")
        _syndicate_boot(ctx, side, ctx.hero.boots, heel="faction_a")
    _boot_cuffs(ctx, "faction_a", flare=1.14)

    # ---- The thigh holster.
    with mb.bound_to("thigh.L"):
        hip, knee = (Vector(v) for v in ctx.joints["thigh.L"])
        for t in (0.42,):
            mb.tube(hip.lerp(knee, t - 0.035), hip.lerp(knee, t + 0.035), (0.101 - 0.018 * t) * s, sides=8 if hq else 4, color="leather")
        mb.box(p(0.14, -0.105, 0.63), (0.075 * s, 0.065 * s, 0.17 * s), "leather", top_scale=1.2)
        mb.tube(p(0.14, -0.105, 0.7), p(0.145, -0.135, 0.785), 0.026 * s, 0.03 * s, sides=5 if hq else 4, color="silver")
        if hq:
            mb.box(p(0.14, -0.142, 0.655), (0.03 * s, 0.014 * s, 0.03 * s), "silver")

    # ---- The chart tube, slung from her right shoulder to her left hip.
    low, high = p(0.2, 0.27, 0.93), p(-0.23, 0.25, 1.43)
    n = 6 if hq else 4
    with mb.bound_to("chest"):
        mb.tube(low, high, 0.062 * s, sides=n, color="storm")
        for a, b in ((-0.03, 0.05), (0.45, 0.51), (0.94, 1.01)) if hq else ((-0.03, 0.07), (0.92, 1.01)):
            mb.tube(low.lerp(high, a), low.lerp(high, b), 0.071 * s, sides=n, color="silver")
        mb.tube(high, low.lerp(high, 1.2), 0.043 * s, sides=n, color="parchment")
        # ---- The collar and the wound scarf.
        m = 10 if hq else 6
        collar = []
        for r, z in ((0.17, 1.335), (0.262, 1.445)):
            arc = [math.radians(-90 + 52 + 256 * k / (m - 1)) for k in range(m)]
            collar.append([p(r * math.cos(a), 0.03 + r * math.sin(a), z) for a in arc] + [p((r - 0.016) * math.cos(a), 0.03 + (r - 0.016) * math.sin(a), z) for a in arc[::-1]])
        mb.loft(collar, lambda _i, j: "faction_a" if m <= j < 2 * m - 1 else "faction_c")
        if hq:
            _syndicate_piping(ctx, [c[0] for c in collar] + collar[-1][1:m - 1] + [c[m - 1] for c in collar[::-1]])
        m = 8 if hq else 6
        coils = []
        for i, (r, z) in enumerate(((0.12, 1.3), (0.17, 1.33), (0.155, 1.365), (0.172, 1.395), (0.13, 1.43)) if hq else ((0.15, 1.3), (0.175, 1.36), (0.13, 1.43))):
            coils.append([p(r * math.cos(a), -0.01 + r * math.sin(a), z + 0.012 * math.sin(a + i)) for a in (2 * math.pi * (k + 0.5) / m for k in range(m))])
        mb.loft(coils, "storm", smooth=False)
    _syndicate_mask(ctx, [(0.12, -0.235), (0.175, -0.17), (0.21, -0.11), (0.215, -0.035), (0.19, -0.022)] if hq else [(0.12, -0.235), (0.215, -0.12), (0.222, -0.035)], "storm", ridge=1.1)

    # ---- The hair, and the braid over her left shoulder.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.052, 0.0), (0.224 * s, 0.193 * s, 0.215 * s), 8 if hq else 6, 5 if hq else 4, ctx.hero.hair, smooth=hq)
        if hq:
            # A lock at each temple. The right one hangs at the hairline, behind the sight and over its strap.
            for lock in ([(0.1, -0.165, 0.13), (0.178, -0.12, 0.05), (0.192, -0.095, -0.08)], [(-0.19, -0.075, 0.13), (-0.222, -0.06, 0.04), (-0.215, -0.05, -0.09)]):
                mb.path([_at(ctx, *point) for point in lock], [0.03 * s, 0.03 * s, 0.006 * s], 4, ctx.hero.hair)
    with mb.bound_to("chest"):
        line = [p(0.13, 0.13, 1.5), p(0.205, 0.045, 1.45), p(0.2, -0.1, 1.405), p(0.145, -0.205, 1.31), p(0.105, -0.245, 1.18), p(0.1, -0.225, 1.05), p(0.11, -0.225, 0.94)]
        if hq:
            points, radii = [], []
            for a, b in zip(line, line[1:]):
                points += [a.lerp(b, 0.12), a.lerp(b, 0.55)]
                radii += [0.033 * s, 0.052 * s]
            mb.path(points, radii, 4, ctx.hero.hair)
        else:
            mb.path(line[1:], [0.045 * s, 0.052 * s, 0.036 * s, 0.05 * s, 0.036 * s, 0.03 * s], 3, ctx.hero.hair)
        mb.tube(line[-1] + p(0, 0, 0.055), line[-1] + p(0, 0, 0.015), 0.036 * s, sides=6 if hq else 4, color="faction_b")
        mb.tube(line[-1] + p(0, 0, 0.02), line[-1] + p(0.005, 0, -0.085), 0.032 * s, 0.004 * s, sides=5 if hq else 3, color=ctx.hero.hair)

    # ---- The sight over her right eye.
    with mb.bound_to("head"):
        n = 8 if hq else 6
        with mb.xf(_scrap_facing(ctx, _at(ctx, -0.08, -0.18, 0.032), (-0.1, -1, 0))):
            mb.lathe([(0.055, -0.03), (0.055, 0.02), (0.042, 0.05)] if hq else [(0.06, -0.03), (0.05, 0.05)], n, "silver", smooth=False)
            mb.lathe([(0.034 if hq else 0.04, z) for z in (0.035, 0.053)], n, "liftstone", smooth=False)
        if hq:
            mb.path([_at(ctx, -0.13, -0.17, 0.04), _at(ctx, -0.215, -0.05, 0.045), _at(ctx, -0.236, 0.05, 0.05)], [0.014 * s] * 3, 4, "leather_dark")

        # ---- The hat, low over her left eye, and the feather.
        m = 14 if hq else 8
        with mb.xf(Matrix.Translation(_at(ctx, 0.0, 0.01, 0.135)) @ Matrix.Rotation(math.radians(11), 4, "Y") @ Matrix.Rotation(math.radians(-3), 4, "X") @ Matrix.Scale(s, 4)):
            def oval(r, z, long=1.0, bend=0.0):
                return [(r * math.cos(a), r * long * math.sin(a), z + bend * math.cos(a) ** 2) for a in (2 * math.pi * (k + 0.5) / m for k in range(m))]
            mb.loft([oval(0.19, -0.02), oval(0.45, -0.018, 0.86, 0.02), oval(0.46, 0.012, 0.86, 0.02), oval(0.2, 0.012)], lambda i, _k: ("faction_a", "faction_b", "faction_c")[min(i, 2)])
            mb.loft([oval(0.222, 0.008), oval(0.218, 0.062)], "faction_a", caps=(False, False))
            mb.loft([oval(0.218, 0.06), oval(0.195, 0.16)], "faction_c")
            quill = [((0.2, -0.09, 0.03), 0.014), ((0.225, -0.085, 0.15), 0.036), ((0.275, -0.05, 0.27), 0.056), ((0.345, 0.02, 0.355), 0.064), ((0.425, 0.11, 0.385), 0.058), ((0.5, 0.2, 0.355), 0.038), ((0.55, 0.28, 0.28), 0.003)]
            quill = quill if hq else [quill[k] for k in (0, 2, 4, 6)]
            blade = []
            for i, (at, wide) in enumerate(quill):
                along = Vector(quill[min(i + 1, len(quill) - 1)][0]) - Vector(quill[max(i - 1, 0)][0])
                across = along.cross(Vector((0, 1, 0))).normalized() * wide
                blade.append([Vector(at) + across, Vector(at) + Vector((0, -0.012, 0)), Vector(at) - across, Vector(at) + Vector((0, 0.012, 0))])
            tip = 4 if hq else 2
            mb.loft(blade, lambda i, _k: "faction_b" if i >= tip else "enamel")
            if hq:
                mb.sphere((0.2, -0.1, 0.036), 0.034, 6, 3, "silver", smooth=False)


# ---- Roxanne and Cassian (pirate): private helpers -----------------------------------------------------
# Angles here are degrees round the body from the front: 0 faces forward, 90 is the character's left.
def _cr_skull(ctx, az, z, lift=0.0):
    """A point on the skull at angle az and head-relative height z, lifted off along its normal."""
    a, r = math.radians(az), 0.2 * math.sqrt(max(0.0, 1 - (z / 0.22) ** 2))
    p = Vector((math.sin(a) * r, -math.cos(a) * r, z))
    n = Vector((p.x / 0.04, p.y / 0.04, p.z / 0.0484)).normalized()
    return _at(ctx, *(p + n * lift))


def _cr_sheet(ctx, columns, color, depth=0.02, smooth=False):
    """A thin closed panel over the head. columns are equal-length lists of outer points; the inner face is pulled
    towards the middle of the head by depth."""
    s, hub = ctx.s, ctx.centre
    ctx.mb.loft([list(col) + [p + (hub - p).normalized() * depth * s for p in reversed(col)] for col in columns], color, smooth=smooth)


def _cr_band(ctx, points, widths, thick, color, hub=None, flat=False):
    """A ribbon through scaled points, facing away from hub (the head by default, "axis" for the body's centre
    line). hub may be a function of the point. widths are unscaled half-widths. flat gives a strap with square edges, otherwise a ridged lock of hair."""
    s, rings, widest = ctx.s, [], max(widths)
    for i, p in enumerate(points):
        t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        origin = Vector((0, 0, p.z)) if hub == "axis" else hub(p) if callable(hub) else hub or ctx.centre
        n = p - origin
        n = (n - t * n.dot(t)).normalized()
        side = t.cross(n) * widths[i] * s
        if flat:
            n = n * thick * s
            rings.append([p + side + n, p - side + n, p - side - n, p + side - n])
        else:
            n = n * thick * s * max(0.2, widths[i] / widest)
            rings.append([p + side, p + n, p - side, p - n * 0.6])
    ctx.mb.loft(rings, color)


def _cr_curve(points, n):
    """n samples along a smooth curve through the control points, of any dimension."""
    pts = [Vector(p) for p in points]
    out = []
    for k in range(n):
        u = (len(pts) - 1) * k / (n - 1)
        i = min(int(u), len(pts) - 2)
        t = u - i
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def _cr_strand(ctx, control, n, thick, color, hub=None):
    """A lock of hair through head-relative (x, y, z, half-width) control points."""
    run = _cr_curve(control, n)
    _cr_band(ctx, [_at(ctx, p[0], p[1], p[2]) for p in run], [max(0.003, p[3]) for p in run], thick, color, hub)


def _cr_wrap(ctx, rows, n, wall, outer, inner=None, sign=1, x=0.0, fit=True, hem=None, smooth=False):
    """A closed panel wrapped round the body or a limb. rows are (rx, ry, z, from, to), unscaled, with angles from the
    front. fit applies the hero's width and girth. sign -1 mirrors it. hem lifts each point of the last row."""
    s, w, g = ctx.s, ctx.w if fit else 1.0, ctx.g if fit else 1.0
    pad = 0.0 if ctx.hq else 0.012  # Clear of LQ's coarse body.
    rings = []
    for i, (rx, ry, z, a0, a1) in enumerate(rows):
        def arc(cut):
            out = []
            for k in range(n):
                a = math.radians(a0 + (a1 - a0) * k / (n - 1))
                up = hem[k % len(hem)] if hem and i == len(rows) - 1 else 0.0
                out.append(Vector((sign * (x + (rx * w + pad - cut) * math.sin(a)), -(ry * g + pad - cut) * math.cos(a), z + up)) * s)
            return out
        rings.append(arc(0.0) + arc(wall)[::-1])

    def paint(i, j):
        if inner and n <= j < 2 * n - 1:
            return inner
        return outer(i, j) if callable(outer) else outer
    ctx.mb.loft(rings, paint, smooth=smooth)
    return [ring[:n] for ring in rings]


def _cr_body(ctx, rows, az, z, lift=0.0, ridge=0.0):
    """A scaled point on a body shell given as (rx, ry, z) rows. ridge pushes the centre line forward."""
    i = 0
    while i < len(rows) - 2 and z > rows[i + 1][2]:
        i += 1
    (x0, y0, z0), (x1, y1, z1) = rows[i], rows[i + 1]
    t = max(0.0, min(1.0, (z - z0) / (z1 - z0)))
    a = math.radians(az)
    turn = abs((az + 180) % 360 - 180)
    lift += (0.0 if ctx.hq else 0.012)
    rx, ry = (x0 + (x1 - x0) * t) * ctx.w + lift, (y0 + (y1 - y0) * t) * ctx.g + lift
    return Vector((rx * math.sin(a), -ry * math.cos(a) - ridge * max(0.0, 1 - turn / 14), z)) * ctx.s


def _cr_buckle(ctx, at, roll, wide, tall, metal, strap="leather_dark"):
    """A square buckle on a strap: a thick frame, the strap showing through, and the prong. roll tilts it."""
    out = Vector((at.x, at.y, 0))
    with ctx.mb.xf(_scrap_facing(ctx, at, out) @ Matrix.Rotation(math.radians(roll), 4, "Z")):
        ctx.mb.box((0, 0, 0), (wide, tall, 0.022), metal)
        ctx.mb.box((0, 0, 0.004), (wide * 0.62, tall * 0.62, 0.022), strap)
        if ctx.hq:
            ctx.mb.box((wide * 0.08, 0, 0.012), (wide * 0.8, tall * 0.13, 0.016), metal)


def _cr_ear(ctx, sign, inner=None):
    mb, s = ctx.mb, ctx.s
    if ctx.hq:
        mb.sphere(_at(ctx, sign * 0.205, 0.008, -0.004), (0.02 * s, 0.036 * s, 0.054 * s), 6, 4, ctx.hero.skin)
        mb.sphere(_at(ctx, sign * 0.219, 0.002, 0.004), (0.01 * s, 0.019 * s, 0.032 * s), 5, 2, inner or ("skin_mid" if ctx.hero.skin == "skin_light" else "skin_dark"))
    else:
        mb.box(tuple(_at(ctx, sign * 0.2, 0.008, -0.004)), (0.045 * s, 0.06 * s, 0.1 * s), ctx.hero.skin)


def _cr_lq_face(ctx, brow, tilt):
    """LQ's brows and pupils: the base LQ face has only the coloured eyes."""
    mb, s = ctx.mb, ctx.s
    for sign in (1, -1):
        mb.box(tuple(_at(ctx, sign * 0.07, -0.183, 0.03)), (0.024 * s, 0.022 * s, 0.05 * s), "eye_dark")
        mb.tube(_at(ctx, sign * 0.028, -0.176, 0.082 - tilt), _at(ctx, sign * 0.128, -0.15, 0.084 + tilt), 0.017 * s, sides=3, color=brow)


# ---- Roxanne ---------------------------------------------------------------------------------------------
_ROX_PLATE = ((0.238, 0.218, 0.93), (0.228, 0.196, 1.0), (0.262, 0.204, 1.09), (0.286, 0.226, 1.2), (0.282, 0.212, 1.28), (0.195, 0.15, 1.355))


def _roxanne_head(ctx):
    """Roxanne's head, from her portrait: a layered black bob swept over from a deep parting on her left and hanging
    to the jaw on her right, streaked teal and violet; the left side shaved to stubble round a bare ear, with thin
    coloured braids running back over it and hanging behind the ear; and a warm, slightly open smile."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    black, teal, violet, deep = "hair_black", "faction_b", "plasma", "faction_a"
    with mb.bound_to("head"):
        # The swept hair's underside: arcs over the top from the parting to the right side of the head.
        rows = ((-0.152, 66, 138), (-0.1, 54, 192), (-0.02, 50, 208), (0.07, 50, 212), (0.15, 54, 214), (0.196, 60, 212))
        rows, m = (rows, 7) if hq else ((rows[0], rows[1], rows[3], rows[5]), 5)
        rings = []
        for y, a0, a1 in rows:
            k = math.sqrt(1 - (y / 0.212) ** 2)
            outer, inner = [], []
            for j in range(m):
                a = math.radians(a0 + (a1 - a0) * j / (m - 1))
                up = 0.014 + 0.018 * math.sin(math.pi * j / (m - 1)) + (0.0 if hq else 0.008)
                outer.append(_at(ctx, (0.2 * k + up) * math.cos(a), y, (0.22 * k + up) * math.sin(a)))
                inner.append(_at(ctx, 0.17 * k * math.cos(a), y, 0.19 * k * math.sin(a)))
            rings.append(outer + inner[::-1])
        mb.loft(rings, black)
        # Layered locks from the parting over the top and down, front to back.
        curtain = [(0.075, -0.115, 0.165, 0.02), (-0.02, -0.15, 0.2, 0.045), (-0.12, -0.147, 0.165, 0.05), (-0.195, -0.108, 0.06, 0.046), (-0.222, -0.098, -0.08, 0.044), (-0.205, -0.118, -0.19, 0.032), (-0.172, -0.135, -0.26, 0.003)]
        streak = [(0.07, -0.085, 0.2, 0.012), (-0.03, -0.118, 0.232, 0.024), (-0.13, -0.115, 0.198, 0.03), (-0.214, -0.078, 0.07, 0.03), (-0.246, -0.066, -0.08, 0.028), (-0.23, -0.085, -0.2, 0.022), (-0.2, -0.1, -0.275, 0.003)]
        locks = [
            (curtain, black),
            (streak, teal),
            ([(0.07, -0.05, 0.21, 0.012), (-0.04, -0.07, 0.244, 0.024), (-0.15, -0.066, 0.198, 0.028), (-0.23, -0.035, 0.06, 0.028), (-0.253, -0.03, -0.09, 0.03), (-0.238, -0.045, -0.2, 0.022), (-0.215, -0.06, -0.285, 0.003)], violet),
            ([(0.075, -0.01, 0.21, 0.03), (-0.05, -0.01, 0.245, 0.05), (-0.17, 0.0, 0.17, 0.055), (-0.228, 0.015, 0.03, 0.055), (-0.242, 0.02, -0.1, 0.05), (-0.228, 0.0, -0.2, 0.035), (-0.21, -0.01, -0.26, 0.003)], black),
            ([(0.07, 0.06, 0.2, 0.03), (-0.05, 0.075, 0.228, 0.05), (-0.15, 0.09, 0.16, 0.055), (-0.2, 0.105, 0.03, 0.055), (-0.216, 0.1, -0.1, 0.05), (-0.2, 0.1, -0.19, 0.03), (-0.185, 0.1, -0.24, 0.003)], black),
            ([(0.05, 0.12, 0.175, 0.02), (-0.05, 0.14, 0.186, 0.035), (-0.125, 0.17, 0.1, 0.045), (-0.158, 0.183, -0.02, 0.045), (-0.16, 0.176, -0.13, 0.035), (-0.145, 0.165, -0.22, 0.003)], deep),
            ([(0.04, 0.15, 0.155, 0.03), (-0.03, 0.183, 0.135, 0.05), (-0.075, 0.206, 0.04, 0.055), (-0.085, 0.21, -0.08, 0.05), (-0.08, 0.195, -0.17, 0.035), (-0.07, 0.19, -0.23, 0.003)], black),
            ([(0.07, 0.14, 0.15, 0.02), (0.04, 0.19, 0.105, 0.036), (0.01, 0.214, 0.0, 0.042), (0.0, 0.208, -0.1, 0.036), (0.008, 0.195, -0.2, 0.003)], teal),
            ([(0.085, -0.108, 0.168, 0.015), (0.025, -0.163, 0.2, 0.034), (-0.065, -0.178, 0.188, 0.034), (-0.145, -0.155, 0.112, 0.024), (-0.182, -0.138, 0.03, 0.003)], black),
        ]
        for run, color in locks if hq else (locks[0], locks[1], locks[2], locks[4], locks[6]):
            if not hq:
                run = [(x * 1.02, y * 1.02, z, w * 1.35 if w > 0.004 else w) for x, y, z, w in run]
            _cr_strand(ctx, run, 7 if hq else 5, 0.02, color)
        # The shaved side: stubble from the temple round to the nape, fading at its lower edge, clear of the ear.
        shave = ((40, 0.15, 0.125), (52, 0.155, 0.085), (66, 0.16, 0.035), (77, 0.16, -0.02), (88, 0.17, 0.035), (104, 0.192, 0.03), (117, 0.2, -0.04), (136, 0.2, -0.09), (156, 0.2, -0.11), (182, 0.19, -0.11))
        shave = shave if hq else (shave[0], shave[2], shave[4], shave[7], shave[9])
        lift = 0.013 if hq else 0.022
        _cr_sheet(ctx, [[_cr_skull(ctx, az, top + (low - top) * t, lift) for t in (0.0, 0.25, 0.62, 1.0)] for az, top, low in shave], lambda _i, j: "hair_brown" if j == 2 else "leather_dark", depth=0.03)
        # Braids: back along the temple, over the ear, and down behind it.
        if hq:
            braids = (
                ([(0.1, -0.128, 0.155), (0.15, -0.04, 0.17), (0.157, 0.06, 0.153), (0.162, 0.14, 0.08), (0.175, 0.17, -0.03), (0.18, 0.175, -0.13), (0.172, 0.165, -0.22)], (black, teal)),
                ([(0.138, -0.127, 0.115), (0.18, -0.045, 0.128), (0.187, 0.05, 0.113), (0.193, 0.122, 0.04), (0.207, 0.14, -0.05), (0.214, 0.145, -0.14), (0.205, 0.135, -0.225)], (teal, black, violet)),
                ([(0.168, -0.103, 0.075), (0.2, -0.03, 0.082), (0.207, 0.045, 0.068), (0.214, 0.085, 0.0), (0.224, 0.098, -0.06), (0.228, 0.105, -0.12), (0.22, 0.1, -0.18)], (violet, black)),
            )
            n = 13
            for run, tones in braids:
                pts = [_at(ctx, *p) for p in _cr_curve(run, n)]
                radii = [(0.0215 if i % 2 else 0.0135) * s for i in range(n)]
                radii[-3:] = [0.013 * s, 0.013 * s, 0.003 * s]
                mb.path(pts, radii, 4, lambda i, _j, tones=tones: "brass" if i == n - 3 else tones[i % len(tones)])
        else:
            run = _cr_curve([(0.13, -0.12, 0.13), (0.178, -0.03, 0.14), (0.195, 0.09, 0.08), (0.215, 0.14, -0.05), (0.205, 0.14, -0.22)], 7)
            mb.path([_at(ctx, *p) for p in run], [0.026 * s, 0.032 * s, 0.03 * s, 0.032 * s, 0.03 * s, 0.026 * s, 0.006 * s], 4, lambda i, _j: (teal, black, violet, black)[i % 4])
        _cr_ear(ctx, 1)
        if hq:
            # Mid skin, not dark: the game's lighting turns dark lips into a moustache.
            lips = ((-0.056, -0.085, -0.089), (-0.036, -0.0925, -0.113), (0.0, -0.0955, -0.122), (0.036, -0.0915, -0.112), (0.06, -0.081, -0.085))
            _cr_sheet(ctx, [[_on_skull(ctx, x, a, 0.007), _on_skull(ctx, x, b, 0.007)] for x, a, b in lips], "skin_mid")
            teeth = ((-0.043, -0.0945, -0.0995), (-0.022, -0.0965, -0.11), (0.0, -0.097, -0.1135), (0.024, -0.096, -0.1095), (0.047, -0.0905, -0.0955))
            _cr_sheet(ctx, [[_on_skull(ctx, x, a, 0.015), _on_skull(ctx, x, b, 0.015)] for x, a, b in teeth], "eye_white")
            mb.path([_on_skull(ctx, x, z, 0.008) for x, z in ((-0.036, -0.118), (0.0, -0.129), (0.036, -0.117))], [0.003 * s, 0.0085 * s, 0.003 * s], 4, "skin_mid")
        else:
            _cr_lq_face(ctx, black, -0.003)
            mb.box(tuple(_at(ctx, 0.004, -0.158, -0.1)), (0.09 * s, 0.03 * s, 0.016 * s), "skin_dark")


def roxanne_lancer(ctx):
    """Roxanne, a merchant's daughter turned lancer, from her portrait: a dark slate collar and sleeves under a worn
    steel breastplate, ridged down the middle and edged in brass; one big layered leather pauldron with steel
    arm plates on her left shoulder, and only a small steel cap on her right; a buckled strap from the left
    shoulder to the right hip; her purple Syndicate sash; and steel over leather hip plates, knee guards and
    cuffed boots."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    slate = ctx.hero.top
    _roxanne_head(ctx)
    _open_collar(ctx, slate, ((0.125, 1.32), (0.15, 1.375), (0.172, 1.43)), gap=34)

    # ---- the breastplate. Bright planes in front, darker ones round the sides.
    turns = (0, 14, 38, 65, 95, 130, 180, 230, 265, 295, 322, 346) if hq else (0, 45, 90, 135, 180, 225, 270, 315)
    ridge = 0.026
    bright = (0, 1, 2, 9, 10, 11) if hq else (0, 7)

    def plate(rows, front="silver"):
        # The breast flares over the belly plates, which tuck in under it.
        mb.loft([[_cr_body(ctx, _ROX_PLATE, az, z, (0.0 if hq else 0.008) + {1.06: 0.016, 1.1: -0.016}.get(z, 0.0), ridge) for az in turns] for z in rows], lambda _i, j: front if j in bright else "iron_light")
    with mb.bound_to("spine"):
        plate((0.952, 1.0, 1.1), "iron_light")
        if hq:
            hem = [_cr_body(ctx, _ROX_PLATE, az, 0.962, 0.003, ridge) for az in turns]
            mb.path(hem + hem[:1], [0.009 * s] * 13, 3, "brass")
    with mb.bound_to("chest"):
        plate((1.06, 1.12, 1.2, 1.28, 1.355) if hq else (1.06, 1.2, 1.28, 1.355))

        def edge(run, r=0.0085):
            # LQ's plate stands further off the body, so its trim has to as well or only flecks of it show.
            mb.path([_cr_body(ctx, _ROX_PLATE, az, z, 0.003 if hq else 0.03 if z == 1.06 else 0.014, ridge) for az, z in run], [r * s if hq else r * 1.5 * s] * len(run), 3, "brass")
        edge(((0, 1.245), (0, 1.2), (0, 1.12), (0, 1.06)) if hq else ((0, 1.28), (0, 1.2), (0, 1.06)))
        for sign in (1, -1):
            if hq:
                edge([(sign * az, z) for az, z in ((0, 1.245), (14, 1.262), (38, 1.3), (52, 1.35))])
                edge([(sign * az, z) for az, z in ((0, 1.1), (14, 1.105), (38, 1.125), (65, 1.165), (88, 1.2))])
                for az, z in ((46, 1.268), (60, 1.2)):
                    mb.sphere(_cr_body(ctx, _ROX_PLATE, sign * az, z, 0.004), 0.013 * s, 4, 2, "brass", smooth=False)

        # ---- the strap, right round the body, and its steel buckle.
        loop = ((60, 1.345), (38, 1.29), (14, 1.215), (0, 1.172), (-14, 1.13), (-38, 1.05), (-65, 0.985), (-95, 0.96), (-130, 1.0), (180, 1.12), (130, 1.25), (90, 1.335), (60, 1.345))
        loop = loop if hq else ((60, 1.345), (45, 1.305), (0, 1.172), (-45, 1.04), (-90, 0.96), (-135, 1.0), (180, 1.12), (135, 1.24), (90, 1.335), (60, 1.345))
        _cr_band(ctx, [_cr_body(ctx, _ROX_PLATE, az, z, 0.02 if hq else 0.03, ridge) for az, z in loop], [0.032] * len(loop), 0.008, "leather", hub="axis", flat=True)
        _cr_buckle(ctx, _cr_body(ctx, _ROX_PLATE, 22, 1.24, 0.034, 0.0), 36, 0.085, 0.092, "silver")

    # ---- the left pauldron: three overlapping layers of leather, then steel plates down the arm.
    joint = Vector(ctx.joints["upper_arm.L"][0])
    n = 7 if hq else 5
    with mb.bound_to("upper_arm.L"):
        with mb.xf(Matrix.Translation(joint + Vector((0.008, 0, -0.008)) * s) @ Matrix.Rotation(math.radians(25), 4, "Y")):
            cap = [(0.03, 0.118), (0.085, 0.104), (0.125, 0.058), (0.138, 0.016), (0.145, -0.004)] if hq else [(0.05, 0.118), (0.13, 0.055), (0.145, -0.004)]
            with mb.xf(Matrix.Diagonal((s, 1.14 * s, s, 1.0))):
                mb.lathe(cap, 9 if hq else 6, lambda i, _j: "leather_dark" if hq and i == len(cap) - 2 else "leather", smooth=False)
            layers = (((0.138, 0.158, 0.012), (0.157, 0.178, -0.045), (0.163, 0.184, -0.06), 100), ((0.146, 0.165, -0.045), (0.166, 0.187, -0.105), (0.172, 0.193, -0.12), 84))
            for a, b, c, half in layers:
                rows = [(*r, 90 - half, 90 + half) for r in ((a, b, c) if hq else (a, c))]
                _cr_wrap(ctx, rows, n, 0.016, lambda i, j: "leather_dark" if hq and i == 1 else "leather", "leather_dark", fit=False)
                if hq:
                    for t in (-0.8, 0.0, 0.8) if half == 100 else (-0.45, 0.45):
                        az = math.radians(90 + half * t)
                        mb.sphere(Vector((b[0] * math.sin(az), -b[1] * math.cos(az), b[2] + 0.012)) * s, 0.0125 * s, 4, 2, "brass", smooth=False)
        with mb.xf(_scrap_along(ctx, "upper_arm.L")):
            for k in range(3 if hq else 1):
                d = 0.125 + 0.052 * k
                r = 0.088 - 0.004 * k
                mb.lathe([(r - 0.012, d), (r + 0.006, d + 0.05), (r + 0.006, d + 0.062)] if hq else [(0.085, 0.12), (0.095, 0.27)], 8 if hq else 5, lambda i, _j: "brass" if i == 1 else "silver", smooth=False)
    # ---- the right shoulder: a small steel cap and nothing more.
    with mb.bound_to("upper_arm.R"):
        with mb.xf(Matrix.Translation(Vector(ctx.joints["upper_arm.R"][0])) @ Matrix.Rotation(math.radians(-25), 4, "Y") @ Matrix.Scale(s, 4)):
            mb.lathe([(0.025, 0.094), (0.066, 0.08), (0.099, 0.014), (0.103, -0.006)] if hq else [(0.04, 0.094), (0.092, 0.035), (0.1, -0.005)], 8 if hq else 5, lambda i, _j: "brass" if hq and i == 2 else "iron_light", smooth=False)
    for side in ("L", "R"):  # Laced leather bracers over the slate sleeves.
        with mb.bound_to(f"lower_arm.{side}"), mb.xf(_scrap_along(ctx, f"lower_arm.{side}")):
            mb.lathe([(0.069, 0.07), (0.067, 0.09), (0.058, 0.212)] if hq else [(0.07, 0.08), (0.062, 0.21)], 8 if hq else 4, lambda i, _j: "brass" if hq and i == 0 else "leather", smooth=False)

    # ---- the sash, knotted on her left hip.
    with mb.bound_to("hips"):
        rows = ((0.23, 0.238, 0.85), (0.24, 0.248, 0.9), (0.232, 0.24, 0.948)) if hq else ((0.262, 0.272, 0.85), (0.262, 0.272, 0.948))
        mb.loft([_body_ring(ctx, rx, ry, z, 12 if hq else 6) for rx, ry, z in rows], "faction_a")
        knot = _cr_body(ctx, rows, 62, 0.9, 0.01)
        mb.sphere(knot, (0.034 * s, 0.03 * s, 0.038 * s), 6 if hq else 4, 3 if hq else 2, "faction_a", smooth=False)
        tail = [(0.21, -0.105, 0.89, 0.022), (0.243, -0.105, 0.77, 0.04), (0.254, -0.09, 0.64, 0.048), (0.248, -0.085, 0.53, 0.036)]
        _cr_band(ctx, [Vector(p[:3]) * s for p in tail], [p[3] for p in tail], 0.007, "faction_a", hub="axis", flat=True)

    # ---- hip plates that swing with the legs, knee guards and sturdy boots.
    m = 5 if hq else 3
    for side, sign in (("L", 1), ("R", -1)):
        hip, knee = ctx.joints[f"thigh.{side}"]
        x = abs(hip[0]) / s
        with mb.bound_to(f"thigh.{side}"):
            leather = ((0.106, 0.13, 0.85, -8, 112), (0.12, 0.142, 0.7, 0, 106), (0.114, 0.136, 0.555, 22, 86))
            steel = ((0.114, 0.139, 0.85, -4, 108), (0.129, 0.152, 0.725, 4, 102), (0.131, 0.154, 0.708, 6, 100))
            if hq:
                _cr_wrap(ctx, leather, m, 0.014, "leather", "leather_dark", sign=sign, x=x, fit=False)
                _cr_wrap(ctx, steel, m, 0.012, lambda i, _j: "brass" if i == 1 else "iron_light", sign=sign, x=x, fit=False)
            else:
                _cr_wrap(ctx, leather, m, 0.014, lambda i, _j: "leather" if i else "iron_light", "leather_dark", sign=sign, x=x, fit=False)
        with mb.bound_to(f"shin.{side}"):
            at = Vector((knee[0], knee[1] - 0.052 * s, 0.445 * s))
            if hq:
                mb.sphere(at, (0.064 * s, 0.05 * s, 0.076 * s), 6, 4, "silver", smooth=False)
            else:
                mb.box(tuple(at), (0.12 * s, 0.09 * s, 0.13 * s), "silver")
        with mb.bound_to(f"shin.{side}"), mb.xf(_scrap_along(ctx, f"shin.{side}")):
            mb.lathe([(0.082, 0.05), (0.096, 0.055), (0.088, 0.12)] if hq else [(0.1, 0.05), (0.092, 0.12)], 8 if hq else 4, "leather", smooth=False)


# ---- Cassian, the pirate ---------------------------------------------------------------------------------
_CAS_COAT = ((0.24, 0.24, 0.86), (0.252, 0.212, 1.06), (0.33, 0.212, 1.27), (0.205, 0.16, 1.385))


def _cassian_button(ctx, at, out, r):
    """A domed gold button, closed at the back, facing along out."""
    with ctx.mb.xf(_scrap_facing(ctx, at, out)):
        ctx.mb.lathe([(r, -0.012), (r * 0.6, 0.013)], 6, "gold", smooth=False)


def _cassian_hat(ctx):
    """His crimson three-cornered hat: the brim folded up into three gold-edged walls between long low corners, one
    over his left brow and the longest out to his right, and a cream ostrich plume curling down behind that one."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    # (angle, reach, height) of each corner; walls between them rise to the heights in the second table.
    corners = ((25, 0.335, 0.16), (145, 0.33, 0.155), (265, 0.385, 0.135))
    walls = {85: 0.275, 205: 0.262, 325: 0.288}
    n = 18 if hq else 12
    start, step = 25, 360 // n
    rings = [[] for _ in range(6)]
    for k in range(n):
        az = start + step * k
        near = min(corners, key=lambda c: abs((az - c[0] + 180) % 360 - 180))
        top = walls[min(walls, key=lambda c: abs((az - c + 180) % 360 - 180))]
        c = abs(math.cos(math.radians(1.5 * (az - near[0])))) ** 1.7
        reach, high = 0.25 + (near[1] - 0.25) * c, top + (near[2] - top) * c
        if hq and az % 360 in (5, 105):
            high -= 0.02  # Worn nicks in the brim.
        a = math.radians(az)

        def at(r, z):
            return Vector((r * math.sin(a), 0.01 - r * math.cos(a), z))
        fold, low = 0.226 + 0.07 * c, 0.112 + 0.012 * c
        t = 0.74 - 0.12 * c
        rings[0].append(at(0.19, 0.105))
        rings[1].append(at(fold, low - 0.006))
        rings[2].append(at(fold + (reach - fold) * t, low + (high - low) * t))
        rings[3].append(at(reach + 0.012, high))
        rings[4].append(at(fold + (reach - fold) * t - 0.018, low + (high - low) * t + 0.008))
        rings[5].append(at(0.18, 0.13))
    tilt = Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, 0.12)) @ Matrix.Rotation(math.radians(-5), 4, "Y") @ Matrix.Rotation(math.radians(-4), 4, "X") @ Matrix.Translation((0, 0, -0.12))
    with mb.bound_to("head"):
        with mb.xf(tilt):
            mb.loft(rings if hq else rings[:4] + rings[5:], lambda i, _j: "gold" if i in ((2, 3) if hq else (2,)) else "velvet" if i < 2 or not hq else "faction_c")
            mb.lathe([(0.208, 0.115), (0.18, 0.205), (0.075, 0.25)] if hq else [(0.21, 0.115), (0.15, 0.24)], 10 if hq else 6, "velvet", smooth=hq)
        # The plume. Its broad side faces forward, so it's a clear shape from the front and the back.
        far = _at(ctx, -0.3, 3.0, 0.1)
        spine = [(-0.13, -0.07, 0.19, 0.012), (-0.2, 0.0, 0.232, 0.036), (-0.3, 0.09, 0.232, 0.05), (-0.39, 0.15, 0.16, 0.054), (-0.43, 0.18, 0.05, 0.05), (-0.415, 0.18, -0.05, 0.034), (-0.35, 0.16, -0.11, 0.004)]
        if not hq:
            spine = [(x, y, z, wide * 1.5) for x, y, z, wide in spine]
        _cr_strand(ctx, spine, 8 if hq else 5, 0.034, "faction_b", far)
        if hq:
            # Soft overlapping fronds that peel away along the quill, longer on the outside of the curl.
            for root, tip, wide, color in (
                ((-0.17, -0.03, 0.225), (-0.345, 0.05, 0.268), 0.034, "faction_b"), ((-0.27, 0.05, 0.235), (-0.455, 0.12, 0.175), 0.04, "canvas"),
                ((-0.36, 0.11, 0.185), (-0.49, 0.16, 0.05), 0.042, "faction_b"), ((-0.42, 0.15, 0.09), (-0.478, 0.17, -0.06), 0.038, "canvas"),
                ((-0.425, 0.16, 0.0), (-0.41, 0.15, -0.135), 0.032, "faction_b"),
                ((-0.24, 0.03, 0.205), (-0.365, 0.1, 0.105), 0.034, "parchment"), ((-0.34, 0.1, 0.15), (-0.36, 0.13, -0.03), 0.036, "parchment"),
            ):
                root, tip = Vector(root), Vector(tip)
                bow = Vector((tip.z - root.z, 0, root.x - tip.x)) * (0.16 if color != "parchment" else 0.1)
                mid = root.lerp(tip, 0.5) + bow + Vector((0, -0.012, 0))
                _cr_strand(ctx, [(*root, 0.012), (*mid, wide), (*tip, 0.006)], 4, 0.02, color, far)
            _cassian_button(ctx, _at(ctx, -0.155, -0.2, 0.19), Vector((-0.5, -1, 0.1)), 0.03)


def _cassian_head(ctx):
    """Cassian's head, from his portrait: wavy grey hair to the collar, swept back behind a gold-hooped right ear; a
    full, tufted grey beard and moustache round a broad white grin; pale blue eyes under heavy brows, and an old
    scar down through the right one."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    gray, pale, dark = "hair_gray", "hair_white", "iron_light"
    with mb.bound_to("head"):
        # Hair close to the scalp, then loose waves over it. The right ear stays clear.
        mb.sphere(_at(ctx, 0, 0.038, -0.012), (0.207 * s, 0.197 * s, 0.2 * s), 8 if hq else 6, 5 if hq else 3, gray, smooth=hq)
        waves = ((66, 0.94, gray), (88, 1.0, pale), (111, 1.0, gray), (134, 0.96, dark), (157, 1.0, gray), (180, 1.02, pale), (203, 1.0, gray), (226, 0.97, dark), (249, 1.0, pale))
        for k, (az, long, color) in enumerate(waves if hq else [waves[i] for i in (0, 2, 4, 6, 8)]):
            control = []
            for r, z, wide, turn in ((0.185, 0.14, 0.032, 0), (0.226, 0.06, 0.05, 6), (0.212, -0.01, 0.052, -4), (0.23, -0.065, 0.046, 4), (0.186, -0.112, 0.034, 0), (0.155, -0.135, 0.01, 0)):
                a = math.radians(az + turn * (1 if k % 2 else -1))
                control.append((r * math.sin(a), -r * math.cos(a), 0.14 - (0.14 - z) * long, wide if hq or wide < 0.01 else wide * 1.5))
            _cr_strand(ctx, control, 5 if hq else 3, 0.02, color)
        if hq:  # A lock swept back over the right ear.
            _cr_strand(ctx, [(-0.15, -0.135, 0.12, 0.016), (-0.195, -0.08, 0.085, 0.028), (-0.222, 0.0, 0.07, 0.026), (-0.225, 0.07, 0.02, 0.02), (-0.235, 0.1, -0.04, 0.003)], 6, 0.016, pale)
        _cr_ear(ctx, -1)
        hoop = Vector((-0.226, -0.012, -0.05))
        k = 8
        if hq:
            mb.path([_at(ctx, *(hoop + Vector((0.72 * math.sin(a), -0.7 * math.sin(a), math.cos(a))) * 0.03)) for a in (2 * math.pi * i / (k - 1) for i in range(k))], [0.0075 * s] * k, 3, "gold")

        # The beard: a rounded mass from sideburn to sideburn, dipping under the grin, then tufts over it.
        shape = ((0, -0.143, 0.205, -0.18, 0.165, -0.25), (15, -0.136, 0.206, -0.172, 0.165, -0.24), (30, -0.09, 0.212, -0.14, 0.17, -0.215), (46, -0.045, 0.214, -0.11, 0.178, -0.18), (63, -0.01, 0.214, -0.07, 0.186, -0.13), (80, 0.055, 0.21, 0.0, 0.2, -0.05))
        shape = shape if hq else (shape[0], shape[2], shape[4], shape[5])
        columns = []
        for az, top, r1, z1, r2, z2 in [(-c[0], *c[1:]) for c in shape[:0:-1]] + list(shape):
            a = math.radians(az)
            d = Vector((math.sin(a), -math.cos(a), 0))
            columns.append([_cr_skull(ctx, az, top, 0.01), *(_at(ctx, *(d * r + Vector((0, 0, z)))) for r, z in ((r1, z1), (r2, z2), (0.12, (top + z2) / 2)))])
        mb.loft(columns, lambda i, j: pale if j == 0 and i % 2 else gray)
        if hq:
            tufts = ((0, 0.206, -0.148, -0.292, pale), (14, 0.206, -0.142, -0.268, dark), (-14, 0.206, -0.142, -0.276, gray), (28, 0.212, -0.115, -0.25, gray), (-28, 0.212, -0.115, -0.244, dark), (43, 0.215, -0.08, -0.212, pale), (-43, 0.215, -0.08, -0.216, pale), (60, 0.216, -0.035, -0.165, dark), (-60, 0.216, -0.035, -0.16, gray))
            for az, r, top, tip, color in tufts:
                run = []
                for rr, t, wide, turn in ((r - 0.01, 0.0, 0.016, 0), (r + 0.006, 0.34, 0.03, 0), (r - 0.006, 0.66, 0.025, 2), (r - 0.03, 1.0, 0.003, 5)):
                    a = math.radians(az + (turn if az >= 0 else -turn))
                    run.append((rr * math.sin(a), -rr * math.cos(a), top + (tip - top) * t, wide))
                _cr_strand(ctx, run, 4, 0.011, color)
        for sign in (1, -1):
            _cr_strand(ctx, [(sign * 0.003, -0.214, -0.062, 0.013), (sign * 0.045, -0.213, -0.067, 0.018), (sign * 0.088, -0.194, -0.076, 0.016), (sign * 0.132, -0.168, -0.058, 0.003)], 4 if hq else 3, 0.018, pale if sign < 0 or not hq else gray)
        if not hq:
            _cr_lq_face(ctx, dark, 0.006)
            mb.box(tuple(_at(ctx, 0, -0.165, -0.108)), (0.115 * s, 0.07 * s, 0.03 * s), "eye_white")
            return
        # The grin.
        grin = ((-0.074, -0.082, -0.09), (-0.05, -0.086, -0.122), (-0.02, -0.088, -0.141), (0.02, -0.088, -0.141), (0.05, -0.086, -0.122), (0.077, -0.079, -0.087))
        _cr_sheet(ctx, [[_on_skull(ctx, x, a, 0.01), _on_skull(ctx, x, b, 0.01)] for x, a, b in grin], "eye_dark")
        teeth = ((-0.064, -0.084, -0.094), (-0.034, -0.088, -0.119), (0.0, -0.089, -0.128), (0.034, -0.088, -0.119), (0.067, -0.082, -0.092))
        _cr_sheet(ctx, [[_on_skull(ctx, x, a, 0.02), _on_skull(ctx, x, b, 0.02)] for x, a, b in teeth], "eye_white")
        # Pale irises inside a darker blue ring, with small pupils.
        for sign in (1, -1):
            x = sign * 0.072
            mb.sphere(_at(ctx, x, -0.1885, 0.03), (0.0145 * s, 0.005 * s, 0.018 * s), 6, 3, "cloud_shade")
            mb.sphere(_at(ctx, x, -0.194, 0.03), (0.009 * s, 0.004 * s, 0.0115 * s), 6, 3, "eye_dark")
        # The scar, over the brow and on down the cheek.
        mb.path([_on_skull(ctx, -0.09, 0.125, 0.003), _at(ctx, -0.088, -0.212, 0.092), _at(ctx, -0.087, -0.196, 0.058)], [0.004 * s, 0.0065 * s, 0.005 * s], 3, "velvet")
        mb.path([_on_skull(ctx, -0.087, 0.0, 0.004), _on_skull(ctx, -0.09, -0.025, 0.003), _on_skull(ctx, -0.096, -0.058, 0.002)], [0.005 * s, 0.0065 * s, 0.003 * s], 3, "velvet")


def cassian_captain(ctx):
    """Cassian, the most loved and feared captain in the skies, from his portrait: the plumed crimson
    tricorn and grey beard; a long crimson coat worn open, with gold-braided lapels, a tall flared collar, huge
    turned-back cuffs and a full skirt to the calf, a little torn; a cream shirt open down the chest; a wide
    bandolier with a big gold buckle; and tall boots with folded tops. Each half of the skirt swings with its
    own leg, so the legs never cut through it."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    coat, lining = "velvet", "faction_c"
    _cassian_head(ctx)
    _cassian_hat(ctx)

    # ---- the open shirt: bare chest in a deep V, with loose cream edges.
    with mb.bound_to("chest"):
        bare = ((0.248, 0.176, 1.1, -4, 4), (0.276, 0.182, 1.18, -15, 15), (0.312, 0.19, 1.28, -27, 27), (0.156, 0.122, 1.375, -60, 60), (0.085, 0.088, 1.405, -85, 85))
        _cr_wrap(ctx, bare if hq else (bare[0], bare[2], bare[3]), 5 if hq else 3, 0.02, ctx.hero.skin)
        for sign in (1, -1) if hq else ():
            run = ((62, 1.388), (36, 1.32), (27, 1.27), (15, 1.18), (3, 1.09))
            _cr_band(ctx, [_cr_body(ctx, ((0.248, 0.176, 1.1), (0.312, 0.19, 1.28), (0.156, 0.122, 1.385)), sign * az, z, 0.01) for az, z in run], [0.02, 0.032, 0.03, 0.022, 0.012], 0.009, "cloth_white", hub="axis", flat=True)
        if hq:  # The line of the chest.
            mb.path([_cr_body(ctx, ((0.248, 0.176, 1.1), (0.312, 0.19, 1.28)), 0, z, 0.001) for z in (1.275, 1.17)], [0.006 * s, 0.003 * s], 3, "skin_dark")

    # ---- the coat's body, open at the front.
    n = 10 if hq else 6
    with mb.bound_to("spine"):
        _cr_wrap(ctx, ((0.24, 0.24, 0.86, 40, 320), (0.252, 0.212, 1.08, 38, 322)), n, 0.018, coat, lining)
    with mb.bound_to("chest"):
        _cr_wrap(ctx, ((0.252, 0.212, 1.05, 38, 322), (0.33, 0.212, 1.27, 42, 318), (0.205, 0.16, 1.385, 52, 308)), n, 0.018, coat, lining)
        # Lapels: gold braid with the crimson showing inside it.
        for sign in (1, -1):
            m = 3 if hq else 2
            braid = ((0.226, 0.182, 1.38, 48, 92), (0.35, 0.232, 1.28, 35, 72), (0.264, 0.23, 1.03, 36, 50))
            field = ((0.236, 0.192, 1.37, 53, 86), (0.362, 0.244, 1.275, 39, 67), (0.276, 0.242, 1.065, 40, 47))
            _cr_wrap(ctx, braid, m, 0.016, "gold", sign=sign)
            _cr_wrap(ctx, field, m, 0.018, coat, sign=sign)
            if hq:
                for az, z in ((55, 1.265), (48, 1.165)):
                    at = _cr_body(ctx, _CAS_COAT, sign * az, z, 0.04)
                    _cassian_button(ctx, at, Vector((at.x, at.y, 0)), 0.024)
        # The tall collar, flaring clear of his hair.
        k = 10 if hq else 6
        rows = ((0.19, 0.17, 1.345, 48, 312), (0.264, 0.254, 1.485, 38, 322))
        rings = _cr_wrap(ctx, rows, k, 0.018, coat, lining, fit=False)
        edge = [r[0] for r in rings] + rings[-1][1:-1] + [r[-1] for r in rings[::-1]] if hq else rings[-1]
        mb.path(edge, [(0.0125 if hq else 0.018) * s] * len(edge), 3, "gold")

        # ---- the bandolier over everything, right shoulder to left hip and round the back.
        def over(p):  # Lies flat across the top of the shoulder, upright everywhere else.
            return Vector((p.x * 0.7, p.y * 0.7, p.z - 0.1 * s)) if p.z > 1.34 * s else Vector((0, 0, p.z))
        loop = ((-78, 1.392, -0.012), (-46, 1.305, 0.044), (-24, 1.21, 0.044), (0, 1.115, 0.044), (24, 1.03, 0.044), (48, 0.97, 0.044), (85, 0.94, 0.034), (150, 1.08, 0.026), (-150, 1.27, 0.024), (-112, 1.392, -0.02), (-78, 1.392, -0.012))
        loop = loop if hq else (loop[0], loop[1], loop[3], loop[5], *loop[6:])
        _cr_band(ctx, [_cr_body(ctx, _CAS_COAT, az, z, lift) for az, z, lift in loop], [0.044] * len(loop), 0.01, "leather", hub=over, flat=True)
        _cr_buckle(ctx, _cr_body(ctx, _CAS_COAT, -31, 1.24, 0.058), -39, 0.125, 0.118, "gold", "leather")

    # ---- a broad belt across the open front.
    with mb.bound_to("hips"):
        _cr_wrap(ctx, ((0.232, 0.236, 0.85, -46, 46), (0.232, 0.236, 0.95, -46, 46)), 4 if hq else 3, 0.03, "leather")
        _cr_buckle(ctx, Vector((0, -0.24 - (0.0 if hq else 0.014), 0.9)) * s, 0, 0.13, 0.112, "gold")
        if hq:
            _cr_wrap(ctx, ((0.15, 0.2, 0.9, 135, 225), (0.17, 0.215, 0.56, 140, 220)), 3, 0.02, lining)

    # ---- the skirt, in two halves with a vent up the back, gold down each front edge and along the hem.
    m = 7 if hq else 5
    for side, sign in (("L", 1), ("R", -1)):
        rows = ((0.236, 0.242, 0.93, 41, 184), (0.278, 0.268, 0.67, 45, 182), (0.34, 0.335, 0.31, 50, 181))
        torn = (0.0, 0.0, 0.01, 0.055, 0.0, 0.0, 0.0) if sign > 0 else (0.0, 0.0, 0.0, 0.0, 0.05, 0.0, 0.0)
        with mb.bound_to(f"thigh.{side}"):
            rings = _cr_wrap(ctx, rows if hq else (rows[0], rows[2]), m, 0.018 if hq else 0.03, coat, lining, sign=sign, hem=torn if hq else None)
            edge = [r[0] for r in rings] + (rings[-1][1:] if hq else [])
            mb.path(edge, [(0.0125 if hq else 0.018) * s] * len(edge), 3, "gold")

    # ---- sleeves: big turned-back cuffs, a flash of shirt at the wrist.
    for side in ("L", "R"):
        with mb.bound_to(f"lower_arm.{side}"), mb.xf(_scrap_along(ctx, f"lower_arm.{side}")):
            cuff = [(0.122, 0.045), (0.119, 0.068), (0.105, 0.158), (0.104, 0.18)] if hq else [(0.122, 0.045), (0.12, 0.08), (0.105, 0.18)]
            mb.lathe(cuff, 8 if hq else 5, lambda i, _j: "gold" if i in ((0, 2) if hq else (0,)) else coat, smooth=False)
            if hq:
                mb.lathe([(0.076, 0.17), (0.092, 0.225)], 6, "cloth_white", smooth=False)
        # ---- tall boots with deep folded tops.
        with mb.bound_to(f"shin.{side}"), mb.xf(_scrap_along(ctx, f"shin.{side}")):
            mb.lathe([(0.09, 0.0), (0.126, -0.012), (0.114, 0.1)] if hq else [(0.128, -0.01), (0.112, 0.1)], 8 if hq else 5, "leather", smooth=False)
    if hq:  # Small tears that show the lining's pale canvas.
        with mb.bound_to("chest"):
            for az, z, lean in ((205, 1.2, 0.02),):
                pts = [_cr_body(ctx, _CAS_COAT, az, z + 0.032, 0.0), _cr_body(ctx, _CAS_COAT, az + lean * 200, z, 0.002), _cr_body(ctx, _CAS_COAT, az + lean * 80, z - 0.03, 0.0)]
                _cr_band(ctx, pts, [0.003, 0.014, 0.003], 0.007, "canvas_dark", hub="axis")


def _syndicate_hoop(ctx, place, r, wire, color, n=10, sweep=350, start=95, m=3):
    """A bent bar lying in local XY of place: a key ring at 350 degrees, an open shackle at less. Capped at both ends."""
    rings = []
    for k in range(n + 1):
        a = math.radians(start + sweep * k / n)
        rings.append([((r + wire * math.cos(b)) * math.cos(a), (r + wire * math.cos(b)) * math.sin(a), wire * math.sin(b)) for b in (2 * math.pi * (j + 0.5) / m for j in range(m))])
    with ctx.mb.xf(place):
        ctx.mb.loft(rings, color, smooth=False)


def syndicate_brute(ctx):
    """The Syndicate's enforcer: a huge upside-down triangle of a man squeezed into fine tailoring. A bald, scowling
    head behind a riveted steel jaw guard; plated purple shoulders edged in teal over a double-breasted indigo coat
    with gold buttons and split skirts; bare arms, the left forearm wound in iron chain with a shackle swinging
    from it; a sash, a wide belt and the ring of oversized keys at his left hip; steel-toed boots."""
    import copy
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    fit = copy.copy(ctx)  # The same helpers in plain metres: his clothes are cut wider than width and girth give.
    fit.w = fit.g = 1.0

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def frame(at, x, y):
        """Local X and Y along the given directions, in unscaled metres."""
        x, y = Vector(x).normalized(), Vector(y).normalized()
        z = x.cross(y).normalized()
        return Matrix.Translation(at) @ Matrix((x, z.cross(x), z)).transposed().to_4x4() @ Matrix.Scale(s, 4)

    n = 12 if hq else 8

    # ---- The coat's body, with a wide double-breasted front edged in teal and two rows of gold buttons.
    chest = [(0.318, 0.292, 1.05), (0.362, 0.33, 1.17), (0.41, 0.315, 1.27), (0.33, 0.24, 1.345), (0.17, 0.15, 1.39)]
    spine = [(0.3, 0.285, 0.93), (0.302, 0.282, 0.99), (0.328, 0.298, 1.075)]
    for bone, rows in (("chest", chest), ("spine", spine)):
        lofted = rows[:3] + rows[4:] if hq else [rows[0], rows[2]]
        if bone == "chest" and not hq:
            lofted = [rows[0], (0.395, 0.3, 1.24), (0.17, 0.13, 1.35)]
        cut = [(0.2, 1.222), (0.175, 1.16), (0.14, 1.05)] if bone == "chest" else [(0.139, 1.046), (0.125, 0.95)]
        with mb.bound_to(bone):
            mb.loft([_body_ring(fit, *row, n) for row in lofted], "faction_c", smooth=False)
            for sign in (1, -1):
                _syndicate_piping(ctx, [p(sign * x, _surface_y(fit, lofted, x * s, z * s) / s - 0.004, z) for x, z in cut], r=0.012)
                buttons = ((0.142, 1.18), (0.108, 1.09)) if bone == "chest" else ((0.085, 1.005),)
                for x, z in buttons if hq else buttons[:1]:
                    y = _surface_y(fit, lofted, x * s, z * s) / s
                    with mb.xf(_scrap_facing(ctx, p(sign * x, y, z), (sign * x * 0.8, y, 0))):
                        if hq:
                            mb.lathe([(0.03, -0.012), (0.021, 0.018)], 6, "gold", smooth=False)
                        else:
                            mb.box((0, 0, 0.008), (0.05, 0.05, 0.036), "gold")

    # ---- Split skirts, the sash, and the wide belt with its square buckle.
    with mb.bound_to("hips"):
        skirt = [(0.284, 0.276, 0.9, -58, 87), (0.338, 0.322, 0.75, -52, 86), (0.39, 0.375, 0.575, -44, 83)]
        for sign in (1, -1):
            _syndicate_panel(ctx, skirt if hq else skirt[::2], sign, "faction_c", "faction_a")
        mb.loft([_body_ring(fit, *row, n) for row in ((0.33, 0.316, 0.842), (0.316, 0.303, 0.992))], "faction_a", smooth=False)
        mb.loft([_body_ring(fit, 0.346, 0.332, z, n) for z in (0.872, 0.944)], "leather_dark", smooth=False)
        _cr_buckle(ctx, p(0, -0.334, 0.908), 0, 0.125, 0.11, "silver")

        # ---- The keys: a big gold ring hung from the belt at his left hip, and the keys fanned out below it.
        if hq:
            mb.box(p(0.215, -0.265, 0.893), (0.05 * s, 0.06 * s, 0.1 * s), "leather")
        out = Vector((0.3, -1, 0.12)).normalized()
        across = Vector((1, 0.3, 0)).normalized()
        down = across.cross(out).normalized()
        down = down if down.z < 0 else -down
        hub = p(0.225, -0.31, 0.79)
        _syndicate_hoop(ctx, frame(hub, across, -down), 0.078, 0.013 if hq else 0.018, "gold", n=10 if hq else 6, m=4 if hq else 3)
        keys = [(-42, 0.15, "silver"), (-14, 0.18, "gold"), (13, 0.165, "silver"), (40, 0.145, "gold")] if hq else [(-32, 0.15, "silver"), (2, 0.18, "gold"), (36, 0.15, "silver")]
        for i, (turn, long, metal) in enumerate(keys):
            a = math.radians(turn)
            along = down * math.cos(a) + across * math.sin(a)
            side = across * math.cos(a) - down * math.sin(a)
            with mb.xf(frame(hub + along * 0.078 * s + out * (0.012 * (i % 2)) * s, side, along)):
                if hq:
                    mb.tube((0, 0.035, 0), (0, 0.035 + long, 0), 0.0105, sides=4, color=metal)
                    mb.box((0.022, 0.018 + long, 0), (0.04, 0.02, 0.014), metal)
                    mb.box((0.018, 0.035 + long - 0.05, 0), (0.032, 0.018, 0.014), metal)
                else:
                    mb.tube((0, 0.0, 0), (0, 0.035 + long, 0), 0.016, sides=3, color=metal)
                    mb.box((0.024, 0.01 + long, 0), (0.05, 0.05, 0.024), metal)
            if hq:
                _syndicate_hoop(ctx, frame(hub + (along * 0.09 + out * (0.012 * (i % 2))) * s, side, along), 0.028, 0.0095, metal, n=5, start=-85)

    # ---- The mantle: a yoke on the chest, its hem dipping to a point front and back.
    with mb.bound_to("chest"):
        yoke = [(0.18, 0.165, 1.385, -0.35), (0.33, 0.262, 1.36, 0), (0.43, 0.352, 1.285, 1)]
        rings = []
        for rx, ry, z, dips in yoke if hq else yoke[::2]:
            ring = []
            for x, y, h in _body_ring(fit, rx, ry, z, n):
                ring.append(Vector((x, y, h - (dips if dips > 0 or y > 0 else -dips) * 0.075 * s * max(0.0, abs(y) / (ry * s) - 0.55) / 0.45)))
            rings.append(ring)
        mb.loft(rings, "faction_a", smooth=False)
        for front in (True, False):
            hem = [v + Vector((0, 0, 0.002)) * s for v in rings[-1] if (v.y < 0) == front and abs(v.x) < 0.4 * s]
            _syndicate_piping(ctx, sorted(hem, key=lambda v: v.x), r=0.014)

        # The stiff collar, open round the jaw guard.
        m = 8 if hq else 5
        collar = []
        for r, z in ((0.18, 1.37), (0.275, 1.475)):
            arc = [math.radians(-90 + 84 + 192 * k / (m - 1)) for k in range(m)]
            collar.append([p(q * math.cos(a), 0.02 + q * math.sin(a), z + (0.03 * math.sin(a) if z > 1.4 else 0)) for q, run in ((r, arc), (r - 0.02, arc[::-1])) for a in run])
        mb.loft(collar, lambda _i, j: "faction_a" if m <= j < 2 * m - 1 else "faction_c")
        _syndicate_piping(ctx, [c[0] for c in collar] + collar[-1][1:m - 1] + [c[m - 1] for c in collar[::-1]] if hq else collar[-1][:m])

    # ---- Its shoulder plates: big steel-studded domes. They turn with the arm, so a raised arm lifts them.
    k = 10 if hq else 6
    for side, sign in (("L", 1), ("R", -1)):
        arm = f"upper_arm.{side}"
        with mb.bound_to(arm):
            dome = [(0.12, 0.172), (0.192, 0.095), (0.214, 0.002), (0.236, -0.008), (0.234, -0.045)] if hq else [(0.09, 0.185), (0.2, 0.1), (0.244, 0.004), (0.244, -0.045)]
            tilt = math.radians(44)
            axis = Vector((sign * math.cos(tilt), 0, math.sin(tilt)))
            place = Matrix.Translation(p(sign * 0.4, 0, 1.28)) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)
            with mb.xf(place):
                mb.loft([[(r * math.cos(2 * math.pi * (j + 0.5) / k), r * math.sin(2 * math.pi * (j + 0.5) / k), h) for j in range(k)] for r, h in dome], lambda i, _j: "faction_b" if i == len(dome) - 2 else "faction_a", smooth=False)
                if hq:
                    mb.lathe([(0.062, 0.165), (0.036, 0.2)], 6, "silver", smooth=False)
            # Bare, heavy upper arms.
            with mb.xf(Matrix.Translation(p(sign * 0.022, 0, 0)) @ _scrap_along(ctx, arm)):
                mb.lathe([(0.108, 0.09), (0.136, 0.195), (0.096, 0.29)] if hq else [(0.12, 0.1), (0.145, 0.19), (0.1, 0.29)], 8 if hq else 4, ctx.hero.skin, smooth=hq)
        with mb.bound_to(f"hand.{side}"):
            wrist, tip = (Vector(v) for v in ctx.joints[f"hand.{side}"])
            if hq:
                mb.sphere(wrist.lerp(tip, 0.5) + p(0, -0.014, 0), (0.079 * s, 0.081 * s, 0.088 * s), 7, 4, ctx.hero.skin)
            else:
                mb.box(tuple(wrist.lerp(tip, 0.5)), (0.13 * s, 0.12 * s, 0.15 * s), ctx.hero.skin)

    # ---- Right forearm: a plain bracer. Left: turns of heavy chain, its loose end and a shackle.
    _scrap_cloth(ctx, "lower_arm.R", [(0.112, 0.03), (0.098, 0.205)] if hq else [(0.12, 0.03), (0.104, 0.2)], "storm_dark")
    for r, z in ((0.117, 0.024), (0.101, 0.19)) if hq else ():
        _scrap_cloth(ctx, "lower_arm.R", [(r, z), (r, z + 0.022)], "faction_a")
    with mb.bound_to("lower_arm.L"):
        with mb.xf(_scrap_along(ctx, "lower_arm.L")):
            if hq:
                links = 18
                for i in range(links):
                    a, z = math.radians(50 * i), 0.03 + 0.15 * i / (links - 1)
                    r = 0.104 - 0.1 * z
                    out = Vector((math.cos(a), math.sin(a), 0))
                    turn = Vector((-math.sin(a), math.cos(a), 0.08)).normalized()
                    with mb.xf(Matrix.Translation(out * r + Vector((0, 0, z))) @ Matrix((turn, out.cross(turn), out)).transposed().to_4x4()):
                        mb.box((0, 0, 0), (0.084, 0.052, 0.022) if i % 2 else (0.066, 0.024, 0.036), "iron_light" if i % 2 else "iron")
            else:
                for i, z in enumerate((0.03, 0.095, 0.16)):
                    mb.tube((0.012, 0, z - 0.024), (-0.012, 0, z + 0.024), 0.12 - 0.1 * z, sides=5, color="iron" if i % 2 else "iron_light")
        fall = [p(0.59, -0.05, 0.9), p(0.655, -0.055, 0.862), p(0.672, -0.055, 0.8), p(0.672, -0.055, 0.735), p(0.672, -0.055, 0.67)]
        if hq:
            for i, (a, b) in enumerate(zip(fall, fall[1:])):
                with mb.xf(frame(a.lerp(b, 0.5), (0, 1, 0) if i % 2 else (b - a).cross(Vector((0, 1, 0))), b - a)):
                    mb.box((0, 0, 0), (0.05, 0.084, 0.022), "iron_light" if i % 2 else "iron")
        else:
            mb.path([fall[0], fall[1], fall[2], fall[4]], [0.027 * s] * 4, 3, "iron")
        # A shut cuff with its lock underneath: with a wide gap it looked like a pirate's hook in the game.
        cuff = frame(fall[-1] + p(0, 0, -0.07), (1, 0.25, 0), (0, 0, 1))
        _syndicate_hoop(ctx, cuff, 0.07, 0.019 if hq else 0.024, "iron_light", n=10 if hq else 6, m=4 if hq else 3)
        if hq:
            with mb.xf(cuff):
                mb.box((0, -0.078, 0), (0.05, 0.042, 0.05), "iron")

    # ---- Heavy steel-toed boots with purple cuffs.
    boot = [(0.128, 0.2, 0.0, -0.05), (0.13, 0.195, 0.065, -0.05), (0.116, 0.135, 0.145, -0.012), (0.108, 0.112, 0.22, 0.004)]
    for side in ("L", "R"):
        _scrap_boot(ctx, side, boot if hq else [boot[0], boot[1], boot[3]], ctx.hero.boots)
        x = ctx.joints[f"foot.{side}"][0][0] / s
        with mb.bound_to(f"foot.{side}"):
            if hq:
                mb.sphere(p(x, -0.178, 0.052), (0.116 * s, 0.096 * s, 0.066 * s), 8, 3, "iron_light", smooth=False)
            else:
                mb.box(p(x, -0.2, 0.055), (0.19 * s, 0.13 * s, 0.112 * s), "iron_light", top_scale=0.8)
    _boot_cuffs(ctx, "faction_a", flare=1.2)

    # ---- The head: bald, ears, a heavy scowling ridge, one line of ink over the scalp and a gold stud.
    with mb.bound_to("head"):
        for sign in (1, -1):
            if hq:
                mb.sphere(_at(ctx, sign * 0.206, 0.012, 0.01), (0.026 * s, 0.04 * s, 0.058 * s), 6, 4, ctx.hero.skin)
            else:
                mb.box(tuple(_at(ctx, sign * 0.2, 0.012, 0.01)), (0.05 * s, 0.06 * s, 0.1 * s), ctx.hero.skin)
        if hq:
            ridge = ((-0.142, -0.102, 0.122), (-0.075, -0.157, 0.098), (0, -0.182, 0.056), (0.075, -0.157, 0.098), (0.142, -0.102, 0.122))
            mb.path([_at(ctx, *point) for point in ridge], [r * s for r in (0.016, 0.032, 0.024, 0.032, 0.016)], 5, ctx.hero.skin, smooth=True)
            mb.path([_cr_skull(ctx, 20, z, 0.001) for z in (0.145, 0.175, 0.2, 0.213)], [0.01 * s] * 4, 3, "faction_c")
            mb.sphere(_at(ctx, 0.228, -0.012, -0.03), 0.016 * s, 5, 3, "gold", smooth=False)

        # ---- The jaw guard: square-cornered steel from ear to ear, breathing slits and a teal edge.
        m = 8 if hq else 6
        turns = [-108 + 216 * k / (m - 1) for k in range(m)]

        def jaw(turn, r, z, rise=0.0):
            a = math.radians(turn)
            r *= 1 + 0.1 * abs(math.sin(2 * a)) * (abs(turn) < 90) + 0.05 * max(0.0, math.cos(a))
            return _at(ctx, r * math.sin(a), -r * math.cos(a), z + rise * (abs(turn) / 108) ** 1.5)
        rows = [(0.15, -0.262, 0), (0.24, -0.225, 0.03), (0.25, -0.162, 0.045), (0.236, -0.15, 0.045), (0.236, -0.048, 0.055)] if hq else [(0.17, -0.262, 0), (0.254, -0.162, 0.04), (0.244, -0.048, 0.055)]
        shell = [[jaw(t, *row) for t in turns] for row in rows]
        mb.loft(shell, lambda i, _j: "iron_light" if i < (2 if hq else 1) else "steel", smooth=False)  # A paler chin plate.
        _syndicate_piping(ctx, shell[-1], r=0.011)
        # The slits sit on the flat facets of the front, not on the curve through their corners.
        low, high = (shell[3], shell[4]) if hq else (shell[1], shell[2])
        for t in (-26, -12, 0, 12, 26) if hq else (-15, 0, 15):
            c = (t + 108) / 216 * (m - 1)
            k0 = int(c)
            left, right = low[k0].lerp(high[k0], 0.52), low[k0 + 1].lerp(high[k0 + 1], 0.52)
            with mb.xf(_scrap_facing(ctx, left.lerp(right, c - k0), Vector((right.y - left.y, left.x - right.x, 0)))):
                mb.box((0, 0, 0), (0.02, 0.072, 0.02) if hq else (0.03, 0.078, 0.03), "eye_dark")
        if hq:
            for t in (-66, 66):
                for z in (-0.06, -0.125):
                    at = jaw(t, 0.232, z, 0.03)
                    with mb.xf(_scrap_facing(ctx, at, at - _at(ctx, 0, 0, z))):
                        mb.lathe([(0.017, -0.006), (0.011, 0.014)], 5, "silver", smooth=False)
            mb.path([_at(ctx, 0.208 * math.sin(math.radians(t)), -0.208 * math.cos(math.radians(t)), -0.02) for t in (104, 142, 180, 218, 256)], [0.022 * s] * 5, 3, "leather_dark")
        else:
            _cr_lq_face(ctx, "hair_black", 0.018)


# ---- The Gilded Armada's dress uniform: one tailor for the conscript, the officer and the palace guard ----------
# Body rows below are plain unscaled metres (rx, ry, z), and az is degrees from the front, positive to his left.

def _armada_shell(ctx, bone, rows, color, ridge=0.0):
    """A fitted coat or breastplate body on one bone. color may be a function of (row, facet azimuth). ridge pushes the
    centre line forward. Returns on(az, z, lift) -> (point, normal): the real faceted surface, so belts lie flat on it."""
    s, n = ctx.s, 16 if ctx.hq else 8
    rings = []
    for rx, ry, z in rows:
        ring = [Vector((rx * math.sin(a), -ry * math.cos(a), z)) for a in (2 * math.pi * k / n for k in range(n))]
        ring[0].y -= ridge
        rings.append(ring)
    paint = (lambda i, j: color(i, abs((j + 0.5) * 360 / n - (360 if j >= n / 2 else 0)))) if callable(color) else color
    with ctx.mb.bound_to(bone):
        ctx.mb.loft([[p * s for p in ring] for ring in rings], paint, smooth=False)

    def at(az, z):
        z = max(rows[0][2], min(rows[-1][2], z))
        i = next(i for i in range(len(rows) - 1) if z <= rows[i + 1][2])
        t = (z - rows[i][2]) / (rows[i + 1][2] - rows[i][2])
        u = (az % 360) * n / 360
        k = int(u) % n
        low, high = (r[k].lerp(r[(k + 1) % n], u - int(u)) for r in (rings[i], rings[i + 1]))
        return low.lerp(high, t)

    def on(az, z, lift=0.0):
        normal = (at(az + 12, z) - at(az - 12, z)).cross(at(az, z + 0.03) - at(az, z - 0.03)).normalized()
        return (at(az, z) + normal * lift) * s, normal
    return on


def _armada_strap(ctx, run, half, thick, top, edge, bevel=0.01):
    """A flat strap or board through (point, normal) pairs. Its bevelled sides are a second colour, like piping."""
    s, rings = ctx.s, []
    for i, (p, n) in enumerate(run):
        t = run[min(i + 1, len(run) - 1)][0] - run[max(i - 1, 0)][0]
        side = t.cross(n).normalized() * s
        n = n * s
        w = half[i] if isinstance(half, (list, tuple)) else half
        rings.append([p + side * w - n * 0.006, p + side * (w - bevel) + n * thick, p - side * (w - bevel) + n * thick, p - side * w - n * 0.006])
    ctx.mb.loft(rings, lambda _i, j: top if j == 1 else edge)


def _armada_cord(ctx, points, r, n, color="gold"):
    """Braided cord along a smooth curve: HQ swells and pinches like plaited rope. points are scaled."""
    run = _cr_curve(points, n) if ctx.hq else points
    ctx.mb.path(run, [r * ctx.s * (1.0 if not ctx.hq else 1.14 if i % 2 else 0.78) for i in range(len(run))], 3, color)


def _armada_sunburst(ctx, at, normal, r, tall=1.0):
    """The Empire's badge: a thick gold sunburst round a domed centre. Closed all round, so it never vanishes."""
    mb, rays = ctx.mb, 10 if ctx.hq else 8
    with mb.xf(_scrap_facing(ctx, at, normal) @ Matrix.Diagonal((1, tall, 1, 1))):
        star = [(r if k % 2 == 0 else r * 0.62) for k in range(rays * 2)]
        rings = []
        for size, z in ((1.0, -0.012), (0.94, 0.006), (0.4, 0.02)) if ctx.hq else ((1.0, -0.012), (0.55, 0.022)):
            rings.append([(q * size * math.sin(math.pi * k / rays), q * size * math.cos(math.pi * k / rays), z) for k, q in enumerate(star)])
        mb.loft(rings, lambda _i, j: "gold" if j % 2 or not ctx.hq else "gold_dark")
        if ctx.hq:
            mb.lathe([(r * 0.44, 0.008), (r * 0.36, 0.028), (r * 0.12, 0.036)], 8, "gold", smooth=True)


def _armada_collar(ctx, low, high, gap, color, edge, lining, dip=0.02, columns=None):
    """A stiff standing collar, open by gap degrees each side of the throat, with a raised edge. low and high are
    (radius, height). columns overrides how many facets it's cut into."""
    m, s = columns or (11 if ctx.hq else 7), ctx.s
    columns = []
    for k in range(m):
        az = gap + (360 - 2 * gap) * k / (m - 1)
        a = math.radians(az)
        d, front = Vector((math.sin(a), -math.cos(a), 0)), max(0.0, math.cos(a)) ** 3
        up = high[1] - dip * front
        columns.append([(d * r + Vector((0, 0.006, z))) * s for r, z in ((low[0], low[1]), (high[0], up), (high[0] - 0.018, up), (low[0] - 0.018, low[1]))])
    with ctx.mb.bound_to("chest"):
        ctx.mb.loft(columns, lambda _i, j: (color, edge, lining, color)[j])
        _syndicate_piping(ctx, [columns[0][0]] + [c[1] for c in columns] + [columns[-1][0]], r=0.0095, color=edge)


def _armada_peak(ctx, r, z, out, drop):
    """A cap's rounded, glossy black peak."""
    m = 9 if ctx.hq else 5
    columns = []
    for k in range(m):
        az = -76 + 152 * k / (m - 1)
        a, far = math.radians(az), math.sqrt(1 - (az / 84) ** 2)
        d = Vector((math.sin(a), -math.cos(a), 0))
        columns.append([_at(ctx, *(d * q + Vector((0, 0, h)))) for q, h in ((r - 0.015, z + 0.012), (r + out * far, z - drop * far), (r + out * far - 0.006, z - drop * far - 0.013), (r - 0.015, z - 0.012))])
    ctx.mb.loft(columns, "cloth_black")


def _armada_hair(ctx, low=-0.16, fit=1.0):
    """Regulation short hair: visible at the sides and nape, under any of their hats."""
    top, wide = 0.205, fit if ctx.hq else fit * 1.07
    ctx.mb.sphere(_at(ctx, 0, 0.046, (top + low) / 2), (0.207 * wide * ctx.s, 0.19 * wide * ctx.s, (top - low) / 2 * ctx.s), 10 if ctx.hq else 6, 5 if ctx.hq else 4, ctx.hero.hair, smooth=ctx.hq)
    for sign in (1, -1) if ctx.hq else ():  # Sideburns, in front of the ears.
        _cr_strand(ctx, [(sign * 0.186, -0.075, 0.13, 0.02), (sign * 0.198, -0.062, 0.05, 0.02), (sign * 0.194, -0.062, -0.03, 0.006)], 3, 0.012, ctx.hero.hair)


def _armada_brows(ctx, left, right, thick, color):
    """Brows as (inner, middle, outer) heights for his left and right, and LQ's eye whites and pupils."""
    mb, s = ctx.mb, ctx.s
    for sign, (a, b, c) in ((1, left), (-1, right)):
        points = [_at(ctx, sign * 0.03, -0.195, a), _at(ctx, sign * 0.08, -0.191, b), _at(ctx, sign * 0.13, -0.166, c)]
        if ctx.hq:
            mb.path(points, [thick * s, thick * s * 1.05, thick * s * 0.55], 4, color)
        else:
            mb.tube(points[0], points[2], 0.018 * s, sides=3, color=color)
            mb.box(tuple(_at(ctx, sign * 0.077, -0.18, 0.028)), (0.066 * s, 0.03 * s, 0.056 * s), "eye_white")
            mb.box(tuple(_at(ctx, sign * 0.072, -0.192, 0.028)), (0.028 * s, 0.022 * s, 0.046 * s), "eye_dark")


def _armada_mouth(ctx, stations, color, lift=0.008):
    """A closed sheet on the lower face from head-relative (x, top, bottom) stations."""
    _cr_sheet(ctx, [[_on_skull(ctx, x, a, lift), _on_skull(ctx, x, b, lift)] for x, a, b in stations], color)


def _armada_cuffs(ctx, bone, rows, color, rings=(), trim="gold"):
    """A turned-back cuff, bracer or greave on both sides: (radius, distance along the bone) rows, then trim rings."""
    for side in ("L", "R"):
        _scrap_cloth(ctx, f"{bone}.{side}", rows, color, sides=8 if ctx.hq else 5)
        for r, z, tall in rings:
            _scrap_cloth(ctx, f"{bone}.{side}", [(r, z), (r, z + tall)], trim, sides=8 if ctx.hq else 5)


def armada_conscript(ctx):
    """The Empire's line infantry: a nervous boy of eighteen in a uniform a size too big. A tall flared shako with a red
    and gold cockade, white plume and braided chin cords; white cross-belts over a white breast, meeting at a brass
    plate; a short coat with split tails, a cartridge pouch and black gaiters."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    def p(x, y, z):
        return Vector((x, y, z)) * s

    # ---- The coat: a white breast let into the front, tails split behind.
    breast = lambda _i, az: "enamel" if az < 45 else "faction_a"
    chest = [(0.234, 0.18, 1.045), (0.262, 0.192, 1.17), (0.285, 0.18, 1.265), (0.26, 0.146, 1.324), (0.12, 0.112, 1.39)]
    spine = [(0.214, 0.176, 0.9), (0.232, 0.178, 1.07), (0.222, 0.168, 1.12)]
    on = _armada_shell(ctx, "chest", chest if hq else [chest[0], *chest[2:]], breast)
    low = _armada_shell(ctx, "spine", spine, breast)
    with mb.bound_to("hips"):
        tail = [(0.208, 0.182, 0.925, 62, 178), (0.232, 0.212, 0.79, 84, 176), (0.245, 0.238, 0.6, 108, 173)]
        for sign in (1, -1):
            # The front edge of each tail is turned back to show the white lining.
            _cr_wrap(ctx, tail, 6 if hq else 4, 0.016 if hq else 0.03, lambda i, j: "enamel" if j == 0 else "faction_a", "enamel", sign=sign, fit=False)
            if hq:
                _cassian_button(ctx, p(sign * 0.1, 0.208, 0.88), (sign * 0.3, 1, 0), 0.016)
        # Cartridge pouch, behind his left hip.
        with mb.xf(_scrap_facing(ctx, p(0.155, 0.2, 0.845), (0.62, 0.78, 0.0))):
            mb.box((0, 0, 0.02), (0.15, 0.115, 0.07), "leather")
            if hq:
                mb.box((0, 0.022, 0.034), (0.166, 0.085, 0.062), "leather_dark")
                mb.box((0, -0.004, 0.068), (0.04, 0.034, 0.014), "gold")
        belt = 0.205 * ctx.w * 1.03
        mb.box(p(0, -belt - 0.004, 0.905), (0.085 * s, 0.03 * s, 0.075 * s), "gold")

    # ---- Cross-belts: from each hip, over the breast and the far shoulder and down the back. Blue bevels draw the X.
    over = [(-68, 1.05), (-45, 1.095), (0, 1.182), (45, 1.288), (68, 1.328), (90, 1.342), (112, 1.328), (135, 1.288), (180, 1.182), (225, 1.095), (248, 1.05)]
    for sign in (1, -1):
        lift = (0.004 if hq else 0.012) + (0.007 if sign > 0 else 0.0)
        with mb.bound_to("chest"):
            path = [tuple(v) for v in _cr_curve(over, 17)] if hq else [over[i] for i in (0, 1, 2, 3, 5, 7, 8, 9, 10)]
            _armada_strap(ctx, [on(sign * az, z, lift) for az, z in path], 0.04 if hq else 0.046, 0.012, "enamel", "faction_a", 0.0095)
        with mb.bound_to("spine"):
            for az in (-72, 252):
                _armada_strap(ctx, [low(sign * az, 1.072, lift), low(sign * (az + (-14 if az < 0 else 14)), 0.945, lift)], 0.04 if hq else 0.046, 0.012, "enamel", "faction_a", 0.0095)
    with mb.bound_to("chest"):
        at, out = on(0, 1.182, 0.024 if hq else 0.034)
        with mb.xf(_scrap_facing(ctx, at, out)):
            mb.box((0, 0, 0), (0.078, 0.092, 0.026), "gold", top_scale=0.8)
            if hq:
                mb.box((0, 0, 0.014), (0.036, 0.046, 0.012), "gold_dark", top_scale=0.7)
        for sign in (1, -1):
            run = [(p(sign * x, 0, z), Vector((sign * 0.38, 0, 1)).normalized()) for x, z in ((0.118, 1.401), (0.2, 1.366), (0.296, 1.314))]
            _armada_strap(ctx, run if hq else run[::2], [0.042, 0.05, 0.056] if hq else [0.046, 0.06], 0.02, "faction_a", "enamel", 0.013)
            if hq:
                _cassian_button(ctx, p(sign * 0.15, 0, 1.408), (sign * 0.38, 0, 1), 0.017)
                _cassian_button(ctx, on(sign * 45, 1.185, 0.004)[0], on(sign * 45, 1.185)[1], 0.015)
    if hq:
        with mb.bound_to("spine"):
            for sign in (1, -1):
                for z in (1.035, 0.965):
                    _cassian_button(ctx, *(low(sign * 45, z, 0.004)), 0.015)
    _armada_collar(ctx, (0.135, 1.36), (0.192, 1.442), 24, "faction_a", "enamel", "enamel", 0.03)

    # ---- Deep cuffs slipping over his gloves, and buttoned black gaiters.
    _armada_cuffs(ctx, "lower_arm", [(0.064, 0.128), (0.08, 0.138), (0.077, 0.235)] if hq else [(0.085, 0.12), (0.085, 0.235)], "faction_b")
    _armada_cuffs(ctx, "shin", [(0.082, 0.0), (0.096, 0.004), (0.088, 0.06)] if hq else [(0.105, 0.0), (0.095, 0.06)], "cloth_black")
    for side, sign in (("L", 1), ("R", -1)) if hq else ():
        with mb.bound_to(f"lower_arm.{side}"), mb.xf(_scrap_along(ctx, f"lower_arm.{side}")):
            for z in (0.16, 0.208):
                with mb.xf(Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, 0.074))):
                    mb.lathe([(0.012, -0.01), (0.008, 0.01)], 5, "gold", smooth=False)
        knee, ankle = (Vector(v) for v in ctx.joints[f"shin.{side}"])
        with mb.bound_to(f"shin.{side}"):
            for t in (0.28, 0.5, 0.72):
                out = Vector((sign * 0.8, -0.6, 0)).normalized()
                _cassian_button(ctx, knee.lerp(ankle, t) + out * (0.0745 - 0.012 * t) * s, out, 0.0125)

    with mb.bound_to("head"):
        # ---- A frightened boy: brows up in the middle, a mouth that can't settle, freckles.
        _armada_hair(ctx)
        for sign in (1, -1):
            _cr_ear(ctx, sign)
        _armada_brows(ctx, (0.13, 0.118, 0.088), (0.134, 0.12, 0.086), 0.0115, "hair_brown")
        for sign in (1, -1) if hq else ():  # Round, frightened eyes, white all the way round. They cover the calm ones.
            mb.sphere(_at(ctx, sign * 0.077, -0.178, 0.028), (0.054 * s, 0.021 * s, 0.043 * s), 10, 5, "eye_white")
            mb.sphere(_at(ctx, sign * 0.073, -0.196, 0.028), (0.021 * s, 0.009 * s, 0.022 * s), 8, 3, "hair_brown")
            mb.sphere(_at(ctx, sign * 0.073, -0.203, 0.028), (0.0105 * s, 0.0045 * s, 0.0115 * s), 6, 3, "eye_dark")
            mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.026, -0.186, 0.045), (0.05, -0.187, 0.067), (0.082, -0.183, 0.073), (0.112, -0.169, 0.062), (0.131, -0.153, 0.042))], [0.004 * s, 0.006 * s, 0.006 * s, 0.006 * s, 0.004 * s], 3, "eye_dark")
        _armada_mouth(ctx, ((-0.04, -0.113, -0.121), (-0.02, -0.098, -0.123), (0.016, -0.095, -0.12), (0.043, -0.108, -0.117)), "skin_mid", 0.006)
        _armada_mouth(ctx, ((-0.028, -0.107, -0.115), (0.0, -0.101, -0.115), (0.03, -0.104, -0.112)), "eye_white", 0.011)
        if hq:
            for x, z in ((0.05, -0.028), (0.078, -0.04), (0.105, -0.022), (0.063, -0.058), (0.095, -0.062), (0.125, -0.045), (0.036, -0.05)):
                for sign in (1, -1):
                    at = _on_skull(ctx, sign * x, z + 0.006 * sign, 0.001)
                    with mb.xf(_scrap_facing(ctx, at, at - ctx.centre)):
                        mb.lathe([(0.0052, -0.004), (0.004, 0.0025)], 3, "skin_mid", smooth=False)

        # ---- The shako.
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4)):
            mb.lathe([(0.208, 0.158), (0.213, 0.196), (0.222, 0.245), (0.252, 0.408), (0.257, 0.433), (0.235, 0.445)] if hq else [(0.21, 0.158), (0.216, 0.2), (0.252, 0.398), (0.258, 0.438)], 14 if hq else 8, lambda i, _j: "gold" if i in ((0, 3) if hq else (0, 2)) else "faction_a", smooth=False, phase=-math.pi / 2)
            mb.path([(0, -0.222, 0.405), (0, -0.226, 0.47), (0, -0.226, 0.55), (0, -0.212, 0.63), (0, -0.188, 0.675)], [0.02, 0.038, 0.046, 0.033, 0.004], 7, "enamel") if hq else mb.path([(0, -0.215, 0.4), (0, -0.22, 0.54), (0, -0.19, 0.68)], [0.026, 0.052, 0.004], 4, "enamel")
        _armada_peak(ctx, 0.207, 0.174, 0.085, 0.006)
        out = Vector((0, -1, -0.17))
        with mb.xf(_scrap_facing(ctx, _at(ctx, 0, -0.236, 0.31), out)):
            if hq:
                k = 24
                mb.loft([[((r if j % 2 else r * 0.88) * math.sin(2 * math.pi * j / k), (r if j % 2 else r * 0.88) * math.cos(2 * math.pi * j / k), z) for j in range(k)] for r, z in ((0.062, -0.012), (0.06, 0.012), (0.034, 0.018))], "gem_red")
                mb.lathe([(0.036, 0.01), (0.034, 0.022), (0.022, 0.024)], 10, "gold_dark", smooth=False)
                mb.lathe([(0.023, 0.02), (0.016, 0.034)], 8, "gold", smooth=False)
                mb.lathe([(0.021, -0.01), (0.019, 0.012)], 8, "gold", smooth=False)
            else:
                mb.lathe([(0.074, -0.02), (0.066, 0.02)], 8, "gem_red", smooth=False)
                mb.lathe([(0.04, 0.01), (0.03, 0.04)], 5, "gold", smooth=False)
        if hq:  # The gold loop the cockade hangs from.
            with mb.xf(_scrap_facing(ctx, _at(ctx, 0, -0.248, 0.388), out) @ Matrix.Diagonal((1, 1.3, 1, 1))):
                mb.lathe([(0.026, -0.012), (0.023, 0.012)], 10, "gold", smooth=False)
                mb.lathe([(0.015, 0.005), (0.012, 0.018)], 8, "gem_red", smooth=False)

        # ---- Braided chin cords, from a boss at each temple down to the jaw.
        for sign in (1, -1):
            points = [_at(ctx, sign * 0.208, -0.05, 0.162)] + [_cr_skull(ctx, sign * az, z, 0.012) for az, z in ((66, 0.05), (56, -0.05), (37, -0.12), (0, -0.162))]
            _armada_cord(ctx, points, 0.0125 if hq else 0.018, 15)
            if hq:
                _cassian_button(ctx, _at(ctx, sign * 0.212, -0.052, 0.172), (sign, -0.25, 0), 0.02)


def armada_captain(ctx):
    """The Empire's officer class: forty-odd, chest out, looking down a great curled moustache. A wide peaked cap with
    the gold sunburst; a closed, knee-length coat with two rows of gold buttons, square fringed epaulettes, a braided
    aiguillette, medal ribbons, a gold sash and a scabbard."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    def p(x, y, z):
        return Vector((x, y, z)) * s

    # ---- The coat, padded at the chest.
    chest = [(0.24, 0.215, 1.045), (0.274, 0.236, 1.17), (0.298, 0.212, 1.27), (0.284, 0.17, 1.328), (0.125, 0.118, 1.394)]
    spine = [(0.228, 0.208, 0.9), (0.238, 0.213, 1.07), (0.228, 0.2, 1.12)]
    on = _armada_shell(ctx, "chest", chest if hq else [chest[0], (0.296, 0.236, 1.235), *chest[3:]], "faction_a")
    low = _armada_shell(ctx, "spine", spine, "faction_a")
    for bone, surface, spots in (("chest", on, ((27, 1.262), (24, 1.175), (21, 1.09))), ("spine", low, ((20, 1.02), (19, 0.96)))):
        with mb.bound_to(bone):
            for az, z in spots if hq else ((24, 1.215), (21, 1.1)) if bone == "chest" else ():
                for sign in (1, -1):
                    at, out = surface(sign * az, z, 0.004)
                    if hq:
                        _cassian_button(ctx, at, out, 0.02)
                    else:
                        with mb.xf(_scrap_facing(ctx, at, out)):
                            mb.box((0, 0, 0.008), (0.046, 0.046, 0.034), "gold")
    with mb.bound_to("hips"):
        skirt = [(0.226, 0.21, 0.93, 3, 178), (0.268, 0.256, 0.72, 5, 176), (0.305, 0.296, 0.5, 9, 173), (0.311, 0.302, 0.462, 9.5, 172.5)]
        for sign in (1, -1):
            edge = _cr_wrap(ctx, skirt, 8 if hq else 5, 0.016 if hq else 0.03, lambda i, _j: "gold" if i == 2 else "faction_a", "enamel", sign=sign, fit=False)
            if hq:
                mb.path([row[0] for row in edge], [0.009 * s] * 4, 3, "gold")
        # Gold sash, its buckle, and the scabbard slung at his left.
        band = lambda r, z: [p(r * 1.04 * math.sin(2 * math.pi * k / (16 if hq else 8)), -r * math.cos(2 * math.pi * k / (16 if hq else 8)), z) for k in range(16 if hq else 8)]
        mb.loft([band(0.232, 0.868), band(0.238, 0.882), band(0.238, 0.94), band(0.232, 0.954)] if hq else [band(0.238, 0.866), band(0.238, 0.954)], lambda i, _j: "gold" if i == 1 or not hq else "gold_dark")
        with mb.xf(_scrap_facing(ctx, p(0, -0.243, 0.911), (0, -1, 0))):
            mb.box((0, 0, 0), (0.1, 0.1, 0.03), "gold_dark", top_scale=0.86)
        if hq:
            _cassian_button(ctx, p(0, -0.262, 0.911), (0, -1, 0), 0.034)
        top, bottom = p(0.262, -0.02, 0.9), p(0.392, 0.24, 0.36)
        mb.tube(top, bottom, (0.026 if hq else 0.034) * s, 0.02 * s, sides=6 if hq else 3, color="cloth_black")
        if hq:
            for a, b in ((-0.02, 0.08), (0.88, 1.02)):
                mb.tube(top.lerp(bottom, a), top.lerp(bottom, b), 0.031 * s, 0.027 * s, sides=6, color="gold")

    # ---- Square gold epaulettes with a hanging fringe.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            up = Vector((sign * 0.3, 0, 1)).normalized()
            run = [(p(sign * x, 0, z), up) for x, z in ((0.128, 1.404), (0.336, 1.316))]
            _armada_strap(ctx, run, [0.058, 0.082], 0.03, "gold", "gold_dark", 0.014)
            if hq:
                _cassian_button(ctx, p(sign * 0.165, 0, 1.424), up, 0.018)
                for k in range(7):
                    y = -0.07 + 0.14 * k / 6
                    mb.tube(p(sign * 0.33, y, 1.32), p(sign * 0.344, y * 1.04, 1.235), 0.0135 * s, 0.011 * s, sides=3, color="gold" if k % 2 else "gold_dark")
            else:
                mb.box(p(sign * 0.336, 0, 1.276), (0.03 * s, 0.16 * s, 0.085 * s), "gold_dark")

        # ---- The aiguillette: plaited loops from his right shoulder to the second button.
        loops = ([(-56, 1.352), (-56, 1.26), (-49, 1.165), (-35, 1.13), (-25, 1.165), (-22, 1.25)], [(-46, 1.352), (-46, 1.28), (-39, 1.222), (-29, 1.215), (-22, 1.256)])
        for loop in loops if hq else (loops[0],):
            _armada_cord(ctx, [on(az, z, 0.014 if hq else 0.022)[0] for az, z in loop], 0.0145 if hq else 0.02, 18 if len(loop) == 6 else 14)
        # Medal ribbons on his left breast.
        at, out = on(43, 1.212, 0.004 if hq else 0.012)
        with mb.xf(_scrap_facing(ctx, at, (out.x, out.y, 0))):
            if hq:
                mb.box((0, 0, 0.0), (0.118, 0.066, 0.02), "cloth_black")
                for k, color in enumerate(("gem_red", "gold", "gem_blue", "cloth_green", "gem_red", "enamel")):
                    mb.box((-0.037 + 0.037 * (k % 3), 0.0145 - 0.029 * (k // 3), 0.01), (0.033, 0.025, 0.012), color)
            else:
                for k, color in enumerate(("gem_red", "gold", "cloth_green")):
                    mb.box((-0.04 + 0.04 * k, 0, 0), (0.04, 0.07, 0.03), color)
    _armada_collar(ctx, (0.142, 1.365), (0.188, 1.44), 9, "faction_a", "gold", "enamel", 0.022)
    if hq:
        with mb.bound_to("chest"):
            for sign in (1, -1):
                a = math.radians(sign * 33)
                with mb.xf(_scrap_facing(ctx, p(0.172 * math.sin(a), 0.006 - 0.172 * math.cos(a), 1.4), (math.sin(a), -math.cos(a), -0.5))):
                    mb.box((0, 0, 0), (0.066, 0.05, 0.016), "gold", top_scale=0.92)
                    mb.box((0, 0, 0.008), (0.05, 0.034, 0.012), "silver", top_scale=0.92)

    # ---- Gold-ringed cuffs and tall polished boots.
    _armada_cuffs(ctx, "lower_arm", [(0.066, 0.115), (0.079, 0.123), (0.075, 0.228)] if hq else [(0.084, 0.115), (0.082, 0.228)], "faction_a", ((0.0845, 0.122, 0.017), (0.083, 0.155, 0.013), (0.082, 0.18, 0.013)) if hq else ((0.098, 0.145, 0.04),))
    _armada_cuffs(ctx, "shin", [(0.09, -0.012), (0.106, -0.01), (0.094, 0.07)] if hq else [(0.115, -0.01), (0.1, 0.07)], "cloth_black")

    with mb.bound_to("head"):
        # ---- The face: heavy lids, one brow raised, a florid colour, and the moustache.
        _armada_hair(ctx)
        for sign in (1, -1):
            _cr_ear(ctx, sign)
        _armada_brows(ctx, (0.098, 0.122, 0.1), (0.076, 0.09, 0.09), 0.014, "hair_brown")
        for sign in (1, -1):
            curl = [(sign * 0.002, -0.213, -0.066, 0.014), (sign * 0.045, -0.218, -0.074, 0.025), (sign * 0.095, -0.205, -0.094, 0.02), (sign * 0.142, -0.182, -0.082, 0.0125), (sign * 0.166, -0.17, -0.048, 0.0095), (sign * 0.15, -0.182, -0.022, 0.008), (sign * 0.128, -0.192, -0.032, 0.004)]
            _cr_strand(ctx, curl if hq else [(x, y, z, r * 1.3) for x, y, z, r in (curl[i] for i in (0, 1, 2, 4, 5))], 11 if hq else 5, 0.02, "hair_brown")
        if hq:
            _armada_mouth(ctx, ((-0.036, -0.13, -0.137), (0.0, -0.122, -0.13), (0.036, -0.13, -0.137)), "skin_dark")
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.078, -0.174, 0.028), (0.046 * s, 0.017 * s, 0.027 * s), 8, 4, "eye_white")
                mb.sphere(_at(ctx, sign * 0.073, -0.187, 0.024), (0.019 * s, 0.0075 * s, 0.021 * s), 6, 3, "leather_dark")
                mb.sphere(_at(ctx, sign * 0.078, -0.172, 0.053), (0.062 * s, 0.0285 * s, 0.025 * s), 8, 4, ctx.hero.skin)
                mb.path([_at(ctx, sign * 0.03, -0.185, 0.033), _at(ctx, sign * 0.076, -0.1935, 0.0345), _at(ctx, sign * 0.128, -0.175, 0.03)], [0.006 * s] * 3, 3, "eye_dark")
                _armada_mouth(ctx, [(sign * x, a, b) for x, a, b in ((0.066, -0.026, -0.036), (0.086, -0.012, -0.05), (0.11, -0.012, -0.05), (0.128, -0.024, -0.04))], "skin_mid", 0.0035)

        # ---- The peaked cap: a wide crown, higher in front.
        n = 16 if hq else 8
        crown = [(0.208, 0.15, 0.0), (0.212, 0.194, 0.004), (0.288, 0.266, 0.056), (0.296, 0.282, 0.058), (0.282, 0.326, 0.064), (0.17, 0.344, 0.05)]
        crown = crown if hq else crown[:5]
        mb.loft([[_at(ctx, r * math.sin(a), 0.004 - r * math.cos(a), z + tilt * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))] for r, z, tilt in crown], lambda i, _j: "gold" if i == 2 else "faction_a", smooth=False)
        _armada_peak(ctx, 0.207, 0.168, 0.1, 0.012)
        rope = [(0.214 * math.sin(math.radians(az)), -0.214 * math.cos(math.radians(az)), 0.19) for az in ((-86, -58, -29, 0, 29, 58, 86) if hq else (-80, -40, 0, 40, 80))]
        _armada_cord(ctx, [_at(ctx, *v) for v in rope], 0.0145 if hq else 0.02, 17)
        for sign in (1, -1) if hq else ():
            _cassian_button(ctx, _at(ctx, sign * 0.216, -0.01, 0.188), (sign, 0, 0), 0.02)
        _armada_sunburst(ctx, _at(ctx, 0, -0.272, 0.277), (0, -1, -0.32), 0.07 if hq else 0.085, 1.25)


def armada_royal_guard(ctx):
    """The Empire's palace guard: the tallest and broadest of them, calm and stern. A silver morion with a great red fan
    of a crest; a ridged, gold-edged breastplate, lamed pauldrons, gauntlets and greaves; a blue tabard with the gold
    sunburst, and a blue cape falling in folds."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    def p(x, y, z):
        return Vector((x, y, z)) * s

    # ---- Breastplate, gold at the neck and waist, over a flared skirt of plates.
    chest = [(0.284, 0.226, 1.045), (0.33, 0.262, 1.15), (0.362, 0.246, 1.27), (0.27, 0.186, 1.348), (0.15, 0.142, 1.4)]
    on = _armada_shell(ctx, "chest", chest if hq else [chest[0], (0.35, 0.262, 1.2), chest[4]], "silver", 0.026)
    _armada_shell(ctx, "spine", [(0.274, 0.222, 0.93), (0.29, 0.236, 0.945), (0.288, 0.234, 0.982), (0.282, 0.226, 1.07), (0.272, 0.22, 1.12)] if hq else [(0.292, 0.24, 0.93), (0.29, 0.236, 0.985), (0.275, 0.222, 1.11)], lambda i, _az: "gold" if i < (2 if hq else 1) else "silver", 0.02)
    with mb.bound_to("chest"):
        n = 17 if hq else 9
        neck = [on(360 * k / (n - 1), 1.372 - 0.085 * max(0.0, math.cos(2 * math.pi * k / (n - 1))) ** 2, 0.004)[0] for k in range(n)]
        mb.path(neck, [(0.0135 if hq else 0.02) * s] * n, 4 if hq else 3, "gold")
    with mb.bound_to("hips"):
        n = 16 if hq else 8
        ring = lambda rx, ry, z: [p(rx * math.sin(2 * math.pi * k / n), -ry * math.cos(2 * math.pi * k / n), z) for k in range(n)]
        mb.loft([ring(*r) for r in ((0.29, 0.25, 0.94), (0.31, 0.27, 0.892), (0.3, 0.262, 0.89), (0.324, 0.284, 0.832), (0.326, 0.286, 0.818))] if hq else [ring(0.285, 0.25, 0.94), ring(0.325, 0.285, 0.82)], lambda i, _j: "gold" if i == 3 else "steel" if i == 1 else "silver")
        # The tabard, hanging clear of his stride, with the sunburst on it.
        cloth = [(0.31, 0.288, 0.925, -36, 36), (0.345, 0.32, 0.7, -37, 37), (0.37, 0.345, 0.44, -38, 38)]
        cloth = _cr_wrap(ctx, cloth, 7 if hq else 5, 0.018 if hq else 0.03, "faction_a", fit=False, hem=[0.0, -0.022, -0.045, -0.07, -0.045, -0.022, 0.0] if hq else [0.0, -0.035, -0.07, -0.035, 0.0])
        rim = [row[0] for row in cloth] + cloth[-1][1:-1] + [row[-1] for row in cloth[::-1]]
        mb.path(rim if hq else cloth[-1], [(0.014 if hq else 0.022) * s] * len(rim if hq else cloth[-1]), 3, "gold")
        _armada_sunburst(ctx, p(0, -0.342 if hq else -0.352, 0.655), (0, -1, -0.1), 0.098 if hq else 0.11, 1.15)

    # ---- The cape: deep folds from the shoulders to the calves, with a gold hem.
    with mb.bound_to("chest"):
        m, rings = 17 if hq else 7, []
        rows = [(0.28, 0.21, 1.372, 0.003), (0.362, 0.292, 1.25, 0.01), (0.385, 0.335, 0.86, 0.026), (0.425, 0.4, 0.38, 0.04), (0.43, 0.405, 0.335, 0.041)]
        for rx, ry, z, fold in rows if hq else [rows[i] for i in (0, 1, 3, 4)]:
            edge = []
            for wall in (0.0, 0.018 if hq else 0.026):
                row = []
                for k in range(m):
                    a = math.radians(98 + 164 * k / (m - 1))
                    r = fold * (1 if k % 2 else -1) * (1.0 if hq else 0.8) - wall
                    row.append(p((rx + r) * math.sin(a), -(ry + r) * math.cos(a), z))
                edge.append(row)
            rings.append(edge[0] + edge[1][::-1])
        mb.loft(rings, lambda i, _j: "gold" if i == len(rings) - 2 else "faction_a")

    # ---- Pauldrons: a silver dome and two lames, each rimmed in gold. They turn with the arm.
    k = 10 if hq else 6
    for side, sign in (("L", 1), ("R", -1)):
        arm = f"upper_arm.{side}"
        tilt = math.radians(50)
        axis = Vector((sign * math.cos(tilt), 0, math.sin(tilt)))
        dome = [(0.05, 0.132), (0.115, 0.104), (0.152, 0.045), (0.16, 0.0), (0.169, -0.004), (0.167, -0.024)] if hq else [(0.07, 0.13), (0.155, 0.05), (0.176, -0.002), (0.176, -0.03)]
        with mb.bound_to(arm):
            with mb.xf(Matrix.Translation(p(sign * 0.315, 0, 1.285)) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)):
                mb.lathe(dome, k, lambda i, _j: "gold" if i >= len(dome) - (3 if hq else 2) else "silver", smooth=False, phase=math.pi / k)
            with mb.xf(_scrap_along(ctx, arm)):
                for r, z in ((0.137, 0.1), (0.126, 0.158)) if hq else ((0.14, 0.12),):
                    lame = [(r - 0.02, z - 0.03), (r + 0.002, z + 0.03), (r + 0.007, z + 0.048)] if hq else [(r - 0.02, z - 0.03), (r, z + 0.035), (r, z + 0.065)]
                    mb.lathe(lame, k, lambda i, _j: "gold" if i >= len(lame) - 2 else "silver", smooth=False)
    _armada_collar(ctx, (0.15, 1.37), (0.205, 1.452), 22, "faction_a", "gold", "faction_a", 0.03)

    # ---- Gauntlets and greaves.
    _armada_cuffs(ctx, "lower_arm", [(0.074, 0.036), (0.108, 0.04), (0.092, 0.12), (0.078, 0.246)] if hq else [(0.12, 0.035), (0.09, 0.246)], "silver", ((0.113, 0.034, 0.02), (0.086, 0.231, 0.018)) if hq else ((0.13, 0.03, 0.034),))
    _armada_cuffs(ctx, "shin", [(0.095, 0.02), (0.112, 0.024), (0.115, 0.1), (0.092, 0.27)] if hq else [(0.128, 0.0), (0.108, 0.27)], "silver", ((0.12, 0.02, 0.022), (0.1, 0.256, 0.018)) if hq else ())

    with mb.bound_to("head"):
        # ---- A stern, level face.
        _armada_hair(ctx, -0.2, 0.96)
        if not hq:
            _armada_brows(ctx, (0.08, 0.09, 0.094), (0.08, 0.09, 0.094), 0.015, "hair_black")
        if hq:
            _armada_mouth(ctx, ((-0.042, -0.108, -0.113), (0.0, -0.105, -0.111), (0.042, -0.108, -0.113)), "leather_dark", 0.007)
            _armada_mouth(ctx, ((-0.034, -0.114, -0.119), (0.0, -0.113, -0.128), (0.034, -0.114, -0.119)), "wood_red", 0.007)
        else:
            _armada_mouth(ctx, ((-0.034, -0.108, -0.119), (0.034, -0.108, -0.119)), "wood_red", 0.004)

        # ---- The morion: a round bowl, and a brim swept up to a point before and behind, clear of his brows.
        n = 16 if hq else 8
        turn = [2 * math.pi * k / n for k in range(n)]
        base_z = lambda a: 0.095 + 0.045 * math.cos(a) ** 2
        bowl = [(0.212, 0.0, 0.0), (0.217, 0.028, 0.0), (0.206, 0.215, 1.0), (0.158, 0.287, 1.0), (0.07, 0.33, 1.0)] if hq else [(0.214, 0.0, 0.0), (0.205, 0.215, 1.0), (0.09, 0.325, 1.0)]
        mb.loft([[_at(ctx, r * math.sin(a), 0.004 - r * 1.04 * math.cos(a), z if fixed else base_z(a) + z) for a in turn] for r, z, fixed in bowl], lambda i, _j: "gold" if hq and i == 0 else "silver", smooth=False)
        brim, tips = [], []
        for a in turn + turn[:1]:
            c = abs(math.cos(a))
            r, z = 0.258 + 0.125 * c ** 4, 0.052 + 0.158 * c ** 2.5
            brim.append([_at(ctx, q * math.sin(a), 0.004 - q * math.cos(a), h) for q, h in ((0.205, base_z(a) + 0.014), (r, z + 0.006), (r, z - 0.006), (0.205, base_z(a) - 0.008))])
            tips.append(_at(ctx, r * math.sin(a), 0.004 - r * math.cos(a), z))
        mb.loft(brim, lambda _i, j: "silver" if j == 0 else "steel")
        mb.path(tips, [(0.0095 if hq else 0.015) * s] * len(tips), 3, "gold")
        def fin(stations, color):
            """A blade along the middle of the helmet: (angle up from the front, inner, outer radius, inner, outer half-thickness)."""
            rings = []
            for angle, r0, r1, t0, t1 in stations:
                a = math.radians(angle)
                rings.append([_at(ctx, x, -math.cos(a) * r, 0.1 + math.sin(a) * r) for x, r in ((t0, r0), (t1, r1), (-t1, r1), (-t0, r0))])
            mb.loft(rings, color)
        m = 16 if hq else 6
        crest = []
        for k in range(m):
            t = k / (m - 1)
            far = 0.35 + 0.135 * math.sin(math.pi * (0.1 + 0.78 * t)) + (0.014 if k % 2 else -0.014) * hq
            crest.append((44 + 120 * t, 0.2, far, 0.042 if hq else 0.046, 0.026 if hq else 0.036))
        fin(crest, lambda i, _j: "velvet" if hq and i % 3 == 2 else "gem_red")
        if hq:
            fin([(a, 0.19, r, 0.058, 0.049) for a, r in ((36, 0.235), (48, 0.268), (75, 0.268), (100, 0.266), (125, 0.262), (150, 0.258), (168, 0.235))], "silver")

        # Cheek guards, edged in gold, in front of the ears.
        for sign in (1, -1):
            columns = [[(60, 0.12), (61, 0.0), (55, -0.09), (47, -0.142)], [(80, 0.1), (80, 0.0), (74, -0.09), (62, -0.156)], [(104, 0.09), (102, 0.0), (94, -0.085), (78, -0.158)]]
            columns = columns if hq else [[c[0], c[1], c[3]] for c in columns[::2]]
            sheet = [[_cr_skull(ctx, sign * az, z, (0.02 if hq else 0.028) + 0.0006 * max(0, az - 60)) for az, z in c] for c in columns]
            _cr_sheet(ctx, sheet, "silver", 0.03)
            if hq:
                mb.path(sheet[0] + [sheet[1][-1]] + sheet[2][::-1], [0.0085 * s] * 9, 3, "gold")


FEATURES = {f.__name__: f for f in (
    armada_conscript, armada_captain, armada_royal_guard,
    drill_commodore, old_helmsman, core_keeper, gale_gunner, free_fleet_flyer, sky_duelist, syndicate_lord, scrap_captain, vane_deckhand, vane_captain, vane_king, ship_surgeon, master_gunner, stormcaller_trainee, big_guns, bosun_build, morrow_finery, royal_wind_reader, prison_warden, assassin_gear, sorcerer_amulet, sorcerer_hood, sorcerer_cowl, sorcerer_face, sorcerer_robe, sorcerer_sleeves, hair_cap, hair_wild, hair_long, hair_braid, hair_ponytail, hair_slick, hair_side_shave, hair_multicolor_corsair, hair_gray_sides,
    beard_full, goatee, moustache, eyepatch, scar, spectacles, goggles_up, face_mask, hood, bandana, tricorn,
    bicorne, shako, morion, hat_officer, long_coat, short_jacket, cuirass, pauldrons, epaulettes,
    cape, sash, cross_belt, bandolier, apron, tool_belt, tabard, keyring, medals, gold_buttons, high_collar,
    scarf, grapple_gauntlet, iron_arm, chain_wrap, dagger_sheaths, navigator_case, tool_harness, ear_guards,
    torn_shoulder, skeleton_pirate, cocked_tricorn, bomb_suit, hood_drawn, may_soldier, gimble_raider,
    cassian_unleashed, exchequer_vaelen, regulator_brask, marshal_vance, emperor_sovereign, emperor_ascendant, rue_forager,
    rachit_artificer, rachit_noble, rachit_swordsman, seraphyne_star_knight,
    seraphyne_technologist, seraphyne_bioengineer,
    draven_hunter, tessa_sharpshooter, old_maren, veyra_mentor, lt_sera, subject_zero, marquis_orlov, scrap_bruiser,
    scrap_hand, scrap_gunner, syndicate_hand, syndicate_gunner, syndicate_brute,
    roxanne_lancer, cassian_captain, krag_anchorlord, vesper_twin, vex_twin,
)}


CAST = {
    # The hero, kept neutral so any player sees themselves. Warm and scrappy, the only big red accent
    # in the crew so they are always findable in a busy deck brawl.
    # The player, from the newVane reference: golden-brown hair, hazel-green eyes, a crooked half-smile and the
    # only red bandana in the sky. One body, three acts of clothes (see vane_deckhand, vane_captain, vane_king).
    "Vane": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_mid", brow_color="hair_brown", iris="toxic_dark", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="leather", sleeve="navy", forearm="skin_mid", glove="leather", width=0.96, girth=0.88, arm_bulk=0.95, leg_bulk=1.02, features=[
        ("vane_deckhand",),
    ]),
    "VaneCaptain": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light", brow_color="hair_brown", iris="toxic_dark", top="cloth_black", legs="rock_dark", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="leather_dark", width=0.96, girth=0.88, arm_bulk=0.95, features=[
        ("vane_captain",),
    ]),
    "VaneKing": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="wood_light", brow_color="hair_brown", iris="toxic_dark", top="enamel", legs="enamel", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="enamel", width=0.96, girth=0.88, arm_bulk=0.95, features=[
        ("vane_king",),
    ]),
    "CassianPirate": Hero(skin="skin_mid", hair="hair_gray", iris="gem_blue", top="faction_b", legs="cloth_black", sleeve="velvet", scale=1.06, width=1.05, arm_bulk=1.2, brow_weight=1.7, brow_arch=0.008, nose=1.2, mouth=False, features=[
        ("cassian_captain",),
    ]),
    "CassianAdmiral": Hero(skin="skin_light", hair="hair_gray", top="navy", legs="enamel", sleeve="enamel", glove="enamel", scale=1.06, width=1.05, brow=2, features=[
        ("hair_cap",), ("beard_full", 0.2), ("scar",), ("long_coat", "enamel", "navy"), ("epaulettes", "gold"), ("medals",), ("gold_buttons",), ("high_collar", "gold"), ("cape", "velvet", 0.26), ("bicorne", "navy", "gold"),
    ]),
    "CassianUnleashed": Hero(
        skin="skin_mid", hair="hair_white", brow_color="hair_gray",
        top="cloth_white", legs="cloth_white", boots="leather_dark", belt="navy",
        sleeve="cloth_white", forearm="cloth_white", glove="enamel",
        scale=1.10, width=1.12, girth=1.06, arm_bulk=1.14, leg_bulk=1.08,
        brow=3, iris="gem_blue", eye_scale=1.06, mouth=False,
        features=[("cassian_unleashed",)],
    ),
    "Morrow": Hero(mouth=False, skin="skin_mid", hair="hair_black", top="gold_dark", legs="cloth_brown", boots="leather_dark", belt="leather", sleeve="faction_a", forearm="faction_a", glove="leather_dark", scale=1.05, width=0.88, girth=0.84, brow=0, iris="eye_dark", features=[
        ("hair_cap",), ("morrow_finery",),
    ]),
    "Rook": Hero(skin="skin_dark", hair="hair_black", top="skin_dark", legs="navy", sleeve="skin_dark", forearm="skin_dark", scale=1.12, width=1.32, girth=1.28, arm_bulk=1.3, leg_bulk=1.2, mouth=False, iris="leather", brow_weight=0.05, eye_scale=0.86, nose=1.15, features=[
        ("rook_head",), ("big_guns",), ("rook_vest",),
    ]),
    "Lyra": Hero(skin="skin_mid", hair="hair_brown", top="enamel", legs="enamel", boots="leather_dark", belt="gold", sleeve="enamel", width=0.86, girth=0.82, mouth=False, lq_iris=False, brow_color="hair_brown", brow_weight=1.05, brow_arch=0.013, iris="leather", eye_scale=1.1, lash_arch=0.014, nose=0.85, features=[
        ("royal_wind_reader",),
    ]),
    "Sable": Hero(mouth=False, skin="skin_light", hair="hair_black", top="faction_a", legs="cloth_black", boots="cloth_black", belt="leather", sleeve="faction_a", forearm="faction_a", glove="cloth_black", scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=0, iris="silver", features=[
        ("sorcerer_hood", "cloth_black", "faction_a"), ("assassin_gear",),
    ]),
    # Sable for her Dagger Dance: the hood drawn down over her face, the face gone dark, the eyes burning red.
    "SableHooded": Hero(mouth=False, skin="abyss", hair="hair_black", brow_color="abyss", top="faction_a", legs="cloth_black", boots="cloth_black", belt="leather", sleeve="faction_a", forearm="faction_a", glove="cloth_black", scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=2, iris="ember", sclera="abyss", eye_scale=1.15, features=[
        ("sorcerer_hood", "cloth_black", "cloth_black"), ("assassin_gear",), ("hood_drawn",),
    ]),
    "Brill": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="rock", brow_color="rock_dark", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="leather", sleeve="navy", forearm="skin_mid", scale=0.95, width=1.3, girth=1.38, arm_bulk=1.25, leg_bulk=1.25, brow=0, brow_weight=1.5, brow_arch=0.012, nose=1.2, iris="leather_dark", lash_arch=0.012, features=[
        ("bosun_build",),
    ]),
    # The trainee stormcaller: small and wiry, with a grin, a blue streak in his brown hair and a flying jacket hung
    # with gear that sparks.
    "Ivo": Hero(mouth=False, skin="skin_light", hair="hair_brown", top="canvas_dark", legs="cloth_black", boots="leather_dark", belt="leather", sleeve="leather", forearm="leather", glove="leather_dark", scale=0.92, width=0.82, girth=0.78, arm_bulk=1.08, leg_bulk=1.12, brow_weight=0.05, iris="gem_blue", eye_scale=1.15, features=[
        ("stormcaller_trainee",),
    ]),
    # The pressed master gunner: broad, heavily muscled and still as a loaded gun. Cropped hair, black brows and
    # gray stubble, his tally of days inked on his skull, and a chestful of brass shells on a khaki gunner's jacket.
    "Hask": Hero(mouth=False, lq_iris=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", top="cloth_brown", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_brown", forearm="skin_mid", scale=1.06, width=1.22, girth=1.12, arm_bulk=1.35, leg_bulk=1.12, brow=2, brow_weight=1.35, iris="eye_dark", features=[
        ("master_gunner",),
    ]),
    # The gaunt ship's surgeon: tall, skeletal and corpse-pale in a charcoal coat and a bloody canvas apron, with a
    # sutured smile, one milky eye and one that examines you like a specimen.
    "Wren": Hero(mouth=False, lq_iris=False, skin="canvas", hair="canvas_dark", brow_color="rock_dark", top="iron", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="iron", forearm="iron", scale=1.1, width=0.86, girth=0.76, arm_bulk=0.72, leg_bulk=0.85, brow=0, brow_weight=0.55, brow_arch=0.014, nose=0.8, iris="eye_dark", blind_eye=-1, head_shape=(0.86, 0.95, 1.14), features=[
        ("ship_surgeon",),
    ]),
    # The bellowing Scrap-brig rival: a barrel of bravado on short legs, mutton chops, a gold tooth and a hat
    # far too big for him, already leaning towards the exit.
    "Gorse": Hero(mouth=False, skin="skin_light", hair="hair_red", iris="amber", top="leather", legs="rock_dark", boots="leather_dark", belt="leather", sleeve="canvas_dark", forearm="canvas_dark", scale=0.95, width=1.22, girth=1.3, arm_bulk=1.1, leg_bulk=1.15, brow=-1, brow_weight=0.05, features=[
        ("scrap_captain",),
    ]),
    # The pinched Syndicate toll-lord: tall, brittle-thin and powdered white, monocled, already eyeing the exit.
    "Ashgrave": Hero(mouth=False, skin="enamel", hair="hair_gray", brow_color="hair_black", iris="faction_a", top="cloth_white", legs="faction_c", boots="cloth_white", belt="faction_c", sleeve="faction_a", forearm="faction_a", glove="enamel", scale=1.1, width=0.8, girth=0.74, arm_bulk=0.7, leg_bulk=0.8, brow=-1, features=[
        ("syndicate_lord",),
    ]),
    # The untouchable sky-lounge duelist: statuesque and heavy-lidded, chin up, wine-dark coiffure towering.
    "Thrace": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="velvet", brow_color="velvet", brow=1, brow_weight=0.72, brow_arch=0.014, iris="glass", eye_scale=1.06, lash_arch=0.008, nose=0.85, top="silver", legs="cloth_black", boots="cloth_black", belt="cloth_black", sleeve="velvet", forearm="cloth_black", glove="cloth_black", scale=1.06, width=0.88, girth=0.8, arm_bulk=0.8, leg_bulk=0.92, features=[
        ("sky_duelist",),
    ]),
    # The joyful free-fleet wingmate: compact and quick, all grin, goggles up and patched twice over.
    "Ria": Hero(mouth=False, skin="skin_mid", hair="hair_black", iris="amber", top="hair_red", legs="canvas_dark", boots="leather_dark", belt="leather", sleeve="hair_red", forearm="skin_mid", glove="leather_dark", scale=0.94, width=0.92, girth=0.86, arm_bulk=0.9, leg_bulk=0.95, features=[
        ("free_fleet_flyer",),
    ]),
    # The laughing master gunner of the old crew: curly copper-red hair, brass goggles pushed up, buckled leather vest over a cream work shirt.
    "Mirren": Hero(
        mouth=False, lq_iris=False, skin="skin_light", hair="hair_red", brow_color="wood_red",
        iris="leather", eye_scale=1.16, brow=0, brow_weight=0.85, brow_arch=0.018, nose=0.82, lash_arch=0.016,
        top="canvas", legs="rock_dark", boots="leather_dark", belt="leather_dark",
        sleeve="canvas", forearm="skin_light",
        scale=0.97, width=0.92, girth=0.88, arm_bulk=0.90, leg_bulk=0.94,
        features=[("gale_gunner",)],
    ),
    # The weary keeper of the Lift-Core: solid and heavy-lidded, sleeves rolled up.
    "Odessa": Hero(mouth=False, skin="skin_dark", hair="hair_gray", brow_color="hair_gray", iris="leather_dark", top="canvas_dark", legs="cloth_brown", boots="leather_dark", belt="leather_dark", sleeve="canvas_dark", forearm="skin_dark", glove="leather", scale=1.0, width=1.12, girth=1.14, arm_bulk=1.05, leg_bulk=1.15, brow_weight=0.05, features=[
        ("core_keeper",),
    ]),
    # The old helmsman who doesn't trust luck: tall and rangy, a white handlebar moustache under a blue sou'wester.
    "Tobin": Hero(mouth=False, skin="skin_light", hair="hair_gray", iris="steel", top="canvas", legs="rock_dark", boots="leather_dark", belt="leather", sleeve="navy", forearm="navy", scale=1.08, width=0.95, girth=0.9, arm_bulk=1.1, leg_bulk=0.95, brow_weight=0.05, features=[
        ("old_helmsman",),
    ]),
    "Thorne": Hero(mouth=False, lq_iris=False, skin="hair_gray", hair="hair_black", brow_color="hair_gray", top="cloth_black", legs="faction_c", boots="cloth_black", belt="leather_dark", sleeve="cloth_black", scale=1.06, brow=0, brow_weight=0.05, nose=0.3, eye_scale=1.05, iris="faction_b", sclera="glass", head_shape=(0.93, 0.98, 1.07), features=[
        ("sorcerer_robe",), ("sorcerer_sleeves",), ("sorcerer_amulet",), ("sorcerer_face",), ("sorcerer_cowl",),
    ]),
    # Rook in his fireproof bomb suit, for his Bomb Charge. His own build, every inch of it silver.
    "RookBombSuit": Hero(skin="skin_dark", hair="hair_black", top="silver", legs="silver", boots="silver", belt="iron_light", sleeve="silver", forearm="silver", glove="silver", scale=1.12, width=1.32, girth=1.28, arm_bulk=1.3, leg_bulk=1.2, iris="eye_dark", mouth=False, features=[
        ("bomb_suit",),
    ]),
    # Dr. Thorne's Necromancy raises three of these: long-dead pirates in their old coats and tricorns,
    # eyes lit green, cutlasses in hand.
    "SkeletonPirate": Hero(body="skeleton", skin="parchment", hair="hair_black", iris="faction_b", top="velvet", legs="cloth_black", boots="parchment", belt="leather_dark", width=0.94, features=[
        ("skeleton_pirate", "velvet", "gold_dark"), ("cocked_tricorn",),
    ]),
    "Krag": Hero(mouth=False, skin="skin_mid", hair="hair_red", top="leather_dark", legs="cloth_brown", boots="iron", sleeve="skin_mid", scale=1.2, width=1.42, girth=1.55, brow=2, brow_weight=0.05, nose=1.4, features=[
        ("iron_arm", "L"), ("krag_anchorlord",),
    ]),
    "Vex": Hero(mouth=False, skin="skin_light", hair="hair_white", iris="faction_a", top="faction_a", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="faction_a", forearm="faction_a", glove="faction_c", width=0.9, girth=0.86, brow=1, brow_weight=0.05, eye_scale=1.04, nose=0.85, features=[
        ("vex_twin",),
    ]),
    "Vesper": Hero(mouth=False, skin="skin_light", hair="hair_black", iris="liftstone_dark", top="liftstone_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="storm_dark", forearm="storm_dark", glove="cloth_black", width=0.9, girth=0.86, brow=1, brow_weight=0.05, eye_scale=1.02, nose=0.8, features=[
        ("vesper_twin",),
    ]),
    "Roxanne": Hero(skin="skin_light", hair="hair_black", iris="amber", top="storm_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="storm_dark", glove="leather_dark", width=0.85, girth=0.85, brow_weight=1.15, brow_arch=0.012, eye_scale=1.1, nose=0.85, mouth=False, features=[
        ("roxanne_lancer",),
    ]),
    "May": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_black", iris="hair_brown", eye_scale=1.06, lash_arch=0.013, nose=0.72, brow_color="hair_black", brow_weight=0.62, brow_arch=0.008, top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="leather_dark", glove="cloth_black", width=0.88, girth=0.86, arm_bulk=0.98, features=[
        ("may_soldier",),
    ]),
    # Gimble: the small pirate invader who leads the third assault glider boarding wave in Act III.
    # Diminutive, wiry, fierce, wearing a cocked tricorn, eyepatch, scar, cross-belt and boarding daggers.
    "Gimble": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_red", brow_color="wood_red", brow_weight=1.15, iris="amber", eye_scale=1.08, nose=0.95, top="rock_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="rock_dark", forearm="skin_light", scale=0.78, width=0.88, girth=0.85, arm_bulk=0.92, leg_bulk=0.90, brow=2, features=[
        ("gimble_raider",),
    ]),
    "Malakor": Hero(mouth=False, skin="skin_mid", hair="hair_black", top="iron", legs="iron", boots="iron", sleeve="iron_light", forearm="iron", glove="iron", scale=1.26, width=1.34, girth=1.4, features=[
        ("prison_warden",),
    ]),
    # The Empire's uniforms: same blue, gold and sunburst. The soldier also serves the Warden faction, so his cloth is all faction colours.
    "ArmadaSoldier": Hero(mouth=False, skin="skin_light", hair="hair_brown", brow_color="skin_light", brow_weight=0.1, iris="hair_brown", eye_scale=0.8, nose=0.85, top="faction_a", legs="enamel", boots="cloth_black", belt="leather_dark", sleeve="faction_a", glove="enamel", scale=0.97, width=0.9, girth=0.9, arm_bulk=1.08, features=[
        ("armada_conscript",),
    ]),
    "ArmadaOfficer": Hero(mouth=False, skin="skin_light", hair="hair_brown", brow_color="skin_light", brow_weight=0.1, iris="hair_brown", eye_scale=0.75, nose=1.15, top="faction_a", legs="enamel", boots="cloth_black", belt="gold_dark", sleeve="faction_a", glove="enamel", scale=1.02, features=[
        ("armada_captain",),
    ]),
    # Commodore Hale: the drill-book officer who court-martialled Rook. Tall, rake-thin and rigid, grey mutton chops,
    # the red drill book always clamped under his arm.
    "Hale": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_gray", brow_color="hair_gray", brow_weight=0.05, iris="steel", eye_scale=1.02, nose=1.15, top="navy", legs="enamel", boots="cloth_black", belt="gold_dark", sleeve="navy", glove="enamel", scale=1.08, width=0.88, girth=0.86, arm_bulk=0.9, leg_bulk=0.9, brow=2, features=[
        ("drill_commodore",),
    ]),
    "RoyalGuard": Hero(mouth=False, skin="skin_dark", hair="hair_black", brow=1, brow_weight=1.25, iris="leather_dark", nose=1.1, top="silver", legs="faction_a", boots="cloth_black", belt="gold", sleeve="faction_a", glove="silver", scale=1.09, width=1.16, girth=1.1, arm_bulk=1.05, features=[
        ("armada_royal_guard",),
    ]),
    "ExchequerVaelen": Hero(mouth=False, skin="skin_light", hair="hair_gray", brow_color="hair_black", iris="amber", top="velvet", legs="cloth_black", boots="cloth_black", belt="gold", sleeve="velvet", forearm="velvet", glove="enamel", scale=1.06, width=0.86, girth=0.82, arm_bulk=0.82, leg_bulk=0.86, brow=1, features=[
        ("exchequer_vaelen",),
    ]),
    # Regulator Brask, Odessa's old jailer: portly, ginger, and pleased with himself.
    "Brask": Hero(mouth=False, skin="skin_light", hair="hair_red", brow_color="hair_red", iris="steel", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="leather", scale=0.98, width=1.1, girth=1.25, arm_bulk=1.02, leg_bulk=0.98, brow=1, features=[
        ("regulator_brask",),
    ]),
    "MarshalVance": Hero(skin="skin_light", hair="hair_white", brow_color="hair_white", brow_weight=0.7, iris="gem_blue", top="cloth_white", legs="cloth_white", boots="cloth_white", belt="gold", sleeve="cloth_white", forearm="cloth_white", glove="gold", scale=1.03, width=0.94, girth=0.9, arm_bulk=0.94, leg_bulk=0.96, brow=2, features=[
        ("marshal_vance",),
    ]),
    "Emperor": Hero(mouth=False, lq_iris=False, skin="skin_light", hair="hair_white", brow_color="hair_gray", brow_weight=1.25, brow_arch=0.008, iris="steel", eye_scale=1.03, nose=1.12, top="enamel", legs="enamel", boots="gold", belt="gold", sleeve="enamel", forearm="enamel", glove="enamel", scale=1.10, width=1.06, girth=1.02, arm_bulk=1.04, leg_bulk=1.04, brow=2, features=[
        ("emperor_sovereign",),
    ]),
    "EmperorAscendant": Hero(mouth=False, skin="skin_light", hair="hair_white", brow_color="hair_white", sclera="lamp", iris="lamp", top="cloth_white", legs="cloth_white", boots="gold", belt="gold", sleeve="cloth_white", forearm="cloth_white", glove="gold", scale=1.65, width=1.24, girth=1.18, arm_bulk=1.24, leg_bulk=1.16, brow=3, eye_scale=1.0, features=[
        ("emperor_ascendant",),
    ]),
    # Tiny plump sage-green gnome herbalist: noticeably shorter and stockier than every other ally.
    "Rue": Hero(
        mouth=False, skin="faction_a", hair="hair_brown", brow_color="hair_black",
        top="canvas", legs="parchment", boots="leather", belt="faction_b",
        sleeve="canvas", forearm="canvas",
        scale=0.52, width=1.16, girth=1.26, arm_bulk=0.96, leg_bulk=1.04,
        brow=-1, iris="hair_brown", eye_scale=1.22,
        features=[("rue_forager",)],
    ),
    # Rachit, the artificer: crimson-and-gold brocade, brass goggles up, a lightning tank on his back.
    "Rachit": Hero(
        mouth=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", iris="leather",
        top="faction_a", legs="cloth_black", boots="leather_dark", belt="leather",
        sleeve="faction_a", forearm="faction_a",
        scale=1.02, width=1.0, girth=0.96, arm_bulk=1.0, leg_bulk=1.0,
        brow=1, brow_weight=1.2,
        features=[("rachit_artificer",)],
    ),
    # Rachit's alternate styles, from the RachitNoble and RachitSwordsman portraits.
    "RachitNoble": Hero(
        mouth=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", iris="leather",
        top="faction_a", legs="cloth_black", boots="leather_dark", belt="leather_dark",
        sleeve="faction_a", forearm="faction_a",
        scale=1.02, width=1.0, girth=0.96, arm_bulk=1.0, leg_bulk=1.0,
        brow=1, brow_weight=1.2,
        features=[("rachit_noble",)],
    ),
    "RachitSwordsman": Hero(
        mouth=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", iris="leather",
        top="cloth_blue", legs="cloth_black", boots="leather_dark", belt="leather",
        sleeve="cloth_blue", forearm="canvas",
        scale=1.02, width=1.0, girth=0.96, arm_bulk=1.0, leg_bulk=1.0,
        brow=2, brow_weight=1.2,
        features=[("rachit_swordsman",)],
    ),
    # Seraphyne, the star knight: night-violet star robe, flared silver-piped collar, steel pauldrons.
    "Seraphyne": Hero(
        mouth=False, skin="skin_dark", hair="hair_black", brow_color="hair_black", iris="leather",
        top="faction_a", legs="faction_c", boots="iron", belt="silver",
        sleeve="faction_a", forearm="faction_a", glove="cloth_black",
        scale=1.03, width=0.86, girth=0.82, arm_bulk=0.84, leg_bulk=0.92,
        brow=0, brow_weight=0.8, brow_arch=0.012,
        features=[("seraphyne_star_knight",)],
    ),
    # Seraphyne's styles: the same woman, from the SeraphyneTechnologist and SeraphyneBioengineer portraits.
    "SeraphyneTechnologist": Hero(
        mouth=False, skin="skin_dark", hair="hair_black", brow_color="hair_black", iris="leather",
        top="cloth_white", legs="cloth_white", boots="iron_light", belt="silver",
        sleeve="cloth_white", forearm="cloth_white", glove="skin_dark",
        scale=1.03, width=0.86, girth=0.82, arm_bulk=0.84, leg_bulk=0.92,
        brow=0, brow_weight=0.8, brow_arch=0.012,
        features=[("seraphyne_technologist",)],
    ),
    "SeraphyneBioengineer": Hero(
        mouth=False, skin="skin_dark", hair="hair_black", brow_color="hair_black", iris="leather",
        top="faction_a", legs="faction_c", boots="faction_c", belt="silver",
        sleeve="faction_a", forearm="faction_a", glove="faction_c",
        scale=1.03, width=0.86, girth=0.82, arm_bulk=0.84, leg_bulk=0.92,
        brow=0, brow_weight=0.8, brow_arch=0.012,
        features=[("seraphyne_bioengineer",)],
    ),
    "Draven": Hero(
        mouth=False, skin="skin_mid", hair="hair_black", brow_color="hair_black", iris="steel",
        top="iron", legs="cloth_black", boots="leather_dark", belt="leather_dark",
        sleeve="iron", forearm="iron", glove="leather_dark",
        scale=1.04, width=0.98, girth=0.92, arm_bulk=0.98, brow=2,
        features=[("draven_hunter",)],
    ),
    "Tessa": Hero(
        mouth=False, skin="skin_light", hair="wood_red", brow_color="hair_brown", iris="amber",
        top="iron", legs="cloth_black", boots="leather_dark", belt="leather_dark",
        sleeve="iron", forearm="skin_light", glove="leather_dark",
        scale=0.97, width=0.84, girth=0.82, arm_bulk=0.84, leg_bulk=0.90, brow=1,
        features=[("tessa_sharpshooter",)],
    ),
    "OldMaren": Hero(
        mouth=False, skin="skin_mid", hair="hair_gray", brow_color="hair_gray", iris="amber",
        top="canvas_dark", legs="cloth_brown", boots="leather_dark", belt="leather",
        sleeve="canvas_dark", forearm="canvas_dark", glove="leather_dark",
        scale=0.95, width=1.06, girth=1.08, arm_bulk=1.04, brow=1,
        features=[("old_maren",)],
    ),
    "Veyra": Hero(
        mouth=False, skin="skin_light", hair="hair_black", brow_color="hair_black", iris="gem_red",
        top="cloth_black", legs="cloth_black", boots="cloth_black", belt="gold_dark",
        sleeve="cloth_black", forearm="cloth_black", glove="cloth_black",
        scale=1.02, width=0.82, girth=0.80, arm_bulk=0.82, brow=2,
        features=[("veyra_mentor",)],
    ),
    "LtSera": Hero(
        mouth=False, skin="skin_mid", hair="hair_brown", brow_color="hair_brown", iris="steel",
        top="navy", legs="cloth_black", boots="leather_dark", belt="leather_dark",
        sleeve="navy", forearm="iron_light", glove="leather_dark",
        scale=0.98, width=0.92, girth=0.88, arm_bulk=0.94, brow=-1,
        features=[("lt_sera",)],
    ),
    "SubjectZero": Hero(
        mouth=False, skin="enamel", hair="hair_white", brow_color="hair_gray", iris="lightning",
        top="iron", legs="cloth_black", boots="iron", belt="brass",
        sleeve="iron", forearm="abyss", glove="iron",
        scale=1.08, width=1.04, girth=0.96, arm_bulk=1.02, brow=3,
        features=[("subject_zero",)],
    ),
    "MarquisOrlov": Hero(
        mouth=False, skin="enamel", hair="hair_gray", brow_color="hair_gray", iris="amber",
        top="velvet", legs="cloth_white", boots="cloth_black", belt="gold",
        sleeve="velvet", forearm="velvet", glove="cloth_white",
        scale=1.04, width=1.06, girth=1.14, arm_bulk=0.92, brow=-1,
        features=[("marquis_orlov",)],
    ),
    # The Scrap-Winds' heavy, met in numbers on boarding decks: a wall of a man in furnace plate, one arm cased in pipe.
    "ScrapBruiser": Hero(
        skin="skin_light", hair="hair_black", top="leather_dark", legs="cloth_brown", boots="leather_dark", belt="leather_dark", sleeve="skin_light",
        scale=1.28, width=1.45, girth=1.4, arm_bulk=1.0, leg_bulk=1.12, brow=3, brow_weight=0.8, mouth=False,
        features=[("scrap_bruiser",)],
    ),
    # His crew, met several at a time: a looter with a cutlass and a sack, and a gunner with a powder drum on her back.
    "ScrapHand": Hero(
        skin="skin_light", hair="hair_blond", top="faction_b", legs="cloth_brown", boots="leather_dark", belt="rope", forearm="skin_light",
        width=0.92, girth=0.9, brow=1, brow_color="hair_brown", brow_arch=0.012, mouth=False,
        features=[("scrap_hand",)],
    ),
    # The same man at the end of the war, in no mood to grin (only the dawn cutscene uses him).
    "ScrapHandGrim": Hero(
        skin="skin_light", hair="hair_blond", top="faction_b", legs="cloth_brown", boots="leather_dark", belt="rope", forearm="skin_light",
        width=0.92, girth=0.9, brow=0, brow_color="hair_brown", brow_weight=1.25, mouth=False,
        features=[("scrap_hand", True)],
    ),
    "ScrapGunner": Hero(
        skin="skin_mid", hair="hair_red", top="leather", legs="rock_dark", boots="leather_dark", belt="leather_dark", sleeve="skin_mid",
        scale=0.97, width=1.04, girth=1.2, arm_bulk=0.95, leg_bulk=1.1, brow=1, brow_weight=0.75, nose=0.85, mouth=False,
        features=[("scrap_gunner",)],
    ),
    # The Corsair Syndicate's hired crew, sleek where the Scrap-Winds are ragged: a hooded blade and a hatted shooter.
    "SyndicateHand": Hero(
        skin="skin_mid", hair="hair_black", top="faction_c", legs="storm", boots="cloth_black", belt="faction_a", glove="storm_dark",
        width=0.9, girth=0.88, brow=2, brow_weight=0.8, nose=0.6, iris="faction_b", mouth=False,
        features=[("syndicate_hand",)],
    ),
    "SyndicateGunner": Hero(
        skin="skin_light", hair="hair_brown", top="faction_a", legs="storm", boots="cloth_black", belt="leather_dark", sleeve="faction_c", forearm="faction_a", glove="faction_a",
        scale=1.04, width=0.86, girth=0.88, arm_bulk=0.95, brow=1, brow_weight=0.7, brow_arch=0.01, nose=0.75, mouth=False,
        features=[("syndicate_gunner",)],
    ),
    "SyndicateBrute": Hero(
        skin="skin_mid", hair="hair_black", top="faction_c", legs="storm", boots="cloth_black", belt="faction_a", sleeve="skin_mid",
        scale=1.14, width=1.32, girth=1.45, brow=2, brow_weight=1.1, nose=1.1, iris="faction_b", eye_scale=0.85, mouth=False,
        features=[("syndicate_brute",)],
    ),
}


def _face(ctx):
    """Portrait-grade face for HQ: almond eyes set into the skull, a lash line, a soft nose. Comms
    portraits and hub close-ups are rendered from this, so it earns its triangles."""
    if not ctx.hq:
        # The base LQ face stands off the skull and has dark eyes, so these replace it.
        if ctx.hero.iris and ctx.hero.lq_iris:
            with ctx.mb.bound_to("head"):
                for sign in (1, -1):
                    color = "cloud" if ctx.hero.blind_eye == sign else ctx.hero.iris
                    ctx.mb.box(tuple(_at(ctx, sign * 0.078, -0.16, 0.03)), (0.056 * ctx.s, 0.06 * ctx.s, 0.05 * ctx.s), color)
        return
    s = ctx.s
    hero = ctx.hero
    tilt = hero.brow * 0.012
    brow_color = hero.brow_color or ("hair_gray" if hero.hair == "hair_white" else hero.hair)
    e = hero.eye_scale
    with ctx.mb.bound_to("head"):
        for sign in (1, -1):
            x = sign * 0.078
            ctx.mb.sphere(_at(ctx, x, -0.172, 0.03), (0.044 * s * e, 0.016 * s, 0.027 * s * e), 8, 4, hero.sclera)
            # Pupils sit slightly inward, so the character looks at the viewer instead of through them.
            blind = hero.blind_eye == sign
            # A blind eye is a milky film over the whole iris, staring dead ahead.
            ctx.mb.sphere(_at(ctx, x - sign * 0.006 * (not blind), -0.183, 0.03), (0.019 * s * e, 0.008 * s, 0.024 * s * e), 8, 3, "cloud" if blind else hero.iris or "eye_dark")
            if e > 1.0 and not blind:
                ctx.mb.sphere(_at(ctx, x - sign * 0.006, -0.19, 0.03), (0.009 * s * e, 0.004 * s, 0.011 * s * e), 6, 3, "eye_dark")
            lid = 0.05 + 0.027 * (e - 1.0)
            if hero.lash_arch:
                arch = [_at(ctx, x - 0.044 * e, -0.178, lid - 0.008), _at(ctx, x, -0.192, lid + hero.lash_arch), _at(ctx, x + 0.044 * e, -0.178, lid - 0.008)]
                ctx.mb.path(arch, [0.005 * s, 0.0075 * s, 0.005 * s], 4, "eye_dark")
            else:
                ctx.mb.tube(_at(ctx, x - 0.046 * e, -0.185, lid), _at(ctx, x + 0.046 * e, -0.182, lid), 0.007 * s, sides=4, color="eye_dark", flat=1.6)
            brow_z = 0.09 + 0.03 * (e - 1.0)
            inner, outer = sign * 0.03, sign * 0.125
            if hero.singed_brow == sign:
                outer = sign * 0.075  # Burnt short at the outer end.
            brow_in = _at(ctx, inner, -0.192, brow_z - tilt)
            brow_out = _at(ctx, outer, -0.166 - 0.012 * (abs(outer) < 0.1), brow_z + tilt)
            if hero.brow_arch:
                mid = brow_in.lerp(brow_out, 0.55) + Vector((0, -0.006, hero.brow_arch)) * s
                ctx.mb.path([brow_in, mid, brow_out], [0.012 * s * hero.brow_weight] * 2 + [0.006 * s * hero.brow_weight], 4, brow_color)
            else:
                ctx.mb.tube(brow_in, brow_out, 0.012 * s * hero.brow_weight, sides=4, color=brow_color, flat=1.6)
        n = hero.nose
        ctx.mb.sphere(_at(ctx, 0, -0.2 + 0.01 * (1 - n), -0.025), (0.026 * s * n, 0.03 * s * n, 0.038 * s * n), 6, 3, hero.skin)
        if hero.mouth:
            ctx.mb.box(tuple(_at(ctx, 0, -0.178, -0.105)), (0.075 * s, 0.018, 0.012 * s), "skin_dark" if hero.skin != "skin_dark" else "hair_black")


def build(mb, name, hq):
    hero = CAST[name]
    q = base._tiers(hq)
    joints = base._joints(hero.scale, hero.width)
    s, g = hero.scale, hero.girth
    ctx = Ctx(mb, hero, joints, hq, q)
    if hero.body == "skeleton":
        _skeleton_body(ctx)
        for entry in hero.features:
            FEATURES[entry[0]](ctx, *entry[1:])
        mb.socket("head_top", (0, 0, 1.85 * s))
        mb.socket("chest_centre", (0, 0, 1.2 * s))
        mb.socket("portrait_look_at", (0, 0, 1.56 * s))
        return joints
    # The base head builder draws skin, eyes and nose. "bald" suppresses its one-size hair.
    look = base.Look(scale=s, width=hero.width, girth=g, skin=hero.skin, hair=hero.hair, shirt=hero.top, trousers=hero.legs, boots=hero.boots, belt=hero.belt, extras=["bald"])
    sleeve = hero.sleeve or hero.top
    forearm = hero.forearm or sleeve
    armless = {f[1] for f in hero.features if f[0] == "iron_arm"}
    for side in ("L", "R"):
        bulk = hero.arm_bulk
        base._limb(mb, joints, f"upper_arm.{side}", 0.075 * s * g * bulk, 0.062 * s * g * bulk, sleeve, q, extend=0.03)
        if side not in armless:
            base._limb(mb, joints, f"lower_arm.{side}", 0.062 * s * g * bulk, 0.05 * s * g * bulk, forearm, q, extend=0.02)
        base._limb(mb, joints, f"thigh.{side}", 0.1 * s * g * hero.leg_bulk, 0.075 * s * g * hero.leg_bulk, hero.legs, q, extend=0.03)
        base._limb(mb, joints, f"shin.{side}", 0.085 * s * g * hero.leg_bulk, 0.07 * s * g * hero.leg_bulk, hero.boots, q, extend=0.02)
    base._torso(mb, joints, look, q)
    with _head_stretch(ctx):
        base._head(mb, joints, look, q, hq, draw_face=not hq and not hero.iris)
        _face(ctx)
    hand_look = dataclasses.replace(look, skin=hero.glove) if hero.glove else look
    if armless:
        _hands_without(mb, joints, hand_look, q, hq, armless)
    else:
        base._hands_and_feet(mb, joints, hand_look, q, hq)
    for entry in hero.features:
        FEATURES[entry[0]](ctx, *entry[1:])
    mb.socket("head_top", (0, 0, 1.85 * s))
    mb.socket("chest_centre", (0, 0, 1.2 * s))
    mb.socket("portrait_look_at", (0, 0, 1.56 * s))
    return joints


def _hands_without(mb, joints, look, q, hq, skip):
    """Same as the base hands and feet, except sides whose hand is a prosthetic."""
    s = look.scale
    for side, sign in (("L", 1), ("R", -1)):
        if side not in skip:
            wrist = Vector(joints[f"hand.{side}"][0])
            tip = Vector(joints[f"hand.{side}"][1])
            with mb.bound_to(f"hand.{side}"):
                if hq:
                    mb.sphere((wrist + tip) / 2, (0.058 * s, 0.05 * s, 0.075 * s), 8, 4, look.skin)
                    mb.tube(wrist, wrist + (tip - wrist) * 0.6 + Vector((sign * -0.04, -0.05, 0)) * s, 0.018 * s, sides=4, color=look.skin)
                else:
                    mb.box(tuple((wrist + tip) / 2), (0.1 * s, 0.09 * s, 0.14 * s), look.skin)
        ankle = Vector(joints[f"foot.{side}"][0])
        with mb.bound_to(f"foot.{side}"):
            x = ankle.x
            rows = [(0.09, 0.15, 0.0), (0.09, 0.14, 0.09), (0.075, 0.06, 0.17)]
            sides = 8 if hq else 4
            rings = []
            for rx, ry, z in rows:
                ring = []
                for j in range(sides):
                    a = 2 * math.pi * (j + 0.5) / sides
                    ring.append((x + rx * s * math.cos(a), -0.04 * s + ry * s * math.sin(a), z * s))
                rings.append(ring)
            mb.loft(rings, look.boots, smooth=hq)


# ---- Vane's own moves ---------------------------------------------------------------------------
# On top of the shared clips, for his three deck battle skills. Every outfit he wears gets them.
_p = base._pose
_LUNGE = dict(thigh__L=(-34, -3, 0), shin__L=(26, 0, 0), thigh__R=(22, 3, 0))
VANE_CLIPS = {
    # Cutlass Fury: a forehand cut, a backhand cut, then an overhead smash. Blows land on frames 8, 17 and 28.
    "SlashCombo": (False, {
        0: _p(),
        5: _p(upper_arm__R=(-150, 18, 0), lower_arm__R=(-55, 0, 0), chest=(-12, 0, -28), spine=(-5, 0, -10), head=(4, 0, 18), hips_loc=(0, 0.06, -0.03)),
        8: _p(upper_arm__R=(-58, -8, 0), lower_arm__R=(-8, 0, 0), chest=(24, 0, 32), spine=(10, 0, 12), head=(-14, 0, -22), hips_loc=(0, -0.14, -0.08), **_LUNGE),
        12: _p(upper_arm__R=(-95, -30, 0), lower_arm__R=(-75, 0, 0), chest=(10, 0, 38), spine=(4, 0, 14), head=(-6, 0, -26), hips_loc=(0, -0.1, -0.07), **_LUNGE),
        17: _p(upper_arm__R=(-88, 44, 0), lower_arm__R=(-8, 0, 0), chest=(12, 0, -36), spine=(6, 0, -14), head=(-8, 0, 24), hips_loc=(0, -0.12, -0.07), **_LUNGE),
        22: _p(upper_arm__R=(-172, 10, 0), lower_arm__R=(-45, 0, 0), upper_arm__L=(-150, -14, 0), lower_arm__L=(-50, 0, 0), chest=(-16, 0, 0), spine=(-6, 0, 0), head=(-8, 0, 0), hips_loc=(0, 0.02, 0.02)),
        28: _p(upper_arm__R=(-38, 0, 0), lower_arm__R=(-4, 0, 0), upper_arm__L=(-30, -10, 0), lower_arm__L=(-30, 0, 0), chest=(32, 0, 4), spine=(12, 0, 0), head=(-16, 0, 0), thigh__L=(-44, -3, 0), shin__L=(40, 0, 0), thigh__R=(26, 3, 0), hips_loc=(0, -0.18, -0.13)),
        34: _p(upper_arm__R=(-34, 0, 0), lower_arm__R=(-10, 0, 0), chest=(28, 0, 4), spine=(10, 0, 0), head=(-14, 0, 0), thigh__L=(-40, -3, 0), shin__L=(36, 0, 0), thigh__R=(24, 3, 0), hips_loc=(0, -0.16, -0.12)),
        46: _p(),
    }),
    # Pirate's Wrath: a sidearm throw with the left hand, so the cutlass stays in his right. Lets go on frame 11.
    "SwordThrow": (False, {
        0: _p(),
        7: _p(upper_arm__L=(-150, -28, 0), lower_arm__L=(-80, 0, 0), chest=(-8, 0, 30), spine=(-4, 0, 10), head=(0, 0, -24), thigh__R=(14, 3, 0), hips_loc=(0, 0.06, -0.03)),
        11: _p(upper_arm__L=(-80, 6, 0), lower_arm__L=(-6, 0, 0), chest=(16, 0, -24), spine=(6, 0, -8), head=(-8, 0, 18), hips_loc=(0, -0.1, -0.06), **_LUNGE),
        16: _p(upper_arm__L=(-40, 18, 0), lower_arm__L=(-10, 0, 0), chest=(18, 0, -28), spine=(6, 0, -10), head=(-8, 0, 20), hips_loc=(0, -0.1, -0.06), **_LUNGE),
        26: _p(),
    }),
    # Pirate's Wrath's finish: up onto his toes with the blade raised high over his head and cocked behind it,
    # then a huge chop straight down into a deep lunge. The blow lands on frame 14.
    "OverheadSlash": (False, {
        0: _p(),
        7: _p(upper_arm__R=(-184, 8, 0), lower_arm__R=(-62, 0, 0), upper_arm__L=(-158, -16, 0), lower_arm__L=(-48, 0, 0), chest=(-22, 0, 0), spine=(-9, 0, 0), head=(-6, 0, 0), thigh__L=(-10, -3, 0), shin__L=(8, 0, 0), thigh__R=(10, 3, 0), foot__L=(18, 0, 0), foot__R=(18, 0, 0), hips_loc=(0, 0.05, 0.08)),
        10: _p(upper_arm__R=(-188, 8, 0), lower_arm__R=(-66, 0, 0), upper_arm__L=(-162, -16, 0), lower_arm__L=(-50, 0, 0), chest=(-26, 0, 0), spine=(-10, 0, 0), head=(-8, 0, 0), thigh__L=(-12, -3, 0), shin__L=(10, 0, 0), thigh__R=(12, 3, 0), foot__L=(22, 0, 0), foot__R=(22, 0, 0), hips_loc=(0, 0.06, 0.1)),
        14: _p(upper_arm__R=(-34, 0, 0), lower_arm__R=(-4, 0, 0), upper_arm__L=(-26, -12, 0), lower_arm__L=(-30, 0, 0), chest=(38, 0, 4), spine=(16, 0, 0), head=(-20, 0, 0), thigh__L=(-50, -3, 0), shin__L=(48, 0, 0), thigh__R=(30, 3, 0), hips_loc=(0, -0.22, -0.18)),
        22: _p(upper_arm__R=(-30, 0, 0), lower_arm__R=(-8, 0, 0), upper_arm__L=(-24, -12, 0), lower_arm__L=(-32, 0, 0), chest=(34, 0, 4), spine=(14, 0, 0), head=(-18, 0, 0), thigh__L=(-46, -3, 0), shin__L=(44, 0, 0), thigh__R=(28, 3, 0), hips_loc=(0, -0.2, -0.16)),
        36: _p(),
    }),
}

# DiveRoll: dives forward out of the way of a heavy blow and rolls over his shoulders back up into a crouch.
# The whole body turns once round the root bone (pivoting at the feet), so each key also places the hips where a
# tight ball rolling along the deck would have them (_roll_hips). Airborne on frame 8, back on his feet by 20.
_HIPS_REST = 0.8


def _roll_hips(degrees, height, forward=0.0):
    """The hips offset that puts them `height` above the feet and `forward` ahead (-Y) with the root turned this far."""
    t = math.radians(degrees)
    return (0.0, -forward * math.cos(t) + height * math.sin(t), forward * math.sin(t) + height * math.cos(t) - _HIPS_REST)


_TUCK = dict(thigh__L=(-112, -4, 0), shin__L=(132, 0, 0), thigh__R=(-112, 4, 0), shin__R=(132, 0, 0), foot__L=(-20, 0, 0),
             foot__R=(-20, 0, 0), spine=(22, 0, 0), chest=(36, 0, 0), head=(28, 0, 0), upper_arm__L=(-50, 12, 0),
             lower_arm__L=(-112, 0, 0), upper_arm__R=(-50, -12, 0), lower_arm__R=(-112, 0, 0))
_CROUCH = dict(thigh__L=(-58, -4, 0), shin__L=(84, 0, 0), foot__L=(-24, 0, 0), thigh__R=(-40, 4, 0), shin__R=(70, 0, 0),
               foot__R=(-28, 0, 0), spine=(14, 0, 0), chest=(22, 0, 0), head=(-12, 0, 0), upper_arm__L=(-30, -16, 0),
               lower_arm__L=(-40, 0, 0), upper_arm__R=(-34, 16, 0), lower_arm__R=(-50, 0, 0))
# Root angle and hips height for each key: measured so the lowest point of the body just touches the deck while it
# rolls, and clears it in the dive (scratch check: lowest vertex per frame of SK_Vane_HQ).
_ROLL_KEYS = {6: (35, 0.82), 8: (80, 0.62), 10: (125, 0.99), 12: (170, 0.82), 14: (215, 0.35), 16: (260, 0.28),
              18: (310, 0.20), 20: (360, 0.64)}
_DIVE = dict(upper_arm__L=(-168, -8, 0), lower_arm__L=(-8, 0, 0), upper_arm__R=(-168, 8, 0), lower_arm__R=(-8, 0, 0),
             thigh__L=(10, -3, 0), shin__L=(14, 0, 0), thigh__R=(16, 3, 0), shin__R=(10, 0, 0), chest=(6, 0, 0), head=(-20, 0, 0))
_LAUNCH = dict(upper_arm__L=(-120, -8, 0), lower_arm__L=(-20, 0, 0), upper_arm__R=(-120, 8, 0), lower_arm__R=(-20, 0, 0),
               thigh__L=(-20, -3, 0), shin__L=(30, 0, 0), thigh__R=(4, 3, 0), shin__R=(20, 0, 0), chest=(14, 0, 0), head=(-14, 0, 0))
_ROLL_POSES = {6: _LAUNCH, 8: _DIVE, 10: _TUCK, 12: _TUCK, 14: _TUCK, 16: _TUCK, 18: _TUCK, 20: _CROUCH}
VANE_CLIPS["DiveRoll"] = (False, {
    0: _p(),
    4: _p(**{**_CROUCH, "upper_arm__L": (30, -10, 0), "upper_arm__R": (30, 10, 0)}, hips_loc=_roll_hips(0, 0.64)),
    **{frame: _p(root=(angle, 0, 0), **_ROLL_POSES[frame], hips_loc=_roll_hips(angle, height))
       for frame, (angle, height) in _ROLL_KEYS.items()},
    24: _p(root=(360, 0, 0), **{**_CROUCH, "thigh__L": (-30, -4, 0), "shin__L": (44, 0, 0), "thigh__R": (-20, 4, 0), "shin__R": (36, 0, 0)},
           hips_loc=_roll_hips(360, 0.75)),
    32: _p(root=(360, 0, 0)),
})

# Who gets extra clips: CAST name -> clips.
EXTRA_CLIPS = {"Vane": VANE_CLIPS, "VaneCaptain": VANE_CLIPS, "VaneKing": VANE_CLIPS}


# ---- Rook's own move ----------------------------------------------------------------------------
# Gatling Gun: braced wide and low, the gun held at the hip in his right hand and steadied by his left, the whole
# body juddering with the recoil. Loops while he fires.
_GATLING = dict(thigh__L=(-24, -8, 0), shin__L=(26, 0, 0), thigh__R=(14, 8, 0), shin__R=(20, 0, 0), foot__R=(-10, 0, 0),
                upper_arm__R=(-74, 10, 0), lower_arm__R=(-18, 0, 0), upper_arm__L=(-64, -26, 0), lower_arm__L=(-62, 0, 0),
                chest=(6, 0, 20), spine=(2, 0, 6), head=(-2, 0, -18), hips_loc=(0, 0, -0.08))
ROOK_CLIPS = {
    "GatlingFire": (True, {
        0: _p(**_GATLING),
        2: _p(**{**_GATLING, "chest": (1, 0, 22), "upper_arm__R": (-70, 10, 0), "upper_arm__L": (-60, -26, 0), "head": (-5, 0, -18), "hips_loc": (0, 0.025, -0.075)}),
        4: _p(**_GATLING),
    }),
}
EXTRA_CLIPS["Rook"] = ROOK_CLIPS


# ---- Lyra's own move -----------------------------------------------------------------------------
# PlayLyre: the lyre held upright before her chest in her right hand, her left hand sweeping the strings,
# swaying with the music. Loops while she plays.
_LYRE = dict(upper_arm__R=(-34, -22, 0), lower_arm__R=(-112, 0, 0), upper_arm__L=(-72, 0, -44), lower_arm__L=(-58, 0, 0),
             chest=(-4, 0, -6), head=(8, 0, 8), thigh__L=(-8, -3, 0), shin__L=(12, 0, 0))
LYRA_CLIPS = {
    "PlayLyre": (True, {
        0: _p(**_LYRE),
        6: _p(**{**_LYRE, "upper_arm__L": (-64, 0, -30), "lower_arm__L": (-72, 0, 0), "chest": (-6, 0, -2), "head": (6, 0, 12), "hips_loc": (0, 0, -0.02)}),
        12: _p(**{**_LYRE, "chest": (-4, 0, -10), "head": (10, 0, 4)}),
        18: _p(**{**_LYRE, "upper_arm__L": (-64, 0, -30), "lower_arm__L": (-72, 0, 0), "chest": (-6, 0, -2), "head": (6, 0, 12), "hips_loc": (0, 0, -0.02)}),
        24: _p(**_LYRE),
    }),
}
EXTRA_CLIPS["Lyra"] = LYRA_CLIPS


# ---- Sable's own move -----------------------------------------------------------------------------
# Poison Arrows: tucked in mid-air, bow arm out at the target, drawing to the cheek and loosing. One loop is
# one arrow.
_BOW = dict(upper_arm__L=(-88, 4, 0), lower_arm__L=(-4, 0, 0), upper_arm__R=(-84, 0, 38), lower_arm__R=(-124, 0, 0),
            chest=(0, 0, -30), spine=(0, 0, -8), head=(0, 0, 28), thigh__L=(-62, -4, 0), shin__L=(74, 0, 0), foot__L=(-10, 0, 0),
            thigh__R=(-28, 4, 0), shin__R=(96, 0, 0), foot__R=(-20, 0, 0))
SABLE_CLIPS = {
    "BowShot": (True, {
        0: _p(**_BOW),
        3: _p(**{**_BOW, "upper_arm__R": (-82, 0, 18), "lower_arm__R": (-62, 0, 0), "chest": (2, 0, -26)}),
        6: _p(**_BOW),
    }),
}
EXTRA_CLIPS["Sable"] = SABLE_CLIPS


# ---- Ivo's own move -------------------------------------------------------------------------------
# ChannelStorm: staff and free hand thrown up at the sky, head back, trembling with the charge. Loops while his
# storm cloud rains lightning.
_CHANNEL = dict(upper_arm__R=(-122, 14, 0), lower_arm__R=(-16, 0, 0), upper_arm__L=(-156, -22, 0), lower_arm__L=(-24, 0, 0),
                chest=(-12, 0, 0), spine=(-4, 0, 0), head=(-22, 0, 0), thigh__L=(-10, -6, 0), shin__L=(14, 0, 0), thigh__R=(4, 6, 0), shin__R=(10, 0, 0))
IVO_CLIPS = {
    "ChannelStorm": (True, {
        0: _p(**_CHANNEL),
        3: _p(**{**_CHANNEL, "upper_arm__R": (-118, 18, 0), "upper_arm__L": (-160, -18, 0), "chest": (-14, 0, 2), "head": (-24, 0, 3), "hips_loc": (0, 0, 0.015)}),
        6: _p(**{**_CHANNEL, "upper_arm__R": (-126, 10, 0), "upper_arm__L": (-152, -26, 0), "chest": (-10, 0, -2), "head": (-20, 0, -3)}),
        9: _p(**{**_CHANNEL, "upper_arm__R": (-118, 18, 0), "upper_arm__L": (-160, -18, 0), "chest": (-14, 0, 2), "head": (-24, 0, 3), "hips_loc": (0, 0, 0.015)}),
        12: _p(**_CHANNEL),
    }),
}
EXTRA_CLIPS["Ivo"] = IVO_CLIPS


# ---- Morrow's own move ----------------------------------------------------------------------------
# DualPistols: both pistols levelled at the target, firing right, left, right, left. One loop is two shots.
_DUAL = dict(upper_arm__R=(-92, 4, 0), lower_arm__R=(-4, 0, 0), upper_arm__L=(-92, -4, 0), lower_arm__L=(-4, 0, 0),
             chest=(2, 0, 0), head=(-2, 0, 0), thigh__L=(-14, -6, 0), shin__L=(16, 0, 0), thigh__R=(10, 6, 0), shin__R=(12, 0, 0),
             hips_loc=(0, 0, -0.04))
MORROW_CLIPS = {
    "DualPistols": (True, {
        0: _p(**_DUAL),
        2: _p(**{**_DUAL, "upper_arm__R": (-100, 4, 0), "lower_arm__R": (-9, 0, 0), "chest": (-1, 0, -3)}),
        4: _p(**_DUAL),
        6: _p(**{**_DUAL, "upper_arm__L": (-100, -4, 0), "lower_arm__L": (-9, 0, 0), "chest": (-1, 0, 3)}),
        8: _p(**_DUAL),
    }),
}
EXTRA_CLIPS["Morrow"] = MORROW_CLIPS


# ---- Krag's own moves -----------------------------------------------------------------------------
# For his cutscenes. AnchorSlam: hoists the anchor-hammer two-handed high over his head, wrists cocked so its head
# rises up and back behind him, holds there a beat, then brings it over the top in one huge blow into the deck.
# The weapon bone points forward from the fist, so the haft's angle is the sum of the X turns of spine, chest,
# arm and hand (rest 54 degrees above forward): 150 at the top, 75 mid-swing, -30 on the deck. Lands on frame 21.
# Roar: sucks in a breath, then throws his chest out, head back and arms wide and bellows. Peaks on frame 16.
_SLAM_LIFT = dict(upper_arm__R=(-110, 10, 0), lower_arm__R=(-30, 0, 0), hand__R=(20, 0, 0),
                  upper_arm__L=(-104, -12, 0), lower_arm__L=(-34, 0, 0), chest=(-8, 0, 0), spine=(-4, 0, 0), head=(-6, 0, 0),
                  thigh__L=(-6, -4, 0), shin__L=(8, 0, 0), thigh__R=(6, 4, 0), hips_loc=(0, 0.03, 0.0))
_SLAM_HIGH = dict(upper_arm__R=(-155, 10, 0), lower_arm__R=(-9, 0, 0), hand__R=(50, 0, 0),
                  upper_arm__L=(-150, -12, 0), lower_arm__L=(-12, 0, 0), chest=(-26, 0, 0), spine=(-10, 0, 0), head=(-12, 0, 0),
                  thigh__L=(-8, -4, 0), shin__L=(8, 0, 0), thigh__R=(8, 4, 0), foot__L=(16, 0, 0), foot__R=(16, 0, 0),
                  hips_loc=(0, 0.06, 0.05))
_SLAM_OVER = dict(upper_arm__R=(-115, 6, 0), lower_arm__R=(-10, 0, 0), hand__R=(30, 0, 0),
                  upper_arm__L=(-112, -8, 0), lower_arm__L=(-14, 0, 0), chest=(14, 0, 0), spine=(6, 0, 0), head=(-14, 0, 0),
                  thigh__L=(-34, -6, 0), shin__L=(34, 0, 0), thigh__R=(18, 6, 0), shin__R=(14, 0, 0), hips_loc=(0, -0.08, -0.08))
_SLAM_DOWN = dict(upper_arm__R=(-30, 0, 0), lower_arm__R=(-2, 0, 0), hand__R=(0, 0, 0),
                  upper_arm__L=(-34, -8, 0), lower_arm__L=(-20, 0, 0), chest=(44, 0, 0), spine=(18, 0, 0), head=(-26, 0, 0),
                  thigh__L=(-52, -6, 0), shin__L=(54, 0, 0), thigh__R=(28, 6, 0), shin__R=(30, 0, 0), hips_loc=(0, -0.18, -0.22))
_ROAR = dict(upper_arm__L=(-24, -78, 0), lower_arm__L=(-48, 0, 0), upper_arm__R=(-24, 78, 0), lower_arm__R=(-48, 0, 0),
             chest=(-22, 0, 0), spine=(-8, 0, 0), head=(-28, 0, 0), thigh__L=(-6, -10, 0), shin__L=(10, 0, 0),
             thigh__R=(-6, 10, 0), shin__R=(10, 0, 0), hips_loc=(0, 0, -0.08))
KRAG_CLIPS = {
    "AnchorSlam": (False, {
        0: _p(),
        6: _p(**_SLAM_LIFT),
        12: _p(**_SLAM_HIGH),
        16: _p(**{**_SLAM_HIGH, "chest": (-30, 0, 0), "upper_arm__R": (-158, 10, 0), "upper_arm__L": (-153, -12, 0), "hips_loc": (0, 0.07, 0.07)}),
        19: _p(**_SLAM_OVER),
        21: _p(**_SLAM_DOWN),
        30: _p(**{**_SLAM_DOWN, "chest": (40, 0, 0), "head": (-30, 0, 0)}),
        46: _p(),
    }),
    "Roar": (False, {
        0: _p(),
        8: _p(chest=(16, 0, 0), spine=(6, 0, 0), head=(10, 0, 0), upper_arm__L=(-14, 10, 0), upper_arm__R=(-14, -10, 0),
              lower_arm__L=(-40, 0, 0), lower_arm__R=(-40, 0, 0), hips_loc=(0, 0, -0.06)),
        16: _p(**_ROAR),
        34: _p(**{**_ROAR, "upper_arm__L": (-30, -84, 0), "upper_arm__R": (-30, 84, 0), "chest": (-26, 0, 0), "head": (-32, 0, 0)}),
        48: _p(),
    }),
}
EXTRA_CLIPS["Krag"] = KRAG_CLIPS


# ---- Roxanne's own moves -----------------------------------------------------------------------------
_ROXANNE_CROUCH = dict(
    thigh__L=(-18, -5, 0), shin__L=(26, 0, 0), foot__L=(-8, 0, 0),
    thigh__R=(14, 5, 0), shin__R=(18, 0, 0), foot__R=(-14, 0, 0),
    hips_loc=(0, 0, -0.06),
    spine=(4, 0, -8), chest=(8, 0, -12), head=(-10, 0, 18),
    upper_arm__R=(-70, 0, 16), lower_arm__R=(-38, 0, 10), hand__R=(34, 0, 34),
    upper_arm__L=(-68, 0, -16), lower_arm__L=(-50, 0, -10),
)

_ROXANNE_THRUST = dict(
    thigh__L=(-34, -3, 0), shin__L=(34, 0, 0), foot__L=(-2, 0, 0),
    thigh__R=(26, 3, 0), shin__R=(16, 0, 0), foot__R=(-14, 0, 0),
    hips_loc=(0, -0.14, -0.07),
    spine=(8, 0, 10), chest=(22, 0, 24), head=(-20, 0, -22),
    upper_arm__R=(-92, 4, 0), lower_arm__R=(-4, 0, 0), hand__R=(62, 0, 0),
    upper_arm__L=(28, -20, 0), lower_arm__L=(-62, 0, 0),
)

_ROXANNE_FLURRY_COCK_A = dict(
    thigh__L=(-34, -4, 0), shin__L=(40, 0, 0), foot__L=(-6, 0, 0),
    thigh__R=(26, 4, 0), shin__R=(22, 0, 0), foot__R=(-12, 0, 0),
    hips_loc=(0, 0.06, -0.10),
    spine=(6, 0, -10), chest=(12, 0, -26), head=(-12, 0, 24),
    upper_arm__R=(38, 18, 0), lower_arm__R=(-114, 0, 0), hand__R=(50, 0, 0),
    upper_arm__L=(-74, 8, 0), lower_arm__L=(-28, 0, 0),
)

ROXANNE_CLIPS = {
    "LanceCrouch": (True, {
        0: _p(**_ROXANNE_CROUCH),
        12: _p(**{**_ROXANNE_CROUCH, "chest": (10, 0, -12), "upper_arm__R": (-74, 0, 16), "upper_arm__L": (-72, 0, -16), "hips_loc": (0, 0, -0.07)}),
        24: _p(**_ROXANNE_CROUCH),
    }),
    "LanceThrust": (False, {
        0: _p(),
        4: _p(
            thigh__L=(-24, -3, 0), shin__L=(30, 0, 0),
            thigh__R=(18, 3, 0), shin__R=(18, 0, 0),
            hips_loc=(0, 0.05, -0.08),
            spine=(4, 0, -8), chest=(8, 0, -20), head=(-8, 0, 18),
            upper_arm__R=(38, 16, 0), lower_arm__R=(-115, 0, 0), hand__R=(52, 0, 0),
            upper_arm__L=(-64, 10, 0), lower_arm__L=(-32, 0, 0),
        ),
        8: _p(**_ROXANNE_THRUST),
        12: _p(**{**_ROXANNE_THRUST, "upper_arm__R": (-86, 6, 0), "lower_arm__R": (-12, 0, 0), "hand__R": (64, 0, 0)}),
        18: _p(),
    }),
    "LanceImpale": (False, {
        0: _p(),
        4: _p(
            thigh__L=(-42, -4, 0), shin__L=(68, 0, 0), foot__L=(-18, 0, 0),
            thigh__R=(14, 4, 0), shin__R=(52, 0, 0), foot__R=(-20, 0, 0),
            hips_loc=(0, 0.04, -0.14),
            spine=(6, 0, -10), chest=(12, 0, -24), head=(-10, 0, 22),
            upper_arm__R=(36, 18, 0), lower_arm__R=(-112, 0, 0), hand__R=(46, 0, 0),
            upper_arm__L=(-62, 12, 0), lower_arm__L=(-35, 0, 0),
        ),
        9: _p(
            thigh__L=(-58, -5, 0), shin__L=(90, 0, 0), foot__L=(-16, 0, 0),
            thigh__R=(-18, 5, 0), shin__R=(78, 0, 0), foot__R=(-20, 0, 0),
            hips_loc=(0, 0.04, 0.06),
            spine=(-6, 0, -12), chest=(-12, 0, -26), head=(12, 0, 22),
            upper_arm__R=(-70, 38, 0), lower_arm__R=(-52, 0, 0), hand__R=(115, 0, 0),
            upper_arm__L=(-76, -10, 0), lower_arm__L=(-20, 0, 0),
        ),
        14: _p(
            thigh__L=(-56, -4, 0), shin__L=(54, 0, 0), foot__L=(2, 0, 0),
            thigh__R=(38, 4, 0), shin__R=(18, 0, 0), foot__R=(-16, 0, 0),
            hips_loc=(0, -0.22, -0.15),
            spine=(10, 0, 12), chest=(24, 0, 28), head=(-22, 0, -24),
            upper_arm__R=(-90, 4, 0), lower_arm__R=(-4, 0, 0), hand__R=(64, 0, 0),
            upper_arm__L=(46, -24, 0), lower_arm__L=(-58, 0, 0),
        ),
        19: _p(
            thigh__L=(-58, -4, 0), shin__L=(56, 0, 0), foot__L=(2, 0, 0),
            thigh__R=(40, 4, 0), shin__R=(18, 0, 0), foot__R=(-16, 0, 0),
            hips_loc=(0, -0.24, -0.16),
            spine=(10, 0, 12), chest=(26, 0, 28), head=(-24, 0, -24),
            upper_arm__R=(-94, 4, 0), lower_arm__R=(-4, 0, 0), hand__R=(66, 0, 0),
            upper_arm__L=(48, -24, 0), lower_arm__L=(-58, 0, 0),
        ),
        23: _p(
            thigh__L=(-26, -3, 0), shin__L=(30, 0, 0), foot__L=(-4, 0, 0),
            thigh__R=(16, 3, 0), shin__R=(20, 0, 0), foot__R=(-14, 0, 0),
            hips_loc=(0, -0.06, -0.08),
            spine=(4, 0, -4), chest=(6, 0, -8), head=(-6, 0, 8),
            upper_arm__R=(28, 16, 0), lower_arm__R=(-105, 0, 0), hand__R=(52, 0, 0),
            upper_arm__L=(-42, 8, 0), lower_arm__L=(-40, 0, 0),
        ),
        28: _p(),
    }),
    "LanceFlurry": (True, {
        0: _p(**_ROXANNE_FLURRY_COCK_A),
        3: _p(
            thigh__L=(-44, -4, 0), shin__L=(46, 0, 0), foot__L=(-2, 0, 0),
            thigh__R=(30, 4, 0), shin__R=(16, 0, 0), foot__R=(-14, 0, 0),
            hips_loc=(0, -0.16, -0.07),
            spine=(10, 0, 12), chest=(22, 0, 26), head=(-22, 0, -24),
            upper_arm__R=(-86, 4, 0), lower_arm__R=(-4, 0, 0), hand__R=(60, 0, 0),
            upper_arm__L=(36, -20, 0), lower_arm__L=(-68, 0, 0),
        ),
        6: _p(
            thigh__L=(-32, -4, 0), shin__L=(38, 0, 0), foot__L=(-6, 0, 0),
            thigh__R=(24, 4, 0), shin__R=(24, 0, 0), foot__R=(-12, 0, 0),
            hips_loc=(0, 0.05, -0.11),
            spine=(6, 0, -12), chest=(10, 0, -28), head=(-10, 0, 26),
            upper_arm__R=(34, 24, 0), lower_arm__R=(-110, 0, 0), hand__R=(46, 0, 0),
            upper_arm__L=(-68, 12, 0), lower_arm__L=(-36, 0, 0),
        ),
        9: _p(
            thigh__L=(-46, -4, 0), shin__L=(48, 0, 0), foot__L=(-2, 0, 0),
            thigh__R=(32, 4, 0), shin__R=(14, 0, 0), foot__R=(-14, 0, 0),
            hips_loc=(0, -0.18, -0.03),
            spine=(8, 0, 14), chest=(16, 0, 32), head=(-18, 0, -28),
            upper_arm__R=(-110, -2, 0), lower_arm__R=(-4, 0, 0), hand__R=(74, 0, 0),
            upper_arm__L=(40, -22, 0), lower_arm__L=(-62, 0, 0),
        ),
        12: _p(**_ROXANNE_FLURRY_COCK_A),
    }),
}
EXTRA_CLIPS["Roxanne"] = ROXANNE_CLIPS
EXTRA_CLIPS["May"] = ROXANNE_CLIPS

import character_styles  # noqa: E402
character_styles.register(
    FEATURES, CAST, EXTRA_CLIPS,
    VANE_CLIPS=VANE_CLIPS,
    ROOK_CLIPS=ROOK_CLIPS,
    LYRA_CLIPS=LYRA_CLIPS,
    SABLE_CLIPS=SABLE_CLIPS,
    IVO_CLIPS=IVO_CLIPS,
    MORROW_CLIPS=MORROW_CLIPS,
    ROXANNE_CLIPS=ROXANNE_CLIPS,
)

import pirate_captains  # noqa: E402
pirate_captains.register(FEATURES, CAST)

