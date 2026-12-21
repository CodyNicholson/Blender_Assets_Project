"""Thirty unique flagship airships for the 30 Free Skies pirate captains (6 per layer).

Every ship has a distinct silhouette that does not duplicate any existing fleet/story ship
and publishes all standard Ransom Skies sockets in both HQ and LQ (bow points Blender -Y,
glTF +Z). Triangle counts stay well inside the hero mobile budget (HQ <= 4500, LQ <= 1500).
"""
import math
from mathutils import Matrix

from fleet_ships import _crystal_spire, _hull_stations, _torus_ring
from story_ships import _lerp, _q, _window_strip, base_sockets, broadside, fins, gasbag, mast, nacelle, sail, shell, wing


def _std_ship_finish(mb, length, half_w, deck_z, env_z, vent_y, vent_z, hq, gun_ys=None, gun_z=None, props=2, prop_z=None, core_z=None):
    """Standard sockets, propellers, broadside muzzles, and lift core."""
    base_sockets(mb, half_w * 0.9, deck_z, env_z, vent_y, vent_z)
    pz = deck_z * 0.52 if prop_z is None else prop_z
    if props == 1:
        nacelle(mb, 0, length * 0.44, pz, 2.2, 0.72, hq, "C", color="brass", index=0)
    elif props == 2:
        for i, sgn in enumerate((-1, 1)):
            nacelle(mb, sgn * (half_w * 0.95), length * 0.34, pz, 2.1, 0.65, hq, "S", root_x=sgn * half_w * 0.55, color="brass", index=i)
    else:
        nacelle(mb, 0, length * 0.46, pz, 2.3, 0.75, hq, "C", color="brass", index=0)
        for i, sgn in enumerate((-1, 1)):
            nacelle(mb, sgn * (half_w * 1.05), length * 0.30, pz + 0.3, 1.9, 0.58, hq, "S", root_x=sgn * half_w * 0.55, color="iron", index=i)
    if gun_ys is None:
        gun_ys = [-length * 0.20, 0.0, length * 0.20]
    gz = deck_z * 0.72 if gun_z is None else gun_z
    broadside(mb, gun_ys, gz, lambda _y: half_w * 0.95, 1.15, 0.22, hq, lean=True)
    mb.socket("muzzle_F0", (0, -length * 0.50, deck_z + 0.45))
    mb.socket("siege_muzzle", (0, -length * 0.52, deck_z + 0.60))
    mb.socket("lift_core", (0, 0, deck_z * 0.5 if core_z is None else core_z))


def _basic_hull(mb, length, half_w, height, hq, band_cols, deck_col="wood_deck", power=0.65, tumble=0.10, bow_t=0.32, stern_t=0.72, stern_taper=0.28):
    stations, width_fn = _hull_stations(length, half_w, height, _q(hq, 10, 6), bow_t=bow_t, stern_t=stern_t, stern_taper=stern_taper)
    rows = _q(hq, 4, 2)
    def paint(r):
        return band_cols[min(r, len(band_cols) - 1)]
    shell(mb, stations, rows, paint, power=power, tumble=tumble, deck_color=deck_col)
    return width_fn


def _flat_barge(mb, length, half_w, height, col_hull, col_deck, col_trim):
    """Chunky rectangular industrial barge platform."""
    mb.box((0, 0, height * 0.5), (half_w * 2, length * 0.88, height), col_hull, top_scale=1.08)
    mb.box((0, 0, height + 0.14), (half_w * 2.16, length * 0.92, 0.28), col_deck)
    mb.box((0, 0, height * 0.5), (half_w * 2.08, length * 0.90, 0.24), col_trim)


def _arch_sail(mb, y, z0, z1, width, hq, color="canvas", mast_col="wood_dark"):
    """Curved crescent/lateen angled sail silhouette."""
    n = _q(hq, 6, 4)
    outline = []
    for i in range(n):
        u = i / max(1, n - 1)
        outline.append((width * (0.1 + 0.9 * math.sin(u * math.pi)), y - 0.6 * math.sin(u * math.pi), _lerp(z0, z1, u)))
    outline.append((-width * 0.18, y + 0.4, z1 * 0.72))
    outline.append((-width * 0.12, y, z0))
    mb.plate(outline, 0.12, color)
    mb.tube((0, y, z0 - 0.4), (0, y, z1 + 0.5), 0.18, 0.12, sides=_q(hq, 6, 4), color=mast_col)


# ---- Layer 1: scrapwinds --------------------------------------------------------------------

def smelter_barge(mb, hq):
    """Flat molten-slag blast-furnace barge with twin glowing magma vats & 3 tilted smokestacks."""
    length, half_w, h = 21.0, 4.4, 3.2
    _flat_barge(mb, length, half_w, h, "rust_dark", "iron", "brass")
    # Twin glowing slag vats mounted on deck.
    for sgn in (-1, 1):
        with mb.xf(Matrix.Translation((sgn * 2.1, -2.0, h + 0.2))):
            mb.lathe([(1.8, 0.0), (2.1, 1.8), (1.9, 2.2)], _q(hq, 8, 5), "iron", smooth=False)
            mb.sphere((0, 0, 1.9), (1.65, 1.65, 0.55), _q(hq, 7, 4), 3, "ember", smooth=False)
    # Central furnace hood & heavy iron cowcatcher ram.
    mb.box((0, -length * 0.48, h * 0.55), (half_w * 1.4, 2.6, 2.2), "iron", top_scale=0.55)
    # Three signature tilted blast-furnace smokestacks!
    for i, (sx, sy, sh) in enumerate(((-2.4, 4.5, 8.2), (0.0, 6.2, 9.6), (2.4, 4.5, 7.6))):
        mb.tube((sx, sy, h), (sx * 1.15, sy + 1.6, h + sh), 0.85, 0.62, sides=_q(hq, 7, 5), color="iron")
        mb.tube((sx * 1.12, sy + 1.4, h + sh - 0.6), (sx * 1.16, sy + 1.7, h + sh + 0.3), 0.92, 0.92, sides=_q(hq, 7, 5), color="rust")
        mb.socket(f"fire_{i}", (sx * 1.16, sy + 1.7, h + sh + 0.4))
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 6.0, 5.5, h + 9.8, hq, props=2)


def soot_dredger(mb, hq):
    """Asymmetric side-mounted scoop-wheel boiler dredger with angled soot-hopper crane."""
    length, half_w, h = 20.0, 3.8, 3.6
    _basic_hull(mb, length, half_w, h, hq, ["rust_dark", "iron", "rust", "iron_light"], "iron")
    # Giant asymmetric riveted paddle/scoop wheel protruding on port (+X) side!
    cx, cy, cz = half_w + 1.4, -1.0, h * 0.65
    _torus_ring(mb, cx, cy, cz, 2.6, 0.35, _q(hq, 10, 6), 4, "iron", rot_y=math.pi / 2)
    for k in range(_q(hq, 8, 5)):
        a = 2 * math.pi * k / _q(hq, 8, 5)
        mb.box((cx, cy + 2.5 * math.cos(a), cz + 2.5 * math.sin(a)), (1.6, 0.45, 0.75), "brass")
    # Angled soot-hopper crane towering on starboard (-X) aft.
    mb.box((-1.2, 4.5, h + 1.8), (3.4, 4.8, 3.2), "rust")
    mb.tube((-1.4, 3.0, h + 3.0), (-2.6, -7.2, h + 6.4), 0.38, 0.24, sides=5, color="iron")
    mb.box((-2.6, -7.2, h + 4.4), (1.8, 2.2, 1.4), "rust_dark")
    # Boiler drum forward.
    with mb.xf(Matrix.Translation((0.6, -3.5, h + 1.4)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(1.4, -2.5), (1.4, 2.5)], _q(hq, 8, 5), "brass", smooth=False)
    _std_ship_finish(mb, length, half_w, h, h + 5.5, 4.5, h + 6.5, hq, props=2)


