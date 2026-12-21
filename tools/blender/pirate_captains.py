"""Thirty unique Free Skies pirate captains (six per jetstream layer).

Each captain uses the standard 22-bone crew skeleton and clips via story_characters.Hero,
with bespoke silhouette features bound cleanly to head/chest/pelvis/arms so every captain
reads immediately at phone size and stays well inside the hero mobile triangle budget
(HQ <= 4500, LQ <= 1500, 1 shared palette material).
"""
import math
from mathutils import Matrix

from story_characters import Hero, _at


def _q(ctx, high, low):
    return high if ctx.hq else low


def _torus(ctx, bone, center, major_r, minor_r, sides, r_sides, color, rx=0.0, ry=0.0, rz=0.0):
    xf = Matrix.Translation(_at(ctx, *center))
    if rx:
        xf = xf @ Matrix.Rotation(rx, 4, "X")
    if ry:
        xf = xf @ Matrix.Rotation(ry, 4, "Y")
    if rz:
        xf = xf @ Matrix.Rotation(rz, 4, "Z")
    s = ctx.s
    rings = []
    for i in range(sides):
        th = 2 * math.pi * i / sides
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(r_sides):
            ph = 2 * math.pi * j / r_sides
            r = (major_r + minor_r * math.cos(ph)) * s
            z = minor_r * math.sin(ph) * s
            ring.append((r * ct, r * st, z))
        rings.append(ring)
    rings.append(rings[0])
    with ctx.mb.bound_to(bone):
        with ctx.mb.xf(xf):
            ctx.mb.loft(rings, color, caps=(False, False), smooth=ctx.hq)


def _feather_wing(ctx, sign, root, span, height, back_y, count, col_a, col_b, spar_col="gold"):
    """Swept fan of angled feather plates bound to chest."""
    with ctx.mb.bound_to("chest"):
        rx, ry, rz = root
        ctx.mb.tube(
            _at(ctx, rx, ry, rz),
            _at(ctx, rx + sign * span * 0.85, ry + back_y * 0.8, rz + height * 0.65),
            0.032 * ctx.s, 0.015 * ctx.s, sides=4, color=spar_col,
        )
        n = count if ctx.hq else max(2, count // 2)
        for i in range(n):
            u = i / max(1, n - 1)
            tx = rx + sign * (span * (0.28 + 0.72 * u))
            ty = ry + back_y * (0.35 + 0.65 * u)
            tz = rz + height * (0.15 + 0.85 * u) - 0.14 * (1 - u)
            bx = rx + sign * (span * (0.18 + 0.35 * u))
            by = ry + back_y * 0.25
            bz = rz - 0.12 * (1 - u)
            c = col_a if i % 2 == 0 else col_b
            ctx.mb.plate(
                [
                    _at(ctx, bx, by, bz),
                    _at(ctx, bx + sign * 0.06, by, bz - 0.08),
                    _at(ctx, tx, ty, tz),
                    _at(ctx, tx - sign * 0.04, ty, tz + 0.07),
                ],
                0.025 * ctx.s, c,
            )


def _mantle(ctx, col_outer, col_inner="gold", length=0.66, spread=0.34, back=0.22):
    """Short angled shoulder-cape bound to chest."""
    rows = [
        (0.24 * ctx.w, -0.10, 0.18),
        (spread * ctx.w, -length * 0.55, back),
        (spread * 1.18 * ctx.w, -length, back + 0.08),
    ]
    sides = _q(ctx, 5, 3)
    rings = []
    for rx, dz, by in rows:
        ring = []
        for j in range(sides):
            a = math.pi * (0.08 + 0.84 * j / max(1, sides - 1))
            ring.append(_at(ctx, rx * math.cos(a), 0.10 + by * math.sin(a), dz))
        rings.append(ring)
    with ctx.mb.bound_to("chest"):
        ctx.mb.loft(rings, col_outer, caps=(False, False), smooth=ctx.hq, closed=False)
        if ctx.hq:
            ctx.mb.box(_at(ctx, 0, -0.02, -0.16), (0.38 * ctx.w * ctx.s, 0.06 * ctx.s, 0.06 * ctx.s), col_inner)


def _shoulder_pauldron(ctx, sign, r, col, trim=None):
    bone = "upper_arm.L" if sign > 0 else "upper_arm.R"
    with ctx.mb.bound_to(bone):
        ctx.mb.sphere(_at(ctx, sign * 0.25 * ctx.w, 0.0, -0.22), (r * ctx.s, r * 0.9 * ctx.s, r * 0.72 * ctx.s), _q(ctx, 6, 4), _q(ctx, 4, 3), col, smooth=ctx.hq)
        if trim and ctx.hq:
            ctx.mb.box(_at(ctx, sign * 0.28 * ctx.w, 0.0, -0.28), (r * 1.3 * ctx.s, r * 1.2 * ctx.s, 0.035 * ctx.s), trim)


def _hair_base(ctx, color=None):
    c = color or ctx.hero.hair
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.04, 0.06), 0.205 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), c, smooth=ctx.hq)


def _mask_plate(ctx, col, z=-0.04, w=0.14, h=0.13):
    with ctx.mb.bound_to("head"):
        ctx.mb.box(_at(ctx, 0, -0.175, z), (w * 2 * ctx.s, 0.05 * ctx.s, h * 2 * ctx.s), col, top_scale=0.88)


def _tall_hat(ctx, brim_r, crown_r0, crown_r1, height, hat_col, band_col=None):
    with ctx.mb.bound_to("head"):
        xf = Matrix.Translation(_at(ctx, 0, 0.01, 0.14))
        with ctx.mb.xf(xf):
            ctx.mb.lathe([(brim_r * ctx.s, 0.0), (brim_r * ctx.s, 0.03 * ctx.s), (crown_r0 * ctx.s, 0.035 * ctx.s)], _q(ctx, 8, 5), hat_col, smooth=False)
            ctx.mb.lathe([(crown_r0 * ctx.s, 0.03 * ctx.s), (crown_r1 * ctx.s, height * ctx.s)], _q(ctx, 8, 5), hat_col, smooth=ctx.hq)
            if band_col:
                ctx.mb.lathe([((crown_r0 + 0.012) * ctx.s, 0.035 * ctx.s), ((crown_r0 + 0.012) * ctx.s, 0.085 * ctx.s)], _q(ctx, 8, 5), band_col, smooth=False)


# ---- Layer 1: scrapwinds --------------------------------------------------------------------

def feat_kora_rivet(ctx):
    """Blast-furnace matriarch: shaved sides with jet-black braided mohawk threaded with gold hex-nuts,
    riveted iron gorget, steel furnace-grate chestplate, molten-vent pauldrons, and twin shoulder smokestacks."""
    with ctx.mb.bound_to("head"):
        # Bold jet-black braided mohawk crest along crown centerline studded with gold hex-nuts (shaved sides).
        pts = [
            _at(ctx, 0.0, -0.14, 0.21),
            _at(ctx, 0.0, -0.02, 0.27),
            _at(ctx, 0.0, 0.14, 0.23),
            _at(ctx, 0.0, 0.24, 0.04),
            _at(ctx, 0.0, 0.22, -0.14),
        ]
        ctx.mb.path(pts, [0.062 * ctx.s, 0.078 * ctx.s, 0.076 * ctx.s, 0.062 * ctx.s, 0.036 * ctx.s], _q(ctx, 6, 4), "hair_black")
        for k, at in enumerate(pts[:4] if ctx.hq else pts[:3]):
            ctx.mb.sphere(at, (0.048 * ctx.s, 0.048 * ctx.s, 0.048 * ctx.s), 6, 3, "gold" if k % 2 == 1 else "brass", smooth=False)
    # Heavy riveted iron & brass blast-collar gorget.
    _torus(ctx, "chest", (0.0, -0.02, -0.14), 0.24, 0.052, _q(ctx, 10, 6), 4, "iron", rx=0.14)
    if ctx.hq:
        _torus(ctx, "chest", (0.0, -0.03, -0.16), 0.26, 0.022, 8, 4, "brass", rx=0.14)
    # Massive twin furnace-grate shoulder pauldrons glowing molten orange inside.
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.18, "iron", "ember")
    with ctx.mb.bound_to("chest"):
        # Heavy steel blast-furnace cuirass with glowing molten furnace grate slit.
        ctx.mb.box(_at(ctx, 0.0, -0.17, -0.44), (0.40 * ctx.w * ctx.s, 0.08 * ctx.s, 0.50 * ctx.s), "steel", top_scale=0.90)
        ctx.mb.box(_at(ctx, 0.0, -0.215, -0.34), (0.20 * ctx.w * ctx.s, 0.03 * ctx.s, 0.08 * ctx.s), "ember")
        if ctx.hq:
            for bx in (-0.06, 0.0, 0.06):
                ctx.mb.box(_at(ctx, bx * ctx.w, -0.228, -0.34), (0.022 * ctx.s, 0.025 * ctx.s, 0.095 * ctx.s), "iron")
        # Twin vertical riveted iron foundry smokestacks rising behind shoulders!
        for sgn in (-1, 1):
            ctx.mb.tube(_at(ctx, sgn * 0.20, 0.24, -0.42), _at(ctx, sgn * 0.24, 0.28, 0.34), 0.068 * ctx.s, 0.052 * ctx.s, _q(ctx, 7, 5), "iron")
            ctx.mb.tube(_at(ctx, sgn * 0.236, 0.275, 0.28), _at(ctx, sgn * 0.246, 0.285, 0.36), 0.076 * ctx.s, 0.076 * ctx.s, _q(ctx, 7, 5), "rust")
            ctx.mb.sphere(_at(ctx, sgn * 0.246, 0.285, 0.36), 0.044 * ctx.s, 5, 3, "ember", smooth=False)


