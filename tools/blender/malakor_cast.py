"""Priority 1 characters and held weapon for Malakor's campaign, "Open the Floor".

Same 22-bone skeleton and clips as the rest of the cast, through story_characters.Hero.
Registered from catalog.py alongside sable_cast.py.
"""
import math

from mathutils import Vector

import story_characters as sc
from story_characters import Hero, _at, _body_ring


def _q(hq, high, low):
    return high if hq else low


def _shell_tunic(ctx, bone, rows, color):
    sides = ctx.q["torso"]
    with ctx.mb.bound_to(bone):
        ctx.mb.loft([_body_ring(ctx, rx, ry, z, sides) for rx, ry, z in rows], color, smooth=ctx.hq)


def _close_hair(ctx, color):
    """Short close-cropped hair hugging the skull."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.025, 0.048), (0.208 * s, 0.212 * s, 0.194 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)


def _swept_hair(ctx, color):
    """Combed-back sleek hair with a slightly swept crown."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.045, 0.052), (0.206 * s, 0.218 * s, 0.198 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)
        mb.plate([
            _at(ctx, -0.14, -0.06, 0.17),
            _at(ctx, 0.14, -0.06, 0.17),
            _at(ctx, 0.16, 0.14, 0.14),
            _at(ctx, -0.16, 0.14, 0.14),
        ], 0.045 * s, color)


# ---- Malakor Inmate (Chainbreaker) -----------------------------------------------------------------