def chime_catamaran(mb, hq):
    """Open skeletal scrap trimaran strung with hanging brass wind-chime resonance pipes."""
    length, half_w, h = 21.0, 2.2, 2.6
    # Three slender hulls bridged by open gantry trusses!
    for hx in (-5.6, 0.0, 5.6):
        s = 0.65 if hx != 0 else 1.0
        _basic_hull_shifted = (hx, length * (0.76 if hx != 0 else 1.0), half_w * s, h * s)
        with mb.xf(Matrix.Translation((hx, 1.2 if hx != 0 else 0.0, 0.0))):
            _basic_hull(mb, _basic_hull_shifted[1], _basic_hull_shifted[2], _basic_hull_shifted[3], hq, ["wood_dark", "faction_a", "brass"], "wood_deck")
    # Cross-beams tying the three hulls.
    for by in (-3.2, 2.8):
        mb.box((0, by, h + 0.5), (12.2, 0.9, 0.7), "brass")
    # Towering arched chime-gantry with dangling glowing wind-chime pipes!
    mb.tube((-5.2, 0.0, h), (-2.6, 0.0, h + 8.4), 0.28, 0.20, sides=5, color="iron")
    mb.tube((5.2, 0.0, h), (2.6, 0.0, h + 8.4), 0.28, 0.20, sides=5, color="iron")
    mb.tube((-3.2, 0.0, h + 8.2), (3.2, 0.0, h + 8.2), 0.26, 0.26, sides=5, color="gold")
    for i in range(-3, 4):
        plen = 5.4 - abs(i) * 0.7
        mb.tube((i * 0.85, 0.0, h + 8.0), (i * 0.85, 0.0, h + 8.0 - plen), 0.16, 0.14, sides=5, color="gold" if i % 2 == 0 else "liftstone")
    _std_ship_finish(mb, length, 5.6, h + 0.4, h + 6.5, 2.0, h + 8.5, hq, props=3)


def jawbone_skiff(mb, hq):
    """Girder-ribcage predator skiff with massive hinged serrated iron jaws gaping at the bow."""
    length, half_w, h = 21.0, 3.6, 3.0
    _basic_hull(mb, length, half_w, h, hq, ["wood_dark", "rust", "parchment"], "wood_deck")
    # Giant curved whale-ribcage arches framing the open deck!
    for i in range(_q(hq, 5, 3)):
        ry = -3.8 + i * 2.5
        for sgn in (-1, 1):
            mb.path([(sgn * 3.1, ry, h - 0.3), (sgn * 4.4, ry, h + 2.6), (sgn * 2.4, ry, h + 5.2)], [0.34, 0.26, 0.10], 4, "parchment")
    # Signature huge serrated iron upper & lower jaws gaping at the bow (-Y)!
    mb.plate([(-3.2, -7.2, h + 0.4), (3.2, -7.2, h + 0.4), (2.2, -13.4, h - 1.2), (-2.2, -13.4, h - 1.2)], 0.55, "iron")
    mb.plate([(-3.0, -7.2, h + 1.8), (3.0, -7.2, h + 1.8), (2.0, -13.0, h + 4.4), (-2.0, -13.0, h + 4.4)], 0.55, "iron")
    for sgn in (-1, 1):
        for t in (0.0, 1.4, 2.8):
            tx = sgn * (2.6 - t * 0.22)
            ty = -8.4 - t * 1.4
            _crystal_spire(mb, (tx, ty, h + 0.2), (tx * 0.92, ty, h + 1.5), 0.22, 0.16, 4, "enamel")
            _crystal_spire(mb, (tx, ty, h + 2.4), (tx * 0.92, ty, h + 1.3), 0.22, 0.16, 4, "enamel")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 4.5, 4.5, h + 5.2, hq, props=2)


def ratchet_hopper(mb, hq):
    """Insectoid coiled-spring-legged clockwork hopper with giant vertical rear ratchet wheel."""
    length, half_w, h = 18.0, 3.4, 3.6
    # Compact bulbous brass carapace pod.
    mb.sphere((0, -1.0, h + 0.6), (half_w, length * 0.40, 2.6), _q(hq, 10, 6), _q(hq, 6, 4), "brass", smooth=hq)
    mb.box((0, -1.5, h + 2.2), (3.4, 5.2, 1.4), "iron", top_scale=0.8)
    # Four insectoid bent spring-legs splayed downward/outward!
    for sgn in (-1, 1):
        for fy in (-4.2, 1.8):
            mb.path([(sgn * 2.8, fy, h + 0.2), (sgn * 5.8, fy + 0.8, h + 1.8), (sgn * 6.4, fy + 1.2, h - 2.4)], [0.36, 0.28, 0.20], 4, "rust")
            mb.sphere((sgn * 6.4, fy + 1.2, h - 2.4), 0.55, 5, 3, "gold", smooth=False)
    # Huge vertical rear clockwork ratchet wheel!
    _torus_ring(mb, 0, 6.2, h + 2.2, 3.8, 0.42, _q(hq, 12, 8), 4, "gold", rot_y=math.pi / 2)
    for k in range(_q(hq, 8, 4)):
        a = math.pi * k / _q(hq, 4, 2)
        mb.tube((0, 6.2 + 3.6 * math.cos(a), h + 2.2 + 3.6 * math.sin(a)), (0, 6.2 - 3.6 * math.cos(a), h + 2.2 - 3.6 * math.sin(a)), 0.16, 0.16, 4, "iron")
    _std_ship_finish(mb, length, half_w + 1.2, h + 1.0, h + 4.8, 6.0, h + 6.0, hq, props=2)


def alembic_lugger(mb, hq):
    """Copper distillery airship topped by 3 bubbling emerald glass alembic domes & coiled tubes."""
    length, half_w, h = 21.0, 4.0, 3.4
    _basic_hull(mb, length, half_w, h, hq, ["rust_dark", "brass", "rust", "cloth_black"], "wood_dark")
    # Three huge glowing emerald glass alembic domes along the spine!
    for i, (ay, ar) in enumerate(((-4.2, 2.3), (0.8, 3.0), (5.4, 2.1))):
        mb.sphere((0, ay, h + ar * 0.85), (ar, ar, ar * 1.15), _q(hq, 10, 6), _q(hq, 6, 4), "toxic", smooth=hq)
        _torus_ring(mb, 0, ay, h + 0.5, ar * 1.02, 0.24, _q(hq, 10, 6), 4, "brass")
        mb.tube((0, ay, h + ar * 1.85), (0, ay, h + ar * 2.55), 0.36, 0.28, 5, "brass")
    # Overhead copper condenser coil piping connecting all three domes.
    mb.path([(0, -4.2, h + 5.8), (2.2, -1.6, h + 7.2), (0, 0.8, h + 7.8), (-2.2, 3.2, h + 6.8), (0, 5.4, h + 5.2)], [0.28] * 5, 5, "gold")
    _std_ship_finish(mb, length, half_w, h + 0.2, h + 6.5, 5.4, h + 5.4, hq, props=2)


