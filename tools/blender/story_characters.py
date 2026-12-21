"""Shattered Skies cast. Same skeleton and clips as the base crew, so every character can use every
animation, but each one is built to be recognised by silhouette alone at phone size.

A character is a Hero: body proportions plus an ordered list of (feature, *args) entries. Features
are small mesh functions bound to the bone they should follow.
"""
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
    sclera: str = "eye_white"
    eye_scale: float = 1.0  # Bigger for characters whose eyes carry the expression. Above 1 adds a dilated pupil.
    singed_brow: int = 0  # 1 or -1: that side's brow is half burnt away. 1 is the character's left.
    blind_eye: int = 0  # 1 or -1: that side's eye is milky and blind, no pupil. 1 is the character's left.
    brow_color: str = None  # Brows darker than the hair. None uses the hair colour.
    brow_weight: float = 1.0  # Brow thickness; below 1 for finer brows.
    brow_arch: float = 0.0  # Lifts the middle of each brow into an arch (head-relative metres).
    nose: float = 1.0  # Nose size.
    body: str = "human"  # "skeleton" draws bare bones in the skin colour in place of the body, head and hands.
    features: list = field(default_factory=list)


class Ctx:
    def __init__(self, mb, hero, joints, hq, q):
        self.mb, self.hero, self.joints, self.hq, self.q = mb, hero, joints, hq, q
        self.s, self.w, self.g = hero.scale, hero.width, hero.girth
        self.centre = Vector((0, 0, 1.56 * self.s))


def _at(ctx, x, y, z):
    return ctx.centre + Vector((x, y, z)) * ctx.s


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


def sorcerer_amulet(ctx):
    """Thorne: one green stone on a black cord, the only bright thing he wears."""
    s, g = ctx.s, ctx.g
    stone = (0, -0.195 * g * s, 1.15 * s)
    with ctx.mb.bound_to("chest"):
        for sign in (1, -1):
            ctx.mb.tube((sign * 0.09 * s, -0.135 * g * s, 1.36 * s), stone, 0.007 * s, sides=4, color="faction_c")
        ctx.mb.sphere(stone, (0.04 * s, 0.024 * s, 0.055 * s), 6 if ctx.hq else 4, 3, "faction_b")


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
    """Thorne: a black robe to the floor over purple. Above the knee it's one piece. Below that it's a
    panel on each leg, so it parts when he walks rather than the legs cutting through it."""
    mb, q, s, g = ctx.mb, ctx.q, ctx.s, ctx.g
    sides = q["torso"]

    def shell(bone, rows, color="cloth_black"):
        with mb.bound_to(bone):
            mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=ctx.hq)

    def panel(bone, top_half, bottom_half, top_z, bottom_z, top_ry, bottom_ry):
        # A narrow purple strip laid into the front of the robe. Works at any polygon count.
        with mb.bound_to(bone):
            mb.plate([(-top_half * s, -top_ry * g * s, top_z * s), (top_half * s, -top_ry * g * s, top_z * s),
                      (bottom_half * s, -bottom_ry * g * s, bottom_z * s), (-bottom_half * s, -bottom_ry * g * s, bottom_z * s)], 0.05 * s, "faction_a")

    shell("chest", [(0.25, 0.175, 1.06), (0.315, 0.185, 1.28), (0.15, 0.11, 1.38)])
    shell("spine", [(0.22, 0.165, 0.9), (0.25, 0.175, 1.1)])
    shell("hips", [(0.235, 0.17, 0.95), (0.29, 0.22, 0.62)])
    shell("hips", [(0.25, 0.185, 0.84), (0.255, 0.19, 0.93)], "faction_a")  # The sash, the shape of the body.
    panel("chest", 0.05, 0.06, 1.35, 1.06, 0.155, 0.175)
    panel("spine", 0.06, 0.06, 1.1, 0.92, 0.175, 0.165)
    panel("hips", 0.06, 0.07, 0.84, 0.62, 0.19, 0.22)

    # A purple underskirt that doesn't move, so nothing shows through when the leg panels part.
    shell("hips", [(0.14, 0.13, 0.05), (0.16, 0.14, 0.72)], "faction_a")

    columns = 7 if ctx.hq else 4
    for side, sign in (("L", 1), ("R", -1)):
        rings = []
        for rx, ry, z in ((0.27, 0.205, 0.7), (0.3, 0.235, 0.5), (0.34, 0.275, 0.27), (0.4, 0.32, 0.05)):
            ring = []
            for k in range(columns):
                a = math.radians(-93 + 186 * k / (columns - 1))  # Just past the centre line, so the panels overlap.
                ring.append((sign * rx * ctx.w * s * math.cos(a), ry * g * s * math.sin(a), z * s))
            rings.append(ring if sign > 0 else ring[::-1])
        with mb.bound_to(f"thigh.{side}"):
            mb.loft(rings, "cloth_black", smooth=False)
            mb.plate([(-sign * 0.012 * s, -0.215 * g * s, 0.68 * s), (sign * 0.07 * s, -0.215 * g * s, 0.68 * s),
                      (sign * 0.11 * s, -0.31 * g * s, 0.06 * s), (-sign * 0.012 * s, -0.31 * g * s, 0.06 * s)], 0.05 * s, "faction_a")


def sorcerer_sleeves(ctx):
    """Thorne: wide sleeves with purple cuffs, flaring from the elbow."""
    s, mb = ctx.s, ctx.mb
    sides = 8 if ctx.hq else 4
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"][:2])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow, wrist, 0.07 * s, 0.11 * s, sides=sides, color="cloth_black")
            mb.tube(wrist - (wrist - elbow) * 0.12, wrist, 0.113 * s, 0.118 * s, sides=sides, color="faction_a")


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


def warden_helm(ctx):
    """Malakor: a riveted barrel helm with one glowing eye-slit. No face, on purpose."""
    with ctx.mb.bound_to("head"):
        place = Matrix.Translation(_at(ctx, 0, 0, -0.2))
        with ctx.mb.xf(place):
            ctx.mb.lathe([(0.26 * ctx.s, 0.0), (0.27 * ctx.s, 0.32 * ctx.s), (0.25 * ctx.s, 0.47 * ctx.s), (0.06 * ctx.s, 0.53 * ctx.s)], 10 if ctx.hq else 6, "iron", smooth=False)
        ctx.mb.box(tuple(_at(ctx, 0, -0.265, 0.05)), (0.34 * ctx.s, 0.03, 0.04 * ctx.s), "ember")
        ctx.mb.box(tuple(_at(ctx, 0, -0.27, 0.0)), (0.05 * ctx.s, 0.03, 0.26 * ctx.s), "iron_light")
        for sign in (1, -1):
            ctx.mb.tube(_at(ctx, sign * 0.21, 0.02, 0.18), _at(ctx, sign * 0.5, 0.06, 0.42), 0.055 * ctx.s, 0.004, sides=6 if ctx.hq else 3, color="iron_light")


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


def nomad_hair(ctx):
    """Lyra: rich chestnut waves, ornate golden filigree tiara with emerald peak,
    delicate forehead brow chain with teardrop emerald, and flowing wavy shoulder locks."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair = ctx.hero.hair

    with mb.bound_to("head"):
        # Base hair cap covering back, sides, and top of skull cleanly down to the hairline
        mb.sphere(_at(ctx, 0, 0.02, 0.05), (0.21 * s, 0.205 * s, 0.212 * s), ctx.q["head_s"], ctx.q["head_r"], hair, smooth=hq)

        # Center-parted soft forehead hairline plates
        mb.plate([
            _at(ctx, -0.12, -0.11, 0.15),
            _at(ctx, 0.01, -0.15, 0.15),
            _at(ctx, -0.06, -0.175, 0.09)
        ], 0.02 * s, hair)
        mb.plate([
            _at(ctx, 0.12, -0.11, 0.15),
            _at(ctx, -0.01, -0.15, 0.15),
            _at(ctx, 0.06, -0.175, 0.09)
        ], 0.02 * s, hair)

        # Half-up crown hair volume
        mb.sphere(_at(ctx, 0, 0.06, 0.17), (0.17 * s, 0.175 * s, 0.14 * s), 6 if hq else 4, 4 if hq else 2, hair, smooth=hq)

        # Golden filigree tiara / crown framing the front crown
        mb.path([
            _at(ctx, -0.14, -0.07, 0.14),
            _at(ctx, -0.08, -0.12, 0.17),
            _at(ctx, 0, -0.14, 0.18),
            _at(ctx, 0.08, -0.12, 0.17),
            _at(ctx, 0.14, -0.07, 0.14)
        ], [0.012 * s, 0.015 * s, 0.016 * s, 0.015 * s, 0.012 * s], 4, "gold")

        # Center tiara peak with teardrop emerald
        mb.plate([
            _at(ctx, -0.035, -0.13, 0.17),
            _at(ctx, 0.035, -0.13, 0.17),
            _at(ctx, 0, -0.145, 0.225)
        ], 0.014 * s, "gold")
        mb.sphere(_at(ctx, 0, -0.148, 0.195), (0.015 * s, 0.012 * s, 0.022 * s), 5, 3, "faction_b", smooth=False)

        if hq:
            # Tiara side spiral rosettes
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.07, -0.13, 0.175), 0.016 * s, 5, 3, "gold", smooth=False)
                mb.sphere(_at(ctx, sign * 0.12, -0.09, 0.15), 0.018 * s, 5, 3, "gold", smooth=False)

        # Forehead brow chain draped across upper forehead with central emerald drop
        mb.path([
            _at(ctx, -0.11, -0.15, 0.12),
            _at(ctx, 0, -0.178, 0.10),
            _at(ctx, 0.11, -0.15, 0.12)
        ], [0.005 * s] * 3, 3, "gold")
        mb.sphere(_at(ctx, 0, -0.184, 0.092), (0.01 * s, 0.008 * s, 0.016 * s), 5, 3, "faction_b", smooth=False)

        if hq:
            # Draped golden bead chains and pearls looping across the hair sides
            for sign in (1, -1):
                mb.path([
                    _at(ctx, sign * 0.14, -0.06, 0.14),
                    _at(ctx, sign * 0.175, 0.0, 0.08),
                    _at(ctx, sign * 0.15, 0.06, 0.13)
                ], [0.004 * s] * 3, 3, "gold")
                mb.sphere(_at(ctx, sign * 0.172, -0.02, 0.11), 0.01 * s, 4, 3, "cloth_white", smooth=False)

        # Lush curtain of cascading wavy hair down the back
        mb.plate([
            _at(ctx, -0.16, 0.11, 0.13),
            _at(ctx, 0.16, 0.11, 0.13),
            _at(ctx, 0.17, 0.17, -0.28),
            _at(ctx, -0.17, 0.17, -0.28)
        ], 0.036 * s, hair)

        # Cascading waves down the back
        for sign in (1, 0, -1):
            x_off = sign * 0.075
            mb.path([
                _at(ctx, x_off, 0.12, 0.14),
                _at(ctx, x_off * 1.15, 0.18, 0.02),
                _at(ctx, x_off * 1.25, 0.20, -0.14),
                _at(ctx, x_off * 1.2, 0.18, -0.32)
            ], [0.045 * s, 0.05 * s, 0.04 * s, 0.015 * s], 5 if hq else 3, hair)

        # Long front-framing wavy locks falling over both shoulders
        for sign in (1, -1):
            mb.path([
                _at(ctx, sign * 0.14, -0.08, 0.15),
                _at(ctx, sign * 0.17, -0.13, 0.04),
                _at(ctx, sign * 0.18, -0.14, -0.08),
                _at(ctx, sign * 0.17, -0.12, -0.24)
            ], [0.03 * s, 0.032 * s, 0.028 * s, 0.012 * s], 5 if hq else 3, hair)
            if hq:
                mb.path([
                    _at(ctx, sign * 0.12, -0.13, 0.12),
                    _at(ctx, sign * 0.15, -0.15, 0.05),
                    _at(ctx, sign * 0.14, -0.14, -0.02)
                ], [0.018 * s, 0.014 * s, 0.006 * s], 4, hair)


def nomad_layers(ctx):
    """Lyra: ivory royal gown with gold scrollwork embroidery, standing mandarin collar,
    gold leaf necklace with emerald pendant, gold waist girdle, draped emerald sash with fringe,
    and polished gold wrist cuffs."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sides = q["torso"]

    def shell(bone, rows, color):
        with mb.bound_to(bone):
            mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=hq)

    # Gown shell in ivory white
    shell("chest", [(0.245, 0.17, 1.06), (0.31, 0.18, 1.28), (0.15, 0.11, 1.37)], "cloth_white")
    shell("spine", [(0.22, 0.165, 0.92), (0.245, 0.172, 1.1)], "cloth_white")

    with mb.bound_to("chest"):
        # Standing mandarin collar in ivory with gold trim, gracefully framing the neck
        mb.lathe([(0.098 * s, 1.34 * s), (0.108 * s, 1.385 * s)], q["limb"], "cloth_white", smooth=False, caps=(False, False))
        mb.lathe([(0.105 * s, 1.38 * s), (0.112 * s, 1.395 * s)], q["limb"], "gold", smooth=False, caps=(False, False))

        # Draped gold leaf necklace with central emerald pendant
        mb.path([
            (-0.07 * s, -0.185 * g * s, 1.35 * s),
            (0, -0.205 * g * s, 1.30 * s),
            (0.07 * s, -0.185 * g * s, 1.35 * s)
        ], [0.008 * s] * 3, 4, "gold")
        mb.sphere((0, -0.21 * g * s, 1.285 * s), (0.018 * s, 0.012 * s, 0.025 * s), 5, 3, "faction_b", smooth=False)
        if hq:
            for sign in (1, -1):
                mb.sphere((sign * 0.035 * s, -0.20 * g * s, 1.31 * s), 0.01 * s, 4, 3, "gold", smooth=False)

        # Front gold scrollwork embroidery panel
        mb.plate([
            (-0.045 * s, -0.205 * g * s, 1.33 * s),
            (0.045 * s, -0.205 * g * s, 1.33 * s),
            (0.035 * s, -0.205 * g * s, 1.06 * s),
            (-0.035 * s, -0.205 * g * s, 1.06 * s)
        ], 0.02 * s, "gold")
        mb.plate([
            (-0.025 * s, -0.208 * g * s, 1.32 * s),
            (0.025 * s, -0.208 * g * s, 1.32 * s),
            (0.02 * s, -0.208 * g * s, 1.07 * s),
            (-0.02 * s, -0.208 * g * s, 1.07 * s)
        ], 0.022 * s, "cloth_white")

    with mb.bound_to("spine"):
        mb.plate([
            (-0.035 * s, -0.195 * g * s, 1.08 * s),
            (0.035 * s, -0.195 * g * s, 1.08 * s),
            (0.03 * s, -0.195 * g * s, 0.94 * s),
            (-0.03 * s, -0.195 * g * s, 0.94 * s)
        ], 0.02 * s, "gold")

    with mb.bound_to("hips"):
        # Gold girdle / waistband
        mb.box((0, 0, 0.93 * s), (0.24 * w * s * 2, 0.185 * g * s * 2, 0.045 * s), "gold")

        # Emerald sash draped from left hip
        x0, x1 = 0.10, 0.23
        mb.plate([
            (x0 * w * s, -0.20 * g * s, 0.92 * s),
            (x1 * w * s, -0.19 * g * s, 0.92 * s),
            (x1 * w * s, -0.22 * g * s, 0.58 * s),
            ((x0 + 0.01) * w * s, -0.225 * g * s, 0.56 * s)
        ], 0.02 * s, "faction_b")
        mb.plate([
            ((x0 + 0.01) * w * s, -0.225 * g * s, 0.58 * s),
            (x1 * w * s, -0.22 * g * s, 0.58 * s),
            ((x1 - 0.01) * w * s, -0.22 * g * s, 0.53 * s),
            ((x0 + 0.02) * w * s, -0.225 * g * s, 0.53 * s)
        ], 0.022 * s, "gold")
        if hq:
            for k in range(3):
                tx = (x0 + 0.03 + 0.035 * k) * w * s
                mb.tube((tx, -0.225 * g * s, 0.53 * s), (tx, -0.225 * g * s, 0.47 * s), 0.005 * s, sides=3, color="gold")

    # Lower arms: gold royal cuffs with emerald accents
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"][:2])
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(wrist - (wrist - elbow) * 0.22, wrist - (wrist - elbow) * 0.08, 0.058 * s, sides=6 if hq else 4, color="gold")
            if hq:
                mb.sphere(wrist - (wrist - elbow) * 0.15 + Vector((0, -0.055 * s, 0)), 0.012 * s, 4, 3, "faction_b", smooth=False)

    _boot_cuffs(ctx, ctx.hero.boots, 1.15, cords="gold")


