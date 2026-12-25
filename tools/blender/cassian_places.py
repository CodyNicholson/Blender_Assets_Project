"""Props, ships, and environments for Cassian's campaign, "One Last Job".

Conventions: Z up, metres, -Y is front (ship bows face -Y; environments keep -Y open for the
camera). Uses only existing swatches in palette.py and stays well under mobile budgets.
"""
import math

from mathutils import Matrix

from story_env import _combat_slots
from story_ships import _q, base_sockets, broadside, cosine_ts, gasbag, gasbag_band, nacelle, rope, shell

TAU = 2 * math.pi


# ---- Props ----------------------------------------------------------------------------------

def dispatch_box(mb, hq):
    """Brass-bound walnut false-bottom dispatch box holding unsent parchment letters."""
    # Main walnut box body.
    mb.box((0.0, 0.0, 0.14), (0.62, 0.42, 0.28), "wood_dark")
    # Brass corner strips and front lock plate (-Y).
    mb.box((0.0, -0.215, 0.18), (0.14, 0.03, 0.10), "brass")
    for sx in (-1, 1):
        mb.box((sx * 0.29, 0.0, 0.14), (0.06, 0.44, 0.30), "brass")
    # Propped false-bottom lid tilted back on +Y edge.
    with mb.xf(Matrix.Translation((0.0, 0.20, 0.28)) @ Matrix.Rotation(math.radians(-62), 4, 'X')):
        mb.box((0.0, -0.20, 0.025), (0.62, 0.42, 0.05), "wood_dark")
    # Stack of unsent letters tied inside, top one sealed in crimson wax.
    mb.box((-0.02, 0.0, 0.30), (0.36, 0.24, 0.06), "parchment")
    mb.sphere((-0.02, -0.02, 0.338), (0.04, 0.04, 0.015), 6, 3, "gem_red", smooth=False)
    mb.socket("grip", (0.0, 0.0, 0.18))


def crimson_sash(mb, hq):
    """Coiled frayed crimson pirate sash tied in Cassian's double-loop knot."""
    sides = _q(hq, 12, 8)
    coil = [(0.16 * math.cos(TAU * k / sides), 0.16 * math.sin(TAU * k / sides), 0.08 + 0.02 * math.sin(2 * TAU * k / sides)) for k in range(sides + 1)]
    mb.path(coil, [0.042] * len(coil), 5, "gem_red")
    # Central double-loop knot.
    mb.sphere((0.0, -0.15, 0.10), (0.075, 0.055, 0.06), 6, 4, "gem_red", smooth=False)
    # Two frayed tails spilling forward (-Y).
    mb.plate([(-0.04, -0.16, 0.10), (-0.01, -0.16, 0.10), (-0.10, -0.44, 0.02), (-0.16, -0.42, 0.02)], 0.024, "gem_red")
    mb.plate([(0.01, -0.16, 0.10), (0.04, -0.16, 0.10), (0.14, -0.40, 0.02), (0.08, -0.42, 0.02)], 0.024, "gem_red")
    mb.socket("grip", (0.0, 0.0, 0.08))


def pardon_scroll(mb, hq):
    """Rolled cream vellum Imperial pardon stamped with a cracked gilded sunburst seal."""
    sides = _q(hq, 10, 6)
    mb.tube((-0.24, 0.0, 0.12), (0.24, 0.0, 0.12), 0.075, 0.075, sides=sides, color="parchment")
    for sx in (-1, 1):
        mb.tube((sx * 0.24, 0.0, 0.12), (sx * 0.28, 0.0, 0.12), 0.082, 0.082, sides=sides, color="wood_dark")
    # Flat unrolled corner banner with gold wax seal.
    mb.plate([(-0.20, -0.06, 0.12), (0.20, -0.06, 0.12), (0.20, -0.32, 0.02), (-0.20, -0.32, 0.02)], 0.018, "parchment")
    mb.sphere((0.0, -0.20, 0.08), (0.068, 0.068, 0.022), 8, 3, "gold", smooth=False)
    # Dark hairline crack splitting the wax seal.
    mb.box((0.0, -0.20, 0.098), (0.012, 0.125, 0.012), "abyss")
    mb.socket("grip", (0.0, 0.0, 0.12))