# ---- Layer 2: jetstream ---------------------------------------------------------------------

def matador_xebec(mb, hq):
    """Sleek scarlet triple-lateen xebec with sweeping golden bull-horn prow & flowing cape stern."""
    length, half_w, h = 23.0, 3.2, 3.0
    _basic_hull(mb, length, half_w, h, hq, ["cloth_black", "faction_a", "gold", "faction_a"], "wood_dark", bow_t=0.40, stern_taper=0.52)
    # Iconic sweeping golden bull-horn prow!
    for sgn in (-1, 1):
        mb.path([(sgn * 0.8, -9.8, h + 0.4), (sgn * 3.8, -12.6, h + 1.8), (sgn * 4.4, -13.6, h + 4.4)], [0.55, 0.36, 0.12], 5, "gold")
    # Triple angled scarlet lateen sails!
    for my, mz, mw in ((-4.2, 9.2, 4.8), (1.0, 11.4, 6.2), (5.8, 8.6, 4.2)):
        _arch_sail(mb, my, h + 1.2, h + mz, mw, hq, "faction_a", "gold_dark")
    # Flowing crimson matador cape banner trailing off stern!
    mb.plate([(-2.8, 8.6, h + 1.8), (2.8, 8.6, h + 1.8), (4.2, 15.2, h - 0.8), (-4.2, 15.2, h - 0.8)], 0.16, "faction_a")
    _std_ship_finish(mb, length, half_w, h + 0.2, h + 8.0, 5.8, h + 9.0, hq, props=2)


def origami_crane(mb, hq):
    """Faceted geometric folded-silk origami crane hull with angled wings & glowing lantern tips."""
    length, half_w, h = 22.0, 3.4, 2.8
    # Sharp diamond-folded ivory body prism.
    mb.plate([(0, -12.0, h + 2.8), (3.4, -1.0, h), (0, 11.0, h + 3.2), (-3.4, -1.0, h)], 2.2, "enamel")
    mb.box((0, -0.5, h + 0.6), (4.2, 10.6, 2.0), "enamel", top_scale=0.82)
    mb.box((0, -1.0, h + 1.8), (3.6, 8.2, 1.4), "faction_a", top_scale=0.6)
    # Crane neck & sharp folded head soaring forward!
    mb.path([(0, -7.2, h + 2.0), (0, -12.6, h + 6.4), (0, -14.8, h + 5.8)], [0.85, 0.55, 0.12], 4, "enamel")
    # Sharp faceted origami wings flaring wide and high!
    for sgn in (-1, 1):
        mb.plate([(sgn * 2.2, -3.5, h + 1.0), (sgn * 11.6, 2.2, h + 6.6), (sgn * 8.2, 6.2, h + 4.4), (sgn * 2.2, 3.5, h + 0.8)], 0.24, "enamel")
        mb.plate([(sgn * 2.4, -2.5, h + 1.3), (sgn * 9.8, 1.8, h + 5.8), (sgn * 7.2, 4.4, h + 4.1), (sgn * 2.4, 2.0, h + 1.0)], 0.18, "faction_a")
        # Hanging red paper lantern at each wingtip!
        mb.tube((sgn * 11.2, 2.4, h + 6.4), (sgn * 11.2, 2.4, h + 4.6), 0.08, 0.08, 4, "gold")
        mb.sphere((sgn * 11.2, 2.4, h + 4.0), (0.68, 0.68, 0.92), 6, 4, "ember", smooth=False)
    _std_ship_finish(mb, length, 2.3, h + 0.8, h + 5.0, 5.2, h + 5.8, hq, gun_ys=[-3.2, 0.0, 3.2], gun_z=h + 0.8, props=2, prop_z=h + 0.7)


def saffron_dhow(mb, hq):
    """Curved golden crescent-sail desert dhow with gilded onion-dome stern pavilion."""
    length, half_w, h = 22.0, 3.8, 3.2
    _basic_hull(mb, length, half_w, h, hq, ["wood_dark", "amber", "gold", "enamel"], "wood_deck", bow_t=0.38, stern_taper=0.22)
    # Gilded onion-dome desert palace stern pavilion!
    mb.box((0, 6.2, h + 1.6), (5.2, 5.4, 2.8), "enamel")
    with mb.xf(Matrix.Translation((0, 6.2, h + 3.0))):
        mb.lathe([(2.2, 0.0), (2.7, 1.2), (1.8, 2.6), (0.12, 4.4)], _q(hq, 10, 6), "gold", smooth=hq)
    # Massive billowing crescent saffron sail soaring midship!
    _arch_sail(mb, -1.6, h + 1.0, h + 12.6, 8.2, hq, "amber", "gold")
    _torus_ring(mb, 0, -1.6, h + 13.0, 1.2, 0.16, 8, 4, "gold", rot_x=math.pi / 2)
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 7.5, 6.2, h + 7.8, hq, props=2)


def carnival_gondola(mb, hq):
    """Elongated jet-black & gold sky-gondola with tall Venetian ferro prow & crimson velvet canopy."""
    length, half_w, h = 24.0, 2.8, 2.6
    _basic_hull(mb, length, half_w, h, hq, ["abyss", "cloth_black", "gold", "cloth_black"], "cloth_black", bow_t=0.42, stern_taper=0.48)
    # Tall soaring curved Venetian silver ferro prow!
    mb.path([(0, -9.8, h + 0.4), (0, -13.0, h + 3.2), (0, -12.6, h + 7.4), (0, -14.2, h + 8.6)], [0.55, 0.45, 0.32, 0.18], 5, "silver")
    for k in range(4):
        mb.box((0, -13.2, h + 3.6 + k * 0.9), (0.18, 1.8, 0.24), "silver")
    # Upturned slender stern tail!
    mb.path([(0, 9.6, h + 0.4), (0, 13.2, h + 3.6), (0, 12.8, h + 6.4)], [0.65, 0.42, 0.16], 5, "gold")
    # Central crimson-velvet domed Venetian carnival pavilion!
    mb.box((0, 0.0, h + 1.8), (4.2, 7.6, 3.0), "velvet")
    mb.box((0, 0.0, h + 3.5), (4.6, 8.0, 0.42), "gold")
    mb.sphere((0, 0.0, h + 3.7), (2.2, 3.6, 1.6), _q(hq, 8, 5), 4, "velvet", smooth=hq)
    _window_strip(mb, [-1.2, 0.0, 1.2], 3.82, h + 1.8, (0.6, 1.2), 0.1, "lamp")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 4.5, 6.0, h + 5.0, hq, props=2)


