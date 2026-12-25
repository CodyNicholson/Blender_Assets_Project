"""Props, ships, and environments for Sable's campaign, "Twelve Silvers".

Conventions: Z up, metres, -Y is front (ship bows face -Y; environments keep -Y open for the
camera). Uses only existing swatches in palette.py and closes every loft/tube cleanly so glTF
normal recalculation never flips faces.
"""
import math

from mathutils import Matrix, Vector

from story_env import _combat_slots
from story_ships import _q, base_sockets, broadside, cosine_ts, gasbag, gasbag_band, nacelle, rope, shell

TAU = 2 * math.pi


def _closed_prism_y(mb, x, y0, y1, z, r, sides, color):
    """Closed cylinder/prism aligned along the Y axis."""
    mb.tube((x, y0, z), (x, y1, z), r, r, sides=sides, color=color)


def _rolled_scroll(mb, hq):
    """Internal helper for silk_contract."""
    sides = _q(hq, 12, 7)
    length = 0.56
    r = 0.055
    # Main rolled black-silk cylinder resting on a slight diagonal across X.
    with mb.xf(Matrix.Translation((0.0, 0.02, r + 0.008)) @ Matrix.Rotation(math.radians(10), 4, "Z")):
        mb.tube((-length / 2, 0.0, 0.0), (length / 2, 0.0, 0.0), r, r, sides=sides, color="cloth_black")
        # Inner silk spiral ends so both ends read as rolled fabric, not solid logs.
        for sign in (-1, 1):
            x0 = sign * (length / 2 - 0.004)
            x1 = sign * (length / 2 + 0.012)
            mb.tube((x0, 0.0, 0.0), (x1, 0.0, 0.0), r * 0.62, r * 0.58, sides=_q(hq, 8, 5), color="abyss")
            if hq:
                mb.tube((x0, 0.0, 0.0), (x1 + sign * 0.006, 0.0, 0.0), r * 0.28, r * 0.25, sides=6, color="velvet")
        # Narrow binding band around the center.
        band_r = r + 0.008
        mb.tube((-0.042, 0.0, 0.0), (0.042, 0.0, 0.0), band_r, band_r, sides=sides, color="velvet")
        # Uncurled front flap extending toward -Y, resting cleanly on Z=0.
        flap_w = 0.44
        mb.plate(
            [(-flap_w / 2, -r * 0.7, -r * 0.8), (flap_w / 2, -r * 0.7, -r * 0.8),
             (flap_w / 2 * 0.96, -0.22, -r * 0.95), (-flap_w / 2 * 0.96, -0.22, -r * 0.95)],
            0.014, "cloth_black",
        )
        # Subtle crimson trim along the uncurled edge in HQ.
        if hq:
            mb.box((0.0, -0.205, -r * 0.92), (flap_w * 0.95, 0.022, 0.018), "velvet")
        # Crimson wax seal stamped on the front-top seam.
        seal_pos = (0.0, -r * 0.95, -0.008)
        with mb.xf(Matrix.Translation(seal_pos) @ Matrix.Rotation(math.radians(52), 4, "X")):
            mb.lathe([(0.0, 0.0), (0.048, 0.0), (0.046, 0.018), (0.0, 0.02)], _q(hq, 10, 6), "gem_red", smooth=False)
            if hq:
                mb.lathe([(0.0, 0.019), (0.028, 0.019), (0.024, 0.027), (0.0, 0.027)], 8, "faction_c", smooth=False)
        # Two short velvet ribbon tails peeking beneath the seal toward -Y.
        for sgn, ang in ((-1, -0.28), (1, 0.34)):
            with mb.xf(Matrix.Translation((sgn * 0.022, -r - 0.01, -r * 0.78)) @ Matrix.Rotation(ang, 4, "Z")):
                mb.plate([(-0.014, 0.0, 0.0), (0.014, 0.0, 0.0), (0.012, -0.11, -0.004), (-0.012, -0.11, -0.004)], 0.01, "velvet")


def silk_contract(mb, hq):
    """Rolled black-silk Syndicate contract scroll with crimson wax seal and ribbon tails."""
    _rolled_scroll(mb, hq)
    mb.socket("grip", (0.0, 0.0, 0.0))


