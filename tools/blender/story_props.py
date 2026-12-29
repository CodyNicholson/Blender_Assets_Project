"""Shattered Skies props: boss hardware, ammo, story items and signature weapons.

Held weapons stand on the pommel with their length along +Z and publish grip / trail_tip / muzzle
sockets, the same way the base kit's cutlass and flintlock do, so they attach with no extra code.
"""
import math
import random

from mathutils import Matrix, Vector


def _q(hq, high, low):
    return high if hq else low


def _x_axis():
    """Local lathe Z becomes world X."""
    return Matrix.Rotation(math.pi / 2, 4, "Y")


def _y_axis():
    """Local lathe Z becomes world -Y, the forward direction of ship-mounted hardware."""
    return Matrix.Rotation(math.pi / 2, 4, "X")


# ---- Ship hardware --------------------------------------------------------------------------

def harpoon_winch(mb, hq):
    """Krag's signature weapon, unlocked as a module after Act I. Fires along -Y."""
    sides = _q(hq, 10, 5)
    mb.box((0, 0.2, 0.25), (1.5, 2.0, 0.5), "iron", top_scale=0.86)
    with mb.xf(Matrix.Translation((-0.6, 0.45, 0.85)) @ _x_axis()):
        mb.lathe([(0.45, 0.0), (0.45, 0.14), (0.28, 0.14), (0.28, 1.06), (0.45, 1.06), (0.45, 1.2)], sides, lambda i, _j: "rope" if i == 2 else "iron_light", smooth=False)
    mb.path([(0, 0.0, 0.9), (0, -0.7, 1.0), (0, -1.5, 1.06), (0, -1.53, 1.06), (0, -1.75, 1.06)], [0.2, 0.18, 0.13, 0.2, 0.2], _q(hq, 8, 4), "rust_dark")
    mb.tube((0, -1.7, 1.06), (0, -2.35, 1.07), 0.06, 0.012, sides=_q(hq, 5, 3), color="iron_light")
    if hq:
        for sign in (1, -1):
            mb.plate([(sign * 0.05, -2.05, 1.07), (sign * 0.36, -1.75, 1.18), (sign * 0.34, -1.75, 0.94)], 0.05, "iron_light")
            mb.box((sign * 0.55, 0.45, 0.65), (0.1, 0.6, 0.45), "rust")
        mb.tube((-0.72, 1.0, 0.45), (-0.95, 1.3, 1.2), 0.035, sides=4, color="iron")
        mb.sphere((-0.95, 1.3, 1.25), 0.07, 6, 3, "gem_red")
    mb.socket("muzzle", (0, -1.75, 1.06))
    mb.socket("rope", (0, 0.45, 1.3))


def harpoon(mb, hq):
    """The tethered projectile. Length along +Z so it can fly straight; rope ties to the tail."""
    mb.tube((0, 0, 0.0), (0, 0, 1.3), 0.03, 0.03, sides=_q(hq, 6, 4), color="iron")
    mb.tube((0, 0, 1.3), (0, 0, 1.75), 0.08, 0.008, sides=_q(hq, 6, 3), color="iron_light")
    for i in range(_q(hq, 3, 2)):
        with mb.xf(Matrix.Rotation(2 * math.pi * i / _q(hq, 3, 2), 4, "Z")):
            mb.plate([(0.02, 0, 1.5), (0.2, 0, 1.2), (0.02, 0, 1.3)], 0.025, "iron_light")
    if hq:
        with mb.xf(Matrix.Translation((0, 0, 0.1))):
            mb.lathe([(0.05, 0.0), (0.05, 0.1)], 6, "brass", smooth=False)
    mb.socket("rope", (0, 0, 0.0))
    mb.socket("tip", (0, 0, 1.75))


def krag_anchor(mb, hq):
    """The iron anchors Krag bolts onto enemy hulls to drag them into the Undertow."""
    h = 2.3
    mb.tube((0, 0, 0.2), (0, 0, h), 0.11, 0.09, sides=_q(hq, 6, 4), color="iron")
    mb.tube((-0.65, 0, h - 0.42), (0.65, 0, h - 0.42), 0.055, sides=_q(hq, 5, 3), color="rust_dark")
    with mb.xf(Matrix.Translation((0, 0, h + 0.11)) @ _y_axis()):
        mb.lathe([(0.17, -0.04), (0.17, 0.04)], _q(hq, 8, 4), "iron_light", smooth=False)
    arc = [(-1.05, 0, 0.62), (-0.82, 0, 0.26), (-0.42, 0, 0.05), (0, 0, 0.02), (0.42, 0, 0.05), (0.82, 0, 0.26), (1.05, 0, 0.62)]
    mb.path(arc, [0.012, 0.11, 0.14, 0.16, 0.14, 0.11, 0.012], _q(hq, 5, 3), "iron")
    if hq:
        for sign in (1, -1):
            mb.plate([(sign * 1.05, 0, 0.74), (sign * 0.74, 0, 0.22), (sign * 1.28, 0, 0.3)], 0.05, "iron_light")
    mb.socket("rope", (0, 0, h + 0.15))
    mb.socket("hook", (0, 0, 0.04))