def nomad_scarf(ctx):
    """Lyra: royal emerald mantle draped over both shoulders, fastened with ornate gold spiral brooches
    and falling into an elegant emerald-and-gold cape down the back."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq

    with mb.bound_to("chest"):
        # Shoulder mantle drapes over left and right shoulders
        for sign in (1, -1):
            mb.plate([
                (sign * 0.11 * w * s, -0.13 * g * s, 1.34 * s),
                (sign * 0.28 * w * s, -0.06 * s, 1.32 * s),
                (sign * 0.29 * w * s, 0.14 * s, 1.32 * s),
                (sign * 0.11 * w * s, 0.16 * s, 1.35 * s)
            ], 0.032 * s, "faction_b")
            mb.plate([
                (sign * 0.12 * w * s, -0.14 * g * s, 1.335 * s),
                (sign * 0.29 * w * s, -0.07 * s, 1.315 * s),
                (sign * 0.27 * w * s, -0.04 * s, 1.315 * s),
                (sign * 0.12 * w * s, -0.10 * g * s, 1.335 * s)
            ], 0.038 * s, "gold")
            # Circular gold brooch / spiral medallion
            mb.sphere((sign * 0.18 * w * s, -0.155 * g * s, 1.30 * s), (0.032 * s, 0.016 * s, 0.032 * s), 6 if hq else 4, 3, "gold", smooth=False)
            if hq:
                mb.sphere((sign * 0.18 * w * s, -0.165 * g * s, 1.30 * s), 0.012 * s, 5, 3, "faction_b", smooth=False)

    # Regal emerald cape down the back with gold embroidered borders
    rows = (("chest", 1.34, 1.08, 0.18, 0.21), ("spine", 1.08, 0.90, 0.21, 0.23), ("hips", 0.90, 0.60, 0.23, 0.25))
    for bone, z_top, z_low, d_top, d_low in rows:
        with mb.bound_to(bone):
            # Main central emerald drape
            mb.plate([
                (-0.24 * w * s, d_top * g * s, z_top * s),
                (0.24 * w * s, d_top * g * s, z_top * s),
                (0.26 * w * s, d_low * g * s, z_low * s),
                (-0.26 * w * s, d_low * g * s, z_low * s)
            ], 0.022 * s, "faction_b")
            # Gold embroidery trim along outer edges
            for sign in (1, -1):
                mb.plate([
                    (sign * 0.21 * w * s, d_top * g * s, z_top * s),
                    (sign * 0.24 * w * s, d_top * g * s, z_top * s),
                    (sign * 0.26 * w * s, d_low * g * s, z_low * s),
                    (sign * 0.23 * w * s, d_low * g * s, z_low * s)
                ], 0.026 * s, "gold")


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


def bosun_build(ctx):
    """Bosun Brill: a barrel of a man. A massive chest and round belly in an indigo-and-cream striped shirt,
    an open, tar-stained navy waistcoat with mismatched buttons, a thick neck, and a bushy grizzled beard
    with beaded braids spilling down his chest. A charcoal watch cap stuck with pins, a tarnished gold
    hoop, and an anchor tattoo on his right cheek. A brass bosun's call on a hemp cord, a coil of rope
    over his right shoulder, and a sagging belt with a knife, a marlinspike and a ring of rusted keys.
    Rolled sleeves over tattooed forearms, huge hands, patched trousers and cord-bound sea boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sides = q["torso"]

    def ring(rx, ry, z, dy=0.0):
        return [(x, y + dy * g * s, z_) for x, y, z_ in _body_ring(ctx, rx, ry, z, sides)]

    # The shirt, in horizontal stripes: chest and the belly below it.
    chest_rows = [(0.27, 0.2, 1.06, -0.02), (0.31, 0.23, 1.14, -0.02), (0.33, 0.235, 1.22, -0.01), (0.32, 0.22, 1.3, 0.0), (0.2, 0.15, 1.38, 0.0)]
    belly_rows = [(0.26, 0.2, 0.84, -0.02), (0.29, 0.23, 0.89, -0.05), (0.31, 0.25, 0.95, -0.06), (0.31, 0.25, 1.01, -0.05), (0.27, 0.2, 1.1, -0.02)]
    if not hq:
        chest_rows = [chest_rows[i] for i in (0, 2, 4)]
        belly_rows = [belly_rows[i] for i in (0, 1, 2, 4)]
    stripe = lambda i, _j: "faction_a" if i % 2 else "faction_b"
    with mb.bound_to("chest"):
        mb.loft([ring(*r) for r in chest_rows], stripe, smooth=hq)
    with mb.bound_to("spine"):
        mb.loft([ring(*r) for r in belly_rows], stripe, smooth=hq)

    def front_y(z):
        # How far forward the shirt is at height z (unscaled), down the middle.
        table = [(r[2], (r[1] - r[3]) * (0.966 if hq else 1.0)) for r in chest_rows]
        for (z0, d0), (z1, d1) in zip(table, table[1:]):
            if z0 <= z <= z1:
                return -(d0 + (d1 - d0) * (z - z0) / (z1 - z0)) * g * s
        return -table[0][1] * g * s

    # The open waistcoat: a thick shell with the front left open, over chest and belly.
    points = 9 if hq else 5
    wall = 0.022

    def vest_rings(rows, opening):
        out = []
        for rx, ry, z, dy in rows:
            def arc(rx_, ry_, backward):
                pts = []
                for k in range(points):
                    a = math.radians(270 + opening + (360 - 2 * opening) * k / (points - 1))
                    pts.append((rx_ * w * s * math.cos(a), (ry_ * math.sin(a) + dy) * g * s, z * s))
                return pts[::-1] if backward else pts
            out.append(arc(rx, ry, False) + arc(rx - wall, ry - wall, True))
        return out

    vest_chest = [(0.295, 0.215, 1.06, -0.02), (0.35, 0.255, 1.22, -0.01), (0.225, 0.17, 1.37, 0.0)]
    vest_belly = [(0.305, 0.25, 0.9, -0.05), (0.33, 0.275, 0.97, -0.06), (0.295, 0.215, 1.08, -0.02)]
    with mb.bound_to("chest"):
        mb.loft(vest_rings(vest_chest, 34), "navy", smooth=False)
    with mb.bound_to("spine"):
        mb.loft(vest_rings(vest_belly, 42), "navy", smooth=False)
        # Mismatched buttons down the left edge.
        a = math.radians(270 + 42)
        for k, (z, color) in enumerate(((1.05, "brass"), (0.99, "iron_light"), (0.95, "brass")) if hq else ((1.0, "brass"),)):
            for (z0, *r0), (z1, *r1) in zip([(r[2], r[0], r[1], r[3]) for r in vest_belly], [(r[2], r[0], r[1], r[3]) for r in vest_belly[1:]]):
                if z0 <= z <= z1:
                    t = (z - z0) / (z1 - z0)
                    rx, ry, dy = (u + (v - u) * t for u, v in zip(r0, r1))
            face = 1.0 if hq else 0.93
            mb.sphere((rx * w * s * math.cos(a) * face, (ry * math.sin(a) * face + dy) * g * s - 0.004 * s, z * s), 0.016 * s, 5 if hq else 4, 3, color, smooth=False)

    # A thick neck.
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.42 * s), 0.115 * s * g, 0.105 * s * g, sides=8 if hq else 6, color=ctx.hero.skin)

    with mb.bound_to("head"):
        # The beard under the jaw: a bushy mass, grizzled grey.
        mb.sphere(_at(ctx, 0, -0.1, -0.15), (0.15 * s, 0.12 * s, 0.12 * s), 8 if hq else 6, 4 if hq else 3, ctx.hero.hair, smooth=False)
        mb.plate([_at(ctx, -0.15, -0.14, -0.05), _at(ctx, 0.15, -0.14, -0.05), _at(ctx, 0.13, -0.19, -0.2), _at(ctx, 0, -0.21, -0.25), _at(ctx, -0.13, -0.19, -0.2)], 0.06 * s, ctx.hero.hair)
        # A charcoal watch cap with a turned-up cuff, pins stuck in its side.
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.04, 0))):
            mb.lathe([(0.235 * s, 0.115 * s), (0.236 * s, 0.17 * s)], q["head_s"], "cloth_black", smooth=False)
            mb.lathe([(0.226 * s, 0.168 * s), (0.212 * s, 0.24 * s), (0.15 * s, 0.3 * s), (0.04 * s, 0.322 * s)], q["head_s"], "faction_c", smooth=hq)
        if hq:
            for theta, z, r in ((-55, 0.25, 0.2), (-30, 0.21, 0.214)):
                c, n = math.cos(math.radians(theta)), math.sin(math.radians(theta))
                base, tip = _at(ctx, r * 0.9 * c, 0.04 + r * 0.9 * n, z), _at(ctx, r * 1.18 * c, 0.04 + r * 1.18 * n, z + 0.04)
                mb.tube(base, tip, 0.005 * s, sides=3, color="rust")
                mb.sphere(tip, 0.01 * s, 4, 3, "iron_light", smooth=False)
        # A heavy, tarnished gold hoop in his left ear.
        hoop = [_at(ctx, 0.198 + 0.03 * math.cos(t), -0.01, -0.09 + 0.03 * math.sin(t)) for t in [2 * math.pi * k / 6 for k in range(6)]]
        mb.path(hoop + [hoop[0]], [0.008 * s] * 7, 4 if hq else 3, "gold_dark")
        if hq:
            # Squinting lids, a bulbous sea-worn nose, and a faded indigo anchor on his right cheek.
            for sign in (1, -1):
                mb.sphere(_at(ctx, sign * 0.078, -0.176, 0.046), (0.05 * s, 0.016 * s, 0.016 * s), 8, 3, ctx.hero.skin, smooth=False)
            mb.sphere(_at(ctx, 0, -0.205, -0.035), (0.046 * s, 0.042 * s, 0.044 * s), 8, 4, "skin_mid")
            mb.sphere(_at(ctx, 0.026, -0.215, -0.02), 0.018 * s, 5, 3, "skin_mid", smooth=False)
            tat = [(_at(ctx, -0.1, -0.174, -0.02), _at(ctx, -0.1, -0.172, -0.09)), (_at(ctx, -0.122, -0.166, -0.035), _at(ctx, -0.078, -0.176, -0.035)),
                   (_at(ctx, -0.125, -0.164, -0.07), _at(ctx, -0.1, -0.174, -0.093)), (_at(ctx, -0.1, -0.174, -0.093), _at(ctx, -0.075, -0.178, -0.07))]
            for a, b in tat:
                mb.tube(a, b, 0.004 * s, sides=3, color="faction_a", flat=1.6)
        else:
            mb.box(tuple(_at(ctx, 0, -0.2, -0.04)), (0.08 * s, 0.07 * s, 0.07 * s), "skin_mid")
        # A brown moustache over the grey, so the beard reads grizzled.
        for sign in (1, -1):
            mb.plate([_at(ctx, 0.0, -0.215, -0.075), _at(ctx, sign * 0.11, -0.19, -0.11), _at(ctx, sign * 0.05, -0.212, -0.115)], 0.028 * s, "hair_brown")

    with mb.bound_to("chest"):
        # The beard cascades down his chest: a slab following the shirt, thick and tapering.
        beard = []
        for z, half in ((1.37, 0.15), (1.29, 0.15), (1.2, 0.12), (1.12, 0.06)) if hq else ((1.37, 0.15), (1.24, 0.13), (1.12, 0.05)):
            y = front_y(z)
            beard.append([(-half * s, y - 0.075 * s, z * s), (half * s, y - 0.075 * s, z * s), (half * 0.9 * s, y - 0.01 * s, z * s), (-half * 0.9 * s, y - 0.01 * s, z * s)])
        mb.loft(beard, ctx.hero.hair, smooth=False)
        # A couple of braids in it, bound with tarnished beads and twine.
        for x in (-0.06, 0.06):
            y = front_y(1.12)
            braid = [Vector((x * s, y - 0.05 * s, 1.14 * s)), Vector((x * s, y - 0.07 * s, 1.07 * s)), Vector((x * s, y - 0.09 * s, 1.02 * s))]
            mb.path(braid, [0.016 * s, 0.014 * s, 0.01 * s], 4 if hq else 3, "hair_brown")
            mb.sphere(tuple(braid[1]), 0.016 * s, 5 if hq else 4, 3, "iron_light", smooth=False)
            if hq:
                mb.sphere(tuple(braid[2] + Vector((0, -0.002 * s, 0.012 * s))), 0.012 * s, 4, 3, "rope", smooth=False)

        # A coil of Manila rope slung over his right shoulder, near the neck where the arm can't reach it, and
        # across to his left ribs: separate strands fanning out from the shoulder, front and back.
        def chest_at(z):
            rows = [(r[2], r[0], r[1], r[3]) for r in chest_rows]
            for (z0, *a0), (z1, *a1) in zip(rows, rows[1:]):
                if z0 <= z <= z1:
                    t = (z - z0) / (z1 - z0)
                    return [u + (v - u) * t for u, v in zip(a0, a1)]
            return rows[0][1:]

        def on_surface(x, z, back, lift):
            rx, ry, dy = chest_at(z / s)
            half = rx * w * s
            depth = (ry + (dy if back else -dy)) * g * s * math.sqrt(max(0.05, 1 - (x / half) ** 2)) * (0.966 if hq else 0.9)
            return Vector((x, depth + lift if back else -depth - lift, z))

        # The coil itself hangs on his right shoulder blade: stacked loops lying against his back, each turn
        # offset so the coil reads. One strand runs from it over the shoulder, by the neck, and tucks under the beard.
        cx, cz = -0.15 * w * s, 1.2 * s
        n = 10 if hq else 6
        for k in range(3 if hq else 2):
            rad = (0.12 - 0.012 * k) * s
            loop = []
            for j in range(n):
                t = 2 * math.pi * j / n
                x, z = cx + 0.012 * s * k + rad * math.cos(t), cz - 0.012 * s * k + rad * 1.0 * math.sin(t)
                loop.append(on_surface(x, min(z, 1.36 * s), True, 0.045 * s + 0.03 * s * k))
            mb.path(loop + [loop[0]], [0.022 * s] * (n + 1), 6 if hq else 4, "rope")
        top_x = -0.185 * s
        sling = [on_surface(cx - 0.02 * s, cz + 0.1 * s, True, 0.05 * s), on_surface(top_x, 1.3 * s, True, 0.026 * s),
                 Vector((top_x, 0.1 * s, 1.37 * s)), Vector((top_x, -0.1 * s, 1.37 * s)), on_surface(top_x, 1.3 * s, False, 0.026 * s),
                 on_surface(-0.11 * s, 1.2 * s, False, 0.022 * s)]
        mb.path(sling, [0.022 * s] * len(sling), 6 if hq else 4, "rope")
        # The brass bosun's call on a knotted hemp cord, to the left of the beard.
        x = 0.19 * w * s
        y = front_y(1.2) * math.sqrt(max(0.05, 1 - (x / (0.33 * w * s)) ** 2)) - 0.02 * s
        call = Vector((x, y, 1.2 * s))
        mb.path([Vector((0.09 * s, front_y(1.36) + 0.01 * s, 1.37 * s)), Vector((0.15 * w * s, front_y(1.3) * 0.92 - 0.01 * s, 1.29 * s)), call], [0.007 * s] * 3, 3, "rope")
        mb.tube(call, call + Vector((0.06 * s, -0.004 * s, 0.02 * s)), 0.011 * s, 0.008 * s, sides=5 if hq else 4, color="brass")
        mb.sphere(tuple(call + Vector((0.065 * s, -0.004 * s, 0.022 * s))), 0.02 * s, 6 if hq else 4, 3, "brass", smooth=False)

    with mb.bound_to("hips"):
        # A wide, sagging leather belt with a brass buckle.
        mb.loft([ring(0.26, 0.2, 0.79, -0.02), ring(0.265, 0.205, 0.86, -0.02)], "leather", smooth=hq)
        front = (0.205 + 0.02) * g * s
        mb.box((0, -front - 0.005 * s, 0.83 * s), (0.11 * s, 0.03 * s, 0.08 * s), "brass")
        # A folding knife in its sheath on the right hip.
        mb.box((-0.24 * w * s, -0.17 * g * s, 0.8 * s), (0.05 * s, 0.05 * s, 0.13 * s), "leather_dark")
        if hq:
            mb.tube((-0.24 * w * s, -0.17 * g * s, 0.86 * s), (-0.24 * w * s, -0.17 * g * s, 0.92 * s), 0.014 * s, sides=4, color="wood_mid")
        # A steel marlinspike at the left hip.
        spike_x = (0.28 if hq else 0.25) * w * s
        mb.tube((spike_x, -0.08 * g * s, 0.92 * s), (spike_x + 0.01 * s, -0.1 * g * s, 0.62 * s), 0.016 * s, 0.003 * s, sides=4, color="iron_light")
        # A ring of giant rusted keys hanging at the front of his left hip.
        at = Vector((0.18 * w * s, (-0.2 if hq else -0.18) * g * s + 0.01 * s, 0.77 * s))
        loop = [at + Vector((0.035 * s * math.cos(t), -0.01 * s * math.sin(t), 0.035 * s * math.sin(t))) for t in [2 * math.pi * k / 6 for k in range(6)]]
        mb.path(loop + [loop[0]], [0.008 * s] * 7, 4 if hq else 3, "rust")
        # A short leather hanger from the belt's lower edge down to the ring.
        half = 0.26 * w * s
        belt_y = -(0.2 * math.sqrt(max(0.05, 1 - (at.x / half) ** 2)) + 0.02) * g * s * (0.966 if hq else 0.9)
        mb.tube(Vector((at.x, belt_y + 0.006 * s, 0.805 * s)), at + Vector((0, -0.01 * s, 0.033 * s)), 0.009 * s, sides=4 if hq else 3, color="leather")
        for k, dx in enumerate((-0.025, 0.0, 0.025) if hq else (-0.015, 0.015)):
            top = at + Vector((dx * s, 0.0, -0.028 * s))
            mb.tube(top, top + Vector((dx * 0.4 * s, -0.005 * s, -0.11 * s)), 0.008 * s, sides=4, color="rust_dark")
            mb.box(tuple(top + Vector((dx * 0.4 * s + 0.012 * s, -0.005 * s, -0.1 * s))), (0.022 * s, 0.01 * s, 0.02 * s), "rust_dark")

    for side, sign in (("L", 1), ("R", -1)):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        wrist, tip = (Vector(p) for p in ctx.joints[f"hand.{side}"][:2])
        bulk = ctx.hero.arm_bulk
        with mb.bound_to(f"upper_arm.{side}"):
            # Round, heavy shoulders, so the silhouette reads as a barrel rather than a box.
            mb.sphere(shoulder + (elbow - shoulder) * 0.12 + Vector((sign * 0.03 * s, 0, 0)), 0.12 * s * g, 8 if hq else 6, 4 if hq else 3, "faction_a", smooth=hq)
            # The rolled-up, frayed sleeve.
            mb.tube(shoulder + (elbow - shoulder) * 0.78, elbow + (elbow - shoulder) * 0.02, 0.07 * s * g * bulk, sides=8 if hq else 4, color="faction_b")
        with mb.bound_to(f"lower_arm.{side}"):
            if hq:
                # Faded tattoos of waves and an anchor.
                mid = elbow + (wrist - elbow) * 0.5
                r = 0.058 * s * g * bulk
                mb.tube(mid + Vector((sign * r * 0.5, -r * 0.88, 0.04 * s)), mid + Vector((sign * r * 0.5, -r * 0.88, -0.05 * s)), 0.006 * s, sides=3, color="faction_a", flat=1.6)
                mb.tube(mid + Vector((sign * r * 0.88, -r * 0.45, 0.0)), mid + Vector((sign * r * 0.88, -r * 0.45, -0.07 * s)), 0.006 * s, sides=3, color="faction_a", flat=1.6)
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
            mb.plate([mid + Vector((-0.05 * s, -r, 0.06 * s)), mid + Vector((0.05 * s, -r, 0.06 * s)), mid + Vector((0.05 * s, -r, -0.05 * s)), mid + Vector((-0.05 * s, -r, -0.05 * s))], 0.02 * s, "canvas_dark")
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
    """Rook: boulder shoulders, huge arms, a flat slab of chest in a sleeveless vest, and traps."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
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

    sides = ctx.q["torso"]
    with mb.bound_to("chest"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.24, 0.14, 1.27), (0.13, 0.1, 1.38), (0.085, 0.08, 1.44))], skin, smooth=hq)
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.255, 0.19, 1.06), (0.32, 0.205, 1.28), (0.16, 0.12, 1.39))], "navy", smooth=hq)
        front = 0.205 * g * s
        # The shirt down the middle of the vest, then a bandolier across it, sized for this chest.
        mb.plate([(-0.085 * s, -front, 1.31 * s), (0.085 * s, -front, 1.31 * s), (0.075 * s, -0.19 * g * s, 1.06 * s), (-0.075 * s, -0.19 * g * s, 1.06 * s)], 0.03 * s, ctx.hero.top)

        def on_chest(u):
            # A point on the front of the vest, running from one shoulder down across to the other side's ribs.
            x = (0.27 - 0.5 * u) * w * s
            z = (1.3 - 0.22 * u) * s
            half = 0.3 * w * s
            depth = (0.2 - 0.02 * u) * g * s
            return Vector((x, -depth * math.sqrt(max(0.05, 1 - (x / half) ** 2)) - 0.012 * s, z))

        strap = [on_chest(k / 6) for k in range(7)]
        mb.path(strap, [0.024 * s] * len(strap), 4, "leather")
        for k in range(5 if hq else 3):
            at = on_chest((k + 0.5) / (5 if hq else 3))
            mb.box(tuple(at + Vector((0, -0.016 * s, 0))), (0.035 * s, 0.02 * s, 0.05 * s), "iron_light")
    with mb.bound_to("spine"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.225, 0.17, 0.97), (0.25, 0.18, 1.1))], "navy", smooth=hq)
    with mb.bound_to("head"):
        for sign in (1, -1):
            # Copper ear guards, worn on the ears.
            mb.sphere(_at(ctx, sign * 0.205, 0.02, 0.0), (0.04 * s, 0.065 * s, 0.075 * s), 6 if hq else 4, 3, "brass", smooth=False)
        if not hq:
            # The LQ skull is shallow at the front, so its moustache is built into the face.
            mb.box(tuple(_at(ctx, 0, -0.105, -0.1)), (0.2 * s, 0.07 * s, 0.045 * s), ctx.hero.hair)
    if hq:
        moustache(ctx)


def torn_shoulder(ctx, color="navy"):
    """Rook: an Armada coat with the rank ripped off one shoulder, loose threads and all."""
    s, w = ctx.s, ctx.w
    with ctx.mb.bound_to("chest"):
        ctx.mb.box((0.28 * w * s, 0, 1.33 * s), (0.2 * s, 0.17 * s, 0.05 * s), "gold_dark", top_scale=0.8)
        ctx.mb.plate([(-0.31 * w * s, -0.1 * s, 1.34 * s), (-0.22 * w * s, -0.1 * s, 1.35 * s), (-0.31 * w * s, 0.06 * s, 1.3 * s)], 0.02, color)


def stormcaller_trainee(ctx):
    """Ivo, the jittery trainee stormcaller: slight, wiry and far too small for the storms he summons.
    Enormous pale-blue eyes, a static-charged bush of dark frizz with a burnt-white streak down the right,
    one brow half singed off, soot smudges and branching Lichtenberg scars down his right cheek and neck.
    A singed linen high collar under an oversized, patched slate oilskin coat worn open over a patchwork
    leather vest laced with copper mesh. Harness belts packed with glowing Leyden jars and brass ampoules,
    copper wire spools, a dangling weather dial and a water-logged journal. A coiled copper-and-brass
    grounding gauntlet on his right arm, a bulky insulated mitt on his left, baggy patched trousers, and
    greased boots trailing grounding chains."""
    import copy
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    right = -1  # The character's right side is -X.

    # ---- hair: a static-charged bush, with a burnt-white streak down the right side.
    hair_cap(ctx)
    with mb.bound_to("head"):
        spikes = 15 if hq else 6
        for k in range(spikes):
            t = k / (spikes - 1)
            a = -1.3 + 2.6 * t  # Across the crown, ear to ear.
            lean = math.sin(k * 2.7) * 0.06
            root = _at(ctx, 0.15 * math.sin(a), 0.05 + 0.08 * math.cos(k * 1.9), 0.11 + 0.1 * math.cos(a))
            tip = _at(ctx, 0.3 * math.sin(a) + lean, 0.07 + 0.12 * math.cos(k * 1.3), 0.26 + 0.13 * math.cos(a) + 0.04 * math.sin(k * 3.1))
            mb.tube(root, tip, 0.07 * s, 0.006 * s, sides=4 if hq else 3, color=hero.hair)
        # The streak cascades down the right temple, frayed at the ends.
        streak = [(-0.17, -0.1, 0.16, -0.27, -0.12, 0.02), (-0.19, -0.04, 0.12, -0.3, -0.06, -0.06), (-0.16, -0.15, 0.2, -0.24, -0.17, 0.05)]
        for x0, y0, z0, x1, y1, z1 in (streak if hq else streak[:1]):
            mb.tube(_at(ctx, x0, y0, z0), _at(ctx, x1, y1, z1), 0.045 * s, 0.006 * s, sides=4 if hq else 3, color="hair_white")
        if hq:
            for x0, y0, z0 in ((-0.27, -0.12, 0.02), (-0.3, -0.06, -0.06)):
                for dz in (-0.04, 0.03):
                    mb.tube(_at(ctx, x0, y0, z0), _at(ctx, x0 - 0.04, y0 - 0.01, z0 + dz), 0.008 * s, 0.002 * s, sides=3, color="hair_gray")

        # ---- face: a slack, breathless mouth, soot, and lightning scars.
        mb.sphere(_at(ctx, 0, -0.176, -0.108), (0.034 * s, 0.012 * s, 0.026 * s), 8 if hq else 4, 3, "eye_dark", smooth=False)
        if hq:
            for x, z, rx, rz in ((0.115, -0.05, 0.03, 0.014), (0.04, -0.16, 0.022, 0.008)):
                mb.sphere(_at(ctx, x, -0.178 + 0.012 * abs(x) * 6, z), (rx * s, 0.004 * s, rz * s), 6, 3, "storm_dark", smooth=False)
            # A Lichtenberg figure branching down the right cheek and on toward the neck.
            trunk = [(-0.09, -0.18, -0.01), (-0.12, -0.165, -0.08), (-0.13, -0.14, -0.16), (-0.12, -0.11, -0.24)]
            mb.path([_at(ctx, *p) for p in trunk], [0.006 * s, 0.005 * s, 0.004 * s, 0.003 * s], 3, "rust")
            for (x0, y0, z0), (dx, dz) in zip(trunk[:3], ((-0.035, -0.02), (0.03, -0.03), (-0.03, -0.035))):
                mb.tube(_at(ctx, x0, y0, z0), _at(ctx, x0 + dx, y0 + 0.008, z0 + dz), 0.004 * s, 0.001 * s, sides=3, color="rust")

    # ---- a thin neck under a frayed, singed linen high collar.
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.42 * s), 0.07 * s, 0.064 * s, sides=8 if hq else 4, color=hero.skin)
        if hq:
            mb.path([(-0.06 * s, -0.045 * s, 1.4 * s), (-0.07 * s, -0.04 * s, 1.36 * s), (-0.06 * s, -0.05 * s, 1.32 * s)], [0.004 * s, 0.003 * s, 0.002 * s], 3, "rust")
    with mb.bound_to("chest"):
        mb.lathe([(0.11 * s, 1.31 * s), (0.125 * s, 1.43 * s)], q["limb"], hero.top, smooth=False, caps=(False, False))
        if hq:
            for k in range(5):
                a = math.radians(200 + 28 * k)
                mb.tube((0.125 * s * math.cos(a), 0.125 * s * math.sin(a), 1.43 * s), (0.13 * s * math.cos(a), 0.13 * s * math.sin(a), 1.455 * s), 0.012 * s, 0.002 * s, sides=3, color="storm_dark")

    # ---- the oversized oilskin coat, worn open over the patchwork vest. Cut for someone bigger.
    big = copy.copy(ctx)
    big.w, big.g = w * 1.16, g * 1.2
    long_coat(big, "storm", "leather", tail_len=0.34)
    with mb.bound_to("chest"):
        # A standing coat collar behind the neck, and shoulders that slump past his own.
        mb.plate([(-0.17 * s, 0.07 * s, 1.36 * s), (0.17 * s, 0.07 * s, 1.36 * s), (0.2 * s, 0.1 * s, 1.52 * s), (-0.2 * s, 0.1 * s, 1.52 * s)], 0.025 * s, "storm")
        for side in (1, -1):
            mb.sphere((side * 0.26 * w * s, 0.0, 1.31 * s), (0.11 * s, 0.13 * g * s, 0.07 * s), 6 if hq else 4, 3, "storm", smooth=False)
        # Copper mesh woven through the vest: bands across the open front.
        for z in ((1.24, 1.16, 1.08) if hq else (1.16,)):
            mb.box((0, -0.205 * g * s, z * s), (0.17 * s, 0.012 * s, 0.022 * s), "rust")
        if hq:
            for x, z, c in ((-0.07, 1.2, "leather_dark"), (0.06, 1.12, "canvas_dark"), (-0.3, 1.0, "leather")):
                y = -0.212 * g * s if abs(x) < 0.2 else -0.16 * g * s
                mb.box((x * s, y, z * s), (0.06 * s, 0.012 * s, 0.06 * s), c)

    # ---- oversized coat cuffs on both arms.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        with mb.bound_to(f"lower_arm.{side}"):
            if side == "L":
                mb.tube(elbow.lerp(wrist, 0.72), elbow.lerp(wrist, 1.02), 0.07 * s, 0.085 * s, sides=8 if hq else 4, color="storm")

    # ---- the right arm: a gauntlet of tightly coiled copper wire and brass rings, to ground his magic.
    elbow, wrist = (Vector(p) for p in ctx.joints["lower_arm.R"])
    with mb.bound_to("lower_arm.R"):
        mb.tube(elbow.lerp(wrist, 0.18), elbow.lerp(wrist, 1.0), 0.06 * s, 0.056 * s, sides=8 if hq else 4, color="rust")
        if hq:
            for k in range(6):
                t = 0.22 + 0.13 * k
                mb.tube(elbow.lerp(wrist, t - 0.025), elbow.lerp(wrist, t + 0.025), 0.068 * s, 0.068 * s, sides=8, color="brass" if k % 2 else "rust_dark")
            # A grounding lead running from the gauntlet back up to the harness.
            shoulder = Vector(ctx.joints["upper_arm.R"][0])
            mb.path([elbow.lerp(wrist, 0.3) + Vector((0, 0.05, 0)) * s, elbow + Vector((0, 0.07, 0.02)) * s, shoulder.lerp(elbow, 0.5) + Vector((0, 0.09, 0)) * s], [0.009 * s] * 3, 3, "rust")
    # A bulky insulated mitt on the left hand: nothing about him matches.
    wrist_l, tip_l = (Vector(p) for p in ctx.joints["hand.L"])
    with mb.bound_to("hand.L"):
        mb.sphere((wrist_l + tip_l) / 2, (0.075 * s, 0.066 * s, 0.09 * s), 8 if hq else 4, 4 if hq else 3, "canvas_dark", smooth=False)
        mb.tube(wrist_l + (wrist_l - tip_l) * 0.15, wrist_l + (tip_l - wrist_l) * 0.2, 0.072 * s, 0.07 * s, sides=8 if hq else 4, color="leather_dark")

    # ---- harness belts packed with stormcatcher gear.
    with mb.bound_to("chest"):
        for sign in (1, -1):
            mb.tube((sign * 0.2 * s, -0.17 * g * s, 1.32 * s), (-sign * 0.16 * s, -0.215 * g * s, 1.02 * s), 0.02 * s, sides=4, color="leather_dark", flat=1.5)
        if hq:
            # Brass ampoules along the left strap, each tip sparking.
            for k in range(4):
                t = (k + 0.6) / 5
                x, y, z = 0.2 - 0.36 * t, -0.17 - 0.045 * t, 1.32 - 0.3 * t
                mb.tube((x * s, (y - 0.02) * g * s, (z - 0.035) * s), (x * s, (y - 0.02) * g * s, (z + 0.035) * s), 0.014 * s, sides=4, color="brass")
                mb.sphere((x * s, (y - 0.02) * g * s, (z + 0.045) * s), 0.011 * s, 4, 3, "lightning", smooth=False)
    with mb.bound_to("hips"):
        # A second, sagging belt, slung low, with the gear hanging off it.
        mb.lathe([(0.205 * w * s, 0.84 * s), (0.205 * w * s, 0.875 * s)], q["torso"], "leather_dark", smooth=False, caps=(False, False))
        jars = ((-0.16, 0.0), (0.0, -0.02), (0.16, 0.01)) if hq else ((-0.12, 0.0),)
        for x, dz in jars:
            centre = Vector((x * s, -0.2 * g * s, (0.79 + dz) * s))
            # Leyden jars: glass full of trapped blue-white static, brass-capped.
            mb.tube(centre + Vector((0, 0, -0.05)) * s, centre + Vector((0, 0, 0.04)) * s, 0.032 * s, 0.03 * s, sides=6 if hq else 4, color="lightning")
            mb.tube(centre + Vector((0, 0, 0.04)) * s, centre + Vector((0, 0, 0.065)) * s, 0.034 * s, 0.026 * s, sides=6 if hq else 4, color="brass")
            if hq:
                mb.tube(centre + Vector((0, 0, 0.065)) * s, centre + Vector((0, 0, 0.1)) * s, 0.005 * s, sides=3, color="brass")
                mb.sphere(centre + Vector((0, 0, 0.105)) * s, 0.01 * s, 4, 3, "brass", smooth=False)
        if hq:
            # A spool of copper wire on his right hip, its loose end trailing.
            spool = Vector((-0.24 * w * s, -0.06 * g * s, 0.8 * s))
            mb.tube(spool + Vector((0.03, 0, 0)) * s, spool + Vector((-0.03, 0, 0)) * s, 0.05 * s, sides=8, color="rust")
            mb.tube(spool + Vector((0.035, 0, 0)) * s, spool + Vector((-0.035, 0, 0)) * s, 0.02 * s, sides=6, color="brass")
            mb.path([spool + Vector((-0.02, -0.04, -0.02)) * s, spool + Vector((-0.02, -0.06, -0.1)) * s, spool + Vector((0.01, -0.05, -0.17)) * s], [0.004 * s] * 3, 3, "rust")
            # A brass weather dial dangling from the left of the belt on a short chain.
            dial = Vector((0.23 * w * s, -0.12 * g * s, 0.72 * s))
            mb.tube(dial + Vector((0, 0, 0.13)) * s, dial + Vector((0, 0, 0.05)) * s, 0.005 * s, sides=3, color="iron_light")
            with mb.xf(Matrix.Translation(dial) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.lathe([(0.05 * s, -0.012 * s), (0.05 * s, 0.012 * s)], 8, "brass", smooth=False)
            mb.box(tuple(dial + Vector((0, -0.013, 0)) * s), (0.07 * s, 0.004 * s, 0.07 * s), "parchment")
            mb.box(tuple(dial + Vector((0.01, -0.016, 0.01)) * s), (0.006 * s, 0.003 * s, 0.04 * s), "eye_dark")
            # A water-logged journal crammed into the back of the belt, pages fanned.
            book = Vector((0.06 * s, 0.2 * g * s, 0.86 * s))
            mb.box(tuple(book), (0.15 * s, 0.05 * s, 0.11 * s), "leather")
            mb.box(tuple(book + Vector((0.004, 0, 0.004)) * s), (0.14 * s, 0.055 * s, 0.1 * s), "parchment")

    # ---- baggy, patched trousers tucked into bulky greased boots trailing grounding chains.
    _boot_cuffs(ctx, "leather_dark", flare=1.22)
    for side, sign in (("L", 1), ("R", -1)):
        hip, knee = (Vector(p) for p in ctx.joints[f"thigh.{side}"][:2])
        if hq:
            with mb.bound_to(f"thigh.{side}"):
                at = hip.lerp(knee, 0.55)
                mb.box(tuple(at + Vector((sign * 0.0, -0.095 * g * s * hero.leg_bulk, 0))), (0.07 * s, 0.01 * s, 0.08 * s), "canvas_dark" if side == "L" else "leather")
        ankle = Vector(ctx.joints[f"foot.{side}"][0])
        with mb.bound_to(f"foot.{side}"):
            heel = ankle + Vector((0, 0.07, -0.02)) * s
            ground = Vector((ankle.x + sign * 0.03 * s, ankle.y + 0.24 * s, 0.01 * s))
            mb.tube(heel + Vector((0.06, 0, 0.04)) * s, heel + Vector((-0.06, 0, 0.04)) * s, 0.012 * s, sides=4, color="iron")
            if hq:
                links = 4
                for k in range(links):
                    p0, p1 = heel.lerp(ground, k / links), heel.lerp(ground, (k + 1) / links)
                    mb.tube(p0, p1, 0.011 * s, sides=4, color="iron_light", flat=0.5 if k % 2 else 2.0)
            else:
                mb.tube(heel, ground, 0.012 * s, sides=3, color="iron_light")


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


def master_gunner(ctx):
    """Hask, the pressed master gunner: broad, heavily muscled and utterly still. A shaved, soot-weathered
    skull ruled with black tally-mark tattoos from the right temple down the neck and in rows down both
    forearms. An angular, grim face: powder stippling, a flash burn, salt-and-ash stubble on a set jaw, and a
    vertical scar through the left brow over a milky, blind eye. A sleeveless off-white linen shirt under a
    scorched bull-hide gunner's apron on leather straps and tarnished brass buckles. A cracked bandolier with
    brass powder flasks, a horn priming flask and iron priming spikes. A riveted press-gang shackle on his
    right wrist, its chain snapped to a few links. A wide soot-dark belt with canvas shot pouches and coils of
    smouldering slow-match, tar-stained dark canvas breeches, and huge rope-callused hands."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    skin = hero.skin
    sides = q["torso"]
    detail = (8, 4) if hq else (6, 3)
    ink = "eye_dark"

    # ---- arms: boulder shoulders, heavy biceps and forearms, bare from the shoulder.
    for side in ("L", "R"):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        wrist = Vector(ctx.joints[f"lower_arm.{side}"][1])
        belly = shoulder.lerp(elbow, 0.55)
        with mb.bound_to(f"upper_arm.{side}"):
            mb.sphere(shoulder.lerp(elbow, 0.1), 0.155 * s, *detail, skin, smooth=hq)  # Deltoid.
            mb.sphere(belly + Vector((0, -0.04, 0)) * s, 0.118 * s, *detail, skin, smooth=hq)  # Bicep.
            if hq:
                mb.sphere(belly + Vector((0, 0.04, 0)) * s, 0.104 * s, *detail, skin, smooth=True)  # Tricep.
        if hq:
            with mb.bound_to(f"lower_arm.{side}"):
                mb.sphere(elbow.lerp(wrist, 0.3), 0.104 * s, *detail, skin, smooth=True)

    # ---- torso: traps climbing into a thick neck, and a slab of chest in the sleeveless linen shirt.
    shirt = ((0.255, 0.19, 1.06), (0.32, 0.205, 1.28), (0.17, 0.125, 1.38))
    with mb.bound_to("chest"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.24, 0.14, 1.27), (0.13, 0.1, 1.38), (0.085, 0.08, 1.44))], skin, smooth=hq)
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in shirt], hero.top, smooth=hq)
    with mb.bound_to("spine"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.225, 0.17, 0.97), (0.25, 0.18, 1.1))], hero.top, smooth=hq)
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.45 * s), 0.112 * s * g, 0.1 * s * g, sides=8 if hq else 6, color=skin)

    # ---- the bull-hide apron: a thick panel over the front, bib to knees, scorched.
    bib = [(0.27, 0.215, 1.06, 46), (0.31, 0.228, 1.18, 38), (0.33, 0.225, 1.3, 28)]
    waist = [(0.26, 0.215, 0.95, 48), (0.27, 0.215, 1.07, 46)]
    skirt = [(0.26, 0.218, 0.96, 50), (0.27, 0.235, 0.78, 50), (0.28, 0.25, 0.57, 47)]
    with mb.bound_to("chest"):
        mb.loft(_front_shell(ctx, bib), "leather", smooth=False)
    with mb.bound_to("spine"):
        mb.loft(_front_shell(ctx, waist), "leather", smooth=False)
    with mb.bound_to("hips"):
        mb.loft(_front_shell(ctx, skirt), "leather", smooth=False)

    torso_front = waist[:1] + bib
    with mb.bound_to("chest"):
        # Heavy neck strap from the bib's corners up round the back of the neck, on tarnished brass buckles.
        corner_x = 0.33 * w * s * math.sin(math.radians(28))
        for sign in (1, -1):
            corner = Vector((sign * corner_x, _front_y(ctx, bib, corner_x, 1.3 * s) - 0.004 * s, 1.29 * s))
            strap = [corner, Vector((sign * 0.15, -0.12, 1.43)) * s, Vector((sign * 0.12, 0.11, 1.44)) * s, Vector((0, 0.15, 1.43)) * s]
            mb.path(strap, [0.016 * s] * 4, 4 if hq else 3, "leather_dark")
            mb.box(tuple(corner + Vector((0, -0.01, 0.0)) * s), (0.05 * s, 0.014 * s, 0.045 * s), "gold_dark")
            if hq:
                mb.box(tuple(corner + Vector((0, -0.018, 0.0)) * s), (0.03 * s, 0.008 * s, 0.026 * s), "leather_dark")
        if hq:
            # Scorch marks burnt into the hide.
            for x, z, rx, rz in ((0.09, 1.21, 0.045, 0.03), (-0.13, 1.11, 0.03, 0.04), (0.02, 1.27, 0.022, 0.016)):
                mb.sphere((x * s, _front_y(ctx, bib, x * s, z * s), z * s), (rx * s, 0.006 * s, rz * s), 6, 3, "leather_dark", smooth=False)
    if hq:
        with mb.bound_to("hips"):
            for x, z, rx, rz in ((0.1, 0.7, 0.05, 0.035), (-0.08, 0.6, 0.035, 0.05), (0.16, 0.58, 0.02, 0.02)):
                mb.sphere((x * s, _front_y(ctx, skirt, x * s, z * s), z * s), (rx * s, 0.006 * s, rz * s), 6, 3, "rust_dark", smooth=False)

    # ---- a cracked leather bandolier from his left shoulder down to his right hip.
    def on_front(u):
        x = (0.19 - 0.46 * u) * w * s
        z = (1.3 - 0.33 * u) * s
        return Vector((x, _front_y(ctx, torso_front, x, z) - 0.014 * s, z))

    with mb.bound_to("chest"):
        over = [Vector((0.22 * w, 0.02 * g, 1.42)) * s, Vector((0.21 * w, -0.13 * g, 1.38)) * s]
        front = [on_front(k / 6) for k in range(7)]
        mb.path(over + front, [0.028 * s] * (len(over) + len(front)), 4 if hq else 3, "leather_dark")
        if hq:
            back = [over[0], Vector((0.19 * w, 0.17 * g, 1.34)) * s, Vector((0.0, 0.235 * g, 1.18)) * s, Vector((-0.2 * w, 0.2 * g, 1.02)) * s]
            mb.path(back, [0.028 * s] * 4, 4, "leather_dark")
            # Cracks in the old leather.
            for u in (0.18, 0.55):
                at = on_front(u)
                mb.box(tuple(at + Vector((0, -0.012, 0)) * s), (0.05 * s, 0.006 * s, 0.006 * s), "leather")
            # Brass powder-measuring flasks.
            for u in (0.3, 0.45, 0.6):
                at = on_front(u) + Vector((0, -0.03, 0)) * s
                mb.tube(at + Vector((0, 0, -0.045)) * s, at + Vector((0, 0, 0.035)) * s, 0.024 * s, 0.02 * s, sides=6, color="brass", flat=0.7)
                mb.tube(at + Vector((0, 0, 0.035)) * s, at + Vector((0, 0, 0.065)) * s, 0.008 * s, 0.006 * s, sides=4, color="iron_light")
            # Slender iron priming spikes tucked under the strap, ring heads up.
            for k in range(3):
                at = on_front(0.08 + 0.05 * k) + Vector((0, -0.016, 0)) * s
                mb.tube(at + Vector((0, 0, 0.06)) * s, at + Vector((0.01, 0, -0.08)) * s, 0.006 * s, 0.001 * s, sides=3, color="iron_light")
                mb.tube(at + Vector((-0.01, 0, 0.07)) * s, at + Vector((0.01, 0, 0.07)) * s, 0.01 * s, sides=4, color="iron", flat=0.4)
            # A curved horn priming flask hung at the bottom of the strap, brass-capped.
            hang = on_front(0.92) + Vector((0, -0.03, -0.02)) * s
            horn = [hang, hang + Vector((0.06, -0.025, -0.07)) * s, hang + Vector((0.14, -0.02, -0.09)) * s, hang + Vector((0.2, -0.01, -0.06)) * s]
            mb.path(horn, [0.032 * s, 0.028 * s, 0.018 * s, 0.006 * s], 6, "parchment")
            mb.tube(hang + Vector((-0.012, 0.004, 0.012)) * s, hang + Vector((0.008, -0.004, -0.012)) * s, 0.036 * s, sides=6, color="brass")
        else:
            at = on_front(0.45) + Vector((0, -0.025, 0)) * s
            mb.box(tuple(at), (0.05 * s, 0.03 * s, 0.08 * s), "brass")

    # ---- a wide, soot-darkened belt over the apron: canvas shot pouches and coils of slow-match.
    with mb.bound_to("hips"):
        mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.26, 0.235, 0.85), (0.265, 0.24, 0.96))], "leather_dark", smooth=False)
        mb.box((0, -0.27 * g * s, 0.905 * s), (0.09 * s, 0.02 * s, 0.08 * s), "iron")
        for x in ((0.17, -0.19) if hq else (-0.19,)):
            px = x * w * s
            py = -0.235 * g * s * math.sqrt(max(0.05, 1 - (px / (0.26 * w * s)) ** 2)) - 0.035 * s
            mb.box((px, py, 0.82 * s), (0.1 * s, 0.06 * s, 0.11 * s), "canvas_dark")
            mb.box((px, py - 0.005 * s, 0.86 * s), (0.105 * s, 0.065 * s, 0.035 * s), "leather_dark")
        coil_x = 0.265 * w * s + 0.012 * s
        for k in range(2 if hq else 1):
            n = 9 if hq else 6
            loop = [Vector((coil_x + 0.025 * k * s, 0.02 * s + 0.065 * s * math.cos(2 * math.pi * j / (n - 1)), 0.835 * s + 0.065 * s * math.sin(2 * math.pi * j / (n - 1)))) for j in range(n)]
            mb.path(loop, [0.013 * s] * n, 4 if hq else 3, "rope")
        if hq:
            # The match's loose end, still smouldering.
            tail = [Vector((coil_x + 0.04 * s, 0.02 * s, 0.77 * s)), Vector((coil_x + 0.05 * s, -0.02 * s, 0.715 * s)), Vector((coil_x + 0.045 * s, -0.05 * s, 0.675 * s))]
            mb.path(tail, [0.012 * s] * 3, 4, "rope")
            mb.sphere(tail[-1], 0.014 * s, 4, 3, "ember", smooth=False)

    # ---- the press-gang shackle, locked on his right wrist, its chain snapped to a few links.
    elbow_r, wrist_r = (Vector(p) for p in ctx.joints["lower_arm.R"])
    with mb.bound_to("lower_arm.R"):
        mb.tube(elbow_r.lerp(wrist_r, 0.78), elbow_r.lerp(wrist_r, 0.99), 0.1 * s, sides=8 if hq else 5, color="iron")
        axis = (wrist_r - elbow_r).normalized()
        out = Vector((-0.5, -1, 0)).normalized()
        out = (out - axis * out.dot(axis)).normalized()
        side_v = axis.cross(out)
        if hq:
            for k in range(4):
                a = 2 * math.pi * (k + 0.5) / 4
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
            mb.sphere(wrist.lerp(tip, 0.5), (0.074 * s, 0.064 * s, 0.09 * s), 8 if hq else 4, 4 if hq else 3, skin, smooth=hq)

    # ---- tar-stained breeches into heavy boots.
    _boot_cuffs(ctx, "leather", flare=1.16)

    # ---- the head: shaved, angular, stubbled, scarred.
    with mb.bound_to("head"):
        # Salt-and-ash stubble over a broad, set jaw.
        mb.sphere(_at(ctx, 0, -0.07, -0.115), (0.17 * s, 0.108 * s, 0.088 * s), 8 if hq else 6, 4 if hq else 3, "rock", smooth=hq)
        if hq:
            # A heavy brow ridge, a mouth pressed into a tight line, and a vertical scar through the left brow.
            mb.box(tuple(_at(ctx, 0, -0.178, 0.078)), (0.25 * s, 0.03 * s, 0.03 * s), skin)
            mb.box(tuple(_at(ctx, 0, -0.183, -0.1)), (0.08 * s, 0.012 * s, 0.009 * s), ink)

            def skull(x, z, lift=0.004):
                y = -0.2 * math.sqrt(max(0.0, 1 - (x / 0.2) ** 2 - (z / 0.22) ** 2))
                return _at(ctx, x, y - lift, z)

            mb.path([skull(0.094, 0.13), _at(ctx, 0.088, -0.208, 0.085), _at(ctx, 0.082, -0.2, 0.03), skull(0.076, -0.04)], [0.004 * s, 0.008 * s, 0.008 * s, 0.003 * s], 3, "skin_light")

            # Black-powder stippling and an old flash burn.
            for x, z in ((-0.12, -0.03), (-0.1, -0.06), (-0.14, -0.06), (0.12, -0.05), (0.04, 0.12), (-0.05, 0.15)):
                mb.sphere(skull(x, z), 0.006 * s, 4, 3, ink, smooth=False)
            mb.sphere(skull(0.125, -0.04, 0.0), (0.03 * s, 0.006 * s, 0.022 * s), 6, 3, "rust", smooth=False)

            # Tally marks: rows starting at his right temple and trailing back and down the side of the skull.
            def skull_row(az0, el0):
                def frame(u, v):
                    az, el = az0 - 0.075 * u, el0 + 0.11 * v
                    lift = 1.03
                    return _at(ctx, 0.2 * math.sin(az) * math.cos(el) * lift, -0.2 * math.cos(az) * math.cos(el) * lift, 0.22 * math.sin(el) * lift)
                return frame

            for az0, el0, groups in ((-1.12, 0.44, 2), (-1.2, 0.2, 2), (-1.55, -0.08, 1), (-1.85, -0.34, 1)):
                _tallies(mb, skull_row(az0, el0), groups, ink, 0.005 * s)
    if hq:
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

            with mb.bound_to(f"lower_arm.{side}"):
                for t0 in (0.18, 0.5):
                    _tallies(mb, arm_row(t0), 1, ink, 0.005 * s)



