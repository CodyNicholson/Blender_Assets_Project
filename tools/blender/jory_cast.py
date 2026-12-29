"""Jory, engineer of the hospital barge Kindly Ida in "Page Forty", from the user's portrait.

Thin, wiry, quietly brilliant man in his late 30s: oxidized verdigris-teal wide slouch hat with the left brim pinned up
by a brass cotter pin, chalk stick in the hatband, short brass wire clamped in the right corner of his mouth, soot on
his left cheek, soot-smudged chalk-white side-buttoned boiler smock with verdigris shoulder yoke, faded brick-crimson
neck-rag, copper wire spool & brass feeler gauges on a neck cord, and worn work boots. Registered from catalog.py.
"""
import math

from mathutils import Matrix, Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

HAT, RAG, HAT_DARK = "faction_a", "faction_b", "faction_c"
SMOCK, SMOCK_PATCH = "canvas", "canvas_dark"
CHALK, WIRE, COPPER = "cloth_white", "gold", "rust"
TROUSERS, BOOTS, BOOT_CUFF = "rock_dark", "leather_dark", "leather"
PLAIN = {
    HAT, RAG, HAT_DARK, SMOCK, SMOCK_PATCH, CHALK, WIRE, COPPER,
    TROUSERS, BOOTS, BOOT_CUFF, "hair_black", "hair_gray", "hair_white",
    "skin_mid", "skin_dark", "brass", "wood_mid", "leather_dark",
}


# ---- His head --------------------------------------------------------------------------------------

