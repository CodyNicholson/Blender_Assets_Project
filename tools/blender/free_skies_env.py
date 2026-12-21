"""Procedural clouds (10) and 360-degree islands (15) for Free Skies jetstreams.

Every builder writes closed manifold geometry into a MeshBuilder within the mobile
environment budget (<= 1500 tris HQ, <= 600 tris LQ) using only palette.py swatches.
"""
import math
import random

from mathutils import Matrix


def _q(hq, high, low):
    return high if hq else low


def _puff(mb, centre, radii, sides, rings, hq, top="cloud", bottom="cloud_shade"):
    mb.sphere(
        centre,
        radii,
        sides,
        rings,
        lambda ring, _j: bottom if ring < max(1, rings // 2) else top,
        smooth=True,
    )


def _tree(mb, x, y, z, hq, scale=1.0, trunk="wood_dark", foliage="grass_dark"):
    mb.tube((x, y, z - 0.25), (x, y, z + 0.9 * scale), 0.18 * scale, 0.14 * scale, sides=_q(hq, 4, 3), color=trunk)
    with mb.xf(Matrix.Translation((x, y, z + 0.85 * scale))):
        if hq:
            mb.lathe([(1.25 * scale, 0.0), (0.72 * scale, 1.25 * scale), (0.08 * scale, 2.5 * scale)], 5, foliage, smooth=False)
        else:
            mb.lathe([(1.25 * scale, 0.0), (0.08 * scale, 2.5 * scale)], 4, foliage, smooth=False)


def _closed_hull_with_cap(mb, rng, rows, sides, top_color="grass", under=("rock_dark", "rock"), lump=0.14, rim_scale=1.04):
    """Builds a closed rock spire plus a closed top-cap slab so the visible top is never colored by cap[0]."""
    rings = []
    ang_offsets = [rng.uniform(0.86, 1.14) for _ in range(sides)]
    for idx, (radius, z, jitter) in enumerate(rows):
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            wave = 1.0 + lump * math.sin(3 * a + idx * 0.85) * 0.55
            r = max(0.35, radius * ang_offsets[j] * wave + rng.uniform(-jitter * 0.45, jitter * 0.45))
            dz = rng.uniform(-jitter * 0.3, jitter * 0.3) if 0 < idx < len(rows) - 1 else 0.0
            ring.append((r * math.cos(a), r * math.sin(a), z + dz))
        rings.append(ring)

    top_z = rows[-1][1]
    half = len(rows) // 2
    # Close the rock spire cleanly beneath the cap.
    rock_cap_ring = [(x * 0.92, y * 0.92, top_z + 0.05) for x, y, _ in rings[-1]]
    mb.loft(
        rings + [rock_cap_ring],
        lambda i, _j: under[0] if i < half else under[1],
        caps=(True, True),
        smooth=False,
    )

    # Separate closed top cap so every visible top face uses top_color.
    cap_rings = [
        [(x * 0.95, y * 0.95, top_z - 0.15) for x, y, _ in rings[-1]],
        [(x * rim_scale, y * rim_scale, top_z + 0.06) for x, y, _ in rings[-1]],
        [(x * 0.94, y * 0.94, top_z + 0.36) for x, y, _ in rings[-1]],
    ]
    mb.loft(cap_rings, top_color, caps=(True, True), smooth=False)
    return top_z + 0.36, rings[-1]


def _closed_basin_island(
    mb,
    rng,
    rows,
    sides,
    rim_color="grass",
    bank_color="rock",
    under=("rock_dark", "rock"),
    water_outer="liftstone_dark",
    water_inner="gem_blue",
    water_deep="cloth_blue",
    rim_width=0.68,
    basin_depth=1.15,
    lump=0.14,
    hq=True,
):
    """Builds a closed 360-degree island with a sculpted recessed basin and layered water body."""
    rings = []
    ang_offsets = [rng.uniform(0.88, 1.12) for _ in range(sides)]
    for idx, (radius, z, jitter) in enumerate(rows):
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            wave = 1.0 + lump * math.sin(3 * a + idx * 0.8) * 0.55
            r = max(0.35, radius * ang_offsets[j] * wave + rng.uniform(-jitter * 0.4, jitter * 0.4))
            dz = rng.uniform(-jitter * 0.3, jitter * 0.3) if 0 < idx < len(rows) - 1 else 0.0
            ring.append((r * math.cos(a), r * math.sin(a), z + dz))
        rings.append(ring)

    top_z = rows[-1][1]
    # Single continuous closed manifold loft from bottom spire up the cliff, over the rim, and down into the basin floor.
    outer_rim = [(x * 1.03, y * 1.03, top_z + 0.12) for x, y, _ in rings[-1]]
    crest_rim = [(x * (0.5 + 0.5 * rim_width + 0.02), y * (0.5 + 0.5 * rim_width + 0.02), top_z + 0.48) for x, y, _ in rings[-1]]
    inner_lip = [(x * rim_width, y * rim_width, top_z + 0.35) for x, y, _ in rings[-1]]
    inner_floor = [(x * (rim_width * 0.84), y * (rim_width * 0.84), top_z - basin_depth) for x, y, _ in rings[-1]]

    all_rings = rings[:-1] + [outer_rim, crest_rim, inner_lip, inner_floor]
    rock_mid = max(1, (len(rings) - 1) // 2)
    outer_end = len(rings) - 1
    mb.loft(
        all_rings,
        lambda i, _j: under[0] if i < rock_mid else (under[1] if i < outer_end else (rim_color if i in (outer_end, outer_end + 1) else bank_color)),
        caps=(True, True),
        smooth=False,
    )

    # Water disc layered cleanly inside the basin strictly above inner_floor.
    pond_z = top_z - basin_depth * 0.22
    avg_r = sum(math.hypot(x, y) for x, y, _ in inner_lip) / len(inner_lip)
    water_r = avg_r * 0.96
    mb.lathe(
        [(water_r * 0.94, pond_z - 0.35), (water_r, pond_z), (water_r * 0.62, pond_z + 0.06)],
        sides,
        water_outer,
        smooth=False,
        caps=(True, True),
    )
    mb.lathe(
        [(water_r * 0.66, pond_z - 0.12), (water_r * 0.72, pond_z + 0.09), (water_r * 0.34, pond_z + 0.12)],
        _q(hq, sides, max(6, sides - 2)),
        water_inner,
        smooth=False,
        caps=(True, True),
    )
    mb.lathe(
        [(water_r * 0.36, pond_z - 0.05), (water_r * 0.38, pond_z + 0.14)],
        _q(hq, max(8, sides // 2 + 2), 6),
        water_deep,
        smooth=False,
        caps=(True, True),
    )
    return top_z + 0.48, pond_z + 0.14, avg_r, rings[-1]


# =====================================================================
# 10 NEW CLOUD SHAPES
# =====================================================================

def cloud_cumulus_tower(mb, hq):
    """Tall billowing vertical cumulus column."""
    rng = random.Random(301)
    sides = _q(hq, 8, 5)
    rings = _q(hq, 5, 3)
    # Broad flat-bottom base puffs
    for i in range(_q(hq, 5, 3)):
        a = 2 * math.pi * i / _q(hq, 5, 3)
        r = 2.6 + rng.uniform(-0.3, 0.3)
        _puff(mb, (2.2 * math.cos(a), 1.8 * math.sin(a), 1.4), (r * 1.1, r, r * 0.65), sides, rings, hq)
    # Rising stacked cumulus domes
    for z, rx, ry, rz, ox, oy in (
        (2.4, 3.3, 2.9, 2.3, 0.0, 0.0),
        (4.6, 2.7, 2.4, 2.2, 0.4, -0.3),
        (6.7, 2.1, 1.9, 1.9, -0.3, 0.2),
        (8.5, 1.35, 1.3, 1.35, 0.1, 0.0),
    ):
        _puff(mb, (ox, oy, z), (rx, ry, rz), sides, rings, hq)


def cloud_flat_stratus(mb, hq):
    """Wide, thin, layered horizontal pancake stratus deck."""
    rng = random.Random(302)
    sides = _q(hq, 8, 5)
    rings = _q(hq, 4, 3)
    layers = _q(hq, 8, 5)
    for i in range(layers):
        t = (i - (layers - 1) / 2.0) / max(1.0, (layers - 1) / 2.0)
        x = t * 6.8 + rng.uniform(-0.3, 0.3)
        y = rng.uniform(-2.2, 2.2)
        z = 0.7 + (1.0 - abs(t)) * 0.55
        rx = 3.2 - abs(t) * 0.9
        ry = 2.5 - abs(t) * 0.6
        rz = 0.75 + rng.uniform(-0.1, 0.15)
        _puff(mb, (x, y, z), (rx, ry, rz), sides, rings, hq)
    # Thin broad central sheet
    _puff(mb, (0.0, 0.0, 0.9), (6.5, 3.6, 0.65), _q(hq, 10, 6), _q(hq, 4, 3), hq)


def cloud_wispy_cirrus(mb, hq):
    """Three wind-swept curved cirrus ribbon streaks."""
    sides = _q(hq, 6, 4)
    streaks = (
        ([(-6.5, -1.8, 0.8), (-2.2, -0.6, 1.3), (2.4, 0.4, 1.1), (6.8, 1.6, 0.6)], [0.35, 0.95, 0.82, 0.25]),
        ([(-5.2, 1.6, 1.4), (-1.2, 1.2, 1.9), (3.0, 1.8, 1.6), (6.2, 2.6, 1.0)], [0.28, 0.8, 0.68, 0.22]),
        ([(-4.0, -2.8, 0.4), (0.0, -2.0, 0.9), (4.2, -1.2, 0.7)], [0.24, 0.72, 0.22]),
    )
    for pts, rads in streaks:
        mb.path(pts, rads, sides, "cloud", smooth=True)
        # Soft belly puff under the center of each streak
        mid = pts[len(pts) // 2]
        _puff(mb, (mid[0], mid[1], mid[2] - 0.15), (1.8, 0.95, 0.52), _q(hq, 6, 4), _q(hq, 3, 2), hq)


def cloud_anvil_storm(mb, hq):
    """Towering thunderhead stem flaring into a broad flat anvil top."""
    sides = _q(hq, 8, 5)
    rings = _q(hq, 4, 3)
    # Dark heavy base belly + rising stem
    _puff(mb, (0.0, 0.0, 1.2), (3.4, 2.8, 1.2), sides, rings, hq, top="cloud_shade", bottom="cloud_shade")
    _puff(mb, (0.0, 0.0, 3.1), (2.2, 2.0, 1.7), sides, rings, hq)
    _puff(mb, (0.0, 0.0, 5.0), (2.4, 2.1, 1.4), sides, rings, hq)
    # Broad flared anvil crown
    for x, y, rx, ry, rz in (
        (0.0, 0.0, 5.8, 3.6, 1.2),
        (-3.6, 0.2, 3.2, 2.5, 1.0),
        (4.2, -0.2, 3.6, 2.6, 0.95),
        (0.4, 1.8, 3.0, 2.0, 0.95),
        (-0.4, -1.8, 3.0, 2.0, 0.95),
    ):
        _puff(mb, (x, y, 6.4), (rx, ry, rz), sides, rings, hq)


def cloud_arch_bridge(mb, hq):
    """Curved cloud arch spanning between two puffy cloud pillars."""
    sides = _q(hq, 8, 5)
    rings = _q(hq, 4, 3)
    # Curved arch span
    arch_pts = [(-5.4, 0.0, 1.2), (-3.8, 0.2, 3.6), (-1.4, 0.0, 5.2), (1.4, -0.2, 5.2), (3.8, 0.0, 3.6), (5.4, 0.1, 1.2)]
    arch_r = [1.4, 1.65, 1.8, 1.8, 1.65, 1.4]
    mb.path(arch_pts, arch_r, _q(hq, 7, 5), "cloud", smooth=True)
    # End pillar clusters & top puffs
    for sx in (-1, 1):
        _puff(mb, (sx * 5.4, 0.0, 1.3), (2.3, 2.1, 1.3), sides, rings, hq)
        _puff(mb, (sx * 4.5, 0.8, 1.8), (1.6, 1.5, 1.1), sides, rings, hq)
    _puff(mb, (0.0, 0.0, 5.7), (2.4, 1.9, 1.25), sides, rings, hq)


def cloud_cluster_puffs(mb, hq):
    """Airy cluster of staggered small and medium cloudlets."""
    sides = _q(hq, 7, 5)
    rings = _q(hq, 4, 3)
    blobs = [
        (-3.6, -1.2, 1.4, 1.7, 1.4, 1.1),
        (-1.4, 1.6, 2.1, 2.0, 1.7, 1.3),
        (0.2, -0.4, 1.6, 2.2, 1.9, 1.4),
        (2.4, 1.3, 2.6, 1.6, 1.4, 1.1),
        (3.8, -1.5, 1.3, 1.5, 1.3, 1.0),
        (-0.4, -2.5, 1.0, 1.4, 1.2, 0.9),
        (1.0, 2.8, 1.5, 1.3, 1.2, 0.95),
    ]
    if not hq:
        blobs = blobs[:5]
    for x, y, z, rx, ry, rz in blobs:
        _puff(mb, (x, y, z), (rx, ry, rz), sides, rings, hq)


def cloud_spiral_vortex(mb, hq):
    """Cyclonic spiral cloud ring with sweeping curved arms."""
    sides = _q(hq, 7, 5)
    rings = _q(hq, 4, 3)
    # Central eye-wall puffs
    _puff(mb, (0.0, 0.0, 1.5), (2.3, 2.3, 1.1), sides, rings, hq)
    arms = 3 if hq else 2
    for arm in range(arms):
        base_a = 2 * math.pi * arm / arms
        pts = []
        rads = []
        steps = 5 if hq else 4
        for s in range(steps):
            t = s / (steps - 1)
            a = base_a + t * 2.1
            dist = 1.6 + t * 4.8
            pts.append((dist * math.cos(a), dist * math.sin(a), 1.3 + (1.0 - t) * 0.7))
            rads.append(1.15 * (1.0 - 0.65 * t) + 0.25)
        mb.path(pts, rads, _q(hq, 6, 4), "cloud", smooth=True)
    _puff(mb, (1.2, 0.9, 2.1), (1.5, 1.4, 0.95), sides, rings, hq)


def cloud_shelf_bank(mb, hq):
    """Massive stepped terrace / cliff-like cloud bank."""
    sides = _q(hq, 7, 5)
    rings = _q(hq, 4, 3)
    shelves = [
        (-3.2, 0.0, 1.2, 4.4, 2.8, 1.1),
        (2.8, 0.2, 1.2, 4.2, 2.7, 1.1),
        (-1.4, 0.5, 2.6, 3.8, 2.5, 1.2),
        (2.0, -0.4, 2.5, 3.4, 2.3, 1.1),
        (0.2, 0.1, 4.0, 3.2, 2.2, 1.3),
    ]
    if hq:
        shelves.extend([(-4.6, -1.1, 1.7, 2.2, 1.8, 0.95), (4.5, 1.0, 1.6, 2.3, 1.8, 0.95)])
    for x, y, z, rx, ry, rz in shelves:
        _puff(mb, (x, y, z), (rx, ry, rz), sides, rings, hq)


def cloud_lenticular_cap(mb, hq):
    """Smooth stacked lens-shaped mountain-wave clouds."""
    sides = _q(hq, 14, 8)
    lenses = ((0.6, 5.2, 0.65), (2.0, 4.1, 0.55), (3.25, 2.7, 0.45))
    for z, r, h in lenses:
        profile = [
            (r * 0.05, z - h),
            (r * 0.25, z - h * 0.96),
            (r * 0.78, z - h * 0.55),
            (r, z),
            (r * 0.76, z + h * 0.62),
            (r * 0.2, z + h),
        ]
        mb.lathe(profile, sides, lambda i, _j: "cloud_shade" if i == 1 else "cloud", smooth=True)


def cloud_twin_plume(mb, hq):
    """Asymmetric dual wind-sheared plumes trailing from a dense cloud head."""
    sides = _q(hq, 7, 5)
    rings = _q(hq, 4, 3)
    # Dense head
    _puff(mb, (-3.4, 0.0, 1.8), (2.6, 2.2, 1.7), sides, rings, hq)
    _puff(mb, (-2.2, 0.2, 2.4), (2.0, 1.8, 1.4), sides, rings, hq)
    # Two trailing wind-sheared plumes
    plume_a = [(-2.0, 0.8, 2.2), (0.8, 1.4, 2.5), (3.8, 1.8, 2.2), (6.4, 2.1, 1.6)]
    plume_b = [(-2.2, -1.0, 1.4), (0.5, -1.5, 1.6), (3.3, -1.9, 1.3), (5.8, -2.2, 0.9)]
    mb.path(plume_a, [1.45, 1.2, 0.85, 0.3], _q(hq, 6, 4), "cloud", smooth=True)
    mb.path(plume_b, [1.25, 1.0, 0.7, 0.25], _q(hq, 6, 4), "cloud_shade", smooth=True)


# =====================================================================
# 5 POND / BODY-OF-WATER ISLANDS (socket: pond_center)
# =====================================================================

def free_skies_pond_isle(mb, hq):
    """Wide lush floating island with a broad sky-pond, shoreline rocks, trees, and small pier."""
    rng = random.Random(401)
    sides = _q(hq, 14, 8)
    rows = (
        [(0.9, 0.0, 0.1), (4.4, 3.6, 0.45), (8.6, 7.6, 0.5), (11.4, 10.6, 0.25)]
        if hq
        else [(1.1, 0.0, 0.05), (6.6, 5.5, 0.4), (11.4, 10.6, 0.2)]
    )
    rim_z, pond_z, pond_r, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="grass", bank_color="rock",
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.66, basin_depth=1.15, hq=hq,
    )

    trees = _q(hq, 7, 4)
    for i in range(trees):
        a = 2 * math.pi * i / trees + 0.3
        r = rng.uniform(pond_r + 1.1, 10.2)
        _tree(mb, r * math.cos(a), r * math.sin(a), rim_z - 0.1, hq, scale=rng.uniform(0.85, 1.25))

    # Small wooden pier jutting into the pond
    pier_a = 0.65
    with mb.xf(Matrix.Translation(((pond_r + 0.5) * math.cos(pier_a), (pond_r + 0.5) * math.sin(pier_a), pond_z + 0.25)) @ Matrix.Rotation(pier_a + math.pi, 4, "Z")):
        mb.box((1.2, 0.0, 0.0), (2.8, 1.1, 0.18), "wood_deck")
        for px in (0.4, 2.2):
            mb.tube((px, -0.4, -0.8), (px, -0.4, 0.2), 0.1, sides=4, color="wood_dark")
            mb.tube((px, 0.4, -0.8), (px, 0.4, 0.2), 0.1, sides=4, color="wood_dark")

    if hq:
        for i in range(4):
            a = 2 * math.pi * i / 4 + 1.1
            r = pond_r + 0.55
            mb.sphere((r * math.cos(a), r * math.sin(a), rim_z - 0.05), 0.72, 5, 2, "rock", smooth=False)

    mb.socket("pond_center", (0.0, 0.0, pond_z))


def free_skies_lagoon_atoll(mb, hq):
    """Broad crescent-ring atoll island cradling a bright turquoise sky-lagoon."""
    rng = random.Random(402)
    sides = _q(hq, 14, 8)
    rows = (
        [(1.2, 0.0, 0.1), (5.8, 3.8, 0.5), (10.2, 7.6, 0.45), (13.0, 10.2, 0.25)]
        if hq
        else [(1.4, 0.0, 0.05), (7.6, 5.4, 0.4), (13.0, 10.2, 0.2)]
    )
    rim_z, pond_z, pond_r, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="parchment", bank_color="parchment",
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.72, basin_depth=1.05, hq=hq,
    )

    # Lush grassy crescent ridge spanning 260 degrees around the lagoon, leaving a scenic channel opening
    ridge_segs = _q(hq, 9, 5)
    for i in range(ridge_segs):
        a = -0.35 + (i / max(1, ridge_segs - 1)) * (1.45 * math.pi)
        r = 10.6
        h_bump = 0.8 + 0.7 * math.sin(i * 0.9)
        mb.sphere((r * math.cos(a), r * math.sin(a), rim_z + h_bump * 0.35), (2.2, 2.0, 1.0 + h_bump * 0.45), 6, 3, "grass", smooth=False)
        if i % 2 == 0 or not hq:
            _tree(mb, (r - 0.3) * math.cos(a), (r - 0.3) * math.sin(a), rim_z + h_bump * 0.85, hq, scale=1.05, foliage="grass")

    # Small rocky islet inside the lagoon
    mb.sphere((1.6, -1.2, pond_z + 0.25), (1.3, 1.1, 0.75), _q(hq, 6, 4), 2, "rock", smooth=False)
    mb.socket("pond_center", (-0.6, 0.4, pond_z))


def free_skies_crater_lake(mb, hq):
    """Dark jagged volcanic caldera island enclosing a deep glowing sapphire crater lake."""
    rng = random.Random(403)
    sides = _q(hq, 14, 8)
    rows = (
        [(1.0, 0.0, 0.1), (4.8, 4.0, 0.5), (9.2, 8.4, 0.5), (12.0, 11.4, 0.25)]
        if hq
        else [(1.2, 0.0, 0.05), (7.0, 6.2, 0.45), (12.0, 11.4, 0.2)]
    )
    rim_z, pond_z, pond_r, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="rock_dark", bank_color="rock_dark", under=("abyss", "rock_dark"),
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.68, basin_depth=1.5, lump=0.18, hq=hq,
    )

    # Jagged caldera rim spires around 360 degrees
    peaks = _q(hq, 10, 6)
    for i in range(peaks):
        a = 2 * math.pi * i / peaks + rng.uniform(-0.1, 0.1)
        r = rng.uniform(pond_r + 1.0, 11.0)
        h = rng.uniform(1.8, 3.8)
        with mb.xf(Matrix.Translation((r * math.cos(a), r * math.sin(a), rim_z - 0.2)) @ Matrix.Rotation(a, 4, "Z")):
            mb.lathe([(1.35, 0.0), (0.95, h * 0.55), (0.18, h)], _q(hq, 5, 4), "rock_dark" if i % 2 == 0 else "rock", smooth=False)

    # Glowing thermal crystals along the water's edge
    crystals = _q(hq, 5, 3)
    for i in range(crystals):
        a = 2 * math.pi * i / crystals + 0.4
        r = pond_r * 0.85
        with mb.xf(Matrix.Translation((r * math.cos(a), r * math.sin(a), pond_z)) @ Matrix.Rotation(0.35, 4, "Y")):
            mb.lathe([(0.32, -0.2), (0.36, 0.5), (0.06, 1.25)], 4, "liftstone", smooth=False)

    mb.socket("pond_center", (0.0, 0.0, pond_z))


def free_skies_marble_basin(mb, hq):
    """Grand white-marble & gold sanctuary island with an octagonal reflection pool."""
    rng = random.Random(404)
    sides = _q(hq, 12, 8)
    rows = (
        [(1.1, 0.0, 0.1), (5.2, 4.6, 0.4), (9.6, 9.2, 0.35), (12.4, 12.0, 0.2)]
        if hq
        else [(1.3, 0.0, 0.05), (7.2, 6.4, 0.35), (12.4, 12.0, 0.18)]
    )
    rim_z, pond_z, pond_r, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="enamel", bank_color="gold_dark", under=("rock_dark", "rock"),
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.64, basin_depth=1.1, lump=0.09, hq=hq,
    )

    # Perimeter marble & gold colonnade around the reflection pool
    cols = _q(hq, 8, 4)
    for i in range(cols):
        a = 2 * math.pi * i / cols
        cx, cy = 9.6 * math.cos(a), 9.6 * math.sin(a)
        mb.tube((cx, cy, rim_z - 0.1), (cx, cy, rim_z + 4.4), 0.34, 0.28, sides=_q(hq, 6, 4), color="enamel")
        mb.box((cx, cy, rim_z + 4.55), (0.85, 0.85, 0.3), "gold")
        if i % 2 == 0:
            mb.sphere((cx, cy, rim_z + 4.95), 0.32, 5, 2, "liftstone", smooth=False)

    # Small golden fountain plinth at the pool's center
    with mb.xf(Matrix.Translation((0.0, 0.0, pond_z - 0.1))):
        mb.lathe([(1.1, 0.0), (0.65, 0.75), (1.35, 1.05), (0.25, 1.6)], _q(hq, 8, 5), "gold", smooth=False)

    mb.socket("pond_center", (2.2, 0.0, pond_z))


def free_skies_terrace_pools(mb, hq):
    """Two-tiered verdant travertine terrace island: acts as BOTH a pond island and a waterfall source."""
    rng = random.Random(405)
    sides = _q(hq, 12, 8)
    rows = (
        [(1.0, 0.0, 0.1), (4.6, 4.0, 0.45), (8.8, 8.2, 0.45), (11.5, 11.0, 0.22)]
        if hq
        else [(1.2, 0.0, 0.05), (6.6, 5.8, 0.4), (11.5, 11.0, 0.2)]
    )
    rim_z, pond_z, pond_r, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="grass", bank_color="parchment", under=("rock_dark", "rock"),
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.66, basin_depth=1.05, hq=hq,
    )

    # Raised upper terrace shelf at -X holding a second upper spring pool that feeds the lower pond
    with mb.xf(Matrix.Translation((-4.2, 0.0, rim_z + 1.6))):
        mb.lathe([(4.4, -1.8), (4.7, 0.0), (4.2, 1.2), (3.4, 1.3)], _q(hq, 8, 6), "rock", smooth=False)
        mb.lathe([(3.5, 1.15), (3.6, 1.38), (1.5, 1.42)], _q(hq, 8, 5), "gem_blue", smooth=False)
    # Mini cascade ribbon connecting upper pool to lower pond
    mb.box((-0.6, 0.0, rim_z + 1.15), (1.1, 1.5, 2.9), "wind")

    # Carved spillway chute on the +X edge of the lower pond for cascading onto an island below
    spill_x = 10.6
    mb.box((spill_x - 0.6, 0.0, pond_z - 0.15), (2.4, 2.2, 0.6), "rock_dark")
    mb.box((spill_x, 0.0, pond_z + 0.18), (1.4, 1.6, 0.28), "wind")

    trees = _q(hq, 5, 3)
    for i in range(trees):
        a = 1.1 + i * 0.95
        _tree(mb, 8.9 * math.cos(a), 8.9 * math.sin(a), rim_z - 0.05, hq, scale=0.95)

    mb.socket("pond_center", (2.2, 0.0, pond_z))
    mb.socket("waterfall_source", (spill_x + 0.65, 0.0, pond_z + 0.1))


