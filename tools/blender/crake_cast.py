"""Dr. Crake, ship's surgeon of the Dutiful in "Page Forty", from the user's portrait.

Neat, fussy, anxious man in his late 40s: side-parted sandy-brown hair with silver-gray temples, pale narrow face,
worried brows, round gold-rimmed wire spectacles over clear blue eyes, white wing-collar shirt with a deep crimson
cravat, charcoal-grey buttoned waistcoat, open cream-ivory surgeon's frock coat with slate-navy collar/lapels and
folded cuffs, brass coat buttons, leather medical-bag strap over his left shoulder (+X), deep crimson surgeon's
armband trimmed in gold on his left upper arm (+X), charcoal trousers, and dark leather dress boots.
Registered from catalog.py.
"""
import math

from mathutils import Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

NAVY, CRIMSON, CHARCOAL = "faction_a", "faction_b", "faction_c"
COAT, SHIRT = "canvas", "cloth_white"
TROUSERS, BOOTS = CHARCOAL, "leather_dark"
PLAIN = {
    NAVY, CRIMSON, CHARCOAL, COAT, SHIRT, TROUSERS, BOOTS,
    "hair_brown", "hair_gray", "wood_mid", "skin_light", "skin_dark",
    "leather", "leather_dark", "gold", "gem_blue", "eye_white", "eye_dark",
}


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _button(ctx, bone, at, out, r=0.017, color="gold"):
    hq, s = ctx.hq, ctx.s
    with ctx.mb.bound_to(bone):
        prof = [(r * s, 0.0), (r * s, 0.008 * s), (r * 0.55 * s, 0.013 * s)] if hq else [(r * 1.2 * s, 0.0), (r * 0.75 * s, 0.015 * s)]
        cs._rook_stud(ctx.mb, at, out, prof, 6 if hq else 4, color)


def _lq_eyes(ctx):
    """Solid closed outward-facing LQ eye & blue-iris prisms tucked inside the cheek curve so Unity never backface-culls."""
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

        px_in, px_out = sign * 0.046, sign * 0.084
        py_in, py_out = -0.174, -0.159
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
        mb.loft([p0, p1], "gem_blue", caps=(False, True))
        # Inner dark worried brow (slanted gently up toward nose bridge).
        mb.tube(_at(ctx, sign * 0.026, -0.184, 0.076), _at(ctx, sign * 0.116, -0.156, 0.062), 0.010 * s, sides=3, color="hair_brown")


