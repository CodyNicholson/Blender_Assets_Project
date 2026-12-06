"""War Cinder, Rook's combat-modified robot fire hound: a massive armored quadruped
with an enlarged flamethrower cannon, glowing furnace core, and twin dorsal missile bays
whose armored hatches swing open during MissileFlurry.

Faces Blender -Y like the crew and SK_Cinder. Parts are rigid-bound to one bone each.
23 bones total (within the 24-bone LQ mobile budget).
"""
from mathutils import Vector

ASSET = "SK_WarCinder"

BONE_PARENTS = {
    "root": None,
    "hips": "root",
    "chest": "hips",
    "hatch.L": "chest",
    "hatch.R": "chest",
    "neck": "chest",
    "head": "neck",
    "jaw": "head",
    "muzzle": "head",
    "tail.1": "hips",
    "tail.2": "tail.1",
    "upper_leg.FL": "chest",
    "lower_leg.FL": "upper_leg.FL",
    "foot.FL": "lower_leg.FL",
    "upper_leg.FR": "chest",
    "lower_leg.FR": "upper_leg.FR",
    "foot.FR": "lower_leg.FR",
    "upper_leg.BL": "hips",
    "lower_leg.BL": "upper_leg.BL",
    "foot.BL": "lower_leg.BL",
    "upper_leg.BR": "hips",
    "lower_leg.BR": "upper_leg.BR",
    "foot.BR": "lower_leg.BR",
}

LEG_X = 0.34
FRONT_Y = -0.34
BACK_Y = 0.54
BARREL_Y = -1.68
BARREL_Z = 1.24
BAY_X = 0.27
BAY_Y = -0.18
BAY_Z = 1.33
HINGE_Y = BAY_Y + 0.16


def _joints():
    joints = {
        "root": ((0, 0, 0), (0, 0, 0.24)),
        "hips": ((0, 0.68, 0.94), (0, 0.06, 0.98)),
        "chest": ((0, 0.06, 0.98), (0, -0.46, 1.04)),
        "hatch.L": ((BAY_X, HINGE_Y, BAY_Z + 0.03), (BAY_X + 0.12, HINGE_Y, BAY_Z + 0.03)),
        "hatch.R": ((-BAY_X, HINGE_Y, BAY_Z + 0.03), (-BAY_X - 0.12, HINGE_Y, BAY_Z + 0.03)),
        "neck": ((0, -0.46, 1.12), (0, -0.70, 1.36)),
        "head": ((0, -0.70, 1.36), (0, -1.16, 1.40)),
        "jaw": ((0, -0.78, 1.18), (0, -1.52, 1.08)),
        "muzzle": ((0, BARREL_Y - 0.02, BARREL_Z), (0, BARREL_Y - 0.18, BARREL_Z)),
        "tail.1": ((0, 0.72, 1.06), (0, 1.02, 1.28)),
        "tail.2": ((0, 1.02, 1.28), (0, 1.22, 1.66)),
    }
    for side, x in (("L", LEG_X), ("R", -LEG_X)):
        for end, y in (("F", FRONT_Y), ("B", BACK_Y)):
            key = end + side
            joints[f"upper_leg.{key}"] = ((x, y, 0.86), (x, y + 0.04, 0.48))
            joints[f"lower_leg.{key}"] = ((x, y + 0.04, 0.48), (x, y, 0.14))
            joints[f"foot.{key}"] = ((x, y, 0.14), (x, y - 0.18, 0.05))
    return joints


