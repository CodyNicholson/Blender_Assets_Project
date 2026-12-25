"""Props, ships, and environments for Malakor's campaign, "Open the Floor".

Conventions: Z up, metres, -Y is front (ship bows face -Y; environments keep -Y open for the
camera). Uses only existing swatches in palette.py and closes every loft/tube cleanly.
"""
import math

from mathutils import Matrix

from story_env import _combat_slots
from story_ships import _q, base_sockets, broadside, cosine_ts, gasbag, gasbag_band, nacelle, rope, shell

TAU = 2 * math.pi


# ---- Props ----------------------------------------------------------------------------------

def iron_keyring(mb, hq):
    """Heavy brass-and-iron Tartarus master keyring holding four jagged cell keys."""
    sides = _q(hq, 12, 8)
    r = 0.16
    ring = [(r * math.cos(TAU * k / sides), 0.0, 0.34 + r * math.sin(TAU * k / sides)) for k in range(sides + 1)]
    mb.path(ring, [0.022] * len(ring), 4, "brass")
    key_specs = ((-0.11, -0.18), (-0.04, -0.24), (0.04, -0.21), (0.11, -0.19)) if hq else ((-0.08, -0.21), (0.0, -0.24), (0.08, -0.20))
    for kx, dz in key_specs:
        top = 0.22
        bot = top + dz
        mb.tube((kx, 0.0, top), (kx, 0.0, bot), 0.012, 0.01, sides=4, color="iron")
        mb.sphere((kx, 0.0, top + 0.02), (0.024, 0.012, 0.024), 5, 3, "iron_light", smooth=False)
        mb.box((kx + 0.025, 0.0, bot + 0.03), (0.04, 0.014, 0.032), "iron")
    mb.socket("grip", (0.0, 0.0, 0.34))


def drop_lever(mb, hq):
    """Floor-mounted riveted iron Undertow hatch lever with glowing orange warning lamp."""
    # Heavy bolted base housing.
    mb.box((0.0, 0.0, 0.12), (0.64, 0.44, 0.24), "iron")
    mb.box((0.0, 0.0, 0.28), (0.50, 0.30, 0.14), "iron_light")
    # Slanted iron lever arm.
    mb.tube((0.0, 0.0, 0.28), (0.0, -0.34, 1.12), 0.036, 0.03, sides=_q(hq, 6, 4), color="iron")
    # Cross handle grip.
    mb.tube((-0.18, -0.34, 1.12), (0.18, -0.34, 1.12), 0.04, 0.04, sides=_q(hq, 6, 4), color="brass")
    # Glowing orange warning indicator on housing front (-Y).
    mb.box((0.0, -0.23, 0.14), (0.16, 0.04, 0.10), "ember")
    if hq:
        for sx in (-0.24, 0.24):
            for sy in (-0.14, 0.14):
                mb.sphere((sx, sy, 0.25), 0.026, 4, 3, "rust", smooth=False)
    mb.socket("lever_tip", (0.0, -0.34, 1.12))


def frost_mask(mb, hq):
    """Lung-scarring riveted iron guard/prisoner mask with breathing vents and leather straps."""
    # Curved iron faceplate built from a thick front plate + cheek bevels.
    mb.plate([
        (-0.14, -0.06, 0.04),
        (0.14, -0.06, 0.04),
        (0.16, -0.02, 0.24),
        (0.10, -0.04, 0.38),
        (-0.10, -0.04, 0.38),
        (-0.16, -0.02, 0.24),
    ], 0.055, "iron")
    # Eye slits and lower breathing grate.
    for sx in (-0.065, 0.065):
        mb.box((sx, -0.095, 0.27), (0.075, 0.02, 0.032), "abyss")
    for z in (0.11, 0.155):
        mb.box((0.0, -0.095, z), (0.14, 0.02, 0.02), "iron_light")
    # Side leather straps sweeping toward +Y.
    for sx in (-1, 1):
        mb.plate([
            (sx * 0.15, -0.02, 0.26),
            (sx * 0.17, 0.16, 0.26),
            (sx * 0.17, 0.16, 0.21),
            (sx * 0.15, -0.02, 0.21),
        ], 0.018, "leather_dark")
    if hq:
        for sx in (-0.12, 0.12):
            for z in (0.08, 0.33):
                mb.sphere((sx, -0.088, z), 0.015, 4, 3, "brass", smooth=False)
    mb.socket("grip", (0.0, 0.0, 0.20))