def twelve_silvers(mb, hq):
    """Dark folded cloth square holding two neat rows of six tarnished silver coins."""
    # Folded dark cloth square slightly thicker than a paper sheet so edges read clearly.
    cw, cd, ch = 0.56, 0.32, 0.024
    mb.box((0.0, 0.0, ch / 2), (cw, cd, ch), "cloth_black")
    if hq:
        # Subtle folded border bevel/trim frame.
        mb.box((0.0, 0.0, ch + 0.004), (cw * 0.94, cd * 0.9, 0.008), "leather_dark")
        # Stitched corner accents.
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box((sx * (cw * 0.44), sy * (cd * 0.41), ch + 0.007), (0.036, 0.036, 0.008), "velvet")
    # Two neat rows of six silver coins (12 total).
    coin_top_base = ch + (0.008 if hq else 0.0)
    coin_r = 0.033
    coin_h = 0.014
    coin_sides = _q(hq, 8, 5)
    xs = [-0.20, -0.12, -0.04, 0.04, 0.12, 0.20]
    ys = [-0.068, 0.068]
    for ri, y in enumerate(ys):
        for ci, x in enumerate(xs):
            # Very slight rotation/height offset on one coin in HQ so it looks hand-placed.
            z0 = coin_top_base
            mb.tube((x, y, z0), (x, y, z0 + coin_h), coin_r, coin_r * 0.96, sides=coin_sides, color="silver")
            if hq and (ri == 0 and ci == 5):
                # Subtle brass glint mark on the twelfth coin.
                mb.tube((x, y, z0 + coin_h), (x, y, z0 + coin_h + 0.005), coin_r * 0.55, coin_r * 0.5, sides=6, color="iron_light")
    mb.socket("grip", (0.0, 0.0, 0.0))


def silk_brazier(mb, hq):
    """Squat cast-iron and brass cellar stove with glowing ember firebox facing -Y."""
    sides = _q(hq, 10, 6)
    # Four stubby iron feet grounded at Z=0.
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx, fy = sx * 0.28, sy * 0.25
            mb.tube((fx, fy, 0.0), (fx * 0.85, fy * 0.85, 0.16), 0.055, 0.07, sides=_q(hq, 6, 4), color="iron")
    # Rounded squat iron stove body.
    profile = _q(hq,
        [(0.28, 0.14), (0.39, 0.24), (0.42, 0.48), (0.40, 0.72), (0.28, 0.86), (0.16, 0.92)],
        [(0.30, 0.14), (0.42, 0.46), (0.36, 0.78), (0.17, 0.92)],
    )
    mb.lathe(profile, sides, "iron", smooth=hq)
    # Brass collar bands around base and shoulder.
    for z_b, r_b, h_b in ((0.21, 0.405, 0.05), (0.76, 0.37, 0.055)):
        mb.tube((0.0, 0.0, z_b - h_b / 2), (0.0, 0.0, z_b + h_b / 2), r_b, r_b, sides=sides, color="brass")
    # Front firebox frame and glowing ember bed facing -Y.
    mb.box((0.0, -0.36, 0.48), (0.44, 0.14, 0.34), "brass")
    mb.box((0.0, -0.405, 0.48), (0.34, 0.08, 0.24), "ember")
    # Dark ash shelf lip beneath the firebox.
    mb.box((0.0, -0.44, 0.30), (0.48, 0.16, 0.045), "iron_light")
    if hq:
        # Iron grate bars across the glowing ember opening.
        for gx in (-0.10, -0.033, 0.033, 0.10):
            mb.box((gx, -0.448, 0.48), (0.022, 0.025, 0.25), "iron")
        mb.box((0.0, -0.452, 0.48), (0.35, 0.02, 0.022), "iron")
    # Chimney stub with soot collar and rain cap.
    mb.tube((0.0, 0.0, 0.90), (0.0, 0.0, 1.24), 0.12, 0.11, sides=_q(hq, 8, 5), color="iron")
    mb.tube((0.0, 0.0, 1.21), (0.0, 0.0, 1.28), 0.135, 0.135, sides=_q(hq, 8, 5), color="cloth_black")
    if hq:
        for sx in (-1, 1):
            mb.tube((sx * 0.09, 0.0, 1.25), (sx * 0.11, 0.0, 1.38), 0.015, 0.015, sides=4, color="iron")
        mb.tube((0.0, 0.0, 1.38), (0.0, 0.0, 1.44), 0.17, 0.04, sides=8, color="brass")
    mb.socket("ember_core", (0.0, -0.42, 0.48))