def build(mb, hq):
    joints = _joints()
    limb = 6 if hq else 4
    round_sides = 8 if hq else 5

    with mb.bound_to("chest"):
        # Broad armored thorax with crimson war-stripes, brass rivets, and glowing furnace vents.
        mb.box((0, -0.18, 1.02), (0.76, 0.74, 0.56), "iron", top_scale=0.92)
        mb.box((0, -0.18, 1.04), (0.82, 0.56, 0.30), "steel")
        mb.box((0, -0.16, 1.32), (0.36, 0.58, 0.08), "faction_a")
        mb.box((0, -0.54, 1.02), (0.44, 0.08, 0.36), "brass")
        # Glowing furnace core & side radiator vents.
        mb.box((0, -0.57, 1.02), (0.24, 0.04, 0.18), "ember")
        for sign in (1, -1):
            # Heavy shoulder pauldrons.
            mb.box((sign * 0.42, -0.28, 1.00), (0.18, 0.44, 0.38), "steel", top_scale=0.85)
            mb.box((sign * 0.48, -0.28, 1.02), (0.06, 0.34, 0.16), "faction_a")
            mb.box((sign * 0.43, -0.28, 1.20), (0.14, 0.36, 0.05), "gold")
            # Flank ember vents.
            mb.box((sign * 0.42, -0.02, 0.98), (0.04, 0.24, 0.16), "ember")
            # Twin angled exhaust stacks rising behind the shoulders.
            mb.tube((sign * 0.30, 0.12, 1.22), (sign * 0.38, 0.26, 1.56), 0.075, 0.06, sides=round_sides, color="iron_light")
            mb.tube((sign * 0.38, 0.26, 1.53), (sign * 0.39, 0.28, 1.60), 0.082, 0.082, sides=round_sides, color="brass")
            mb.tube((sign * 0.39, 0.28, 1.59), (sign * 0.395, 0.285, 1.61), 0.052, 0.052, sides=round_sides, color="ember")
            # Twin dorsal missile bay housings & dark launch holes.
            mb.box((sign * BAY_X, BAY_Y, BAY_Z - 0.02), (0.32, 0.34, 0.11), "steel")
            mb.tube((sign * BAY_X, BAY_Y, BAY_Z - 0.06), (sign * BAY_X, BAY_Y, BAY_Z + 0.028), 0.138, 0.138, sides=round_sides, color="brass")
            mb.tube((sign * BAY_X, BAY_Y, BAY_Z - 0.01), (sign * BAY_X, BAY_Y, BAY_Z + 0.032), 0.112, 0.112, sides=round_sides, color="abyss")
            if hq:
                mb.tube((sign * BAY_X, BAY_Y, BAY_Z + 0.028), (sign * BAY_X, BAY_Y, BAY_Z + 0.034), 0.122, 0.122, sides=round_sides, color="ember")
        # Dorsal furnace capacitor core between the bays.
        mb.tube((0, -0.18, 1.32), (0, -0.18, 1.44), 0.075, 0.055, sides=round_sides, color="brass")
        mb.tube((0, -0.18, 1.43), (0, -0.18, 1.49), 0.06, 0.045, sides=round_sides, color="ember")

    # Twin back-hinged missile-bay hatches: rotate around -X in MissileFlurry so both doors flip UP & BACK,
    # leaving both dark launch holes completely visible from the front/3-quarter view.
    for sign, side in ((1, "L"), (-1, "R")):
        with mb.bound_to(f"hatch.{side}"):
            cx = sign * BAY_X
            mb.box((cx, BAY_Y, BAY_Z + 0.052), (0.32, 0.34, 0.045), "iron")
            mb.box((cx, BAY_Y, BAY_Z + 0.080), (0.22, 0.22, 0.022), "faction_a")
            mb.box((cx, HINGE_Y - 0.02, BAY_Z + 0.055), (0.26, 0.06, 0.055), "brass")
            if hq:
                mb.box((cx, BAY_Y - 0.12, BAY_Z + 0.080), (0.18, 0.04, 0.025), "gold")

    with mb.bound_to("hips"):
        mb.box((0, 0.42, 0.96), (0.64, 0.72, 0.50), "iron", top_scale=0.9)
        mb.box((0, 0.42, 0.98), (0.70, 0.52, 0.26), "steel")
        mb.box((0, 0.42, 1.23), (0.34, 0.54, 0.07), "faction_a")
        mb.box((0, 0.78, 0.96), (0.38, 0.06, 0.26), "brass")
        if hq:
            for sign in (1, -1):
                mb.box((sign * 0.34, 0.44, 0.96), (0.06, 0.30, 0.14), "rust")

    with mb.bound_to("neck"):
        mb.tube((0, -0.34, 1.06), (0, -0.78, 1.40), 0.20, 0.18, sides=limb, color="steel")
        mb.box((0, -0.54, 1.24), (0.42, 0.28, 0.24), "iron")
        mb.box((0, -0.52, 1.38), (0.26, 0.24, 0.06), "brass")

    # Segmented armored whip-tail with ember blade tip.
    with mb.bound_to("tail.1"):
        mb.tube((0, 0.70, 1.05), (0, 1.02, 1.28), 0.085, 0.065, sides=limb, color="steel")
    with mb.bound_to("tail.2"):
        mb.tube((0, 1.02, 1.28), (0, 1.22, 1.66), 0.06, 0.025, sides=limb, color="iron_light")
        mb.plate([(0, 1.18, 1.56), (0, 1.34, 1.64), (0, 1.24, 1.80)], 0.04, "ember")

    with mb.bound_to("head"):
        # Heavy armored war-hound skull.
        mb.box((0, -0.86, 1.46), (0.58, 0.48, 0.44), "steel", top_scale=0.9)
        mb.box((0, -0.86, 1.70), (0.32, 0.42, 0.07), "faction_a")
        for sign in (1, -1):
            # Heavy swept blade ears + brass ear collars.
            mb.plate([(sign * 0.17, -0.78, 1.64), (sign * 0.28, -0.78, 1.64), (sign * 0.36, -0.66, 2.04), (sign * 0.24, -0.70, 1.98)], 0.055, "iron")
            mb.box((sign * 0.23, -0.78, 1.66), (0.10, 0.10, 0.08), "brass")
            # Fierce glowing ember eyes under heavy armored brow plates.
            mb.box((sign * 0.16, -1.10, 1.52), (0.12, 0.04, 0.08), "ember")
            mb.box((sign * 0.17, -1.11, 1.58), (0.16, 0.06, 0.045), "iron")
            # Cheek guards reaching down past the jaw hinge.
            mb.box((sign * 0.26, -0.92, 1.18), (0.11, 0.36, 0.44), "steel")
        # Upper jaw wedge + steel fangs.
        mb.plate([(-0.27, -1.02, 1.38), (0.27, -1.02, 1.38), (0.09, -1.56, 1.34), (0, -1.70, 1.32), (-0.09, -1.56, 1.34)], 0.09, "silver")
        fangs = ((0.22, -1.08), (0.16, -1.22), (0.11, -1.36), (0.06, -1.50)) if hq else ((0.20, -1.12), (0.11, -1.38))
        for x, y in fangs:
            for sign in (1, -1):
                mb.tube((sign * x, y, 1.34), (sign * x, y - 0.01, 1.20), 0.032, 0.004, sides=4, color="silver")
        # Enlarged reinforced flamethrower cannon inside the mouth.
        mb.tube((0, -1.04, BARREL_Z), (0, -1.62, BARREL_Z), 0.115, 0.10, sides=round_sides, color="brass")
        mb.tube((0, -1.30, BARREL_Z), (0, -1.44, BARREL_Z), 0.13, 0.13, sides=round_sides, color="iron")
        mb.tube((0, -1.58, BARREL_Z), (0, BARREL_Y, BARREL_Z), 0.135, 0.13, sides=round_sides, color="gold_dark")
        mb.tube((0, -1.67, BARREL_Z), (0, -1.688, BARREL_Z), 0.095, 0.095, sides=round_sides, color="abyss")
        mb.tube((0, -1.688, BARREL_Z), (0, -1.695, BARREL_Z), 0.048, 0.048, sides=round_sides, color="ember")

    with mb.bound_to("jaw"):
        mb.plate([(-0.23, -0.78, 1.15), (0.23, -0.78, 1.15), (0.08, -1.48, 1.07), (0, -1.62, 1.05), (-0.08, -1.48, 1.07)], 0.075, "silver")
        mb.box((0, -1.06, 1.09), (0.26, 0.34, 0.09), "faction_a")
        fangs = ((0.18, -1.04), (0.12, -1.22), (0.07, -1.40)) if hq else ((0.16, -1.08), (0.09, -1.34))
        for x, y in fangs:
            for sign in (1, -1):
                mb.tube((sign * x, y, 1.10), (sign * x, y - 0.01, 1.22), 0.028, 0.004, sides=4, color="silver")

    for side in ("L", "R"):
        for end in ("F", "B"):
            key = end + side
            upper, knee = (Vector(p) for p in joints[f"upper_leg.{key}"])
            _, ankle = (Vector(p) for p in joints[f"lower_leg.{key}"])
            with mb.bound_to(f"upper_leg.{key}"):
                mb.tube(upper + Vector((0, 0, 0.14)), knee, 0.15, 0.11, sides=limb, color="steel")
                mb.box((upper.x, upper.y, 0.66), (0.20, 0.24, 0.26), "iron")
                mb.box((knee.x, knee.y - 0.03, knee.z), (0.16, 0.16, 0.12), "brass")
            with mb.bound_to(f"lower_leg.{key}"):
                mb.tube(knee, ankle, 0.10, 0.085, sides=limb, color="iron_light")
                if hq:
                    mb.box((knee.x, knee.y + 0.08, 0.32), (0.06, 0.06, 0.24), "brass")
            with mb.bound_to(f"foot.{key}"):
                mb.box((ankle.x, ankle.y - 0.08, 0.075), (0.22, 0.36, 0.15), "iron")
                mb.box((ankle.x, ankle.y - 0.24, 0.045), (0.18, 0.08, 0.09), "silver")

    mb.socket("muzzle", (0, BARREL_Y - 0.02, BARREL_Z))
    mb.socket("head_top", (0, -0.86, 1.98))
    mb.socket("chest_centre", (0, -0.18, 1.02))
    mb.socket("missile_port_L", (BAY_X, BAY_Y, BAY_Z + 0.03))
    mb.socket("missile_port_R", (-BAY_X, BAY_Y, BAY_Z + 0.03))
    return joints