def grain_silo(mb, hq):
    """Fortified cylindrical timber-and-iron harbor grain silo for Rime-Market raze runs."""
    sides = _q(hq, 10, 6)
    # Four iron support stilts grounded at Z=0.
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.tube((sx * 0.95, sy * 0.95, 0.0), (sx * 0.85, sy * 0.85, 1.15), 0.13, 0.11, sides=4, color="iron")
    # Main cylindrical timber silo drum.
    mb.tube((0.0, 0.0, 1.10), (0.0, 0.0, 3.85), 1.32, 1.28, sides=sides, color="wood_mid")
    # Iron reinforcing hoops.
    for z in (1.45, 2.45, 3.45):
        mb.tube((0.0, 0.0, z - 0.08), (0.0, 0.0, z + 0.08), 1.36, 1.36, sides=sides, color="iron")
    # Conical iron cap roof.
    mb.lathe([(1.52, 3.85), (0.72, 4.55), (0.0, 5.10)], sides, "rust", smooth=False)
    # Warm amber target chute on front (-Y).
    mb.box((0.0, -1.30, 1.95), (0.58, 0.36, 0.82), "iron")
    mb.box((0.0, -1.46, 1.95), (0.38, 0.08, 0.56), "amber")
    mb.socket("target_centre", (0.0, 0.0, 2.5))


# ---- Ships ----------------------------------------------------------------------------------

def _skiff_width(t):
    half = 1.75
    if t < 0.36:
        return half * max(0.08, math.sin(math.pi / 2 * t / 0.36) ** 0.72)
    return half * (1.0 - 0.52 * ((t - 0.36) / 0.64) ** 1.5)


def tartarus_skiff(mb, hq):
    """Compact clamped black-iron Tartarus launch with heavy spiked ramming prow."""
    length = 11.4
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _skiff_width(t)
        bow = max(0.0, 1.0 - t / 0.34) ** 2
        stern = max(0.0, (t - 0.68) / 0.32) ** 2
        keel = 0.2 + 1.35 * bow + 0.35 * stern
        deck = 1.9 + 0.8 * bow + 0.2 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "iron" if r < 2 else "cloth_black",
        power=0.72, tumble=0.14, deck_color="iron_light",
        cell_paint=lambda i, row: "rust" if (row == 1 and i % 3 == 0) else "iron" if row >= 1 else "abyss",
    )

    # Heavy spiked iron prow ram facing -Y.
    mb.tube((0.0, -4.6, 1.95), (0.0, -7.1, 2.2), 0.55, 0.08, sides=4, color="iron")
    if hq:
        for sx in (-1, 1):
            mb.tube((sx * 0.48, -4.7, 1.8), (sx * 0.22, -6.2, 2.0), 0.14, 0.02, sides=4, color="iron_light")

    # Low armored helm cabin with glowing orange visor slit facing -Y.
    mb.box((0.0, 1.7, 2.55), (1.95, 2.6, 1.05), "iron")
    mb.box((0.0, 1.7, 3.12), (2.15, 2.8, 0.16), "cloth_black")
    mb.box((0.0, 0.38, 2.7), (1.3, 0.12, 0.20), "ember")

    # Twin rear iron nacelles.
    for idx, sx in enumerate((-1, 1)):
        nacelle(mb, sx * 1.95, 3.8, 2.1, 1.9, 0.52, hq, "aft", root_x=sx * 1.2, color="iron", index=idx, pylon_color="rust")

    # Compact dark riveted gasbag aloft.
    gasbag(mb, 0.0, 0.4, 6.2, 8.8, 1.75, _q(hq, 12, 7), _q(hq, 7, 4), lambda i, j: "cloth_black" if (i + j) % 2 == 0 else "iron", flat=0.86)
    gasbag_band(mb, 0.0, 0.4, 6.2, 8.8, 1.75, 0.5, _q(hq, 12, 7), "rust", flat=0.86)
    for sx in (-1, 1):
        rope(mb, (sx * 1.35, -1.6, 2.1), (sx * 1.35, -1.4, 5.2), 0.06, hq, "iron")
        rope(mb, (sx * 1.35, 2.4, 2.1), (sx * 1.35, 2.2, 5.2), 0.06, hq, "iron")

    broadside(mb, (-1.8, 0.0), 2.1, lambda _y: 1.65, 0.9, 0.14, hq, color="iron")
    base_sockets(mb, 1.75, 2.0, 6.2, 3.8, 2.8)


