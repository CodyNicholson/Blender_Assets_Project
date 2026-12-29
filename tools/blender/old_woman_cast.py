"""Old Woman, Lowbell elder in the Epilogue of "Page Forty", from the user's portrait.

Stern, unsentimental elderly woman with deeply etched character lines: pale warm skin, center-parted silver-white
hair with a wispy right-temple strand and low silver-gray braided tail tucked behind her head, pale sage-green
eyes, thin silver-gray arched brows, firm closed mouth, double-walled dusty lavender-mauve knitted hood framing
her face and flowing smoothly into a draped knitted shawl mantle with deeper plum-mauve knit bands and fringed
hem, crisp cream-white turned-down rounded collar with a single pewter throat button, faded slate-grey buttoned
dress with long sleeves and mid-calf skirt, bare wrists, dark stockings, and low dark leather shoes.
Registered from catalog.py.
"""
import math

from mathutils import Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

SHAWL, SHAWL_DARK, DRESS = "faction_a", "faction_b", "faction_c"
COLLAR, BUTTON = "cloth_white", "iron_light"
IRIS = "glass"
STOCKINGS, SHOES = "cloth_black", "leather_dark"
PLAIN = {
    SHAWL, SHAWL_DARK, DRESS, COLLAR, BUTTON, IRIS, STOCKINGS, SHOES,
    "hair_white", "hair_gray", "skin_light", "skin_dark", "leather_dark", "eye_white", "eye_dark",
}


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _button(ctx, bone, at, out, r=0.013, color=BUTTON):
    hq, s = ctx.hq, ctx.s
    with ctx.mb.bound_to(bone):
        prof = [(r * s, 0.0), (r * s, 0.007 * s), (r * 0.55 * s, 0.011 * s)] if hq else [(r * 1.15 * s, 0.0), (r * 0.72 * s, 0.012 * s)]
        cs._rook_stud(ctx.mb, at, out, prof, 6 if hq else 4, color)


def _lq_eyes(ctx):
    """Solid closed outward-facing LQ eye & sage-green iris prisms tucked inside the cheek curve so Unity never backface-culls."""
    mb, s = ctx.mb, ctx.s
    for sign in (1, -1):
        ex_in, ex_out = sign * 0.032, sign * 0.100
        y_in, y_out = -0.178, -0.152
        eye_z, eye_h = 0.028, 0.018
        r0 = [
            _at(ctx, ex_in, y_in + 0.02, eye_z - eye_h),
            _at(ctx, ex_out, y_out + 0.02, eye_z - eye_h),
            _at(ctx, ex_out, y_out + 0.02, eye_z + eye_h),
            _at(ctx, ex_in, y_in + 0.02, eye_z + eye_h),
        ]
        r1 = [
            _at(ctx, ex_in, y_in - 0.004, eye_z - eye_h),
            _at(ctx, ex_out, y_out - 0.004, eye_z - eye_h),
            _at(ctx, ex_out, y_out - 0.004, eye_z + eye_h),
            _at(ctx, ex_in, y_in - 0.004, eye_z + eye_h),
        ]
        if sign < 0:
            r0, r1 = list(reversed(r0)), list(reversed(r1))
        mb.loft([r0, r1], "eye_white", caps=(False, True))

        px_in, px_out = sign * 0.048, sign * 0.086
        py_in, py_out = -0.173, -0.158
        ih = eye_h * 0.88
        p0 = [
            _at(ctx, px_in, py_in + 0.016, eye_z - ih),
            _at(ctx, px_out, py_out + 0.016, eye_z - ih),
            _at(ctx, px_out, py_out + 0.016, eye_z + ih),
            _at(ctx, px_in, py_in + 0.016, eye_z + ih),
        ]
        p1 = [
            _at(ctx, px_in, py_in - 0.009, eye_z - ih),
            _at(ctx, px_out, py_out - 0.009, eye_z - ih),
            _at(ctx, px_out, py_out - 0.009, eye_z + ih),
            _at(ctx, px_in, py_in - 0.009, eye_z + ih),
        ]
        if sign < 0:
            p0, p1 = list(reversed(p0)), list(reversed(p1))
        mb.loft([p0, p1], IRIS, caps=(False, True))
        # Thin silver-gray arched brows.
        mb.tube(_at(ctx, sign * 0.026, -0.184, 0.072), _at(ctx, sign * 0.118, -0.156, 0.068), 0.009 * s, sides=3, color="hair_gray")


# ---- Her head --------------------------------------------------------------------------------------

