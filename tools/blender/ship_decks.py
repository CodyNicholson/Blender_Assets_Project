"""Per-ship boarding combat deck arenas (SM_Env_Deck_<Ship>).

Every deck matches its ship's exact silhouette cues, hull/superstructure geometry,
and palette swatches (so ship_styles.py swatch remaps apply identically to both
the ship and its boarding deck).

Conventions:
- Z up, metres. Camera side (-Y) stays completely open.
- Combat lanes (x in [-7.2, 7.2], y in [-2.5, 2.0], z > floor + 0.05) stay clear.
- Iconic ship features sit along the back (+Y >= 2.5), far ends (|x| >= 7.3),
  and overhead (z >= 4.0) so they frame the fight cleanly.
- Calls story_env._combat_slots(mb, floor) for party_slot_1..4, enemy_slot_1..4,
  centre_stage, and camera_look_at.
- Budgets: <= 1500 tris HQ (environment), <= 600 tris LQ (environment_low), 1 material.
"""
import math
from mathutils import Matrix

import story_env


def _q(hq, high, low):
    return high if hq else low


def _deck_floor(mb, hq, half_l=8.2, half_w=4.2, floor=0.6,
                planks=("wood_deck", "wood_light", "wood_deck", "wood_mid"),
                hull_under="wood_dark", hull_trim=None):
    """Builds the main deck floor, recessed sub-deck, and tapered under-hull skirt."""
    rows = _q(hq, 8, 4)
    pw = 2.0 * half_w / rows
    for r in range(rows):
        y = -half_w + (r + 0.5) * pw
        mb.box((0, y, floor - 0.05), (2.0 * half_l - 0.04, pw - 0.025, 0.1), planks[r % len(planks)])
    mb.box((0, 0, floor / 2 - 0.05), (2.0 * half_l, 2.0 * half_w, floor - 0.1), hull_under)
    # Sink 2 cm into the sub-deck so the gate never welds flush faces.
    mb.box((0, 0, -0.58), (2.0 * half_l - 0.1, 2.0 * half_w - 0.1, 1.18), hull_under, top_scale=1.0)
    if hull_trim:
        mb.box((0, half_w - 0.04, 0.05), (2.0 * half_l - 0.08, 0.08, 0.35), hull_trim)


def _bulwark_rails(mb, half_l=8.2, half_w=4.2, floor=0.6,
                   wall="wood_mid", cap="faction_a", wall_h=1.0, wall_t=0.22):
    """Solid back (+Y) and side (+/-X) bulwarks with cap rail; -Y stays open."""
    z = floor + wall_h / 2.0
    y = half_w - wall_t / 2.0
    mb.box((0, y, z), (2.0 * half_l, wall_t, wall_h), wall)
    mb.box((0, y, floor + wall_h + 0.06), (2.0 * half_l + 0.18, wall_t + 0.14, 0.12), cap)
    for sign in (1, -1):
        x = sign * (half_l - wall_t / 2.0)
        mb.box((x, 0, z), (wall_t, 2.0 * half_w, wall_h), wall)
        mb.box((x, 0, floor + wall_h + 0.06), (wall_t + 0.14, 2.0 * half_w + 0.18, 0.12), cap)


def _torus(mb, cx, cy, cz, major_r, minor_r, sides, ring_sides, color, rot_x=0.0, rot_y=0.0):
    xf = Matrix.Translation((cx, cy, cz))
    if rot_x:
        xf = xf @ Matrix.Rotation(rot_x, 4, "X")
    if rot_y:
        xf = xf @ Matrix.Rotation(rot_y, 4, "Y")
    rings = []
    for i in range(sides):
        th = 2.0 * math.pi * i / sides
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(ring_sides):
            ph = 2.0 * math.pi * j / ring_sides
            r = major_r + minor_r * math.cos(ph)
            z = minor_r * math.sin(ph)
            ring.append((r * ct, r * st, z))
        rings.append(ring)
    rings.append(rings[0])
    with mb.xf(xf):
        mb.loft(rings, color, caps=(False, False), smooth=True)


def _turret_prop(mb, x, y, z, radius, height, barrels, barrel_len, barrel_r, hq,
                 base_col="steel", gun_col="iron", dir_y=-1.0):
    sides = _q(hq, 8, 5)
    with mb.xf(Matrix.Translation((x, y, z))):
        mb.lathe([(radius * 1.05, 0.0), (radius, height * 0.72), (radius * 0.76, height)], sides, base_col, smooth=False)
    for i in range(barrels):
        bx = x + (i - (barrels - 1) / 2.0) * (radius * 0.52)
        bz = z + height * 0.56
        by0 = y + dir_y * radius * 0.5
        by1 = by0 + dir_y * barrel_len
        mb.tube((bx, by0, bz), (bx, by1, bz + 0.08), barrel_r, barrel_r * 0.85, sides=_q(hq, 5, 4), color=gun_col)


def _crystal(mb, p0, p1, r0, r1, sides, color):
    mid = tuple(a + (b - a) * 0.72 for a, b in zip(p0, p1))
    mb.path([p0, mid, p1], [r0, r1, 0.025], sides, color, smooth=False)


def _mast_sail(mb, x, y, floor, top_z, yard_w, hq, pole="wood_mid", yard="wood_dark",
               sail_col="canvas", tatter=False):
    mb.tube((x, y, floor), (x, y, top_z), 0.2, 0.11, sides=_q(hq, 6, 4), color=pole)
    yard_z = floor + (top_z - floor) * 0.68
    mb.tube((x - yard_w, y - 0.14, yard_z), (x + yard_w, y - 0.14, yard_z), 0.075, sides=4, color=yard)
    bottom_z = floor + (top_z - floor) * 0.24
    if tatter:
        pts = [
            (x - yard_w * 0.92, y - 0.18, yard_z - 0.08),
            (x + yard_w * 0.92, y - 0.18, yard_z - 0.08),
            (x + yard_w * 0.72, y - 0.5, bottom_z),
            (x + yard_w * 0.15, y - 0.4, bottom_z + 0.85),
            (x - yard_w * 0.3, y - 0.45, bottom_z + 0.15),
            (x - yard_w * 0.78, y - 0.5, bottom_z + 0.55),
        ]
    else:
        pts = [
            (x - yard_w * 0.94, y - 0.18, yard_z - 0.08),
            (x + yard_w * 0.94, y - 0.18, yard_z - 0.08),
            (x + yard_w * 0.8, y - 0.55, bottom_z),
            (x - yard_w * 0.8, y - 0.55, bottom_z),
        ]
    mb.plate(pts, 0.05, sail_col)


def _overhead_bag_belly(mb, cx, cy, cz, half_l, r, hq, color_fn, sides=None):
    """Bottom arc of an airship envelope hanging overhead along the back (+Y) to frame the sky."""
    s = sides or _q(hq, 10, 6)
    rings = _q(hq, 8, 5)
    profile = []
    for i in range(rings):
        t = 0.5 - 0.5 * math.cos(math.pi * (i + 0.5) / rings)
        rad = r * max(0.1, math.sin(math.pi * t ** 0.85) ** 0.72)
        profile.append((rad, -half_l + 2.0 * half_l * t))
    with mb.xf(Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
        mb.lathe(profile, s, color_fn, smooth=hq)


def _finish(mb, floor=0.6, spread=4.4, depth_step=1.05):
    story_env._combat_slots(mb, floor, spread=spread, depth_step=depth_step)


# ==============================================================================
# STORY SHIP DECKS (9)
# ==============================================================================

def deck_rust_wing(mb, hq):
    """SM_Env_Deck_RustWing: Compact gunboat deck, armored bow cockpit glass, outrigger wing spars & cigar envelope."""
    half_l, half_w, floor = 8.0, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("faction_b", "faction_a", "faction_b", "iron_light"),
                hull_under="iron", hull_trim="faction_c")
    _bulwark_rails(mb, half_l, half_w, floor, wall="faction_a", cap="faction_c", wall_h=0.95)

    # Sloped glass windscreen & gun mount at the right/bow end (+X) and cockpit turret at back.
    mb.box((0.0, 3.35, floor + 0.65), (4.6, 1.3, 1.3), "faction_c", top_scale=0.84)
    mb.plate([(-1.4, 2.7, floor + 0.5), (1.4, 2.7, floor + 0.5), (1.1, 2.45, floor + 1.55), (-1.1, 2.45, floor + 1.55)], 0.06, "glass")
    if hq:
        for sign in (1, -1):
            mb.box((sign * 4.5, 3.85, floor + 0.55), (2.0, 0.14, 0.65), "iron_light")
            mb.sphere((sign * 2.4, 3.2, floor + 1.45), 0.16, 6, 3, "lamp", smooth=False)
    # Swept outrigger wing & nacelle on back flank.
    for sign in (1, -1):
        mb.plate([(sign * 4.2, 4.0, floor + 0.4), (sign * 7.6, 5.4, floor + 1.4), (sign * 7.6, 6.2, floor + 1.3), (sign * 5.2, 4.0, floor + 0.35)], 0.09, "faction_a")
        mb.tube((sign * 6.8, 5.1, floor + 1.4), (sign * 8.4, 5.5, floor + 1.4), 0.38, 0.28, sides=_q(hq, 6, 4), color="iron_light")

    # Overhead iron-banded cigar envelope belly & mooring struts.
    env_z = floor + 6.4
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 3.6, env_z, 8.2, 2.1, hq,
                        lambda i, j: "iron" if i in (0, rings - 1) else ("canvas_dark" if hq and (i + j) % 5 == 0 else ("faction_a" if j % 2 else "faction_b")))
    for x in _q(hq, (-4.5, 0.0, 4.5), (-3.5, 3.5)):
        mb.tube((x, 3.7, floor + 0.9), (x * 0.9, 3.6, env_z - 1.8), 0.06, sides=4, color="iron")
    _finish(mb, floor)


def deck_scrap_raider(mb, hq):
    """SM_Env_Deck_ScrapRaider: Patchwork salvage barge with bolted rust plates, smokestack, crane & tattered tarp."""
    half_l, half_w, floor = 8.0, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("rust_dark", "rust", "wood_dark", "steel"),
                hull_under="rust_dark", hull_trim="iron")
    _bulwark_rails(mb, half_l, half_w, floor, wall="rust", cap="iron", wall_h=1.05)

    if hq:
        for x, col in ((-5.2, "iron"), (-1.4, "steel"), (2.8, "rust_dark"), (5.6, "iron_light")):
            mb.box((x, 3.85, floor + 0.52), (1.8, 0.14, 0.68), col)
    # Scrap boiler cabin + glowing ember firebox & tilted smokestack.
    mb.box((-3.8, 3.3, floor + 1.0), (3.4, 1.7, 2.0), "rust_dark", top_scale=0.88)
    mb.box((-3.8, 2.42, floor + 1.05), (1.5, 0.1, 0.65), "ember")
    mb.tube((-3.2, 3.5, floor + 1.9), (-2.9, 3.7, floor + 5.2), 0.34, 0.4, sides=_q(hq, 6, 4), color="iron")
    # Salvage crane at +X end.
    mb.tube((6.6, 3.2, floor), (6.6, 3.2, floor + 4.4), 0.18, sides=_q(hq, 5, 3), color="iron")
    mb.tube((6.6, 3.2, floor + 4.2), (8.6, 1.4, floor + 4.9), 0.12, sides=4, color="iron")
    mb.tube((8.6, 1.4, floor + 4.9), (8.6, 1.4, floor + 2.4), 0.035, sides=3, color="rope")
    # Patched scrap sail & mismatched gasbag overhead.
    _mast_sail(mb, 2.2, 3.2, floor, floor + 5.6, 2.4, hq, pole="iron", yard="rust_dark", sail_col="canvas_dark", tatter=True)
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.5, 4.0, floor + 6.8, 7.6, 2.2, hq,
                        lambda i, j: "iron" if i in (0, rings - 1) else ("cloth_brown" if (i + j) % 3 == 0 else ("faction_b" if j % 2 else "faction_a")))
    _finish(mb, floor)