# ---- Ships ----------------------------------------------------------------------------------

def _moth_width(t):
    half = 1.65
    if t < 0.38:
        return half * max(0.06, math.sin(math.pi / 2 * t / 0.38) ** 0.72)
    return half * (1.0 - 0.56 * ((t - 0.38) / 0.62) ** 1.6)


def silk_moth(mb, hq):
    """Compact matte-black stealth Syndicate courier skiff with swept moth-wing side vanes."""
    length = 11.2
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 14, 6)):
        y = -half + t * length
        w = _moth_width(t)
        bow = max(0.0, 1.0 - t / 0.34) ** 2
        stern = max(0.0, (t - 0.66) / 0.34) ** 2
        keel = 0.25 + 1.45 * bow + 0.4 * stern
        deck = 1.85 + 0.9 * bow + 0.25 * stern
        stations.append((y, w, keel, deck))

    def hull_paint(i, row):
        if row == 0:
            return "abyss"
        if row == _q(hq, 4, 2):
            return "faction_c" if i % 3 == 1 else "storm_dark"
        return "cloth_black"

    shell(mb, stations, _q(hq, 5, 3), lambda r: "cloth_black", power=0.68, tumble=0.12, deck_color="wood_dark", cell_paint=hull_paint)

    # Sharp stealth bowsprit beak and dark prow trim.
    mb.tube((0.0, -4.4, 2.0), (0.0, -6.9, 2.75), 0.14, 0.04, sides=_q(hq, 6, 4), color="iron")
    if hq:
        mb.box((0.0, -4.9, 2.15), (0.65, 1.35, 0.22), "storm_dark")

    # Low compact helm cabin with dark-slit lantern glow.
    mb.box((0.0, 1.8, 2.45), (1.75, 2.45, 0.95), "storm_dark")
    mb.box((0.0, 1.8, 2.98), (1.92, 2.65, 0.16), "iron")
    # Slit bridge visor facing -Y.
    mb.box((0.0, 0.56, 2.62), (1.15, 0.12, 0.18), "lamp")
    # Gunwale trim rails.
    for sign in (-1, 1):
        pts = [(sign * _moth_width(t) * 0.95, -half + t * length, 2.18 + 0.55 * max(0.0, 1.0 - t / 0.34) ** 2)
               for t in (0.14, 0.42, 0.72, 0.92)]
        mb.path(pts, [0.055] * len(pts), 3, "iron")

    # Low-profile matte-black lift envelope directly overhead.
    env_z = 5.45
    env_len = 10.6
    env_r = 1.65
    gasbag(mb, 0.0, 0.15, env_z, env_len, env_r, _q(hq, 14, 8), _q(hq, 10, 5), lambda i, j: "abyss" if (i == 0 or i == _q(hq, 9, 4)) else ("storm_dark" if j % 2 else "cloth_black"), flat=0.72)
    for s in _q(hq, (0.24, 0.50, 0.76), (0.3, 0.7)):
        gasbag_band(mb, 0.0, 0.15, env_z, env_len, env_r, s, _q(hq, 14, 8), "iron", flat=0.72)
    # Brass nose cone fitting on envelope front.
    mb.tube((0.0, -5.05, env_z), (0.0, -5.5, env_z), 0.24, 0.06, sides=_q(hq, 6, 4), color="brass")

    # Rigging struts linking hull to envelope (top ends tucked inside the gasbag hull at every station).
    for sign in (-1, 1):
        for y in (-2.0, 0.6, 2.8):
            x_h = sign * _moth_width((y + half) / length) * 0.85
            rope(mb, (x_h, y, 2.05), (sign * 0.78, y, env_z - 0.25), 0.065, hq, "iron")

    # Swept, clipped dark moth-wing side vanes projecting at +-X (signature silhouette).
    for sign in (-1, 1):
        mb.plate(
            [(sign * 1.45, -1.5, 2.05), (sign * 4.85, 0.6, 2.65),
             (sign * 4.45, 2.65, 2.55), (sign * 1.3, 2.25, 1.95)],
            0.10, "cloth_black",
        )
        # Iron leading spar along each swept moth wing.
        mb.tube((sign * 1.4, -1.55, 2.08), (sign * 4.9, 0.6, 2.68), 0.09, 0.045, sides=_q(hq, 5, 3), color="iron")
        if hq:
            # Crimson edge mark near wingtip.
            mb.plate(
                [(sign * 3.85, 0.1, 2.54), (sign * 4.88, 0.62, 2.67),
                 (sign * 4.5, 2.62, 2.57), (sign * 3.55, 2.48, 2.44)],
                0.125, "faction_c",
            )
        # Clipped tailplanes off the stern of the gasbag.
        mb.plate(
            [(sign * 0.75, 2.9, env_z), (sign * 2.55, 4.95, env_z + 0.12),
             (sign * 2.1, 5.4, env_z + 0.08), (sign * 0.55, 4.9, env_z)],
            0.08, "storm_dark",
        )

    # Dorsal rudder fin at the tail of the gasbag.
    mb.plate([(0.0, 2.75, env_z + 0.65), (0.0, 5.05, env_z + 2.05), (0.0, 5.35, env_z + 0.1)], 0.08, "cloth_black")

    # Twin compact stern shrouded engines.
    for idx, sign in enumerate((1, -1)):
        nacelle(mb, sign * 2.25, 3.35, 1.85, 1.35, 0.44, hq, "L" if sign > 0 else "R", root_x=sign * 1.05, color="iron", index=idx, pylon_color="iron")

    # Broadside ports (sockets always published in HQ and LQ).
    half_at = lambda y: _moth_width((y + half) / length)
    broadside(mb, (-1.2, 0.8), 1.65, half_at, 0.52, 0.11, hq, draw=True, carriage="iron", color="iron_light", lean=True)

    base_sockets(mb, 1.65, 2.05, env_z, 2.6, 3.2)