def malakor_inmate(ctx):
    """Towering unhelmed Inmate 404: torn slate canvas tunic, thick riveted black-iron neck
    collar with snapped chain links, heavy rusted anchor chain draped over right shoulder (-X),
    iron wrist shackles, burn scar on left cheek (+X). No helm, no mask."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.265, 0.185, 1.05), (0.315, 0.205, 1.29), (0.165, 0.125, 1.38)], "canvas_dark")
    _shell_tunic(ctx, "spine", [(0.245, 0.175, 0.90), (0.268, 0.185, 1.09)], "canvas_dark")

    with mb.bound_to("chest"):
        # Open torn V-neck showing scarred chest skin.
        mb.plate([
            (-0.08 * s, -0.20 * g * s, 1.36 * s),
            (0.08 * s, -0.20 * g * s, 1.36 * s),
            (0.0, -0.195 * g * s, 1.18 * s),
        ], 0.024 * s, "skin_light")

        # Thick riveted black-iron prisoner's neck collar.
        collar_sides = _q(hq, 10, 6)
        mb.lathe([
            (0.16 * s, 1.335 * s),
            (0.192 * s, 1.345 * s),
            (0.192 * s, 1.41 * s),
            (0.16 * s, 1.418 * s),
        ], collar_sides, "iron", smooth=False, caps=(True, True))
        if hq:
            for k in range(6):
                a = 2 * math.pi * k / 6
                mb.sphere((0.198 * s * math.cos(a), 0.198 * s * math.sin(a), 1.377 * s), 0.015 * s, 4, 3, "iron_light", smooth=False)

        # Snapped chain stub hanging down the front of the collar.
        for dz in (1.31, 1.255, 1.20):
            mb.sphere((0.0, -0.215 * g * s, dz * s), (0.022 * s, 0.014 * s, 0.03 * s), 5, 3, "iron", smooth=False)

        # Heavy rusted anchor chain draped across right shoulder (-X) to chest.
        chain_pts = [
            Vector(((-0.26 + 0.14 * k / 5) * w * s, (-0.19 - 0.04 * math.sin(math.pi * k / 5)) * g * s, (1.36 - 0.25 * k / 5) * s))
            for k in range(6)
        ]
        mb.path(chain_pts, [0.028 * s] * 6, _q(hq, 6, 4), "rust")
        # Broken shackle hanging at the end of the chest chain.
        sh = chain_pts[-1] + Vector((0, 0, -0.055 * s))
        mb.sphere(sh, (0.05 * s, 0.026 * s, 0.055 * s), 6, 4, "iron", smooth=False)

    # Torn tunic skirt hem.
    with mb.bound_to("hips"):
        arc = _q(hq, 8, 5)
        rings = [
            _body_ring(ctx, 0.255, 0.185, 0.94, arc),
            _body_ring(ctx, 0.285, 0.208, 0.72, arc),
        ]
        mb.loft(rings, lambda i, j: "cloth_black" if (i == 1 and j % 2 == 0) else "canvas_dark", smooth=hq)

    # Heavy iron wrist shackles on both forearms.
    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.tube(head.lerp(tail, 0.72), head.lerp(tail, 0.93), 0.088 * s, 0.084 * s, sides=_q(hq, 8, 5), color="iron")
            if hq:
                mb.tube(head.lerp(tail, 0.76), head.lerp(tail, 0.89), 0.094 * s, 0.092 * s, sides=6, color="rust")

    # Subtle furnace-grate burn scar strip along left cheek (+X).
    with mb.bound_to("head"):
        mb.plate([
            _at(ctx, 0.065, -0.172, -0.005),
            _at(ctx, 0.125, -0.15, 0.015),
            _at(ctx, 0.11, -0.152, -0.085),
            _at(ctx, 0.055, -0.17, -0.075),
        ], 0.012 * s, "rust")

    _close_hair(ctx, "hair_black")
    sc._boot_cuffs(ctx, "iron", flare=1.08)


# ---- Warden Varek (Former Master of Tartarus) ------------------------------------------------------

def warden_varek(ctx):
    """Lean, smug former Warden: dark iron-grey & crimson fur-collared greatcoat,
    tarnished brass epaulettes, red sash with brass keyring on left chest (+X),
    brass monocle over right eye (-X), combed-back silver hair and goatee."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "iron", inner="velvet", tail_len=0.38)
    sc.high_collar(ctx, "cloth_black")

    with mb.bound_to("chest"):
        # Charcoal fur collar trim.
        mb.lathe([(0.155 * s, 1.32 * s), (0.215 * s, 1.39 * s), (0.18 * s, 1.44 * s)], _q(hq, 8, 5), "canvas_dark", smooth=False)
        # Brass gorget plate beneath the chin.
        mb.plate([
            (-0.11 * w * s, -0.185 * g * s, 1.36 * s),
            (0.11 * w * s, -0.185 * g * s, 1.36 * s),
            (0.08 * w * s, -0.205 * g * s, 1.24 * s),
            (-0.08 * w * s, -0.205 * g * s, 1.24 * s),
        ], 0.02 * s, "brass")
        # Red diagonal sash from right shoulder (-X) to left hip (+X).
        sash_pts = [
            Vector(((-0.22 + 0.44 * k / 4) * w * s, -0.205 * g * s, (1.32 - 0.34 * k / 4) * s))
            for k in range(5)
        ]
        mb.path(sash_pts, [0.036 * s] * 5, 4, "gem_red")
        # Heavy brass keyring pinned onto the sash at left chest (+X).
        kp = (0.14 * w * s, -0.23 * g * s, 1.12 * s)
        mb.sphere(kp, (0.042 * s, 0.015 * s, 0.042 * s), 6, 4, "gold", smooth=False)
        for dx in (-0.025, 0.0, 0.025):
            mb.tube((kp[0] + dx * s, kp[1], kp[2] - 0.035 * s), (kp[0] + dx * s, kp[1], kp[2] - 0.11 * s), 0.008 * s, 0.006 * s, sides=4, color="gold")
        # Tarnished brass epaulettes.
        for sign in (-1, 1):
            mb.box((sign * 0.27 * w * s, 0.0, 1.34 * s), (0.12 * s, 0.17 * s, 0.038 * s), "brass")

    # Brass monocle over right eye (-X).
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, -0.068, -0.185, 0.015), (0.042 * s, 0.012 * s, 0.042 * s), 6, 4, "gold", smooth=False)
        mb.sphere(_at(ctx, -0.068, -0.19, 0.015), (0.028 * s, 0.01 * s, 0.028 * s), 6, 3, "glass", smooth=False)

    sc.goatee(ctx)
    _swept_hair(ctx, "hair_gray")
    sc._boot_cuffs(ctx, "cloth_black", flare=1.08)


# ---- Inmate Bram (Tier Four Cellmate) --------------------------------------------------------------

