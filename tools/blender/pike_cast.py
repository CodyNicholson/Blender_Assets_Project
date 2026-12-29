"""Pike, the young deserter gunner from Gun Two in "Page Forty", from the user's portrait.

Slim, earnest, slightly anxious man around eighteen: pale warm skin with subtle freckles across his nose bridge
and cheeks, tousled spiky sandy-blond hair, worried inner-raised sandy-brown brows, clear hazel-green eyes, soft
closed neutral mouth, worn cream crew-neck undershirt, open faded slate-blue deck jacket with turned-down collar
and muted brass buttons, dark slate-navy stitched patches on his left collar, shoulder, and upper arm (+X), worn
tan canvas cross-body strap from his right shoulder (-X) to left hip (+X), bare hands, faded slate-navy trousers,
and sturdy dark leather work boots. Registered from catalog.py.
"""
import math

from mathutils import Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

JACKET, PATCH, STRAP = "faction_a", "faction_b", "faction_c"
SHIRT, TROUSERS = "canvas", PATCH
BOOTS, BOOT_CUFF = "leather_dark", "leather"
IRIS = "grass_dark"
PLAIN = {
    JACKET, PATCH, STRAP, SHIRT, TROUSERS, BOOTS, BOOT_CUFF, IRIS,
    "hair_blond", "wood_light", "wood_mid", "skin_light", "skin_mid", "skin_dark",
    "leather", "leather_dark", "gold_dark", "eye_white", "eye_dark",
}


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _button(ctx, bone, at, out, r=0.014, color="gold_dark"):
    hq, s = ctx.hq, ctx.s
    with ctx.mb.bound_to(bone):
        prof = [(r * s, 0.0), (r * s, 0.007 * s), (r * 0.55 * s, 0.011 * s)] if hq else [(r * 1.15 * s, 0.0), (r * 0.72 * s, 0.012 * s)]
        cs._rook_stud(ctx.mb, at, out, prof, 6 if hq else 4, color)


def _lq_eyes(ctx):
    """Solid closed outward-facing LQ eye & hazel-green iris prisms tucked inside the cheek curve so Unity never backface-culls."""
    mb, s = ctx.mb, ctx.s
    for sign in (1, -1):
        ex_in, ex_out = sign * 0.032, sign * 0.102
        y_in, y_out = -0.178, -0.152
        eye_z, eye_h = 0.028, 0.019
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

        px_in, px_out = sign * 0.048, sign * 0.088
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
        # Inner-raised worried sandy-brown brows.
        mb.tube(_at(ctx, sign * 0.026, -0.184, 0.078), _at(ctx, sign * 0.118, -0.156, 0.064), 0.010 * s, sides=3, color="wood_mid")


def _patch(ctx, bone, pts, out_offset=0.004, color=PATCH):
    """Flat sewn cloth patch sitting cleanly on top of a coat/collar surface."""
    mb = ctx.mb
    with mb.bound_to(bone):
        mb.plate(pts, out_offset, color)


# ---- His head --------------------------------------------------------------------------------------