def _loom_width(t):
    half = 3.15
    if t < 0.25:
        return half * max(0.08, math.sin(math.pi / 2 * t / 0.25) ** 0.62)
    if t > 0.78:
        return half * (1.0 - 0.34 * ((t - 0.78) / 0.22) ** 1.7)
    return half


def the_loom(mb, hq):
    """Master Veren's wide flat dark vault-barge with lit dormitory portholes and hanging silk racks."""
    length = 17.2
    half = length / 2
    stations = []
    for t in cosine_ts(_q(hq, 14, 6)):
        y = -half + t * length
        w = _loom_width(t)
        bow = max(0.0, 1.0 - t / 0.24) ** 2
        stern = max(0.0, (t - 0.80) / 0.20) ** 2
        keel = 0.2 + 1.0 * bow + 0.5 * stern
        deck = 2.65 + 0.45 * bow + 0.3 * stern
        stations.append((y, w, keel, deck))

    def hull_paint(i, row):
        if row == 0:
            return "abyss"
        if row == _q(hq, 4, 2):
            return "brass" if i % 4 == 0 else "iron"
        return "storm_dark" if (i + row) % 2 else "cloth_black"

    shell(mb, stations, _q(hq, 5, 3), lambda r: "iron", power=0.52, tumble=0.05, deck_color="wood_dark", cell_paint=hull_paint)

    # Heavy brass rubbing strakes along both flanks.
    for sign in (-1, 1):
        pts = [(sign * _loom_width(t) * 1.01, -half + t * length, 2.35) for t in (0.12, 0.32, 0.68, 0.88)]
        mb.path(pts, [0.095] * len(pts), 4, "brass")

    # Long low armored dormitory / vault cabin aft-to-midships.
    cab_y0, cab_y1 = -1.6, 5.8
    cab_cy = (cab_y0 + cab_y1) / 2
    cab_len = cab_y1 - cab_y0
    cab_w = 4.65
    mb.box((0.0, cab_cy, 3.65), (cab_w, cab_len, 2.05), "iron")
    mb.box((0.0, cab_cy, 4.78), (cab_w + 0.32, cab_len + 0.3, 0.26), "storm_dark")
    if hq:
        # Raised roof hatch ridge along the vault cabin.
        mb.box((0.0, cab_cy, 5.02), (2.2, cab_len * 0.8, 0.24), "cloth_black")

    # Row of warm-lit dormitory portholes along both flanks.
    porthole_ys = _q(hq, (-0.4, 1.0, 2.4, 3.8, 5.0), (0.0, 2.4, 4.8))
    for sign in (-1, 1):
        px = sign * (cab_w / 2 + 0.03)
        for py in porthole_ys:
            if hq:
                mb.box((px, py, 3.68), (0.10, 0.66, 0.56), "brass")
            mb.box((px + sign * 0.03, py, 3.68), (0.08, 0.48, 0.38), "lamp")

    # Forward wheelhouse turret on the bow deck.
    mb.box((0.0, -4.6, 3.35), (2.6, 2.3, 1.25), "storm_dark")
    mb.box((0.0, -5.77, 3.55), (1.7, 0.12, 0.28), "lamp")

    # Signature Loom motif: gantry drying racks draped with black and crimson silk strips.
    for rx in (-2.05, 2.05):
        y_a, y_b = -3.8, -1.8
        # Two iron posts and crossbar per rack.
        for ry in (y_a, y_b):
            mb.tube((rx, ry, 2.65), (rx, ry, 5.45), 0.09, 0.08, sides=_q(hq, 5, 3), color="iron")
        mb.tube((rx, y_a - 0.15, 5.38), (rx, y_b + 0.15, 5.38), 0.08, 0.08, sides=_q(hq, 5, 3), color="brass")
        # Hanging silk strips draped from each crossbar.
        strip_ys = _q(hq, (-3.45, -2.8, -2.15), (-3.2, -2.35))
        for si, sy in enumerate(strip_ys):
            swatch = "velvet" if si % 2 else "cloth_black"
            drop = 2.05 if si % 2 else 2.25
            mb.plate([(rx - 0.05, sy - 0.22, 5.34), (rx - 0.05, sy + 0.22, 5.34),
                      (rx + 0.08, sy + 0.24, 5.34 - drop), (rx + 0.08, sy - 0.22, 5.34 - drop)],
                     0.07, swatch)

    # Wide, flat-squashed shrouded black lift envelope overhead.
    env_z = 8.45
    env_len = 16.4
    env_r = 3.65
    gasbag(mb, 0.0, 0.4, env_z, env_len, env_r, _q(hq, 16, 8), _q(hq, 10, 5),
           lambda i, j: "abyss" if (i == 0 or i == _q(hq, 9, 4)) else ("cloth_black" if j % 2 else "storm_dark"),
           flat=0.56)
    for s in _q(hq, (0.20, 0.40, 0.60, 0.80), (0.30, 0.70)):
        gasbag_band(mb, 0.0, 0.4, env_z, env_len, env_r, s, _q(hq, 16, 8), "iron", flat=0.56)
    mb.tube((0.0, -7.75, env_z), (0.0, -8.35, env_z), 0.36, 0.12, sides=_q(hq, 6, 4), color="brass")

    # Heavy vertical/angled suspension struts anchored well inside the flat envelope.
    for sign in (-1, 1):
        for y in (-3.2, 0.5, 4.4):
            rope(mb, (sign * 2.55, y, 4.6 if y > -1.8 else 2.65), (sign * 1.95, y, env_z - 0.55), 0.11, hq, "iron")

    # Heavy aft tail fins.
    for sign in (-1, 1):
        mb.plate([(sign * 1.4, 4.6, env_z), (sign * 4.35, 7.6, env_z + 0.1),
                  (sign * 3.8, 8.2, env_z + 0.05), (sign * 0.9, 7.6, env_z)], 0.12, "iron")
    mb.plate([(0.0, 4.6, env_z + 1.0), (0.0, 8.0, env_z + 2.95), (0.0, 8.3, env_z + 0.2)], 0.12, "cloth_black")

    # Twin heavy shrouded stern engines.
    for idx, sign in enumerate((1, -1)):
        nacelle(mb, sign * 3.45, 5.65, 2.35, 2.0, 0.68, hq, "L" if sign > 0 else "R", root_x=sign * 2.2, color="iron", index=idx, pylon_color="brass")

    # Broadside battery (sockets always published in HQ and LQ).
    half_at = lambda y: _loom_width((y + half) / length)
    broadside(mb, (-2.8, 0.4, 3.6), 2.15, half_at, 0.68, 0.14, hq, draw=True, carriage="iron", color="iron_light", lean=True)

    base_sockets(mb, 3.1, 2.8, env_z, 3.2, 5.2)


