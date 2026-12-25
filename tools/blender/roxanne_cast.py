"""Characters and held weapon for Roxanne's campaign, "Full Burn".

Same 22-bone skeleton and clips as the rest of the cast, through story_characters.Hero.
Registered from catalog.py alongside cassian_cast.py.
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


def _undercut_racer(ctx):
    """Roxanne's signature multi-toned undercut: shaved dark sides, swept white-and-black crown dipped in oil-cyan."""
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        # Close-shaved undercut base.
        mb.sphere(_at(ctx, 0, 0.025, 0.04), (0.204 * s, 0.208 * s, 0.192 * s), _q(hq, 10, 6), _q(hq, 6, 4), "hair_black", smooth=hq)
        # Swept-back two-tone crest (white half left, black/oil-tipped right).
        mb.plate([
            _at(ctx, -0.14, -0.10, 0.17),
            _at(ctx, 0.02, -0.12, 0.19),
            _at(ctx, 0.04, 0.17, 0.16),
            _at(ctx, -0.15, 0.14, 0.13),
        ], 0.052 * s, "hair_white")
        mb.plate([
            _at(ctx, 0.01, -0.11, 0.18),
            _at(ctx, 0.15, -0.07, 0.15),
            _at(ctx, 0.16, 0.16, 0.12),
            _at(ctx, 0.02, 0.17, 0.16),
        ], 0.048 * s, "hair_black")
        # Oil-dipped sweeping forelock tip.
        mb.plate([
            _at(ctx, -0.13, -0.12, 0.16),
            _at(ctx, -0.02, -0.15, 0.15),
            _at(ctx, -0.06, -0.17, 0.07),
            _at(ctx, -0.14, -0.14, 0.08),
        ], 0.026 * s, "gem_blue")


def _tousled_hair(ctx, color):
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.022, 0.048), (0.212 * s, 0.216 * s, 0.198 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)
        mb.plate([
            _at(ctx, -0.14, -0.09, 0.15),
            _at(ctx, 0.14, -0.09, 0.15),
            _at(ctx, 0.10, -0.155, 0.08),
            _at(ctx, -0.11, -0.15, 0.075),
        ], 0.028 * s, color)


def _swept_aristocrat_hair(ctx, color):
    mb, s, hq = ctx.mb, ctx.s, ctx.hq
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0, 0.044, 0.052), (0.206 * s, 0.220 * s, 0.198 * s), _q(hq, 10, 6), _q(hq, 6, 4), color, smooth=hq)
        mb.plate([
            _at(ctx, -0.13, -0.06, 0.17),
            _at(ctx, 0.13, -0.06, 0.17),
            _at(ctx, 0.15, 0.16, 0.13),
            _at(ctx, -0.15, 0.16, 0.13),
        ], 0.044 * s, color)


# ---- Roxanne Racer (Cloud-Ring Runner, Level 1) ---------------------------------------------------

def roxanne_racer(ctx):
    """Younger Roxanne in her Cloud-Ring racing leathers: cropped dark-brown aviator jacket,
    cream-and-blue merchant cooperative sash, brass flight goggles pushed up onto her brow,
    multi-toned undercut, brass wrist guards, and sturdy flight boots."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.short_jacket(ctx, "leather_dark", inner="brass")
    sc.sash(ctx, "cloth_blue")
    sc.goggles_up(ctx, "amber")

    # Merchant-guild collar kerchief and brass belt buckle.
    with mb.bound_to("chest"):
        mb.plate([
            (-0.08 * w * s, -0.195 * g * s, 1.35 * s),
            (0.08 * w * s, -0.195 * g * s, 1.35 * s),
            (0.0, -0.20 * g * s, 1.18 * s),
        ], 0.024 * s, "canvas")
        # Racing shoulder pad on right shoulder (-X).
        mb.sphere((-0.24 * w * s, -0.02 * g * s, 1.31 * s), (0.11 * s, 0.10 * s, 0.085 * s), _q(hq, 8, 5), 4, "brass", smooth=False)

    # Brass forearm bracers for bracing a dockyard pike.
    for side in ("L", "R"):
        bone = f"lower_arm.{side}"
        head, tail = (Vector(p) for p in ctx.joints[bone])
        with mb.bound_to(bone):
            mb.tube(head.lerp(tail, 0.28), head.lerp(tail, 0.90), 0.072 * s, 0.062 * s, sides=_q(hq, 8, 5), color="brass")

    _undercut_racer(ctx)
    sc._boot_cuffs(ctx, "leather", flare=1.10)


# ---- Toma Reed (Cousin & Engine-Trimmer) ----------------------------------------------------------

def toma_trimmer(ctx):
    """Roxanne's younger cousin and engine-trimmer: oil-smudged cream work-shirt,
    heavy leather pit-apron, tool harness with brass manifold pressure gauge on chest,
    goggles around neck, tousled brown hair."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    _shell_tunic(ctx, "chest", [(0.25, 0.18, 1.05), (0.295, 0.198, 1.28), (0.155, 0.12, 1.38)], "canvas")
    _shell_tunic(ctx, "spine", [(0.235, 0.17, 0.90), (0.255, 0.18, 1.09)], "canvas")
    sc.tool_harness(ctx)

    # Leather pit-apron front flap & manifold gauge dial on chest.
    with mb.bound_to("hips"):
        mb.plate([
            (-0.18 * w * s, -0.205 * g * s, 0.96 * s),
            (0.18 * w * s, -0.205 * g * s, 0.96 * s),
            (0.20 * w * s, -0.21 * g * s, 0.62 * s),
            (-0.20 * w * s, -0.21 * g * s, 0.62 * s),
        ], 0.024 * s, "leather_dark")
    with mb.bound_to("chest"):
        mb.sphere((0.12 * w * s, -0.215 * g * s, 1.20 * s), (0.055 * s, 0.026 * s, 0.055 * s), _q(hq, 8, 5), 4, "brass", smooth=False)
        mb.sphere((0.12 * w * s, -0.228 * g * s, 1.20 * s), (0.036 * s, 0.015 * s, 0.036 * s), 6, 3, "amber", smooth=False)

    _tousled_hair(ctx, "hair_brown")
    sc._boot_cuffs(ctx, "leather_dark", flare=1.05)