def deck_smuggler_runner(mb, hq):
    """SM_Env_Deck_SmugglerRunner: Sleek mahogany & brass runner with cargo crates, lanterns & swept sail."""
    half_l, half_w, floor = 8.2, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("wood_deck", "wood_light", "wood_mid", "wood_deck"),
                hull_under="wood_dark", hull_trim="faction_c")
    _bulwark_rails(mb, half_l, half_w, floor, wall="wood_mid", cap="brass", wall_h=0.95)

    # Midships cabin with lit brass portholes.
    mb.box((0.0, 3.3, floor + 0.9), (4.6, 1.6, 1.8), "wood_mid", top_scale=0.9)
    mb.box((0.0, 3.3, floor + 1.86), (4.9, 1.8, 0.15), "faction_c")
    for x in (-1.4, 0.0, 1.4):
        mb.box((x, 2.48, floor + 0.95), (0.75, 0.08, 0.62), "lamp")
    # Cargo crates at deck ends.
    for x, y, s in ((-7.4, 1.4, 0.85), (7.4, -0.6, 0.85), (7.4, 1.2, 0.65)):
        mb.box((x, y, floor + s / 2), (s, s, s), "wood_light")
    # Swept bow sail & twin slim gasbags overhead.
    _mast_sail(mb, -4.4, 3.1, floor, floor + 5.8, 2.1, hq, pole="wood_dark", yard="brass", sail_col="faction_b")
    for sign, label in ((1, "L"), (-1, "R")):
        mb.tube((sign * 7.6, 3.8, floor + 0.8), (sign * 8.6, 4.2, floor + 0.8), 0.36, 0.28, sides=_q(hq, 6, 4), color="brass")
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 3.9, floor + 6.7, 7.8, 2.0, hq,
                        lambda i, j: "faction_c" if i in (0, rings - 1) else ("faction_a" if j % 2 else "faction_b"))
    _finish(mb, floor)


def deck_mirage(mb, hq):
    """SM_Env_Deck_Mirage: Faceted stealth clipper with plasma wale glow, lateen sails & manta lift-wing."""
    half_l, half_w, floor = 8.4, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("faction_c", "wood_dark", "faction_c", "iron"),
                hull_under="faction_c", hull_trim="silver")
    _bulwark_rails(mb, half_l, half_w, floor, wall="faction_c", cap="silver", wall_h=0.85)

    # Plasma stealth strip along the back rail & stealth glass canopy.
    mb.tube((-8.0, 3.82, floor + 0.82), (8.0, 3.82, floor + 0.82), 0.045, sides=4, color="plasma")
    mb.sphere((-3.2, 3.25, floor + 0.55), (1.8, 0.95, 0.65), _q(hq, 8, 5), 4, "glass")
    # Raked lateen stealth fins/sails.
    for x in (-1.2, 3.2):
        mb.tube((x, 3.2, floor), (x + 0.8, 3.2, floor + 5.6), 0.09, 0.05, sides=4, color="wood_dark")
        mb.plate([(x + 0.1, 3.15, floor + 0.4), (x + 0.85, 3.15, floor + 5.3), (x + 3.4, 3.15, floor + 1.2)], 0.05, "faction_b")
    # Twin stern plasma afterburner nacelles at far ends.
    for sign in (1, -1):
        mb.tube((sign * 7.5, 3.6, floor + 0.85), (sign * 8.8, 3.9, floor + 0.85), 0.48, 0.42, sides=_q(hq, 8, 5), color="iron_light")
        mb.sphere((sign * 8.85, 3.9, floor + 0.85), (0.14, 0.36, 0.36), 6, 3, "plasma")
    # Flat manta lift-wing canopy overhead.
    rings = _q(hq, 8, 5)
    with mb.xf(Matrix.Diagonal((1.0, 1.35, 0.55, 1.0))):
        _overhead_bag_belly(mb, 0.0, 2.8, (floor + 6.4) / 0.55, 8.2, 2.4, hq,
                            lambda i, j: "faction_c" if i in (0, rings - 1) else ("faction_a" if j % 2 else "faction_b"))
    _finish(mb, floor)


def deck_bastion(mb, hq):
    """SM_Env_Deck_Bastion: Sloped ironclad casemate deck with armored gun slits, mortar & twin stacks."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron", "steel", "iron_light"),
                hull_under="iron", hull_trim="faction_a")
    # Sloped ironclad casemate wall behind (+Y).
    mb.loft([
        [(-half_l, 3.2, floor), (half_l, 3.2, floor), (half_l, 4.3, floor), (-half_l, 4.3, floor)],
        [(-half_l + 0.4, 3.65, floor + 2.1), (half_l - 0.4, 3.65, floor + 2.1), (half_l - 0.4, 4.3, floor + 2.1), (-half_l + 0.4, 4.3, floor + 2.1)],
    ], "steel")
    mb.box((0.0, 3.85, floor + 2.2), (2.0 * half_l - 0.6, 0.72, 0.16), "faction_a")
    for sign in (1, -1):
        mb.box((sign * (half_l - 0.14), 0.0, floor + 0.5), (0.28, 2.0 * half_w, 1.0), "steel")
    # Conning slit, mortar & twin smokestacks with faction_b bands.
    mb.box((-3.8, 3.25, floor + 2.55), (2.4, 1.2, 0.75), "iron", top_scale=0.86)
    mb.box((-3.8, 2.63, floor + 2.6), (1.6, 0.08, 0.24), "lamp")
    mb.tube((0.0, 3.6, floor + 2.1), (-0.7, 3.1, floor + 3.8), 0.42, 0.52, sides=_q(hq, 8, 4), color="iron")
    for x in (3.2, 4.8):
        mb.tube((x, 3.8, floor + 2.1), (x, 3.8, floor + 4.4), 0.36, 0.32, sides=_q(hq, 6, 4), color="iron")
        if hq:
            mb.tube((x, 3.8, floor + 4.05), (x, 3.8, floor + 4.4), 0.4, 0.4, sides=6, color="faction_b")
    if hq:
        for x in (-5.6, -2.0, 1.6, 5.2):
            mb.tube((x, 3.45, floor + 1.15), (x, 2.65, floor + 1.15), 0.14, 0.11, sides=6, color="iron_light")
    # Armored gas cell overhead.
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.0, floor + 6.6, 8.2, 2.3, hq,
                        lambda i, j: "iron" if i in (0, rings - 1) else ("steel" if j % 2 else "faction_a"))
    _finish(mb, floor)


def deck_tartarus_aloft(mb, hq):
    """SM_Env_Deck_TartarusAloft: Steel prison fortress deck with barred keep cells, corner watchtowers & velvet trim."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron", "steel", "iron"),
                hull_under="iron", hull_trim="faction_a")
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="faction_b", wall_h=1.05)

    # Fortress keep wall along +Y with barred glowing cell windows.
    mb.box((0.0, 3.9, floor + 1.9), (13.6, 1.4, 2.8), "steel", top_scale=0.95)
    mb.box((0.0, 3.9, floor + 3.42), (14.0, 1.6, 0.24), "faction_b")
    mb.box((0.0, 3.9, floor + 4.2), (6.0, 1.3, 1.4), "faction_a", top_scale=0.9)
    for x in _q(hq, (-4.8, -2.4, 0.0, 2.4, 4.8), (-3.6, 0.0, 3.6)):
        mb.box((x, 3.16, floor + 1.9), (0.9, 0.1, 1.1), "abyss")
        mb.box((x, 3.12, floor + 1.9), (0.6, 0.06, 0.78), "lamp")
        if hq:
            for bx in (-0.2, 0.2):
                mb.box((x + bx, 3.06, floor + 1.9), (0.07, 0.07, 1.15), "iron")
    # Twin corner watchtowers with searchlights.
    for sign in (1, -1):
        tx = sign * 7.6
        mb.tube((tx, 3.6, floor), (tx, 3.6, floor + 4.6), 0.78, 0.62, sides=_q(hq, 6, 4), color="steel")
        mb.box((tx, 3.6, floor + 4.85), (1.5, 1.5, 0.65), "faction_a")
        mb.box((tx - sign * 0.65, 3.1, floor + 4.85), (0.28, 0.6, 0.45), "lamp")
    # Luxury War Room banner accent atop the keep.
    mb.box((0.0, 3.9, floor + 5.35), (3.4, 1.1, 0.9), "velvet")
    mb.box((0.0, 3.9, floor + 5.88), (3.6, 1.2, 0.14), "gold")
    _finish(mb, floor)


def deck_armada_corvette(mb, hq):
    """SM_Env_Deck_ArmadaCorvette: Sleek white-and-gold Armada escort deck with finned standard & eagle trim."""
    half_l, half_w, floor = 8.0, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("enamel", "faction_a", "enamel", "enamel"),
                hull_under="faction_a", hull_trim="gold_dark")
    _bulwark_rails(mb, half_l, half_w, floor, wall="enamel", cap="gold_dark", wall_h=0.95)

    # White-and-gold quarterdeck cabin with warm lamp portholes.
    mb.box((0.0, 3.4, floor + 0.95), (4.8, 1.5, 1.9), "enamel", top_scale=0.88)
    mb.box((0.0, 3.4, floor + 1.98), (5.1, 1.7, 0.16), "gold_dark")
    for x in (-1.4, 0.0, 1.4):
        mb.box((x, 2.63, floor + 1.0), (0.72, 0.08, 0.62), "lamp")
    # Armada keel-line mast & gilded pennant.
    _mast_sail(mb, -3.6, 3.2, floor, floor + 5.8, 1.9, hq, pole="gold_dark", yard="gold", sail_col="faction_c")
    # Winged gold nacelle accents & white/gold envelope belly.
    for sign in (1, -1):
        mb.plate([(sign * 4.8, 3.8, floor + 0.5), (sign * 8.2, 4.8, floor + 1.3), (sign * 8.0, 5.5, floor + 1.2), (sign * 5.4, 3.9, floor + 0.45)], 0.08, "enamel")
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.0, floor + 6.6, 7.8, 2.2, hq,
                        lambda i, j: "faction_c" if i in (0, rings - 1) else ("faction_a" if j % 3 == 0 else "enamel"))
    _finish(mb, floor)