def cloud_outrigger(mb, hq):
    """Carved-wood Polynesian voyaging canoe with twin curved outrigger pontoons & crab-claw sail."""
    length, half_w, h = 23.0, 2.4, 2.8
    _basic_hull(mb, length, half_w, h, hq, ["wood_dark", "wood_light", "faction_a"], "wood_deck", bow_t=0.42, stern_taper=0.42)
    # Twin long slender outrigger floats flanking port and starboard!
    for sgn in (-1, 1):
        with mb.xf(Matrix.Translation((sgn * 6.8, 0.0, h * 0.25))):
            _basic_hull(mb, 16.0, 0.95, 1.6, hq, ["wood_light", "faction_b"], "wood_mid")
        for by in (-3.6, 3.6):
            mb.tube((sgn * 2.0, by, h * 0.8), (sgn * 6.8, by, h * 0.65), 0.26, 0.22, 5, "wood_dark")
    # Upturned carved tiki bow & stern finials.
    mb.path([(0, -10.5, h), (0, -12.6, h + 3.4), (0, -11.8, h + 5.2)], [0.65, 0.45, 0.22], 5, "wood_light")
    # Iconic wide sweeping Polynesian crab-claw sail!
    mb.plate([(0, -2.5, h + 1.0), (5.8, -1.8, h + 11.4), (0, 2.6, h + 9.2), (-5.8, -1.8, h + 11.4)], 0.16, "enamel")
    mb.tube((0, -2.5, h + 0.8), (5.8, -1.8, h + 11.6), 0.20, 0.12, 4, "wood_dark")
    mb.tube((0, -2.5, h + 0.8), (-5.8, -1.8, h + 11.6), 0.20, 0.12, 4, "wood_dark")
    _std_ship_finish(mb, length, 6.2, h + 0.3, h + 6.5, 4.0, h + 8.0, hq, props=2)


def brass_albatross(mb, hq):
    """Articulated feathered brass ornithopter with falcon-beak nose & swept twin tail-vanes."""
    length, half_w, h = 21.0, 2.6, 2.6
    # Sleek tapered fuselage body.
    mb.sphere((0, 0.0, h + 0.4), (half_w, length * 0.44, 2.0), _q(hq, 10, 6), _q(hq, 6, 4), "brass", smooth=hq)
    # Sharp hooked falcon-beak prow!
    mb.path([(0, -8.8, h + 0.6), (0, -13.2, h + 0.3), (0, -14.2, h - 1.0)], [1.1, 0.55, 0.10], 5, "gold")
    # Wide articulated multi-feather brass wings!
    for sgn in (-1, 1):
        mb.tube((sgn * 2.0, -2.0, h + 1.0), (sgn * 13.0, 1.8, h + 3.4), 0.36, 0.18, 5, "iron")
        n = _q(hq, 5, 3)
        for i in range(n):
            u = i / max(1, n - 1)
            fx = sgn * (2.6 + u * 9.8)
            fy = -1.8 + u * 3.8
            mb.plate([(fx, fy, h + 1.2 + u * 2.0), (fx + sgn * 2.2, fy + 0.6, h + 1.4 + u * 2.0), (fx + sgn * 1.4, fy + 4.8 + u * 1.6, h + 0.8 + u * 1.6), (fx, fy + 4.0, h + 0.8 + u * 1.6)], 0.16, "gold" if i % 2 == 0 else "brass")
        # Twin swept tail-vanes.
        mb.plate([(sgn * 0.8, 7.6, h + 0.8), (sgn * 4.8, 12.6, h + 2.8), (sgn * 3.6, 13.8, h + 1.6), (sgn * 0.6, 9.2, h + 0.4)], 0.18, "enamel")
    _std_ship_finish(mb, length, half_w + 1.0, h + 0.4, h + 3.5, 6.0, h + 4.2, hq, props=2)


# ---- Layer 3: citadel -----------------------------------------------------------------------

def frost_drakkar(mb, hq):
    """Low shield-lined Nordic sky-longship with towering ice-wolf figurehead & striped square sail."""
    length, half_w, h = 23.0, 3.6, 2.8
    _basic_hull(mb, length, half_w, h, hq, ["wood_dark", "steel", "wood_mid"], "wood_deck", bow_t=0.40, stern_taper=0.44)
    # Row of round painted Viking shields lining both flanks!
    for sgn in (-1, 1):
        for i in range(_q(hq, 6, 4)):
            sy = -5.4 + i * 2.1
            mb.sphere((sgn * (half_w * 0.96), sy, h + 0.35), (0.28, 0.92, 0.92), 6, 4, "faction_a" if i % 2 == 0 else "enamel", smooth=False)
    # Towering curved frost-wolf prow figurehead!
    mb.path([(0, -10.0, h), (0, -12.6, h + 4.4), (0, -14.0, h + 7.2), (0, -15.4, h + 6.6)], [1.1, 0.72, 0.56, 0.22], 5, "steel")
    _crystal_spire(mb, (0, -12.8, h + 5.6), (0, -14.6, h + 8.4), 0.38, 0.22, 4, "liftstone")
    # Upturned dragon-curl stern.
    mb.path([(0, 10.0, h), (0, 12.6, h + 4.2), (0, 11.4, h + 6.6)], [0.95, 0.58, 0.24], 5, "steel")
    # Broad Viking striped square sail!
    mast(mb, 0, 0.0, h, h + 11.8, 0.30, hq, yards=[(h + 10.6, 5.4), (h + 3.2, 5.4)])
    sail(mb, -0.35, h + 10.5, h + 3.3, 5.2, 1.4, hq, color="cloud")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 6.5, 5.0, h + 7.0, hq, props=2)


def midnight_belfry(mb, hq):
    """Gothic flying-buttress cathedral ship crowned by an open belfry steeple with huge bronze bell."""
    length, half_w, h = 22.0, 4.4, 3.6
    _basic_hull(mb, length, half_w, h, hq, ["abyss", "storm_dark", "iron", "brass"], "iron")
    # Gothic nave walls & flying buttresses along both sides!
    mb.box((0, 0.0, h + 2.2), (4.8, 12.4, 4.4), "storm_dark")
    for sgn in (-1, 1):
        for by in (-4.2, 0.0, 4.2):
            mb.tube((sgn * 4.2, by, h + 0.2), (sgn * 2.4, by, h + 4.0), 0.36, 0.26, 4, "iron_light")
    # Towering open gothic belfry steeple housing a giant hanging bronze bell!
    for sx in (-1.9, 1.9):
        for sy in (-2.0, 2.0):
            mb.tube((sx, sy, h + 4.4), (sx * 0.85, sy * 0.85, h + 10.6), 0.32, 0.24, 4, "iron")
    mb.path([(0, 0, h + 10.4), (0, 0, h + 14.8)], [2.6, 0.14], 4, "storm_dark")
    # Signature huge hanging bronze cathedral bell!
    with mb.xf(Matrix.Translation((0, 0, h + 5.6))):
        mb.lathe([(1.85, 0.0), (1.35, 1.9), (0.85, 3.0)], _q(hq, 8, 5), "brass", smooth=False)
        mb.sphere((0, 0, -0.2), 0.45, 5, 3, "gold", smooth=False)
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 8.5, 4.2, h + 11.2, hq, props=2)


def moon_kite(mb, hq):
    """Tiered curved-eave pagoda frigate suspended under a giant arched crescent lacquer kite-wing."""
    length, half_w, h = 21.0, 3.6, 3.0
    _basic_hull(mb, length, half_w, h, hq, ["navy", "cloth_black", "gold", "gem_red"], "wood_dark")
    # Three-tiered Japanese pagoda cabin!
    for tier, (ty, tw, tl, tz) in enumerate(((1.2, 4.6, 7.6, h + 1.4), (1.4, 3.6, 5.8, h + 3.4), (1.6, 2.4, 3.8, h + 5.2))):
        mb.box((0, ty, tz), (tw, tl, 1.5), "navy")
        mb.box((0, ty, tz + 0.85), (tw + 1.8, tl + 1.6, 0.42), "gem_red" if tier % 2 else "gold", top_scale=0.65)
    # Giant arched crescent lacquer kite-wing hovering above the pagoda!
    mb.tube((0, 1.0, h + 6.0), (0, 1.0, h + 10.6), 0.30, 0.22, 5, "gold")
    for sgn in (-1, 1):
        mb.plate([(0, -3.4, h + 10.4), (sgn * 9.8, -0.6, h + 12.2), (sgn * 8.2, 5.2, h + 9.8), (0, 3.8, h + 9.2)], 0.22, "navy")
        mb.plate([(0, -3.0, h + 10.7), (sgn * 8.8, -0.4, h + 12.4), (sgn * 7.2, 3.6, h + 10.6), (0, 2.6, h + 9.7)], 0.14, "gold")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 9.0, 3.5, h + 9.5, hq, props=2)


