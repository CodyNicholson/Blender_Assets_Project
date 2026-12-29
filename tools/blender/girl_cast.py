"""The Girl of Lowbell in "Page Forty" at both ages, from the user's portraits:
- GirlYoung (Act II): small child in an oversized faded slate-blue cardigan over a cream henley, ragged grey-brown
  wool shawl around her shoulders, choppy dark brown bob, tan adhesive bandage across her nose, soot smudge on her
  right cheek (-X).
- GirlOlder (Epilogue, six years later): teen in a slate-blue collared work shirt under a muted sage-green canvas
  bib apron fastened with two wooden buttons, low dark brown ponytail tied behind her right neck with a slate ribbon,
  and light freckles across her nose and cheeks.
Registered from catalog.py.
"""
import math

from mathutils import Matrix, Vector

import character_styles as cs
import story_characters as sc

Hero = sc.Hero
_at = sc._at

SLATE, SAGE, TRIM = "faction_a", "faction_b", "faction_c"
CREAM, SHAWL = "canvas", "canvas_dark"
TROUSERS, BOOTS, BOOT_CUFF = "rock_dark", "leather_dark", "leather"
PLAIN = {
    SLATE, SAGE, TRIM, CREAM, SHAWL, TROUSERS, BOOTS, BOOT_CUFF,
    "hair_brown", "skin_light", "skin_dark", "wood_mid", "wood_light", "leather_dark",
}


# ---- Shared helpers --------------------------------------------------------------------------------

def _base(ctx):
    ctx.mb.plain = set(ctx.mb.plain) | PLAIN
    sc._shed(ctx, ("chest", "spine"))
    sc._under_belt(ctx)
    sc._shed(ctx, ("head",), sc._under_hair(ctx))


def _button(ctx, bone, at, out, r=0.018, color="wood_mid"):
    hq, s = ctx.hq, ctx.s
    with ctx.mb.bound_to(bone):
        prof = [(r * s, 0.0), (r * s, 0.008 * s), (r * 0.55 * s, 0.013 * s)] if hq else [(r * 1.2 * s, 0.0), (r * 0.75 * s, 0.015 * s)]
        cs._rook_stud(ctx.mb, at, out, prof, 6 if hq else 4, color)


def _lq_eyes(ctx, brow_z=0.068, eye_h=0.020, eye_z=0.028):
    """Solid closed outward-facing LQ eye & iris prisms tucked inside the cheek curve so Unity never backface-culls."""
    mb, s = ctx.mb, ctx.s
    for sign in (1, -1):
        ex_in, ex_out = sign * 0.032, sign * 0.104
        y_in, y_out = -0.180, -0.154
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

        px_in, px_out = sign * 0.044, sign * 0.090
        py_in, py_out = -0.176, -0.159
        ih = eye_h * 0.90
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
        mb.loft([p0, p1], "eye_dark", caps=(False, True))
        mb.tube(_at(ctx, sign * 0.026, -0.184, brow_z), _at(ctx, sign * 0.118, -0.156, brow_z - 0.004), 0.011 * s, sides=3, color="hair_brown")


def _boot_cuffs(ctx, r_bot=0.072, r_top=0.064):
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"shin.{side}", [(r_bot - 0.006, -0.012), (r_bot + 0.002, 0.0), (r_bot, 0.075), (r_top, 0.088)], BOOT_CUFF, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"shin.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"shin.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.082, r_bot * s, (r_top + 0.004) * s, sides=4, color=BOOT_CUFF)


# ---- GirlYoung (Act II) ----------------------------------------------------------------------------