def deck_armada_frigate(mb, hq):
    """SM_Env_Deck_ArmadaFrigate: Heavy Armada siege & missile frigate deck with towering siege turret & missile bays."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("enamel", "faction_a", "enamel", "gold_dark"),
                hull_under="faction_a", hull_trim="gold_dark")
    _bulwark_rails(mb, half_l, half_w, floor, wall="enamel", cap="gold_dark", wall_h=1.05)

    # Bridge superstructure + lit windows.
    mb.box((-3.8, 3.5, floor + 1.15), (4.2, 1.6, 2.3), "enamel", top_scale=0.88)
    mb.box((-3.8, 3.5, floor + 2.4), (4.5, 1.8, 0.16), "gold_dark")
    mb.box((-3.8, 3.5, floor + 3.0), (2.8, 1.2, 1.1), "faction_a", top_scale=0.86)
    for x in (-4.8, -3.8, -2.8):
        mb.box((x, 2.86, floor + 3.05), (0.55, 0.08, 0.42), "lamp")
    # Siege turret drum & long cannon barrel along the back rail.
    _turret_prop(mb, 3.6, 3.3, floor, 1.35, 0.9, 1, 3.2, 0.26, hq, base_col="faction_a", gun_col="iron")
    # Vertical missile rack battery center-back.
    mb.box((0.2, 3.45, floor + 0.75), (2.6, 1.2, 1.5), "faction_a")
    for mx in (-0.5, 0.2, 0.9):
        mb.tube((mx, 3.45, floor + 1.4), (mx, 3.45, floor + 2.1), 0.22, 0.04, sides=5, color="ember" if mx == 0.2 else "enamel")
    # Twin Armada envelopes overhead + gold standard.
    mb.tube((0.2, 3.8, floor + 1.5), (0.2, 3.8, floor + 5.8), 0.12, sides=4, color="gold")
    mb.plate([(0.2, 3.7, floor + 5.6), (2.2, 3.7, floor + 5.2), (0.2, 3.7, floor + 4.1)], 0.04, "faction_c")
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.1, floor + 6.9, 8.2, 2.3, hq,
                        lambda i, j: "faction_c" if i in (0, rings - 1) else ("faction_a" if j % 3 == 0 else "enamel"))
    _finish(mb, floor)


def deck_assault_glider(mb, hq):
    """SM_Env_Deck_AssaultGlider: Lightweight Armada boarding skiff frame with swept bat-wings, grapple claw & ember thruster."""
    half_l, half_w, floor = 7.8, 3.8, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron", "faction_a", "enamel", "iron"),
                hull_under="iron", hull_trim="gold_dark")
    _bulwark_rails(mb, half_l, half_w, floor, wall="faction_a", cap="gold_dark", wall_h=0.8)

    # Forward-swept glider wings flaring outward behind the arena.
    for sign in (1, -1):
        mb.plate([(sign * 2.4, 3.6, floor + 0.6), (sign * 8.2, 5.4, floor + 2.4), (sign * 7.6, 6.4, floor + 2.2), (sign * 2.2, 4.2, floor + 0.5)], 0.08, "faction_a")
        mb.tube((sign * 2.4, 3.6, floor + 0.6), (sign * 8.2, 5.4, floor + 2.4), 0.08, sides=4, color="gold_dark")
    # Dorsal fin & troop harness bar with ember thruster pod.
    mb.plate([(0.0, 3.6, floor + 0.8), (0.0, 5.2, floor + 3.4), (0.0, 4.8, floor + 1.0)], 0.08, "faction_c")
    mb.box((0.0, 3.5, floor + 0.85), (2.4, 1.1, 0.9), "faction_c", top_scale=0.76)
    mb.box((0.0, 3.8, floor + 0.8), (0.7, 0.8, 0.42), "ember")
    if hq:
        for sign in (1, -1):
            mb.tube((sign * 4.5, 3.7, floor + 0.8), (sign * 5.4, 3.2, floor + 2.1), 0.04, sides=3, color="rope")
    _finish(mb, floor)


# ==============================================================================
# FLEET SHIP DECKS (31)
# ==============================================================================

def deck_tidebreaker(mb, hq):
    """SM_Env_Deck_Tidebreaker: Wave-crest catamaran bridge with aqua liftstone channels & dorsal wave-fin sails."""
    half_l, half_w, floor = 8.2, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("enamel", "gem_blue", "enamel", "navy"),
                hull_under="navy", hull_trim="liftstone")
    # Recessed glowing aqua water-jet channels down the deck.
    for y in (-2.8, 2.8):
        mb.box((0.0, y, floor + 0.015), (14.4, 0.36, 0.03), "liftstone")
    _bulwark_rails(mb, half_l, half_w, floor, wall="navy", cap="brass", wall_h=0.95)

    # Coral-arch cabin & glowing aqua portholes.
    mb.box((0.0, 3.4, floor + 0.95), (4.4, 1.6, 1.8), "faction_a", top_scale=0.84)
    for x in (-1.3, 0.0, 1.3):
        mb.box((x, 2.58, floor + 1.0), (0.7, 0.08, 0.55), "liftstone")
    # Dorsal wave-crest fin sails along the back.
    for x in (-4.4, 4.4):
        mb.plate([(x - 1.2, 3.9, floor + 1.0), (x, 4.1, floor + 4.4), (x + 1.4, 4.1, floor + 3.6), (x + 1.6, 3.9, floor + 1.0)], 0.1, "faction_b")
    # Aqua-ribbed envelope belly overhead.
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.0, floor + 6.7, 8.0, 2.2, hq,
                        lambda i, j: "liftstone" if (i in (0, rings - 1) or j % 3 == 0) else ("faction_a" if j % 2 else "gem_blue"))
    _finish(mb, floor)


def deck_tempest_spire(mb, hq):
    """SM_Env_Deck_TempestSpire: Storm-slate deck with towering copper Tesla coil spires & crackling lightning arcs."""
    half_l, half_w, floor = 8.2, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("storm_dark", "storm", "storm_dark", "brass"),
                hull_under="storm_dark", hull_trim="lightning")
    _bulwark_rails(mb, half_l, half_w, floor, wall="storm", cap="brass", wall_h=0.95)

    # Three towering copper Tesla coil spires along the back rail + lightning arc conduit.
    coil_xs = (-4.8, 0.0, 4.8)
    for idx, cx in enumerate(coil_xs):
        top_z = floor + (4.5 if idx == 1 else 3.6)
        mb.tube((cx, 3.4, floor), (cx, 3.4, top_z), 0.28, 0.16, sides=_q(hq, 8, 5), color="brass")
        if hq:
            for frac in (0.45, 0.78):
                _torus(mb, cx, 3.4, floor + (top_z - floor) * frac, 0.55, 0.09, 8, 4, "lightning" if frac > 0.6 else "brass")
        mb.sphere((cx, 3.4, top_z + 0.25), 0.36, _q(hq, 8, 5), 4, "lightning")
    mb.path([(-4.8, 3.4, floor + 3.85), (0.0, 3.4, floor + 4.75), (4.8, 3.4, floor + 3.85)], [0.06, 0.08, 0.06], 4, "lightning")
    # Storm-cloud twin envelope belly overhead.
    _overhead_bag_belly(mb, 0.0, 4.2, floor + 6.9, 8.2, 2.3, hq,
                        lambda i, j: "lightning" if (i + j) % 4 == 0 else ("storm_dark" if j % 2 else "storm"))
    _finish(mb, floor)


def deck_earthshaker(mb, hq):
    """SM_Env_Deck_Earthshaker: Carved stone monolith deck bound in iron chains with giant Liftstone crystal spires."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("rock", "rock_dark", "rock", "grass_dark"),
                hull_under="rock_dark", hull_trim="iron")
    _bulwark_rails(mb, half_l, half_w, floor, wall="rock_dark", cap="iron", wall_h=1.0)

    # Stone keep & towering Liftstone crystal cluster erupting behind the deck.
    mb.box((-4.8, 3.6, floor + 1.2), (3.8, 1.8, 2.4), "rock_dark", top_scale=0.86)
    mb.box((-4.8, 3.6, floor + 2.5), (4.1, 2.0, 0.28), "iron")
    crystals = [
        ((0.0, 3.6, floor), (0.0, 4.1, floor + 6.4), 1.05, 0.68, "liftstone"),
        ((2.4, 3.5, floor), (3.6, 4.0, floor + 4.8), 0.78, 0.48, "liftstone"),
        ((-2.1, 3.5, floor), (-3.2, 4.0, floor + 4.5), 0.72, 0.45, "liftstone_dark"),
        ((5.2, 3.5, floor), (6.4, 4.0, floor + 3.8), 0.7, 0.42, "liftstone"),
    ]
    for p0, p1, r0, r1, col in crystals:
        _crystal(mb, p0, p1, r0, r1, _q(hq, 6, 4), col)
    # Iron binding collar & heavy chains.
    _torus(mb, 0.0, 3.7, floor + 2.4, 1.65, 0.16, _q(hq, 8, 5), 4, "iron")
    for sign in (1, -1):
        mb.tube((sign * 4.0, 3.6, floor + 0.3), (sign * 1.4, 3.7, floor + 2.4), 0.11, sides=4, color="iron")
    _finish(mb, floor)


