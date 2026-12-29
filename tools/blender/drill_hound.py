"""Industrial grey drill hound for Kennelmaster Ulver in Rook's campaign, "Page Forty".

Shares cinder.py's exact 18-bone quadruped skeleton and 3 animation clips so every existing
animation, battle drill, and cutscene works unchanged. Distinct silhouette & palette from Cinder:
- Stamped cold slate-steel & dark-iron armor (zero warm rust patches!).
- Warden faction_a stenciled shoulder plates.
- Brass whistle-receiver horn/grille collar around the neck.
- Icy pale-blue eyes under heavy angular brows (no warm ember glow!).
- Closed/vented industrial muzzle grille instead of Cinder's brass hearth cannon (keeps muzzle bone).
- Blunt iron piston tail.
"""
from mathutils import Vector

import cinder

ASSET = "SK_DrillHound"
BONE_PARENTS = cinder.BONE_PARENTS
CLIPS = cinder.CLIPS


def build(mb, hq):
    joints = cinder._joints()
    limb = 6 if hq else 4
    round_sides = 8 if hq else 5

    # Torso: angular stamped steel chest + rear chassis (no warm rust/ember glow).
    with mb.bound_to("chest"):
        mb.box((0, -0.1, 0.61), (0.42, 0.44, 0.37), "steel")
        mb.box((0, -0.1, 0.80), (0.30, 0.34, 0.05), "iron")
        # Stenciled Warden shoulder armor plates.
        for sign in (1, -1):
            mb.box((sign * 0.22, -0.1, 0.64), (0.04, 0.28, 0.22), "faction_a")
            if hq:
                mb.box((sign * 0.24, -0.1, 0.56), (0.02, 0.22, 0.05), "iron_light")
    with mb.bound_to("hips"):
        mb.box((0, 0.24, 0.58), (0.37, 0.42, 0.32), "steel")
        mb.box((0, 0.24, 0.75), (0.26, 0.30, 0.05), "iron")

    # Neck + signature brass whistle-receiver collar & horn grille!
    with mb.bound_to("neck"):
        mb.tube((0, -0.2, 0.62), (0, -0.46, 0.82), 0.105, 0.095, sides=limb, color="iron")
        mb.tube((0, -0.28, 0.69), (0, -0.40, 0.77), 0.135, 0.135, sides=round_sides, color="brass")
        # Small brass whistle-receiver grille nub on top of the collar.
        mb.box((0, -0.36, 0.86), (0.10, 0.09, 0.06), "brass")
        if hq:
            mb.box((0, -0.38, 0.90), (0.06, 0.06, 0.03), "iron_light")

    # Blunt industrial iron piston tail.
    with mb.bound_to("tail.1"):
        mb.tube((0, 0.42, 0.63), (0, 0.62, 0.74), 0.048, 0.040, sides=4, color="iron")
    with mb.bound_to("tail.2"):
        mb.tube((0, 0.62, 0.74), (0, 0.72, 0.92), 0.042, 0.042, sides=4, color="steel")
        mb.box((0, 0.72, 0.95), (0.09, 0.09, 0.07), "iron_light")

    # Angular head with icy blue eyes, cropped blade ears, steel fangs, and vented muzzle grille.
    with mb.bound_to("head"):
        mb.box((0, -0.5, 0.86), (0.34, 0.28, 0.25), "steel")
        for sign in (1, -1):
            # Cropped flat industrial ears (shorter & wider than Cinder's blade ears).
            mb.plate([(sign * 0.10, -0.46, 0.96), (sign * 0.17, -0.46, 0.96), (sign * 0.18, -0.44, 1.09), (sign * 0.11, -0.44, 1.11)], 0.032, "iron")
            # Cold icy pale-blue sensor eyes under heavy angular brows.
            mb.box((sign * 0.09, -0.642, 0.89), (0.065, 0.022, 0.042), "liftstone")
            mb.box((sign * 0.09, -0.642, 0.928), (0.095, 0.032, 0.026), "iron")
            # Steel jaw cheeks.
            mb.box((sign * 0.145, -0.53, 0.69), (0.065, 0.20, 0.26), "iron")
        # Upper jaw wedge + steel fangs.
        mb.plate([(-0.155, -0.6, 0.81), (0.155, -0.6, 0.81), (0.06, -0.92, 0.79), (0, -0.98, 0.78), (-0.06, -0.92, 0.79)], 0.052, "iron_light")
        fangs = ((0.12, -0.64), (0.09, -0.72), (0.06, -0.80), (0.035, -0.88)) if hq else ((0.11, -0.66), (0.06, -0.80))
        for x, y in fangs:
            for sign in (1, -1):
                mb.tube((sign * x, y, 0.79), (sign * x, y - 0.005, 0.71), 0.018, 0.002, sides=4, color="silver")
        # Closed vented industrial muzzle grille (NO brass hearth cannon!).
        mb.box((0, -0.78, cinder.BARREL_Z), (0.13, 0.30, 0.09), "iron")
        mb.box((0, -0.935, cinder.BARREL_Z), (0.10, 0.03, 0.065), "abyss")
        if hq:
            for gx in (-0.03, 0.0, 0.03):
                mb.box((gx, -0.945, cinder.BARREL_Z), (0.012, 0.02, 0.062), "iron_light")

    with mb.bound_to("jaw"):
        mb.plate([(-0.135, -0.46, 0.68), (0.135, -0.46, 0.68), (0.05, -0.86, 0.63), (0, -0.94, 0.62), (-0.05, -0.86, 0.63)], 0.042, "iron_light")
        fangs = ((0.10, -0.62), (0.07, -0.72), (0.04, -0.82)) if hq else ((0.09, -0.64), (0.05, -0.78))
        for x, y in fangs:
            for sign in (1, -1):
                mb.tube((sign * x, y, 0.65), (sign * x, y - 0.005, 0.72), 0.016, 0.002, sides=4, color="silver")

    # Heavy piston legs & iron paws.
    for side in ("L", "R"):
        for end in ("F", "B"):
            key = end + side
            upper, knee = (Vector(p) for p in joints[f"upper_leg.{key}"])
            _, ankle = (Vector(p) for p in joints[f"lower_leg.{key}"])
            with mb.bound_to(f"upper_leg.{key}"):
                mb.tube(upper + Vector((0, 0, 0.08)), knee, 0.082, 0.058, sides=limb, color="steel")
            with mb.bound_to(f"lower_leg.{key}"):
                mb.tube(knee, ankle, 0.058, 0.048, sides=limb, color="iron")
                mb.sphere(knee, 0.055, 5, 3, "iron_light", smooth=False)
            with mb.bound_to(f"foot.{key}"):
                mb.box(ankle + Vector((0, -0.05, -0.03)), (0.125, 0.19, 0.085), "iron")

    mb.socket("chest_centre", (0, -0.1, 0.62))
    mb.socket("head_top", (0, -0.5, 1.12))
    mb.socket("portrait_look_at", (0, -0.5, 0.86))
    return joints