def feat_burl_chimney(ctx):
    """Chimney-sweep smog-diver: crooked stovepipe chimney hat with glowing flue & brass respirator."""
    _tall_hat(ctx, 0.25, 0.15, 0.17, 0.42, "iron", "brass")
    with ctx.mb.bound_to("head"):
        # Chimney cap rim + ember glow inside top.
        ctx.mb.box(_at(ctx, 0, 0.01, 0.58), (0.22 * ctx.s, 0.22 * ctx.s, 0.04 * ctx.s), "rust_dark")
        ctx.mb.sphere(_at(ctx, 0, 0.01, 0.55), 0.06 * ctx.s, 5, 3, "ember", smooth=False)
        # Brass respirator mask covering mouth/chin.
        _mask_plate(ctx, "brass", z=-0.06, w=0.11, h=0.09)
        for sgn in (-1, 1):
            ctx.mb.sphere(_at(ctx, sgn * 0.11, -0.20, -0.07), 0.055 * ctx.s, 5, 3, "iron_light", smooth=False)
        # Bushy soot-gray beard tufts.
        ctx.mb.box(_at(ctx, 0, -0.10, -0.22), (0.20 * ctx.s, 0.14 * ctx.s, 0.14 * ctx.s), "hair_gray", top_scale=0.75)
    with ctx.mb.bound_to("chest"):
        # Dual back soot-filter tanks.
        for sgn in (-1, 1):
            ctx.mb.tube(_at(ctx, sgn * 0.14, 0.24, -0.62), _at(ctx, sgn * 0.14, 0.24, -0.12), 0.08 * ctx.s, 0.08 * ctx.s, _q(ctx, 6, 4), "rust")
            ctx.mb.sphere(_at(ctx, sgn * 0.14, 0.24, -0.10), 0.075 * ctx.s, 5, 3, "brass", smooth=False)


def feat_zara_chime(ctx):
    """Scrapyard wind-mystic: brass chime-rod crown, draped scrap-poncho, dangling resonance pipes."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # Brass circlet + 5 upright tuning-rod antennas.
        _torus(ctx, "head", (0, 0.01, 0.14), 0.205, 0.02, _q(ctx, 10, 6), 4, "brass")
        n = 5 if ctx.hq else 3
        for i in range(n):
            a = -0.9 + 1.8 * i / max(1, n - 1)
            x, y = 0.19 * math.sin(a), -0.04 + 0.16 * (1 - math.cos(a))
            h = 0.28 + 0.10 * (i == n // 2)
            ctx.mb.tube(_at(ctx, x, y, 0.15), _at(ctx, x * 1.2, y + 0.04, 0.15 + h), 0.016 * ctx.s, 0.010 * ctx.s, 4, "gold")
            ctx.mb.sphere(_at(ctx, x * 1.2, y + 0.04, 0.15 + h), 0.028 * ctx.s, 4, 3, "liftstone", smooth=False)
    _mantle(ctx, "faction_a", "brass", length=0.58, spread=0.40, back=0.22)
    if ctx.hq:
        with ctx.mb.bound_to("chest"):
            for i in (-2, -1, 1, 2):
                ctx.mb.tube(_at(ctx, i * 0.09, -0.20, -0.22), _at(ctx, i * 0.09, -0.20, -0.46 - abs(i) * 0.04), 0.016 * ctx.s, 0.016 * ctx.s, 4, "brass")


def feat_barnaby_tusk(ctx):
    """Bog-cloud sky-whaler: bone-tusk pauldrons, curved tusk-trimmed hat, heavy rope baldric."""
    _hair_base(ctx, "hair_brown")
    with ctx.mb.bound_to("head"):
        # Low-crowned whaler tricorne with pair of curved ivory tusks sweeping forward.
        ctx.mb.box(_at(ctx, 0, 0.0, 0.16), (0.44 * ctx.s, 0.36 * ctx.s, 0.11 * ctx.s), "leather_dark", top_scale=0.68)
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.16, -0.05, 0.16), _at(ctx, sgn * 0.28, -0.16, 0.24), _at(ctx, sgn * 0.22, -0.28, 0.32)], [0.04 * ctx.s, 0.028 * ctx.s, 0.01 * ctx.s], 4, "enamel")
        # Thick jaw beard.
        ctx.mb.box(_at(ctx, 0, -0.10, -0.20), (0.24 * ctx.s, 0.16 * ctx.s, 0.18 * ctx.s), "hair_brown", top_scale=0.72)
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.16, "enamel", "leather")
        with ctx.mb.bound_to("chest"):
            # Rib-bone trophy spikes on collar.
            ctx.mb.path([_at(ctx, sgn * 0.22, 0.02, -0.14), _at(ctx, sgn * 0.34, 0.08, 0.04), _at(ctx, sgn * 0.36, 0.12, 0.16)], [0.036 * ctx.s, 0.022 * ctx.s, 0.008 * ctx.s], 4, "parchment")


def feat_pip_knuckle(ctx):
    """Urchin clockwork tinkerer: oversized glowing brass goggles, ear-flaps, coiled spring-pack."""
    _hair_base(ctx, "hair_blond")
    with ctx.mb.bound_to("head"):
        # Leather aviator cap + huge protruding dual brass goggles.
        ctx.mb.box(_at(ctx, 0, -0.14, 0.11), (0.34 * ctx.s, 0.08 * ctx.s, 0.06 * ctx.s), "leather")
        for sgn in (-1, 1):
            ctx.mb.tube(_at(ctx, sgn * 0.09, -0.16, 0.12), _at(ctx, sgn * 0.09, -0.24, 0.12), 0.078 * ctx.s, 0.072 * ctx.s, _q(ctx, 7, 5), "brass")
            ctx.mb.sphere(_at(ctx, sgn * 0.09, -0.24, 0.12), 0.052 * ctx.s, 5, 3, "liftstone", smooth=False)
            ctx.mb.box(_at(ctx, sgn * 0.21, 0.0, -0.05), (0.06 * ctx.s, 0.12 * ctx.s, 0.18 * ctx.s), "leather")
    with ctx.mb.bound_to("chest"):
        # Clockwork spring-coil backpack + tiny brass gear halo behind neck.
        ctx.mb.box(_at(ctx, 0, 0.22, -0.40), (0.30 * ctx.s, 0.16 * ctx.s, 0.38 * ctx.s), "brass")
        _torus(ctx, "chest", (0, 0.31, -0.34), 0.16, 0.032, _q(ctx, 10, 6), 4, "gold", rx=math.pi / 2)


def feat_mordo_vat(ctx):
    """Acid-swamp alchemist: pointed plague-hood cowl, bubbling emerald glass vat-backpack."""
    with ctx.mb.bound_to("head"):
        # Deep pointed alchemist cowl hiding brow.
        ctx.mb.sphere(_at(ctx, 0, 0.04, 0.06), 0.235 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "cloth_black", smooth=ctx.hq)
        ctx.mb.path([_at(ctx, 0, 0.08, 0.22), _at(ctx, 0, 0.24, 0.32), _at(ctx, 0, 0.42, 0.20)], [0.16 * ctx.s, 0.10 * ctx.s, 0.02 * ctx.s], _q(ctx, 6, 4), "cloth_black")
        _mask_plate(ctx, "iron", z=-0.05, w=0.11, h=0.10)
    with ctx.mb.bound_to("chest"):
        # Oversized glowing emerald acid vat strapped to back.
        ctx.mb.tube(_at(ctx, 0, 0.28, -0.68), _at(ctx, 0, 0.28, -0.10), 0.18 * ctx.s, 0.18 * ctx.s, _q(ctx, 8, 5), "toxic")
        ctx.mb.tube(_at(ctx, 0, 0.28, -0.72), _at(ctx, 0, 0.28, -0.64), 0.20 * ctx.s, 0.20 * ctx.s, _q(ctx, 8, 5), "brass")
        ctx.mb.tube(_at(ctx, 0, 0.28, -0.14), _at(ctx, 0, 0.28, -0.06), 0.20 * ctx.s, 0.20 * ctx.s, _q(ctx, 8, 5), "brass")
        if ctx.hq:
            ctx.mb.sphere(_at(ctx, 0, 0.28, -0.02), 0.10 * ctx.s, 6, 3, "glass", smooth=True)
    _mantle(ctx, "cloth_black", "toxic", length=0.62, spread=0.34, back=0.18)


# ---- Layer 2: jetstream ---------------------------------------------------------------------

def feat_diego_solano(ctx):
    """Castilian sky-matador: black montera hat with side knobs, gold-braided bolero & crimson cape."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # Wide-lobed matador montera hat.
        ctx.mb.box(_at(ctx, 0, 0.0, 0.18), (0.30 * ctx.s, 0.24 * ctx.s, 0.10 * ctx.s), "cloth_black")
        for sgn in (-1, 1):
            ctx.mb.sphere(_at(ctx, sgn * 0.22, 0.0, 0.14), (0.10 * ctx.s, 0.13 * ctx.s, 0.08 * ctx.s), _q(ctx, 6, 4), 3, "cloth_black", smooth=False)
        # Sharp pencil moustache.
        ctx.mb.box(_at(ctx, 0, -0.19, -0.06), (0.16 * ctx.s, 0.03 * ctx.s, 0.025 * ctx.s), "hair_black")
    _shoulder_pauldron(ctx, 1, 0.14, "gold", "faction_a")
    _shoulder_pauldron(ctx, -1, 0.14, "gold", "faction_a")
    with ctx.mb.bound_to("chest"):
        # Asymmetric swept scarlet matador cape draped across left side.
        ctx.mb.plate([
            _at(ctx, -0.26, -0.08, -0.16),
            _at(ctx, 0.30, 0.12, -0.16),
            _at(ctx, 0.42, 0.34, -0.84),
            _at(ctx, -0.20, 0.22, -0.88),
        ], 0.035 * ctx.s, "faction_a")
        ctx.mb.box(_at(ctx, 0, -0.165, -0.40), (0.28 * ctx.s, 0.04 * ctx.s, 0.38 * ctx.s), "gold")