def _on_skull(ctx, x, z, lift=0.004):
    """A point on the front of the skull at head-relative (x, z), lifted off it."""
    y = -0.2 * math.sqrt(max(0.0, 1 - (x / 0.2) ** 2 - (z / 0.22) ** 2))
    return _at(ctx, x, y - lift, z)


def ship_surgeon(ctx):
    """Wren, the gaunt ship's surgeon: tall and nearly skeletal, pallid from months below deck. A shaved skull,
    sharp cheekbones, and fine clinical tally marks on the right temple, down a corded neck and round both
    bony wrists. Black catgut sutures across the lower face and left jaw pull his mouth into a thin, calm smile;
    the left eye is milky and scarred over, the right dark and unblinking. A leather headband with a flip-up
    brass loupe. A collarless linen shirt with the sleeves rolled past the elbows under a cracked, stained
    leather surgeon's apron on a neck strap and brass rings. A tooled apothecary bandolier of scalpels,
    forceps, a cauterising iron, suture spools and corked vials, two glowing green. A weathered belt with a
    stained rag and a roll of bandages, dark fitted breeches, long stained fingers, and a curved silver suture
    needle trailing catgut pinched in his left hand."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    skin = hero.skin
    ink = "eye_dark"

    # ---- a long, corded neck.
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.47 * s), 0.064 * s, 0.058 * s, sides=8 if hq else 5, color=skin)
        if hq:
            for sign in (1, -1):
                mb.tube((sign * 0.05 * s, 0.0, 1.45 * s), (sign * 0.018 * s, -0.062 * s, 1.31 * s), 0.013 * s, 0.01 * s, sides=4, color=skin)

    # ---- the head: shaved, all cheekbone, sutured into a smile.
    with mb.bound_to("head"):
        for sign in (1, -1):
            mb.sphere(_on_skull(ctx, sign * 0.118, -0.03, -0.006), (0.05 * s, 0.022 * s, 0.024 * s), 6 if hq else 4, 3, skin, smooth=False)
        # A leather headband round the brow, a brass loupe flipped up over the right eye.
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0, 0))):
            mb.lathe([(0.172 * s, 0.125 * s), (0.12 * s, 0.185 * s)], q["head_s"], "leather", smooth=False, caps=(False, False))
        hinge = _on_skull(ctx, -0.075, 0.15, 0.03)
        mb.tube(hinge, hinge + Vector((0, -0.05, 0.035)) * s, 0.026 * s, 0.03 * s, sides=8 if hq else 4, color="brass")
        mb.sphere(hinge + Vector((0, -0.052, 0.036)) * s, (0.024 * s, 0.006 * s, 0.024 * s), 6 if hq else 4, 3, "cloud_shade", smooth=False)
        if hq:
            # The mouth, a thin line hauled up at its left corner by black catgut sutures across the jaw.
            mb.path([_on_skull(ctx, x, z) for x, z in ((-0.045, -0.104), (0.0, -0.108), (0.038, -0.098), (0.058, -0.082))], [0.004 * s] * 4, 3, ink)
            wound = [(0.058, -0.082), (0.09, -0.11), (0.125, -0.1), (0.15, -0.13), (0.17, -0.1)]
            mb.path([_on_skull(ctx, x, z, 0.002) for x, z in wound], [0.005 * s] * len(wound), 3, "wood_red")
            for (x0, z0), (x1, z1) in zip(wound, wound[1:]):
                x, z = (x0 + x1) / 2, (z0 + z1) / 2
                dx, dz = z1 - z0, -(x1 - x0)
                n = math.hypot(dx, dz) / 0.018
                mb.tube(_on_skull(ctx, x - dx / n, z - dz / n, 0.006), _on_skull(ctx, x + dx / n, z + dz / n, 0.006), 0.0035 * s, sides=3, color=ink)
            # The old scar over the blind left eye.
            mb.path([_on_skull(ctx, 0.11, 0.08), _at(ctx, 0.095, -0.196, 0.03), _on_skull(ctx, 0.07, -0.04)], [0.003 * s, 0.006 * s, 0.003 * s], 3, "skin_mid")

            # Fine, clinical tally marks in neat rows across the right temple.
            def temple_row(az0, el0):
                def frame(u, v):
                    az, el = az0 - 0.06 * u, el0 + 0.09 * v
                    return _at(ctx, 0.206 * math.sin(az) * math.cos(el), -0.206 * math.cos(az) * math.cos(el), 0.226 * math.sin(el))
                return frame

            for az0, el0, groups in ((-1.1, 0.36, 2), (-1.2, 0.16, 2), (-1.55, -0.06, 1)):
                _tallies(mb, temple_row(az0, el0), groups, ink, 0.0035 * s, gap=5.4)
    if hq:
        # ...down the right side of the neck...
        r = 0.066 * s
        with mb.bound_to("neck"):
            for z0 in (1.4, 1.34):
                _tallies(mb, lambda u, v, z0=z0: Vector((-r * math.sin(0.9 + 0.16 * u), 0.01 * s - r * math.cos(0.9 + 0.16 * u), (z0 + 0.035 * v) * s)), 1, ink, 0.0035 * s)

    # ---- sleeves rolled past bony elbows; tally marks round both wrists; long, stained fingers.
    for side, sign in (("L", 1), ("R", -1)):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r0 = 0.062 * s * g * hero.arm_bulk
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.04), elbow.lerp(wrist, 0.22), r0 * 1.45, r0 * 1.35, sides=8 if hq else 4, color=hero.top)
            if hq:
                mb.sphere(elbow + Vector((0, 0.03, 0)) * s, 0.04 * s, 5, 3, skin, smooth=False)  # The bony point of the elbow.
                axis = (wrist - elbow).normalized()
                n = Vector((sign * 0.6, -1, 0)).normalized()
                n = (n - axis * n.dot(axis)).normalized()
                b = axis.cross(n)
                rw = 0.05 * s * g * hero.arm_bulk + 0.004 * s

                def wrist_row(u, v, elbow=elbow, wrist=wrist, n=n, b=b, rw=rw):
                    phi = (u - 2.0) * 0.26
                    return elbow.lerp(wrist, 0.74 + 0.12 * v) + (n * math.cos(phi) + b * math.sin(phi)) * rw * 1.04
                _tallies(mb, wrist_row, 1, ink, 0.0035 * s)
        if hq:
            hand_w, hand_t = (Vector(p) for p in ctx.joints[f"hand.{side}"])
            along = (hand_t - hand_w).normalized()
            with mb.bound_to(f"hand.{side}"):
                for k in range(4):
                    root = hand_w.lerp(hand_t, 0.7) + Vector((-sign * 0.012, -0.03 + 0.02 * k, 0)) * s
                    knuckle = root + along * 0.06 * s + Vector((-sign * 0.012, 0, 0)) * s
                    tip = knuckle + along * 0.035 * s + Vector((-sign * 0.016, 0, 0)) * s
                    mb.tube(root, knuckle, 0.011 * s, 0.009 * s, sides=3, color=skin)
                    mb.tube(knuckle, tip, 0.009 * s, 0.007 * s, sides=3, color="rust" if k % 2 else "wood_red")
    if hq:
        # The curved silver suture needle pinched in his left hand, trailing black catgut.
        hand_w, hand_t = (Vector(p) for p in ctx.joints["hand.L"])
        pinch = hand_w.lerp(hand_t, 1.1) + Vector((-0.02, -0.05, 0)) * s
        with mb.bound_to("hand.L"):
            arc = [pinch + Vector((0.025 * math.cos(a), -0.025 * math.sin(a), 0.01 * math.sin(a))) * s for a in (0.0, 0.8, 1.6, 2.4, 3.1)]
            mb.path(arc, [0.003 * s, 0.003 * s, 0.003 * s, 0.003 * s, 0.001 * s], 3, "silver")
            mb.path([arc[0], arc[0] + Vector((0.01, -0.01, -0.06)) * s, arc[0] + Vector((-0.005, -0.02, -0.13)) * s], [0.002 * s] * 3, 3, ink)

    # ---- the surgeon's apron: cracked dark leather, stained, on a neck strap and brass rings.
    bib = [(0.25, 0.18, 1.08, 44), (0.3, 0.19, 1.22, 34), (0.3, 0.185, 1.3, 26)]
    waist = [(0.22, 0.17, 0.93, 48), (0.25, 0.18, 1.09, 44)]
    skirt = [(0.22, 0.17, 0.94, 50), (0.235, 0.19, 0.75, 50), (0.245, 0.205, 0.5, 46)]
    with mb.bound_to("chest"):
        mb.loft(_front_shell(ctx, bib, wall=0.016), "leather_dark", smooth=False)
        corner_x = 0.3 * w * s * math.sin(math.radians(26))
        for sign in (1, -1):
            corner = Vector((sign * corner_x, _front_y(ctx, bib, corner_x, 1.3 * s) - 0.006 * s, 1.31 * s))
            ring = [corner + Vector((0.022 * math.cos(a), -0.004, 0.022 * math.sin(a))) * s for a in [2 * math.pi * k / 6 for k in range(7)]]
            if hq:
                mb.path(ring, [0.006 * s] * 7, 3, "brass")
            else:
                mb.box(tuple(corner), (0.04 * s, 0.012 * s, 0.04 * s), "brass")
        strap = [Vector((corner_x, 0, 1.33 * s)), Vector((0.075, -0.04, 1.44)) * s, Vector((0.07, 0.07, 1.45)) * s, Vector((0, 0.09, 1.44)) * s,
                 Vector((-0.07, 0.07, 1.45)) * s, Vector((-0.075, -0.04, 1.44)) * s, Vector((-corner_x, 0, 1.33 * s))]
        for p_ in (strap[0], strap[-1]):
            p_.y = _front_y(ctx, bib, abs(p_.x), 1.3 * s) - 0.008 * s
        mb.path(strap, [0.014 * s] * len(strap), 4 if hq else 3, "leather_dark")
        if hq:
            for x, z, rx, rz, c in ((0.08, 1.15, 0.05, 0.035, "velvet"), (-0.1, 1.24, 0.03, 0.02, "toxic_dark"), (0.11, 1.26, 0.02, 0.025, "velvet")):
                mb.sphere((x * s, _front_y(ctx, bib, x * s, z * s), z * s), (rx * s, 0.005 * s, rz * s), 6, 3, c, smooth=False)
    with mb.bound_to("spine"):
        mb.loft(_front_shell(ctx, waist, wall=0.016), "leather_dark", smooth=False)
    with mb.bound_to("hips"):
        mb.loft(_front_shell(ctx, skirt, wall=0.016), "leather_dark", smooth=False)
        if hq:
            for x, z, rx, rz, c in ((-0.06, 0.66, 0.06, 0.04, "velvet"), (0.09, 0.58, 0.035, 0.05, "abyss"), (0.02, 0.78, 0.03, 0.02, "toxic_dark")):
                mb.sphere((x * s, _front_y(ctx, skirt, x * s, z * s), z * s), (rx * s, 0.005 * s, rz * s), 6, 3, c, smooth=False)
        # The belt sits over the apron: a stained rag tucked on the right, a roll of bandages on the left.
        belt_r = 0.205 * w * s * 1.03
        mb.plate([(-belt_r * 0.82, -belt_r * 0.6, 0.88 * s), (-belt_r * 0.55, -belt_r * 0.86, 0.88 * s), (-belt_r * 0.6, -belt_r * 0.88, 0.66 * s), (-belt_r * 0.9, -belt_r * 0.6, 0.7 * s)], 0.012 * s, "canvas_dark")
        if hq:
            mb.sphere((-belt_r * 0.72, -belt_r * 0.8, 0.74 * s), (0.04 * s, 0.006 * s, 0.03 * s), 5, 3, "velvet", smooth=False)
        roll = Vector((belt_r * 0.9, -belt_r * 0.35, 0.85 * s))
        mb.tube(roll + Vector((0, -0.045, 0)) * s, roll + Vector((0, 0.045, 0)) * s, 0.038 * s, sides=8 if hq else 4, color="cloth_white")
        if hq:
            mb.tube(roll + Vector((0, -0.046, 0)) * s, roll + Vector((0, -0.046, -0.09)) * s, 0.02 * s, sides=4, color="cloth_white", flat=0.3)

    # ---- the tooled apothecary bandolier, from his right shoulder down to his left hip.
    torso_front = waist[:1] + bib

    def on_front(u):
        x = (-0.17 + 0.42 * u) * w * s
        z = (1.3 - 0.33 * u) * s
        return Vector((x, _front_y(ctx, torso_front, x, z) - 0.012 * s, z))

    with mb.bound_to("chest"):
        over = [Vector((-0.2 * w, 0.02 * g, 1.41)) * s, Vector((-0.19 * w, -0.12 * g, 1.37)) * s]
        mb.path(over + [on_front(k / 6) for k in range(7)], [0.024 * s] * 9, 4 if hq else 3, "leather")
        if hq:
            mb.path([over[0], Vector((-0.17 * w, 0.15 * g, 1.33)) * s, Vector((0.0, 0.2 * g, 1.18)) * s, Vector((0.2 * w, 0.17 * g, 1.0)) * s], [0.024 * s] * 4, 4, "leather")
            out = Vector((0, -1, 0))
            # Polished scalpels, blades up.
            for k, u in enumerate((0.1, 0.16)):
                at = on_front(u) + out * 0.016 * s
                mb.tube(at + Vector((0, 0, -0.05)) * s, at + Vector((0, 0, 0.03)) * s, 0.006 * s, sides=3, color="steel")
                mb.tube(at + Vector((0, 0, 0.03)) * s, at + Vector((0.004, 0, 0.065)) * s, 0.008 * s, 0.001 * s, sides=3, color="silver", flat=0.3)
            # Bullet forceps, jaws down.
            at = on_front(0.25) + out * 0.018 * s
            for sx in (1, -1):
                mb.tube(at + Vector((sx * 0.012, 0, 0.05)) * s, at + Vector((sx * 0.002, 0, -0.06)) * s, 0.004 * s, 0.003 * s, sides=3, color="silver")
            # A cauterising iron: a wooden handle and a blackened iron head.
            at = on_front(0.36) + out * 0.02 * s
            mb.tube(at + Vector((0, 0, -0.07)) * s, at + Vector((0, 0, 0.0)) * s, 0.01 * s, sides=4, color="wood_mid")
            mb.tube(at, at + Vector((0, 0, 0.06)) * s, 0.004 * s, sides=3, color="iron")
            mb.sphere(at + Vector((0, 0, 0.068)) * s, (0.014 * s, 0.006 * s, 0.012 * s), 4, 3, "iron", smooth=False)
            # Corked vials: two of glowing green sedative, laudanum, murky antiseptic.
            for u, c in ((0.48, "liftstone"), (0.56, "amber"), (0.64, "liftstone"), (0.72, "toxic")):
                at = on_front(u) + out * 0.022 * s
                mb.tube(at + Vector((0, 0, -0.035)) * s, at + Vector((0, 0, 0.025)) * s, 0.013 * s, sides=5, color=c)
                mb.tube(at + Vector((0, 0, 0.025)) * s, at + Vector((0, 0, 0.04)) * s, 0.01 * s, sides=4, color="wood_light")
            # Wooden spools of waxed suture thread.
            for u in (0.84, 0.93):
                at = on_front(u) + out * 0.022 * s
                mb.tube(at + Vector((-0.02, 0, 0)) * s, at + Vector((0.02, 0, 0)) * s, 0.016 * s, sides=5, color="wood_light")
                mb.tube(at + Vector((-0.014, 0, 0)) * s, at + Vector((0.014, 0, 0)) * s, 0.02 * s, sides=5, color="parchment")
        else:
            at = on_front(0.6) + Vector((0, -0.02, 0)) * s
            mb.box(tuple(at), (0.03 * s, 0.025 * s, 0.06 * s), "liftstone")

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


def _vane_head(ctx, act):
    """Vane's face and hair, constant across the acts (from the newVane reference): golden-brown hair swept up
    and back off the brow with real volume and wavy locks over the ears to the jaw; hazel-green eyes under dark
    brows; a small scar through the right brow; a crooked half-smile pulled up on the left; and the red bandana
    across the forehead, knotted on the right with its tails streaming. From Act 2 the hair is longer and
    half-gathered at the nape with a braided leather cord, and the bandana has a gold-thread hem. In Act 3 the
    hat covers the crown."""
    mb, q, s, hq = ctx.mb, ctx.q, ctx.s, ctx.hq
    hair, red = ctx.hero.hair, "gem_red"
    hair_cap(ctx)
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.1, -0.05), (0.19 * s, 0.125 * s, 0.17 * s), 8 if hq else 5, 4 if hq else 3, hair, smooth=hq)
        if act < 3:
            # Rounded crown volume swept up off the forehead and back over the skull, tapering at the sides.
            mb.sphere(_at(ctx, 0.0, 0.015, 0.175), (0.172 * s, 0.195 * s, 0.125 * s), 10 if hq else 6, 5 if hq else 3, hair, smooth=hq)
            us = (-0.86, -0.44, 0.0, 0.44, 0.86) if hq else (-0.72, 0.0, 0.72)
            for u in us:
                x = u * 0.145
                arch = math.cos(u * math.pi * 0.47)
                bias = 0.01 * u * (1.0 - 0.65 * u * u)
                y_front = -0.165 + 0.06 * (u * u)
                sweep_x = -0.025 * arch
                r_scale = 0.58 + 0.42 * arch
                pts = [
                    _at(ctx, x, y_front, 0.16 + 0.012 * arch),
                    _at(ctx, x * 0.92 + sweep_x * 0.4, y_front + 0.055, 0.192 + 0.082 * arch + bias),
                    _at(ctx, x * 0.84 + sweep_x * 0.8, 0.045, 0.188 + 0.078 * arch + bias),
                    _at(ctx, x * 0.82 + sweep_x, 0.165, 0.155 + 0.04 * arch),
                ]
                radii = [r * r_scale * s for r in (0.044, 0.060, 0.054, 0.024)]
                if not hq:
                    pts = [pts[0], pts[2], pts[3]]
                    radii = [r * r_scale * s for r in (0.048, 0.062, 0.024)]
                mb.path(pts, radii, 6 if hq else 4, hair, smooth=hq)
            if hq:
                # One wave breaks forward over the bandana, on the left.
                mb.path([_at(ctx, 0.04, -0.165, 0.2), _at(ctx, 0.08, -0.215, 0.14), _at(ctx, 0.065, -0.215, 0.09)], [0.03 * s, 0.022 * s, 0.006 * s], 4, hair)
        # Wavy locks over the ears to the jaw, flicking out at the ends. Longer once he's a captain.
        drop = 0.06 if act >= 2 else 0.0
        for sign in (1, -1):
            pts = [_at(ctx, sign * 0.165, -0.06, 0.13), _at(ctx, sign * 0.215, -0.01, 0.02), _at(ctx, sign * 0.205, 0.0, -0.1 - drop), _at(ctx, sign * 0.24, -0.035, -0.17 - drop)]
            radii = [0.05 * s, 0.055 * s, 0.045 * s, 0.012 * s]
            if not hq:
                pts, radii = [pts[0], pts[2], pts[3]], [radii[0], radii[2], radii[3]]
            mb.path(pts, radii, 5 if hq else 3, hair, smooth=hq)
        if act >= 2:
            # Half-gathered at the nape, tied with a braided leather cord.
            tail = [_at(ctx, 0, 0.19, -0.1), _at(ctx, 0, 0.24, -0.2), _at(ctx, 0.01, 0.225, -0.33)]
            mb.path(tail, [0.05 * s, 0.042 * s, 0.012 * s], 5 if hq else 3, hair)
            mb.tube(tail[0].lerp(tail[1], 0.25), tail[0].lerp(tail[1], 0.5), 0.05 * s, 0.047 * s, sides=6 if hq else 4, color="leather_dark")

        # The bandana: a band round the brow, above the eyebrows and hugging the hair at the back.
        n = 16 if hq else 6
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
    """Act 1, the cast-off deckhand, thrown off the Sovereign Gale with nothing. A torn off-white linen shirt,
    ripped open at the collar, sleeves rolled unevenly past the elbows, under a scavenged sleeveless leather
    jerkin with a ghost of darker leather where the First Mate insignia was ripped off the left breast.
    Hemp rope knotted round the waist with a cracked belt, a bone-handled rigging knife and a belaying pin.
    Forearms and knuckles wrapped in tarred cord and linen bandage. Baggy charcoal breeches, the left knee
    torn and stitched shut with black catgut, over worn brown ankle boots bound with twine."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    _vane_head(ctx, 1)

    # ---- the torn shirt's open collar, and the scavenged jerkin.
    _v_neck(ctx, _BASE_CHEST, hero.skin, depth=1.2)
    jerkin_chest = [(0.252, 0.18, 1.07), (0.315, 0.188, 1.28), (0.165, 0.118, 1.37)]
    with mb.bound_to("chest"):
        mb.loft(_open_shell(ctx, jerkin_chest, 28), "leather", smooth=False)
        if hq:
            for sign in (1, -1):
                y0 = _surface_y(ctx, _BASE_CHEST, sign * 0.065 * w * s, 1.35 * s)
                mb.plate([(sign * 0.065 * w * s, y0 - 0.01 * s, 1.35 * s), (sign * 0.13 * w * s, y0 - 0.025 * s, 1.34 * s), (sign * 0.07 * w * s, _surface_y(ctx, _BASE_CHEST, sign * 0.07 * w * s, 1.27 * s) - 0.012 * s, 1.27 * s)], 0.006 * s, hero.top)
        # Where the First Mate insignia was ripped away: darker, unfaded leather ringed with stitch holes.
        x, z = 0.18 * w * s, 1.22 * s
        y = _surface_y(ctx, jerkin_chest, x, z)
        mb.sphere((x, y, z), (0.042 * s, 0.006 * s, 0.036 * s), 6 if hq else 4, 3, "leather_dark", smooth=False)
        if hq:
            for k in range(6):
                a = 2 * math.pi * k / 6
                hx, hz = x + 0.05 * s * math.cos(a), z + 0.044 * s * math.sin(a)
                mb.box((hx, _surface_y(ctx, jerkin_chest, hx, hz) - 0.002 * s, hz), (0.007 * s, 0.006 * s, 0.007 * s), "eye_dark")
    with mb.bound_to("spine"):
        mb.loft(_open_shell(ctx, [(0.212, 0.158, 0.93), (0.252, 0.18, 1.08)], 22), "leather", smooth=False)

    # ---- sleeves rolled unevenly past the elbows; forearms and knuckles wrapped.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r0, r1 = 0.062 * s * g * hero.arm_bulk, 0.05 * s * g * hero.arm_bulk
        radius = lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t  # noqa: E731
        roll = (0.1, 0.27) if side == "L" else (0.0, 0.14)
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, roll[0]), elbow.lerp(wrist, roll[1]), radius(roll[0]) * 1.42, radius(roll[1]) * 1.36, sides=8 if hq else 4, color=hero.top)
            if side == "L":
                mb.tube(elbow.lerp(wrist, 0.55), elbow.lerp(wrist, 0.97), radius(0.55) * 1.12, radius(0.97) * 1.14, sides=8 if hq else 4, color="canvas")
            elif hq:
                axis = (wrist - elbow).normalized()
                n = Vector((0, -1, 0))
                n = (n - axis * n.dot(axis)).normalized()
                b = axis.cross(n)
                spiral = [elbow.lerp(wrist, 0.5 + 0.47 * k / 13) + (n * math.cos(k * 1.5) + b * math.sin(k * 1.5)) * radius(0.5 + 0.47 * k / 13) * 1.08 for k in range(14)]
                mb.path(spiral, [0.008 * s] * 14, 3, "leather_dark")
            else:
                mb.tube(elbow.lerp(wrist, 0.6), elbow.lerp(wrist, 0.95), radius(0.6) * 1.1, radius(0.95) * 1.1, sides=4, color="leather_dark")
        hand_w, hand_t = (Vector(p) for p in ctx.joints[f"hand.{side}"])
        with mb.bound_to(f"hand.{side}"):
            mb.tube(hand_w.lerp(hand_t, 0.38), hand_w.lerp(hand_t, 0.68), 0.062 * s, sides=6 if hq else 4, color="canvas")

    # ---- rope and a cracked belt at the waist, a rigging knife and a belaying pin.
    with mb.bound_to("hips"):
        n = 12 if hq else 6
        for z in ((0.835, 0.812) if hq else (0.825,)):
            loop = [Vector((0.218 * w * s * math.cos(a), 0.16 * g * s * math.sin(a), z * s)) for a in (2 * math.pi * k / n for k in range(n + 1))]
            mb.path(loop, [0.012 * s] * (n + 1), 4 if hq else 3, "rope")
        if hq:
            knot = Vector((0.1 * w * s, -0.16 * g * s * math.sqrt(1 - (0.1 / 0.218) ** 2) - 0.008 * s, 0.82 * s))
            mb.sphere(knot, 0.02 * s, 5, 3, "rope", smooth=False)
            for dx in (-0.012, 0.014):
                mb.path([knot, knot + Vector((dx, -0.008, -0.07)) * s, knot + Vector((dx * 1.6, -0.004, -0.12)) * s], [0.01 * s, 0.009 * s, 0.006 * s], 3, "rope")
            belt_r = 0.205 * w * s * 1.03
            for x in (0.06, -0.11):
                mb.box((x * s, -math.sqrt(belt_r ** 2 - (x * s) ** 2) - 0.002 * s, 0.905 * s), (0.005 * s, 0.006 * s, 0.05 * s), "leather_dark")
        # A bone-handled rigging knife on the right hip, a belaying pin shoved through the back of the belt.
        knife = Vector((-0.205 * w * s, -0.075 * s, 0.9 * s))
        mb.tube(knife, knife + Vector((-0.015, -0.015, -0.17)) * s, 0.017 * s, 0.012 * s, sides=4, color="leather")
        mb.tube(knife, knife + Vector((0.005, 0.0, 0.09)) * s, 0.013 * s, sides=4, color="enamel")
        pin = Vector((0.09 * w * s, 0.215 * s, 1.0 * s))
        mb.tube(pin, pin + Vector((0.02, -0.04, -0.28)) * s, 0.02 * s, 0.015 * s, sides=5 if hq else 3, color="wood_mid")
        mb.sphere(pin + Vector((0, 0, 0.02)) * s, 0.028 * s, 5 if hq else 4, 3, "wood_mid", smooth=False)

    # ---- baggy breeches, gathered over brown ankle boots bound with twine; the stitched tear on the left knee.
    for side, sign in (("L", 1), ("R", -1)):
        knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
        r0, r1 = 0.085 * s * g * hero.leg_bulk, 0.07 * s * g * hero.leg_bulk
        radius = lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t  # noqa: E731
        with mb.bound_to(f"shin.{side}"):
            # One continuous tube: two tubes meeting at a shared ring weld into a doubled cap on export.
            mb.path([knee.lerp(ankle, -0.04), knee.lerp(ankle, 0.5), knee.lerp(ankle, 0.58)], [radius(0.0) * 1.2, radius(0.5) * 1.18, radius(0.58) * 1.02], 8 if hq else 4, hero.legs)
            for t in ((0.66, 0.8) if hq else (0.72,)):
                mb.tube(knee.lerp(ankle, t - 0.015), knee.lerp(ankle, t + 0.015), radius(t) * 1.07, sides=6 if hq else 4, color="rope")
        if hq and side == "L":
            hip, knee_ = (Vector(p) for p in ctx.joints["thigh.L"][:2])
            rt = (0.1 - 0.025 * 0.88) * s * g * hero.leg_bulk + 0.004 * s
            at = hip.lerp(knee_, 0.88) + Vector((0, -rt, 0))
            with mb.bound_to("thigh.L"):
                tear = [at + Vector((dx, 0, dz)) * s for dx, dz in ((-0.04, 0.02), (-0.015, -0.01), (0.005, 0.02), (0.025, -0.012), (0.045, 0.01))]
                mb.path(tear, [0.006 * s] * 5, 3, "rock")
                for p0, p1 in zip(tear, tear[1:]):
                    mid = p0.lerp(p1, 0.5)
                    mb.tube(mid + Vector((0, -0.002, 0.018)) * s, mid + Vector((0, -0.002, -0.018)) * s, 0.003 * s, sides=3, color="eye_dark")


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
        over = Vector((0.21 * w, 0.02, 1.42)) * s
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