def afterburner_turbine(mb, hq):
    """The Mirage's module. Exhaust at +Y; put the plume VFX at the 'exhaust' socket."""
    z = 0.78
    rim = _q(hq, 12, 6)
    with mb.xf(Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X")):
        mb.lathe([(0.3, -1.3), (0.7, -0.85), (0.78, 0.0), (0.66, 0.9), (0.6, 1.25)], rim, "iron_light", smooth=hq)
        mb.lathe([(0.47, 1.26), (0.47, 1.3)], rim, "plasma", smooth=False)
        if hq:
            mb.lathe([(0.8, -0.2), (0.8, 0.14)], rim, "brass", smooth=False, caps=(False, False))
    if hq:
        for i in range(8):
            with mb.xf(Matrix.Translation((0, -1.32, z)) @ Matrix.Rotation(2 * math.pi * i / 8, 4, "Y")):
                mb.plate([(0.04, 0, 0.0), (0.55, 0.06, 0.1), (0.55, 0.06, -0.1)], 0.02, "brass")
    mb.socket("exhaust", (0, 1.32, z))
    mb.socket("intake", (0, -1.32, z))


def deck_mortar(mb, hq):
    """Act III siege weapon. Lobs along -Y at about 60 degrees."""
    with mb.xf(Matrix.Translation((0, 0, 0))):
        mb.lathe([(0.82, 0.0), (0.82, 0.22), (0.58, 0.34)], _q(hq, 12, 6), "wood_dark", smooth=False)
    mb.path([(0, 0.26, 0.42), (0, 0.05, 0.75), (0, -0.25, 1.2), (0, -0.27, 1.23), (0, -0.33, 1.34)], [0.42, 0.5, 0.37, 0.48, 0.48], _q(hq, 10, 5), "iron")
    if hq:
        for sign in (1, -1):
            mb.box((sign * 0.46, 0.0, 0.58), (0.14, 0.72, 0.65), "iron_light")
        with mb.xf(Matrix.Translation((0, -0.33, 1.34))):
            mb.sphere((0, 0.05, 0.0), 0.31, 6, 2, "abyss", smooth=False)
    mb.socket("muzzle", (0, -0.34, 1.36))


def siege_cannon(mb, hq):
    """Enormous fixed gun on a slewing ring. Turned on the Sovereign Gale in the Act IV gauntlet."""
    sides = _q(hq, 12, 6)
    mb.lathe([(1.2, 0.0), (1.2, 0.26), (0.9, 0.42)], sides, "gold_dark", smooth=False)
    mb.box((0, 0.2, 0.75), (1.4, 2.2, 0.7), "faction_a", top_scale=0.84)
    mb.path([(0, 1.25, 1.1), (0, 0.2, 1.12), (0, -2.6, 1.22), (0, -2.65, 1.22), (0, -3.1, 1.24)], [0.5, 0.48, 0.28, 0.4, 0.4], _q(hq, 10, 5), "iron")
    if hq:
        for y in (-0.5, -1.4):
            with mb.xf(Matrix.Translation((0, y, 1.15 + (y + 0.5) * -0.03)) @ _y_axis()):
                mb.lathe([(0.44 - 0.04 * abs(y), -0.08), (0.44 - 0.04 * abs(y), 0.08)], 10, "gold_dark", smooth=False)
    mb.socket("muzzle", (0, -3.1, 1.24))
    mb.socket("pivot", (0, 0, 0.42))


def flak_gun(mb, hq):
    """Rook's heavy flak, a quad-barrel swivel for clearing Assault Gliders."""
    mb.lathe([(0.48, 0.0), (0.42, 0.14), (0.14, 0.2), (0.12, 0.7)], _q(hq, 10, 5), "iron", smooth=False)
    mb.box((0, -0.05, 0.86), (0.72, 0.8, 0.36), "faction_a")
    for sx in (-0.17, 0.17):
        for sz in _q(hq, (-0.09, 0.09), (0.0,)):
            mb.tube((sx, -0.4, 0.86 + sz), (sx, -1.2, 0.9 + sz), 0.05, 0.04, sides=_q(hq, 6, 3), color="iron_light")
    if hq:
        mb.box((0, 0.42, 0.72), (0.5, 0.08, 0.55), "steel")
        for sign in (1, -1):
            mb.tube((sign * 0.1, 0.28, 0.82), (sign * 0.22, 0.42, 0.95), 0.03, sides=4, color="leather_dark")
    mb.socket("muzzle", (0, -1.22, 0.9))
    mb.socket("gunner", (0, 0.5, 0.0))


def missile(mb, hq):
    """Armada frigate missile. Flies nose-first along +Z, thruster VFX at 'exhaust'."""
    sides = _q(hq, 8, 4)
    profile = [(0.09, 0.0), (0.12, 0.1), (0.12, 0.85), (0.08, 1.05), (0.01, 1.3)] if hq else [(0.11, 0.0), (0.11, 0.85), (0.01, 1.3)]
    mb.lathe(profile, sides, lambda i, _j: "gold" if i >= len(profile) - 3 else "enamel", smooth=False)
    for i in range(_q(hq, 4, 3)):
        with mb.xf(Matrix.Rotation(2 * math.pi * i / _q(hq, 4, 3), 4, "Z")):
            mb.plate([(0.1, 0, 0.3), (0.3, 0, 0.0), (0.3, 0, -0.06), (0.1, 0, 0.1)], 0.015, "faction_a")
    mb.socket("exhaust", (0, 0, -0.06))
    mb.socket("tip", (0, 0, 1.3))


def skull_torpedo(mb, hq):
    """The Bone Revenant's torpedo: an all-black hull painted with white skulls, to match the bone-and-abyss ship that
    fires it. Same length and layout as the missile (flies nose-first along +Z, thruster VFX at 'exhaust')."""
    sides = _q(hq, 10, 6)
    r = 0.15
    profile = [(0.07, 0.0), (0.12, 0.08), (r, 0.22), (r, 0.92), (0.12, 1.12), (0.06, 1.24), (0.01, 1.3)] if hq \
        else [(0.08, 0.0), (r, 0.2), (r, 0.95), (0.01, 1.3)]
    mb.lathe(profile, sides, "eye_dark", smooth=False)
    fins = _q(hq, 4, 3)
    for i in range(fins):
        with mb.xf(Matrix.Rotation(2 * math.pi * (i + 0.5) / fins, 4, "Z")):
            mb.plate([(0.12, 0, 0.36), (0.32, 0, 0.02), (0.32, 0, -0.04), (0.1, 0, 0.1)], 0.015, "eye_dark")
    # Big white skulls around the hull, each facing out: cranium, black eye sockets (and nose on HQ), square jaw.
    # Three or more, so one always shows whichever way the torpedo rolls in flight.
    skulls = _q(hq, 4, 3)
    z = 0.62
    for i in range(skulls):
        with mb.xf(Matrix.Rotation(2 * math.pi * i / skulls, 4, "Z")):
            mb.sphere((r - 0.01, 0, z + 0.03), (0.045, 0.1, 0.095), _q(hq, 7, 4), _q(hq, 4, 3), "cloth_white", smooth=False)
            mb.box((r + 0.004, 0, z - 0.075), (0.06, 0.09, 0.065), "cloth_white", top_scale=1.1)
            for sign in (1, -1):
                if hq:
                    mb.sphere((r + 0.03, sign * 0.038, z + 0.025), (0.014, 0.026, 0.028), 5, 3, "eye_dark", smooth=False)
                else:
                    mb.box((r + 0.028, sign * 0.038, z + 0.025), (0.024, 0.044, 0.044), "eye_dark")
            if hq:
                mb.box((r + 0.032, 0, z - 0.024), (0.014, 0.022, 0.026), "eye_dark", top_scale=0.3)
    mb.socket("exhaust", (0, 0, -0.06))
    mb.socket("tip", (0, 0, 1.3))


def atom_bomb(mb, hq):
    """The Nebula Saucer's ATOM BOMB: a fat olive casing with a yellow hazard band, a dark nose and a boxed tail.
    Like the missile, its nose is along +Z, so the game can point it along its fall."""
    sides = _q(hq, 10, 6)
    profile = [(0.07, 0.0), (0.16, 0.28), (0.27, 0.42), (0.32, 0.6), (0.32, 0.78), (0.3, 0.88), (0.22, 1.02), (0.01, 1.12)] if hq \
        else [(0.08, 0.0), (0.27, 0.42), (0.32, 0.8), (0.18, 1.02), (0.01, 1.12)]
    band = (4,) if hq else (2,)
    nose = len(profile) - 2
    mb.lathe(profile, sides, lambda i, _j: "gold" if i in band else "iron" if i >= nose else "toxic", smooth=False)
    # Boxed tail: four fins inside a square frame.
    for i in range(_q(hq, 4, 2)):
        with mb.xf(Matrix.Rotation(math.pi * 0.5 * i, 4, "Z")):
            mb.plate([(0.06, 0, 0.36), (0.24, 0, 0.02), (0.24, 0, -0.02), (0.06, 0, 0.1)], 0.02, "iron")
    for i in range(4):
        with mb.xf(Matrix.Rotation(math.pi * 0.5 * i, 4, "Z")):
            mb.box((0.24, 0, 0.08), (0.03, 0.5, 0.2), "gold" if hq else "iron")
    mb.socket("tip", (0, 0, 1.12))


def dragon_body(mb, hq):
    """The Dragon Ship's summoned red dragon, without its wings (SM_Prop_DragonWing, flapped by the game at the
    wing_L / wing_R sockets). Faces -Y like the ships; fire pours from the 'mouth' socket."""
    sides = _q(hq, 10, 6)
    # Body, chest to hips, with a gold belly underneath.
    mb.path([(0, -1.3, 0.55), (0, -0.4, 0.6), (0, 0.6, 0.55), (0, 1.5, 0.5)], [0.6, 0.75, 0.68, 0.45], sides, "faction_a")
    mb.box((0, 0.0, 0.08), (0.7, 2.4, 0.24), "gold_dark", top_scale=0.8)
    # Neck rising to a horned head with glowing eyes.
    mb.path([(0, -1.4, 0.75), (0, -2.1, 1.25), (0, -2.6, 1.6)], [0.42, 0.32, 0.26], _q(hq, 8, 4), "faction_a")
    mb.box((0, -2.9, 1.65), (0.6, 0.75, 0.48), "faction_a", top_scale=0.8)
    mb.box((0, -3.5, 1.55), (0.42, 0.7, 0.3), "faction_a", top_scale=0.75)
    mb.box((0, -3.4, 1.33), (0.36, 0.7, 0.14), "faction_c")
    for sign in (1, -1):
        mb.tube((sign * 0.2, -2.75, 1.85), (sign * 0.42, -2.2, 2.35), 0.09, 0.0, sides=_q(hq, 5, 3), color="enamel")
        if hq:
            mb.sphere((sign * 0.24, -3.08, 1.74), 0.07, 5, 3, "ember", smooth=False)
        else:
            mb.box((sign * 0.24, -3.08, 1.74), (0.1, 0.1, 0.1), "ember")
    # A long tail ending in a spade.
    mb.path([(0, 1.4, 0.5), (0, 2.8, 0.35), (0, 4.2, 0.55), (0, 5.4, 0.95)], [0.42, 0.28, 0.15, 0.05], _q(hq, 6, 4), "faction_a")
    mb.plate([(0, 5.2, 0.9), (0.35, 5.6, 1.0), (0, 6.2, 1.15), (-0.35, 5.6, 1.0)], 0.06, "faction_c")
    if hq:
        # Spines down the back.
        for i, y in enumerate((-2.2, -1.3, -0.5, 0.3, 1.1, 2.0, 2.9)):
            z = 1.4 if y < -1.8 else 1.25 if y < 1.6 else 0.75
            mb.tube((0, y, z - 0.15), (0, y + 0.25, z + 0.22), 0.1, 0.0, sides=4, color="enamel")
    # Legs tucked up under the body in flight.
    for sign in (1, -1):
        for y in _q(hq, (-0.9, 1.0), (0.0,)):
            mb.tube((sign * 0.45, y, 0.3), (sign * 0.55, y + 0.45, -0.25), 0.16, 0.09, sides=_q(hq, 5, 3), color="faction_a")
    mb.socket("wing_L", (0.55, -0.6, 1.0))
    mb.socket("wing_R", (-0.55, -0.6, 1.0))
    mb.socket("mouth", (0, -3.9, 1.5))


def dragon_wing(mb, hq):
    """One wing of the summoned dragon, root at 'root', reaching out along +X. The game mirrors it for the other side
    and flaps both about their roots."""
    outline = [(0, -0.35, 0), (1.4, -0.75, 0), (2.6, -0.65, 0), (4.8, 0.2, 0), (3.7, 1.0, 0), (2.5, 1.5, 0), (1.3, 1.3, 0), (0, 0.85, 0)]
    mb.plate(outline, 0.05, "faction_c")
    mb.tube((0, -0.35, 0.03), (2.6, -0.65, 0.05), 0.12, 0.07, sides=_q(hq, 5, 3), color="faction_a")
    mb.tube((2.6, -0.65, 0.05), (4.8, 0.2, 0.04), 0.07, 0.02, sides=_q(hq, 5, 3), color="faction_a")
    if hq:
        for tip in ((3.7, 1.0, 0.03), (2.5, 1.5, 0.03), (1.3, 1.3, 0.03)):
            mb.tube((2.6, -0.65, 0.05), tip, 0.05, 0.015, sides=4, color="faction_a")
        mb.tube((2.6, -0.65, 0.05), (2.85, -0.95, 0.06), 0.06, 0.0, sides=4, color="enamel")
    mb.socket("root", (0, 0, 0))


def ice_chunk(mb, hq):
    """The Glacier Fang's broadside shot: a jagged chunk of glacier ice, a pale glowing core split by big blue crystal
    shards. The game spins it as it flies."""
    rng = random.Random(53)
    mb.sphere((0, 0, 0.34), (0.3, 0.24, 0.27), _q(hq, 5, 4), 3, "lightning", smooth=False)
    shards = _q(hq, 6, 4)
    for i in range(shards):
        a = 2 * math.pi * i / shards + rng.uniform(-0.35, 0.35)
        lift = rng.uniform(-0.8, 0.9)
        length = rng.uniform(0.42, 0.68)
        direction = (math.cos(a) * math.cos(lift), math.sin(a) * math.cos(lift), math.sin(lift))
        tip = tuple(length * d for d in direction)
        color = "gem_blue" if i % 2 == 0 else "wind"
        mb.tube((0, 0, 0.34), (tip[0], tip[1], 0.34 + tip[2]), rng.uniform(0.15, 0.21), 0.0, sides=_q(hq, 4, 3), color=color)


def train_torpedo(mb, hq):
    """The Cloud-Train's torpedo: a little steam locomotive. Like the missile it runs nose-first along +Z; its
    smokestack and cab roof face +Y, which the game keeps pointing up as it flies."""
    sides = _q(hq, 10, 6)
    # Boiler, iron with brass bands, capped by a dark smokebox and a glowing headlamp at the nose.
    mb.lathe([(0.17, 0.25), (0.17, 0.95), (0.15, 1.02), (0.0, 1.04)], sides, lambda i, _j: "brass" if i == 1 and hq else "iron", smooth=False)
    if hq:
        for z in (0.45, 0.72):
            mb.lathe([(0.185, z - 0.025), (0.185, z + 0.025)], sides, "brass", smooth=False)
    mb.sphere((0, 0.08, 1.02), 0.06, 5, 3, "lamp", smooth=False)
    # Smokestack and steam dome on top (+Y).
    mb.tube((0, 0.12, 0.88), (0, 0.38, 0.88), 0.07, 0.1, sides=_q(hq, 6, 4), color="iron")
    if hq:
        mb.sphere((0, 0.17, 0.6), (0.08, 0.06, 0.08), 6, 3, "brass", smooth=False)
    # Red cab at the back with a black roof, and a red cowcatcher under the nose.
    mb.box((0, 0.06, 0.12), (0.4, 0.42, 0.26), "wood_red")
    mb.box((0, 0.3, 0.12), (0.46, 0.05, 0.32), "iron")
    mb.box((0, -0.16, 1.06), (0.3, 0.14, 0.12), "wood_red", top_scale=0.4)
    # Wheels down both sides.
    for sign in (1, -1):
        for z in _q(hq, (0.38, 0.62, 0.86), (0.45, 0.8)):
            with mb.xf(Matrix.Translation((sign * 0.18, -0.1, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
                mb.lathe([(0.09, -0.03), (0.09, 0.03)], _q(hq, 8, 5), "wood_red", smooth=False)
    mb.socket("funnel", (0, 0.4, 0.88))


def lift_core(mb, hq):
    """The heart of every airship and a sub-system target. Morrow sabotages this one."""
    sides = _q(hq, 12, 6)
    mb.lathe([(1.1, 0.0), (1.1, 0.28), (0.72, 0.44), (0.72, 0.6)], sides, "iron", smooth=False)
    mb.lathe([(0.72, 2.1), (0.72, 2.25), (1.1, 2.42), (1.1, 2.7)], sides, "iron", smooth=False)
    with mb.xf(Matrix.Translation((0, 0, 1.35))):
        mb.lathe([(0.1, -0.78), (0.42, -0.5), (0.55, 0.0), (0.42, 0.5), (0.1, 0.78)], _q(hq, 8, 5), lambda i, _j: "liftstone", smooth=False, phase=0.2)
    n = _q(hq, 4, 3)
    for i in range(n):
        a = 2 * math.pi * i / n
        mb.tube((0.8 * math.cos(a), 0.8 * math.sin(a), 0.5), (0.8 * math.cos(a), 0.8 * math.sin(a), 2.2), 0.075, sides=_q(hq, 6, 3), color="brass")
    if hq:
        for z, r in ((1.0, 0.86), (1.7, 0.86)):
            mb.lathe([(r, z - 0.04), (r, z + 0.04)], 12, "brass", smooth=False)
    mb.socket("glow", (0, 0, 1.35))
    mb.socket("charge_slot", (0.72, 0, 0.8))


def lift_stone(mb, hq, base=True):
    """Raw Lift-Stone pickup: civilisation's fuel. Glows, so it reads as a collectible at distance."""
    rng = random.Random(14)
    for i, (x, y, r, h) in enumerate(((0, 0, 0.22, 0.85), (0.2, 0.08, 0.13, 0.5), (-0.16, 0.12, 0.11, 0.44), (-0.03, -0.2, 0.09, 0.36)) if hq else ((0, 0, 0.22, 0.85), (0.2, 0.08, 0.12, 0.46))):
        with mb.xf(Matrix.Translation((x, y, 0.08)) @ Matrix.Rotation(rng.uniform(-0.28, 0.28), 4, "X") @ Matrix.Rotation(rng.uniform(-0.28, 0.28), 4, "Y")):
            mb.lathe([(r * 0.6, -0.08), (r, h * 0.25), (r * 0.74, h * 0.72), (r * 0.06, h)], _q(hq, 6, 4), "liftstone", smooth=False)
    if base:
        mb.lathe([(0.38, 0.0), (0.26, 0.12)], _q(hq, 7, 4), "liftstone_dark", smooth=False)


def lift_stone_shot(mb, hq):
    """The Crystal Sanctum's torpedo: the Lift-Stone's glowing crystals alone, without the dark rock they grow from."""
    lift_stone(mb, hq, base=False)


def ammo_chain_shot(mb, hq):
    """Two halves on a chain, for shredding sails. Spin the projectile about +Y as it flies."""
    z = 0.2
    for sign in (1, -1):
        with mb.xf(Matrix.Translation((sign * 0.34, 0, z))):
            mb.sphere((0, 0, 0), 0.19, _q(hq, 8, 5), _q(hq, 5, 3), "iron", smooth=True)
    # One tube: separate links would share end caps, which the gate's weld removes.
    points = [(-0.2 + 0.4 * i / 4, 0, z) for i in range(5)] if hq else [(-0.2, 0, z), (0.2, 0, z)]
    mb.path(points, [0.024] * len(points), _q(hq, 4, 3), "iron_light")


def ammo_fire_shot(mb, hq):
    """Incendiary shell for setting decks alight. Ember cracks show through a black casing."""
    r_n = _q(hq, 7, 4)
    s_n = _q(hq, 10, 6)
    mb.sphere((0, 0, 0.19), 0.19, s_n, r_n, lambda i, j: "ember" if (i * 3 + j * 5) % 4 == 0 else "abyss", smooth=False)
    mb.tube((0, 0, 0.35), (0, 0.02, 0.47), 0.018, sides=_q(hq, 5, 3), color="rope")
    if hq:
        mb.sphere((0, 0.02, 0.49), 0.035, 5, 3, "ember", smooth=False)


def ammo_boulder(mb, hq):
    """The Earthshaker's thrown rock: a craggy basalt boulder with a Lift-Stone shard still stuck in it, so it reads
    at distance. The game spins it as it arcs through the air."""
    rng = random.Random(31)
    sides = _q(hq, 9, 6)
    profile = ((0.08, 0.0), (0.22, 0.05), (0.3, 0.16), (0.32, 0.3), (0.27, 0.44), (0.14, 0.54), (0.03, 0.58)) if hq \
        else ((0.1, 0.0), (0.3, 0.14), (0.3, 0.38), (0.12, 0.56))
    rings = []
    for radius, z in profile:
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            r = radius * (1 + rng.uniform(-0.16, 0.16))
            ring.append((r * math.cos(a), r * math.sin(a), z + rng.uniform(-0.025, 0.025)))
        rings.append(ring)
    half = len(rings) // 2
    mb.loft(rings, lambda i, j: "rock_dark" if i < half or (i + j) % 5 == 0 else "rock", smooth=False)
    shards = ((0.22, -0.08, 0.36, 0.4, 0.5), (-0.16, 0.18, 0.42, -0.35, 0.6)) if hq else ((0.22, -0.08, 0.36, 0.4, 0.5),)
    for x, y, z, tilt_x, tilt_y in shards:
        with mb.xf(Matrix.Translation((x, y, z)) @ Matrix.Rotation(tilt_x, 4, "X") @ Matrix.Rotation(tilt_y, 4, "Y")):
            mb.lathe([(0.045, -0.05), (0.05, 0.08), (0.0, 0.17)], _q(hq, 5, 4), "liftstone", smooth=False)


def ammo_grapeshot(mb, hq):
    """Rook's incendiary grapeshot loyalty unlock: a canvas bag of shot tied with cord."""
    rng = random.Random(7)
    n = _q(hq, 10, 3)
    for _ in range(n):
        a, r, z = rng.uniform(0, 6.28), rng.uniform(0.0, 0.1), rng.uniform(0.05, 0.27)
        mb.sphere((r * math.cos(a), r * math.sin(a), z), 0.065, _q(hq, 6, 4), _q(hq, 4, 2), "iron", smooth=False)
    mb.lathe([(0.09, 0.0), (0.16, 0.1), (0.15, 0.24), (0.05, 0.34), (0.06, 0.4)], _q(hq, 8, 5), lambda i, j: "ember" if hq and i == 1 and j % 3 == 0 else "canvas_dark", smooth=False)


def ammo_mortar_shell(mb, hq):
    mb.sphere((0, 0, 0.3), 0.3, _q(hq, 10, 6), _q(hq, 6, 4), "iron", smooth=True)
    with mb.xf(Matrix.Translation((0, 0, 0.54))):
        mb.lathe([(0.07, 0.0), (0.07, 0.1)], _q(hq, 6, 4), "brass", smooth=False)
    if hq:
        with mb.xf(Matrix.Translation((0, 0, 0.3))):
            mb.lathe([(0.305, -0.03), (0.305, 0.03)], 10, "gold_dark", smooth=False)


# ---- Rewards and story items ----------------------------------------------------------------

def scrap_pile(mb, hq):
    """Sinking a ship yields only this: 20% scrap, deliberately miserable next to a treasure chest."""
    rng = random.Random(4)
    mb.lathe([(0.8, 0.0), (0.55, 0.16), (0.2, 0.36), (0.1, 0.42)], _q(hq, 8, 5), lambda _i, j: ("rust_dark", "iron", "rust")[j % 3], smooth=False)
    for _ in range(_q(hq, 7, 2)):
        a, r = rng.uniform(0, 6.28), rng.uniform(0.15, 0.62)
        x, y = r * math.cos(a), r * math.sin(a)
        z = 0.34 * (1 - r / 0.8) + 0.05
        mb.tube((x, y, z), (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), z + rng.uniform(0.1, 0.45)), 0.035, sides=3, color=rng.choice(("iron", "rust", "iron_light")))
    if hq:
        mb.plate([(0.1, -0.2, 0.3), (0.5, -0.15, 0.36), (0.42, -0.4, 0.6), (0.14, -0.42, 0.55)], 0.02, "rust")
        with mb.xf(Matrix.Translation((-0.3, 0.1, 0.45)) @ Matrix.Rotation(1.1, 4, "X")):
            mb.lathe([(0.2, -0.015), (0.2, 0.015)], 8, "iron_light", smooth=False)


def weapon_module(mb, hq):
    """The Scuttle & Plunder reward: a boss's module on a pallet, swapped by faction atlas."""
    mb.box((0, 0, 0.09), (1.2, 1.2, 0.18), "wood_mid")
    mb.box((0, 0, 0.55), (0.9, 0.9, 0.72), "iron")
    mb.box((0, 0, 0.94), (0.72, 0.72, 0.1), "faction_a")
    with mb.xf(Matrix.Translation((0, 0, 1.0))):
        mb.lathe([(0.27, 0.0), (0.2, 0.18), (0.07, 0.3)], _q(hq, 8, 4), "brass", smooth=False)
    mb.sphere((0, 0, 1.28), 0.08, _q(hq, 6, 4), 3, "liftstone", smooth=False)
    if hq:
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box((sx * 0.45, sy * 0.45, 0.55), (0.1, 0.1, 0.76), "iron_light")
        for sign in (1, -1):
            mb.box((sign * 0.46, 0, 0.55), (0.03, 0.42, 0.28), "lamp")
            mb.box((0, sign * 0.46, 0.55), (0.42, 0.03, 0.28), "faction_b")


def cipher_key(mb, hq):
    """One of three Syndicate navigation ciphers. Faction atlas colours each lord's key."""
    sides = _q(hq, 12, 6)
    with mb.xf(Matrix.Translation((0, 0, 0.42)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(0.26, -0.03), (0.27, 0.0), (0.26, 0.03)], sides, "gold", smooth=False)
        mb.lathe([(0.17, 0.03), (0.17, 0.045)], sides, "faction_a", smooth=False)
        if hq:
            for i in range(6):
                a = 2 * math.pi * i / 6
                mb.box((0.215 * math.cos(a), 0.215 * math.sin(a), 0.03), (0.04, 0.04, 0.03), "lamp")
    mb.sphere((0, -0.03, 0.42), (0.09, 0.05, 0.09), _q(hq, 6, 4), 3, "liftstone", smooth=False)
    mb.tube((0, 0, 0.16), (0, 0, 0.0 + 0.02), 0.022, sides=_q(hq, 4, 3), color="brass")
    mb.box((0.05, 0, 0.05), (0.08, 0.025, 0.04), "brass")
    mb.box((0.04, 0, 0.13), (0.06, 0.025, 0.035), "brass")
    mb.socket("glow", (0, -0.08, 0.42))


def saboteur_charge(mb, hq):
    """Sable's charge, planted on enemy Lift-Cores. The countdown lamp is at the 'timer' socket."""
    for x in _q(hq, (-0.13, 0.0, 0.13), (-0.08, 0.08)):
        mb.tube((x, 0, 0.0 + 0.01), (x, 0, 0.42), 0.065, sides=_q(hq, 8, 4), color="velvet")
    mb.box((0, -0.03, 0.2), (0.42, 0.1, 0.08), "leather_dark")
    mb.box((0, -0.095, 0.3), (0.16, 0.05, 0.12), "iron")
    mb.box((0.03, -0.128, 0.3), (0.06, 0.02, 0.07), "ember")
    if hq:
        mb.path([(-0.05, -0.1, 0.33), (-0.12, -0.13, 0.42), (-0.05, -0.1, 0.46)], [0.006] * 3, 3, "gem_red")
    mb.socket("timer", (0.03, -0.14, 0.3))


def repair_kit(mb, hq):
    """Dr. Thorne's mid-combat hull patch: a plate, rivets and a glowing lift-solder canister."""
    mb.box((0, 0, 0.17), (0.8, 0.46, 0.34), "faction_a")
    mb.box((0, 0, 0.36), (0.82, 0.48, 0.05), "iron_light")
    mb.tube((-0.14, 0, 0.42), (0.14, 0, 0.42), 0.022, sides=_q(hq, 4, 3), color="leather_dark")
    mb.box((0, -0.24, 0.17), (0.2, 0.03, 0.14), "faction_b")
    if hq:
        with mb.xf(Matrix.Translation((0.5, 0, 0.0))):
            mb.lathe([(0.1, 0.0), (0.1, 0.32), (0.05, 0.4)], 8, "brass", smooth=False)
            mb.lathe([(0.105, 0.1), (0.105, 0.2)], 8, "liftstone", smooth=False, caps=(False, False))
        mb.plate([(-0.85, -0.2, 0.012), (-0.45, -0.2, 0.012), (-0.45, 0.2, 0.012), (-0.85, 0.2, 0.012)], 0.024, "iron_light")
        for x, y in ((-0.8, -0.15), (-0.5, -0.15), (-0.8, 0.15), (-0.5, 0.15)):
            mb.box((x, y, 0.032), (0.03, 0.03, 0.02), "iron")


def helm_wheel(mb, hq):
    """Seize the Helm: the camera's target on the Davy Jones' Choice, and the hub's centrepiece."""
    mb.box((0, 0.1, 0.05), (0.78, 0.72, 0.1), "wood_dark")
    mb.tube((0, 0.1, 0.1), (0, 0.1, 0.88), 0.13, 0.09, sides=_q(hq, 8, 4), color="wood_mid")
    wheel_z = 1.08
    spokes = _q(hq, 8, 4)
    with mb.xf(Matrix.Translation((0, -0.05, wheel_z)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        # An open ring, not a disc: spokes and the sky show through it at the Seize the Helm close-up.
        mb.lathe([(0.56, -0.04), (0.56, 0.04), (0.47, 0.04), (0.47, -0.04), (0.56, -0.04)], _q(hq, 16, 8), "wood_light", smooth=False, caps=(False, False))
        mb.lathe([(0.11, -0.07), (0.11, 0.07)], _q(hq, 8, 4), "brass", smooth=False)
        for i in range(spokes):
            a = 2 * math.pi * i / spokes
            mb.tube((0.1 * math.cos(a), 0.1 * math.sin(a), 0), (0.66 * math.cos(a), 0.66 * math.sin(a), 0), 0.022, 0.03, sides=_q(hq, 5, 3), color="wood_dark")
            if hq:
                mb.sphere((0.68 * math.cos(a), 0.68 * math.sin(a), 0), 0.035, 5, 3, "brass", smooth=False)
    mb.socket("hub", (0, -0.12, wheel_z))
    mb.socket("hand_L", (0.45, -0.1, wheel_z))
    mb.socket("hand_R", (-0.45, -0.1, wheel_z))


def aether_comm(mb, hq):
    """The set your crew's Aether-Comms bark from. Dressing for the helm on the hub."""
    mb.box((0, 0, 0.26), (0.72, 0.42, 0.52), "wood_dark")
    mb.box((0, -0.22, 0.32), (0.56, 0.02, 0.32), "brass")
    with mb.xf(Matrix.Translation((-0.1, -0.235, 0.34)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(0.11, -0.01), (0.11, 0.01)], _q(hq, 10, 5), "liftstone_dark", smooth=False)
    mb.box((0.18, -0.235, 0.34), (0.1, 0.02, 0.1), "lamp")
    mb.tube((0.22, 0, 0.52), (0.28, 0.06, 0.94), 0.014, sides=3, color="iron_light")
    mb.tube((-0.2, 0.0, 0.52), (-0.3, 0.1, 0.8), 0.014, sides=3, color="iron_light")
    if hq:
        with mb.xf(Matrix.Translation((0.32, 0.1, 0.5))):
            mb.lathe([(0.03, 0.0), (0.1, 0.13)], 8, "brass", smooth=False)
        mb.sphere((0.28, 0.06, 0.96), 0.03, 6, 3, "liftstone", smooth=False)
        for x in (-0.15, -0.03, 0.09):
            mb.box((x, -0.235, 0.12), (0.06, 0.02, 0.06), "iron_light")
    mb.socket("speaker", (-0.1, -0.25, 0.34))


def bounty_board(mb, hq):
    """Nemesis Bounty Board: posters are slots, so UI can pin each rival's portrait on the wood."""
    for sign in (1, -1):
        mb.tube((sign * 1.0, 0, 0.0), (sign * 1.0, 0, 2.3), 0.07, sides=_q(hq, 6, 4), color="wood_dark")
    mb.box((0, 0, 1.45), (2.2, 0.08, 1.45), "wood_mid")
    mb.box((0, 0, 2.28), (2.5, 0.42, 0.1), "wood_dark", top_scale=0.66)
    for i, (x, z, w, h) in enumerate(((-0.65, 1.68, 0.56, 0.72), (0.05, 1.72, 0.56, 0.72), (0.72, 1.62, 0.5, 0.64), (-0.34, 1.0, 0.5, 0.42), (0.42, 1.05, 0.58, 0.42))):
        mb.box((x, -0.05, z), (w, 0.02, h), "parchment")
        mb.socket(f"poster_{i}", (x, -0.07, z))
        if hq:
            mb.box((x, -0.065, z + h * 0.34), (w * 0.72, 0.01, h * 0.09), "gem_red" if i < 3 else "wood_dark")
            mb.box((x, -0.065, z - h * 0.05), (w * 0.5, 0.01, h * 0.34), "cloth_black")
            mb.box((x, -0.068, z + h * 0.48), (0.05, 0.015, 0.05), "iron")
    if hq:
        mb.tube((0.95, -0.05, 2.1), (0.95, -0.34, 1.86), 0.016, sides=3, color="silver")
        mb.sphere((-1.0, -0.24, 2.05), 0.1, 6, 3, "lamp", smooth=False)
    mb.socket("lamp", (-1.0, -0.24, 2.05))


def sky_chart_table(mb, hq):
    """Lyra's table on the hub. Stand her at 'reader' playing the Work clip."""
    mb.box((0, 0, 0.95), (1.8, 1.2, 0.08), "wood_mid")
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.tube((sx * 0.78, sy * 0.5, 0.0), (sx * 0.72, sy * 0.45, 0.92), 0.05, sides=_q(hq, 5, 3), color="wood_dark")
    mb.box((0.0, 0.0, 1.0), (1.48, 0.96, 0.015), "parchment")
    if hq:
        mb.tube((-0.64, 0.42, 0.998), (0.58, -0.26, 0.998), 0.006, sides=3, color="gem_red")
        for x, y in ((-0.3, 0.26), (0.1, -0.05), (0.42, 0.2)):
            mb.box((x, y, 1.012), (0.13, 0.1, 0.01), "liftstone_dark")
        with mb.xf(Matrix.Translation((0.62, -0.3, 0.99))):
            mb.lathe([(0.1, 0.0), (0.1, 0.03), (0.04, 0.06)], 8, "brass", smooth=False)
            mb.sphere((0, 0, 0.09), 0.04, 6, 3, "liftstone", smooth=False)
        with mb.xf(Matrix.Translation((-0.68, 0.34, 1.03)) @ Matrix.Rotation(0.4, 4, "Z") @ _x_axis()):
            mb.lathe([(0.035, -0.32), (0.035, 0.32)], 6, "parchment", smooth=False)
    mb.socket("reader", (0, -0.85, 0))


def winch_controls(mb, hq):
    """Act I boss objective: fight to this panel and pull the release to free your ship."""
    mb.box((0, 0, 0.55), (1.4, 0.55, 1.1), "iron", top_scale=0.86)
    mb.box((0, -0.05, 1.15), (1.5, 0.6, 0.1), "rust_dark")
    for x, c in ((-0.32, "gem_red"), (0.0, "iron_light"), (0.32, "iron_light")):
        mb.tube((x, -0.05, 1.18), (x, -0.27, 1.72), 0.026, sides=_q(hq, 5, 3), color="iron_light")
        mb.sphere((x, -0.27, 1.75), 0.07, _q(hq, 6, 4), 3, c, smooth=False)
    if hq:
        with mb.xf(Matrix.Translation((0.42, -0.29, 0.72)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.16, -0.02), (0.16, 0.02)], 10, "brass", smooth=False)
        mb.box((-0.34, -0.285, 0.72), (0.34, 0.02, 0.18), "ember")
    mb.socket("release", (-0.32, -0.27, 1.75))
    mb.socket("operator", (0, -0.85, 0))


def cell_door(mb, hq):
    """Below-deck brig door. Slides on +X. Half-size bars keep the alpha-free silhouette cheap."""
    h, w = 2.4, 1.3
    mb.box((0, 0, 0.06), (w, 0.14, 0.12), "iron")
    mb.box((0, 0, h - 0.06), (w, 0.14, 0.12), "iron")
    mb.box((0, 0, h * 0.5), (w, 0.12, 0.1), "iron")
    for sign in (1, -1):
        mb.box((sign * (w / 2 - 0.05), 0, h / 2), (0.1, 0.14, h), "iron")
    bars = _q(hq, 6, 3)
    for i in range(bars):
        x = -w * 0.34 + i * (w * 0.68 / max(1, bars - 1))
        mb.tube((x, 0, 0.1), (x, 0, h - 0.1), 0.024, sides=_q(hq, 5, 3), color="iron_light")
    mb.box((w * 0.4, -0.1, h * 0.5), (0.2, 0.06, 0.26), "brass")
    mb.socket("lock", (w * 0.4, -0.13, h * 0.5))


def armada_banner(mb, hq):
    """Gilded Armada standard. Dresses decks and the war room; the atlas sets its allegiance."""
    mb.tube((0, 0, 0), (0, 0, 3.6), 0.05, 0.04, sides=_q(hq, 6, 4), color="gold_dark")
    mb.sphere((0, 0, 3.66), 0.09, _q(hq, 6, 4), 3, "gold", smooth=False)
    mb.tube((-0.75, 0, 3.4), (0.75, 0, 3.4), 0.024, sides=_q(hq, 4, 3), color="gold_dark")
    mb.plate([(-0.7, 0, 3.38), (0.7, 0, 3.38), (0.7, 0, 1.25), (0, 0, 0.8), (-0.7, 0, 1.25)], 0.02, "faction_a")
    mb.plate([(-0.42, -0.02, 3.0), (0.42, -0.02, 3.0), (0.42, -0.02, 1.75), (0, -0.02, 1.3), (-0.42, -0.02, 1.75)], 0.014, "faction_c")
    if hq:
        mb.plate([(0, -0.035, 2.6), (0.3, -0.035, 2.95), (0.2, -0.035, 2.3), (0, -0.035, 1.75), (-0.2, -0.035, 2.3), (-0.3, -0.035, 2.95)], 0.01, "faction_b")
    mb.socket("base", (0, 0, 0))


def hanging_lantern(mb, hq):
    """Warm hub lamp. Hang by 'rope'; the emissive atlas carries its light with no real-time lights."""
    sides = _q(hq, 8, 4)
    mb.lathe([(0.12, 0.0), (0.14, 0.03)], sides, "iron", smooth=False)
    mb.lathe([(0.12, 0.04), (0.14, 0.26), (0.08, 0.32)], sides, "lamp", smooth=False)
    mb.lathe([(0.14, 0.32), (0.04, 0.42)], sides, "iron", smooth=False)
    if hq:
        for i in range(4):
            a = 2 * math.pi * i / 4
            mb.tube((0.145 * math.cos(a), 0.145 * math.sin(a), 0.03), (0.145 * math.cos(a), 0.145 * math.sin(a), 0.32), 0.01, sides=3, color="iron")
    with mb.xf(Matrix.Translation((0, 0, 0.47)) @ _y_axis()):
        mb.lathe([(0.05, -0.008), (0.05, 0.008)], _q(hq, 6, 4), "iron", smooth=False)
    mb.socket("rope", (0, 0, 0.52))


def rope_coil(mb, hq):
    """Deck dressing around the hub and boarding decks."""
    rings = _q(hq, 4, 2)
    sides = _q(hq, 12, 6)
    for i in range(rings):
        r = 0.42 - i * 0.03
        z = 0.05 + i * 0.09
        mb.lathe([(r - 0.09, z - 0.05), (r, z - 0.03), (r + 0.01, z + 0.03), (r - 0.09, z + 0.05)], sides, "rope", smooth=hq)


def wreck_chunk(mb, hq):
    """Falling debris for ship deaths and the Scrap-Winds field: a torn section of hull with its
    ribs exposed. Rotate freely; works any way up."""
    rng = random.Random(23)
    stations = _q(hq, 5, 3)
    rings = []
    for i in range(stations + 1):
        k = i / stations
        y = -1.7 + 3.4 * k
        # Both ends tear off at an angle and the top edge is jagged.
        tear = rng.uniform(0.0, 0.9) if 0 < i < stations else 0.2
        rings.append([(-1.5, y, 2.2 - tear), (-1.25, y, 0.8), (-0.55, y, 0.05), (0.55, y, 0.05), (1.25, y, 0.8), (1.5, y, 2.1 - tear * 0.6), (1.0, y + 0.03, 1.2), (-1.0, y + 0.03, 1.2)])
    def paint(i, j):
        if j in (6, 7):
            return "abyss"
        return "wood_dark" if (i + j) % 3 == 0 else ("wood_mid" if j % 2 else "faction_a" if j == 4 else "wood_mid")
    mb.loft(rings, paint)
    for y in _q(hq, (-1.3, -0.3, 0.7, 1.5), (-0.8, 0.9)):
        h = rng.uniform(2.6, 3.4)
        for sign in (1, -1):
            mb.tube((sign * 1.42, y, 1.6), (sign * 1.65, y + rng.uniform(-0.15, 0.15), h), 0.07, 0.012, sides=_q(hq, 4, 3), color="wood_light")
    if hq:
        mb.tube((-1.5, -1.7, 1.2), (-2.3, -2.6, 2.1), 0.06, 0.02, sides=4, color="iron")
        mb.sphere((0.5, 1.0, 1.15), (0.5, 0.42, 0.14), 6, 3, "ember", smooth=False)
    mb.socket("fire", (0.5, 1.0, 1.25))


# ---- Signature weapons ----------------------------------------------------------------------

def _curved(mb, edge, spine, thick, color):
    mb.plate(edge + list(reversed(spine)), thick, color)


def boarding_hook_sabre(mb, hq):
    """Vane's blade: a boarding cutlass with a hooked back, the hero's silhouette in one object."""
    if hq:
        mb.sphere((0, 0, 0.02), 0.03, 6, 3, "brass")
        mb.tube((0, 0, 0.04), (0, 0, 0.18), 0.02, 0.022, sides=6, color="leather_dark")
        mb.box((0, 0, 0.19), (0.17, 0.035, 0.024), "brass")
        mb.path([(0.08, 0, 0.19), (0.13, 0, 0.1), (0.05, 0, 0.03)], [0.01, 0.01, 0.01], 4, "brass")
        mb.plate([(-0.03, 0, 0.2), (0.03, 0, 0.2), (0.055, 0, 0.5), (0.08, 0, 0.72), (0.095, 0, 0.9), (0.06, 0, 0.88), (-0.03, 0, 0.72), (-0.115, 0, 0.8), (-0.13, 0, 0.72), (-0.04, 0, 0.6)], 0.009, "iron_light")
    else:
        mb.tube((0, 0, 0.0), (0, 0, 0.18), 0.024, sides=4, color="leather_dark")
        mb.box((0, 0, 0.19), (0.17, 0.03, 0.03), "brass")
        mb.plate([(-0.03, 0, 0.2), (0.03, 0, 0.2), (0.095, 0, 0.9), (0.0, 0, 0.74), (-0.13, 0, 0.76), (-0.04, 0, 0.6)], 0.012, "iron_light")
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0.095, 0, 0.9))


def royal_sabre(mb, hq):
    """Cassian's sword: gold basket hilt and a long elegant blade."""
    if hq:
        mb.sphere((0, 0, 0.02), 0.034, 6, 3, "gold")
        mb.tube((0, 0, 0.04), (0, 0, 0.19), 0.019, 0.021, sides=6, color="velvet")
        mb.path([(0.09, 0, 0.21), (0.12, 0, 0.12), (0.07, 0, 0.03)], [0.01, 0.012, 0.01], 4, "gold")
        mb.path([(-0.09, 0, 0.21), (-0.12, 0, 0.12), (-0.07, 0, 0.03)], [0.01, 0.012, 0.01], 4, "gold")
        mb.lathe([(0.13, 0.19), (0.13, 0.21), (0.03, 0.23)], 8, "gold", smooth=False)
        mb.plate([(-0.02, 0, 0.22), (0.02, 0, 0.22), (0.022, 0, 0.8), (0.045, 0, 1.0), (0.05, 0, 1.08), (0.012, 0, 0.98), (-0.018, 0, 0.8)], 0.008, "silver")
        mb.plate([(-0.008, -0.005, 0.26), (0.008, -0.005, 0.26), (0.006, -0.005, 0.72), (-0.006, -0.005, 0.72)], 0.003, "gold")
    else:
        mb.tube((0, 0, 0.0), (0, 0, 0.19), 0.023, sides=4, color="velvet")
        mb.lathe([(0.13, 0.19), (0.03, 0.23)], 5, "gold", smooth=False)
        mb.plate([(-0.02, 0, 0.22), (0.02, 0, 0.22), (0.05, 0, 1.08), (-0.018, 0, 0.8)], 0.012, "silver")
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0.05, 0, 1.08))