def feat_mei_ling(ctx):
    """Eastern origami wind-mage: geometric folded-fan crown, wide crimson sleeves & lantern sash."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # Dramatic pleated paper-fan halo behind crown.
        n = 7 if ctx.hq else 4
        for i in range(n):
            a = -1.25 + 2.5 * i / max(1, n - 1)
            x, z = 0.24 * math.sin(a), 0.12 + 0.24 * math.cos(a)
            col = "faction_a" if i % 2 == 0 else "enamel"
            ctx.mb.plate([_at(ctx, 0, 0.12, 0.12), _at(ctx, x - 0.04, 0.14, z), _at(ctx, x + 0.04, 0.14, z)], 0.025 * ctx.s, col)
    _mantle(ctx, "faction_a", "gold", length=0.72, spread=0.42, back=0.22)
    with ctx.mb.bound_to("chest"):
        # Gold obi waist sash + hanging red lantern tassel.
        ctx.mb.box(_at(ctx, 0, 0.0, -0.62), (0.42 * ctx.w * ctx.s, 0.28 * ctx.g * ctx.s, 0.12 * ctx.s), "gold")
        ctx.mb.sphere(_at(ctx, 0.26, -0.06, -0.78), (0.06 * ctx.s, 0.06 * ctx.s, 0.09 * ctx.s), 5, 3, "ember", smooth=False)


def feat_tariq_saffron(ctx):
    """Desert spice-corsair: sculpted saffron turban with ruby-gem plume, flowing white mantle."""
    with ctx.mb.bound_to("head"):
        # Broad pleated turban wrapping crown.
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.15), (0.29 * ctx.s, 0.29 * ctx.s, 0.18 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "amber", smooth=ctx.hq)
        _torus(ctx, "head", (0, 0.01, 0.10), 0.24, 0.045, _q(ctx, 8, 5), 4, "gold")
        # Front ruby clasp + upright white feather plume.
        ctx.mb.sphere(_at(ctx, 0, -0.25, 0.18), 0.055 * ctx.s, 5, 3, "gem_red", smooth=False)
        ctx.mb.path([_at(ctx, 0, -0.24, 0.22), _at(ctx, 0, -0.18, 0.44), _at(ctx, 0, -0.06, 0.56)], [0.032 * ctx.s, 0.055 * ctx.s, 0.012 * ctx.s], 4, "enamel")
        # Trimmed pointed desert beard.
        ctx.mb.box(_at(ctx, 0, -0.12, -0.20), (0.16 * ctx.s, 0.12 * ctx.s, 0.15 * ctx.s), "hair_black", top_scale=0.65)
    _mantle(ctx, "enamel", "gold", length=0.70, spread=0.38, back=0.26)
    _shoulder_pauldron(ctx, 1, 0.13, "gold", "amber")
    _shoulder_pauldron(ctx, -1, 0.13, "gold", "amber")


def feat_vittoria_masque(ctx):
    """Venetian carnival duelist: white porcelain bauta mask, gilded plumed bicorne, velvet cloak."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # Crisp white porcelain carnival mask covering upper face + pointed chin.
        _mask_plate(ctx, "enamel", z=0.0, w=0.145, h=0.14)
        # Wide gilded Venetian bicorne angled across head.
        ctx.mb.box(_at(ctx, 0, 0.02, 0.19), (0.58 * ctx.s, 0.16 * ctx.s, 0.20 * ctx.s), "cloth_black", top_scale=0.65)
        ctx.mb.box(_at(ctx, 0, -0.06, 0.21), (0.54 * ctx.s, 0.04 * ctx.s, 0.05 * ctx.s), "gold")
        # Flowing teal & violet carnival feather plumes.
        ctx.mb.path([_at(ctx, -0.20, 0.04, 0.28), _at(ctx, -0.34, 0.14, 0.44), _at(ctx, -0.30, 0.24, 0.50)], [0.045 * ctx.s, 0.065 * ctx.s, 0.015 * ctx.s], 4, "faction_b")
        ctx.mb.path([_at(ctx, -0.14, 0.04, 0.28), _at(ctx, -0.22, 0.16, 0.48), _at(ctx, -0.14, 0.26, 0.54)], [0.04 * ctx.s, 0.055 * ctx.s, 0.012 * ctx.s], 4, "faction_a")
    _mantle(ctx, "velvet", "gold", length=0.72, spread=0.38, back=0.22)
    with ctx.mb.bound_to("chest"):
        # Tall gilded standing collar.
        ctx.mb.box(_at(ctx, 0, 0.08, -0.12), (0.38 * ctx.s, 0.14 * ctx.s, 0.20 * ctx.s), "gold")


