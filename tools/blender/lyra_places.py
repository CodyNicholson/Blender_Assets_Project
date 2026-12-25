"""Places for Lyra's campaign, "Never Once": the floating homes of Lantern Reach.

Every house in the village comes from reach_house, every light from reach_lantern on a crook_pole."""

import math
import random

from mathutils import Matrix, Vector

from story_env import _combat_slots
from story_ships import base_sockets, sail


def _q(hq, high, low):
    return high if hq else low


def _sweep(mb, points, radii, sides, color, normal, caps=(True, True)):
    """A tube through points that lie in one upright plane. normal is that plane's normal, so it never twists."""
    points, n = [Vector(p) for p in points], Vector(normal).normalized()
    rings = []
    for i, p in enumerate(points):
        axis = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        up = n.cross(axis).normalized()
        turn = [2 * math.pi * (j + 0.5) / sides for j in range(sides)]
        rings.append([p + (n * math.cos(a) + up * math.sin(a)) * radii[i] for a in turn])
    mb.loft(rings, color, caps=caps)


def _line(mb, a, b, r, hq, sag=0.0):
    """A rope between two fixed points, sagging in the middle at HQ."""
    a, b = Vector(a), Vector(b)
    flat = Vector((b.x - a.x, b.y - a.y, 0))
    points = [a, (a + b) / 2 - Vector((0, 0, sag)), b] if hq and sag else [a, b]
    _sweep(mb, points, [r] * len(points), 3, "rope", (-flat.y, flat.x, 0), caps=(False, False))


def _slab(mb, centre, size, color):
    """A box standing on something, without its hidden underside."""
    (x, y, z), (sx, sy, sz) = centre, (s / 2 for s in size)
    mb.loft([[(x - sx, y - sy, k), (x + sx, y - sy, k), (x + sx, y + sy, k), (x - sx, y + sy, k)] for k in (z - sz, z + sz)], color, caps=(False, True))