def _gorse_hat(ctx):
    """An absurdly oversized tricorn, brass-edged and sitting askew, its feather plume singed and bent."""
    mb, q, s, hq = ctx.mb, ctx.q, ctx.s, ctx.hq
    n = 18 if hq else 9
    place = Matrix.Translation(_at(ctx, 0, 0.02, 0.15)) @ Matrix.Rotation(-0.26, 4, "Y") @ Matrix.Rotation(0.07, 4, "X")
    with mb.bound_to("head"), mb.xf(place):
        rings = []
        for dz in (0.0, 0.03):
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                corner = 0.5 + 0.5 * math.cos(3 * (a + math.pi / 2))
                r = 0.46 * (1.0 + 0.24 * corner)
                ring.append((r * math.cos(a) * s, r * math.sin(a) * s, (dz + 0.13 * (1 - corner)) * s))
            rings.append(ring)
        mb.loft(rings, "leather", smooth=False)
        edge = [a.lerp(b, 0.5) for a, b in zip((Vector(p) for p in rings[0]), (Vector(p) for p in rings[1]))]
        mb.path(edge + edge[:1], [0.012 * s] * (n + 1), 4 if hq else 3, "brass")
        mb.lathe([(0.225 * s, 0.0), (0.215 * s, 0.13 * s), (0.15 * s, 0.2 * s), (0.04 * s, 0.215 * s)], q["head_s"], "leather", smooth=hq)
        # The plume, snapped halfway and burnt at the end.
        plume = [Vector((0.15, 0.06, 0.14)) * s, Vector((0.26, 0.14, 0.32)) * s, Vector((0.33, 0.24, 0.34)) * s, Vector((0.43, 0.36, 0.2)) * s]
        mb.path(plume, [0.022 * s, 0.05 * s, 0.045 * s, 0.012 * s], 5 if hq else 3, "parchment")
        mb.sphere(plume[-1], 0.02 * s, 5 if hq else 4, 3, "rock_dark", smooth=False)
        if hq:
            mb.path([plume[1] + Vector((0, -0.01, 0.03)) * s, plume[2] + Vector((0.01, -0.012, 0.04)) * s, plume[3] + Vector((-0.02, -0.01, 0.06)) * s], [0.02 * s, 0.018 * s, 0.004 * s], 3, "gem_red")


