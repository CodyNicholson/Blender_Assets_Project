"""Story props for Rook's campaign, "Page Forty".

- SM_Prop_LowbellTower: open-frame timber town bell tower (~10.5 m tall) on a stone plinth,
  with cross-bracing, open belfry chamber, oak headstock beam, hanging bell rope, and
  pitched shingled roof with brass finial.
- SM_Prop_LowbellBell: slightly lopsided cast-bronze bell forged from Rook's deck cannon
  (right-side up! Oak headstock beam at top, flared bronze bell body, iron clapper inside,
  hanging pull-rope).
- SM_Prop_CinderHeart: Lowbell's Lift-Core regulator ("a round brass thing, as big as a melon,
  with a little dial on it") — riveted brass sphere, equatorial flange, cream gauge dial,
  glowing pale-blue Lift-Stone regulator core window, and mounting lugs.
- SM_Prop_BrassLid: upright round etched brass lid from inside Cinder's heart displayed in
  a low timber stand (centered at z=1.45, facing -Y / Unity -Z for PaintSign text!).
- SM_Prop_DrillPage: aged, folded Page Forty nailed to a weathered timber mast post
  (centered at z=1.45, facing -Y / Unity -Z for PaintSign text!).

Conventions: Z up, metres, -Y is front (faces camera). All prop tier (<= 800 HQ / <= 250 LQ tris).
"""
import math
from mathutils import Matrix

from story_ships import _q

TAU = 2 * math.pi


def lowbell_tower(mb, hq):
    """Open-frame timber town bell tower (~10.5 m tall) for Lowbell & New Lowbell."""
    # Stone plinth foundation.
    mb.box((0.0, 0.0, 0.65), (3.4, 3.4, 1.3), "rock_dark", top_scale=0.90)
    # Four sturdy corner posts tapering gently inward from base (1.35) to belfry (0.98).
    bx, tx, z0, z1 = 1.32, 0.96, 1.25, 8.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.tube((sx * bx, sy * bx, z0), (sx * tx, sy * tx, z1), 0.19, 0.15, sides=4, color="wood_dark")
    # Horizontal floor/belt girders (base, mid, belfry deck, eaves).
    for z in ((3.6, 6.0, 8.2) if hq else (6.0, 8.2)):
        t = (z - z0) / (z1 - z0)
        w = (bx + (tx - bx) * t) * 2.0 + 0.18
        for sy in (-1, 1):
            mb.box((0.0, sy * (w * 0.46), z), (w, 0.22, 0.22), "wood_mid")
        for sx in (-1, 1):
            mb.box((sx * (w * 0.46), 0.0, z), (0.22, w, 0.22), "wood_mid")
    # Diagonal X cross-bracing on lower two bays (HQ only on upper bay to stay lean).
    if hq:
        for z_a, z_b in ((1.35, 3.55), (3.65, 5.95)):
            t_a, t_b = (z_a - z0) / (z1 - z0), (z_b - z0) / (z1 - z0)
            wa, wb = bx + (tx - bx) * t_a, bx + (tx - bx) * t_b
            for sy in (-1, 1):
                mb.tube((-wa, sy * wa, z_a), (wb, sy * wb, z_b), 0.075, 0.075, sides=4, color="wood_mid")
                mb.tube((wa, sy * wa, z_a), (-wb, sy * wb, z_b), 0.075, 0.075, sides=4, color="wood_mid")
    # Belfry platform floor.
    mb.box((0.0, 0.0, 6.05), (2.25, 2.25, 0.18), "wood_deck")
    # Oak headstock beam across belfry & hanging hemp bell rope down center.
    mb.box((0.0, 0.0, 7.65), (2.10, 0.28, 0.28), "wood_dark")
    if hq:
        mb.tube((0.0, 0.0, 7.60), (0.0, 0.0, 1.85), 0.045, 0.045, sides=4, color="rope")
    # Small silhouette bell tucked inside the open belfry chamber.
    with mb.xf(Matrix.Translation((0.0, 0.0, 6.62))):
        bell_prof = [(0.48, 0.0), (0.34, 0.42), (0.24, 0.80), (0.14, 0.92)] if hq else [(0.48, 0.0), (0.30, 0.48), (0.14, 0.90)]
        mb.lathe(bell_prof, _q(hq, 8, 4), "brass", smooth=False)
    # Pitched timber-shingle bell roof & brass spire finial.
    roof_rings = [
        [(-1.45, -1.45, 8.25), (1.45, -1.45, 8.25), (1.45, 1.45, 8.25), (-1.45, 1.45, 8.25)],
        [(-0.55, -0.55, 9.65), (0.55, -0.55, 9.65), (0.55, 0.55, 9.65), (-0.55, 0.55, 9.65)],
        [(-0.08, -0.08, 10.35), (0.08, -0.08, 10.35), (0.08, 0.08, 10.35), (-0.08, 0.08, 10.35)],
    ]
    mb.loft(roof_rings, "wood_red", caps=(True, True), smooth=False)
    mb.tube((0.0, 0.0, 10.32), (0.0, 0.0, 11.20), 0.06, 0.025, sides=4, color="brass")
    if hq:
        mb.sphere((0.0, 0.0, 10.82), 0.14, 5, 3, "gold", smooth=False)
    mb.socket("belfry_bell", (0.0, 0.0, 7.1))