def _face(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            _lq_eyes(ctx)
            sc._armada_mouth(ctx, ((-0.042, -0.102, -0.110), (0.0, -0.10, -0.109), (0.042, -0.102, -0.110)), "skin_dark")
            return

        # Youthful slim chin.
        mb.sphere(_at(ctx, 0.0, -0.108, -0.144), (0.060 * s, 0.046 * s, 0.036 * s), 7, 4, skin)
        # Earnest inner-raised sandy-brown brows matching Pike.jpeg.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.024, -0.194, 0.084), _at(ctx, sign * 0.074, -0.188, 0.080), _at(ctx, sign * 0.124, -0.164, 0.064)],
                [0.011 * s, 0.011 * s, 0.006 * s],
                4,
                "wood_mid",
            )
        # Subtle warm freckles across nose bridge and upper cheeks (HQ only).
        freckles = (
            (-0.048, -0.022), (-0.072, -0.030), (-0.094, -0.022), (-0.062, -0.044),
            (0.048, -0.022), (0.072, -0.030), (0.094, -0.022), (0.062, -0.044),
            (-0.014, -0.012), (0.014, -0.012),
        )
        for fx, fz in freckles:
            p = sc._on_skull(ctx, fx, fz, 0.0018)
            mb.sphere(p, (0.0046 * s, 0.0032 * s, 0.0038 * s), 4, 2, "wood_light", smooth=False)

        # Small slightly anxious closed mouth.
        sc._closed_lips(
            ctx,
            ((-0.044, -0.101, -0.112), (-0.018, -0.098, -0.114), (0.0, -0.099, -0.114), (0.018, -0.098, -0.114), (0.044, -0.101, -0.112)),
            ((-0.046, -0.108), (-0.016, -0.106), (0.016, -0.106), (0.046, -0.108)),
            "skin_dark",
        )
        # Soft earnest brow crease.
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.016, 0.110), (0.048, 0.116), (0.076, 0.110)),
            ),
            0.0020,
            "skin_dark",
        )