# =====================================================================
# 4 DEDICATED WATERFALL-SOURCE ISLANDS (socket: waterfall_source)
# =====================================================================

def free_skies_waterfall_mesa(mb, hq):
    """Tall dramatic flat-topped mesa with a hilltop spring pool and carved cliff-edge waterfall lip."""
    rng = random.Random(406)
    sides = _q(hq, 12, 8)
    rows = (
        [(0.9, 0.0, 0.1), (3.6, 4.4, 0.45), (6.8, 9.6, 0.45), (9.6, 14.5, 0.25)]
        if hq
        else [(1.1, 0.0, 0.05), (5.5, 7.6, 0.4), (9.6, 14.5, 0.2)]
    )
    rim_z, pond_z, _, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="grass", bank_color="rock",
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.62, basin_depth=0.95, lump=0.14, hq=hq,
    )

    # Carved stone spillway channel + frothy crest lip on +X
    mb.box((7.8, 0.0, pond_z - 0.15), (3.6, 2.2, 0.65), "rock_dark")
    mb.box((8.4, 0.0, pond_z + 0.22), (2.8, 1.7, 0.28), "wind")
    mb.sphere((9.7, 0.0, pond_z + 0.18), (0.8, 1.0, 0.5), 5, 2, "cloud", smooth=False)

    # Mesa pines on the opposite side of the spring
    for i in range(_q(hq, 5, 3)):
        a = 1.15 + i * 0.95
        _tree(mb, 7.6 * math.cos(a), 7.6 * math.sin(a), rim_z - 0.05, hq, scale=1.05)

    mb.socket("waterfall_source", (9.9, 0.0, pond_z + 0.15))