def _barge_width(t):
    half = 2.85
    if t < 0.30:
        return half * max(0.08, math.sin(math.pi / 2 * t / 0.30) ** 0.7)
    if t > 0.72:
        return half * (1.0 - 0.36 * ((t - 0.72) / 0.28) ** 1.4)
    return half


def tribunal_barge(mb, hq):
    """Grand obsidian-and-gold Stratum tribunal barge with aft stained-glass ledger hall."""
    length = 16.0
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _barge_width(t)
        bow = max(0.0, 1.0 - t / 0.28) ** 2
        stern = max(0.0, (t - 0.74) / 0.26) ** 2
        keel = 0.0 + 1.6 * bow + 0.5 * stern
        deck = 2.6 + 1.1 * bow + 0.6 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "cloth_black" if r >= 1 else "abyss",
        power=0.7, tumble=0.1, deck_color="wood_dark",
        cell_paint=lambda i, row: "gold" if row == _q(hq, 3, 2) and i % 2 == 0 else "cloth_black",
    )

    # Ornate gilded bow crest facing -Y.
    mb.tube((0.0, -7.2, 2.8), (0.0, -9.8, 3.7), 0.22, 0.05, sides=_q(hq, 6, 4), color="gold")
    mb.plate([(-0.6, -7.6, 2.5), (0.6, -7.6, 2.5), (0.0, -9.2, 3.5)], 0.16, "gold")

    # High aft mahogany-and-gold ledger hall.
    mb.box((0.0, 3.4, 4.15), (4.2, 5.2, 2.8), "wood_dark")
    mb.box((0.0, 3.4, 5.65), (4.55, 5.5, 0.26), "gold")
    # Glowing stained-glass windows facing -Y and sides.
    for x in (-1.15, 0.0, 1.15):
        mb.box((x, 0.78, 4.35), (0.68, 0.14, 1.45), "plasma" if x == 0.0 else "lamp")
    # Crimson court banners hanging beside stern.
    for idx, sx in enumerate((-1, 1)):
        mb.plate([
            (sx * 2.25, 4.2, 5.4),
            (sx * 2.25, 5.3, 5.4),
            (sx * 2.35, 5.1, 3.1),
            (sx * 2.35, 4.4, 3.3),
        ], 0.08, "gem_red")
        nacelle(mb, sx * 3.1, 5.4, 2.8, 2.5, 0.68, hq, "aft", root_x=sx * 2.2, color="gold", index=idx, pylon_color="iron")

    # Twin ornate dark gasbags with gold bands.
    for sx in (-1, 1):
        gasbag(mb, sx * 2.1, -0.6, 8.6, 10.6, 1.6, _q(hq, 10, 6), _q(hq, 6, 4), lambda i, j: "cloth_black" if j % 2 == 0 else "abyss", flat=0.9)
        gasbag_band(mb, sx * 2.1, -0.6, 8.6, 10.6, 1.6, 0.5, _q(hq, 10, 6), "gold", flat=0.9)
        rope(mb, (sx * 2.3, -3.2, 2.8), (sx * 2.1, -3.0, 7.6), 0.07, hq, "gold")
        rope(mb, (sx * 2.3, 1.6, 2.8), (sx * 2.1, 1.6, 7.6), 0.07, hq, "gold")

    broadside(mb, (-3.6, -1.2, 1.2), 2.6, lambda _y: 2.7, 1.0, 0.16, hq, color="gold")
    base_sockets(mb, 2.85, 2.7, 8.6, 5.4, 4.2)