def arabian_saif(mb, hq):
    """Cassian Unleashed's massive silver-and-gold curved Arabian saif, wielded in pairs."""
    if hq:
        # Ornate gold pommel & navy-wrapped grip with gold rings.
        mb.sphere((0, 0, 0.025), 0.042, 6, 3, "gold")
        mb.tube((0, 0, 0.045), (0, 0, 0.21), 0.022, 0.025, sides=6, color="navy")
        for z in (0.075, 0.13, 0.185):
            mb.lathe([(0.027, z - 0.008), (0.027, z + 0.008)], 6, "gold", smooth=False)
        # Sweeping S-curved gold crossguard quillons.
        mb.path([(-0.15, 0, 0.26), (-0.08, 0, 0.21), (0.0, 0, 0.22), (0.08, 0, 0.23), (0.16, 0, 0.18)],
                [0.01, 0.018, 0.024, 0.018, 0.01], 5, "gold")
        mb.box((0, 0, 0.225), (0.06, 0.042, 0.045), "gold")
        # Large curved Arabian saif blade: wide flared belly and sweeping scimitar tip in silver.
        mb.plate([
            (-0.026, 0, 0.23), (0.032, 0, 0.23),
            (0.056, 0, 0.50), (0.125, 0, 0.78),
            (0.22, 0, 1.04), (0.28, 0, 1.24),
            (0.14, 0, 1.13), (0.038, 0, 0.90),
            (-0.024, 0, 0.56),
        ], 0.010, "silver")
        # Prominent gold spine & gilded fuller inlay running up the curved blade.
        mb.plate([
            (-0.010, -0.007, 0.25), (0.014, -0.007, 0.25),
            (0.072, -0.007, 0.78), (0.165, -0.007, 1.07),
            (0.135, -0.007, 1.04), (0.048, -0.007, 0.76),
        ], 0.005, "gold")
        mb.plate([
            (-0.014, 0.007, 0.25), (0.008, 0.007, 0.25),
            (0.048, 0.007, 0.82), (0.022, 0.007, 0.82),
        ], 0.005, "gold")
    else:
        mb.tube((0, 0, 0.0), (0, 0, 0.21), 0.026, sides=4, color="navy")
        mb.box((0, 0, 0.22), (0.24, 0.038, 0.038), "gold")
        mb.plate([
            (-0.026, 0, 0.23), (0.032, 0, 0.23),
            (0.125, 0, 0.78), (0.28, 0, 1.24),
            (0.038, 0, 0.90), (-0.022, 0, 0.56),
        ], 0.014, "silver")
        mb.plate([
            (-0.012, -0.008, 0.26), (0.012, -0.008, 0.26),
            (0.15, -0.008, 1.04), (0.12, -0.008, 1.04),
        ], 0.006, "gold")
    mb.socket("grip", (0, 0, 0.12))
    mb.socket("trail_tip", (0.28, 0, 1.24))


def duel_pistol(mb, hq):
    """Ornate pistol for the Lift-Core duel, oriented for gun.R or gun.L like SM_Prop_Flintlock."""
    upright = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    with mb.xf(upright):
        z = 0.21
        sides = _q(hq, 8, 4)
        mb.tube((0, 0.1, z), (0, -0.33, z), 0.016, 0.018, sides=sides, color="silver")
        if hq:
            mb.path([(0, -0.32, z), (0, -0.33, z), (0, -0.345, z)], [0.023, 0.023, 0.02], 8, "gold")
            mb.path([(0, -0.16, z - 0.018), (0, -0.05, z - 0.022), (0, 0.05, z - 0.022)], [0.012, 0.012, 0.012], 4, "gold")
            mb.box((0.022, 0.05, z + 0.012), (0.012, 0.09, 0.032), "gold")
            mb.tube((0.022, 0.085, z + 0.02), (0.022, 0.05, z + 0.06), 0.006, sides=3, color="gold")
        mb.path([(0, 0.08, z - 0.018), (0, 0.13, z - 0.06), (0, 0.17, z - 0.17), (0, 0.17, z - 0.2)], [0.02, 0.024, 0.03, 0.033], sides, "velvet")
        mb.socket("grip", (0, 0.15, z - 0.12))
        mb.socket("muzzle", (0, -0.345, z))


def anchor_hammer(mb, hq):
    """Krag's weapon: a two-metre ship's anchor swung by hand, with a chain wrapped round the shaft."""
    h = 1.65
    # The shaft runs on up into the crown, and an iron collar clamps the head onto it, so nothing floats.
    mb.tube((0, 0, 0.0), (0, 0, h + 0.2), 0.04, 0.04, sides=_q(hq, 6, 4), color="iron")
    with mb.xf(Matrix.Translation((0, 0, 0.0))):
        mb.tube((0, 0, 0.12), (0, 0, 0.4), 0.05, sides=_q(hq, 6, 4), color="leather_dark")
    arc = [(-0.5, 0, h - 0.2), (-0.32, 0, h + 0.12), (0, 0, h + 0.2), (0.32, 0, h + 0.12), (0.5, 0, h - 0.2)]
    mb.path(arc, [0.012, 0.09, 0.12, 0.09, 0.012], _q(hq, 5, 3), "iron_light")
    mb.box((0, 0, h + 0.06), (0.15, 0.11, 0.24), "iron_light")
    if hq:
        mb.tube((0, 0, h - 0.1), (0, 0, h - 0.04), 0.06, sides=6, color="rust")
    mb.tube((-0.28, 0, h - 0.45), (0.28, 0, h - 0.45), 0.032, sides=_q(hq, 4, 3), color="rust_dark")
    if hq:
        for sign in (1, -1):
            mb.plate([(sign * 0.5, 0, h - 0.1), (sign * 0.36, 0, h - 0.36), (sign * 0.66, 0, h - 0.36)], 0.03, "iron_light")
        for i in range(6):
            z = 0.55 + i * 0.13
            mb.lathe([(0.052, z), (0.052, z + 0.05)], 6, "rust", smooth=False)
    mb.socket("grip", (0, 0, 0.27))
    mb.socket("trail_tip", (0.5, 0, h - 0.2))


def twin_scimitar(mb, hq):
    """Carried in pairs by Vex and Vesper on weapon.R and weapon.L. The fuller glows plasma."""
    if hq:
        mb.tube((0, 0, 0.02), (0, 0, 0.16), 0.018, 0.02, sides=6, color="faction_c")
        mb.sphere((0, 0, 0.02), 0.026, 6, 3, "silver")
        mb.path([(-0.09, 0, 0.21), (0, 0, 0.17), (0.09, 0, 0.21)], [0.012, 0.018, 0.012], 4, "silver")
        mb.plate([(-0.02, 0, 0.18), (0.022, 0, 0.18), (0.08, 0, 0.42), (0.16, 0, 0.66), (0.18, 0, 0.76), (0.11, 0, 0.72), (0.02, 0, 0.56), (-0.018, 0, 0.36)], 0.007, "faction_b")
        mb.plate([(0.01, -0.005, 0.26), (0.03, -0.005, 0.26), (0.11, -0.005, 0.6), (0.09, -0.005, 0.6)], 0.003, "plasma")
    else:
        mb.tube((0, 0, 0.0), (0, 0, 0.17), 0.022, sides=4, color="faction_c")
        mb.plate([(-0.02, 0, 0.18), (0.022, 0, 0.18), (0.18, 0, 0.76), (0.02, 0, 0.56)], 0.012, "faction_b")
    mb.socket("grip", (0, 0, 0.1))
    mb.socket("trail_tip", (0.18, 0, 0.76))


def warden_flail(mb, hq):
    """Malakor's weapon: a prison key-ring gone wrong. The mace head is a cage full of keys."""
    h = 0.85
    mb.tube((0, 0, 0.0), (0, 0, h), 0.03, 0.035, sides=_q(hq, 6, 4), color="iron")
    mb.tube((0, 0, 0.05), (0, 0, 0.24), 0.036, sides=_q(hq, 6, 4), color="leather_dark")
    head = h + 0.14
    mb.sphere((0, 0, head), 0.17, _q(hq, 8, 5), _q(hq, 5, 3), "iron_light", smooth=False)
    spikes = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0.7, 0.7, 0.5), (-0.7, -0.7, 0.5), (0.7, -0.7, -0.4), (-0.7, 0.7, -0.4)) if hq else ((1, 0, 0), (-1, 0, 0), (0, 0, 1))
    for dx, dy, dz in spikes:
        n = (dx * dx + dy * dy + dz * dz) ** 0.5
        ux, uy, uz = dx / n, dy / n, dz / n
        mb.tube((ux * 0.14, uy * 0.14, head + uz * 0.14), (ux * 0.33, uy * 0.33, head + uz * 0.33), 0.045, 0.006, sides=_q(hq, 4, 3), color="iron")
    if hq:
        for sign in (1, -1):
            mb.box((sign * 0.05, -0.04, h - 0.1), (0.018, 0.012, 0.14), "brass")
            mb.box((sign * 0.05, -0.04, h - 0.16), (0.045, 0.012, 0.018), "brass")
    mb.socket("grip", (0, 0, 0.14))
    mb.socket("trail_tip", (0.33, 0, head))


def hand_mortar(mb, hq):
    """Rook's sidearm: a flared blunderbuss. Oriented for gun.R like the flintlock."""
    upright = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    with mb.xf(upright):
        z = 0.2
        mb.path([(0, 0.14, z), (0, -0.05, z), (0, -0.34, z), (0, -0.44, z)], [0.038, 0.034, 0.04, 0.085], _q(hq, 8, 5), "brass")
        mb.path([(0, 0.13, z - 0.015), (0, 0.2, z - 0.07), (0, 0.27, z - 0.2), (0, 0.27, z - 0.24)], [0.028, 0.03, 0.036, 0.036], _q(hq, 6, 4), "wood_mid")
        if hq:
            mb.box((0.036, 0.1, z + 0.016), (0.012, 0.09, 0.036), "iron")
            for y in (-0.13, -0.25):
                with mb.xf(Matrix.Translation((0, y, z)) @ _y_axis()):
                    mb.lathe([(0.044, -0.012), (0.044, 0.012)], 8, "iron", smooth=False)
        mb.socket("grip", (0, 0.24, z - 0.15))
        mb.socket("muzzle", (0, -0.44, z))


def sable_dagger(mb, hq):
    """Sable's parrying dagger. Short, so it reads best in pairs; poison stripe along the blade."""
    if hq:
        mb.sphere((0, 0, 0.018), 0.022, 6, 3, "iron")
        mb.tube((0, 0, 0.03), (0, 0, 0.13), 0.016, sides=6, color="cloth_black")
        mb.path([(-0.06, 0, 0.145), (0, 0, 0.135), (0.06, 0, 0.17)], [0.008, 0.012, 0.008], 4, "iron_light")
        mb.plate([(-0.018, 0, 0.145), (0.018, 0, 0.145), (0.01, 0, 0.4), (0, 0, 0.47), (-0.01, 0, 0.4)], 0.008, "iron_light")
        mb.plate([(-0.004, -0.005, 0.17), (0.004, -0.005, 0.17), (0.002, -0.005, 0.38), (-0.002, -0.005, 0.38)], 0.002, "toxic")
        mb.plate([(-0.008, 0, 0.41), (0.008, 0, 0.41), (0, 0, 0.465)], 0.01, "faction_c")  # Blood on the tip.
    else:
        mb.tube((0, 0, 0.0), (0, 0, 0.135), 0.018, sides=4, color="cloth_black")
        mb.plate([(-0.02, 0, 0.14), (0.02, 0, 0.14), (0, 0, 0.47)], 0.012, "iron_light")
    mb.socket("grip", (0, 0, 0.08))
    mb.socket("trail_tip", (0, 0, 0.47))


def spyglass(mb, hq):
    """Morrow's and Lyra's sidearm of choice. A hub prop and a held item on weapon.R."""
    mb.lathe([(0.04, 0.0), (0.04, 0.16), (0.032, 0.17), (0.032, 0.32), (0.026, 0.33), (0.026, 0.48)], _q(hq, 8, 4), lambda i, _j: "brass" if i % 2 == 0 else "leather_dark", smooth=False)
    if hq:
        mb.lathe([(0.044, -0.004), (0.044, 0.018)], 8, "gold", smooth=False)
        mb.lathe([(0.03, 0.47), (0.03, 0.49)], 8, "gold", smooth=False)
    mb.socket("grip", (0, 0, 0.08))


def big_wrench(mb, hq):
    """Dr. Thorne's only weapon."""
    mb.tube((0, 0, 0.0), (0, 0, 0.56), 0.025, 0.03, sides=_q(hq, 6, 4), color="iron_light")
    mb.tube((0, 0, 0.03), (0, 0, 0.2), 0.032, sides=_q(hq, 6, 4), color="wood_red")
    mb.plate([(-0.045, 0, 0.54), (-0.1, 0, 0.62), (-0.1, 0, 0.76), (-0.04, 0, 0.74), (-0.04, 0, 0.66), (0.04, 0, 0.66), (0.04, 0, 0.74), (0.1, 0, 0.76), (0.1, 0, 0.62), (0.045, 0, 0.54)], 0.04, "iron_light")
    if hq:
        with mb.xf(Matrix.Translation((0, 0, 0.47)) @ _x_axis()):
            mb.lathe([(0.034, -0.018), (0.034, 0.018)], 6, "brass", smooth=False)
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0.1, 0, 0.76))


