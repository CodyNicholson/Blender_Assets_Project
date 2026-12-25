"""Props, ships, and environments for Roxanne's campaign, "Full Burn".

Conventions: Z up, metres, -Y is front (ship bows face -Y; environments keep -Y open for the
camera). Uses only existing swatches in palette.py and stays well under mobile budgets.
"""
import math

from story_env import _combat_slots
from story_ships import _q, base_sockets, broadside, cosine_ts, gasbag, gasbag_band, nacelle, rope, shell

TAU = 2 * math.pi


# ---- Props ----------------------------------------------------------------------------------

def race_gate_ring(mb, hq):
    """Brass-and-canvas Cloud-Ring racing buoy ring with glowing amber alignment lamps."""
    sides = _q(hq, 18, 10)
    r = 1.0
    pts = [(r * math.cos(TAU * k / sides), 0.0, r + r * math.sin(TAU * k / sides)) for k in range(sides + 1)]
    mb.path(pts, [0.065] * len(pts), _q(hq, 6, 4), "brass")
    # Four glowing alignment beacons at cardinal points.
    for angle in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
        cx = r * math.cos(angle)
        cz = r + r * math.sin(angle)
        mb.sphere((cx, 0.0, cz), (0.12, 0.12, 0.12), 6, 4, "lamp", smooth=False)
    # Pennant streamers hanging at bottom left/right.
    for sx in (-1, 1):
        mb.plate([(sx * 0.72, 0.0, 0.30), (sx * 0.86, 0.0, 0.36), (sx * 0.94, 0.0, -0.05), (sx * 0.78, 0.0, -0.08)], 0.025, "gem_red")
    mb.socket("grip", (0.0, 0.0, r))


def guild_pennant(mb, hq):
    """Master Harlan's blue-and-gold grain cooperative pennant on a brass staff."""
    mb.tube((0.0, 0.0, 0.0), (0.0, 0.0, 1.35), 0.024, 0.020, sides=_q(hq, 8, 5), color="wood_mid")
    mb.sphere((0.0, 0.0, 1.38), (0.042, 0.042, 0.042), 6, 4, "brass", smooth=False)
    # Swallow-tail blue guild pennant with gold stripe.
    mb.plate([(0.0, 0.02, 1.30), (0.0, 0.02, 0.84), (0.0, 0.62, 0.94), (0.0, 0.44, 1.07), (0.0, 0.64, 1.22)], 0.022, "cloth_blue")
    mb.plate([(0.0, 0.03, 1.13), (0.0, 0.03, 1.01), (0.0, 0.42, 1.04), (0.0, 0.42, 1.10)], 0.026, "gold")
    mb.socket("grip", (0.0, 0.0, 0.55))


def charter_seal(mb, hq):
    """Rolled Imperial foreclosure charter stamped with Magistrate Vexley's blue wax seal."""
    sides = _q(hq, 10, 6)
    mb.tube((-0.24, 0.0, 0.12), (0.24, 0.0, 0.12), 0.07, 0.07, sides=sides, color="parchment")
    for sx in (-1, 1):
        mb.tube((sx * 0.24, 0.0, 0.12), (sx * 0.28, 0.0, 0.12), 0.078, 0.078, sides=sides, color="wood_dark")
    mb.plate([(-0.19, -0.05, 0.12), (0.19, -0.05, 0.12), (0.19, -0.32, 0.02), (-0.19, -0.32, 0.02)], 0.018, "parchment")
    mb.sphere((0.0, -0.19, 0.08), (0.066, 0.066, 0.022), 8, 3, "gem_blue", smooth=False)
    mb.socket("grip", (0.0, 0.0, 0.12))


# ---- Ships ----------------------------------------------------------------------------------

def _spindle_width(t):
    half = 1.65
    if t < 0.34:
        return half * max(0.08, math.sin(math.pi / 2 * t / 0.34) ** 0.72)
    return half * (1.0 - 0.42 * ((t - 0.34) / 0.66) ** 1.35)