def feat_koa_mako(ctx):
    """Polynesian cloud-wayfinder: shark-tooth necklace, carved bone shoulder-fins, swept topknot."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # High braided warrior topknot + bone hair-pins.
        ctx.mb.sphere(_at(ctx, 0, 0.08, 0.26), (0.10 * ctx.s, 0.12 * ctx.s, 0.12 * ctx.s), _q(ctx, 6, 4), 3, "hair_black", smooth=False)
        ctx.mb.tube(_at(ctx, -0.22, 0.08, 0.26), _at(ctx, 0.22, 0.08, 0.26), 0.018 * ctx.s, 0.018 * ctx.s, 4, "parchment")
        # Shell/teal headband.
        _torus(ctx, "head", (0, 0.01, 0.11), 0.205, 0.025, _q(ctx, 8, 5), 4, "faction_b")
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.13, "wood_light", "enamel")
    with ctx.mb.bound_to("chest"):
        # Curved crescent bone shark-tooth collar.
        _torus(ctx, "chest", (0, -0.02, -0.18), 0.24, 0.032, _q(ctx, 8, 5), 4, "enamel", rx=0.25)
        # Layered woven teal & wood waist sash.
        ctx.mb.box(_at(ctx, 0, 0.0, -0.66), (0.44 * ctx.w * ctx.s, 0.30 * ctx.g * ctx.s, 0.16 * ctx.s), "faction_a")


def feat_freya_lindholm(ctx):
    """Nordic ornithopter ace: brass-rimmed winged aviator cap, folded brass wing-pack, crimson scarf."""
    _hair_base(ctx, "hair_blond")
    with ctx.mb.bound_to("head"):
        # Braided side locks.
        for sgn in (-1, 1):
            ctx.mb.tube(_at(ctx, sgn * 0.20, 0.04, 0.02), _at(ctx, sgn * 0.22, 0.08, -0.26), 0.042 * ctx.s, 0.024 * ctx.s, 4, "hair_blond")
        # Aviator helmet + brass wing fins on temples.
        ctx.mb.box(_at(ctx, 0, -0.14, 0.14), (0.32 * ctx.s, 0.08 * ctx.s, 0.07 * ctx.s), "brass")
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.20, 0.0, 0.10), _at(ctx, sgn * 0.38, 0.18, 0.24), _at(ctx, sgn * 0.32, 0.20, 0.08)], 0.028 * ctx.s, "gold")
    _feather_wing(ctx, 1, (0.14, 0.18, -0.34), 0.56, 0.34, 0.20, 4, "brass", "gold", "iron")
    _feather_wing(ctx, -1, (-0.14, 0.18, -0.34), 0.56, 0.34, 0.20, 4, "brass", "gold", "iron")
    with ctx.mb.bound_to("chest"):
        ctx.mb.box(_at(ctx, 0, -0.02, -0.14), (0.38 * ctx.s, 0.26 * ctx.s, 0.09 * ctx.s), "gem_red")


# ---- Layer 3: citadel -----------------------------------------------------------------------

def feat_bjorn_rime(ctx):
    """Nordic frost-raider: horned iron viking helm with ice tips, shaggy white wolf-fur mantle, rime beard."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), 0.22 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "steel", smooth=ctx.hq)
        ctx.mb.box(_at(ctx, 0, -0.19, 0.06), (0.06 * ctx.s, 0.05 * ctx.s, 0.16 * ctx.s), "iron_light")
        # Twin sweeping curved horns tipped with liftstone ice.
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.19, 0.0, 0.12), _at(ctx, sgn * 0.36, -0.04, 0.24), _at(ctx, sgn * 0.32, -0.12, 0.44)], [0.055 * ctx.s, 0.038 * ctx.s, 0.015 * ctx.s], _q(ctx, 5, 4), "enamel")
            ctx.mb.sphere(_at(ctx, sgn * 0.32, -0.12, 0.44), 0.032 * ctx.s, 4, 3, "liftstone", smooth=False)
        # Massive braided frosted beard.
        ctx.mb.box(_at(ctx, 0, -0.12, -0.24), (0.28 * ctx.s, 0.18 * ctx.s, 0.26 * ctx.s), "hair_white", top_scale=0.75)
    # Huge white-fur mantle across broad shoulders.
    _mantle(ctx, "cloud", "liftstone", length=0.66, spread=0.44, back=0.24)
    _shoulder_pauldron(ctx, 1, 0.17, "cloud_shade", "steel")
    _shoulder_pauldron(ctx, -1, 0.17, "cloud_shade", "steel")


def feat_soren_belfry(ctx):
    """Gothic cathedral bell-warden: tall iron miter hood, twin bronze bell-pauldrons."""
    with ctx.mb.bound_to("head"):
        # Pointed gothic iron miter-hood.
        ctx.mb.path([_at(ctx, 0, 0.02, 0.04), _at(ctx, 0, 0.02, 0.30), _at(ctx, 0, 0.06, 0.56)], [0.22 * ctx.s, 0.17 * ctx.s, 0.03 * ctx.s], _q(ctx, 6, 4), "iron")
        ctx.mb.box(_at(ctx, 0, -0.17, 0.22), (0.04 * ctx.s, 0.05 * ctx.s, 0.26 * ctx.s), "brass")
        _mask_plate(ctx, "storm_dark", z=-0.04, w=0.13, h=0.12)
    # Signature bronze cathedral bell pauldrons!
    for sgn in (-1, 1):
        bone = "upper_arm.L" if sgn > 0 else "upper_arm.R"
        with ctx.mb.bound_to(bone):
            xf = Matrix.Translation(_at(ctx, sgn * 0.28 * ctx.w, 0.0, -0.34))
            with ctx.mb.xf(xf):
                ctx.mb.lathe([(0.17 * ctx.s, 0.0), (0.13 * ctx.s, 0.14 * ctx.s), (0.09 * ctx.s, 0.22 * ctx.s)], _q(ctx, 7, 5), "brass", smooth=False)
                ctx.mb.sphere((0, 0, -0.02 * ctx.s), 0.045 * ctx.s, 4, 3, "gold", smooth=False)
    _mantle(ctx, "cloth_black", "brass", length=0.76, spread=0.38, back=0.22)


def feat_kuroda_moon(ctx):
    """Indigo-armored moon-ronin: samurai kabuto helmet with giant golden crescent crest, lacquer mask."""
    with ctx.mb.bound_to("head"):
        # Flared kabuto dome + neck-guard flaps.
        ctx.mb.sphere(_at(ctx, 0, 0.03, 0.10), 0.23 * ctx.s, _q(ctx, 8, 5), _q(ctx, 4, 3), "navy", smooth=False)
        ctx.mb.box(_at(ctx, 0, 0.12, -0.06), (0.44 * ctx.s, 0.22 * ctx.s, 0.18 * ctx.s), "navy", top_scale=0.80)
        # Massive sweeping golden crescent moon horns (maedate).
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, 0, -0.20, 0.20), _at(ctx, sgn * 0.26, -0.18, 0.34), _at(ctx, sgn * 0.34, -0.14, 0.56)], [0.045 * ctx.s, 0.055 * ctx.s, 0.012 * ctx.s], 4, "gold")
        _mask_plate(ctx, "gem_red", z=-0.05, w=0.13, h=0.09)
    # Layered lacquer samurai shoulder plates.
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.15, "navy", "gold")
    _mantle(ctx, "cloth_black", "gem_red", length=0.68, spread=0.38, back=0.22)


def feat_vespera_moth(ctx):
    """Nocturnal moth-aristocrat: feathery sweeping antennae, glowing giant luna-moth cloak wings."""
    _hair_base(ctx, "hair_white")
    with ctx.mb.bound_to("head"):
        # Sweeping feathery moth antennae.
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.08, -0.04, 0.20), _at(ctx, sgn * 0.26, -0.06, 0.38), _at(ctx, sgn * 0.34, 0.02, 0.54)], [0.028 * ctx.s, 0.048 * ctx.s, 0.016 * ctx.s], 4, "faction_b")
        # Violet aristocratic ruff collar.
        _torus(ctx, "chest", (0, 0.02, -0.14), 0.24, 0.055, _q(ctx, 8, 5), 4, "enamel", rx=0.18)
    # Huge pale-violet spread luna-moth wings on back!
    _feather_wing(ctx, 1, (0.12, 0.22, -0.26), 0.72, 0.44, 0.16, 4, "plasma", "faction_b", "cloth_black")
    _feather_wing(ctx, -1, (-0.12, 0.22, -0.26), 0.72, 0.44, 0.16, 4, "plasma", "faction_b", "cloth_black")
    with ctx.mb.bound_to("chest"):
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.10, 0.22, -0.34), _at(ctx, sgn * 0.56, 0.34, -0.78), _at(ctx, sgn * 0.40, 0.36, -0.96)], 0.025 * ctx.s, "plasma")