def luna_moth(mb, hq):
    """Bioluminescent pale-violet spread-winged luna-moth hull with forked swallowtail streamers."""
    length, half_w, h = 21.0, 3.0, 2.8
    # Plump velvet thorax body.
    mb.sphere((0, -0.4, h + 0.8), (half_w, length * 0.36, 2.2), _q(hq, 10, 6), _q(hq, 6, 4), "cloth_black", smooth=hq)
    # Sweeping feathery moth antennae at bow!
    for sgn in (-1, 1):
        mb.path([(sgn * 1.0, -7.2, h + 1.4), (sgn * 3.8, -11.4, h + 3.8), (sgn * 5.2, -13.6, h + 5.2)], [0.34, 0.52, 0.14], 4, "faction_b")
    # Giant luminous pale-violet spread luna-moth forewings + trailing swallowtail hindwings!
    for sgn in (-1, 1):
        mb.plate([(sgn * 2.0, -4.6, h + 1.2), (sgn * 12.6, -5.2, h + 4.4), (sgn * 11.4, 2.6, h + 2.8), (sgn * 2.0, 2.2, h + 0.8)], 0.22, "plasma")
        mb.sphere((sgn * 8.4, -1.6, h + 3.4), (1.8, 1.8, 0.42), 6, 3, "faction_b", smooth=False)
        mb.plate([(sgn * 1.8, 2.0, h + 0.9), (sgn * 7.8, 4.6, h + 2.0), (sgn * 5.8, 14.2, h - 0.6), (sgn * 3.2, 8.8, h + 0.4)], 0.18, "faction_a")
    _std_ship_finish(mb, length, half_w + 1.0, h + 0.6, h + 3.8, 5.2, h + 4.2, hq, props=2)


def winged_hussar(mb, hq):
    """Armored wedge ram-frigate with twin towering feathered steel dorsal wings & lance prow."""
    length, half_w, h = 23.0, 3.8, 3.4
    _basic_hull(mb, length, half_w, h, hq, ["iron", "steel", "silver", "faction_a"], "steel", bow_t=0.42, stern_taper=0.26)
    # Massive protruding jousting-lance steel bow ram!
    mb.tube((0, -10.0, h * 0.6), (0, -18.2, h * 0.8), 1.05, 0.12, sides=_q(hq, 7, 5), color="silver")
    # Armored ridge deckhouse.
    mb.box((0, 2.8, h + 1.6), (4.6, 8.4, 2.8), "steel", top_scale=0.80)
    # Twin towering arched feathered steel Winged-Hussar dorsal wings rising high aft!
    for sgn in (-1, 1):
        mb.tube((sgn * 2.6, 4.8, h + 1.0), (sgn * 4.2, 7.6, h + 12.2), 0.36, 0.18, 5, "gold")
        for i in range(_q(hq, 6, 4)):
            u = i / max(1, _q(hq, 5, 3))
            mb.plate([(sgn * (2.6 + u * 1.4), 4.6 + u * 2.4, h + 2.0 + u * 9.0), (sgn * (2.6 + u * 1.4), 5.6 + u * 2.4, h + 2.4 + u * 9.4), (sgn * (6.2 + u * 2.2), 11.4 + u * 1.4, h + 3.4 + u * 9.8), (sgn * (5.6 + u * 2.0), 10.2 + u * 1.4, h + 2.6 + u * 9.2)], 0.18, "enamel" if i % 2 == 0 else "silver")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 7.0, 5.2, h + 9.0, hq, props=2)


def grand_pendulum(mb, hq):
    """Clockwork frame hull built around a giant vertical golden balance-wheel & spiked pendulum keel."""
    length, half_w, h = 21.0, 3.6, 3.4
    _basic_hull(mb, length, half_w, h, hq, ["navy", "brass", "gold"], "wood_deck")
    # Giant vertical golden balance-wheel towering around the midship!
    _torus_ring(mb, 0, 0.0, h + 4.8, 5.8, 0.55, _q(hq, 14, 8), 5, "gold", rot_y=math.pi / 2)
    for k in range(_q(hq, 8, 4)):
        a = math.pi * k / _q(hq, 4, 2)
        mb.tube((0, 5.6 * math.cos(a), h + 4.8 + 5.6 * math.sin(a)), (0, -5.6 * math.cos(a), h + 4.8 - 5.6 * math.sin(a)), 0.22, 0.22, 4, "brass")
    # Glowing cyan chronometer core hub.
    mb.sphere((0, 0.0, h + 4.8), (1.8, 1.8, 1.8), 7, 5, "liftstone", smooth=False)
    # Huge spiked swinging brass pendulum hanging below the keel!
    mb.tube((0, 0.0, 0.4), (0, 2.2, -5.6), 0.38, 0.30, 5, "brass")
    mb.sphere((0, 2.4, -6.4), (2.2, 1.0, 2.2), _q(hq, 8, 5), 4, "gold", smooth=False)
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 5.5, 4.0, h + 9.0, hq, props=2)


# ---- Layer 4: maelstrom ---------------------------------------------------------------------

def caldera_anvil(mb, hq):
    """Massive horned-anvil obsidian dread-barge split down the spine by a glowing magma fissure."""
    length, half_w, h = 23.0, 4.6, 3.8
    # Twin split obsidian hulls separated by glowing magma channel!
    for sgn in (-1, 1):
        with mb.xf(Matrix.Translation((sgn * 2.9, 0.0, 0.0))):
            _basic_hull(mb, length, 2.4, h, hq, ["abyss", "iron", "ember"], "abyss")
    # Glowing molten magma core fissure running the full length down the middle!
    mb.box((0, 0.0, h * 0.55), (2.2, length * 0.80, h * 0.90), "ember")
    # Towering anvil-horn bow sweeping sharply forward!
    mb.plate([(-3.8, -8.0, h), (3.8, -8.0, h), (1.6, -15.6, h + 3.4), (-1.6, -15.6, h + 3.4)], 1.2, "abyss")
    # Horned obsidian caldera ridge stacks aft.
    for sgn in (-1, 1):
        _crystal_spire(mb, (sgn * 3.4, 5.2, h), (sgn * 5.2, 8.6, h + 8.6), 1.4, 0.72, 5, "abyss")
        mb.sphere((sgn * 5.0, 8.2, h + 7.6), 0.75, 5, 3, "ember", smooth=False)
    _std_ship_finish(mb, length, 5.0, h + 0.3, h + 5.5, 6.2, h + 8.4, hq, props=2)