def deck_inferno_forge(mb, hq):
    """SM_Env_Deck_InfernoForge: Volcanic obsidian foundry deck with magma veins & triple roaring furnace stacks."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("abyss", "iron", "abyss", "rust_dark"),
                hull_under="abyss", hull_trim="ember")
    for y in (-2.9, 2.9):
        mb.box((0.0, y, floor + 0.015), (14.6, 0.34, 0.03), "ember")
    _bulwark_rails(mb, half_l, half_w, floor, wall="rust_dark", cap="brass", wall_h=1.05)

    # Smelter citadel & triple volcanic furnace chimneys with glowing ember mouths.
    mb.box((0.0, 3.7, floor + 1.0), (11.0, 1.6, 2.0), "rust_dark", top_scale=0.9)
    for idx, x in enumerate((-3.4, 0.0, 3.4)):
        h = 4.6 if idx == 1 else 3.8
        mb.tube((x, 3.7, floor + 0.4), (x, 4.0, floor + h), 0.56, 0.42, sides=_q(hq, 8, 5), color="iron")
        mb.sphere((x, 4.0, floor + h + 0.06), (0.38, 0.38, 0.18), _q(hq, 6, 4), 3, "ember")
    # Ember-veined hot-air envelope overhead.
    _overhead_bag_belly(mb, 0.0, 4.2, floor + 7.2, 8.2, 2.4, hq,
                        lambda i, j: "ember" if j % 4 == 0 else ("abyss" if j % 2 else "rust_dark"))
    _finish(mb, floor)


def deck_zephyr_lotus(mb, hq):
    """SM_Env_Deck_ZephyrLotus: Ivory-and-gold cloud-dancer deck with blooming lotus wing-sails & wind vortex halo."""
    half_l, half_w, floor = 8.2, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("enamel", "wind", "enamel", "gold_dark"),
                hull_under="enamel", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="enamel", cap="gold", wall_h=0.9)

    # Ivory pavilion cabin + golden trim.
    mb.box((0.0, 3.4, floor + 0.85), (4.6, 1.6, 1.7), "enamel", top_scale=0.84)
    mb.box((0.0, 3.4, floor + 1.78), (5.0, 1.8, 0.18), "gold")
    # Fanning lotus-petal wing-sails behind the deck.
    for x, h, w, col in ((-5.2, 4.2, 2.0, "enamel"), (-2.2, 5.2, 2.2, "wind"), (2.2, 5.2, 2.2, "wind"), (5.2, 4.2, 2.0, "faction_b")):
        mb.plate([(x - 0.5, 3.7, floor + 0.8), (x - w * 0.4, 4.4, floor + h), (x + w * 0.4, 4.4, floor + h * 0.92), (x + 0.5, 3.7, floor + 0.8)], 0.07, col)
        mb.tube((x, 3.7, floor + 0.8), (x, 4.4, floor + h), 0.07, sides=4, color="gold")
    # Overhead wind-vortex ring halo.
    _torus(mb, 0.0, 3.6, floor + 5.8, 3.4, 0.36, _q(hq, 12, 8), 4, "wind", rot_x=0.35)
    _torus(mb, 0.0, 3.6, floor + 5.8, 2.4, 0.18, _q(hq, 10, 6), 4, "gold", rot_x=0.35)
    _finish(mb, floor)


def deck_glacier_fang(mb, hq):
    """SM_Env_Deck_GlacierFang: Frosted icebreaker deck with jagged cryo-crystal fangs & ice-citadel tower."""
    half_l, half_w, floor = 8.2, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("cloud", "cloud_shade", "cloud", "gem_blue"),
                hull_under="gem_blue", hull_trim="silver")
    _bulwark_rails(mb, half_l, half_w, floor, wall="cloud_shade", cap="silver", wall_h=0.95)

    # Crystalline ice-citadel & jagged cryo-crystal spikes along the back.
    mb.box((0.0, 3.6, floor + 1.15), (4.4, 1.6, 2.3), "cloud_shade", top_scale=0.8)
    _crystal(mb, (0.0, 3.7, floor + 2.2), (0.0, 4.0, floor + 5.8), 0.85, 0.45, 5, "liftstone")
    for x, h, col in ((-5.8, 3.4, "cloud"), (-3.4, 4.2, "liftstone"), (3.4, 4.2, "liftstone"), (5.8, 3.4, "cloud")):
        _crystal(mb, (x, 3.6, floor), (x * 1.06, 4.1, floor + h), 0.52, 0.24, 4, col)
    # Faceted glacier-prism envelope belly overhead.
    _overhead_bag_belly(mb, 0.0, 4.2, floor + 6.8, 8.0, 2.2, hq,
                        lambda i, j: "liftstone" if j % 4 == 0 else ("cloud" if j % 2 else "cloud_shade"),
                        sides=_q(hq, 8, 6))
    _finish(mb, floor)


def deck_starlight_cruiser(mb, hq):
    """SM_Env_Deck_StarlightCruiser: Deep-space battlecruiser deck with dorsal plasma turrets & giant warp-ring."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron_light", "steel", "silver"),
                hull_under="steel", hull_trim="plasma")
    mb.box((0.0, 2.8, floor + 0.015), (14.4, 0.28, 0.03), "liftstone")
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="silver", wall_h=0.95)

    # Stepped command bridge + twin dorsal plasma turrets.
    mb.box((0.0, 3.6, floor + 0.9), (6.4, 1.6, 1.8), "silver", top_scale=0.86)
    mb.box((0.0, 3.6, floor + 2.1), (3.6, 1.2, 1.1), "faction_a", top_scale=0.84)
    mb.box((0.0, 2.98, floor + 2.15), (2.4, 0.08, 0.34), "liftstone")
    _turret_prop(mb, -4.6, 3.3, floor, 0.9, 0.6, 2, 1.8, 0.11, hq, base_col="silver", gun_col="steel")
    _turret_prop(mb, 4.6, 3.3, floor, 0.9, 0.6, 2, 1.8, 0.11, hq, base_col="silver", gun_col="steel")
    # Giant glowing Alcubierre warp-ring arching high over the back of the deck!
    _torus(mb, 0.0, 4.0, floor + 2.6, 5.2, 0.44, _q(hq, 14, 8), 4, "steel", rot_x=math.pi / 2)
    _torus(mb, 0.0, 3.65, floor + 2.6, 4.85, 0.18, _q(hq, 14, 8), 4, "plasma", rot_x=math.pi / 2)
    _finish(mb, floor)


def deck_nebula_saucer(mb, hq):
    """SM_Env_Deck_NebulaSaucer: Flying saucer upper hull deck with glowing plasma grav-nodes & central command dome."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "silver", "steel", "faction_a"),
                hull_under="steel", hull_trim="plasma")
    # Curved saucer rim along back & flanks.
    for i in range(_q(hq, 9, 5)):
        ang = math.pi * i / max(1, _q(hq, 8, 4))
        rx = -math.cos(ang) * 7.8
        ry = 1.2 + math.sin(ang) * 3.1
        mb.box((rx, ry, floor + 0.45), (1.8, 0.7, 0.9), "silver")
        if i % 2 == 0:
            mb.sphere((rx, ry - 0.32, floor + 0.55), 0.24, 6, 3, "plasma", smooth=False)
    # Central ribbed glowing command dome rising behind the fighters.
    mb.sphere((0.0, 4.2, floor + 0.6), (3.4, 2.1, 2.2), _q(hq, 12, 8), _q(hq, 6, 4), "liftstone")
    _torus(mb, 0.0, 4.2, floor + 0.65, 3.55, 0.24, _q(hq, 12, 8), 4, "gold")
    mb.plate([(4.8, 3.6, floor + 0.8), (7.6, 4.8, floor + 3.2), (8.2, 4.8, floor + 2.6), (6.4, 3.8, floor + 0.6)], 0.12, "faction_c")
    _finish(mb, floor)


def deck_void_interceptor(mb, hq):
    """SM_Env_Deck_VoidInterceptor: Stealth mandible deck with suspended plasma orb & X-wing quad strike foils."""
    half_l, half_w, floor = 8.2, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("abyss", "steel", "abyss", "faction_a"),
                hull_under="abyss", hull_trim="plasma")
    _bulwark_rails(mb, half_l, half_w, floor, wall="abyss", cap="silver", wall_h=0.85)

    # Angular stealth cockpit & glowing liftstone canopy slit.
    mb.box((0.0, 3.4, floor + 0.7), (4.8, 1.6, 1.4), "abyss", top_scale=0.76)
    mb.box((0.0, 2.95, floor + 0.8), (2.8, 0.9, 0.75), "liftstone", top_scale=0.7)
    # Suspended plasma singularity orb between mandible arms at center-back.
    mb.sphere((0.0, 3.8, floor + 2.8), 0.75, _q(hq, 8, 5), 4, "plasma")
    for sign in (1, -1):
        mb.tube((sign * 2.2, 3.5, floor + 1.2), (sign * 1.1, 3.8, floor + 2.8), 0.24, 0.12, sides=4, color="steel")
        # X-wing quad strike foils flaring from the back edges.
        for z_off, lift in ((1.0, 2.6), (0.6, -0.5)):
            mb.plate([(sign * 2.4, 3.6, floor + z_off), (sign * 8.2, 4.6, floor + z_off + lift), (sign * 8.0, 5.6, floor + z_off + lift - 0.1), (sign * 2.6, 4.2, floor + z_off)], 0.08, "faction_a")
    _finish(mb, floor)


def deck_orbital_carrier(mb, hq):
    """SM_Env_Deck_OrbitalCarrier: Wide flight runway deck with lit liftstone guide strip, island tower & docked drones."""
    half_l, half_w, floor = 8.5, 4.3, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron", "steel", "silver"),
                hull_under="steel", hull_trim="liftstone")
    # Glowing plasma/liftstone launch runway strip down the deck.
    mb.box((0.0, 2.1, floor + 0.018), (14.8, 0.52, 0.03), "liftstone")
    _bulwark_rails(mb, half_l, half_w, floor, wall="iron", cap="silver", wall_h=0.8)

    # Island command tower on back-left (-X) with radar mast & lit bridge windows.
    mb.box((-5.2, 3.6, floor + 1.6), (4.2, 1.5, 3.2), "steel", top_scale=0.86)
    mb.box((-5.2, 3.6, floor + 3.5), (2.6, 1.2, 1.1), "faction_c", top_scale=0.84)
    mb.box((-5.2, 2.82, floor + 2.2), (2.2, 0.08, 0.42), "liftstone")
    mb.tube((-5.2, 3.6, floor + 4.0), (-5.2, 3.6, floor + 6.0), 0.14, 0.06, sides=4, color="silver")
    # Parked drone craft along the back edge.
    for x in (1.2, 5.0):
        mb.box((x, 3.3, floor + 0.35), (2.0, 1.2, 0.45), "faction_a", top_scale=0.65)
    _finish(mb, floor)


def deck_plasma_lancer(mb, hq):
    """SM_Env_Deck_PlasmaLancer: Spinal railgun destroyer deck with massive magnetic barrel, plasma rings & aft reactor."""
    half_l, half_w, floor = 8.5, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron", "steel", "iron", "silver"),
                hull_under="iron", hull_trim="plasma")
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="silver", wall_h=0.9)

    # Massive spinal magnetic accelerator rail running across the back edge with glowing plasma coils.
    bz = floor + 1.45
    mb.box((0.0, 3.5, floor + 0.7), (15.6, 1.3, 1.3), "steel", top_scale=0.84)
    mb.tube((-8.2, 3.4, bz), (8.2, 3.4, bz), 0.36, 0.34, sides=_q(hq, 8, 5), color="silver")
    mb.tube((-8.3, 3.4, bz), (8.3, 3.4, bz), 0.16, 0.16, sides=4, color="plasma")
    for x in _q(hq, (-6.0, -3.0, 0.0, 3.0, 6.0), (-5.0, 0.0, 5.0)):
        _torus(mb, x, 3.4, bz, 0.72, 0.11, _q(hq, 8, 5), 4, "plasma", rot_y=math.pi / 2)
    # Aft reactor dome & swept radiator wing.
    mb.sphere((5.4, 3.5, floor + 1.8), (1.3, 1.0, 0.9), _q(hq, 8, 5), 4, "plasma")
    for sign in (1, -1):
        mb.plate([(sign * 2.5, 4.0, floor + 1.5), (sign * 7.6, 5.2, floor + 3.4), (sign * 7.6, 5.8, floor + 3.2), (sign * 2.5, 4.4, floor + 1.4)], 0.08, "faction_b")
    _finish(mb, floor)


def deck_solar_ark(mb, hq):
    """SM_Env_Deck_SolarArk: Golden crescent solar-sailer deck with radiant astrolabe rings & solar core."""
    half_l, half_w, floor = 8.2, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("enamel", "gold_dark", "enamel", "gold"),
                hull_under="gold_dark", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="enamel", cap="gold", wall_h=0.95)

    # Golden solar-astrolabe core & interlocking rings suspended behind the deck.
    cz = floor + 4.4
    mb.tube((0.0, 3.6, floor), (0.0, 3.6, cz - 1.4), 0.24, 0.18, sides=_q(hq, 6, 4), color="gold")
    mb.sphere((0.0, 3.6, cz), 1.45, _q(hq, 10, 6), _q(hq, 6, 4), "lamp")
    _torus(mb, 0.0, 3.6, cz, 2.2, 0.15, _q(hq, 12, 6), 4, "gold", rot_x=0.35)
    _torus(mb, 0.0, 3.6, cz, 2.6, 0.14, _q(hq, 12, 6), 4, "brass", rot_y=0.45)
    # Diamond golden solar-collector sails flanking the astrolabe.
    for x in (-4.8, 4.8):
        mb.tube((x, 3.5, floor), (x, 3.5, floor + 5.8), 0.14, 0.09, sides=4, color="gold")
        mb.plate([(x, 3.4, floor + 5.7), (x - 2.2, 3.4, floor + 3.3), (x, 3.4, floor + 1.1), (x + 2.2, 3.4, floor + 3.3)], 0.05, "gold" if x < 0 else "lamp")
    _finish(mb, floor)


def deck_steel_dreadnought(mb, hq):
    """SM_Env_Deck_SteelDreadnought: Heavy naval battleship deck with triple-gun main turrets, pagoda bridge & twin funnels."""
    half_l, half_w, floor = 8.5, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron_light", "steel", "iron"),
                hull_under="steel", hull_trim="rust_dark")
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="iron_light", wall_h=0.95)

    # Stepped pagoda bridge tower center-back with lit bridge slit.
    mb.box((0.0, 3.6, floor + 1.3), (3.8, 1.7, 2.6), "steel", top_scale=0.88)
    mb.box((0.0, 3.6, floor + 3.1), (2.7, 1.3, 1.5), "iron_light", top_scale=0.84)
    mb.box((0.0, 3.6, floor + 4.3), (1.9, 1.0, 1.0), "steel", top_scale=0.82)
    mb.box((0.0, 3.1, floor + 4.4), (1.5, 0.08, 0.3), "lamp")
    # Twin raked naval funnels & superfiring triple-barrel turrets.
    for x in (-3.2, 3.2):
        mb.tube((x, 3.7, floor + 0.3), (x + 0.3, 3.9, floor + 3.6), 0.52, 0.45, sides=_q(hq, 8, 5), color="steel")
        mb.tube((x + 0.3, 3.9, floor + 3.6), (x + 0.35, 3.9, floor + 3.9), 0.46, 0.44, sides=_q(hq, 8, 5), color="abyss")
    _turret_prop(mb, -5.8, 3.2, floor, 1.2, 0.8, 3, 2.3, 0.12, hq, base_col="steel", gun_col="iron")
    _turret_prop(mb, 5.8, 3.2, floor, 1.2, 0.8, 3, 2.3, 0.12, hq, base_col="steel", gun_col="iron")
    _finish(mb, floor)


def deck_aegis_destroyer(mb, hq):
    """SM_Env_Deck_AegisDestroyer: Stealth guided-missile destroyer deck with faceted pyramid mast, SPY radar & VLS cells."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("storm_dark", "steel", "iron", "steel"),
                hull_under="storm_dark", hull_trim="steel")
    # Sloped tumblehome stealth bulwark.
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="iron_light", wall_h=0.9)

    # Integrated stealth pyramid mast with octagon SPY radar arrays & glowing liftstone strip.
    mb.box((0.0, 3.6, floor + 1.6), (5.2, 1.8, 3.2), "steel", top_scale=0.58)
    mb.tube((0.0, 3.6, floor + 3.1), (0.0, 3.6, floor + 5.2), 0.38, 0.08, sides=4, color="iron_light")
    mb.box((0.0, 2.86, floor + 2.0), (2.2, 0.08, 0.32), "liftstone")
    for sign in (1, -1):
        mb.box((sign * 1.6, 3.05, floor + 1.8), (1.0, 0.12, 0.9), "silver")
    # VLS vertical launch missile cells along back right (+X) & stealth gun turret on left (-X).
    mb.box((4.4, 3.3, floor + 0.25), (2.6, 1.4, 0.5), "iron")
    for mx in (3.6, 4.4, 5.2):
        mb.box((mx, 3.3, floor + 0.52), (0.55, 0.55, 0.08), "ember" if mx == 4.4 else "steel")
    _turret_prop(mb, -4.6, 3.3, floor, 0.9, 0.55, 1, 2.2, 0.12, hq, base_col="steel", gun_col="iron")
    _finish(mb, floor)