def spindle(mb, hq):
    """Roxanne's stripped-down racing clipper, The Spindle: narrow timber racing hull (-Y bow),
    crimson-and-cream racing stripe, oversized twin brass afterburner nacelles, slim high-speed gasbag."""
    length = 13.8
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _spindle_width(t)
        bow = max(0.0, 1.0 - t / 0.34) ** 2
        stern = max(0.0, (t - 0.76) / 0.24) ** 2
        keel = 0.0 + 1.4 * bow + 0.45 * stern
        deck = 1.85 + 0.55 * bow + 0.30 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "gem_red" if r == 2 else "wood_mid",
        power=0.68, tumble=0.12, deck_color="wood_deck",
        cell_paint=lambda i, row: "gem_red" if row == 2 else "canvas" if (row == 1 and i % 3 == 0) else "wood_dark",
    )

    # Needle racing bowsprit (-Y).
    mb.tube((0.0, -6.7, 2.15), (0.0, -9.2, 2.75), 0.14, 0.04, sides=_q(hq, 8, 5), color="brass")
    # Compact open racing cockpit & brass wind-screen.
    mb.box((0.0, 1.9, 2.35), (1.7, 2.1, 0.85), "wood_dark")
    mb.box((0.0, 0.82, 2.55), (1.45, 0.12, 0.42), "amber")

    # Twin oversized brass afterburner nacelles with glowing ember nozzles.
    for idx, sx in enumerate((-1, 1)):
        nacelle(mb, sx * 2.25, 3.8, 2.0, 2.7, 0.58, hq, "aft", root_x=sx * 1.15, color="brass", index=idx, pylon_color="iron")
        mb.sphere((sx * 2.25, 5.2, 2.0), (0.42, 0.26, 0.42), 6, 4, "ember", smooth=False)

    # Swept stabilizer fins for razor cornering.
    for sx in (-1, 1):
        mb.plate([
            (sx * 1.15, 2.4, 1.65),
            (sx * 3.10, 4.4, 1.85),
            (sx * 2.85, 5.3, 1.75),
            (sx * 0.95, 4.7, 1.55),
        ], 0.12, "gem_red")

    # Slim aerodynamic racing gasbag.
    gasbag(mb, 0.0, -0.2, 5.8, 12.2, 1.55, _q(hq, 12, 7), _q(hq, 7, 4), lambda i, j: "canvas" if (i + j) % 4 != 0 else "gem_red", flat=0.92)
    gasbag_band(mb, 0.0, -0.2, 5.8, 12.2, 1.55, 0.45, _q(hq, 12, 7), "brass", flat=0.92)
    for sx in (-1, 1):
        rope(mb, (sx * 1.25, -2.5, 2.0), (sx * 1.25, -2.2, 4.8), 0.05, hq, "rope")
        rope(mb, (sx * 1.25, 2.8, 2.0), (sx * 1.25, 2.4, 4.8), 0.05, hq, "rope")

    broadside(mb, (-1.4, 0.4), 1.9, lambda _y: 1.5, 0.85, 0.12, hq, color="brass")
    base_sockets(mb, 1.65, 2.0, 5.8, 3.8, 2.7)


def _dart_width(t):
    half = 1.55
    if t < 0.38:
        return half * max(0.06, math.sin(math.pi / 2 * t / 0.38) ** 0.78)
    return half * (1.0 - 0.48 * ((t - 0.38) / 0.62) ** 1.3)