def banshee_harp(mb, hq):
    """Soaring crescent Celtic harp hull strung vertically with glowing lightning-rod strings."""
    length, half_w, h = 22.0, 3.2, 2.8
    _basic_hull(mb, length, half_w, h, hq, ["storm_dark", "faction_a", "silver"], "storm_dark")
    # Iconic towering curved silver Celtic harp arch rising from bow over to stern!
    mb.path([(0, -9.6, h + 0.6), (0, -7.8, h + 8.6), (0, -1.0, h + 13.8), (0, 6.6, h + 10.2), (0, 9.2, h + 1.2)], [1.1, 0.88, 0.74, 0.82, 1.15], 5, "silver")
    # Glowing electric-blue vertical lightning strings spanning deck to harp arch!
    for i in range(-3, 4):
        sy = i * 2.0
        top_z = h + 13.2 - abs(i) * 1.4
        mb.tube((0, sy, h + 0.4), (0, sy, top_z), 0.14, 0.12, 4, "lightning")
    # Swept glowing wing-vanes stabilizing the towering harp.
    for sgn in (-1, 1):
        mb.plate([(sgn * 2.6, -2.0, h + 0.6), (sgn * 9.8, 2.6, h + 2.8), (sgn * 8.4, 6.8, h + 1.6), (sgn * 2.4, 4.2, h + 0.4)], 0.22, "faction_a")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 7.5, 5.2, h + 10.5, hq, props=2)


def carrion_raven(mb, hq):
    """Swept-back black diving-raven caravel with jagged tattered feather-sails & wicked iron beak ram."""
    length, half_w, h = 23.0, 3.2, 3.0
    _basic_hull(mb, length, half_w, h, hq, ["abyss", "cloth_black", "silver"], "cloth_black", bow_t=0.40, stern_taper=0.50)
    # Wicked curved iron raven-beak bow ram!
    mb.path([(0, -9.8, h + 0.8), (0, -14.8, h + 0.4), (0, -16.8, h - 1.4)], [1.25, 0.68, 0.12], 5, "iron_light")
    # Glowing crimson eye-ports flanking the beak.
    for sgn in (-1, 1):
        mb.sphere((sgn * 1.5, -9.6, h + 1.3), 0.48, 5, 3, "gem_red", smooth=False)
    # Jagged swept black diving-raven wings with feather notches!
    for sgn in (-1, 1):
        for i in range(_q(hq, 5, 3)):
            u = i / max(1, _q(hq, 4, 2))
            mb.plate([(sgn * (2.2 + u * 8.6), -3.2 + u * 4.4, h + 1.2 + u * 2.4), (sgn * (4.4 + u * 8.8), -1.8 + u * 4.8, h + 1.8 + u * 2.8), (sgn * (3.2 + u * 7.6), 4.8 + u * 4.0, h + 0.4 + u * 1.8), (sgn * (1.8 + u * 6.8), 2.4 + u * 3.8, h + 0.6 + u * 1.8)], 0.18, "cloth_black" if i % 2 == 0 else "storm_dark")
    # Tail feather fan at stern.
    mb.plate([(-1.8, 9.6, h + 0.8), (1.8, 9.6, h + 0.8), (5.2, 15.8, h + 2.0), (-5.2, 15.8, h + 2.0)], 0.18, "abyss")
    _std_ship_finish(mb, length, half_w + 1.0, h + 0.3, h + 4.5, 6.2, h + 5.2, hq, props=2)


def thunder_drum(mb, hq):
    """Vertical circular taiko-drum warship ringed by 6 copper Tesla-gong nacelles on radial spokes."""
    length, half_w, h = 19.0, 4.4, 3.6
    # Central massive horizontal-faced taiko drum hull!
    with mb.xf(Matrix.Translation((0, 0, h + 1.2)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
        mb.lathe([(4.6, -5.2), (5.2, -3.4), (5.2, 3.4), (4.6, 5.2)], _q(hq, 12, 8), "cloth_black", smooth=False)
        mb.sphere((0, 0, -5.2), (4.2, 4.2, 0.8), _q(hq, 10, 6), 3, "ember", smooth=False)
        mb.sphere((0, 0, 5.2), (4.2, 4.2, 0.8), _q(hq, 10, 6), 3, "lightning", smooth=False)
    # Outer halo ring carrying 6 radial golden Tesla-gong thunder drums!
    _torus_ring(mb, 0, 0.0, h + 1.2, 8.6, 0.48, _q(hq, 14, 8), 4, "gold", rot_x=math.pi / 2)
    for k in range(6):
        a = 2 * math.pi * k / 6
        gx, gz = 8.6 * math.cos(a), h + 1.2 + 8.6 * math.sin(a)
        mb.tube((0, 0.0, h + 1.2), (gx, 0.0, gz), 0.26, 0.22, 4, "gold")
        mb.sphere((gx, 0.0, gz), (1.35, 1.35, 1.35), 6, 4, "lightning" if k % 2 else "ember", smooth=False)
    _std_ship_finish(mb, length, half_w + 1.2, h + 1.2, h + 6.5, 5.2, h + 7.2, hq, props=2, core_z=h + 1.2)


def abyssal_kraken(mb, hq):
    """Domed riveted-copper bathysphere hull trailing 6 articulated grasping iron kraken tentacles."""
    length, half_w, h = 23.0, 4.4, 3.6
    # Huge domed riveted-copper diving-bell carapace hull!
    mb.sphere((0, -2.6, h + 1.8), (4.8, 6.2, 4.4), _q(hq, 12, 7), _q(hq, 7, 4), "rust", smooth=hq)
    _torus_ring(mb, 0, -2.6, h + 0.6, 4.9, 0.45, _q(hq, 12, 7), 4, "brass")
    # Glowing sea-teal front bathysphere viewport!
    mb.tube((0, -7.8, h + 2.0), (0, -9.8, h + 2.0), 2.3, 2.0, _q(hq, 8, 5), "iron")
    mb.sphere((0, -9.5, h + 2.0), 1.65, 6, 4, "liftstone", smooth=False)
    # Six curving iron kraken tentacles sweeping aggressively astern & upward!
    for i in range(6):
        a = -math.pi * 0.45 + i * (math.pi * 0.90 / 5)
        tx, tz = math.sin(a) * 4.6, h + 0.8 + math.cos(a) * 2.2
        mb.path([
            (tx * 0.7, 2.2, tz),
            (tx * 1.4, 7.6, tz + (1.8 if i % 2 else -1.8)),
            (tx * 1.9, 13.4, tz + (4.2 if i % 2 else -0.4)),
            (tx * 1.3, 16.4, tz + (6.0 if i % 2 else 2.2)),
        ], [0.85, 0.62, 0.36, 0.14], _q(hq, 5, 4), "rust_dark" if i % 2 else "iron")
    _std_ship_finish(mb, length, half_w, h + 0.8, h + 5.8, 5.0, h + 6.4, hq, props=2)


def void_eclipse(mb, hq):
    """Twin counter-angled black-and-violet halo rings orbiting a suspended dark rift crystal core."""
    length, half_w, h = 21.0, 4.0, 3.6
    # Dark suspended obsidian rift core diamond.
    mb.sphere((0, 0.0, h + 2.6), (2.6, 4.8, 2.6), _q(hq, 8, 5), _q(hq, 5, 3), "abyss", smooth=False)
    mb.sphere((0, 0.0, h + 2.6), (1.8, 1.8, 3.8), _q(hq, 7, 4), 4, "plasma", smooth=False)
    # Twin giant counter-tilted eclipse halo rings!
    _torus_ring(mb, 0, 0.0, h + 2.6, 7.6, 0.68, _q(hq, 14, 8), 5, "abyss", rot_x=0.42, rot_y=0.48)
    _torus_ring(mb, 0, 0.0, h + 2.6, 6.2, 0.45, _q(hq, 14, 8), 5, "plasma", rot_x=-0.52, rot_y=-0.42)
    # Sharp forward void-lancet prongs!
    for sgn in (-1, 1):
        _crystal_spire(mb, (sgn * 3.4, -3.2, h + 2.4), (sgn * 2.4, -12.6, h + 2.6), 0.72, 0.38, 4, "plasma")
    _std_ship_finish(mb, length, half_w + 1.0, h + 1.6, h + 6.5, 4.5, h + 7.2, hq, props=2, core_z=h + 2.6)


# ---- Layer 5: stratum -----------------------------------------------------------------------

def solar_barque(mb, hq):
    """Upturned lotus-prow golden Egyptian solar barque with horned sun-disc & gilded obelisk shrine."""
    length, half_w, h = 24.0, 3.8, 3.2
    _basic_hull(mb, length, half_w, h, hq, ["navy", "gold", "enamel", "gold"], "enamel", bow_t=0.40, stern_taper=0.40)
    # Soaring upturned lotus bow & stern!
    for sgn_y in (-1, 1):
        mb.path([(0, sgn_y * 10.6, h), (0, sgn_y * 14.2, h + 4.4), (0, sgn_y * 13.4, h + 7.4)], [1.1, 0.62, 0.28], 5, "gold")
        mb.sphere((0, sgn_y * 13.2, h + 7.6), (1.3, 1.3, 0.8), 6, 3, "gold", smooth=False)
    # Gilded obelisk temple shrine midship.
    mb.box((0, 3.8, h + 2.2), (4.2, 5.2, 3.8), "enamel")
    mb.path([(0, 3.8, h + 4.0), (0, 3.8, h + 9.4)], [1.2, 0.14], 4, "gold")
    # Iconic giant horned solar disc mid-bow!
    for sgn in (-1, 1):
        mb.path([(sgn * 0.8, -2.8, h + 1.8), (sgn * 4.4, -2.8, h + 5.8), (sgn * 3.4, -2.8, h + 10.6)], [0.52, 0.44, 0.18], 5, "gold")
    mb.sphere((0, -2.8, h + 6.4), (2.9, 1.4, 2.9), _q(hq, 10, 6), _q(hq, 6, 4), "ember", smooth=hq)
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 7.0, 5.2, h + 8.5, hq, props=2)


def sky_trireme(mb, hq):
    """Ivory marble & bronze classical trireme with 3 tiers of golden sky-oars & colonnaded stern."""
    length, half_w, h = 24.0, 3.8, 3.4
    _basic_hull(mb, length, half_w, h, hq, ["gold_dark", "enamel", "gold", "enamel"], "enamel", bow_t=0.38, stern_taper=0.28)
    # Classic triple-pronged bronze beak ram at bow!
    mb.box((0, -12.6, h * 0.48), (2.2, 3.8, 1.6), "gold", top_scale=0.65)
    # Three tiers of sweeping golden sky-oars along both flanks!
    for sgn in (-1, 1):
        for tier in range(3):
            for k in range(_q(hq, 5, 3)):
                oy = -5.2 + k * 2.5
                oz = h * (0.45 + tier * 0.24)
                mb.tube((sgn * (half_w * 0.92), oy, oz), (sgn * (half_w + 4.8), oy + 1.6, oz - 1.8), 0.14, 0.18, 4, "gold")
    # Colonnaded Parthenon marble stern temple!
    mb.box((0, 6.2, h + 0.6), (5.8, 6.2, 0.8), "enamel")
    for cx in (-2.2, 0.0, 2.2):
        for cy in (3.8, 8.4):
            mb.tube((cx, cy, h + 0.9), (cx, cy, h + 4.4), 0.34, 0.30, 5, "enamel")
    mb.plate([(-3.2, 3.2, h + 4.4), (3.2, 3.2, h + 4.4), (0, 3.2, h + 6.4)], 6.4, "gold")
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 5.5, 6.2, h + 6.6, hq, props=2)