def _face_young(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        # Signature tan adhesive bandage strip across the bridge of her nose (thin closed curved solid).
        pts_l = _at(ctx, -0.072, -0.194, -0.002)
        pts_m = _at(ctx, 0.0, -0.224, 0.001)
        pts_r = _at(ctx, 0.072, -0.194, -0.002)
        if hq:
            mb.path([pts_l, pts_m, pts_r], [0.017 * s, 0.019 * s, 0.017 * s], 4, "wood_light")
        else:
            mb.box(tuple(_at(ctx, 0.0, -0.214, -0.004)), (0.116 * s, 0.022 * s, 0.028 * s), "wood_light")
        # Soot smudge ONLY on her RIGHT cheek (-X, viewer's left), matching GirlYoung.jpeg.
        if hq:
            for run in (((-0.086, -0.044), (-0.114, -0.032), (-0.138, -0.018)), ((-0.092, -0.058), (-0.122, -0.048), (-0.144, -0.036))):
                mb.path([sc._on_skull(ctx, x, z, 0.001) for x, z in run], [0.0024 * s, 0.0085 * s, 0.0024 * s], 3, "rock_dark")
        else:
            mb.box(tuple(_at(ctx, -0.108, -0.164, -0.038)), (0.048 * s, 0.016 * s, 0.022 * s), "rock_dark")
        if not hq:
            _lq_eyes(ctx, brow_z=0.072, eye_h=0.022, eye_z=0.028)
            sc._armada_mouth(ctx, ((-0.04, -0.102, -0.108), (0.0, -0.1, -0.106), (0.04, -0.102, -0.108)), "skin_dark")
            return
        # Soft youthful chin.
        mb.sphere(_at(ctx, 0.0, -0.106, -0.138), (0.068 * s, 0.048 * s, 0.034 * s), 7, 4, skin)
        # Soft dark slightly worried brows.
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.026, -0.194, 0.080), _at(ctx, sign * 0.076, -0.188, 0.082), _at(ctx, sign * 0.124, -0.166, 0.074)],
                [0.010 * s, 0.011 * s, 0.006 * s],
                4,
                "hair_brown",
            )
        # Small guarded mouth.
        sc._closed_lips(
            ctx,
            ((-0.042, -0.102, -0.110), (-0.018, -0.098, -0.113), (0.0, -0.099, -0.116), (0.018, -0.098, -0.113), (0.042, -0.102, -0.110)),
            ((-0.044, -0.106), (-0.016, -0.105), (0.016, -0.105), (0.044, -0.106)),
            "skin_dark",
        )