def scrap_captain(ctx):
    """Captain Gorse, the bellowing Scrap-brig rival: a barrel-chested, short-legged blowhard whose belly arrives
    first. Ruddy and sunburnt, with enormous ginger-brown mutton chops bristling out, a wide gap-toothed grin
    with a gold tooth, amber eyes, a bulbous much-broken nose and flushed cheeks. An absurdly oversized tricorn
    worn askew, its plume singed and bent. A long patchwork coat of salvaged sailcloth with riveted scrap-metal
    plates across the shoulders, a gaudy brass-buttoned waistcoat straining over the belly, a sash of stolen
    brocade, a belt hung with a dented brass speaking-trumpet, and oversized cuffed boots."""
    import copy
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero

    # ---- the belly, straining the gaudy waistcoat, with brass buttons down it.
    belly = Vector((0, -0.13 * g * s, 1.0 * s))
    rx, ry, rz = 0.19 * w * s, 0.15 * g * s, 0.2 * s
    with mb.bound_to("spine"):
        mb.sphere(belly, (rx, ry, rz), 10 if hq else 8, 5 if hq else 4, hero.top, smooth=hq)
        for z in ((1.12, 1.04, 0.96, 0.88) if hq else (1.0,)):
            f = math.sqrt(max(0.0, 1 - ((z * s - belly.z) / rz) ** 2))
            mb.sphere((0, belly.y - ry * f - 0.004 * s, z * s), 0.017 * s, 5 if hq else 4, 3, "brass", smooth=False)

    # ---- the patchwork coat, cut wide enough to go round all that, riveted scrap across the shoulders.
    big = copy.copy(ctx)
    big.g = g * 1.25
    long_coat(big, "canvas_dark", hero.top, tail_len=0.4)
    with mb.bound_to("chest"):
        # The waistcoat down the open front, centred: the coat's own opening sits a little off to one side.
        mb.loft(_front_shell(big, [(0.255, 0.18, 1.06, 30), (0.32, 0.19, 1.28, 30), (0.16, 0.118, 1.37, 30)], wall=0.012), hero.top, smooth=False)
    patches = [(0.24, 1.18, "cloth_brown"), (-0.22, 1.02, "cloth_green"), (0.22, 0.97, "canvas"), (-0.25, 1.22, "navy")]
    with mb.bound_to("chest"):
        for x, z, c in (patches if hq else patches[:2]):
            y = _surface_y(big, _COAT_FRONT, x * w * s, z * s)
            mb.sphere((x * w * s, y, z * s), (0.06 * s, 0.006 * s, 0.05 * s), 6 if hq else 4, 3, c, smooth=False)
            if hq:
                for dz in (-0.03, 0.03):
                    mb.box((x * w * s - 0.055 * s, y - 0.003 * s, (z + dz) * s), (0.012 * s, 0.004 * s, 0.003 * s), "eye_dark")
        if hq:
            for x, z, c in ((0.1, 1.15, "cloth_green"), (-0.14, 1.0, "faction_a")):
                y = -_surface_y(big, _COAT_FRONT, x * w * s, z * s)
                mb.sphere((x * w * s, y, z * s), (0.07 * s, 0.006 * s, 0.06 * s), 6, 3, c, smooth=False)
        for sign in (1, -1):
            for (x, y, z, sx, sy, c, roll) in ((0.27, -0.01, 1.355, 0.15, 0.17, "iron_light", 0.25), (0.37, 0.0, 1.25, 0.12, 0.15, "rust", 1.2)):
                at = Vector((sign * x * w * s, y * s, z * s))
                with mb.xf(Matrix.Translation(at) @ Matrix.Rotation(-sign * roll, 4, "Y")):
                    mb.box((0, 0, 0), (sx * s, sy * s, 0.03 * s), c)
                    if hq:
                        for rx_, ry_ in ((-0.4, -0.35), (0.4, -0.35), (0.0, 0.38)):
                            mb.sphere((rx_ * sx * s, ry_ * sy * s, 0.017 * s), 0.008 * s, 4, 3, "iron", smooth=False)

    # ---- big turned-back cuffs, and a mismatched patch on the left sleeve.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r1 = 0.05 * s * g * hero.arm_bulk
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.68), elbow.lerp(wrist, 0.97), r1 * 1.4, r1 * 1.75, sides=8 if hq else 4, color="leather")
    if hq:
        shoulder, elbow = (Vector(p) for p in ctx.joints["upper_arm.L"][:2])
        r = 0.075 * s * g * hero.arm_bulk
        with mb.bound_to("upper_arm.L"):
            mb.tube(shoulder.lerp(elbow, 0.35), shoulder.lerp(elbow, 0.62), r * 1.06, r * 0.98, sides=8, color="cloth_green")

    # ---- a sash of stolen brocade under the belly, and the dented brass speaking-trumpet on the left hip.
    with mb.bound_to("hips"):
        mb.loft([_body_ring(ctx, 0.235, 0.2, z, q["torso"]) for z in (0.78, 0.86)], "gold_dark", smooth=False)
        knot = Vector((0.2 * w * s, -0.1 * g * s, 0.8 * s))
        mb.sphere(knot, 0.035 * s, 6 if hq else 4, 3, "gold_dark", smooth=False)
        # Each tail starts at its own spot on the knot: tails sharing an edge weld into a doubled face on export.
        for k, (dx, dz) in enumerate(((0.02, -0.2), (0.06, -0.16)) if hq else ((0.03, -0.18),)):
            top = Vector((0.025 * k, -0.006 * k, -0.012 * k)) * s
            mb.plate([knot + top + Vector((-0.02, -0.01, 0)) * s, knot + top + Vector((0.03, -0.01, 0)) * s, knot + Vector((dx + 0.03, -0.02, dz)) * s, knot + Vector((dx - 0.02, -0.02, dz)) * s], 0.01 * s, "gold_dark")
        horn = Vector((0.27 * w * s, 0.04 * s, 0.86 * s))
        with mb.xf(Matrix.Translation(horn) @ Matrix.Rotation(math.pi * 0.82, 4, "X") @ Matrix.Rotation(-0.3, 4, "Y")):
            mb.lathe([(0.012 * s, 0.0), (0.015 * s, 0.12 * s), (0.03 * s, 0.2 * s), (0.065 * s, 0.25 * s)], 8 if hq else 5, "brass", smooth=False, caps=(True, False))
            if hq:
                mb.sphere((0.04 * s, 0.0, 0.18 * s), (0.012 * s, 0.02 * s, 0.02 * s), 4, 3, "gold_dark", smooth=False)  # The dent.

    # ---- oversized cuffed boots.
    _boot_cuffs(ctx, "leather", flare=1.45)

    # ---- the head: mutton chops, a bulbous broken nose, flushed cheeks, the gap-toothed grin, the hat.
    hair_cap(ctx)
    with mb.bound_to("head"):
        for sign in (1, -1):
            chop = [_at(ctx, sign * 0.17, -0.07, 0.06), _at(ctx, sign * 0.205, -0.1, -0.06), _at(ctx, sign * 0.19, -0.125, -0.15)]
            mb.path(chop, [0.05 * s, 0.072 * s, 0.05 * s], 6 if hq else 4, hero.hair, smooth=hq)
            if hq:
                for k, z in enumerate((0.0, -0.06, -0.12)):
                    root = _at(ctx, sign * 0.23, -0.1, z)
                    mb.tube(root, root + Vector((sign * 0.08, -0.02 + 0.02 * k, 0.02 - 0.03 * k)) * s, 0.024 * s, 0.003 * s, sides=4, color=hero.hair)
                mb.sphere(_on_skull(ctx, sign * 0.1, -0.05, -0.002), (0.042 * s, 0.008 * s, 0.03 * s), 6, 3, "rust", smooth=False)
        mb.sphere(_at(ctx, 0.012, -0.215, -0.035), 0.048 * s, 8 if hq else 5, 4 if hq else 3, hero.skin, smooth=hq)
        mb.sphere(_at(ctx, 0.018, -0.252, -0.045), 0.024 * s, 6 if hq else 4, 3, "rust", smooth=False)
        if hq:
            mb.box(tuple(_at(ctx, 0, -0.178, -0.11)), (0.12 * s, 0.02 * s, 0.036 * s), "eye_dark")
            for x, c in ((-0.045, "enamel"), (-0.025, "enamel"), (0.015, "gold"), (0.035, "enamel")):
                mb.box(tuple(_at(ctx, x, -0.19, -0.099)), (0.016 * s, 0.008 * s, 0.016 * s), c)
            for sign in (1, -1):
                mb.tube(_at(ctx, sign * 0.058, -0.182, -0.11), _at(ctx, sign * 0.075, -0.175, -0.088), 0.005 * s, sides=3, color="eye_dark")
        else:
            mb.box(tuple(_at(ctx, 0, -0.165, -0.11)), (0.1 * s, 0.04 * s, 0.03 * s), "eye_dark")
    _gorse_hat(ctx)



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