def lowbell_bell(mb, hq):
    """Slightly lopsided cast-bronze bell forged from Rook's deck cannon (right-side up)."""
    sides = _q(hq, 12, 7)
    # Oak headstock yoke beam at top.
    mb.box((0.0, 0.0, 1.24), (1.20, 0.24, 0.22), "wood_dark")
    for sx in (-0.34, 0.34):
        mb.box((sx, 0.0, 1.24), (0.09, 0.28, 0.28), "iron")
    # Flared bronze bell profile (mouth at bottom z=0.18, crown at top z=1.12).
    prof = [
        (0.56, 0.18),
        (0.52, 0.24),
        (0.42, 0.38),
        (0.35, 0.68),
        (0.30, 0.94),
        (0.18, 1.08),
        (0.14, 1.14),
    ] if hq else [
        (0.56, 0.18),
        (0.38, 0.44),
        (0.31, 0.88),
        (0.16, 1.12),
    ]
    rings = []
    for r, z in prof:
        ring = []
        # Tiny handcrafted lopsided wobble near the cast mouth on HQ.
        tilt_x = 0.025 * (1.0 - (z - 0.18) / 0.96) if hq else 0.0
        for k in range(sides):
            a = TAU * k / sides
            wob = (1.0 + 0.03 * math.sin(a * 2.0)) if hq else 1.0
            ring.append((r * wob * math.cos(a) + tilt_x, r * wob * math.sin(a), z))
        rings.append(ring)

    def paint(i, _j):
        if i == 0 or i == len(prof) - 2:
            return "gold_dark"
        return "brass"

    mb.loft(rings, paint, caps=(False, True), smooth=False)
    # Recessed dark rim lip & hanging iron clapper sphere peeking out at the mouth.
    mb.tube((0.0, 0.0, 0.72), (0.0, 0.0, 0.12), 0.032, 0.032, sides=4, color="iron")
    mb.sphere((0.0, 0.0, 0.12), 0.11, _q(hq, 6, 4), 3, "iron", smooth=False)
    # Vertical hemp pull-rope from yoke arm.
    mb.tube((0.46, 0.0, 1.16), (0.46, 0.0, 0.02), 0.032, 0.032, sides=4, color="rope")
    mb.socket("grip", (0.0, 0.0, 1.24))


