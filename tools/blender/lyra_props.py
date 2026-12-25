"""Hand props for Lyra's campaign, "Never Once"."""

import math

from mathutils import Matrix, Vector


def _q(hq, high, low):
    return high if hq else low


def wind_vane_staff(mb, hq):
    """Lyra's own weapon: a plain pale chartmaker's staff, burnt with measuring marks, under a brass wind-vane
    whose arrow has a feather for a tail, turning above a ring of four little cups."""
    h, brass = 1.62, "brass"
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0.03), (0, 0, h), 0.023, 0.019, sides=sides, color="wood_deck")
    mb.tube((0, 0, 0), (0, 0, 0.07), 0.025, 0.029, sides=sides, color=brass)
    # Ochre cord at the grip, wound in turns.
    if hq:
        mb.lathe([(0.027 + 0.005 * (k % 2), 1.02 + 0.2 * k / 8) for k in range(9)], sides, "amber", smooth=False)
        for z in (0.3, 0.44, 0.58, 0.72, 0.86):
            mb.tube((0, 0, z), (0, 0, z + 0.014), 0.0245, sides=sides, color="wood_dark")
    else:
        mb.tube((0, 0, 1.02), (0, 0, 1.22), 0.033, sides=sides, color="amber")
        for z in (0.44, 0.72):
            mb.tube((0, 0, z), (0, 0, z + 0.02), 0.027, sides=sides, color="wood_dark")
    mb.tube((0, 0, h - 0.05), (0, 0, h + 0.01), 0.026, 0.03, sides=sides, color=brass)
    top = h + 0.2
    mb.tube((0, 0, h), (0, 0, top + 0.03), 0.009, 0.006, sides=_q(hq, 5, 3), color=brass)
    # The ring, with a cup at each quarter, all facing the way it spins.
    r, z = 0.1, h + 0.08
    if hq:
        ring = [(r * math.cos(2 * math.pi * k / 10), r * math.sin(2 * math.pi * k / 10), z) for k in range(11)]
        mb.path(ring, [0.007] * 11, 3, brass)
    for a in (0, math.pi / 2):
        end = Vector((r * math.cos(a), r * math.sin(a), 0))
        mb.tube(Vector((0, 0, z)) - end, Vector((0, 0, z)) + end, 0.006, sides=3, color=brass)
    for k in range(4):
        a = math.pi * k / 2
        spot = Matrix.Translation((1.18 * r * math.cos(a), 1.18 * r * math.sin(a), z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(-math.pi / 2, 4, "X")
        with mb.xf(spot):
            if hq:
                mb.lathe([(0.007, -0.03), (0.03, -0.014), (0.037, 0.014), (0.028, 0.012), (0.007, -0.014)], 6, lambda i, _j: "gold_dark" if i > 2 else brass, smooth=False)
            else:
                mb.lathe([(0.01, -0.03), (0.039, 0.012)], 4, brass, smooth=False)
    # The arrow: a bold head, and a feather in place of the tail.
    mb.tube((-0.12, 0, top), (0.17, 0, top), 0.0075, sides=_q(hq, 4, 3), color=brass)
    mb.plate([(0.24, 0, top), (0.145, 0, top + 0.048), (0.145, 0, top - 0.048)], 0.012, "gold")
    for k in range(_q(hq, 5, 3)):
        x, long = (-0.075 - 0.032 * k, (0.036, 0.05, 0.056, 0.052, 0.04)[k]) if hq else (-0.08 - 0.052 * k, (0.046, 0.058, 0.046)[k])
        deep = _q(hq, 0.027, 0.045)
        for up in (1, -1):
            mb.plate([(x, 0, top), (x - deep, 0, top), (x - deep - long * 0.85, 0, top + up * long), (x - long * 0.75, 0, top + up * long * 1.05)], 0.008, "gold" if k % 2 else brass)
    if hq:
        mb.tube((-0.06, 0, top), (-0.27, 0, top), 0.008, 0.003, sides=4, color="gold_dark")
        mb.sphere((0, 0, top + 0.036), 0.014, 6, 3, "gold", smooth=False)
    mb.socket("grip", (0, 0, 1.12))
    mb.socket("trail_tip", (0, 0, top))


def speaking_horn(mb, hq):
    """A ship's brass speaking-horn at rest on its wall bracket: a wide flare, a leather-wrapped handle and a short
    ribbed hose from the narrow end. The wall is behind it (+Y); it speaks towards -X."""
    sides = _q(hq, 12, 7)
    # Local Z runs from the narrow end to the mouth, tipped up a little.
    horn = Matrix.Translation((0.15, 0, 0.2)) @ Matrix.Rotation(math.radians(-82), 4, "Y")
    outer = [(0.017, 0.0), (0.021, 0.09), (0.028, 0.19), (0.044, 0.27), (0.075, 0.335), (0.118, 0.378), (0.124, 0.386)]
    inner = [(0.114, 0.386), (0.066, 0.33), (0.034, 0.26)]
    if not hq:
        outer, inner = [outer[i] for i in (0, 2, 4, 6)], [inner[0], inner[2]]
    lip = len(outer) - 1
    with mb.xf(horn):
        mb.lathe(outer + inner, sides, lambda i, _j: "brass" if i < lip - 1 else "gold" if i <= lip else "gold_dark", smooth=False)
        # The dark of the throat.
        mb.lathe([(inner[-1][0] * 0.96, inner[-1][1] - 0.004), (inner[-1][0] * 0.96, inner[-1][1] + 0.003)], _q(hq, 8, sides), "eye_dark", smooth=False)
        if hq:
            for z, r in ((0.045, 0.026), (0.225, 0.041)):
                mb.lathe([(r * 0.8, z - 0.008), (r, z - 0.003), (r, z + 0.003), (r * 0.8, z + 0.008)], 8, "gold", smooth=False)
    # The handle, wrapped in leather, with a brass butt.
    neck = horn @ Vector((0, 0, 0.13))
    foot = neck + Vector((0.022, 0, -0.135))
    if hq:
        mb.path([neck.lerp(foot, 0.12 + 0.76 * k / 7) for k in range(8)], [0.0165 + 0.0035 * (k % 2) for k in range(8)], 6, "leather")
    else:
        mb.tube(neck, foot, 0.019, sides=4, color="leather")
    mb.tube(neck.lerp(foot, 0.86), foot, 0.022, 0.018, sides=_q(hq, 6, 4), color="brass")
    # The hose: ribbed, looping from the narrow end down and back to the wall.
    run = [Vector(p) for p in ((0.145, 0, 0.199), (0.185, 0.0, 0.196), (0.212, 0.012, 0.165), (0.21, 0.03, 0.125), (0.182, 0.045, 0.1), (0.14, 0.066, 0.098))]
    steps = _q(hq, 13, 6)
    hose = []
    for k in range(steps):
        u = (len(run) - 1) * k / (steps - 1)
        i = min(int(u), len(run) - 2)
        hose.append(run[i].lerp(run[i + 1], u - i))
    # Rings square to the run and never twisted, so each rib is a clean collar.
    n, rings = _q(hq, 6, 4), []
    for k, p in enumerate(hose):
        way = (hose[min(k + 1, steps - 1)] - hose[max(k - 1, 0)]).normalized()
        side = way.cross(Vector((0, 1, 0))).normalized()
        up = way.cross(side).normalized()
        r = (0.021 if k % 2 else 0.014) if hq else 0.018
        rings.append([p + (side * math.cos(2 * math.pi * (j + 0.5) / n) + up * math.sin(2 * math.pi * (j + 0.5) / n)) * r for j in range(n)])
    mb.loft(rings, lambda i, _j: "iron_light" if hq and i % 2 else "cloth_black")
    # The bracket: a small board, an arm with two pegs to cradle the horn, and a hook under the narrow end.
    x0, x1, z0, z1, c = -0.1, 0.17, 0.05, 0.2, 0.025
    mb.plate([(x, 0.078, z) for x, z in ((x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c))], 0.022, "wood_light")
    rest = horn @ Vector((0, 0, 0.17))
    mb.box((rest.x, 0.02, rest.z - 0.042), (0.034, 0.115, 0.026), "wood_dark")
    mb.box((rest.x, -0.038, rest.z - 0.026), (0.034, 0.016, 0.054), "wood_dark")
    hook = [Vector(p) for p in ((0.115, 0.07, 0.165), (0.115, 0.03, 0.163), (0.115, -0.005, 0.166), (0.115, -0.032, 0.185), (0.115, -0.034, 0.218))]
    if not hq:
        hook = [hook[0], hook[2], hook[4]]
    mb.path(hook, [0.0075] * (len(hook) - 1) + [0.005], _q(hq, 4, 3), "iron_light")
    if hq:
        for x in (-0.07, 0.095):
            with mb.xf(Matrix.Translation((x, 0.066, 0.078)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.lathe([(0.01, -0.004), (0.007, 0.005)], 6, "brass", smooth=False)
    mb.socket("grip", tuple(neck.lerp(foot, 0.5)))
    mb.socket("mouth", tuple(horn @ Vector((0, 0, 0.386))))


def knotted_cord(mb, hq):
    """The wind-knot bracelet, at real size: old twisted cord with four fat knots along the top, tied off below
    in two frayed ends. It stands upright, facing the camera."""
    wide, tall, mid = 0.042, 0.034, 0.06

    def at(deg):
        a = math.radians(deg)
        return Vector((wide * math.cos(a), 0, mid + tall * math.sin(a)))
    # A three-lobed section that turns as it goes, so the light catches the twist.
    steps, sides = _q(hq, 24, 11), _q(hq, 6, 4)
    rings = []
    for k in range(steps + 1):
        a = math.radians(270 + 360 * k / steps)
        out = Vector((math.cos(a) / wide, 0, math.sin(a) / tall)).normalized()
        c = Vector((wide * math.cos(a), 0, mid + tall * math.sin(a)))
        ring = []
        for j in range(sides):
            b = 2 * math.pi * j / sides + (k * math.radians(45) if hq else math.pi / 4)
            r = (0.0052 if j % 2 else 0.0036) if hq else 0.005
            ring.append(c + out * r * math.cos(b) + Vector((0, 1, 0)) * r * math.sin(b))
        rings.append(ring)
    mb.loft(rings, (lambda _i, j: "canvas_dark" if j % 4 < 2 else "cloth_brown") if hq else "canvas_dark")
    # Four knots, each a round lump.
    for deg in (151, 110, 70, 29):
        a = math.radians(deg)
        along = Vector((-wide * math.sin(a), 0, tall * math.cos(a))).normalized()
        flat = Vector((0, 1, 0))
        frame = Matrix((flat.cross(along), flat, along)).transposed().to_4x4()
        with mb.xf(Matrix.Translation(at(deg)) @ frame):
            if hq:
                # Two fat turns of cord crossing over each other, seen as an X from the front and the back.
                for tilt, color, r in ((-27, "rope", 0.0108), (27, "parchment", 0.0112)):
                    with mb.xf(Matrix.Rotation(math.radians(tilt), 4, "Y")):
                        mb.lathe([(0.0055, -0.0052), (r, -0.0024), (r, 0.0024), (0.0055, 0.0052)], 6, color, smooth=False)
            else:
                mb.sphere((0, 0, 0), (0.0108, 0.0108, 0.0085), 5, 3, "rope", smooth=False)
    # Tied off at the bottom; the ends hang and fray.
    low = at(270)
    if hq:
        mb.sphere(low, (0.008, 0.007, 0.0065), 5, 3, "canvas_dark", smooth=False)
    for sign in (1, -1):
        end = low + Vector((sign * 0.013, -0.002, -0.012))
        mb.tube(low, end, 0.0044, 0.004, sides=_q(hq, 5, 3), color="canvas_dark")
        for k in range(_q(hq, 4, 2)):
            spread = (k - _q(hq, 1.5, 0.5)) * _q(hq, 0.0042, 0.007)
            tip = end + Vector((sign * 0.007 + spread, 0.002 * (-1) ** k, -0.011 + abs(spread) * 0.4))
            mb.tube(end - (end - low) * 0.15, tip, 0.0022, 0.0007, sides=3, color="parchment")


def _storm_bulb(mb, rx, rz, mid, sides, rows):
    """A solid glass bulb round local Z at height mid: pale grey liquid turning in bands, with one dark twist running
    through it, wide at the top and thin at the bottom. The twist faces the front (-Y)."""
    greys = ("hair_gray", "cloud_shade", "hair_gray", "cloud_shade", "hair_gray", "enamel", "hair_gray", "cloud_shade", "enamel", "hair_gray", "cloud_shade")
    turn, rings = math.radians(165) / rows, []
    for i in range(rows):
        a = math.pi * (i + 0.4) / (rows - 0.2)
        r = rx * math.sin(a)
        spin = -math.pi / 2 - math.pi / sides + turn * (i - (rows - 1) / 2)
        rings.append([(r * math.cos(spin + 2 * math.pi * j / sides), r * math.sin(spin + 2 * math.pi * j / sides), mid - rz * math.cos(a)) for j in range(sides)])

    def liquid(i, j):
        if j == 0 or (j == sides - 1 and i >= rows * 0.6):
            return "abyss"
        return greys[(j - 1) * 11 // (sides - 1) if sides > 8 else j]
    mb.loft(rings, liquid)


def storm_glass(mb, hq):
    """Mistral's storm-glass: a bulb of swirling grey weather with one dark twist in it, held in a brass cage with a
    ring on top. The front is left clear of ribs, for close-ups when it turns."""
    mid = 0.096
    _storm_bulb(mb, 0.062, 0.07, mid, _q(hq, 12, 8), _q(hq, 9, 5))
    n = _q(hq, 10, 6)
    if hq:
        mb.lathe([(0.044, 0.0), (0.05, 0.005), (0.047, 0.014), (0.034, 0.02), (0.037, 0.034)], n, lambda i, _j: "gold_dark" if i == 2 else "brass", smooth=False)
        mb.lathe([(0.038, 0.157), (0.041, 0.163), (0.03, 0.173), (0.014, 0.178), (0.011, 0.186)], n, lambda i, _j: "gold_dark" if i == 1 else "brass", smooth=False)
    else:
        mb.lathe([(0.05, 0.0), (0.038, 0.034)], n, "brass", smooth=False)
        mb.lathe([(0.042, 0.156), (0.014, 0.184)], n, "brass", smooth=False)
    # Four ribs, set on the diagonals.
    ribs = [(0.036, 0.024), (0.06, 0.058), (0.068, mid), (0.059, 0.134), (0.031, 0.164)] if hq else [(0.038, 0.026), (0.069, 0.072), (0.067, 0.12), (0.027, 0.162)]
    for k in range(4):
        a = math.pi / 4 + math.pi * k / 2
        mb.path([(r * math.cos(a), r * math.sin(a), z) for r, z in ribs], [0.0048] * len(ribs), _q(hq, 4, 3), "brass")
    # The ring to hold it by.
    steps = _q(hq, 10, 6)
    ring = [(0.02 * math.sin(2 * math.pi * k / steps), 0, 0.2 - 0.02 * math.cos(2 * math.pi * k / steps)) for k in range(steps + 1)]
    mb.path(ring, [0.0045] * (steps + 1), _q(hq, 4, 3), "gold")
    if hq:
        # A hoop under the swirl, and the light caught on the glass.
        mb.lathe([(0.05, 0.05), (0.058, 0.051), (0.0595, 0.057), (0.052, 0.058)], 12, "brass", smooth=False)
        with mb.xf(Matrix.Translation((-0.029, -0.0475, 0.127)) @ Vector((-0.029, -0.05, 0.027)).to_track_quat("Z", "Y").to_matrix().to_4x4()):
            mb.plate([(-0.007, -0.012, 0), (0.0, -0.012, 0), (0.008, 0.01, 0), (0.0, 0.012, 0)], 0.003, "cloud")
    mb.socket("grip", (0, 0, 0.2))


def lamp_pole(mb, hq):
    """Nan Wick's lamp-lighting pole: dark wood, taller than she is, with an iron crook at the top and a small lit
    lantern hanging from it (towards -X)."""
    sides = _q(hq, 7, 4)
    mb.tube((0, 0, 0.03), (0, 0, 1.76), 0.024, 0.019, sides=sides, color="wood_dark")
    mb.tube((0, 0, 0), (0, 0, 0.09), 0.02, 0.029, sides=sides, color="iron")
    if hq:
        mb.lathe([(0.027 + 0.005 * (k % 2), 1.02 + 0.2 * k / 8) for k in range(9)], sides, "leather", smooth=False)
        for z in (0.5, 1.45):
            mb.tube((0, 0, z), (0, 0, z + 0.02), 0.027, sides=sides, color="brass")
    else:
        mb.tube((0, 0, 1.02), (0, 0, 1.22), 0.033, sides=sides, color="leather")
    mb.tube((0, 0, 1.68), (0, 0, 1.78), 0.029, 0.025, sides=sides, color="iron")
    # The crook: up out of the collar, over, and down to a turned-up tip.
    x = -0.155
    crook = [(0, 0, 1.76), (0, 0, 1.83), (-0.03, 0, 1.876), (-0.085, 0, 1.893), (-0.135, 0, 1.872), (x, 0, 1.83), (x - 0.022, 0, 1.808), (x - 0.05, 0, 1.824)]
    if not hq:
        crook = [crook[i] for i in (0, 1, 3, 5, 7)]
    mb.path(crook, [0.013] * (len(crook) - 1) + [0.006], _q(hq, 5, 3), "iron")
    if hq:  # A spur for lifting lamp lids.
        mb.tube((0, 0, 1.79), (0.055, 0, 1.835), 0.009, 0.003, sides=4, color="iron")
        steps = 8
        mb.path([(x - 0.01, 0.022 * math.sin(2 * math.pi * k / steps), 1.79 - 0.024 * math.cos(2 * math.pi * k / steps)) for k in range(steps + 1)], [0.005] * (steps + 1), 3, "brass")
    else:
        mb.tube((x - 0.01, 0, 1.82), (x - 0.01, 0, 1.75), 0.007, sides=3, color="brass")
    # The lantern.
    n = _q(hq, 8, 5)
    with mb.xf(Matrix.Translation((x - 0.01, 0, 1.55))):
        if hq:
            mb.lathe([(0.03, 0.214), (0.012, 0.222), (0.01, 0.232)], n, "brass", smooth=False)
            mb.lathe([(0.07, 0.148), (0.074, 0.156), (0.04, 0.196), (0.03, 0.216)], n, lambda i, _j: "brass" if i == 0 else "iron", smooth=False)
            mb.lathe([(0.046, 0.026), (0.058, 0.055), (0.058, 0.115), (0.048, 0.15)], n, "lamp", smooth=False)
            mb.lathe([(0.044, 0.0), (0.066, 0.006), (0.066, 0.022), (0.05, 0.03)], n, "brass", smooth=False)
            for k in range(4):
                a = math.pi / 4 + math.pi * k / 2
                c, d = math.cos(a), math.sin(a)
                mb.path([(0.06 * c, 0.06 * d, 0.018), (0.067 * c, 0.067 * d, 0.085), (0.063 * c, 0.063 * d, 0.152)], [0.0055] * 3, 3, "iron")
        else:
            mb.lathe([(0.076, 0.15), (0.02, 0.215)], n, "iron", smooth=False)
            mb.lathe([(0.05, 0.02), (0.062, 0.085), (0.05, 0.152)], n, "lamp", smooth=False)
            mb.lathe([(0.066, 0.0), (0.066, 0.024)], n, "brass", smooth=False)
    mb.socket("grip", (0, 0, 1.12))
    mb.socket("trail_tip", (0, 0, 1.88))


def fallen_mast(mb, hq):
    """The snapped upper mast of the Freedom Runner lying across the deck along local X (-X broken butt, +X tip),
    with jagged splinters, a lashed boom stub, bunched ochre sail cloth, and loose rigging."""
    sides = _q(hq, 8, 5)
    z0 = 0.24
    # Main tapered spar: leaves x=-1.5..0.2 clean underneath so a pinned arm reads clearly.
    mb.tube((-2.35, 0.0, z0 + 0.02), (2.4, 0.0, z0 - 0.06), 0.23, 0.13, sides=sides, color="wood_mid")
    # Dark splintered face inside the snapped end.
    mb.tube((-2.38, 0.0, z0 + 0.02), (-2.30, 0.0, z0 + 0.02), 0.21, 0.19, sides=sides, color="wood_dark")
    # Jagged splinters at the broken butt (-X), echoing SM_Ship_FreedomRunnerWrecked's stump.
    splinters = (
        (0.25, 0.58, 0.11, "wood_deck"),
        (1.45, 0.42, 0.09, "cloth_black"),
        (2.65, 0.50, 0.10, "wood_deck"),
        (3.85, 0.36, 0.085, "wood_light"),
        (5.05, 0.46, 0.095, "cloth_black"),
    )
    for ang, reach, rad, color in splinters[:_q(hq, 5, 3)]:
        off = Vector((0.0, math.cos(ang) * 0.125, math.sin(ang) * 0.125))
        root = Vector((-2.32, 0.0, z0 + 0.02)) + off
        tip = root + Vector((-reach, math.cos(ang) * 0.04, math.sin(ang) * 0.03 - 0.03))
        mb.tube(root, tip, rad, 0.012, sides=_q(hq, 4, 3), color=color)

    # Iron mast bands along the spar and a brass cap at the tip.
    bands = _q(hq, ((-1.55, 0.228, "iron"), (-0.28, 0.205, "iron"), (2.02, 0.160, "iron")), ((-1.45, 0.225, "iron"), (2.02, 0.160, "iron")))
    for bx, br, bcol in bands:
        zc = z0 + 0.02 - 0.08 * (bx + 2.35) / 4.75
        mb.tube((bx - 0.06, 0.0, zc), (bx + 0.06, 0.0, zc), br, br * 0.99, sides=sides, color=bcol)
        if hq:
            for a in (0.6, 2.5, 4.4):
                mb.sphere((bx, math.cos(a) * br * 0.98, zc + math.sin(a) * br * 0.98), 0.02, 4, 3, "iron_light", smooth=False)
    mb.tube((2.24, 0.0, z0 - 0.056), (2.46, 0.0, z0 - 0.062), 0.15, 0.115, sides=sides, color="brass")
    mb.tube((2.46, 0.0, z0 - 0.062), (2.60, 0.0, z0 - 0.065), 0.095, 0.03, sides=_q(hq, 6, 4), color="gold_dark")

    # Broken cross-boom stub lashed awkwardly across the spar near x=+0.55.
    boom_a = Vector((0.30, -0.78, 0.08))
    boom_b = Vector((0.80, 0.72, 0.46))
    mb.tube(boom_a, boom_b, 0.085, 0.065, sides=_q(hq, 6, 4), color="wood_dark")
    mb.tube(boom_b - Vector((0.02, 0.06, 0.02)), boom_b + Vector((0.14, 0.28, 0.10)), 0.06, 0.012, sides=4, color="wood_light")
    # Rope lashing collar binding the boom to the mast.
    for lx in _q(hq, (0.43, 0.55, 0.67), (0.48, 0.62)):
        mb.tube((lx - 0.04, 0.0, z0 - 0.01), (lx + 0.04, 0.0, z0 - 0.01), 0.215, 0.215, sides=sides, color="rope")

    # Bunched, torn ochre sail cloth draped across x=+0.40..+1.90 (double-sided closed loft so nothing culls).
    def _sail_sheet(x0, x1, rows, cols, z_base, drop_front, drop_back, paint):
        rings = []
        for i in range(rows + 1):
            u = i / rows
            x = x0 + (x1 - x0) * u
            bunched = 0.04 * math.sin(u * math.pi * 3.0)
            front = []
            for j in range(cols + 1):
                v = j / cols
                ang = math.radians(-115 + 230 * v)
                r = 0.235 - 0.04 * u + bunched
                y = math.sin(ang) * r * (1.35 if v < 0.45 else 1.15)
                z = z_base + math.cos(ang) * r
                if v < 0.25:
                    y -= drop_front * (0.25 - v) * 4.0 * (0.65 + 0.35 * math.sin(u * 4.2))
                    z = max(0.035, z - drop_front * (0.25 - v) * 2.4)
                elif v > 0.78:
                    y += drop_back * (v - 0.78) * 3.2
                    z = max(0.04, z - drop_back * (v - 0.78) * 2.0)
                front.append(Vector((x, y, z)))
            inner = [p + Vector((0, 0, -0.032)) if abs(p.y) < 0.2 else p + Vector((0, -0.028 if p.y > 0 else 0.028, 0.02)) for p in reversed(front)]
            rings.append(front + inner)
        mb.loft(rings, lambda i, j: paint(i, j if j <= cols else 2 * cols + 1 - j))

    def sail_paint(i, j):
        if i == _q(hq, 4, 2):
            return "amber"
        if hq and (i + j) % 5 == 0:
            return "canvas_dark"
        return "hair_blond"

    _sail_sheet(0.40, 1.90, _q(hq, 5, 2), _q(hq, 4, 2), z0 - 0.01, 0.22, 0.14, sail_paint)

    # Trailing parted rigging lines snagged on the spar and dropping onto the deck.
    rope_a = [(0.62, -0.16, z0 + 0.10), (0.50, -0.44, 0.16), (0.26, -0.68, 0.04), (-0.08, -0.78, 0.035)]
    rope_b = [(1.78, 0.12, z0 + 0.09), (1.92, 0.38, 0.13), (2.15, 0.56, 0.038)]
    if hq:
        rope_a.append((-0.34, -0.66, 0.035))
        rope_b.append((2.32, 0.44, 0.035))
    mb.path(rope_a, [0.028] * len(rope_a), 3, "rope")
    mb.path(rope_b, [0.026] * len(rope_b), 3, "rope")


def _xz_tube(mb, points, radius, sides, color):
    """Lofts a clean untwisted tube through a polyline lying in the XZ plane."""
    rings = []
    n = len(points)
    for k, p in enumerate(points):
        p = Vector(p)
        t = (Vector(points[min(k + 1, n - 1)]) - Vector(points[max(k - 1, 0)])).normalized()
        side = Vector((0.0, 1.0, 0.0))
        norm = t.cross(side).normalized()
        rings.append([
            p + (side * math.cos(2 * math.pi * j / sides) + norm * math.sin(2 * math.pi * j / sides)) * radius
            for j in range(sides)
        ])
    mb.loft(rings, color, smooth=False)


def teacup(mb, hq):
    """Mistral's enamel teacup hanging by its ear handle from a brass J-hook on a pale-wood wall cleat.
    The cleat faces -Y (matching speaking_horn's orientation: wall is at +Y)."""
    sides = _q(hq, 12, 8)
    # Wall cleat plaque (+Y back, -Y front), wide enough to frame the hanging cup behind it.
    x0, x1, z0, z1, c = -0.072, 0.056, 0.035, 0.220, 0.016
    mb.plate(
        [(x, 0.068, z) for x, z in ((x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c))],
        0.018,
        "wood_light",
    )
    if hq:
        for rx, rz in ((-0.048, 0.196), (0.032, 0.196), (-0.048, 0.060), (0.032, 0.060)):
            with mb.xf(Matrix.Translation((rx, 0.056, rz)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                mb.lathe([(0.007, -0.003), (0.005, 0.004)], 6, "brass", smooth=False)
        # Small brass escutcheon collar where the hook leaves the wood.
        with mb.xf(Matrix.Translation((0.0, 0.056, 0.176)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.018, -0.003), (0.016, 0.005), (0.009, 0.007)], 8, "gold_dark", smooth=False)

    # Brass J-hook projecting along -Y in the YZ plane; saddle sits cleanly at (0.0, -0.012, 0.156).
    hook = [
        (0.0, 0.060, 0.176),
        (0.0, 0.025, 0.175),
        (0.0, 0.000, 0.165),
        (0.0, -0.012, 0.152),
        (0.0, -0.028, 0.156),
        (0.0, -0.034, 0.174),
    ]
    if not hq:
        hook = [hook[0], hook[2], hook[3], hook[5]]
    mb.path(hook, [0.0055] * (len(hook) - 1) + [0.0035], _q(hq, 5, 3), "brass")

    # Cup suspended from the hook saddle (0.0, -0.012, 0.158) by the inside top of its ear handle.
    # Handle loop sits in the XZ plane (y=0), interlocking squarely with the YZ brass hook.
    hook_pt = Vector((0.0, -0.012, 0.158))
    handle_arch = Vector((0.070, 0.0, 0.078))
    cup_xf = Matrix.Translation(hook_pt) @ Matrix.Rotation(math.radians(-46), 4, "Y") @ Matrix.Translation(-handle_arch)
    outer = (
        [(0.0, 0.0), (0.026, 0.0), (0.029, 0.008), (0.024, 0.012), (0.038, 0.028), (0.048, 0.054), (0.053, 0.072), (0.056, 0.088)]
        if hq
        else [(0.0, 0.0), (0.027, 0.0), (0.038, 0.028), (0.050, 0.062), (0.056, 0.088)]
    )
    inner = (
        [(0.049, 0.088), (0.045, 0.066), (0.035, 0.032), (0.0, 0.024)]
        if hq
        else [(0.049, 0.088), (0.036, 0.036), (0.0, 0.026)]
    )
    profile = outer + inner
    rim_i = len(outer) - 1

    def cup_paint(i, _j):
        if i == rim_i - 1:
            return "cloth_blue"
        if i == rim_i:
            return "gold"
        if i == rim_i + 1:
            return "cloth_white"
        if i > rim_i + 1:
            return "leather_dark"
        if hq and i == 2:
            return "cloth_blue"
        return "enamel"

    with mb.xf(cup_xf):
        mb.lathe(profile, sides, cup_paint, smooth=hq)
        # Clean untwisted ear handle in XZ plane whose inner top edge wraps directly around hook_pt.
        handle = (
            [(0.048, 0.0, 0.074), (0.066, 0.0, 0.086), (0.082, 0.0, 0.080), (0.086, 0.0, 0.060), (0.076, 0.0, 0.038), (0.056, 0.0, 0.026), (0.037, 0.0, 0.026)]
            if hq
            else [(0.048, 0.0, 0.074), (0.074, 0.0, 0.086), (0.085, 0.0, 0.060), (0.070, 0.0, 0.030), (0.037, 0.0, 0.026)]
        )
        _xz_tube(mb, handle, 0.0072, _q(hq, 6, 4), "enamel")


LYRA_PROPS = {
    "SM_Prop_WindVaneStaff": wind_vane_staff,
    "SM_Prop_SpeakingHorn": speaking_horn,
    "SM_Prop_KnottedCord": knotted_cord,
    "SM_Prop_StormGlass": storm_glass,
    "SM_Prop_LampPole": lamp_pole,
    "SM_Prop_FallenMast": fallen_mast,
    "SM_Prop_Teacup": teacup,
}

LYRA_PROP_FACTIONS = {name: "Nomad" for name in LYRA_PROPS}
LYRA_PROP_FACTIONS["SM_Prop_FallenMast"] = "Crimson"