def shadow_staff(mb, hq):
    """Dr. Thorne's staff: black wood, a purple wrap at the grip, and a green stone held in a claw."""
    h = 1.72
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0), (0, 0, h), 0.02, 0.028, sides=sides, color="cloth_black")
    mb.tube((0, 0, 1.08), (0, 0, 1.32), 0.03, sides=sides, color="faction_a")
    for a in range(_q(hq, 3, 2)):
        angle = a * 6.283 / _q(hq, 3, 2)
        x, y = 0.075 * math.cos(angle), 0.075 * math.sin(angle)
        mb.tube((0, 0, h - 0.04), (x, y, h + 0.1), 0.016, 0.008, sides=4, color="cloth_black")
    mb.sphere((0, 0, h + 0.08), 0.062, _q(hq, 8, 4), _q(hq, 4, 3), "faction_b", smooth=hq)
    # Held high on the shaft, so the stone stays clear of his face in the arm's rest pose.
    mb.socket("grip", (0, 0, 1.2))
    mb.socket("trail_tip", (0, 0, h + 0.08))


def shadow_spear(mb, hq):
    """Dr. Thorne's Shadow Spear, conjured out of nothing and thrown: a shaft of black shadow banded with
    violet light and set with backward thorns, a long barbed head whose edge glows, and a spiked butt.
    Lies tip up along +Z, so it can be pointed at a target and thrown."""
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0.12), (0, 0, 1.62), 0.024, 0.02, sides=sides, color="abyss")
    mb.tube((0, 0, 0.11), (0, 0, -0.06), 0.024, 0.003, sides=sides, color="abyss")
    mb.tube((0, 0, 1.58), (0, 0, 1.7), 0.03, 0.042, sides=sides, color="cloth_black")
    for z in ((0.35, 0.75, 1.15, 1.45) if hq else (0.6, 1.2)):
        mb.tube((0, 0, z - 0.015), (0, 0, z + 0.015), 0.03, sides=sides, color="plasma")
    if hq:
        for k in range(6):
            a = k * 2.4
            z = 0.3 + k * 0.2
            mb.tube((0.02 * math.cos(a), 0.02 * math.sin(a), z), (0.075 * math.cos(a), 0.075 * math.sin(a), z - 0.08), 0.012, 0.002, sides=3, color="abyss")
    blade = [(0, 1.66), (0.085, 1.78), (0.06, 2.0), (0, 2.32), (-0.06, 2.0), (-0.085, 1.78)]
    # Two blades crossed, so the head reads from any angle in flight. The glow is the edge of a plate
    # left showing round a thicker black one.
    for turn in ((0.0, math.pi / 2) if hq else (0.0,)):
        with mb.xf(Matrix.Rotation(turn, 4, "Z")):
            mb.plate([(x, 0, z) for x, z in blade], 0.02, "plasma")
            mb.plate([(x * 0.72, 0, 1.66 + (z - 1.66) * 0.9) for x, z in blade], 0.034, "abyss")
            for sign in (1, -1):
                mb.plate([(sign * 0.07, 0, 1.75), (sign * 0.16, 0, 1.6), (sign * 0.05, 0, 1.69)], 0.016, "abyss")
    mb.socket("grip", (0, 0, 0.95))
    mb.socket("trail_tip", (0, 0, 2.32))


def lightning_staff(mb, hq):
    """Ivo's lightning catcher: a makeshift staff of storm-worn wood bound in copper, a copper wire spiralling
    up it, and three brass lightning-rod tines at the top cradling a glass orb of caught, crackling light."""
    h = 1.62
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0), (0, 0, h), 0.022, 0.026, sides=sides, color="wood_mid")
    mb.tube((0, 0, -0.03), (0, 0, 0.06), 0.03, sides=sides, color="iron")  # A grounding ferrule.
    mb.tube((0, 0, 1.0), (0, 0, 1.28), 0.032, sides=sides, color="leather")  # The grip, wrapped in leather.
    for z in ((0.3, 0.62, 0.9, 1.38, 1.5) if hq else (0.6, 1.4)):
        mb.tube((0, 0, z - 0.02), (0, 0, z + 0.02), 0.034, sides=sides, color="rust")
    if hq:
        # A copper wire wound loosely up the shaft.
        coil = [(0.03 * math.cos(k * 1.3), 0.03 * math.sin(k * 1.3), 0.08 + k * 0.075) for k in range(12)]
        mb.path(coil, [0.006] * len(coil), 3, "rust")
    # The head: a brass collar, three tines flaring out, and the orb they hold.
    mb.tube((0, 0, h - 0.02), (0, 0, h + 0.05), 0.03, 0.04, sides=sides, color="brass")
    for k in range(3):
        a = k * 2 * math.pi / 3
        x, y = math.cos(a), math.sin(a)
        mb.path([(0.035 * x, 0.035 * y, h + 0.04), (0.08 * x, 0.08 * y, h + 0.12), (0.06 * x, 0.06 * y, h + 0.24)], [0.011, 0.009, 0.004], _q(hq, 4, 3), "brass")
    mb.sphere((0, 0, h + 0.13), 0.052, _q(hq, 8, 4), _q(hq, 4, 3), "lightning", smooth=hq)
    if hq:
        # Sparks jumping from tine to tine.
        for k in range(3):
            a0, a1 = k * 2 * math.pi / 3 + 0.35, (k + 1) * 2 * math.pi / 3 - 0.35
            p0 = (0.075 * math.cos(a0), 0.075 * math.sin(a0), h + 0.18)
            mid = (0.1 * math.cos((a0 + a1) / 2), 0.1 * math.sin((a0 + a1) / 2), h + 0.2)
            p1 = (0.075 * math.cos(a1), 0.075 * math.sin(a1), h + 0.17)
            mb.path([p0, mid, p1], [0.006, 0.008, 0.005], 3, "lightning")
    mb.socket("grip", (0, 0, 1.14))
    mb.socket("trail_tip", (0, 0, h + 0.13))


def linstock(mb, hq):
    """Hask's linstock: a plain wooden staff with an iron butt spike, a forked iron head with a short spear
    point between the prongs, and hemp slow-match wound round the shaft, clamped in the prongs, its end
    smouldering a hot orange. Shots go off from the glowing match."""
    h = 1.02
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0.05), (0, 0, h), 0.02, 0.017, sides=sides, color="wood_mid")
    mb.tube((0, 0, -0.06), (0, 0, 0.06), 0.004, 0.024, sides=sides, color="iron")  # Butt spike, for planting on deck.
    mb.tube((0, 0, 0.42), (0, 0, 0.62), 0.025, sides=sides, color="leather")  # Grip, worn smooth.
    # The iron head: a socket, two prongs curling out like a serpent's jaws, and a spear point between them.
    mb.tube((0, 0, h - 0.05), (0, 0, h + 0.02), 0.024, 0.02, sides=sides, color="iron")
    mb.tube((0, 0, h + 0.02), (0, 0, h + 0.17), 0.012, 0.001, sides=_q(hq, 4, 3), color="iron_light")  # A true point leaves degenerate tris.
    tips = []
    for sign in (1, -1):
        prong = [(0, 0, h + 0.01), (sign * 0.05, 0, h + 0.04), (sign * 0.075, 0, h + 0.1), (sign * 0.06, 0, h + 0.14)]
        if not hq:
            prong = [prong[0], prong[2], prong[3]]
        mb.path(prong, [0.011, 0.01, 0.008, 0.006][-len(prong):], _q(hq, 4, 3), "iron")
        tips.append(prong[-1])
    # The slow-match: wound down the shaft, up to each prong, ends glowing.
    if hq:
        coil = [(0.026 * math.cos(k * 1.4), 0.026 * math.sin(k * 1.4), h - 0.08 - k * 0.022) for k in range(10)]
        mb.path(coil, [0.008] * len(coil), 3, "rope")
        for x, _, z in tips:
            mb.path([coil[0], (x * 0.6, -0.01, z - 0.07), (x * 1.05, -0.006, z + 0.02)], [0.008, 0.008, 0.007], 3, "rope")
    else:
        mb.tube((0, 0, h - 0.2), (0, 0, h - 0.06), 0.026, sides=sides, color="rope")
    glow = (tips[0][0] * 1.05, -0.006, tips[0][2] + 0.02)
    mb.sphere(glow, 0.02, _q(hq, 6, 4), 3, "ember", smooth=False)
    if hq:
        mb.sphere((tips[1][0] * 1.05, -0.006, tips[1][2] + 0.03), 0.012, 4, 3, "ember", smooth=False)
    mb.socket("grip", (0, 0, 0.52))
    mb.socket("trail_tip", (0, 0, h + 0.17))
    mb.socket("muzzle", glow)


def bone_saw(mb, hq):
    """Wren's bone saw: a turned wooden handle with a brass ferrule, and a curved steel blade, toothed along
    its inner edge and spotted with old blood."""
    sides = _q(hq, 8, 4)
    mb.lathe([(0.018, 0.0), (0.024, 0.02), (0.019, 0.045), (0.025, 0.075), (0.02, 0.11), (0.024, 0.13)] if hq else [(0.02, 0.0), (0.024, 0.07), (0.022, 0.13)], sides, "wood_mid", smooth=False)
    mb.tube((0, 0, 0.13), (0, 0, 0.155), 0.022, 0.018, sides=sides, color="brass")
    # The blade sweeps up and curves forward, in the XZ plane.
    spine = [(0.0, 0.15), (0.012, 0.26), (0.032, 0.36), (0.065, 0.45), (0.11, 0.51)]
    edge = [(-0.038, 0.16), (-0.03, 0.26), (-0.01, 0.35), (0.025, 0.43), (0.11, 0.51)]
    outline = [(x, 0.0, z) for x, z in spine] + [(x, 0.0, z) for x, z in edge[-2::-1]]
    mb.plate(outline, 0.004, "silver")
    if hq:
        for (x0, z0), (x1, z1) in zip(edge[:-1], edge[1:]):
            for k in range(3):
                a, b = k / 3, (k + 0.5) / 3
                p0 = (x0 + (x1 - x0) * a, 0.0, z0 + (z1 - z0) * a)
                p1 = (x0 + (x1 - x0) * b - 0.008, 0.0, z0 + (z1 - z0) * b)
                mb.tube(p0, p1, 0.003, 0.001, sides=3, color="steel")
        for x, z in ((0.005, 0.3), (0.04, 0.42)):
            mb.box((x, -0.003, z), (0.02, 0.002, 0.014), "velvet")
    mb.socket("grip", (0, 0, 0.07))
    mb.socket("trail_tip", (0.11, 0, 0.51))


def scrap_cutlass(mb, hq):
    """Vane's Act 1 blade: a notched, rust-pitted boarding cutlass with a plain iron cross-guard and a grip
    bound in tarred cord. No scabbard; it lives shoved through a belt loop. Edge faces -X, like every cutlass."""
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0.0), (0, 0, 0.035), 0.016, 0.024, sides=sides, color="iron")
    mb.tube((0, 0, 0.035), (0, 0, 0.17), 0.02, sides=sides, color="rope")
    if hq:
        for z in (0.06, 0.1, 0.14):
            mb.tube((0, 0, z - 0.008), (0, 0, z + 0.008), 0.023, sides=sides, color="leather_dark")
    mb.box((0, 0, 0.18), (0.13, 0.03, 0.02), "iron")
    if hq:
        outline = [(-0.024, 0.19), (0.024, 0.19), (0.05, 0.5), (0.09, 0.74), (0.11, 0.86), (0.075, 0.85), (0.04, 0.8), (0.03, 0.77),
                   (0.012, 0.72), (0.0, 0.66), (0.012, 0.64), (-0.012, 0.6), (-0.016, 0.52), (-0.002, 0.5), (-0.024, 0.45),
                   (-0.024, 0.34), (-0.01, 0.32), (-0.024, 0.3)]
        mb.plate([(x, 0, z) for x, z in outline], 0.008, "rust")
        for x, z in ((0.03, 0.4), (0.06, 0.62), (0.015, 0.28)):
            mb.box((x, -0.004, z), (0.022, 0.002, 0.018), "rust_dark")
    else:
        mb.plate([(-0.025, 0, 0.19), (0.025, 0, 0.19), (0.11, 0, 0.86), (0.05, 0, 0.83)], 0.012, "rust")
    mb.socket("grip", (0, 0, 0.1))
    mb.socket("trail_tip", (0.1, 0, 0.86))


def captain_cutlass(mb, hq):
    """Vane's Act 2 blade: a masterwork cutlass, polished steel with a steel basket hilt, a black leather grip
    and a brass pommel. Edge faces -X."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.02), 0.028, sides, 3, "brass", smooth=False)
    mb.tube((0, 0, 0.04), (0, 0, 0.18), 0.018, 0.02, sides=sides, color="leather_dark")
    mb.box((0, 0, 0.19), (0.14, 0.035, 0.02), "silver")
    # The basket: bars sweeping from the guard round the knuckles to the pommel.
    for dy in ((-0.035, 0.0, 0.035) if hq else (0.0,)):
        mb.path([(0.07, dy, 0.19), (0.115, dy * 1.3, 0.12), (0.09, dy, 0.05), (0.03, dy * 0.5, 0.02)], [0.008, 0.008, 0.008, 0.007], _q(hq, 4, 3), "silver")
    if hq:
        mb.plate([(-0.024, 0, 0.2), (0.024, 0, 0.2), (0.05, 0, 0.5), (0.09, 0, 0.76), (0.11, 0, 0.9), (0.075, 0, 0.9), (0.012, 0, 0.74), (-0.024, 0, 0.46)], 0.008, "silver")
        mb.plate([(0.0, -0.005, 0.24), (0.012, -0.005, 0.24), (0.04, -0.005, 0.5), (0.03, -0.005, 0.5)], 0.002, "steel")
    else:
        mb.plate([(-0.025, 0, 0.2), (0.025, 0, 0.2), (0.11, 0, 0.9), (0.05, 0, 0.86)], 0.012, "silver")
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0.1, 0, 0.9))


def king_cutlass(mb, hq):
    """Vane's Act 3 blade: a legendary cutlass with a swept golden guard, a crimson grip, and gold runes etched
    down a long polished blade. Edge faces -X."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.02), 0.032, sides, 3, "gold", smooth=False)
    mb.tube((0, 0, 0.04), (0, 0, 0.19), 0.019, 0.021, sides=sides, color="gem_red")
    if hq:
        for z in (0.08, 0.15):
            mb.tube((0, 0, z - 0.006), (0, 0, z + 0.006), 0.024, sides=sides, color="gold")
    mb.box((0, 0, 0.2), (0.16, 0.035, 0.022), "gold")
    for sign in ((1, -1) if hq else (1,)):
        mb.path([(sign * 0.08, 0, 0.2), (sign * 0.125, 0, 0.13), (sign * 0.095, 0, 0.05), (sign * 0.03, 0, 0.02)] if sign > 0 else [(-0.08, 0, 0.2), (-0.11, 0, 0.25), (-0.09, 0, 0.29)],
                [0.01, 0.011, 0.01, 0.008] if sign > 0 else [0.01, 0.008, 0.004], _q(hq, 4, 3), "gold")
    if hq:
        mb.plate([(-0.026, 0, 0.21), (0.026, 0, 0.21), (0.055, 0, 0.55), (0.1, 0, 0.82), (0.12, 0, 0.98), (0.08, 0, 0.97), (0.012, 0, 0.8), (-0.026, 0, 0.5)], 0.008, "silver")
        for k in range(5):
            z = 0.28 + 0.11 * k
            x = 0.008 + 0.04 * (z - 0.21) / 0.6
            mb.box((x, -0.005, z), (0.014, 0.002, 0.03 if k % 2 else 0.018), "gold")
    else:
        mb.plate([(-0.026, 0, 0.21), (0.026, 0, 0.21), (0.12, 0, 0.98), (0.05, 0, 0.92)], 0.012, "silver")
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0.11, 0, 0.98))


def sword_cane(mb, hq):
    """Ashgrave's sword-cane, half-drawn: a silver skull pommel on a black grip, a slender blade showing, and the
    black lacquered cane that sheathes the rest, tipped in silver. Stands on the pommel, like every blade."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.03), (0.028, 0.03, 0.032), sides, _q(hq, 4, 3), "silver", smooth=hq)
    if hq:
        for x in (-0.011, 0.011):
            mb.sphere((x, -0.026, 0.035), 0.007, 4, 3, "eye_dark", smooth=False)
        mb.box((0, -0.02, 0.012), (0.024, 0.012, 0.008), "silver")
    mb.tube((0, 0, 0.055), (0, 0, 0.15), 0.015, 0.016, sides=sides, color="cloth_black")
    mb.tube((0, 0, 0.15), (0, 0, 0.165), 0.02, sides=sides, color="silver")
    mb.plate([(-0.008, 0, 0.165), (0.008, 0, 0.165), (0.007, 0, 0.42), (-0.007, 0, 0.42)], 0.004, "silver")
    mb.tube((0, 0, 0.42), (0, 0, 0.44), 0.019, sides=sides, color="silver")
    mb.tube((0, 0, 0.44), (0, 0, 0.92), 0.017, 0.014, sides=sides, color="cloth_black")
    mb.tube((0, 0, 0.918), (0, 0, 0.95), 0.0155, 0.009, sides=sides, color="silver")  # Not sharing the sheath's end ring.
    mb.socket("grip", (0, 0, 0.1))
    mb.socket("trail_tip", (0, 0, 0.95))


def gilded_rapier(mb, hq):
    """Thrace's rapier: a long, slender blade under a gilded swept hilt, bars curling round the hand, long
    straight quillons, a black wire-bound grip and a gold pommel. Stands on the pommel, like every blade."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.022), 0.024, sides, 3, "gold", smooth=False)
    mb.tube((0, 0, 0.04), (0, 0, 0.15), 0.014, 0.016, sides=sides, color="cloth_black")
    if hq:
        for z in (0.07, 0.1, 0.13):
            mb.tube((0, 0, z - 0.004), (0, 0, z + 0.004), 0.018, sides=sides, color="gold")
    mb.tube((-0.11, 0, 0.165), (0.11, 0, 0.165), 0.008, 0.006, sides=_q(hq, 4, 3), color="gold")
    for dy, lean in ((-0.03, 0.0), (0.0, 0.02), (0.03, 0.0)) if hq else ((0.0, 0.02),):
        mb.path([(0.03, dy, 0.17), (0.075 + lean, dy * 1.4, 0.13), (0.07, dy * 1.2, 0.07), (0.025, dy * 0.5, 0.025)], [0.006, 0.006, 0.006, 0.005], _q(hq, 4, 3), "gold")
    if hq:
        mb.path([(-0.03, 0, 0.17), (-0.06, 0, 0.21), (-0.04, 0, 0.24)], [0.006, 0.005, 0.003], 4, "gold")
    mb.plate([(-0.009, 0, 0.17), (0.009, 0, 0.17), (0.005, 0, 1.0), (0.0, 0, 1.06), (-0.005, 0, 1.0)], 0.005, "silver")
    mb.socket("grip", (0, 0, 0.09))
    mb.socket("trail_tip", (0, 0, 1.06))