def keel_rivet(mb, hq):
    """Oversized pitted hex-head rusted iron keel-rivet kept from Cinder-Spire."""
    mb.tube((0.0, 0.0, 0.0), (0.0, 0.0, 0.34), 0.085, 0.078, sides=_q(hq, 8, 6), color="rust")
    mb.tube((0.0, 0.0, 0.34), (0.0, 0.0, 0.48), 0.165, 0.145, sides=6, color="iron")
    mb.tube((0.0, 0.0, 0.0), (0.0, 0.0, 0.06), 0.125, 0.105, sides=6, color="iron_light")
    mb.socket("grip", (0.0, 0.0, 0.22))


def prime_harness(mb, hq):
    """Scorched copper-and-gold Prime Core chest harness with glowing blue core node."""
    sides = _q(hq, 10, 6)
    # Curved chest ribs wrapping around +Y.
    for z in (0.14, 0.28, 0.42):
        pts = [(0.24 * math.cos(math.pi * k / 6), -0.18 * math.sin(math.pi * k / 6), z) for k in range(7)]
        mb.path(pts, [0.024] * len(pts), 4, "rust" if z == 0.28 else "gold")
    # Scorched vertical leather straps.
    for sx in (-1, 1):
        mb.box((sx * 0.12, -0.15, 0.28), (0.055, 0.032, 0.44), "cloth_black")
    # Central glowing Prime Core node.
    mb.sphere((0.0, -0.20, 0.28), (0.095, 0.055, 0.095), sides, 5, "gold", smooth=False)
    mb.sphere((0.0, -0.23, 0.28), (0.062, 0.04, 0.062), sides, 4, "liftstone", smooth=False)
    mb.socket("grip", (0.0, 0.0, 0.28))


# ---- Ships ----------------------------------------------------------------------------------

def _tug_width(t):
    half = 2.05
    if t < 0.30:
        return half * max(0.14, math.sin(math.pi / 2 * t / 0.30) ** 0.65)
    return half * (1.0 - 0.34 * ((t - 0.30) / 0.70) ** 1.4)


def tin_swallow(mb, hq):
    """Squat patched Scrap-Winds lift-tug: faded blue-and-rust belly, stubby prow (-Y),
    twin oversized aft nacelles, slung cargo harness, patched canvas gasbag aloft."""
    length = 11.6
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _tug_width(t)
        bow = max(0.0, 1.0 - t / 0.30) ** 2
        stern = max(0.0, (t - 0.72) / 0.28) ** 2
        keel = 0.0 + 1.2 * bow + 0.3 * stern
        deck = 2.1 + 0.65 * bow + 0.25 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "cloth_blue" if r >= 2 else "wood_mid",
        power=0.72, tumble=0.14, deck_color="wood_deck",
        cell_paint=lambda i, row: "rust" if (row == 1 and i % 3 == 0) else "cloth_blue" if row >= 2 else "wood_dark",
    )

    # Stubby iron bumper prow facing -Y.
    mb.box((0.0, -5.85, 2.0), (2.2, 0.65, 0.9), "iron")
    # Small box wheelhouse with glowing amber windows.
    mb.box((0.0, 1.4, 2.85), (2.2, 2.8, 1.35), "wood_mid")
    mb.box((0.0, 1.4, 3.62), (2.4, 3.0, 0.20), "rust")
    mb.box((0.0, -0.02, 3.0), (1.45, 0.14, 0.42), "lamp")

    # Twin oversized aft tug nacelles.
    for idx, sx in enumerate((-1, 1)):
        nacelle(mb, sx * 2.35, 3.9, 2.2, 2.2, 0.62, hq, "aft", root_x=sx * 1.4, color="iron", index=idx, pylon_color="rust")

    # Slung cargo crate underneath hull center.
    mb.box((0.0, 0.0, -0.75), (1.9, 2.6, 0.95), "wood_light")
    for sx in (-1, 1):
        rope(mb, (sx * 0.95, -1.0, 0.15), (sx * 0.95, -1.0, -0.55), 0.05, hq, "rope")
        rope(mb, (sx * 0.95, 1.0, 0.15), (sx * 0.95, 1.0, -0.55), 0.05, hq, "rope")

    # Patched canvas gasbag aloft.
    gasbag(mb, 0.0, 0.3, 6.4, 9.2, 1.95, _q(hq, 12, 7), _q(hq, 7, 4), lambda i, j: "canvas" if (i + j) % 3 != 0 else "cloth_blue", flat=0.86)
    gasbag_band(mb, 0.0, 0.3, 6.4, 9.2, 1.95, 0.5, _q(hq, 12, 7), "rust", flat=0.86)
    for sx in (-1, 1):
        rope(mb, (sx * 1.5, -1.8, 2.2), (sx * 1.5, -1.6, 5.2), 0.06, hq, "rope")
        rope(mb, (sx * 1.5, 2.5, 2.2), (sx * 1.5, 2.3, 5.2), 0.06, hq, "rope")

    broadside(mb, (-1.8, 0.0), 2.2, lambda _y: 1.9, 0.9, 0.14, hq, color="iron")
    base_sockets(mb, 2.05, 2.2, 6.4, 3.9, 3.0)


