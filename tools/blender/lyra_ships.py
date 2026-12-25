"""The ships of Lyra's campaign, "Never Once", each whole and wrecked."""
import math

from mathutils import Matrix, Vector

from fleet_ships import _torus_ring
from story_ships import _q, base_sockets, broadside, cosine_ts, nacelle, rope, shell

TAU = 2 * math.pi


# ---- Shared parts ---------------------------------------------------------------------------

def _bag_surface(y0, length, z, radius, flat=1.0, power=0.55, bend=None):
    """at(s, a, k) on an envelope: s runs nose to tail, a is 0 at +X and a quarter turn at the top."""
    def at(s, a, k=1.0):
        s = min(0.996, max(0.004, s))
        r = radius * k * max(0.06, math.sin(math.pi * s ** 0.92) ** power)
        dx, dz = bend(s) if bend else (0.0, 0.0)
        return Vector((r * math.cos(a) + dx, y0 + length * s, z + r * flat * math.sin(a) + dz))
    return at


def _bag(mb, at, stops, sides, paint, jag=0.0):
    """Skins an envelope through the given stops. paint(s, j) colours a panel; jag tears the nose edge."""
    rings = []
    for i, s in enumerate(stops):
        tear = [jag * (1.0 if j % 2 else -0.6) * (1 + 0.5 * math.sin(j * 2.3)) if i == 0 else 0.0 for j in range(sides)]
        rings.append([at(s + tear[j], TAU * (j + 0.5) / sides) for j in range(sides)])
    if jag:
        # The torn mouth is hollow: its edge turns in and runs back to a dark throat.
        edge = [at(stops[0], TAU * (j + 0.5) / sides, 0.9) for j in range(sides)]
        throat = [at(stops[0] + 0.14, TAU * (j + 0.5) / sides, 0.3) for j in range(sides)]
        mb.loft([throat, edge] + rings, lambda i, j: "cloth_black" if i < 2 else paint((stops[i - 2] + stops[min(i - 1, len(stops) - 1)]) / 2, j), smooth=True)
        return
    mb.loft(rings, lambda i, j: paint((stops[i] + stops[min(i + 1, len(stops) - 1)]) / 2, j), smooth=True)


def _tri_sail(mb, head, tack, clew, belly, hq, paint):
    """Bellied triangular sail with real thickness. paint(row, column) colours the cloth."""
    head, tack, clew, belly = Vector(head), Vector(tack), Vector(clew), Vector(belly)
    rows, across = 6, _q(hq, 5, 2)
    skin = belly.normalized() * 0.06
    rings = []
    for r in range(rows + 1):
        k = max(0.02, r / rows)
        luff, leech = head.lerp(tack, k), head.lerp(clew, k)
        front = []
        for c in range(across + 1):
            u = c / across
            front.append(luff.lerp(leech, u) + belly * (math.sin(math.pi * u) * math.sin(math.pi * min(1.0, k * 0.85 + 0.05))))
        rings.append(front + [p + skin for p in reversed(front)])
    mb.loft(rings, lambda i, j: paint(i, j if j <= across else 2 * across + 1 - j))


def _ribbon(mb, start, drift, width, hq, color, wave=0.25, droop=0.5):
    """A torn strip of canvas with thickness, streaming away from start along drift."""
    start, drift, width = Vector(start), Vector(drift), Vector(width)
    steps = _q(hq, 3, 2)
    normal = drift.cross(width).normalized()
    rings = []
    for i in range(steps + 1):
        u = i / steps
        p = start + drift * u + normal * (wave * math.sin(u * 5.0)) - Vector((0, 0, droop * u * u))
        half = width * (0.5 * (1 - 0.8 * u ** 1.5))
        rings.append([p - half - normal * 0.03, p + half - normal * 0.03, p + half + normal * 0.03, p - half + normal * 0.03])
    mb.loft(rings, color)


def _slack(mb, a, b, sag, hq, r=0.05, color="rope"):
    """A loose line hanging between two points."""
    a, b = Vector(a), Vector(b)
    steps = _q(hq, 4, 2)
    points = [a.lerp(b, i / steps) - Vector((0, 0, sag * math.sin(math.pi * i / steps))) for i in range(steps + 1)]
    mb.path(points, [r] * len(points), 3, color)


def _dangle(mb, start, reach, hq, r=0.055, color="rope"):
    """A parted line swinging free below its cleat, with a curl in it so it reads as rope."""
    start, reach = Vector(start), Vector(reach)
    steps = _q(hq, 6, 3)
    points = []
    for i in range(steps + 1):
        u = i / steps
        swing = 0.42 * math.sin(u * 5.2) * (0.35 + u)
        points.append(start + Vector((reach.x * u ** 1.6, reach.y * u ** 1.6 + swing, reach.z * u)))
    mb.path(points, [r] * len(points), 3, color)


def _wheel(mb, x, y, z, radius, hq, metal="brass"):
    mb.tube((x, y - 0.22, z - 1.05), (x, y - 0.22, z + 0.1), 0.17, 0.13, sides=_q(hq, 6, 3), color="wood_dark")
    _torus_ring(mb, x, y, z, radius, 0.065, _q(hq, 14, 6), 3, "wood_red", rot_x=math.pi / 2)
    for k in range(_q(hq, 4, 2)):
        a = math.pi * k / _q(hq, 4, 2) + 0.2
        dx, dz = math.cos(a) * radius * 1.3, math.sin(a) * radius * 1.3
        mb.tube((x - dx, y, z - dz), (x + dx, y, z + dz), 0.04, sides=3, color="wood_light")
    if hq:
        mb.tube((x, y - 0.24, z), (x, y + 0.1, z), 0.13, sides=6, color=metal)