# ---- Captain Garrow (Syndicate Cloud-Ring Champion) -----------------------------------------------

def captain_garrow(ctx):
    """Lady Thrace's gilded Cloud-Ring champion: tailored obsidian-and-gold racing long-coat,
    crimson cravat, brass aviator epaulettes, tinted monocle-visor over right eye (-X),
    swept blond-grey hair."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "cloth_black", inner="gold", tail_len=0.38)
    sc.high_collar(ctx, "cloth_black")

    with mb.bound_to("chest"):
        # Crimson racing cravat and gold lapel stripes.
        mb.plate([
            (-0.07 * w * s, -0.205 * g * s, 1.36 * s),
            (0.07 * w * s, -0.205 * g * s, 1.36 * s),
            (0.0, -0.21 * g * s, 1.15 * s),
        ], 0.025 * s, "gem_red")
        for sx in (-1, 1):
            mb.box((sx * 0.25 * w * s, 0.0, 1.33 * s), (0.14 * s, 0.13 * s, 0.045 * s), "gold")

    # Tinted monocle-visor on right eye (-X).
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, -0.068, -0.19, 0.015), (0.052 * s, 0.022 * s, 0.046 * s), _q(hq, 8, 5), 4, "gold", smooth=False)
        mb.sphere(_at(ctx, -0.068, -0.202, 0.015), (0.036 * s, 0.015 * s, 0.032 * s), 6, 3, "amber", smooth=False)

    _swept_aristocrat_hair(ctx, "hair_blond")
    sc._boot_cuffs(ctx, "cloth_black", flare=1.12)


# ---- Master Harlan (Roxanne's Father, Grain-Barge Captain) ----------------------------------------

def master_harlan(ctx):
    """Weathered freight-guild captain: heavy wool merchant coat, faded blue-and-gold
    grain cooperative sash, salt-and-pepper beard, warm wool scarf, flat guild cap."""
    mb, s, w, g, hq = ctx.mb, ctx.s, ctx.w, ctx.g, ctx.hq

    sc.long_coat(ctx, "cloth_brown", inner="canvas", tail_len=0.34)
    sc.sash(ctx, "cloth_blue")
    sc.scarf(ctx, "gold_dark")

    # Salt-and-pepper beard and flat dockside cap.
    with mb.bound_to("head"):
        mb.sphere(_at(ctx, 0.0, -0.14, -0.09), (0.145 * s, 0.11 * s, 0.125 * s), _q(hq, 8, 5), 4, "hair_gray", smooth=False)
        mb.sphere(_at(ctx, 0.0, 0.02, 0.12), (0.225 * s, 0.235 * s, 0.105 * s), _q(hq, 10, 6), 4, "navy", smooth=False)
        mb.plate([
            _at(ctx, -0.15, -0.14, 0.11),
            _at(ctx, 0.15, -0.14, 0.11),
            _at(ctx, 0.11, -0.26, 0.09),
            _at(ctx, -0.11, -0.26, 0.09),
        ], 0.022 * s, "leather_dark")

    sc._boot_cuffs(ctx, "leather_dark", flare=1.06)


# ---- Held Weapon: SM_Prop_DockPike ----------------------------------------------------------------

def dock_pike(mb, hq):
    """Roxanne's early dockyard boathook-lance: ash shaft, leather wrap, brass collar,
    steel spear point with curved cargo-hook spur and weighted butt-spike."""
    sides = _q(hq, 8, 5)
    # Long ash shaft with lower butt-spike.
    mb.tube((0.0, 0.0, -0.52), (0.0, 0.0, -0.36), 0.010, 0.028, sides=sides, color="iron")
    mb.tube((0.0, 0.0, -0.36), (0.0, 0.0, 1.18), 0.028, 0.026, sides=sides, color="wood_mid")
    # Leather grip wrap & brass collar guard.
    mb.tube((0.0, 0.0, -0.08), (0.0, 0.0, 0.28), 0.033, 0.033, sides=sides, color="leather_dark")
    mb.tube((0.0, 0.0, 1.12), (0.0, 0.0, 1.24), 0.044, 0.038, sides=sides, color="brass")
    # Steel spearhead.
    mb.tube((0.0, 0.0, 1.24), (0.0, 0.0, 1.66), 0.042, 0.005, sides=4, color="iron_light")
    # Curved boathook spur projecting forward (-Y).
    hook_pts = [
        (0.0, -0.02, 1.22),
        (0.0, -0.14, 1.28),
        (0.0, -0.20, 1.22),
        (0.0, -0.16, 1.14),
    ]
    mb.path(hook_pts, [0.020, 0.018, 0.014, 0.008], 4, "iron")
    # Tied blue merchant ribbon fluttering below collar.
    mb.plate([(0.0, 0.03, 1.14), (0.0, 0.06, 1.14), (0.0, 0.16, 0.88), (0.0, 0.10, 0.86)], 0.014, "cloth_blue")
    mb.socket("grip", (0.0, 0.0, 0.10))
    mb.socket("trail_tip", (0.0, 0.0, 1.66))


# ---- Registration tables read by catalog.py -------------------------------------------------------

FEATURES = {
    "roxanne_racer": roxanne_racer,
    "toma_trimmer": toma_trimmer,
    "captain_garrow": captain_garrow,
    "master_harlan": master_harlan,
}

CAST = {
    "RoxanneRacer": Hero(
        mouth=True, skin="skin_light", hair="hair_black", top="leather_dark", legs="canvas_dark",
        boots="leather", belt="cloth_blue", sleeve="leather_dark", forearm="brass", glove="leather_dark",
        scale=0.97, width=0.86, girth=0.84, arm_bulk=0.88, leg_bulk=0.90, brow=1, iris="gem_blue",
        features=[("roxanne_racer",)],
    ),
    "Toma": Hero(
        mouth=True, skin="skin_light", hair="hair_brown", top="canvas", legs="canvas_dark",
        boots="leather_dark", belt="leather_dark", sleeve="canvas", forearm="skin_light", glove="leather_dark",
        scale=0.91, width=0.86, girth=0.84, arm_bulk=0.88, leg_bulk=0.88, brow=0, iris="amber",
        features=[("toma_trimmer",)],
    ),
    "CaptainGarrow": Hero(
        mouth=True, skin="skin_light", hair="hair_blond", top="cloth_black", legs="cloth_black",
        boots="cloth_black", belt="gold", sleeve="cloth_black", forearm="cloth_black", glove="leather_dark",
        scale=1.03, width=0.94, girth=0.90, arm_bulk=0.94, leg_bulk=0.94, brow=1, iris="amber",
        features=[("captain_garrow",)],
    ),
    "MasterHarlan": Hero(
        mouth=True, skin="skin_mid", hair="hair_gray", top="cloth_brown", legs="canvas_dark",
        boots="leather_dark", belt="cloth_blue", sleeve="cloth_brown", forearm="cloth_brown", glove="leather_dark",
        scale=0.99, width=1.02, girth=1.02, arm_bulk=1.00, leg_bulk=0.98, brow=0, iris="eye_dark",
        features=[("master_harlan",)],
    ),
}

PROPS = {
    "SM_Prop_DockPike": dock_pike,
}

FACTIONS = {
    "SK_RoxanneRacer": "Crimson",
    "SK_Toma": "Scrap",
    "SK_CaptainGarrow": "Syndicate",
    "SK_MasterHarlan": "Azure",
    "SM_Prop_DockPike": "Crimson",
}


def register():
    sc.FEATURES.update(FEATURES)
    sc.CAST.update(CAST)