def _barge_nine_width(t):
    half = 2.65
    if t < 0.25:
        return half * max(0.16, math.sin(math.pi / 2 * t / 0.25) ** 0.65)
    if t > 0.78:
        return half * (1.0 - 0.28 * ((t - 0.78) / 0.22) ** 1.3)
    return half


def barge_nine(mb, hq):
    """Heavy chained Armada prison transport: iron-barred deck cages, twin forward
    searchlight towers, bow towing rings (-Y), heavy dark gasbag."""
    length = 15.6
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 12, 6)):
        y = -half + t * length
        w = _barge_nine_width(t)
        bow = max(0.0, 1.0 - t / 0.24) ** 2
        stern = max(0.0, (t - 0.80) / 0.20) ** 2
        keel = 0.0 + 1.3 * bow + 0.4 * stern
        deck = 2.4 + 0.7 * bow + 0.4 * stern
        stations.append((y, w, keel, deck))

    shell(
        mb, stations, _q(hq, 4, 3),
        lambda r: "iron" if r < 2 else "cloth_black",
        power=0.72, tumble=0.10, deck_color="iron_light",
        cell_paint=lambda i, row: "gold" if (row == _q(hq, 3, 2) and i % 4 == 0) else "iron" if row >= 1 else "abyss",
    )

    # Bow towing rings anchored cleanly onto the bow cheek plates (-Y).
    for sx in (-1, 1):
        mb.sphere((sx * 1.15, -7.05, 2.35), (0.28, 0.22, 0.28), 6, 4, "brass", smooth=False)

    # Iron-barred prison cage deckhouse amidships.
    mb.box((0.0, -0.4, 3.8), (4.1, 6.2, 0.24), "iron")
    mb.box((0.0, -0.4, 2.5), (4.1, 6.2, 0.20), "iron_light")
    bar_ys = (-3.0, -1.7, -0.4, 0.9, 2.2) if hq else (-2.6, -0.4, 1.8)
    for by in bar_ys:
        for sx in (-1.95, 1.95):
            mb.tube((sx, by, 2.5), (sx, by, 3.8), 0.10, 0.10, sides=4, color="iron")

    # Twin forward searchlight towers with glowing lamp lenses facing -Y.
    for idx, sx in enumerate((-1, 1)):
        mb.box((sx * 1.85, -4.6, 3.9), (0.9, 0.9, 2.6), "iron")
        mb.sphere((sx * 1.85, -5.05, 4.9), (0.36, 0.22, 0.36), 6, 4, "lamp", smooth=False)
        nacelle(mb, sx * 3.0, 5.2, 2.5, 2.4, 0.65, hq, "aft", root_x=sx * 2.1, color="iron", index=idx, pylon_color="gold")

    # Heavy riveted dark gasbag with subtle gold band.
    gasbag(mb, 0.0, 0.2, 8.2, 11.4, 2.15, _q(hq, 12, 7), _q(hq, 7, 4), lambda i, j: "cloth_black" if (i + j) % 2 == 0 else "iron", flat=0.88)
    gasbag_band(mb, 0.0, 0.2, 8.2, 11.4, 2.15, 0.5, _q(hq, 12, 7), "gold", flat=0.88)
    for sx in (-1, 1):
        rope(mb, (sx * 2.0, -3.0, 2.6), (sx * 1.9, -2.8, 7.0), 0.07, hq, "iron")
        rope(mb, (sx * 2.0, 2.6, 2.6), (sx * 1.9, 2.4, 7.0), 0.07, hq, "iron")

    broadside(mb, (-3.2, -0.8, 1.6), 2.4, lambda _y: 2.55, 1.0, 0.16, hq, color="iron")
    base_sockets(mb, 2.65, 2.5, 8.2, 5.2, 4.0)