def feat_kazimir_hussar(ctx):
    """Eastern-European winged hussar: towering twin steel-and-white dorsal wings, plumed burgonet helm."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), 0.215 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "silver", smooth=ctx.hq)
        ctx.mb.box(_at(ctx, 0, 0.0, 0.24), (0.06 * ctx.s, 0.36 * ctx.s, 0.14 * ctx.s), "faction_a")
        ctx.mb.path([_at(ctx, 0, -0.02, 0.30), _at(ctx, 0, 0.18, 0.46), _at(ctx, 0, 0.34, 0.30)], [0.05 * ctx.s, 0.06 * ctx.s, 0.02 * ctx.s], 4, "enamel")
        ctx.mb.box(_at(ctx, 0, -0.19, -0.05), (0.20 * ctx.s, 0.03 * ctx.s, 0.035 * ctx.s), "hair_brown")
    # Towering arched Winged Hussar back-wings rising well above head!
    _feather_wing(ctx, 1, (0.14, 0.22, -0.22), 0.52, 0.88, 0.18, 5, "enamel", "silver", "gold")
    _feather_wing(ctx, -1, (-0.14, 0.22, -0.22), 0.52, 0.88, 0.18, 5, "enamel", "silver", "gold")
    _shoulder_pauldron(ctx, 1, 0.15, "steel", "gold")
    _shoulder_pauldron(ctx, -1, 0.15, "steel", "gold")


def feat_greta_voss(ctx):
    """Alpine master clockmaker: giant golden clock-gear halo behind head, monocle loupe, tidy bun."""
    _hair_base(ctx, "hair_gray")
    with ctx.mb.bound_to("head"):
        # Brass magnifying monocle over left eye.
        ctx.mb.tube(_at(ctx, 0.085, -0.17, 0.03), _at(ctx, 0.085, -0.24, 0.03), 0.068 * ctx.s, 0.062 * ctx.s, 6, "gold")
        ctx.mb.sphere(_at(ctx, 0.085, -0.24, 0.03), 0.044 * ctx.s, 5, 3, "liftstone", smooth=False)
        # Smart peaked alpine cap.
        ctx.mb.box(_at(ctx, 0, 0.0, 0.19), (0.34 * ctx.s, 0.30 * ctx.s, 0.10 * ctx.s), "navy", top_scale=0.84)
    # Signature giant vertical golden clock-face ring hovering behind shoulders!
    _torus(ctx, "chest", (0, 0.28, -0.02), 0.42, 0.038, _q(ctx, 12, 8), 4, "gold", rx=math.pi / 2)
    if ctx.hq:
        with ctx.mb.bound_to("chest"):
            for i in range(6):
                a = math.pi * i / 3
                ctx.mb.tube(_at(ctx, 0, 0.28, -0.02), _at(ctx, 0.40 * math.cos(a), 0.28, -0.02 + 0.40 * math.sin(a)), 0.016 * ctx.s, 0.012 * ctx.s, 4, "brass")
    _shoulder_pauldron(ctx, 1, 0.14, "brass", "gold")
    _shoulder_pauldron(ctx, -1, 0.14, "brass", "gold")


# ---- Layer 4: maelstrom ---------------------------------------------------------------------

def feat_ignis_kaelen(ctx):
    """Obsidian volcano forge-lord: crown of jagged magma horns, glowing ember chest-core, massive pauldrons."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.09), 0.225 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "abyss", smooth=False)
        # Four obsidian horns erupting upward with glowing ember veins.
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.15, -0.02, 0.18), _at(ctx, sgn * 0.30, 0.04, 0.40), _at(ctx, sgn * 0.24, 0.10, 0.62)], [0.055 * ctx.s, 0.04 * ctx.s, 0.012 * ctx.s], 4, "abyss")
            ctx.mb.sphere(_at(ctx, sgn * 0.24, 0.10, 0.62), 0.036 * ctx.s, 4, 3, "ember", smooth=False)
        _mask_plate(ctx, "iron", z=-0.04, w=0.14, h=0.11)
        ctx.mb.box(_at(ctx, 0, -0.20, -0.03), (0.16 * ctx.s, 0.03 * ctx.s, 0.035 * ctx.s), "ember")
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.19, "abyss", "ember")
    with ctx.mb.bound_to("chest"):
        ctx.mb.sphere(_at(ctx, 0, -0.18, -0.34), (0.12 * ctx.s, 0.06 * ctx.s, 0.14 * ctx.s), 6, 4, "ember", smooth=False)
    _mantle(ctx, "abyss", "ember", length=0.72, spread=0.40, back=0.22)


def feat_orla_banshee(ctx):
    """Celtic tempest-seer: soaring lightning-antler crown, glowing storm mantle."""
    _hair_base(ctx, "hair_white")
    with ctx.mb.bound_to("head"):
        # Branching white-gold Celtic stag antlers with glowing lightning tips!
        for sgn in (-1, 1):
            ctx.mb.path([_at(ctx, sgn * 0.14, 0.0, 0.18), _at(ctx, sgn * 0.34, 0.02, 0.38), _at(ctx, sgn * 0.44, 0.06, 0.62)], [0.035 * ctx.s, 0.024 * ctx.s, 0.01 * ctx.s], 4, "silver")
            ctx.mb.tube(_at(ctx, sgn * 0.28, 0.02, 0.32), _at(ctx, sgn * 0.18, -0.04, 0.56), 0.022 * ctx.s, 0.01 * ctx.s, 4, "lightning")
            ctx.mb.sphere(_at(ctx, sgn * 0.44, 0.06, 0.62), 0.035 * ctx.s, 4, 3, "lightning", smooth=False)
        # Flowing windswept hair curtains.
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.16, 0.10, 0.06), _at(ctx, sgn * 0.28, 0.16, -0.26), _at(ctx, sgn * 0.18, 0.24, -0.44)], 0.04 * ctx.s, "hair_white")
    _mantle(ctx, "faction_a", "lightning", length=0.76, spread=0.42, back=0.24)
    _torus(ctx, "chest", (0, 0.0, -0.14), 0.25, 0.032, _q(ctx, 8, 5), 4, "lightning")


def feat_dante_corvus(ctx):
    """Raven-masked storm-reaper: long iron plague-raven beak mask, jagged black feathered mantle."""
    with ctx.mb.bound_to("head"):
        # High-crowned storm-reaper hat.
        _tall_hat(ctx, 0.34, 0.17, 0.12, 0.28, "cloth_black", "silver")
        # Iconic long curved raven beak projecting forward!
        ctx.mb.path([_at(ctx, 0, -0.14, 0.00), _at(ctx, 0, -0.32, -0.04), _at(ctx, 0, -0.46, -0.11)], [0.095 * ctx.s, 0.055 * ctx.s, 0.012 * ctx.s], _q(ctx, 6, 4), "iron_light")
    # Jagged raven feather collar & wings.
    _feather_wing(ctx, 1, (0.14, 0.20, -0.26), 0.58, 0.32, 0.20, 4, "cloth_black", "storm_dark", "silver")
    _feather_wing(ctx, -1, (-0.14, 0.20, -0.26), 0.58, 0.32, 0.20, 4, "cloth_black", "storm_dark", "silver")
    _mantle(ctx, "cloth_black", "silver", length=0.78, spread=0.42, back=0.24)