def gilded_dart(mb, hq):
    """Captain Garrow's Syndicate championship racer, The Gilded Dart: obsidian razor hull,
    gilded keel trim, twin swept gold delta wings, glowing plasma-amber turbine pods."""
    length = 14.8
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _dart_width(t)
        bow = max(0.0, 1.0 - t / 0.38) ** 2
        stern = max(0.0, (t - 0.78) / 0.22) ** 2
        keel = 0.0 + 1.5 * bow + 0.4 * stern
        deck = 1.90 + 0.55 * bow + 0.35 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "gold" if r == 2 else "cloth_black",
        power=0.70, tumble=0.14, deck_color="wood_dark",
        cell_paint=lambda i, row: "gold" if row == 2 else "cloth_black",
    )

    # Gilded needle prow (-Y).
    mb.tube((0.0, -7.2, 2.2), (0.0, -10.2, 2.55), 0.16, 0.03, sides=_q(hq, 8, 5), color="gold")
    # Sleek canopy cabin.
    mb.box((0.0, 1.4, 2.45), (1.5, 2.6, 0.85), "cloth_black")
    mb.box((0.0, 0.08, 2.55), (1.2, 0.16, 0.44), "lamp")

    # Twin swept gold delta wings + turbine pods.
    for idx, sx in enumerate((-1, 1)):
        mb.plate([
            (sx * 1.1, -0.5, 1.8),
            (sx * 4.2, 3.6, 2.1),
            (sx * 3.8, 4.9, 1.95),
            (sx * 0.9, 4.3, 1.7),
        ], 0.14, "gold")
        nacelle(mb, sx * 2.45, 3.4, 2.0, 2.9, 0.56, hq, "aft", root_x=sx * 1.2, color="cloth_black", index=idx, pylon_color="gold")
        mb.sphere((sx * 2.45, 4.9, 2.0), (0.40, 0.25, 0.40), 6, 4, "lamp", smooth=False)

    # Dark sleek obsidian-and-gold gasbag.
    gasbag(mb, 0.0, -0.3, 5.7, 13.2, 1.48, _q(hq, 12, 7), _q(hq, 7, 4), lambda i, j: "cloth_black" if j % 2 == 0 else "gold_dark", flat=0.95)
    gasbag_band(mb, 0.0, -0.3, 5.7, 13.2, 1.48, 0.50, _q(hq, 12, 7), "gold", flat=0.95)
    for sx in (-1, 1):
        rope(mb, (sx * 1.2, -2.6, 2.0), (sx * 1.2, -2.2, 4.7), 0.05, hq, "gold_dark")
        rope(mb, (sx * 1.2, 3.0, 2.0), (sx * 1.2, 2.6, 4.7), 0.05, hq, "gold_dark")

    broadside(mb, (-1.6, 0.5), 1.95, lambda _y: 1.45, 0.85, 0.12, hq, color="gold")
    base_sockets(mb, 1.55, 2.0, 5.7, 3.4, 2.9)


def _millstone_width(t):
    half = 2.70
    if t < 0.24:
        return half * max(0.18, math.sin(math.pi / 2 * t / 0.24) ** 0.62)
    if t > 0.78:
        return half * (1.0 - 0.24 * ((t - 0.78) / 0.22) ** 1.3)
    return half


def millstone(mb, hq):
    """Master Harlan's sturdy family grain barge, The Millstone: broad timber hull,
    stacked canvas grain sacks amidships, blue-and-gold guild pennant, twin heavy lift-bags."""
    length = 14.4
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _millstone_width(t)
        bow = max(0.0, 1.0 - t / 0.24) ** 2
        stern = max(0.0, (t - 0.78) / 0.22) ** 2
        keel = 0.0 + 1.0 * bow + 0.35 * stern
        deck = 2.25 + 0.45 * bow + 0.25 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "cloth_blue" if r == 2 else "wood_mid",
        power=0.75, tumble=0.14, deck_color="wood_deck",
        cell_paint=lambda i, row: "cloth_blue" if row == 2 else "wood_mid" if row == 1 else "wood_dark",
    )

    # Stacked flour & grain crates lashed amidships.
    for gx, gy, gz in ((-0.9, -1.6, 2.75), (0.8, -1.5, 2.75), (0.0, -0.2, 2.85), (-0.7, 1.0, 2.75), (0.9, 1.1, 2.75)):
        mb.box((gx, gy, gz), (1.35, 1.25, 0.95), "canvas")
    # Cozy timber stern wheelhouse with amber lantern windows.
    mb.box((0.0, 4.0, 3.05), (3.1, 2.4, 1.55), "wood_dark")
    mb.box((0.0, 2.78, 3.2), (1.9, 0.14, 0.48), "lamp")

    # Modest twin aft cargo turbines.
    for idx, sx in enumerate((-1, 1)):
        nacelle(mb, sx * 2.95, 4.4, 2.2, 2.0, 0.56, hq, "aft", root_x=sx * 1.85, color="iron", index=idx, pylon_color="wood_dark")

    # Twin broad canvas cargo lift-bags.
    for sx in (-1, 1):
        gasbag(mb, sx * 1.65, 0.2, 6.7, 11.4, 1.65, _q(hq, 10, 6), _q(hq, 6, 4), lambda i, j: "canvas" if (i + j) % 3 != 0 else "cloth_blue", flat=0.86)
        gasbag_band(mb, sx * 1.65, 0.2, 6.7, 11.4, 1.65, 0.5, _q(hq, 10, 6), "gold_dark", flat=0.86)
        rope(mb, (sx * 2.1, -2.5, 2.4), (sx * 1.8, -2.2, 5.4), 0.06, hq, "rope")
        rope(mb, (sx * 2.1, 2.8, 2.4), (sx * 1.8, 2.5, 5.4), 0.06, hq, "rope")

    broadside(mb, (-1.8, 0.6), 2.35, lambda _y: 2.35, 0.85, 0.12, hq, color="iron")
    base_sockets(mb, 2.70, 2.2, 6.7, 4.4, 2.5)