def _lantern(mb, x, y, z, size, hq, metal="brass", light="lamp"):
    """Hangs below (x, y, z)."""
    sides = _q(hq, 6, 3)
    mb.tube((x, y, z), (x, y, z - size * 0.45), size * 0.08, size * 0.5, sides=sides, color=metal)
    mb.tube((x, y, z - size * 0.45), (x, y, z - size * 1.35), size * 0.42, size * 0.36, sides=sides, color=light)
    mb.tube((x, y, z - size * 1.35), (x, y, z - size * 1.55), size * 0.46, size * 0.3, sides=sides, color=metal)


# ---- The Freedom Runner ---------------------------------------------------------------------

RUNNER_LENGTH = 15.0


def _runner_lines(t):
    """(half width, keel, deck): low amidships with a swept-up bow."""
    if t < 0.42:
        w = 1.8 * max(0.05, math.sin(math.pi / 2 * t / 0.42) ** 0.75)
    else:
        w = 1.8 * (1 - 0.42 * ((t - 0.42) / 0.58) ** 2)
    bow = max(0.0, 1 - t / 0.4) ** 2
    stern = max(0.0, (t - 0.62) / 0.38) ** 2
    return w, 0.2 + 3.1 * bow + 0.9 * stern, 2.2 + 2.3 * bow + 0.55 * stern