def free_skies_aqueduct_spire(mb, hq):
    """Tall slender gilded-marble spire crowned with an arched aqueduct cistern and cantilevered spout."""
    rng = random.Random(407)
    sides = _q(hq, 12, 8)
    rows = (
        [(0.8, 0.0, 0.1), (3.0, 4.8, 0.35), (6.0, 10.5, 0.35), (8.2, 15.2, 0.2)]
        if hq
        else [(1.0, 0.0, 0.05), (4.6, 8.0, 0.3), (8.2, 15.2, 0.18)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="enamel", under=("rock_dark", "rock"), lump=0.10)

    # Elevated marble aqueduct tank + 4 support pillars
    tank_z = top + 3.0
    for sx in (-2.4, 2.4):
        for sy in (-1.8, 1.8):
            mb.tube((sx, sy, top - 0.1), (sx, sy, tank_z), 0.32, sides=5, color="enamel")
    mb.box((0.0, 0.0, tank_z + 0.7), (6.2, 4.6, 1.4), "enamel")
    mb.box((0.0, 0.0, tank_z + 1.42), (5.2, 3.6, 0.25), "gem_blue")
    # Cantilevered gilded waterfall spout projecting to +X
    mb.box((5.6, 0.0, tank_z + 0.5), (5.4, 1.8, 0.6), "gold_dark")
    mb.box((5.8, 0.0, tank_z + 0.88), (5.2, 1.3, 0.25), "wind")

    mb.socket("waterfall_source", (8.4, 0.0, tank_z + 0.75))


def free_skies_twin_peak_cascade(mb, hq):
    """Dual-summit mountain crag island with an alpine tarn spilling out of the saddle cleft."""
    rng = random.Random(408)
    sides = _q(hq, 12, 8)
    rows = (
        [(0.9, 0.0, 0.1), (4.0, 4.2, 0.45), (7.6, 8.8, 0.45), (10.2, 13.0, 0.25)]
        if hq
        else [(1.1, 0.0, 0.05), (5.8, 6.8, 0.4), (10.2, 13.0, 0.2)]
    )
    rim_z, pond_z, _, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="grass", bank_color="rock",
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="cloth_blue",
        rim_width=0.58, basin_depth=0.9, lump=0.15, hq=hq,
    )

    # Twin rocky peaks flanking +/- Y around the central saddle tarn
    for sign, h in ((1, 6.8), (-1, 5.8)):
        with mb.xf(Matrix.Translation((-0.6, sign * 5.2, rim_z - 0.3))):
            mb.lathe([(3.4, 0.0), (2.4, h * 0.55), (0.35, h)], _q(hq, 7, 5), lambda i, _j: "cloud" if i == 2 else "rock", smooth=False)

    # Saddle cleft spillway out to +X
    mb.box((8.2, 0.0, pond_z - 0.1), (4.0, 2.0, 0.55), "rock_dark")
    mb.box((8.6, 0.0, pond_z + 0.22), (3.4, 1.5, 0.26), "wind")

    mb.socket("waterfall_source", (10.2, 0.0, pond_z + 0.15))