def _spectacles(ctx):
    """Thin round gold-rimmed wire spectacles with nose bridge & side arms reaching both ears (closed solids)."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    n = 10 if hq else 6
    rad = 0.046 if hq else 0.048
    wire_r = (0.0046 if hq else 0.0068) * s
    y_lens = -0.212
    z_lens = 0.028
    for sign in (1, -1):
        cx = sign * 0.072
        ring_pts = []
        for k in range(n + 1):
            a = 2 * math.pi * (k % n) / n
            ring_pts.append(_at(ctx, cx + rad * math.cos(a), y_lens + 0.008 * abs(math.cos(a)), z_lens + rad * math.sin(a)))
        mb.path(ring_pts, [wire_r] * len(ring_pts), 4 if hq else 3, "gold")
        # Temple arm extending back from outer rim to ear.
        mb.tube(
            _at(ctx, sign * (0.072 + rad * 0.96), y_lens + 0.010, z_lens + 0.004),
            _at(ctx, sign * 0.188, -0.012, z_lens + 0.010),
            wire_r * 0.85,
            wire_r * 0.80,
            sides=3,
            color="gold",
        )
    # Nose bridge connecting inner rims.
    mb.path(
        [_at(ctx, -0.026, y_lens + 0.006, z_lens + 0.008), _at(ctx, 0.0, y_lens - 0.006, z_lens + 0.014), _at(ctx, 0.026, y_lens + 0.006, z_lens + 0.008)],
        [wire_r * 0.9] * 3,
        3,
        "gold",
    )


# ---- His head --------------------------------------------------------------------------------------

def _face(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            _lq_eyes(ctx)
            sc._armada_mouth(ctx, ((-0.042, -0.102, -0.110), (0.0, -0.10, -0.108), (0.042, -0.102, -0.110)), "skin_dark")
            _spectacles(ctx)
            return
        # Narrow clean-shaven jaw/chin.
        mb.sphere(_at(ctx, 0.0, -0.110, -0.148), (0.062 * s, 0.046 * s, 0.036 * s), 7, 4, skin)
        # Anxious inner-raised brows matching Crake.jpeg.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.026, -0.194, 0.084), _at(ctx, sign * 0.074, -0.188, 0.080), _at(ctx, sign * 0.124, -0.164, 0.066)],
                [0.011 * s, 0.011 * s, 0.006 * s],
                4,
                "hair_brown",
            )
        # Guarded, slightly tense mouth.
        sc._closed_lips(
            ctx,
            ((-0.044, -0.101, -0.113), (-0.018, -0.098, -0.115), (0.0, -0.099, -0.116), (0.018, -0.098, -0.115), (0.044, -0.101, -0.113)),
            ((-0.046, -0.107), (-0.016, -0.106), (0.016, -0.106), (0.046, -0.107)),
            "skin_dark",
        )
        # Worried forehead & cheek creases.
        import lyra_cast
        lyra_cast._face_lines(
            ctx,
            (
                ((0.018, 0.112), (0.056, 0.118), (0.088, 0.110)),
                ((0.052, -0.056), (0.068, -0.082), (0.074, -0.106)),
            ),
            0.0022,
            "skin_dark",
        )
        _spectacles(ctx)


def _hair(ctx):
    """Neat side-parted sandy-brown hair combed smoothly across from left (+X) to right (-X), with distinct
    silver-gray temples above both ears and a clean tapered nape."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = [(0, 0.140), (36, 0.132), (68, 0.085), (96, 0.012), (132, -0.070), (180, -0.105)] if hq else [(0, 0.140), (50, 0.110), (98, 0.010), (146, -0.080), (180, -0.105)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.018 if hq else 0.022) + 0.016 * min(1.0, 2.2 * u), "wood_mid")
    warm = ("wood_mid", "wood_mid", "hair_brown")
    silver = ("hair_gray", "hair_gray", "hair_gray")
    locks = [
        # Neat combed crown sweep from left part (+X) across forehead toward right temple (-X).
        ([(0.065, -0.148, 0.172, 0.032), (-0.010, -0.172, 0.184, 0.036), (-0.112, -0.142, 0.162, 0.028)], 0, -1, warm),
        ([(0.102, -0.118, 0.162, 0.026), (0.148, -0.088, 0.132, 0.024), (0.166, -0.032, 0.095, 0.020)], 0, 1, warm),
        # Distinct silver-gray temples right above both ears.
        ([(-0.158, -0.062, 0.078, 0.022), (-0.182, -0.018, 0.042, 0.024), (-0.174, 0.038, -0.018, 0.020)], 0, -1, silver),
        ([(0.158, -0.062, 0.078, 0.022), (0.182, -0.018, 0.042, 0.024), (0.174, 0.038, -0.018, 0.020)], 0, 1, silver),
        # Clean tapered nape.
        ([(0.0, 0.162, 0.080, 0.056), (0.0, 0.194, -0.020, 0.050), (0.0, 0.172, -0.112, 0.028)], 0, 1, warm),
    ]
    with mb.bound_to("head"):
        use = locks if hq else (locks[0], locks[2], locks[3], locks[4])
        for run, streak, lit, tones in use:
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.012, streak, lit, 1.35, tones)


# ---- His outfit ------------------------------------------------------------------------------------

