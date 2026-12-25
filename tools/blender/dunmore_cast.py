"""Sergeant Tamsin Dunmore, Rook's gun captain in "Page Forty", from the user's two portraits.

DunmoreYoung is the sergeant who teaches him to look before he fires. DunmoreOld is the same woman about seventeen years
on: grey, in a long coat with no rank showing. They share one face. Registered from catalog.py, like rook_drill.py.
"""
import math

from mathutils import Matrix, Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

NAVY, TRIM, SHIRT = "navy", "cloth_blue", "cloth_white"
FADED, COAT, WORN = "cloth_blue", "cloth_black", "rock_dark"  # Her old jacket, her long coat and its rubbed edges.
PLAIN = {NAVY, TRIM, SHIRT, COAT, WORN, "enamel", "leather", "leather_dark", "brass", "gold", "storm", "storm_dark", "wood_red", "hair_red", "hair_brown", "hair_gray", "hair_white", "rock", "rock_dark"}


# ---- Her head --------------------------------------------------------------------------------------

def _hair(ctx, old):
    """Parted near the middle and drawn back over the tops of her ears into a low knot at the nape, with loose strands
    at her temples. Older, the knot has slipped and more of it has come down."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    tones = ("hair_gray", "hair_white", "rock") if old else ("wood_red", "hair_red", "hair_brown")
    half = [(0, 0.137), (28, 0.13), (52, 0.104), (70, 0.055), (96, 0.046), (122, -0.075), (150, -0.118), (180, -0.13)] if hq else [(0, 0.137), (38, 0.125), (76, 0.055), (118, -0.07), (180, -0.14)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.008 if hq else 0.018) + 0.016 * min(1.0, 3 * u), tones[0])

    def over(sign, stations):
        run = []
        for az, z, lift, wide in stations:
            p = (sc._cr_skull(ctx, sign * az, z, lift + (0.0 if hq else 0.008)) - ctx.centre) / s
            run.append((p.x, p.y, p.z, wide))
        return run
    locks = []
    for sign in (1, -1):
        lit = 1 if sign > 0 else -1
        locks += [
            (over(sign, ((7, 0.14, 0.012, 0.02), (44, 0.122, 0.036, 0.04), (84, 0.078, 0.036, 0.044), (124, 0.0, 0.034, 0.044), (166, -0.07, 0.026, 0.02))), 1 if sign < 0 else 0, lit, True),
            (over(sign, ((9, 0.17, 0.02, 0.022), (56, 0.164, 0.04, 0.042), (100, 0.118, 0.038, 0.046), (140, 0.04, 0.034, 0.044), (172, -0.05, 0.026, 0.02))), 0, lit, True),
            (over(sign, ((16, 0.2, 0.024, 0.024), (84, 0.197, 0.034, 0.044), (128, 0.15, 0.036, 0.046), (158, 0.075, 0.034, 0.04), (178, -0.03, 0.026, 0.02))), 1, lit, False),
            (over(sign, ((108, -0.02, 0.012, 0.018), (130, -0.055, 0.028, 0.036), (152, -0.085, 0.03, 0.038), (174, -0.1, 0.026, 0.02))), -1, lit, False)]
    sc._wound_locks(ctx, locks, tones, 0.02, 1.3)

    # The knot: a round core with thick strands wound over it.
    k = Vector((0.0, 0.245, -0.075 if old else -0.06))
    r = 0.084 if old else 0.08
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, *k), (r * 1.08 * s, r * 0.86 * s, r * s), 9 if hq else 6, 6 if hq else 4, tones[2 if hq else 0], smooth=hq)
    if hq:
        wound = []
        for turn, streak in ((20, 1), (80, 0), (140, 0)):
            t = math.radians(turn)
            across, up = Vector((math.cos(t), 0, math.sin(t))), Vector((-math.sin(t), 0, math.cos(t)))
            run = []
            for a, w in ((-84, 0.012), (-45, 0.032), (0, 0.038), (45, 0.032), (84, 0.012)):
                a = math.radians(a)
                q = k + across * r * 1.12 * math.sin(a) + Vector((0, 1, 0)) * r * 0.92 * math.cos(a) + up * 0.026 * math.cos(a)
                run.append((q.x, q.y, q.z, w))
            wound.append((run, streak, 1, True))
        sc._wound_locks(ctx, wound, tones, 0.016, 1.2)
        with mb.bound_to("head"):
            ends = [((0.05, 0.27, -0.02), (0.11, 0.3, 0.02), (0.13, 0.31, -0.03)), ((-0.05, 0.28, -0.1), (-0.1, 0.31, -0.15), (-0.1, 0.3, -0.2))] if old else [((0.04, 0.28, -0.01), (0.075, 0.31, 0.03), (0.095, 0.31, 0.015))]
            for a, b, c in ends:
                sc._vane_lock(ctx, [(*a, 0.014), (*b, 0.013), (*c, 0.003)], 4, 0.01, 0, 1, 1.2, tones)

    # Strands that have worked loose in front of her ears.
    loose = [
        ([(-0.128, -0.15, 0.115, 0.012), (-0.182, -0.13, 0.06, 0.017), (-0.206, -0.105, -0.02, 0.014), (-0.196, -0.11, -0.1, 0.003)], 0, -1),
        ([(0.128, -0.15, 0.115, 0.012), (0.184, -0.128, 0.05, 0.018), (0.21, -0.1, -0.05, 0.016), (0.196, -0.108, -0.145, 0.003)], 1, 1)]
    if old:
        loose += [([(0.045, -0.178, 0.142, 0.01), (0.115, -0.185, 0.115, 0.013), (0.165, -0.162, 0.03, 0.01), (0.172, -0.15, -0.045, 0.003)], 1, 1), ([(-0.15, -0.13, 0.1, 0.01), (-0.212, -0.115, 0.02, 0.013), (-0.222, -0.095, -0.08, 0.011), (-0.206, -0.1, -0.17, 0.003)], 1, -1)]
    with mb.bound_to("head"):
        for run, streak, lit in loose if hq else loose[:2]:
            sc._vane_lock(ctx, run, 6 if hq else 3, 0.012, streak, lit, 1.5, tones)
        if old and hq:  # The last of the red, running back from her parting.
            for sign in (1, -1):
                mb.path([sc._cr_skull(ctx, sign * az, z, up) for az, z, up in ((12, 0.155, 0.032), (50, 0.144, 0.05), (92, 0.1, 0.048), (128, 0.025, 0.044))], [0.003 * s, 0.0075 * s, 0.0075 * s, 0.003 * s], 4, "rust_dark")


def _face(ctx, old):
    """A long, weathered face: level green eyes, a nose broken once, freckles, and powder burnt into her left cheek."""
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    brow = ((0.03, -0.193, 0.092), (0.128, -0.166, 0.078), 0.0135) if old else ((0.03, -0.193, 0.078), (0.128, -0.166, 0.092), 0.0135)
    sc._vane_eyes(ctx, brow=brow)
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
            if not old:  # Cotton, against the guns.
                mb.sphere(_at(ctx, sign * (0.226 if hq else 0.222), -0.006, 0.0), (0.017 * s, 0.021 * s, 0.022 * s), 5 if hq else 4, 3, "enamel", smooth=False)
        if not hq:
            lips = ((-0.046, -0.105, -0.113), (0.0, -0.101, -0.111), (0.046, -0.105, -0.113)) if old else ((-0.042, -0.101, -0.109), (0.0, -0.1, -0.11), (0.046, -0.094, -0.102))
            sc._armada_mouth(ctx, lips, "skin_dark")
            return
        # Longer in the chin than most of the crew.
        mb.sphere(_at(ctx, 0, -0.112, -0.146), (0.07 * s, 0.052 * s, 0.036 * s), 8, 4, skin)
        # The bridge, knocked a little to one side.
        mb.path([_at(ctx, 0.0, -0.186, 0.05), _at(ctx, 0.007, -0.205, 0.012), _at(ctx, -0.002, -0.216, -0.022)], [0.011 * s, 0.015 * s, 0.014 * s], 5, skin)
        mb.path([_at(ctx, -0.012, -0.21, 0.014), _at(ctx, 0.008, -0.221, 0.01), _at(ctx, 0.021, -0.206, 0.004)], [0.0012 * s, 0.0024 * s, 0.0012 * s], 3, "skin_mid")
        if old:
            sc._closed_lips(ctx, ((-0.042, -0.108, -0.113), (-0.022, -0.101, -0.119), (0.0, -0.102, -0.125), (0.022, -0.101, -0.119), (0.042, -0.108, -0.113)), ((-0.046, -0.1125), (-0.018, -0.1105), (0.018, -0.1105), (0.046, -0.1125)), "skin_mid")
        else:
            sc._closed_lips(ctx, ((-0.042, -0.103, -0.108), (-0.022, -0.098, -0.117), (0.0, -0.099, -0.123), (0.022, -0.097, -0.116), (0.044, -0.097, -0.102)), ((-0.046, -0.1065), (-0.018, -0.1085), (0.018, -0.1075), (0.05, -0.0975)), "skin_mid")
        # Freckles over the nose and cheeks, and dark specks of powder.
        for x, z in ((-0.128, -0.022), (-0.106, -0.04), (-0.084, -0.022), (-0.062, -0.042), (0.062, -0.024), (0.084, -0.042)):
            sc._crew_dot(ctx, x, z, 0.0055, "skin_mid")
        for x, z, r in ((0.112, -0.026, 0.0065), (0.132, -0.036, 0.0085), (0.122, -0.054, 0.0055), (0.145, -0.018, 0.005)):
            sc._crew_dot(ctx, x, z, r, "leather_dark")
        if old:
            import lyra_cast
            lyra_cast._face_lines(ctx, (((0.046, -0.058), (0.064, -0.086), (0.07, -0.118)), ((0.05, -0.008), (0.08, -0.016), (0.11, -0.004))), 0.0032, "skin_mid")
            mb.path([sc._on_skull(ctx, x, 0.118, 0.001) for x in (-0.05, 0.0, 0.05)], [0.001 * s, 0.0028 * s, 0.001 * s], 3, "skin_mid")
            for sign in (1, -1):  # Tired lids.
                mb.loft([[_at(ctx, sign * x, y, top), _at(ctx, sign * x, y - 0.006, low), _at(ctx, sign * x, y + 0.03, low), _at(ctx, sign * x, y + 0.03, top)] for x, y, top, low in ((0.036, -0.186, 0.066, 0.05), (0.077, -0.19, 0.072, 0.047), (0.114, -0.174, 0.064, 0.038), (0.132, -0.144, 0.056, 0.032))], skin)
        else:
            lines = (((0.128, 0.03), (0.146, 0.034)), ((0.128, 0.02), (0.145, 0.014)))
            for (x0, z0), (x1, z1) in lines:
                for sign in (1, -1):
                    mb.tube(sc._on_skull(ctx, sign * x0, z0, 0.001), sc._on_skull(ctx, sign * x1, z1, 0.001), 0.0022 * s, 0.001 * s, sides=3, color="skin_mid")


# ---- Shared cloth -----------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _button(ctx, bone, at, out, color="brass"):
    hq, s = ctx.hq, ctx.s
    with ctx.mb.bound_to(bone):
        cs._rook_stud(ctx.mb, at, out, [(0.019 * s, 0.0), (0.019 * s, 0.009 * s), (0.01 * s, 0.015 * s)] if hq else [(0.028 * s, 0.0), (0.018 * s, 0.02 * s)], 6 if hq else 4, color)


def _on_sleeve(ctx, side):
    """at(turn, t, r) on her upper arm: turn degrees round from the outside towards the front, t metres down the bone."""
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


def _throat(ctx, gap):
    """The points of her shirt collar, showing in the opening."""
    mb, s = ctx.mb, ctx.s
    with mb.bound_to("chest"):
        for sign in (1, -1):
            pts = [Vector((sign * x, y, z)) * s for x, y, z in ((0.03, -0.142, 1.352), (0.074, -0.128, 1.43), (0.1, -0.1, 1.425), (0.07, -0.15, 1.34))]
            mb.plate(pts, 0.01 * s, SHIRT)


# ---- The sergeant ------------------------------------------------------------------------------------

def gun_captain(ctx):
    """A worn navy sergeant's jacket, properly buttoned: an open standing collar, brass buttons, three gold stripes on
    each sleeve and a patch on her right shoulder. White breeches, tall boots, gunner's gloves and a cartridge pouch."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)
    up = 0.0 if hq else 0.008
    rows = [(0.184, 0.15, 1.045), (0.216, 0.186, 1.14), (0.234, 0.19, 1.21), (0.25, 0.162, 1.288), (0.222, 0.13, 1.338), (0.112, 0.104, 1.388)]
    on = sc._armada_shell(ctx, "chest", rows if hq else [rows[i] for i in (0, 2, 3, 5)], lambda i, az: SHIRT if i == (4 if hq else 2) and az < (23 if hq else 40) else NAVY)
    low = sc._armada_shell(ctx, "spine", [(0.176, 0.146, 0.9), (0.183, 0.151, 1.11)], NAVY)
    face = lambda az, z, lift=0.0: (on if z >= 1.09 else low)(az, z, lift)
    sc._armada_collar(ctx, (0.13, 1.358), (0.178, 1.45), 30, NAVY, TRIM, NAVY, 0.03, None if hq else 6)
    if hq:
        _throat(ctx, 30)
    # The closed front: a raised edge just to her right, with the buttons beside it.
    first = len(mb.verts)
    with mb.bound_to("chest"):
        sc._syndicate_piping(ctx, [face(az, z, 0.004)[0] for az, z in (((-20, 1.352), (-8, 1.3), (-6, 1.2), (-6, 1.1), (-6, 1.0), (-6, 0.93)) if hq else ((-14, 1.32), (-6, 1.2), (-6, 0.93)))], 0.007, "storm_dark" if hq else TRIM)
    cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")
    for z in (1.29, 1.215, 1.14, 1.06, 0.985) if hq else (1.26, 1.14, 1.02):
        _button(ctx, "chest" if z > 1.09 else "spine", *face(7, z, 0.002 + up))
    # ---- Sleeves, with her stripes.
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.04, -0.06), (0.076, -0.032), (0.086, 0.02), (0.08, 0.12), (0.066, 0.255)], NAVY)
        at = _on_sleeve(ctx, side)
        with mb.bound_to(f"upper_arm.{side}"):
            if hq:
                for t in (0.085, 0.119, 0.153):
                    mb.path([at(a, t + 0.034 * (1 - abs(a - 14) / 62), 0.083) for a in (-48, -20, 14, 48, 76)], [0.0085 * s] * 5, 4, "gold")
            else:  # Two square bands, since LQ arms have four sides.
                a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
                way = (b - a).normalized() * s
                for t in (0.1, 0.15):
                    mb.tube(a + way * t, a + way * (t + 0.024), 0.079 * s, 0.079 * s, sides=4, color="gold")
            if hq and side == "R":  # A square of lighter cloth sewn over a burn.
                mb.loft([[at(a, t, lift) for a, t in ((2, 0.0), (52, 0.006), (50, 0.058), (4, 0.052))] for lift in (0.07, 0.092)], TRIM)
    sc._armada_cuffs(ctx, "lower_arm", [(0.07, 0.115), (0.078, 0.12), (0.075, 0.2)] if hq else [(0.082, 0.11), (0.08, 0.2)], NAVY, ((0.081, 0.112, 0.014),) if hq else ((0.09, 0.11, 0.03),), TRIM)

    # ---- Short skirts, belt, pouch and boots.
    n = 15 if hq else 8
    skirt = ((0.19, 0.16, 0.16, 0.93, False), (0.222, 0.192, 0.2, 0.83, True), (0.236, 0.206, 0.214, 0.735, True), (0.237, 0.207, 0.215, 0.715, True))
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[3]), 7, n, lambda i, j: TRIM if hq and i == 2 or j in (n - 1, 2 * n - 1) else NAVY, "storm_dark", 0.016 if hq else 0.026, 60)
    sc._crew_belt(ctx, 0.214, 0.184, 0.186, 0.885, 0.942, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.19, 0.912)) * s, (0.08 * s, 0.024 * s, 0.07 * s), "brass")
        if hq:
            mb.box(Vector((0, -0.199, 0.912)) * s, (0.048 * s, 0.018 * s, 0.04 * s), "leather_dark")
        with mb.xf(sc._scrap_facing(ctx, Vector((-0.158, 0.108, 0.862)) * s, (-0.8, 0.6, 0.0))):
            mb.box((0, 0, 0.018), (0.1, 0.1, 0.05), "leather")
            if hq:
                mb.box((0, 0.024, 0.042), (0.108, 0.06, 0.014), "leather_dark")
                mb.box((0, -0.008, 0.05), (0.02, 0.022, 0.012), "brass")
    # The spyglass she'll give to Rook, dent and all, pushed through her belt. The same tube as in rook_drill.py.
    with mb.bound_to("spine"):
        at, out = low(44, 0.985, 0.046 if hq else 0.054)
        with mb.xf(sc._scrap_facing(ctx, at, out)), mb.xf(Matrix.Rotation(math.radians(-24), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X")):
            k = 8 if hq else 5
            tube = [(0.03, -0.13), (0.036, -0.126), (0.036, -0.108), (0.028, -0.104), (0.03, -0.02), (0.037, -0.016), (0.037, 0.0), (0.035, 0.004), (0.038, 0.1), (0.047, 0.106), (0.047, 0.13), (0.038, 0.132)] if hq else [(0.036, -0.13), (0.034, 0.0), (0.05, 0.13)]
            paint = lambda i, j: "gold_dark" if i in (1, 5, 9) else "leather_dark" if i == 3 else "rust_dark" if (i, j) in ((7, 5), (7, 6)) else "brass"
            mb.lathe(tube, k, paint if hq else "brass", smooth=False)
            mb.lathe([(0.03, 0.128), (0.026, 0.138)] if hq else [(0.036, 0.128), (0.03, 0.14)], k, "glass", smooth=False)
    sc._armada_cuffs(ctx, "shin", [(0.082, -0.012), (0.098, -0.006), (0.088, 0.075)] if hq else [(0.104, -0.01), (0.094, 0.07)], "leather", ())
    _face(ctx, False)
    _hair(ctx, False)


# ---- Seventeen years on --------------------------------------------------------------------------------

def old_sergeant(ctx):
    """The same jacket, faded, under a long dark coat with its collar turned up. The coat hides where her stripes were."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)
    up = 0.0 if hq else 0.008
    rows = [(0.2, 0.162, 1.045), (0.228, 0.19, 1.14), (0.246, 0.194, 1.21), (0.262, 0.166, 1.288), (0.232, 0.134, 1.338), (0.112, 0.104, 1.388)]
    wide = {0: 23, 1: 23, 2: 23, 3: 46, 4: 46} if hq else {0: 40, 1: 40, 2: 40}
    top = 4 if hq else 2
    on = sc._armada_shell(ctx, "chest", rows if hq else [rows[i] for i in (0, 2, 3, 5)], lambda i, az: SHIRT if i == top and az < (23 if hq else 40) else FADED if az < wide[i] else COAT)
    low = sc._armada_shell(ctx, "spine", [(0.192, 0.158, 0.9), (0.199, 0.163, 1.11)], lambda _i, az: FADED if az < (23 if hq else 40) else COAT)
    face = lambda az, z, lift=0.0: (on if z >= 1.09 else low)(az, z, lift)
    if hq:
        sc._armada_collar(ctx, (0.128, 1.36), (0.16, 1.436), 28, FADED, "storm", FADED, 0.03, 9)
        _throat(ctx, 28)
    for z in (1.27, 1.185, 1.1, 1.015, 0.955) if hq else (1.24, 1.12, 1.0):
        _button(ctx, "chest" if z > 1.09 else "spine", *face(5, z, 0.002 + up))
    # ---- The coat's turned-up collar, wide lapels and front edges.
    sc._armada_collar(ctx, (0.168, 1.338), (0.236, 1.462), 50, COAT, WORN, "storm_dark", 0.05, 11 if hq else 6)
    for sign in (1, -1):
        lapel = [(1.352, 40, 66), (1.3, 30, 74), (1.262, 26, 62), (1.18, 22, 46), (1.06, 20, 30)] if hq else [(1.34, 36, 72), (1.24, 28, 64), (1.06, 24, 40)]
        cs._laid(ctx, "chest", on, [(z, sign * a, sign * b) for z, a, b in lapel], 3 if hq else 5, "storm_dark", 0.016 if hq else 0.034)
        if hq:
            with mb.bound_to("chest"):
                sc._syndicate_piping(ctx, [on(sign * b, z, 0.016)[0] for z, _a, b in lapel], 0.0055, WORN)
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.046, -0.065), (0.086, -0.034), (0.096, 0.02), (0.09, 0.12), (0.082, 0.262)], COAT)
    sc._armada_cuffs(ctx, "lower_arm", [(0.078, -0.03), (0.076, 0.1), (0.088, 0.104), (0.084, 0.222), (0.06, 0.226)] if hq else [(0.092, 0.1), (0.094, 0.21)], COAT, ((0.096, 0.198, 0.012),) if hq else (), WORN)

    # ---- Its long skirts, and what shows between them.
    n = 15 if hq else 8
    skirt = ((0.204, 0.17, 0.172, 0.93, False), (0.234, 0.2, 0.212, 0.78, True), (0.26, 0.226, 0.246, 0.56, True), (0.276, 0.24, 0.264, 0.385, True), (0.277, 0.241, 0.265, 0.36, True))
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[2], skirt[4]), 24, n, lambda i, j: WORN if hq and i == 3 or j in (n - 1, 2 * n - 1) else COAT, "storm_dark", 0.016 if hq else 0.026, 60)
    sc._crew_belt(ctx, 0.196, 0.166, 0.166, 0.885, 0.935, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.172, 0.91)) * s, (0.074 * s, 0.024 * s, 0.066 * s), "brass")
        if hq:
            mb.box(Vector((0, -0.181, 0.91)) * s, (0.044 * s, 0.018 * s, 0.038 * s), "leather_dark")
    sc._armada_cuffs(ctx, "shin", [(0.082, -0.012), (0.098, -0.006), (0.088, 0.075)] if hq else [(0.104, -0.01), (0.094, 0.07)], "leather", ())
    _face(ctx, True)
    _hair(ctx, True)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"gun_captain": gun_captain, "old_sergeant": old_sergeant}
_HER = dict(mouth=False, lq_iris=False, skin="skin_light", iris="grass_dark", nose=0.8, legs="enamel", boots="leather_dark", belt="leather_dark", width=0.9, girth=0.87, arm_bulk=0.98, leg_bulk=0.94)
CAST = {
    "DunmoreYoung": Hero(**_HER, hair="wood_red", brow_color="hair_brown", brow_weight=0.72, brow_arch=0.008, eye_scale=1.0, lash_arch=0.008, top=NAVY, sleeve=NAVY, glove="leather", features=[("gun_captain",)]),
    "DunmoreOld": Hero(**{**_HER, "legs": "cloth_brown"}, hair="hair_gray", brow_color="hair_brown", brow_weight=0.66, brow=-1, eye_scale=0.98, top=COAT, sleeve=COAT, features=[("old_sergeant",)]),
}
FACTIONS = {"SK_DunmoreYoung": "Gilded", "SK_DunmoreOld": "Gilded"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