def fleet_cutlass(mb, hq):
    """Ria's cutlass: bright and well kept, a polished blade under a brass guard and knuckle-bow, the grip wrapped
    in red cord. Edge faces -X, like every cutlass."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.025), 0.027, sides, 3, "brass", smooth=False)
    mb.tube((0, 0, 0.045), (0, 0, 0.17), 0.018, 0.02, sides=sides, color="gem_red")
    if hq:
        for z in (0.07, 0.11, 0.15):
            mb.tube((0, 0, z - 0.005), (0, 0, z + 0.005), 0.022, sides=sides, color="faction_c")
    mb.box((0, 0, 0.18), (0.14, 0.03, 0.022), "brass")
    mb.path([(0.07, 0, 0.18), (0.11, 0, 0.1), (0.028, 0, 0.026)], [0.009, 0.009, 0.008], _q(hq, 4, 3), "brass")  # Meets the pommel.
    if hq:
        mb.plate([(-0.024, 0, 0.19), (0.024, 0, 0.19), (0.05, 0, 0.5), (0.09, 0, 0.74), (0.11, 0, 0.87), (0.075, 0, 0.87), (0.012, 0, 0.72), (-0.024, 0, 0.45)], 0.008, "silver")
    else:
        mb.plate([(-0.025, 0, 0.19), (0.025, 0, 0.19), (0.11, 0, 0.87), (0.05, 0, 0.84)], 0.012, "silver")
    mb.socket("grip", (0, 0, 0.1))
    mb.socket("trail_tip", (0.1, 0, 0.87))


def blunderbuss(mb, hq):
    """Mirren's blunderbuss: a short, fat brass barrel flaring into a wide bell mouth, a walnut stock and an iron
    lock. Muzzle towards +Z and top towards +X, like every gun, so it aims along the arm on the gun.R bone."""
    upright = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    with mb.xf(upright):
        z = 0.21
        sides = _q(hq, 8, 5)
        mb.tube((0, 0.1, z), (0, -0.3, z), 0.026, 0.03, sides=sides, color="brass")
        with mb.xf(Matrix.Translation((0, -0.3, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
            # The bell starts just inside the barrel: sharing the barrel's end ring would weld into a doubled cap.
            mb.lathe([(0.027, -0.012), (0.042, 0.06), (0.072, 0.11)] if hq else [(0.027, -0.012), (0.07, 0.11)], sides, "brass", smooth=False, caps=(False, False))
            if hq:
                mb.lathe([(0.062, 0.108), (0.05, 0.1)], sides, "eye_dark", smooth=False, caps=(False, True))
        if hq:
            for y in (0.05, -0.12):
                mb.tube((0, y + 0.01, z), (0, y - 0.01, z), 0.034, sides=sides, color="brass")
            mb.box((0.03, 0.06, z + 0.012), (0.014, 0.09, 0.034), "iron")
            mb.tube((0.03, 0.085, z + 0.02), (0.03, 0.05, z + 0.065), 0.007, sides=3, color="iron_light")
        mb.path([(0, 0.08, z - 0.02), (0, 0.15, z - 0.07), (0, 0.22, z - 0.17), (0, 0.23, z - 0.22)], [0.026, 0.028, 0.034, 0.036], sides, "wood_mid")
        mb.socket("grip", (0, 0.16, z - 0.12))
        mb.socket("muzzle", (0, -0.42, z))


def regulator_key(mb, hq):
    """Odessa's Lift-Core regulator key, half wrench and half sceptre: a long brass shaft with a leather grip and a
    T-handle at the foot, an open wrench jaw at the head cradling a crystal that glows faint blue from the core."""
    sides = _q(hq, 6, 4)
    mb.tube((-0.07, 0, 0.02), (0.07, 0, 0.02), 0.014, sides=sides, color="brass")
    mb.tube((0, 0, 0.0), (0, 0, 0.98), 0.016, 0.014, sides=sides, color="brass")
    mb.tube((0, 0, 0.3), (0, 0, 0.5), 0.022, sides=sides, color="leather_dark")
    if hq:
        for z in (0.6, 0.75, 0.88):
            mb.tube((0, 0, z - 0.01), (0, 0, z + 0.01), 0.022, sides=sides, color="gold_dark")
    mb.tube((0, 0, 0.97), (0, 0, 1.02), 0.028, 0.032, sides=sides, color="brass")
    for sign in (1, -1):
        jaw = [(sign * 0.025, 0, 1.01), (sign * 0.06, 0, 1.06), (sign * 0.055, 0, 1.13), (sign * 0.03, 0, 1.15)]
        mb.path(jaw if hq else jaw[::3], [0.014, 0.013, 0.011, 0.008][: 4 if hq else 2], _q(hq, 4, 3), "brass")
    mb.sphere((0, 0, 1.09), (0.03, 0.03, 0.045), _q(hq, 6, 4), 3, "liftstone", smooth=False)
    mb.socket("grip", (0, 0, 0.4))
    mb.socket("trail_tip", (0, 0, 1.12))


def weather_staff(mb, hq):
    """Tobin's stormcaller weather-staff: a tall, weathered wooden staff topped with a brass spindle, three
    anemometer cups on arms that spin in the wind, and a brass wind vane above them."""
    h = 1.66
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0), (0, 0, h), 0.024, 0.02, sides=sides, color="wood_mid")
    mb.tube((0, 0, -0.03), (0, 0, 0.04), 0.028, sides=sides, color="iron")
    mb.tube((0, 0, 1.0), (0, 0, 1.24), 0.03, sides=sides, color="rope")
    mb.tube((0, 0, h - 0.02), (0, 0, h + 0.2), 0.008, sides=_q(hq, 4, 3), color="brass")
    mb.sphere((0, 0, h + 0.04), 0.026, sides, 3, "brass", smooth=False)
    for k in range(3):
        a = 2 * math.pi * k / 3
        arm_end = (0.11 * math.cos(a), 0.11 * math.sin(a), h + 0.06)
        mb.tube((0, 0, h + 0.06), arm_end, 0.005, sides=3, color="brass")
        with mb.xf(Matrix.Translation(arm_end) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")):
            mb.lathe([(0.004, -0.022), (0.026, 0.0)] if not hq else [(0.004, -0.024), (0.022, -0.012), (0.028, 0.004)], sides, "brass", smooth=False, caps=(True, False))
    # The wind vane: an arrow with a broad tail fin.
    mb.tube((-0.13, 0, h + 0.17), (0.12, 0, h + 0.17), 0.006, sides=_q(hq, 4, 3), color="brass")
    mb.plate([(0.12, 0, h + 0.17), (0.07, 0, h + 0.2), (0.07, 0, h + 0.14)], 0.005, "brass")
    mb.plate([(-0.08, 0, h + 0.17), (-0.15, 0, h + 0.24), (-0.16, 0, h + 0.11)], 0.004, "brass")
    mb.socket("grip", (0, 0, 1.12))
    mb.socket("trail_tip", (0, 0, h + 0.2))


def driftwood_lyre(mb, hq):
    """Lyra's lyre: two curved driftwood arms, a pale bone crossbar and horn tips, gold strings, and feathers
    and wind chimes hanging from the crossbar."""
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, -0.1), (0, 0, 0.06), 0.02, sides=sides, color="wood_mid")  # A short handle, to hold it by.
    mb.box((0, 0, 0.12), (0.26, 0.08, 0.16), "wood_light")
    for sign in (1, -1):
        mb.path([(sign * 0.1, 0, 0.16), (sign * 0.18, 0, 0.32), (sign * 0.11, 0, 0.5)], [0.03, 0.026, 0.02], sides, "wood_light")
        mb.tube((sign * 0.11, 0, 0.5), (sign * 0.16, 0, 0.6), 0.018, 0.003, sides=sides, color="enamel")
    mb.tube((-0.14, 0, 0.47), (0.14, 0, 0.47), 0.014, sides=sides, color="enamel")
    for x in (-0.06, -0.02, 0.02, 0.06) if hq else (-0.04, 0.04):
        mb.tube((x, -0.01, 0.2), (x, -0.01, 0.47), 0.003, sides=3, color="gold")
    for sign, color in ((1, "enamel"), (-1, "wood_light")):
        mb.tube((sign * 0.13, -0.01, 0.465), (sign * 0.14, -0.01, 0.42), 0.003, sides=3, color="leather_dark")
        mb.plate([(sign * 0.13, -0.012, 0.42), (sign * 0.15, -0.012, 0.42), (sign * 0.15, -0.012, 0.3), (sign * 0.14, -0.012, 0.28)], 0.008, color)
    if hq:
        for k, x in enumerate((-0.09, 0.09)):
            mb.tube((x, -0.02, 0.46), (x, -0.02, 0.4 - 0.02 * k), 0.002, sides=3, color="leather_dark")
            mb.tube((x, -0.02, 0.4 - 0.02 * k), (x, -0.02, 0.33 - 0.02 * k), 0.008, sides=4, color="silver")
    mb.socket("grip", (0, 0, -0.03))
    mb.socket("trail_tip", (0, 0, 0.6))


def armada_halberd(mb, hq):
    """Royal Guard polearm. Long enough to read on-screen behind the group in the upper-deck brawl."""
    h = 1.95
    mb.tube((0, 0, 0), (0, 0, h), 0.022, 0.018, sides=_q(hq, 6, 4), color="navy")
    mb.tube((0, 0, 0), (0, 0, 0.05), 0.028, sides=_q(hq, 6, 4), color="gold")
    mb.plate([(0.015, 0, h - 0.32), (0.25, 0, h - 0.28), (0.3, 0, h - 0.08), (0.11, 0, h - 0.12), (0.015, 0, h - 0.06)], 0.012, "silver")
    mb.plate([(-0.015, 0, h - 0.28), (-0.18, 0, h - 0.22), (-0.015, 0, h - 0.12)], 0.012, "gold")
    mb.plate([(-0.022, 0, h - 0.04), (0.022, 0, h - 0.04), (0, 0, h + 0.3)], 0.01, "silver")
    if hq:
        mb.lathe([(0.03, h - 0.42), (0.03, h - 0.34)], 6, "gold", smooth=False)
        mb.plate([(0.0, -0.02, h - 0.4), (0.12, -0.02, h - 0.52), (0.0, -0.02, h - 0.72)], 0.008, "faction_a")
    mb.socket("grip", (0, 0, 0.75))
    mb.socket("trail_tip", (0.3, 0, h - 0.08))


def armada_musket(mb, hq):
    """Standard Armada long gun. Oriented for gun.R, gripped at the trigger."""
    upright = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    with mb.xf(upright):
        z = 0.1
        mb.tube((0, 0.2, z), (0, -0.92, z), 0.018, 0.016, sides=_q(hq, 6, 4), color="iron")
        mb.path([(0, 0.0, z - 0.02), (0, 0.22, z - 0.03), (0, 0.42, z - 0.1), (0, 0.48, z - 0.13)], [0.024, 0.028, 0.038, 0.042], _q(hq, 6, 4), "wood_red")
        if hq:
            mb.box((0.026, 0.12, z + 0.01), (0.012, 0.09, 0.03), "brass")
            mb.tube((0, -0.92, z - 0.03), (0, -1.15, z - 0.03), 0.01, 0.002, sides=3, color="silver")
            for y in (-0.6, -0.1):
                with mb.xf(Matrix.Translation((0, y, z)) @ _y_axis()):
                    mb.lathe([(0.021, -0.008), (0.021, 0.008)], 6, "brass", smooth=False)
        mb.socket("grip", (0, 0.1, z - 0.06))
        mb.socket("muzzle", (0, -0.92, z))


def gatling_gun(mb, hq):
    """Rook's gatling gun, without its barrels: an iron receiver with a brass ammo drum on top, a wooden
    pistol grip, a carry handle and a crank. The spinning barrel cluster (SM_Prop_GatlingBarrels) mounts at the
    'barrel_hub' socket and points the way the gun does. Oriented for gun.R like the hand mortar."""
    upright = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    with mb.xf(upright):
        z = 0.2
        mb.box((0, 0.13, z), (0.17, 0.28, 0.19), "iron")
        mb.box((0, 0.13, z - 0.1), (0.12, 0.22, 0.03), "iron_light")
        mb.tube((-0.075, 0.1, z + 0.17), (0.075, 0.1, z + 0.17), 0.1, sides=_q(hq, 10, 6), color="brass")
        if hq:
            for x in (-0.078, 0.078):
                mb.tube((x - 0.004, 0.1, z + 0.17), (x + 0.004, 0.1, z + 0.17), 0.104, sides=10, color="iron")
        # The shroud the barrels turn in.
        with mb.xf(Matrix.Translation((0, 0.0, z)) @ _y_axis()):
            mb.lathe([(0.085, 0.0), (0.095, 0.03), (0.095, 0.06)], _q(hq, 10, 6), "iron_light", smooth=False)
        mb.path([(0, 0.22, z - 0.08), (0, 0.27, z - 0.17), (0, 0.3, z - 0.27)], [0.032, 0.03, 0.034], _q(hq, 6, 4), "wood_mid")
        mb.path([(0, 0.24, z + 0.1), (0, 0.18, z + 0.3), (0, -0.02, z + 0.3), (0, -0.06, z + 0.1)], [0.016] * 4, _q(hq, 4, 3), "iron")
        mb.path([(0.09, 0.2, z), (0.16, 0.2, z), (0.16, 0.27, z - 0.06)], [0.012, 0.012, 0.012], _q(hq, 4, 3), "iron")
        mb.sphere((0.16, 0.27, z - 0.08), 0.022, _q(hq, 6, 4), 3, "wood_dark", smooth=False)
        mb.socket("grip", (0, 0.28, z - 0.2))
        mb.socket("barrel_hub", (0, -0.045, z))
        mb.socket("muzzle", (0, -0.86, z))


def gatling_barrels(mb, hq):
    """The gatling's barrel cluster, which spins as it fires: barrels in a ring round a spindle, held by two
    brass clamps. Built up +Z from its hub, so it points the way the gun does once mounted at 'barrel_hub'."""
    length = 0.8
    count = _q(hq, 6, 4)
    mb.tube((0, 0, 0), (0, 0, length - 0.02), 0.022, sides=_q(hq, 6, 4), color="iron_light")
    for k in range(count):
        a = 2 * math.pi * k / count
        x, y = 0.05 * math.cos(a), 0.05 * math.sin(a)
        mb.tube((x, y, 0.0), (x, y, length), 0.017, sides=_q(hq, 6, 3), color="steel")
        if hq:
            mb.tube((x, y, length - 0.005), (x, y, length + 0.004), 0.009, sides=4, color="eye_dark")
    for z in ((0.32, 0.72) if hq else (0.6,)):
        mb.tube((0, 0, z - 0.02), (0, 0, z + 0.02), 0.075, sides=_q(hq, 10, 6), color="brass")
    mb.socket("muzzle", (0, 0, length))


def bomb(mb, hq):
    """Rook's bomb for his Bomb Charge: a round black iron shell with a brass fuse cap and a lit fuse.
    Held out from the palm on weapon.R, with sparks at the 'fuse' socket."""
    mb.sphere((0, 0, 0.17), 0.155, _q(hq, 12, 6), _q(hq, 8, 4), "iron", smooth=hq)
    mb.tube((0, 0, 0.3), (0, 0, 0.36), 0.045, sides=_q(hq, 8, 5), color="brass")
    if hq:
        mb.tube((-0.002, 0, 0.17), (0.002, 0, 0.17), 0.158, sides=12, color="iron_light")
    fuse = [(0, 0, 0.36), (0.02, 0, 0.41), (0.06, 0, 0.44), (0.1, 0, 0.43)]
    mb.path(fuse, [0.009] * len(fuse), _q(hq, 4, 3), "rope")
    mb.sphere((0.11, 0, 0.43), 0.018, _q(hq, 6, 4), 3, "ember", smooth=False)
    mb.socket("grip", (0, 0, 0.0))
    mb.socket("fuse", (0.11, 0, 0.43))


def wind_blade(mb, hq):
    """One of Lyra's Gale Slash blades: a flat crescent of solid wind, bright at its cutting edge, with thinner
    crescents trailing behind it. Lies flat, its edge bulging towards the front (-Y), so it can be rolled to any
    angle in flight."""
    def crescent(scale, back, thickness, color):
        n = _q(hq, 10, 5)
        outer = [(1.0 * scale * math.sin(a), back - 0.35 * scale * math.cos(a)) for a in (math.pi * (k / n - 0.5) for k in range(n + 1))]
        inner = [(0.86 * scale * math.sin(a), back - 0.12 * scale * math.cos(a) + 0.02) for a in (math.pi * (k / n - 0.5) for k in range(n, -1, -1))]
        mb.plate([(x, y, 0) for x, y in outer + inner], thickness, color)

    crescent(0.6, 0.0, 0.03, "wind")
    crescent(0.56, 0.008, 0.045, "cloud")
    if hq:
        crescent(0.48, 0.14, 0.02, "wind")
        crescent(0.36, 0.26, 0.015, "wind")
    mb.socket("edge", (0, -0.21, 0))


def music_note(mb, hq):
    """A glowing eighth note, flat and two-sided, for Lyra's songs. Stands on its head."""
    with mb.xf(Matrix.Rotation(-0.35, 4, "Y")):
        mb.sphere((0, 0, 0.06), (0.075, 0.03, 0.055), _q(hq, 10, 6), _q(hq, 4, 3), "lamp", smooth=False)
    mb.box((0.062, 0, 0.24), (0.022, 0.022, 0.36), "lamp")
    flag = [(0.05, 0, 0.42), (0.17, 0, 0.32), (0.15, 0, 0.22), (0.12, 0, 0.3), (0.05, 0, 0.36)]
    mb.plate(flag, 0.022, "lamp")
    mb.socket("centre", (0.03, 0, 0.2))


def tornado(mb, hq):
    """Storm Ballad's tornado: a funnel of wind ribbons twisting up from a narrow foot to a wide crown, with a
    pale core. Spun about its axis in game. About 4 m tall."""
    height = 4.2
    turns = 2.5
    ribbons = _q(hq, 4, 2)
    steps = _q(hq, 20, 12)
    for r in range(ribbons):
        phase = 2 * math.pi * r / ribbons
        points, radii = [], []
        for k in range(steps + 1):
            t = k / steps
            a = phase + 2 * math.pi * turns * t
            radius = 0.25 + 1.55 * t ** 1.4
            points.append((radius * math.cos(a), radius * math.sin(a), height * t))
            radii.append(0.05 + 0.12 * t)
        mb.path(points, radii, _q(hq, 4, 3), "wind" if r % 2 == 0 else "cloud")
    if hq:
        mb.lathe([(0.12, 0.0), (0.3, height * 0.45), (0.55, height * 0.8), (0.02, height * 0.82)], 8, "cloud_shade", smooth=True, caps=(True, False))
    mb.socket("crown", (0, 0, height))


def sable_bow(mb, hq):
    """Sable's recurve bow in hand, the same as the one on her back: pale wood limbs with steel brackets,
    the tips curling away from her, venom on the upper limb, a taut string. Stands upright with its belly
    towards her (+Y) and its back to the target (-Y), gripped at the middle."""
    limb = [(0, 0.0, 0.0), (0, -0.05, 0.22), (0, -0.04, 0.48), (0, 0.02, 0.62), (0, -0.03, 0.7)]
    for sign in (1, -1):
        points = [(x, y, sign * z) for x, y, z in limb]
        mb.path(points, [0.03, 0.026, 0.02, 0.014, 0.01], _q(hq, 5, 3), "wood_light")
        if hq:
            mb.tube((0, -0.05, sign * 0.2), (0, -0.05, sign * 0.26), 0.032, sides=5, color="steel")
    mb.tube((0, 0.0, -0.1), (0, 0.0, 0.1), 0.036, sides=_q(hq, 6, 4), color="leather_dark")
    mb.tube((0, 0.015, 0.66), (0, 0.015, -0.66), 0.005, sides=3, color="canvas")
    if hq:
        mb.sphere((0, -0.05, 0.56), (0.012, 0.012, 0.022), 4, 3, "grass", smooth=False)
    mb.socket("grip", (0, 0, 0))
    mb.socket("nock", (0, 0.015, 0))


def poison_arrow(mb, hq):
    """One of Sable's poison arrows: a dark shaft, green fletching and a barbed head wet with venom. Points
    up +Z, tip at the top, so it can be turned to fly point first."""
    sides = _q(hq, 4, 3)
    mb.tube((0, 0, 0), (0, 0, 0.62), 0.008, sides=sides, color="cloth_black")
    for k in range(_q(hq, 3, 2)):
        a = 2 * math.pi * k / _q(hq, 3, 2)
        x, y = math.cos(a), math.sin(a)
        mb.plate([(0.006 * x, 0.006 * y, 0.02), (0.045 * x, 0.045 * y, 0.05), (0.04 * x, 0.04 * y, 0.14), (0.006 * x, 0.006 * y, 0.15)], 0.004, "grass")
    mb.tube((0, 0, 0.6), (0, 0, 0.72), 0.024, 0.002, sides=sides, color="toxic")
    if hq:
        mb.sphere((0, 0, 0.64), 0.02, 4, 3, "toxic_dark", smooth=False)
    mb.socket("tip", (0, 0, 0.72))


def fireball(mb, hq):
    """Ivo's fireball: a white-hot core in a shell of flame, with tongues of fire streaming back from it. Flies
    towards +Z, so its trail hangs below its centre in the model."""
    centre = (0, 0, 0.55)
    mb.sphere(centre, 0.2, _q(hq, 10, 6), _q(hq, 6, 4), "lamp", smooth=hq)
    mb.sphere((0, 0, 0.52), (0.27, 0.27, 0.3), _q(hq, 10, 6), _q(hq, 6, 4), "ember", smooth=hq)
    tongues = _q(hq, 7, 4)
    for k in range(tongues):
        a = 2 * math.pi * k / tongues
        x, y = math.cos(a), math.sin(a)
        length = 0.35 + 0.15 * ((k * 7) % 3)
        mb.path([(0.2 * x, 0.2 * y, 0.5), (0.16 * x, 0.16 * y, 0.5 - length * 0.5), (0.05 * x, 0.05 * y, 0.5 - length)],
                [0.09, 0.06, 0.012], _q(hq, 5, 3), "ember" if k % 2 == 0 else "lamp")
    mb.socket("centre", centre)


def trap_door(mb, hq):
    """A deck trap door's frame, lying on the deck with the dark hole below it. The lid is its own prop
    (SM_Prop_TrapDoorLid) so it can swing open on its hinge: mount the lid's 'hinge' on this one's 'hinge'.
    The hinge runs along the back edge (+Y), so the lid opens towards the back and the front is clear."""
    half, rim = 0.55, 0.08
    mb.box((0, 0, 0.004), (2 * half, 2 * half, 0.008), "abyss")
    for x, y, sx, sy in ((0, half, 2 * half + 2 * rim, rim), (0, -half, 2 * half + 2 * rim, rim), (half, 0, rim, 2 * half), (-half, 0, rim, 2 * half)):
        mb.box((x, y, 0.02), (sx, sy, 0.04), "wood_dark")
    if hq:
        for x in (-half - rim * 0.5, half + rim * 0.5):
            for y in (-half, half):
                mb.box((x, y, 0.045), (0.05, 0.05, 0.012), "iron")
    mb.socket("hinge", (0, half - 0.02, 0.04))
    mb.socket("centre", (0, 0, 0.0))


def tankard(mb, hq):
    """A wooden ale tankard bound in iron, held by its handle: the prologue toast on the Gale's deck. A held item on
    weapon.R; the handle runs along Z through 'grip', so the mug stands upright in a raised fist."""
    sides = _q(hq, 10, 6)
    # The mug sits beside the handle, on +X of the grip, its base level with the handle's foot.
    cx = 0.085
    with mb.xf(Matrix.Translation((cx, 0, -0.07))):
        mb.lathe([(0.055, 0.0), (0.06, 0.01), (0.062, 0.15), (0.058, 0.16)], sides, "wood_mid", smooth=hq)
        mb.lathe([(0.064, 0.012), (0.064, 0.03)], sides, "iron", smooth=False, caps=(False, False))
        mb.lathe([(0.065, 0.12), (0.065, 0.138)], sides, "iron", smooth=False, caps=(False, False))
        # Ale up to the brim, with a head of foam.
        mb.lathe([(0.052, 0.155), (0.0, 0.17)], sides, "canvas", smooth=hq)
    # Handle: an iron loop on the mug's -X side, joined top and bottom.
    mb.path([(cx - 0.06, 0, 0.055), (0.0, 0, 0.05), (-0.01, 0, 0.0), (0.0, 0, -0.04), (cx - 0.06, 0, -0.045)],
            [0.011] * 5, _q(hq, 5, 3), "iron")
    mb.socket("grip", (-0.005, 0, 0.0))
    mb.socket("trail_tip", (cx, 0, 0.1))