# ---- Environments (Deck Arenas) -------------------------------------------------------------

def deck_spindle(mb, hq):
    """Slim timber racing deck of The Spindle: low brass rails, twin aft afterburner pipes (+Y),
    open -Y camera side for deck battles and cutscenes."""
    floor = 0.0
    mb.box((0.0, 0.0, -0.25), (12.4, 8.6, 0.5), "wood_deck")
    # Crimson-painted timber stern rail (+Y) and twin glowing brass exhaust stacks.
    mb.box((0.0, 4.15, 0.65), (12.4, 0.35, 1.3), "gem_red")
    for sx in (-1, 1):
        mb.box((sx * 6.05, 0.6, 0.55), (0.30, 7.2, 1.1), "wood_dark")
        mb.tube((sx * 3.8, 3.7, 0.3), (sx * 3.8, 4.3, 2.4), 0.36, 0.32, sides=_q(hq, 8, 5), color="brass")
        mb.sphere((sx * 3.8, 4.35, 2.45), (0.28, 0.28, 0.22), 6, 4, "ember", smooth=False)
    # Racing helm wheel & compass pedestal behind combat slots (+Y).
    mb.box((0.0, 3.25, 0.65), (1.1, 0.8, 1.3), "wood_dark")
    mb.sphere((0.0, 2.85, 1.15), (0.55, 0.10, 0.55), _q(hq, 10, 6), 4, "brass", smooth=False)
    _combat_slots(mb, floor)


def pit_barge(mb, hq):
    """Cloud-Ring floating pit-dock & betting barge: oil-stained deck planks, brass fuel drums,
    checkered racing gantry arch (+Y), hanging signal lanterns. -Y completely open for camera."""
    floor = 0.0
    mb.box((0.0, 0.0, -0.25), (14.6, 9.6, 0.5), "wood_deck")
    # Overhead racing starting-gantry arch pushed back along +Y.
    for sx in (-1, 1):
        mb.box((sx * 5.4, 4.1, 2.55), (0.48, 0.48, 5.1), "iron")
    mb.box((0.0, 4.1, 4.95), (11.4, 0.55, 0.55), "brass")
    # Three glowing starting-signal lamps across the gantry bar.
    for lx in (-2.4, 0.0, 2.4):
        mb.sphere((lx, 3.78, 4.95), (0.32, 0.24, 0.32), 6, 4, "lamp", smooth=False)
    # Pit fuel drums & spare turbine crate stacked clear of combat slots along +Y.
    for dx in (-4.0, -3.2):
        mb.tube((dx, 3.4, 0.0), (dx, 3.4, 1.05), 0.36, 0.36, sides=_q(hq, 8, 5), color="rust")
    mb.box((3.7, 3.4, 0.55), (1.5, 1.1, 1.1), "wood_mid")
    mb.box((3.7, 3.4, 1.16), (1.1, 0.6, 0.22), "brass")
    # Low perimeter mooring bollards leaving -Y open.
    for sx in (-1, 1):
        mb.box((sx * 7.1, 0.8, 0.45), (0.36, 7.6, 0.9), "wood_dark")
    _combat_slots(mb, floor)


ROXANNE_PROPS = {
    "SM_Prop_RaceGateRing": race_gate_ring,
    "SM_Prop_GuildPennant": guild_pennant,
    "SM_Prop_CharterSeal": charter_seal,
}

ROXANNE_SHIPS = {
    "SM_Ship_Spindle": spindle,
    "SM_Ship_GildedDart": gilded_dart,
    "SM_Ship_Millstone": millstone,
}

ROXANNE_PLACES = {
    "SM_Env_Deck_Spindle": deck_spindle,
    "SM_Env_PitBarge": pit_barge,
}

ROXANNE_FACTIONS = {
    "SM_Prop_RaceGateRing": "Gilded",
    "SM_Prop_GuildPennant": "Azure",
    "SM_Prop_CharterSeal": "Gilded",
    "SM_Ship_Spindle": "Crimson",
    "SM_Ship_GildedDart": "Syndicate",
    "SM_Ship_Millstone": "Azure",
    "SM_Env_Deck_Spindle": "Crimson",
    "SM_Env_PitBarge": "Scrap",
}