# ---- Environments ---------------------------------------------------------------------------

def _keg(mb, x, y, z0, r, h, hq):
    sides = _q(hq, 8, 4)
    mb.lathe([(r * 0.84, z0), (r, z0 + h * 0.5), (r * 0.84, z0 + h)], sides, "wood_dark", smooth=False)
    if hq:
        for f in (0.2, 0.8):
            zb = z0 + h * f
            mb.tube((x, y, zb - 0.04), (x, y, zb + 0.04), r * 0.98, r * 0.98, sides=sides, color="iron")


def the_cellar(mb, hq):
    """Damp vaulted slate-stone cellar combat arena. -Y is completely open for the camera."""
    floor = 0.0
    # Wide flagstone floor covering all combat slots with comfortable margin.
    mb.box((0.0, 0.0, -0.25), (16.8, 10.2, 0.5), "rock_dark")
    if hq:
        # Subtle varied slate pavers along the central lane.
        pavers = [(-5.4, -1.6), (-1.8, -1.8), (2.2, -1.4), (5.5, -1.8),
                  (-4.0, 1.4), (0.0, 1.2), (3.8, 1.6), (-6.2, 2.0)]
        for i, (px, py) in enumerate(pavers):
            mb.box((px, py, 0.012), (2.6, 1.9, 0.025), "storm_dark" if i % 2 else "rock")

    # Back vaulted stone wall at +Y.
    mb.box((0.0, 4.7, 2.75), (16.8, 0.75, 5.5), "rock_dark")
    # Recessed vault pilasters along the back wall.
    for px in (-6.8, -3.4, 0.0, 3.4, 6.8):
        mb.box((px, 4.22, 2.75), (0.68, 0.45, 5.5), "rock")
        if hq:
            mb.box((px, 4.02, 0.3), (0.82, 0.52, 0.6), "storm_dark")
    # Short flanking side wing walls tapering toward -Y (kept clear of camera sightline).
    for sign in (-1, 1):
        mb.box((sign * 8.1, 2.35, 2.15), (0.65, 5.2, 4.3), "rock_dark")
        mb.box((sign * 8.1, -0.95, 1.05), (0.65, 1.8, 2.1), "rock")
    # High dark timber ceiling beams framing the back vault.
    for by in (3.1, 4.15):
        mb.box((0.0, by, 5.3), (16.4, 0.42, 0.45), "wood_dark")

    # Back-left dressing: wooden shelves stacked with rolled dark & crimson silk bolts.
    mb.box((-4.9, 3.72, 1.35), (3.1, 0.72, 0.14), "wood_dark")
    mb.box((-4.9, 3.72, 2.35), (3.1, 0.72, 0.14), "wood_dark")
    for px in (-6.35, -3.45):
        mb.box((px, 3.72, 1.3), (0.18, 0.74, 2.6), "wood_dark")
    for bi, (bx, bz, sw) in enumerate((
        (-5.75, 1.62, "cloth_black"), (-5.05, 1.62, "velvet"), (-4.25, 1.62, "cloth_black"),
        (-5.45, 2.62, "velvet"), (-4.55, 2.62, "storm_dark"),
    )):
        mb.tube((bx, 3.42, bz), (bx, 4.02, bz), 0.22, 0.22, sides=_q(hq, 7, 4), color=sw)

    # Back-center dressing: Veren's narrow tea table, two pale enamel teacups, and brass stove.
    mb.box((-0.65, 3.55, 0.86), (1.95, 0.72, 0.1), "wood_mid")
    if hq:
        for lx in (-1.45, 0.15):
            for ly in (3.28, 3.82):
                mb.box((lx, ly, 0.42), (0.1, 0.1, 0.84), "wood_dark")
    else:
        for lx in (-1.45, 0.15):
            mb.box((lx, 3.55, 0.42), (0.12, 0.62, 0.84), "wood_dark")
    for cx in (-1.05, -0.35):
        mb.tube((cx, 3.52, 0.91), (cx, 3.52, 1.09), 0.085, 0.105, sides=_q(hq, 6, 4), color="enamel")
    # Compact glowing cellar stove beside the table.
    mb.tube((1.15, 3.62, 0.0), (1.15, 3.62, 1.05), 0.42, 0.38, sides=_q(hq, 7, 4), color="iron")
    mb.box((1.15, 3.22, 0.45), (0.36, 0.14, 0.28), "ember")
    mb.tube((1.15, 3.62, 1.05), (1.15, 3.62, 4.9), 0.12, 0.11, sides=_q(hq, 5, 3), color="iron")
    if hq:
        mb.tube((1.15, 3.62, 0.86), (1.15, 3.62, 0.94), 0.42, 0.42, sides=7, color="brass")
    # Hanging brass lantern above the tea table casting warm amber light.
    mb.tube((-0.65, 3.45, 5.15), (-0.65, 3.45, 3.35), 0.03, 0.03, sides=_q(hq, 4, 3), color="iron")
    mb.tube((-0.65, 3.45, 3.0), (-0.65, 3.45, 3.36), 0.18, 0.14, sides=_q(hq, 6, 4), color="lamp")
    if hq:
        mb.tube((-0.65, 3.45, 3.36), (-0.65, 3.45, 3.48), 0.24, 0.08, sides=6, color="brass")

    # Back-right dressing: iron-banded kegs, slung canvas hammock tied to wall posts, and stairwell steps.
    for kx, ky in ((2.9, 3.55), (3.75, 3.65), (3.32, 3.55)):
        with mb.xf(Matrix.Translation((kx, ky, 0.0))):
            _keg(mb, 0.0, 0.0, 0.0 if kx != 3.32 else 0.78, 0.36, 0.78, hq)
    # Hammock slung cleanly between the center-right pilaster (x=3.4) and a sturdy wall cleat (x=5.65), clear of the stairwell.
    mb.tube((2.35, 3.85, 0.0), (2.35, 3.85, 2.45), 0.09, 0.08, sides=_q(hq, 5, 3), color="wood_dark")
    mb.tube((5.55, 3.85, 0.0), (5.55, 3.85, 2.45), 0.09, 0.08, sides=_q(hq, 5, 3), color="wood_dark")
    mb.plate([(2.62, 3.82, 2.02), (5.28, 3.82, 2.02), (5.08, 3.35, 1.54), (2.82, 3.35, 1.54)], 0.06, "canvas_dark")
    mb.tube((2.35, 3.85, 2.26), (2.68, 3.65, 1.98), 0.032, 0.032, sides=3, color="rope")
    mb.tube((5.55, 3.85, 2.26), (5.22, 3.65, 1.98), 0.032, 0.032, sides=3, color="rope")
    # Ascending stone stairwell steps tucked on the far right rear corner.
    steps = _q(hq, 4, 3)
    for si in range(steps):
        step_d = 2.2 / steps
        mb.box((6.75, 2.15 + si * step_d, 0.24 + si * (1.75 / steps)), (1.72, step_d, 0.48 + si * (1.75 / steps)), "rock")

    _combat_slots(mb, floor)


