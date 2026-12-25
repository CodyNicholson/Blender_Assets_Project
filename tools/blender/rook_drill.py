"""Rook's starting style for his own campaign, "Page Forty": the Drill Gunner, and the ramrod he fights with.

He is eighteen and has just signed on. The Armada had no uniform in his size.
Registered from catalog.py, like lyra_cast.py. Shared parts come from character_styles.py (Rook's other outfits).
"""
import math

from mathutils import Matrix, Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

NAVY, TRIM, SHIRT, SKIN = "navy", "cloth_blue", "cloth_white", "skin_dark"


# ---- His head --------------------------------------------------------------------------------------

def _young_face(ctx):
    """Rook's face at eighteen: the same level stare, broad nose and scars as cs._rook_face, over a bare square jaw."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    hair, skin = ctx.hero.hair, ctx.hero.skin

    def jaw(az, r, z):
        a = math.radians(az)
        return _at(ctx, r * math.sin(a), -r * math.cos(a), z)

    with mb.bound_to("head"):
        wide = 0.207 if hq else 0.221
        mb.sphere(_at(ctx, 0, 0.046, 0.022), (wide * s, wide * 0.92 * s, 0.182 * s), 9 if hq else 6, 5 if hq else 4, hair, smooth=False)
        # The jaw, squared off in skin: columns of (angle, top, jaw radius and height, chin radius and height).
        half = [(0, -0.1, 0.171, -0.155, 0.128, -0.206), (17, -0.1, 0.171, -0.154, 0.128, -0.205), (40, -0.08, 0.176, -0.13, 0.126, -0.19), (62, -0.05, 0.187, -0.095, 0.14, -0.165), (80, 0.0, 0.196, -0.05, 0.165, -0.13)]
        if not hq:
            half = [(0, -0.08, 0.184, -0.145, 0.126, -0.206), (32, -0.07, 0.186, -0.13, 0.13, -0.196), (74, -0.01, 0.198, -0.05, 0.165, -0.13)]
        columns = [(-az, *rest) for az, *rest in half[:0:-1]] + half
        mb.loft([[sc._cr_skull(ctx, az, top, -0.004), jaw(az, r1, z1), jaw(az, r2, z2), jaw(az, 0.12, (top + z2) / 2)] for az, top, r1, z1, r2, z2 in columns], skin)
        for sign in (1, -1):
            if hq:
                mb.sphere(_at(ctx, sign * 0.206, 0.008, -0.004), (0.02 * s, 0.036 * s, 0.054 * s), 6, 4, skin)
                mb.path([_at(ctx, sign * x, y, z) for x, y, z in ((0.026, -0.193, 0.074), (0.08, -0.181, 0.092), (0.132, -0.15, 0.088))], [0.0145 * s, 0.0155 * s, 0.008 * s], 4, hair)
                mb.loft([[_at(ctx, sign * x, y, top), _at(ctx, sign * x, y - 0.006, low), _at(ctx, sign * x, y + 0.03, low), _at(ctx, sign * x, y + 0.03, top)] for x, y, top, low in ((0.036, -0.187, 0.068, 0.044), (0.077, -0.19, 0.074, 0.046), (0.114, -0.174, 0.068, 0.041), (0.134, -0.142, 0.06, 0.034))], skin)
                # Short sideburns, ending level with the ear.
                sc._cr_sheet(ctx, [[sc._cr_skull(ctx, sign * az, z, 0.005) for z in (0.12, 0.03, low)] for az, low in ((62, 0.0), (74, -0.045), (86, -0.03))], hair, 0.012)
            else:
                mb.tube(_at(ctx, sign * 0.022, -0.188, 0.07), _at(ctx, sign * 0.13, -0.15, 0.09), 0.019 * s, sides=3, color=hair)
                mb.box(tuple(_at(ctx, sign * 0.077, -0.178, 0.026)), (0.066 * s, 0.032 * s, 0.052 * s), "eye_white")
                mb.box(tuple(_at(ctx, sign * 0.072, -0.19, 0.028)), (0.03 * s, 0.022 * s, 0.046 * s), "eye_dark")
            # Cotton in his ears.
            mb.sphere(_at(ctx, sign * (0.222 if hq else 0.216), -0.012, 0.0), (0.022 * s, 0.024 * s, 0.026 * s), 5 if hq else 4, 3, "enamel", smooth=False)
        if hq:
            mb.sphere(_at(ctx, 0, -0.196, -0.042), (0.045 * s, 0.022 * s, 0.02 * s), 6, 3, skin)
            sc._armada_mouth(ctx, ((-0.044, -0.107, -0.114), (0.0, -0.101, -0.114), (0.044, -0.107, -0.114)), "leather_dark", 0.009)
            sc._armada_mouth(ctx, ((-0.038, -0.112, -0.118), (0.0, -0.112, -0.133), (0.038, -0.112, -0.118)), "leather", 0.014)
            for run in (((-0.172, 0.07), (-0.152, 0.052), (-0.134, 0.028)), ((-0.18, 0.018), (-0.15, -0.002), (-0.118, -0.03)), ((-0.17, -0.02), (-0.135, -0.038), (-0.092, -0.052))):
                mb.path([sc._on_skull(ctx, x, z, 0.002) for x, z in run], [0.002 * s, 0.0042 * s, 0.002 * s], 3, "skin_mid")
        else:
            mb.tube(_at(ctx, 0, -0.17, 0.04), _at(ctx, 0, -0.2, -0.045), 0.012 * s, 0.036 * s, sides=3, color=skin)
            mb.box(tuple(_at(ctx, 0, -0.192, -0.115)), (0.086 * s, 0.024 * s, 0.018 * s), "rust_dark")


def _recruit_cap(ctx):
    """A plain round cloth cap, a size too small: it perches on his curls, tipped to one side. No badge."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tilt = Matrix.Translation(ctx.centre) @ Matrix.Rotation(math.radians(-11), 4, "Y") @ Matrix.Rotation(math.radians(4), 4, "X") @ Matrix.Translation(-ctx.centre)
    rows = [(0.15, 0.17), (0.157, 0.206), (0.157, 0.236), (0.152, 0.239), (0.182, 0.272), (0.178, 0.287), (0.06, 0.298)] if hq else [(0.158, 0.17), (0.162, 0.236), (0.186, 0.276), (0.06, 0.296)]
    colors = (TRIM, TRIM, NAVY, NAVY, TRIM, NAVY) if hq else (TRIM, NAVY, NAVY)
    with mb.bound_to("head"), mb.xf(tilt):
        with mb.xf(Matrix.Translation(ctx.centre) @ Matrix.Scale(s, 4)):
            mb.lathe(rows, 12 if hq else 7, lambda i, _j: colors[i], smooth=False, caps=(False, True), phase=-math.pi / 2)
        sc._armada_peak(ctx, 0.155, 0.212, 0.082, 0.034)