def feat_sankara_raiden(ctx):
    """Storm-drum sky-warrior: iconic ring of 6 floating golden taiko thunder-drums framing shoulders."""
    _hair_base(ctx, "hair_black")
    with ctx.mb.bound_to("head"):
        # Swept spiked thunder-crest hair & glowing headband.
        _torus(ctx, "head", (0, 0.01, 0.12), 0.21, 0.025, _q(ctx, 8, 5), 4, "lightning")
        for i in (-1, 0, 1):
            ctx.mb.plate([_at(ctx, i * 0.09 - 0.04, 0.0, 0.18), _at(ctx, i * 0.12 + 0.04, 0.02, 0.18), _at(ctx, i * 0.16, 0.16, 0.42)], 0.04 * ctx.s, "hair_black")
    # Iconic ring of 6 taiko thunder-drums hovering behind the captain!
    _torus(ctx, "chest", (0, 0.26, -0.02), 0.48, 0.022, _q(ctx, 12, 8), 4, "gold", rx=math.pi / 2)
    with ctx.mb.bound_to("chest"):
        for i in range(6):
            a = -math.pi * 0.12 + i * (math.pi * 1.24 / 5)
            dx, dz = 0.50 * math.cos(a), -0.02 + 0.50 * math.sin(a)
            xf = Matrix.Translation(_at(ctx, dx, 0.26, dz)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            with ctx.mb.xf(xf):
                ctx.mb.lathe([(0.095 * ctx.s, -0.05 * ctx.s), (0.095 * ctx.s, 0.05 * ctx.s)], _q(ctx, 6, 4), "gold", smooth=False)
                ctx.mb.sphere((0, 0, 0), (0.075 * ctx.s, 0.075 * ctx.s, 0.055 * ctx.s), 5, 3, "ember" if i % 2 else "lightning", smooth=False)
    _shoulder_pauldron(ctx, 1, 0.15, "cloth_black", "gold")
    _shoulder_pauldron(ctx, -1, 0.15, "cloth_black", "gold")


def feat_zolt_baros(ctx):
    """Copper diving-suit pirate: huge domed riveted copper bathysphere helmet with glowing viewport."""
    with ctx.mb.bound_to("head"):
        # Oversized spherical copper diving helmet completely replacing silhouette of head!
        ctx.mb.sphere(_at(ctx, 0, 0.0, 0.04), (0.28 * ctx.s, 0.28 * ctx.s, 0.28 * ctx.s), _q(ctx, 10, 6), _q(ctx, 6, 4), "brass", smooth=ctx.hq)
        # Front thick circular porthole + glowing teal glass + cross-bars.
        ctx.mb.tube(_at(ctx, 0, -0.20, 0.04), _at(ctx, 0, -0.30, 0.04), 0.14 * ctx.s, 0.13 * ctx.s, _q(ctx, 8, 5), "iron")
        ctx.mb.sphere(_at(ctx, 0, -0.29, 0.04), 0.105 * ctx.s, 6, 4, "liftstone", smooth=False)
        # Side ear portholes.
        for sgn in (-1, 1):
            ctx.mb.sphere(_at(ctx, sgn * 0.27, 0.0, 0.04), (0.05 * ctx.s, 0.09 * ctx.s, 0.09 * ctx.s), 5, 3, "liftstone", smooth=False)
    # Heavy bolted brass breast-collar.
    _torus(ctx, "chest", (0, 0.0, -0.18), 0.28, 0.075, _q(ctx, 10, 6), 4, "brass")
    _shoulder_pauldron(ctx, 1, 0.18, "rust", "brass")
    _shoulder_pauldron(ctx, -1, 0.18, "rust", "brass")


def feat_nyx_rift(ctx):
    """Star-void mystic: floating twin crescent-eclipse void halo, dark violet star-veil crown."""
    _hair_base(ctx, "abyss")
    with ctx.mb.bound_to("head"):
        # Pointed obsidian void-tiara + glowing plasma veil over lower face.
        for sgn in (-1, 0, 1):
            h = 0.28 if sgn == 0 else 0.18
            ctx.mb.plate([_at(ctx, sgn * 0.13 - 0.04, -0.16, 0.14), _at(ctx, sgn * 0.13 + 0.04, -0.16, 0.14), _at(ctx, sgn * 0.15, -0.14, 0.14 + h)], 0.025 * ctx.s, "plasma")
        _mask_plate(ctx, "abyss", z=-0.06, w=0.13, h=0.10)
    # Tilted floating void-eclipse rings behind head & shoulders.
    _torus(ctx, "chest", (0, 0.24, 0.06), 0.44, 0.030, _q(ctx, 12, 7), 4, "plasma", rx=math.pi / 2, ry=0.35)
    _torus(ctx, "chest", (0, 0.24, 0.06), 0.34, 0.022, _q(ctx, 10, 6), 4, "abyss", rx=math.pi / 2, ry=-0.45)
    _mantle(ctx, "abyss", "plasma", length=0.76, spread=0.38, back=0.22)


# ---- Layer 5: stratum -----------------------------------------------------------------------

def feat_nefertari_sun(ctx):
    """Solar Egyptian sky-monarch: wide striped golden nemes headdress, horned glowing sun-disc crown."""
    with ctx.mb.bound_to("head"):
        # Wide flaring golden nemes hood framing shoulders.
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), (0.24 * ctx.s, 0.22 * ctx.s, 0.18 * ctx.s), _q(ctx, 8, 5), _q(ctx, 4, 3), "gold", smooth=False)
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.16, -0.02, 0.16), _at(ctx, sgn * 0.32, 0.04, 0.04), _at(ctx, sgn * 0.28, -0.02, -0.32), _at(ctx, sgn * 0.14, 0.0, -0.26)], 0.06 * ctx.s, "navy")
            # Golden Hathor horns cradling sun disc!
            ctx.mb.path([_at(ctx, sgn * 0.06, -0.02, 0.24), _at(ctx, sgn * 0.22, -0.02, 0.38), _at(ctx, sgn * 0.17, -0.02, 0.58)], [0.032 * ctx.s, 0.028 * ctx.s, 0.014 * ctx.s], 4, "gold")
        ctx.mb.sphere(_at(ctx, 0, -0.02, 0.42), (0.14 * ctx.s, 0.07 * ctx.s, 0.14 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "ember", smooth=False)
    # Broad jewel-banded Egyptian usekh collar.
    _torus(ctx, "chest", (0, -0.01, -0.18), 0.28, 0.065, _q(ctx, 10, 6), 4, "gold", rx=0.20)
    _mantle(ctx, "enamel", "gold", length=0.72, spread=0.38, back=0.20)


def feat_aurelius_vance(ctx):
    """Greco-Roman marble rebel: gleaming golden laurel crown, sculpted bronze cuirass, red senator toga-cape."""
    _hair_base(ctx, "hair_gray")
    with ctx.mb.bound_to("head"):
        _torus(ctx, "head", (0, 0.01, 0.13), 0.215, 0.035, _q(ctx, 10, 6), 4, "gold")
        # Raised Roman plumed crest behind laurel for silhouette strength.
        ctx.mb.plate([_at(ctx, 0, -0.10, 0.20), _at(ctx, 0, 0.20, 0.38), _at(ctx, 0, 0.28, 0.14)], 0.06 * ctx.s, "gem_red")
    # Draped scarlet & marble senatorial toga-mantle.
    _mantle(ctx, "gem_red", "gold", length=0.76, spread=0.40, back=0.22)
    with ctx.mb.bound_to("chest"):
        ctx.mb.box(_at(ctx, 0, -0.15, -0.34), (0.38 * ctx.w * ctx.s, 0.10 * ctx.s, 0.38 * ctx.s), "enamel", top_scale=1.08)
        ctx.mb.box(_at(ctx, 0, -0.175, -0.34), (0.28 * ctx.w * ctx.s, 0.06 * ctx.s, 0.06 * ctx.s), "gold")
    _shoulder_pauldron(ctx, 1, 0.16, "gold", "enamel")
    _shoulder_pauldron(ctx, -1, 0.16, "gold", "enamel")


def feat_vikram_dev(ctx):
    """Mughal sky-maharaja: emerald jeweled turban, giant fanned peacock-tail collar behind shoulders."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.15), (0.29 * ctx.s, 0.29 * ctx.s, 0.19 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "faction_a", smooth=ctx.hq)
        _torus(ctx, "head", (0, 0.01, 0.10), 0.24, 0.04, _q(ctx, 8, 5), 4, "gold")
        ctx.mb.sphere(_at(ctx, 0, -0.25, 0.19), 0.06 * ctx.s, 5, 3, "liftstone", smooth=False)
        ctx.mb.box(_at(ctx, 0, -0.18, -0.06), (0.18 * ctx.s, 0.03 * ctx.s, 0.032 * ctx.s), "hair_black")
    # Signature fanned emerald-and-gold peacock tail crest behind shoulders!
    n = 7 if ctx.hq else 5
    with ctx.mb.bound_to("chest"):
        for i in range(n):
            a = -1.35 + 2.70 * i / max(1, n - 1)
            tx, tz = 0.62 * math.sin(a), -0.08 + 0.62 * math.cos(a)
            ctx.mb.tube(_at(ctx, 0, 0.22, -0.22), _at(ctx, tx, 0.26, tz), 0.024 * ctx.s, 0.014 * ctx.s, 4, "gold")
            ctx.mb.sphere(_at(ctx, tx, 0.26, tz), (0.095 * ctx.s, 0.035 * ctx.s, 0.11 * ctx.s), 5, 3, "faction_a", smooth=False)
            ctx.mb.sphere(_at(ctx, tx, 0.23, tz), 0.045 * ctx.s, 4, 3, "gem_blue" if i % 2 == 0 else "liftstone", smooth=False)


def feat_celestine_orbis(ctx):
    """Renaissance celestial-cartographer: interlocking brass armillary rings orbiting shoulders, star tricorne."""
    _hair_base(ctx, "hair_blond")
    with ctx.mb.bound_to("head"):
        _tall_hat(ctx, 0.36, 0.18, 0.16, 0.20, "navy", "gold")
        ctx.mb.sphere(_at(ctx, 0, -0.17, 0.24), 0.048 * ctx.s, 5, 3, "liftstone", smooth=False)
    # Two dramatic interlocking golden armillary rings around shoulders!
    _torus(ctx, "chest", (0, 0.10, -0.04), 0.46, 0.026, _q(ctx, 12, 7), 4, "gold", rx=0.65, ry=0.55)
    _torus(ctx, "chest", (0, 0.10, -0.04), 0.44, 0.026, _q(ctx, 12, 7), 4, "brass", rx=-0.65, ry=-0.55)
    _mantle(ctx, "navy", "gold", length=0.72, spread=0.38, back=0.22)


def feat_seraphina_dawn(ctx):
    """Phoenix-order sky-knight: blazing golden phoenix crest helmet, fiery swept wings, white-crimson mantle."""
    with ctx.mb.bound_to("head"):
        ctx.mb.sphere(_at(ctx, 0, 0.02, 0.10), 0.22 * ctx.s, _q(ctx, 8, 5), _q(ctx, 5, 3), "gold", smooth=ctx.hq)
        # Rising phoenix head-crest + twin flame wing-ears.
        ctx.mb.path([_at(ctx, 0, -0.18, 0.18), _at(ctx, 0, -0.10, 0.40), _at(ctx, 0, 0.10, 0.56)], [0.055 * ctx.s, 0.065 * ctx.s, 0.015 * ctx.s], 4, "ember")
        for sgn in (-1, 1):
            ctx.mb.plate([_at(ctx, sgn * 0.18, 0.02, 0.12), _at(ctx, sgn * 0.36, 0.16, 0.38), _at(ctx, sgn * 0.30, 0.20, 0.12)], 0.03 * ctx.s, "gold")
    _feather_wing(ctx, 1, (0.14, 0.20, -0.24), 0.66, 0.54, 0.20, 5, "ember", "gold", "faction_a")
    _feather_wing(ctx, -1, (-0.14, 0.20, -0.24), 0.66, 0.54, 0.20, 5, "ember", "gold", "faction_a")
    _mantle(ctx, "enamel", "gold", length=0.70, spread=0.36, back=0.22)


def feat_maximilian_glass(ctx):
    """Baroque crystal-opera baron: towering curled powdered wig, golden mask, crystal chandelier epaulets."""
    with ctx.mb.bound_to("head"):
        # Towering Baroque powdered wig with side rolls.
        ctx.mb.sphere(_at(ctx, 0, 0.04, 0.16), (0.26 * ctx.s, 0.24 * ctx.s, 0.24 * ctx.s), _q(ctx, 8, 5), _q(ctx, 5, 3), "hair_white", smooth=ctx.hq)
        for sgn in (-1, 1):
            ctx.mb.sphere(_at(ctx, sgn * 0.23, 0.04, -0.02), (0.10 * ctx.s, 0.12 * ctx.s, 0.18 * ctx.s), _q(ctx, 6, 4), 3, "hair_white", smooth=False)
        # Half-golden opera mask.
        ctx.mb.box(_at(ctx, 0.06, -0.18, 0.02), (0.14 * ctx.s, 0.05 * ctx.s, 0.16 * ctx.s), "gold")
    # Crystal-prism chandelier shoulder epaulets dangling glowing prisms!
    for sgn in (-1, 1):
        _shoulder_pauldron(ctx, sgn, 0.15, "gold", "liftstone")
        if ctx.hq:
            with ctx.mb.bound_to("chest"):
                for k in (-1, 0, 1):
                    ctx.mb.tube(_at(ctx, sgn * (0.26 + k * 0.05), 0.0, -0.28), _at(ctx, sgn * (0.26 + k * 0.05), 0.0, -0.44 - abs(k) * 0.03), 0.02 * ctx.s, 0.008 * ctx.s, 4, "lightning")
    _mantle(ctx, "velvet", "gold", length=0.76, spread=0.40, back=0.22)
    with ctx.mb.bound_to("chest"):
        ctx.mb.box(_at(ctx, 0, -0.17, -0.26), (0.20 * ctx.s, 0.06 * ctx.s, 0.24 * ctx.s), "enamel")


PIRATE_FEATURES = {f.__name__: f for f in (
    feat_kora_rivet, feat_burl_chimney, feat_zara_chime, feat_barnaby_tusk, feat_pip_knuckle, feat_mordo_vat,
    feat_diego_solano, feat_mei_ling, feat_tariq_saffron, feat_vittoria_masque, feat_koa_mako, feat_freya_lindholm,
    feat_bjorn_rime, feat_soren_belfry, feat_kuroda_moon, feat_vespera_moth, feat_kazimir_hussar, feat_greta_voss,
    feat_ignis_kaelen, feat_orla_banshee, feat_dante_corvus, feat_sankara_raiden, feat_zolt_baros, feat_nyx_rift,
    feat_nefertari_sun, feat_aurelius_vance, feat_vikram_dev, feat_celestine_orbis, feat_seraphina_dawn, feat_maximilian_glass,
)}


PIRATE_CAST = {
    # Layer 1: scrapwinds
    "KoraRivet": Hero(skin="skin_dark", hair="hair_black", top="steel", legs="iron", boots="iron", belt="brass", sleeve="steel", forearm="iron", glove="iron", scale=1.08, width=1.22, girth=1.14, arm_bulk=1.26, iris="ember", brow=2, features=[("feat_kora_rivet",)]),
    "BurlGrime": Hero(skin="skin_light", hair="hair_gray", top="cloth_black", legs="storm_dark", boots="iron", belt="brass", sleeve="rust_dark", forearm="iron", glove="leather_dark", mouth=False, scale=1.02, width=1.16, girth=1.20, arm_bulk=1.08, brow=1, features=[("feat_burl_chimney",)]),
    "ZaraChime": Hero(skin="skin_dark", hair="hair_black", top="faction_a", legs="cloth_brown", boots="leather_dark", belt="brass", sleeve="faction_b", forearm="brass", scale=0.98, width=0.92, girth=0.90, iris="liftstone", brow=0, features=[("feat_zara_chime",)]),
    "BarnabyTusk": Hero(skin="skin_light", hair="hair_brown", top="leather", legs="cloth_brown", boots="leather_dark", belt="rope", sleeve="leather", forearm="skin_light", scale=1.10, width=1.24, girth=1.22, arm_bulk=1.25, brow=2, features=[("feat_barnaby_tusk",)]),
    "PipKnuckle": Hero(skin="skin_mid", hair="hair_blond", top="brass", legs="cloth_brown", boots="leather", belt="leather_dark", sleeve="cloth_brown", forearm="brass", glove="leather_dark", scale=0.90, width=0.94, girth=0.90, brow=-1, eye_scale=1.1, features=[("feat_pip_knuckle",)]),
    "MordoVat": Hero(skin="skin_mid", hair="hair_black", top="cloth_black", legs="toxic_dark", boots="leather_dark", belt="brass", sleeve="cloth_black", forearm="toxic_dark", glove="iron", mouth=False, scale=1.05, width=1.02, girth=1.06, iris="toxic", brow=2, features=[("feat_mordo_vat",)]),

    # Layer 2: jetstream
    "DiegoSolano": Hero(skin="skin_mid", hair="hair_black", top="faction_a", legs="cloth_black", boots="leather_dark", belt="gold", sleeve="faction_a", forearm="gold", glove="cloth_black", scale=1.03, width=0.98, girth=0.90, brow=1, features=[("feat_diego_solano",)]),
    "MeiLing": Hero(skin="skin_light", hair="hair_black", top="faction_a", legs="enamel", boots="leather_dark", belt="gold", sleeve="faction_a", forearm="enamel", scale=0.97, width=0.88, girth=0.86, iris="gem_red", brow=0, features=[("feat_mei_ling",)]),
    "TariqSaffron": Hero(skin="skin_mid", hair="hair_black", top="amber", legs="enamel", boots="gold_dark", belt="gold", sleeve="enamel", forearm="gold", scale=1.05, width=1.04, girth=0.98, brow=1, features=[("feat_tariq_saffron",)]),
    "VittoriaMasque": Hero(skin="skin_light", hair="hair_black", top="velvet", legs="cloth_black", boots="leather_dark", belt="gold", sleeve="velvet", forearm="gold", glove="enamel", mouth=False, scale=1.00, width=0.92, girth=0.88, iris="faction_b", brow=1, features=[("feat_vittoria_masque",)]),
    "KoaMako": Hero(skin="skin_dark", hair="hair_black", top="skin_dark", legs="faction_a", boots="leather", belt="rope", sleeve="skin_dark", forearm="faction_b", scale=1.06, width=1.10, girth=1.00, arm_bulk=1.16, brow=1, features=[("feat_koa_mako",)]),
    "FreyaLindholm": Hero(skin="skin_light", hair="hair_blond", top="leather", legs="navy", boots="leather_dark", belt="brass", sleeve="leather", forearm="brass", glove="leather_dark", scale=1.00, width=0.94, girth=0.88, iris="gem_blue", brow=0, features=[("feat_freya_lindholm",)]),

    # Layer 3: citadel
    "BjornRime": Hero(skin="skin_light", hair="hair_white", top="steel", legs="cloth_black", boots="leather_dark", belt="iron", sleeve="steel", forearm="iron", glove="leather_dark", scale=1.12, width=1.28, girth=1.24, arm_bulk=1.30, brow=2, features=[("feat_bjorn_rime",)]),
    "SorenBelfry": Hero(skin="skin_light", hair="hair_gray", top="cloth_black", legs="iron", boots="iron", belt="brass", sleeve="storm_dark", forearm="brass", glove="iron", mouth=False, scale=1.08, width=1.06, girth=1.04, iris="lamp", brow=2, features=[("feat_soren_belfry",)]),
    "KurodaMoon": Hero(skin="skin_mid", hair="hair_black", top="navy", legs="cloth_black", boots="iron", belt="gold", sleeve="navy", forearm="steel", glove="cloth_black", mouth=False, scale=1.05, width=1.02, girth=0.94, brow=2, features=[("feat_kuroda_moon",)]),
    "VesperaMoth": Hero(skin="skin_light", hair="hair_white", top="cloth_black", legs="abyss", boots="cloth_black", belt="plasma", sleeve="faction_a", forearm="plasma", glove="cloth_black", scale=1.01, width=0.90, girth=0.86, iris="plasma", brow=0, features=[("feat_vespera_moth",)]),
    "KazimirVarga": Hero(skin="skin_light", hair="hair_brown", top="steel", legs="faction_a", boots="leather_dark", belt="gold", sleeve="steel", forearm="silver", glove="leather_dark", scale=1.07, width=1.08, girth=1.00, brow=2, features=[("feat_kazimir_hussar",)]),
    "GretaVoss": Hero(skin="skin_light", hair="hair_gray", top="navy", legs="cloth_black", boots="brass", belt="gold", sleeve="navy", forearm="brass", glove="leather", scale=0.99, width=0.96, girth=0.96, brow=0, features=[("feat_greta_voss",)]),

    # Layer 4: maelstrom
    "IgnisKaelen": Hero(skin="skin_dark", hair="hair_black", top="abyss", legs="abyss", boots="iron", belt="ember", sleeve="abyss", forearm="iron", glove="iron", mouth=False, scale=1.12, width=1.22, girth=1.16, arm_bulk=1.24, iris="ember", brow=3, features=[("feat_ignis_kaelen",)]),
    "OrlaBanshee": Hero(skin="skin_light", hair="hair_white", top="faction_a", legs="storm_dark", boots="silver", belt="lightning", sleeve="faction_a", forearm="silver", scale=1.02, width=0.92, girth=0.88, iris="lightning", brow=1, features=[("feat_orla_banshee",)]),
    "DanteCorvus": Hero(skin="skin_light", hair="hair_black", top="cloth_black", legs="abyss", boots="leather_dark", belt="silver", sleeve="cloth_black", forearm="iron", glove="cloth_black", mouth=False, scale=1.06, width=0.96, girth=0.90, iris="gem_red", brow=2, features=[("feat_dante_corvus",)]),
    "SankaraRaiden": Hero(skin="skin_dark", hair="hair_black", top="cloth_black", legs="abyss", boots="gold", belt="gold", sleeve="skin_dark", forearm="gold", scale=1.08, width=1.16, girth=1.08, arm_bulk=1.22, iris="lightning", brow=3, features=[("feat_sankara_raiden",)]),
    "ZoltBaros": Hero(skin="skin_mid", hair="hair_brown", top="rust", legs="iron", boots="brass", belt="brass", sleeve="rust_dark", forearm="brass", glove="iron", mouth=False, scale=1.10, width=1.26, girth=1.26, arm_bulk=1.20, brow=0, features=[("feat_zolt_baros",)]),
    "NyxRift": Hero(skin="skin_light", hair="abyss", top="abyss", legs="abyss", boots="plasma", belt="plasma", sleeve="abyss", forearm="plasma", glove="abyss", mouth=False, scale=1.02, width=0.90, girth=0.86, iris="plasma", brow=1, features=[("feat_nyx_rift",)]),

    # Layer 5: stratum
    "NefertariSol": Hero(skin="skin_mid", hair="hair_black", top="enamel", legs="gold", boots="gold_dark", belt="gold", sleeve="gold", forearm="gold", scale=1.04, width=0.94, girth=0.90, iris="ember", brow=1, features=[("feat_nefertari_sun",)]),
    "AureliusVance": Hero(skin="skin_light", hair="hair_gray", top="enamel", legs="enamel", boots="gold_dark", belt="gold", sleeve="enamel", forearm="gold", scale=1.07, width=1.10, girth=1.04, arm_bulk=1.12, brow=2, features=[("feat_aurelius_vance",)]),
    "VikramDev": Hero(skin="skin_dark", hair="hair_black", top="faction_a", legs="enamel", boots="gold_dark", belt="gold", sleeve="faction_a", forearm="gold", scale=1.05, width=1.04, girth=1.00, brow=1, features=[("feat_vikram_dev",)]),
    "CelestineOrbis": Hero(skin="skin_light", hair="hair_blond", top="navy", legs="navy", boots="gold", belt="gold", sleeve="navy", forearm="gold", glove="enamel", scale=1.01, width=0.94, girth=0.90, iris="liftstone", brow=0, features=[("feat_celestine_orbis",)]),
    "SeraphinaDawn": Hero(skin="skin_light", hair="hair_red", top="enamel", legs="faction_a", boots="gold", belt="gold", sleeve="gold", forearm="gold", glove="enamel", scale=1.05, width=1.00, girth=0.92, iris="ember", brow=1, features=[("feat_seraphina_dawn",)]),
    "MaximilianGlass": Hero(skin="skin_light", hair="hair_white", top="velvet", legs="enamel", boots="gold", belt="gold", sleeve="velvet", forearm="gold", glove="enamel", scale=1.04, width=0.98, girth=0.96, brow=1, features=[("feat_maximilian_glass",)]),
}


PIRATE_FACTIONS = {
    "SK_KoraRivet": "Scrap",
    "SK_BurlGrime": "Scrap",
    "SK_ZaraChime": "Nomad",
    "SK_BarnabyTusk": "Scrap",
    "SK_PipKnuckle": "Scrap",
    "SK_MordoVat": "Shadow",
    "SK_DiegoSolano": "Crimson",
    "SK_MeiLing": "Crimson",
    "SK_TariqSaffron": "Gilded",
    "SK_VittoriaMasque": "Syndicate",
    "SK_KoaMako": "Azure",
    "SK_FreyaLindholm": "Azure",
    "SK_BjornRime": "Azure",
    "SK_SorenBelfry": "Warden",
    "SK_KurodaMoon": "Obsidian",
    "SK_VesperaMoth": "Sorcerer",
    "SK_KazimirVarga": "Crimson",
    "SK_GretaVoss": "Gilded",
    "SK_IgnisKaelen": "Obsidian",
    "SK_OrlaBanshee": "Sorcerer",
    "SK_DanteCorvus": "Shadow",
    "SK_SankaraRaiden": "Obsidian",
    "SK_ZoltBaros": "Obsidian",
    "SK_NyxRift": "Shadow",
    "SK_NefertariSol": "Gilded",
    "SK_AureliusVance": "Gilded",
    "SK_VikramDev": "Emerald",
    "SK_CelestineOrbis": "Azure",
    "SK_SeraphinaDawn": "Crimson",
    "SK_MaximilianGlass": "Gilded",
}


def register(features_dict, cast_dict):
    features_dict.update(PIRATE_FEATURES)
    cast_dict.update(PIRATE_CAST)