def inmate_bram(ctx):
    """Wiry, nervous Tier Four cellmate in an oversized patched tan-grey wool coat,
    frayed dark scarf, thin rusted chain collar, and messy frost-dusted brown hair."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.25, 0.175, 1.05), (0.295, 0.195, 1.27), (0.155, 0.12, 1.37)], "canvas")
    _shell_tunic(ctx, "spine", [(0.23, 0.165, 0.90), (0.252, 0.175, 1.09)], "canvas")

    with mb.bound_to("chest"):
        # Patched wool squares on coat front.
        mb.box((-0.11 * w * s, -0.192 * g * s, 1.18 * s), (0.075 * s, 0.018 * s, 0.08 * s), "leather")
        mb.box((0.12 * w * s, -0.188 * g * s, 1.08 * s), (0.065 * s, 0.018 * s, 0.07 * s), "canvas_dark")
        # Thin rusted collar peeking below scarf.
        mb.lathe([(0.13 * s, 1.31 * s), (0.152 * s, 1.335 * s)], _q(hq, 8, 5), "iron", smooth=False)

    sc.scarf(ctx, "cloth_black")

    # Oversized wool coat hem.
    with mb.bound_to("hips"):
        arc = _q(hq, 8, 5)
        mb.loft([
            _body_ring(ctx, 0.24, 0.175, 0.94, arc),
            _body_ring(ctx, 0.28, 0.205, 0.68, arc),
        ], "canvas", smooth=hq)

    # Messy chestnut hair with pale frost tufts.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.025, 0.045), (0.214 * s, 0.216 * s, 0.202 * s), _q(hq, 10, 6), _q(hq, 6, 4), "hair_brown", smooth=hq)
        mb.plate([
            _at(ctx, -0.14, -0.09, 0.15),
            _at(ctx, 0.14, -0.09, 0.15),
            _at(ctx, 0.11, -0.155, 0.08),
            _at(ctx, -0.12, -0.15, 0.075),
        ], 0.026 * s, "hair_brown")
        if hq:
            mb.sphere(_at(ctx, 0.08, -0.02, 0.175), (0.05 * s, 0.04 * s, 0.025 * s), 5, 3, "cloth_white", smooth=False)
            mb.sphere(_at(ctx, -0.09, 0.04, 0.17), (0.045 * s, 0.04 * s, 0.022 * s), 5, 3, "cloth_white", smooth=False)

    sc._boot_cuffs(ctx, "leather_dark", flare=1.06)


# ---- Captain Drell (Defiant Convict Pirate) --------------------------------------------------------

def captain_drell(ctx):
    """Broad, fierce Scrap-Winds pirate breakout leader: torn rust-brown leather vest
    over grey convict shirt, snapped wrist-chain on left arm (+X), jagged shoulder pauldron
    on left shoulder (+X), tangled dark beard, and rust-red headband."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.26, 0.18, 1.05), (0.31, 0.20, 1.28), (0.16, 0.12, 1.38)], "leather_dark")
    _shell_tunic(ctx, "spine", [(0.24, 0.17, 0.90), (0.262, 0.18, 1.09)], "leather_dark")

    with mb.bound_to("chest"):
        # Torn grey convict shirt showing beneath open leather vest.
        mb.plate([
            (-0.10 * w * s, -0.195 * g * s, 1.36 * s),
            (0.10 * w * s, -0.195 * g * s, 1.36 * s),
            (0.08 * w * s, -0.195 * g * s, 1.06 * s),
            (-0.08 * w * s, -0.195 * g * s, 1.06 * s),
        ], 0.022 * s, "canvas_dark")
        # Jagged leather shoulder guard on left shoulder (+X).
        mb.sphere((0.29 * w * s, 0.0, 1.33 * s), (0.115 * s, 0.125 * s, 0.08 * s), _q(hq, 7, 5), 4, "leather", smooth=False)
        mb.plate([
            (0.28 * w * s, -0.10 * s, 1.31 * s),
            (0.39 * w * s, 0.0, 1.26 * s),
            (0.28 * w * s, 0.10 * s, 1.31 * s),
        ], 0.025 * s, "iron")

    # Snapped iron wrist-chain on left forearm (+X).
    head, tail = (Vector(p) for p in ctx.joints["lower_arm.L"])
    with mb.bound_to("lower_arm.L"):
        mb.tube(head.lerp(tail, 0.72), head.lerp(tail, 0.9), 0.084 * s, 0.08 * s, sides=_q(hq, 7, 4), color="iron")
        mb.sphere(head.lerp(tail, 0.85) + Vector((0.065 * s, 0, -0.05 * s)), 0.022 * s, 5, 3, "iron", smooth=False)

    sc.beard_full(ctx, length=0.30)
    _close_hair(ctx, "hair_black")
    # Torn rust-red headband positioned on the head (using _at).
    with mb.bound_to("head"):
        hb_sides = _q(hq, 10, 6)
        hb_pts = [
            _at(ctx, 0.214 * math.cos(2 * math.pi * k / hb_sides), 0.214 * math.sin(2 * math.pi * k / hb_sides), 0.088)
            for k in range(hb_sides + 1)
        ]
        mb.path(hb_pts, [0.024 * s] * len(hb_pts), 4, "gem_red")
        mb.plate([
            _at(ctx, 0.16, 0.14, 0.09),
            _at(ctx, 0.22, 0.20, 0.06),
            _at(ctx, 0.19, 0.22, -0.02),
            _at(ctx, 0.13, 0.16, 0.02),
        ], 0.016 * s, "gem_red")

    sc._boot_cuffs(ctx, "leather_dark", flare=1.09)