def peacock_palace(mb, hq):
    """Triple-domed emerald & gold Mughal pavilion barge with giant fanned peacock-tail stern."""
    length, half_w, h = 23.0, 4.4, 3.4
    _basic_hull(mb, length, half_w, h, hq, ["gold_dark", "faction_a", "enamel", "gold"], "enamel")
    # Triple emerald-and-gold lotus palace domes!
    for dy, dr, dh, dc in ((-4.0, 2.0, 3.8, "gold"), (0.4, 3.0, 5.4, "faction_a"), (4.6, 2.0, 3.8, "gold")):
        mb.box((0, dy, h + 1.2), (dr * 1.8, dr * 1.8, 2.2), "enamel")
        with mb.xf(Matrix.Translation((0, dy, h + 2.2))):
            mb.lathe([(dr * 0.9, 0.0), (dr * 1.15, dh * 0.36), (dr * 0.65, dh * 0.72), (0.14, dh)], _q(hq, 10, 6), dc, smooth=hq)
    # Iconic giant fanned emerald-and-gold gem-studded peacock tail rising at stern!
    n = _q(hq, 9, 5)
    for i in range(n):
        a = -1.22 + 2.44 * i / max(1, n - 1)
        tx, tz = 9.4 * math.sin(a), h + 1.8 + 9.4 * math.cos(a)
        mb.tube((0, 9.2, h + 1.4), (tx, 10.6, tz), 0.24, 0.14, 4, "gold")
        mb.sphere((tx, 10.6, tz), (1.35, 0.45, 1.45), 6, 3, "faction_a", smooth=False)
        mb.sphere((tx, 10.2, tz), 0.62, 5, 3, "liftstone" if i % 2 == 0 else "gem_blue", smooth=False)
    _std_ship_finish(mb, length, half_w, h + 0.3, h + 6.5, 5.0, h + 8.5, hq, props=2)


def celestial_astrolabe(mb, hq):
    """Three tilted interlocking golden zodiac armillary rings cradling a sapphire observatory hull."""
    length, half_w, h = 21.0, 4.0, 3.8
    # Sapphire glass observatory sphere hull!
    mb.sphere((0, 0.0, h + 2.6), (3.6, 5.2, 3.6), _q(hq, 12, 7), _q(hq, 6, 4), "gem_blue", smooth=hq)
    # Three massive interlocking tilted golden armillary rings!
    _torus_ring(mb, 0, 0.0, h + 2.6, 7.6, 0.48, _q(hq, 14, 8), 5, "gold", rot_x=0.0, rot_y=0.0)
    _torus_ring(mb, 0, 0.0, h + 2.6, 7.2, 0.42, _q(hq, 14, 8), 5, "brass", rot_x=math.pi / 2, rot_y=0.45)
    _torus_ring(mb, 0, 0.0, h + 2.6, 6.8, 0.38, _q(hq, 14, 8), 5, "gold", rot_x=math.pi / 3, rot_y=-0.65)
    # Forward brass celestial telescope prow & glowing zenith star!
    mb.tube((0, -4.6, h + 2.6), (0, -11.8, h + 3.2), 0.85, 0.55, 6, "brass")
    mb.sphere((0, 0.0, h + 10.6), 1.05, 6, 4, "liftstone", smooth=False)
    _std_ship_finish(mb, length, half_w + 1.2, h + 1.6, h + 7.0, 4.8, h + 9.2, hq, props=2, core_z=h + 2.6)