def sky_duelist(ctx):
    """Lady Thrace, the untouchable sky-lounge duelist: statuesque, chin raised, heavy-lidded. A fine-boned face
    with high cheekbones, a hooded green stare, deep crimson lips in a half-smirk, and a towering swept-up
    coiffure the colour of old wine, pinned with jewelled combs, one stray lock curling down over her right eye.
    A fitted wine-and-black duelling coat with a high split collar and long tails, cut away over a corseted silver
    waistcoat; strands of pearls at the throat and one wound round the left wrist; a black silk half-cape clasped
    at the left shoulder with a garnet brooch. Fitted black breeches, tall polished boots with silver heels, long
    black gloves, and a black lace fan snapped open in the left hand."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    coat_color = "velvet"

    # ---- the duelling coat, cut away at the front over the corseted silver waistcoat.
    long_coat(ctx, coat_color, hero.top, tail_len=0.36)
    # The coat's own opening sits off-centre: close it and cut a centred one. Panels overlap rather than share a ring.
    for bone, rows, half in (("chest", [(0.25, 0.175, 1.06), (0.315, 0.185, 1.28), (0.15, 0.11, 1.38)], 22),
                             ("spine", [(0.22, 0.165, 0.9), (0.252, 0.176, 1.08)], 34)):
        with mb.bound_to(bone):
            mb.loft(_front_shell(ctx, [(rx + 0.006, ry + 0.006, z, 50) for rx, ry, z in rows], wall=0.01), coat_color, smooth=False)
            mb.loft(_front_shell(ctx, [(rx + 0.012, ry + 0.012, z, half) for rx, ry, z in rows], wall=0.01), hero.top, smooth=False)
    with mb.bound_to("chest"):
        # Black brocade edging down the cut-away fronts, and the corset's lacing.
        for sign in (1, -1):
            edge = []
            for z in ((1.36, 1.24, 1.12, 1.02, 0.94) if hq else (1.36, 1.12, 0.94)):
                rows = _COAT_FRONT
                a = math.radians(22 if z > 1.07 else 34)
                rx = 0.315 if z > 1.2 else 0.27
                x = sign * (rx + 0.012) * w * s * math.sin(a)
                edge.append(Vector((x, _surface_y(ctx, rows, x, z * s) - 0.01 * s, z * s)))
            mb.path(edge, [0.011 * s] * len(edge), 4 if hq else 3, "cloth_black")
        if hq:
            for k in range(4):
                z0, z1 = 1.22 - 0.07 * k, 1.15 - 0.07 * k
                for sign in (1, -1):
                    p0 = Vector((sign * 0.03 * s, _surface_y(ctx, _COAT_FRONT, 0.03 * s, z0 * s) - 0.016 * s, z0 * s))
                    p1 = Vector((-sign * 0.03 * s, _surface_y(ctx, _COAT_FRONT, 0.03 * s, z1 * s) - 0.016 * s, z1 * s))
                    mb.tube(p0, p1, 0.004 * s, sides=3, color="cloth_black")
        # The high split collar, rising behind the neck in two wings.
        for sign in (1, -1):
            mb.plate([(sign * 0.03 * s, 0.07 * s, 1.36 * s), (sign * 0.16 * s, 0.03 * s, 1.36 * s), (sign * 0.22 * s, 0.06 * s, 1.56 * s), (sign * 0.05 * s, 0.11 * s, 1.58 * s)], 0.018 * s, coat_color)
        # The black silk half-cape, clasped at the left shoulder with a garnet brooch.
        # Draped over the left half of the back, rippling as it falls; a fold over the shoulder to the brooch.
        rows, cols = (3, 5) if hq else (2, 3)
        rings = []
        for r in range(rows + 1):
            k = r / rows
            z = (1.37 - 0.4 * k) * s
            outer, inner = [], []
            for c in range(cols + 1):
                u = c / cols
                x = (-0.04 + (0.34 + 0.06 * k) * u) * w * s
                back = (0.15 + 0.06 * k + 0.035 * math.sin(u * math.pi * 2.5) * k) * s * g / 0.8
                outer.append((x, back + 0.012 * s, z))
                inner.append((x, back, z))
            rings.append(outer + inner[::-1])
        mb.loft(rings, "cloth_black", smooth=False)
        mb.plate([(0.16 * w * s, -0.1 * s, 1.37 * s), (0.31 * w * s, 0.08 * s, 1.38 * s), (0.37 * w * s, 0.05 * s, 1.14 * s), (0.31 * w * s, -0.09 * s, 1.18 * s)], 0.012 * s, "cloth_black")
        brooch = Vector((0.17 * w * s, -0.13 * s, 1.34 * s))
        mb.sphere(brooch, (0.024 * s, 0.012 * s, 0.024 * s), 6 if hq else 4, 3, "gem_red", smooth=False)
        if hq:
            ring = [brooch + Vector((0.027 * math.cos(a), 0.002, 0.027 * math.sin(a))) * s for a in [2 * math.pi * k / 8 for k in range(9)]]
            mb.path(ring, [0.004 * s] * 9, 3, "gold")

    # ---- a slender neck, looped with strands of pearls.
    with mb.bound_to("neck"):
        mb.tube((0, 0.01 * s, 1.3 * s), (0, 0.01 * s, 1.46 * s), 0.056 * s, 0.05 * s, sides=8 if hq else 5, color=hero.skin)
        for k, (z, sag) in enumerate(((1.37, 0.03), (1.34, 0.07), (1.32, 0.12)) if hq else ((1.35, 0.06),)):
            arc = [Vector((0.075 * s * math.cos(a), 0.01 * s + 0.07 * s * math.sin(a), (z - sag * math.sin(-a) ** 4) * s)) for a in [math.radians(200 + 140 * j / 8) for j in range(9)]]
            mb.path(arc, [0.008 * s] * 9, 4 if hq else 3, "enamel")

    # ---- long black gloves, a pearl strand round the left wrist, and the lace fan snapped open.
    for side in ("L", "R"):
        elbow, wrist = (Vector(p) for p in ctx.joints[f"lower_arm.{side}"])
        r0 = 0.062 * s * g * hero.arm_bulk
        with mb.bound_to(f"lower_arm.{side}"):
            mb.tube(elbow.lerp(wrist, 0.02), elbow.lerp(wrist, 0.12), r0 * 1.22, r0 * 1.12, sides=8 if hq else 4, color="cloth_black")
    elbow, wrist = (Vector(p) for p in ctx.joints["lower_arm.L"])
    axis = (wrist - elbow).normalized()
    n = Vector((0, -1, 0))
    n = (n - axis * n.dot(axis)).normalized()
    b = axis.cross(n)
    rw = 0.05 * s * g * ctx.hero.arm_bulk * 1.12
    with mb.bound_to("lower_arm.L"):
        coil = [elbow.lerp(wrist, 0.72 + 0.2 * k / 12) + (n * math.cos(k * 1.6) + b * math.sin(k * 1.6)) * rw for k in range(13 if hq else 6)]
        mb.path(coil, [0.008 * s] * len(coil), 3, "enamel")
    hand_w, hand_t = (Vector(p) for p in ctx.joints["hand.L"])
    pivot = hand_w.lerp(hand_t, 0.9) + Vector((-0.02, -0.04, 0)) * s
    with mb.bound_to("hand.L"):
        fan = [pivot] + [pivot + Vector((0.17 * math.sin(a), -0.05, -0.17 * math.cos(a))) * s for a in [math.radians(-55 + 110 * k / (8 if hq else 4)) for k in range(9 if hq else 5)]]
        mb.plate(fan, 0.006 * s, "cloth_black")
        mb.sphere(pivot, 0.012 * s, 4, 3, "gold", smooth=False)
        if hq:
            for p_ in fan[1::2]:
                mb.tube(pivot + Vector((0, -0.006, 0)) * s, pivot.lerp(p_, 0.95) + Vector((0, -0.006, 0)) * s, 0.003 * s, sides=3, color="silver")

    # ---- tall polished boots on silver heels.
    _boot_cuffs(ctx, "cloth_black", flare=1.08)
    for side in ("L", "R"):
        ankle = Vector(ctx.joints[f"foot.{side}"][0])
        with mb.bound_to(f"foot.{side}"):
            mb.box((ankle.x, 0.06 * s, 0.035 * s), (0.06 * s, 0.05 * s, 0.07 * s), "silver")

    # ---- the head: high cheekbones, hooded lids, crimson lips, and the towering coiffure.
    hair = hero.hair
    hair_cap(ctx)
    with mb.bound_to("head"):
        for sign in (1, -1):
            mb.sphere(_on_skull(ctx, sign * 0.12, -0.035, -0.004), (0.045 * s, 0.02 * s, 0.022 * s), 6 if hq else 4, 3, hero.skin, smooth=False)
        if hq:
            for sign in (1, -1):
                # Heavy, hooded lids, half down over the eyes.
                mb.sphere(_at(ctx, sign * 0.078, -0.176, 0.045), (0.05 * s, 0.017 * s, 0.017 * s), 8, 3, hero.skin, smooth=False)
            # Deep crimson lips in a half-smirk, lifted at the left corner.
            mb.path([_on_skull(ctx, x, z) for x, z in ((-0.045, -0.106), (-0.015, -0.11), (0.02, -0.108), (0.05, -0.095))], [0.007 * s, 0.009 * s, 0.009 * s, 0.005 * s], 4, "gem_red")
        else:
            mb.box(tuple(_at(ctx, 0, -0.17, -0.105)), (0.07 * s, 0.03 * s, 0.018 * s), "gem_red")
        # The towering, swept-up coiffure the colour of old wine.
        tiers = (((0, 0.03, 0.25), (0.17, 0.16, 0.15)), ((0.01, 0.05, 0.4), (0.12, 0.12, 0.13)))
        for centre, radii in tiers:
            mb.sphere(_at(ctx, *centre), tuple(r * s for r in radii), 10 if hq else 8, 5 if hq else 4, hair, smooth=hq)
        if hq:
            for sign in (1, -1):
                mb.path([_at(ctx, sign * 0.17, -0.06, 0.08), _at(ctx, sign * 0.16, -0.02, 0.22), _at(ctx, sign * 0.1, 0.03, 0.34)], [0.04 * s, 0.045 * s, 0.03 * s], 5, hair, smooth=True)
            # Jewelled combs pinned high.
            for x, z, gem in ((0.13, 0.32, "faction_b"), (-0.1, 0.42, "gem_red"), (0.07, 0.47, "faction_b")):
                mb.box(tuple(_at(ctx, x, 0.0, z)), (0.06 * s, 0.012 * s, 0.022 * s), "gold")
                mb.sphere(_at(ctx, x, -0.008, z + 0.012), 0.011 * s, 4, 3, gem, smooth=False)
        # The one deliberate stray lock, curling down over her right eye.
        lock = [_at(ctx, -0.05, -0.17, 0.14), _at(ctx, -0.085, -0.205, 0.07), _at(ctx, -0.1, -0.21, 0.0), _at(ctx, -0.08, -0.205, -0.04)]
        mb.path(lock if hq else lock[::3], [0.014 * s, 0.012 * s, 0.009 * s, 0.003 * s] if hq else [0.014 * s, 0.004 * s], 4 if hq else 3, hair, smooth=hq)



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



def gale_gunner(ctx):
    """Mirren, the laughing master gunner of the old crew: curly copper-red hair swept with volume and a loose
    forehead curl, brass sage-lensed goggles pushed onto her brow, warm brown eyes and an open smile over an
    open-collar cream work shirt, buckled brown leather vest, dark work trousers, and cuffed leather sea-boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    vest = "leather"
    hair = hero.hair

    # ---- fitted brown leather vest over open-collar cream shirt.
    short_jacket(ctx, vest, hero.top)
    vest_rows = [(0.245, 0.17, 1.06), (0.31, 0.18, 1.28), (0.15, 0.11, 1.38)]
    with mb.bound_to("chest"):
        # Open-collar cream shirt V-flaps framing the neck cleanly below the chin.
        for sign in (1, -1):
            collar = [
                (sign * 0.04 * w * s, -0.095 * g * s, 1.40 * s),
                (sign * 0.105 * w * s, -0.09 * g * s, 1.39 * s),
                (sign * 0.125 * w * s, -0.155 * g * s, 1.325 * s),
                (sign * 0.03 * w * s, -0.165 * g * s, 1.30 * s),
            ]
            mb.plate(collar, 0.012 * s, "canvas_dark" if hq else hero.top)

        # Twin brown leather shoulder harness straps and rectangular brass buckles matching her portrait.
        for sign in (1, -1):
            strap_pts = []
            for z_raw in (1.35, 1.29, 1.22, 1.14, 1.07):
                x_raw = sign * (0.125 + 0.012 * (1.35 - z_raw)) * w
                y_surf = _surface_y(ctx, vest_rows, x_raw * s, z_raw * s) - 0.008 * s
                strap_pts.append((x_raw * s, y_surf, z_raw * s))
            mb.path(strap_pts, [0.028 * s, 0.030 * s, 0.030 * s, 0.028 * s, 0.026 * s], 4, "leather_dark")
            bx = sign * 0.128 * w * s
            bz = 1.255 * s
            by = _surface_y(ctx, vest_rows, bx, bz) - 0.016 * s
            mb.box((bx, by, bz), (0.068 * s, 0.018 * s, 0.072 * s), "brass")
            mb.box((bx, by - 0.004 * s, bz), (0.044 * s, 0.014 * s, 0.044 * s), "leather_dark")
            mb.box((bx, by - 0.007 * s, bz), (0.050 * s, 0.008 * s, 0.012 * s), "gold")

    # ---- rolled cream shirt cuffs cleanly tucked above bare forearms.
    for side in ("L", "R"):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        r = 0.064 * s * g * hero.arm_bulk
        with mb.bound_to(f"upper_arm.{side}"):
            mb.tube(shoulder.lerp(elbow, 0.80), shoulder.lerp(elbow, 0.98), r * 1.16, r * 1.18, sides=8 if hq else 5, color="canvas_dark")

    # ---- dark leather belt with brass buckle, powder horn, and shot pouch.
    with mb.bound_to("hips"):
        mb.box((0.0, -0.19 * g * s, 0.89 * s), (0.072 * s, 0.03 * s, 0.06 * s), "brass")
        horn = [
            Vector((-0.16 * w * s, -0.18 * g * s, 0.91 * s)),
            Vector((-0.08 * w * s, -0.205 * g * s, 0.86 * s)),
            Vector((0.01 * w * s, -0.205 * g * s, 0.84 * s)),
        ]
        mb.path(horn, [0.024 * s, 0.018 * s, 0.006 * s], 6 if hq else 4, "parchment")
        mb.sphere(horn[0], 0.026 * s, 6 if hq else 4, 3, "brass", smooth=False)
        bag = Vector((0.23 * w * s, -0.04 * s, 0.81 * s))
        mb.box(tuple(bag), (0.065 * s, 0.105 * s, 0.105 * s), "canvas_dark")
        mb.box(tuple(bag + Vector((0, 0, 0.045)) * s), (0.07 * s, 0.11 * s, 0.03 * s), "leather_dark")

    _boot_cuffs(ctx, "leather", flare=1.12)

    # ---- curly copper-red hair: skull cap, soft wavy crown volume, forehead S-curl, and wavy side & back curls.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0.0, 0.032, 0.055), (0.214 * s, 0.212 * s, 0.216 * s), q["head_s"], q["head_r"], hair, smooth=hq)
        # Full wavy crown volume hugging the top/back of the head above the pushed-up goggles (rounded, no spiky blocks).
        crown_puffs = (
            (0.0, 0.045, 0.185, 0.17, 0.16, 0.115),
            (-0.10, 0.06, 0.18, 0.11, 0.11, 0.095),
            (0.10, 0.06, 0.18, 0.11, 0.11, 0.095),
            (0.0, 0.125, 0.135, 0.15, 0.13, 0.115),
            (-0.14, 0.08, 0.09, 0.10, 0.11, 0.10),
            (0.14, 0.08, 0.09, 0.10, 0.11, 0.10),
        )
        for x, y, z, rx, ry, rz in (crown_puffs if hq else crown_puffs[:4]):
            mb.sphere(_at(ctx, x, y, z), (rx * s, ry * s, rz * s), 8 if hq else 5, 4 if hq else 3, hair, smooth=hq)

        # Playful signature S-curl dipping onto her forehead cleanly between the goggles.
        mb.path([
            _at(ctx, 0.014, -0.155, 0.162),
            _at(ctx, 0.034, -0.194, 0.132),
            _at(ctx, 0.010, -0.205, 0.108),
            _at(ctx, -0.012, -0.202, 0.092),
        ], [0.022 * s, 0.020 * s, 0.015 * s, 0.007 * s], 5 if hq else 4, hair, smooth=hq)

        # Lush layered wavy curls framing both cheeks and temples down toward the shoulders.
        for sign in (1, -1):
            mb.path([
                _at(ctx, sign * 0.145, -0.085, 0.155),
                _at(ctx, sign * 0.205, -0.06, 0.06),
                _at(ctx, sign * 0.228, -0.03, -0.05),
                _at(ctx, sign * 0.215, -0.04, -0.15),
                _at(ctx, sign * 0.245, -0.05, -0.22),
            ], [0.046 * s, 0.052 * s, 0.050 * s, 0.042 * s, 0.018 * s], 6 if hq else 4, hair, smooth=hq)
            if hq:
                mb.path([
                    _at(ctx, sign * 0.165, -0.01, 0.12),
                    _at(ctx, sign * 0.225, 0.05, 0.01),
                    _at(ctx, sign * 0.245, 0.07, -0.10),
                    _at(ctx, sign * 0.25, 0.04, -0.20),
                ], [0.044 * s, 0.050 * s, 0.046 * s, 0.018 * s], 5, hair, smooth=hq)

        # ---- brass steampunk goggles pushed up onto her forehead with sage-green lenses.
        strap_l = [_at(ctx, -0.13, -0.125, 0.142), _at(ctx, -0.212, -0.01, 0.126), _at(ctx, -0.185, 0.135, 0.11)]
        strap_r = [_at(ctx, 0.13, -0.125, 0.142), _at(ctx, 0.212, -0.01, 0.126), _at(ctx, 0.185, 0.135, 0.11)]
        for strap in (strap_l, strap_r):
            mb.path(strap, [0.016 * s, 0.015 * s, 0.014 * s], 4, "leather_dark")
        for sign in (1, -1):
            place = Matrix.Translation(_at(ctx, sign * 0.072, -0.155, 0.165)) @ Matrix.Rotation(math.radians(60), 4, "X") @ Matrix.Rotation(sign * math.radians(-10), 4, "Y")
            with mb.xf(place):
                mb.lathe([(0.056 * s, -0.020 * s), (0.058 * s, 0.0), (0.053 * s, 0.020 * s)], 10 if hq else 6, "brass", smooth=False)
                mb.lathe([(0.048 * s, -0.016 * s), (0.048 * s, 0.022 * s)], 8 if hq else 5, "leather_dark", smooth=False)
                mb.lathe([(0.042 * s, -0.024 * s), (0.042 * s, -0.017 * s)], 8 if hq else 5, "glass", smooth=False)
        mb.tube(_at(ctx, -0.026, -0.175, 0.162), _at(ctx, 0.026, -0.175, 0.162), 0.011 * s, sides=4, color="brass")

        # ---- clean warm smile (no boxy cavity, no squint spheres, no cheek lumps).
        if hq:
            smile = [
                _on_skull(ctx, -0.048, -0.092, 0.002),
                _on_skull(ctx, -0.018, -0.108, 0.003),
                _on_skull(ctx, 0.018, -0.108, 0.003),
                _on_skull(ctx, 0.048, -0.092, 0.002),
            ]
            mb.path(smile, [0.004 * s, 0.007 * s, 0.007 * s, 0.004 * s], 4, "skin_dark")
        else:
            mb.box(tuple(_at(ctx, 0.0, -0.176, -0.102)), (0.062 * s, 0.014 * s, 0.010 * s), "skin_dark")

    # ---- cascading curly shoulder-length back hair bound to chest so torso/head turns don't clip.
    with mb.bound_to("chest"):
        rows = [(0.17, 0.0), (0.20, -0.14), (0.22, -0.25)]
        sides = 7 if hq else 4
        rings = []
        for rx, dz in rows:
            ring = []
            for j in range(sides):
                a = math.pi * j / (sides - 1)
                ring.append(_at(ctx, rx * math.cos(a), 0.11 + 0.095 * math.sin(a), dz))
            rings.append(ring)
        mb.loft(rings, hair, smooth=hq, caps=(True, True))
        back_cols = (-0.13, -0.05, 0.05, 0.13) if hq else (-0.09, 0.0, 0.09)
        for x_off in back_cols:
            mb.path([
                _at(ctx, x_off, 0.13, 0.10),
                _at(ctx, x_off * 1.15, 0.20, -0.03),
                _at(ctx, x_off * 1.32, 0.21, -0.15),
                _at(ctx, x_off * 1.42, 0.17, -0.25),
            ], [0.048 * s, 0.054 * s, 0.046 * s, 0.020 * s], 6 if hq else 4, hair, smooth=hq)