# ---- Environments ---------------------------------------------------------------------------

def tartarus_bilge(mb, hq):
    """Freezing dark-iron Tartarus bilge with central Undertow drop-grate, frosted ribs,
    hanging chains, and orange smelter furnace vent along the back wall (+Y). -Y open."""
    floor = 0.0
    # Outer iron floor plates framing the recessed central drop-grate.
    mb.box((-5.2, 0.0, -0.35), (5.6, 10.6, 0.7), "iron")
    mb.box((5.2, 0.0, -0.35), (5.6, 10.6, 0.7), "iron")
    mb.box((0.0, -3.6, -0.35), (4.8, 3.4, 0.7), "iron")
    mb.box((0.0, 3.6, -0.35), (4.8, 3.4, 0.7), "iron")

    # Recessed Undertow drop-grate glowing cold blue underneath iron bars.
    mb.box((0.0, 0.0, -0.58), (4.8, 3.8, 0.16), "liftstone")
    bar_xs = (-1.8, -0.9, 0.0, 0.9, 1.8) if hq else (-1.4, 0.0, 1.4)
    for bx in bar_xs:
        mb.box((bx, 0.0, -0.06), (0.14, 3.8, 0.12), "iron_light")
    mb.box((0.0, 0.0, -0.06), (4.8, 0.16, 0.12), "iron_light")

    # Back bulkhead wall (+Y) with frost trim and curved side steel ribs.
    mb.box((0.0, 5.25, 2.6), (16.0, 0.6, 5.4), "cloth_black")
    rib_xs = (-6.8, -3.4, 0.0, 3.4, 6.8) if hq else (-6.4, 0.0, 6.4)
    for rx in rib_xs:
        mb.box((rx, 4.82, 2.5), (0.42, 0.52, 5.2), "iron_light")
        if hq:
            mb.box((rx, 4.65, 4.9), (0.55, 0.3, 0.35), "cloth_white")

    # Glowing orange smelter furnace vent embedded on the back-right wall (+X, +Y).
    mb.box((4.4, 4.82, 1.85), (2.4, 0.42, 2.4), "iron")
    mb.box((4.4, 4.60, 1.85), (1.75, 0.16, 1.75), "ember")
    for gx in (3.85, 4.4, 4.95):
        mb.box((gx, 4.50, 1.85), (0.1, 0.08, 1.8), "iron")

    # Side low rails leaving -Y completely open for the camera.
    for sx in (-1, 1):
        mb.box((sx * 7.85, 1.0, 1.1), (0.35, 8.6, 2.2), "iron")
        mb.box((sx * 7.55, 4.4, 3.6), (0.28, 0.28, 3.2), "rust")

    # Overhead cross-beam & hanging iron chains on back edge.
    mb.box((0.0, 4.35, 5.15), (15.8, 0.48, 0.45), "iron")
    for cx in (-4.8, -1.6, 1.6):
        mb.tube((cx, 4.25, 4.95), (cx, 4.25, 2.6), 0.07, 0.06, sides=4, color="rust")

    _combat_slots(mb, floor)