def _freedom_runner(mb, hq, wrecked=False):
    """Juno's smuggler: one cream cigar balloon behind a tall raked mast with two ochre sails."""
    half = RUNNER_LENGTH / 2
    lines = lambda y: _runner_lines((y + half) / RUNNER_LENGTH)
    gunwale = lambda sign, y, up=0.0: (sign * lines(y)[0] * 0.98, y, lines(y)[2] + up)

    # Hull: no two repairs came from the same timber yard.
    stations = [(-half + t * RUNNER_LENGTH, *_runner_lines(t)) for t in cosine_ts(_q(hq, 16, 7))]
    timber = ["wood_mid", "wood_light", "wood_mid", "wood_red", "wood_mid", "wood_deck", "wood_light", "wood_mid", "wood_dark"]

    def planks(i, row):
        if row == 0:
            return "wood_dark"
        if row == _q(hq, 5, 2):
            return "wood_light"
        if wrecked and (i * 5 + row * 3) % 11 == 0:
            return "cloth_black"
        return timber[(i // 2 * 4 + row * 5) % len(timber)] if hq else ("wood_mid", "wood_light", "wood_mid")[i % 3]

    shell(mb, stations, _q(hq, 6, 3), lambda r: "wood_mid", power=0.6, cell_paint=planks)
    mb.path([(0, -3.6, 0.42), (0, -5.6, 1.7), (0, -7.0, 3.3), (0, -7.7, 4.9)], [0.12, 0.16, 0.16, 0.1], _q(hq, 5, 3), "wood_dark")
    if hq:
        # Tacked-on hull patches.
        for sign, y, z, colour in ((1, -1.0, 1.35, "wood_deck"), (1, 3.6, 1.6, "faction_a"), (-1, 0.6, 1.4, "wood_deck"), (-1, -3.0, 1.9, "canvas_dark"), (1, -3.7, 2.0, "canvas_dark")):
            x = sign * lines(y)[0] * 0.95
            with mb.xf(Matrix.Translation((x, y, z)) @ Matrix.Rotation(0.12 * sign * y, 4, "X")):
                mb.box((0, 0, 0), (0.22, 1.1, 0.62), colour)

    # Rail. The wreck has lost a length of it on the port side.
    ys = _q(hq, (-6.4, -5.2, -3.8, -2.2, -0.6, 1.0, 2.6, 4.2, 5.8, 7.2), (-6.2, -3.8, 0.0, 3.6, 7.1))
    for sign in (1, -1):
        runs = [ys]
        if wrecked and sign == 1:
            runs = [ys[:4], ys[-3:]] if hq else [ys[:2], ys[-2:]]
        for run in runs:
            points = [gunwale(sign, y, 0.6) for y in run]
            if len(runs) == 2:
                # Snapped ends sag outboard into the gap.
                if run is runs[0]:
                    points.append((sign * 2.35, run[-1] + 0.9, 2.3))
                else:
                    points.insert(0, (sign * 2.2, run[0] - 0.7, 2.45))
            mb.path(points, [0.075] * len(points), _q(hq, 4, 3), "wood_red")
            for y in run if hq else run[::2]:
                mb.tube(gunwale(sign, y, -0.1), gunwale(sign, y, 0.62), 0.05, sides=3, color="wood_dark")

    # Bowsprit and mast. The mast stands ahead of the balloon and rakes forward into clear sky.
    foot, top = Vector((0, -4.1, 2.2)), Vector((0, -5.7, 13.2))
    spar = lambda k: foot.lerp(top, k)
    sprit = Vector((0, -10.2, 6.0))
    mb.tube((0, -6.4, 3.9), sprit, 0.17, 0.07, sides=_q(hq, 6, 4), color="wood_mid")
    snap = 0.3
    mast_sides = _q(hq, 8, 5)
    mb.tube(foot, spar(snap if wrecked else 1.0), 0.29, 0.25 if wrecked else 0.12, sides=mast_sides, color="wood_mid")
    # The old break, splinted and lashed with rope.
    low, high = 0.13, 0.25
    if hq:
        turns = 7
        points = [spar(low + (high - low) * i / (2 * turns)) for i in range(2 * turns + 1)]
        mb.path(points, [0.42 if i % 2 else 0.36 for i in range(2 * turns + 1)], 7, "rope")
        for a in (0.4, 2.5, 4.6):
            off = Vector((math.cos(a) * 0.31, math.sin(a) * 0.31, 0))
            mb.tube(spar(low - 0.05) + off, spar(high + 0.045) + off, 0.09, sides=4, color="wood_light")
    else:
        mb.tube(spar(low), spar(high), 0.42, sides=5, color="rope")
    if wrecked:
        for i, (a, rise) in enumerate(((0.3, 1.9), (1.7, 0.8), (2.9, 1.35), (4.2, 0.6), (5.3, 1.1))[:_q(hq, 5, 3)]):
            off = Vector((math.cos(a), math.sin(a), 0))
            root = spar(snap - 0.02) + off * 0.13
            mb.tube(root, root + off * 0.18 + Vector((0, -0.1, rise)), 0.17, 0.012, sides=4, color="cloth_black" if i % 2 else "wood_deck")
        mb.sphere(spar(snap) + Vector((0, 0, 0.05)), 0.17, _q(hq, 6, 4), _q(hq, 4, 3), "ember")
        # Rigging with nothing left to hold.
        loose = [((0, -7.3, 4.6), (0.4, 0.5, -4.6)), (gunwale(1, -3.0, 0.5), (0.8, 1.2, -4.0)), (gunwale(-1, -3.4, 0.5), (-0.8, 0.6, -3.6)), (gunwale(1, 0.4), (0.6, 1.3, -3.7))]
        for a, reach in loose if hq else loose[:3]:
            _dangle(mb, a, reach, hq)
        _slack(mb, sprit, spar(0.24), 1.7, hq, 0.055)
        _slack(mb, spar(0.27), gunwale(-1, -1.6, 0.5), 0.5, hq, 0.055)
    else:
        cloth = lambda seam: (lambda r, c: seam.get((r, c), "amber" if r == 5 else "hair_blond") if hq else ("amber" if r == 5 else "hair_blond"))
        _tri_sail(mb, spar(0.965) + Vector((0.05, 0.16, 0)), spar(0.2) + Vector((0.05, 0.4, 0)), (2.3, -0.7, 4.0), (0.75, -0.25, 0), hq, cloth({(2, 2): "canvas", (3, 2): "canvas"}))
        _tri_sail(mb, spar(0.93) + Vector((-0.05, -0.2, 0)), sprit + Vector((0, 0.35, 0.05)), (-2.1, -4.9, 4.5), (-0.7, -0.35, 0), hq, cloth({(3, 1): "canvas_dark"}))
        boom = spar(0.19)
        mb.tube(boom, (2.4, -0.6, 3.9), 0.1, 0.06, sides=_q(hq, 5, 3), color="wood_dark")
        rope(mb, spar(0.96), sprit, 0.045, hq)
        rope(mb, (2.35, -0.7, 3.9), gunwale(1, 0.4, 0.6), 0.04, hq)
        for sign in (1, -1):
            for y in _q(hq, (-3.6, -2.4), (-3.0,)):
                rope(mb, spar(0.72), gunwale(sign, y, 0.5), 0.045, hq)
        mb.tube(spar(0.985), spar(1.0) + Vector((0, 0, 0.25)), 0.17, 0.1, sides=_q(hq, 6, 4), color="brass")
        mb.plate([top + Vector((0, 0.05, 0.1)), top + Vector((0.25, 1.9, -0.25)), top + Vector((0, 0.05, -0.6))], 0.05, "faction_a")

    # One slim cigar balloon, set aft so the mast stands alone against the sky.
    bend = (lambda s: (0.0, -0.75 * (1 - s) ** 2)) if wrecked else None
    at = _bag_surface(-2.4, 12.6, 7.8, 1.42, flat=1.0, power=0.42, bend=bend)
    sides = _q(hq, 16, 9)
    stops = _q(hq, [0.004, 0.03, 0.08, 0.15, 0.24, 0.32, 0.4, 0.5, 0.61, 0.7, 0.79, 0.87, 0.93, 0.97, 0.996], [0.004, 0.06, 0.2, 0.4, 0.61, 0.8, 0.94, 0.996])
    if wrecked:
        stops = _q(hq, [0.21, 0.26, 0.33, 0.4, 0.5, 0.61, 0.7, 0.79, 0.87, 0.93, 0.97, 0.996], [0.21, 0.3, 0.4, 0.61, 0.8, 0.94, 0.996])

    def canvas(s, j):
        if wrecked:
            # Char at the tear, browning out towards the stripe in long tongues.
            if s < 0.27 + 0.05 * (j % 2):
                return "cloth_black"
            if s < 0.33 + 0.08 * ((j * 3) % 4) / 3:
                return "leather_dark"
            if s < 0.4 or (s < 0.55 and j % 6 == 0):
                return "leather"
        if 0.4 < s < 0.61:
            return "amber"
        if s < 0.05 or s > 0.95:
            return "amber"
        if hq:
            k = (int(s * 40) * 7 + j * 5) % 23
            if k in (0, 9):
                return "canvas_dark"
            if k == 4:
                return "parchment"
        return "canvas"

    _bag(mb, at, stops, sides, canvas, jag=0.045 if wrecked else 0.0)
    if wrecked:
        mb.sphere(at(0.996, 0, 0.0), 0.2, _q(hq, 6, 4), 3, "amber")
    if hq:
        # Stitched patches standing just proud of the skin.
        for s, a, w, colour in ((0.31, 0.25, 0.3, "parchment"), (0.7, -0.15, 0.32, "faction_a"), (0.78, 2.9, 0.3, "canvas_dark"), (0.35, 3.5, 0.3, "canvas_dark"), (0.52, 0.35, 0.3, "canvas")):
            if wrecked and s < 0.4:
                continue
            outline = [at(s - 0.045, a - w, 1.03), at(s + 0.04, a - w * 0.9, 1.03), at(s + 0.05, a + w, 1.03), at(s - 0.035, a + w * 0.85, 1.03)]
            mb.loft([outline, [p + Vector((-0.14 * math.cos(a), 0, -0.14 * math.sin(a))) for p in outline]], colour)
        for s in (0.24, 0.4, 0.61, 0.79):
            if wrecked and s < 0.3:
                continue
            hoop = [at(s, TAU * k / 16 + TAU / 32, 1.015) for k in range(17)]
            mb.path(hoop, [0.05] * 17, 3, "rope")
    if wrecked:
        # The burned nose: bare hoops and battens, with the canvas blowing off them.
        for k in range(_q(hq, 7, 4)):
            a = TAU * k / _q(hq, 7, 4) + 0.3
            reach = (0.03, 0.09, 0.04, 0.13, 0.03, 0.07, 0.11)[k]
            stretch = [reach + (0.24 - reach) * i / _q(hq, 4, 2) for i in range(_q(hq, 5, 3))]
            mb.path([at(s, a, 0.96) for s in stretch], [0.055] * len(stretch), 3, "cloth_black")
        for s in _q(hq, (0.06, 0.14), (0.1,)):
            n = _q(hq, 12, 7)
            mb.path([at(s, TAU * k / n, 0.96) for k in range(n + 1)], [0.05] * (n + 1), 3, "cloth_black")
        for k in range(_q(hq, 9, 5)):
            a = TAU * k / _q(hq, 9, 5) + 0.5
            out = Vector((math.cos(a), 0, math.sin(a)))
            across = Vector((-math.sin(a), 0, math.cos(a)))
            _ribbon(mb, at(0.2, a, 1.0), out * 0.95 + Vector((0, 1.5 + 0.5 * (k % 3), 0)), across * 0.6, hq, ("canvas_dark", "leather_dark", "canvas")[k % 3], wave=0.15, droop=0.5)
        if hq:
            for a in (0.9, 2.4, 4.4):
                mb.sphere(at(0.215, a, 1.0), 0.1, 5, 3, "ember")

    # Suspension lines and the burner pipe.
    for i, y in enumerate(_q(hq, (-0.6, 1.4, 3.4, 5.4, 6.9), (-0.2, 3.2, 6.4))):
        for sign in (1, -1):
            if wrecked and sign == 1 and i == 0:
                continue
            rope(mb, gunwale(sign, y, 0.55), at((y + 2.4) / 12.6, -0.45 if sign == 1 else math.pi + 0.45), 0.05, hq)
    mb.tube((0, 2.0, 2.2), (0, 2.0, 3.1), 0.42, 0.3, sides=_q(hq, 8, 5), color="iron")
    mb.tube((0, 2.0, 3.1), (0, 2.0, 6.6), 0.12, sides=_q(hq, 6, 3), color="rust")

    # Open stern: the wheel, and one lantern on its hook.
    _wheel(mb, 0, 5.1, 3.65, 0.62, hq)
    mb.path([(0, 7.2, 2.6), (0, 7.6, 3.9), (0, 7.95, 4.6), (0, 8.4, 4.65)], [0.09, 0.08, 0.07, 0.05], _q(hq, 5, 3), "wood_dark")
    _lantern(mb, 0, 8.4, 4.65, 0.62, hq)
    mb.plate([(0, 7.0, 2.2), (0, 8.5, 2.4), (0, 8.7, 0.5), (0, 6.8, 0.6)], 0.12, "wood_red")
    if hq:
        for x, y, size, colour in ((-0.75, 0.1, 0.8, "wood_light"), (0.55, -0.3, 0.7, "wood_red"), (0.6, 3.3, 0.7, "wood_deck")):
            mb.box((x, y, 2.2 + size / 2), (size, size, size), colour)
            mb.box((x, y, 2.2 + size / 2), (size * 1.06, size * 0.16, size * 1.04), "wood_dark")

    for sign, label in ((1, "L"), (-1, "R")):
        nacelle(mb, sign * 2.75, 5.2, 1.7, 1.0, 0.45, hq, label, root_x=sign * 1.2)
    broadside(mb, (-1.8, 2.0), 1.6, lambda y: lines(y)[0], 0.75, 0.1, hq, color="brass")
    base_sockets(mb, 1.8, 2.2, 7.8, 5.0, 3.2)
    mb.socket("envelope_centre", (0, 3.9, 7.8))
    mb.socket("lift_core", (0, 0, 1.3))
    mb.socket("rescue_point", (0, 0, 2.9))


def freedom_runner(mb, hq):
    _freedom_runner(mb, hq)


def freedom_runner_wrecked(mb, hq):
    _freedom_runner(mb, hq, wrecked=True)


# ---- The Weather Eye ------------------------------------------------------------------------

EYE_LENGTH = 10.6
EYE_BOW = -5.2


def _eye_lines(t):
    """(half width, keel, deck): a round-bellied skiff, blunt at the eye and drawn out fine at the stern."""
    if t < 0.45:
        w = 0.62 + 0.93 * math.sin(math.pi / 2 * t / 0.45)
    else:
        w = 1.55 * max(0.07, math.cos(math.pi / 2 * (t - 0.45) / 0.55) ** 0.62)
    bow = max(0.0, 1 - t / 0.45) ** 2
    stern = max(0.0, (t - 0.45) / 0.55) ** 2.3
    return w, 0.1 + 1.35 * bow + 2.6 * stern, 2.1 + 0.4 * bow + 1.6 * stern


def _eye_ball(mb, centre, radius, hq, wrecked):
    """The observation eye: a glass ball looking forward out of a brass ring."""
    place = Matrix.Translation(centre) @ Matrix.Rotation(math.pi / 2, 4, "X")
    sides = _q(hq, 16, 8 if wrecked else 10)
    angles = _q(hq, (174, 140, 105, 80, 62, 45, 27, 14, 1), (172, 90, 62, 27, 1))

    def glass(i, j):
        mid = (angles[i] + angles[i + 1]) / 2
        if wrecked:
            if mid < 27:
                return "wind"
            if mid < 62:
                return "cloth_black" if j % 6 == 1 else "storm"
            return "storm_dark"
        # Dark glass with a clear light in it. A dark pupil on a pale eye looks like a cartoon.
        if mid < 27:
            return "wind"
        return "gem_blue" if mid < 62 else "navy"

    with mb.xf(place):
        mb.lathe([(radius * math.sin(math.radians(a)), radius * math.cos(math.radians(a))) for a in angles], sides, glass)
        front = lambda deg, a, k=1.01: (radius * k * math.sin(math.radians(deg)) * math.cos(a), radius * k * math.sin(math.radians(deg)) * math.sin(a), radius * k * math.cos(math.radians(deg)))
        if wrecked:
            for k in range(_q(hq, 5, 2)):
                a = TAU * k / _q(hq, 5, 2) + 0.5
                mb.path([front(14, a), front(34, a + 0.3), front(50, a - 0.05), front(74, a + 0.22)], [0.015, 0.035, 0.03, 0.012], 3, "cloud")
        else:
            mb.sphere(front(33, 2.2, 1.0), (0.2, 0.2, 0.07), _q(hq, 7, 4), _q(hq, 4, 3), "cloud")
        metal = "gold_dark" if wrecked else "brass"
        ring_sides = _q(hq, 20, 10 if wrecked else 12)
        _torus_ring(mb, 0, 0, 0.12, radius * _q(hq, 1.13, 1.07), 0.2, ring_sides, _q(hq, 5, 3), metal)
        if hq and not wrecked:
            for k in range(8):
                a = TAU * k / 8 + 0.2
                mb.sphere((radius * 1.15 * math.cos(a), radius * 1.15 * math.sin(a), 0.33), 0.075, 5, 3, "gold")


def _storm_horn(mb, base, hq, metal):
    """Big brass horn whose bell opens at the sky."""
    sides = _q(hq, 14, 6)
    profile = _q(hq, [(0.1, 0), (0.13, 0.9), (0.2, 1.7), (0.34, 2.25), (0.58, 2.65), (0.9, 2.9), (0.84, 2.93), (0.45, 2.6), (0.06, 2.1)], [(0.11, 0), (0.18, 1.6), (0.4, 2.35), (0.9, 2.9), (0.06, 2.4)])
    inner = _q(hq, 6, 3)
    with mb.xf(Matrix.Translation(base) @ Matrix.Rotation(-0.3, 4, "X")):
        mb.lathe(profile, sides, lambda i, j: "wood_dark" if i >= inner else metal)
        if hq:
            for z, r in ((0.5, 0.17), (1.35, 0.21)):
                mb.tube((0, 0, z - 0.06), (0, 0, z + 0.06), r, sides=8, color="gold_dark" if metal == "brass" else "iron")
    mb.box((base[0], base[1], base[2] + 0.1), (0.5, 0.5, 0.5), "wood_dark")


def _wind_vane(mb, place, hq, metal):
    with mb.xf(place):
        mb.tube((0, -1.35, 0), (0, 1.3, 0), 0.06, sides=_q(hq, 5, 3), color=metal)
        mb.plate([(0, -2.1, 0), (0, -1.25, 0.42), (0, -1.25, -0.42)], 0.1, metal)
        mb.plate([(0, 0.7, 0), (0, 1.1, 0.55), (0, 2.0, 0.62), (0, 1.65, 0), (0, 2.0, -0.62), (0, 1.1, -0.55)], 0.08, metal)


def _wind_cups(mb, place, hq, metal, keep=(0, 1, 2, 3)):
    reach = 1.2
    profile = _q(hq, [(0.03, -0.32), (0.29, -0.24), (0.4, 0.0), (0.32, 0.0), (0.03, -0.2)], [(0.03, -0.32), (0.4, 0.0), (0.03, -0.1)])
    with mb.xf(place):
        mb.tube((0, 0, -0.16), (0, 0, 0.16), 0.17, sides=_q(hq, 8, 5), color=metal)
        if len(keep) == 4:
            _torus_ring(mb, 0, 0, 0, 0.72, 0.045, _q(hq, 16, 8), 3, metal)
        for k in keep:
            with mb.xf(Matrix.Rotation(TAU * k / 4 + 0.5, 4, "Z")):
                mb.tube((0, 0, 0), (reach, 0, 0), 0.05, sides=3, color=metal)
                with mb.xf(Matrix.Translation((reach + 0.2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                    mb.lathe(profile, _q(hq, 8, 5), metal)


def _weather_eye(mb, hq, wrecked=False):
    """Lyra's mother's survey ship: a glass eye at the bow and wind instruments above a slate balloon."""
    lines = lambda y: _eye_lines((y - EYE_BOW) / EYE_LENGTH)
    metal = "gold_dark" if wrecked else "brass"
    hinge = Matrix.Translation((0, 0.1, 2.1))
    # The wreck is broken-backed: bow and stern both hang from the gunwales amidships.
    fore = hinge @ Matrix.Rotation(0.34, 4, "X") @ Matrix.Rotation(0.06, 4, "Y") @ hinge.inverted() if wrecked else Matrix.Identity(4)
    aft = hinge @ Matrix.Rotation(-0.31, 4, "X") @ Matrix.Rotation(-0.1, 4, "Z") @ Matrix.Rotation(-0.1, 4, "Y") @ hinge.inverted() if wrecked else Matrix.Identity(4)
    gunwale = lambda sign, y, up=0.0: Vector((sign * lines(y)[0] * 0.98, y, lines(y)[2] + up))

    rows = _q(hq, 6, 3)
    if wrecked:
        rowed = ("leather_dark", "wood_dark", "canvas_dark", "wood_mid", "canvas_dark", "wood_dark") if hq else ("wood_dark", "canvas_dark", "wood_mid")
    else:
        rowed = ("wood_mid", "wood_light", "parchment", "parchment", "wood_deck", "cloth_blue") if hq else ("wood_mid", "parchment", "parchment")
    deck = "wood_dark" if wrecked else "wood_light"

    def half_hull(t0, t1, count, broken):
        stations = []
        for i in range(count + 1):
            t = t0 + (t1 - t0) * i / count
            stations.append((EYE_BOW + t * EYE_LENGTH, *_eye_lines(t)))
        shell(mb, stations, rows, lambda r: rowed[r], power=0.62, deck_color=deck)
        if broken is not None:
            # Dark hold behind the break, ringed by splintered plank ends.
            y, w, keel, top = stations[broken]
            out = -1 if broken == 0 else 1
            shell(mb, [(y - out * 0.1, w * 0.9, keel + 0.12, top - 0.1), (y + out * 0.04, w * 0.9, keel + 0.12, top - 0.1)], rows, lambda r: "cloth_black", power=0.62, deck_color="cloth_black")
            count = _q(hq, 8, 4)
            for k in range(count):
                phi = (k / (count - 1) - 0.5) * math.pi
                x = w * math.copysign(abs(math.sin(phi)) ** 0.62, phi) * 0.95
                z = keel + (top - keel) * (1 - math.cos(phi)) + 0.05
                reach = 0.45 + 0.4 * ((k * 5) % 4) / 3
                mb.tube((x, y - out * 0.2, z), (x * 0.97, y + out * reach, z - 0.05), 0.16, 0.02, sides=3, color=("wood_deck", "wood_mid")[k % 2])

    if wrecked:
        with mb.xf(fore):
            half_hull(0.0, 0.39, _q(hq, 5, 3), -1)
        with mb.xf(aft):
            half_hull(0.6, 1.0, _q(hq, 6, 3), 0)
        # Ribs bared across the gap, held together by what is left of the gunwales.
        for y in _q(hq, (-0.55, 0.1, 0.75), (-0.45, 0.6)):
            w, keel, top = lines(y)
            n = _q(hq, 8, 4)
            rib = []
            for k in range(n + 1):
                phi = (k / n - 0.5) * math.pi
                rib.append((w * 0.95 * math.copysign(abs(math.sin(phi)) ** 0.62, phi), y, keel + 0.35 + (top - keel - 0.35) * (1 - math.cos(phi))))
            mb.path(rib, [0.11] * len(rib), 3, "wood_deck")
        for sign in (1, -1):
            mb.path([fore @ gunwale(sign, -1.6), gunwale(sign, 0.1, 0.05), aft @ gunwale(sign, 1.7)], [0.12, 0.09, 0.12], 3, "wood_mid")
        mb.box((0, 0.1, 2.05), (3.0, 0.5, 0.2), "wood_mid")
    else:
        half_hull(0.0, 1.0, _q(hq, 16, 8), None)

    # Brass-capped gunwale in one clean sweep.
    ys = _q(hq, (-5.0, -4.0, -2.8, -1.5, 0.0, 1.4, 2.6, 3.7, 4.6, 5.3), (-5.0, -3.0, 0.0, 2.8, 5.2))
    for sign in (1, -1):
        for part, run in ((fore, [y for y in ys if y < -1.2]), (aft, [y for y in ys if y > 1.2])) if wrecked else ((fore, ys),):
            with mb.xf(part):
                mb.path([gunwale(sign, y, 0.05) for y in run], [0.09] * len(run), _q(hq, 4, 3), metal)
                if hq:
                    top = [y for y in run if -4.5 < y < 4.0]
                    if wrecked and sign == 1:
                        top = top[1:]
                    if len(top) > 1:
                        mb.path([gunwale(sign, y, 0.62) for y in top], [0.05] * len(top), 3, "wood_mid" if wrecked else "wood_deck")
                    for y in top:
                        mb.tube(gunwale(sign, y), gunwale(sign, y, 0.64), 0.045, sides=3, color="wood_dark" if wrecked else "wood_deck")

    with mb.xf(fore):
        _eye_ball(mb, (0, -5.95, 2.15), 1.08, hq, wrecked)
        for sign in (1, -1):
            mb.tube((sign * 1.2, -5.75, 2.15), (sign * 0.95, -4.1, 1.9), 0.09, sides=_q(hq, 5, 3), color=metal)

    with mb.xf(aft):
        _wheel(mb, -0.25, 2.7, 3.2, 0.52, hq, metal)
        _storm_horn(mb, (0.5, 3.35, 2.35), hq, metal)
        # Drawn-out sternpost curling over to carry the lantern.
        curl = _q(hq, [(0, 5.0, 3.1), (0, 5.7, 4.2), (0, 6.2, 5.2), (0, 6.75, 5.6), (0, 7.2, 5.35), (0, 7.2, 5.0)], [(0, 5.0, 3.1), (0, 6.1, 5.1), (0, 6.9, 5.5), (0, 7.2, 5.0)])
        mb.path(curl, [0.2, 0.15, 0.12, 0.1, 0.08, 0.05] if hq else [0.2, 0.13, 0.1, 0.05], _q(hq, 6, 4), "wood_mid" if wrecked else "parchment")
        _lantern(mb, 0, 7.2, 5.02, 0.6, hq, "iron" if wrecked else "brass", "storm_dark" if wrecked else "lamp")
        mb.plate([(0, 4.2, 1.7), (0, 6.3, 2.5), (0, 6.5, 0.4), (0, 5.3, 0.1)] if not wrecked else [(0, 4.2, 1.7), (0, 5.6, 2.2), (0, 5.1, 1.2), (0, 5.5, 0.5), (0, 4.9, 0.4)], 0.1, "storm" if wrecked else "cloth_blue")
        for sign, label in ((1, "L"), (-1, "R")):
            nacelle(mb, sign * 2.25, 2.9, 1.5, 0.85, 0.36, hq, label, root_x=sign * 0.9, color="iron" if wrecked else "brass", pylon_color="wood_dark" if wrecked else "iron")

    if not wrecked:
        at = _bag_surface(-4.0, 8.4, 6.9, 2.75, flat=0.76, power=0.6)
        stops = _q(hq, [0.004, 0.025, 0.07, 0.14, 0.23, 0.34, 0.46, 0.58, 0.69, 0.79, 0.87, 0.93, 0.975, 0.996], [0.004, 0.05, 0.18, 0.36, 0.56, 0.76, 0.92, 0.996])
        _bag(mb, at, stops, _q(hq, 18, 10), lambda s, j: "iron_light" if hq and j % 6 == 0 else "storm")
        # One cream ribbon of wind winding from nose to tail.
        steps, turns = _q(hq, 44, 19), 2.2
        rings = []
        for i in range(steps + 1):
            u = i / steps
            s = 0.02 + 0.95 * u
            a = TAU * turns * u + 0.9
            wide = 0.05 * min(1.0, 0.3 + 4 * u, 0.3 + 4 * (1 - u))
            lift = _q(hq, 1.035, 1.075)
            rings.append([at(s - wide, a, 0.93), at(s + wide, a, 0.93), at(s + wide, a, lift), at(s - wide, a, lift)])
        mb.loft(rings, "canvas")
        for sign in (1, -1):
            for y in _q(hq, (-2.6, -0.9, 0.9, 2.6), (-2.2, 2.2)):
                rope(mb, gunwale(sign, y, 0.05), at((y + 4.0) / 8.4, -0.5 if sign == 1 else math.pi + 0.5), 0.045, hq)
        mb.tube((0, 0.1, 2.0), (0, 0.1, 12.35), 0.2, 0.11, sides=_q(hq, 8, 5), color="wood_deck")
        mb.tube((0, 0.1, 8.8), (0, 0.1, 9.15), 0.6, 0.32, sides=_q(hq, 10, 6), color="brass")
        if hq:
            for k in range(4):
                a = TAU * (k + 0.5) / 4
                rope(mb, (0, 0.1, 10.9), (1.5 * math.cos(a), 0.1 + 1.9 * math.sin(a), 8.62), 0.03, hq)
            for z in (4.0, 9.9):
                mb.tube((0, 0.1, z), (0, 0.1, z + 0.14), 0.24, sides=8, color="brass")
        _wind_cups(mb, Matrix.Translation((0, 0.1, 11.2)), hq, "brass")
        _wind_vane(mb, Matrix.Translation((0, 0.1, 12.15)) @ Matrix.Rotation(0.3, 4, "Z"), hq, "brass")
        if hq:
            mb.box((-0.65, -2.2, 2.55), (0.7, 0.9, 0.8), "wood_mid")
            mb.box((-0.65, -2.2, 3.0), (0.8, 1.0, 0.08), "parchment")
            mb.sphere((0.55, -2.4, 2.75), 0.3, 8, 6, "cloth_blue")
            mb.tube((0.55, -2.4, 2.15), (0.55, -2.4, 2.5), 0.16, sides=5, color="brass")
    else:
        # The envelope is a buckled cage with the canvas streaming off it.
        cage = _bag_surface(-3.7, 8.0, 5.9, 2.5, flat=0.78, power=0.6, bend=lambda s: (0.45 * math.sin(3 * s), -0.9 * (1 - s) ** 2 - 1.2 * max(0.0, s - 0.6)))

        def at(s, a, k=1.0):
            # The back of the frame has caved in behind the spar.
            p = cage(s, a, k)
            p.z -= 1.9 * max(0.0, math.sin(a)) * math.exp(-((s - 0.7) / 0.15) ** 2)
            return p

        # Hoops: (station, how much of the circle is left, where it starts).
        n = _q(hq, 12, 7)
        for s, left, a0 in _q(hq, ((0.12, 1.0, 0.0), (0.38, 1.0, 0.0), (0.66, 0.7, 2.4), (0.88, 1.0, 0.0)), ((0.2, 1.0, 0.0), (0.52, 0.75, 2.4), (0.84, 1.0, 0.0))):
            m = round(n * left)
            mb.path([at(s, a0 + TAU * k / n) for k in range(m + 1)], [0.1] * (m + 1), 3, "wood_mid")
        count = _q(hq, 7, 4)
        for k in range(count):
            a = TAU * (k + 0.25) / count
            span = [0.02 + ((0.96, 0.7, 0.96, 0.55, 0.96, 0.96, 0.62, 0.96)[k]) * i / _q(hq, 6, 3) for i in range(_q(hq, 7, 4))]
            mb.path([at(s, a) for s in span], [0.07] * len(span), 3, "wood_mid")
        # Panels that still cling along the back.
        for s0, s1, a0, a1, colour in ((0.3, 0.55, 1.0, 1.9, "storm"), (0.52, 0.78, 1.7, 2.6, "cloth_blue"), (0.1, 0.33, 0.5, 1.2, "canvas")):
            m = _q(hq, 4, 1)
            rings = []
            for i in range(m + 1):
                u = i / m
                s = s0 + (s1 - s0) * u
                bite = 0.16 * (i % 2) if hq else 0.0
                rings.append([at(s, a0 + bite, 1.0), at(s, (a0 + a1) / 2, 1.0), at(s, a1 - bite, 1.0), at(s, a1 - bite, 0.96), at(s, (a0 + a1) / 2, 0.96), at(s, a0 + bite, 0.96)])
            mb.loft(rings, colour)
        total = _q(hq, 21, 9)
        for k in range(total):
            s = _q(hq, (0.12, 0.38, 0.66, 0.88), (0.2, 0.52, 0.84))[k % _q(hq, 4, 3)]
            a = TAU * k * 0.382 + 0.2
            out = Vector((math.cos(a), 0, math.sin(a)))
            across = Vector((-math.sin(a), 0.25, math.cos(a)))
            long = 1.7 + 1.1 * ((k * 3) % 4) / 3
            _ribbon(mb, at(s, a), out * 0.45 + Vector((0.25, long, -0.35)), across * _q(hq, 0.7, 0.8), hq, ("storm", "canvas_dark", "cloth_blue", "storm", "canvas")[k % 5], wave=0.22, droop=0.7 + 0.25 * (k % 3))
        for sign, y, part in ((1, -2.6, fore), (-1, -2.6, fore), (1, 2.6, aft), (-1, 2.4, aft), (-1, -1.5, fore)):
            rope(mb, part @ gunwale(sign, y, 0.05), at((y + 3.7) / 8.0, -0.6 if sign == 1 else math.pi + 0.6), 0.05, hq)
        for a, reach in (((1.4, -0.4, 2.0), (0.5, 0.8, -4.2)), ((-1.3, 0.8, 2.0), (-0.3, 1.0, -3.4)), ((0.8, -4.0, 1.0), (0.4, 0.5, -3.2)))[:_q(hq, 3, 2)]:
            _dangle(mb, a, reach, hq)
        # The spar has folded over; its vane hangs from the end.
        mb.path([(0, 0.1, 2.0), (0.05, 0.1, 6.0), (0.25, 0.15, 9.1), (0.9, 0.35, 10.3), (2.6, 0.8, 11.0)], [0.2, 0.18, 0.16, 0.14, 0.09], _q(hq, 7, 4), "wood_mid")
        mb.tube((0.3, 0.1, 9.0), (-0.05, 0.05, 10.1), 0.12, 0.015, sides=4, color="wood_deck")
        _wind_cups(mb, Matrix.Translation((1.7, 0.55, 10.65)) @ Matrix.Rotation(-0.9, 4, "Y"), hq, "gold_dark", keep=_q(hq, (0, 1, 2), (0, 2)))
        _wind_vane(mb, Matrix.Translation((2.6, 0.8, 10.75)) @ Matrix.Rotation(-0.85, 4, "X"), hq, "gold_dark")

    broadside(mb, (-1.6, 1.8), 1.35 if wrecked else 1.6, lambda y: lines(y)[0], 0.5, 0.075, hq, color=metal)
    base_sockets(mb, 1.55, 2.1, 5.9 if wrecked else 6.9, 3.6, 3.2)
    mb.socket("lift_core", (0, 0, 1.2))
    mb.socket("rescue_point", (0, 0, 2.8))


def weather_eye(mb, hq):
    _weather_eye(mb, hq)


def weather_eye_wrecked(mb, hq):
    _weather_eye(mb, hq, wrecked=True)


LYRA_SHIPS = {
    "SM_Ship_FreedomRunner": freedom_runner,
    "SM_Ship_FreedomRunnerWrecked": freedom_runner_wrecked,
    "SM_Ship_WeatherEye": weather_eye,
    "SM_Ship_WeatherEyeWrecked": weather_eye_wrecked,
}

LYRA_SHIP_FACTIONS = {
    "SM_Ship_FreedomRunner": "Crimson",
    "SM_Ship_FreedomRunnerWrecked": "Crimson",
    "SM_Ship_WeatherEye": "Nomad",
    "SM_Ship_WeatherEyeWrecked": "Nomad",
}