def core_keeper(ctx):
    """Odessa, the weary keeper of the Lift-Core and the Gale's surgeon: middle-aged, solid and soft-framed, the
    most tired face in the sky. Warm brown skin lined round the eyes, heavy drooping lids and deep bags over
    steady brown eyes, a mouth set in a flat line, grey hair wound into a tight bun skewered with two steel probes,
    and a polished head-mirror on a leather band across the brow. A long slate-grey surgeon's coat buttoned to the
    throat, its oversized pockets bulging with bandage rolls, under a heavy quilted vest with insulated,
    scorch-marked shoulder pads. A belt of glass-fronted pressure gauges, a ring of brass valve-keys and a
    stethoscope with a flared brass bell at the hip; thick woollen trousers and padded engine-room boots."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    coat = "storm"

    # ---- the surgeon's coat, buttoned to the throat, pockets bulging with bandage rolls.
    long_coat(ctx, coat, coat, tail_len=0.42)
    with mb.bound_to("chest"):
        mb.lathe([(0.11 * s, 1.34 * s), (0.105 * s, 1.43 * s)], 8 if hq else 5, coat, smooth=False, caps=(False, False))
        for z in ((1.32, 1.24, 1.16, 1.08) if hq else (1.2,)):
            mb.sphere((0, _surface_y(ctx, _COAT_FRONT, 0, z * s) - 0.004 * s, z * s), 0.012 * s, 4, 3, "iron", smooth=False)
    with mb.bound_to("spine"):
        for sign in (1, -1):
            x, z = sign * 0.15 * w * s, 0.99 * s
            y = _surface_y(ctx, _COAT_FRONT, x, z)
            mb.box((x, y - 0.02 * s, z), (0.12 * s, 0.04 * s, 0.11 * s), coat)
            mb.tube((x - 0.03 * s, y - 0.025 * s, z + 0.05 * s), (x - 0.03 * s, y - 0.025 * s, z + 0.1 * s), 0.022 * s, sides=6 if hq else 4, color="cloth_white")
            if hq:
                mb.tube((x + 0.025 * s, y - 0.025 * s, z + 0.05 * s), (x + 0.025 * s, y - 0.025 * s, z + 0.085 * s), 0.018 * s, sides=6, color="canvas")

    # ---- the heavy quilted vest over it, open at the front, insulated shoulder pads scorched by the core.
    vest = [(0.262, 0.188, 1.07), (0.33, 0.198, 1.28), (0.17, 0.125, 1.37)]
    with mb.bound_to("chest"):
        mb.loft(_open_shell(ctx, vest, 26), "canvas_dark", smooth=False)
        if hq:
            for z in (1.12, 1.19, 1.26):
                for sign in (1, -1):
                    pts = []
                    for k in range(4):
                        a = math.radians(270 + sign * (30 + 22 * k))
                        pts.append(Vector((0.3 * w * s * math.cos(a), 0.195 * g * s * math.sin(a) - 0.004 * s, z * s)))
                    mb.path(pts, [0.004 * s] * 4, 3, "rope")
        for sign in (1, -1):
            pad = Vector((sign * 0.27 * w * s, 0.0, 1.33 * s))
            mb.sphere(pad, (0.13 * s, 0.15 * g * s, 0.06 * s), 8 if hq else 4, 3, "leather", smooth=False)
            if hq:
                mb.sphere(pad + Vector((sign * 0.02, -0.05, 0.045)) * s, (0.045 * s, 0.04 * s, 0.012 * s), 5, 3, "rock_dark", smooth=False)
    with mb.bound_to("spine"):
        mb.loft(_open_shell(ctx, [(0.235, 0.178, 0.94), (0.262, 0.188, 1.09)], 22), "canvas_dark", smooth=False)

    # ---- the belt: glass-fronted pressure gauges, a ring of brass valve-keys, the stethoscope.
    with mb.bound_to("hips"):
        belt_r = 0.205 * w * s * 1.03
        for a, big in ((-115, True), (-75, False), (-60, True)) if hq else ((-110, True),):
            ra = math.radians(a)
            at = Vector((belt_r * math.cos(ra), belt_r * math.sin(ra), 0.9 * s)) * 1.04
            out = Vector((math.cos(ra), math.sin(ra), 0))
            r = (0.035 if big else 0.026) * s
            mb.tube(at, at + out * 0.025 * s, r, sides=8 if hq else 5, color="brass")
            mb.tube(at + out * 0.025 * s, at + out * 0.028 * s, r * 0.82, sides=8 if hq else 5, color="cloud")
            if hq:
                mb.tube(at + out * 0.029 * s, at + out * 0.029 * s + Vector((0.01, 0, 0.015)) * s, 0.002 * s, sides=3, color="eye_dark")
        ring = Vector((0.21 * w * s, -0.1 * g * s, 0.8 * s))
        loop = [ring + Vector((0.035 * math.cos(a), -0.004, 0.035 * math.sin(a))) * s for a in [2 * math.pi * k / 6 for k in range(7)]]
        mb.path(loop, [0.006 * s] * 7, 3, "brass")
        for k in range(3 if hq else 1):
            top = ring + Vector((-0.02 + 0.02 * k, -0.01, -0.03)) * s
            mb.tube(top, top + Vector((0.005 * (k - 1), 0, -0.1)) * s, 0.006 * s, sides=3, color="brass")
            if hq:
                # Staggered, so neighbouring handles never share an end cap.
                mb.tube(top + Vector((-0.015, 0, 0.005 - 0.012 * k)) * s, top + Vector((0.015, 0, 0.005 - 0.012 * k)) * s, 0.006 * s, sides=3, color="brass")
        # The stethoscope coiled at the right hip, its flared brass bell hanging.
        coil_c = Vector((-0.23 * w * s, -0.06 * s, 0.84 * s))
        coil = [coil_c + Vector((0.0, 0.05 * math.cos(a), 0.05 * math.sin(a))) * s for a in [2 * math.pi * k / 8 for k in range(9 if hq else 5)]]
        mb.path(coil, [0.007 * s] * len(coil), 3, "leather_dark")
        tail = [coil_c + Vector((0, -0.05, -0.02)) * s, coil_c + Vector((-0.01, -0.07, -0.12)) * s]
        mb.path(tail, [0.006 * s] * 2, 3, "leather_dark")
        with mb.xf(Matrix.Translation(tail[-1]) @ Matrix.Rotation(math.pi, 4, "X")):
            mb.lathe([(0.008 * s, 0.0), (0.03 * s, 0.04 * s)], 8 if hq else 5, "brass", smooth=False)

    # ---- thick woollen trousers into padded engine-room boots.
    _boot_cuffs(ctx, "canvas_dark", flare=1.32)

    # ---- the head: tired eyes, a flat mouth, the head-mirror, the bun skewered with steel probes.
    hair_cap(ctx)
    with mb.bound_to("head"):
        bun = _at(ctx, 0, 0.17, 0.12)
        mb.sphere(bun, (0.1 * s, 0.09 * s, 0.09 * s), 8 if hq else 5, 4 if hq else 3, hero.hair, smooth=hq)
        for sign in (1, -1):
            mb.tube(bun + Vector((sign * 0.14, -0.04, -0.05)) * s, bun + Vector((-sign * 0.1, 0.05, 0.07)) * s, 0.005 * s, sides=3, color="silver")
        # The head-mirror on its leather band.
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0, 0))):
            mb.lathe([(0.19 * s, 0.1 * s), (0.17 * s, 0.14 * s)], q["head_s"], "leather_dark", smooth=False, caps=(False, False))
        mirror = _at(ctx, 0.0, -0.215, 0.145)
        with mb.xf(Matrix.Translation(mirror) @ Matrix.Rotation(math.radians(70), 4, "X")):
            mb.lathe([(0.055 * s, -0.006 * s), (0.055 * s, 0.006 * s)], 10 if hq else 6, "silver", smooth=False)
        if hq:
            mb.sphere(mirror + Vector((0, -0.008, -0.002)) * s, 0.008 * s, 4, 3, "eye_dark", smooth=False)
            for sign in (1, -1):
                # Heavy, drooping lids and deep bags.
                mb.sphere(_at(ctx, sign * 0.078, -0.176, 0.042), (0.05 * s, 0.018 * s, 0.02 * s), 8, 3, hero.skin, smooth=False)
                mb.sphere(_on_skull(ctx, sign * 0.08, -0.015, -0.002), (0.04 * s, 0.006 * s, 0.014 * s), 6, 3, "wood_dark", smooth=False)
                for k in range(2):
                    mb.tube(_on_skull(ctx, sign * 0.13, 0.04 - 0.03 * k), _on_skull(ctx, sign * 0.16, 0.05 - 0.04 * k), 0.003 * s, sides=3, color="wood_dark")
            # The mouth set in a flat line of infinite patience.
            mb.path([_on_skull(ctx, -0.045, -0.108), _on_skull(ctx, 0.045, -0.108)], [0.004 * s] * 2, 3, "eye_dark")



def old_helmsman(ctx):
    """Tobin, the old helmsman who doesn't trust luck: tall, rangy and weathered, a kind face etched with worry lines
    and crow's feet, brows knotted in mild suspicion of good weather, gentle grey-blue eyes, and a magnificent
    drooping grey walrus moustache hiding the mouth. A battered, wide-brimmed oilskin storm-hat tied under the chin,
    its brim weighed with fishing-weight beads. A long, salt-stained navy greatcoat with a turned-up storm collar and
    patched elbows over a thick cream cable-knit sweater, a knitted scarf wrapped twice round the neck, a brass
    barometer on a chain, a canvas satchel stuffed with folded wind charts, heavy wool trousers and worn sea-boots,
    and a battered spyglass tucked under the left arm."""
    import copy
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero
    coat, scarf = "navy", "hair_red"

    # ---- the greatcoat, open over the cable-knit sweater (centred: the helper's opening sits off to one side).
    long_coat(ctx, coat, hero.top, tail_len=0.32)
    for bone, rows in (("chest", [(0.25, 0.175, 1.06), (0.315, 0.185, 1.28), (0.15, 0.11, 1.38)]), ("spine", [(0.22, 0.165, 0.9), (0.252, 0.176, 1.08)])):
        with mb.bound_to(bone):
            mb.loft(_front_shell(ctx, [(rx + 0.006, ry + 0.006, z, 50) for rx, ry, z in rows], wall=0.01), coat, smooth=False)
            mb.loft(_front_shell(ctx, [(rx + 0.012, ry + 0.012, z, 24) for rx, ry, z in rows], wall=0.01), hero.top, smooth=False)
    with mb.bound_to("chest"):
        if hq:
            # Cables knitted down the sweater.
            for x in (-0.04, 0.04):
                pts = [Vector((x * s + 0.012 * s * math.sin(k * 1.6), _surface_y(ctx, _COAT_FRONT, x * s, z * s) - 0.016 * s, z * s)) for k, z in enumerate((1.3, 1.22, 1.14, 1.06, 0.98))]
                mb.path(pts, [0.008 * s] * 5, 3, "canvas_dark")
            # Salt stains on the coat.
            for x, z in ((0.24, 1.15), (-0.26, 1.02), (0.2, 0.96)):
                xs = x * w * s
                mb.sphere((xs, _surface_y(ctx, _COAT_FRONT, xs, z * s) - 0.004 * s, z * s), (0.04 * s, 0.004 * s, 0.025 * s), 6, 3, "canvas", smooth=False)
    # The turned-up storm collar.
    flat = copy.copy(ctx)
    flat.w = flat.g = 1.0
    with mb.bound_to("neck"):
        mb.loft(_open_shell(flat, [(0.12, 0.12, 1.33), (0.19, 0.19, 1.44)], 42, wall=0.014), coat, smooth=False)
    # The knitted scarf, wrapped twice round the neck, one end hanging down the chest.
    with mb.bound_to("neck"):
        for z, r in ((1.36, 0.1), (1.42, 0.095)):
            mb.lathe([(r * s, (z - 0.03) * s), ((r + 0.012) * s, z * s), (r * s, (z + 0.03) * s)], 10 if hq else 6, scarf, smooth=hq, caps=(False, False))
    with mb.bound_to("chest"):
        end = [Vector((0.06 * s, -0.1 * s, 1.35 * s)), Vector((0.08 * s, _surface_y(ctx, _COAT_FRONT, 0.08 * s, 1.2 * s) - 0.03 * s, 1.2 * s)), Vector((0.07 * s, _surface_y(ctx, _COAT_FRONT, 0.07 * s, 1.06 * s) - 0.03 * s, 1.04 * s))]
        mb.path(end, [0.035 * s, 0.032 * s, 0.03 * s], 4 if hq else 3, scarf)
        # A small brass barometer on a chain, its needle on "Change".
        dial = Vector((-0.16 * w * s, _surface_y(ctx, _COAT_FRONT, -0.16 * w * s, 1.1 * s) - 0.02 * s, 1.1 * s))
        mb.path([dial + Vector((0.02, 0.008, 0.1)) * s, dial + Vector((0, 0, 0.04)) * s], [0.003 * s] * 2, 3, "gold_dark")
        with mb.xf(Matrix.Translation(dial) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.04 * s, -0.01 * s), (0.04 * s, 0.01 * s)], 8 if hq else 5, "brass", smooth=False)
        if hq:
            mb.box(tuple(dial + Vector((0, -0.011, 0)) * s), (0.055 * s, 0.003 * s, 0.055 * s), "parchment")
            mb.box(tuple(dial + Vector((0.006, -0.014, 0.004)) * s), (0.004 * s, 0.002 * s, 0.03 * s), "eye_dark")
        # The battered spyglass tucked under the left arm.
        glass = [Vector((0.33 * w * s, -0.14 * s, 1.1 * s)), Vector((0.31 * w * s, 0.2 * s, 1.16 * s))]
        mb.tube(glass[0], glass[1], 0.026 * s, 0.03 * s, sides=8 if hq else 4, color="brass")
        if hq:
            mb.tube(glass[0].lerp(glass[1], 0.45), glass[0].lerp(glass[1], 0.65), 0.033 * s, sides=8, color="leather")

    # ---- patched elbows.
    for side, sign in (("L", 1), ("R", -1)):
        shoulder, elbow = (Vector(p) for p in ctx.joints[f"upper_arm.{side}"][:2])
        r = 0.062 * s * g * hero.arm_bulk
        with mb.bound_to(f"upper_arm.{side}"):
            mb.sphere(elbow + Vector((0, 0.04, 0.02)) * s, (0.055 * s, r * 0.5, 0.05 * s), 6 if hq else 4, 3, "cloth_brown", smooth=False)

    # ---- the canvas satchel on the right hip, stuffed with folded wind charts.
    with mb.bound_to("hips"):
        bag = Vector((-0.27 * w * s, -0.04 * s, 0.8 * s))
        mb.box(tuple(bag), (0.08 * s, 0.17 * s, 0.14 * s), "canvas_dark")
        for k, (dy, dz) in enumerate(((-0.03, 0.08), (0.02, 0.09), (0.05, 0.075)) if hq else ((0.0, 0.08),)):
            mb.box(tuple(bag + Vector((0.0, dy, dz)) * s), (0.05 * s, 0.07 * s, 0.04 * s), "parchment")
    with mb.bound_to("chest"):
        mb.tube((0.24 * w * s, -0.14 * g * s, 1.34 * s), (-0.25 * w * s, -0.19 * g * s, 0.98 * s), 0.014 * s, sides=4, color="leather_dark", flat=1.5)

    # ---- worn sea-boots.
    _boot_cuffs(ctx, "leather", flare=1.15)

    # ---- the head: the walrus moustache, worry lines, crow's feet, and the storm-hat tied under the chin.
    hair = hero.hair
    hair_cap(ctx)
    with mb.bound_to("head"):
        for sign in (1, -1):
            mb.path([_at(ctx, sign * 0.01, -0.22, -0.065), _at(ctx, sign * 0.06, -0.205, -0.09), _at(ctx, sign * 0.085, -0.19, -0.14), _at(ctx, sign * 0.09, -0.175, -0.18)], [0.024 * s, 0.03 * s, 0.022 * s, 0.006 * s], 5 if hq else 3, hair, smooth=hq)
        mb.box(tuple(_at(ctx, 0, -0.205, -0.085)), (0.06 * s, 0.03 * s, 0.03 * s), hair)
        if hq:
            for z in (0.09, 0.115):
                mb.path([_on_skull(ctx, x, z) for x in (-0.07, 0.0, 0.07)], [0.003 * s] * 3, 3, "skin_dark")
            for sign in (1, -1):
                for k in range(2):
                    mb.tube(_on_skull(ctx, sign * 0.125, 0.04 - 0.025 * k), _on_skull(ctx, sign * 0.155, 0.05 - 0.04 * k), 0.003 * s, sides=3, color="skin_dark")
        # The storm-hat: a domed crown and a wide, drooping brim weighed with fishing-weight beads.
        with mb.xf(Matrix.Translation(_at(ctx, 0, 0.02, 0.12))):
            mb.lathe([(0.37 * s, -0.08 * s), (0.3 * s, -0.035 * s), (0.22 * s, 0.0), (0.215 * s, 0.1 * s), (0.15 * s, 0.17 * s), (0.04 * s, 0.19 * s)], q["head_s"], "steel", smooth=hq)
            if hq:
                for k in range(8):
                    a = 2 * math.pi * (k + 0.5) / 8
                    mb.sphere((0.36 * s * math.cos(a), 0.36 * s * math.sin(a), -0.09 * s), 0.012 * s, 4, 3, "iron_light", smooth=False)
        # The cord tied under the chin.
        for sign in (1, -1):
            mb.path([_at(ctx, sign * 0.2, 0.0, 0.1), _at(ctx, sign * 0.19, -0.06, -0.1), _at(ctx, sign * 0.06, -0.12, -0.23)], [0.005 * s] * 3, 3, "rope")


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


def drill_commodore(ctx):
    """Commodore Hale, who wrote the Armada's gun drills and signed Rook's court-martial: tall, rake-thin and
    rigid as a ramrod, an old man who has never once been wrong in his own opinion. Grey mutton-chop sideburns,
    a clipped moustache and a cap-badge polished to a mirror. A long gilded-navy greatcoat with gold epaulettes,
    a gold commodore's sash and a white cross-belt carrying a powder-cartridge box (he runs powder through the
    Scrap-Winds). Clamped under his left arm, always, the red leather drill book with page forty marked."""
    mb, s, g, w, hq = ctx.mb, ctx.s, ctx.g, ctx.w, ctx.hq
    hero = ctx.hero

    hair_cap(ctx)
    moustache(ctx)
    # Mutton chops: thick grey sideburns down each cheek to the jaw, stopping short of the chin.
    with mb.bound_to("head"):
        for sign in (1, -1):
            mb.plate([_at(ctx, sign * 0.175, -0.07, 0.03), _at(ctx, sign * 0.165, -0.13, -0.02), _at(ctx, sign * 0.12, -0.17, -0.12),
                      _at(ctx, sign * 0.08, -0.18, -0.15), _at(ctx, sign * 0.15, -0.09, -0.09)], 0.022 * s, hero.hair)

    long_coat(ctx, "faction_a", "enamel", tail_len=0.52)
    epaulettes(ctx, "gold")
    sash(ctx, "gold_dark")
    cross_belt(ctx, "enamel")
    gold_buttons(ctx)
    medals(ctx)
    _boot_cuffs(ctx, "leather_dark", flare=1.08)

    # The powder-cartridge box on the cross-belt at the right hip.
    with mb.bound_to("hips"):
        box = Vector((-0.24 * w * s, -0.1 * g * s, 0.86 * s))
        mb.box(tuple(box), (0.13 * s, 0.06 * s, 0.09 * s), "leather_dark")
        mb.box(tuple(box + Vector((0, -0.032, 0.0)) * s), (0.06 * s, 0.006 * s, 0.05 * s), "gold")

    # The drill book, clamped under the left arm against the ribs: red leather, parchment edges, a brass clasp,
    # and one ribbon marking page forty.
    with mb.bound_to("chest"):
        book = Vector((0.3 * w * s, -0.02 * s, 1.1 * s))
        mb.box(tuple(book), (0.05 * s, 0.24 * s, 0.3 * s), "gem_red")
        mb.box(tuple(book + Vector((0.0, -0.004, 0.0)) * s), (0.042 * s, 0.236 * s, 0.284 * s), "parchment")
        mb.box(tuple(book + Vector((0.0, -0.122, 0.0)) * s), (0.054 * s, 0.012 * s, 0.05 * s), "brass")
        if hq:
            mb.path([book + Vector((0.0, 0.04, -0.14)) * s, book + Vector((0.0, 0.05, -0.22)) * s], [0.008 * s, 0.006 * s], 3, "gold_dark")

    hat_officer(ctx, "faction_a")


def hair_may_warrior(ctx):
    """May: voluminous warrior ponytail with gold ring clasps, forehead fringe, and long face-framing strands."""
    s = ctx.s
    hair = ctx.hero.hair
    with ctx.mb.bound_to("head"):
        # Base hair cap covering back, sides, and top of skull cleanly down to the hairline
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.05), (0.21 * s, 0.205 * s, 0.212 * s), ctx.q["head_s"], ctx.q["head_r"], hair, smooth=ctx.hq)

        # Forehead bangs plates rooted high in crown hair cap, meeting at center hairline
        ctx.mb.plate([
            _at(ctx, -0.12, -0.12, 0.16),
            _at(ctx, 0.01, -0.15, 0.15),
            _at(ctx, -0.07, -0.175, 0.08)
        ], 0.024 * s, hair)
        ctx.mb.plate([
            _at(ctx, 0.12, -0.12, 0.16),
            _at(ctx, -0.01, -0.15, 0.15),
            _at(ctx, 0.07, -0.175, 0.08)
        ], 0.024 * s, hair)

        # Face-framing side strands rooted firmly in the temple hair, framing the cheeks and shoulders
        for sign in (1, -1):
            ctx.mb.path([
                _at(ctx, sign * 0.14, -0.08, 0.16),
                _at(ctx, sign * 0.17, -0.12, 0.06),
                _at(ctx, sign * 0.18, -0.12, -0.06),
                _at(ctx, sign * 0.17, -0.09, -0.22)
            ], [0.03 * s, 0.026 * s, 0.02 * s, 0.01 * s], 5 if ctx.hq else 3, hair)

        if ctx.hq:
            # Swept bangs layering over forehead
            ctx.mb.path([
                _at(ctx, 0.02, -0.14, 0.16),
                _at(ctx, 0.06, -0.17, 0.10),
                _at(ctx, 0.09, -0.17, 0.05)
            ], [0.022 * s, 0.02 * s, 0.008 * s], 4, hair)
            ctx.mb.path([
                _at(ctx, -0.02, -0.14, 0.16),
                _at(ctx, -0.06, -0.17, 0.10),
                _at(ctx, -0.09, -0.17, 0.05)
            ], [0.022 * s, 0.02 * s, 0.008 * s], 4, hair)
            # Gold beads on side strands
            ctx.mb.sphere(_at(ctx, 0.175, -0.12, -0.02), 0.016 * s, 5, 3, "gold", smooth=False)
            ctx.mb.sphere(_at(ctx, -0.175, -0.12, -0.02), 0.016 * s, 5, 3, "gold", smooth=False)

        # Gold ponytail clasps
        ctx.mb.tube(_at(ctx, 0, 0.07, 0.17), _at(ctx, 0, 0.12, 0.21), 0.048 * s, 0.042 * s, sides=6 if ctx.hq else 4, color="gold")
        if ctx.hq:
            ctx.mb.tube(_at(ctx, 0, 0.14, 0.21), _at(ctx, 0, 0.18, 0.18), 0.044 * s, 0.038 * s, sides=6, color="gold")

        # Main ponytail volume
        ctx.mb.path([
            _at(ctx, 0, 0.09, 0.18),
            _at(ctx, 0, 0.16, 0.22),
            _at(ctx, 0, 0.24, 0.16),
            _at(ctx, 0, 0.28, 0.0),
            _at(ctx, 0, 0.26, -0.20),
            _at(ctx, 0, 0.20, -0.38)
        ], [0.055 * s, 0.075 * s, 0.07 * s, 0.055 * s, 0.038 * s, 0.012 * s], 6 if ctx.hq else 3, hair)

        if ctx.hq:
            ctx.mb.path([
                _at(ctx, 0.03, 0.15, 0.20),
                _at(ctx, 0.05, 0.23, 0.12),
                _at(ctx, 0.04, 0.26, -0.14)
            ], [0.03 * s, 0.038 * s, 0.012 * s], 4, hair)


def may_soldier(ctx):
    """May: elite knight-soldier. High ponytail with gold clasps, open neck with exposed skin,
    dark plate cuirass with ivory central breastplate and gold scrollwork, fur mantle over left shoulder,
    heavy tiered pauldron on right shoulder, diagonal cross-strap with gold rosette medallion,
    and gilded plate vambraces."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    sides = q["torso"]

    hair_may_warrior(ctx)

    with mb.bound_to("chest"):
        if hq:
            # Subtle gold rim at the collar line of the breastplate, leaving the neck fully exposed
            mb.lathe([(0.152 * s, 1.372 * s), (0.158 * s, 1.385 * s)], q["limb"], "gold", smooth=False, caps=(False, False))

    with mb.bound_to("chest"):
        rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.26, 0.2, 1.06), (0.33, 0.21, 1.29), (0.16, 0.13, 1.38))]
        mb.loft(rings, "iron", smooth=hq)
        mb.plate([
            (-0.11 * s, -0.21 * g * s, 1.32 * s),
            (0.11 * s, -0.21 * g * s, 1.32 * s),
            (0.08 * s, -0.21 * g * s, 1.07 * s),
            (-0.08 * s, -0.21 * g * s, 1.07 * s)
        ], 0.02 * s, "cloth_white")
        if hq:
            mb.box((0, -0.215 * g * s, 1.2 * s), (0.022 * s, 0.018 * s, 0.25 * s), "gold")
            mb.plate([
                (-0.12 * s, -0.212 * g * s, 1.325 * s),
                (0.12 * s, -0.212 * g * s, 1.325 * s),
                (0.10 * s, -0.212 * g * s, 1.305 * s),
                (-0.10 * s, -0.212 * g * s, 1.305 * s)
            ], 0.022 * s, "gold")

    with mb.bound_to("spine"):
        rings = [_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in ((0.235, 0.18, 0.93), (0.265, 0.2, 1.08))]
        mb.loft(rings, "iron", smooth=hq)

    # Left shoulder (+X): Fur mantle collar
    with mb.bound_to("chest"):
        fur_pts = [
            (0.1 * s, -0.1 * s, 1.34 * s),
            (0.28 * w * s, -0.06 * s, 1.32 * s),
            (0.32 * w * s, 0.16 * s, 1.32 * s),
            (0.12 * s, 0.19 * s, 1.35 * s)
        ]
        mb.plate(fur_pts, 0.045 * s, "leather_dark")
        if hq:
            mb.sphere((0.24 * w * s, 0.04 * s, 1.35 * s), (0.11 * s, 0.14 * s, 0.075 * s), 6, 3, "canvas_dark", smooth=False)
            mb.sphere((0.18 * w * s, -0.08 * s, 1.34 * s), (0.07 * s, 0.08 * s, 0.06 * s), 5, 3, "leather_dark", smooth=False)

    # Right shoulder (-X): Heavy tiered pauldron with gold rim
    with mb.bound_to("chest"):
        mb.sphere((-0.3 * w * s, 0, 1.32 * s), (0.17 * s, 0.17 * s, 0.11 * s), 8 if hq else 4, 4 if hq else 2, "iron", smooth=hq)
        mb.box((-0.3 * w * s, -0.12 * s, 1.26 * s), (0.2 * s, 0.028 * s, 0.026 * s), "gold")
        mb.tube((-0.3 * w * s, 0, 1.25 * s), (-0.32 * w * s, 0, 1.17 * s), 0.15 * s, 0.13 * s, sides=6 if hq else 4, color="iron")
        if hq:
            mb.tube((-0.32 * w * s, 0, 1.18 * s), (-0.32 * w * s, 0, 1.16 * s), 0.136 * s, 0.132 * s, sides=6, color="gold")

    with mb.bound_to("chest"):
        mb.plate([
            (-0.22 * w * s, 0, 1.33 * s),
            (-0.18 * w * s, -0.04 * s, 1.33 * s),
            (0.13 * w * s, -0.21 * g * s, 1.05 * s),
            (0.09 * w * s, -0.21 * g * s, 1.05 * s)
        ], 0.016 * s, "leather_dark")
        mb.sphere((0.08 * w * s, -0.215 * g * s, 1.16 * s), (0.032 * s, 0.02 * s, 0.032 * s), 6 if hq else 4, 3, "gold", smooth=False)

    for arm in ("lower_arm.R", "lower_arm.L"):
        head, tail = (Vector(p) for p in ctx.joints[arm])
        with mb.bound_to(arm):
            mb.tube(head.lerp(tail, 0.18), head.lerp(tail, 0.88), 0.062 * s, 0.052 * s, sides=6 if hq else 4, color="iron")
            if hq:
                mb.tube(head.lerp(tail, 0.8), head.lerp(tail, 0.88), 0.064 * s, 0.054 * s, sides=6, color="gold")

    _boot_cuffs(ctx, "leather_dark", flare=1.14, cords="gold")
    if hq:
        for side in ("L", "R"):
            knee, ankle = (Vector(p) for p in ctx.joints[f"shin.{side}"][:2])
            r = 0.085 * s * g * ctx.hero.leg_bulk
            with mb.bound_to(f"shin.{side}"):
                cop_pos = knee + (ankle - knee) * 0.06 + Vector((0, -r * 1.08, 0))
                mb.box(tuple(cop_pos), (0.045 * s, 0.018 * s, 0.035 * s), "gold")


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
    hair_slick(ctx)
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
    crimson-lined cape, high collar, swept-back platinum hair, and imperial star crest."""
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
    hair_cap(ctx)
    with mb.bound_to("head"):
        # Swept-back platinum-blond crest and ponytail.
        for ox in ((-0.09, 0.0, 0.09) if hq else (0.0,)):
            mb.path([
                _at(ctx, ox * 0.7, -0.11, 0.14),
                _at(ctx, ox, 0.02, 0.19),
                _at(ctx, ox * 1.1, 0.17, 0.12),
            ], [0.03 * s, 0.045 * s, 0.025 * s], 5 if hq else 3, "hair_white")
        mb.path([
            _at(ctx, 0.0, 0.17, 0.06),
            _at(ctx, 0.0, 0.25, -0.08),
            _at(ctx, 0.0, 0.22, -0.26),
        ], [0.048 * s, 0.042 * s, 0.018 * s], 5 if hq else 3, "hair_white")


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


def emperor_sovereign(ctx):
    """Emperor Aurelius Corvus: tall ivory-and-gold imperial mantle, silver beard, laurel-gear crown,
    and glowing Lift-Stone chest clasp."""
    mb, s, w, hq = ctx.mb, ctx.s, ctx.w, ctx.hq
    long_coat(ctx, "cloth_white", "gold", tail_len=0.28)
    cuirass(ctx, "cloth_white", "gold")
    epaulettes(ctx, "gold")
    cape(ctx, "cloth_white", length=0.28, lining="gold")
    sash(ctx, "gold", tail=True)
    _boot_cuffs(ctx, "gold", flare=1.15)
    with mb.bound_to("chest"):
        high_collar(ctx, "gold")
        my = _surface_y(ctx, _COAT_FRONT, 0.0, 1.27 * s) - 0.028 * s
        mb.sphere((0.0, my, 1.27 * s), 0.036 * s, 6 if hq else 4, 3, "liftstone", smooth=False)
    hair_cap(ctx)
    beard_full(ctx, length=0.16)
    _emperor_crown(ctx, cracked=False)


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
    """Tessa Rhyne: auburn side-swept hair with a long shoulder braid, buckled dark leather vest with
    rolled sleeves, wide brass-cartridge bandolier, and hip pistol holster."""
    mb, q, s, g, w, hq = ctx.mb, ctx.q, ctx.s, ctx.g, ctx.w, ctx.hq
    hair = ctx.hero.hair
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0.0, 0.03, 0.04), (0.20 * s, 0.21 * s, 0.21 * s), 8 if hq else 5, 4, hair, smooth=hq)
        # Side-swept fringe on viewer-left (+X) and braided crown on right (-X).
        mb.path([_at(ctx, 0.02, -0.15, 0.19), _at(ctx, 0.13, -0.16, 0.11), _at(ctx, 0.17, -0.11, -0.04)], [0.045 * s, 0.048 * s, 0.03 * s], 5 if hq else 3, hair)
        if hq:
            mb.path([_at(ctx, -0.05, -0.10, 0.20), _at(ctx, -0.17, -0.05, 0.13), _at(ctx, -0.18, 0.05, 0.04)], [0.03 * s] * 3, 5, hair)
    with mb.bound_to("chest"):
        # Long auburn braid falling forward over her right shoulder (-X).
        mb.path([
            Vector((-0.14 * w * s, -0.08 * g * s, 1.46 * s)),
            Vector((-0.19 * w * s, -0.16 * g * s, 1.28 * s)),
            Vector((-0.17 * w * s, -0.18 * g * s, 1.10 * s)),
        ], [0.042 * s, 0.036 * s, 0.016 * s], 5 if hq else 3, hair)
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


FEATURES = {f.__name__: f for f in (
    drill_commodore, old_helmsman, core_keeper, gale_gunner, free_fleet_flyer, sky_duelist, syndicate_lord, scrap_captain, vane_deckhand, vane_captain, vane_king, ship_surgeon, master_gunner, stormcaller_trainee, big_guns, bosun_build, morrow_finery, nomad_layers, nomad_hair, nomad_scarf, assassin_gear, sorcerer_amulet, sorcerer_hood, sorcerer_robe, sorcerer_sleeves, hair_cap, hair_wild, hair_long, hair_braid, hair_ponytail, hair_slick, hair_side_shave, hair_multicolor_corsair, hair_gray_sides,
    beard_full, goatee, moustache, eyepatch, scar, spectacles, goggles_up, face_mask, hood, bandana, tricorn,
    bicorne, shako, morion, warden_helm, hat_officer, long_coat, short_jacket, cuirass, pauldrons, epaulettes,
    cape, sash, cross_belt, bandolier, apron, tool_belt, tabard, keyring, medals, gold_buttons, high_collar,
    scarf, grapple_gauntlet, iron_arm, chain_wrap, dagger_sheaths, navigator_case, tool_harness, ear_guards,
    torn_shoulder, skeleton_pirate, cocked_tricorn, bomb_suit, hood_drawn, hair_may_warrior, may_soldier,
    cassian_unleashed, exchequer_vaelen, regulator_brask, marshal_vance, emperor_sovereign, emperor_ascendant, rue_forager,
    rachit_artificer, rachit_noble, rachit_swordsman, seraphyne_star_knight,
    seraphyne_technologist, seraphyne_bioengineer,
    draven_hunter, tessa_sharpshooter, old_maren, veyra_mentor, lt_sera, subject_zero, marquis_orlov,
)}


CAST = {
    # The hero, kept neutral so any player sees themselves. Warm and scrappy, the only big red accent
    # in the crew so they are always findable in a busy deck brawl.
    # The player, from the newVane reference: golden-brown hair, hazel-green eyes, a crooked half-smile and the
    # only red bandana in the sky. One body, three acts of clothes (see vane_deckhand, vane_captain, vane_king).
    "Vane": Hero(mouth=False, skin="skin_mid", hair="wood_mid", brow_color="hair_brown", iris="toxic_dark", top="cloth_white", legs="cloth_black", boots="leather", belt="leather", sleeve="cloth_white", forearm="skin_mid", width=0.96, girth=0.88, arm_bulk=0.95, leg_bulk=1.12, features=[
        ("vane_deckhand",),
    ]),
    "VaneCaptain": Hero(mouth=False, skin="skin_mid", hair="wood_mid", brow_color="hair_brown", iris="toxic_dark", top="cloth_black", legs="rock_dark", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="leather_dark", width=0.96, girth=0.88, arm_bulk=0.95, features=[
        ("vane_captain",),
    ]),
    "VaneKing": Hero(mouth=False, skin="skin_mid", hair="wood_mid", brow_color="hair_brown", iris="toxic_dark", top="enamel", legs="enamel", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="enamel", width=0.96, girth=0.88, arm_bulk=0.95, features=[
        ("vane_king",),
    ]),
    "CassianPirate": Hero(skin="skin_light", hair="hair_gray", top="cloth_white", legs="cloth_black", sleeve="faction_a", scale=1.06, width=1.05, features=[
        ("hair_cap",), ("beard_full", 0.34), ("scar",), ("long_coat", "faction_a"), ("gold_buttons",), ("epaulettes", "gold"), ("tricorn",),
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
    "Rook": Hero(skin="skin_dark", hair="hair_black", top="canvas_dark", legs="navy", sleeve="skin_dark", forearm="skin_dark", scale=1.12, width=1.32, girth=1.28, arm_bulk=1.3, leg_bulk=1.2, iris="eye_dark", features=[
        ("hair_cap",), ("goggles_up",), ("big_guns",),
    ]),
    "Lyra": Hero(skin="skin_mid", hair="hair_brown", top="cloth_white", legs="cloth_white", boots="leather_dark", belt="gold", sleeve="cloth_white", forearm="skin_mid", width=0.86, girth=0.82, iris="amber", brow=1, features=[
        ("nomad_hair",), ("nomad_layers",), ("nomad_scarf",),
    ]),
    "Sable": Hero(mouth=False, skin="skin_light", hair="hair_black", top="faction_a", legs="cloth_black", boots="cloth_black", belt="leather", sleeve="faction_a", forearm="faction_a", glove="cloth_black", scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=0, iris="silver", features=[
        ("sorcerer_hood", "cloth_black", "faction_a"), ("assassin_gear",),
    ]),
    # Sable for her Dagger Dance: the hood drawn down over her face, the face gone dark, the eyes burning red.
    "SableHooded": Hero(mouth=False, skin="abyss", hair="hair_black", brow_color="abyss", top="faction_a", legs="cloth_black", boots="cloth_black", belt="leather", sleeve="faction_a", forearm="faction_a", glove="cloth_black", scale=0.97, width=0.76, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=2, iris="ember", sclera="abyss", eye_scale=1.15, features=[
        ("sorcerer_hood", "cloth_black", "cloth_black"), ("assassin_gear",), ("hood_drawn",),
    ]),
    "Brill": Hero(mouth=False, skin="skin_light", hair="hair_gray", top="faction_b", legs="cloth_black", boots="leather_dark", belt="leather", sleeve="faction_a", forearm="skin_light", scale=0.95, width=1.3, girth=1.38, arm_bulk=1.25, leg_bulk=1.25, brow=1, iris="eye_dark", features=[
        ("hair_cap",), ("bosun_build",),
    ]),
    # The jittery trainee stormcaller: small, wiry, all eyes and frizz, buried in a coat cut for someone
    # twice his size and hung with gear that sparks.
    "Ivo": Hero(mouth=False, skin="skin_light", hair="hair_black", top="canvas", legs="cloth_black", boots="leather_dark", belt="leather", sleeve="storm", forearm="storm", glove="leather_dark", scale=0.92, width=0.82, girth=0.78, arm_bulk=0.85, leg_bulk=1.12, brow=-1, iris="wind", eye_scale=1.45, singed_brow=-1, features=[
        ("stormcaller_trainee",),
    ]),
    # The pressed master gunner: broad, heavily muscled and still as a loaded gun. Shaved and tattooed with a
    # tally of days or ships, one eye milky and blind, the other locked on you.
    "Hask": Hero(mouth=False, skin="skin_mid", hair="rock_dark", top="canvas", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="skin_mid", forearm="skin_mid", scale=1.06, width=1.22, girth=1.12, arm_bulk=1.35, leg_bulk=1.12, brow=2, iris="steel", blind_eye=1, features=[
        ("master_gunner",),
    ]),
    # The gaunt ship's surgeon: tall, skeletal and pallid, a shaved skull, a sutured smile, one milky eye and
    # one that examines you like a specimen.
    "Wren": Hero(mouth=False, skin="skin_light", hair="hair_black", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="leather", sleeve="cloth_white", forearm="skin_light", scale=1.1, width=0.86, girth=0.76, arm_bulk=0.72, leg_bulk=0.85, brow=0, iris="eye_dark", blind_eye=1, features=[
        ("ship_surgeon",),
    ]),
    # The bellowing Scrap-brig rival: a barrel of bravado on short legs, mutton chops, a gold tooth and a hat
    # far too big for him, already leaning towards the exit.
    "Gorse": Hero(mouth=False, skin="skin_mid", hair="hair_red", iris="amber", top="velvet", legs="cloth_brown", boots="leather_dark", belt="leather", sleeve="canvas_dark", forearm="canvas_dark", scale=0.95, width=1.22, girth=1.3, arm_bulk=1.1, leg_bulk=1.15, brow=-1, features=[
        ("scrap_captain",),
    ]),
    # The pinched Syndicate toll-lord: tall, brittle-thin and powdered white, monocled, already eyeing the exit.
    "Ashgrave": Hero(mouth=False, skin="enamel", hair="hair_gray", brow_color="hair_black", iris="faction_a", top="cloth_white", legs="faction_c", boots="cloth_white", belt="faction_c", sleeve="faction_a", forearm="faction_a", glove="enamel", scale=1.1, width=0.8, girth=0.74, arm_bulk=0.7, leg_bulk=0.8, brow=-1, features=[
        ("syndicate_lord",),
    ]),
    # The untouchable sky-lounge duelist: statuesque and heavy-lidded, chin up, wine-dark coiffure towering.
    "Thrace": Hero(mouth=False, skin="skin_light", hair="velvet", iris="grass", top="silver", legs="cloth_black", boots="cloth_black", belt="cloth_black", sleeve="velvet", forearm="cloth_black", glove="cloth_black", scale=1.06, width=0.88, girth=0.8, arm_bulk=0.8, leg_bulk=0.92, features=[
        ("sky_duelist",),
    ]),
    # The joyful free-fleet wingmate: compact and quick, all grin, goggles up and patched twice over.
    "Ria": Hero(mouth=False, skin="skin_mid", hair="hair_black", iris="amber", top="hair_red", legs="canvas_dark", boots="leather_dark", belt="leather", sleeve="hair_red", forearm="skin_mid", glove="leather_dark", scale=0.94, width=0.92, girth=0.86, arm_bulk=0.9, leg_bulk=0.95, features=[
        ("free_fleet_flyer",),
    ]),
    # The laughing master gunner of the old crew: curly copper-red hair, brass goggles pushed up, buckled leather vest over a cream work shirt.
    "Mirren": Hero(
        mouth=False, skin="skin_light", hair="hair_red", brow_color="hair_brown",
        iris="hair_brown", eye_scale=1.08, brow=0, brow_weight=0.78, brow_arch=0.014, nose=0.82,
        top="canvas", legs="rock_dark", boots="leather_dark", belt="leather_dark",
        sleeve="canvas", forearm="skin_light",
        scale=0.97, width=0.92, girth=0.88, arm_bulk=0.90, leg_bulk=0.94,
        features=[("gale_gunner",)],
    ),
    # The weary keeper of the Lift-Core: solid and soft-framed, heavy-lidded, buttoned to the throat.
    "Odessa": Hero(mouth=False, skin="skin_dark", hair="hair_gray", brow_color="hair_gray", iris="leather", top="storm", legs="cloth_brown", boots="leather_dark", belt="leather_dark", sleeve="storm", forearm="storm", scale=1.0, width=1.12, girth=1.14, arm_bulk=1.05, leg_bulk=1.15, brow=-1, features=[
        ("core_keeper",),
    ]),
    # The old helmsman who doesn't trust luck: tall and rangy, a walrus moustache under a storm-hat.
    "Tobin": Hero(mouth=False, skin="skin_mid", hair="hair_gray", iris="steel", top="canvas", legs="rock_dark", boots="leather_dark", belt="leather", sleeve="navy", forearm="navy", scale=1.08, width=0.95, girth=0.9, arm_bulk=0.9, leg_bulk=0.95, brow=-1, features=[
        ("old_helmsman",),
    ]),
    "Thorne": Hero(skin="enamel", hair="hair_black", top="faction_a", legs="faction_a", boots="cloth_black", belt="faction_c", sleeve="cloth_black", scale=1.06, brow=2, iris="faction_b", sclera="abyss", features=[
        ("sorcerer_robe",), ("sorcerer_hood",), ("sorcerer_sleeves",), ("sorcerer_amulet",),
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
    "Krag": Hero(skin="skin_mid", hair="hair_red", top="leather_dark", legs="cloth_black", boots="iron", sleeve="skin_mid", scale=1.2, width=1.42, girth=1.55, brow=2, features=[
        ("beard_full", 0.4), ("eyepatch",), ("bandana", "rust_dark", False), ("apron", "rust_dark"), ("pauldrons", "rust_dark", True), ("chain_wrap",), ("iron_arm", "L"), ("sash", "rust"),
    ]),
    "Vex": Hero(skin="skin_light", hair="hair_white", top="faction_a", legs="cloth_black", sleeve="faction_a", glove="faction_c", width=0.9, girth=0.86, brow=1, features=[
        ("hair_side_shave", False), ("short_jacket", "faction_c", "faction_a"), ("cape", "faction_b", 0.5), ("sash", "faction_b"),
    ]),
    "Vesper": Hero(skin="skin_light", hair="hair_black", top="faction_b", legs="cloth_black", sleeve="faction_b", glove="faction_c", width=0.9, girth=0.86, brow=1, features=[
        ("hair_side_shave", True), ("short_jacket", "faction_c", "faction_b"), ("cape", "faction_a", 0.5), ("sash", "faction_a"),
    ]),
    "Roxanne": Hero(skin="skin_light", hair="hair_black", iris="amber", top="faction_c", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="faction_c", glove="leather_dark", width=0.92, girth=0.88, brow=1, features=[
        ("hair_multicolor_corsair",), ("cuirass", "silver", "brass"), ("pauldrons", "brass"), ("sash", "faction_a"),
    ]),
    "May": Hero(skin="skin_light", hair="hair_black", iris="amber", top="cloth_black", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="cloth_black", forearm="iron", glove="leather_dark", width=0.92, girth=0.88, arm_bulk=0.95, brow=1, features=[
        ("may_soldier",),
    ]),
    # Gimble: the small pirate invader who leads the third assault glider boarding wave in Act III.
    # Diminutive, wiry, fierce, wearing a cocked tricorn, eyepatch, scar, cross-belt and boarding daggers.
    "Gimble": Hero(mouth=False, skin="skin_mid", hair="hair_red", brow_color="hair_brown", iris="amber", top="leather_dark", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="leather_dark", forearm="skin_mid", glove="leather_dark", scale=0.78, width=0.88, girth=0.85, arm_bulk=0.92, leg_bulk=0.90, brow=2, features=[
        ("hair_wild",), ("cocked_tricorn",), ("eyepatch",), ("scar",), ("cross_belt", "leather_dark"), ("dagger_sheaths",), ("sash", "gem_red"),
    ]),
    "Malakor": Hero(skin="skin_mid", hair="hair_black", top="iron", legs="iron", boots="iron", sleeve="iron_light", forearm="iron", glove="iron", scale=1.26, width=1.34, girth=1.4, features=[
        ("warden_helm",), ("cuirass", "iron", "faction_b"), ("pauldrons", "iron_light", True), ("tabard", "faction_a", "faction_b"), ("keyring",), ("cape", "faction_c", 0.32),
    ]),
    "ArmadaSoldier": Hero(skin="skin_light", hair="hair_brown", top="faction_a", legs="enamel", sleeve="faction_a", glove="enamel", features=[
        ("hair_cap",), ("long_coat", "faction_a", "enamel", 0.68), ("cross_belt", "enamel"), ("gold_buttons",), ("shako", "faction_a", "enamel"),
    ]),
    "ArmadaOfficer": Hero(skin="skin_light", hair="hair_blond", top="enamel", legs="enamel", sleeve="faction_a", glove="enamel", width=0.98, features=[
        ("hair_cap",), ("moustache",), ("long_coat", "faction_a", "enamel", 0.5), ("epaulettes", "gold"), ("sash", "gold_dark"), ("gold_buttons",), ("hat_officer", "faction_a"),
    ]),
    # Commodore Hale: the drill-book officer who court-martialled Rook. Tall, rake-thin and rigid, grey mutton chops,
    # the red drill book always clamped under his arm.
    "Hale": Hero(mouth=False, skin="skin_light", hair="hair_gray", brow_color="hair_gray", iris="steel", top="enamel", legs="enamel", boots="leather_dark", belt="leather_dark", sleeve="faction_a", forearm="faction_a", glove="enamel", scale=1.08, width=0.84, girth=0.8, arm_bulk=0.82, leg_bulk=0.88, brow=2, features=[
        ("drill_commodore",),
    ]),
    "RoyalGuard": Hero(skin="skin_mid", hair="hair_black", top="silver", legs="faction_a", boots="faction_a", sleeve="silver", forearm="silver", glove="gold_dark", scale=1.08, width=1.14, girth=1.1, features=[
        ("morion", "silver", "faction_c"), ("cuirass", "silver", "gold"), ("pauldrons", "gold_dark"), ("tabard", "faction_a", "gold"), ("cape", "faction_a", 0.34),
    ]),
    "ExchequerVaelen": Hero(mouth=False, skin="skin_light", hair="hair_gray", brow_color="hair_gray", iris="amber", top="velvet", legs="cloth_black", boots="cloth_black", belt="gold", sleeve="velvet", forearm="velvet", glove="enamel", scale=1.06, width=0.86, girth=0.82, arm_bulk=0.82, leg_bulk=0.86, brow=1, features=[
        ("exchequer_vaelen",),
    ]),
    # Regulator Brask, Odessa's old jailer: portly, ginger, and pleased with himself.
    "Brask": Hero(mouth=False, skin="skin_light", hair="hair_red", brow_color="hair_red", iris="steel", top="cloth_white", legs="cloth_black", boots="leather_dark", belt="leather_dark", sleeve="navy", forearm="navy", glove="leather", scale=0.98, width=1.1, girth=1.25, arm_bulk=1.02, leg_bulk=0.98, brow=1, features=[
        ("regulator_brask",),
    ]),
    "MarshalVance": Hero(skin="skin_light", hair="hair_white", brow_color="hair_gray", iris="gem_blue", top="cloth_white", legs="cloth_white", boots="cloth_white", belt="gold", sleeve="cloth_white", forearm="cloth_white", glove="gold", scale=1.03, width=0.94, girth=0.9, arm_bulk=0.94, leg_bulk=0.96, brow=2, features=[
        ("marshal_vance",),
    ]),
    "Emperor": Hero(mouth=False, skin="skin_light", hair="hair_white", brow_color="hair_white", iris="gem_blue", top="cloth_white", legs="cloth_white", boots="gold", belt="gold", sleeve="cloth_white", forearm="cloth_white", glove="gold", scale=1.10, width=1.06, girth=1.02, arm_bulk=1.04, leg_bulk=1.04, brow=2, features=[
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
        mouth=False, skin="skin_light", hair="hair_red", brow_color="hair_brown", iris="amber",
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
}


def _face(ctx):
    """Portrait-grade face for HQ: almond eyes set into the skull, a lash line, a soft nose. Comms
    portraits and hub close-ups are rendered from this, so it earns its triangles."""
    if not ctx.hq:
        # The base LQ face stands off the skull and has dark eyes, so these replace it.
        if ctx.hero.iris:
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