def ladle(mb, hq):
    """Tilda's big dented steel soup ladle, held in the right fist on weapon.R. Tilted forward (+X) and slightly
    outward (-Y) with the bowl gripped closer to the fist so it clears her face and kerchief from either side."""
    hold_xf = Matrix.Rotation(math.radians(34), 4, "X") @ Matrix.Rotation(math.radians(-12), 4, "Y")
    with mb.xf(hold_xf):
        # Flattened handle tail below the grip, with a dark hanging-hole dimple on HQ.
        tail = [(0, 0, -0.175), (0, 0, -0.085), (0, 0, 0.0)]
        mb.path(tail, [0.017, 0.014, 0.012], _q(hq, 6, 4), "silver")
        if hq:
            mb.box((0, 0, -0.15), (0.022, 0.012, 0.044), "silver", top_scale=0.82)
            with mb.xf(Matrix.Translation((0, -0.007, -0.152)) @ _y_axis()):
                mb.lathe([(0.0055, -0.003), (0.0055, 0.003)], 6, "iron", smooth=False)
            with mb.xf(Matrix.Translation((0, 0.007, -0.152)) @ _y_axis()):
                mb.lathe([(0.0055, -0.003), (0.0055, 0.003)], 6, "iron", smooth=False)

        # Shortened upper shaft rising straight into the lower-back wall of the bowl solid.
        shaft = [(0, 0.0, 0.0), (0, -0.002, 0.07), (0, -0.008, 0.13), (0, -0.013, 0.16), (0, -0.020, 0.178)]
        shaft_r = [0.0115, 0.011, 0.010, 0.011, 0.013]
        mb.path(shaft if hq else [shaft[0], shaft[2], shaft[4]], shaft_r if hq else [0.012, 0.0105, 0.0125], _q(hq, 6, 4), "silver")
        if hq:
            # Weld collar seated cleanly at the junction between shaft and bowl bottom rim.
            mb.sphere((0, -0.015, 0.168), (0.018, 0.017, 0.017), 6, 3, "iron_light", smooth=False)

        # Deep thick-walled round soup bowl (0.080 rim radius, watertight closed lathe).
        sides = _q(hq, 12, 8)
        if hq:
            profile = [
                (0.0, 0.0),
                (0.038, 0.007),
                (0.064, 0.023),
                (0.076, 0.047),
                (0.080, 0.074),
                (0.071, 0.077),
                (0.066, 0.069),
                (0.059, 0.045),
                (0.043, 0.025),
                (0.020, 0.016),
                (0.0, 0.013),
            ]
            # Brushed silver outer with subtle dented facets; shaded iron_light->iron basin so the hollow reads clearly.
            paint = lambda i, j: "iron" if i >= 8 else ("iron_light" if i >= 6 or (i, j) in ((2, 3), (3, 7), (1, 9)) else "silver")
        else:
            profile = [
                (0.0, 0.0),
                (0.056, 0.018),
                (0.080, 0.072),
                (0.068, 0.074),
                (0.045, 0.027),
                (0.0, 0.013),
            ]
            paint = lambda i, _j: "iron" if i >= 4 else ("iron_light" if i == 3 else "silver")

        # Tilted 56 deg relative to the shaft (so with +34 deg cant, the mouth opens forward and slightly upward in Talk).
        bowl_xf = Matrix.Translation((0, 0.014, 0.225)) @ Matrix.Rotation(math.radians(56), 4, "X")
        with mb.xf(bowl_xf):
            mb.lathe(profile, sides, paint, smooth=hq, caps=(False, False))

    mb.socket("grip", (0, 0, 0.0))
    mb.socket("trail_tip", hold_xf @ Vector((0, -0.035, 0.285)))


def soldering_iron(mb, hq):
    """Jory's copper-and-iron soldering/brazing iron, held in the right fist on weapon.R. Gently canted forward (+X)
    and outward (-Y) so the glowing tip clears his face and slouch-hat brim during Talk and Work gestures."""
    hold_xf = Matrix.Rotation(math.radians(20), 4, "X") @ Matrix.Rotation(math.radians(-10), 4, "Y")
    sides = _q(hq, 10, 6)
    with mb.xf(hold_xf):
        # Short dark power/fuel cord stub hanging below the wooden handle.
        cord = [(0, 0, -0.095), (0.004, 0.006, -0.12), (0.008, 0.015, -0.145)]
        mb.path(cord if hq else [cord[0], cord[2]], [0.006] * (3 if hq else 2), _q(hq, 5, 3), "cloth_black")
        # Turned wooden handle with brass end cap and red cloth grip wrap.
        handle_prof = [
            (0.011, -0.095),
            (0.017, -0.088),
            (0.016, -0.052),
            (0.019, -0.042),
            (0.019, 0.042),
            (0.017, 0.052),
            (0.021, 0.072),
            (0.015, 0.078),
        ] if hq else [
            (0.012, -0.095),
            (0.018, -0.045),
            (0.018, 0.045),
            (0.02, 0.075),
        ]
        if hq:
            paint_h = lambda i, _j: "brass" if i == 0 else ("wood_red" if 3 <= i <= 4 else "wood_mid")
        else:
            paint_h = lambda i, _j: "wood_red" if i == 1 else "wood_mid"
        mb.lathe(handle_prof, sides, paint_h, smooth=hq)
        if hq:
            # Slight tape-wrap bands over the grip section for comic silhouette detail.
            for z in (-0.025, 0.0, 0.025):
                mb.lathe([(0.0205, z - 0.004), (0.0205, z + 0.004)], sides, "wood_red", smooth=False, caps=(False, False))
        # Brass/steel ferrule collar meeting the slender steel shaft.
        mb.lathe([(0.014, 0.076), (0.015, 0.092), (0.011, 0.098)], sides, "iron_light", smooth=False)
        # Slender brushed steel shaft.
        mb.tube((0, 0, 0.095), (0, 0, 0.188), 0.009, 0.0085, sides=_q(hq, 8, 5), color="silver")
        # Heat-blued steel/copper heating barrel tapering to a warm glowing ember tip.
        barrel_prof = [
            (0.009, 0.185),
            (0.013, 0.194),
            (0.014, 0.236),
            (0.011, 0.252),
            (0.008, 0.268),
            (0.003, 0.285),
        ] if hq else [
            (0.01, 0.185),
            (0.014, 0.235),
            (0.009, 0.262),
            (0.003, 0.285),
        ]
        if hq:
            paint_b = lambda i, _j: "ember" if i >= 3 else ("rust" if i == 2 else "steel")
        else:
            paint_b = lambda i, _j: "ember" if i >= 2 else "steel"
        mb.lathe(barrel_prof, sides, paint_b, smooth=hq)
    mb.socket("grip", (0, 0, 0.0))
    mb.socket("trail_tip", hold_xf @ Vector((0, 0, 0.285)))


def soup_bowl(mb, hq):
    """Enamel soup bowl carried by the Girl in the Kindly Ida ward: closed-pole cream bowl with a rolled slate-blue
    rim (faction_c) and warm broth surface inside, held in the right hand on weapon.R."""
    sides = _q(hq, 14, 8)
    # Offset forward & level so the right hand cradles the underside/outer rim cleanly without poking into the bowl.
    hold_xf = Matrix.Translation((0.0, -0.098, 0.024)) @ Matrix.Rotation(math.radians(-62), 4, "X")
    prof = [
        (0.0, 0.0),
        (0.046, 0.0),
        (0.062, 0.010),
        (0.078, 0.032),
        (0.088, 0.060),
        (0.092, 0.066),
        (0.086, 0.068),
        (0.080, 0.062),
        (0.075, 0.050),
        (0.0, 0.050),
    ] if hq else [
        (0.0, 0.0),
        (0.048, 0.0),
        (0.080, 0.034),
        (0.090, 0.066),
        (0.078, 0.064),
        (0.074, 0.050),
        (0.0, 0.050),
    ]
    def paint(i, _j):
        if hq:
            if 4 <= i <= 6:
                return "faction_c"
            if i >= 8:
                return "wood_light"
            return "canvas"
        if 2 <= i <= 3:
            return "faction_c"
        if i >= 5:
            return "wood_light"
        return "canvas"
    with mb.xf(hold_xf):
        mb.lathe(prof, sides, paint, smooth=False, caps=(False, False))
    mb.socket("grip", (0, 0, 0.0))
    mb.socket("trail_tip", hold_xf @ Vector((0, 0, 0.068)))


def doctor_bag(mb, hq):
    """Dr. Crake's brown leather Gladstone medical bag, carried by its top arched handle on weapon.R so it hangs
    cleanly downward beside his leg without clipping his coat or torso."""
    # Handle centred at grip (0, 0, 0); bag hangs downward along -Z, flat face out sideways (X thin, Y wide).
    hx = 0.048
    hy = 0.122
    # Arched dark leather carry handle rising slightly to grip.
    handle_pts = [
        (0.0, -0.056, -0.036),
        (0.0, -0.042, 0.0),
        (0.0, 0.0, 0.008),
        (0.0, 0.042, 0.0),
        (0.0, 0.056, -0.036),
    ] if hq else [
        (0.0, -0.052, -0.034),
        (0.0, 0.0, 0.006),
        (0.0, 0.052, -0.034),
    ]
    mb.path(handle_pts, [0.009] * len(handle_pts), _q(hq, 5, 3), "leather_dark")
    # Brass handle rings / frame brackets on top of the hinged opening.
    for sy in (-0.056, 0.056):
        mb.box((0.0, sy, -0.036), (0.022, 0.016, 0.020), "gold")
    # Hinged gold Gladstone frame along top mouth of bag.
    mb.box((0.0, 0.0, -0.046), (0.044, hy * 2.02, 0.020), "gold")
    mb.box((0.0, 0.0, -0.044), (0.056, 0.032, 0.026), "gold")  # Central brass clasp latch.
    # Tapered brown leather Gladstone body (wider base, softly pinched top under brass frame).
    rings = [
        [(-hx * 0.48, -hy * 0.96, -0.052), (hx * 0.48, -hy * 0.96, -0.052), (hx * 0.48, hy * 0.96, -0.052), (-hx * 0.48, hy * 0.96, -0.052)],
        [(-hx * 0.88, -hy * 1.02, -0.095), (hx * 0.88, -hy * 1.02, -0.095), (hx * 0.88, hy * 1.02, -0.095), (-hx * 0.88, hy * 1.02, -0.095)],
        [(-hx, -hy, -0.190), (hx, -hy, -0.190), (hx, hy, -0.190), (-hx, hy, -0.190)],
        [(-hx * 0.94, -hy * 0.96, -0.228), (hx * 0.94, -hy * 0.96, -0.228), (hx * 0.94, hy * 0.96, -0.228), (-hx * 0.94, hy * 0.96, -0.228)],
    ] if hq else [
        [(-hx * 0.52, -hy * 0.96, -0.052), (hx * 0.52, -hy * 0.96, -0.052), (hx * 0.52, hy * 0.96, -0.052), (-hx * 0.52, hy * 0.96, -0.052)],
        [(-hx, -hy, -0.185), (hx, -hy, -0.185), (hx, hy, -0.185), (-hx, hy, -0.185)],
        [(-hx * 0.94, -hy * 0.96, -0.228), (hx * 0.94, -hy * 0.96, -0.228), (hx * 0.94, hy * 0.96, -0.228), (-hx * 0.94, hy * 0.96, -0.228)],
    ]
    mb.loft(rings, lambda i, _j: "leather_dark" if i == len(rings) - 2 else "leather", smooth=False, caps=(True, True))
    if hq:
        # Side dark leather reinforcement gusset straps hugging the tapered lower body.
        for sy in (-hy * 0.72, hy * 0.72):
            mb.box((0.0, sy, -0.160), (hx * 1.92, 0.016, 0.116), "leather_dark")
        # Tiny brass bottom studs.
        for sx in (-hx * 0.55, hx * 0.55):
            for sy in (-hy * 0.65, hy * 0.65):
                mb.box((sx, sy, -0.232), (0.014, 0.014, 0.008), "gold")
    mb.socket("grip", (0.0, 0.0, 0.0))
    mb.socket("trail_tip", (0.0, 0.0, -0.232))


def dog_whistle(mb, hq):
    """Kennelmaster Ulver's brass double-barrel kennel whistle, held in his gloved right fist on weapon.R.
    Scaled ~1.4x for comic readability and tilted forward/outward so it clears his face during Talk and Taunt."""
    hold_xf = Matrix.Rotation(math.radians(24), 4, "X") @ Matrix.Rotation(math.radians(-10), 4, "Y")
    sides = _q(hq, 10, 6)
    with mb.xf(hold_xf):
        # Bottom lanyard ring & brass end collar below the fist (seated into main barrel base).
        ring_n = _q(hq, 8, 5)
        ring_r = 0.024
        ring_pts = [
            (ring_r * math.cos(2 * math.pi * k / ring_n), 0.0, -0.048 + ring_r * math.sin(2 * math.pi * k / ring_n))
            for k in range(ring_n + 1)
        ]
        mb.path(ring_pts, [_q(hq, 0.0055, 0.007)] * len(ring_pts), _q(hq, 4, 3), "brass")

        # Main (taller) brass barrel centered slightly left (-X) with central collar bands & notched windway.
        mx = -0.020
        main_prof = (
            [(0.020, -0.036), (0.026, -0.028), (0.023, 0.068), (0.028, 0.078), (0.028, 0.098),
             (0.023, 0.106), (0.023, 0.158), (0.026, 0.172), (0.021, 0.214), (0.015, 0.228)]
            if hq else
            [(0.022, -0.036), (0.024, 0.074), (0.029, 0.092), (0.024, 0.164), (0.018, 0.226)]
        )
        with mb.xf(Matrix.Translation((mx, 0.0, 0.0))):
            mb.lathe(main_prof, sides, lambda i, _j: "brass" if (hq and i in (2, 3)) or (not hq and i == 1) else "gold", smooth=hq)
        # Recessed dark windway slot sitting flush on outer face (-Y) near top mouthpiece of main barrel.
        mb.box((mx, -0.022, 0.148), (0.022, 0.008, 0.024), "eye_dark")
        # Bevelled lip wedge above windway.
        mb.box((mx, -0.023, 0.166), (0.022, 0.009, 0.010), "brass")

        # Secondary (shorter) brass barrel nested beside it (+X) for the signature double-barrel silhouette.
        sx = 0.026
        sub_prof = (
            [(0.016, -0.024), (0.021, -0.014), (0.019, 0.068), (0.023, 0.078), (0.023, 0.096),
             (0.018, 0.104), (0.018, 0.132), (0.012, 0.150)]
            if hq else
            [(0.017, -0.024), (0.020, 0.074), (0.023, 0.092), (0.016, 0.148)]
        )
        with mb.xf(Matrix.Translation((sx, 0.004, 0.0))):
            mb.lathe(sub_prof, sides, lambda i, _j: "brass" if (hq and i in (2, 3)) else "gold", smooth=hq)
        mb.box((sx, -0.011, 0.114), (0.016, 0.007, 0.018), "eye_dark")

        # Solid brass bridge clamp binding both barrels cleanly together at the grip & collar.
        mb.box((0.003, 0.002, 0.088), (0.062, 0.038, 0.030), "brass")
        mb.box((0.003, 0.002, 0.004), (0.056, 0.034, 0.036), "brass")

    mb.socket("grip", (0.0, 0.0, 0.0))
    mb.socket("trail_tip", hold_xf @ Vector((mx, 0.0, 0.228)))


def mop(mb, hq):
    """Pike's wooden deck mop, carried upright on weapon.R. Rounded ash handle rises ~0.36 m above the grip so it
    matches his portrait while clearing his face; iron ferrule clamps a shaggy bundle of rope/canvas strands at foot."""
    sides = _q(hq, 8, 5)
    # Turned pale-ash shaft running from inside the iron ferrule up to a smooth rounded top tip.
    handle_prof = (
        [(0.017, 0.19), (0.018, 0.58), (0.019, 0.94), (0.018, 1.25), (0.014, 1.285), (0.006, 1.30)]
        if hq else
        [(0.018, 0.19), (0.019, 0.94), (0.018, 1.26), (0.008, 1.30)]
    )
    mb.lathe(handle_prof, sides, "wood_deck", smooth=hq, caps=(True, True))

    # Iron binding ferrule clamping the mop head to the handle base.
    ferrule_prof = (
        [(0.036, 0.17), (0.038, 0.205), (0.025, 0.235), (0.022, 0.245)]
        if hq else
        [(0.038, 0.17), (0.026, 0.24)]
    )
    mb.lathe(ferrule_prof, sides, "iron", smooth=False, caps=(True, True))

    # Shaggy core mop head cone in worn canvas_dark/rope fanning cleanly down to z=0.0.
    head_prof = (
        [(0.088, 0.0), (0.096, 0.045), (0.068, 0.115), (0.036, 0.175)]
        if hq else
        [(0.092, 0.0), (0.072, 0.11), (0.036, 0.175)]
    )
    mb.lathe(head_prof, _q(hq, 10, 6), lambda i, j: "canvas_dark" if (i + j) % 2 == 0 else "rope", smooth=False, caps=(True, True))

    # Outer mop rope tassels fanning around the ferrule for an unmistakable shaggy silhouette.
    strands = _q(hq, 8, 4)
    for k in range(strands):
        a = 2 * math.pi * k / strands + (0.18 if k % 2 else -0.10)
        ca, sa = math.cos(a), math.sin(a)
        r_top = 0.030
        r_mid = 0.078 + (0.012 if k % 2 == 0 else 0.0)
        r_bot = 0.106 + (0.014 if k % 2 else 0.0)
        col = "rope" if k % 2 == 0 else "canvas_dark"
        if hq:
            pts = [(r_top * ca, r_top * sa, 0.175), (r_mid * ca, r_mid * sa, 0.088), (r_bot * ca, r_bot * sa, 0.008)]
            mb.path(pts, [0.013, 0.016, 0.012], 4, col)
        else:
            mb.tube((r_top * ca, r_top * sa, 0.172), (r_bot * ca, r_bot * sa, 0.010), 0.018, 0.014, sides=3, color=col)

    mb.socket("grip", (0.0, 0.0, 0.94))
    mb.socket("trail_tip", (0.0, 0.0, 1.30))


def mending_cloth(mb, hq):
    """Old Woman's folded plaid hospital blanket & silver darning needle, carried on weapon.R.
    Tilted gently forward/outward so the plaid square and needle read clearly without clipping her shawl."""
    hold_xf = Matrix.Translation((0.0, -0.056, 0.016)) @ Matrix.Rotation(math.radians(32), 4, "X") @ Matrix.Rotation(math.radians(-14), 4, "Y")
    with mb.xf(hold_xf):
        # Folded oatmeal-plaid wool blanket corner held neatly in her hand.
        bw, bd, bh = 0.145, 0.118, 0.028
        mb.box((0.0, 0.0, 0.0), (bw, bd, bh), "canvas")
        # Draped lower fold hanging softly beneath her fingers with matching plaid stripe.
        mb.box((0.004, -0.036, -0.044), (bw * 0.90, 0.028, 0.080), "canvas")
        for sx in (-0.032, 0.030):
            mb.box((sx, -0.036, -0.044), (0.013, 0.032, 0.082), "canvas_dark")
        mb.box((0.004, -0.036, -0.050), (bw * 0.92, 0.032, 0.013), "rock_dark")
        # Crossed plaid stripe bands on top/front faces so the blanket reads unmistakably at phone size.
        for sx in (-0.036, 0.034):
            mb.box((sx, 0.0, 0.002), (0.014, bd * 1.03, bh * 1.08), "canvas_dark")
        for sy in (-0.024, 0.026):
            mb.box((0.0, sy, 0.002), (bw * 1.03, 0.014, bh * 1.08), "rock_dark")
        # Small stitched darning patch on the front corner.
        if hq:
            mb.box((0.024, -0.018, 0.016), (0.046, 0.038, 0.006), "canvas_dark")
            mb.box((0.024, -0.018, 0.018), (0.048, 0.005, 0.006), "iron")
            mb.box((0.024, -0.018, 0.018), (0.005, 0.040, 0.006), "iron")
        # Gleaming silver darning needle angled diagonally across the blanket patch.
        n0 = (-0.032, -0.010, 0.024)
        n1 = (0.072, -0.048, 0.098)
        mb.tube(n0, n1, 0.0045 if hq else 0.0065, 0.0018 if hq else 0.003, sides=_q(hq, 5, 3), color="silver")
        # Dark darning yarn trailing gently from the needle eye down onto the blanket.
        if hq:
            mb.path(
                [n1, (0.096, -0.068, 0.058), (0.064, -0.060, 0.016), (0.024, -0.042, 0.016)],
                [0.0028] * 4,
                3,
                "iron",
            )
    mb.socket("grip", (0.0, 0.0, 0.0))
    mb.socket("trail_tip", hold_xf @ Vector((0.072, -0.048, 0.098)))