def dawn_phoenix(mb, hq):
    """Crimson-and-gold double-tiered flame-wing warship with proud crested phoenix head prow."""
    length, half_w, h = 23.0, 3.4, 3.2
    _basic_hull(mb, length, half_w, h, hq, ["faction_a", "gold", "ember", "enamel"], "enamel", bow_t=0.38, stern_taper=0.38)
    # Proud soaring golden phoenix head & blazing crown crest!
    mb.path([(0, -9.8, h + 0.8), (0, -13.4, h + 4.8), (0, -15.6, h + 5.6)], [1.1, 0.72, 0.24], 5, "gold")
    _crystal_spire(mb, (0, -13.0, h + 5.2), (0, -11.2, h + 9.0), 0.58, 0.32, 4, "ember")
    # Double-tiered blazing crimson-and-gold feathered flame wings!
    for sgn in (-1, 1):
        for tier, (span, lift, col) in enumerate(((12.4, 4.8, "ember"), (9.8, 7.6, "gold"))):
            mb.plate([(sgn * 2.2, -3.6 + tier * 1.4, h + 1.2), (sgn * span, 0.8 + tier * 1.2, h + lift), (sgn * span * 0.82, 5.2 + tier * 1.2, h + lift * 0.72), (sgn * 2.0, 3.8, h + 0.8)], 0.22, col)
    # Blazing golden phoenix tail-plume streamers aft!
    for sgn in (-1, 0, 1):
        mb.path([(sgn * 1.2, 9.6, h + 1.0), (sgn * 3.0, 14.4, h + 3.2), (sgn * 3.8, 17.6, h + 1.8)], [0.55, 0.42, 0.14], 4, "ember" if sgn == 0 else "gold")
    _std_ship_finish(mb, length, half_w + 1.0, h + 0.3, h + 5.5, 5.5, h + 6.0, hq, props=2)


def crystal_opera(mb, hq):
    """Inverted multi-tier glowing crystal-prism chandelier suspended under vaulted gilded opera roof."""
    length, half_w, h = 22.0, 4.6, 3.6
    # Vaulted gilded Baroque opera-house upper canopy!
    mb.box((0, 0.0, h + 3.8), (half_w * 2.0, length * 0.78, 1.8), "velvet")
    mb.sphere((0, 0.0, h + 4.8), (half_w * 0.96, length * 0.40, 2.8), _q(hq, 12, 7), _q(hq, 6, 4), "gold", smooth=hq)
    # Inverted multi-tier glowing crystal-prism chandelier hull hanging underneath!
    for tier, (r, tz, dz, c) in enumerate(((4.2, h + 2.4, 1.6, "gold"), (3.0, h + 0.2, 1.8, "lightning"), (1.8, h - 2.0, 2.0, "liftstone"))):
        _torus_ring(mb, 0, 0.0, tz, r, 0.36, _q(hq, 12, 6), 4, "gold")
        for k in range(_q(hq, 8, 4)):
            a = 2 * math.pi * k / _q(hq, 8, 4)
            _crystal_spire(mb, (r * math.cos(a), r * math.sin(a), tz), (r * 0.85 * math.cos(a), r * 0.85 * math.sin(a), tz - dz), 0.36, 0.20, 4, c)
    _crystal_spire(mb, (0, 0.0, h - 2.4), (0, 0.0, h - 6.2), 1.4, 0.8, 5, "lightning")
    _std_ship_finish(mb, length, half_w, h + 3.2, h + 6.5, 5.2, h + 7.2, hq, props=2, prop_z=h + 2.8)


PIRATE_SHIPS = {
    "SM_Ship_SmelterBarge": smelter_barge,
    "SM_Ship_SootDredger": soot_dredger,
    "SM_Ship_ChimeCatamaran": chime_catamaran,
    "SM_Ship_JawboneSkiff": jawbone_skiff,
    "SM_Ship_RatchetHopper": ratchet_hopper,
    "SM_Ship_AlembicLugger": alembic_lugger,
    "SM_Ship_MatadorXebec": matador_xebec,
    "SM_Ship_OrigamiCrane": origami_crane,
    "SM_Ship_SaffronDhow": saffron_dhow,
    "SM_Ship_CarnivalGondola": carnival_gondola,
    "SM_Ship_CloudOutrigger": cloud_outrigger,
    "SM_Ship_BrassAlbatross": brass_albatross,
    "SM_Ship_FrostDrakkar": frost_drakkar,
    "SM_Ship_MidnightBelfry": midnight_belfry,
    "SM_Ship_MoonKite": moon_kite,
    "SM_Ship_LunaMoth": luna_moth,
    "SM_Ship_WingedHussar": winged_hussar,
    "SM_Ship_GrandPendulum": grand_pendulum,
    "SM_Ship_CalderaAnvil": caldera_anvil,
    "SM_Ship_BansheeHarp": banshee_harp,
    "SM_Ship_CarrionRaven": carrion_raven,
    "SM_Ship_ThunderDrum": thunder_drum,
    "SM_Ship_AbyssalKraken": abyssal_kraken,
    "SM_Ship_VoidEclipse": void_eclipse,
    "SM_Ship_SolarBarque": solar_barque,
    "SM_Ship_SkyTrireme": sky_trireme,
    "SM_Ship_PeacockPalace": peacock_palace,
    "SM_Ship_CelestialAstrolabe": celestial_astrolabe,
    "SM_Ship_DawnPhoenix": dawn_phoenix,
    "SM_Ship_CrystalOpera": crystal_opera,
}


PIRATE_SHIP_FACTIONS = {
    "SM_Ship_SmelterBarge": "Scrap",
    "SM_Ship_SootDredger": "Scrap",
    "SM_Ship_ChimeCatamaran": "Nomad",
    "SM_Ship_JawboneSkiff": "Scrap",
    "SM_Ship_RatchetHopper": "Scrap",
    "SM_Ship_AlembicLugger": "Shadow",
    "SM_Ship_MatadorXebec": "Crimson",
    "SM_Ship_OrigamiCrane": "Crimson",
    "SM_Ship_SaffronDhow": "Gilded",
    "SM_Ship_CarnivalGondola": "Syndicate",
    "SM_Ship_CloudOutrigger": "Azure",
    "SM_Ship_BrassAlbatross": "Azure",
    "SM_Ship_FrostDrakkar": "Azure",
    "SM_Ship_MidnightBelfry": "Warden",
    "SM_Ship_MoonKite": "Obsidian",
    "SM_Ship_LunaMoth": "Sorcerer",
    "SM_Ship_WingedHussar": "Crimson",
    "SM_Ship_GrandPendulum": "Gilded",
    "SM_Ship_CalderaAnvil": "Obsidian",
    "SM_Ship_BansheeHarp": "Sorcerer",
    "SM_Ship_CarrionRaven": "Shadow",
    "SM_Ship_ThunderDrum": "Obsidian",
    "SM_Ship_AbyssalKraken": "Obsidian",
    "SM_Ship_VoidEclipse": "Shadow",
    "SM_Ship_SolarBarque": "Gilded",
    "SM_Ship_SkyTrireme": "Gilded",
    "SM_Ship_PeacockPalace": "Emerald",
    "SM_Ship_CelestialAstrolabe": "Azure",
    "SM_Ship_DawnPhoenix": "Crimson",
    "SM_Ship_CrystalOpera": "Gilded",
}