def _face(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            _lq_eyes(ctx)
            sc._armada_mouth(ctx, ((-0.044, -0.102, -0.114), (0.0, -0.10, -0.108), (0.044, -0.102, -0.114)), "skin_dark")
            return

        # Narrow weathered chin.
        mb.sphere(_at(ctx, 0.0, -0.108, -0.146), (0.060 * s, 0.046 * s, 0.036 * s), 7, 4, skin)
        # Thin silver-gray arched brows.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.024, -0.194, 0.078), _at(ctx, sign * 0.074, -0.188, 0.084), _at(ctx, sign * 0.124, -0.164, 0.068)],
                [0.009 * s, 0.009 * s, 0.005 * s],
                4,
                "hair_gray",
            )
        # Firm, unsentimental closed mouth (slightly downturned corners).
        sc._closed_lips(
            ctx,
            ((-0.046, -0.102, -0.116), (-0.020, -0.098, -0.110), (0.0, -0.099, -0.109), (0.020, -0.098, -0.110), (0.046, -0.102, -0.116)),
            ((-0.048, -0.112), (-0.018, -0.106), (0.018, -0.106), (0.048, -0.112)),
            "skin_dark",
        )
        # Deeply etched weathered forehead, outer eye, and nasolabial creases matching OldWoman.jpeg.
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.016, 0.106), (0.056, 0.112), (0.092, 0.104)),
                ((0.020, 0.126), (0.056, 0.130), (0.086, 0.124)),
                ((0.106, 0.016), (0.128, 0.008)),
                ((0.048, -0.044), (0.068, -0.078), (0.076, -0.114)),
                ((0.036, -0.006), (0.068, -0.014), (0.096, -0.008)),
            ),
            0.0024,
            "skin_dark",
        )