def ship_surgeon(ctx):
    """Cream-ivory surgeon's frock coat with slate-navy collar/lapels and folded cuffs, charcoal waistcoat over
    white wing-collar shirt and deep crimson cravat, leather shoulder strap (+X), crimson+gold left upper-arm
    armband (+X), open coat skirts, charcoal trousers, and dark leather dress boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Charcoal-grey waistcoat fitted cleanly INSIDE open frock coat (shrunk rx/ry so zero Z-fighting!).
    waist_rows = [
        (0.166, 0.128, 1.045),
        (0.188, 0.144, 1.145),
        (0.200, 0.146, 1.235),
        (0.204, 0.136, 1.300),
        (0.180, 0.118, 1.342),
        (0.104, 0.096, 1.385),
    ]
    on_w = sc._armada_shell(ctx, "chest", waist_rows if hq else [waist_rows[0], waist_rows[2], waist_rows[4], waist_rows[5]], lambda i, _az: SHIRT if i >= (4 if hq else 2) else CHARCOAL)
    low_w = sc._armada_shell(ctx, "spine", [(0.160, 0.124, 0.89), (0.168, 0.128, 1.11)], CHARCOAL)
    w_face = lambda az, z, lift=0.0: (on_w if z >= 1.09 else low_w)(az, z, lift)

    # White wing-collar shirt & deep crimson silk cravat knotted neatly at throat.
    sc._armada_collar(ctx, (0.114, 1.348), (0.148, 1.430), 28, SHIRT, SHIRT, SHIRT, 0.020, 10 if hq else 6)
    with mb.bound_to("chest"):
        mb.sphere(Vector((0.0, -0.128, 1.348)) * s, (0.036 * s, 0.028 * s, 0.030 * s), 6 if hq else 4, 4 if hq else 3, CRIMSON, smooth=False)
        mb.path([Vector((0.0, -0.136, 1.335)) * s, Vector((0.0, -0.150, 1.275)) * s, Vector((0.0, -0.152, 1.215)) * s], [0.026 * s, 0.034 * s, 0.014 * s], 4, CRIMSON)
    # Waistcoat center dark buttons.
    for z in ((1.18, 1.10, 1.02, 0.94) if hq else (1.16, 1.02)):
        _button(ctx, "chest" if z > 1.09 else "spine", *w_face(0, z, 0.008), r=0.013, color="leather_dark")

    # Open cream-ivory surgeon's frock coat wrapped cleanly outside the waistcoat.
    coat_chest = (
        (0.228, 0.172, 0.010, 1.10, 26),
        (0.238, 0.180, 0.014, 1.21, 30),
        (0.238, 0.178, 0.016, 1.315, 38),
        (0.194, 0.148, 0.014, 1.365, 44),
    )
    coat_spine = (
        (0.204, 0.160, 0.010, 0.90, 22),
        (0.218, 0.168, 0.012, 1.01, 24),
        (0.228, 0.172, 0.010, 1.11, 26),
    )
    on_coat = sc._crew_waistcoat(ctx, [("chest", coat_chest), ("spine", coat_spine)], COAT, edge=NAVY, wall=0.014)

    # Slate-navy wide lapel collar hugging upper chest & shoulders.
    lapel_rows = [
        (0.244, 0.184, 0.018, 1.275, 40),
        (0.238, 0.180, 0.018, 1.345, 44),
        (0.166, 0.146, 0.016, 1.400, 48),
    ]
    sc._crew_waistcoat(ctx, [("chest", lapel_rows if hq else (lapel_rows[0], lapel_rows[2]))], NAVY, wall=0.012)

    # Two brass coat buttons on his right front (-X, viewer's left).
    for z in (1.13, 1.01):
        _button(ctx, "chest" if z > 1.09 else "spine", *on_coat(-36, z, 0.010), r=0.018, color="gold")

    # Brown leather medical bag strap over his LEFT shoulder (+X, viewer's right), re-bound to chest/spine.
    strap_pts = [
        on_coat(34, 1.345, 0.016)[0],
        on_coat(44, 1.225, 0.018)[0],
        on_coat(52, 1.040, 0.022)[0],
        on_coat(122, 0.995, 0.022)[0],
        on_coat(138, 1.165, 0.020)[0],
        on_coat(144, 1.340, 0.018)[0],
    ]
    first = len(mb.verts)
    with mb.bound_to("chest"):
        mb.path(strap_pts if hq else (strap_pts[0], strap_pts[2], strap_pts[4], strap_pts[5]), [0.022 * s] * (6 if hq else 4), 4, "leather")
    cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")

    # Coat sleeves with slate-navy folded cuffs + thin gold piping (4-sided tubes on LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.048, -0.045), (0.072, -0.012), (0.074, 0.055), (0.066, 0.145), (0.058, 0.258)], COAT, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.056, -0.015), (0.058, 0.095), (0.062, 0.148), (0.066, 0.158), (0.056, 0.212)], lambda i, _j: "gold" if i == 2 else (NAVY if i >= 3 else COAT), sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, b + way * 0.01, 0.072 * s, 0.062 * s, sides=4, color=COAT)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.150, 0.062 * s, 0.058 * s, sides=4, color=COAT)
                mb.tube(a + way * 0.145, a + way * 0.212, 0.066 * s, 0.058 * s, sides=4, color=NAVY)

    # Signature deep crimson surgeon's armband with thin gold trim on LEFT upper arm (+X / upper_arm.L).
    with mb.bound_to("upper_arm.L"):
        a, b = (Vector(q) for q in ctx.joints["upper_arm.L"])
        way = (b - a).normalized() * s
        if hq:
            mb.tube(a + way * 0.095, a + way * 0.105, 0.074 * s, 0.073 * s, sides=8, color="gold")
            mb.tube(a + way * 0.105, a + way * 0.165, 0.073 * s, 0.071 * s, sides=8, color=CRIMSON)
            mb.tube(a + way * 0.165, a + way * 0.175, 0.071 * s, 0.070 * s, sides=8, color="gold")
        else:
            mb.tube(a + way * 0.098, a + way * 0.172, 0.075 * s, 0.073 * s, sides=4, color=CRIMSON)

    # Open mid-thigh coat skirts over charcoal trousers, plus neat dark leather boot cuffs (4-sided in LQ).
    n = 15 if hq else 8
    skirt = (
        (0.202, 0.162, 0.166, 0.92, False),
        (0.228, 0.184, 0.190, 0.74, True),
        (0.246, 0.202, 0.208, 0.56, True),
        (0.248, 0.204, 0.210, 0.52, True),
    )
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[2], skirt[3]), 24, n, lambda i, j: NAVY if (hq and i == 2) or j in (n - 1, 2 * n - 1) else COAT, NAVY, 0.016 if hq else 0.024, 58)
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(0.064, -0.012), (0.070, 0.0), (0.068, 0.072), (0.062, 0.082)], BOOTS, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.078, 0.070 * s, 0.064 * s, sides=4, color=BOOTS)

    with sc._head_stretch(ctx):
        _face(ctx)
        _hair(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {"ship_surgeon": ship_surgeon}
CAST = {
    "Crake": Hero(
        scale=0.98,
        width=0.88,
        girth=0.84,
        arm_bulk=0.86,
        leg_bulk=0.88,
        head_shape=(0.94, 0.98, 1.04),
        skin="skin_light",
        hair="wood_mid",
        brow_color="hair_brown",
        brow=0,
        brow_weight=0.72,
        iris="gem_blue",
        eye_scale=0.96,
        nose=0.96,
        mouth=False,
        lq_iris=False,
        top=CHARCOAL,
        sleeve=COAT,
        forearm=COAT,
        glove=None,
        legs=TROUSERS,
        boots=BOOTS,
        belt=BOOTS,
        features=[("ship_surgeon",)],
    ),
}
FACTIONS = {"SK_Crake": "Surgeon"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