def hand_lantern(mb, hq):
    """Odessa's lantern for the Lift-Core hold: a brass hurricane lamp on a short leather-wrapped handle, held in
    the fist like a torch. A held item on weapon.R; the light is in the emissive 'lamp' swatch."""
    sides = _q(hq, 8, 4)
    mb.tube((0, 0, -0.08), (0, 0, 0.1), 0.017, 0.02, sides=_q(hq, 6, 4), color="leather_dark")
    mb.lathe([(0.03, 0.1), (0.075, 0.12), (0.075, 0.14)], sides, "brass", smooth=False)
    mb.lathe([(0.06, 0.14), (0.072, 0.22), (0.05, 0.3)], sides, "lamp", smooth=False)
    mb.lathe([(0.075, 0.3), (0.03, 0.36), (0.012, 0.4)], sides, "brass", smooth=False)
    if hq:
        for i in range(4):
            a = 2 * math.pi * (i + 0.5) / 4
            mb.tube((0.074 * math.cos(a), 0.074 * math.sin(a), 0.14), (0.052 * math.cos(a), 0.052 * math.sin(a), 0.3), 0.007, sides=3, color="iron")
        with mb.xf(Matrix.Translation((0, 0, 0.42)) @ _y_axis()):
            mb.lathe([(0.028, -0.006), (0.028, 0.006)], 6, "brass", smooth=False)
    mb.socket("grip", (0, 0, 0.0))
    mb.socket("trail_tip", (0, 0, 0.36))


def trap_door_lid(mb, hq):
    """The trap door's lid: deck planks on two iron straps, with a ring pull at the front. Its 'hinge' is along
    its back edge, where it meets the frame's."""
    half = 0.55
    planks = _q(hq, 5, 3)
    width = 2 * half / planks
    for k in range(planks):
        x = -half + width * (k + 0.5)
        mb.box((x, 0, 0.025), (width * 0.94, 2 * half, 0.05), "wood_deck")
    for y in (-half * 0.6, half * 0.6):
        mb.box((0, y, 0.054), (2 * half, 0.06, 0.012), "iron")
    with mb.xf(Matrix.Translation((0, -half * 0.75, 0.062)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(0.05, -0.01), (0.05, 0.01)], _q(hq, 8, 5), "brass", smooth=False)
    mb.socket("hinge", (0, half, 0.0))


def corsair_lance(mb, hq):
    """Roxanne's weapon: a Syndicate corsair lance. Steeled shaft, brass vamplate guard, sharp spearhead with plasma fuller, and a cyan/magenta pennant."""
    h = 2.05
    mb.tube((0, 0, -0.2), (0, 0, h), 0.02, 0.016, sides=_q(hq, 6, 4), color="wood_dark")
    mb.tube((0, 0, -0.2), (0, 0, -0.32), 0.02, 0.005, sides=_q(hq, 6, 4), color="brass")
    mb.tube((0, 0, 0.1), (0, 0, 0.42), 0.025, 0.025, sides=_q(hq, 6, 4), color="leather_dark")
    mb.tube((0, 0, 0.42), (0, 0, 0.52), 0.028, 0.09, sides=_q(hq, 8, 5), color="brass")
    mb.plate([(-0.02, 0, h - 0.05), (0.02, 0, h - 0.05), (0.055, 0, h + 0.18), (0, 0, h + 0.38), (-0.055, 0, h + 0.18)], 0.012, "silver")
    if hq:
        mb.plate([(0.0, -0.005, h), (0.02, -0.005, h + 0.16), (0.0, -0.005, h + 0.32), (-0.02, -0.005, h + 0.16)], 0.004, "plasma")
        mb.lathe([(0.026, h - 0.08), (0.026, h - 0.02)], 6, "brass", smooth=False)
        mb.plate([(0.0, -0.01, h - 0.06), (0.16, -0.01, h - 0.18), (0.0, -0.01, h - 0.38)], 0.006, "faction_a")
        mb.plate([(0.0, 0.01, h - 0.08), (-0.14, 0.01, h - 0.22), (0.0, 0.01, h - 0.44)], 0.006, "faction_b")
    else:
        mb.plate([(0.0, 0, h - 0.06), (0.12, 0, h - 0.22), (0.0, 0, h - 0.36)], 0.01, "faction_a")
    mb.socket("grip", (0, 0, 0.26))
    mb.socket("trail_tip", (0, 0, h + 0.38))


def chainsaw(mb, hq):
    """Sawbones Wren's brutal pirate chainsaw. A smoke-blackened engine block, pull-cord starter,
    top and rear grips, and an elongated guide bar with toothed cutting chain spotted with dried gore."""
    sides = _q(hq, 6, 4)
    # Rear grip (handle held by hand): extends along Z from -0.15 to 0.02
    mb.tube((0, 0, -0.15), (0, 0, 0.02), 0.02, 0.02, sides=sides, color="leather_dark")
    # Trigger guard under grip
    mb.plate([(-0.025, 0, -0.12), (-0.05, 0, -0.06), (-0.025, 0, 0.0)], 0.008, "brass")

    # Engine body housing: box from z = 0.0 to 0.28
    mb.box((-0.02, 0, 0.14), (0.16, 0.15, 0.24), "iron")
    mb.box((-0.02, 0, 0.22), (0.13, 0.12, 0.1), "rust")
    if hq:
        # Starter pull-cord housing on side
        mb.lathe([(0.035, 0.08), (0.04, 0.12), (0.01, 0.12)], sides=8, color="brass", smooth=False)
        # Exhaust muffler port on top/side
        mb.tube((-0.08, 0.04, 0.18), (-0.12, 0.06, 0.22), 0.015, 0.015, sides=6, color="iron_light")
        # Fuel cap
        mb.sphere((-0.02, -0.06, 0.06), 0.018, 6, 4, "brass")

    # Top wraparound handle
    mb.path([(0.07, -0.07, 0.1), (0.09, 0, 0.18), (0.07, 0.07, 0.1)], [0.012, 0.012, 0.012], 4, "steel")

    # Front handguard plate
    mb.plate([(-0.05, 0, 0.27), (0.08, 0, 0.27), (0.06, 0, 0.31), (-0.03, 0, 0.31)], 0.01, "iron")

    # Long guide bar extending forward along Z: z = 0.26 to 0.78
    # Outer edge faces -X (matching cutlass standard: -X is down/cutting edge, +Z is forward)
    spine = [(0.02, 0.28), (0.02, 0.5), (0.02, 0.72), (0.0, 0.78)]
    edge = [(-0.06, 0.28), (-0.06, 0.5), (-0.06, 0.72), (0.0, 0.78)]
    outline = [(x, 0.0, z) for x, z in spine] + [(x, 0.0, z) for x, z in edge[-2::-1]]
    mb.plate(outline, 0.016, "steel")

    # Chain teeth around the blade perimeter
    teeth_outline = [(-0.068, 0.0, 0.27), (0.028, 0.0, 0.27), (0.028, 0.0, 0.73), (0.0, 0.0, 0.795), (-0.068, 0.0, 0.73)]
    mb.plate(teeth_outline, 0.008, "silver")

    if hq:
        # Gore/blood flecks along teeth
        mb.box((-0.065, 0, 0.45), (0.015, 0.012, 0.08), "velvet")
        mb.box((-0.065, 0, 0.65), (0.015, 0.012, 0.06), "velvet")
        mb.box((0.0, 0, 0.78), (0.02, 0.012, 0.03), "velvet")

    mb.socket("grip", (0, 0, -0.06))
    mb.socket("trail_tip", (0, 0, 0.8))


def poison_flask(mb, hq):
    """Wren's volatile poison flask: a spherical apothecary glass filled with churning green venom,
    reinforced with brass cage straps and sealed with a cork stopper."""
    sides = _q(hq, 8, 5)
    # Flask main spherical bulb
    mb.sphere((0, 0, 0.06), 0.065, sides, _q(hq, 6, 4), "glass")
    # Glowing green toxic liquid inside
    mb.sphere((0, 0, 0.058), 0.055, sides, _q(hq, 5, 3), "toxic")
    # Brass cage straps around bulb
    mb.lathe([(0.066, 0.055), (0.066, 0.065)], sides, "brass", smooth=False)
    if hq:
        with mb.xf(Matrix.Rotation(math.pi / 2, 4, "Y")):
            mb.lathe([(0.066, -0.005), (0.066, 0.005)], sides, "brass", smooth=False)
    # Flask neck
    mb.tube((0, 0, 0.11), (0, 0, 0.18), 0.026, 0.024, sides=sides, color="glass")
    mb.tube((0, 0, 0.15), (0, 0, 0.18), 0.028, 0.032, sides=sides, color="brass")
    # Cork stopper
    mb.tube((0, 0, 0.175), (0, 0, 0.215), 0.023, 0.027, sides=sides, color="leather")
    mb.socket("grip", (0, 0, 0.14))
    mb.socket("centre", (0, 0, 0.06))


def forager_staff(mb, hq):
    """Rue's gnarled wooden shepherd's-crook staff with a tied ribbon, brass bell, and a small chipmunk perched on top."""
    sides = _q(hq, 6, 4)
    h = 1.02
    # Slightly gnarled wooden shaft
    pts = [(0, 0, -0.04), (0.008, -0.006, 0.3), (-0.01, 0.008, 0.65), (0.006, -0.004, h)]
    radii = [0.02, 0.022, 0.02, 0.021]
    mb.path(pts, radii, sides, "wood_mid")
    # Rooted shepherd's crook hook at top
    crook = [
        (0.006, -0.004, h),
        (0.01, -0.02, h + 0.07),
        (0.0, -0.06, h + 0.13),
        (-0.01, -0.11, h + 0.12),
        (-0.01, -0.13, h + 0.06),
    ]
    mb.path(crook, [0.021, 0.022, 0.021, 0.018, 0.012], sides, "wood_dark")
    # Coiled rope tie, tan ribbon, and brass bell below the crook
    mb.tube((0.004, -0.002, h - 0.12), (0.006, -0.004, h - 0.06), 0.026, 0.026, sides=sides, color="rope")
    mb.plate([(0.026, -0.005, h - 0.09), (0.055, -0.01, h - 0.19), (0.032, -0.01, h - 0.20), (0.012, -0.004, h - 0.1)], 0.006, "parchment")
    mb.sphere((-0.028, -0.012, h - 0.12), 0.022, _q(hq, 6, 4), _q(hq, 4, 3), "brass", smooth=False)
    # Small chipmunk perched atop the crook
    perch = (0.0, -0.055, h + 0.165)
    mb.sphere(perch, (0.028, 0.04, 0.032), _q(hq, 6, 4), _q(hq, 4, 3), "wood_light", smooth=hq)
    mb.sphere((0.0, -0.088, h + 0.195), (0.022, 0.024, 0.022), _q(hq, 6, 4), _q(hq, 4, 3), "wood_light", smooth=hq)
    # Bushy upturned tail and stripes
    mb.path([(0.0, -0.02, h + 0.165), (0.0, 0.015, h + 0.205), (0.0, 0.005, h + 0.25)], [0.014, 0.022, 0.01], _q(hq, 5, 3), "wood_mid")
    if hq:
        for sx in (-0.013, 0.013):
            mb.sphere((sx, -0.088, h + 0.214), (0.006, 0.004, 0.01), 4, 3, "wood_dark", smooth=False)
            mb.box((sx, -0.052, h + 0.19), (0.008, 0.05, 0.008), "wood_dark")
        mb.sphere((0.0, -0.06, h + 0.145), (0.022, 0.03, 0.012), 4, 3, "canvas", smooth=False)
    mb.socket("grip", (0, 0, 0.62))
    mb.socket("trail_tip", (0, -0.05, h + 0.25))


def blowgun(mb, hq):
    """Rue's carved bamboo/wood blowgun: long slender tube with leather grip, brass collar, and leaf accent."""
    sides = _q(hq, 8, 5)
    mb.tube((0, 0, -0.08), (0, 0, 0.72), 0.022, 0.018, sides=sides, color="wood_light")
    # Dark interior bore cap & brass mouthpiece/muzzle bands
    mb.tube((0, 0, -0.08), (0, 0, -0.03), 0.025, 0.024, sides=sides, color="brass")
    mb.tube((0, 0, 0.04), (0, 0, 0.24), 0.025, 0.025, sides=sides, color="leather_dark")
    mb.tube((0, 0, 0.44), (0, 0, 0.48), 0.022, 0.022, sides=sides, color="brass")
    mb.tube((0, 0, 0.68), (0, 0, 0.725), 0.023, 0.024, sides=sides, color="brass")
    if hq:
        mb.sphere((0, 0, 0.725), (0.012, 0.012, 0.004), 6, 3, "eye_dark", smooth=False)
        mb.plate([(0.018, 0, 0.48), (0.055, 0, 0.54), (0.022, 0, 0.56)], 0.006, "grass")
        mb.plate([(-0.018, 0, 0.50), (-0.05, 0, 0.56), (-0.02, 0, 0.58)], 0.006, "grass_dark")
    mb.socket("grip", (0, 0, 0.14))
    mb.socket("trail_tip", (0, 0, 0.73))


def poison_dart(mb, hq):
    """Rue's venom-tipped blowgun dart pointing along +Z, with green fletched tuft and glowing toxic point."""
    sides = _q(hq, 6, 4)
    mb.tube((0, 0, 0.0), (0, 0, 0.36), 0.007, 0.006, sides=sides, color="wood_dark")
    # Bright green fluffy dart tail
    mb.tube((0, 0, 0.0), (0, 0, 0.09), 0.028, 0.008, sides=sides, color="grass")
    if hq:
        mb.sphere((0, 0, 0.02), 0.024, 6, 3, "grass_dark", smooth=False)
    # Steel needle & toxic venom bead
    mb.tube((0, 0, 0.35), (0, 0, 0.48), 0.016, 0.002, sides=sides, color="iron_light")
    mb.sphere((0, 0, 0.41), 0.018, _q(hq, 6, 4), _q(hq, 4, 3), "toxic", smooth=hq)
    mb.socket("tip", (0, 0, 0.48))