def _hair(ctx):
    """Tousled spiky sandy-blond hair with swept forehead bangs and warm wood_light side/nape shading."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = (
        [(0, 0.132), (36, 0.118), (68, 0.074), (96, 0.008), (132, -0.076), (180, -0.116)]
        if hq else
        [(0, 0.132), (52, 0.096), (98, 0.006), (146, -0.084), (180, -0.116)]
    )
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.020 if hq else 0.024) + 0.016 * min(1.0, 2.2 * u), "hair_blond")

    # Keep bright front/crown locks pure hair_blond so zero dark diagonal seams appear above his eyebrows.
    bright = ("hair_blond", "hair_blond", "hair_blond")
    warm = ("wood_light", "hair_blond", "wood_light")
    locks = [
        # Tousled forehead bangs sweeping loosely left-to-right across brow.
        ([(0.055, -0.158, 0.180, 0.036), (-0.010, -0.184, 0.134, 0.026), (-0.032, -0.194, 0.104, 0.012)], 0, -1, bright),
        ([(0.005, -0.158, 0.192, 0.038), (0.068, -0.174, 0.146, 0.024), (0.104, -0.168, 0.112, 0.012)], 0, 1, bright),
        ([(-0.072, -0.154, 0.172, 0.030), (-0.128, -0.146, 0.128, 0.022), (-0.148, -0.122, 0.092, 0.010)], 0, -1, bright),
        # Tousled spiky crown tufts poking softly upward like Pike.jpeg.
        ([(0.015, -0.060, 0.214, 0.044), (0.062, -0.088, 0.262, 0.028), (0.108, -0.102, 0.270, 0.010)], 0, 1, bright),
        ([(-0.040, -0.040, 0.212, 0.042), (-0.092, -0.052, 0.258, 0.026), (-0.132, -0.048, 0.262, 0.010)], 0, -1, bright),
        ([(0.0, 0.060, 0.206, 0.048), (0.012, 0.088, 0.256, 0.028), (0.020, 0.108, 0.260, 0.010)], 0, 1, bright),
        # Soft side wisps & tapered nape.
        ([(-0.158, -0.066, 0.088, 0.022), (-0.180, -0.018, 0.032, 0.022), (-0.170, 0.026, -0.030, 0.014)], 0, -1, warm),
        ([(0.158, -0.066, 0.088, 0.022), (0.180, -0.018, 0.032, 0.022), (0.170, 0.026, -0.030, 0.014)], 0, 1, warm),
        ([(0.0, 0.164, 0.080, 0.058), (0.0, 0.194, -0.022, 0.052), (0.0, 0.174, -0.118, 0.028)], 0, 1, warm),
    ]
    with mb.bound_to("head"):
        use = locks if hq else (locks[0], locks[1], locks[3], locks[6], locks[7], locks[8])
        for run, streak, lit, tones in use:
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.013, streak, lit, 1.38, tones)


# ---- His outfit ------------------------------------------------------------------------------------

def deserter_gunner(ctx):
    """Cream crew-neck undershirt beneath an open faded slate-blue deck jacket with turned-down collar and brass
    buttons, asymmetric dark slate-navy stitched patches on his LEFT (+X: collar, shoulder, upper sleeve), worn
    tan canvas cross-body strap from RIGHT shoulder (-X) to LEFT hip (+X), bare wrists, slate-navy trousers, and
    dark leather work boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Cream crew-neck undershirt fitted cleanly INSIDE open jacket (shrunk rx/ry -> zero Z-fighting).
    shirt_rows = [
        (0.162, 0.126, 1.045),
        (0.184, 0.142, 1.145),
        (0.196, 0.144, 1.235),
        (0.198, 0.134, 1.298),
        (0.174, 0.116, 1.340),
        (0.104, 0.094, 1.380),
    ]
    sc._armada_shell(
        ctx,
        "chest",
        shirt_rows if hq else [shirt_rows[0], shirt_rows[2], shirt_rows[4], shirt_rows[5]],
        SHIRT,
    )
    sc._armada_shell(ctx, "spine", [(0.156, 0.122, 0.89), (0.164, 0.126, 1.11)], SHIRT)

    # Open worn faded slate-blue deck jacket wrapped cleanly outside the cream undershirt.
    jacket_chest = (
        (0.222, 0.168, 0.010, 1.10, 26),
        (0.232, 0.176, 0.014, 1.21, 30),
        (0.232, 0.174, 0.016, 1.315, 38),
        (0.190, 0.144, 0.014, 1.362, 44),
    )
    jacket_spine = (
        (0.198, 0.156, 0.010, 0.90, 22),
        (0.212, 0.164, 0.012, 1.01, 24),
        (0.222, 0.168, 0.010, 1.11, 26),
    )
    on_coat = sc._crew_waistcoat(ctx, [("chest", jacket_chest), ("spine", jacket_spine)], JACKET, edge=PATCH, wall=0.014)

    # Turned-down open slate-blue deck jacket collar hugging upper chest & shoulders.
    collar_rows = [
        (0.236, 0.178, 0.016, 1.278, 42),
        (0.230, 0.174, 0.016, 1.344, 46),
        (0.166, 0.144, 0.014, 1.394, 50),
    ]
    sc._crew_waistcoat(ctx, [("chest", collar_rows if hq else (collar_rows[0], collar_rows[2]))], JACKET, wall=0.012)

    # Muted brass buttons down his right front jacket edge (-X, viewer's left).
    for z in ((1.22, 1.11, 0.99) if hq else (1.16, 1.00)):
        _button(ctx, "chest" if z > 1.09 else "spine", *on_coat(-36, z, 0.010), r=0.014, color="gold_dark")

    # ---- Asymmetric dark slate-navy stitched patches on his LEFT side (+X, viewer's right in Pike.jpeg!).
    with mb.bound_to("chest"):
        # 1) Small rectangular patch on left collar lapel (+X).
        c_pts = [
            on_coat(44, 1.335, 0.022)[0],
            on_coat(62, 1.326, 0.022)[0],
            on_coat(60, 1.288, 0.022)[0],
            on_coat(42, 1.298, 0.022)[0],
        ]
        _patch(ctx, "chest", c_pts, 0.008 * s, PATCH)
        # 2) Rectangular shoulder patch across his left shoulder top (+X).
        s_pts = [
            on_coat(68, 1.366, 0.020)[0],
            on_coat(112, 1.366, 0.020)[0],
            on_coat(108, 1.318, 0.020)[0],
            on_coat(72, 1.318, 0.020)[0],
        ]
        _patch(ctx, "chest", s_pts, 0.010 * s, PATCH)

    # ---- Worn tan canvas cross-body strap from RIGHT shoulder (-X, viewer's left!) down across chest to LEFT hip (+X).
    strap_pts = [
        on_coat(-34, 1.352, 0.020)[0],
        on_coat(-16, 1.228, 0.024)[0],
        on_coat(18, 1.090, 0.026)[0],
        on_coat(48, 0.960, 0.026)[0],
        on_coat(112, 0.955, 0.032)[0],
        on_coat(134, 1.155, 0.032)[0],
        on_coat(144, 1.348, 0.022)[0],
    ]
    first = len(mb.verts)
    with mb.bound_to("chest"):
        mb.path(
            strap_pts if hq else (strap_pts[0], strap_pts[2], strap_pts[3], strap_pts[5], strap_pts[6]),
            [0.023 * s] * (7 if hq else 5),
            4,
            STRAP,
        )
    cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")

    # Jacket sleeves (generous 4-sided tubes on LQ so zero skin poke-through) ending at bare wrists.
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.048, -0.045), (0.072, -0.012), (0.074, 0.055), (0.066, 0.145), (0.058, 0.258)], JACKET, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.056, -0.015), (0.058, 0.115), (0.062, 0.165), (0.058, 0.212)], lambda i, _j: PATCH if i == 2 else JACKET, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, b + way * 0.015, 0.078 * s, 0.070 * s, sides=4, color=JACKET)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.015, a + way * 0.165, 0.070 * s, 0.062 * s, sides=4, color=JACKET)
                mb.tube(a + way * 0.155, a + way * 0.212, 0.064 * s, 0.058 * s, sides=4, color=PATCH)

    # 3) Rectangular dark slate-navy stitched patch on his LEFT upper arm (+X / upper_arm.L).
    with mb.bound_to("upper_arm.L"):
        a, b = (Vector(q) for q in ctx.joints["upper_arm.L"])
        way = (b - a).normalized() * s
        mid = a + way * 0.128
        mb.box(mid + Vector((0.060 * s, 0.0, 0.0)), (0.012 * s, 0.068 * s, 0.072 * s), PATCH)

    # Open mid-hip jacket skirts generously sized over slate-navy trousers (zero hip poke-through).
    n = 15 if hq else 8
    skirt = (
        (0.198, 0.158, 0.162, 0.92, False),
        (0.222, 0.178, 0.184, 0.80, True),
        (0.232, 0.188, 0.194, 0.72, True),
    )
    sc._crew_skirt(
        ctx,
        skirt if hq else (skirt[0], skirt[2]),
        24,
        n,
        lambda _i, j: PATCH if j in (n - 1, 2 * n - 1) else JACKET,
        PATCH,
        0.015 if hq else 0.022,
        58,
    )

    # Sturdy worn brown leather work boot cuffs (4-sided in LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(0.064, -0.012), (0.070, 0.0), (0.068, 0.074), (0.062, 0.084)], BOOT_CUFF, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.080, 0.070 * s, 0.064 * s, sides=4, color=BOOT_CUFF)

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"deserter_gunner": deserter_gunner}
CAST = {
    "Pike": Hero(
        scale=0.96,
        width=0.86,
        girth=0.84,
        arm_bulk=0.84,
        leg_bulk=0.88,
        head_shape=(0.95, 0.98, 1.02),
        skin="skin_light",
        hair="hair_blond",
        brow_color="wood_mid",
        brow=0,
        brow_weight=0.72,
        iris=IRIS,
        eye_scale=1.02,
        nose=0.92,
        mouth=False,
        lq_iris=False,
        top=SHIRT,
        sleeve=JACKET,
        forearm=JACKET,
        glove=None,
        legs=TROUSERS,
        boots=BOOTS,
        belt=BOOTS,
        features=[("deserter_gunner",)],
    ),
}
FACTIONS = {"SK_Pike": "Deserter"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