def _stride(fl, fr, bl, br, lift=(0, 0, 0, 0), **extra):
    """Leg swing in degrees for front-left, front-right, back-left, back-right, and knee bend for each."""
    pose = {}
    for key, swing, bend in (("FL", fl, lift[0]), ("FR", fr, lift[1]), ("BL", bl, lift[2]), ("BR", br, lift[3])):
        pose[f"upper_leg.{key}"] = (swing, 0, 0)
        pose[f"lower_leg.{key}"] = (bend, 0, 0)
    for bone, value in extra.items():
        pose[bone.replace("__", ".").replace("_loc", "@")] = value
    return pose


# Every clip moves at least one bone so validate_production passes.
CLIPS = {
    "Idle": (True, {
        0: _stride(0, 0, 0, 0, tail__1=(0, 0, 12), head=(-2, 0, 0)),
        12: _stride(0, 0, 0, 0, tail__1=(0, 0, -12), chest=(2, 0, 0), jaw=(4, 0, 0)),
        24: _stride(0, 0, 0, 0, tail__1=(0, 0, 12), head=(-4, 0, 0)),
        36: _stride(0, 0, 0, 0, tail__1=(0, 0, -12), chest=(2, 0, 0), jaw=(4, 0, 0)),
        48: _stride(0, 0, 0, 0, tail__1=(0, 0, 12), head=(-2, 0, 0)),
    }),
    "Walk": (True, {
        0: _stride(-24, 22, 22, -24, (4, 14, 14, 4), hips_loc=(0, 0, 0.02), tail__1=(0, 0, 10), head=(3, 0, 0)),
        6: _stride(-4, 0, 0, -4, (6, 44, 44, 6), hips_loc=(0, 0, 0.03), tail__1=(0, 0, 0), head=(-2, 0, 0)),
        12: _stride(22, -24, -24, 22, (14, 4, 4, 14), hips_loc=(0, 0, 0.02), tail__1=(0, 0, -10), head=(3, 0, 0)),
        18: _stride(0, -4, -4, 0, (44, 6, 6, 44), hips_loc=(0, 0, 0.03), tail__1=(0, 0, 0), head=(-2, 0, 0)),
        24: _stride(-24, 22, 22, -24, (4, 14, 14, 4), hips_loc=(0, 0, 0.02), tail__1=(0, 0, 10), head=(3, 0, 0)),
    }),
    "Run": (True, {
        0: _stride(-38, -32, 34, 38, (12, 12, 18, 18), chest=(-6, 0, 0), head=(-8, 0, 0), hips_loc=(0, 0, 0.06), tail__1=(-16, 0, 0)),
        5: _stride(18, 22, -28, -24, (44, 42, 12, 12), chest=(8, 0, 0), head=(4, 0, 0), hips_loc=(0, 0, -0.02), tail__1=(10, 0, 0)),
        10: _stride(34, 38, -36, -32, (20, 20, 38, 38), chest=(4, 0, 0), head=(-4, 0, 0), hips_loc=(0, 0, 0.08), tail__1=(-10, 0, 0)),
        15: _stride(-26, -22, 22, 26, (10, 10, 14, 14), chest=(-4, 0, 0), head=(-6, 0, 0), hips_loc=(0, 0, 0.02)),
        18: _stride(-38, -32, 34, 38, (12, 12, 18, 18), chest=(-6, 0, 0), head=(-8, 0, 0), hips_loc=(0, 0, 0.06), tail__1=(-16, 0, 0)),
    }),
    "AttackMelee": (False, {
        0: _stride(0, 0, 0, 0),
        6: _stride(18, 18, -16, -16, (28, 28, 24, 24), chest=(12, 0, 0), head=(-18, 0, 0), jaw=(24, 0, 0), hips_loc=(0, 0.06, -0.08)),
        12: _stride(-32, -32, 24, 24, (14, 14, 10, 10), chest=(-10, 0, 0), head=(10, 0, 0), jaw=(32, 0, 0), hips_loc=(0, -0.10, 0.04)),
        16: _stride(-28, -28, 22, 22, (12, 12, 10, 10), chest=(-6, 0, 0), head=(14, 0, 0), jaw=(0, 0, 0), hips_loc=(0, -0.08, 0.0)),
        24: _stride(0, 0, 0, 0),
    }),
    "AttackRanged": (False, {
        0: _stride(0, 0, 0, 0),
        7: _stride(-10, -10, 12, 12, chest=(-8, 0, 0), head=(-16, 0, 0), jaw=(26, 0, 0)),
        16: _stride(-12, -12, 14, 14, chest=(-4, 0, 0), head=(-10, 0, 0), jaw=(22, 0, 0)),
        24: _stride(0, 0, 0, 0),
    }),
    "Hit": (False, {
        0: _stride(0, 0, 0, 0),
        6: _stride(14, 14, -10, -10, chest=(-14, 0, 8), head=(-22, 0, -12), jaw=(16, 0, 0), hips_loc=(0, 0.06, -0.04)),
        18: _stride(0, 0, 0, 0),
    }),
    "Block": (False, {
        0: _stride(0, 0, 0, 0),
        7: _stride(18, 18, -18, -18, (32, 32, 32, 32), chest=(12, 0, 0), head=(14, 0, 0), neck=(12, 0, 0), hips_loc=(0, 0, -0.14)),
        18: _stride(18, 18, -18, -18, (32, 32, 32, 32), chest=(12, 0, 0), head=(14, 0, 0), neck=(12, 0, 0), hips_loc=(0, 0, -0.14)),
        24: _stride(0, 0, 0, 0),
    }),
    "Death": (False, {
        0: _stride(0, 0, 0, 0),
        10: _stride(18, 18, -18, -18, (36, 36, 36, 36), chest=(14, 0, 6), head=(16, 0, -10), hips_loc=(0, 0, -0.18)),
        28: _stride(38, 38, -38, -38, (72, 72, 72, 72), chest=(20, 0, 0), head=(28, 0, 12), jaw=(12, 0, 0), tail__1=(35, 0, 0), hips_loc=(0, 0, -0.46)),
        36: _stride(38, 38, -38, -38, (72, 72, 72, 72), chest=(20, 0, 0), head=(28, 0, 12), jaw=(12, 0, 0), tail__1=(35, 0, 0), hips_loc=(0, 0, -0.46)),
    }),
    "Victory": (True, {
        0: _stride(0, 0, 0, 0, tail__1=(0, 0, 18)),
        12: _stride(-10, -10, 12, 12, chest=(-10, 0, 0), neck=(-14, 0, 0), head=(-24, 0, 0), jaw=(22, 0, 0), tail__1=(-20, 0, -18), hatch__L=(-35, 0, 0), hatch__R=(-35, 0, 0)),
        24: _stride(-6, -6, 8, 8, chest=(-6, 0, 0), neck=(-10, 0, 0), head=(-18, 0, 0), jaw=(14, 0, 0), tail__1=(-15, 0, 18)),
        36: _stride(0, 0, 0, 0, tail__1=(0, 0, 18)),
    }),
    "Grapple": (True, {
        0: _stride(-14, -14, 16, 16, (16, 16, 16, 16), chest=(6, 0, 0), head=(-8, 0, 0), jaw=(12, 0, 0), hips_loc=(0, 0, -0.06)),
        12: _stride(-18, -18, 20, 20, (22, 22, 22, 22), chest=(10, 0, 0), head=(-4, 0, 0), jaw=(8, 0, 0), hips_loc=(0, 0.04, -0.08)),
        24: _stride(-14, -14, 16, 16, (16, 16, 16, 16), chest=(6, 0, 0), head=(-8, 0, 0), jaw=(12, 0, 0), hips_loc=(0, 0, -0.06)),
    }),
    "Talk": (True, {
        0: _stride(0, 0, 0, 0, head=(-4, 0, 6), tail__1=(0, 0, 16)),
        8: _stride(0, 0, 0, 0, head=(-8, 0, -4), jaw=(12, 0, 0), tail__1=(0, 0, -16)),
        16: _stride(0, 0, 0, 0, head=(-2, 0, 8), jaw=(2, 0, 0), tail__1=(0, 0, 16)),
        24: _stride(0, 0, 0, 0, head=(-10, 0, -6), jaw=(14, 0, 0), tail__1=(0, 0, -16)),
        32: _stride(0, 0, 0, 0, head=(-4, 0, 6), tail__1=(0, 0, 16)),
    }),
    "Work": (True, {
        0: _stride(0, 0, 0, 0, chest=(4, 0, 0), head=(6, 0, 0)),
        18: _stride(0, 0, 0, 0, chest=(-2, 0, 0), head=(-4, 0, 0), hatch__L=(-16, 0, 0), hatch__R=(-16, 0, 0)),
        36: _stride(0, 0, 0, 0, chest=(4, 0, 0), head=(6, 0, 0)),
    }),
    "Surrender": (False, {
        0: _stride(0, 0, 0, 0),
        14: _stride(10, 10, -28, -28, (10, 10, 48, 48), chest=(-10, 0, 0), head=(22, 0, 0), tail__1=(25, 0, 0), hips_loc=(0, 0, -0.20)),
        28: _stride(10, 10, -28, -28, (10, 10, 48, 48), chest=(-10, 0, 0), head=(26, 0, 0), tail__1=(25, 0, 0), hips_loc=(0, 0, -0.20)),
    }),
    "Taunt": (False, {
        0: _stride(0, 0, 0, 0),
        9: _stride(-12, -12, 14, 14, chest=(-14, 0, 0), neck=(-16, 0, 0), head=(-26, 0, 0), jaw=(28, 0, 0), tail__1=(-28, 0, 0), hatch__L=(-42, 0, 0), hatch__R=(-42, 0, 0)),
        22: _stride(-12, -12, 14, 14, chest=(-14, 0, 0), neck=(-16, 0, 0), head=(-26, 0, 10), jaw=(30, 0, 0), tail__1=(-28, 0, 14), hatch__L=(-42, 0, 0), hatch__R=(-42, 0, 0)),
        30: _stride(0, 0, 0, 0),
    }),
    # Bespoke combat clips:
    # 1. Fire: rears head back, braces, and opens jaw wide around the flamethrower cannon.
    "Fire": (False, {
        0: _stride(0, 0, 0, 0),
        8: _stride(-6, -6, 6, 6, head=(-20, 0, 0), jaw=(10, 0, 0), neck=(-10, 0, 0), hips_loc=(0, 0, 0.02)),
        12: _stride(-12, -12, 10, 10, head=(-2, 0, 0), jaw=(26, 0, 0), neck=(4, 0, 0), hips_loc=(0, 0, 0.02), tail__1=(-30, 0, 0)),
        30: _stride(-12, -12, 10, 10, head=(0, 0, 0), jaw=(28, 0, 0), neck=(4, 0, 0), hips_loc=(0, 0, 0.02), tail__1=(-30, 0, 0)),
        40: _stride(0, 0, 0, 0),
    }),
    # 2. Recharge: crouches to gather furnace heat, then surges up in an energized roar.
    "Recharge": (False, {
        0: _stride(0, 0, 0, 0),
        10: _stride(16, 16, -16, -16, (28, 28, 28, 28), chest=(10, 0, 0), head=(14, 0, 0), hips_loc=(0, 0, -0.12), hatch__L=(-30, 0, 0), hatch__R=(-30, 0, 0)),
        24: _stride(18, 18, -18, -18, (32, 32, 32, 32), chest=(12, 0, 0), head=(18, 0, 0), hips_loc=(0, 0, -0.14), hatch__L=(-45, 0, 0), hatch__R=(-45, 0, 0)),
        32: _stride(-10, -10, 12, 12, chest=(-14, 0, 0), neck=(-14, 0, 0), head=(-24, 0, 0), jaw=(26, 0, 0), tail__1=(-24, 0, 0), hips_loc=(0, 0, 0.03), hatch__L=(-12, 0, 0), hatch__R=(-12, 0, 0)),
        44: _stride(0, 0, 0, 0),
    }),
    # 3. MissileFlurry: braces low and swings BOTH dorsal hatches up & back (-105 deg) to expose both launch holes.
    "MissileFlurry": (False, {
        0: _stride(0, 0, 0, 0),
        6: _stride(12, 12, -12, -12, (20, 20, 20, 20), chest=(6, 0, 0), head=(-8, 0, 0), hips_loc=(0, 0, -0.08), hatch__L=(-20, 0, 0), hatch__R=(-20, 0, 0)),
        12: _stride(14, 14, -14, -14, (24, 24, 24, 24), chest=(8, 0, 0), head=(-12, 0, 0), jaw=(16, 0, 0), hips_loc=(0, 0, -0.10), hatch__L=(-105, 0, 0), hatch__R=(-105, 0, 0)),
        28: _stride(14, 14, -14, -14, (24, 24, 24, 24), chest=(10, 0, 0), head=(-10, 0, 0), jaw=(18, 0, 0), hips_loc=(0, 0, -0.11), hatch__L=(-105, 0, 0), hatch__R=(-105, 0, 0)),
        48: _stride(14, 14, -14, -14, (24, 24, 24, 24), chest=(8, 0, 0), head=(-12, 0, 0), jaw=(16, 0, 0), hips_loc=(0, 0, -0.10), hatch__L=(-105, 0, 0), hatch__R=(-105, 0, 0)),
        60: _stride(0, 0, 0, 0),
    }),
}