def _hair_young(ctx):
    """Choppy chin-length dark brown bob with soft swept bangs keeping her eyes clear and lit."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = [(0, 0.125), (32, 0.11), (62, 0.06), (92, -0.02), (130, -0.10), (180, -0.14)] if hq else [(0, 0.125), (48, 0.085), (96, -0.02), (144, -0.11), (180, -0.14)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.026 if hq else 0.032) + 0.024 * min(1.0, 2.2 * u), "hair_brown")
    tones = ("hair_brown", "hair_brown", "hair_brown")
    locks = [
        # Soft choppy bangs sweeping slightly left-to-right high above brows.
        ([(-0.08, -0.148, 0.155, 0.024), (-0.04, -0.194, 0.128, 0.022), (0.015, -0.198, 0.098, 0.012)], 0, -1),
        ([(0.02, -0.155, 0.162, 0.026), (0.072, -0.184, 0.132, 0.022), (0.122, -0.168, 0.092, 0.012)], 0, 1),
        ([(-0.142, -0.12, 0.128, 0.024), (-0.172, -0.112, 0.06, 0.022), (-0.166, -0.105, -0.05, 0.018), (-0.132, -0.112, -0.132, 0.008)], 0, -1),
        ([(0.142, -0.12, 0.128, 0.024), (0.172, -0.112, 0.06, 0.022), (0.166, -0.105, -0.05, 0.018), (0.132, -0.112, -0.132, 0.008)], 0, 1),
        # Fuller chin-length bob round ears & nape.
        ([(-0.165, -0.015, 0.095, 0.032), (-0.202, 0.03, -0.025, 0.034), (-0.182, 0.07, -0.145, 0.020)], 0, -1),
        ([(0.165, -0.015, 0.095, 0.032), (0.202, 0.03, -0.025, 0.034), (0.182, 0.07, -0.145, 0.020)], 0, 1),
        ([(0.0, 0.165, 0.08, 0.058), (0.0, 0.215, -0.055, 0.056), (0.0, 0.188, -0.175, 0.026)], 0, 1),
        ([(-0.095, 0.145, 0.075, 0.048), (-0.122, 0.195, -0.06, 0.046), (-0.108, 0.172, -0.17, 0.022)], 0, -1),
        ([(0.095, 0.145, 0.075, 0.048), (0.122, 0.195, -0.06, 0.046), (0.108, 0.172, -0.17, 0.022)], 0, 1),
    ]
    with mb.bound_to("head"):
        use = locks if hq else (locks[0], locks[2], locks[3], locks[6], locks[7], locks[8])
        for run, streak, lit in use:
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.014, streak, lit, 1.38, tones)


def lowbell_girl_young(ctx):
    """Oversized slate-blue knitted cardigan with deeper slate ribbed cuffs/trim over a cream henley, ragged
    grey-brown wool shawl around her shoulders, wooden button, dark trousers, and worn brown boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Cream henley undershirt underneath the open cardigan (tucked cleanly inside cardigan inner wall).
    rows_in = [(0.168, 0.128, 1.035), (0.190, 0.146, 1.155), (0.206, 0.146, 1.275), (0.180, 0.120, 1.345), (0.100, 0.092, 1.385)]
    sc._armada_shell(ctx, "chest", rows_in if hq else [rows_in[0], rows_in[2], rows_in[4]], CREAM)
    sc._armada_shell(ctx, "spine", [(0.164, 0.124, 0.89), (0.172, 0.130, 1.11)], CREAM)

    # Open oversized slate-blue cardigan wrapped cleanly around chest and spine (ample margin so undershirt never pokes through back or front).
    card_chest = (
        (0.236, 0.178, 0.014, 1.10, 22),
        (0.244, 0.188, 0.018, 1.21, 28),
        (0.244, 0.186, 0.020, 1.315, 38),
        (0.196, 0.152, 0.018, 1.365, 44),
    )
    card_spine = (
        (0.210, 0.166, 0.012, 0.90, 18),
        (0.226, 0.174, 0.014, 1.01, 20),
        (0.236, 0.178, 0.014, 1.11, 22),
    )
    on_card = sc._crew_waistcoat(ctx, [("chest", card_chest), ("spine", card_spine)], SLATE, edge=TRIM, wall=0.014)

    # Wooden button on left front (+X) & rope loop on right (-X).
    _button(ctx, "chest", *on_card(34, 1.16, 0.012), r=0.024, color="wood_mid")
    if hq:
        with mb.bound_to("chest"):
            p, n = on_card(-32, 1.18, 0.012)
            with mb.xf(sc._scrap_facing(ctx, p, n)):
                mb.box((0.022 * s, 0, 0.005 * s), (0.048 * s, 0.014 * s, 0.010 * s), TRIM)

    # Ragged warm grey-brown wool shawl/blanket draped cleanly over cardigan shoulders and upper back.
    shawl_rows = [
        (0.256, 0.198, 0.026, 1.265, 48),
        (0.248, 0.194, 0.026, 1.345, 52),
        (0.172, 0.156, 0.022, 1.404, 58),
    ]
    sc._crew_waistcoat(ctx, [("chest", shawl_rows if hq else (shawl_rows[0], shawl_rows[2]))], SHAWL, wall=0.018)

    # Oversized cardigan sleeves with thick ribbed cuffs (4-sided tubes on LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.056, -0.045), (0.082, -0.012), (0.084, 0.06), (0.076, 0.155), (0.068, 0.258)], SLATE, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.066, -0.015), (0.068, 0.08), (0.070, 0.145), (0.074, 0.155), (0.068, 0.215)], lambda i, _j: TRIM if i >= 3 else SLATE, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, b + way * 0.01, 0.082 * s, 0.072 * s, sides=4, color=SLATE)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.145, 0.072 * s, 0.068 * s, sides=4, color=SLATE)
                mb.tube(a + way * 0.14, a + way * 0.215, 0.074 * s, 0.068 * s, sides=4, color=TRIM)

    # Cardigan lower hem skirt (open front over dark trousers).
    n = 15 if hq else 8
    skirt = (
        (0.204, 0.158, 0.162, 0.92, False),
        (0.228, 0.180, 0.186, 0.78, True),
        (0.244, 0.194, 0.202, 0.64, True),
        (0.246, 0.196, 0.204, 0.60, True),
    )
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[2], skirt[3]), 20, n, lambda i, j: TRIM if (hq and i == 2) or j in (n - 1, 2 * n - 1) else SLATE, TRIM, 0.018 if hq else 0.026, 56)
    _boot_cuffs(ctx, r_bot=0.076, r_top=0.066)

    with sc._head_stretch(ctx):
        _face_young(ctx)
        _hair_young(ctx)


# ---- GirlOlder (Epilogue, six years later) ---------------------------------------------------------

