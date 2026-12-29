"""Old Maren, Scrap-Winds shipwright & boiler engineer in "Page Forty" and "The Tinker Who Built Cinder",
refreshed to match the user's portrait (portrait-drafts/OldMaren.jpeg).

Wiry, sharp-eyed older engineer: pale weathered skin with soot smudge on her left cheek (+X), wild swept-back
silver-white hair flaring behind heavy riveted brass welding goggles with warm amber glass lenses on her
forehead, fiercely furrowed silver-white brows, sharp amber-gold eyes, firm closed scowl, open-collar khaki
work shirt with a knotted dark charcoal neckerchief at her throat, heavy russet-brown leather workshop apron
with twin dark-leather shoulder straps and brass buckles, front chest pocket stuffed with brass rivets and a
sharpened wooden pencil, leather tool belt, rolled parchment blueprint scroll tucked at her left hip (+X),
rolled shirt sleeves with bare weathered forearms, flared dark-brown leather blacksmith gauntlets, dark
trousers, and heavy iron-cuffed work boots. Registered from catalog.py (overrides story_characters.CAST["OldMaren"]).
"""
import math

from mathutils import Matrix, Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

APRON, SHIRT, DARK = "faction_a", "faction_b", "faction_c"
TROUSERS, BOOTS, CUFF = DARK, "leather_dark", "iron"
PLAIN = {
    APRON, SHIRT, DARK, TROUSERS, BOOTS, CUFF,
    "hair_white", "hair_gray", "skin_light", "skin_dark",
    "leather", "leather_dark", "brass", "gold", "amber",
    "parchment", "canvas_dark", "wood_light", "iron", "eye_white", "eye_dark",
}


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _lq_eyes(ctx):
    """Solid closed outward-facing LQ eye & amber-gold iris prisms tucked inside the cheek curve so Unity never backface-culls."""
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
        mb.loft([p0, p1], "amber", caps=(False, True))
        # Fiercely furrowed angled silver-white brows.
        mb.tube(_at(ctx, sign * 0.024, -0.184, 0.068), _at(ctx, sign * 0.120, -0.156, 0.082), 0.011 * s, sides=3, color="hair_white")


# ---- Her head --------------------------------------------------------------------------------------

def _face(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            _lq_eyes(ctx)
            sc._armada_mouth(ctx, ((-0.046, -0.104, -0.114), (0.0, -0.102, -0.108), (0.046, -0.104, -0.114)), "skin_dark")
            return

        # Determined weathered chin.
        mb.sphere(_at(ctx, 0.0, -0.108, -0.146), (0.062 * s, 0.046 * s, 0.036 * s), 7, 4, skin)
        # Fiercely furrowed silver-white brows sloping down toward the nose bridge.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.022, -0.194, 0.068), _at(ctx, sign * 0.074, -0.188, 0.086), _at(ctx, sign * 0.126, -0.164, 0.076)],
                [0.012 * s, 0.013 * s, 0.007 * s],
                4,
                "hair_white",
            )
        # Firm, unsentimental closed scowl.
        sc._closed_lips(
            ctx,
            ((-0.048, -0.104, -0.116), (-0.020, -0.100, -0.110), (0.0, -0.101, -0.109), (0.020, -0.100, -0.110), (0.048, -0.104, -0.116)),
            ((-0.050, -0.112), (-0.018, -0.106), (0.018, -0.106), (0.050, -0.112)),
            "skin_dark",
        )
        # Weathered character lines (forehead, outer eye crow's-feet, sharp nasolabial creases).
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.016, 0.106), (0.054, 0.112), (0.088, 0.104)),
                ((0.106, 0.016), (0.128, 0.008)),
                ((0.050, -0.044), (0.070, -0.078), (0.076, -0.114)),
            ),
            0.0024,
            "skin_dark",
        )
        # Asymmetric soft soot smudge ONLY on her LEFT cheek (+X, viewer's right in OldMaren.jpeg).
        mb.path(
            [sc._on_skull(ctx, 0.074, -0.032, 0.0018), sc._on_skull(ctx, 0.100, -0.044, 0.0018), sc._on_skull(ctx, 0.118, -0.052, 0.0016)],
            [0.006 * s, 0.008 * s, 0.005 * s],
            3,
            "skin_dark",
        )