# ---- Environments ---------------------------------------------------------------------------

def cinder_spire_dock(mb, hq):
    """Ash-stained lower-stratum mooring pier at Cinder-Spire: timber planks, back-left iron
    gantry crane, Lift-Stone ration barrels, glowing coal brazier. -Y open for camera."""
    floor = 0.0
    mb.box((0.0, 0.0, -0.25), (14.8, 9.8, 0.5), "wood_deck")
    # Support pilings.
    for px in (-6.4, -2.2, 2.2, 6.4):
        for py in (-4.4, 4.4):
            mb.tube((px, py, -2.4), (px, py, 0.0), 0.28, 0.26, sides=_q(hq, 6, 4), color="wood_dark")

    # Back-left iron gantry crane (+Y, -X).
    mb.box((-5.2, 4.1, 2.8), (0.55, 0.55, 5.6), "iron")
    mb.box((-3.2, 4.1, 5.35), (4.6, 0.48, 0.48), "rust")
    mb.tube((-1.4, 4.1, 5.15), (-1.4, 4.1, 3.0), 0.08, 0.08, sides=4, color="iron_light")
    mb.box((-1.4, 4.1, 2.65), (0.85, 0.85, 0.72), "wood_mid")

    # Stacked Lift-Stone ration barrels along back edge (+Y).
    for bx, by in ((1.8, 4.0), (2.75, 4.0), (2.25, 3.25)):
        mb.tube((bx, by, 0.0), (bx, by, 1.05), 0.36, 0.34, sides=_q(hq, 8, 5), color="wood_mid")
        mb.box((bx, by - 0.34, 0.65), (0.24, 0.06, 0.24), "liftstone")

    # Glowing coal brazier on back-right (+X, +Y).
    mb.tube((5.4, 3.6, 0.0), (5.4, 3.6, 1.0), 0.32, 0.46, sides=_q(hq, 8, 5), color="iron")
    mb.sphere((5.4, 3.6, 1.15), (0.42, 0.42, 0.28), 6, 4, "ember", smooth=False)

    # Low back mooring rail.
    mb.box((0.0, 4.75, 0.85), (14.4, 0.18, 0.16), "wood_dark")
    for px in (-6.8, -3.4, 0.0, 3.4, 6.8):
        mb.box((px, 4.75, 0.45), (0.22, 0.22, 0.90), "wood_dark")

    _combat_slots(mb, floor)