def deck_delphinus(mb, hq):
    """SM_Env_Deck_Delphinus: Stepped-keel Sovereign Stratum cruiser deck with pagoda spire, dome & swept stabilizer wings."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron_light", "steel", "navy", "iron_light"),
                hull_under="navy", hull_trim="silver")
    _bulwark_rails(mb, half_l, half_w, floor, wall="faction_a", cap="silver", wall_h=0.95)

    # Aft pagoda bridge citadel with recessed abyss bay, liftstone wings, dome & spire.
    mb.box((0.0, 3.5, floor + 1.15), (5.0, 1.7, 2.3), "steel", top_scale=0.86)
    mb.box((0.0, 3.5, floor + 2.4), (6.0, 1.5, 0.38), "iron_light", top_scale=0.92)
    mb.sphere((0.0, 3.5, floor + 2.85), (1.3, 1.1, 0.95), _q(hq, 8, 5), 4, "silver")
    mb.box((0.0, 3.5, floor + 4.0), (1.3, 1.0, 1.2), "steel", top_scale=0.74)
    mb.box((0.0, 2.98, floor + 4.2), (0.95, 0.08, 0.24), "liftstone")
    mb.plate([(-2.3, 3.5, floor + 4.65), (2.3, 3.5, floor + 4.65), (0.45, 3.2, floor + 4.95), (-0.45, 3.2, floor + 4.95)], 0.12, "iron_light")
    mb.tube((0.0, 3.5, floor + 4.6), (0.0, 3.5, floor + 7.2), 0.3, 0.05, sides=_q(hq, 6, 4), color="silver")
    for sign in (1, -1):
        mb.box((sign * 2.1, 2.66, floor + 1.35), (0.9, 0.1, 0.5), "liftstone")
        _turret_prop(mb, sign * 4.8, 3.2, floor, 0.82, 0.55, 2, 1.8, 0.1, hq, base_col="silver", gun_col="iron_light")
        # Swept-downward ventral stabilizer fins visible at ends.
        mb.plate([(sign * 6.8, 3.6, floor + 0.6), (sign * 9.2, 4.6, floor - 0.8), (sign * 8.9, 5.2, floor - 0.85), (sign * 6.6, 4.3, floor + 0.4)], 0.18, "silver")
    _finish(mb, floor)


def deck_sky_submarine(mb, hq):
    """SM_Env_Deck_SkySubmarine: Slatted U-boat casing deck with streamlined conning tower, sailplanes & twin periscopes."""
    half_l, half_w, floor = 8.2, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron", "storm_dark", "rust_dark", "storm_dark"),
                hull_under="storm_dark", hull_trim="faction_a")
    _bulwark_rails(mb, half_l, half_w, floor, wall="storm_dark", cap="iron", wall_h=0.75)

    # Streamlined submarine conning tower rising behind with sailplanes and twin periscopes.
    mb.box((0.0, 3.4, floor + 1.35), (4.2, 1.5, 2.7), "storm_dark", top_scale=0.84)
    for sign in (1, -1):
        mb.plate([(sign * 2.0, 3.1, floor + 1.6), (sign * 4.4, 3.2, floor + 1.65), (sign * 4.2, 3.9, floor + 1.6), (sign * 2.0, 3.9, floor + 1.55)], 0.1, "iron")
    mb.tube((-0.7, 3.4, floor + 2.6), (-0.7, 3.4, floor + 4.6), 0.1, 0.07, sides=4, color="silver")
    mb.tube((0.6, 3.4, floor + 2.6), (0.6, 3.4, floor + 4.1), 0.14, 0.1, sides=4, color="iron")
    # Fore & aft naval deck guns + brass torpedo tubes at ends.
    _turret_prop(mb, -4.8, 3.2, floor, 0.7, 0.45, 1, 1.6, 0.1, hq, base_col="iron", gun_col="steel")
    _turret_prop(mb, 4.8, 3.2, floor, 0.7, 0.45, 1, 1.6, 0.1, hq, base_col="iron", gun_col="steel")
    for sign in (1, -1):
        mb.tube((sign * 7.6, 3.8, floor + 0.4), (sign * 8.6, 3.8, floor + 0.4), 0.24, 0.2, sides=5, color="brass")
    _finish(mb, floor)


def deck_fleet_carrier(mb, hq):
    """SM_Env_Deck_FleetCarrier: Flat-top aircraft carrier flight deck with white/gold runway stripes, island tower & strike planes."""
    half_l, half_w, floor = 8.6, 4.4, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron", "steel", "iron", "iron"),
                hull_under="steel", hull_trim="rust_dark")
    # Crisp painted flight-deck runway markings.
    mb.box((0.0, -0.3, floor + 0.015), (15.6, 0.34, 0.03), "cloth_white")
    mb.box((0.0, 1.8, floor + 0.015), (12.0, 0.34, 0.03), "gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="iron", cap="steel", wall_h=0.65)

    # Island superstructure tower on back-left (-X) with funnel & radar mast.
    mb.box((-4.6, 3.6, floor + 1.5), (4.6, 1.6, 2.8), "steel", top_scale=0.88)
    mb.box((-4.2, 3.6, floor + 3.2), (2.8, 1.3, 1.0), "iron_light", top_scale=0.86)
    mb.tube((-5.8, 3.6, floor + 2.8), (-5.8, 3.6, floor + 4.7), 0.5, 0.42, sides=_q(hq, 6, 4), color="steel")
    mb.tube((-4.2, 3.6, floor + 3.6), (-4.2, 3.6, floor + 6.0), 0.13, 0.06, sides=4, color="silver")
    # Two parked strike planes along the back flight deck.
    for px in (1.2, 5.4):
        mb.box((px, 3.2, floor + 0.32), (2.2, 0.55, 0.25), "faction_a")
        mb.box((px, 3.2, floor + 0.32), (0.5, 1.8, 0.35), "steel")
    _finish(mb, floor)


def deck_heavy_cruiser(mb, hq):
    """SM_Env_Deck_HeavyCruiser: Armored pocket battleship deck with superfiring twin turrets, navy citadel & dirigible."""
    half_l, half_w, floor = 8.4, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron_light", "navy", "steel"),
                hull_under="navy", hull_trim="rust_dark")
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="navy", wall_h=0.95)

    # Armored bridge citadel & raked funnel.
    mb.box((0.0, 3.5, floor + 1.15), (3.4, 1.6, 2.2), "steel", top_scale=0.84)
    mb.box((0.0, 3.5, floor + 2.6), (2.2, 1.3, 1.1), "navy", top_scale=0.82)
    mb.tube((2.8, 3.6, floor + 0.3), (3.0, 3.8, floor + 3.4), 0.52, 0.44, sides=_q(hq, 8, 5), color="steel")
    # Twin naval turrets + floatplane catapult.
    _turret_prop(mb, -4.6, 3.2, floor, 1.0, 0.68, 2, 2.0, 0.11, hq, base_col="steel", gun_col="iron")
    _turret_prop(mb, 5.4, 3.2, floor, 1.0, 0.68, 2, 2.0, 0.11, hq, base_col="steel", gun_col="iron")
    # Naval zeppelin belly overhead.
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.1, floor + 6.7, 8.2, 2.3, hq,
                        lambda i, j: "faction_a" if i in (0, rings - 1) else ("navy" if j % 2 else "steel"))
    _finish(mb, floor)


def deck_gunship_monitor(mb, hq):
    """SM_Env_Deck_GunshipMonitor: Low-freeboard armored siege monitor with colossal twin brass turret & 4 corner ducted rotors."""
    half_l, half_w, floor = 8.2, 4.3, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron", "steel", "iron", "rust_dark"),
                hull_under="rust_dark", hull_trim="brass")
    _bulwark_rails(mb, half_l, half_w, floor, wall="iron", cap="brass", wall_h=0.9)

    # Oversized central twin 380mm siege turret dominating the back center.
    mb.box((0.0, 3.4, floor + 0.5), (5.2, 1.8, 1.0), "iron", top_scale=0.84)
    _turret_prop(mb, 0.0, 3.4, floor + 0.95, 1.7, 1.15, 2, 3.6, 0.22, hq, base_col="steel", gun_col="brass")
    # Armored spotting cupola & twin diesel stacks.
    mb.box((-4.4, 3.5, floor + 1.0), (2.2, 1.4, 1.7), "steel", top_scale=0.8)
    for x in (-5.4, -3.4):
        mb.tube((x, 3.7, floor + 0.8), (x, 3.7, floor + 3.3), 0.28, 0.24, sides=6, color="iron")
    # Shrouded corner lift-rotor ducts flanking the rear corners.
    for sign in (1, -1):
        rx = sign * 6.8
        _torus(mb, rx, 3.6, floor + 1.2, 1.35, 0.22, _q(hq, 10, 6), 4, "steel")
        mb.sphere((rx, 3.6, floor + 1.2), (0.95, 0.95, 0.16), _q(hq, 8, 5), 3, "brass")
    _finish(mb, floor)


def deck_clockwork_sovereign(mb, hq):
    """SM_Env_Deck_ClockworkSovereign: Brass clockwork gear-ship deck with giant interlocking cogs & armillary orrery."""
    half_l, half_w, floor = 8.2, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("wood_red", "wood_dark", "wood_red", "brass"),
                hull_under="wood_dark", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="wood_red", cap="gold", wall_h=1.0)

    # Ornate clock-face stern cabin & wind-up key behind.
    mb.box((-4.4, 3.5, floor + 1.1), (3.8, 1.6, 2.2), "wood_red", top_scale=0.88)
    _torus(mb, -4.4, 2.65, floor + 1.2, 0.95, 0.14, _q(hq, 10, 6), 4, "gold", rot_x=math.pi / 2)
    # Giant protruding brass cogwheels along the back wall.
    for cx, gr, col in ((-0.4, 1.9, "brass"), (2.8, 2.3, "gold"), (5.8, 1.7, "brass")):
        _torus(mb, cx, 3.8, floor + 1.8, gr, 0.24, _q(hq, 10, 6), 4, col, rot_x=math.pi / 2)
        mb.tube((cx, 3.4, floor + 1.8), (cx, 4.1, floor + 1.8), 0.32, 0.32, sides=6, color="gold")
    # Overhead brass armillary orrery lift core.
    cz = floor + 5.2
    mb.sphere((0.0, 3.5, cz), 1.35, _q(hq, 8, 5), 4, "lamp")
    _torus(mb, 0.0, 3.5, cz, 2.3, 0.2, _q(hq, 10, 6), 4, "brass", rot_x=0.45)
    _torus(mb, 0.0, 3.5, cz, 2.8, 0.18, _q(hq, 10, 6), 4, "gold", rot_y=-0.5)
    _finish(mb, floor)


def deck_sky_nautilus(mb, hq):
    """SM_Env_Deck_SkyNautilus: Ammonite spiral shell deck with brass-rimmed glass cabin & curved parchment shell wall."""
    half_l, half_w, floor = 8.2, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("parchment", "amber", "parchment", "wood_dark"),
                hull_under="abyss", hull_trim="brass")
    _bulwark_rails(mb, half_l, half_w, floor, wall="amber", cap="brass", wall_h=0.95)

    # Jules-Verne brass & glowing lamp observation dome.
    mb.sphere((-4.2, 3.3, floor + 0.7), (1.7, 1.2, 1.25), _q(hq, 8, 5), 4, "lamp")
    _torus(mb, -4.2, 3.3, floor + 0.55, 1.75, 0.16, _q(hq, 8, 6), 4, "brass")
    # Coiled spiral Nautilus shell rising behind the arena!
    steps = _q(hq, 11, 7)
    ring_sides = _q(hq, 8, 6)
    coil_rings = []
    for i in range(steps):
        u = i / (steps - 1)
        ang = u * math.pi * 1.75 - 0.3
        rad_orbit = 0.8 + (1.0 - u * 0.65) * 2.9
        cx = 1.6 + math.cos(ang) * rad_orbit
        cz = floor + 2.6 + math.sin(ang) * rad_orbit
        cr = 0.3 + (1.0 - u) * 1.65
        ring = []
        for j in range(ring_sides):
            phi = 2.0 * math.pi * j / ring_sides
            ry = 3.9 + math.cos(phi) * cr * 0.75
            rx = cx + math.sin(phi) * cr * math.cos(ang)
            rz = cz + math.sin(phi) * cr * math.sin(ang)
            ring.append((rx, ry, rz))
        coil_rings.append(ring)
    mb.loft(coil_rings, lambda i, _j: "brass" if i in (2, 5, 8) else "parchment", smooth=True)
    # Tentacle bronze curls at ends.
    for sign in (1, -1):
        mb.path([(sign * 7.4, 3.2, floor + 0.4), (sign * 8.4, 2.2, floor + 1.2), (sign * 7.8, 0.8, floor + 1.9)], [0.3, 0.2, 0.05], 5, "brass")
    _finish(mb, floor)


def deck_bone_revenant(mb, hq):
    """SM_Env_Deck_BoneRevenant: Necromantic ghost ship deck with curving sky-whale ribs, toxic braziers & tattered sails."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("wood_dark", "abyss", "wood_dark", "parchment"),
                hull_under="abyss", hull_trim="parchment")
    _bulwark_rails(mb, half_l, half_w, floor, wall="abyss", cap="parchment", wall_h=0.9)

    # Colossal curving whale-bone ribcage arching along the back wall!
    rib_xs = _q(hq, (-6.2, -3.1, 0.0, 3.1, 6.2), (-5.0, 0.0, 5.0))
    for rx in rib_xs:
        mb.path([(rx, 4.1, floor), (rx, 4.6, floor + 2.6), (rx, 2.9, floor + 4.8)], [0.26, 0.22, 0.1], _q(hq, 5, 4), "parchment")
    mb.tube((-6.4, 2.9, floor + 4.85), (6.4, 2.9, floor + 4.85), 0.22, 0.22, sides=5, color="parchment")
    # Mausoleum crypt & glowing toxic spirit braziers.
    mb.box((-5.2, 3.4, floor + 1.1), (2.8, 1.5, 2.2), "abyss", top_scale=0.82)
    for x in (-5.2, 5.6):
        mb.sphere((x, 3.0, floor + 1.8), 0.42, 6, 4, "toxic")
    # Tattered spectral sails & bone-ribbed gasbag.
    _mast_sail(mb, 2.4, 3.3, floor, floor + 5.6, 2.2, hq, pole="iron", yard="parchment", sail_col="toxic", tatter=True)
    _overhead_bag_belly(mb, 0.0, 4.2, floor + 6.9, 8.0, 2.1, hq,
                        lambda i, j: "parchment" if j % 3 == 0 else ("toxic_dark" if j % 2 else "abyss"))
    _finish(mb, floor)