# ---- His uniform ------------------------------------------------------------------------------------

def rook_drill_gunner(ctx):
    """A navy recruit's jacket made for a smaller man: sleeves that stop at the elbow, buttons straining over a white
    shirt, a hem that doesn't reach his belt, and trousers that don't reach his boots. Dunmore's dented spyglass hangs
    on a cord, and there's a gunner's rag in his belt."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    up = lambda lift: lift if hq else lift + 0.01

    def p(x, y, z):
        return Vector((x, y, z)) * s

    def facing(at, out):
        return mb.xf(sc._scrap_facing(ctx, at, out))

    mb.plain = {NAVY, TRIM, "enamel", "canvas_dark", SHIRT}  # Even cloth, no weave.
    cs._rook_shed(mb, ("hips", "shin.L", "shin.R"), ())  # The shared belt and boots are too thick for him.

    # ---- The jacket, open at the throat, and the band of shirt showing under its hem.
    rows = [(0.308, 0.224, 0.214, 1.05, 1.05, 1.05), (0.366, 0.256, 0.24, 1.14, 1.14, 1.14), (0.396, 0.252, 0.25, 1.235, 1.25, 1.26), (0.33, 0.188, 0.208, 1.31, 1.36, 1.357), (0.186, 0.128, 0.14, 1.358, 1.415, 1.405), (0.085, 0.085, 0.085, 1.39, 1.445, 1.435)]
    if not hq:
        del rows[1]
    bare = {3: (20, SHIRT), 4: (50, SKIN), 5: (999, SKIN)} if hq else {2: (10, SHIRT), 3: (50, SKIN), 4: (999, SKIN)}

    def cloth(i, az):
        limit, color = bare.get(i, (-1, NAVY))
        return color if az < limit else NAVY
    on = cs._rook_shell(ctx, "chest", rows, cloth)
    waist = [(0.262, 0.192, 0.186, 0.915, 0.915, 0.915), (0.262, 0.192, 0.186, 0.988, 0.988, 0.988), (0.284, 0.212, 0.205, 0.982, 0.982, 0.982), (0.286, 0.213, 0.206, 1.004, 1.004, 1.004), (0.32, 0.232, 0.222, 1.09, 1.09, 1.09)]
    if not hq:
        del waist[3]
    # Its hem sits just below the ribs, so the shirt under it is a separate, narrower shell.
    low = cs._rook_shell(ctx, "spine", waist, lambda i, _az: SHIRT if i == 0 else TRIM if i < len(waist) - 2 else NAVY, "chest")

    # ---- Four buttons doing the work of six. The jacket gapes between them, and pulls into creases beside them.
    buttons = [("chest", on, 1.262), ("chest", on, 1.192), ("chest", on, 1.12), ("spine", low, 1.045)]
    gaps = [("chest", on, 1.228, 0.034), ("chest", on, 1.156, 0.044), ("chest", on, 1.084, 0.038)]
    for bone, face, z, half in gaps:
        with mb.bound_to(bone):
            at, out = face(0, z, up(0.004))
            with facing(at, out):
                lens = [(0, 0.031), (-half, 0.006), (-half, -0.006), (0, -0.031), (half, -0.006), (half, 0.006)] if hq else [(0, 0.032), (-half, 0), (0, -0.032), (half, 0)]
                if hq:
                    mb.plate([(x * 1.35, y * 1.08, -0.004) for x, y in lens], 0.012, TRIM)
                mb.plate([(x, y, 0.003) for x, y in lens], 0.014, SHIRT)
    for bone, face, z in buttons:
        with mb.bound_to(bone):
            at, out = face(0, z, up(0.004))
            cs._rook_stud(mb, at, out, [(0.025 * s, 0.0), (0.025 * s, 0.012 * s), (0.014 * s, 0.02 * s)] if hq else [(0.032 * s, 0.0), (0.02 * s, 0.022 * s)], 6 if hq else 4, "brass")
            if hq:
                for sign in (1, -1):
                    for rise in (0.02, -0.016):
                        a, b = face(sign * 6, z + rise * 0.25, 0.001)[0], face(sign * 25, z + rise, 0.001)[0]
                        mb.tube(a, b, 0.0065 * s, 0.0015 * s, sides=3, color=TRIM)

    # A stiff collar he can't close.
    sc._armada_collar(ctx, (0.176, 1.352), (0.214, 1.436), 42, NAVY, TRIM, NAVY, 0.03)

    # ---- Arms. The sleeves end at the elbow; below that they're bare, and black with powder.
    for side, sign in (("L", 1), ("R", -1)):
        upper, fore = f"upper_arm.{side}", f"lower_arm.{side}"
        if hq:
            sc._scrap_cloth(ctx, upper, [(0.05, -0.112), (0.108, -0.07), (0.133, 0.0), (0.132, 0.07), (0.12, 0.14), (0.117, 0.212)], NAVY)
            sc._scrap_cloth(ctx, upper, [(0.117, 0.204), (0.126, 0.206), (0.129, 0.252), (0.108, 0.254)], TRIM)
            skin = lambda i, j: "leather_dark" if (i, j) in ((2, 5), (3, 5), (3, 6), (2, 2)) else SKIN
            sc._scrap_cloth(ctx, fore, [(0.092, -0.045), (0.114, 0.02), (0.118, 0.07), (0.098, 0.135), (0.077, 0.2), (0.07, 0.226)], skin)
            sc._scrap_cloth(ctx, fore, [(0.076, 0.168), (0.084, 0.172), (0.079, 0.222), (0.068, 0.224)], "enamel")
        else:  # Four-sided and square to the limb, or its corners poke through.
            a, b = (Vector(q) for q in ctx.joints[upper])
            way = (b - a).normalized() * s
            with mb.bound_to(upper):
                mb.tube(a - way * 0.085, a + way * 0.02, 0.085 * s, 0.158 * s, sides=4, color=NAVY)
                mb.tube(a + way * 0.02, a + way * 0.205, 0.158 * s, 0.142 * s, sides=4, color=NAVY)
                mb.tube(a + way * 0.2, a + way * 0.262, 0.156 * s, 0.158 * s, sides=4, color=TRIM)
            a, b = (Vector(q) for q in ctx.joints[fore])
            way = (b - a).normalized() * s
            with mb.bound_to(fore):
                mb.tube(a - way * 0.03, a + way * 0.17, 0.126 * s, 0.092 * s, sides=4, color=SKIN)
                mb.tube(a + way * 0.165, a + way * 0.225, 0.1 * s, 0.092 * s, sides=4, color="enamel")

    # ---- Belt, buckle and rag.
    n = 12 if hq else 8
    ring = lambda rx, ry, z: [p(rx * math.sin(2 * math.pi * k / n), -ry * math.cos(2 * math.pi * k / n), z) for k in range(n)]
    with mb.bound_to("hips"):
        mb.loft([ring(0.262, 0.186, 0.75), ring(0.268, 0.2, 0.86)], ctx.hero.legs, caps=(True, False)) if not hq else None
        if hq:
            mb.loft([ring(0.268, 0.19, 0.75), ring(0.275, 0.205, 0.86)], ctx.hero.legs, caps=(True, False))
        mb.loft([ring(0.284, 0.214, 0.852), ring(0.284, 0.214, 0.922)], "leather_dark", caps=(True, True))
        mb.box(p(0, -0.218, 0.888), (0.1 * s, 0.03 * s, 0.082 * s), "iron_light")
        if hq:
            mb.box(p(0, -0.23, 0.888), (0.058 * s, 0.016 * s, 0.042 * s), "leather_dark")
        # The rag, hanging over the belt at his right hip.
        with facing(p(-0.215, -0.158, 0.87), (-0.62, -0.78, 0.0)):
            rag = [(-0.05, 0.05), (-0.062, -0.13), (-0.02, -0.105), (0.012, -0.16), (0.05, -0.115), (0.046, 0.05)] if hq else [(-0.05, 0.05), (-0.06, -0.14), (0.05, -0.12), (0.046, 0.05)]
            mb.plate([(x, y, 0.012) for x, y in rag], 0.018, "wood_red")

    # ---- Dunmore's spyglass, on a cord from his right shoulder to his left side.
    lift = 0.012 if hq else 0.034
    run = [("chest", on(180, 1.2, lift)), ("chest", on(-150, 1.29, lift)), ("chest", (p(-0.215, 0.05, 1.42), Vector((-0.2, 0.2, 1)).normalized())), ("chest", (p(-0.215, -0.09, 1.396), Vector((-0.2, -0.5, 0.8)).normalized())), ("chest", on(-34, 1.27, lift)), ("chest", on(-12, 1.17, lift + 0.012)), ("chest", on(14, 1.09, lift + 0.012)), ("spine", low(38, 1.02, lift))]
    run += [("spine", low(90, 0.99, lift)), ("chest", on(140, 1.09, lift)), run[0]]
    if not hq:
        run = [run[k] for k in (0, 1, 2, 3, 4, 5, 6, 7, 9, 0)]
    cs._rook_strip(ctx, run, 0.013 if hq else 0.017, 0.011, "leather", "leather", 0.004)
    with mb.bound_to("spine"):
        at, out = low(42, 1.0, up(0.056))
        with facing(at, out), mb.xf(Matrix.Rotation(math.radians(-62), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X")):
            k = 8 if hq else 5
            tube = [(0.03, -0.13), (0.036, -0.126), (0.036, -0.108), (0.028, -0.104), (0.03, -0.02), (0.037, -0.016), (0.037, 0.0), (0.035, 0.004), (0.038, 0.1), (0.047, 0.106), (0.047, 0.13), (0.038, 0.132)] if hq else [(0.036, -0.13), (0.034, 0.0), (0.05, 0.13)]
            paint = lambda i, j: "gold_dark" if i in (1, 5, 9) else "leather_dark" if i == 3 else "rust_dark" if (i, j) in ((7, 5), (7, 6)) else "brass"
            mb.lathe(tube, k, paint if hq else "brass", smooth=False)
            mb.lathe([(0.03, 0.128), (0.026, 0.138)] if hq else [(0.036, 0.128), (0.03, 0.14)], k, "glass", smooth=False)

    # ---- Trousers that stop short: a strip of bare shin, then the boots.
    for side in ("L", "R"):
        shin = f"shin.{side}"
        if hq:
            sc._scrap_cloth(ctx, shin, [(0.07, -0.07), (0.106, -0.03), (0.109, 0.03), (0.104, 0.1), (0.113, 0.102), (0.113, 0.13), (0.085, 0.132)], lambda i, _j: "canvas_dark" if i == 4 else ctx.hero.legs)
            sc._scrap_cloth(ctx, shin, [(0.092, 0.11), (0.084, 0.2)], SKIN)
            sc._scrap_cloth(ctx, shin, [(0.09, 0.186), (0.108, 0.19), (0.106, 0.228), (0.098, 0.232), (0.098, 0.33)], lambda i, _j: "leather" if i < 2 else "leather_dark")
        else:
            a, b = (Vector(q) for q in ctx.joints[shin])
            way = (b - a).normalized() * s
            with mb.bound_to(shin):
                mb.tube(a - way * 0.03, a + way * 0.125, 0.108 * s, 0.118 * s, sides=4, color=ctx.hero.legs)
                mb.tube(a + way * 0.12, a + way * 0.2, 0.096 * s, 0.09 * s, sides=4, color=SKIN)
                mb.tube(a + way * 0.195, a + way * 0.24, 0.118 * s, 0.118 * s, sides=4, color="leather")
                mb.tube(a + way * 0.235, a + way * 0.33, 0.104 * s, 0.1 * s, sides=4, color=ctx.hero.boots)

    _young_face(ctx)
    cs._rook_crop(ctx, "curls")
    _recruit_cap(ctx)


# ---- His weapon -------------------------------------------------------------------------------------

def ramrod(mb, hq):
    """A gunner's ramrod: a long ash pole with an iron-shod rammer at the top to drive the shot home, and a scorched
    fleece sponge at the other end to swab the barrel."""
    h, k = 1.74, 8 if hq else 5
    mb.tube((0, 0, 0.2), (0, 0, h - 0.14), 0.023, sides=6 if hq else 4, color="wood_light")
    head = [(0.03, 1.52), (0.058, 1.55), (0.058, 1.585), (0.052, 1.587), (0.056, 1.675), (0.066, 1.678), (0.066, 1.722), (0.05, 1.74)] if hq else [(0.03, 1.52), (0.06, 1.56), (0.062, 1.67), (0.07, 1.675), (0.06, 1.74)]
    mb.lathe(head, k, (lambda i, _j: "iron" if i in (1, 4, 5, 6) else "wood_dark") if hq else (lambda i, _j: "iron" if i >= 2 else "wood_dark"), smooth=False)
    sponge = [(0.022, 0.0), (0.054, 0.012), (0.066, 0.07), (0.058, 0.1), (0.067, 0.15), (0.058, 0.2), (0.03, 0.222)] if hq else [(0.04, 0.0), (0.068, 0.07), (0.064, 0.18), (0.03, 0.22)]
    mb.lathe(sponge, 9 if hq else 5, lambda i, j: "rock_dark" if i < (2 if hq else 1) or (hq and i == 2 and j % 2) else "canvas", smooth=False)
    mb.tube((0, 0, 0.21), (0, 0, 0.262), 0.034, 0.028, sides=6 if hq else 4, color="iron")
    if hq:
        mb.lathe([(0.0275 + 0.004 * (j % 2), 0.8 + 0.25 * j / 10) for j in range(11)], 6, "rope", smooth=False)
        for z in (0.52, 1.3):
            mb.tube((0, 0, z), (0, 0, z + 0.02), 0.027, sides=6, color="iron")
    else:
        mb.tube((0, 0, 0.8), (0, 0, 1.05), 0.034, sides=4, color="rope")
    mb.socket("grip", (0, 0, 0.93))
    mb.socket("trail_tip", (0, 0, h))


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"rook_drill_gunner": rook_drill_gunner}
CAST = {
    "RookDrillGunner": Hero(skin=SKIN, hair="hair_black", top=NAVY, legs="enamel", boots="leather_dark", belt="leather_dark", sleeve=NAVY, forearm=SKIN, scale=1.1, width=1.22, girth=1.14, arm_bulk=1.2, leg_bulk=1.12, mouth=False, iris="leather", brow_weight=0.05, eye_scale=0.92, nose=1.1, features=[("rook_drill_gunner",)]),
}
PROPS = {"SM_Prop_Ramrod": ramrod}
FACTIONS = {"SK_RookDrillGunner": "Gilded", "SM_Prop_Ramrod": "Gilded"}
CLIPS = {"RookDrillGunner": sc.ROOK_CLIPS}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
    sc.EXTRA_CLIPS.update(CLIPS)