def nora_skiff_dock(mb, hq):
    """Quiet painted-wood Free Haven pier end with cottage porch and moored blue-trimmed skiff."""
    floor = 0.0
    # Warm timber pier deck (leaves x > 6.4 open for the moored skiff).
    mb.box((-0.65, 0.0, -0.22), (14.2, 9.6, 0.44), "wood_deck")
    if hq:
        # Individual plank accent strips for warmth and scale.
        for pi in range(5):
            py = -3.8 + pi * 1.9
            mb.box((-0.65, py, 0.01), (14.0, 0.55, 0.02), "wood_light" if pi % 2 else "wood_mid")
    # Weathered timber pilings underneath the pier.
    for px in _q(hq, (-6.8, -2.6, 1.6, 5.8), (-6.2, 0.0, 5.6)):
        for py in (-4.1, 4.1):
            mb.tube((px, py, -2.6), (px, py, 0.0), 0.28, 0.26, sides=_q(hq, 6, 4), color="wood_dark")

    # Back safety rail along +Y (leaving the cottage front and camera view open).
    rail_posts = _q(hq, (-1.0, 1.2, 3.4, 5.6), (-0.8, 2.4, 5.6))
    for px in rail_posts:
        mb.box((px, 4.45, 0.58), (0.18, 0.18, 1.16), "wood_dark")
    mb.box((2.3, 4.45, 1.08), (6.9, 0.16, 0.14), "wood_light")
    mb.box((2.3, 4.45, 0.56), (6.9, 0.12, 0.1), "wood_mid")

    # Two rope-wound mooring bollards on the right pier edge.
    for by in (-2.4, 2.2):
        mb.tube((5.9, by, 0.0), (5.9, by, 0.92), 0.22, 0.19, sides=_q(hq, 6, 4), color="wood_dark")
        mb.tube((5.9, by, 0.34), (5.9, by, 0.62), 0.24, 0.24, sides=_q(hq, 6, 4), color="rope")

    # Back-left Free Haven cottage facade with blue-painted shutters, warm window, and porch lantern.
    cx, cy = -4.2, 3.65
    mb.box((cx, cy, 2.05), (5.6, 2.6, 4.1), "wood_light")
    # Pitched dark shingle roof.
    mb.plate([(cx - 3.05, cy, 4.0), (cx + 3.05, cy, 4.0), (cx, cy, 5.55)], 2.95, "storm_dark")
    # Front wooden door with painted blue frame facing -Y.
    mb.box((cx - 1.05, cy - 1.32, 1.15), (1.35, 0.14, 2.3), "cloth_blue")
    mb.box((cx - 1.05, cy - 1.36, 1.08), (1.02, 0.12, 2.12), "wood_mid")
    # Warm-lit curtained window with painted blue shutters.
    mb.box((cx + 1.25, cy - 1.33, 1.78), (1.32, 0.12, 1.18), "lamp")
    mb.box((cx + 1.25, cy - 1.38, 1.78), (1.42, 0.08, 0.09), "cloth_blue")
    for sx in (-1, 1):
        mb.box((cx + 1.25 + sx * 0.92, cy - 1.35, 1.78), (0.44, 0.1, 1.2), "cloth_blue")
    # Porch lantern glowing warmly beside the doorway.
    mb.box((cx - 0.12, cy - 1.56, 2.25), (0.1, 0.42, 0.1), "iron")
    mb.tube((cx - 0.12, cy - 1.72, 1.78), (cx - 0.12, cy - 1.72, 2.18), 0.16, 0.14, sides=_q(hq, 6, 4), color="lamp")
    mb.tube((cx - 0.12, cy - 1.72, 2.18), (cx - 0.12, cy - 1.72, 2.3), 0.22, 0.07, sides=_q(hq, 6, 4), color="brass")

    # Small moored wooden skiff alongside the right pier edge (clear of enemy_slot_1..4).
    sx, sy = 7.45, 0.45
    with mb.xf(Matrix.Translation((sx, sy, -0.35))):
        stations = []
        skiff_len = 5.2
        for t in cosine_ts(_q(hq, 8, 5)):
            y = -skiff_len / 2 + t * skiff_len
            w = 0.95 * max(0.08, math.sin(math.pi * t) ** 0.72)
            stations.append((y, w, -0.25, 0.85 + 0.35 * (1 - math.sin(math.pi * t))))
        shell(mb, stations, _q(hq, 4, 2), lambda r: "cloth_blue" if r >= _q(hq, 3, 1) else "wood_light", power=0.65, deck_color="wood_deck")
        # Two wooden bench thwarts & furled sail spar.
        mb.box((0.0, -0.7, 0.72), (1.55, 0.34, 0.09), "wood_mid")
        mb.box((0.0, 0.7, 0.72), (1.55, 0.34, 0.09), "wood_mid")
        mb.tube((0.0, -1.7, 1.15), (0.0, 1.5, 1.15), 0.12, 0.09, sides=_q(hq, 5, 3), color="canvas")
    # Mooring line connecting skiff bow to pier bollard.
    rope(mb, (5.9, -2.4, 0.52), (sx - 0.2, sy - 2.25, 0.65), 0.045, hq, "rope")

    _combat_slots(mb, floor)


SABLE_PROPS = {
    "SM_Prop_SilkContract": silk_contract,
    "SM_Prop_TwelveSilvers": twelve_silvers,
    "SM_Prop_SilkBrazier": silk_brazier,
}

SABLE_SHIPS = {
    "SM_Ship_SilkMoth": silk_moth,
    "SM_Ship_TheLoom": the_loom,
}

SABLE_PLACES = {
    "SM_Env_TheCellar": the_cellar,
    "SM_Env_NoraSkiffDock": nora_skiff_dock,
}

SABLE_FACTIONS = {
    "SM_Prop_SilkContract": "Shadow",
    "SM_Prop_TwelveSilvers": "Shadow",
    "SM_Prop_SilkBrazier": "Shadow",
    "SM_Ship_SilkMoth": "Shadow",
    "SM_Ship_TheLoom": "Shadow",
    "SM_Env_TheCellar": "Shadow",
    "SM_Env_NoraSkiffDock": "Azure",
}