# ---- Magistrate Voss (Chief Magistrate of the Stratum) ---------------------------------------------

def magistrate_voss(ctx):
    """Aristocratic Stratum official: obsidian-black velvet judicial robes trimmed in gold,
    dramatic towering gilded fan-collar, gold-and-crimson chain of office with fractured sun
    medallion, and high sculpted ivory-white chignon with twin gold hairpins."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "cloth_black", inner="cloth_white", tail_len=0.44)

    with mb.bound_to("chest"):
        # Dramatic towering gilded fan-collar framing her head.
        collar_pts = [
            (-0.18 * w * s, 0.02 * s, 1.34 * s),
            (-0.28 * w * s, 0.08 * s, 1.56 * s),
            (-0.14 * w * s, 0.16 * s, 1.66 * s),
            (0.14 * w * s, 0.16 * s, 1.66 * s),
            (0.28 * w * s, 0.08 * s, 1.56 * s),
            (0.18 * w * s, 0.02 * s, 1.34 * s),
        ]
        mb.plate(collar_pts, 0.028 * s, "gold")
        if hq:
            mb.plate([(p[0] * 0.85, p[1] - 0.012 * s, p[2] - 0.02 * s) for p in collar_pts], 0.018 * s, "cloth_black")
        # Gold-and-crimson chain of office with sun-crest medallion at sternum.
        chain = [
            Vector(((-0.18 + 0.36 * k / 6) * w * s, (-0.19 - 0.03 * math.sin(math.pi * k / 6)) * g * s, (1.33 - 0.13 * math.sin(math.pi * k / 6)) * s))
            for k in range(7)
        ]
        mb.path(chain, [0.018 * s] * 7, 4, "gold")
        for k in (1, 3, 5):
            mb.sphere(chain[k], 0.022 * s, 5, 3, "gem_red", smooth=False)
        mb.sphere((0.0, -0.228 * g * s, 1.18 * s), (0.048 * s, 0.018 * s, 0.048 * s), _q(hq, 8, 5), 4, "gold", smooth=False)

    # High sculpted ivory-white chignon + twin gold hairpins.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.03, 0.048), (0.208 * s, 0.212 * s, 0.196 * s), _q(hq, 10, 6), _q(hq, 6, 4), "hair_white", smooth=hq)
        mb.sphere(_at(ctx, 0, 0.145, 0.175), (0.115 * s, 0.105 * s, 0.11 * s), _q(hq, 8, 5), 4, "hair_white", smooth=hq)
        for sign in (-1, 1):
            mb.tube(_at(ctx, sign * 0.04, 0.12, 0.14), _at(ctx, sign * 0.16, 0.20, 0.28), 0.008 * s, 0.005 * s, sides=4, color="gold")
            mb.sphere(_at(ctx, sign * 0.16, 0.20, 0.28), 0.016 * s, 4, 3, "gold", smooth=False)

    sc._boot_cuffs(ctx, "cloth_black", flare=1.06)


# ---- Held Weapon: Shackle Flail --------------------------------------------------------------------

def shackle_flail(mb, hq):
    """Heavy iron prison manacle welded onto anchor chain — prototype of SM_Prop_WardenFlail."""
    sides = _q(hq, 8, 5)
    # Leather-wrapped iron handle.
    mb.tube((0, 0, 0.0), (0, 0, 0.04), 0.03, 0.034, sides=sides, color="iron")
    mb.tube((0, 0, 0.04), (0, 0, 0.36), 0.028, 0.026, sides=sides, color="leather_dark")
    # Heavy iron wrist collar guard.
    mb.tube((0, 0, 0.36), (0, 0, 0.42), 0.052, 0.048, sides=sides, color="iron")
    # Short linked anchor chain rising up to the shackle weight.
    for idx, z in enumerate((0.46, 0.55, 0.64)):
        r = (0.034, 0.018, 0.048) if idx % 2 == 0 else (0.018, 0.034, 0.048)
        mb.sphere((0, 0, z), r, 6, 4, "rust" if idx == 1 else "iron", smooth=False)
    # Heavy spiked iron prison-shackle head.
    head_z = 0.78
    mb.sphere((0, 0, head_z), (0.115, 0.115, 0.11), _q(hq, 9, 6), _q(hq, 6, 4), "iron", smooth=False)
    spike_dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)] if hq else [(1, 0, 0), (-1, 0, 0), (0, 0, 1)]
    for dx, dy, dz in spike_dirs:
        p0 = (dx * 0.095, dy * 0.095, head_z + dz * 0.095)
        p1 = (dx * 0.175, dy * 0.175, head_z + dz * 0.175)
        mb.tube(p0, p1, 0.026, 0.004, sides=4, color="iron_light")
    mb.socket("grip", (0, 0, 0.18))
    mb.socket("trail_tip", (0, 0, 0.94))


# ---- Registration tables read by catalog.py --------------------------------------------------------

FEATURES = {
    "malakor_inmate": malakor_inmate,
    "warden_varek": warden_varek,
    "inmate_bram": inmate_bram,
    "captain_drell": captain_drell,
    "magistrate_voss": magistrate_voss,
}

CAST = {
    "MalakorInmate": Hero(
        mouth=True, skin="skin_light", hair="hair_black", top="canvas_dark", legs="cloth_black",
        boots="iron", belt="iron", sleeve="canvas_dark", forearm="skin_light", glove="skin_light",
        scale=1.10, width=1.12, girth=1.08, arm_bulk=1.18, leg_bulk=1.12, brow=1, iris="amber",
        features=[("malakor_inmate",)],
    ),
    "WardenVarek": Hero(
        mouth=True, skin="skin_light", hair="hair_gray", top="iron", legs="cloth_black",
        boots="cloth_black", belt="gem_red", sleeve="iron", forearm="iron", glove="cloth_black",
        scale=1.04, width=0.88, girth=0.84, arm_bulk=0.88, leg_bulk=0.92, brow=1, iris="eye_dark",
        features=[("warden_varek",)],
    ),
    "InmateBram": Hero(
        mouth=True, skin="skin_light", hair="hair_brown", top="canvas", legs="canvas_dark",
        boots="leather_dark", belt="rope", sleeve="canvas", forearm="skin_light", glove="leather_dark",
        scale=0.96, width=0.80, girth=0.78, arm_bulk=0.82, leg_bulk=0.86, brow=-1, iris="amber",
        features=[("inmate_bram",)],
    ),
    "CaptainDrell": Hero(
        mouth=True, skin="skin_mid", hair="hair_black", top="leather_dark", legs="canvas_dark",
        boots="leather_dark", belt="leather", sleeve="canvas_dark", forearm="skin_mid", glove="skin_mid",
        scale=1.05, width=1.02, girth=0.98, arm_bulk=1.08, leg_bulk=1.02, brow=2, iris="eye_dark",
        features=[("captain_drell",)],
    ),
    "MagistrateVoss": Hero(
        mouth=True, skin="skin_light", hair="hair_white", top="cloth_black", legs="cloth_black",
        boots="cloth_black", belt="gold", sleeve="cloth_black", forearm="cloth_black", glove="cloth_white",
        scale=1.00, width=0.82, girth=0.80, arm_bulk=0.84, leg_bulk=0.86, brow=1, iris="gem_blue",
        features=[("magistrate_voss",)],
    ),
}

PROPS = {
    "SM_Prop_ShackleFlail": shackle_flail,
}

FACTIONS = {
    "SK_MalakorInmate": "Warden",
    "SK_WardenVarek": "Warden",
    "SK_InmateBram": "Scrap",
    "SK_CaptainDrell": "Scrap",
    "SK_MagistrateVoss": "Obsidian",
    "SM_Prop_ShackleFlail": "Warden",
}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
