"""Ships and environments for Rook's campaign, "Page Forty".

Assets:
- SM_Ship_KindlyIda: the Lowbell hospital barge during Act II (soot-stained salvage hull,
  long low timber ward deckhouse with warm glowing portholes, washing lines on the rails,
  aft boiler & smokestack, patched canvas lift-bag, and her signature RED BOW LANTERN).
- SM_Ship_KindlyIdaHospital: the same old barge six years later at the Free Haven (peeling
  6-year-old whitewash over rust, extra upper-deck hospital cabin & canvas awnings built on top,
  and the exact same red bow bracket now conspicuously empty with no lantern in it).
- SM_Env_HospitalWard: the Kindly Ida's long, low 40-bed ward interior (exact gun_deck floor/ceil
  alignment so every Act II and Epilogue ward cutscene camera and actor coordinate fits cleanly;
  8 HQ / 5 LQ beds strictly behind the actor zone, glowing brass portholes, hanging oil lanterns,
  cast-iron stove with copper soup kettle, companionway doorway & steps, and linen/medicine shelf).

Conventions: Z up, metres, -Y is front (ship bows face -Y; environments keep -Y open for camera).
Uses only existing swatches in palette.py and stays cleanly under mobile budgets with zero decimation.
"""
import math
from mathutils import Matrix

from pirate_ships import _basic_hull
from story_env import _combat_slots, _house, _rock_island
from story_ships import _q, base_sockets, broadside, gasbag, gasbag_band, nacelle, rope
import random

TAU = 2 * math.pi


# ---- Kindly Ida (Act II) & Kindly Ida Hospital (Epilogue / Act IV) --------------------------

def _washing_line(mb, sx, y0, y1, z_post, hq, cloths):
    """Low rail stanchions, sagging rope line, and fluttering laundry rectangles."""
    mb.tube((sx, y0, z_post - 1.15), (sx, y0, z_post + 0.12), 0.08, 0.07, sides=4, color="wood_dark")
    mb.tube((sx, y1, z_post - 1.15), (sx, y1, z_post + 0.12), 0.08, 0.07, sides=4, color="wood_dark")
    segs = _q(hq, 5, 3)
    pts = []
    for k in range(segs + 1):
        t = k / segs
        y = y0 + (y1 - y0) * t
        sag = 0.28 * math.sin(t * math.pi)
        pts.append((sx, y, z_post - sag))
    mb.path(pts, [0.032] * len(pts), 3, "rope")
    count = len(cloths) if hq else max(2, len(cloths) - 2)
    for i in range(count):
        t = (i + 0.5) / count
        y = y0 + (y1 - y0) * t
        sag = 0.28 * math.sin(t * math.pi)
        zt = z_post - sag - 0.02
        w = 0.52 if i % 2 == 0 else 0.42
        h = 0.72 if i % 2 == 0 else 0.58
        flare = sx * 0.08
        mb.plate([
            (sx, y - w * 0.5, zt),
            (sx, y + w * 0.5, zt),
            (sx + flare, y + w * 0.56, zt - h),
            (sx + flare, y - w * 0.44, zt - h),
        ], 0.03, cloths[i % len(cloths)])


def _bow_red_bracket(mb, h, hq, with_lantern):
    """Signature curved red-painted iron bracket at the -Y bow. With lantern in Act II; bare empty hook in Epilogue."""
    # Mounting plate bolted to the bow stem.
    mb.box((0.0, -9.95, h + 0.55), (0.68, 0.22, 1.30), "iron")
    # Curved red iron davit arm curving forward over -Y and up.
    arm_pts = [
        (0.0, -9.95, h + 1.05),
        (0.0, -10.45, h + 1.75),
        (0.0, -11.05, h + 2.05),
        (0.0, -11.55, h + 1.88),
    ]
    mb.path(arm_pts, [0.11, 0.095, 0.085, 0.07], _q(hq, 6, 4), "gem_red")
    # Diagonal lower brace bar in red iron.
    mb.tube((0.0, -9.98, h + 0.28), (0.0, -10.95, h + 1.82), 0.06, 0.05, sides=4, color="gem_red")
    if with_lantern:
        # Hanging chain, brass cap, red cage, and warm glowing amber-orange core.
        mb.tube((0.0, -11.55, h + 1.88), (0.0, -11.55, h + 1.38), 0.04, 0.04, sides=4, color="iron")
        mb.tube((0.0, -11.55, h + 1.38), (0.0, -11.55, h + 1.15), 0.44, 0.18, sides=_q(hq, 6, 4), color="brass")
        mb.sphere((0.0, -11.55, h + 0.76), (0.42, 0.42, 0.50), _q(hq, 8, 5), _q(hq, 5, 3), "ember", smooth=False)
        mb.tube((0.0, -11.55, h + 0.30), (0.0, -11.55, h + 0.16), 0.34, 0.24, sides=_q(hq, 6, 4), color="gem_red")
        # Red cage collar bars on HQ.
        if hq:
            for k in range(4):
                a = math.pi * 0.25 + k * math.pi * 0.5
                cx, cy = 0.40 * math.cos(a), -11.55 + 0.40 * math.sin(a)
                mb.tube((cx, cy, h + 0.32), (cx, cy, h + 1.22), 0.038, 0.038, sides=3, color="gem_red")
    else:
        # Conspicuously empty iron hook hanging from the bare red bracket.
        hook_pts = [
            (0.0, -11.55, h + 1.88),
            (0.0, -11.55, h + 1.50),
            (0.0, -11.66, h + 1.36),
            (0.0, -11.46, h + 1.32),
        ]
        mb.path(hook_pts, [0.035, 0.032, 0.028, 0.022], 3, "iron")