def cloud_shallows_pier(mb, hq):
    """Weathered timber fishing pier over clouds with burning shack eaves (+Y, -X),
    mooring bollards, crates, and a small fishing skiff clear of enemy_slot_1..4. -Y open."""
    floor = 0.0
    # Main timber plank deck.
    mb.box((0.0, 0.0, -0.25), (14.4, 9.6, 0.5), "wood_deck")
    # Support pilings descending below pier.
    piling_xs = (-6.4, -2.2, 2.2, 6.4) if hq else (-6.2, 0.0, 6.2)
    for px in piling_xs:
        for py in (-4.2, 4.2):
            mb.tube((px, py, -2.5), (px, py, 0.0), 0.28, 0.26, sides=_q(hq, 6, 4), color="wood_dark")

    # Back railing (+Y) leaving -Y open.
    for px in (-1.0, 1.8, 4.6, 6.8):
        mb.box((px, 4.6, 0.58), (0.18, 0.18, 1.16), "wood_dark")
    mb.box((2.9, 4.6, 1.08), (8.2, 0.16, 0.14), "wood_mid")

    # Two rope-wound mooring bollards.
    for by in (-2.4, 2.2):
        mb.tube((6.6, by, 0.0), (6.6, by, 0.92), 0.22, 0.20, sides=_q(hq, 6, 4), color="wood_dark")
        mb.tube((6.6, by, 0.36), (6.6, by, 0.62), 0.25, 0.25, sides=_q(hq, 6, 4), color="rope")

    # Timber fishing shack on back-left (-X, +Y) with burning amber/ember eaves.
    cx, cy = -4.2, 3.6
    mb.box((cx, cy, 1.75), (4.8, 2.5, 3.5), "wood_mid")
    mb.plate([(cx - 2.65, cy, 3.4), (cx + 2.65, cy, 3.4), (cx, cy, 4.85)], 2.8, "wood_dark")
    mb.box((cx - 0.9, cy - 1.28, 1.05), (1.0, 0.14, 2.05), "wood_dark")
    mb.box((cx + 1.05, cy - 1.28, 1.55), (1.1, 0.14, 1.0), "ember")
    # Glowing fire pockets along burning roof ridge.
    for fx, fz in ((cx - 1.1, 4.35), (cx + 0.5, 4.65), (cx + 1.8, 3.75)):
        mb.sphere((fx, cy - 0.85, fz), (0.36, 0.28, 0.42), 5, 3, "ember", smooth=False)

    # Stacked fishing crates behind left flank.
    mb.box((-6.2, 1.4, 0.48), (0.95, 0.95, 0.96), "wood_light")
    mb.box((-5.6, 2.3, 0.38), (0.76, 0.76, 0.76), "wood_mid")

    # Small moored skiff along the right edge clear of combat slots.
    sx, sy = 8.4, 0.3
    with mb.xf(Matrix.Translation((sx, sy, -0.3))):
        stations = []
        skiff_len = 5.0
        for t in cosine_ts(_q(hq, 7, 5)):
            y = -skiff_len / 2 + t * skiff_len
            w = 0.88 * max(0.08, math.sin(math.pi * t) ** 0.7)
            stations.append((y, w, -0.22, 0.85))
        shell(mb, stations, _q(hq, 4, 2), lambda r: "wood_mid" if r >= 1 else "wood_dark", power=0.65, deck_color="wood_deck")
    rope(mb, (6.6, -2.4, 0.54), (sx - 0.2, sy - 2.1, 0.65), 0.045, hq, "rope")

    _combat_slots(mb, floor)


MALAKOR_PROPS = {
    "SM_Prop_IronKeyring": iron_keyring,
    "SM_Prop_DropLever": drop_lever,
    "SM_Prop_FrostMask": frost_mask,
    "SM_Prop_GrainSilo": grain_silo,
}

MALAKOR_SHIPS = {
    "SM_Ship_TartarusSkiff": tartarus_skiff,
    "SM_Ship_TribunalBarge": tribunal_barge,
}

MALAKOR_PLACES = {
    "SM_Env_TartarusBilge": tartarus_bilge,
    "SM_Env_CloudShallowsPier": cloud_shallows_pier,
}

MALAKOR_FACTIONS = {
    "SM_Prop_IronKeyring": "Warden",
    "SM_Prop_DropLever": "Warden",
    "SM_Prop_FrostMask": "Warden",
    "SM_Prop_GrainSilo": "Scrap",
    "SM_Ship_TartarusSkiff": "Warden",
    "SM_Ship_TribunalBarge": "Obsidian",
    "SM_Env_TartarusBilge": "Warden",
    "SM_Env_CloudShallowsPier": "Scrap",
}