def _hair_and_goggles(ctx):
    """Wild swept-back tousled silver-white hair flaring dramatically behind heavy riveted brass welding goggles
    with domed amber glass lenses perched on her forehead."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = (
        [(0, 0.142), (36, 0.128), (68, 0.078), (96, 0.004), (132, -0.078), (180, -0.122)]
        if hq else
        [(0, 0.142), (52, 0.104), (98, 0.004), (146, -0.086), (180, -0.122)]
    )
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.022 if hq else 0.026) + 0.020 * min(1.0, 2.0 * u), "hair_white")

    # Pure hair_white on front/crown locks (zero dark streaks across forehead); gray shading on lower side/nape flares.
    bright = ("hair_white", "hair_white", "hair_white")
    silver = ("hair_gray", "hair_white", "hair_gray")
    locks = [
        # Swept-back flaring silver-white crown tufts rising dramatically above & behind goggles.
        ([(0.010, -0.050, 0.214, 0.044), (0.022, 0.035, 0.278, 0.034), (0.040, 0.122, 0.286, 0.012)], 0, 1, bright),
        ([(-0.072, -0.055, 0.204, 0.036), (-0.118, 0.018, 0.264, 0.028), (-0.158, 0.088, 0.260, 0.010)], 0, -1, bright),
        ([(0.072, -0.055, 0.204, 0.036), (0.118, 0.018, 0.264, 0.028), (0.158, 0.088, 0.260, 0.010)], 0, 1, bright),
        # Wild outward-flaring side wisps behind both ears (distinct silhouette of OldMaren.jpeg).
        ([(-0.152, -0.032, 0.120, 0.028), (-0.218, 0.044, 0.132, 0.022), (-0.246, 0.114, 0.118, 0.009)], 0, -1, silver),
        ([(0.152, -0.032, 0.120, 0.028), (0.218, 0.044, 0.132, 0.022), (0.246, 0.114, 0.118, 0.009)], 0, 1, silver),
        ([(-0.158, 0.025, 0.028, 0.024), (-0.214, 0.100, 0.008, 0.020), (-0.232, 0.162, -0.022, 0.009)], 0, -1, silver),
        ([(0.158, 0.025, 0.028, 0.024), (0.214, 0.100, 0.008, 0.020), (0.232, 0.162, -0.022, 0.009)], 0, 1, silver),
        # Swept-out nape flare.
        ([(0.0, 0.166, 0.074, 0.064), (0.0, 0.228, -0.024, 0.056), (0.0, 0.246, -0.116, 0.026)], 0, 1, bright),
    ]
    with mb.bound_to("head"):
        use = locks if hq else (locks[0], locks[3], locks[4], locks[7])
        for run, streak, lit, tones in use:
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.015, streak, lit, 1.38, tones)

        # ---- Heavy riveted brass welding goggles perched prominently across her forehead.
        gz = 0.148
        gy = -0.194
        sides = 10 if hq else 6
        for sign in (-1, 1):
            cx = sign * 0.072
            cup_xf = Matrix.Translation(_at(ctx, cx, gy, gz)) @ Matrix.Rotation(sign * math.radians(-16), 4, "Z") @ Matrix.Rotation(math.radians(-78), 4, "X")
            with mb.xf(cup_xf):
                # Brass goggle housing cylinder + raised front rim ring (closed solids -> zero backface cull).
                prof = (
                    [(0.056 * s, -0.022 * s), (0.058 * s, 0.014 * s), (0.064 * s, 0.022 * s), (0.064 * s, 0.036 * s), (0.052 * s, 0.038 * s)]
                    if hq else
                    [(0.058 * s, -0.020 * s), (0.064 * s, 0.026 * s), (0.054 * s, 0.038 * s)]
                )
                mb.lathe(prof, sides, lambda i, _j: "gold" if (hq and i >= 2) else "brass", smooth=False, caps=(True, True))
                # Warm domed amber glass lens sitting proud of front opening.
                mb.sphere((0.0, 0.0, 0.036 * s), (0.048 * s, 0.048 * s, 0.014 * s), sides, 4 if hq else 3, "amber", smooth=hq)
            if hq:
                # Tiny brass side rivets along outer housing rim.
                for a in (-0.5, 0.0, 0.5):
                    rp = _at(ctx, cx + sign * 0.062 * math.cos(a), gy + 0.010, gz + 0.042 * math.sin(a))
                    mb.sphere(rp, (0.008 * s, 0.008 * s, 0.008 * s), 4, 2, "gold", smooth=False)

        # Central brass nose bridge connecting both goggle housings.
        mb.box(_at(ctx, 0.0, gy + 0.004, gz - 0.002), (0.050 * s, 0.026 * s, 0.024 * s), "brass")

        # Dark leather goggle strap hugging snugly around both sides & back of her hair.
        n = 12 if hq else 8
        strap_r = []
        for k in range(n + 1):
            ang = math.radians(38 + (360 - 76) * k / n)
            strap_r.append(_at(ctx, 0.214 * math.sin(ang), -0.214 * math.cos(ang) + 0.014, gz - 0.014))
        mb.path(strap_r, [(0.015 if hq else 0.017) * s] * len(strap_r), 4 if hq else 3, "leather_dark")


# ---- Her outfit ------------------------------------------------------------------------------------

def old_maren(ctx):
    """Khaki-tan open-collar work shirt with dark charcoal neckerchief, heavy russet-brown leather workshop apron
    with brass-buckled shoulder straps and stuffed front tool pocket (brass rivets + wooden pencil), leather tool
    belt, rolled parchment blueprint scroll tucked at her left hip (+X), rolled sleeves with bare weathered
    forearms, flared dark-brown leather blacksmith gauntlets, dark trousers, and iron-cuffed work boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Khaki-tan open-collar work shirt torso (shrunk slightly behind apron to guarantee zero Z-fighting).
    shirt_rows = [
        (0.168, 0.132, 1.045),
        (0.190, 0.148, 1.145),
        (0.204, 0.150, 1.235),
        (0.208, 0.140, 1.298),
        (0.184, 0.122, 1.342),
        (0.108, 0.096, 1.384),
    ]
    on_s = sc._armada_shell(
        ctx,
        "chest",
        shirt_rows if hq else [shirt_rows[0], shirt_rows[2], shirt_rows[4], shirt_rows[5]],
        SHIRT,
    )
    low_s = sc._armada_shell(ctx, "spine", [(0.162, 0.126, 0.89), (0.172, 0.132, 1.11)], SHIRT)
    s_face = lambda az, z, lift=0.0: (on_s if z >= 1.09 else low_s)(az, z, lift)

    # Folded pointed khaki shirt collar flaps & knotted dark charcoal neckerchief at her throat.
    with mb.bound_to("chest"):
        for sign in (-1, 1):
            flap = [
                on_s(sign * 10, 1.380, 0.012)[0],
                on_s(sign * 36, 1.366, 0.014)[0],
                on_s(sign * 42, 1.312, 0.016)[0],
                on_s(sign * 16, 1.320, 0.014)[0],
            ]
            mb.plate(flap, 0.008 * s, SHIRT)
        # Dark charcoal neckerchief wrapped inside shirt opening with a short knotted tail on left (+X).
        mb.lathe([(0.104 * s, 1.342 * s), (0.114 * s, 1.390 * s)], 8 if hq else 6, DARK, smooth=False, caps=(False, False))
        knot = Vector((0.018, -0.118, 1.338)) * s
        mb.sphere(knot, (0.026 * s, 0.022 * s, 0.022 * s), 5 if hq else 4, 3, DARK, smooth=False)
        mb.tube(knot, knot + Vector((0.032, -0.014, -0.056)) * s, 0.014 * s, 0.008 * s, sides=4, color=DARK)

    # Heavy russet-brown leather workshop apron bib cleanly layered over khaki shirt.
    for bone, zs in (("spine", ((0.92, 42), (1.095, 40))), ("chest", ((1.09, 40), (1.228, 36)))):
        cols = 7 if hq else 5
        rings = []
        for z, span in zs:
            outer = [s_face(-span + 2 * span * k / (cols - 1), z, 0.022)[0] for k in range(cols)]
            inner = [s_face(-span + 2 * span * k / (cols - 1), z, 0.004)[0] for k in range(cols)][::-1]
            rings.append(outer + inner)
        with mb.bound_to(bone):
            mb.loft(rings, APRON, smooth=False, caps=(True, True))

    # Twin dark-leather shoulder straps with gleaming brass chest buckles matching OldMaren.jpeg.
    with mb.bound_to("chest"):
        for sign in (-1, 1):
            strap_pts = [
                s_face(sign * 29, 1.222, 0.024)[0],
                s_face(sign * 30, 1.304, 0.020)[0],
                s_face(sign * 36, 1.352, 0.022)[0],
                s_face(sign * 138, 1.342, 0.022)[0],
                s_face(sign * 148, 1.185, 0.022)[0],
                s_face(sign * 154, 0.955, 0.022)[0],
            ]
            first = len(mb.verts)
            mb.path(strap_pts if hq else (strap_pts[0], strap_pts[2], strap_pts[3], strap_pts[5]), [0.025 * s] * (6 if hq else 4), 4, "leather_dark")
            cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")
            # Heavy brass buckle right at top corner of apron bib.
            bp, bn = s_face(sign * 29, 1.236, 0.028)
            with mb.xf(sc._scrap_facing(ctx, bp, bn)):
                mb.box((0.0, 0.0, 0.006 * s), (0.044 * s, 0.048 * s, 0.016 * s), "brass")
                mb.box((0.0, 0.0, 0.010 * s), (0.024 * s, 0.026 * s, 0.014 * s), "leather_dark")
                mb.box((0.0, -0.026 * s, 0.006 * s), (0.014 * s, 0.014 * s, 0.012 * s), "gold")

    # Front chest tool pocket on apron bib stuffed with gleaming brass rivets and a sharpened wooden pencil!
    with mb.bound_to("chest"):
        pk_p, pk_n = s_face(0, 1.120, 0.026)
        with mb.xf(sc._scrap_facing(ctx, pk_p, pk_n)):
            mb.box((0.0, 0.0, 0.010 * s), (0.128 * s, 0.088 * s, 0.022 * s), "leather")
            if hq:
                # Pocket stitched top trim seam.
                mb.box((0.0, 0.042 * s, 0.020 * s), (0.132 * s, 0.009 * s, 0.010 * s), "leather_dark")
                # Small cluster of brass bolts/rivets poking out the left side of pocket.
                for rx, rz_h in ((-0.036, 0.072), (-0.018, 0.078), (0.0, 0.068)):
                    mb.tube((rx * s, 0.032 * s, 0.010 * s), (rx * s, rz_h * s, 0.012 * s), 0.006 * s, sides=4, color="brass")
                    mb.box((rx * s, rz_h * s, 0.012 * s), (0.016 * s, 0.010 * s, 0.014 * s), "gold")
                # Sharpened yellow-wood carpenter pencil tucked at right edge of pocket.
                mb.tube((0.036 * s, 0.026 * s, 0.012 * s), (0.046 * s, 0.096 * s, 0.012 * s), 0.007 * s, 0.006 * s, sides=4, color="wood_light")
                mb.tube((0.046 * s, 0.096 * s, 0.012 * s), (0.049 * s, 0.114 * s, 0.012 * s), 0.006 * s, 0.001 * s, sides=4, color="iron")
            else:
                mb.box((-0.024 * s, 0.056 * s, 0.012 * s), (0.022 * s, 0.026 * s, 0.014 * s), "gold")
                mb.box((0.036 * s, 0.062 * s, 0.012 * s), (0.014 * s, 0.038 * s, 0.014 * s), "wood_light")

    # Rolled khaki shirt sleeves (4-sided tubes on LQ) -> bare weathered forearms -> flared dark leather blacksmith gauntlets.
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.050, -0.045), (0.076, -0.012), (0.078, 0.055), (0.072, 0.145), (0.076, 0.195), (0.064, 0.215)], SHIRT, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.060, 0.090), (0.078, 0.112), (0.074, 0.172), (0.060, 0.214)], "leather_dark", sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, a + way * 0.205, 0.078 * s, 0.074 * s, sides=4, color=SHIRT)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a + way * 0.096, a + way * 0.214, 0.078 * s, 0.062 * s, sides=4, color="leather_dark")

    # Heavy leather tool belt, brass center buckle, and rolled parchment blueprint scroll tucked at LEFT hip (+X).
    sc._crew_belt(ctx, 0.210, 0.172, 0.174, 0.892, 0.946, "leather_dark")
    with mb.bound_to("hips"):
        mb.box(Vector((0.0, -0.184, 0.918)) * s, (0.058 * s, 0.026 * s, 0.052 * s), "brass")
        # Rolled parchment blueprint scroll tucked under belt at her left hip (+X, matching OldMaren.jpeg).
        scroll_xf = Matrix.Translation(Vector((0.228, -0.025, 0.890)) * s) @ Matrix.Rotation(math.radians(72), 4, "X") @ Matrix.Rotation(math.radians(16), 4, "Y")
        with mb.xf(scroll_xf):
            mb.lathe([(0.042 * s, -0.17 * s), (0.044 * s, 0.17 * s)], 8 if hq else 5, "parchment", smooth=False, caps=(True, True))
            mb.lathe([(0.024 * s, 0.165 * s), (0.024 * s, 0.176 * s)], 6 if hq else 4, "canvas_dark", smooth=False, caps=(False, True))
            mb.lathe([(0.048 * s, -0.014 * s), (0.048 * s, 0.014 * s)], 8 if hq else 5, "leather_dark", smooth=False, caps=(False, False))

    # Mid-calf russet-brown leather apron skirt (generously sized top ring -> zero hip/trouser poke-through).
    n = 15 if hq else 8
    skirt = (
        (0.208, 0.170, 0.174, 0.93, False),
        (0.236, 0.194, 0.200, 0.72, True),
        (0.256, 0.210, 0.216, 0.50, True),
        (0.260, 0.214, 0.220, 0.44, True),
    )
    sc._crew_skirt(
        ctx,
        skirt if hq else (skirt[0], skirt[2], skirt[3]),
        0,
        n,
        lambda i, _j: "leather_dark" if i >= (3 if hq else 2) else APRON,
        "leather_dark",
        0.016 if hq else 0.022,
        0,
    )

    # Heavy iron-cuffed work boots (4-sided in LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(0.068, -0.012), (0.074, 0.0), (0.072, 0.082), (0.066, 0.094)], CUFF, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.088, 0.074 * s, 0.068 * s, sides=4, color=CUFF)

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair_and_goggles(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"old_maren": old_maren}
CAST = {
    "OldMaren": Hero(
        scale=0.95,
        width=0.96,
        girth=0.94,
        arm_bulk=0.94,
        leg_bulk=0.94,
        head_shape=(0.96, 0.98, 1.02),
        skin="skin_light",
        hair="hair_white",
        brow_color="hair_white",
        brow=1,
        brow_weight=0.80,
        iris="amber",
        eye_scale=0.98,
        nose=1.02,
        mouth=False,
        lq_iris=False,
        top=SHIRT,
        sleeve=SHIRT,
        forearm="skin_light",
        glove="leather_dark",
        legs=TROUSERS,
        boots=BOOTS,
        belt=BOOTS,
        features=[("old_maren",)],
    ),
}
FACTIONS = {"SK_OldMaren": "Scrap"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