def free_skies_storm_spill_crag(mb, hq):
    """Dark jagged storm-peak with iron lightning mast and rain-swollen spillway notch."""
    rng = random.Random(409)
    sides = _q(hq, 12, 8)
    rows = (
        [(0.9, 0.0, 0.1), (3.8, 4.5, 0.5), (7.4, 9.8, 0.45), (9.6, 14.2, 0.25)]
        if hq
        else [(1.1, 0.0, 0.05), (5.6, 7.2, 0.45), (9.6, 14.2, 0.2)]
    )
    rim_z, pond_z, _, _ = _closed_basin_island(
        mb, rng, rows, sides,
        rim_color="storm_dark", bank_color="rock_dark", under=("abyss", "rock_dark"),
        water_outer="liftstone_dark", water_inner="gem_blue", water_deep="storm_dark",
        rim_width=0.60, basin_depth=1.0, lump=0.18, hq=hq,
    )

    # Iron lightning-rod mast + storm beacon on -X crest
    mb.tube((-5.5, 0.0, rim_z - 0.1), (-5.5, 0.0, rim_z + 6.4), 0.32, 0.1, sides=4, color="iron")
    mb.sphere((-5.5, 0.0, rim_z + 6.6), 0.48, 5, 2, "lightning", smooth=False)

    # Jagged side crags + storm spill notch on +X
    for i in range(_q(hq, 4, 2)):
        a = 1.0 + i * 1.4
        with mb.xf(Matrix.Translation((7.2 * math.cos(a), 7.2 * math.sin(a), rim_z - 0.1))):
            mb.lathe([(1.3, 0.0), (0.2, 3.2)], 4, "rock_dark", smooth=False)

    mb.box((7.9, 0.0, pond_z - 0.1), (3.6, 2.0, 0.55), "iron")
    mb.box((8.3, 0.0, pond_z + 0.22), (3.0, 1.5, 0.26), "wind")

    mb.socket("waterfall_source", (9.8, 0.0, pond_z + 0.15))


# =====================================================================
# 6 ADDITIONAL DISTINCT LANDMASS SHAPES & SIZES
# =====================================================================