def _hair_and_hat(ctx):
    """Unruly jet-black hair with silver wisps peeking below an oxidized verdigris-teal slouch hat whose left brim
    (+X, viewer's right) is pinned sharply UP with a brass cotter pin, chalk stick tucked at front-right (-X)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq

    # Hair peeking below hat brim round his temples, ears and nape.
    half = [(0, 0.115), (36, 0.095), (68, 0.05), (96, -0.02), (132, -0.095), (180, -0.14)] if hq else [(0, 0.115), (52, 0.075), (98, -0.02), (145, -0.11), (180, -0.14)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.012 if hq else 0.018) + 0.014 * min(1.0, 2.5 * u), "hair_black")

    # Loose messy hair strands hugging temples & nape (subtle wispy silver streak ONLY on left temple +X).
    strands = [
        ([(-0.142, -0.114, 0.1, 0.016), (-0.174, -0.086, 0.03, 0.015), (-0.18, -0.06, -0.07, 0.012), (-0.166, -0.062, -0.155, 0.006)], 0, -1),
        ([(-0.154, -0.04, 0.085, 0.018), (-0.182, 0.035, -0.005, 0.017), (-0.176, 0.085, -0.135, 0.013), (-0.154, 0.115, -0.21, 0.007)], 0, -1),
        ([(0.142, -0.118, 0.1, 0.012), (0.174, -0.088, 0.025, 0.010), (0.18, -0.06, -0.07, 0.008), (0.168, -0.062, -0.155, 0.004)], 1, 1),
        ([(0.154, -0.035, 0.085, 0.018), (0.182, 0.035, -0.005, 0.017), (0.176, 0.085, -0.135, 0.013), (0.156, 0.115, -0.21, 0.007)], 0, 1),
        ([(0.0, 0.17, 0.045, 0.042), (0.008, 0.198, -0.075, 0.038), (-0.004, 0.186, -0.2, 0.016)], 0, 1),
        ([(-0.072, 0.158, 0.04, 0.036), (-0.086, 0.19, -0.085, 0.032), (-0.076, 0.182, -0.195, 0.014)], 0, -1),
        ([(0.074, 0.156, 0.04, 0.036), (0.088, 0.19, -0.085, 0.032), (0.08, 0.182, -0.195, 0.014)], 0, 1),
    ]
    dark_tones = ("hair_black", "hair_black", "hair_black")
    silver_tones = ("hair_black", "hair_gray", "hair_black")
    with mb.bound_to("head"):
        for run, streak, lit in strands if hq else (strands[0], strands[2], strands[4]):
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.011, streak, lit, 1.45, silver_tones if streak > 0 else dark_tones)

        # ---- Verdigris-teal wide slouch hat, perched high enough to keep his brows and eyes clearly lit.
        n = 16 if hq else 10
        crown_rows = [
            (0.214, 0.228, 0.118),
            (0.218, 0.232, 0.185),
            (0.186, 0.206, 0.275),
            (0.142, 0.168, 0.326),
            (0.0, 0.0, 0.305),  # Slight pinched top dent.
        ] if hq else [
            (0.22, 0.234, 0.12),
            (0.21, 0.228, 0.225),
            (0.15, 0.174, 0.322),
            (0.0, 0.0, 0.308),
        ]
        rings = []
        for rx, ry, z in crown_rows:
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                sa, ca = math.sin(a), math.cos(a)
                # Slight forward crown pinch matching portrait silhouette.
                pinch = 0.88 if (z > 0.25 and ca > 0.2) else 1.0
                ring.append(_at(ctx, rx * pinch * sa, -ry * ca + 0.025, z))
            rings.append(ring)
        mb.loft(rings, lambda i, _j: HAT_DARK if i == 0 and hq else HAT, smooth=hq, caps=(True, False))

        # Leather hatband round the crown base.
        band_rings = []
        for z in (0.132, 0.176):
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                sa, ca = math.sin(a), math.cos(a)
                ring.append(_at(ctx, 0.225 * sa, -0.24 * ca + 0.025, z))
            band_rings.append(ring)
        mb.loft(band_rings, "leather_dark", smooth=False, caps=(False, False))

        # Chalk stick tucked at front-right (-X, viewer's left) and copper loop beside it on HQ.
        mb.tube(_at(ctx, -0.082, -0.236, 0.112), _at(ctx, -0.042, -0.228, 0.215), 0.017 * s, 0.014 * s, sides=6 if hq else 4, color=CHALK)
        if hq:
            mb.path([_at(ctx, 0.052, -0.228, 0.145), _at(ctx, 0.08, -0.228, 0.192), _at(ctx, 0.098, -0.21, 0.155)], [0.006 * s] * 3, 4, COPPER)

        # Closed asymmetrical brim: right brim (-X) sweeps gently down; left brim (+X) pinned sharply UP against crown.
        bm = 20 if hq else 12
        top_outer, bot_outer, top_inner, bot_inner = [], [], [], []
        for k in range(bm):
            a = 2 * math.pi * k / bm
            sa, ca = math.sin(a), math.cos(a)  # sa > 0 is Jory's LEFT (+X, viewer's right)
            # Smooth ramp flipping the left side upward (+X) while keeping right/front low & curved.
            flip_up = max(0.0, (sa - 0.12) / 0.88) ** 1.3
            front_dip = -0.026 * max(0.0, ca) * (1.0 - flip_up)
            rx_in, ry_in = 0.204, 0.218
            rx_out = 0.375 - 0.068 * flip_up
            ry_out = 0.382 - 0.042 * flip_up
            z_out = 0.122 + front_dip + 0.172 * flip_up
            z_in = 0.128
            thick = 0.014 if hq else 0.018
            top_outer.append(_at(ctx, rx_out * sa, -ry_out * ca + 0.025, z_out + thick))
            bot_outer.append(_at(ctx, rx_out * sa, -ry_out * ca + 0.025, z_out))
            top_inner.append(_at(ctx, rx_in * sa, -ry_in * ca + 0.025, z_in + thick))
            bot_inner.append(_at(ctx, rx_in * sa, -ry_in * ca + 0.025, z_in))
        mb.loft([top_inner, top_outer, bot_outer, bot_inner], lambda i, _j: HAT_DARK if i == 2 else HAT, smooth=False, caps=(False, False))

        # Gleaming brass cotter pin holding the upturned left brim (+X, viewer's right) against the crown.
        pin_c = _at(ctx, 0.258, -0.105, 0.242)
        mb.sphere(pin_c + Vector((0.024 * s, 0, 0)), (0.019 * s, 0.026 * s, 0.026 * s), 6 if hq else 4, 3, WIRE, smooth=False)
        if hq:
            mb.tube(pin_c + Vector((0.032 * s, 0.008 * s, 0)), pin_c + Vector((0.042 * s, 0.082 * s, -0.02 * s)), 0.008 * s, 0.006 * s, sides=4, color=WIRE)
            mb.tube(pin_c + Vector((0.032 * s, -0.008 * s, 0)), pin_c + Vector((0.042 * s, 0.068 * s, 0.014 * s)), 0.008 * s, 0.006 * s, sides=4, color=WIRE)
        else:
            mb.tube(pin_c + Vector((0.028 * s, 0, 0)), pin_c + Vector((0.04 * s, 0.072 * s, 0)), 0.01 * s, 0.008 * s, sides=4, color=WIRE)


def _face(ctx):
    """Lean angular face, tired observant eyes, soot smudge on his left cheek (+X), dry mouth with brass wire (-X)."""
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Signature curled brass wire clamped in the RIGHT corner of his mouth (-X, viewer's left).
        wire_pts = (
            [(-0.042, -0.192, -0.106), (-0.072, -0.214, -0.114), (-0.11, -0.232, -0.144), (-0.136, -0.238, -0.132), (-0.156, -0.24, -0.15)]
            if hq
            else [(-0.042, -0.192, -0.108), (-0.115, -0.232, -0.142), (-0.148, -0.238, -0.136)]
        )
        mb.path([_at(ctx, *p) for p in wire_pts], [0.0055 * s] * len(wire_pts) if hq else [0.0085 * s] * 3, 4 if hq else 3, WIRE)
        if not hq:
            # Fitted LQ tired hooded eyes tucked inside Jory's narrower cheek curve (no overhanging blocks).
            for sign in (1, -1):
                # Eye white band curving gently back toward temple.
                ex_in, ex_out = sign * 0.036, sign * 0.102
                y_in, y_out = -0.178, -0.152
                z_mid, h = 0.032, 0.015
                # Back ring inside skull, front ring just proud of cheek surface.
                r0 = [_at(ctx, ex_in, y_in + 0.02, z_mid - h), _at(ctx, ex_out, y_out + 0.02, z_mid - h), _at(ctx, ex_out, y_out + 0.02, z_mid + h), _at(ctx, ex_in, y_in + 0.02, z_mid + h)]
                r1 = [_at(ctx, ex_in, y_in - 0.004, z_mid - h), _at(ctx, ex_out, y_out - 0.004, z_mid - h), _at(ctx, ex_out, y_out - 0.004, z_mid + h), _at(ctx, ex_in, y_in - 0.004, z_mid + h)]
                if sign < 0:
                    r0, r1 = list(reversed(r0)), list(reversed(r1))
                mb.loft([r0, r1], "eye_white", caps=(False, True))
                # Solid dark iris/pupil prism matching eye_white winding so Unity never backface-culls it.
                px_in, px_out = sign * 0.050, sign * 0.086
                py_in, py_out = -0.172, -0.158
                ih = h * 0.92
                p0 = [_at(ctx, px_in, py_in + 0.016, z_mid - ih), _at(ctx, px_out, py_out + 0.016, z_mid - ih), _at(ctx, px_out, py_out + 0.016, z_mid + ih), _at(ctx, px_in, py_in + 0.016, z_mid + ih)]
                p1 = [_at(ctx, px_in, py_in - 0.0085, z_mid - ih), _at(ctx, px_out, py_out - 0.0085, z_mid - ih), _at(ctx, px_out, py_out - 0.0085, z_mid + ih), _at(ctx, px_in, py_in - 0.0085, z_mid + ih)]
                if sign < 0:
                    p0, p1 = list(reversed(p0)), list(reversed(p1))
                mb.loft([p0, p1], "eye_dark", caps=(False, True))
                # Straight tired dark brow hugging the brow ridge.
                mb.tube(_at(ctx, sign * 0.026, -0.184, 0.068), _at(ctx, sign * 0.118, -0.155, 0.064), 0.011 * s, sides=3, color="hair_black")
            sc._armada_mouth(ctx, ((-0.044, -0.1, -0.111), (0.0, -0.099, -0.11), (0.044, -0.1, -0.111)), "skin_dark")
            # Flattened soot smudge across his left cheekbone (+X).
            mb.box(tuple(_at(ctx, 0.105, -0.16, -0.025)), (0.046 * s, 0.014 * s, 0.016 * s), "rock_dark")
            return
        # Lean tapered chin.
        mb.sphere(_at(ctx, 0.0, -0.11, -0.148), (0.064 * s, 0.046 * s, 0.036 * s), 7, 4, skin)
        # Straight tired dark brows.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.026, -0.194, 0.074), _at(ctx, sign * 0.078, -0.188, 0.078), _at(ctx, sign * 0.128, -0.164, 0.072)],
                [0.0125 * s, 0.013 * s, 0.007 * s],
                4,
                "hair_black",
            )
            # Heavy tired upper lids.
            mb.loft(
                [[_at(ctx, sign * x, y, top), _at(ctx, sign * x, y - 0.005, low), _at(ctx, sign * x, y + 0.028, low), _at(ctx, sign * x, y + 0.028, top)]
                 for x, y, top, low in ((0.036, -0.185, 0.056, 0.038), (0.078, -0.189, 0.06, 0.037), (0.114, -0.173, 0.055, 0.032), (0.132, -0.142, 0.048, 0.028))],
                skin,
            )
        # Dry guarded level mouth.
        sc._closed_lips(
            ctx,
            ((-0.046, -0.101, -0.112), (-0.02, -0.098, -0.117), (0.0, -0.099, -0.12), (0.02, -0.098, -0.117), (0.046, -0.101, -0.112)),
            ((-0.048, -0.107), (-0.016, -0.106), (0.016, -0.106), (0.048, -0.107)),
            "skin_dark",
        )
        # Under-eye fatigue lines and tilted cheek soot smudge on his LEFT cheek (+X, viewer's right).
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.042, 0.002), (0.074, -0.006), (0.108, 0.004)),
                ((0.052, -0.056), (0.066, -0.08), (0.07, -0.104)),
            ),
            0.0022,
            "skin_dark",
        )
        for run in (((0.088, -0.032), (0.114, -0.02), (0.138, -0.006)), ((0.098, -0.042), (0.12, -0.03), (0.142, -0.018))):
            mb.path([sc._on_skull(ctx, x, z, 0.001) for x, z in run], [0.0022 * s, 0.0075 * s, 0.0022 * s], 3, "rock_dark")


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _button(ctx, bone, at, out, color="rust"):
    hq, s = ctx.hq, ctx.s
    with ctx.mb.bound_to(bone):
        cs._rook_stud(ctx.mb, at, out, [(0.017 * s, 0.0), (0.017 * s, 0.008 * s), (0.009 * s, 0.013 * s)] if hq else [(0.022 * s, 0.0), (0.014 * s, 0.016 * s)], 6 if hq else 4, color)


# ---- His outfit ------------------------------------------------------------------------------------

def ida_engineer(ctx):
    """Asymmetrical soot-smudged chalk-white boiler smock with verdigris-teal shoulder yoke, faded brick-crimson
    neck-rag, diagonal copper snap buttons, chest patch, neck cord with copper wire spool & brass feeler gauges,
    rolled cuffs, dark trousers, rear hip pouch, and worn sea/work boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Lean wiry torso shell matching width=0.86, girth=0.80, with wide verdigris shoulder yoke.
    rows = [
        (0.172, 0.132, 1.045),
        (0.194, 0.15, 1.135),
        (0.208, 0.152, 1.215),
        (0.214, 0.148, 1.242),
        (0.218, 0.142, 1.288),
        (0.196, 0.122, 1.335),
        (0.104, 0.098, 1.385),
    ]
    def torso_paint(i, _az):
        # Wide oxidized verdigris-teal yoke sweeping down across upper chest & back shoulders.
        top_yoke = (i >= 3) if hq else (i >= 2)
        return HAT if top_yoke else SMOCK
    on = sc._armada_shell(ctx, "chest", rows if hq else [rows[0], rows[2], rows[3], rows[6]], torso_paint)
    low = sc._armada_shell(ctx, "spine", [(0.166, 0.128, 0.89), (0.174, 0.134, 1.11)], SMOCK)
    face = lambda az, z, lift=0.0: (on if z >= 1.09 else low)(az, z, lift)

    # Standing smock collar framing the crimson neck-rag.
    sc._armada_collar(ctx, (0.118, 1.345), (0.154, 1.432), 34, SMOCK, SMOCK_PATCH, SMOCK, 0.024, 10 if hq else 6)

    # Faded brick-crimson neck-rag knotted at throat with two short pointed tails.
    with mb.bound_to("chest"):
        rag_rows = [(0.116, 1.335), (0.126, 1.375), (0.114, 1.412)]
        mb.lathe([(r * s, z * s) for r, z in rag_rows], 10 if hq else 6, RAG, smooth=hq, caps=(False, False))
        mb.sphere(Vector((0.0, -0.138, 1.352)) * s, (0.032 * s, 0.028 * s, 0.03 * s), 6 if hq else 4, 4 if hq else 3, RAG, smooth=False)
        for sx, dx in ((-1, -0.048), (1, 0.044)):
            pts = [
                Vector((sx * 0.012, -0.145, 1.34)),
                Vector((dx, -0.162, 1.27)),
                Vector((dx * 1.15, -0.166, 1.205)),
            ]
            mb.path([p * s for p in pts], [0.02 * s, 0.024 * s, 0.008 * s], 4 if hq else 3, RAG)

        # Diagonal side-buttoned placket running down his right front chest (-X, viewer's left).
        if hq:
            placket = [face(az, z, 0.008)[0] for az, z in ((-30, 1.32), (-28, 1.24), (-26, 1.16), (-26, 1.06), (-26, 0.94))]
            first = len(mb.verts)
            sc._syndicate_piping(ctx, placket, 0.0065, SMOCK_PATCH)
            cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")
            # Left chest patch (+X, viewer's right).
            cp, cn = face(36, 1.17, 0.01)
            with mb.xf(sc._scrap_facing(ctx, cp, cn)):
                mb.box((0, 0, 0.005 * s), (0.072 * s, 0.08 * s, 0.014 * s), SMOCK_PATCH)
        # Copper snap buttons along the diagonal placket.
        for az, z in (((-36, 1.255), (-34, 1.155), (-34, 1.055), (-34, 0.96)) if hq else ((-36, 1.23), (-34, 1.07))):
            _button(ctx, "chest" if z > 1.09 else "spine", *face(az, z, 0.005), color=COPPER)

        # Neck cord holding a wound copper wire spool and two flat brass feeler gauges.
        cord_l = [face(az, z, 0.014)[0] for az, z in ((32, 1.335), (26, 1.26), (16, 1.19), (2, 1.135))]
        cord_r = [face(az, z, 0.014)[0] for az, z in ((-28, 1.335), (-22, 1.26), (-10, 1.19), (2, 1.135))]
        mb.path(cord_l, [0.0055 * s] * 4, 4 if hq else 3, "leather_dark")
        mb.path(cord_r, [0.0055 * s] * 4, 4 if hq else 3, "leather_dark")
        sp_p, sp_n = face(-8, 1.13, 0.032)
        with mb.xf(sc._scrap_facing(ctx, sp_p, sp_n) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
            mb.lathe(
                [(0.031 * s, -0.023 * s), (0.031 * s, -0.015 * s), (0.022 * s, -0.013 * s), (0.022 * s, 0.013 * s), (0.031 * s, 0.015 * s), (0.031 * s, 0.023 * s)],
                8 if hq else 5,
                lambda i, _j: COPPER if i in (2, 3) else "wood_mid",
                smooth=False,
            )
        fg_p, fg_n = face(20, 1.14, 0.024)
        with mb.xf(sc._scrap_facing(ctx, fg_p, fg_n)):
            for ang in (-14, 14):
                with mb.xf(Matrix.Rotation(math.radians(ang), 4, "Z")):
                    mb.box((0, -0.034 * s, 0.005 * s), (0.015 * s, 0.076 * s, 0.009 * s), WIRE)

    # Lean rolled smock sleeves with verdigris shoulder-cap yoke (4-sided tubes on LQ so limbs never poke through).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.046, -0.045), (0.072, -0.012), (0.072, 0.045), (0.068, 0.062), (0.062, 0.145), (0.054, 0.258)], lambda i, _j: HAT if i <= 2 else SMOCK, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.052, -0.015), (0.054, 0.09), (0.056, 0.185), (0.044, 0.205)], SMOCK_PATCH, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, a + way * 0.075, 0.07 * s, 0.066 * s, sides=4, color=HAT)
                mb.tube(a + way * 0.07, b + way * 0.01, 0.064 * s, 0.056 * s, sides=4, color=SMOCK)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.2, 0.056 * s, 0.05 * s, sides=4, color=SMOCK_PATCH)

    # Small stitched patch on his LEFT upper arm (+X / upper_arm.L), matching the portrait.
    with mb.bound_to("upper_arm.L"):
        a, b = (Vector(q) for q in ctx.joints["upper_arm.L"])
        way = (b - a).normalized()
        out = Vector((-way.z, 0, way.x)).normalized()
        p_centre = a + way * (0.145 * s) + out * (0.061 * s)
        with mb.xf(sc._scrap_facing(ctx, p_centre, out)):
            mb.box((0, 0, 0.004 * s), (0.054 * s, 0.068 * s, 0.012 * s), SMOCK_PATCH)

    # Short-mid lower smock skirts (open front over dark trousers), belt, and REAR-only hip tool pouch.
    n = 15 if hq else 8
    skirt = (
        (0.176, 0.138, 0.142, 0.93, False),
        (0.204, 0.166, 0.172, 0.78, True),
        (0.222, 0.184, 0.192, 0.62, True),
        (0.223, 0.185, 0.193, 0.59, True),
    )
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[2], skirt[3]), 30, n, lambda _i, j: HAT_DARK if j in (n - 1, 2 * n - 1) else SMOCK, SMOCK_PATCH, 0.016 if hq else 0.024, 60)
    sc._crew_belt(ctx, 0.188, 0.146, 0.15, 0.885, 0.938, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0, -0.155, 0.912)) * s, (0.062 * s, 0.02 * s, 0.052 * s), "brass")
        # Rear hip pouch only (never on thigh-swing front/sides).
        with mb.xf(sc._scrap_facing(ctx, Vector((0.095, 0.155, 0.865)) * s, (0.5, 0.86, 0.0))):
            mb.box((0, 0, 0.02 * s), (0.092 * s, 0.09 * s, 0.044 * s), "leather")
            if hq:
                mb.box((0, 0.022 * s, 0.04 * s), (0.098 * s, 0.052 * s, 0.012 * s), "leather_dark")
                mb.box((0, -0.008 * s, 0.046 * s), (0.018 * s, 0.02 * s, 0.01 * s), "brass")

    # Worn work boots with turned-down cuffs (4-sided in LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(0.066, -0.012), (0.074, 0.0), (0.072, 0.08), (0.064, 0.09)], BOOT_CUFF, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.085, 0.072 * s, 0.068 * s, sides=4, color=BOOT_CUFF)

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair_and_hat(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"ida_engineer": ida_engineer}
CAST = {
    "Jory": Hero(
        scale=1.01,
        width=0.86,
        girth=0.80,
        arm_bulk=0.86,
        leg_bulk=0.88,
        head_shape=(0.94, 0.98, 1.04),
        skin="skin_mid",
        hair="hair_black",
        brow_color="hair_black",
        brow=0,
        brow_weight=0.88,
        iris="eye_dark",
        eye_scale=0.88,
        nose=0.92,
        mouth=False,
        lq_iris=False,
        top=SMOCK,
        sleeve=SMOCK,
        forearm=SMOCK,
        glove=None,
        legs=TROUSERS,
        boots=BOOTS,
        belt=BOOTS,
        features=[("ida_engineer",)],
    ),
}
FACTIONS = {"SK_Jory": "Verdigris"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