def _face_older(ctx):
    mb, s, hq, skin = ctx.mb, ctx.s, ctx.hq, ctx.hero.skin
    with mb.bound_to("head"):
        sc._crew_nose(ctx)
        for sign in (1, -1):
            sc._cr_ear(ctx, sign)
        if not hq:
            _lq_eyes(ctx, brow_z=0.070, eye_h=0.018, eye_z=0.028)
            sc._armada_mouth(ctx, ((-0.042, -0.102, -0.110), (0.0, -0.10, -0.108), (0.042, -0.102, -0.110)), "skin_dark")
            return
        mb.sphere(_at(ctx, 0.0, -0.108, -0.144), (0.064 * s, 0.046 * s, 0.034 * s), 7, 4, skin)
        for sign in (1, -1):
            mb.path(
                [_at(ctx, sign * 0.026, -0.194, 0.076), _at(ctx, sign * 0.076, -0.188, 0.080), _at(ctx, sign * 0.124, -0.166, 0.072)],
                [0.010 * s, 0.011 * s, 0.006 * s],
                4,
                "hair_brown",
            )
        # Calm, slight gentle closed mouth.
        sc._closed_lips(
            ctx,
            ((-0.044, -0.102, -0.110), (-0.018, -0.098, -0.114), (0.0, -0.099, -0.116), (0.018, -0.098, -0.114), (0.044, -0.102, -0.110)),
            ((-0.046, -0.106), (-0.016, -0.104), (0.016, -0.104), (0.046, -0.106)),
            "skin_dark",
        )
        # Light freckles across nose bridge and both cheeks (matching GirlOlder.jpeg).
        for x, z, r in (
            (-0.084, -0.022, 0.006), (-0.104, -0.016, 0.0055), (-0.068, -0.032, 0.0055),
            (0.084, -0.022, 0.006), (0.104, -0.016, 0.0055), (0.068, -0.032, 0.0055),
            (-0.018, -0.024, 0.005), (0.016, -0.026, 0.005),
        ):
            sc._crew_dot(ctx, x, z, r, "skin_dark")