def deck_crystal_sanctum(mb, hq):
    """SM_Env_Deck_CrystalSanctum: Floating gothic cathedral nave deck with rose window, bell-spires & prism halo."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("cloth_white", "enamel", "cloth_white", "gold"),
                hull_under="rock_dark", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="cloth_white", cap="gold", wall_h=1.05)

    # Cathedral nave facade behind with stained-glass rose window.
    mb.box((0.0, 3.8, floor + 1.8), (6.4, 1.6, 3.6), "cloth_white", top_scale=0.9)
    mb.loft([
        [(-3.2, 3.0, floor + 3.6), (3.2, 3.0, floor + 3.6), (0.0, 3.0, floor + 5.2)],
        [(-3.2, 4.6, floor + 3.6), (3.2, 4.6, floor + 3.6), (0.0, 4.6, floor + 5.2)],
    ], "gold")
    _torus(mb, 0.0, 2.96, floor + 2.1, 0.95, 0.14, _q(hq, 10, 6), 4, "gold", rot_x=math.pi / 2)
    mb.sphere((0.0, 2.98, floor + 2.1), (0.8, 0.12, 0.8), _q(hq, 8, 5), 3, "lamp")
    # Twin flanking gothic bell-spires & flying buttresses.
    for sign in (1, -1):
        sx = sign * 5.2
        mb.box((sx, 3.6, floor + 2.0), (1.3, 1.3, 4.0), "cloth_white", top_scale=0.86)
        mb.tube((sx, 3.6, floor + 4.0), (sx, 3.6, floor + 6.8), 0.62, 0.05, sides=4, color="gold")
    # Radiant prism halo ring above the nave.
    _torus(mb, 0.0, 3.6, floor + 6.2, 2.8, 0.22, _q(hq, 12, 8), 4, "gold")
    _crystal(mb, (0.0, 3.6, floor + 4.8), (0.0, 3.6, floor + 7.4), 0.72, 0.52, _q(hq, 6, 4), "liftstone")
    _finish(mb, floor)


def deck_dragon_junker(mb, hq):
    """SM_Env_Deck_DragonJunker: Eastern imperial pagoda junk deck with tiered upturned eaves, fan sails & dragon lanterns."""
    half_l, half_w, floor = 8.2, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("wood_red", "wood_dark", "wood_red", "gold"),
                hull_under="wood_dark", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="wood_red", cap="gold", wall_h=1.0)

    # Multi-tiered imperial pagoda pavilion with upturned golden eaves.
    for tw, tl, tz, th in ((4.4, 1.8, floor + 0.9, 1.6), (3.3, 1.4, floor + 2.4, 1.2)):
        mb.box((0.0, 3.5, tz), (tw, tl, th), "wood_red", top_scale=0.88)
        mb.box((0.0, 3.5, tz + th * 0.52), (tw + 0.9, tl + 0.7, 0.22), "gold", top_scale=1.12)
    # Battened Eastern fan sails & glowing ember lantern blimps.
    for sx in (-4.8, 4.8):
        _mast_sail(mb, sx, 3.2, floor, floor + 5.8, 2.0, hq, pole="wood_dark", yard="gold", sail_col="faction_a")
        mb.sphere((sx, 3.0, floor + 1.2), 0.36, 6, 4, "ember")
    _overhead_bag_belly(mb, 0.0, 4.2, floor + 6.6, 7.8, 2.0, hq,
                        lambda i, j: "ember" if i in (2, 5) else ("faction_a" if j % 2 else "gold"))
    _finish(mb, floor)


def deck_beetle_scarab(mb, hq):
    """SM_Env_Deck_BeetleScarab: Domed golden scarab carapace deck with parted green elytra & glowing liftstone wings."""
    half_l, half_w, floor = 8.0, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("gold_dark", "cloth_green", "gold_dark", "abyss"),
                hull_under="abyss", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="gold_dark", cap="gold", wall_h=0.9)

    # Exposed glowing liftstone abdomen core & golden pincer horns at ends.
    mb.sphere((0.0, 3.7, floor + 1.4), (3.2, 1.4, 1.3), _q(hq, 8, 5), 4, "liftstone")
    for sign in (1, -1):
        # Parted hard-shell green elytra wing-cases & translucent liftstone wings.
        mb.plate([(sign * 1.4, 3.5, floor + 1.4), (sign * 6.8, 4.8, floor + 3.6), (sign * 6.4, 5.8, floor + 3.4), (sign * 1.8, 4.0, floor + 1.3)], 0.14, "cloth_green")
        mb.plate([(sign * 2.2, 3.4, floor + 0.9), (sign * 8.2, 4.4, floor + 2.0), (sign * 7.8, 5.3, floor + 1.8), (sign * 2.4, 3.9, floor + 0.8)], 0.06, "liftstone")
        mb.path([(sign * 7.2, 3.2, floor + 0.5), (sign * 8.6, 2.4, floor + 0.7), (sign * 8.2, 1.1, floor + 1.2)], [0.3, 0.2, 0.05], 4, "gold")
    _finish(mb, floor)


def deck_gyro_copter(mb, hq):
    """SM_Env_Deck_GyroCopter: Quad-rotor dieselpunk heli-gunship deck with shrouded rotors, glass canopy & tail booms."""
    half_l, half_w, floor = 8.2, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("steel", "iron", "rust", "steel"),
                hull_under="iron", hull_trim="brass")
    _bulwark_rails(mb, half_l, half_w, floor, wall="steel", cap="brass", wall_h=0.9)

    # Greenhouse glass gunship cockpit & rotary turret.
    mb.sphere((0.0, 3.4, floor + 1.1), (2.2, 1.3, 1.1), _q(hq, 8, 5), 4, "glass")
    _turret_prop(mb, 0.0, 2.9, floor, 0.75, 0.5, 2, 1.7, 0.1, hq, base_col="steel", gun_col="brass")
    # Twin shrouded dieselpunk helicopter rotors flanking the rear.
    for sign in (1, -1):
        rx = sign * 5.6
        _torus(mb, rx, 3.8, floor + 2.4, 2.0, 0.2, _q(hq, 10, 6), 4, "steel")
        mb.tube((rx, 3.8, floor + 2.0), (rx, 3.8, floor + 2.7), 0.32, 0.28, sides=6, color="brass")
        mb.box((rx, 3.8, floor + 2.45), (3.6, 0.28, 0.06), "iron_light")
        mb.box((rx, 3.8, floor + 2.45), (0.28, 3.6, 0.06), "iron_light")
        mb.plate([(sign * 2.6, 3.8, floor + 0.8), (sign * 2.6, 4.6, floor + 3.2), (sign * 3.4, 4.6, floor + 3.0), (sign * 3.4, 3.8, floor + 0.8)], 0.1, "faction_a")
    _finish(mb, floor)


def deck_whaler_harpooner(mb, hq):
    """SM_Env_Deck_WhalerHarpooner: Heavy sky-whaler factory deck with A-frame gantry cranes, winch & leather gasbags."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("wood_mid", "wood_dark", "steel", "wood_mid"),
                hull_under="rust_dark", hull_trim="rust")
    _bulwark_rails(mb, half_l, half_w, floor, wall="wood_dark", cap="rust", wall_h=1.0)

    # Forward wheelhouse & smoky rendering stack + harpoon winch drum.
    mb.box((-4.4, 3.4, floor + 1.15), (3.4, 1.6, 2.2), "wood_dark", top_scale=0.86)
    mb.tube((-1.4, 3.6, floor), (-1.4, 3.6, floor + 3.8), 0.36, 0.3, sides=6, color="iron")
    mb.tube((0.6, 3.2, floor + 0.55), (2.8, 3.2, floor + 0.55), 0.55, 0.55, sides=_q(hq, 8, 5), color="iron")
    # Twin A-frame gantry cranes arching behind.
    for gx in (0.4, 5.2):
        mb.tube((gx - 1.3, 3.6, floor), (gx - 0.5, 3.6, floor + 4.0), 0.18, 0.14, sides=4, color="rust")
        mb.tube((gx + 1.3, 3.6, floor), (gx + 0.5, 3.6, floor + 4.0), 0.18, 0.14, sides=4, color="rust")
        mb.box((gx, 3.6, floor + 4.0), (2.2, 0.36, 0.36), "iron")
        mb.tube((gx, 3.6, floor + 3.9), (gx, 3.6, floor + 2.2), 0.04, sides=3, color="rope")
    # Leather-strapped gasbag belly overhead.
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.1, floor + 6.8, 8.2, 2.2, hq,
                        lambda i, j: "rust" if i in (0, rings - 1) else ("leather_dark" if j % 2 else "canvas_dark"))
    _finish(mb, floor)