def gnome_hammer(mb, hq):
    """Rue's giant brown-and-tan wooden mallet (King Dedede style): oversized barrel head with tan end faces,
    brass hoops, and a heavy wooden handle gripped near the pommel."""
    sides = _q(hq, 12, 7)
    # Long thick wooden handle along +Z
    mb.tube((0, 0, -0.14), (0, 0, 1.10), 0.036, 0.042, sides=_q(hq, 8, 4), color="wood_mid")
    mb.tube((0, 0, -0.02), (0, 0, 0.34), 0.044, 0.044, sides=_q(hq, 8, 4), color="leather")
    mb.sphere((0, 0, -0.15), 0.052, _q(hq, 8, 4), _q(hq, 4, 3), "brass", smooth=False)
    # Giant brown barrel mallet head oriented along X (-0.42 to +0.42) so end faces strike cleanly
    hz = 1.16
    with mb.xf(Matrix.Translation((0, 0, hz)) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
        # Rich brown barrel body
        mb.lathe([
            (0.22, -0.40), (0.28, -0.32), (0.31, -0.16), (0.31, 0.16), (0.28, 0.32), (0.22, 0.40),
        ], sides, "wood_mid", smooth=hq, caps=(False, False))
        # Wide tan flat striking faces at both ends
        for sign in (1, -1):
            z0, z1 = sign * 0.38, sign * 0.44
            lo, hi = min(z0, z1), max(z0, z1)
            mb.lathe([(0.22, lo), (0.22, hi)], sides, "wood_deck", smooth=False, caps=(True, True))
        # Dark brown / brass reinforcing hoops around barrel
        for bx in (-0.28, 0.28):
            mb.lathe([(0.295, bx - 0.035), (0.295, bx + 0.035)], sides, "wood_dark", smooth=False)
        if hq:
            for bx in (-0.36, 0.36):
                mb.lathe([(0.245, bx - 0.02), (0.245, bx + 0.02)], sides, "brass", smooth=False)
            # Tan/gold star-like emblem on the side of the brown barrel
            for sy in (-0.312, 0.312):
                mb.sphere((0, sy, 0), (0.09, 0.015, 0.09), 5, 3, "parchment", smooth=False)
    mb.socket("grip", (0, 0, 0.14))
    mb.socket("trail_tip", (0.44, 0, hz))


def knight_broadsword(mb, hq):
    """Vane Silver Knight's broadsword: straight double-edged silver blade with steel fuller, ornate gold
    crossguard with swept quillons, dark leather grip, and faceted gold wheel pommel."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.026), (0.032, 0.02, 0.032), sides, 3, "gold", smooth=False)
    mb.tube((0, 0, 0.05), (0, 0, 0.19), 0.017, 0.019, sides=sides, color="leather_dark")
    if hq:
        for z in (0.09, 0.14):
            mb.tube((0, 0, z - 0.005), (0, 0, z + 0.005), 0.022, sides=sides, color="gold")
    mb.box((0, 0, 0.2), (0.21, 0.03, 0.022), "gold")
    if hq:
        for sign in (1, -1):
            mb.path([(sign * 0.09, 0, 0.2), (sign * 0.135, 0, 0.22), (sign * 0.145, 0, 0.25)], [0.01, 0.008, 0.004], 4, "gold")
        mb.sphere((0, 0, 0.205), (0.032, 0.024, 0.028), 6, 3, "gold", smooth=False)
        mb.sphere((0, -0.02, 0.205), (0.014, 0.008, 0.014), 5, 3, "gem_red", smooth=False)
        mb.plate([(-0.034, 0, 0.21), (0.034, 0, 0.21), (0.026, 0, 0.9), (0.0, 0, 1.04), (-0.026, 0, 0.9)], 0.008, "silver")
        mb.plate([(-0.008, -0.005, 0.24), (0.008, -0.005, 0.24), (0.005, -0.005, 0.84), (-0.005, -0.005, 0.84)], 0.003, "steel")
    else:
        mb.plate([(-0.034, 0, 0.21), (0.034, 0, 0.21), (0.024, 0, 0.9), (0.0, 0, 1.04), (-0.024, 0, 0.9)], 0.011, "silver")
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0, 0, 1.04))


def silver_dagger(mb, hq):
    """Vane Shadow Thief's dagger: sleek silver double-edged blade with steel fuller, slim crossguard, and dark grip."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.018), (0.02, 0.02, 0.026), sides, 3, "silver", smooth=False)
    mb.tube((0, 0, 0.034), (0, 0, 0.138), 0.015, 0.016, sides=sides, color="leather_dark")
    if hq:
        mb.tube((0, 0, 0.08), (0, 0, 0.09), 0.019, sides=sides, color="silver")
        mb.path([(-0.068, 0, 0.16), (0, 0, 0.14), (0.068, 0, 0.16)], [0.008, 0.012, 0.008], 4, "silver")
        mb.plate([(-0.02, 0, 0.15), (0.02, 0, 0.15), (0.012, 0, 0.4), (0, 0, 0.48), (-0.012, 0, 0.4)], 0.007, "silver")
        mb.plate([(-0.004, -0.004, 0.18), (0.004, -0.004, 0.18), (0.002, -0.004, 0.38), (-0.002, -0.004, 0.38)], 0.002, "steel")
    else:
        mb.box((0, 0, 0.145), (0.11, 0.022, 0.016), "silver")
        mb.plate([(-0.02, 0, 0.15), (0.02, 0, 0.15), (0, 0, 0.48)], 0.01, "silver")
    mb.socket("grip", (0, 0, 0.08))
    mb.socket("trail_tip", (0, 0, 0.48))


def revolver(mb, hq):
    """Vane Crimson Outlaw's six-shooter revolver, oriented for gun.R and gun.L like SM_Prop_DuelPistol."""
    upright = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    with mb.xf(upright):
        z = 0.21
        sides = _q(hq, 8, 5)
        # Long barrel and ejector rod
        mb.tube((0, -0.01, z), (0, -0.34, z), 0.015, 0.014, sides=sides, color="silver")
        mb.box((0, -0.04, z - 0.012), (0.022, 0.17, 0.024), "iron")
        # Revolving six-shot cylinder
        with mb.xf(Matrix.Translation((0, 0.055, z - 0.005)) @ _y_axis()):
            mb.lathe([(0.032, -0.036), (0.032, 0.036)], _q(hq, 8, 6), "iron_light", smooth=False)
        # Curved wooden revolver grip
        mb.path([(0, 0.095, z - 0.015), (0, 0.135, z - 0.065), (0, 0.175, z - 0.165), (0, 0.185, z - 0.195)],
                [0.02, 0.023, 0.028, 0.031], sides, "wood_mid")
        if hq:
            # Top strap, front sight, hammer spur, trigger guard, and brass butt cap
            mb.box((0, 0.045, z + 0.022), (0.018, 0.11, 0.012), "iron")
            mb.plate([(0, -0.305, z + 0.012), (0, -0.33, z + 0.012), (0, -0.325, z + 0.032)], 0.005, "brass")
            mb.tube((0, 0.09, z + 0.02), (0, 0.125, z + 0.048), 0.007, 0.004, sides=4, color="brass")
            mb.path([(0, 0.01, z - 0.024), (0, 0.03, z - 0.062), (0, 0.08, z - 0.058), (0, 0.095, z - 0.024)], [0.005] * 4, 4, "brass")
            mb.sphere((0, 0.185, z - 0.198), (0.024, 0.032, 0.014), 6, 3, "brass", smooth=False)
        mb.socket("grip", (0, 0.145, z - 0.115))
        mb.socket("muzzle", (0, -0.35, z))
        mb.socket("trail_tip", (0, -0.35, z))


def warlord_blade(mb, hq):
    """Vane Underworld Warlord's greatsword: jagged dark-iron blade with glowing ember fuller, horned
    iron crossguard with ember core, crimson-and-leather grip, and spiked pommel."""
    sides = _q(hq, 6, 4)
    mb.sphere((0, 0, 0.028), (0.034, 0.024, 0.034), sides, 3, "iron", smooth=False)
    if hq:
        mb.tube((0, 0, 0.0), (0, 0, -0.025), 0.012, 0.002, sides=4, color="iron_light")
    mb.tube((0, 0, 0.05), (0, 0, 0.2), 0.018, 0.02, sides=sides, color="leather_dark")
    if hq:
        for z in (0.09, 0.13, 0.17):
            mb.tube((0, 0, z - 0.005), (0, 0, z + 0.005), 0.023, sides=sides, color="gem_red")
    mb.box((0, 0, 0.21), (0.24, 0.034, 0.026), "iron")
    for sign in (1, -1):
        mb.path([(sign * 0.1, 0, 0.21), (sign * 0.155, 0, 0.245), (sign * 0.17, 0, 0.29)],
                [0.014, 0.01, 0.003], _q(hq, 4, 3), "iron_light")
    mb.sphere((0, 0, 0.215), (0.034, 0.028, 0.03), 6 if hq else 4, 3, "iron", smooth=False)
    mb.sphere((0, -0.022, 0.215), (0.016, 0.01, 0.016), 5 if hq else 4, 3, "ember", smooth=False)
    if hq:
        outline = [(-0.042, 0.22), (0.042, 0.22), (0.05, 0.42), (0.038, 0.48), (0.048, 0.62), (0.036, 0.68),
                   (0.045, 0.84), (0.032, 0.94), (0.0, 1.08), (-0.032, 0.94), (-0.045, 0.84),
                   (-0.036, 0.68), (-0.048, 0.62), (-0.038, 0.48), (-0.05, 0.42)]
        mb.plate([(x, 0, z) for x, z in outline], 0.01, "iron")
        mb.plate([(-0.009, -0.006, 0.25), (0.009, -0.006, 0.25), (0.006, -0.006, 0.88), (-0.006, -0.006, 0.88)], 0.003, "ember")
    else:
        mb.plate([(-0.042, 0, 0.22), (0.042, 0, 0.22), (0.038, 0, 0.92), (0.0, 0, 1.08), (-0.038, 0, 0.92)], 0.012, "iron")
    mb.socket("grip", (0, 0, 0.11))
    mb.socket("trail_tip", (0, 0, 1.08))


def infusion_harness(mb, hq):
    """Brass-and-crystal Lift-Core infusion manifold/harness connecting Act III–V plotlines."""
    sides = _q(hq, 8, 5)
    # Heavy iron base collar and twin brass shoulder clamps.
    mb.lathe([(0.34, 0.0), (0.36, 0.08), (0.28, 0.14)], sides, "iron", smooth=False)
    mb.box((0, 0, 0.34), (0.44, 0.24, 0.36), "brass")
    # Glowing Lift-Core capacitor cylinder in the centre.
    mb.lathe([(0.13, 0.16), (0.15, 0.36), (0.13, 0.56)], sides, "liftstone", smooth=False)
    mb.lathe([(0.17, 0.32), (0.17, 0.40)], sides, "gold", smooth=False)
    # Twin side arc-tubes & ember pressure gauge.
    for sign in (1, -1):
        mb.path([
            (sign * 0.22, 0, 0.16),
            (sign * 0.30, 0, 0.38),
            (sign * 0.18, 0, 0.58),
        ], [0.025, 0.03, 0.022], 4, "lightning" if hq else "brass")
    mb.sphere((0, -0.13, 0.34), (0.06, 0.03, 0.06), _q(hq, 6, 4), 3, "ember", smooth=False)
    mb.socket("grip", (0, 0, 0.32))


def aether_spire(mb, hq):
    """Brass acoustic broadcast spire with flared horns and a glowing Lift-Stone beacon."""
    sides = _q(hq, 8, 5)
    mb.lathe([(0.48, 0.0), (0.42, 0.18), (0.20, 0.24), (0.12, 1.45)], sides, "iron", smooth=False)
    mb.lathe([(0.15, 1.45), (0.15, 1.65)], sides, "brass", smooth=False)
    # Four flared brass broadcast horns facing outward.
    for i in range(4):
        a = i * math.pi / 2
        with mb.xf(Matrix.Translation((0, 0, 1.55)) @ Matrix.Rotation(a, 4, "Z")):
            mb.tube((0.12, 0, 0), (0.46, 0, 0.08), 0.05, 0.18, sides=_q(hq, 6, 4), color="gold")
    mb.tube((0, 0, 1.65), (0, 0, 2.15), 0.04, 0.02, sides=4, color="brass")
    mb.sphere((0, 0, 2.25), 0.13, _q(hq, 8, 5), _q(hq, 4, 3), "liftstone", smooth=False)


def specimen_cage(mb, hq):
    """Gilded Stratum curio cage with open bars and velvet cushion inside."""
    sides = _q(hq, 8, 5)
    mb.lathe([(0.42, 0.0), (0.44, 0.10), (0.38, 0.16)], sides, "wood_red", smooth=False)
    mb.lathe([(0.34, 0.16), (0.34, 0.22)], sides, "velvet", smooth=False)
    # Thin bottom & top brass rings only, leaving the vertical cage bars open.
    for z0, z1 in ((0.16, 0.22), (0.88, 0.94)):
        mb.lathe([(0.38, z0), (0.38, z1), (0.40, z1), (0.40, z0)], sides, "gold", smooth=False, caps=(False, False))
    bars = _q(hq, 6, 3)
    for i in range(bars):
        a = 2 * math.pi * i / bars
        x, y = 0.37 * math.cos(a), 0.37 * math.sin(a)
        mb.path([(x, y, 0.20), (x, y, 0.92), (x * 0.45, y * 0.45, 1.18), (0, 0, 1.26)], [0.018, 0.018, 0.015, 0.012], _q(hq, 4, 3), "brass")
    mb.sphere((0, 0, 1.32), 0.07, _q(hq, 6, 4), 3, "gold", smooth=False)


def barometer_anchor(mb, hq):
    """Heavy brass-and-quartz weather damper used in Tobin's Dead Calm."""
    sides = _q(hq, 8, 5)
    # Heavy iron anchor base + twin flukes.
    mb.lathe([(0.44, 0.0), (0.40, 0.14), (0.24, 0.24)], sides, "iron", smooth=False)
    for sign in (1, -1):
        mb.plate([(sign * 0.22, 0, 0.14), (sign * 0.62, 0, 0.34), (sign * 0.46, 0, 0.08)], 0.06, "iron_light")
    # Brass gimbal frame holding a glowing storm-quartz barometer sphere.
    for sign in (1, -1):
        mb.path([(sign * 0.24, 0, 0.22), (sign * 0.38, 0, 0.65), (sign * 0.22, 0, 1.08), (0, 0, 1.16)], [0.04, 0.045, 0.04, 0.035], 4, "brass")
    mb.sphere((0, 0, 0.66), 0.24, _q(hq, 8, 5), _q(hq, 5, 3), "storm", smooth=False)
    mb.lathe([(0.28, 0.63), (0.28, 0.69)], sides, "gold", smooth=False)
    mb.sphere((0, 0, 1.22), 0.08, _q(hq, 6, 4), 3, "liftstone", smooth=False)


def vault_shutter(mb, hq):
    """Steel blast shutter that seals the Sky Vault's round doorway. Slides into the wall behind the brass frame,
    so it is wider than the opening and its straight edges never show."""
    w, h, slats = 3.4, 3.1, _q(hq, 9, 6)
    step = h / slats
    for i in range(slats):
        mb.box((0, 0.03 * (i % 2), (i + 0.5) * step), (w, 0.14, step - 0.015), ("steel", "iron_light")[i % 2])
    mb.box((0, -0.1, h * 0.46), (w, 0.1, 0.2), "gold_dark")
    for x in (-0.75, 0.75):
        mb.box((x, -0.1, h * 0.5), (0.16, 0.08, h - 0.06), "iron")
    mb.box((0, -0.16, h * 0.46), (0.5, 0.1, 0.42), "gem_red")
    mb.socket("centre", (0, 0, h * 0.46))


def skylight_grate(mb, hq):
    """Wrought-iron and gilded-brass vault skylight grate (3.2m x 2.4m), centered at (0,0,0)."""
    w, d, t = 3.2, 2.4, 0.12
    rim = 0.14
    for sign in (1, -1):
        mb.box((sign * (w / 2 - rim / 2), 0, 0), (rim, d, t), "gold_dark")
        mb.box((0, sign * (d / 2 - rim / 2), 0), (w - 2 * rim, rim, t), "gold_dark")
    nx = _q(hq, 5, 3)
    for i in range(nx):
        x = -(w / 2 - 0.5) + i * (w - 1.0) / max(1, nx - 1)
        mb.box((x, 0, 0), (0.08, d - rim, t * 0.75), "iron")
    ny = _q(hq, 3, 2)
    for j in range(ny):
        y = -(d / 2 - 0.55) + j * (d - 1.1) / max(1, ny - 1)
        mb.box((0, y, 0.015), (w - rim, 0.07, t * 0.65), "iron")
    mb.socket("centre", (0, 0, 0))


def boiler_maul(mb, hq):
    """The Scrap Bruiser's weapon: a dented pressure tank rammed crosswise onto a length of iron pipe. Riveted
    bands, a cracked seam still glowing, a pressure gauge, and the torn stub of the pipe that once fed it."""
    h, r = 1.56, 0.19  # The tank's centre height and radius.
    sides = _q(hq, 7, 5)
    mb.tube((0, 0, 0.0), (0, 0, h + r + 0.05), 0.04, sides=sides, color="iron")
    mb.tube((0, 0, 0.1), (0, 0, 0.56), 0.054, sides=sides, color="leather")
    mb.tube((0, 0, 0.0), (0, 0, 0.05), 0.095, sides=sides, color="rust")  # The pipe-flange pommel.
    mb.tube((0, 0, h - r - 0.1), (0, 0, h - r + 0.03), 0.075, 0.095, sides=sides, color="iron")
    mb.tube((0, 0, h + r - 0.02), (0, 0, h + r + 0.06), 0.07, sides=_q(hq, 6, 4), color="iron_light")
    if hq:
        for z in (0.13, 0.53):
            mb.tube((0, 0, z - 0.015), (0, 0, z + 0.015), 0.06, sides=sides, color="leather_dark")

    # The tank: (x, radius), with dents knocked into both faces and the striking end.
    n = _q(hq, 12, 6)
    profile = [(-0.4, 0.07), (-0.36, 0.14), (-0.29, r), (-0.1, r), (0.12, r), (0.29, r), (0.36, 0.15), (0.41, 0.08)] if hq else [(-0.39, 0.09), (-0.29, r), (0.29, r), (0.4, 0.09)]
    dents = {(3, 5): 0.66, (3, 6): 0.76, (3, 4): 0.86, (3, 0): 0.7, (3, 11): 0.82, (5, 6): 0.86, (6, 6): 0.68, (6, 5): 0.8, (1, 0): 0.7} if hq else {}
    rings, x_end = [], len(profile) - _q(hq, 3, 2)  # From here on the metal is worn bright by blows.
    for i, (x, radius) in enumerate(profile):
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            rr = radius * dents.get((i, k), 1.0)
            ring.append((x, rr * math.cos(a), h + rr * math.sin(a)))
        rings.append(ring)
    mb.loft(rings, lambda i, _k: "iron_light" if x_end <= i else "rust", smooth=False)

    def hoop(x0, x1, radius, color):
        mb.loft([[(x, radius * math.cos(2 * math.pi * (k + 0.5) / n), h + radius * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)] for x in (x0, x1)], color)

    for x in (-0.26, 0.26):
        hoop(x - 0.034, x + 0.034, r + 0.018, "iron")
    if not hq:
        hoop(0.11, 0.145, r + 0.005, "ember")
    if hq:
        # The seam has split: a jagged glowing line right round the tank.
        crack = []
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            rr = r
            crack.append((0.125 + (0.022 if k % 2 else -0.016), rr * math.cos(a), h + rr * math.sin(a)))
        mb.path(crack + [crack[0]], [0.016] * 13, 3, "ember")
        for x in (-0.26, 0.26):
            for k in range(4):
                a = 2 * math.pi * (k + 0.5) / 4
                mb.box((x, (r + 0.016) * math.cos(a), h + (r + 0.016) * math.sin(a)), (0.03, 0.03, 0.03), "iron_light")

    # The gauge, on a short riser above the tank, and the torn feed pipe at the other end.
    gx, gz = -0.15, h + r + 0.09
    mb.tube((gx, 0, h + r - 0.02), (gx, 0, gz), 0.022, sides=_q(hq, 5, 3), color="iron")
    with mb.xf(Matrix.Translation((gx, 0, gz)) @ _y_axis()):
        mb.lathe([(0.075, -0.03), (0.075, 0.035)], _q(hq, 8, 6), "iron_light", smooth=False)
        mb.lathe([(0.058, 0.03), (0.058, 0.041)], _q(hq, 8, 6), "parchment", smooth=False)
        if hq:
            mb.box((0.014, 0.012, 0.043), (0.05, 0.012, 0.006), "eye_dark")
    with mb.xf(Matrix.Translation((0.2, 0, h + r)) @ Matrix.Rotation(math.radians(16), 4, "Y")):
        if hq:
            # Torn off in ragged points round a dark bore.
            torn = [0.15, 0.09, 0.17, 0.1, 0.13, 0.08]
            points = [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)]
            mb.loft([[(0.05 * c, 0.05 * d, -0.04) for c, d in points], [(0.056 * c, 0.056 * d, z) for (c, d), z in zip(points, torn)], [(0.004 * c, 0.004 * d, 0.03) for c, d in points]], lambda i, _k: "eye_dark" if i else "iron")
        else:
            mb.tube((0, 0, -0.03), (0, 0, 0.13), 0.052, sides=4, color="iron")
    if hq:
        mb.tube((0.2, 0, h + r - 0.01), (0.2, 0, h + r + 0.025), 0.072, sides=6, color="iron_light")
    mb.socket("grip", (0, 0, 0.27))
    mb.socket("trail_tip", (0.41, 0, h))


def bell_flail(mb, hq):
    """Bell-Ringer Soren's weapon: a cracked church bell torn from its tower, swung by its chain from a bell-pull
    haft. Everything past the haft leans over to -X in one curve: on weapon.R that is forward and down, so the bell
    sags clear of his face at rest and whips ahead of the haft as a blow lands."""
    def bar(points, radius, sides, color, closed=False):
        """A bar bent within the local XZ plane: chain links, staples and crown loops."""
        n, rings = len(points), []
        for i in range(n + 1 if closed else n):
            (ax, az), (bx, bz) = (points[(i - 1) % n], points[(i + 1) % n]) if closed else (points[max(i - 1, 0)], points[min(i + 1, n - 1)])
            d = math.hypot(bx - ax, bz - az)
            tx, tz = (bx - ax) / d, (bz - az) / d
            x, z = points[i % n]
            ring = []
            for k in range(sides):
                a = 2 * math.pi * (k + 0.5) / sides
                c, s = radius * math.cos(a), radius * math.sin(a)
                ring.append((x - tz * s, c, z + tx * s))
            rings.append(ring)
        mb.loft(rings, color, caps=(False, False))

    # The haft: leather grip between gold ferrules, then turned dark wood up to the chain staple.
    if hq:
        haft = [(0.047, 0.14), (0.047, 0.18), (0.035, 0.19), (0.035, 0.38), (0.046, 0.39), (0.046, 0.42), (0.032, 0.43), (0.042, 0.52), (0.054, 0.53), (0.05, 0.59)]
        colors = ["gold_dark", "gold_dark", "leather", "gold_dark", "gold_dark", "gold_dark", "wood_dark", "gold_dark", "gold_dark", "gold_dark"]
    else:
        haft = [(0.044, 0.14), (0.036, 0.4), (0.036, 0.52), (0.055, 0.59)]
        colors = ["leather", "wood_dark", "gold_dark", "gold_dark"]
    mb.lathe(haft, _q(hq, 6, 4), lambda i, _j: colors[i], smooth=False)

    # Frayed bell-rope knotted through the pommel.
    n = _q(hq, 6, 3)
    skirt = [(0.052, 0.0), (0.04, 0.045)]
    tassel = [[(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n) for r, z in (skirt[k % 2] if hq else skirt[0],)]]
    for r, z in ((0.02, 0.085), (0.036, 0.112), (0.02, 0.145)) if hq else ((0.022, 0.145),):
        tassel.append([(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)])
    mb.loft(tassel, "rope", caps=(True, False))

    # The chain: three heavy links, each a quarter turn from the last and leaning further into the swing.
    half, wide, iron, twist = 0.075, 0.048, 0.021, math.radians(28)
    pitch = 2 * (half - iron)
    if hq:
        with mb.xf(Matrix.Rotation(twist, 4, "Z")):
            bar([(-0.036, 0.58), (-0.03, 0.62), (0.03, 0.62), (0.036, 0.58)], iron, 4, "iron")
        link = [(0, -half), (wide, -half * 0.5), (wide, half * 0.5), (0, half), (-wide, half * 0.5), (-wide, -half * 0.5)]
    else:
        link = [(0, -half), (wide, 0), (0, half), (-wide, 0)]
    x, z = 0.0, 0.62 - iron
    for i, lean in enumerate((-6, -14, -22)):
        lean = math.radians(lean)
        cx, cz = x + math.sin(lean) * (half - iron), z + math.cos(lean) * (half - iron)
        with mb.xf(Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Rotation(twist + math.pi / 2 * (i + 1), 4, "Z")):
            bar(link, iron, _q(hq, 4, 3), "iron", closed=True)
        x, z = x + math.sin(lean) * pitch, z + math.cos(lean) * pitch

    # The bell hangs outward: local Z runs from the crown to the mouth.
    lean, loop = math.radians(-27), 0.075
    bell = Matrix.Translation((x + math.sin(lean) * loop, 0, z + math.cos(lean) * loop)) @ Matrix.Rotation(lean, 4, "Y")
    if hq:
        shape = [(0.09, 0.0), (0.142, 0.03), (0.16, 0.08), (0.176, 0.088), (0.176, 0.118), (0.156, 0.126), (0.158, 0.22), (0.176, 0.29), (0.2, 0.298), (0.208, 0.33), (0.255, 0.42), (0.228, 0.432), (0.13, 0.25)]
        colors = ["gold_dark", "gold_dark", "rust", "rust", "rust", "gold_dark", "gold_dark", "rust", "rust", "gold_dark", "brass", "rust_dark", "rust_dark"]
        lip = (10, 11)
    else:
        shape = [(0.09, 0.0), (0.156, 0.06), (0.16, 0.23), (0.196, 0.32), (0.255, 0.43), (0.13, 0.27)]
        colors = ["rust", "gold_dark", "rust", "gold_dark", "rust_dark", "rust_dark"]
        lip = (4,)
    sides = _q(hq, 12, 8)
    front = sides * 3 // 4  # The corner facing -Y, where the crack runs up from a chip in the lip.
    with mb.xf(bell):
        rings = []
        for i, (r, h) in enumerate(shape):
            ring = []
            for k in range(sides):
                a = 2 * math.pi * k / sides
                chip = 0.045 if hq and i in lip and k == front else 0.0
                ring.append(((r - chip * 0.5) * math.cos(a), (r - chip * 0.5) * math.sin(a), h - chip))
            rings.append(ring)
        mb.loft(rings, lambda i, _k: colors[i], caps=(True, False), smooth=False)
        mb.loft(rings[-1:], "rust_dark", caps=(False, True))  # The dark roof inside the mouth.

        def wall(h):
            outer = shape[:lip[0] + 1]
            for (r0, h0), (r1, h1) in zip(outer, outer[1:]):
                if h <= h1:
                    return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
            return outer[-1][0]

        zigzag = ((0.385, 0.0, 0.022), (0.33, 0.028, 0.019), (0.298, -0.006, 0.017), (0.287, -0.014, 0.016), (0.235, 0.024, 0.014), (0.185, -0.022, 0.011), (0.13, 0.014, 0.003)) if hq else ((0.43, 0.0, 0.024), (0.27, 0.03, 0.018), (0.12, -0.01, 0.004))
        crack = []
        for h, off, w in reversed(zigzag):
            r = wall(h) + 0.005
            left, right = -math.pi / 2 + (off - w) / r, -math.pi / 2 + (off + w) / r
            crack.append([(r * math.cos(left), r * math.sin(left), h), (r * math.cos(right), r * math.sin(right), h), (off, -r + 0.03, h)])
        mb.loft(crack, "eye_dark")

        # Crown loops: the tall one takes the chain, the side pair only shows close up.
        with mb.xf(Matrix.Rotation(twist, 4, "Z")):
            bar([(0.055, 0.01), (0.045, -0.05), (0.0, -loop), (-0.045, -0.05), (-0.055, 0.01)] if hq else [(0.055, 0.01), (0.0, -loop), (-0.055, 0.01)], 0.023, _q(hq, 4, 3), "brass")
            if hq:
                for turn in (math.pi / 2, -math.pi / 2):
                    with mb.xf(Matrix.Rotation(turn, 4, "Z")):
                        bar([(0.108, 0.02), (0.092, -0.035), (0.05, -0.035), (0.035, 0.01)], 0.019, 4, "brass")

        # The clapper has swung to one side and drops just below the lip.
        with mb.xf(Matrix.Translation((0, 0, 0.24)) @ Matrix.Rotation(math.radians(-14), 4, "Y")):
            if hq:
                mb.tube((0, 0, 0), (0, 0, 0.17), 0.016, sides=3, color="iron")
                mb.lathe([(0.03, 0.14), (0.062, 0.18), (0.056, 0.225), (0.02, 0.25)], 5, "iron", smooth=False)
            else:
                mb.tube((0, 0, 0.02), (0, 0, 0.24), 0.02, 0.055, sides=4, color="iron")
        mb.socket("trail_tip", (0.255, 0, 0.42))
    mb.socket("grip", (0, 0, 0.28))