def _hair_older(ctx):
    """Dark brown hair pulled back into a low ponytail behind her right neck (-X/+Y) with a slate-blue ribbon."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    half = [(0, 0.128), (36, 0.108), (72, 0.048), (105, -0.028), (140, -0.095), (180, -0.125)] if hq else [(0, 0.128), (56, 0.075), (108, -0.03), (150, -0.10), (180, -0.125)]
    sc._groom_scalp(ctx, sc._groom_mirror(half), lambda az, u: (0.020 if hq else 0.024) + 0.016 * min(1.0, 2.2 * u), "hair_brown")
    tones = ("hair_brown", "hair_brown", "hair_brown")
    locks = [
        # Soft side-swept bangs and delicate temple wisps.
        ([(-0.085, -0.145, 0.155, 0.022), (-0.038, -0.192, 0.128, 0.020), (0.018, -0.196, 0.102, 0.010)], 0, -1),
        ([(0.022, -0.152, 0.160, 0.024), (0.08, -0.182, 0.130, 0.020), (0.132, -0.162, 0.088, 0.010)], 0, 1),
        ([(-0.144, -0.118, 0.112, 0.014), (-0.168, -0.102, 0.025, 0.012), (-0.154, -0.095, -0.095, 0.006)], 0, -1),
        ([(0.144, -0.118, 0.112, 0.014), (0.168, -0.102, 0.025, 0.012), (0.154, -0.095, -0.095, 0.006)], 0, 1),
        # Low ponytail tucked behind her right ear/neck (-X/+Y, viewer's left) matching GirlOlder.jpeg.
        ([(-0.075, 0.155, -0.085, 0.044), (-0.145, 0.142, -0.145, 0.046), (-0.185, 0.115, -0.235, 0.030), (-0.175, 0.085, -0.285, 0.012)], 0, -1),
        ([(-0.045, 0.175, -0.080, 0.038), (-0.105, 0.178, -0.145, 0.036), (-0.138, 0.155, -0.230, 0.018)], 0, -1),
    ]
    with mb.bound_to("head"):
        use = locks if hq else (locks[0], locks[2], locks[3], locks[4])
        for run, streak, lit in use:
            sc._vane_lock(ctx, run, 5 if hq else 3, 0.014, streak, lit, 1.35, tones)
        # Slate-blue cloth ribbon tying the low ponytail behind her right neck (-X/+Y).
        knot = _at(ctx, -0.122, 0.145, -0.095)
        mb.sphere(knot, (0.052 * s, 0.046 * s, 0.030 * s), 6 if hq else 4, 4 if hq else 3, TRIM, smooth=False)
        for dx, dy, dz in ((-0.088, -0.042, -0.072), (-0.062, 0.042, -0.088)):
            mb.tube(knot, knot + Vector((dx, dy, dz)) * s, 0.017 * s, 0.009 * s, sides=4, color=TRIM)


def lowbell_girl_older(ctx):
    """Slate-blue collared button-up work shirt under a muted sage-green canvas bib apron with two wooden buttons,
    stitched apron patch on lower right (-X), rear waist ties, sage apron skirt, dark trousers, and ankle boots."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    _base(ctx)

    # Slate-blue collared work shirt torso.
    rows = [
        (0.172, 0.134, 1.045),
        (0.194, 0.150, 1.145),
        (0.208, 0.154, 1.225),
        (0.214, 0.144, 1.292),
        (0.190, 0.124, 1.338),
        (0.106, 0.098, 1.385),
    ]
    on = sc._armada_shell(ctx, "chest", rows if hq else [rows[0], rows[2], rows[3], rows[5]], SLATE)
    low = sc._armada_shell(ctx, "spine", [(0.168, 0.130, 0.89), (0.176, 0.136, 1.11)], SLATE)
    face = lambda az, z, lift=0.0: (on if z >= 1.09 else low)(az, z, lift)

    # Open folded shirt collar + tiny front wooden button.
    sc._armada_collar(ctx, (0.118, 1.345), (0.154, 1.425), 32, SLATE, TRIM, SLATE, 0.024, 10 if hq else 6)
    _button(ctx, "chest", *face(0, 1.275, 0.006), r=0.015, color="wood_mid")

    # Muted sage-green canvas bib apron across the front torso + parallel shoulder straps over both shoulders.
    with mb.bound_to("chest"):
        bib_rows = [(0.92, 34), (1.09, 32), (1.205, 30)]
        # Split cleanly between spine (lower) and chest (upper).
        for bone, zs in (("spine", ((0.92, 36), (1.095, 34))), ("chest", ((1.09, 34), (1.21, 32)))):
            rings = []
            cols = 7 if hq else 5
            for z, span in zs:
                outer = [face(-span + 2 * span * k / (cols - 1), z, 0.014)[0] for k in range(cols)]
                inner = [face(-span + 2 * span * k / (cols - 1), z, 0.002)[0] for k in range(cols)][::-1]
                rings.append(outer + inner)
            with mb.bound_to(bone):
                mb.loft(rings, SAGE, smooth=False, caps=(True, True))

        # Two vertical shoulder straps from upper bib corners over the shoulders down to waist back.
        for sign in (-1, 1):
            strap_pts = [
                face(sign * 27, 1.205, 0.015)[0],
                face(sign * 28, 1.295, 0.014)[0],
                face(sign * 34, 1.345, 0.015)[0],
                face(sign * 140, 1.335, 0.016)[0],
                face(sign * 150, 1.18, 0.016)[0],
                face(sign * 155, 0.96, 0.016)[0],
            ]
            first = len(mb.verts)
            mb.path(strap_pts if hq else (strap_pts[0], strap_pts[2], strap_pts[3], strap_pts[5]), [0.022 * s] * (6 if hq else 4), 4, SAGE)
            cs._rebind(mb, first, lambda q: "chest" if q.z > 1.092 * s else "spine")
            # Round wooden button fastening each strap to the upper bib corner.
            _button(ctx, "chest", *face(sign * 27, 1.195, 0.020), r=0.020, color="wood_mid")

        # Stitched patch on lower-right apron front (-X, bound to spine — never floats over swinging thighs!).
        if hq:
            with mb.bound_to("spine"):
                pp, pn = face(-22, 0.995, 0.018)
                with mb.xf(sc._scrap_facing(ctx, pp, pn)):
                    mb.box((0, 0, 0.004 * s), (0.068 * s, 0.072 * s, 0.012 * s), SHAWL)

    # Neat slate-blue work shirt sleeves and cuffs (4-sided tubes on LQ).
    for side in ("L", "R"):
        if hq:
            sc._scrap_cloth(ctx, f"upper_arm.{side}", [(0.046, -0.045), (0.068, -0.012), (0.070, 0.055), (0.062, 0.145), (0.054, 0.258)], SLATE, sides=8)
            sc._scrap_cloth(ctx, f"lower_arm.{side}", [(0.052, -0.015), (0.054, 0.10), (0.056, 0.165), (0.060, 0.175), (0.050, 0.212)], lambda i, _j: TRIM if i >= 3 else SLATE, sides=8)
        else:
            a, b = (Vector(q) for q in ctx.joints[f"upper_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"upper_arm.{side}"):
                mb.tube(a - way * 0.02, b + way * 0.01, 0.068 * s, 0.058 * s, sides=4, color=SLATE)
            a, b = (Vector(q) for q in ctx.joints[f"lower_arm.{side}"])
            way = (b - a).normalized() * s
            with mb.bound_to(f"lower_arm.{side}"):
                mb.tube(a - way * 0.01, a + way * 0.165, 0.058 * s, 0.052 * s, sides=4, color=SLATE)
                mb.tube(a + way * 0.16, a + way * 0.212, 0.060 * s, 0.052 * s, sides=4, color=TRIM)

    # Sage apron waist band/belt, rear knotted bow ties, and apron skirt over dark trousers.
    sc._crew_belt(ctx, 0.184, 0.148, 0.150, 0.892, 0.942, SAGE)
    with mb.bound_to("hips"):
        # Rear apron bow knot & short ties only.
        knot = Vector((0, 0.162, 0.916)) * s
        mb.sphere(knot, (0.036 * s, 0.024 * s, 0.026 * s), 6 if hq else 4, 4 if hq else 3, SAGE, smooth=False)
        for sx in (-1, 1):
            mb.tube(knot, knot + Vector((sx * 0.048, 0.025, -0.095)) * s, 0.014 * s, 0.008 * s, sides=4, color=SAGE)

    n = 15 if hq else 8
    skirt = (
        (0.178, 0.142, 0.146, 0.92, False),
        (0.208, 0.168, 0.174, 0.76, True),
        (0.228, 0.188, 0.194, 0.56, True),
        (0.230, 0.190, 0.196, 0.52, True),
    )
    sc._crew_skirt(ctx, skirt if hq else (skirt[0], skirt[2], skirt[3]), 0, n, SAGE, TRIM, 0.016 if hq else 0.024, 0)
    _boot_cuffs(ctx, r_bot=0.068, r_top=0.060)

    with sc._head_stretch(ctx):
        _face_older(ctx)
        _hair_older(ctx)


# ---- The lists catalog.py reads ----------------------------------------------------------------------

FEATURES = {
    "lowbell_girl_young": lowbell_girl_young,
    "lowbell_girl_older": lowbell_girl_older,
}
_BASE = dict(
    skin="skin_light",
    hair="hair_brown",
    brow_color="hair_brown",
    brow=0,
    iris="eye_dark",
    mouth=False,
    lq_iris=False,
    glove=None,
    legs=TROUSERS,
    boots=BOOTS,
    belt=BOOTS,
)
CAST = {
    "GirlYoung": Hero(
        **_BASE,
        scale=0.65,
        width=0.88,
        girth=0.86,
        arm_bulk=0.88,
        leg_bulk=0.90,
        head_shape=(1.08, 1.06, 1.04),
        brow_weight=0.72,
        eye_scale=1.12,
        nose=0.78,
        top=CREAM,
        sleeve=SLATE,
        forearm=SLATE,
        features=[("lowbell_girl_young",)],
    ),
    "GirlOlder": Hero(
        **_BASE,
        scale=0.86,
        width=0.86,
        girth=0.84,
        arm_bulk=0.86,
        leg_bulk=0.90,
        head_shape=(0.98, 0.99, 1.0),
        brow_weight=0.70,
        eye_scale=1.06,
        nose=0.84,
        top=SLATE,
        sleeve=SLATE,
        forearm=SLATE,
        features=[("lowbell_girl_older",)],
    ),
}
FACTIONS = {"SK_GirlYoung": "Lowbell", "SK_GirlOlder": "Lowbell"}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