def cirrus_drydock(mb, hq):
    """Cirrus Imperial drydock cradling the unpainted prototype Sovereign Gale keel along +Y. -Y open."""
    floor = 0.0
    mb.box((0.0, 0.0, -0.25), (15.2, 10.2, 0.5), "wood_deck")

    # Towering timber-and-steel scaffolding along back (+Y).
    for sx in (-6.2, -2.0, 2.0, 6.2):
        mb.box((sx, 4.4, 2.9), (0.44, 0.44, 5.8), "iron")
    mb.box((0.0, 4.4, 5.55), (13.4, 0.45, 0.45), "wood_mid")
    mb.box((0.0, 4.4, 3.25), (13.4, 0.36, 0.28), "iron_light")

    # Unpainted prototype warship keel ribs behind gantry line (+Y).
    mb.box((0.0, 3.4, 0.65), (9.8, 0.65, 1.3), "wood_light")
    for rx in (-3.6, -1.2, 1.2, 3.6):
        mb.box((rx, 3.7, 2.1), (0.26, 1.25, 2.9), "wood_light")
    # Glowing copper Lift-Core pipe along spine.
    mb.tube((-4.4, 3.35, 1.55), (4.4, 3.35, 1.55), 0.16, 0.16, sides=_q(hq, 8, 5), color="brass")
    mb.sphere((0.0, 3.25, 1.55), (0.38, 0.28, 0.38), 6, 4, "liftstone", smooth=False)

    _combat_slots(mb, floor)


def chart_room(mb, hq):
    """Rain-streaked captain's chart room aboard The Sovereign Gale: oak floor, curved
    stern window (+Y), drafting table with unrolled chart, brass compass, storm-lantern. -Y open."""
    floor = 0.0
    mb.box((0.0, 0.0, -0.25), (14.4, 9.6, 0.5), "wood_deck")

    # Timber stern bulkhead (+Y) with multi-pane blue-lit night window.
    mb.box((0.0, 4.65, 2.45), (14.4, 0.5, 4.9), "wood_dark")
    for wx in (-3.4, 0.0, 3.4):
        mb.box((wx, 4.35, 2.75), (2.4, 0.18, 2.1), "storm")
        mb.box((wx, 4.26, 2.75), (0.14, 0.08, 2.15), "wood_dark")
        mb.box((wx, 4.26, 2.75), (2.45, 0.08, 0.14), "wood_dark")

    # Heavy bolted drafting table pushed back near +Y clear of combat slots.
    mb.box((0.0, 3.25, 0.55), (3.8, 1.5, 1.1), "wood_dark")
    mb.box((0.0, 3.25, 1.14), (4.1, 1.75, 0.10), "wood_mid")
    # Unrolled map parchment, brass compass, glowing storm-lantern.
    mb.box((-0.2, 3.20, 1.21), (2.2, 1.1, 0.04), "parchment")
    mb.sphere((1.15, 3.15, 1.24), (0.16, 0.16, 0.06), 8, 3, "gold", smooth=False)
    mb.tube((-1.45, 3.25, 1.20), (-1.45, 3.25, 1.62), 0.14, 0.12, sides=6, color="lamp")

    # Low side wainscot rails leaving -Y completely open.
    for sx in (-1, 1):
        mb.box((sx * 7.05, 0.6, 1.4), (0.35, 8.4, 2.8), "wood_dark")

    _combat_slots(mb, floor)


CASSIAN_PROPS = {
    "SM_Prop_DispatchBox": dispatch_box,
    "SM_Prop_CrimsonSash": crimson_sash,
    "SM_Prop_PardonScroll": pardon_scroll,
    "SM_Prop_KeelRivet": keel_rivet,
    "SM_Prop_PrimeHarness": prime_harness,
}

CASSIAN_SHIPS = {
    "SM_Ship_TinSwallow": tin_swallow,
    "SM_Ship_BargeNine": barge_nine,
}

CASSIAN_PLACES = {
    "SM_Env_CinderSpireDock": cinder_spire_dock,
    "SM_Env_CirrusDrydock": cirrus_drydock,
    "SM_Env_ChartRoom": chart_room,
}

CASSIAN_FACTIONS = {
    "SM_Prop_DispatchBox": "Scrap",
    "SM_Prop_CrimsonSash": "Crimson",
    "SM_Prop_PardonScroll": "Gilded",
    "SM_Prop_KeelRivet": "Scrap",
    "SM_Prop_PrimeHarness": "Gilded",
    "SM_Ship_TinSwallow": "Scrap",
    "SM_Ship_BargeNine": "Gilded",
    "SM_Env_CinderSpireDock": "Scrap",
    "SM_Env_CirrusDrydock": "Gilded",
    "SM_Env_ChartRoom": "Crimson",
}