def _lump(mb, hq, x, y, top, r, h, turn=0.0):
    """A glowing lump of liftstone, its top buried in whatever it carries."""
    with mb.xf(Matrix.Translation((x, y, top)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((1, 1.35, 1, 1))):
        rows = [(0.4 * r, -h), (r, -0.5 * h), (0.8 * r, 0)] if hq else [(0.5 * r, -h), (r, 0)]
        mb.lathe(rows, _q(hq, 5, 4), "liftstone", smooth=False, caps=(True, False))


def reach_lantern(mb, hq, at, r, glass="lamp", metal="brass"):
    """A Lantern Reach lantern hanging from the point `at`. Returns the centre of its glass."""
    with mb.xf(Matrix.Translation(at)):
        if hq:
            mb.lathe([(1.25 * r, -0.8 * r), (0.55 * r, -0.35 * r), (0.08 * r, 0.03)], 6, metal, smooth=False, caps=(True, False))
            mb.lathe([(0.75 * r, -2.6 * r), (r, -1.75 * r), (0.8 * r, -0.75 * r)], 6, glass, smooth=False, caps=(False, False))
            mb.lathe([(0.95 * r, -2.85 * r), (0.85 * r, -2.55 * r)], 6, metal, smooth=False)
        else:
            mb.lathe([(1.25 * r, -0.8 * r), (0.08 * r, 0.03)], 4, metal, smooth=False, caps=(True, False))
            mb.lathe([(0.8 * r, -2.8 * r), (r, -0.75 * r)], 4, glass, smooth=False, caps=(True, False))
    return Vector(at) + Vector((0, 0, -1.7 * r))


def crook_pole(mb, hq, base, height, reach, r, color="wood_dark"):
    """A crooked shepherd's-hook pole. reach is the (x, y) offset of its tip. Returns (tip, a point halfway up)."""
    base, out = Vector(base), Vector((reach[0], reach[1], 0))
    u = out.normalized()
    at = lambda along, up: base + out * along + Vector((0, 0, height * up))
    bend = base - u * 0.1 + Vector((0, 0, 0.45 * height))
    if hq:
        points = [base, bend, at(0.05, 0.78), at(0.1, 0.92), at(0.42, 1.0), at(0.82, 0.985), at(1.0, 0.92)]
        radii = [r, 0.9 * r, 0.8 * r, 0.75 * r, 0.7 * r, 0.6 * r, 0.45 * r]
    else:
        points = [base, bend, at(0.06, 0.88), at(0.55, 1.0), at(1.0, 0.92)]
        radii = [r, 0.9 * r, 0.8 * r, 0.7 * r, 0.5 * r]
    _sweep(mb, points, radii, _q(hq, 4, 3), color, (-u.y, u.x, 0), caps=(False, hq))
    return points[-1], bend


def reach_house(mb, hq, w, d, h, rise, door="wood_red", wall="wood_mid", roof="canvas_dark", trim="wood_dark",
                patches=("faction_a", "cloth_blue"), door_x=0.0, door_size=(0.8, 1.5), front_windows=(),
                window=(0.6, 0.6), sill=0.8, side_windows=True, back_window=False, gable_light=False, stovepipe=(-0.45, 0.25), simple=False):
    """The village's house. Stands on the local origin with its gable, and its door, facing -Y.

    w, d, h, rise    width, depth, wall height and how far the ridge stands above the walls
    door             door swatch, or None for no door; door_x and door_size=(width, height) place it
    front_windows    x of each lit window beside the door; side_windows lights both side walls,
                     back_window the middle of the back wall
    window, sill     (width, height) of every window and the height of its lower edge
    patches          swatches of the mended places on the roof (HQ only)
    stovepipe        (x, y) as fractions of the half width and half depth, or None
    simple           a solid roof instead of a hollow one: 20 triangles fewer, for houses in the background
    Returns the ridge height and the top of the stovepipe, both local."""
    half, front, slope = w / 2, -d / 2, rise / (w / 2)
    over, thick = 0.17, 0.13
    eave = half + over
    under = lambda x: h + rise - 0.04 - slope * abs(x)
    top = lambda x: under(x) + thick
    if simple:
        mb.loft([[(-half, front, k), (half, front, k), (half, -front, k), (-half, -front, k)] for k in (0, h - 0.1)], wall, caps=(False, False))
        mb.plate([(-eave, 0, under(eave)), (eave, 0, under(eave)), (0, 0, top(0))], d + 2 * over, lambda _i, j: roof if j else wall)
    else:
        mb.plate([(half, 0, 0), (half, 0, h), (0, 0, h + rise), (-half, 0, h), (-half, 0, 0)], d, wall)
        mb.plate([(eave, 0, under(eave)), (eave, 0, top(eave)), (0, 0, top(0)), (-eave, 0, top(eave)), (-eave, 0, under(eave)), (0, 0, under(0))],
                 d + 2 * over, lambda _i, j: roof if j in (1, 2) else trim)
    if door:
        dw, dh = door_size
        if hq:
            mb.box((door_x, front, dh / 2 + 0.04), (dw + 0.2, 0.1, dh + 0.1), trim)
            mb.box((door_x + 0.34 * dw, front - 0.09, 0.48 * dh), (0.07, 0.07, 0.07), "brass")
        mb.box((door_x, front - 0.02, dh / 2 + 0.01), (dw, 0.14, dh), door)
    ww, wh = window
    z = sill + wh / 2
    # Each window is one bar of light straight through the house, so it shows on both opposite walls.
    if side_windows:
        if hq:
            mb.box((0, 0, z), (w + 0.07, ww + 0.16, wh + 0.16), trim)
            if not front_windows:
                mb.box((0, 0, z), (w + 0.17, 0.05, wh + 0.1), trim)
        mb.box((0, 0, z), (w + 0.12, ww, wh), "lamp")
    for x in front_windows:
        if hq:
            mb.box((x, 0, z), (ww + 0.16, d + 0.07, wh + 0.16), trim)
            mb.box((x, 0, z), (0.05, d + 0.17, wh + 0.1), trim)
            mb.box((x, 0, z), (ww, d + 0.12, wh), "lamp")
        else:
            with mb.xf(Matrix.Translation((x, 0, z)) @ Matrix.Diagonal((ww, 1, wh, 1))):
                _sweep(mb, [(0, 0, 0), (0, front - 0.06, 0)], [0.5 ** 0.5] * 2, 4, "lamp", (1, 0, 0), caps=(False, True))
    if back_window:
        with mb.xf(Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((ww, 1, wh, 1))):
            _sweep(mb, [(0, 0, 0), (0, d / 2 + 0.06, 0)], [0.5 ** 0.5] * 2, 4, "lamp", (1, 0, 0), caps=(False, True))
    if gable_light and hq:
        mb.tube((0, front - 0.05, h + 0.3 * rise), (0, front + 0.1, h + 0.3 * rise), 0.2, sides=6, color="lamp")
    if hq:
        spots = ((0.28, 0.72, -0.42, 0.1), (-0.85, -0.45, -0.38, 0.05), (0.62, 0.95, 0.12, 0.44))
        for color, (x0, x1, y0, y1) in zip(patches, spots):
            x0, x1, y0, y1 = x0 * half, x1 * half, y0 * d, y1 * d
            mb.plate([(x0, y0, top(x0)), (x1, y0, top(x1)), (x1, y1, top(x1)), (x0, y1, top(x0))], 0.05, color)
    pipe_top = Vector((0, 0, top(0)))
    if stovepipe:
        x, y = stovepipe[0] * half, stovepipe[1] * d / 2
        pipe_top = Vector((x, y, top(0) + 0.3))
        mb.tube((x, y, top(x) - 0.12), pipe_top, 0.09, sides=_q(hq, 5, 3), color="iron")
        if hq:
            mb.tube(pipe_top, pipe_top + Vector((0, 0, 0.13)), 0.17, 0.03, sides=5, color="iron")
    return top(0), pipe_top


def _washing(mb, hq, a, b, cloths, sag=0.0):
    """A line from a to b with cloths pegged on it: (start, end, drop, swatch, patch swatch or None)."""
    a, b = Vector(a), Vector(b)
    _line(mb, a, b, 0.022, hq, sag)
    level = lambda t: a.lerp(b, t) - Vector((0, 0, sag * (1 - abs(2 * t - 1)) if hq else 0))
    down = Vector((0, 0, 1))
    for t0, t1, drop, color, patch in cloths:
        p, q = level(t0), level(t1)
        mb.plate([p, q, q.lerp(p, -0.05) - down * drop, p.lerp(q, 0.04) - down * drop * 0.92], 0.045, color)
        if patch and hq:
            m = p.lerp(q, 0.3) - down * drop * 0.45
            n = p.lerp(q, 0.72) - down * drop * 0.5
            mb.plate([m, n, n - down * drop * 0.32, m - down * drop * 0.3], 0.075, patch)


def _bollard(mb, hq, x, y, z):
    sides = _q(hq, 5, 3)
    with mb.xf(Matrix.Translation((x, y, z))):
        mb.lathe([(0.15, 0), (0.21, 0.74)], sides, "wood_dark", smooth=False, caps=(False, True))
        wound = [(0.16, 0.18), (0.25, 0.27), (0.25, 0.4), (0.17, 0.48)] if hq else [(0.25, 0.18), (0.25, 0.48)]
        mb.lathe(wound[:1] + wound[2:] if hq else wound, sides, "rope", smooth=False, caps=(False, False))
    return Vector((x, y, z + 0.33))


def _chicken(mb, x, y, z, turn):
    with mb.xf(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z")):
        _sweep(mb, [(0, 0.27, 0.36), (0, 0.13, 0.22), (0, -0.05, 0.17), (0, -0.13, 0.33), (0, -0.15, 0.42)], [0.03, 0.11, 0.14, 0.07, 0.05], 5, "cloth_white", (1, 0, 0))
        mb.tube((0, -0.18, 0.37), (0, -0.27, 0.35), 0.03, 0.004, sides=3, color="amber")
        mb.plate([(0, -0.2, 0.42), (0, -0.1, 0.41), (0, -0.12, 0.5)], 0.03, "gem_red")
        mb.tube((0, 0, 0), (0, 0, 0.08), 0.04, sides=3, color="amber")


def _goat(mb, x, y, z, turn):
    """The village goat, always near something it should not be eating."""
    with mb.xf(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z")):
        side = (1, 0, 0)
        _sweep(mb, [(0, 0.44, 0.66), (0, 0.32, 0.6), (0, -0.2, 0.57), (0, -0.36, 0.66)], [0.1, 0.2, 0.22, 0.14], 5, "cloth_white", side)
        _sweep(mb, [(0, -0.26, 0.64), (0, -0.44, 0.96)], [0.14, 0.09], 4, "cloth_white", side)
        _sweep(mb, [(0, -0.36, 1.04), (0, -0.7, 0.88)], [0.125, 0.065], 4, "cloth_white", side)
        mb.tube((0, -0.62, 0.86), (0, -0.62, 0.68), 0.05, 0.006, sides=3, color="hair_gray")
        mb.tube((0, 0.42, 0.7), (0, 0.56, 0.84), 0.05, 0.02, sides=3, color="hair_gray")
        for s in (1, -1):
            _sweep(mb, [(s * 0.06, -0.38, 1.06), (s * 0.08, -0.28, 1.27), (s * 0.1, -0.1, 1.27)], [0.045, 0.035, 0.006], 3, "wood_dark", side, caps=(False, False))
            for yy in (-0.24, 0.3):
                _sweep(mb, [(s * 0.11, yy, 0), (s * 0.11, yy, 0.5)], [0.045, 0.07], 3, "hair_gray", side, caps=(False, False))


def home_raft(mb, hq):
    """One of the forty homes: a mended little house on a log raft, its lantern lit because everyone is in."""
    deck = 0.97
    for x in _q(hq, (-1.12, 0, 1.12), (-1.0, 1.0)):
        r = _q(hq, 0.29, 0.36)
        _sweep(mb, [(x, -2.2, 0.62), (x, 2.2, 0.62)], [r, r], _q(hq, 6, 5), "wood_mid", (1, 0, 0))
        if hq and x:
            for y in (-1.5, 1.5):
                _sweep(mb, [(x, y - 0.1, 0.62), (x, y + 0.1, 0.62)], [r + 0.035] * 2, 6, "rope", (1, 0, 0), caps=(False, False))
    if hq:
        # Planks cut from whatever was going, so no two are the same length.
        for k, (extra, color) in enumerate(((0, "wood_deck"), (0.06, "wood_light"), (-0.05, "wood_deck"), (0.03, "wood_mid"), (0, "wood_deck"))):
            mb.box((0.4 * extra, -1.7 + 0.85 * k, deck - 0.07), (2.92 + extra, 0.82, 0.14), color)
    else:
        mb.box((0, 0, deck - 0.07), (2.95, 4.25, 0.14), "wood_deck")
    for x, y, r, h, turn in _q(hq, ((-0.58, -1.05, 0.37, 0.86, 0.3), (0.58, 0.05, 0.34, 0.8, 1.1), (-0.55, 1.2, 0.36, 0.84, 2.0)),
                               ((0, -1.05, 0.55, 0.85, 0.2), (0, 1.05, 0.55, 0.85, 0.9))):
        _lump(mb, hq, x, y, 0.86, r, h, turn)
    house = Vector((0, 0.86, deck))
    with mb.xf(Matrix.Translation(house)):
        _ridge, pipe = reach_house(mb, hq, 2.1, 1.95, 1.6, 0.9, door="wood_red", wall="wood_light", sill=0.65, back_window=True, stovepipe=_q(hq, (-0.45, 0.25), None))
    tip, bend = crook_pole(mb, hq, (1.22, -1.8, deck - 0.05), 3.75, (-0.72, 0), 0.075)
    glow = reach_lantern(mb, hq, tip, 0.29)
    _washing(mb, hq, bend, (0.96, -0.08, deck + 1.52),
             _q(hq, ((0.12, 0.46, 0.62, "cloth_white", None), (0.55, 0.86, 0.5, "faction_a", None)), ((0.2, 0.8, 0.6, "cloth_white", None),)))
    _slab(mb, (-0.98, -0.62, deck + 0.25), (0.55, 0.55, 0.5), "wood_light")
    if hq:
        _chicken(mb, -0.98, -0.62, deck + 0.5, -0.7)
    for y in (-2.02, 2.05):
        with mb.xf(Matrix.Translation((0, y, deck - 0.02))):
            mb.lathe([(0.08, 0), (0.07, 0.26)], _q(hq, 5, 3), "wood_dark", smooth=False, caps=(False, True))
            if hq:
                mb.box((0, 0, 0.17), (0.4, 0.07, 0.07), "iron")
    base_sockets(mb, 1.4, deck, 2.4, 1.2, 3.8)
    mb.socket("smoke_vent", house + pipe)
    # The house fills the back half, so everything that happens on deck happens in front of the door.
    mb.socket("deck_centre", (0, -1.1, deck))
    mb.socket("boarding_L", (1.4, -1.1, deck))
    mb.socket("boarding_R", (-1.4, -1.1, deck))
    mb.socket("fire_1", (-0.5, -0.8, deck))
    mb.socket("tow_bow", (0, -2.02, 1.09))
    mb.socket("tow_stern", (0, 2.05, 1.09))
    mb.socket("lantern", glow)


def _neighbour(mb, hq, at, yaw, roof, wall, door, half_x=1.5, pole=1, scale=1.0):
    """Part of the next raft along: deck, low house and lit lantern. Returns the foot of its pole, in the world."""
    place = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    half_y = 1.9
    with mb.xf(place):
        _slab(mb, (0, 0, -0.13), (2 * half_x, 2 * half_y, 0.26), "wood_deck")
        if hq:
            for x in (-0.7 * half_x, 0.7 * half_x):
                _sweep(mb, [(x, -half_y - 0.1, -0.36), (x, half_y + 0.1, -0.36)], [0.27, 0.27], 5, "wood_mid", (1, 0, 0), caps=(True, False))
        with mb.xf(Matrix.Translation((-0.12 * pole, 0.85, 0))):
            reach_house(mb, False, 2.1 * scale, 1.8, 1.45, 0.8, door=door if hq else None, wall=wall, roof=roof, door_x=0.45 * pole,
                        door_size=(0.65, 1.22), front_windows=(-0.45 * pole,), window=(0.55, 0.55), sill=0.62, side_windows=False, simple=True, stovepipe=(0.4 * pole, 0.2) if hq else None)
        foot = (pole * (half_x - 0.2), -half_y + 0.22, -0.02)
        tip, _bend = crook_pole(mb, False, foot, 2.75, (-pole * 0.55, 0), 0.06)
        reach_lantern(mb, False, tip, 0.2)
    return place @ Vector((foot[0], foot[1], 0.14))


def lantern_reach_mooring(mb, hq):
    """Arena and set: the mooring platform by the house with the blue door, neighbours roped on all round."""
    half_l, half_w, floor = 8.5, 4.3, 0.55
    rows = _q(hq, 8, 4)
    wide = 2 * half_w / rows
    for k in range(rows):
        _slab(mb, (0, -half_w + (k + 0.5) * wide, floor - 0.05), (2 * half_l - 0.02, wide - 0.025, 0.1), ("wood_deck", "wood_light", "wood_deck", "wood_mid")[k % 4])
    body = [[(-half_l, -half_w, k), (half_l, -half_w, k), (half_l, half_w, k), (-half_l, half_w, k)] for k in (-0.03, floor - 0.13)]
    mb.loft(body, "wood_dark", caps=(hq, True))
    for x, y, turn in _q(hq, ((-5.8, -3.3, 0.3), (0.4, -3.4, 1.2), (6.2, -3.3, 0.7)), ((-5.0, -3.3, 0.3), (5.0, -3.3, 0.8))):
        _lump(mb, hq, x, y, 0.1, 0.75, 0.75, turn)

    # Lyra's family house, on its own raft, with the blue door.
    house = Vector((-2.9, 4.2, floor))
    _slab(mb, (-2.9, 4.95, floor - 0.22), (3.8, 1.5, 0.4), "wood_mid")
    with mb.xf(Matrix.Translation(house)):
        ridge, _pipe = reach_house(mb, hq, 3.2, 2.3, 2.2, 1.3, door="gem_blue", wall="wood_light", roof="canvas_dark", door_x=0.4, door_size=(0.95, 1.85),
                                   patches=("faction_a", "cloth_blue", "canvas"), front_windows=(-0.85,), window=(0.75, 0.75), sill=0.85,
                                   side_windows=hq, gable_light=True, stovepipe=(-0.5, 0.1))
        # The wind-sock this family steers by.
        mast = Vector((0.0, -0.55, ridge))
        mb.tube(mast - Vector((0, 0, 0.12)), mast + Vector((0, 0, 1.15)), 0.045, 0.03, sides=_q(hq, 4, 3), color="wood_dark")
        steps = _q(hq, 3, 2)
        sock = [mast + Vector((0.02 + 1.1 * k / steps, 0, 1.0 - 0.22 * (k / steps) ** 2)) for k in range(steps + 1)]
        _sweep(mb, sock, [0.24 - 0.13 * k / steps for k in range(steps + 1)], _q(hq, 5, 4), lambda i, _j: "canvas" if i % 2 else "gem_red", (0, 1, 0))
        # The lantern nobody has lit: its owner never came home.
        hook = Vector((1.31, -1.13, 1.92))
        arm = [hook, hook + Vector((0, -0.2, 0.1)), hook + Vector((0, -0.34, 0.0))] if hq else [hook, hook + Vector((0, -0.34, 0.0))]
        _sweep(mb, arm, [0.03] * len(arm), 3, "iron", (1, 0, 0), caps=(False, False))
        unlit = reach_lantern(mb, hq, arm[-1], 0.2, glass="glass", metal="iron")

    tip, _bend = crook_pole(mb, hq, (-0.55, 3.6, floor - 0.05), 4.5, (0.8, 0), 0.09)
    glow = reach_lantern(mb, hq, tip, 0.32)

    # Neighbours: off both ends and behind.
    left = _neighbour(mb, hq, (-9.7, 5.8, 0.5), 0.35, "cloth_brown", "wood_mid", "cloth_green", pole=1)
    right = _neighbour(mb, hq, (10.65, 1.7, 0.45), -0.35, "canvas_dark", "wood_mid", "wood_red", pole=-1)
    back = _neighbour(mb, hq, (6.3, 7.1, 0.35), -0.12, "wood_red", "wood_light", "cloth_green", half_x=1.8, pole=-1, scale=1.15)
    posts = [_bollard(mb, hq, x, 3.9, floor - 0.02) for x in _q(hq, (-7.9, -5.3, 4.4, 7.9), (-7.9, 4.4, 7.9))]
    for a, b in ((posts[0], left), (posts[-2], back), (posts[-1], right)):
        _line(mb, a, b, 0.04, hq, 0.25)
    # Gangplank across to the right-hand neighbour.
    y0, y1 = 0.85, 1.65
    mb.plate([(8.2, y0, floor + 0.05), (9.95, y0, 0.52), (9.95, y1, 0.52), (8.2, y1, floor + 0.05)], 0.08, "wood_light")
    if hq:
        for x in (8.7, 9.3):
            mb.box((x, 1.25, 0.65 - 0.04 * (x - 8.2)), (0.07, 0.76, 0.05), "wood_dark")

    # Washing between two posts at the back.
    for x in (1.7, 5.2):
        mb.tube((x, 4.05, floor - 0.05), (x + 0.05, 4.05, floor + 2.15), 0.065, 0.05, sides=3, color="wood_dark")
    _washing(mb, hq, (1.74, 4.05, floor + 2.05), (5.24, 4.05, floor + 2.05),
             _q(hq, ((0.07, 0.3, 0.95, "cloth_white", "cloth_blue"), (0.37, 0.56, 0.7, "faction_a", None), (0.64, 0.92, 1.0, "canvas", None)),
                ((0.08, 0.42, 0.95, "cloth_white", None), (0.58, 0.9, 0.95, "faction_a", None))), sag=0.14)
    if hq:
        # Coiled rope, lying flat.
        with mb.xf(Matrix.Translation((0.7, 3.3, floor - 0.01))):
            mb.lathe([(0.44, 0), (0.42, 0.16), (0.22, 0.2), (0.12, 0.08)], 7, lambda i, _j: "rope" if i < 2 else "wood_mid", smooth=False, caps=(False, True))
        _goat(mb, 5.85, 3.45, floor, -1.15)

    _combat_slots(mb, floor, spread=4.2, depth_step=0.95)
    mb.socket("door", (-2.5, 2.3, floor))
    mb.socket("gangway", (7.7, 1.25, floor))
    mb.socket("hook_lantern", house + unlit)
    mb.socket("lantern", glow)


def _poly(mb, points, color):
    """One flat face, counter-clockwise from the side it is seen from. Only for faces lying on something solid."""
    mb.faces.append((tuple(mb._push(p) for p in points), color, False))


def _ring(mb, place, radius, r, sides, around, color):
    """A closed ring about the local Z of `place`."""
    rings = []
    for i in range(around + 1):
        a = 2 * math.pi * i / around
        out = Vector((math.cos(a), math.sin(a), 0))
        rings.append([out * (radius + r * math.cos(b)) + Vector((0, 0, r * math.sin(b)))
                      for b in (2 * math.pi * (j + 0.5) / sides for j in range(sides))])
    with mb.xf(place):
        mb.loft(rings, color, caps=(False, False))


def _spike(mb, at, n, base, r, tip, color, foot=None):
    """A lit block for far away: n faces rising from height `base` to `tip`, and n more down to `foot` if given."""
    x, y, z = at
    ring = [(x + r * math.sin(2 * math.pi * k / n), y - r * math.cos(2 * math.pi * k / n), z + base) for k in range(n)]
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        _poly(mb, (a, b, (x, y, z + tip)), color)
        if foot is not None:
            _poly(mb, (b, a, (x, y, z + foot)), color)


def _reach_plan():
    """The forty rafts of Lantern Reach as (x, y, z, yaw, scale, row), in walking order. Lyra's is the last."""
    rng = random.Random(162)
    rafts = []
    for row, (count, radius, wobble) in enumerate(((17, 19.6, 0.7), (13, 14.0, 0.6), (10, 9.0, 0.4))):
        for k in range(count):
            turn = 2 * math.pi * (k + (0.0, 0.5, 0.25)[row]) / count
            if row or k:
                turn += rng.uniform(-0.05, 0.05)
            r = radius + rng.uniform(-wobble, wobble)
            a = turn - math.pi / 2
            yaw = turn + (0 if row == 0 else rng.choice((0, math.pi, 1.4))) + rng.uniform(-0.35, 0.35)
            rafts.append([turn % (2 * math.pi), r * math.cos(a), r * math.sin(a), 1.2 + rng.uniform(-0.45, 0.45), yaw, rng.uniform(0.85, 1.12), row])
    rafts[0][1:6] = [0, -20.4, 1.3, 0, 1.4]
    meeting = min((r for r in rafts if r[6] == 1), key=lambda r: abs(r[0] - math.pi * 1.08))
    meeting[4:6] = [meeting[0] + math.pi / 2, 1.6]  # broadside on, to fit between its neighbours
    rafts.sort(key=lambda r: r[0] if r[0] > 1e-6 else 9)
    return [tuple(r[1:]) for r in rafts]


def lantern_reach(mb, hq):
    """The whole village from the air: forty rafts, forty lanterns, round a pool of open sky."""
    rafts = _reach_plan()
    roofs = ("canvas_dark", "cloth_brown", "wood_red", "rust_dark", "canvas", "cloth_green", "canvas_dark", "leather")
    for n, (x, y, z, yaw, s, row) in enumerate(rafts, 1):
        lyra, meeting = n == 40, s > 1.5
        near = row == 0 and y < -5
        roof = "canvas_dark" if lyra else "wood_red" if meeting else roofs[(n * 5 + n // 8) % len(roofs)]
        wall = "wood_light" if lyra or meeting or n % 3 else "wood_mid"
        hx, hy = 1.7 * s, 2.1 * s
        with mb.xf(Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z")):
            deck = [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)]
            low = 0.0
            if hq and near:
                low = -0.35
                skirt = [Vector(p) + Vector((0, 0, low)) for p in deck]
                for j in range(4):
                    _poly(mb, (skirt[j], skirt[(j + 1) % 4], deck[(j + 1) % 4], deck[j]), "wood_mid")
            _poly(mb, deck, "wood_deck" if n % 4 else "wood_light")
            for j in range(4):
                a, b = Vector(deck[j]), Vector(deck[(j + 1) % 4])
                lift = Vector((0, 0, low))
                _poly(mb, (b + lift, a + lift, (0, 0, low - 1.0)), "liftstone_dark")
            # The house, gable to the front.
            w, d, cy = 1.15 * s, 1.25 * s, 0.55 * s
            h, top = (1.35 * s, 2.45 * s) if hq or lyra else (0.0, 2.2 * s)
            small = not hq and row and s < 1.07
            if small:
                base = [(-w, cy - d, 0), (w, cy - d, 0), (w, cy + d, 0), (-w, cy + d, 0)]
                for j in range(4):
                    _poly(mb, (base[j], base[(j + 1) % 4], (0, cy, top)), roof)
            elif h:
                mb.loft([[(w, yy, 0), (w, yy, h), (0, yy, top), (-w, yy, h), (-w, yy, 0)] for yy in (cy + d, cy - d)],
                        lambda _i, j: roof if j in (1, 2) else wall, closed=False)
            else:
                for sign in (1, -1):
                    _poly(mb, ((sign * w, cy - sign * d, 0), (sign * w, cy + sign * d, 0), (0, cy + sign * d, top), (0, cy - sign * d, top)), roof)
                    _poly(mb, ((sign * w, cy + sign * d, 0), (-sign * w, cy + sign * d, 0), (0, cy + sign * d, top)), wall)
            # One lantern to a raft: on a pole at the bow of the outer rafts, on the ridge of the rest.
            if hq and row == 0:
                foot, glow = Vector((-0.8 * hx, -0.82 * hy, 0)), Vector((-0.7 * hx, -0.9 * hy, 3.5 if not lyra else 4.4))
                _sweep(mb, [foot, glow], [0.1, 0.07], 3, "wood_dark", (0, 1, 0), caps=(False, False))
            else:
                glow = Vector((0, cy if small else cy - 0.75 * d, top + 0.45))
            if hq:
                _spike(mb, glow, 4, -0.12, 0.56, 0.75, "lamp", foot=-0.7)
            else:
                _spike(mb, glow, 3, -0.6, 0.72, 0.85, "lamp")
            mb.socket(f"lantern_{n:02d}", glow)
            if lyra:
                front = cy - d
                # Shallow three-sided casings, never lone flat quads: the exporter recalculates normals, and a flat
                # face on its own has no outside, so it can come out facing the wall and vanish in Unity.
                for x0, x1, z0, z1, color in ((-0.1, 1.0, 0.0, 1.85, "gem_blue"), (-1.2, -0.45, 0.7, 1.5, "lamp"))[:_q(hq, 2, 1)]:
                    mb.loft([[(x0, front + 0.02, k), (x0, front - 0.07, k), (x1, front - 0.07, k), (x1, front + 0.02, k)] for k in (z0, z1)],
                            color, caps=(False, False), closed=False)
                mast = Vector((0, cy, top))
                _sweep(mb, [mast - Vector((0, 0, 0.1)), mast + Vector((0, 0, 1.7))], [0.09, 0.06], 3, "wood_dark", (0, 1, 0), caps=(False, False))
                sock = [mast + Vector((0.03 + 2.1 * k, 0, 1.45 - 0.35 * k * k)) for k in _q(hq, (0, 0.34, 0.67, 1), (0, 1))]
                _sweep(mb, sock, _q(hq, [0.42, 0.35, 0.27, 0.18], [0.45, 0.1]), _q(hq, 5, 3), lambda i, _j: "canvas" if i % 2 else "gem_red", (0, 1, 0), caps=(hq, False))
                mb.socket("blue_door", (0.45, front - 0.54, 0))
    # Plank walks: every raft joined to its nearest neighbour already joined, so all forty hang together.
    spots = [Vector(r[:3]) for r in rafts]
    joined, links = {39}, []
    while len(joined) < 40:
        a, b = min(((i, j) for i in joined for j in range(40) if j not in joined), key=lambda p: (spots[p[0]] - spots[p[1]]).length)
        joined.add(b)
        links.append((spots[a], spots[b]))
    if not hq:
        links = sorted(links, key=lambda ab: ab[0].y + ab[1].y)[:4]
    for a, b in links:
        side = Vector((b.y - a.y, a.x - b.x, 0)).normalized() * 0.42
        drop = Vector((0, 0, 0.3))
        a, b = a - Vector((0, 0, 0.07)), b - Vector((0, 0, 0.07))
        _poly(mb, (a + side - drop, b + side - drop, b, a), "wood_light")
        _poly(mb, (b - side - drop, a - side - drop, a, b), "wood_light")
    mb.socket("ring_centre", (0, 0, 1.2))
    mb.socket("approach", (0, -35.0, 1.3))


def _boot(mb, x, y, s, color):
    """One boot, toe towards +X."""
    _slab(mb, (x + 0.05 * s, y, 0.05 * s), (0.3 * s, 0.12 * s, 0.1 * s), "leather_dark")
    mb.loft([[(x + dx * s, y + dy * s, z * s) for dx, dy in ((-0.09, -0.06), (0.05, -0.06), (0.05, 0.06), (-0.09, 0.06))] for z in (0.09, 0.36)], color, caps=(False, True))


def lantern_house(mb, hq):
    """Inside the house with the blue door: nothing moved in ten years, and all of it dusted."""
    f, tall = 0.15, 2.85
    half = lambda y: 3.0 - y / 9.0  # the side walls open towards the camera, like a stage set
    rows = _q(hq, 8, 3)
    for k in range(rows):
        y0, y1 = -2.25 + 4.5 * k / rows, -2.25 + 4.5 * (k + 1) / rows - 0.02
        x0, x1 = half(y0) + 0.08, half(y1) + 0.08  # tucked under the walls
        ring = [(-x0, y0), (x0, y0), (x1, y1), (-x1, y1)]
        mb.loft([[(x, y, z) for x, y in ring] for z in (0.02, f)], ("wood_deck", "wood_light", "wood_deck")[k % 3], caps=(False, True))
    mb.box((0, 0, 0.03), (5.4, 4.4, 0.06), "wood_dark")
    mb.box((0, 2.33, tall / 2), (5.8, 0.14, tall), "wood_light")
    left = Matrix.Translation((-3.0, 0, f)) @ Matrix.Rotation(-math.atan(1 / 9), 4, "Z")   # +X into the room
    right = Matrix.Translation((3.0, 0, f)) @ Matrix.Rotation(math.atan(1 / 9), 4, "Z")    # -X into the room
    for place, s in ((left, -1), (right, 1)):
        with mb.xf(place):
            mb.box((s * 0.07, 0, (tall - f) / 2), (0.14, 4.55, tall - f - 0.004), "wood_light")
            if hq:
                _slab(mb, (-s * 0.03, -2.2, (tall - f) / 2), (0.12, 0.13, tall - f - 0.1), "wood_dark")
    # Half a ceiling at the back, and the beam the lamp hangs from.
    mb.box((0, 1.5, tall + 0.05), (6.0, 1.75, 0.12), "wood_dark")
    mb.box((0, 0.55, tall - 0.12), (6.1, 0.2, 0.24), "wood_mid")
    lamp = reach_lantern(mb, hq, (1.5, 0.55, tall - 0.22), 0.2)

    # Back wall: the window, with first light low in it.
    wx, wz, wall = -0.98, 1.72, 2.26
    mb.box((wx, wall, wz), (1.16, 0.12, 1.06), "wood_dark")
    mb.box((wx, wall - 0.05, wz + 0.15), (0.96, 0.08, 0.56), "cloth_blue")
    mb.box((wx, wall - 0.05, wz - 0.28), (0.96, 0.08, 0.3), "wind")
    if hq:
        mb.box((wx, wall - 0.08, wz), (0.06, 0.08, 0.9), "wood_light")
        mb.box((wx, wall - 0.08, wz + 0.05), (0.96, 0.07, 0.05), "wood_light")
        mb.box((wx, wall - 0.1, wz - 0.55), (1.3, 0.26, 0.06), "wood_light")
        for s in (1, -1):
            mb.plate([(wx + s * 0.42, wall - 0.13, wz + 0.56), (wx + s * 0.7, wall - 0.13, wz + 0.56), (wx + s * 0.72, wall - 0.13, wz - 0.5), (wx + s * 0.58, wall - 0.13, wz - 0.5)], 0.05, "faction_a")

    # The tow-rope: a flat, solid coil on its own board, its cut end laid out straight for anyone to see.
    rx, rz = 0.5, 1.75
    mb.box((rx, wall, rz), (1.5, 0.1, 1.3), "wood_dark")
    with mb.xf(Matrix.Translation((rx - 0.06, wall - 0.04, rz + 0.06)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((1.16, 1.16, 1, 1))):
        if hq:
            profile = [(0.44, 0), (0.45, 0.07), (0.39, 0.12), (0.34, 0.07), (0.28, 0.12), (0.23, 0.07), (0.17, 0.12), (0.12, 0.07), (0.06, 0.11)]
            mb.lathe(profile, 11, lambda i, _j: "canvas_dark" if i in (3, 5, 7) else "rope", smooth=False, caps=(False, True))
        else:
            mb.lathe([(0.45, 0), (0.43, 0.11), (0.33, 0.07), (0.22, 0.12), (0.11, 0.07)], 7, lambda i, _j: "canvas_dark" if i in (1, 3) else "rope", smooth=False, caps=(False, True))
    ty, tz = wall - 0.11, rz - 0.42
    mb.tube((rx - 0.1, ty, tz), (rx + 0.56, ty, tz - 0.02), 0.052, sides=_q(hq, 6, 4), color="rope")
    mb.tube((rx + 0.56, ty, tz - 0.02), (rx + 0.6, ty, tz - 0.021), 0.054, sides=_q(hq, 6, 4), color="cloth_white")
    if hq:
        mb.tube((rx + 0.44, ty, tz - 0.016), (rx + 0.48, ty, tz - 0.018), 0.062, sides=6, color="wood_red")
        for x, z in ((rx - 0.5, rz + 0.42), (rx + 0.38, rz + 0.42), (rx + 0.36, tz - 0.09)):
            mb.tube((x, wall, z), (x, wall - 0.22, z + 0.03), 0.04, sides=4, color="brass")

    # Stove, its pipe going up through the ceiling.
    sx, sy = -1.98, 1.78
    with mb.xf(Matrix.Translation((sx, sy, f))):
        mb.lathe(_q(hq, [(0.2, 0), (0.27, 0.16), (0.3, 0.45), (0.27, 0.72), (0.31, 0.75), (0.31, 0.8)], [(0.27, 0), (0.3, 0.78)]), _q(hq, 8, 6), "iron", smooth=False, caps=(False, True))
        mb.tube((-0.08, 0.14, 0.75), (-0.08, 0.14, tall - f), 0.085, sides=_q(hq, 6, 4), color="iron_light")
        mb.box((0.02, -0.27, 0.4), (0.24, 0.08, 0.2), "ember")
        if hq:
            with mb.xf(Matrix.Translation((0.1, -0.09, 0))):
                mb.lathe([(0.12, 0.8), (0.14, 0.94), (0.05, 1.0)], 6, "rust", smooth=False, caps=(False, True))

    # Bunk along the back, right-hand corner.
    bx0, bx1, by0, by1 = 1.2, 2.72, 1.42, 2.24
    _slab(mb, ((bx0 + bx1) / 2, (by0 + by1) / 2, f + 0.19), (bx1 - bx0, by1 - by0, 0.38), "wood_dark")
    _slab(mb, ((bx0 + bx1) / 2, (by0 + by1) / 2, f + 0.44), (bx1 - bx0 - 0.06, by1 - by0 - 0.06, 0.14), "cloth_white")
    _slab(mb, (bx1 - 0.24, 1.84, f + 0.56), (0.34, 0.6, 0.12), "canvas")
    quilt = ("cloth_blue", "canvas", "faction_a", "wood_red", "amber", "cloth_blue", "canvas", "faction_a", "wood_red")
    q0, q1, cols, qz = bx0 - 0.02, bx1 - 0.5, _q(hq, 4, 3), f + 0.545
    for c in range(cols):
        xa, xb = q0 + (q1 - q0) * c / cols, q0 + (q1 - q0) * (c + 1) / cols
        ys = (by0 - 0.03, 1.83, by1 - 0.02) if hq else (by0 - 0.03, by1 - 0.02)
        for r in range(len(ys) - 1):
            _poly(mb, ((xa, ys[r], qz), (xb, ys[r], qz), (xb, ys[r + 1], qz), (xa, ys[r + 1], qz)), quilt[(c + 2 * r + r) % 9])
        _poly(mb, ((xa, ys[0], f + 0.2 + 0.03 * (c % 2)), (xb, ys[0], f + 0.2 + 0.03 * (c % 2)), (xb, ys[0], qz), (xa, ys[0], qz)), quilt[(c + 5) % 9])
    _poly(mb, ((q0, by1 - 0.02, f + 0.2), (q0, by0 - 0.03, f + 0.2), (q0, by0 - 0.03, qz), (q0, by1 - 0.02, qz)), "wood_red")
    # Shelf of jars above it.
    mb.box((2.0, 2.14, 1.72), (1.1, 0.24, 0.05), "wood_dark")
    for x, r, h, color in _q(hq, ((1.62, 0.08, 0.24, "glass"), (1.95, 0.07, 0.17, "amber"), (2.32, 0.085, 0.26, "canvas")),
                             ((1.6, 0.09, 0.24, "glass"), (2.0, 0.08, 0.18, "amber"), (2.34, 0.09, 0.26, "canvas"))):
        with mb.xf(Matrix.Translation((x, 2.13, 1.74))):
            mb.lathe([(r, 0), (r, h)], _q(hq, 6, 4), color, smooth=False, caps=(False, True))
            if hq:
                mb.lathe([(0.8 * r, h - 0.002), (0.75 * r, h + 0.05)], 5, "wood_mid", smooth=False, caps=(False, True))

    with mb.xf(left):
        # The blue door, from the inside.
        if hq:
            mb.box((0.02, -1.25, 0.98), (0.1, 1.14, 1.96), "wood_dark")
            for z in (0.4, 1.5):
                mb.box((0.09, -1.25, z), (0.05, 0.86, 0.1), "wood_light")
            mb.box((0.12, -0.92, 0.95), (0.08, 0.08, 0.08), "brass")
        mb.box((0.04, -1.25, 0.93), (0.12, 0.94, 1.86), "gem_blue")
        # Two pairs of boots.
        pairs = ((0.28, -0.47, 1.05, "leather"), (0.25, -0.14, 0.62, "wood_red"))
        for x, y, s, color in () if hq else pairs:
            side = [(-0.09, 0), (0.2, 0), (0.2, 0.1), (0.05, 0.13), (0.05, 0.36), (-0.09, 0.36)]
            mb.plate([(x + dx * s, y, z * s) for dx, z in side], 0.27 * s, color)
        for x, y, s, color in () if not hq else ((0.28, -0.56, 1.05, "leather"), (0.28, -0.38, 1.05, "leather"), (0.25, -0.19, 0.62, "wood_red"), (0.25, -0.08, 0.62, "wood_red")):
            _boot(mb, x, y, s, color)
        # Chart desk against the wall.
        dy = 0.8
        mb.box((0.4, dy, 0.76), (0.68, 1.2, 0.07), "wood_mid")
        for y in (dy - 0.52, dy + 0.52):
            _slab(mb, (0.38, y, 0.365), (0.56, 0.08, 0.73), "wood_dark")
        _slab(mb, (0.44, dy - 0.05, 0.805), (0.42, 0.55, 0.02), "parchment")
        for x, y, z, turn in _q(hq, ((0.16, dy + 0.12, 0.845, 0.0), (0.27, dy + 0.14, 0.845, 0.12), (0.2, dy + 0.12, 0.93, 0.05)), ((0.18, dy + 0.12, 0.85, 0.05),)):
            c, s = 0.32 * math.sin(turn), 0.32 * math.cos(turn)
            mb.tube((x + c, y - s, z), (x - c, y + s, z), 0.055, sides=_q(hq, 5, 4), color="parchment")
        if hq:
            with mb.xf(Matrix.Translation((0.55, dy + 0.42, 0.795))):
                mb.lathe([(0.1, 0), (0.03, 0.04), (0.03, 0.14)], 6, "brass", smooth=False, caps=(False, True))
                _ring(mb, Matrix.Translation((0, 0, 0.24)) @ Matrix.Rotation(math.pi / 2, 4, "X"), 0.11, 0.02, 3, 7, "brass")
                mb.sphere((0, 0, 0.24), 0.055, 5, 3, "brass", smooth=False)
            with mb.xf(Matrix.Translation((0.62, dy - 0.45, 0.795))):
                mb.lathe([(0.05, 0), (0.05, 0.05), (0.02, 0.08)], 5, "cloth_black", smooth=False, caps=(False, True))
                mb.tube((0, 0, 0.06), (-0.1, 0.05, 0.27), 0.006, 0.022, sides=3, color="cloth_white")
        else:
            mb.tube((0.55, dy + 0.4, 0.79), (0.55, dy + 0.4, 1.02), 0.1, 0.05, sides=4, color="brass")
        # The empty chair.
        cx, cy = 1.12, dy - 0.02
        mb.box((cx, cy, 0.45), (0.42, 0.42, 0.06), "wood_red")
        for dx in (-0.17, 0.17):
            for ddy in (-0.17, 0.17):
                up = 0.95 if dx > 0 else 0.44
                _sweep(mb, [(cx + dx, cy + ddy, 0), (cx + dx + (0.04 if dx > 0 else 0), cy + ddy, up)], [0.035, 0.03], 3, "wood_dark", (0, 1, 0), caps=(False, dx > 0))
        for z in _q(hq, (0.68, 0.86), (0.82,)):
            mb.box((cx + 0.2, cy, z), (0.035, 0.38, _q(hq, 0.09, 0.18)), "wood_red")

    with mb.xf(right):
        # The chest. Its lid is its own shape, a finger's width proud of the box.
        ky, kx = -0.55, -0.42
        _slab(mb, (kx, ky, 0.21), (0.58, 1.02, 0.42), "wood_mid")
        arch = [(-0.32, 0.43), (0.32, 0.43), (0.32, 0.52), (0.18, 0.64), (-0.18, 0.64), (-0.32, 0.52)]
        rim = [(kx + x, z) for x, z in arch]
        mb.loft([[(x, y, z) for x, z in rim] for y in (ky + 0.54, ky - 0.54)], "wood_red")
        mb.box((kx - 0.31, ky, 0.42), (0.07, 0.14, 0.17), "brass")
        if hq:
            for y in (ky - 0.48, ky + 0.48):
                _slab(mb, (kx - 0.26, y, 0.08), (0.12, 0.12, 0.17), "brass")
                mb.box((kx - 0.28, y, 0.475), (0.11, 0.15, 0.115), "brass")
    if hq:
        # A rag rug where people stand.
        with mb.xf(Matrix.Translation((0, -0.35, f - 0.005)) @ Matrix.Diagonal((1.35, 0.85, 1, 1))):
            mb.lathe([(1.0, 0), (0.98, 0.025), (0.68, 0.028)], 10, lambda i, _j: "canvas_dark" if i else "wood_red", smooth=False, caps=(False, False))
            _poly(mb, [(0.68 * math.cos(math.pi * k / 5), 0.68 * math.sin(math.pi * k / 5), 0.028) for k in range(10)], "faction_a")

    mb.socket("centre_stage", (0, -0.35, f))
    mb.socket("camera_look_at", (0, -0.35, f + 1.15))
    mb.socket("stand_left", (-0.8, -0.35, f))
    mb.socket("stand_right", (0.8, -0.35, f))
    mb.socket("chest", right @ Vector((-1.15, -0.55, 0)))
    mb.socket("rope", (rx - 0.06, wall - 0.16, rz + 0.06))
    mb.socket("chair", left @ Vector((1.12, 0.78, 0.48)))
    mb.socket("door", left @ Vector((0.6, -1.25, 0)))
    mb.socket("lamp", lamp)


def skiff(mb, hq):
    """The boat Lyra's mother sends her off in: a clinker tub with one sail, a hooded lamp and far too much tow-rope."""
    rows = _q(hq, 4, 2)
    stations = _q(hq, (0, 0.05, 0.14, 0.28, 0.45, 0.62, 0.8, 0.95, 1.0), (0, 0.1, 0.34, 0.66, 0.94, 1.0))
    floor, rings = 0.52, []
    width = lambda t: 0.74 * max(0.05, math.sin(math.pi * min(0.86, 0.06 + 0.84 * t ** 0.75)) ** 0.62) if t > 0 else 0.05
    rail = lambda t: 0.98 + 0.3 * max(0.0, 1 - t / 0.5) ** 2 + 0.1 * max(0.0, (t - 0.6) / 0.4) ** 2
    keel = lambda t: 0.3 + 0.42 * max(0.0, 1 - t / 0.35) ** 2 + 0.12 * max(0.0, (t - 0.7) / 0.3) ** 2
    y_at = lambda t: -1.6 + 3.2 * t
    for t in stations:
        w, top, low = width(t), rail(t), keel(t)
        solid = t in (stations[0], stations[1], stations[-1])
        def skin(z):
            return w * max(0.0, math.sin(math.acos(max(-1.0, min(1.0, 1 - (z - low) / (top - low)))))) ** 0.7
        side = []
        for j in range(rows):
            for k, lap in ((j, 0.03 if j else 0.0), (j + 1, 0.0)):
                phi = k / rows * math.pi / 2
                side.append((w * math.sin(phi) ** 0.7 + lap * min(1, w * 3), low + (top - low) * (1 - math.cos(phi))))
        lip = min(1, w * 3)
        side += [(w + 0.05 * lip, top - 0.03), (w + 0.05 * lip, top + 0.04), (max(0.01, w - 0.07), top + 0.04)]
        base = top + 0.04 if solid else floor
        side.append((max(0.005, (w - 0.08) if solid else skin(floor) - 0.06), base))
        # Right side from keel to floor, then the left side back down.
        rings.append([(x, y_at(t), z) for x, z in side] + [(-x, y_at(t), z) for x, z in reversed(side[1:])])
    count = 2 * rows + 4
    def paint(_i, j):
        j = min(j, 2 * count - 2 - j)
        if j < 2 * rows - 1:
            return "wood_dark" if j % 2 else ("wood_mid", "wood_light")[j // 2 % 2]
        if j < 2 * rows + 2:
            return "faction_a"
        return "wood_mid" if j == 2 * rows + 2 else "wood_deck"
    # Rings run bow to stern, so turn each one over to keep the faces outward.
    mb.loft([list(reversed(r)) for r in rings], lambda i, j: paint(i, 2 * count - 3 - j if j < 2 * count - 2 else 2 * count - 2))
    # Liftstone keel.
    mb.sphere((0, 0.05, 0.24), (0.17, 0.85, 0.24), _q(hq, 6, 4), _q(hq, 5, 3), "liftstone", smooth=False)
    # Bench, wheel on its post.
    mb.box((0, 0.82, 0.8), (_q(hq, 1.08, 0.96), 0.3, 0.07), "wood_light")
    mb.tube((0, -0.24, floor - 0.02), (0, -0.2, 1.36), 0.06, 0.045, sides=_q(hq, 5, 4), color="wood_dark")
    wheel = Matrix.Translation((0, -0.11, 1.34)) @ Matrix.Rotation(math.pi / 2 - 0.12, 4, "X")
    _ring(mb, wheel, 0.24, 0.028, _q(hq, 4, 3), _q(hq, 10, 7), "wood_red")
    with mb.xf(wheel):
        for k in range(_q(hq, 4, 3)):
            a = math.pi * k / _q(hq, 4, 3)
            c, s = 0.35 * math.cos(a), 0.35 * math.sin(a)
            mb.tube((c, s, 0), (-c, -s, 0), 0.02, sides=3, color="wood_light")
        mb.tube((0, 0, -0.05), (0, 0, 0.14), 0.055, sides=_q(hq, 6, 3), color="brass")
    # Stubby mast with one small mended sail.
    my = -0.72
    mb.tube((0, my, floor - 0.05), (0, my, 2.62), 0.065, 0.045, sides=_q(hq, 6, 4), color="wood_mid")
    mb.tube((-0.72, my - 0.08, 2.46), (0.72, my - 0.08, 2.46), 0.04, sides=_q(hq, 5, 3), color="wood_dark")
    mends = {(1, 1): "cloth_blue", (0, 4): "faction_a", (2, 3): "wood_red"}
    sail(mb, my - 0.1, 2.44, 1.55, 0.62, 0.2, hq, color=(lambda i, j: mends.get((i, j if j < 6 else 12 - j), "canvas")) if hq else "canvas")
    if not hq:
        mb.plate([(-0.42, my - 0.17, 2.12), (-0.12, my - 0.17, 2.12), (-0.14, my - 0.24, 1.8), (-0.42, my - 0.24, 1.8)], 0.07, "cloth_blue")
    for s in (1, -1):
        _line(mb, (s * 0.56, my - 0.1, 1.57), (s * 0.66, -0.35, 1.0), 0.013, hq)
        if hq:
            _line(mb, (0, my, 2.58), (s * 0.7, 0.35, 1.0), 0.013, hq)
    # Hooded lamp at the bow: an iron hood and a back plate she can swing round it.
    tip, _bend = crook_pole(mb, hq, (0, -1.42, 1.22), 0.72, (0, -0.3), 0.035, "iron")
    glow = reach_lantern(mb, hq, tip, 0.14, metal="iron")
    with mb.xf(Matrix.Translation(glow)):
        mb.plate([(-0.15, 0.15, -0.16), (0.15, 0.15, -0.16), (0.17, 0.13, 0.17), (-0.17, 0.13, 0.17)], 0.03, "iron")
    # The tow-ring, and the rope that was cut.
    _ring(mb, Matrix.Translation((0, 1.66, 0.84)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), 0.1, 0.026, _q(hq, 4, 3), _q(hq, 8, 6), "iron_light")
    mb.box((0, 1.625, 0.92), (0.16, 0.05, 0.14), "iron")
    if hq:
        mb.sphere((0, 1.72, 0.74), (0.1, 0.09, 0.09), 6, 4, "rope", smooth=False)
    # It hangs from the ring by its own weight, then trails astern in a lazy S.
    count = _q(hq, 8, 4)
    trail = []
    for k in range(count + 1):
        u = k / count
        trail.append(Vector((0.1 * math.sin(2 * math.pi * u) + 0.14 * u, 1.7 + 1.25 * u ** 1.15, 0.78 - 0.68 * (1 - (1 - u) ** 2.4))))
    tail = (trail[-1] - trail[-2]).normalized()
    trail.append(trail[-1] + tail * 0.045)
    def lay(i, j):
        if i == count:
            return "cloth_white"
        return "wood_light" if hq and (i + j) % 3 == 0 else "rope"
    # One closed skin: left open at an end, the exporter's recalculated normals turn a bent rope inside out.
    _sweep(mb, trail, [0.054 - 0.008 * min(k, count) / count for k in range(count + 2)], _q(hq, 6, 4), lay, (1, 0, 0))
    mb.faces[-1] = (mb.faces[-1][0], "cloth_white", False)
    base_sockets(mb, 0.72, floor, 1.95, 0.4, 1.0)
    mb.socket("boarding_L", (0.72, 0.1, 1.0))
    mb.socket("boarding_R", (-0.72, 0.1, 1.0))
    mb.socket("seat_0", (0, 0.28, floor))
    mb.socket("tow_stern", (0, 1.72, 0.76))
    mb.socket("lantern", glow)


def white_feather(mb, hq):
    """The feather that drifts down in the last picture. Quill at the base, tip at the top."""
    length = 0.35
    spine = lambda t: Vector((0.045 * t * t - 0.012, 0.05 * math.sin(math.pi * t) - 0.02, length * t))
    knots = (0.0, 0.38, 0.72, 1.0)
    if not hq:
        # Straight runs between the quill's own bends, so vane and quill stay together.
        curve = spine
        def spine(t):
            a, b = next((a, b) for a, b in zip(knots, knots[1:]) if t <= b)
            return curve(a).lerp(curve(b), (t - a) / (b - a))
    # (along, left width, right width): the narrow rows are where the vane has split.
    rows = _q(hq, ((0.2, 0.1, 0.08), (0.28, 0.75, 0.6), (0.42, 1.0, 0.8), (0.515, 1.0, 0.8), (0.53, 1.0, 0.3), (0.58, 1.0, 0.78),
                   (0.7, 0.95, 0.74), (0.715, 0.35, 0.73), (0.77, 0.9, 0.68), (0.9, 0.6, 0.46), (0.985, 0.04, 0.04)),
              ((0.2, 0.1, 0.08), (0.38, 1.0, 0.8), (0.55, 1.0, 0.8), (0.57, 1.0, 0.3), (0.72, 0.95, 0.74), (0.985, 0.04, 0.04)))
    rings = []
    for t, a, b in rows:
        c, thick = spine(t), 0.006 * (1.15 - t)
        lift = 0.03 * (1 - t)
        rings.append([c + Vector((-0.05 * a, 0.006 * a, lift * a)), c + Vector((0, -thick, 0)), c + Vector((0.05 * b, 0.006 * b, lift * b)), c + Vector((0, thick, 0))])
    mb.loft(rings, "cloud")
    # The quill bends at the same places as the vane and lies along its front, so it never shows through the back.
    ts = _q(hq, (0.0, 0.2, 0.42, 0.58, 0.77, 0.9), knots[:3])
    size = [0.0085 - 0.007 * t if t else 0.006 for t in ts]
    _sweep(mb, [spine(t) - Vector((0, 0.5 * w + 0.001, 0)) for t, w in zip(ts, size)], size, 3, "parchment", (0, 1, 0))
    mb.socket("grip", spine(0.03))
    mb.socket("trail_tip", spine(1.0))


LYRA_PLACE_SHIPS = {
    "SM_Ship_HomeRaft": home_raft,
    "SM_Ship_Skiff": skiff,
}

LYRA_PLACES = {
    "SM_Env_LanternReachMooring": lantern_reach_mooring,
    "SM_Env_LanternReach": lantern_reach,
    "SM_Env_LanternHouse": lantern_house,
}

LYRA_PLACE_PROPS = {
    "SM_Prop_WhiteFeather": white_feather,
}

LYRA_PLACE_FACTIONS = {name: "Nomad" for name in (*LYRA_PLACE_SHIPS, *LYRA_PLACES, *LYRA_PLACE_PROPS)}