def deck_luxury_yacht(mb, hq):
    """SM_Env_Deck_LuxuryYacht: Art-deco white-and-gold cruise liner deck with glass conservatory dome & liftstone pool."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("cloth_white", "enamel", "cloth_white", "gold"),
                hull_under="gold_dark", hull_trim="gold")
    _bulwark_rails(mb, half_l, half_w, floor, wall="enamel", cap="gold", wall_h=0.9)

    # Tiered white Art-Deco promenade & glowing glass conservatory dome.
    mb.box((0.0, 3.5, floor + 0.8), (11.6, 1.6, 1.5), "cloth_white", top_scale=0.92)
    mb.box((0.0, 3.6, floor + 1.85), (7.6, 1.3, 1.0), "enamel", top_scale=0.88)
    mb.sphere((0.0, 3.5, floor + 2.4), (2.6, 1.1, 0.9), _q(hq, 8, 5), 4, "glass")
    mb.box((0.0, 2.68, floor + 0.9), (8.8, 0.08, 0.32), "lamp")
    # Aft turquoise pool accent & gilded dirigible overhead.
    mb.box((5.6, 3.2, floor + 0.02), (2.4, 1.2, 0.04), "liftstone")
    rings = _q(hq, 8, 5)
    _overhead_bag_belly(mb, 0.0, 4.2, floor + 6.9, 8.2, 2.3, hq,
                        lambda i, j: "faction_a" if i in (0, rings - 1) else ("enamel" if j % 2 else "gold"))
    _finish(mb, floor)


def deck_shadow_stalker(mb, hq):
    """SM_Env_Deck_ShadowStalker: Asymmetric assassin blade-ship deck with velvet runner, scythe wings & ember slits."""
    half_l, half_w, floor = 8.2, 4.0, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("abyss", "cloth_black", "velvet", "abyss"),
                hull_under="abyss", hull_trim="velvet")
    _bulwark_rails(mb, half_l, half_w, floor, wall="cloth_black", cap="velvet", wall_h=0.9)

    # Offset stealth cockpit pod with glowing ember visor.
    mb.box((-3.2, 3.4, floor + 0.7), (4.2, 1.5, 1.3), "abyss", top_scale=0.74)
    mb.box((-3.2, 2.8, floor + 0.8), (2.4, 0.6, 0.45), "ember", top_scale=0.7)
    # Razor scythe blades arching over the back.
    for sign in (1, -1):
        mb.plate([(sign * 2.2, 3.6, floor + 0.8), (sign * 8.2, 4.8, floor + 2.6), (sign * 7.4, 5.6, floor + 2.4), (sign * 2.4, 4.1, floor + 0.7)], 0.09, "velvet")
        mb.plate([(sign * 6.8, 3.4, floor + 0.5), (sign * 8.8, 3.4, floor + 3.4), (sign * 7.8, 3.9, floor + 3.8)], 0.1, "steel")
    _finish(mb, floor)


def deck_powder_keg(mb, hq):
    """SM_Env_Deck_PowderKeg: Riveted demolition bombardier deck with giant brass mortars, powder barrels & ember burner."""
    half_l, half_w, floor = 8.0, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("rust_dark", "iron", "rust", "rust_dark"),
                hull_under="rust_dark", hull_trim="brass")
    _bulwark_rails(mb, half_l, half_w, floor, wall="rust", cap="brass", wall_h=0.95)

    # Twin giant stubby brass siege mortars angled skyward along the back!
    for mx in (-3.2, 3.2):
        mb.box((mx, 3.3, floor + 0.35), (2.2, 1.5, 0.7), "iron", top_scale=0.88)
        mb.tube((mx, 3.5, floor + 0.6), (mx, 2.7, floor + 2.2), 0.7, 0.6, sides=_q(hq, 8, 5), color="brass")
        mb.tube((mx, 2.8, floor + 2.1), (mx, 2.6, floor + 2.35), 0.52, 0.48, sides=_q(hq, 6, 4), color="abyss")
    # Strapped oversized red-painted black-powder kegs at the ends & back center.
    for kx, ky in ((-7.3, 1.2), (-7.3, -0.6), (7.3, 1.0), (0.0, 3.2)):
        mb.tube((kx - 0.65, ky, floor + 0.55), (kx + 0.65, ky, floor + 0.55), 0.52, 0.52, sides=_q(hq, 8, 5), color="wood_red")
    # Hot-air demolition balloon with glowing ember burner overhead.
    mb.sphere((0.0, 3.8, floor + 4.4), 0.65, 6, 4, "ember")
    _overhead_bag_belly(mb, 0.0, 4.1, floor + 7.2, 7.6, 2.4, hq,
                        lambda i, j: "ember" if i in (2, 5) else ("faction_a" if j % 2 else "rust"))
    _finish(mb, floor)


def deck_cloud_train(mb, hq):
    """SM_Env_Deck_CloudTrain: Flying steam locomotive deck with cylindrical iron/brass boiler, smokestack & red caboose."""
    half_l, half_w, floor = 8.4, 4.1, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("iron", "steel", "wood_red", "iron"),
                hull_under="rust_dark", hull_trim="brass")
    _bulwark_rails(mb, half_l, half_w, floor, wall="wood_red", cap="brass", wall_h=0.95)

    # Cylindrical steam-locomotive boiler along back-left with brass bands & balloon smokestack.
    bz = floor + 1.35
    mb.tube((-6.4, 3.4, bz), (1.8, 3.4, bz), 1.35, 1.35, sides=_q(hq, 10, 6), color="iron")
    for bx in _q(hq, (-5.4, -3.2, -1.0, 1.2), (-4.8, 0.6)):
        _torus(mb, bx, 3.4, bz, 1.38, 0.09, _q(hq, 8, 6), 4, "brass", rot_y=math.pi / 2)
    mb.tube((-4.8, 3.4, bz + 1.1), (-4.8, 3.4, bz + 3.2), 0.42, 0.68, sides=_q(hq, 8, 5), color="iron")
    mb.sphere((-2.2, 3.4, bz + 1.25), 0.58, 6, 4, "brass")
    mb.sphere((-6.45, 3.4, bz), (0.14, 0.4, 0.4), 6, 3, "lamp")
    # Engineer cab & caboose cabin along back-right.
    mb.box((4.4, 3.4, floor + 1.45), (3.8, 1.8, 2.7), "wood_red", top_scale=0.92)
    mb.box((4.4, 3.4, floor + 2.9), (4.1, 2.0, 0.24), "brass")
    mb.box((7.2, 3.4, floor + 1.05), (1.8, 1.6, 1.9), "faction_a", top_scale=0.9)
    # Iron-banded Pullman dirigible overhead.
    _overhead_bag_belly(mb, 0.0, 4.1, floor + 7.1, 8.2, 2.2, hq,
                        lambda i, j: "brass" if i in (2, 5) else ("faction_a" if j % 2 else "iron"))
    _finish(mb, floor)


def deck_sporehaven(mb, hq):
    """SM_Env_Deck_Sporehaven: Rue's mushroom gnome garden druid deck with giant spotted toadstool canopy, moss planters, and cozy apothecary cottage."""
    half_l, half_w, floor = 8.4, 4.2, 0.6
    _deck_floor(mb, hq, half_l, half_w, floor,
                planks=("wood_deck", "wood_light", "wood_mid", "grass_dark"),
                hull_under="wood_dark", hull_trim="faction_b")
    _bulwark_rails(mb, half_l, half_w, floor, wall="wood_mid", cap="grass_dark", wall_h=0.95)

    # Colossal spotted red toadstool canopy: stalk behind the combat lanes (+Y >= 2.5), cap overhead (z >= 4).
    stalk_x, stalk_y = 0.0, 3.35
    mb.tube((stalk_x, stalk_y, floor - 0.05), (stalk_x, stalk_y, floor + 5.6), 0.8, 0.65, sides=_q(hq, 8, 5), color="canvas")
    cap_sides = _q(hq, 10, 6)
    cap_y = stalk_y - 0.5
    with mb.xf(Matrix.Translation((stalk_x, cap_y, floor + 4.9))):
        mb.lathe([(4.4, 0.0), (1.1, 0.6)], cap_sides, "parchment", smooth=False, caps=(False, False))
        mb.lathe([(4.5, 0.0), (3.8, 1.25), (2.2, 2.2), (0.0, 2.65)], cap_sides, "gem_red", smooth=hq, caps=(False, True))
        spots = ((-2.6, -2.1, 1.2), (0.0, -2.9, 1.25), (2.6, -2.1, 1.2), (-1.4, -0.4, 2.2), (1.4, -0.4, 2.2)) if hq else ((-2.4, -2.1, 1.2), (2.4, -2.1, 1.2))
        for sx, sy, sz in spots:
            mb.sphere((sx, sy, sz), (0.55, 0.55, 0.28), _q(hq, 5, 4), 3, "canvas", smooth=False)

    # Flanking terracotta & glowing toxic mushrooms in moss planters along the back rail.
    for mx, mr, mc in ((-4.3, 1.35, "wood_red"), (3.5, 1.0, "toxic")):
        mb.tube((mx, 3.6, floor - 0.05), (mx, 3.6, floor + 1.9), mr * 0.28, mr * 0.22, sides=_q(hq, 6, 4), color="canvas")
        with mb.xf(Matrix.Translation((mx, 3.6, floor + 1.9))):
            mb.lathe([(mr, 0.0), (mr * 0.72, mr * 0.52), (0.0, mr * 0.78)], _q(hq, 8, 5), mc, smooth=hq, caps=(False, True))
    mb.box((-2.2, 3.55, floor + 0.35), (2.4, 0.9, 0.65), "grass")
    mb.box((2.0, 3.55, floor + 0.35), (2.0, 0.9, 0.65), "grass_dark")
    if hq:
        # Fairy lanterns hung on vine cords from the canopy gills.
        for lx in (-3.2, 3.2):
            mb.tube((lx, cap_y, floor + 4.35), (lx, cap_y, floor + 5.2), 0.035, sides=4, color="grass_dark")
            mb.sphere((lx, cap_y, floor + 4.2), 0.24, 5, 3, "lamp", smooth=False)
        mb.tube((-2.6, 3.5, floor + 0.62), (-2.6, 3.5, floor + 1.35), 0.24, 0.16, sides=5, color="gem_blue")
        mb.tube((2.4, 3.5, floor + 0.62), (2.4, 3.5, floor + 1.25), 0.22, 0.15, sides=5, color="toxic")

    # Cozy gnome apothecary cottage in the back-right corner (+Y >= 2.5), clear of the combat lanes.
    cot_x, cot_y = 6.4, 3.2
    mb.box((cot_x, cot_y, floor + 1.25), (2.6, 1.45, 2.4), "canvas", top_scale=0.92)
    with mb.xf(Matrix.Translation((cot_x, cot_y, floor + 2.42)) @ Matrix.Diagonal((1.0, 0.5, 1.0, 1.0))):
        mb.lathe([(1.6, 0.0), (1.05, 0.75), (0.0, 1.25)], _q(hq, 8, 5), "faction_c", smooth=hq, caps=(False, True))
    mb.box((cot_x - 0.5, cot_y - 0.74, floor + 1.35), (0.7, 0.06, 0.7), "lamp")
    if hq:
        mb.sphere((cot_x + 0.6, cot_y - 0.74, floor + 0.75), (0.38, 0.08, 0.6), 6, 3, "wood_mid", smooth=False)  # Round gnome door.

    # Rue's shepherd-crook arch at the bow end (-X <= -7.3) with a lantern hung from the hook.
    mb.path(
        [(-7.6, 2.8, floor - 0.05), (-7.6, 2.8, floor + 3.6), (-7.6, 1.5, floor + 4.3), (-7.6, 0.6, floor + 3.6)],
        [0.24, 0.20, 0.16, 0.12],
        _q(hq, 5, 4),
        "wood_mid",
    )
    mb.tube((-7.6, 1.1, floor + 3.1), (-7.6, 1.1, floor + 4.05), 0.03, sides=4, color="rope")
    mb.sphere((-7.6, 1.1, floor + 2.9), 0.24, _q(hq, 5, 4), 3, "lamp", smooth=False)
    _finish(mb, floor)