def _hair_and_hood(ctx):
    """Center-parted silver-white hair with wispy right-temple strand and tucked nape braid, framed cleanly inside a
    SOLID DOUBLE-WALLED knitted dusty lavender-mauve hood (outer SHAWL, inner SHAWL_DARK) so Unity never backface-culls."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = (
        [(0, 0.140), (36, 0.128), (68, 0.078), (96, 0.004), (132, -0.078), (180, -0.118)]
        if hq else
        [(0, 0.140), (52, 0.104), (98, 0.004), (146, -0.086), (180, -0.118)]
    )
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.016 if hq else 0.020) + 0.014 * min(1.0, 2.2 * u), "hair_white")

    pure_white = ("hair_white", "hair_white", "hair_white")
    silver = ("hair_gray", "hair_white", "hair_gray")
    with mb.bound_to("head"):
        # Center-parted silver-white front hair sweeps peeking clearly beneath the hood arch.
        locks = [
            ([(0.006, -0.168, 0.172, 0.028), (-0.076, -0.164, 0.144, 0.026), (-0.142, -0.116, 0.090, 0.020)], 0, -1, pure_white),
            ([(-0.006, -0.168, 0.172, 0.028), (0.076, -0.164, 0.144, 0.026), (0.142, -0.116, 0.090, 0.020)], 0, 1, pure_white),
        ]
        for run, streak, lit, tones in locks:
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.012, streak, lit, 1.35, tones)
        # Signature wispy silver hair strand falling softly along her right temple (-X, viewer's left).
        if hq:
            mb.path(
                [_at(ctx, -0.118, -0.160, 0.130), _at(ctx, -0.142, -0.156, 0.068), _at(ctx, -0.146, -0.140, 0.010)],
                [0.007 * s, 0.006 * s, 0.003 * s],
                4,
                "hair_white",
            )
        # Low tucked silver-gray braid peeking slightly behind her left ear (+X) inside the hood.
        if hq:
            mb.sphere(_at(ctx, 0.110, 0.116, -0.072), (0.044 * s, 0.044 * s, 0.056 * s), 6, 4, "hair_gray", smooth=False)

        # ---- Closed DOUBLE-WALLED knitted hood framing her face & flowing smoothly to her collar/shawl.
        # Each ring goes around the back/top from right front edge (-ang) over top (0 deg? wait: az=180 back)
        # Using azimuth where 0 = front (-Y), 90 = left (+X), 180 = back (+Y), 270 = right (-X).
        # Build front-to-back vertical slices as closed U-shaped thickness loops (outer arc + reversed inner arc).
        slices = (
            # (cy_offset, rx_out, z_top_out, z_bot_out, ang_half_deg, wall)
            (-0.116, 0.214, 0.258, -0.140, 124, 0.022),
            (-0.040, 0.244, 0.278, -0.175, 114, 0.024),
            (0.062, 0.242, 0.268, -0.180, 104, 0.024),
            (0.164, 0.210, 0.228, -0.168, 94, 0.022),
        ) if hq else (
            (-0.112, 0.216, 0.260, -0.135, 122, 0.024),
            (0.015, 0.248, 0.280, -0.175, 110, 0.026),
            (0.155, 0.216, 0.232, -0.168, 96, 0.024),
        )
        m = 11 if hq else 7
        rings = []
        for idx, (cy, rx, z_top, z_bot, half_deg, wall) in enumerate(slices):
            # Parameterize U-arch across the head in X-Z plane: t in [-1, 1], -1 = right side (-X), 0 = crown, +1 = left side (+X).
            outer = []
            inner = []
            y_curve = lambda t: cy + (0.042 if idx == 0 else (0.036 if idx < len(slices) - 1 else 0.056)) * (t * t)
            for k in range(m):
                t = -1.0 + 2.0 * k / (m - 1)
                ang = t * math.radians(half_deg)
                x = rx * math.sin(ang)
                z_mid = (z_top + z_bot) * 0.5
                z_rad = (z_top - z_bot) * 0.5
                z = z_mid + z_rad * math.cos(ang)
                # Slightly flare the lower front sides outward to merge smoothly into the shawl mantle.
                if t * t > 0.45 and z < 0.0:
                    x *= 1.06
                y = y_curve(t)
                outer.append(_at(ctx, x, y, z))
                # Inner lining offset smoothly toward the center of her head (closed solid wall -> zero backface cull!).
                ix = (rx - wall) * math.sin(ang)
                iz = z_mid + (z_rad - wall) * math.cos(ang)
                if t * t > 0.45 and iz < 0.0:
                    ix *= 1.06
                iy = y + (0.010 if idx == 0 else -0.004)
                inner.append(_at(ctx, ix, iy, iz))
            rings.append(outer + inner[::-1])

        def hood_paint(i, j):
            # First half of ring vertices = outer surface (SHAWL with subtle knit rib stripes), second half = inner lining (SHAWL_DARK).
            if j >= m:
                return SHAWL_DARK
            if i == 0 and (j % 2 == 0):
                return SHAWL_DARK
            return SHAWL_DARK if (hq and i == 2) else SHAWL

        mb.loft(rings, hood_paint, smooth=False, caps=(True, True))

        # Back closed cap behind the rear hood opening so the back of her head is fully enclosed cleanly.
        last_y = slices[-1][0] + 0.068
        mb.sphere(_at(ctx, 0.0, last_y, 0.042), (0.194 * s, 0.088 * s, 0.192 * s), 8 if hq else 5, 5 if hq else 4, SHAWL, smooth=False)


# ---- Her outfit ------------------------------------------------------------------------------------

def lowbell_elder(ctx):
    """Faded slate-grey buttoned dress with crisp cream-white rounded collar & single pewter throat button, wrapped in
    a draped knitted dusty lavender-mauve shawl mantle with plum-mauve knit bands & fringed hem, long slate-grey
    sleeves, mid-calf slate-grey skirt, dark stockings, and low dark leather shoes."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Faded slate-grey buttoned dress torso beneath the draped knitted shawl.
    dress_rows = [
        (0.168, 0.132, 1.045),
        (0.190, 0.148, 1.145),
        (0.204, 0.152, 1.235),
        (0.206, 0.142, 1.298),
        (0.184, 0.124, 1.342),
        (0.108, 0.098, 1.388),
    ]
    on_d = sc._armada_shell(
        ctx,
        "chest",
        dress_rows if hq else [dress_rows[0], dress_rows[2], dress_rows[4], dress_rows[5]],
        DRESS,
    )
    low_d = sc._armada_shell(ctx, "spine", [(0.164, 0.128, 0.89), (0.172, 0.132, 1.11)], DRESS)

    # Crisp cream-white rounded Peter-Pan collar flaps at throat (clean flat plates + neck ring, ZERO vertical piping posts!).
    with mb.bound_to("chest"):
        mb.lathe([(0.108 * s, 1.376 * s), (0.116 * s, 1.418 * s)], 10 if hq else 6, COLLAR, smooth=False, caps=(False, False))
        for sign in (-1, 1):
            flap = [
                on_d(sign * 8, 1.380, 0.012)[0],
                on_d(sign * 34, 1.368, 0.014)[0],
                on_d(sign * 38, 1.318, 0.016)[0],
                on_d(sign * 14, 1.326, 0.014)[0],
            ]
            mb.plate(flap, 0.008 * s, COLLAR)
    # Single pewter throat button centered right beneath the white collar opening.
    _button(ctx, "chest", *on_d(0, 1.292, 0.009), r=0.014, color=BUTTON)

    # Draped knitted dusty lavender-mauve shawl mantle wrapped warmly around shoulders, chest & back
    # (clear open front V so white collar & pewter button peek cleanly just like OldWoman.jpeg!).
    shawl_rows = (
        (0.244, 0.184, 0.012, 1.075, 22),
        (0.252, 0.192, 0.016, 1.185, 26),
        (0.248, 0.188, 0.018, 1.295, 32),
        (0.214, 0.162, 0.016, 1.358, 36),
    )
    on_shawl = sc._crew_waistcoat(
        ctx,
        [("chest", shawl_rows if hq else (shawl_rows[0], shawl_rows[2], shawl_rows[3]))],
        SHAWL,
        edge=SHAWL_DARK,
        wall=0.016,
    )
    # Solid curved V-draped knitted shawl front wrapping cleanly across her chest (closing the waist gap
    # while leaving the upper V wide open above z=1.24 so her cream collar & pewter button show cleanly!).
    with mb.bound_to("chest"):
        cols = 9 if hq else 5
        bib_rings = []
        for row_idx, (z_edge, z_mid, lift) in enumerate(((1.078, 1.045, 0.022), (1.160, 1.132, 0.026), (1.236, 1.224, 0.022))):
            outer = []
            inner = []
            for k in range(cols):
                t = -1.0 + 2.0 * k / (cols - 1)
                az = t * 52.0
                z = z_mid + (z_edge - z_mid) * (t * t)
                outer.append(on_shawl(az, z, lift + 0.012)[0])
                inner.append(on_shawl(az, z, 0.002)[0])
            bib_rings.append(outer + inner[::-1])
        mb.loft(bib_rings, lambda i, j: SHAWL_DARK if (i == 1 and hq) or j >= cols else SHAWL, smooth=False, caps=(True, True))
        if hq:
            # Knit fringe tassels hanging smoothly along the curved lower shawl front & back edges.
            for az in range(-140, 145, 28):
                t = max(-1.0, min(1.0, az / 52.0))
                z_start = (1.045 + (1.078 - 1.045) * (t * t)) if abs(az) <= 52 else 1.078
                p0, n0 = on_shawl(az, z_start, 0.018)
                p1 = p0 + Vector((0.0, 0.0, -0.056 * s)) + n0 * (0.004 * s)
                mb.tube(p0, p1, 0.009 * s, 0.006 * s, sides=3, color=SHAWL_DARK)

    # Long faded slate-grey sleeves (generous 4-sided tubes on LQ so zero skin poke-through) ending at bare wrists.
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.050, -0.045), (0.078, -0.012), (0.078, 0.055), (0.068, 0.145), (0.060, 0.258)], lambda i, _j: SHAWL if i <= 1 else DRESS, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.056, -0.015), (0.058, 0.115), (0.062, 0.168), (0.056, 0.212)], lambda i, _j: SHAWL_DARK if i == 2 else DRESS, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, a + way * 0.068, 0.084 * s, 0.076 * s, sides=4, color=SHAWL)
                mb.tube(a + way * 0.062, b + way * 0.015, 0.076 * s, 0.068 * s, sides=4, color=DRESS)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.015, a + way * 0.170, 0.068 * s, 0.060 * s, sides=4, color=DRESS)
                mb.tube(a + way * 0.162, a + way * 0.212, 0.062 * s, 0.056 * s, sides=4, color=SHAWL_DARK)

    # Long mid-calf faded slate-grey skirt with plum-mauve hem band (generous top ring -> zero hip/leg poke-through).
    n = 15 if hq else 8
    skirt = (
        (0.204, 0.164, 0.168, 0.93, False),
        (0.232, 0.188, 0.194, 0.72, True),
        (0.258, 0.212, 0.218, 0.46, True),
        (0.268, 0.220, 0.226, 0.28, True),
    )
    sc._crew_skirt(
        ctx,
        skirt if hq else (skirt[0], skirt[2], skirt[3]),
        0,
        n,
        lambda i, _j: SHAWL_DARK if i >= (2 if hq else 1) else DRESS,
        SHAWL_DARK,
        0.016 if hq else 0.022,
        0,
    )

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair_and_hood(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"lowbell_elder": lowbell_elder}
CAST = {
    "OldWoman": Hero(
        scale=0.95,
        width=0.92,
        girth=0.92,
        arm_bulk=0.86,
        leg_bulk=0.90,
        head_shape=(0.95, 0.98, 1.02),
        skin="skin_light",
        hair="hair_white",
        brow_color="hair_gray",
        brow=0,
        brow_weight=0.68,
        iris=IRIS,
        eye_scale=0.96,
        nose=0.96,
        mouth=False,
        lq_iris=False,
        top=DRESS,
        sleeve=DRESS,
        forearm=DRESS,
        glove=None,
        legs=STOCKINGS,
        boots=SHOES,
        belt=SHAWL_DARK,
        features=[("lowbell_elder",)],
    ),
}
FACTIONS = {"SK_OldWoman": "Elder"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