def cinder_heart(mb, hq):
    """Lowbell's Lift-Core regulator: a melon-sized riveted brass sphere with dial & Lift-Stone glow."""
    sides = _q(hq, 10, 6)
    rings = _q(hq, 6, 4)
    # Main riveted brass sphere centered above base.
    mb.sphere((0.0, 0.0, 0.36), (0.34, 0.34, 0.34), sides, rings, "brass", smooth=False)
    # Equatorial bolted flange band.
    with mb.xf(Matrix.Translation((0.0, 0.0, 0.36))):
        mb.lathe([(0.37, -0.04), (0.37, 0.04)], sides, "gold_dark", smooth=False)
    # Circular cream pressure dial facing +Y (Unity -Z camera side).
    with mb.xf(Matrix.Translation((0.0, 0.33, 0.38)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(0.16, -0.03), (0.16, 0.03)], _q(hq, 8, 5), "gold_dark", smooth=False)
        mb.lathe([(0.125, -0.035), (0.125, 0.04)], _q(hq, 8, 5), "enamel", smooth=False)
    # Tiny dark dial needle.
    mb.box((0.03, 0.38, 0.40), (0.025, 0.02, 0.11), "iron")
    # Glowing pale-blue Lift-Stone regulator core window above the dial.
    mb.sphere((0.0, 0.22, 0.56), (0.085, 0.075, 0.085), 6, 3, "liftstone", smooth=False)
    # Side iron mounting lugs & low cradle ring so it sits naturally on a bench.
    for sx in (-1, 1):
        mb.box((sx * 0.36, 0.0, 0.36), (0.09, 0.14, 0.16), "iron")
    mb.box((0.0, 0.0, 0.04), (0.44, 0.44, 0.08), "iron")
    mb.socket("grip", (0.0, 0.0, 0.36))


def brass_lid(mb, hq):
    """Round etched brass lid from inside Cinder's heart displayed upright on a timber cradle.
    Centered at z=1.45 facing -Y (Unity -Z) so PaintSign draws Lowbell's names cleanly across its face.
    """
    sides = _q(hq, 16, 8)
    # Low timber cradle stand so the round lid sits solidly on ground/deck.
    for sx in (-0.65, 0.65):
        mb.box((sx, 0.0, 0.22), (0.20, 0.56, 0.44), "wood_dark")
    mb.box((0.0, 0.0, 0.16), (1.52, 0.40, 0.18), "wood_mid")
    # Upright brushed brass disc (radius 1.24, centered at z=1.45).
    with mb.xf(Matrix.Translation((0.0, 0.0, 1.45)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(1.28, -0.09), (1.28, 0.09)], sides, "gold_dark", smooth=False)
        mb.lathe([(1.16, -0.11), (1.16, 0.11)], sides, "brass", smooth=False)
    # Subtle brass bolts around the outer lip ring.
    bolts = 8 if hq else 4
    for k in range(bolts):
        a = TAU * k / bolts
        bx, bz = 1.21 * math.cos(a), 1.45 + 1.21 * math.sin(a)
        mb.box((bx, 0.12, bz), (0.07, 0.06, 0.07), "iron")
    mb.socket("grip", (0.0, 0.0, 1.45))


def drill_page(mb, hq):
    """Aged, folded Page Forty nailed to a weathered timber mast post.
    Centered at z=1.45 facing -Y (Unity -Z) so PaintSign draws the drill lines right on the parchment!
    """
    # Timber mast backing post (Blender -Y -> Unity +Z, behind parchment).
    mb.tube((0.0, -0.16, 0.0), (0.0, -0.16, 2.75), 0.15, 0.13, sides=_q(hq, 6, 4), color="wood_dark")
    # Slight top/bottom wooden backing cleats.
    for z in (0.72, 2.18):
        mb.box((0.0, -0.04, z), (2.36, 0.08, 0.10), "wood_mid")
    # Aged brown-cream folded parchment sheet (width 2.28, height 1.48) facing Unity -Z.
    mb.box((0.0, 0.04, 1.45), (2.28, 0.04, 1.48), "parchment")
    # Subtle darker horizontal fold crease across the middle of the page.
    mb.box((0.0, 0.065, 1.45), (2.26, 0.015, 0.045), "canvas_dark")
    # Chunky iron nail pinning the top center to the mast.
    mb.box((0.0, 0.09, 2.08), (0.10, 0.08, 0.10), "iron")
    mb.socket("grip", (0.0, 0.0, 1.45))


ROOK_PROPS = {
    "SM_Prop_LowbellTower": lowbell_tower,
    "SM_Prop_LowbellBell": lowbell_bell,
    "SM_Prop_CinderHeart": cinder_heart,
    "SM_Prop_BrassLid": brass_lid,
    "SM_Prop_DrillPage": drill_page,
}

ROOK_PROP_FACTIONS = {
    "SM_Prop_LowbellTower": "Scrap",
    "SM_Prop_LowbellBell": "Scrap",
    "SM_Prop_CinderHeart": "Scrap",
    "SM_Prop_BrassLid": "Gilded",
    "SM_Prop_DrillPage": "Scrap",
}