# ==============================================================================
# REGISTRY MAPS
# ==============================================================================

SHIP_DECKS = {
    # Story ship decks (9)
    "SM_Env_Deck_RustWing": deck_rust_wing,
    "SM_Env_Deck_ScrapRaider": deck_scrap_raider,
    "SM_Env_Deck_SmugglerRunner": deck_smuggler_runner,
    "SM_Env_Deck_Mirage": deck_mirage,
    "SM_Env_Deck_Bastion": deck_bastion,
    "SM_Env_Deck_TartarusAloft": deck_tartarus_aloft,
    "SM_Env_Deck_ArmadaCorvette": deck_armada_corvette,
    "SM_Env_Deck_ArmadaFrigate": deck_armada_frigate,
    "SM_Env_Deck_AssaultGlider": deck_assault_glider,
    # Fleet ship decks (31)
    "SM_Env_Deck_Tidebreaker": deck_tidebreaker,
    "SM_Env_Deck_TempestSpire": deck_tempest_spire,
    "SM_Env_Deck_Earthshaker": deck_earthshaker,
    "SM_Env_Deck_InfernoForge": deck_inferno_forge,
    "SM_Env_Deck_ZephyrLotus": deck_zephyr_lotus,
    "SM_Env_Deck_GlacierFang": deck_glacier_fang,
    "SM_Env_Deck_StarlightCruiser": deck_starlight_cruiser,
    "SM_Env_Deck_NebulaSaucer": deck_nebula_saucer,
    "SM_Env_Deck_VoidInterceptor": deck_void_interceptor,
    "SM_Env_Deck_OrbitalCarrier": deck_orbital_carrier,
    "SM_Env_Deck_PlasmaLancer": deck_plasma_lancer,
    "SM_Env_Deck_SolarArk": deck_solar_ark,
    "SM_Env_Deck_SteelDreadnought": deck_steel_dreadnought,
    "SM_Env_Deck_AegisDestroyer": deck_aegis_destroyer,
    "SM_Env_Deck_Delphinus": deck_delphinus,
    "SM_Env_Deck_SkySubmarine": deck_sky_submarine,
    "SM_Env_Deck_FleetCarrier": deck_fleet_carrier,
    "SM_Env_Deck_HeavyCruiser": deck_heavy_cruiser,
    "SM_Env_Deck_GunshipMonitor": deck_gunship_monitor,
    "SM_Env_Deck_ClockworkSovereign": deck_clockwork_sovereign,
    "SM_Env_Deck_SkyNautilus": deck_sky_nautilus,
    "SM_Env_Deck_BoneRevenant": deck_bone_revenant,
    "SM_Env_Deck_CrystalSanctum": deck_crystal_sanctum,
    "SM_Env_Deck_DragonJunker": deck_dragon_junker,
    "SM_Env_Deck_BeetleScarab": deck_beetle_scarab,
    "SM_Env_Deck_GyroCopter": deck_gyro_copter,
    "SM_Env_Deck_WhalerHarpooner": deck_whaler_harpooner,
    "SM_Env_Deck_LuxuryYacht": deck_luxury_yacht,
    "SM_Env_Deck_ShadowStalker": deck_shadow_stalker,
    "SM_Env_Deck_PowderKeg": deck_powder_keg,
    "SM_Env_Deck_CloudTrain": deck_cloud_train,
    "SM_Env_Deck_Sporehaven": deck_sporehaven,
}

SHIP_DECK_FACTIONS = {
    "SM_Env_Deck_RustWing": "Scrap",
    "SM_Env_Deck_ScrapRaider": "Scrap",
    "SM_Env_Deck_SmugglerRunner": "Syndicate",
    "SM_Env_Deck_Mirage": "Obsidian",
    "SM_Env_Deck_Bastion": "Warden",
    "SM_Env_Deck_TartarusAloft": "Warden",
    "SM_Env_Deck_ArmadaCorvette": "Gilded",
    "SM_Env_Deck_ArmadaFrigate": "Gilded",
    "SM_Env_Deck_AssaultGlider": "Gilded",
    "SM_Env_Deck_Tidebreaker": "Azure",
    "SM_Env_Deck_TempestSpire": "Sorcerer",
    "SM_Env_Deck_Earthshaker": "Emerald",
    "SM_Env_Deck_InfernoForge": "Obsidian",
    "SM_Env_Deck_ZephyrLotus": "Nomad",
    "SM_Env_Deck_GlacierFang": "Azure",
    "SM_Env_Deck_StarlightCruiser": "Syndicate",
    "SM_Env_Deck_NebulaSaucer": "Sorcerer",
    "SM_Env_Deck_VoidInterceptor": "Shadow",
    "SM_Env_Deck_OrbitalCarrier": "Warden",
    "SM_Env_Deck_PlasmaLancer": "Syndicate",
    "SM_Env_Deck_SolarArk": "Gilded",
    "SM_Env_Deck_SteelDreadnought": "Warden",
    "SM_Env_Deck_AegisDestroyer": "Syndicate",
    "SM_Env_Deck_Delphinus": "Azure",
    "SM_Env_Deck_SkySubmarine": "Obsidian",
    "SM_Env_Deck_FleetCarrier": "Gilded",
    "SM_Env_Deck_HeavyCruiser": "Warden",
    "SM_Env_Deck_GunshipMonitor": "Scrap",
    "SM_Env_Deck_ClockworkSovereign": "Gilded",
    "SM_Env_Deck_SkyNautilus": "Nomad",
    "SM_Env_Deck_BoneRevenant": "Sorcerer",
    "SM_Env_Deck_CrystalSanctum": "Gilded",
    "SM_Env_Deck_DragonJunker": "Crimson",
    "SM_Env_Deck_BeetleScarab": "Emerald",
    "SM_Env_Deck_GyroCopter": "Scrap",
    "SM_Env_Deck_WhalerHarpooner": "Bosun",
    "SM_Env_Deck_LuxuryYacht": "Gilded",
    "SM_Env_Deck_ShadowStalker": "Shadow",
    "SM_Env_Deck_PowderKeg": "Crimson",
    "SM_Env_Deck_CloudTrain": "Scrap",
    "SM_Env_Deck_Sporehaven": "Gnome",
}