def free_skies_natural_arch(mb, hq):
    """Broad floating rock base spanned by a sweeping mossy stone arch."""
    rng = random.Random(410)
    sides = _q(hq, 12, 8)
    rows = (
        [(1.0, 0.0, 0.1), (4.6, 3.8, 0.45), (8.8, 7.6, 0.45), (11.2, 10.4, 0.25)]
        if hq
        else [(1.2, 0.0, 0.05), (6.6, 5.4, 0.4), (11.2, 10.4, 0.2)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="grass", under=("rock_dark", "rock"), lump=0.15)

    # Sweeping natural stone arch ships can see and fly beneath
    arch_pts = [(-7.4, 0.0, top - 0.2), (-5.2, 0.0, top + 4.4), (0.0, 0.0, top + 7.4), (5.2, 0.0, top + 4.4), (7.4, 0.0, top - 0.2)]
    arch_r = [2.1, 1.65, 1.45, 1.65, 2.1]
    mb.path(arch_pts, arch_r, _q(hq, 7, 5), "rock", smooth=False)
    mb.box((0.0, 0.0, top + 8.35), (4.8, 2.2, 0.55), "grass")

    for i in range(_q(hq, 4, 2)):
        a = 0.8 + i * 1.5
        _tree(mb, 7.5 * math.cos(a), 7.5 * math.sin(a), top, hq, scale=1.0)


def free_skies_needle_spire(mb, hq):
    """Tall, slender vertical rock pinnacle with stepped ledges and summit beacon."""
    rng = random.Random(411)
    sides = _q(hq, 10, 7)
    rows = (
        [(0.7, 0.0, 0.08), (2.6, 5.5, 0.35), (5.0, 12.0, 0.35), (5.8, 17.5, 0.22)]
        if hq
        else [(0.9, 0.0, 0.05), (3.8, 9.0, 0.3), (5.8, 17.5, 0.2)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="grass", under=("rock_dark", "rock"), lump=0.14)

    # Stepped vertical pinnacle rising to ~24m
    with mb.xf(Matrix.Translation((0.0, 0.0, top - 0.1))):
        mb.lathe([(2.8, 0.0), (2.2, 2.4), (1.3, 4.8), (0.35, 6.2)], _q(hq, 8, 5), "rock_dark", smooth=False)
    mb.sphere((0.0, 0.0, top + 6.4), 0.55, 5, 2, "lamp", smooth=False)

    if hq:
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.4
            _tree(mb, 3.9 * math.cos(a), 3.9 * math.sin(a), top, hq, scale=0.85)


def free_skies_crystal_cluster(mb, hq):
    """Fractured rock core bristling with giant glowing Lift-Stone crystal spires."""
    rng = random.Random(412)
    sides = _q(hq, 12, 8)
    rows = (
        [(0.9, 0.0, 0.1), (4.0, 4.0, 0.45), (7.6, 8.2, 0.45), (9.2, 11.2, 0.25)]
        if hq
        else [(1.1, 0.0, 0.05), (5.8, 6.0, 0.4), (9.2, 11.2, 0.2)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="liftstone_dark", under=("rock_dark", "liftstone_dark"), lump=0.18)

    # Central towering Lift-Stone crystal spire
    with mb.xf(Matrix.Translation((0.0, 0.0, top - 0.2))):
        mb.lathe([(2.2, 0.0), (2.4, 3.4), (0.25, 8.2)], _q(hq, 6, 4), "liftstone", smooth=False)

    # Angled ring of erupting crystals
    shards = _q(hq, 8, 4)
    for i in range(shards):
        a = 2 * math.pi * i / shards + 0.25
        tilt = 0.42 + (i % 2) * 0.22
        h = 4.6 + (i % 3) * 1.1
        with mb.xf(Matrix.Translation((4.8 * math.cos(a), 4.8 * math.sin(a), top - 0.3)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(tilt, 4, "Y")):
            mb.lathe([(1.0, -0.4), (1.1, h * 0.5), (0.12, h)], _q(hq, 5, 4), "liftstone", smooth=False)


def free_skies_scrap_hulk(mb, hq):
    """Elongated salvage shoal fused around the upturned wrecked prow of a ruined airship."""
    rng = random.Random(413)
    sides = _q(hq, 12, 8)
    rows = (
        [(1.0, 0.0, 0.12), (4.6, 3.6, 0.5), (8.6, 7.6, 0.5), (10.6, 10.4, 0.25)]
        if hq
        else [(1.2, 0.0, 0.05), (6.6, 5.4, 0.45), (10.6, 10.4, 0.2)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="rust_dark", under=("rust_dark", "rock_dark"), lump=0.18)

    # Tilted wrecked ship hull jutting diagonally across the shoal
    with mb.xf(Matrix.Translation((0.4, 0.0, top + 0.5)) @ Matrix.Rotation(0.32, 4, "Y") @ Matrix.Rotation(0.35, 4, "Z")):
        hull = [
            [(-1.2, -6.2, 0.5), (0.0, -6.2, -0.4), (1.2, -6.2, 0.5), (1.4, -6.2, 2.3), (-1.4, -6.2, 2.3)],
            [(-2.4, -1.5, 0.3), (0.0, -1.5, -0.8), (2.4, -1.5, 0.3), (2.6, -1.5, 2.8), (-2.6, -1.5, 2.8)],
            [(-1.9, 3.8, 0.4), (0.0, 3.8, -0.6), (1.9, 3.8, 0.4), (2.1, 3.8, 2.6), (-2.1, 3.8, 2.6)],
            [(-0.3, 6.8, 0.8), (0.0, 6.8, 0.2), (0.3, 6.8, 0.8), (0.4, 6.8, 3.1), (-0.4, 6.8, 3.1)],
        ]
        mb.loft(hull, lambda i, j: "wood_dark" if j % 2 else "rust", caps=(True, True), smooth=False)

    # Broken smokestack + glowing ember brazier
    mb.tube((-4.2, 2.6, top - 0.1), (-4.2, 2.6, top + 4.8), 0.55, 0.42, sides=5, color="iron")
    mb.sphere((-4.2, 2.6, top + 5.0), 0.42, 5, 2, "ember", smooth=False)


def free_skies_windmill_butte(mb, hq):
    """Stepped grassy plateau butte topped with a steampunk windmill tower and canvas sails."""
    rng = random.Random(414)
    sides = _q(hq, 12, 8)
    rows = (
        [(0.9, 0.0, 0.1), (4.2, 3.8, 0.45), (7.8, 7.6, 0.4), (9.6, 10.6, 0.22)]
        if hq
        else [(1.1, 0.0, 0.05), (6.0, 5.4, 0.35), (9.6, 10.6, 0.2)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="grass", under=("rock_dark", "rock"), lump=0.14)

    # Windmill tower
    with mb.xf(Matrix.Translation((0.0, 0.0, top - 0.1))):
        mb.lathe([(2.2, 0.0), (1.75, 4.6), (2.05, 4.9), (0.2, 7.4)], _q(hq, 8, 5), lambda i, _j: "faction_a" if i >= 2 else "wood_mid", smooth=False)
    # Four canvas windmill sails facing -Y
    hub_z = top + 4.2
    mb.box((0.0, -1.8, hub_z), (0.55, 0.8, 0.55), "iron")
    for k in range(4):
        ang = k * math.pi * 0.5 + 0.35
        with mb.xf(Matrix.Translation((0.0, -2.1, hub_z)) @ Matrix.Rotation(ang, 4, "Y")):
            mb.tube((0.0, 0.0, 0.25), (0.0, 0.0, 4.0), 0.1, sides=4, color="wood_dark")
            mb.box((0.55, 0.0, 2.35), (0.9, 0.08, 2.7), "canvas")

    for i in range(_q(hq, 4, 2)):
        a = 0.6 + i * 1.4
        _tree(mb, 6.8 * math.cos(a), 6.8 * math.sin(a), top, hq, scale=0.95)


def free_skies_obelisk_sanctum(mb, hq):
    """Broad octagonal marble-and-gold plateau crowned by a towering glowing sun-obelisk."""
    rng = random.Random(415)
    sides = _q(hq, 10, 8)
    rows = (
        [(1.0, 0.0, 0.1), (4.8, 4.4, 0.35), (8.8, 8.8, 0.3), (10.8, 11.4, 0.2)]
        if hq
        else [(1.2, 0.0, 0.05), (6.6, 6.2, 0.3), (10.8, 11.4, 0.18)]
    )
    top, _ = _closed_hull_with_cap(mb, rng, rows, sides, top_color="enamel", under=("rock_dark", "rock"), lump=0.08)

    # Stepped plinth + towering central sun-obelisk
    with mb.xf(Matrix.Translation((0.0, 0.0, top - 0.1))):
        mb.lathe([(4.4, 0.0), (4.2, 1.0), (2.2, 1.3), (1.5, 8.6), (0.15, 10.6)], 4, lambda i, _j: "gold" if i in (1, 3) else "enamel", smooth=False, phase=math.pi * 0.25)
    mb.sphere((0.0, 0.0, top + 10.9), 0.6, 5, 3, "liftstone", smooth=False)

    # 4 corner gilded pylons
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.5
        px, py = 7.8 * math.cos(a), 7.8 * math.sin(a)
        with mb.xf(Matrix.Translation((px, py, top - 0.1))):
            mb.lathe([(0.95, 0.0), (0.7, 3.6), (0.12, 4.8)], 4, "gold_dark", smooth=False)
        mb.sphere((px, py, top + 5.0), 0.34, 5, 2, "liftstone", smooth=False)


# =====================================================================
# NON-CONICAL LANDMASS HELPERS & 15 NEW ISLAND SHAPES
# =====================================================================

def _rock_prism_chain(mb, points, widths, depths, top_z, top_color="grass", under=("rock_dark", "rock"), closed=False, jitter_seed=0):
    """Sweeps a broad bluff cliff cross-section with a blunt rocky keel along any 2D polyline or closed loop."""
    rng = random.Random(jitter_seed) if jitter_seed else None
    n_pts = len(points)
    rings = []
    for i, (px, py) in enumerate(points):
        if closed:
            p_prev = points[(i - 1) % n_pts]
            p_next = points[(i + 1) % n_pts]
        else:
            p_prev = points[max(0, i - 1)]
            p_next = points[min(n_pts - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tlen = max(1e-5, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen

        w = widths[i] * (rng.uniform(0.92, 1.08) if rng else 1.0)
        d = depths[i] * (rng.uniform(0.92, 1.08) if rng else 1.0)
        dz_top = rng.uniform(-0.18, 0.18) if rng else 0.0
        tz = top_z + dz_top

        # 6-point cross-section ordered so j=4 is the flat top deck and caps use rock (j=0).
        offsets = [
            (-w * 0.88, tz - d * 0.55),
            (-w * 0.44, tz - d),
            (w * 0.44, tz - d),
            (w * 0.88, tz - d * 0.55),
            (w, tz + 0.16),
            (-w, tz + 0.16),
        ]
        rings.append([(px + nx * s, py + ny * s, z) for s, z in offsets])

    if closed:
        rings = rings + [rings[0]]

    def _color(_i, j):
        if j in (0, 1, 2):
            return under[0]
        if j == 4:
            return top_color
        return under[1]

    mb.loft(rings, _color, caps=(not closed, not closed), smooth=False)


def _rock_slab(mb, cx, cy, z_bot, z_top, sx, sy, top_color="grass", under=("rock_dark", "rock"), sides=8, seed=1):
    """Builds a broad flat-bottomed stratified rock slab plus a separate closed top cap."""
    rng = random.Random(seed)
    h = z_top - z_bot
    ang_jitter = [rng.uniform(0.86, 1.14) for _ in range(sides)]
    levels = [
        (0.76, z_bot),
        (0.96, z_bot + h * 0.30),
        (1.04, z_bot + h * 0.64),
        (0.98, z_top - 0.18),
    ]
    rings = []
    for scale, z in levels:
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            rx = sx * scale * ang_jitter[j]
            ry = sy * scale * ang_jitter[j]
            ring.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
        rings.append(ring)

    mb.loft(rings, lambda i, _j: under[0] if i < 1 else under[1], caps=(True, True), smooth=False)
    cap_rings = [
        [(cx + (x - cx) * 0.94, cy + (y - cy) * 0.94, z_top - 0.42) for x, y, _ in rings[-1]],
        [(cx + (x - cx) * 1.04, cy + (y - cy) * 1.04, z_top - 0.04) for x, y, _ in rings[-1]],
        [(cx + (x - cx) * 0.92, cy + (y - cy) * 0.92, z_top + 0.32) for x, y, _ in rings[-1]],
    ]
    mb.loft(cap_rings, top_color, caps=(True, True), smooth=False)
    return z_top + 0.32


def _pond_disc(mb, cx, cy, z, radius, sides, outer="liftstone_dark", inner="gem_blue", deep="cloth_blue"):
    """Closed multi-ring pond surface resting cleanly on a deck or basin."""
    with mb.xf(Matrix.Translation((cx, cy, z))):
        mb.lathe([(radius * 0.9, -0.18), (radius, 0.0), (radius * 0.62, 0.06)], sides, outer, smooth=False, caps=(True, True))
        mb.lathe([(radius * 0.66, -0.08), (radius * 0.72, 0.08), (radius * 0.32, 0.11)], max(6, sides - 2), inner, smooth=False, caps=(True, True))
        mb.lathe([(radius * 0.35, -0.02), (radius * 0.36, 0.13)], 6, deep, smooth=False, caps=(True, True))


def free_skies_l_shape_isle(mb, hq):
    """L-shaped floating peninsula with two perpendicular cliff arms and a sheltered elbow pond."""
    pts = [(-9.5, 4.5), (-4.0, 4.5), (3.5, 4.5), (4.5, 3.5), (4.5, -3.5), (4.5, -9.5)]
    widths = [3.0, 3.5, 4.0, 4.2, 3.4, 2.9]
    depths = [7.8, 9.6, 11.2, 11.4, 9.4, 7.6]
    if not hq:
        pts = [(-9.5, 4.5), (4.0, 4.0), (4.5, -9.5)]
        widths = [3.1, 4.2, 3.0]
        depths = [8.0, 11.4, 7.8]
    top_z = 11.4
    _rock_prism_chain(mb, pts, widths, depths, top_z, top_color="grass", under=("rock_dark", "rock"), jitter_seed=501)

    # Corner stone terrace + sheltered elbow pond
    _pond_disc(mb, 3.4, 3.4, top_z + 0.24, 2.5, _q(hq, 10, 6))
    # Timber jetty & trees along both arms
    mb.box((-0.5, 2.2, top_z + 0.25), (1.3, 2.4, 0.18), "wood_deck")
    for tx, ty in ((-7.2, 5.2), (-3.0, 6.2), (6.0, 4.8), (6.1, -1.8), (4.9, -7.2)):
        _tree(mb, tx, ty, top_z + 0.12, hq, scale=0.95)
    mb.socket("pond_center", (3.4, 3.4, top_z + 0.36))


def free_skies_c_shape_atoll(mb, hq):
    """C-shaped crescent horseshoe atoll enclosing an open sky bay and inner cove pool."""
    steps = _q(hq, 11, 7)
    pts, widths, depths = [], [], []
    # 250-degree arc opening toward +X (from +55 deg around to +305 deg)
    for i in range(steps):
        t = i / (steps - 1)
        a = math.radians(55.0 + t * 250.0)
        r = 8.4 + 0.6 * math.sin(t * math.pi)
        pts.append((r * math.cos(a), r * math.sin(a)))
        widths.append(2.3 + 1.5 * math.sin(t * math.pi))
        depths.append(7.4 + 3.6 * math.sin(t * math.pi))
    top_z = 11.0
    _rock_prism_chain(mb, pts, widths, depths, top_z, top_color="parchment", under=("rock_dark", "rock"), jitter_seed=502)

    # Inner grassy crescent ridge & sheltered lagoon pool tucked inside the back curve (-X)
    _pond_disc(mb, -7.8, 0.0, top_z + 0.24, 2.6, _q(hq, 10, 6))
    for i in range(_q(hq, 6, 3)):
        a = math.radians(80.0 + i * (200.0 / max(1, _q(hq, 6, 3) - 1)))
        _tree(mb, 9.6 * math.cos(a), 9.6 * math.sin(a), top_z + 0.12, hq, scale=1.0, foliage="grass")
    mb.socket("pond_center", (-7.8, 0.0, top_z + 0.36))


def free_skies_s_shape_ridge(mb, hq):
    """S-shaped winding mountain ridge with a high spring notch spilling off the forward bend."""
    steps = _q(hq, 10, 6)
    pts, widths, depths = [], [], []
    for i in range(steps):
        t = (i / (steps - 1)) * 2.0 - 1.0  # -1..+1
        x = t * 10.5
        y = 4.6 * math.sin(t * math.pi * 0.95)
        pts.append((x, y))
        widths.append(2.6 + 0.9 * (1.0 - abs(t) * 0.4))
        depths.append(8.5 + 3.2 * (1.0 - abs(t) * 0.3))
    top_z = 12.2
    _rock_prism_chain(mb, pts, widths, depths, top_z, top_color="grass", under=("rock_dark", "rock"), jitter_seed=503)

    # Craggy twin spine humps along the S-curve
    for cx, cy, h in ((-5.0, -4.4, 3.8), (1.0, 1.4, 4.4)):
        with mb.xf(Matrix.Translation((cx, cy, top_z))):
            mb.lathe([(2.2, 0.0), (1.5, h * 0.55), (0.25, h)], _q(hq, 6, 4), "rock", smooth=False)
    # Spring pool & cantilevered spillway at +X end
    _pond_disc(mb, 7.6, 2.8, top_z + 0.24, 1.9, _q(hq, 8, 5))
    mb.box((9.6, 2.1, top_z + 0.15), (3.2, 1.5, 0.45), "rock_dark")
    mb.box((10.0, 2.1, top_z + 0.42), (2.8, 1.2, 0.24), "wind")
    mb.socket("waterfall_source", (11.2, 2.1, top_z + 0.36))


def free_skies_ring_atoll(mb, hq):
    """O-shaped hollow ring island with an open fly-through sky hole in the center."""
    steps = _q(hq, 12, 8)
    pts, widths, depths = [], [], []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        r = 9.2 + 0.55 * math.cos(2 * a)
        pts.append((r * math.cos(a), r * math.sin(a)))
        widths.append(2.7 + 0.4 * math.sin(3 * a))
        depths.append(8.8 + 1.8 * math.cos(2 * a))
    top_z = 11.4
    _rock_prism_chain(mb, pts, widths, depths, top_z, top_color="grass", under=("rock_dark", "rock"), closed=True, jitter_seed=504)

    for i in range(_q(hq, 6, 3)):
        a = 2 * math.pi * i / _q(hq, 6, 3) + 0.3
        _tree(mb, 9.2 * math.cos(a), 9.2 * math.sin(a), top_z + 0.12, hq, scale=0.95)
    mb.box((0.0, 9.2, top_z + 0.55), (2.2, 1.8, 0.7), "rock", top_scale=0.8)


def free_skies_twin_bridge_isle(mb, hq):
    """Two sheared cliff plateaus separated by an open sky gap and linked by an arched bridge."""
    top_a = _rock_slab(mb, -7.2, 0.0, 1.2, 11.6, 4.6, 5.8, top_color="grass", under=("rock_dark", "rock"), sides=_q(hq, 8, 6), seed=505)
    top_b = _rock_slab(mb, 7.2, 0.5, 0.0, 12.6, 4.8, 5.4, top_color="grass", under=("rock_dark", "rock"), sides=_q(hq, 8, 6), seed=506)

    # Arched timber-and-stone sky bridge spanning the central gap (-3.2 to +3.2)
    bridge_pts = [(-3.8, 0.1, top_a - 0.1), (-1.8, 0.2, top_a + 1.4), (0.0, 0.25, top_a + 1.95), (1.8, 0.3, top_b + 0.6), (3.8, 0.4, top_b - 0.1)]
    mb.path(bridge_pts, [0.95, 0.9, 0.85, 0.9, 0.95], 4, "wood_deck", smooth=False)
    for sx in (-3.2, 3.2):
        mb.tube((sx, -0.7, top_a), (sx, -0.7, top_a + 2.2), 0.14, sides=4, color="wood_dark")
        mb.sphere((sx, -0.7, top_a + 2.35), 0.26, 4, 2, "lamp", smooth=False)
    _tree(mb, -8.4, 2.2, top_a, hq, scale=1.0)
    _tree(mb, 8.2, -2.0, top_b, hq, scale=1.05)


def free_skies_t_shape_bastion(mb, hq):
    """T-shaped imperial stone fortress plateau with vertical buttressed walls and gilded parapets."""
    # Crossbar along X at +Y, stem extending along -Y
    _rock_prism_chain(
        mb,
        [(-9.6, 4.6), (0.0, 4.6), (9.6, 4.6)],
        [3.3, 3.6, 3.3],
        [9.8, 11.2, 9.8],
        12.0,
        top_color="enamel",
        under=("rock_dark", "iron"),
        jitter_seed=507,
    )
    _rock_prism_chain(
        mb,
        [(0.0, 2.2), (0.0, -4.5), (0.0, -9.8)],
        [3.4, 3.1, 2.8],
        [10.8, 9.6, 8.2],
        12.0,
        top_color="enamel",
        under=("rock_dark", "iron"),
        jitter_seed=508,
    )
    # Central bastion keep + 3 arm beacon towers
    mb.box((0.0, 4.6, 13.6), (4.8, 4.2, 3.2), "enamel")
    mb.box((0.0, 4.6, 15.4), (5.1, 4.5, 0.4), "gold")
    for px, py in ((-8.6, 4.6), (8.6, 4.6), (0.0, -8.8)):
        with mb.xf(Matrix.Translation((px, py, 12.1))):
            mb.lathe([(1.1, 0.0), (0.85, 3.8), (0.15, 5.0)], 4, "gold_dark", smooth=False)
        mb.sphere((px, py, 17.3), 0.38, 5, 2, "liftstone", smooth=False)


def free_skies_tabletop_mesa(mb, hq):
    """Elongated flat-bottomed stratified canyon mesa with a hilltop spring spout."""
    z1 = _rock_slab(mb, -1.0, 0.0, 0.0, 5.2, 10.2, 5.6, top_color="rock", under=("rock_dark", "rock"), sides=_q(hq, 10, 7), seed=509)
    z2 = _rock_slab(mb, 0.5, 0.2, 4.8, 10.6, 8.6, 4.8, top_color="grass", under=("rock", "rock_dark"), sides=_q(hq, 10, 7), seed=510)
    # Upper stepped caprock + hilltop spring feeding +X lip
    z3 = _rock_slab(mb, -2.4, 0.0, 10.4, 13.8, 4.6, 3.4, top_color="grass", under=("rock_dark", "rock"), sides=_q(hq, 8, 6), seed=511)
    _pond_disc(mb, 4.5, 0.2, z2 + 0.06, 2.0, _q(hq, 8, 5))
    mb.box((7.5, 0.2, z2 + 0.04), (3.4, 1.5, 0.35), "rock_dark")
    mb.box((7.8, 0.2, z2 + 0.26), (3.0, 1.2, 0.2), "wind")
    _tree(mb, -3.5, 1.2, z3, hq, scale=0.95)
    mb.socket("waterfall_source", (9.2, 0.2, z2 + 0.2))


def free_skies_overhang_shelf(mb, hq):
    """Cantilevered cliff prow jutting diagonally upward from an anchor crag with a dramatic spout."""
    pts = [(-8.0, 0.0), (-2.5, 0.0), (4.0, 0.0), (10.2, 0.0)]
    widths = [4.6, 4.2, 3.4, 2.2]
    depths = [11.5, 7.5, 4.2, 2.2]
    # Rising cantilevered rock prow
    rings = []
    for i, (px, py) in enumerate(pts):
        w, d = widths[i], depths[i]
        tz = 10.2 + i * 1.45
        offsets = [
            (-w * 0.85, tz - d * 0.55),
            (-w * 0.45, tz - d),
            (w * 0.45, tz - d),
            (w * 0.85, tz - d * 0.55),
            (w, tz + 0.16),
            (-w, tz + 0.16),
        ]
        rings.append([(px, py + s, z) for s, z in offsets])
    mb.loft(rings, lambda _i, j: "rock_dark" if j in (0, 1, 2) else ("grass" if j == 4 else "rock"), caps=(True, True), smooth=False)

    # Anchor crag & overhanging spring spillway at +X prow tip
    with mb.xf(Matrix.Translation((-6.0, 0.0, 10.2))):
        mb.lathe([(2.8, 0.0), (1.8, 3.8), (0.3, 6.2)], _q(hq, 7, 5), "rock_dark", smooth=False)
    mb.box((8.8, 0.0, 14.85), (3.4, 1.6, 0.26), "wind")
    mb.socket("waterfall_source", (10.4, 0.0, 14.85))


def free_skies_stepped_cascade(mb, hq):
    """Three descending rectangular cliff terraces with upper & lower pools and front spillway."""
    z_hi = _rock_slab(mb, -6.2, 0.0, 3.2, 14.2, 4.8, 5.2, top_color="grass", under=("rock_dark", "rock"), sides=6, seed=512)
    z_mid = _rock_slab(mb, -0.4, 0.0, 1.4, 11.4, 5.0, 5.6, top_color="grass", under=("rock_dark", "rock"), sides=6, seed=513)
    z_lo = _rock_slab(mb, 5.6, 0.0, 0.0, 8.8, 5.2, 5.8, top_color="grass", under=("rock_dark", "rock"), sides=6, seed=514)

    # Upper & lower pools + connecting cascade strip
    _pond_disc(mb, -6.2, 0.0, z_hi + 0.06, 2.4, _q(hq, 8, 5))
    mb.box((-3.2, 0.0, (z_hi + z_mid) * 0.5), (1.3, 1.8, z_hi - z_mid + 0.4), "wind")
    _pond_disc(mb, 5.6, 0.0, z_lo + 0.06, 3.1, _q(hq, 10, 6))
    mb.box((2.4, 0.0, (z_mid + z_lo) * 0.5), (1.3, 1.8, z_mid - z_lo + 0.4), "wind")

    # Spill lip off +X edge of lower terrace
    mb.box((9.5, 0.0, z_lo + 0.04), (2.4, 1.8, 0.35), "rock_dark")
    mb.box((9.8, 0.0, z_lo + 0.24), (2.0, 1.4, 0.22), "wind")
    mb.socket("pond_center", (5.6, 0.0, z_lo + 0.18))
    mb.socket("waterfall_source", (10.7, 0.0, z_lo + 0.2))


def free_skies_archipelago_cluster(mb, hq):
    """Asymmetric floating cluster of 4 staggered rock slabs connected by stone ribs and timber spans."""
    slabs = [
        (-5.8, -3.5, 0.5, 10.2, 4.4, 3.8, 515),
        (2.8, -5.0, 2.2, 11.8, 3.8, 3.4, 516),
        (5.8, 3.8, 0.0, 9.6, 4.6, 4.0, 517),
        (-2.8, 5.2, 3.4, 13.2, 3.6, 3.4, 518),
    ]
    tops = []
    for cx, cy, zb, zt, sx, sy, sd in slabs:
        tops.append(_rock_slab(mb, cx, cy, zb, zt, sx, sy, top_color="grass", under=("rock_dark", "rock"), sides=_q(hq, 7, 5), seed=sd))

    # Timber & stone causeways linking the 4 chunks
    links = [((-2.8, -3.8, tops[0]), (0.2, -4.6, tops[1])), ((4.0, -2.5, tops[1]), (5.0, 1.2, tops[2])), ((2.4, 4.2, tops[2]), (-0.2, 4.9, tops[3]))]
    for p0, p1 in links:
        mb.tube(p0, p1, 0.65, sides=4, color="wood_mid")
    _tree(mb, -6.5, -3.5, tops[0], hq, scale=0.9)
    _tree(mb, 6.4, 4.2, tops[2], hq, scale=1.0)
    _tree(mb, -3.0, 5.5, tops[3], hq, scale=0.95)


def free_skies_cross_sanctum(mb, hq):
    """Four-winged Cross/X-shaped marble-and-gold sky sanctum with a central reflection pool."""
    for ang in (math.pi * 0.25, -math.pi * 0.25):
        c, s = math.cos(ang), math.sin(ang)
        pts = [(-10.2 * c, -10.2 * s), (0.0, 0.0), (10.2 * c, 10.2 * s)]
        _rock_prism_chain(mb, pts, [2.5, 3.8, 2.5], [7.8, 10.8, 7.8], 11.4, top_color="enamel", under=("rock_dark", "rock"), jitter_seed=519)

    _pond_disc(mb, 0.0, 0.0, 11.65, 3.4, _q(hq, 10, 6))
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.5
        px, py = 8.6 * math.cos(a), 8.6 * math.sin(a)
        with mb.xf(Matrix.Translation((px, py, 11.5))):
            mb.lathe([(1.0, 0.0), (0.75, 4.0), (0.15, 5.4)], 4, "gold", smooth=False)
        mb.sphere((px, py, 17.1), 0.38, 5, 2, "liftstone", smooth=False)
    mb.socket("pond_center", (0.0, 0.0, 11.75))


def free_skies_forked_scrapyard(mb, hq):
    """Y-shaped forked salvage drydock with twin iron-clad prongs and an overhead crane."""
    # Rear stem at -X splitting into two prongs at +X/+Y and +X/-Y
    _rock_prism_chain(mb, [(-10.0, 0.0), (-2.0, 0.0), (7.5, 6.2)], [3.2, 3.6, 2.6], [9.2, 10.6, 7.6], 11.0, top_color="rust_dark", under=("rust_dark", "rock_dark"), jitter_seed=520)
    _rock_prism_chain(mb, [(-2.0, 0.0), (7.5, -6.2)], [3.4, 2.6], [10.2, 7.6], 11.0, top_color="rust_dark", under=("rust_dark", "rock_dark"), jitter_seed=521)

    # Drydock gantry crane spanning across the central slip
    mb.tube((2.5, -5.8, 11.0), (2.5, -5.8, 17.6), 0.35, 0.28, sides=4, color="iron")
    mb.tube((2.5, 5.8, 11.0), (2.5, 5.8, 17.6), 0.35, 0.28, sides=4, color="iron")
    mb.box((2.5, 0.0, 17.6), (1.1, 12.6, 0.7), "rust")
    mb.box((-6.2, 0.0, 12.2), (3.6, 2.6, 2.2), "rust_dark")
    mb.sphere((-6.2, 0.0, 13.6), 0.45, 5, 2, "ember", smooth=False)


def free_skies_shattered_jaws(mb, hq):
    """Two curved basalt storm-jaws facing across an open canyon rift with lightning fangs."""
    steps = _q(hq, 6, 4)
    for sign, seed in ((1, 522), (-1, 523)):
        pts, widths, depths = [], [], []
        for i in range(steps):
            t = (i / (steps - 1)) * 2.0 - 1.0
            x = t * 8.2
            y = sign * (7.2 - 3.2 * (1.0 - t * t))
            pts.append((x, y))
            widths.append(2.2 + 1.0 * (1.0 - abs(t) * 0.4))
            depths.append(8.0 + 3.4 * (1.0 - abs(t) * 0.3))
        _rock_prism_chain(mb, pts, widths, depths, 11.6, top_color="storm_dark", under=("abyss", "rock_dark"), jitter_seed=seed)
        # Jagged inward-leaning basalt fangs
        for fx in (-3.2, 3.2):
            with mb.xf(Matrix.Translation((fx, sign * 5.2, 11.5)) @ Matrix.Rotation(-sign * 0.28, 4, "X")):
                mb.lathe([(1.3, 0.0), (0.8, 3.6), (0.15, 6.2)], 4, "rock_dark", smooth=False)
    # Deep lower rock arch keel tying the twin jaws together below the open canyon pass
    mb.tube((0.0, -4.4, 3.2), (0.0, 4.4, 3.2), 1.4, sides=5, color="rock_dark")
    mb.sphere((3.2, 4.2, 17.8), 0.44, 5, 2, "lightning", smooth=False)


def free_skies_floating_ribs(mb, hq):
    """Long narrow sky-reef spine lined with sweeping curved stone and iron ribs."""
    pts = [(-11.0, 0.0), (-4.0, 0.8), (4.0, -0.8), (11.0, 0.0)]
    _rock_prism_chain(mb, pts, [2.4, 3.1, 3.1, 2.4], [7.8, 9.6, 9.6, 7.8], 10.6, top_color="rust_dark", under=("rock_dark", "rock"), jitter_seed=524)

    ribs = _q(hq, 5, 3)
    for i in range(ribs):
        x = -7.2 + i * (14.4 / max(1, ribs - 1))
        for sign in (1, -1):
            rib_pts = [(x, 0.0, 10.4), (x, sign * 4.5, 13.8), (x, sign * 7.2, 11.5), (x, sign * 6.4, 8.2)]
            mb.path(rib_pts, [0.75, 0.65, 0.45, 0.22], 4, "iron" if i % 2 else "rock", smooth=False)


def free_skies_sky_pagoda_steps(mb, hq):
    """Three wide staggered horizontal marble platters linked by glowing Lift-Stone core pillars."""
    z1 = _rock_slab(mb, -4.5, -2.5, 0.0, 4.0, 7.8, 6.2, top_color="enamel", under=("rock_dark", "enamel"), sides=8, seed=525)
    z2 = _rock_slab(mb, 2.5, 2.2, 6.8, 10.6, 7.2, 5.8, top_color="enamel", under=("rock_dark", "enamel"), sides=8, seed=526)
    z3 = _rock_slab(mb, -1.0, 0.2, 13.4, 17.0, 6.2, 5.2, top_color="enamel", under=("rock_dark", "enamel"), sides=8, seed=527)

    # Glowing Lift-Stone core columns bridging the open air gaps between platters
    mb.tube((-1.0, 0.0, z1 - 0.2), (-1.0, 0.0, z2 - 2.0), 1.15, sides=6, color="liftstone")
    mb.tube((0.6, 1.0, z2 - 0.2), (0.6, 1.0, z3 - 2.0), 1.05, sides=6, color="liftstone")
    for px, py in ((-4.2, -2.2), (3.4, 2.4)):
        mb.box((px, py, z3 + 0.35), (1.8, 1.8, 0.7), "gold")
    # Upper spillway on +X edge of top platter
    mb.box((5.2, 0.2, z3 + 0.14), (3.2, 1.8, 0.36), "gold_dark")
    mb.box((5.5, 0.2, z3 + 0.38), (2.8, 1.4, 0.22), "wind")
    mb.socket("waterfall_source", (6.9, 0.2, z3 + 0.3))


FREE_SKIES_ENV = {
    # 10 new clouds
    "SM_Env_Cloud_CumulusTower": cloud_cumulus_tower,
    "SM_Env_Cloud_FlatStratus": cloud_flat_stratus,
    "SM_Env_Cloud_WispyCirrus": cloud_wispy_cirrus,
    "SM_Env_Cloud_AnvilStorm": cloud_anvil_storm,
    "SM_Env_Cloud_ArchBridge": cloud_arch_bridge,
    "SM_Env_Cloud_ClusterPuffs": cloud_cluster_puffs,
    "SM_Env_Cloud_SpiralVortex": cloud_spiral_vortex,
    "SM_Env_Cloud_ShelfBank": cloud_shelf_bank,
    "SM_Env_Cloud_LenticularCap": cloud_lenticular_cap,
    "SM_Env_Cloud_TwinPlume": cloud_twin_plume,
    # 15 initial islands
    "SM_Env_FreeSkiesPondIsle": free_skies_pond_isle,
    "SM_Env_FreeSkiesLagoonAtoll": free_skies_lagoon_atoll,
    "SM_Env_FreeSkiesCraterLake": free_skies_crater_lake,
    "SM_Env_FreeSkiesMarbleBasin": free_skies_marble_basin,
    "SM_Env_FreeSkiesTerracePools": free_skies_terrace_pools,
    "SM_Env_FreeSkiesWaterfallMesa": free_skies_waterfall_mesa,
    "SM_Env_FreeSkiesAqueductSpire": free_skies_aqueduct_spire,
    "SM_Env_FreeSkiesTwinPeakCascade": free_skies_twin_peak_cascade,
    "SM_Env_FreeSkiesStormSpillCrag": free_skies_storm_spill_crag,
    "SM_Env_FreeSkiesNaturalArch": free_skies_natural_arch,
    "SM_Env_FreeSkiesNeedleSpire": free_skies_needle_spire,
    "SM_Env_FreeSkiesCrystalCluster": free_skies_crystal_cluster,
    "SM_Env_FreeSkiesScrapHulk": free_skies_scrap_hulk,
    "SM_Env_FreeSkiesWindmillButte": free_skies_windmill_butte,
    "SM_Env_FreeSkiesObeliskSanctum": free_skies_obelisk_sanctum,
    # 15 non-conical island shapes
    "SM_Env_FreeSkiesLShapeIsle": free_skies_l_shape_isle,
    "SM_Env_FreeSkiesCShapeAtoll": free_skies_c_shape_atoll,
    "SM_Env_FreeSkiesSShapeRidge": free_skies_s_shape_ridge,
    "SM_Env_FreeSkiesRingAtoll": free_skies_ring_atoll,
    "SM_Env_FreeSkiesTwinBridgeIsle": free_skies_twin_bridge_isle,
    "SM_Env_FreeSkiesTShapeBastion": free_skies_t_shape_bastion,
    "SM_Env_FreeSkiesTabletopMesa": free_skies_tabletop_mesa,
    "SM_Env_FreeSkiesOverhangShelf": free_skies_overhang_shelf,
    "SM_Env_FreeSkiesSteppedCascade": free_skies_stepped_cascade,
    "SM_Env_FreeSkiesArchipelagoCluster": free_skies_archipelago_cluster,
    "SM_Env_FreeSkiesCrossSanctum": free_skies_cross_sanctum,
    "SM_Env_FreeSkiesForkedScrapyard": free_skies_forked_scrapyard,
    "SM_Env_FreeSkiesShatteredJaws": free_skies_shattered_jaws,
    "SM_Env_FreeSkiesFloatingRibs": free_skies_floating_ribs,
    "SM_Env_FreeSkiesSkyPagodaSteps": free_skies_sky_pagoda_steps,
}

FREE_SKIES_FACTIONS = {
    "SM_Env_FreeSkiesMarbleBasin": "Gilded",
    "SM_Env_FreeSkiesAqueductSpire": "Gilded",
    "SM_Env_FreeSkiesStormSpillCrag": "Obsidian",
    "SM_Env_FreeSkiesCrystalCluster": "Azure",
    "SM_Env_FreeSkiesScrapHulk": "Scrap",
    "SM_Env_FreeSkiesWindmillButte": "Crimson",
    "SM_Env_FreeSkiesObeliskSanctum": "Gilded",
    "SM_Env_FreeSkiesTShapeBastion": "Gilded",
    "SM_Env_FreeSkiesCrossSanctum": "Gilded",
    "SM_Env_FreeSkiesForkedScrapyard": "Scrap",
    "SM_Env_FreeSkiesShatteredJaws": "Obsidian",
    "SM_Env_FreeSkiesFloatingRibs": "Scrap",
    "SM_Env_FreeSkiesSkyPagodaSteps": "Gilded",
}