def _porthole(mb, sx, py, pz, hq, brass_r=0.38):
    """Brass-rimmed warm glowing porthole protruding slightly from a cabin wall."""
    with mb.xf(Matrix.Translation((sx, py, pz)) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
        mb.lathe([(brass_r, -0.06), (brass_r, 0.08)], _q(hq, 7, 4), "brass", smooth=False)
        mb.lathe([(brass_r * 0.72, -0.07), (brass_r * 0.72, 0.095)], _q(hq, 6, 4), "lamp", smooth=False)


def _kindly_ida(mb, hq, hospital=False):
    """Shared builder for Kindly Ida (Act II) and Kindly Ida Hospital (Epilogue/Act IV)."""
    length, half_w, h = 20.0, 3.8, 3.6
    if not hospital:
        # Soot-stained salvage hull (uses iron/rust swatches so KitArt.Whitewash can also coat it).
        _basic_hull(mb, length, half_w, h, hq, ["rust_dark", "rust", "iron", "iron_light"], "wood_deck",
                    power=0.72, tumble=0.06, bow_t=0.28, stern_t=0.76, stern_taper=0.22)
    else:
        # 6-year-old peeling whitewash hull over weathered rust.
        _basic_hull(mb, length, half_w, h, hq, ["rust_dark", "cloth_white", "enamel", "cloth_white"], "wood_deck",
                    power=0.72, tumble=0.06, bow_t=0.28, stern_t=0.76, stern_taper=0.22)
        # Deliberate peeled paint patches along the hull sides exposing old rust & iron.
        patch_specs = [
            (-1, -4.2, 1.5, 2.2, 0.9, "rust_dark"),
            (-1, 1.8, 1.1, 2.6, 0.85, "iron"),
            (-1, 5.4, 2.2, 1.8, 0.7, "rust"),
            (1, -2.6, 1.2, 2.4, 0.8, "rust_dark"),
            (1, 3.2, 1.9, 2.1, 0.95, "iron"),
        ]
        if not hq:
            patch_specs = patch_specs[:3]
        for sgn, py, pz, pl, ph, col in patch_specs:
            mb.box((sgn * (half_w * 0.96), py, pz), (0.28, pl, ph), col)

    # Dark timber rubbing strakes running along both sides at deck edge.
    for sgn in (-1, 1):
        mb.box((sgn * (half_w * 0.98), 0.2, h - 0.12), (0.24, length * 0.66, 0.30), "wood_dark")
        # Low wooden deck rails on the foredeck.
        mb.box((sgn * (half_w * 0.88), -6.4, h + 0.42), (0.16, 4.0, 0.68), "wood_mid")

    # Long, low timber ward deckhouse amidships (the 40-bed ward).
    cab_w = 5.1
    cab_l = 9.8
    cab_h = 2.25
    cab_y = 0.4
    wall_col = "cloth_white" if hospital else "wood_mid"
    mb.box((0.0, cab_y, h + cab_h * 0.5), (cab_w, cab_l, cab_h), wall_col)
    # Corner timber trim pillars.
    if hq:
        for sx in (-1, 1):
            for sy in (cab_y - cab_l * 0.48, cab_y + cab_l * 0.48):
                mb.box((sx * (cab_w * 0.50), sy, h + cab_h * 0.5), (0.28, 0.28, cab_h + 0.08), "wood_dark")
    # Warm glowing brass-rimmed portholes down both sides of the ward.
    port_ys = (-3.1, -1.35, 0.4, 2.15, 3.9) if hq else (-2.6, 0.4, 3.4)
    for sgn in (-1, 1):
        for py in port_ys:
            _porthole(mb, sgn * (cab_w * 0.5 + 0.02), py, h + 1.25, hq, brass_r=0.38)

    if not hospital:
        # Low pitched roof on the original ward deckhouse.
        mb.box((0.0, cab_y, h + cab_h + 0.24), (cab_w + 0.52, cab_l + 0.46, 0.48), "wood_dark", top_scale=0.84)
        # Companionway hatch forward & aft of the ward.
        mb.box((0.0, -5.0, h + 0.45), (1.7, 1.5, 0.9), "wood_dark")
        mb.box((0.0, -5.78, h + 0.48), (0.85, 0.14, 0.72), "amber")
        # Washing lines strung along both rails with fluttering laundry.
        _washing_line(mb, -half_w * 0.85, -7.8, -3.4, h + 1.28, hq, ("cloth_white", "canvas", "cloth_blue", "enamel"))
        _washing_line(mb, half_w * 0.85, -7.8, -3.4, h + 1.28, hq, ("enamel", "cloth_white", "canvas_dark", "cloth_white"))
        if hq:
            _washing_line(mb, half_w * 0.82, 0.2, 4.6, h + cab_h + 0.2, hq, ("cloth_white", "cloth_blue", "canvas"))
    else:
        # Upper-deck hospital extension built over the old Ida hull!
        mb.box((0.0, cab_y, h + cab_h + 0.12), (cab_w + 1.3, cab_l + 0.9, 0.28), "wood_dark")
        up_w, up_l, up_h = 4.5, 7.6, 2.05
        up_z = h + cab_h + 0.26
        mb.box((0.0, cab_y + 0.2, up_z + up_h * 0.5), (up_w, up_l, up_h), "cloth_white")
        mb.box((0.0, cab_y + 0.2, up_z + up_h + 0.24), (up_w + 0.55, up_l + 0.5, 0.48), "wood_dark", top_scale=0.82)
        # Warm glowing upper ward windows.
        win_ys = (-2.2, 0.2, 2.6) if hq else (-1.8, 2.0)
        for sgn in (-1, 1):
            for wy in win_ys:
                mb.box((sgn * (up_w * 0.5 + 0.04), wy, up_z + 1.05), (0.14, 0.95, 0.72), "lamp")
        # Side canvas hospital awnings sheltering the extra decks.
        for sgn in (-1, 1):
            mb.plate([
                (sgn * (cab_w * 0.52), -3.2, h + cab_h + 0.08),
                (sgn * (cab_w * 0.52), 3.6, h + cab_h + 0.08),
                (sgn * (half_w + 0.35), 3.4, h + cab_h - 0.55),
                (sgn * (half_w + 0.35), -3.0, h + cab_h - 0.55),
            ], 0.06, "canvas")
        # Modest rooftop louver skylight ridge.
        mb.box((0.0, cab_y + 0.2, up_z + up_h + 0.62), (1.3, 3.6, 0.38), "enamel")
        # Subtle red medical cross emblem on the forward gable (-Y facing camera).
        mb.box((0.0, cab_y + 0.2 - up_l * 0.5 - 0.05, up_z + 1.08), (0.28, 0.12, 0.92), "gem_red")
        mb.box((0.0, cab_y + 0.2 - up_l * 0.5 - 0.05, up_z + 1.08), (0.92, 0.12, 0.28), "gem_red")

    # Aft brass boiler drum & smoking iron funnel.
    with mb.xf(Matrix.Translation((0.0, 6.2, h + 1.15)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(1.15, -1.2), (1.15, 1.2)], _q(hq, 8, 5), "brass", smooth=False)
    mb.tube((0.0, 6.9, h + 1.4), (0.0, 7.25, h + 5.1), 0.52, 0.44, sides=_q(hq, 7, 5), color="iron")
    mb.tube((0.0, 7.18, h + 4.65), (0.0, 7.28, h + 5.25), 0.58, 0.58, sides=_q(hq, 7, 5), color="rust")
    mb.socket("fire_0", (0.0, 7.28, h + 5.35))

    # Signature red bow bracket (with glowing red lantern in Act II, empty hook in Epilogue).
    _bow_red_bracket(mb, h, hq, with_lantern=not hospital)

    # Overhead patched canvas workhorse lift-bag.
    bag_z = h + (8.6 if hospital else 6.8)
    bag_len = 16.4
    bag_r = 2.65 if hospital else 2.85
    bag_segs = _q(hq, 10, 6)
    bag_rings = _q(hq, 6, 4)

    def _patch_paint(i, j):
        if hospital:
            return "enamel" if (i + j) % 3 != 0 else "canvas"
        return "canvas_dark" if (i * 3 + j) % 5 == 0 else "canvas"

    gasbag(mb, 0.0, 0.2, bag_z, bag_len, bag_r, bag_segs, bag_rings, _patch_paint, flat=0.84)
    gasbag_band(mb, 0.0, 0.2, bag_z, bag_len, bag_r, 0.48, bag_segs, "rust" if not hospital else "brass", flat=0.84)
    # Four rigging ropes tying the lift-bag down to the barge rails.
    for sx in (-1, 1):
        for ry in (-3.6, 3.8):
            rope(mb, (sx * (half_w * 0.78), ry, h + 0.5), (sx * (bag_r * 0.62), ry, bag_z - bag_r * 0.58), 0.06, hq, "rope")

    # Standard propulsion nacelles, sockets, and broadside reference muzzles.
    for i, sgn in enumerate((-1, 1)):
        nacelle(mb, sgn * (half_w * 0.96), 6.2, h * 0.55, 2.0, 0.62, hq, "S", root_x=sgn * half_w * 0.55, color="iron", index=i, pylon_color="rust")
    broadside(mb, [-4.0, 0.0, 4.0], h * 0.72, lambda _y: half_w * 0.95, 0.9, 0.16, hq, lean=True, color="iron")
    mb.socket("muzzle_F0", (0.0, -length * 0.50, h + 0.45))
    mb.socket("siege_muzzle", (0.0, -length * 0.52, h + 0.60))
    mb.socket("lift_core", (0.0, 0.2, h * 0.55))
    base_sockets(mb, half_w * 0.9, h, bag_z, 7.2, h + 5.2)


def kindly_ida(mb, hq):
    _kindly_ida(mb, hq, hospital=False)


def kindly_ida_hospital(mb, hq):
    _kindly_ida(mb, hq, hospital=True)


# ---- Hospital Ward Interior (40-Bed Ward, Act II & Epilogue) --------------------------------

def _ward_bed(mb, cx, y_back, floor, blanket_col, hq):
    """Low iron-framed hospital cot tucked tight against the back wall (y = y_back - 0.80 .. y_back).
    Zero clipping with actors standing up to Unity uz = 3.0."""
    bw = 1.48
    bl = 0.72
    cy = y_back - bl * 0.5 - 0.06
    if hq:
        # Timber/iron frame base + 4 stubby legs.
        mb.box((cx, cy, floor + 0.34), (bw, bl, 0.10), "iron")
        for sx in (-1, 1):
            mb.box((cx + sx * (bw * 0.48), cy, floor + 0.34), (0.08, bl + 0.04, 0.68), "wood_dark")
        # Cream mattress.
        mb.box((cx, cy, floor + 0.46), (bw - 0.14, bl - 0.08, 0.16), "cloth_white")
        # Folded wool blanket covering lower two-thirds of the cot.
        mb.box((cx + 0.20, cy, floor + 0.56), (bw * 0.58, bl - 0.06, 0.09), blanket_col)
        # Plump pillow at the head end.
        mb.box((cx - 0.44, cy, floor + 0.58), (0.36, bl - 0.20, 0.12), "enamel")
    else:
        # Lean LQ bed: 3 clean boxes (36 tris).
        mb.box((cx, cy, floor + 0.26), (bw, bl, 0.44), "wood_dark")
        mb.box((cx, cy, floor + 0.52), (bw - 0.10, bl - 0.06, 0.12), blanket_col)
        mb.box((cx - 0.44, cy, floor + 0.60), (0.34, bl - 0.18, 0.10), "cloth_white")


def hospital_ward(mb, hq):
    """Kindly Ida's long, low 40-bed ward interior.
    Matches gun_deck floor=0.5, ceil=3.1, and centre_stage=(0, 0, 0.5) so every Act II and Epilogue
    ward camera and actor coordinate works without rework.
    Note: Unity rotates environments 180 deg around Y, so Blender (+x, +y) is Unity (-x, +z).
    """
    half_l, half_w, floor, ceil = 9.2, 3.9, 0.5, 3.1
    back_y = half_w

    # Floor planks (single slab in LQ, alternating warm deck strips in HQ).
    mb.box((0.0, 0.0, 0.0), (2 * half_l, 2 * half_w, 0.8), "wood_dark")
    if hq:
        strips = 5
        sw = 2 * half_w / strips
        for r in range(strips):
            mb.box((0.0, -half_w + (r + 0.5) * sw, floor - 0.04), (2 * half_l - 0.04, sw - 0.03, 0.10),
                   "wood_mid" if r % 2 == 0 else "wood_dark")
    else:
        mb.box((0.0, 0.0, floor - 0.03), (2 * half_l, 2 * half_w, 0.12), "wood_mid")

    # Back wall (+Y), low ceiling, and end walls (±X). -Y is open for the camera.
    wall_h = ceil - floor + 0.4
    wall_z = (floor + ceil) * 0.5
    mb.box((0.0, back_y + 0.2, wall_z), (2 * half_l + 0.8, 0.4, wall_h), "wood_dark")
    mb.box((0.0, 0.0, ceil + 0.15), (2 * half_l + 0.8, 2 * half_w + 0.8, 0.30), "wood_dark")
    for sgn in (-1, 1):
        mb.box((sgn * (half_l + 0.2), 0.0, wall_z), (0.4, 2 * half_w, wall_h), "wood_mid")

    # Low transverse ceiling beams (+ wall ribs along back wall on HQ).
    beams = 6 if hq else 3
    for i in range(beams):
        bx = -half_l + (i + 0.5) * 2 * half_l / beams
        mb.box((bx, 0.0, ceil - 0.12), (0.28, 2 * half_w, 0.24), "wood_mid")
        if hq:
            mb.box((bx, back_y - 0.08, wall_z), (0.22, 0.18, ceil - floor), "wood_mid")

    # Warm glowing brass-rimmed portholes high on the back wall (above the beds).
    ports = 5 if hq else 3
    for i in range(ports):
        px = -7.0 + i * (14.0 / (ports - 1))
        mb.box((px, back_y - 0.02, floor + 1.88), (0.72, 0.08, 0.72), "brass")
        mb.box((px, back_y - 0.05, floor + 1.88), (0.50, 0.06, 0.50), "lamp")

    # Row of hospital beds strictly against the back wall (y = 3.12 .. 3.84 -> clear of uz <= 3.0 actors!).
    blanket_palette = ("cloth_blue", "wood_red", "canvas_dark")
    bed_count = 8 if hq else 5
    for i in range(bed_count):
        cx = -7.5 + i * (15.0 / (bed_count - 1))
        _ward_bed(mb, cx, back_y, floor, blanket_palette[i % len(blanket_palette)], hq)

    # Hanging brass oil lanterns along the low ceiling.
    lantern_xs = (-5.5, 0.0, 5.5) if hq else (-4.5, 4.5)
    for lx in lantern_xs:
        mb.tube((lx, 0.6, ceil - 0.24), (lx, 0.6, ceil - 0.72), 0.022, sides=3, color="iron")
        mb.box((lx, 0.6, ceil - 0.86), (0.22, 0.22, 0.26), "lamp")

    # Cast-iron ward stove + copper soup kettle tucked at Blender (+8.15, +2.35) (Unity -8.15, +2.35).
    sx, sy = 8.15, 2.35
    mb.box((sx, sy, floor + 0.45), (0.95, 0.90, 0.90), "iron")
    mb.box((sx - 0.48, sy, floor + 0.36), (0.06, 0.46, 0.34), "ember")
    mb.tube((sx, sy, floor + 0.90), (sx, sy, floor + 1.38), 0.30, 0.26, sides=_q(hq, 6, 4), color="rust")
    mb.tube((sx + 0.22, sy + 0.22, floor + 0.90), (sx + 0.22, sy + 0.22, ceil), 0.10, 0.10, sides=4, color="iron")

    # Companionway doorway & 3 shallow timber steps at Blender -X wall (Unity +X side, where Rook enters!).
    dx, dy = -half_l + 0.18, 1.0
    mb.box((dx, dy, floor + 1.12), (0.24, 1.65, 2.24), "wood_dark")
    mb.box((dx + 0.08, dy, floor + 1.06), (0.14, 1.25, 2.02), "amber")
    for k in range(3):
        mb.box((-half_l + 0.35 + k * 0.24, dy, floor + 0.36 - k * 0.14), (0.26, 1.35, 0.18), "wood_mid")

    # Linen & medicine shelf tucked against the +X wall (Unity -X side).
    if hq:
        mb.box((half_l - 0.25, -0.8, floor + 1.10), (0.42, 2.1, 1.75), "wood_dark")
        for sz in (floor + 0.65, floor + 1.18, floor + 1.70):
            mb.box((half_l - 0.32, -0.8, sz), (0.46, 2.0, 0.06), "wood_mid")
        # Rolled white bandages and apothecary bottles.
        for by in (-1.35, -0.95, -0.55):
            mb.box((half_l - 0.34, by, floor + 1.32), (0.26, 0.28, 0.20), "cloth_white")
        for by, col in ((-1.25, "glass"), (-0.75, "amber"), (-0.25, "glass")):
            mb.box((half_l - 0.34, by, floor + 0.84), (0.18, 0.18, 0.28), col)

    _combat_slots(mb, floor, spread=3.8, depth_step=0.8)
    mb.socket("ladder_up", (0.0, 3.0, floor))


# ---- Lowbell / New Lowbell (Sky Town, Act I & Epilogue & Free Skies) ------------------------

def lowbell(mb, hq):
    """Fishing town of Lowbell (and rebuilt New Lowbell). Matches SM_Env_FreeHaven radius & top height
    (~9.5 m) so every cutscene and ProceduralSkyWorld placement lines up cleanly, leaving center plaza
    clear (r < 3.5) for SM_Prop_LowbellTower."""
    rng = random.Random(40)
    rows = [(0.8, 0, 0.2), (4.0, 4.0, 0.5), (8.0, 7.5, 0.4), (11.0, 9.5, 0.25)] if hq else [(1.1, 0, 0), (6.5, 5.2, 0.4), (11.0, 9.5, 0.25)]
    top = _rock_island(mb, rng, rows, _q(hq, 12, 7), top_color="grass", under=("rock_dark", "rock"), lump=0.16)
    # Glowing pale-blue Lift-Stone core peeking from underneath the rock island!
    mb.sphere((0.0, 0.0, 1.4), (1.9, 1.9, 1.5), _q(hq, 7, 5), _q(hq, 4, 3), "liftstone", smooth=False)
    # Humble fishing cottages ringing the outer plateau (center left open for bell tower!).
    n = _q(hq, 9, 4)
    for i in range(n):
        a = TAU * i / n + 0.18
        r = 6.2 if i % 2 == 0 else 7.4
        w = 2.0 if i % 2 == 0 else 2.4
        wall = ("wood_mid", "wood_light", "canvas_dark")[i % 3]
        roof = ("wood_red", "wood_dark")[i % 2]
        _house(mb, r * math.cos(a), r * math.sin(a), top + 0.15, w, w * 0.82, 1.9 + (i % 2) * 0.5, wall, roof, lit="lamp" if hq else None, yaw=a + math.pi / 2)
    # Long timber fishing jetty projecting toward -Y (camera side).
    mb.box((0.0, -11.4, top - 0.10), (3.0, 6.2, 0.28), "wood_deck")
    for sx in (-1.2, 1.2):
        mb.tube((sx, -13.9, top - 0.10), (sx, -13.9, top + 0.72), 0.16, 0.14, sides=4, color="wood_dark")
        mb.tube((sx, -10.8, top - 0.10), (sx, -10.8, top + 0.72), 0.14, 0.13, sides=4, color="wood_dark")
    # Washing line & warm harbor lanterns on HQ.
    if hq:
        mb.tube((-4.0, -9.2, top), (-4.0, -9.2, top + 1.6), 0.08, sides=4, color="wood_dark")
        mb.tube((-1.8, -9.8, top), (-1.8, -9.8, top + 1.6), 0.08, sides=4, color="wood_dark")
        mb.tube((-4.0, -9.2, top + 1.5), (-1.8, -9.8, top + 1.5), 0.03, sides=3, color="rope")
        for t, col in ((0.25, "cloth_white"), (0.52, "canvas"), (0.78, "cloth_blue")):
            px = -4.0 + 2.2 * t
            py = -9.2 - 0.6 * t
            mb.box((px, py, top + 1.15), (0.46, 0.06, 0.55), col)
        for lx, ly in ((-1.3, -14.1), (1.3, -14.1), (-2.6, 2.2), (2.6, -2.2)):
            mb.sphere((lx, ly, top + 0.90), 0.22, 5, 3, "lamp", smooth=False)
    for k, a in enumerate((0.0, 2.1, 4.2)):
        mb.socket(f"berth_{k}", (14.5 * math.cos(a), 14.5 * math.sin(a), top))


# ---- Relief Barge (Act I Lowbell) -----------------------------------------------------------

def relief_barge(mb, hq):
    """RELIEF FOR LOWBELL cargo barge: exact SM_Ship_SmelterBarge footprint (length=21, half_w=4.4, h=3.2).
    Broken/cracked amidships with glowing raw Lift-Stone spilling out of her open hold."""
    length, half_w, h = 21.0, 4.4, 3.2
    _basic_hull(mb, length, half_w, h, hq, ["wood_dark", "wood_mid", "rust_dark", "iron"], "wood_deck",
                power=0.72, tumble=0.06, bow_t=0.25, stern_t=0.78, stern_taper=0.20)
    # Open hold coaming wall framing the raw Lift-Stone cargo amidships.
    for sgn in (-1, 1):
        mb.box((sgn * 2.55, -0.8, h + 0.55), (0.35, 9.6, 1.05), "wood_dark")
    # Glowing pale-blue raw Lift-Stone chunks piled in the open hold & spilling through a port crack!
    stones = [
        (-1.0, -3.2, h + 0.85, 1.2), (0.9, -2.6, h + 0.95, 1.35), (0.0, -1.2, h + 1.25, 1.6),
        (-1.2, 0.2, h + 0.90, 1.25), (1.1, 0.8, h + 1.00, 1.3), (0.0, 2.0, h + 0.82, 1.15),
    ] if hq else [
        (-0.8, -2.5, h + 0.95, 1.4), (0.7, -0.6, h + 1.15, 1.6), (-0.3, 1.4, h + 0.90, 1.35),
    ]
    for sx, sy, sz, sr in stones:
        mb.sphere((sx, sy, sz), (sr * 0.85, sr * 0.72, sr * 0.65), 6 if hq else 4, 3, "liftstone", smooth=False)
    # Dramatic cracked dark fissure across the starboard midship hull with spilling glowing stone.
    mb.box((-half_w * 0.92, -0.6, h * 0.55), (0.45, 2.6, 1.8), "abyss")
    mb.sphere((-half_w * 1.05, -0.6, h * 0.48), (0.85, 0.75, 0.70), 5, 3, "liftstone", smooth=False)
    # Timber cargo crane & small aft wheelhouse.
    mb.box((0.0, 6.0, h + 1.25), (3.8, 3.4, 2.4), "wood_mid")
    mb.box((0.0, 4.25, h + 1.35), (2.2, 0.16, 0.72), "lamp")
    mb.box((0.0, 6.0, h + 2.60), (4.2, 3.8, 0.34), "wood_dark", top_scale=0.86)
    mb.tube((2.2, 3.0, h), (2.2, -2.4, h + 5.8), 0.24, 0.16, sides=5, color="iron")
    # Workhorse patched cargo gasbag overhead.
    gasbag(mb, 0.0, 0.4, h + 7.2, 16.2, 2.9, _q(hq, 10, 6), _q(hq, 6, 4),
           lambda i, j: "canvas_dark" if (i + j) % 4 == 0 else "canvas", flat=0.84)
    gasbag_band(mb, 0.0, 0.4, h + 7.2, 16.2, 2.9, 0.50, _q(hq, 10, 6), "brass", flat=0.84)
    for sx in (-1, 1):
        for ry in (-3.6, 3.8):
            rope(mb, (sx * 3.2, ry, h + 0.5), (sx * 1.9, ry, h + 5.4), 0.06, hq, "rope")
    for i, sgn in enumerate((-1, 1)):
        nacelle(mb, sgn * 4.2, 6.2, h * 0.55, 2.0, 0.64, hq, "S", root_x=sgn * 2.4, color="iron", index=i, pylon_color="rust")
    broadside(mb, [-4.0, 0.0, 4.0], h * 0.72, lambda _y: half_w * 0.95, 0.9, 0.16, hq, lean=True, color="iron")
    mb.socket("muzzle_F0", (0.0, -length * 0.50, h + 0.45))
    mb.socket("siege_muzzle", (0.0, -length * 0.52, h + 0.60))
    mb.socket("lift_core", (0.0, -0.6, h + 0.8))
    base_sockets(mb, half_w * 0.9, h, h + 7.2, 6.0, h + 4.0)


# ---- Second Helping (Rook's Act III Scrap Gunboat) ------------------------------------------

def second_helping(mb, hq):
    """Rook's nimble patched scrap gunboat in Act III (sloop scale: length=14, half_w=2.4, h=2.5).
    Oversized forward deck cannon, Cinder's low aft cabin/berth, mismatched iron/timber plates,
    patched canvas gasbag with brass rib bands, and twin scrap outboard nacelles."""
    length, half_w, h = 14.0, 2.4, 2.5
    _basic_hull(mb, length, half_w, h, hq, ["wood_dark", "rust", "wood_mid", "iron_light"], "wood_deck",
                power=0.68, tumble=0.10, bow_t=0.30, stern_t=0.74, stern_taper=0.26)
    # Mismatched welded armor patch plates along the hull sides.
    if hq:
        for sgn, py, pz, col in ((-1, -2.0, 1.3, "iron_light"), (1, 1.6, 1.4, "rust"), (-1, 3.4, 1.6, "steel")):
            mb.box((sgn * (half_w * 0.94), py, pz), (0.24, 1.8, 0.78), col)
    # Oversized forward deck cannon at the bow (-Y) — Rook's trademark gun!
    mb.box((0.0, -3.4, h + 0.36), (1.35, 1.9, 0.68), "wood_dark")
    mb.tube((0.0, -2.4, h + 0.90), (0.0, -6.5, h + 1.12), 0.36, 0.27, sides=_q(hq, 8, 5), color="iron")
    mb.tube((0.0, -6.1, h + 1.10), (0.0, -6.65, h + 1.13), 0.42, 0.42, sides=_q(hq, 8, 5), color="brass")
    # Compact low timber wheelhouse & Cinder's berth aft.
    mb.box((0.0, 2.6, h + 0.95), (2.7, 3.0, 1.75), "wood_mid")
    mb.box((0.0, 1.05, h + 1.05), (1.6, 0.14, 0.56), "lamp")
    mb.box((0.0, 2.6, h + 1.92), (3.0, 3.3, 0.28), "iron", top_scale=0.84)
    # Red ward blanket corner draped on the aft rail.
    mb.box((1.4, 4.4, h + 0.45), (0.24, 1.1, 0.72), "wood_red")
    # Patched nimble canvas gasbag with brass belly bands.
    gasbag(mb, 0.0, 0.2, h + 5.2, 12.2, 1.85, _q(hq, 10, 6), _q(hq, 6, 4),
           lambda i, j: "rust" if (i == 2 and j == 2) else ("canvas_dark" if (i + j) % 3 == 0 else "canvas"), flat=0.88)
    gasbag_band(mb, 0.0, 0.2, h + 5.2, 12.2, 1.85, 0.40, _q(hq, 10, 6), "brass", flat=0.88)
    for sx in (-1, 1):
        rope(mb, (sx * 1.9, -2.0, h + 0.3), (sx * 1.2, -1.8, h + 4.1), 0.05, hq, "rope")
        rope(mb, (sx * 1.9, 2.8, h + 0.3), (sx * 1.2, 2.4, h + 4.1), 0.05, hq, "rope")
    for i, sgn in enumerate((-1, 1)):
        nacelle(mb, sgn * 2.75, 4.1, h * 0.62, 1.9, 0.58, hq, "S", root_x=sgn * 1.5, color="brass", index=i, pylon_color="iron")
    broadside(mb, [-1.8, 0.8], h * 0.72, lambda _y: half_w * 0.95, 0.85, 0.14, hq, color="iron")
    mb.socket("muzzle_F0", (0.0, -6.7, h + 1.13))
    mb.socket("siege_muzzle", (0.0, -6.7, h + 1.13))
    mb.socket("lift_core", (0.0, 0.4, h * 0.55))
    base_sockets(mb, half_w * 0.9, h, h + 5.2, 4.1, h + 2.8)


# ---- Shuttered Gun Deck (Dutiful, Act I Lowbell & Act II Refusal) --------------------------

def shuttered_gun_deck(mb, hq):
    """Dutiful's shuttered gun deck (exact gun_deck footprint: half_l=9.0, half_w=3.6, floor=0.5, ceil=3.1).
    Outer 4 ports bolted shut behind riveted steel shutters with narrow barrel slots; center port has
    steel guide rails around the opening so animated center SM_Prop_VaultShutter still works cleanly."""
    half_l, half_w, floor, ceil = 9.0, 3.6, 0.5, 3.1
    mb.box((0.0, 0.0, 0.0), (2 * half_l, 2 * half_w, 0.8), "wood_dark")
    mb.box((0.0, 0.0, floor - 0.03), (2 * half_l, 2 * half_w, 0.12), "wood_mid")
    # Back wall, low ceiling, and end walls.
    wall_h, wall_z = ceil - floor + 0.4, (floor + ceil) * 0.5
    mb.box((0.0, half_w + 0.2, wall_z), (2 * half_l + 0.8, 0.4, wall_h), "wood_dark")
    mb.box((0.0, 0.0, ceil + 0.15), (2 * half_l + 0.8, 2 * half_w + 0.8, 0.30), "wood_dark")
    for sgn in (-1, 1):
        mb.box((sgn * (half_l + 0.2), 0.0, wall_z), (0.4, 2 * half_w, wall_h), "wood_mid")
    # Low ceiling beams.
    beams = 6 if hq else 3
    for i in range(beams):
        bx = -half_l + (i + 0.5) * 2 * half_l / beams
        mb.box((bx, 0.0, ceil - 0.12), (0.28, 2 * half_w, 0.24), "wood_mid")
    # 5 Armada guns: outer 4 shuttered behind bolted steel plates; center port framed with rails!
    guns = 5
    for i in range(guns):
        x = -half_l + (i + 0.5) * 2 * half_l / guns
        mb.tube((x, half_w - 0.05, floor + 0.86), (x, half_w - 1.85, floor + 0.82), 0.15, 0.12, sides=_q(hq, 6, 4), color="iron")
        mb.box((x, half_w - 1.05, floor + 0.28), (0.76, 1.55, 0.42), "wood_mid")
        if i != 2:
            # Riveted steel shutter bolted shut over the gun port, with a narrow barrel slot.
            mb.box((x, half_w - 0.06, floor + 1.18), (1.15, 0.12, 1.05), "steel")
            mb.box((x, half_w - 0.13, floor + 0.88), (0.46, 0.06, 0.16), "abyss")
            if hq:
                for bx in (-0.42, 0.42):
                    for bz in (floor + 0.80, floor + 1.56):
                        mb.box((x + bx, half_w - 0.13, bz), (0.08, 0.05, 0.08), "iron")
        else:
            # Center opening (glowing dawn slot + steel side guide rails for animated shutter).
            mb.box((x, half_w + 0.02, floor + 1.18), (0.98, 0.06, 0.90), "wind")
            for sx in (-0.56, 0.56):
                mb.box((x + sx, half_w - 0.06, floor + 1.18), (0.12, 0.14, 1.15), "steel")
    # Brass speaking tube, bearing dial, and hanging deck lamps.
    mb.tube((0.95, half_w - 0.22, ceil), (0.95, half_w - 0.22, floor + 1.52), 0.08, 0.08, sides=5, color="brass")
    mb.box((0.95, half_w - 0.24, floor + 1.48), (0.24, 0.20, 0.22), "gold_dark")
    if hq:
        mb.box((-0.95, half_w - 0.08, floor + 1.65), (0.46, 0.08, 0.46), "brass")
        mb.box((-0.95, half_w - 0.13, floor + 1.65), (0.34, 0.04, 0.34), "enamel")
    for lx in ((-5.5, 0.0, 5.5) if hq else (-4.5, 4.5)):
        mb.tube((lx, 0.0, ceil - 0.24), (lx, 0.0, ceil - 0.72), 0.022, sides=3, color="iron")
        mb.box((lx, 0.0, ceil - 0.86), (0.22, 0.22, 0.26), "lamp")
    _combat_slots(mb, floor, spread=3.8, depth_step=0.8)
    mb.socket("ladder_up", (0.0, 3.0, floor))


# ---- Kettle Row Exterior (Act III) ----------------------------------------------------------

def kettle_row(mb, hq):
    """Kettle Row sky-dock exterior (matches scrap_deck: half_l=8.0, half_w=4.0, floor=0.6, open -Y).
    No Iron Maw hole: warm plank walkway, low market shack fronts behind y=+3.35, slanted canvas
    awnings, steaming cast-iron community kettle/brazier, mooring bollards, and string lanterns."""
    half_l, half_w, floor = 8.0, 4.0, 0.6
    # Solid weathered plank dock floor.
    mb.box((0.0, 0.0, 0.0), (2 * half_l, 2 * half_w, 1.0), "rust_dark")
    mb.box((0.0, 0.0, floor - 0.04), (2 * half_l, 2 * half_w, 0.12), "wood_mid")
    # Iron back rail & end mooring bollards.
    mb.box((0.0, half_w - 0.10, floor + 0.48), (2 * half_l, 0.18, 0.96), "iron")
    # Low patched market shack fronts tucked behind y=+3.35 (clear of all actors!).
    shacks = [(-5.4, 3.2, "rust", "canvas"), (-1.4, 3.0, "wood_mid", "wood_red"), (3.2, 3.2, "wood_dark", "canvas_dark")] if hq else [(-4.8, 3.4, "rust", "canvas"), (2.6, 3.4, "wood_mid", "wood_red")]
    for sx, sw, wcol, awcol in shacks:
        mb.box((sx, half_w + 0.20, floor + 1.35), (sw, 0.85, 2.7), wcol)
        mb.box((sx, half_w - 0.24, floor + 1.45), (sw * 0.48, 0.10, 0.65), "lamp")
        mb.plate([
            (sx - sw * 0.52, half_w - 0.18, floor + 2.25),
            (sx + sw * 0.52, half_w - 0.18, floor + 2.25),
            (sx + sw * 0.52, half_w - 1.05, floor + 1.88),
            (sx - sw * 0.52, half_w - 1.05, floor + 1.88),
        ], 0.05, awcol)
    # Steaming community kettle / brazier tucked at Blender (+6.8, +2.8).
    mb.box((6.8, 2.8, floor + 0.36), (1.05, 1.05, 0.72), "iron")
    mb.box((6.8, 2.28, floor + 0.28), (0.52, 0.08, 0.34), "ember")
    mb.tube((6.8, 2.8, floor + 0.72), (6.8, 2.8, floor + 1.24), 0.46, 0.40, sides=_q(hq, 7, 5), color="rust")
    # Mooring bollards & string lantern posts along outer edges.
    for lx in ((-6.8, -2.0, 2.0, 6.2) if hq else (-6.4, 5.6)):
        mb.tube((lx, half_w - 0.28, floor), (lx, half_w - 0.28, floor + 3.0), 0.09, 0.07, sides=4, color="wood_dark")
        mb.box((lx, half_w - 0.42, floor + 2.82), (0.24, 0.24, 0.28), "lamp")
    if hq:
        # Coal sacks tucked neatly at the -X corner.
        for cy in (-1.2, -0.4):
            mb.sphere((-7.1, cy, floor + 0.36), (0.42, 0.38, 0.40), 5, 3, "canvas_dark", smooth=False)
    _combat_slots(mb, floor, spread=2.9)


# ---- Soup Kitchen Interior (Bettany's, Act III) ---------------------------------------------

def soup_kitchen(mb, hq):
    """Bettany's warm Kettle Row soup kitchen (exact gun_deck footprint: half_l=9.2, half_w=3.9, floor=0.5, ceil=3.1).
    Long serving counter & two copper soup cauldrons tucked strictly behind y=+3.20 (clear of all actors)."""
    half_l, half_w, floor, ceil = 9.2, 3.9, 0.5, 3.1
    wall_h, wall_z = ceil - floor + 0.4, (floor + ceil) * 0.5
    mb.box((0.0, 0.0, 0.0), (2 * half_l, 2 * half_w, 0.8), "wood_dark")
    mb.box((0.0, 0.0, floor - 0.03), (2 * half_l, 2 * half_w, 0.12), "wood_mid")
    mb.box((0.0, half_w + 0.2, wall_z), (2 * half_l + 0.8, 0.4, wall_h), "wood_dark")
    mb.box((0.0, 0.0, ceil + 0.15), (2 * half_l + 0.8, 2 * half_w + 0.8, 0.30), "wood_dark")
    for sgn in (-1, 1):
        mb.box((sgn * (half_l + 0.2), 0.0, wall_z), (0.4, 2 * half_w, wall_h), "wood_mid")
    for i in range(5 if hq else 3):
        bx = -half_l + (i + 0.5) * 2 * half_l / (5 if hq else 3)
        mb.box((bx, 0.0, ceil - 0.12), (0.28, 2 * half_w, 0.24), "wood_mid")
    # Long timber serving counter tucked against back wall (y = 3.25 .. 3.85).
    mb.box((0.0, half_w - 0.38, floor + 0.46), (11.6, 0.72, 0.92), "wood_mid")
    mb.box((0.0, half_w - 0.38, floor + 0.95), (12.0, 0.82, 0.10), "wood_deck")
    # Two copper soup cauldrons over glowing hearth openings at x = -2.6 and +2.6.
    for cx in (-2.6, 2.6):
        mb.box((cx, half_w - 0.76, floor + 0.34), (0.65, 0.06, 0.42), "ember")
        mb.tube((cx, half_w - 0.38, floor + 0.98), (cx, half_w - 0.38, floor + 1.50), 0.46, 0.42, sides=_q(hq, 7, 5), color="rust")
    # Stacked white soup bowls on the counter.
    for bx in ((-0.8, 0.0, 0.8, 4.4) if hq else (0.0,)):
        mb.box((bx, half_w - 0.38, floor + 1.12), (0.40, 0.40, 0.24), "enamel")
    # Chalkboard menu frame & back-wall shelf with hanging pots.
    mb.box((0.0, half_w - 0.06, floor + 1.98), (2.4, 0.08, 0.82), "cloth_black")
    mb.box((0.0, half_w - 0.04, floor + 1.98), (2.6, 0.06, 0.96), "wood_light")
    if hq:
        for px in (-5.0, -4.0, 4.2, 5.2):
            mb.box((px, half_w - 0.10, floor + 1.92), (0.42, 0.12, 0.42), "iron")
    # Warm hanging kitchen lanterns & amber door on -X end wall.
    for lx in ((-5.0, 0.0, 5.0) if hq else (-4.2, 4.2)):
        mb.tube((lx, 0.4, ceil - 0.24), (lx, 0.4, ceil - 0.72), 0.022, sides=3, color="iron")
        mb.box((lx, 0.4, ceil - 0.86), (0.24, 0.24, 0.28), "lamp")
    mb.box((-half_l + 0.16, 1.0, floor + 1.10), (0.24, 1.45, 2.2), "wood_dark")
    mb.box((-half_l + 0.24, 1.0, floor + 1.06), (0.12, 1.12, 1.96), "amber")
    _combat_slots(mb, floor, spread=3.8, depth_step=0.8)
    mb.socket("ladder_up", (0.0, 3.0, floor))


# ---- Scrap Tavern Interior (Act III) --------------------------------------------------------

def scrap_tavern(mb, hq):
    """Cozy dark Scrap-Winds barge tavern (exact gun_deck footprint: half_l=9.2, half_w=3.9, floor=0.5, ceil=3.1).
    Wooden bar counter, glowing amber/green bottles, ale barrels, and warm brass tavern lamps."""
    half_l, half_w, floor, ceil = 9.2, 3.9, 0.5, 3.1
    wall_h, wall_z = ceil - floor + 0.4, (floor + ceil) * 0.5
    mb.box((0.0, 0.0, 0.0), (2 * half_l, 2 * half_w, 0.8), "wood_dark")
    mb.box((0.0, 0.0, floor - 0.03), (2 * half_l, 2 * half_w, 0.12), "wood_mid")
    mb.box((0.0, half_w + 0.2, wall_z), (2 * half_l + 0.8, 0.4, wall_h), "wood_dark")
    mb.box((0.0, 0.0, ceil + 0.15), (2 * half_l + 0.8, 2 * half_w + 0.8, 0.30), "wood_dark")
    for sgn in (-1, 1):
        mb.box((sgn * (half_l + 0.2), 0.0, wall_z), (0.4, 2 * half_w, wall_h), "wood_dark")
    for i in range(5 if hq else 3):
        bx = -half_l + (i + 0.5) * 2 * half_l / (5 if hq else 3)
        mb.box((bx, 0.0, ceil - 0.12), (0.28, 2 * half_w, 0.24), "wood_mid")
    # Wooden bar counter tucked tightly along back wall.
    mb.box((0.0, half_w - 0.38, floor + 0.50), (9.6, 0.72, 1.00), "wood_dark")
    mb.box((0.0, half_w - 0.38, floor + 1.04), (10.0, 0.84, 0.10), "wood_light")
    # Back-bar shelves with glowing amber/green bottles.
    for sz in (floor + 1.55, floor + 2.08):
        mb.box((0.0, half_w - 0.14, sz), (7.6, 0.26, 0.08), "wood_mid")
    bottles = [(-2.6, "amber"), (-1.4, "glass"), (-0.2, "amber"), (1.0, "glass"), (2.2, "amber"), (3.1, "glass")] if hq else [(-2.0, "amber"), (0.0, "glass"), (2.0, "amber")]
    for bx, col in bottles:
        mb.box((bx, half_w - 0.16, floor + 1.78), (0.22, 0.22, 0.38), col)
    # Stacked ale barrels flanking the bar.
    for sx in (-6.6, -5.6, 5.6, 6.6) if hq else (-6.2, 6.2):
        mb.tube((sx, half_w - 0.55, floor), (sx, half_w - 0.55, floor + 0.96), 0.38, 0.36, sides=_q(hq, 7, 5), color="wood_mid")
        mb.tube((sx, half_w - 0.55, floor + 0.20), (sx, half_w - 0.55, floor + 0.28), 0.40, 0.40, sides=_q(hq, 7, 5), color="iron")
    # Hanging brass tavern lamps.
    for lx in ((-5.2, 0.0, 5.2) if hq else (-4.2, 4.2)):
        mb.tube((lx, 0.4, ceil - 0.24), (lx, 0.4, ceil - 0.72), 0.022, sides=3, color="iron")
        mb.box((lx, 0.4, ceil - 0.86), (0.26, 0.26, 0.28), "lamp")
    _combat_slots(mb, floor, spread=3.8, depth_step=0.8)
    mb.socket("ladder_up", (0.0, 3.0, floor))


# ---- Workshop Interior (Maren's & Hospital Workshop, Act III & Epilogue) --------------------

def workshop(mb, hq):
    """Maren's & the hospital's workshop interior (exact gun_deck footprint: half_l=9.2, half_w=3.9, floor=0.5, ceil=3.1).
    Riveted iron/timber walls, heavy back-wall workbench with blueprints & brass gears, glowing forge hearth."""
    half_l, half_w, floor, ceil = 9.2, 3.9, 0.5, 3.1
    wall_h, wall_z = ceil - floor + 0.4, (floor + ceil) * 0.5
    mb.box((0.0, 0.0, 0.0), (2 * half_l, 2 * half_w, 0.8), "iron")
    mb.box((0.0, 0.0, floor - 0.03), (2 * half_l, 2 * half_w, 0.12), "wood_dark")
    mb.box((0.0, half_w + 0.2, wall_z), (2 * half_l + 0.8, 0.4, wall_h), "steel")
    mb.box((0.0, 0.0, ceil + 0.15), (2 * half_l + 0.8, 2 * half_w + 0.8, 0.30), "iron")
    for sgn in (-1, 1):
        mb.box((sgn * (half_l + 0.2), 0.0, wall_z), (0.4, 2 * half_w, wall_h), "wood_dark")
    for i in range(5 if hq else 3):
        bx = -half_l + (i + 0.5) * 2 * half_l / (5 if hq else 3)
        mb.box((bx, 0.0, ceil - 0.12), (0.28, 2 * half_w, 0.24), "iron_light")
    # Heavy timber workbench tucked along back wall (y = 3.25 .. 3.85).
    mb.box((-0.8, half_w - 0.40, floor + 0.44), (10.4, 0.78, 0.88), "wood_dark")
    mb.box((-0.8, half_w - 0.40, floor + 0.92), (10.8, 0.88, 0.10), "wood_mid")
    # Rolled parchment blueprints & brass gears on the bench.
    mb.box((-3.2, half_w - 0.40, floor + 1.00), (1.7, 0.62, 0.06), "parchment")
    mb.tube((0.6, half_w - 0.38, floor + 1.00), (0.6, half_w - 0.38, floor + 1.12), 0.32, 0.32, sides=_q(hq, 8, 5), color="brass")
    if hq:
        mb.box((2.4, half_w - 0.42, floor + 1.10), (0.72, 0.44, 0.28), "iron_light")
    # Pegboard tool rack along back wall.
    mb.box((-0.8, half_w - 0.06, floor + 1.78), (6.4, 0.08, 0.92), "wood_mid")
    for tx in ((-3.0, -1.6, -0.2, 1.2) if hq else (-2.0, 0.6)):
        mb.box((tx, half_w - 0.12, floor + 1.78), (0.14, 0.06, 0.62), "iron_light")
    # Glowing forge / brazing hearth tucked at Blender (+8.0, +2.5).
    mb.box((8.0, 2.5, floor + 0.48), (1.25, 1.10, 0.96), "iron")
    mb.box((7.36, 2.5, floor + 0.40), (0.08, 0.64, 0.44), "ember")
    mb.tube((8.2, 2.7, floor + 0.96), (8.2, 2.7, ceil), 0.22, 0.20, sides=5, color="iron")
    # Overhead work lamps.
    for lx in ((-5.0, 0.0, 5.0) if hq else (-4.2, 4.2)):
        mb.tube((lx, 0.4, ceil - 0.24), (lx, 0.4, ceil - 0.72), 0.022, sides=3, color="iron")
        mb.box((lx, 0.4, ceil - 0.86), (0.28, 0.28, 0.24), "lamp")
    _combat_slots(mb, floor, spread=3.8, depth_step=0.8)
    mb.socket("ladder_up", (0.0, 3.0, floor))


# ---- Exports read by catalog.py -------------------------------------------------------------

ROOK_SHIPS = {
    "SM_Ship_KindlyIda": kindly_ida,
    "SM_Ship_KindlyIdaHospital": kindly_ida_hospital,
    "SM_Ship_ReliefBarge": relief_barge,
    "SM_Ship_SecondHelping": second_helping,
}

ROOK_PLACES = {
    "SM_Env_HospitalWard": hospital_ward,
    "SM_Env_Lowbell": lowbell,
    "SM_Env_ShutteredGunDeck": shuttered_gun_deck,
    "SM_Env_KettleRow": kettle_row,
    "SM_Env_SoupKitchen": soup_kitchen,
    "SM_Env_ScrapTavern": scrap_tavern,
    "SM_Env_Workshop": workshop,
}

ROOK_FACTIONS = {
    "SM_Ship_KindlyIda": "Scrap",
    "SM_Ship_KindlyIdaHospital": "Scrap",
    "SM_Ship_ReliefBarge": "Scrap",
    "SM_Ship_SecondHelping": "Scrap",
    "SM_Env_HospitalWard": "Scrap",
    "SM_Env_Lowbell": "Crimson",
    "SM_Env_ShutteredGunDeck": "Gilded",
    "SM_Env_KettleRow": "Scrap",
    "SM_Env_SoupKitchen": "Scrap",
    "SM_Env_ScrapTavern": "Scrap",
    "SM_Env_Workshop": "Scrap",
}
