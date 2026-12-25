"""UI icons, in the same comic ink style as the portraits.

Two kinds, both transparent PNGs:
  * Model icons (ships, items, ammo, modules, weapons) are rendered from the real meshes, so what
    the player picks up is what they see on the deck.
  * Glyph icons (HUD buttons, targeting, hazards, abilities) are drawn from signed distance fields,
    so they stay crisp at both sizes. HUD and target glyphs are near-white: tint them in the UI.

    fx_icons.generate_all(scratch_dir)   # inside Blender
"""
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import catalog
import fx_catalog
from fx_image import downsample, ink_outline, smoothstep, write_png
import kit
import palette
import portraits

WHITE = (0.97, 0.96, 0.92)
INK = (0.03, 0.02, 0.04)
GOLD = (0.96, 0.75, 0.25)
GOLD_DARK = (0.62, 0.42, 0.12)
RED = (0.84, 0.18, 0.16)
CYAN = (0.28, 0.88, 0.91)
ORANGE = (1.0, 0.56, 0.12)
GREEN = (0.56, 0.68, 0.26)
VIOLET = (0.62, 0.36, 1.0)
STEEL = (0.62, 0.66, 0.72)
BLUE = (0.3, 0.55, 0.92)

# Ability and story glyphs sit on a coloured medal, in their character's portrait colour.
MEDALS = {
    "Ability_RookPrecision": (0.2, 0.28, 0.48),
    "Ability_LyraWinds": (0.16, 0.5, 0.62),
    "Ability_LyraCloudStealth": (0.16, 0.5, 0.62),
    "Ability_SableSabotage": (0.24, 0.1, 0.27),
    "Ability_ThorneOverdrive": (0.12, 0.42, 0.47),
    "Ability_ThornePatch": (0.12, 0.42, 0.47),
    "Ability_MorrowRadar": (0.18, 0.34, 0.26),
    "Choice_PressGang": (0.55, 0.13, 0.15),
    "Hazard_Lightning": (0.13, 0.11, 0.3),
    "Hazard_Updraft": (0.14, 0.42, 0.56),
    "Hazard_ToxicCloud": (0.24, 0.27, 0.13),
    "Hazard_WindCurrent": (0.16, 0.5, 0.62),
}
CHOICE_MEDAL = {"Choice_SeizeHelm": (0.1, 0.24, 0.4), "Choice_ScuttlePlunder": (0.3, 0.13, 0.08)}

# Deck battle skill buttons. The medal says what kind of skill it is, so a glance tells hit from heal.
BROWN = (0.55, 0.34, 0.17)
BROWN_DARK = (0.38, 0.22, 0.11)
IRON = (0.42, 0.44, 0.5)
IRON_DARK = (0.24, 0.25, 0.3)
BRASS = (0.88, 0.66, 0.28)
EMBER = (1.0, 0.42, 0.1)
FLAME = (1.0, 0.84, 0.32)
MINT = (0.52, 0.92, 0.68)
PALE = (0.98, 0.9, 0.64)
SMOKE = (0.72, 0.74, 0.78)
SPARK = (1.0, 0.9, 0.36)
GLASS = (0.62, 0.84, 0.9)
PALE_STORM = (0.86, 0.92, 0.96)
STORM_CLOUD = (0.34, 0.38, 0.5)
BORE = (0.08, 0.06, 0.08)
SKILL_PHYSICAL = (0.46, 0.13, 0.12)
SKILL_MAGIC = (0.2, 0.16, 0.46)
SKILL_HEAL = (0.09, 0.38, 0.3)
SKILL_COMPANION = (0.5, 0.22, 0.07)
BORDER_GOLD = (GOLD_DARK, GOLD)
BORDER_GREEN = ((0.10, 0.44, 0.18), (0.28, 0.86, 0.40))
BORDER_RED = ((0.40, 0.03, 0.04), (0.90, 0.16, 0.13))
SKILL_BORDERS = {
    # Green: healing, counter, or ally-benefiting support skills.
    "Skill_PatchUp": BORDER_GREEN, "Skill_Omniheal": BORDER_GREEN, "Skill_SmellingSalts": BORDER_GREEN,
    "Skill_DarkMending": BORDER_GREEN, "Skill_Concoction": BORDER_GREEN, "Skill_VeilOfLife": BORDER_GREEN,
    "Skill_EnergySong": BORDER_GREEN, "Skill_HookSwing": BORDER_GREEN, "Skill_Counter": BORDER_GREEN,
    "Skill_WarCinderRecharge": BORDER_GREEN, "Skill_CoreInfusion": BORDER_GREEN, "Skill_UnleashedProtocol": BORDER_GREEN,
    "Skill_PurifyingMist": BORDER_GREEN, "Skill_AetherConduit": BORDER_GREEN, "Skill_AegisWard": BORDER_GREEN, "Skill_RevitalizingWind": BORDER_GREEN,
    # Gold: group of enemies or multiple random enemies.
    "Skill_Cleave": BORDER_GOLD, "Skill_Scattershot": BORDER_GOLD, "Skill_Squall": BORDER_GOLD, "Skill_Hurricane": BORDER_GOLD, "Skill_LanternVigil": BORDER_GOLD,
    "Skill_SmokeBomb": BORDER_GOLD, "Skill_AirSupport": BORDER_GOLD, "Skill_CinderFlame": BORDER_GOLD,
    "Skill_BombCharge": BORDER_GOLD, "Skill_StormBallad": BORDER_GOLD,
    "Skill_PoisonArrows": BORDER_GOLD, "Skill_Necromancy": BORDER_GOLD, "Skill_Mutiny": BORDER_GOLD,
    "Skill_ElectricCyclone": BORDER_GOLD, "Skill_Flurry": BORDER_GOLD, "Skill_PoisonSmog": BORDER_GOLD,
    "Skill_Helicopter": BORDER_GOLD, "Skill_StaticSnare": BORDER_GOLD, "Skill_RaiseTheFallen": BORDER_GOLD,
    "Skill_GildedCascade": BORDER_GOLD, "Skill_MissileFlurry": BORDER_GOLD,
    "Skill_LatticeOverload": BORDER_GOLD, "Skill_PrimeCascade": BORDER_GOLD, "Skill_RiftRain": BORDER_GOLD, "Skill_SquallLine": BORDER_GOLD,
    "Skill_VenomDeluge": BORDER_GOLD, "Skill_SolarPrism": BORDER_GOLD, "Skill_SkyfallMeteor": BORDER_GOLD,
    "Skill_PermafrostGale": BORDER_GOLD, "Skill_AetherNova": BORDER_GOLD, "Skill_GaleEdge": BORDER_GOLD,
    "Skill_PhantomBlitz": BORDER_GOLD, "Skill_CycloneCleave": BORDER_GOLD, "Skill_CrimsonReap": BORDER_GOLD,
    "Skill_HalberdVortex": BORDER_GOLD, "Skill_VaultSlam": BORDER_GOLD, "Skill_SpearfallVolley": BORDER_GOLD,
    "Skill_RicochetSalvo": BORDER_GOLD, "Skill_ShockwaveTremor": BORDER_GOLD,
    # Red: single-enemy target.
    "Skill_GatlingGun": BORDER_RED, "Skill_CrushingBlow": BORDER_RED, "Skill_AimedShot": BORDER_RED, "Skill_LightningBolt": BORDER_RED,
    "Skill_Backstab": BORDER_RED, "Skill_CutlassFury": BORDER_RED, "Skill_PiratesWrath": BORDER_RED,
    "Skill_GaleSlash": BORDER_RED, "Skill_DaggerDance": BORDER_RED, "Skill_ShadowSpear": BORDER_RED,
    "Skill_Gunslinger": BORDER_RED, "Skill_HiddenCannon": BORDER_RED, "Skill_BelayingPin": BORDER_RED,
    "Skill_QuickDraw": BORDER_RED, "Skill_Fireball": BORDER_RED, "Skill_Impale": BORDER_RED,
    "Skill_Massacure": BORDER_RED, "Skill_ChopJab": BORDER_RED, "Skill_Javelin": BORDER_RED,
    "Skill_HeavyFlak": BORDER_RED, "Skill_SetCharge": BORDER_RED, "Skill_Tailwind": BORDER_RED,
    "Skill_SevenSpears": BORDER_RED, "Skill_PoisonDart": BORDER_RED, "Skill_GnomeHammer": BORDER_RED,
    "Skill_MarkWeakPoint": BORDER_RED, "Skill_MatronRebuke": BORDER_RED, "Skill_ArcCoil": BORDER_RED,
    "Skill_LightningRod": BORDER_RED, "Skill_LanternLance": BORDER_RED, "Skill_ThunderclapDraw": BORDER_RED,
    "Skill_GlacialShard": BORDER_RED, "Skill_RunicVolley": BORDER_RED, "Skill_TidalGeyser": BORDER_RED,
    "Skill_GravityCrush": BORDER_RED, "Skill_SoulSiphon": BORDER_RED, "Skill_RisingCrescent": BORDER_RED,
    "Skill_GuardBreaker": BORDER_RED, "Skill_CrossRend": BORDER_RED, "Skill_SkySplitter": BORDER_RED,
    "Skill_SpiralPierce": BORDER_RED, "Skill_TripleCadence": BORDER_RED, "Skill_DragoonMeteor": BORDER_RED,
}
SKILL_MEDALS = {
    "Skill_Cleave": SKILL_PHYSICAL, "Skill_CrushingBlow": SKILL_PHYSICAL, "Skill_HookSwing": SKILL_PHYSICAL,
    "Skill_AimedShot": SKILL_PHYSICAL, "Skill_CinderFlame": SKILL_COMPANION, "Skill_HeavyFlak": SKILL_PHYSICAL,
    "Skill_LightningBolt": SKILL_MAGIC, "Skill_Squall": SKILL_MAGIC, "Skill_Hurricane": SKILL_MAGIC, "Skill_LanternVigil": SKILL_MAGIC, "Skill_Tailwind": SKILL_HEAL,
    "Skill_Backstab": SKILL_PHYSICAL, "Skill_SmokeBomb": SKILL_MAGIC, "Skill_SetCharge": SKILL_PHYSICAL,
    "Skill_DarkMending": SKILL_HEAL, "Skill_VeilOfLife": SKILL_HEAL, "Skill_RaiseTheFallen": SKILL_HEAL,
    "Skill_Scattershot": SKILL_PHYSICAL, "Skill_MarkWeakPoint": SKILL_PHYSICAL, "Skill_BelayingPin": SKILL_PHYSICAL,
    "Skill_QuickDraw": SKILL_PHYSICAL, "Skill_PatchUp": SKILL_HEAL, "Skill_Omniheal": SKILL_HEAL,
    "Skill_SmellingSalts": SKILL_HEAL, "Skill_StaticSnare": SKILL_MAGIC,
    "Skill_ShadowSpear": SKILL_MAGIC, "Skill_SevenSpears": SKILL_MAGIC, "Skill_Necromancy": SKILL_MAGIC,
    "Skill_CutlassFury": SKILL_PHYSICAL, "Skill_AirSupport": SKILL_COMPANION, "Skill_PiratesWrath": SKILL_PHYSICAL,
    "Skill_GatlingGun": SKILL_PHYSICAL, "Skill_BombCharge": SKILL_PHYSICAL,
    "Skill_GaleSlash": SKILL_MAGIC, "Skill_EnergySong": SKILL_HEAL, "Skill_StormBallad": SKILL_MAGIC,
    "Skill_PoisonArrows": SKILL_PHYSICAL, "Skill_DaggerDance": SKILL_PHYSICAL,
    "Skill_Fireball": SKILL_MAGIC, "Skill_ElectricCyclone": SKILL_MAGIC,
    "Skill_Gunslinger": SKILL_PHYSICAL, "Skill_HiddenCannon": SKILL_PHYSICAL, "Skill_Mutiny": SKILL_PHYSICAL,
    "Skill_Concoction": SKILL_HEAL, "Skill_PoisonSmog": SKILL_MAGIC, "Skill_Massacure": SKILL_MAGIC,
    "Skill_ChopJab": SKILL_PHYSICAL, "Skill_Javelin": SKILL_PHYSICAL, "Skill_Helicopter": SKILL_PHYSICAL,
    "Skill_Impale": SKILL_PHYSICAL, "Skill_Counter": SKILL_PHYSICAL, "Skill_Flurry": SKILL_PHYSICAL,
    "Skill_PoisonDart": SKILL_PHYSICAL, "Skill_MatronRebuke": SKILL_PHYSICAL, "Skill_GnomeHammer": SKILL_PHYSICAL, "Skill_GildedCascade": SKILL_MAGIC,
    "Skill_WarCinderRecharge": SKILL_HEAL, "Skill_MissileFlurry": SKILL_COMPANION,
    "Skill_ArcCoil": SKILL_MAGIC, "Skill_CoreInfusion": SKILL_HEAL, "Skill_LatticeOverload": SKILL_MAGIC,
    "Skill_UnleashedProtocol": SKILL_HEAL, "Skill_PrimeCascade": SKILL_MAGIC,
    "Skill_RiftRain": SKILL_MAGIC, "Skill_LightningRod": SKILL_MAGIC, "Skill_LanternLance": SKILL_MAGIC,
    "Skill_SquallLine": SKILL_PHYSICAL, "Skill_ThunderclapDraw": SKILL_PHYSICAL,
    # 30 reusable combat skills
    "Skill_GlacialShard": SKILL_MAGIC, "Skill_RunicVolley": SKILL_MAGIC, "Skill_TidalGeyser": SKILL_MAGIC,
    "Skill_GravityCrush": SKILL_MAGIC, "Skill_VenomDeluge": SKILL_MAGIC, "Skill_SolarPrism": SKILL_MAGIC,
    "Skill_SkyfallMeteor": SKILL_MAGIC, "Skill_PermafrostGale": SKILL_MAGIC, "Skill_AetherNova": SKILL_MAGIC,
    "Skill_SoulSiphon": SKILL_MAGIC,
    "Skill_RisingCrescent": SKILL_PHYSICAL, "Skill_GuardBreaker": SKILL_PHYSICAL, "Skill_CrossRend": SKILL_PHYSICAL,
    "Skill_GaleEdge": SKILL_PHYSICAL, "Skill_PhantomBlitz": SKILL_PHYSICAL, "Skill_CycloneCleave": SKILL_PHYSICAL,
    "Skill_SkySplitter": SKILL_PHYSICAL, "Skill_CrimsonReap": SKILL_PHYSICAL,
    "Skill_SpiralPierce": SKILL_PHYSICAL, "Skill_HalberdVortex": SKILL_PHYSICAL, "Skill_TripleCadence": SKILL_PHYSICAL,
    "Skill_VaultSlam": SKILL_PHYSICAL, "Skill_DragoonMeteor": SKILL_PHYSICAL, "Skill_SpearfallVolley": SKILL_PHYSICAL,
    "Skill_RicochetSalvo": SKILL_PHYSICAL, "Skill_ShockwaveTremor": SKILL_PHYSICAL,
    "Skill_PurifyingMist": SKILL_HEAL, "Skill_AetherConduit": SKILL_HEAL, "Skill_AegisWard": SKILL_HEAL,
    "Skill_RevitalizingWind": SKILL_HEAL,
}
MEDALS.update(SKILL_MEDALS)


class G:
    """Signed-distance shapes on a pixel grid, in units where the icon spans -1..1, y up."""

    def __init__(self, x, y):
        self.x, self.y = x, y

    def circle(self, cx, cy, r):
        return np.hypot(self.x - cx, self.y - cy) - r

    def ring(self, cx, cy, r, t):
        return np.abs(self.circle(cx, cy, r)) - t

    def box(self, cx, cy, hx, hy, rot=0.0, rnd=0.0):
        c, s = np.cos(rot), np.sin(rot)
        dx, dy = self.x - cx, self.y - cy
        qx, qy = np.abs(dx * c + dy * s) - hx + rnd, np.abs(-dx * s + dy * c) - hy + rnd
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rnd

    def line(self, ax, ay, bx, by, r):
        dx, dy = bx - ax, by - ay
        h = np.clip(((self.x - ax) * dx + (self.y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(self.x - ax - dx * h, self.y - ay - dy * h) - r

    def poly(self, *points):
        pts = np.array(points, dtype=np.float32)
        d = np.full_like(self.x, 1e9)
        inside = np.zeros_like(self.x, dtype=bool)
        j = len(pts) - 1
        for i in range(len(pts)):
            ex, ey = pts[j] - pts[i]
            wx, wy = self.x - pts[i][0], self.y - pts[i][1]
            h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, (wx - ex * h) ** 2 + (wy - ey * h) ** 2)
            # Even-odd rule, with y-up coordinates on the grid.
            crosses = (self.y >= pts[i][1]) != (self.y >= pts[j][1])
            at_x = (pts[j][0] - pts[i][0]) * (self.y - pts[i][1]) / (pts[j][1] - pts[i][1] + 1e-9) + pts[i][0]
            inside ^= crosses & (self.x < at_x)
            j = i
        return np.sqrt(d) * np.where(inside, -1, 1)

    def star(self, cx, cy, outer, inner, n, rot=0.0):
        pts = []
        for i in range(n * 2):
            a = rot + np.pi * i / n
            r = outer if i % 2 == 0 else inner
            pts.append((cx + r * np.sin(a), cy + r * np.cos(a)))
        return self.poly(*pts)


def union(*shapes):
    out = shapes[0]
    for shape in shapes[1:]:
        out = np.minimum(out, shape)
    return out


def cut(a, b):
    return np.maximum(a, -b)


def clip(a, b):
    return np.maximum(a, b)


def _brackets(g):
    """The targeting frame shared by every Target_ icon."""
    e, n, t = 0.92, 0.3, 0.055
    parts = []
    for sx in (1, -1):
        for sy in (1, -1):
            parts.append(g.line(sx * e, sy * e, sx * (e - n), sy * e, t))
            parts.append(g.line(sx * e, sy * e, sx * e, sy * (e - n), t))
    return union(*parts)


def _chevron(g, cx, cy, size, up=True, t=0.11):
    s = 1 if up else -1
    return union(g.line(cx - size, cy - s * size * 0.55, cx, cy + s * size * 0.45, t), g.line(cx + size, cy - s * size * 0.55, cx, cy + s * size * 0.45, t))


def _side_chevron(g, cx, cy, size, right=True, t=0.11):
    s = 1 if right else -1
    return union(g.line(cx - s * size * 0.55, cy - size, cx + s * size * 0.45, cy, t), g.line(cx - s * size * 0.55, cy + size, cx + s * size * 0.45, cy, t))


def _skull(g, cx=0.0, cy=0.1, s=1.0):
    head = union(g.circle(cx, cy + 0.08 * s, 0.52 * s), g.box(cx, cy - 0.38 * s, 0.3 * s, 0.2 * s, rnd=0.06 * s))
    holes = union(g.circle(cx - 0.2 * s, cy + 0.04 * s, 0.14 * s), g.circle(cx + 0.2 * s, cy + 0.04 * s, 0.14 * s), g.poly((cx, cy - 0.04 * s), (cx + 0.07 * s, cy - 0.2 * s), (cx - 0.07 * s, cy - 0.2 * s)))
    teeth = union(g.box(cx - 0.11 * s, cy - 0.46 * s, 0.018 * s, 0.13 * s), g.box(cx + 0.11 * s, cy - 0.46 * s, 0.018 * s, 0.13 * s), g.box(cx, cy - 0.46 * s, 0.018 * s, 0.13 * s))
    return cut(cut(head, holes), teeth)


def _sword(g, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    n = np.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    gx, gy = ax + ux * 0.32, ay + uy * 0.32
    blade = g.poly((gx + px * 0.075, gy + py * 0.075), (bx - ux * 0.25 + px * 0.07, by - uy * 0.25 + py * 0.07), (bx, by), (bx - ux * 0.25 - px * 0.05, by - uy * 0.25 - py * 0.05), (gx - px * 0.075, gy - py * 0.075))
    hilt = union(g.line(ax, ay, gx, gy, 0.05), g.line(gx + px * 0.2, gy + py * 0.2, gx - px * 0.2, gy - py * 0.2, 0.055))
    return union(blade, hilt)


def _bolt(g, s=1.0):
    return g.poly((0.12 * s, 0.92 * s), (-0.48 * s, -0.06 * s), (-0.08 * s, -0.06 * s), (-0.22 * s, -0.92 * s), (0.5 * s, 0.2 * s), (0.08 * s, 0.2 * s), (0.34 * s, 0.92 * s))


def _bust(g, cx=0.0, s=1.0):
    return union(g.circle(cx, 0.32 * s, 0.32 * s), clip(g.circle(cx, -0.72 * s, 0.72 * s), g.box(cx, -0.45 * s, 1.0 * s, 0.5 * s)))


def _ship(g, cy=0.0):
    return union(
        g.poly((-0.86, 0.08 + cy), (0.86, 0.08 + cy), (0.56, -0.42 + cy), (-0.56, -0.42 + cy)),
        g.box(0, 0.62 + cy, 0.56, 0.3, rnd=0.28),
        g.line(-0.3, 0.1 + cy, -0.26, 0.36 + cy, 0.035),
        g.line(0.3, 0.1 + cy, 0.26, 0.36 + cy, 0.035),
    )


def _cloud(g, cy=0.0):
    return union(g.circle(-0.42, cy, 0.3), g.circle(0.0, 0.18 + cy, 0.42), g.circle(0.44, -0.02 + cy, 0.28), g.box(0, -0.17 + cy, 0.62, 0.16, rnd=0.15))


def _propeller(g):
    blades = [g.poly((0, 0), (0.14 * np.sin(a + 0.55), 0.14 * np.cos(a + 0.55)), (0.58 * np.sin(a + 0.32), 0.58 * np.cos(a + 0.32)), (0.62 * np.sin(a - 0.06), 0.62 * np.cos(a - 0.06))) for a in (0.2, 2.3, 4.4)]
    return union(*blades, g.circle(0, 0, 0.13))


def _gear(g):
    teeth = [g.box(0, 0, 0.14, 0.82, rot=np.pi * i / 4) for i in range(4)]
    return cut(union(g.circle(0, 0, 0.62), *teeth), g.circle(0, 0, 0.26))


def _swirl(g, offset=0.0):
    a = g.line(-0.78, 0.2 + offset, 0.28, 0.2 + offset, 0.075)
    b = g.line(-0.78, -0.32 + offset, 0.42, -0.32 + offset, 0.075)
    tip = clip(g.ring(0.28, 0.42 + offset, 0.22, 0.075), g.box(0.45, 0.42 + offset, 0.25, 0.4))
    tip2 = clip(g.ring(0.42, -0.08 + offset, 0.24, 0.075), g.box(0.6, -0.08 + offset, 0.26, 0.4))
    return union(a, b, tip, tip2)


def _crystal(g, s=1.0, cy=0.0):
    return g.poly((0, 0.86 * s + cy), (0.42 * s, 0.32 * s + cy), (0.3 * s, -0.5 * s + cy), (0, -0.84 * s + cy), (-0.3 * s, -0.5 * s + cy), (-0.42 * s, 0.32 * s + cy))


def _lance(g, ax, ay, bx, by, pennant=True):
    """Roxanne's corsair lance (SM_Prop_CorsairLance) from its butt at a to its point at b: dark wood shaft,
    brass vamplate guard, silver head with a violet fuller and a cyan pennant. Layers, back to front."""
    length = float(np.hypot(bx - ax, by - ay))
    dx, dy = (bx - ax) / length, (by - ay) / length
    nx, ny = -dy, dx

    def at(t, side=0.0):
        return (ax + dx * t + nx * side, ay + dy * t + ny * side)

    head = length - 0.46
    shaft = g.line(ax, ay, *at(head + 0.05), 0.055)
    guard = g.poly(at(0.3, 0.06), at(0.3, -0.06), at(0.52, -0.2), at(0.52, 0.2))
    point = g.poly(at(head, 0.07), at(head + 0.18, 0.15), at(length), at(head + 0.18, -0.15), at(head, -0.07))
    fuller = g.line(*at(head + 0.06), *at(length - 0.1), 0.022)
    layers = [(shaft, BROWN), (guard, GOLD), (point, WHITE), (fuller, VIOLET)]
    if pennant:
        flag = g.poly(at(head - 0.04, 0.04), at(head - 0.12, 0.3), at(head - 0.3, 0.04))
        layers.insert(0, (flag, CYAN))
    return layers


def _skill_layers(name, g):
    """The deck battle's skill buttons, one picture per skill. None for anything else."""
    if name == "Hud_Attack":
        return [(union(_sword(g, -0.72, -0.72, 0.84, 0.84), g.circle(-0.76, -0.76, 0.11)), WHITE)]
    if name == "Skill_Cleave":
        trail = clip(cut(g.circle(0.05, -0.15, 0.86), g.circle(0.24, -0.34, 0.78)), g.box(0, 0.35, 1.0, 0.62))
        return [(trail, PALE), (_sword(g, -0.62, -0.72, 0.62, 0.6), WHITE)]
    if name == "Skill_CrushingBlow":
        return [(g.star(-0.4, -0.44, 0.52, 0.2, 8, 0.2), ORANGE), (g.star(-0.4, -0.44, 0.26, 0.1, 8, 0.2), FLAME),
                (g.line(-0.05, 0.0, 0.7, 0.75, 0.08), BROWN),
                (g.box(-0.12, -0.07, 0.46, 0.24, rot=-0.785, rnd=0.06), STEEL),
                (g.box(-0.12, -0.07, 0.08, 0.26, rot=-0.785), IRON_DARK)]
    if name == "Skill_HookSwing":
        hook = union(g.line(0.15, 0.52, 0.15, -0.32, 0.075), clip(g.ring(0.15, -0.2, 0.36, 0.075), g.box(0.15, -0.5, 0.5, 0.3)),
                     g.poly((-0.21, -0.18), (-0.34, 0.08), (-0.1, -0.06)), g.poly((0.51, -0.18), (0.64, 0.08), (0.4, -0.06)),
                     g.ring(0.15, 0.62, 0.11, 0.045))
        motion = union(g.line(-0.82, 0.08, -0.4, 0.08, 0.04), g.line(-0.76, -0.18, -0.46, -0.18, 0.04))
        return [(motion, PALE), (g.line(-0.86, 0.86, 0.06, 0.68, 0.045), BROWN), (hook, WHITE)]
    if name == "Skill_AimedShot":
        trails = union(g.line(-0.82, -0.82, 0.05, 0.05, 0.05), g.line(-0.86, -0.42, -0.26, 0.18, 0.035), g.line(-0.42, -0.86, 0.18, -0.26, 0.035))
        bullet = g.line(0.18, 0.18, 0.46, 0.46, 0.15)
        return [(trails, PALE), (g.ring(0.42, 0.42, 0.4, 0.06), RED), (bullet, BRASS), (clip(bullet, g.circle(0.52, 0.52, 0.16)), STEEL)]
    if name == "Skill_CinderFlame":
        # Rook's hound Cinder, face on: an iron head, blade ears, ember eyes and a brass barrel for a snout.
        ears = union(g.poly((-0.5, 0.3), (-0.8, 0.94), (-0.16, 0.5)), g.poly((0.5, 0.3), (0.8, 0.94), (0.16, 0.5)))
        flames = g.poly((-0.42, -0.5), (-0.32, -0.96), (-0.02, -0.72), (0.14, -1.0), (0.38, -0.7), (0.48, -0.48))
        core = g.poly((-0.22, -0.56), (-0.14, -0.86), (0.04, -0.7), (0.15, -0.9), (0.3, -0.58))
        eyes = union(g.circle(-0.25, 0.14, 0.1), g.circle(0.25, 0.14, 0.1))
        glints = union(g.circle(-0.22, 0.17, 0.035), g.circle(0.28, 0.17, 0.035))
        return [(ears, IRON_DARK), (g.box(0, 0.08, 0.56, 0.46, rnd=0.32), IRON), (g.box(0, 0.3, 0.5, 0.08, rnd=0.04), IRON_DARK),
                (flames, ORANGE), (core, FLAME), (g.circle(0, -0.3, 0.3), BRASS), (g.circle(0, -0.3, 0.18), BORE),
                (g.circle(0, -0.3, 0.08), EMBER), (eyes, EMBER), (glints, FLAME)]
    if name == "Skill_HeavyFlak":
        puffs = union(g.circle(-0.38, 0.3, 0.36), g.circle(-0.6, 0.12, 0.2), g.circle(0.38, 0.42, 0.3), g.circle(0.6, 0.28, 0.17),
                      g.circle(0.05, -0.38, 0.4), g.circle(-0.26, -0.56, 0.22), g.circle(0.36, -0.56, 0.22))
        stars = union(g.star(-0.38, 0.3, 0.3, 0.12, 8), g.star(0.38, 0.42, 0.24, 0.1, 8, 0.3), g.star(0.05, -0.38, 0.34, 0.14, 9, 0.1))
        cores = union(g.circle(-0.38, 0.3, 0.09), g.circle(0.38, 0.42, 0.07), g.circle(0.05, -0.38, 0.11))
        return [(puffs, IRON_DARK), (stars, ORANGE), (cores, FLAME)]
    if name == "Skill_LightningBolt":
        sparks = union(g.star(-0.21, -0.87, 0.24, 0.07, 4), g.star(0.62, 0.62, 0.18, 0.05, 4), g.star(-0.62, 0.38, 0.14, 0.04, 4))
        return [(_bolt(g, 0.95), SPARK), (sparks, WHITE)]
    if name == "Skill_Squall":
        rain = union(g.line(-0.45, -0.08, -0.6, -0.5, 0.055), g.line(-0.12, -0.12, -0.27, -0.54, 0.055), g.line(0.42, -0.08, 0.27, -0.5, 0.055))
        bolt = g.poly((0.14, -0.02), (-0.08, -0.46), (0.06, -0.46), (-0.04, -0.9), (0.28, -0.34), (0.12, -0.34), (0.26, -0.02))
        return [(rain, CYAN), (bolt, SPARK), (_cloud(g, 0.32), SMOKE)]
    if name == "Skill_LanternVigil":
        # Odessa's silver lantern held high, pouring searing azure rays down and outward.
        rays = union(*(g.line(0.0, 0.1, 0.92 * np.sin(a), 0.1 - 0.92 * np.cos(a), 0.05) for a in (-1.05, -0.55, 0.0, 0.55, 1.05)))
        halo = g.circle(0.0, 0.1, 0.42)
        lantern = union(g.box(0.0, 0.08, 0.22, 0.28, rnd=0.07), g.box(0.0, 0.42, 0.13, 0.06), g.box(0.0, -0.24, 0.16, 0.05))
        handle = clip(g.ring(0.0, 0.58, 0.14, 0.045), g.box(0.0, 0.72, 0.2, 0.14))
        flame = union(g.circle(0.0, -0.02, 0.09), g.poly((-0.085, 0.0), (-0.03, 0.2), (0.0, 0.12), (0.04, 0.26), (0.085, 0.0)))
        return [(rays, CYAN), (halo, GLASS), (handle, STEEL), (lantern, STEEL), (g.box(0.0, 0.06, 0.14, 0.2, rnd=0.05), CYAN), (flame, WHITE)]
    if name == "Skill_MatronRebuke":
        # Odessa's forager staff swung down overhead, her silver lantern swinging from its crook, stars for the stun.
        staff = g.line(-0.66, -0.78, 0.4, 0.5, 0.075)
        crook = clip(g.ring(0.5, 0.36, 0.17, 0.065), g.box(0.5, 0.5, 0.22, 0.16))
        lantern = union(g.box(0.58, -0.04, 0.16, 0.2, rnd=0.05), g.box(0.58, 0.2, 0.08, 0.05))
        chain = g.line(0.64, 0.38, 0.58, 0.24, 0.025)
        glow = g.box(0.58, -0.04, 0.09, 0.13, rnd=0.04)
        stars = union(g.star(-0.42, 0.5, 0.2, 0.08, 5), g.star(-0.02, 0.78, 0.14, 0.055, 5), g.star(-0.72, 0.12, 0.13, 0.05, 5))
        return [(stars, GOLD), (staff, BROWN), (crook, BROWN), (chain, STEEL), (lantern, STEEL), (glow, PALE)]
    if name == "Skill_Hurricane":
        # Tobin's hurricane: a black thundercloud dropping a twisting funnel, with driving rain and a lightning fork.
        funnel = union(*(g.line(x - w, y, x + w, y, 0.075) for x, y, w in
                         ((0.0, 0.08, 0.4), (0.07, -0.16, 0.3), (-0.02, -0.39, 0.21), (0.06, -0.6, 0.13), (0.11, -0.79, 0.06))))
        rain = union(g.line(-0.58, -0.06, -0.74, -0.46, 0.045), g.line(-0.4, -0.3, -0.56, -0.7, 0.045), g.line(-0.78, -0.42, -0.9, -0.72, 0.045))
        bolt = g.poly((0.62, 0.02), (0.44, -0.32), (0.56, -0.32), (0.46, -0.72), (0.78, -0.22), (0.64, -0.22), (0.76, 0.02))
        return [(rain, CYAN), (funnel, PALE_STORM), (bolt, SPARK), (_cloud(g, 0.46), STORM_CLOUD)]
    if name == "Skill_Tailwind":
        lines = union(g.line(-0.86, 0.36, -0.22, 0.36, 0.06), g.line(-0.92, 0.0, -0.32, 0.0, 0.06), g.line(-0.86, -0.36, -0.22, -0.36, 0.06))
        chevrons = union(_side_chevron(g, 0.06, 0, 0.46, True, t=0.11), _side_chevron(g, 0.52, 0, 0.46, True, t=0.11))
        return [(lines, CYAN), (chevrons, WHITE)]
    if name == "Skill_Backstab":
        drop = union(g.circle(-0.56, -0.7, 0.12), g.poly((-0.56, -0.42), (-0.675, -0.66), (-0.445, -0.66)))
        moon = cut(g.circle(-0.5, 0.5, 0.28), g.circle(-0.38, 0.6, 0.24))
        return [(moon, PALE), (_sword(g, 0.64, 0.72, -0.38, -0.36), WHITE), (drop, RED)]
    if name == "Skill_SmokeBomb":
        puffs = union(g.circle(-0.52, -0.42, 0.3), g.circle(-0.12, -0.56, 0.32), g.circle(0.34, -0.44, 0.32), g.circle(-0.66, -0.12, 0.2), g.circle(0.62, -0.14, 0.2))
        stars = union(g.star(-0.52, 0.56, 0.18, 0.07, 5), g.star(0.56, 0.52, 0.18, 0.07, 5))
        return [(g.line(0.1, 0.12, 0.28, 0.4, 0.04), STEEL), (g.circle(-0.04, -0.06, 0.38), IRON_DARK), (g.circle(-0.16, 0.06, 0.08), STEEL),
                (puffs, SMOKE), (g.star(0.32, 0.48, 0.22, 0.08, 6), ORANGE), (stars, GOLD)]
    if name == "Skill_SetCharge":
        sticks = union(g.box(-0.3, -0.16, 0.14, 0.5, rnd=0.07), g.box(0.0, -0.16, 0.14, 0.5, rnd=0.07), g.box(0.3, -0.16, 0.14, 0.5, rnd=0.07))
        return [(sticks, RED), (g.box(0, -0.06, 0.5, 0.08), IRON_DARK), (g.line(0.0, 0.34, 0.24, 0.6, 0.035), STEEL),
                (g.star(0.32, 0.68, 0.26, 0.09, 6), ORANGE), (g.circle(0.32, 0.68, 0.08), FLAME)]
    if name == "Skill_DarkMending":
        ring = g.ring(0, 0, 0.74, 0.06)
        motes = union(*(g.circle(0.74 * np.sin(a), 0.74 * np.cos(a), 0.09) for a in (0.4, 2.0, 3.6, 5.2)))
        cross = union(g.box(0, 0, 0.2, 0.56, rnd=0.06), g.box(0, 0, 0.56, 0.2, rnd=0.06))
        core = union(g.box(0, 0, 0.08, 0.42), g.box(0, 0, 0.42, 0.08))
        return [(ring, VIOLET), (motes, WHITE), (cross, WHITE), (core, VIOLET)]
    if name == "Skill_VeilOfLife":
        veil = clip(g.ring(0, -0.24, 0.86, 0.07), g.box(0, 0.4, 1.0, 0.64))
        plus = union(g.box(0, 0.78, 0.05, 0.15), g.box(0, 0.78, 0.15, 0.05))
        return [(veil, MINT), (plus, MINT), (_bust(g, -0.42, 0.6), STEEL), (_bust(g, 0.42, 0.6), STEEL), (_bust(g, 0, 0.78), WHITE)]
    if name == "Skill_RaiseTheFallen":
        arrow = union(g.line(0, -0.48, 0, 0.42, 0.09), _chevron(g, 0, 0.52, 0.34, t=0.1))
        sparkles = union(g.star(-0.5, 0.3, 0.18, 0.06, 4), g.star(0.5, 0.0, 0.14, 0.05, 4), g.star(0.42, 0.62, 0.11, 0.04, 4))
        return [(g.box(0, -0.62, 0.72, 0.07, rnd=0.03), STEEL), (_skull(g, -0.46, -0.36, 0.34), STEEL), (arrow, WHITE), (sparkles, MINT)]
    if name == "Skill_Scattershot":
        trails = union(g.line(-0.62, -0.62, 0.6, 0.06, 0.035), g.line(-0.62, -0.62, 0.42, 0.42, 0.035), g.line(-0.62, -0.62, 0.06, 0.6, 0.035))
        pellets = union(g.circle(0.62, 0.06, 0.14), g.circle(0.44, 0.44, 0.14), g.circle(0.06, 0.62, 0.14))
        return [(trails, PALE), (g.star(-0.62, -0.62, 0.34, 0.13, 7), ORANGE), (pellets, BRASS)]
    if name == "Skill_MarkWeakPoint":
        # A red reticle on a cracked shield: the armour's weak spot, found and marked.
        shield = g.poly((-0.2, 0.62), (0.34, 0.44), (0.3, -0.18), (-0.2, -0.8), (-0.7, -0.18), (-0.74, 0.44))
        crack = union(g.line(-0.2, 0.62, -0.3, 0.2, 0.04), g.line(-0.3, 0.2, -0.12, -0.04, 0.04), g.line(-0.12, -0.04, -0.28, -0.4, 0.04))
        ticks = union(g.line(0.3, 0.86, 0.3, 0.6, 0.05), g.line(0.3, -0.06, 0.3, 0.2, 0.05), g.line(0.64, 0.4, 0.88, 0.4, 0.05), g.line(-0.04, 0.4, -0.28, 0.4, 0.05))
        return [(shield, STEEL), (crack, IRON_DARK), (union(g.ring(0.3, 0.4, 0.28, 0.06), ticks), RED), (g.circle(0.3, 0.4, 0.07), RED)]
    if name == "Skill_BelayingPin":
        body = union(g.line(-0.3, -0.3, 0.34, 0.34, 0.17), g.circle(0.38, 0.38, 0.2))
        stars = union(g.star(-0.42, 0.52, 0.2, 0.08, 5), g.star(0.1, 0.74, 0.15, 0.06, 5), g.star(0.62, -0.26, 0.17, 0.07, 5))
        return [(stars, GOLD), (g.line(-0.78, -0.78, -0.32, -0.32, 0.08), BROWN_DARK), (g.circle(-0.36, -0.36, 0.13), BROWN_DARK), (body, BROWN)]
    if name == "Skill_QuickDraw":
        speed = union(g.line(-0.92, 0.5, -0.46, 0.5, 0.04), g.line(-0.86, 0.26, -0.52, 0.26, 0.04))
        grip = g.box(-0.32, -0.2, 0.15, 0.34, rot=-0.35, rnd=0.07)
        guard = clip(g.ring(-0.06, -0.06, 0.16, 0.04), g.box(-0.06, -0.24, 0.24, 0.18))
        return [(speed, PALE), (g.star(0.7, 0.24, 0.3, 0.11, 7), ORANGE), (grip, BROWN), (guard, IRON), (g.box(0.12, 0.24, 0.52, 0.12, rnd=0.04), IRON)]
    if name == "Skill_PatchUp":
        pad = g.box(0, 0, 0.2, 0.16, rot=0.6, rnd=0.04)
        cross = union(g.box(0, 0, 0.06, 0.15), g.box(0, 0, 0.15, 0.06))
        return [(g.box(0, 0, 0.7, 0.28, rot=0.6, rnd=0.13), PALE), (pad, WHITE), (cross, RED)]
    if name == "Skill_Omniheal":
        # Three red plus signs in a triangle, one for every ally: a heal for the whole party.
        def plus(cx, cy, r, w):
            return union(g.box(cx, cy, w, r, rnd=w * 0.35), g.box(cx, cy, r, w, rnd=w * 0.35))
        spots = ((0.0, 0.36, 0.34, 0.12), (-0.44, -0.4, 0.28, 0.1), (0.44, -0.4, 0.28, 0.1))
        rims = union(*(plus(x, y, r + 0.07, w + 0.07) for x, y, r, w in spots))
        crosses = union(*(plus(x, y, r, w) for x, y, r, w in spots))
        return [(rims, WHITE), (crosses, RED)]
    if name == "Skill_SmellingSalts":
        bottle = union(g.box(0, -0.28, 0.36, 0.4, rnd=0.14), g.box(0, 0.22, 0.13, 0.16))
        liquid = clip(g.box(0, -0.28, 0.28, 0.32, rnd=0.1), g.box(0, -0.48, 0.4, 0.22))
        wisps = union(g.line(0.06, 0.56, 0.3, 0.84, 0.045), g.line(-0.08, 0.56, -0.34, 0.86, 0.045), g.line(0.0, 0.6, 0.02, 0.92, 0.04))
        return [(wisps, PALE), (bottle, GLASS), (liquid, MINT), (g.box(0, 0.42, 0.16, 0.08, rnd=0.03), BROWN), (g.circle(-0.14, -0.08, 0.06), WHITE)]
    if name == "Skill_StaticSnare":
        points = [(0.66 * np.sin(a), 0.66 * np.cos(a)) for a in np.arange(6) * np.pi / 3]
        web = union(g.ring(0, 0, 0.66, 0.04), g.ring(0, 0, 0.36, 0.035), *(g.line(0, 0, x, y, 0.035) for x, y in points))
        nodes = union(*(g.circle(x, y, 0.08) for x, y in points))
        return [(web, CYAN), (nodes, WHITE), (_bolt(g, 0.42), SPARK)]
    if name == "Skill_ShadowSpear":
        # Dr. Thorne's black spear in flight, its barbed head edged in violet light.
        def along(t, side=0.0):
            """A point t of the way from butt to tip, side across the shaft."""
            return (-0.82 + 1.64 * t - side * 0.7071, -0.82 + 1.64 * t + side * 0.7071)
        head = g.poly(along(1.02), along(0.7, 0.26), along(0.6, 0.15), along(0.56, 0.0), along(0.6, -0.15), along(0.7, -0.26))
        core = g.poly(along(0.92), along(0.7, 0.15), along(0.62, 0.0), along(0.7, -0.15))
        barbs = union(g.poly(along(0.6, 0.12), along(0.5, 0.26), along(0.56, 0.06)), g.poly(along(0.6, -0.12), along(0.5, -0.26), along(0.56, -0.06)))
        glow = g.line(*along(0.0), *along(0.6), 0.13)
        shaft = g.line(*along(0.0), *along(0.6), 0.07)
        wisps = union(g.line(*along(0.1, 0.18), *along(0.3, 0.12), 0.03), g.line(*along(0.2, -0.2), *along(0.42, -0.13), 0.03))
        sparks = union(g.star(-0.5, 0.42, 0.16, 0.05, 4), g.star(0.46, -0.48, 0.13, 0.04, 4))
        return [(glow, VIOLET), (wisps, VIOLET), (sparks, WHITE), (shaft, BORE), (head, VIOLET), (barbs, BORE), (core, BORE)]
    if name == "Skill_SevenSpears":
        # Seven silver spears fanned in a crown, wreathed in swirling black smoke.
        smoke_back_halo = union(
            g.circle(-0.66, 0.24, 0.26), g.circle(-0.42, 0.52, 0.28), g.circle(-0.14, 0.68, 0.3),
            g.circle(0.14, 0.68, 0.3), g.circle(0.42, 0.52, 0.28), g.circle(0.66, 0.24, 0.26),
            g.circle(-0.7, -0.14, 0.25), g.circle(0.7, -0.14, 0.25),
            g.circle(-0.56, -0.48, 0.24), g.circle(0.56, -0.48, 0.24),
            g.circle(-0.28, -0.52, 0.24), g.circle(0.28, -0.52, 0.24), g.circle(0.0, -0.2, 0.32),
            g.line(-0.86, 0.44, -0.52, 0.78, 0.09), g.line(0.86, 0.44, 0.52, 0.78, 0.09),
            g.line(-0.84, -0.48, -0.52, -0.74, 0.085), g.line(0.84, -0.48, 0.52, -0.74, 0.085),
        )
        smoke_back = union(
            g.circle(-0.66, 0.24, 0.21), g.circle(-0.42, 0.52, 0.23), g.circle(-0.14, 0.68, 0.25),
            g.circle(0.14, 0.68, 0.25), g.circle(0.42, 0.52, 0.23), g.circle(0.66, 0.24, 0.21),
            g.circle(-0.7, -0.14, 0.2), g.circle(0.7, -0.14, 0.2),
            g.circle(-0.56, -0.48, 0.19), g.circle(0.56, -0.48, 0.19),
            g.circle(-0.28, -0.52, 0.19), g.circle(0.28, -0.52, 0.19), g.circle(0.0, -0.2, 0.27),
            g.line(-0.84, 0.44, -0.54, 0.76, 0.062), g.line(0.84, 0.44, 0.54, 0.76, 0.062),
            g.line(-0.82, -0.48, -0.54, -0.72, 0.058), g.line(0.82, -0.48, 0.54, -0.72, 0.058),
        )
        sep_parts, shaft_parts, head_parts, highlight_parts = [], [], [], []
        for i in range(-3, 4):
            ang = i * 0.13
            ux, uy = np.sin(ang), np.cos(ang)
            sx, sy = uy, -ux
            tx, ty = i * 0.175, -0.78 + abs(i) * 0.135
            length = 1.02 - abs(i) * 0.025
            bx, by = tx + ux * length, ty + uy * length
            hx, hy = tx + ux * 0.36, ty + uy * 0.36
            nx, ny = tx + ux * 0.28, ty + uy * 0.28
            sep_parts.append(g.line(bx, by, hx, hy, 0.056))
            sep_parts.append(g.poly(
                (tx - ux * 0.035, ty - uy * 0.035),
                (hx + sx * 0.102, hy + sy * 0.102),
                (nx, ny),
                (hx - sx * 0.102, hy - sy * 0.102),
            ))
            shaft_parts.append(g.line(bx, by, nx, ny, 0.032))
            head_parts.append(g.poly(
                (tx, ty),
                (hx + sx * 0.076, hy + sy * 0.076),
                (nx, ny),
                (hx - sx * 0.076, hy - sy * 0.076),
            ))
            highlight_parts.append(g.poly(
                (tx, ty),
                (hx + sx * 0.076, hy + sy * 0.076),
                (nx, ny),
            ))
        # Soft billowing black smoke wisps curling in front of the upper shafts (clear of all 7 spearheads).
        smoke_front_halo = union(
            g.circle(-0.56, 0.18, 0.14), g.circle(-0.4, 0.25, 0.115),
            g.circle(0.56, 0.18, 0.14), g.circle(0.4, 0.25, 0.115),
            g.circle(-0.04, 0.28, 0.125), g.circle(0.08, 0.24, 0.105),
        )
        smoke_front = union(
            g.circle(-0.56, 0.18, 0.11), g.circle(-0.4, 0.25, 0.09),
            g.circle(0.56, 0.18, 0.11), g.circle(0.4, 0.25, 0.09),
            g.circle(-0.04, 0.28, 0.098), g.circle(0.08, 0.24, 0.08),
        )
        return [
            (smoke_back_halo, IRON_DARK),
            (smoke_back, BORE),
            (union(*sep_parts), INK),
            (union(*shaft_parts), STEEL),
            (union(*head_parts), STEEL),
            (union(*highlight_parts), WHITE),
            (smoke_front_halo, IRON_DARK),
            (smoke_front, BORE),
        ]
    if name == "Skill_CutlassFury":
        # Three cuts in a row: three slash trails stacked across a cutlass.
        trails = union(*(clip(cut(g.circle(0.1, cy - 0.5, 0.9), g.circle(0.24, cy - 0.66, 0.84)), g.box(0.1, cy + 0.15, 0.95, 0.3)) for cy in (0.42, 0.04, -0.34)))
        return [(trails, PALE), (_sword(g, -0.66, -0.74, 0.66, 0.66), WHITE), (g.star(0.62, 0.62, 0.2, 0.07, 4), GOLD)]
    if name == "Skill_AirSupport":
        # A gunship overhead with its broadside going off, and the shot falling.
        flashes = union(g.star(-0.42, 0.06, 0.2, 0.08, 7), g.star(0.0, 0.02, 0.2, 0.08, 7, 0.2), g.star(0.42, 0.06, 0.2, 0.08, 7, 0.1))
        trails = union(g.line(-0.42, -0.1, -0.56, -0.62, 0.03), g.line(0.0, -0.12, -0.06, -0.66, 0.03), g.line(0.42, -0.1, 0.48, -0.62, 0.03))
        balls = union(g.circle(-0.58, -0.7, 0.09), g.circle(-0.06, -0.74, 0.09), g.circle(0.5, -0.7, 0.09))
        return [(_ship(g, 0.16), STEEL), (g.box(0, 0.78, 0.56, 0.05), IRON_DARK), (trails, PALE), (flashes, ORANGE), (balls, IRON_DARK)]
    if name == "Skill_PiratesWrath":
        # Two thrown blades spinning in, then the third swung straight up in a great arc.
        arc = clip(cut(g.circle(-0.1, -0.2, 0.86), g.circle(-0.22, -0.2, 0.76)), g.box(0.4, 0.1, 0.5, 0.9))
        motion = union(g.line(-0.98, 0.5, -0.76, 0.56, 0.03), g.line(-0.98, -0.04, -0.76, 0.0, 0.03))
        return [(arc, PALE), (motion, PALE), (_sword(g, -0.78, 0.5, 0.06, 0.8), STEEL), (_sword(g, -0.78, -0.06, 0.02, 0.2), STEEL),
                (_sword(g, 0.32, -0.86, 0.54, 0.82), WHITE), (g.star(0.6, 0.8, 0.18, 0.06, 4), GOLD)]
    if name == "Skill_GatlingGun":
        # A gatling side on, barrels blazing, a stream of shots spraying out wide.
        barrels = union(g.box(0.18, 0.12, 0.42, 0.035), g.box(0.18, 0.0, 0.42, 0.035), g.box(0.18, -0.12, 0.42, 0.035))
        clamps = union(g.box(-0.05, 0.0, 0.035, 0.17), g.box(0.42, 0.0, 0.035, 0.17))
        body = union(g.box(-0.42, 0.0, 0.2, 0.17, rnd=0.04), g.line(-0.5, -0.12, -0.62, -0.48, 0.07))
        drum = g.circle(-0.42, 0.3, 0.15)
        shots = union(*(g.line(0.66 + 0.06 * k, 0.08 * (k - 1.5), 0.92, 0.26 * (k - 1.5), 0.025) for k in range(4)))
        return [(shots, PALE), (g.star(0.64, 0.0, 0.26, 0.1, 8), ORANGE), (g.star(0.64, 0.0, 0.13, 0.05, 8), FLAME),
                (drum, BRASS), (body, IRON), (barrels, STEEL), (clamps, BRASS)]
    if name == "Skill_BombCharge":
        # A lit bomb over a blast, with the gold visor of the fireproof suit behind it.
        helmet = union(g.circle(0.34, 0.32, 0.4), g.box(0.34, 0.0, 0.4, 0.22, rnd=0.1))
        visor = g.box(0.3, 0.32, 0.24, 0.14, rnd=0.04)
        bomb_body = g.circle(-0.22, -0.2, 0.42)
        cap = g.box(-0.04, 0.18, 0.1, 0.07, rot=-0.6)
        fuse = union(g.line(0.0, 0.24, 0.08, 0.42, 0.03), g.line(0.08, 0.42, 0.04, 0.58, 0.03))
        return [(g.star(-0.2, -0.24, 0.92, 0.5, 10, 0.15), ORANGE), (helmet, STEEL), (visor, GOLD), (bomb_body, IRON_DARK),
                (g.circle(-0.36, -0.06, 0.08), IRON), (cap, BRASS), (fuse, BROWN), (g.star(0.04, 0.6, 0.16, 0.06, 6), FLAME)]
    if name == "Skill_GaleSlash":
        # Three crescent blades of wind, one behind another, cutting in from the left.
        blades = [clip(cut(g.circle(cx, cy, 0.62), g.circle(cx - 0.2, cy, 0.56)), g.box(cx + 0.4, cy, 0.4, 0.62)) for cx, cy in ((-0.38, 0.0), (-0.02, 0.0), (0.34, 0.0))]
        trails = union(g.line(-0.92, 0.42, -0.55, 0.42, 0.03), g.line(-0.95, 0.0, -0.6, 0.0, 0.03), g.line(-0.92, -0.42, -0.55, -0.42, 0.03))
        return [(trails, CYAN), (blades[0], CYAN), (blades[1], CYAN), (blades[2], WHITE)]
    if name == "Skill_EnergySong":
        # A lyre singing out notes that rise as a doubled arrow: two turns for the next ally.
        lyre = union(clip(g.ring(-0.36, -0.12, 0.38, 0.07), g.box(-0.36, 0.06, 0.45, 0.32)), g.box(-0.36, -0.36, 0.3, 0.07), g.box(-0.36, 0.26, 0.38, 0.05))
        strings = union(g.line(-0.5, -0.32, -0.5, 0.24, 0.015), g.line(-0.36, -0.32, -0.36, 0.24, 0.015), g.line(-0.22, -0.32, -0.22, 0.24, 0.015))
        note = union(g.circle(0.12, 0.2, 0.1), g.line(0.2, 0.22, 0.2, 0.62, 0.03), g.poly((0.2, 0.62), (0.36, 0.48), (0.2, 0.52)))
        arrows = union(_chevron(g, 0.52, -0.06, 0.24, t=0.08), _chevron(g, 0.52, -0.36, 0.24, t=0.08))
        return [(lyre, BRASS), (strings, PALE), (note, GOLD), (arrows, WHITE)]
    if name == "Skill_StormBallad":
        # A tornado of wind with music notes caught spinning in it.
        bands = union(*(g.box(x, y, half, 0.075, rnd=0.07) for x, y, half in ((0.0, 0.6, 0.62), (0.1, 0.36, 0.5), (-0.04, 0.12, 0.4), (0.08, -0.12, 0.3), (-0.02, -0.34, 0.2), (0.06, -0.54, 0.11))))
        notes = union(g.circle(-0.56, 0.16, 0.08), g.line(-0.5, 0.18, -0.5, 0.46, 0.025), g.circle(0.5, -0.14, 0.08), g.line(0.56, -0.12, 0.56, 0.16, 0.025), g.poly((0.56, 0.16), (0.68, 0.06), (0.56, 0.08)))
        return [(bands, CYAN), (notes, GOLD)]
    if name == "Skill_PoisonArrows":
        # A volley of green-fletched arrows raining down to the right, venom dripping from the heads.
        shafts, heads, fletches = [], [], []
        for k, (x, y) in enumerate(((-0.62, 0.62), (-0.3, 0.74), (-0.66, 0.24), (-0.3, 0.36), (0.02, 0.48))):
            ex, ey = x + 0.62, y - 0.62
            shafts.append(g.line(x, y, ex, ey, 0.03))
            heads.append(g.poly((ex + 0.16, ey - 0.16), (ex - 0.1, ey + 0.02), (ex - 0.02, ey - 0.02), (ex + 0.02, ey + 0.1 - 0.12)))
            heads.append(g.poly((ex + 0.16, ey - 0.16), (ex - 0.02, ey + 0.1), (ex - 0.02, ey - 0.02)))
            fletches.append(g.poly((x, y), (x - 0.14, y + 0.02), (x - 0.04, y - 0.06)))
            fletches.append(g.poly((x, y), (x - 0.02, y + 0.14), (x + 0.06, y + 0.04)))
        drops = union(g.circle(0.5, -0.5, 0.06), g.circle(0.16, -0.62, 0.05))
        return [(union(*fletches), GREEN), (union(*shafts), PALE), (union(*heads), MINT), (drops, MINT)]
    if name == "Skill_DaggerDance":
        # A hooded shadow with burning red eyes, a dagger flashing at each side of it.
        hood = union(g.poly((0.0, 0.86), (0.42, 0.24), (0.36, -0.36), (-0.36, -0.36), (-0.42, 0.24)), g.circle(0, 0.06, 0.4))
        face = g.circle(0, 0.02, 0.26)
        eyes = union(g.box(-0.11, 0.06, 0.07, 0.03, rot=-0.3), g.box(0.11, 0.06, 0.07, 0.03, rot=0.3))
        return [(_sword(g, -0.86, -0.7, -0.5, 0.2), STEEL), (_sword(g, 0.86, -0.7, 0.5, 0.2), STEEL), (hood, IRON_DARK), (face, INK), (eyes, RED)]
    if name == "Skill_Fireball":
        # A ball of fire streaking up and to the right, its flames trailing behind it.
        tail = union(g.poly((0.3, 0.3), (-0.86, -0.5), (-0.5, -0.86)), g.poly((0.22, 0.38), (-0.7, -0.2), (-0.3, -0.1)), g.poly((0.38, 0.22), (-0.2, -0.7), (-0.1, -0.3)))
        inner = union(g.poly((0.3, 0.3), (-0.56, -0.36), (-0.36, -0.56)))
        return [(tail, ORANGE), (inner, FLAME), (g.circle(0.3, 0.3, 0.38), ORANGE), (g.circle(0.34, 0.34, 0.26), FLAME), (g.circle(0.38, 0.38, 0.12), WHITE)]
    if name == "Skill_ElectricCyclone":
        # A storm cloud swirling over three bolts.
        cloud = union(g.circle(-0.42, 0.42, 0.3), g.circle(0.0, 0.56, 0.38), g.circle(0.44, 0.42, 0.28), g.box(0, 0.28, 0.66, 0.16, rnd=0.15))
        swirl = clip(g.ring(0.0, 0.42, 0.2, 0.05), g.box(0.0, 0.52, 0.3, 0.12))
        bolts = union(*(g.poly((x + 0.06, 0.16), (x - 0.12, -0.3), (x + 0.0, -0.3), (x - 0.1, -0.86), (x + 0.16, -0.2), (x + 0.04, -0.2), (x + 0.16, 0.16)) for x in (-0.46, 0.0, 0.44)))
        return [(bolts, SPARK), (cloud, IRON), (swirl, CYAN)]
    if name == "Skill_Gunslinger":
        # Two pistols crossed muzzles-out, both firing.
        def pistol(sign):
            barrel = g.box(sign * 0.12, 0.3, 0.42, 0.075, rot=sign * 0.5, rnd=0.03)
            grip = g.box(sign * -0.27, -0.06, 0.1, 0.22, rot=sign * 0.75, rnd=0.05)
            return barrel, grip
        rb, rg = pistol(1)
        lb, lg = pistol(-1)
        flashes = union(g.star(0.62, 0.62, 0.24, 0.09, 7), g.star(-0.62, 0.62, 0.24, 0.09, 7, 0.2))
        return [(flashes, ORANGE), (union(rg, lg), BROWN), (union(rb, lb), STEEL), (union(g.circle(0.62, 0.62, 0.08), g.circle(-0.62, 0.62, 0.08)), FLAME)]
    if name == "Skill_HiddenCannon":
        # A cannon rising out of an open trap door, firing.
        hatch = g.box(0, -0.6, 0.7, 0.14, rnd=0.03)
        hole = g.box(0, -0.6, 0.56, 0.08)
        lid = g.box(-0.62, -0.2, 0.06, 0.42, rot=0.25, rnd=0.02)
        barrel = union(g.line(-0.18, -0.38, 0.42, 0.22, 0.13), g.circle(-0.2, -0.4, 0.15))
        mouth = g.circle(0.44, 0.24, 0.12)
        return [(g.star(0.6, 0.4, 0.34, 0.14, 8), ORANGE), (g.star(0.6, 0.4, 0.17, 0.07, 8), FLAME), (hatch, BROWN), (hole, INK), (lid, BROWN),
                (barrel, IRON), (mouth, IRON_DARK)]
    if name == "Skill_Mutiny":
        # Two cutlasses clashing over a trap door: the crew turned on itself.
        hatch = union(g.box(0, -0.66, 0.6, 0.12, rnd=0.03))
        return [(hatch, BROWN), (g.box(0, -0.66, 0.48, 0.07), INK), (_sword(g, -0.72, -0.4, 0.5, 0.74), WHITE), (_sword(g, 0.72, -0.4, -0.5, 0.74), STEEL),
                (g.star(0, 0.34, 0.24, 0.08, 8), GOLD), (g.box(0.66, 0.5, 0.05, 0.16, rnd=0.02), RED), (g.circle(0.66, 0.24, 0.05), RED)]
    if name == "Skill_Necromancy":
        # Three dead pirates rising out of a violet mist, eyes lit green, the middle one in a tricorn.
        mist = union(g.circle(-0.56, -0.72, 0.22), g.circle(-0.2, -0.78, 0.26), g.circle(0.2, -0.78, 0.26), g.circle(0.56, -0.72, 0.22))
        layers = []
        for cx, cy, s in ((-0.55, 0.02, 0.42), (0.55, 0.02, 0.42)):
            layers += [(_skull(g, cx, cy, s), PALE), (union(g.circle(cx - 0.2 * s, cy + 0.04 * s, 0.07 * s), g.circle(cx + 0.2 * s, cy + 0.04 * s, 0.07 * s)), MINT)]
        cx, cy, s = 0.0, -0.12, 0.62
        # Front on, a tricorn is a low crown between two brim points cocked up at the sides.
        hat = g.poly((-0.72, 0.58), (-0.36, 0.2), (0.0, 0.13), (0.36, 0.2), (0.72, 0.58), (0.42, 0.42), (0.22, 0.58), (0.0, 0.64), (-0.22, 0.58), (-0.42, 0.42))
        trim = union(g.line(-0.68, 0.54, -0.36, 0.2, 0.03), g.line(-0.36, 0.2, 0.0, 0.14, 0.03), g.line(0.0, 0.14, 0.36, 0.2, 0.03), g.line(0.36, 0.2, 0.68, 0.54, 0.03))
        layers += [(_skull(g, cx, cy, s), WHITE), (union(g.circle(cx - 0.2 * s, cy + 0.04 * s, 0.07 * s), g.circle(cx + 0.2 * s, cy + 0.04 * s, 0.07 * s)), MINT),
                   (hat, IRON_DARK), (trim, GOLD), (mist, VIOLET)]
        return layers
    if name == "Skill_Concoction":
        bottle = union(g.circle(0, -0.15, 0.45), g.box(0, 0.35, 0.2, 0.45, rnd=0.04), g.box(0, 0.58, 0.28, 0.1, rnd=0.03))
        liquid = g.circle(0, -0.18, 0.36)
        bubbles = union(g.circle(-0.15, -0.15, 0.08), g.circle(0.12, -0.05, 0.06), g.circle(-0.02, 0.1, 0.05))
        cross = union(g.box(0, -0.18, 0.12, 0.32, rnd=0.02), g.box(0, -0.18, 0.32, 0.12, rnd=0.02))
        sparkles = union(g.star(-0.52, 0.42, 0.16, 0.06, 4), g.star(0.52, 0.38, 0.18, 0.07, 4))
        return [(sparkles, GOLD), (bottle, STEEL), (liquid, MINT), (cross, WHITE), (bubbles, PALE)]
    if name == "Skill_PoisonSmog":
        gas = union(g.circle(-0.45, 0.35, 0.36), g.circle(0.0, 0.52, 0.42), g.circle(0.46, 0.32, 0.34),
                    g.circle(-0.25, -0.05, 0.28), g.circle(0.28, -0.02, 0.3))
        skull = _skull(g, 0, 0.35, 0.4)
        shards = union(g.poly((-0.35, -0.65), (-0.1, -0.4), (-0.05, -0.7)),
                       g.poly((0.1, -0.68), (0.35, -0.42), (0.42, -0.72)),
                       g.poly((-0.15, -0.8), (0.15, -0.8), (0.0, -0.55)))
        drops = union(g.circle(-0.2, -0.45, 0.06), g.circle(0.2, -0.42, 0.05))
        return [(gas, GREEN), (skull, MINT), (shards, STEEL), (drops, MINT)]
    if name == "Skill_Massacure":
        # Wren's conjured chainsaw of living shadow: an obsidian saw in a violet aura, its chain glowing, trailing wisps.
        bar = g.box(0.12, 0.12, 0.68, 0.22, rot=0.785, rnd=0.08)
        engine = g.box(-0.35, -0.35, 0.42, 0.34, rot=0.785, rnd=0.06)
        chain = cut(g.box(0.14, 0.14, 0.72, 0.26, rot=0.785, rnd=0.12), g.box(0.14, 0.14, 0.62, 0.16, rot=0.785, rnd=0.06))
        aura = union(g.box(0.12, 0.12, 0.84, 0.38, rot=0.785, rnd=0.2), g.box(-0.35, -0.35, 0.56, 0.48, rot=0.785, rnd=0.16))
        wisps = union(g.line(-0.86, -0.22, -0.58, 0.04, 0.035), g.line(-0.22, -0.86, 0.04, -0.58, 0.035), g.line(-0.66, -0.66, -0.9, -0.46, 0.03))
        sparks = union(g.star(0.48, 0.56, 0.22, 0.08, 6), g.star(0.62, 0.38, 0.18, 0.06, 5), g.star(0.26, 0.65, 0.15, 0.05, 4))
        return [(aura, VIOLET), (wisps, VIOLET), (sparks, WHITE), (engine, IRON_DARK), (bar, BORE), (chain, VIOLET),
                (g.circle(-0.35, -0.35, 0.12), VIOLET)]
    if name == "Skill_SquallLine":
        # Rachit's Squall Line: his brass-hilted cutlass racing a zig-zag streak through the enemy line, rain driving behind.
        streak = union(g.line(-0.86, 0.5, -0.36, -0.2, 0.06), g.line(-0.36, -0.2, 0.12, 0.42, 0.06), g.line(0.12, 0.42, 0.62, -0.32, 0.06))
        rain = union(g.line(-0.7, 0.86, -0.82, 0.62, 0.035), g.line(-0.28, 0.9, -0.4, 0.66, 0.035), g.line(0.62, 0.78, 0.5, 0.54, 0.035))
        hits = union(g.star(-0.36, -0.2, 0.17, 0.06, 5), g.star(0.12, 0.42, 0.17, 0.06, 5), g.star(0.62, -0.32, 0.17, 0.06, 5))
        return [(rain, CYAN), (streak, PALE), (hits, GOLD), (_sword(g, -0.5, -0.78, 0.74, 0.18), WHITE)]
    if name == "Skill_ThunderclapDraw":
        # Rachit's Thunderclap Draw: the cutlass flashing out of its scabbard in one long cut, a thunderclap burst behind.
        burst = g.star(0.34, 0.4, 0.58, 0.22, 12, 0.15)
        flash = union(g.line(-0.92, 0.06, 0.92, 0.5, 0.05), g.line(-0.7, -0.08, 0.6, 0.24, 0.025))
        scabbard = g.box(-0.46, -0.56, 0.4, 0.09, rot=0.3, rnd=0.08)
        return [(burst, SPARK), (flash, WHITE), (scabbard, BROWN_DARK), (_sword(g, -0.2, -0.42, 0.86, -0.06), WHITE)]
    if name == "Skill_RiftRain":
        # Thorne's Rift Rain: a violet tear in the sky dropping black void spears, point first.
        rift_glow = g.poly((-0.82, 0.62), (-0.4, 0.86), (-0.1, 0.74), (0.22, 0.92), (0.82, 0.66), (0.36, 0.42), (0.04, 0.54), (-0.36, 0.38))
        rift = g.poly((-0.66, 0.62), (-0.36, 0.74), (-0.08, 0.66), (0.22, 0.8), (0.64, 0.66), (0.32, 0.54), (0.02, 0.62), (-0.34, 0.52))
        drops = ((-0.44, 0.28, -0.42), (0.04, 0.36, -0.7), (0.48, 0.3, -0.36))
        glow = union(*(g.line(x, top, x, tip + 0.2, 0.1) for x, top, tip in drops))
        shafts = union(*(g.line(x, top, x, tip + 0.2, 0.045) for x, top, tip in drops))
        heads = union(*(g.poly((x - 0.12, tip + 0.26), (x, tip), (x + 0.12, tip + 0.26)) for x, top, tip in drops))
        sparks = union(g.star(0.04, -0.82, 0.16, 0.05, 6), g.star(-0.44, -0.54, 0.12, 0.04, 5), g.star(0.48, -0.48, 0.12, 0.04, 5))
        return [(rift_glow, VIOLET), (rift, BORE), (glow, VIOLET), (sparks, WHITE), (shafts, BORE), (heads, BORE)]
    if name == "Skill_LightningRod":
        # Odessa's great wrench hoisted as a lightning rod, a bolt striking its open jaw, coils crackling.
        handle = g.line(-0.3, -0.88, -0.02, 0.12, 0.1)
        head = cut(g.circle(0.02, 0.28, 0.27), union(g.box(0.06, 0.5, 0.11, 0.2, rot=-0.28), g.circle(0.05, 0.36, 0.11)))
        bolt = g.poly((0.5, 1.0), (0.2, 0.62), (0.36, 0.62), (0.08, 0.38), (0.6, 0.72), (0.44, 0.72), (0.78, 1.0))
        arcs = union(g.line(-0.42, 0.18, -0.6, 0.36, 0.03), g.line(-0.6, 0.36, -0.5, 0.48, 0.03), g.line(0.34, 0.06, 0.56, 0.0, 0.03), g.line(0.56, 0.0, 0.62, 0.16, 0.03))
        sparks = union(g.star(0.08, 0.5, 0.2, 0.06, 6), g.star(-0.7, 0.58, 0.12, 0.04, 4), g.star(0.72, -0.12, 0.12, 0.04, 4))
        return [(arcs, CYAN), (bolt, SPARK), (handle, BRASS), (head, BRASS), (sparks, WHITE)]
    if name == "Skill_LanternLance":
        # Odessa's silver lantern firing one searing lance of azure light at a single foe.
        beam = g.line(-0.36, -0.2, 0.84, 0.5, 0.12)
        core = g.line(-0.36, -0.2, 0.84, 0.5, 0.045)
        burst = g.star(0.72, 0.43, 0.32, 0.11, 8, 0.2)
        lantern = union(g.box(-0.52, -0.34, 0.2, 0.26, rnd=0.07), g.box(-0.52, -0.02, 0.12, 0.06), g.box(-0.52, -0.64, 0.15, 0.05))
        handle = clip(g.ring(-0.52, 0.14, 0.13, 0.045), g.box(-0.52, 0.28, 0.2, 0.14))
        glass = g.box(-0.52, -0.34, 0.12, 0.18, rnd=0.05)
        flame = union(g.circle(-0.52, -0.42, 0.08), g.poly((-0.6, -0.4), (-0.55, -0.22), (-0.52, -0.3), (-0.48, -0.16), (-0.44, -0.4)))
        return [(beam, CYAN), (burst, CYAN), (core, WHITE), (handle, STEEL), (lantern, STEEL), (glass, CYAN), (flame, WHITE)]
    if name == "Skill_Impale":
        # A leaping downward thrust: the lance drives into the target in a burst of impact.
        burst = g.star(0.56, -0.56, 0.4, 0.15, 8, 0.2)
        leap = union(g.line(-0.92, 0.12, -0.62, 0.42, 0.04), g.line(-0.12, 0.92, 0.18, 0.62, 0.04))
        return [(leap, PALE), (burst, ORANGE), (g.star(0.56, -0.56, 0.2, 0.08, 8, 0.2), FLAME)] + _lance(g, -0.64, 0.64, 0.4, -0.4)
    if name == "Skill_Counter":
        # A braced spear stance: a guard arc turns the blow aside and an arrow swings back to strike.
        guard = clip(g.ring(-0.05, -0.05, 0.74, 0.07), g.box(-0.52, -0.52, 0.5, 0.5))
        back = clip(g.ring(0.1, 0.1, 0.62, 0.05), g.box(0.55, 0.1, 0.42, 0.42, rnd=0.0))
        arrow = g.poly((0.52, 0.66), (0.84, 0.6), (0.62, 0.36))
        clash = g.star(-0.56, -0.56, 0.24, 0.09, 6, 0.3)
        return [(guard, CYAN), (union(back, arrow), ORANGE), (clash, SPARK)] + _lance(g, -0.72, -0.56, 0.66, 0.66, pennant=False)
    if name == "Skill_Flurry":
        # A storm of jabs: the lance and two echoes of its point stabbing out ahead of it.
        echoes = union(g.poly((0.34, 0.62), (0.5, 0.74), (0.88, 0.6), (0.48, 0.5)),
                       g.poly((0.36, -0.22), (0.52, -0.1), (0.9, -0.24), (0.5, -0.34)))
        streaks = union(g.line(-0.36, 0.6, 0.26, 0.62, 0.04), g.line(-0.3, -0.24, 0.28, -0.22, 0.04))
        sparks = union(g.star(0.94, 0.62, 0.13, 0.05, 4), g.star(0.96, -0.24, 0.13, 0.05, 4))
        return [(streaks, CYAN), (echoes, PALE), (sparks, SPARK)] + _lance(g, -0.86, 0.12, 0.94, 0.2, pennant=False)
    if name == "Skill_ChopJab":
        shaft = g.line(-0.68, -0.58, 0.38, 0.48, 0.055)
        spear = g.poly((0.28, 0.38), (0.46, 0.56), (0.76, 0.78), (0.54, 0.48), (0.36, 0.3))
        axe = cut(g.poly((0.02, 0.42), (0.36, 0.24), (0.5, -0.14), (0.14, 0.02)), g.circle(-0.08, 0.08, 0.14))
        arc = clip(g.ring(0.15, 0.1, 0.68, 0.055), g.box(0.48, 0.1, 0.45, 0.7))
        jab = union(g.line(0.42, 0.72, 0.8, 0.86, 0.035), g.line(0.62, 0.36, 0.88, 0.54, 0.035))
        return [(arc, ORANGE), (jab, SPARK), (shaft, BROWN), (axe, GOLD), (spear, WHITE)]
    if name == "Skill_Javelin":
        shaft = g.line(-0.74, -0.66, 0.46, 0.48, 0.055)
        spear = g.poly((0.36, 0.38), (0.54, 0.56), (0.86, 0.84), (0.58, 0.42), (0.38, 0.3))
        axe = g.poly((0.12, 0.44), (0.4, 0.26), (0.44, -0.02), (0.18, 0.14))
        trails = union(g.line(-0.86, -0.22, -0.34, 0.28, 0.04), g.line(-0.32, -0.84, 0.22, -0.34, 0.04), g.line(-0.84, -0.52, -0.44, -0.14, 0.035))
        return [(trails, CYAN), (shaft, BROWN), (axe, GOLD), (spear, WHITE)]
    if name == "Skill_Helicopter":
        spin = union(
            clip(g.ring(0, 0, 0.72, 0.065), g.box(0, 0.34, 0.86, 0.48)),
            clip(g.ring(0, 0, 0.72, 0.065), g.box(0, -0.34, 0.86, 0.48)),
            g.poly((0.72, 0.02), (0.52, 0.26), (0.86, 0.24)),
            g.poly((-0.72, -0.02), (-0.52, -0.26), (-0.86, -0.24)),
        )
        shaft = g.line(-0.68, -0.04, 0.62, 0.04, 0.06)
        spear = g.poly((0.52, 0.12), (0.9, 0.04), (0.52, -0.04))
        axe = g.poly((0.18, 0.04), (0.5, 0.38), (0.64, 0.16), (0.34, -0.02))
        hub = g.circle(0, 0, 0.15)
        return [(spin, CYAN), (shaft, BROWN), (axe, GOLD), (spear, WHITE), (hub, IRON_DARK)]
    if name == "Skill_PoisonDart":
        # Angled wood-and-brass blowgun puffing a venom-tipped dart with poison droplets.
        tube = g.line(-0.78, -0.58, 0.08, 0.14, 0.075)
        bands = union(g.line(-0.74, -0.55, -0.62, -0.45, 0.09), g.line(-0.04, 0.04, 0.08, 0.14, 0.09))
        puff = union(g.circle(0.18, 0.22, 0.11), g.circle(0.28, 0.12, 0.07))
        dart_shaft = g.line(0.26, 0.28, 0.68, 0.64, 0.03)
        dart_tuft = g.poly((0.18, 0.22), (0.34, 0.26), (0.28, 0.36))
        dart_tip = g.poly((0.62, 0.68), (0.88, 0.82), (0.72, 0.56))
        drops = union(g.circle(0.76, 0.44, 0.065), g.circle(0.56, 0.74, 0.055), g.circle(0.86, 0.62, 0.045))
        return [(puff, SMOKE), (tube, BROWN), (bands, BRASS), (dart_tuft, GREEN), (dart_shaft, IRON_DARK), (dart_tip, MINT), (drops, GREEN)]
    if name == "Skill_GnomeHammer":
        # Oversized brown-and-tan cylindrical mallet mid-swing with golden impact burst and sweep arc.
        arc = clip(g.ring(-0.18, -0.18, 0.88, 0.075), g.box(-0.12, 0.38, 0.86, 0.56))
        handle = g.line(-0.72, -0.72, 0.12, 0.12, 0.075)
        barrel = g.box(0.22, 0.22, 0.30, 0.42, rot=0.785, rnd=0.08)
        bands = union(g.box(0.02, 0.42, 0.30, 0.06, rot=0.785), g.box(0.42, 0.02, 0.30, 0.06, rot=0.785))
        faces = union(g.box(-0.08, 0.52, 0.24, 0.065, rot=0.785, rnd=0.04), g.box(0.52, -0.08, 0.24, 0.065, rot=0.785, rnd=0.04))
        emblem = g.star(0.22, 0.22, 0.18, 0.08, 5)
        burst = g.star(0.68, -0.32, 0.28, 0.11, 6)
        return [(arc, ORANGE), (burst, SPARK), (handle, BROWN_DARK), (barrel, BROWN), (bands, BROWN_DARK), (faces, PALE), (emblem, GOLD)]
    if name == "Skill_GildedCascade":
        # Spotted toadstool mushroom silhouetted in front of a radiant golden explosion burst.
        blast_outer = g.star(0.0, 0.08, 0.90, 0.40, 10, rot=0.14)
        blast_mid = g.star(0.0, 0.08, 0.84, 0.46, 10, rot=0.45)
        blast_core = g.star(0.0, 0.06, 0.62, 0.34, 8, rot=0.22)
        sparkles = union(
            g.star(-0.68, 0.62, 0.13, 0.05, 4),
            g.star(0.70, 0.58, 0.14, 0.05, 4),
            g.star(-0.74, -0.44, 0.12, 0.04, 4),
            g.star(0.74, -0.42, 0.12, 0.04, 4),
        )
        stem = union(
            g.box(0.0, -0.35, 0.16, 0.36, rnd=0.06),
            g.circle(0.0, -0.66, 0.19),
        )
        gills = clip(g.circle(0.0, -0.02, 0.46), g.box(0.0, -0.06, 0.50, 0.08))
        cap = clip(g.circle(0.0, 0.02, 0.52), g.box(0.0, 0.31, 0.58, 0.31, rnd=0.04))
        spots = union(
            g.circle(-0.26, 0.18, 0.095),
            g.circle(0.24, 0.20, 0.09),
            g.circle(0.0, 0.38, 0.10),
            g.circle(-0.08, 0.12, 0.065),
            g.circle(0.14, 0.42, 0.055),
        )
        return [
            (blast_outer, ORANGE),
            (blast_mid, GOLD),
            (blast_core, FLAME),
            (sparkles, SPARK),
            (stem, PALE),
            (gills, GOLD_DARK),
            (cap, RED),
            (spots, WHITE),
        ]
    if name == "Skill_ArcCoil":
        # Rachit's hand coil: a copper Tesla coil on a brass base, one arc leaping from its crown to the right.
        base = g.box(-0.36, -0.74, 0.34, 0.1, rnd=0.04)
        column = g.box(-0.36, -0.22, 0.13, 0.46, rnd=0.05)
        windings = union(*(g.box(-0.36, y, 0.2, 0.035, rnd=0.03) for y in (-0.52, -0.38, -0.24, -0.1, 0.04, 0.18)))
        crown = g.circle(-0.36, 0.42, 0.22)
        arc = g.poly((-0.18, 0.5), (0.18, 0.66), (0.1, 0.42), (0.5, 0.52), (0.38, 0.22), (0.86, 0.12), (0.3, 0.1), (0.4, 0.3), (0.02, 0.24), (0.08, 0.44))
        sparks = union(g.star(0.84, 0.12, 0.2, 0.06, 4), g.star(-0.36, 0.42, 0.14, 0.05, 4, 0.4))
        return [(arc, SPARK), (base, BRASS), (column, IRON_DARK), (windings, EMBER), (crown, STEEL), (sparks, WHITE)]
    if name == "Skill_CoreInfusion":
        # A brass syringe of glowing lift-core fluid, a doubled arrow rising beside it: the next ally acts twice.
        barrel = g.box(-0.18, -0.06, 0.2, 0.5, rot=0.62, rnd=0.06)
        fluid = g.box(-0.11, -0.16, 0.13, 0.32, rot=0.62, rnd=0.04)
        plunger = union(g.line(-0.5, 0.42, -0.72, 0.72, 0.05), g.box(-0.76, 0.76, 0.18, 0.05, rot=0.62))
        needle = g.line(0.12, -0.5, 0.42, -0.9, 0.025)
        collar = g.box(0.1, -0.46, 0.13, 0.05, rot=0.62)
        arrows = union(_chevron(g, 0.56, 0.42, 0.24, t=0.08), _chevron(g, 0.56, 0.1, 0.24, t=0.08))
        glints = g.star(0.42, -0.86, 0.16, 0.05, 4)
        return [(barrel, GLASS), (fluid, CYAN), (plunger, BRASS), (collar, BRASS), (needle, STEEL), (arrows, WHITE), (glints, MINT)]
    if name == "Skill_LatticeOverload":
        # A lift-core shard caged in a brass hexagon lattice that is breaking apart in bolts on every side.
        hexes = []
        for k in range(6):
            a0, a1 = np.pi / 3 * k + np.pi / 6, np.pi / 3 * (k + 1) + np.pi / 6
            hexes.append(g.line(0.56 * np.cos(a0), 0.56 * np.sin(a0), 0.56 * np.cos(a1), 0.56 * np.sin(a1), 0.05))
            hexes.append(g.line(0.56 * np.cos(a0), 0.56 * np.sin(a0), 0.3 * np.cos(a0), 0.3 * np.sin(a0), 0.035))
        bolts = union(*(g.poly((0.6 * np.cos(a), 0.6 * np.sin(a)), (0.82 * np.cos(a + 0.12), 0.82 * np.sin(a + 0.12)),
                                (0.76 * np.cos(a - 0.04), 0.76 * np.sin(a - 0.04)), (0.96 * np.cos(a), 0.96 * np.sin(a)),
                                (0.7 * np.cos(a - 0.14), 0.7 * np.sin(a - 0.14)), (0.74 * np.cos(a + 0.02), 0.74 * np.sin(a + 0.02)))
                        for a in (np.pi / 6 + np.pi / 3 * k for k in range(6))))
        return [(bolts, SPARK), (union(*hexes), BRASS), (_crystal(g, 0.42), CYAN), (_crystal(g, 0.2, 0.04), WHITE)]
    if name == "Skill_UnleashedProtocol":
        # Three allies standing in a lift-core aura, a snapped shackle under them: everyone hastened.
        aura = g.star(0, 0.06, 0.92, 0.6, 12, 0.1)
        busts = union(_bust(g, -0.48, 0.5), _bust(g, 0.48, 0.5), _bust(g, 0.0, 0.66))
        cuff_l = cut(g.ring(-0.42, -0.66, 0.16, 0.05), g.box(-0.26, -0.66, 0.06, 0.06))
        cuff_r = cut(g.ring(0.42, -0.66, 0.16, 0.05), g.box(0.26, -0.66, 0.06, 0.06))
        links = union(g.box(-0.14, -0.66, 0.08, 0.04, rnd=0.03), g.box(0.14, -0.66, 0.08, 0.04, rnd=0.03))
        arrows = _chevron(g, 0, 0.76, 0.2, t=0.07)
        return [(aura, CYAN), (busts, IRON_DARK), (union(cuff_l, cuff_r, links), STEEL), (arrows, WHITE)]
    if name == "Skill_PrimeCascade":
        # The Prime Lift-Core cracking open overhead and pouring three falls of burning light onto the deck.
        burst = g.star(0, 0.5, 0.5, 0.26, 10, 0.2)
        falls = union(*(g.poly((x * 0.3, 0.36), (x * 0.82 - 0.1, -0.62), (x * 0.82, -0.5), (x * 0.82 + 0.1, -0.62), (x * 0.3 + 0.1, 0.36)) for x in (-1, 0, 1)))
        splashes = union(*(g.star(x * 0.82, -0.7, 0.22, 0.08, 6, 0.3) for x in (-1, 0, 1)))
        core = _crystal(g, 0.42, 0.52)
        crack = union(g.line(-0.1, 0.8, 0.06, 0.56, 0.025), g.line(0.06, 0.56, -0.08, 0.36, 0.025))
        return [(burst, ORANGE), (falls, FLAME), (splashes, SPARK), (core, CYAN), (crack, WHITE)]
    if name == "Skill_WarCinderRecharge":
        # A glowing armored furnace core surging with emerald repair energy and golden lightning arcs.
        core_frame = g.box(0.0, -0.04, 0.56, 0.62, rnd=0.14)
        caps = union(g.box(0.0, 0.60, 0.34, 0.08, rnd=0.03), g.box(0.0, -0.68, 0.38, 0.08, rnd=0.03))
        core_glow = g.box(0.0, -0.04, 0.40, 0.44, rnd=0.08)
        cross = union(g.box(0.0, -0.04, 0.14, 0.50, rnd=0.05), g.box(0.0, -0.04, 0.50, 0.14, rnd=0.05))
        arcs = union(
            _chevron(g, -0.58, 0.24, 0.22, t=0.07),
            _chevron(g, 0.58, 0.24, 0.22, t=0.07),
            g.star(0.0, 0.72, 0.20, 0.07, 4),
        )
        return [(arcs, SPARK), (caps, BRASS), (core_frame, IRON_DARK), (core_glow, EMBER), (cross, MINT)]
    if name == "Skill_MissileFlurry":
        # Six brass-and-crimson missiles bursting upward out of two shoulder bays with fiery trails.
        bays = union(g.box(-0.42, -0.72, 0.26, 0.10, rnd=0.03), g.box(0.42, -0.72, 0.26, 0.10, rnd=0.03))
        specs = (
            (-0.62, 0.40, -0.30), (-0.42, 0.64, -0.10), (-0.18, 0.48, 0.06),
            (0.18, 0.48, -0.06), (0.42, 0.64, 0.10), (0.62, 0.40, 0.30),
        )
        trails, bodies, noses = [], [], []
        for mx, my, rot in specs:
            bx, by = -0.38 if mx < 0 else 0.38, -0.64
            trails.append(g.line(bx, by, mx, my, 0.042))
            bodies.append(g.box(mx, my, 0.075, 0.17, rot=rot, rnd=0.03))
            dx, dy = float(np.sin(rot)), float(np.cos(rot))
            noses.append(g.poly((mx + dx * 0.24, my + dy * 0.24),
                                (mx + dx * 0.11 - dy * 0.08, my + dy * 0.11 + dx * 0.08),
                                (mx + dx * 0.11 + dy * 0.08, my + dy * 0.11 - dx * 0.08)))
        return [(union(*trails), ORANGE), (bays, BRASS), (union(*bodies), STEEL), (union(*noses), RED), (g.star(0.0, 0.78, 0.18, 0.06, 4), FLAME)]
    # ---- 30 reusable combat skill icons ----
    if name == "Skill_GlacialShard":
        shard = g.poly((-0.70, -0.72), (-0.42, -0.14), (0.74, 0.78), (0.20, -0.34), (-0.18, -0.58))
        facet = g.poly((-0.42, -0.14), (0.74, 0.78), (0.04, -0.16), (-0.36, -0.44))
        sub1 = g.poly((-0.76, -0.02), (-0.54, 0.24), (-0.18, 0.62), (-0.42, 0.08))
        sub2 = g.poly((0.12, -0.72), (0.36, -0.32), (0.72, -0.12), (0.42, -0.54))
        glint = union(g.star(0.68, 0.72, 0.22, 0.07, 4), g.star(-0.24, 0.56, 0.14, 0.045, 4))
        return [(union(sub1, sub2), BLUE), (shard, CYAN), (facet, WHITE), (glint, WHITE)]
    if name == "Skill_RunicVolley":
        arc = clip(g.ring(0.0, -0.10, 0.70, 0.045), g.box(0.0, 0.25, 1.0, 0.72))
        d1 = g.poly((-0.56, 0.28), (-0.36, 0.56), (-0.16, 0.28), (-0.36, 0.00))
        d2 = g.poly((-0.18, 0.56), (0.02, 0.86), (0.22, 0.56), (0.02, 0.26))
        d3 = g.poly((0.20, 0.20), (0.40, 0.48), (0.60, 0.20), (0.40, -0.08))
        streaks = union(g.line(-0.36, 0.0, 0.08, -0.74, 0.05), g.line(0.02, 0.26, 0.22, -0.74, 0.05), g.line(0.40, -0.08, 0.36, -0.74, 0.05))
        cores = union(g.star(-0.36, 0.28, 0.14, 0.05, 4), g.star(0.02, 0.56, 0.16, 0.06, 4), g.star(0.40, 0.20, 0.14, 0.05, 4))
        return [(arc, VIOLET), (streaks, CYAN), (union(d1, d2, d3), VIOLET), (cores, WHITE)]
    if name == "Skill_TidalGeyser":
        base = union(g.circle(-0.42, -0.66, 0.22), g.circle(0.0, -0.72, 0.26), g.circle(0.42, -0.66, 0.22))
        column = g.poly((-0.34, -0.70), (-0.18, 0.58), (0.18, 0.58), (0.34, -0.70))
        core = g.poly((-0.14, -0.68), (-0.08, 0.62), (0.08, 0.62), (0.14, -0.68))
        crest = union(g.circle(-0.34, 0.54, 0.20), g.circle(0.0, 0.66, 0.24), g.circle(0.34, 0.54, 0.20))
        droplets = union(g.circle(-0.62, 0.26, 0.09), g.circle(0.62, 0.24, 0.09), g.circle(-0.56, 0.64, 0.07), g.circle(0.56, 0.66, 0.07))
        return [(base, BLUE), (column, BLUE), (core, CYAN), (crest, WHITE), (droplets, CYAN)]
    if name == "Skill_GravityCrush":
        r1 = g.ring(0.0, 0.0, 0.80, 0.065)
        r2 = g.ring(0.0, 0.0, 0.52, 0.06)
        r3 = g.ring(0.0, 0.0, 0.26, 0.05)
        arrows = union(
            _chevron(g, 0.0, 0.66, 0.18, up=False, t=0.06),
            _chevron(g, 0.0, -0.66, 0.18, up=True, t=0.06),
            _side_chevron(g, -0.66, 0.0, 0.18, right=True, t=0.06),
            _side_chevron(g, 0.66, 0.0, 0.18, right=False, t=0.06),
        )
        return [(r1, VIOLET), (r2, BLUE), (r3, WHITE), (g.circle(0.0, 0.0, 0.15), INK), (arrows, WHITE)]
    if name == "Skill_VenomDeluge":
        cloud = _cloud(g, 0.42)
        rain = union(
            g.line(-0.56, 0.06, -0.70, -0.46, 0.055),
            g.line(-0.26, 0.02, -0.40, -0.68, 0.055),
            g.line(0.06, 0.04, -0.08, -0.58, 0.055),
            g.line(0.36, 0.02, 0.22, -0.74, 0.055),
            g.line(0.64, 0.06, 0.50, -0.44, 0.055),
        )
        pool = g.box(0.0, -0.76, 0.68, 0.11, rnd=0.10)
        return [(rain, GREEN), (pool, GREEN), (cloud, MINT), (g.star(0.20, -0.74, 0.16, 0.06, 4), WHITE)]
    if name == "Skill_SolarPrism":
        prism = g.poly((0.0, 0.66), (0.62, -0.34), (-0.62, -0.34))
        inner = g.poly((0.0, 0.40), (0.36, -0.22), (-0.36, -0.22))
        beam_in = g.line(0.0, 0.94, 0.0, 0.48, 0.075)
        rays = union(
            g.line(-0.18, -0.28, -0.78, -0.88, 0.065),
            g.line(0.0, -0.28, 0.0, -0.92, 0.065),
            g.line(0.18, -0.28, 0.78, -0.88, 0.065),
        )
        return [(rays, GOLD), (beam_in, WHITE), (prism, GOLD), (inner, WHITE), (g.star(0.0, 0.06, 0.22, 0.07, 6), ORANGE)]
    if name == "Skill_SkyfallMeteor":
        specs = ((-0.46, -0.02, 0.22), (0.26, 0.14, 0.18), (-0.02, -0.46, 0.26))
        trails, rocks, cores = [], [], []
        for cx, cy, r in specs:
            trails.append(g.poly((cx - r * 0.68, cy + r * 0.68), (cx + r * 0.68, cy - r * 0.42), (cx + 0.48, cy + 0.62)))
            rocks.append(g.circle(cx, cy, r))
            cores.append(g.circle(cx - r * 0.18, cy - r * 0.14, r * 0.50))
        return [(union(*trails), ORANGE), (union(*rocks), IRON_DARK), (union(*cores), FLAME), (g.star(-0.02, -0.46, 0.18, 0.06, 5), WHITE)]
    if name == "Skill_PermafrostGale":
        swirl = union(g.ring(0.0, 0.0, 0.72, 0.065), g.ring(0.0, 0.0, 0.42, 0.055))
        flakes = union(
            g.star(0.0, 0.0, 0.52, 0.14, 6, 0.0),
            g.star(-0.58, 0.46, 0.20, 0.06, 6, 0.2),
            g.star(0.58, -0.44, 0.20, 0.06, 6, 0.4),
        )
        return [(swirl, BLUE), (flakes, CYAN), (g.star(0.0, 0.0, 0.24, 0.08, 6, 0.0), WHITE)]
    if name == "Skill_AetherNova":
        ring = g.ring(0.0, 0.0, 0.78, 0.06)
        outer = g.star(0.0, 0.0, 0.88, 0.30, 8, 0.0)
        mid = g.star(0.0, 0.0, 0.58, 0.24, 8, np.pi / 8)
        core = g.circle(0.0, 0.0, 0.26)
        return [(ring, CYAN), (outer, VIOLET), (mid, CYAN), (core, WHITE)]
    if name == "Skill_SoulSiphon":
        orb = g.circle(-0.46, -0.38, 0.32)
        heart_drop = union(g.circle(0.46, 0.36, 0.24), g.poly((0.46, 0.80), (0.24, 0.44), (0.68, 0.44)))
        stream = g.poly((-0.36, -0.14), (-0.14, -0.36), (0.36, 0.16), (0.14, 0.38))
        chev = _chevron(g, 0.02, 0.02, 0.26, up=True, t=0.085)
        return [(stream, VIOLET), (orb, RED), (heart_drop, MINT), (chev, WHITE), (g.circle(-0.46, -0.38, 0.12), INK)]
    if name == "Skill_RisingCrescent":
        arc = clip(cut(g.circle(0.08, 0.02, 0.84), g.circle(-0.12, 0.12, 0.72)), g.box(0.28, 0.12, 0.68, 0.82))
        arc2 = clip(cut(g.circle(0.04, 0.04, 0.68), g.circle(-0.16, 0.14, 0.58)), g.box(0.26, 0.16, 0.60, 0.74))
        return [(arc, CYAN), (arc2, WHITE), (_sword(g, -0.68, -0.74, 0.36, 0.68), WHITE)]
    if name == "Skill_GuardBreaker":
        shield = g.poly((0.08, 0.72), (0.64, 0.50), (0.58, -0.14), (0.08, -0.80), (-0.42, -0.14), (-0.48, 0.50))
        crack = union(g.line(0.08, 0.70, -0.06, 0.18, 0.055), g.line(-0.06, 0.18, 0.22, -0.10, 0.055), g.line(0.22, -0.10, 0.02, -0.62, 0.05))
        impact = g.star(-0.34, 0.14, 0.42, 0.14, 7, 0.2)
        pommel = _sword(g, -0.82, -0.36, 0.34, 0.38)
        return [(shield, STEEL), (crack, INK), (impact, ORANGE), (pommel, WHITE), (g.star(-0.04, 0.16, 0.18, 0.06, 4), FLAME)]
    if name == "Skill_CrossRend":
        s1 = g.poly((-0.82, -0.66), (-0.64, -0.82), (0.82, 0.66), (0.64, 0.82))
        s2 = g.poly((0.82, -0.66), (0.64, -0.82), (-0.82, 0.66), (-0.64, 0.82))
        c1 = g.line(-0.72, -0.72, 0.72, 0.72, 0.05)
        c2 = g.line(0.72, -0.72, -0.72, 0.72, 0.05)
        return [(union(s1, s2), RED), (union(c1, c2), WHITE), (g.star(0.0, 0.0, 0.30, 0.09, 4, 0.0), FLAME)]
    if name == "Skill_GaleEdge":
        crescent1 = clip(cut(g.circle(-0.08, -0.06, 0.86), g.circle(-0.34, -0.16, 0.74)), g.box(0.32, 0.0, 0.68, 0.86))
        crescent2 = clip(cut(g.circle(-0.34, 0.04, 0.68), g.circle(-0.56, -0.04, 0.58)), g.box(0.06, 0.06, 0.56, 0.72))
        gusts = union(g.line(-0.88, 0.32, -0.24, 0.32, 0.05), g.line(-0.92, -0.04, -0.34, -0.04, 0.05), g.line(-0.84, -0.40, -0.20, -0.40, 0.05))
        return [(gusts, CYAN), (crescent2, CYAN), (crescent1, WHITE)]
    if name == "Skill_PhantomBlitz":
        zig = union(
            g.line(-0.78, -0.66, -0.22, 0.62, 0.075),
            g.line(-0.22, 0.62, 0.14, -0.42, 0.075),
            g.line(0.14, -0.42, 0.54, 0.58, 0.075),
            g.line(0.54, 0.58, 0.82, -0.12, 0.065),
        )
        sparks = union(
            g.star(-0.22, 0.62, 0.22, 0.06, 4),
            g.star(0.14, -0.42, 0.20, 0.06, 4),
            g.star(0.54, 0.58, 0.24, 0.07, 4),
        )
        return [(zig, PALE), (sparks, WHITE), (_sword(g, -0.82, -0.78, -0.34, -0.30), STEEL)]
    if name == "Skill_CycloneCleave":
        r1 = cut(g.ring(0.0, 0.0, 0.80, 0.09), g.box(-0.66, -0.46, 0.28, 0.28))
        r2 = cut(g.ring(0.0, 0.0, 0.52, 0.075), g.box(0.46, 0.36, 0.22, 0.22))
        return [(r1, PALE), (r2, CYAN), (_sword(g, -0.58, -0.58, 0.60, 0.60), WHITE), (g.circle(0.0, 0.0, 0.12), GOLD)]
    if name == "Skill_SkySplitter":
        beam = g.box(0.0, 0.0, 0.24, 0.88, rnd=0.06)
        core = g.box(0.0, 0.0, 0.08, 0.88)
        crack_l = g.line(-0.20, -0.68, -0.76, -0.88, 0.055)
        crack_r = g.line(0.20, -0.68, 0.76, -0.88, 0.055)
        guard = g.box(0.0, 0.46, 0.36, 0.075, rnd=0.03)
        blade = union(_sword(g, 0.0, 0.88, 0.0, -0.60), guard)
        return [(union(crack_l, crack_r), ORANGE), (beam, GOLD), (core, WHITE), (blade, STEEL), (g.star(0.0, -0.66, 0.34, 0.11, 6), FLAME)]
    if name == "Skill_CrimsonReap":
        arc1 = clip(cut(g.circle(-0.18, -0.10, 0.82), g.circle(-0.42, -0.30, 0.76)), g.box(0.08, 0.36, 0.86, 0.56))
        arc2 = clip(cut(g.circle(0.18, 0.10, 0.82), g.circle(0.42, 0.30, 0.76)), g.box(-0.08, -0.36, 0.86, 0.56))
        edge1 = clip(cut(g.circle(-0.18, -0.10, 0.78), g.circle(-0.28, -0.20, 0.76)), g.box(0.08, 0.36, 0.82, 0.52))
        edge2 = clip(cut(g.circle(0.18, 0.10, 0.78), g.circle(0.28, 0.20, 0.76)), g.box(-0.08, -0.36, 0.82, 0.52))
        sparks = union(g.star(0.68, 0.16, 0.22, 0.07, 4), g.star(-0.68, -0.16, 0.22, 0.07, 4))
        return [(arc1, RED), (arc2, EMBER), (edge1, FLAME), (edge2, WHITE), (sparks, FLAME)]
    if name == "Skill_SpiralPierce":
        rings = union(
            g.box(-0.34, -0.34, 0.07, 0.26, rot=0.785, rnd=0.04),
            g.box(0.00, 0.00, 0.065, 0.22, rot=0.785, rnd=0.04),
            g.box(0.32, 0.32, 0.055, 0.16, rot=0.785, rnd=0.04),
        )
        return _lance(g, -0.82, -0.82, 0.82, 0.82, pennant=False) + [(rings, CYAN), (g.star(0.76, 0.76, 0.18, 0.06, 4), WHITE)]
    if name == "Skill_HalberdVortex":
        sweep = cut(g.ring(0.0, 0.0, 0.76, 0.095), g.box(-0.40, 0.72, 0.36, 0.26))
        axe_head = g.poly((0.40, 0.28), (0.76, 0.42), (0.82, -0.04), (0.46, -0.18))
        shaft = g.line(-0.76, -0.70, 0.56, 0.56, 0.06)
        tip = g.poly((0.46, 0.46), (0.82, 0.82), (0.36, 0.62))
        return [(sweep, CYAN), (shaft, BROWN), (axe_head, STEEL), (tip, WHITE)]
    if name == "Skill_TripleCadence":
        l1 = g.line(-0.80, -0.68, 0.40, -0.14, 0.055)
        l2 = g.line(-0.84, -0.18, 0.68, 0.28, 0.065)
        l3 = g.line(-0.62, 0.32, 0.80, 0.78, 0.075)
        tips = union(
            g.poly((0.36, -0.16), (0.64, -0.04), (0.30, -0.02)),
            g.poly((0.64, 0.26), (0.92, 0.36), (0.58, 0.42)),
            g.poly((0.76, 0.76), (0.96, 0.86), (0.66, 0.88)),
        )
        return [(l1, PALE), (l2, GOLD), (l3, RED), (tips, WHITE)]
    if name == "Skill_VaultSlam":
        arc = clip(g.ring(-0.08, -0.44, 0.86, 0.065), g.box(-0.04, 0.30, 0.96, 0.68))
        shock = union(g.ring(0.46, -0.52, 0.34, 0.06), g.star(0.46, -0.52, 0.32, 0.12, 7, 0.2))
        return [(arc, CYAN), (shock, GOLD)] + _lance(g, -0.34, 0.62, 0.48, -0.56, pennant=False)
    if name == "Skill_DragoonMeteor":
        trail = g.poly((-0.64, 0.86), (-0.18, 0.72), (0.50, -0.36), (0.04, -0.64))
        inner = g.poly((-0.56, 0.78), (-0.28, 0.64), (0.34, -0.44), (0.14, -0.56))
        burst = g.star(0.32, -0.62, 0.38, 0.14, 8, 0.1)
        return [(trail, ORANGE), (inner, FLAME), (burst, FLAME)] + _lance(g, -0.54, 0.72, 0.36, -0.66, pennant=False)
    if name == "Skill_SpearfallVolley":
        layers = []
        for ox, oy in ((-0.46, 0.18), (0.0, 0.02), (0.46, 0.24)):
            layers += _lance(g, ox - 0.18, oy + 0.68, ox + 0.12, oy - 0.74, pennant=False)
        impact = union(g.line(-0.76, -0.78, 0.76, -0.78, 0.05), g.star(0.0, -0.74, 0.24, 0.08, 6))
        return [(impact, GOLD)] + layers
    if name == "Skill_RicochetSalvo":
        path = union(
            g.line(-0.82, -0.46, -0.14, 0.56, 0.06),
            g.line(-0.14, 0.56, 0.42, -0.54, 0.06),
            g.line(0.42, -0.54, 0.80, 0.40, 0.06),
        )
        pings = union(
            g.star(-0.14, 0.56, 0.24, 0.08, 6, 0.2),
            g.star(0.42, -0.54, 0.24, 0.08, 6, 0.4),
        )
        bullet = g.circle(0.80, 0.40, 0.14)
        return [(path, GOLD), (pings, WHITE), (bullet, BRASS)]
    if name == "Skill_ShockwaveTremor":
        r1 = g.ring(0.0, -0.14, 0.82, 0.065)
        r2 = g.ring(0.0, -0.14, 0.54, 0.06)
        r3 = g.ring(0.0, -0.14, 0.26, 0.055)
        cracks = union(
            g.line(0.0, -0.14, -0.68, 0.34, 0.05),
            g.line(0.0, -0.14, 0.68, 0.34, 0.05),
            g.line(0.0, -0.14, 0.0, 0.78, 0.05),
        )
        return [(r1, ORANGE), (r2, GOLD), (r3, WHITE), (cracks, PALE), (g.circle(0.0, -0.14, 0.16), WHITE)]
    if name == "Skill_PurifyingMist":
        mist = union(g.circle(-0.46, -0.34, 0.28), g.circle(0.46, -0.34, 0.28), g.circle(0.0, -0.46, 0.32), g.box(0.0, -0.48, 0.56, 0.18, rnd=0.14))
        cross = union(g.box(0.0, 0.20, 0.14, 0.42, rnd=0.05), g.box(0.0, 0.20, 0.42, 0.14, rnd=0.05))
        sparkles = union(g.star(-0.56, 0.48, 0.20, 0.06, 4), g.star(0.58, 0.42, 0.18, 0.06, 4), g.star(0.0, 0.78, 0.14, 0.045, 4))
        return [(mist, CYAN), (cross, WHITE), (sparkles, MINT)]
    if name == "Skill_AetherConduit":
        crystal = _crystal(g, 0.54, 0.26)
        drop = union(g.circle(-0.36, -0.32, 0.24), g.poly((-0.36, 0.08), (-0.56, -0.22), (-0.16, -0.22)))
        arrows = union(_chevron(g, 0.48, -0.48, 0.22, up=True, t=0.075), _chevron(g, 0.48, -0.74, 0.22, up=True, t=0.075))
        return [(crystal, CYAN), (_crystal(g, 0.26, 0.26), WHITE), (drop, MINT), (arrows, WHITE)]
    if name == "Skill_AegisWard":
        shield = g.poly((0.0, 0.86), (0.70, 0.58), (0.64, -0.10), (0.0, -0.88), (-0.64, -0.10), (-0.70, 0.58))
        inner = g.poly((0.0, 0.64), (0.50, 0.42), (0.46, -0.06), (0.0, -0.66), (-0.46, -0.06), (-0.50, 0.42))
        cross = union(g.box(0.0, 0.04, 0.14, 0.42, rnd=0.05), g.box(0.0, 0.04, 0.40, 0.14, rnd=0.05))
        return [(shield, GOLD), (inner, MINT), (cross, WHITE)]
    if name == "Skill_RevitalizingWind":
        cross = union(g.box(-0.22, 0.0, 0.15, 0.46, rnd=0.05), g.box(-0.22, 0.0, 0.46, 0.15, rnd=0.05))
        swirls = union(
            _side_chevron(g, 0.34, 0.14, 0.34, right=True, t=0.09),
            _side_chevron(g, 0.68, 0.14, 0.28, right=True, t=0.08),
            g.line(-0.84, -0.58, 0.42, -0.58, 0.06),
        )
        return [(swirls, CYAN), (cross, WHITE), (g.star(-0.22, 0.66, 0.18, 0.06, 4), MINT)]
    return None


def _weapon_button_layers(name, g):
    """The dogfight's red fire buttons for ships with weapons of their own (Ransom_Skies_Unity_Project
    docs/dogfight-weapons-plan.md). White shapes with one colour accent, like Hud_FireBroadside. None for other names."""
    if name == "Hud_FireGun":
        # A rotary gun side on, three barrels spitting a stream of tracers to the right.
        barrels = union(g.box(0.0, 0.22, 0.5, 0.07), g.box(0.0, 0.0, 0.5, 0.07), g.box(0.0, -0.22, 0.5, 0.07))
        clamps = union(g.box(-0.32, 0.0, 0.06, 0.32), g.box(0.32, 0.0, 0.06, 0.32))
        body = union(g.box(-0.62, 0.0, 0.24, 0.3, rnd=0.06), g.line(-0.7, -0.2, -0.84, -0.78, 0.1))
        tracers = union(*(g.line(0.72 + 0.04 * k, 0.16 * (k - 1.5), 0.96, 0.3 * (k - 1.5), 0.035) for k in range(4)))
        return [(tracers, SPARK), (g.star(0.58, 0.0, 0.34, 0.13, 8), ORANGE), (body, STEEL), (barrels, WHITE), (clamps, STEEL)]
    if name == "Hud_FireLightning":
        # A ball of lightning: a crackling sphere with bolts leaping off it.
        arcs = union(
            g.poly((0.36, 0.5), (0.7, 0.78), (0.58, 0.6), (0.86, 0.66), (0.5, 0.4)),
            g.poly((-0.36, -0.5), (-0.7, -0.78), (-0.58, -0.6), (-0.86, -0.66), (-0.5, -0.4)),
            g.poly((0.5, -0.32), (0.86, -0.4), (0.7, -0.26), (0.9, -0.12), (0.54, -0.16)),
            g.poly((-0.5, 0.32), (-0.86, 0.4), (-0.7, 0.26), (-0.9, 0.12), (-0.54, 0.16)))
        return [(arcs, CYAN), (g.circle(0, 0, 0.5), CYAN), (g.circle(0, 0, 0.36), WHITE), (_bolt(g, 0.32), CYAN)]
    if name == "Hud_FireSunbeam":
        # A sun on the left pouring a wide beam of light to the right.
        beam = g.poly((-0.36, 0.2), (0.94, 0.36), (0.94, -0.36), (-0.36, -0.2))
        core = g.poly((-0.36, 0.08), (0.94, 0.14), (0.94, -0.14), (-0.36, -0.08))
        return [(beam, GOLD), (core, WHITE), (g.star(-0.48, 0.0, 0.5, 0.3, 10), GOLD), (g.circle(-0.48, 0.0, 0.26), WHITE)]
    if name == "Hud_FirePlasma":
        # One huge violet lance blasting out of a charged muzzle, bursting where it lands.
        lance = g.box(0.0, 0.0, 0.62, 0.17, rnd=0.12)
        core = g.box(0.0, 0.0, 0.56, 0.06, rnd=0.05)
        muzzle = union(g.box(-0.74, 0.0, 0.16, 0.32, rnd=0.06), g.box(-0.56, 0.0, 0.06, 0.22))
        return [(g.star(0.66, 0.0, 0.34, 0.16, 8), VIOLET), (lance, VIOLET), (core, WHITE), (muzzle, STEEL)]
    if name == "Hud_FireStarlight":
        # Three quick laser bolts streaking right, with a starburst where they left the bow.
        bolts = union(g.box(0.1, 0.36, 0.34, 0.06, rnd=0.06), g.box(0.34, 0.0, 0.44, 0.07, rnd=0.07), g.box(0.1, -0.36, 0.34, 0.06, rnd=0.06))
        cores = union(g.box(0.14, 0.36, 0.26, 0.022, rnd=0.02), g.box(0.38, 0.0, 0.36, 0.025, rnd=0.025), g.box(0.14, -0.36, 0.26, 0.022, rnd=0.02))
        return [(bolts, CYAN), (cores, WHITE), (g.star(-0.58, 0.0, 0.34, 0.1, 4, 0.0), WHITE), (g.star(-0.58, 0.0, 0.18, 0.06, 4, 0.78), CYAN)]
    if name == "Hud_FireFireball":
        # Twin stubby deck mortars lobbing two fireballs up and to the right.
        mortars = union(g.box(-0.56, -0.5, 0.12, 0.3, rot=-0.6, rnd=0.05), g.box(-0.16, -0.62, 0.12, 0.26, rot=-0.6, rnd=0.05))
        bases = union(g.box(-0.62, -0.78, 0.2, 0.08), g.box(-0.22, -0.86, 0.2, 0.08))
        trail = union(g.poly((0.18, 0.44), (-0.4, -0.12), (-0.26, -0.24)), g.poly((0.56, 0.06), (0.0, -0.44), (0.12, -0.56)))
        return [(trail, ORANGE), (mortars, STEEL), (bases, WHITE),
                (g.circle(0.24, 0.52, 0.26), ORANGE), (g.circle(0.28, 0.56, 0.14), FLAME),
                (g.circle(0.62, 0.12, 0.22), ORANGE), (g.circle(0.65, 0.15, 0.11), FLAME)]
    if name == "Hud_FireTurrets":
        # A round turret ring seen from above, a barrel at every corner, firing all around.
        barrels = union(*(g.line(0.0, 0.0, 0.66 * sx, 0.66 * sy, 0.075) for sx in (1, -1) for sy in (1, -1)))
        flashes = union(*(g.star(0.78 * sx, 0.78 * sy, 0.18, 0.07, 6) for sx in (1, -1) for sy in (1, -1)))
        return [(flashes, ORANGE), (barrels, WHITE), (g.circle(0, 0, 0.36), STEEL), (g.circle(0, 0, 0.16), WHITE)]
    if name == "Hud_FireTidal":
        # A hull seen from the bow, blasting water jets out of both sides at once.
        hull = union(g.poly((-0.3, 0.12), (0.3, 0.12), (0.18, -0.42), (-0.18, -0.42)), g.box(0, 0.36, 0.06, 0.26))
        jets = union(g.poly((0.3, 0.02), (0.96, 0.26), (0.96, -0.3), (0.3, -0.14)), g.poly((-0.3, 0.02), (-0.96, 0.26), (-0.96, -0.3), (-0.3, -0.14)))
        cores = union(g.poly((0.3, -0.02), (0.96, 0.08), (0.96, -0.12), (0.3, -0.1)), g.poly((-0.3, -0.02), (-0.96, 0.08), (-0.96, -0.12), (-0.3, -0.1)))
        spray = union(*(g.circle(sx * x, y, r) for sx in (1, -1) for x, y, r in ((0.76, 0.44, 0.1), (0.56, 0.5, 0.07), (0.84, -0.5, 0.09))))
        return [(jets, BLUE), (cores, CYAN), (spray, CYAN), (hull, WHITE)]
    if name == "Hud_FireFlame":
        # A flamethrower nozzle on the left pouring a widening tongue of fire to the right.
        nozzle = union(g.box(-0.7, 0.0, 0.2, 0.16, rnd=0.05), g.box(-0.44, 0.0, 0.08, 0.11))
        outer = g.poly((-0.36, 0.1), (0.1, 0.3), (0.38, 0.52), (0.5, 0.36), (0.78, 0.6), (0.96, 0.22), (0.86, 0.02),
                       (0.96, -0.24), (0.74, -0.58), (0.48, -0.36), (0.32, -0.5), (0.1, -0.3), (-0.36, -0.1))
        middle = g.poly((-0.36, 0.07), (0.1, 0.18), (0.42, 0.3), (0.72, 0.16), (0.8, -0.02), (0.68, -0.22), (0.36, -0.28), (0.08, -0.18), (-0.36, -0.07))
        core = g.poly((-0.36, 0.04), (0.14, 0.08), (0.46, 0.06), (0.52, -0.02), (0.42, -0.08), (0.12, -0.08), (-0.36, -0.04))
        return [(outer, RED), (outer, EMBER), (middle, FLAME), (core, WHITE), (nozzle, STEEL)]
    if name == "Hud_FireDragon":
        # A horned dragon's head in profile, jaws open, breathing a gout of fire to the right.
        head = g.poly((-0.92, -0.5), (-0.84, 0.12), (-0.5, 0.42), (-0.1, 0.48), (0.18, 0.34), (0.44, 0.26), (0.5, 0.12),
                      (0.12, 0.06), (-0.04, -0.02), (0.3, -0.16), (0.32, -0.28), (-0.12, -0.32), (-0.48, -0.62))
        horns = union(g.poly((-0.46, 0.4), (-0.9, 0.9), (-0.3, 0.46)), g.poly((-0.2, 0.46), (-0.48, 0.92), (-0.04, 0.46)))
        spines = union(*(g.poly((x, y), (x - 0.14, y + 0.2), (x - 0.04, y - 0.04)) for x, y in ((-0.8, 0.02), (-0.86, -0.24))))
        eye = g.circle(-0.06, 0.28, 0.07)
        breath = g.poly((0.08, 0.02), (0.6, 0.34), (0.96, 0.4), (0.84, 0.06), (0.98, -0.18), (0.62, -0.3), (0.2, -0.1))
        inner = g.poly((0.12, 0.0), (0.56, 0.16), (0.78, 0.08), (0.6, -0.12), (0.2, -0.06))
        return [(breath, ORANGE), (inner, FLAME), (horns, PALE), (spines, PALE), (head, WHITE), (eye, RED)]
    if name == "Hud_FireAtomBomb":
        # A fat atom bomb falling nose-down: boxed tail fins on top and the radiation sign on its belly.
        body = g.box(0.0, -0.12, 0.44, 0.62, rnd=0.42)
        fins = union(g.poly((-0.42, 0.88), (-0.14, 0.44), (-0.02, 0.44), (-0.18, 0.88)), g.poly((0.42, 0.88), (0.14, 0.44), (0.02, 0.44), (0.18, 0.88)),
                     g.box(0.0, 0.86, 0.46, 0.06))
        badge = g.circle(0.0, -0.16, 0.32)
        blades = union(*(g.poly((0.0, -0.16),
                                (0.28 * float(np.cos(a - 0.5)), -0.16 + 0.28 * float(np.sin(a - 0.5))),
                                (0.28 * float(np.cos(a + 0.5)), -0.16 + 0.28 * float(np.sin(a + 0.5))))
                         for a in (np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3)))
        hub = g.circle(0.0, -0.16, 0.1)
        streaks = union(g.line(-0.74, 0.5, -0.66, 0.0, 0.035), g.line(0.74, 0.5, 0.66, 0.0, 0.035))
        return [(streaks, WHITE), (fins, STEEL), (body, WHITE), (badge, GOLD), (cut(blades, g.circle(0.0, -0.16, 0.12)), INK), (hub, INK)]
    if name == "Hud_FireHorn":
        # A great shell horn blowing from the left, its bell flaring open, with rings of sound rolling out to the right.
        horn = g.poly((-0.9, 0.06), (-0.62, 0.12), (-0.28, 0.2), (0.04, 0.34), (0.22, 0.5), (0.3, 0.46), (0.3, -0.46),
                      (0.22, -0.5), (0.04, -0.34), (-0.28, -0.2), (-0.62, -0.12), (-0.9, -0.06))
        ridges = union(*(g.box(x, 0.0, 0.025, h) for x, h in ((-0.52, 0.12), (-0.24, 0.2), (0.02, 0.32))))
        mouth = g.box(-0.9, 0.0, 0.05, 0.1, rnd=0.03)
        bell = g.box(0.28, 0.0, 0.06, 0.48, rnd=0.05)
        waves = union(*(clip(g.ring(0.3, 0.0, r, 0.032), g.box(0.3 + r, 0.0, r * 0.8, h)) for r, h in ((0.3, 0.26), (0.48, 0.42), (0.66, 0.58))))
        return [(waves, CYAN), (horn, PALE), (ridges, GOLD), (mouth, BRASS), (bell, WHITE)]
    if name == "Hud_FireHeavyTor":
        # Two heavy silver torpedoes side by side, noses to the right, one a little ahead of the other.
        def torpedo(cx, cy):
            body = g.box(cx, cy, 0.5, 0.13, rnd=0.12)
            nose = g.poly((cx + 0.46, cy + 0.12), (cx + 0.74, cy), (cx + 0.46, cy - 0.12))
            fins = union(g.poly((cx - 0.42, cy + 0.1), (cx - 0.62, cy + 0.3), (cx - 0.54, cy + 0.08)),
                         g.poly((cx - 0.42, cy - 0.1), (cx - 0.62, cy - 0.3), (cx - 0.54, cy - 0.08)),
                         g.box(cx - 0.56, cy, 0.04, 0.1))
            shine = g.box(cx - 0.02, cy + 0.05, 0.36, 0.025, rnd=0.02)
            band = g.box(cx + 0.3, cy, 0.025, 0.13)
            return [(fins, IRON_DARK), (body, STEEL), (nose, SMOKE), (band, IRON_DARK), (shine, WHITE)]
        return torpedo(-0.06, 0.34) + torpedo(0.1, -0.34)
    if name == "Hud_FireLocust":
        # A locust side on, head to the right: long body, folded wings, a big jumping hind leg and long antennae.
        body = union(g.box(-0.08, -0.02, 0.5, 0.14, rnd=0.13), g.circle(0.48, 0.02, 0.17))
        wings = g.poly((-0.4, 0.1), (0.24, 0.16), (0.12, 0.26), (-0.62, 0.22), (-0.86, 0.06))
        vein = g.line(-0.7, 0.13, 0.16, 0.19, 0.018)
        thigh = g.poly((-0.32, -0.06), (-0.06, 0.02), (-0.5, 0.42), (-0.64, 0.36))
        shin = union(g.line(-0.57, 0.39, -0.72, -0.5, 0.035), g.line(-0.72, -0.5, -0.56, -0.56, 0.03))
        legs = union(g.line(0.16, -0.1, 0.06, -0.48, 0.03), g.line(0.34, -0.08, 0.36, -0.46, 0.03),
                     g.line(0.06, -0.48, 0.16, -0.54, 0.025), g.line(0.36, -0.46, 0.46, -0.52, 0.025))
        antennae = union(g.line(0.56, 0.16, 0.92, 0.66, 0.022), g.line(0.6, 0.14, 0.98, 0.4, 0.022))
        eye = g.circle(0.54, 0.06, 0.06)
        return [(antennae, PALE), (legs, BROWN), (shin, BROWN), (body, GREEN), (thigh, GOLD), (wings, PALE), (vein, GOLD_DARK), (eye, RED)]
    if name == "Hud_FireBoulder":
        # A boulder lobbed up over a dotted arc and dropping onto the lower right, a Lift-Stone shard stuck in it.
        arc = union(*(g.circle(-0.9 + 0.2 * k, 0.78 - 2.0 * (0.2 * k - 0.5) ** 2, 0.065 + 0.012 * k) for k in range(5)))
        cx, cy = 0.36, -0.26
        rock = g.poly(*((cx + r * float(np.cos(a)), cy + r * float(np.sin(a))) for r, a in (
            (0.54, 0.3), (0.5, 1.0), (0.56, 1.7), (0.5, 2.4), (0.56, 3.1), (0.5, 3.8), (0.54, 4.6), (0.5, 5.4))))
        facet = g.poly((cx - 0.34, cy + 0.12), (cx - 0.08, cy + 0.44), (cx + 0.28, cy + 0.36), (cx + 0.1, cy + 0.04), (cx - 0.22, cy - 0.06))
        shard = g.poly((cx + 0.3, cy + 0.26), (cx + 0.62, cy + 0.66), (cx + 0.46, cy + 0.14))
        return [(arc, WHITE), (rock, STEEL), (facet, WHITE), (shard, CYAN)]
    if name == "Hud_FireBoomerang":
        # A bent throwing blade, elbow up and to the right, with the curved wake of its spin behind it.
        blade = union(g.poly((0.52, 0.66), (0.72, 0.4), (0.12, -0.02), (-0.72, -0.02), (-0.84, 0.12), (-0.7, 0.26), (0.0, 0.3)),
                      g.poly((0.72, 0.4), (0.52, 0.66), (0.24, 0.28), (0.22, -0.7), (0.36, -0.84), (0.5, -0.72)))
        edge = union(g.line(-0.66, 0.12, 0.08, 0.15, 0.035), g.line(0.36, -0.66, 0.42, 0.16, 0.035))
        rivet = g.circle(0.44, 0.38, 0.1)
        wake = union(clip(g.ring(0.0, 0.0, 0.9, 0.035), g.poly((0.0, 0.0), (-1.2, -0.2), (-1.2, -1.2), (-0.1, -1.2))),
                     clip(g.ring(0.0, 0.0, 0.66, 0.03), g.poly((0.0, 0.0), (-1.0, -0.4), (-1.0, -1.0), (-0.2, -1.0))))
        return [(wake, CYAN), (blade, WHITE), (edge, GOLD), (rivet, BRASS)]
    if name == "Hud_FireAnchor":
        # A ship's anchor dropping on its chain.
        links = union(g.ring(0.0, 0.9, 0.11, 0.04), g.ring(0.0, 0.7, 0.11, 0.04))
        ring = g.ring(0.0, 0.48, 0.14, 0.05)
        stem = union(g.box(0.0, -0.18, 0.08, 0.56), g.box(0.0, 0.2, 0.34, 0.065, rnd=0.04))
        bow = clip(g.ring(0.0, -0.1, 0.62, 0.085), g.poly((-0.9, -0.24), (0.9, -0.24), (0.9, -1.0), (-0.9, -1.0)))
        flukes = union(g.poly((-0.84, -0.32), (-0.42, -0.3), (-0.64, 0.02)), g.poly((0.84, -0.32), (0.42, -0.3), (0.64, 0.02)))
        streaks = union(g.line(-0.5, 0.86, -0.5, 0.44, 0.03), g.line(0.5, 0.86, 0.5, 0.44, 0.03))
        return [(streaks, CYAN), (links, STEEL), (union(stem, bow, flukes), WHITE), (ring, GOLD)]
    if name == "Hud_FireKegs":
        # A powder keg with its fuse lit, and a second one tumbling behind it.
        def keg(cx, cy, k):
            body = union(g.box(cx, cy, 0.34 * k, 0.46 * k, rnd=0.12 * k), g.box(cx, cy, 0.42 * k, 0.24 * k, rnd=0.16 * k))
            hoops = union(g.box(cx, cy + 0.27 * k, 0.38 * k, 0.05 * k), g.box(cx, cy - 0.27 * k, 0.38 * k, 0.05 * k))
            return body, hoops
        back, back_hoops = keg(-0.52, 0.3, 0.72)
        body, hoops = keg(0.2, -0.3, 1.1)
        fuse = union(g.line(0.2, 0.2, 0.3, 0.42, 0.04), g.line(0.3, 0.42, 0.48, 0.5, 0.04))
        spark = g.star(0.58, 0.56, 0.32, 0.12, 7, 0.2)
        core = g.circle(0.58, 0.56, 0.09)
        return [(back, BROWN), (back_hoops, STEEL), (fuse, PALE), (body, ORANGE), (hoops, IRON_DARK), (spark, FLAME), (core, WHITE)]
    if name == "Hud_FireTrebuchet":
        # A trebuchet mid-throw: A-frame, long arm flung up to the right, counterweight down, a burning stone leaving the sling.
        frame = union(g.line(-0.2, 0.08, -0.62, -0.8, 0.065), g.line(-0.2, 0.08, 0.24, -0.8, 0.065), g.line(-0.78, -0.8, 0.4, -0.8, 0.06))
        arm = g.line(-0.52, -0.22, 0.4, 0.6, 0.075)
        weight = g.box(-0.6, -0.32, 0.2, 0.2, rnd=0.04)
        axle = g.circle(-0.2, 0.08, 0.1)
        stone = g.circle(0.66, 0.62, 0.25)
        flame = union(g.poly((0.44, 0.76), (0.34, 1.0), (0.62, 0.86)), g.poly((0.6, 0.84), (0.66, 1.06), (0.8, 0.82)), g.circle(0.64, 0.66, 0.31))
        shine = g.circle(0.6, 0.68, 0.08)
        return [(frame, BROWN), (arm, PALE), (weight, STEEL), (axle, GOLD), (flame, FLAME), (stone, IRON_DARK), (shine, SMOKE)]
    if name == "Hud_FireCatapult":
        # A deck catapult's arm snapped up, and a barrel of burning pitch tumbling away from its cup.
        base = union(g.box(-0.34, -0.7, 0.5, 0.09, rnd=0.03), g.line(-0.62, -0.66, -0.36, -0.26, 0.06), g.line(-0.06, -0.66, -0.36, -0.26, 0.06))
        arm = g.line(-0.36, -0.36, -0.5, 0.5, 0.07)
        cup = clip(g.circle(-0.52, 0.62, 0.24), g.box(-0.52, 0.48, 0.3, 0.16))
        barrel = union(g.box(0.4, 0.3, 0.2, 0.3, rot=0.6, rnd=0.08), g.box(0.4, 0.3, 0.26, 0.16, rot=0.6, rnd=0.1))
        hoop = clip(g.box(0.4, 0.3, 0.26, 0.045, rot=0.6), barrel)
        flame = union(g.poly((0.14, 0.38), (-0.14, 0.56), (0.24, 0.62)), g.poly((0.2, 0.5), (0.06, 0.92), (0.48, 0.64)), g.poly((0.4, 0.58), (0.44, 0.96), (0.64, 0.52)))
        drips = union(g.line(0.42, -0.12, 0.42, -0.34, 0.05), g.line(0.62, 0.0, 0.62, -0.5, 0.05), g.circle(0.62, -0.52, 0.08), g.circle(0.42, -0.36, 0.075))
        return [(base, BROWN), (arm, PALE), (cup, GOLD), (flame, FLAME), (drips, ORANGE), (barrel, BROWN), (hoop, STEEL)]
    if name == "Hud_FireNet":
        # A net flung open, weights at its rim.
        rim = [(0.86 * float(np.cos(np.pi * k / 4 + 0.39)), 0.86 * float(np.sin(np.pi * k / 4 + 0.39))) for k in range(8)]
        def web(scale, r):
            return union(*(g.line(rim[k][0] * scale, rim[k][1] * scale, rim[(k + 1) % 8][0] * scale, rim[(k + 1) % 8][1] * scale, r) for k in range(8)))
        spokes = union(*(g.line(0.0, 0.0, x, y, 0.035) for x, y in rim))
        weights = union(*(g.circle(x, y, 0.12) for x, y in rim))
        return [(union(spokes, web(0.36, 0.03), web(0.68, 0.03)), PALE), (web(1.0, 0.045), GOLD), (weights, STEEL)]
    if name == "Hud_FireFireworks":
        # A rocket climbing on its trail of sparks past two bursting stars.
        def bloom(cx, cy, r, n):
            return union(*(g.line(cx + r * 0.35 * float(np.cos(a)), cy + r * 0.35 * float(np.sin(a)), cx + r * float(np.cos(a)), cy + r * float(np.sin(a)), 0.035)
                           for a in (2 * np.pi * k / n + 0.2 for k in range(n))))
        a = -0.6
        rocket = g.box(-0.16, -0.06, 0.13, 0.32, rot=a, rnd=0.03)
        ux, uy = float(-np.sin(a)), float(np.cos(a))
        nose = g.poly((-0.16 + ux * 0.62, -0.06 + uy * 0.62), (-0.16 + ux * 0.3 - uy * 0.2, -0.06 + uy * 0.3 + ux * 0.2), (-0.16 + ux * 0.3 + uy * 0.2, -0.06 + uy * 0.3 - ux * 0.2))
        band = g.box(-0.16, -0.06, 0.14, 0.06, rot=a)
        stick = g.line(-0.16 - ux * 0.3 - uy * 0.1, -0.06 - uy * 0.3 + ux * 0.1, -0.16 - ux * 0.95 - uy * 0.1, -0.06 - uy * 0.95 + ux * 0.1, 0.03)
        sparks = union(g.star(-0.4, -0.42, 0.2, 0.08, 5), g.circle(-0.5, -0.68, 0.07), g.circle(-0.28, -0.66, 0.05), g.circle(-0.66, -0.52, 0.05))
        return [(bloom(0.56, 0.5, 0.42, 10), CYAN), (g.circle(0.56, 0.5, 0.08), WHITE), (bloom(-0.56, 0.58, 0.32, 8), GOLD), (g.circle(-0.56, 0.58, 0.06), WHITE),
                (bloom(0.5, -0.46, 0.3, 8), MINT), (stick, BROWN), (sparks, FLAME), (rocket, RED), (band, WHITE), (nose, GOLD)]
    if name == "Hud_FireArcBolt":
        # Lightning leaping between three points, left to right.
        def jag(points, r):
            return union(*(g.line(*points[k], *points[k + 1], r) for k in range(len(points) - 1)))
        first = [(-0.76, 0.5), (-0.5, 0.3), (-0.52, 0.02), (-0.2, 0.04), (-0.12, -0.36)]
        second = [(-0.12, -0.36), (0.12, -0.18), (0.18, 0.16), (0.44, 0.14), (0.7, 0.52)]
        fork = [(0.18, 0.16), (0.36, -0.22), (0.52, -0.24), (0.62, -0.62)]
        nodes = union(g.circle(-0.76, 0.5, 0.17), g.circle(-0.12, -0.42, 0.17), g.circle(0.72, 0.54, 0.17))
        halo = union(g.ring(-0.76, 0.5, 0.27, 0.03), g.ring(-0.12, -0.42, 0.27, 0.03), g.ring(0.72, 0.54, 0.27, 0.03))
        return [(halo, CYAN), (jag(fork, 0.045), CYAN), (union(jag(first, 0.085), jag(second, 0.085)), SPARK), (union(jag(first, 0.03), jag(second, 0.03)), WHITE), (nodes, WHITE)]
    if name == "Hud_FireGale":
        # A broad crescent of cutting wind sweeping up and to the right, its wake curling behind.
        blade = cut(g.circle(-0.12, -0.12, 0.88), g.circle(-0.42, -0.42, 0.86))
        edge = cut(g.ring(-0.12, -0.12, 0.84, 0.035), g.circle(-0.42, -0.42, 0.95))
        wake = union(g.line(-0.78, -0.2, 0.0, 0.2, 0.045), g.line(-0.66, -0.52, 0.16, -0.06, 0.045), g.line(-0.34, -0.72, 0.18, -0.4, 0.045))
        return [(wake, CYAN), (blade, WHITE), (edge, MINT)]
    if name == "Hud_FireWrecking":
        # A spiked iron ball at the end of its chain, mid-swing.
        bx, by = 0.3, -0.26
        spikes = union(*(g.poly((bx + 0.76 * float(np.cos(a)), by + 0.76 * float(np.sin(a))), (bx + 0.42 * float(np.cos(a + 0.3)), by + 0.42 * float(np.sin(a + 0.3))),
                                (bx + 0.42 * float(np.cos(a - 0.3)), by + 0.42 * float(np.sin(a - 0.3)))) for a in (2 * np.pi * k / 8 + 0.2 for k in range(8))))
        ball = g.circle(bx, by, 0.48)
        links = union(*(g.ring(-0.84 + 0.2 * k, 0.86 - 0.2 * k, 0.12, 0.045) for k in range(4)))
        sweep = clip(g.ring(-0.84, 0.86, 1.62, 0.04), g.poly((-0.9, -0.2), (-0.2, -0.55), (-0.5, -1.2), (-1.2, -1.0)))
        shine = g.ring(bx - 0.08, by + 0.1, 0.24, 0.045)
        return [(sweep, CYAN), (links, GOLD), (spikes, WHITE), (ball, STEEL), (clip(shine, g.box(bx - 0.26, by + 0.28, 0.2, 0.2)), WHITE)]
    if name == "Hud_FireBuzzsaw":
        # A toothed circular saw throwing sparks behind it.
        cx, cy = 0.16, 0.1
        teeth = union(*(g.poly((cx + 0.78 * float(np.cos(a + 0.16)), cy + 0.78 * float(np.sin(a + 0.16))), (cx + 0.52 * float(np.cos(a - 0.2)), cy + 0.52 * float(np.sin(a - 0.2))),
                               (cx + 0.52 * float(np.cos(a + 0.26)), cy + 0.52 * float(np.sin(a + 0.26)))) for a in (2 * np.pi * k / 12 for k in range(12))))
        disc = union(g.circle(cx, cy, 0.58), teeth)
        slots = union(*(g.line(cx + 0.3 * float(np.cos(a)), cy + 0.3 * float(np.sin(a)), cx + 0.46 * float(np.cos(a + 0.35)), cy + 0.46 * float(np.sin(a + 0.35)), 0.035) for a in (2 * np.pi * k / 6 for k in range(6))))
        sparks = union(g.line(-0.46, -0.44, -0.92, -0.72, 0.05), g.line(-0.26, -0.6, -0.6, -0.96, 0.05), g.line(-0.58, -0.2, -0.98, -0.32, 0.04), g.line(-0.02, -0.68, -0.18, -0.98, 0.04))
        return [(sparks, FLAME), (disc, WHITE), (slots, IRON_DARK), (g.circle(cx, cy, 0.19), GOLD), (g.circle(cx, cy, 0.07), IRON_DARK)]
    if name == "Hud_FireKraken":
        # Iron tentacles rising and curling in around a small ship.
        def arm(points, r0, r1):
            n = len(points) - 1
            return union(*(g.line(*points[k], *points[k + 1], r0 + (r1 - r0) * k / n) for k in range(n)))
        def curl(side):
            outer = [(side * x, y) for x, y in ((0.3, -0.96), (0.62, -0.66), (0.82, -0.24), (0.84, 0.2), (0.7, 0.56), (0.42, 0.74), (0.18, 0.62), (0.2, 0.42), (0.36, 0.42))]
            inner = [(side * x, y) for x, y in ((0.12, -0.96), (0.3, -0.62), (0.48, -0.34), (0.5, -0.06), (0.36, 0.08))]
            return union(arm(outer, 0.13, 0.05), arm(inner, 0.1, 0.045))
        cups = union(*(g.circle(s * x, y, 0.045) for s in (-1, 1) for x, y in ((0.56, -0.66), (0.74, -0.32), (0.77, 0.06), (0.7, 0.4))))
        hull = g.poly((-0.3, 0.02), (0.3, 0.02), (0.18, -0.2), (-0.18, -0.2))
        balloon = g.box(0.0, 0.24, 0.24, 0.13, rnd=0.12)
        return [(union(hull, balloon), GOLD), (union(curl(-1), curl(1)), MINT), (cups, IRON_DARK)]
    if name == "Hud_FireTwister":
        # A leaning funnel of wind, wide at the top, with bits caught in it.
        rows = ((0.12, 0.74, 0.78), (0.04, 0.46, 0.62), (-0.06, 0.18, 0.46), (0.02, -0.1, 0.34), (0.1, -0.36, 0.24), (0.02, -0.6, 0.16), (-0.08, -0.82, 0.08))
        bands = [g.box(x, y, w, 0.095, rot=0.1, rnd=0.09) for x, y, w in rows]
        bits = union(g.box(-0.76, 0.2, 0.09, 0.09, rot=0.5), g.box(0.72, -0.02, 0.08, 0.08, rot=0.9), g.box(-0.5, -0.36, 0.07, 0.07, rot=0.3))
        return [(bits, GOLD), (union(*bands[0::2]), WHITE), (union(*bands[1::2]), CYAN)]
    if name == "Hud_FireGravity":
        # A black star in a tilted ring of light, everything streaming in.
        ring = cut(g.circle(0.0, 0.0, 0.7), g.circle(0.0, 0.0, 0.54))
        arrows = union(*(g.poly((0.68 * float(np.cos(a)), 0.68 * float(np.sin(a))), (1.0 * float(np.cos(a + 0.16)), 1.0 * float(np.sin(a + 0.16))),
                                (1.0 * float(np.cos(a - 0.16)), 1.0 * float(np.sin(a - 0.16)))) for a in (np.pi / 4 + np.pi / 2 * k for k in range(4))))
        rim = g.ring(0.0, 0.0, 0.42, 0.045)
        disc = union(g.line(-0.96, -0.22, -0.4, -0.08, 0.05), g.line(0.4, 0.08, 0.96, 0.22, 0.05))
        return [(arrows, WHITE), (ring, VIOLET), (disc, PALE), (g.circle(0.0, 0.0, 0.42), BORE), (rim, WHITE)]
    if name == "Hud_FireMeteors":
        # Three burning rocks streaking down into a marked circle.
        def rock(x, y, r):
            tail = g.poly((x - r * 0.95, y + r * 0.3), (x + r * 0.3, y - r * 0.95), (x + r * 3.1, y + r * 3.1))
            return union(tail, g.circle(x, y, r * 1.22)), g.circle(x, y, r)
        t1, r1 = rock(-0.12, -0.1, 0.26)
        t2, r2 = rock(-0.6, 0.38, 0.17)
        t3, r3 = rock(0.52, 0.1, 0.16)
        ring = union(*(g.box(x, y, w, 0.05, rnd=0.04) for x, y, w in ((-0.5, -0.8, 0.16), (0.0, -0.88, 0.2), (0.5, -0.8, 0.16))), g.line(-0.86, -0.64, -0.8, -0.7, 0.05), g.line(0.86, -0.64, 0.8, -0.7, 0.05))
        return [(ring, CYAN), (union(t1, t2, t3), FLAME), (union(r1, r2, r3), IRON_DARK), (union(g.circle(-0.2, -0.02, 0.07), g.circle(-0.65, 0.43, 0.045), g.circle(0.47, 0.15, 0.045)), SMOKE)]
    if name == "Hud_FirePrism":
        # A cut crystal, with one white spark going in and a fan of colours coming out.
        crystal = g.poly((-0.22, 0.62), (0.2, 0.3), (0.2, -0.34), (-0.22, -0.66), (-0.52, -0.3), (-0.52, 0.26))
        facet = union(g.line(-0.22, 0.6, -0.14, 0.0, 0.03), g.line(-0.14, 0.0, -0.22, -0.64, 0.03), g.line(-0.14, 0.0, 0.2, 0.3, 0.03), g.line(-0.14, 0.0, 0.2, -0.34, 0.03))
        spark = g.line(-0.98, 0.0, -0.56, 0.0, 0.07)
        ray = lambda y, r=0.075: g.poly((0.2, y * 0.3 + r * 0.5), (0.96, y + r * 1.5), (0.96, y - r * 1.5), (0.2, y * 0.3 - r * 0.5))
        return [(spark, WHITE), (ray(0.78), FLAME), (ray(0.4), GOLD), (ray(0.0), MINT), (ray(-0.4), CYAN), (ray(-0.78), VIOLET), (crystal, PALE), (facet, STEEL)]
    if name == "Hud_FireSkulls":
        # A screaming skull in a streaming green flame.
        flame = union(g.circle(0.22, 0.02, 0.66), g.poly((0.1, 0.66), (-0.98, 0.7), (-0.2, 0.2)), g.poly((-0.2, 0.36), (-1.0, 0.06), (-0.2, -0.24)), g.poly((0.1, -0.6), (-0.9, -0.62), (-0.2, -0.1)))
        head = union(g.circle(0.24, 0.16, 0.46), g.box(0.28, -0.24, 0.26, 0.14, rnd=0.05))
        jaw = g.box(0.3, -0.58, 0.22, 0.1, rot=-0.18, rnd=0.05)
        eyes = union(g.circle(0.08, 0.12, 0.13), g.circle(0.44, 0.12, 0.13), g.poly((0.27, 0.0), (0.2, -0.13), (0.34, -0.13)))
        teeth = union(*(g.box(0.1 + 0.12 * k, -0.34, 0.018, 0.07) for k in range(4)))
        return [(flame, MINT), (union(head, jaw), WHITE), (union(eyes, teeth), IRON_DARK)]
    if name == "Hud_FireSpores":
        # A toadstool in a drifting cloud of spores.
        cloud = union(g.circle(-0.5, -0.42, 0.4), g.circle(0.0, -0.52, 0.42), g.circle(0.5, -0.4, 0.42), g.circle(-0.76, -0.62, 0.24), g.circle(0.78, -0.62, 0.22))
        stem = g.poly((-0.16, 0.14), (0.16, 0.14), (0.24, -0.6), (-0.24, -0.6))
        cap = clip(g.circle(0.0, 0.02, 0.66), g.box(0.0, 0.5, 0.8, 0.42))
        spots = union(g.circle(-0.3, 0.3, 0.11), g.circle(0.06, 0.46, 0.12), g.circle(0.36, 0.24, 0.1))
        motes = union(g.circle(-0.8, 0.16, 0.08), g.circle(0.82, 0.2, 0.07), g.circle(-0.62, 0.66, 0.06), g.circle(0.64, 0.72, 0.08), g.circle(0.0, 0.88, 0.05))
        return [(motes, MINT), (stem, WHITE), (cap, VIOLET), (spots, WHITE), (cloud, MINT)]
    if name == "Hud_FireDecoy":
        # A ship and its see-through twin, sliding apart.
        def craft(x, y):
            return union(g.box(x, y + 0.26, 0.42, 0.21, rnd=0.2), g.poly((x - 0.38, y - 0.1), (x + 0.44, y - 0.1), (x + 0.24, y - 0.42), (x - 0.26, y - 0.42)), g.line(x - 0.22, y + 0.1, x - 0.22, y - 0.12, 0.03), g.line(x + 0.22, y + 0.1, x + 0.22, y - 0.12, 0.03))
        ghost = craft(0.38, 0.34)
        outline = cut(ghost, craft(0.38, 0.34) + 0.09)
        bands = union(*(clip(ghost, g.box(0.38, y, 0.7, 0.03)) for y in (0.72, 0.56, 0.1, -0.02)))
        ripple = union(g.line(-0.2, 0.92, -0.02, 0.74, 0.04), g.line(0.36, -0.42, 0.54, -0.6, 0.04), g.line(0.6, -0.3, 0.78, -0.48, 0.04))
        return [(union(outline, bands), CYAN), (ripple, CYAN), (craft(-0.4, -0.34), WHITE)]
    if name == "Hud_FireMagnet":
        # A horseshoe magnet pulling in shot.
        bow = clip(cut(g.circle(-0.1, -0.24, 0.66), g.circle(-0.1, -0.24, 0.3)), g.box(-0.1, -0.7, 0.8, 0.46))
        legs = union(g.box(-0.58, 0.02, 0.18, 0.28), g.box(0.38, 0.02, 0.18, 0.28))
        tips = union(g.box(-0.58, 0.4, 0.18, 0.13), g.box(0.38, 0.4, 0.18, 0.13))
        shot = union(g.circle(-0.1, 0.42, 0.15), g.circle(0.78, 0.74, 0.13), g.circle(-0.82, 0.86, 0.11))
        pull = union(g.line(-0.1, 0.94, -0.1, 0.7, 0.045), g.line(0.6, 0.94, 0.52, 0.72, 0.04), g.line(-0.5, 0.94, -0.54, 0.72, 0.04))
        return [(pull, CYAN), (union(bow, legs), FLAME), (tips, WHITE), (shot, STEEL)]
    return None


def glyph_layers(name, g):
    """Painter's order list of (sdf, colour)."""
    weapon = _weapon_button_layers(name, g)
    if weapon is not None:
        return weapon
    skill = _skill_layers(name, g)
    if skill is not None:
        return skill
    if name == "Hud_FireBroadside":
        barrel = g.poly((-0.72, -0.06), (-0.6, -0.28), (0.5, 0.24), (0.42, 0.42))
        return [(g.star(0.68, 0.46, 0.34, 0.14, 7, 0.2), ORANGE), (union(barrel, g.line(0.52, 0.18, 0.4, 0.46, 0.05)), WHITE), (g.circle(-0.34, -0.5, 0.27), STEEL), (g.circle(-0.34, -0.5, 0.09), INK)]
    if name == "Hud_Grapple":
        arm = lambda sign: union(g.line(0, -0.42, sign * 0.5, -0.5, 0.07), g.line(sign * 0.5, -0.5, sign * 0.68, -0.08, 0.055), g.poly((sign * 0.68, 0.14), (sign * 0.8, -0.14), (sign * 0.56, -0.14)))
        return [(union(g.line(0, 0.62, 0, -0.42, 0.075), arm(1), arm(-1), g.ring(0, 0.76, 0.12, 0.05), g.poly((0, -0.84), (-0.11, -0.42), (0.11, -0.42))), WHITE)]
    if name == "Hud_Board":
        return [(_sword(g, -0.78, -0.78, 0.82, 0.82), WHITE), (_sword(g, 0.78, -0.78, -0.82, 0.82), WHITE)]
    if name == "Hud_Defend":
        shield = g.poly((0, 0.9), (0.72, 0.64), (0.66, -0.06), (0, -0.92), (-0.66, -0.06), (-0.72, 0.64))
        return [(shield, WHITE), (union(g.box(0, 0.12, 0.1, 0.46), g.box(0, 0.22, 0.34, 0.1)), STEEL)]
    if name == "Hud_Repair":
        head = cut(g.circle(0.46, 0.46, 0.38), g.poly((0.46, 0.46), (0.98, 0.72), (0.72, 0.98)))
        return [(union(g.line(-0.6, -0.6, 0.3, 0.3, 0.15), head, g.circle(-0.62, -0.62, 0.21)), WHITE), (g.circle(-0.62, -0.62, 0.08), INK)]
    if name in ("Hud_AltitudeUp", "Hud_AltitudeDown"):
        up = name == "Hud_AltitudeUp"
        s = 1 if up else -1
        balloon = union(g.circle(0, s * -0.02 - (0.22 if not up else 0.22), 0.42), g.poly((-0.26, -0.56), (0.26, -0.56), (0.15, -0.8), (-0.15, -0.8)))
        return [(union(_chevron(g, 0, 0.68, 0.34, up=up, t=0.09), _chevron(g, 0, 0.38, 0.28, up=up, t=0.08)), WHITE), (balloon, STEEL)]
    if name in ("Hud_ThrottleUp", "Hud_ThrottleDown"):
        right = name == "Hud_ThrottleUp"
        return [(union(_side_chevron(g, -0.44, 0, 0.52, right), _side_chevron(g, 0.12, 0, 0.52, right), _side_chevron(g, 0.66, 0, 0.3, right, t=0.08) if right else _side_chevron(g, -0.82, 0, 0.3, right, t=0.08)), WHITE)]
    if name == "Hud_Hull":
        return [(_ship(g, -0.28), WHITE)]
    if name == "Hud_Crew":
        return [(_bust(g, -0.46, 0.76), STEEL), (_bust(g, 0.46, 0.76), STEEL), (_bust(g, 0, 1.0), WHITE)]
    if name == "Hud_Comms":
        bubble = union(g.box(0, 0.16, 0.84, 0.58, rnd=0.24), g.poly((-0.44, -0.3), (-0.08, -0.3), (-0.44, -0.84)))
        wave = union(g.box(-0.42, 0.16, 0.06, 0.12, rnd=0.05), g.box(-0.14, 0.16, 0.06, 0.28, rnd=0.05), g.box(0.14, 0.16, 0.06, 0.2, rnd=0.05), g.box(0.42, 0.16, 0.06, 0.34, rnd=0.05))
        return [(bubble, WHITE), (wave, INK)]
    if name == "Hud_Timer":
        return [(union(g.circle(0, -0.08, 0.76), g.box(0, 0.84, 0.2, 0.09)), WHITE), (g.circle(0, -0.08, 0.58), INK), (union(g.line(0, -0.08, 0, 0.32, 0.07), g.line(0, -0.08, 0.26, -0.24, 0.07)), WHITE)]
    if name == "Hud_Map":
        sheet = g.poly((-0.86, 0.68), (-0.28, 0.84), (0.28, 0.66), (0.86, 0.84), (0.86, -0.68), (0.28, -0.84), (-0.28, -0.66), (-0.86, -0.84))
        return [(sheet, WHITE), (union(g.line(-0.28, 0.76, -0.28, -0.6, 0.02), g.line(0.28, 0.6, 0.28, -0.76, 0.02)), STEEL), (union(g.line(0.34, 0.34, 0.58, 0.1, 0.05), g.line(0.58, 0.34, 0.34, 0.1, 0.05)), RED)]
    if name == "Hud_Pause":
        return [(union(g.box(-0.32, 0, 0.2, 0.72, rnd=0.05), g.box(0.32, 0, 0.2, 0.72, rnd=0.05)), WHITE)]
    if name == "Hud_Settings":
        return [(_gear(g), WHITE)]
    if name == "Hud_Attachments":
        big_teeth = [g.box(-0.18, 0.16, 0.095, 0.56, rot=np.pi * i / 4) for i in range(4)]
        big_gear = cut(union(g.circle(-0.18, 0.16, 0.41), *big_teeth), g.circle(-0.18, 0.16, 0.15))
        big_bezel = g.ring(-0.18, 0.16, 0.25, 0.055)
        small_teeth = [g.box(0.44, -0.34, 0.075, 0.36, rot=np.pi * i / 3) for i in range(3)]
        small_gear = cut(union(g.circle(0.44, -0.34, 0.25), *small_teeth), g.circle(0.44, -0.34, 0.09))
        jaw_cut = g.poly((0.44, 0.44), (0.94, 0.68), (0.68, 0.94))
        wrench_head = cut(g.circle(0.48, 0.48, 0.30), jaw_cut)
        wrench_shaft = g.line(-0.56, -0.56, 0.34, 0.34, 0.115)
        wrench_tail = g.circle(-0.58, -0.58, 0.18)
        wrench = union(wrench_shaft, wrench_head, wrench_tail)
        wrench_sep = union(
            g.line(-0.56, -0.56, 0.34, 0.34, 0.16),
            cut(g.circle(0.48, 0.48, 0.345), jaw_cut),
            g.circle(-0.58, -0.58, 0.225),
        )
        highlight = g.line(-0.46, -0.40, 0.26, 0.32, 0.03)
        return [
            (big_gear, BRASS),
            (big_bezel, GOLD),
            (g.circle(-0.18, 0.16, 0.15), INK),
            (small_gear, GOLD),
            (g.circle(0.44, -0.34, 0.09), INK),
            (wrench_sep, INK),
            (wrench, STEEL),
            (highlight, WHITE),
            (g.circle(-0.58, -0.58, 0.075), INK),
        ]
    if name == "Hud_Close":
        return [(union(g.line(-0.62, -0.62, 0.62, 0.62, 0.16), g.line(-0.62, 0.62, 0.62, -0.62, 0.16)), WHITE)]
    if name == "Hud_Back":
        return [(union(g.line(-0.5, 0, 0.72, 0, 0.14), g.line(-0.6, 0, -0.04, 0.56, 0.14), g.line(-0.6, 0, -0.04, -0.56, 0.14)), WHITE)]
    if name == "Hud_Locked":
        return [(union(g.box(0, -0.28, 0.62, 0.54, rnd=0.1), clip(g.ring(0, 0.28, 0.38, 0.1), g.box(0, 0.6, 0.6, 0.34))), WHITE), (union(g.circle(0, -0.2, 0.12), g.box(0, -0.42, 0.05, 0.16)), INK)]
    if name == "Target_Engine":
        return [(_brackets(g), WHITE), (_propeller(g), WHITE)]
    if name == "Target_Guns":
        return [(_brackets(g), WHITE), (union(g.poly((-0.6, -0.04), (-0.52, -0.22), (0.46, 0.18), (0.38, 0.34)), g.line(0.46, 0.14, 0.36, 0.38, 0.04)), WHITE), (g.circle(-0.22, -0.34, 0.2), STEEL)]
    if name == "Target_Sails":
        sail = g.poly((-0.46, 0.46), (0.46, 0.46), (0.36, -0.42), (0, -0.28), (-0.36, -0.42))
        return [(_brackets(g), WHITE), (union(sail, g.line(0, 0.6, 0, -0.6, 0.04), g.line(-0.56, 0.5, 0.56, 0.5, 0.04)), WHITE)]
    if name == "Target_Envelope":
        bag = g.box(0, 0.02, 0.58, 0.32, rnd=0.31)
        seams = union(g.line(-0.28, 0.32, -0.28, -0.3, 0.018), g.line(0.0, 0.34, 0.0, -0.32, 0.018), g.line(0.28, 0.32, 0.28, -0.3, 0.018))
        return [(_brackets(g), WHITE), (bag, WHITE), (seams, STEEL)]
    if name == "Target_LiftCore":
        return [(_brackets(g), WHITE), (_crystal(g, 0.62), CYAN)]
    if name == "Target_Reticle":
        ticks = union(g.line(0, 0.92, 0, 0.4, 0.05), g.line(0, -0.92, 0, -0.4, 0.05), g.line(0.92, 0, 0.4, 0, 0.05), g.line(-0.92, 0, -0.4, 0, 0.05))
        return [(union(g.ring(0, 0, 0.62, 0.05), ticks, g.circle(0, 0, 0.07)), WHITE)]
    if name == "Marker_WeakPoint":
        return [(g.ring(0, 0, 0.7, 0.06), RED), (g.star(0, 0, 0.92, 0.2, 4, 0.0), RED), (g.circle(0, 0, 0.14), WHITE)]
    if name == "Marker_Objective":
        return [(g.poly((0, 0.9), (0.72, 0), (0, -0.9), (-0.72, 0)), GOLD), (g.poly((0, 0.5), (0.4, 0), (0, -0.5), (-0.4, 0)), WHITE)]
    if name == "Marker_Waypoint":
        return [(union(g.circle(0, 0.26, 0.56), g.poly((-0.5, 0.04), (0.5, 0.04), (0, -0.9))), GOLD), (g.circle(0, 0.26, 0.24), INK)]
    if name == "Marker_EnemyFleet":
        ships = union(*(g.poly((cx - 0.3, cy), (cx + 0.3, cy), (cx + 0.18, cy - 0.16), (cx - 0.18, cy - 0.16)) for cx, cy in ((0, 0.1), (-0.5, -0.46), (0.5, -0.46))))
        bags = union(*(g.box(cx, cy + 0.24, 0.2, 0.11, rnd=0.1) for cx, cy in ((0, 0.1), (-0.5, -0.46), (0.5, -0.46))))
        return [(union(ships, bags), RED)]
    if name == "Hazard_Lightning":
        return [(_bolt(g), (0.86, 0.9, 1.0))]
    if name == "Hazard_Updraft":
        return [(union(g.line(-0.5, -0.76, -0.5, 0.3, 0.09), _chevron(g, -0.5, 0.38, 0.22, t=0.09)), CYAN), (union(g.line(0, -0.76, 0, 0.6, 0.09), _chevron(g, 0, 0.68, 0.22, t=0.09)), WHITE), (union(g.line(0.5, -0.76, 0.5, 0.3, 0.09), _chevron(g, 0.5, 0.38, 0.22, t=0.09)), CYAN)]
    if name == "Hazard_ToxicCloud":
        drips = union(g.line(-0.3, -0.42, -0.3, -0.64, 0.07), g.line(0.0, -0.42, 0.0, -0.8, 0.07), g.line(0.3, -0.42, 0.3, -0.62, 0.07))
        return [(drips, (0.76, 0.86, 0.34)), (_cloud(g, 0.1), GREEN)]
    if name == "Hazard_WindCurrent":
        return [(_swirl(g), (0.86, 0.96, 1.0))]
    if name == "Story_Surrender":
        flag = g.poly((-0.46, 0.8), (0.74, 0.66), (0.5, 0.36), (0.74, 0.04), (-0.46, 0.16))
        return [(g.line(-0.5, 0.86, -0.5, -0.86, 0.065), GOLD_DARK), (flag, WHITE)]
    if name == "Story_Bounty":
        bones = union(g.line(-0.8, -0.8, 0.8, 0.0, 0.07), g.line(0.8, -0.8, -0.8, 0.0, 0.07))
        return [(bones, STEEL), (_skull(g, 0, 0.26, 0.95), WHITE)]
    if name == "Story_Nemesis":
        blade = lambda sign: g.poly((sign * 0.34, 0.5), (sign * 0.84, 0.92), (sign * 0.66, 0.3))
        return [(union(blade(1), blade(-1)), RED), (_skull(g, 0, 0.0, 1.0), WHITE), (union(g.line(-0.36, 0.18, -0.08, 0.04, 0.04), g.line(0.36, 0.18, 0.08, 0.04, 0.04)), RED)]
    if name == "Story_Loyalty":
        heart = union(g.circle(-0.34, 0.26, 0.42), g.circle(0.34, 0.26, 0.42), g.poly((-0.73, 0.1), (0.73, 0.1), (0, -0.84)))
        return [(heart, RED), (g.circle(-0.34, 0.36, 0.11), WHITE)]
    if name == "Choice_PressGang":
        cuff = clip(g.ring(0, -0.42, 0.42, 0.075), g.box(0, -0.8, 0.8, 0.46))
        return [(_bust(g, 0, 0.95), WHITE), (union(g.circle(-0.44, -0.58, 0.14), g.circle(0.44, -0.58, 0.14), cuff), GOLD)]
    if name == "Ability_RookPrecision":
        return [(g.ring(0, 0, 0.56, 0.07), WHITE), (union(g.line(0, 0.86, 0, 0.3, 0.06), g.line(0, -0.86, 0, -0.3, 0.06), g.line(0.86, 0, 0.3, 0, 0.06), g.line(-0.86, 0, -0.3, 0, 0.06)), WHITE), (g.circle(0, 0, 0.16), ORANGE)]
    if name == "Ability_LyraWinds":
        return [(_swirl(g), WHITE)]
    if name == "Ability_LyraCloudStealth":
        slash = g.line(-0.68, -0.62, 0.68, 0.62, 0.075)
        return [(cut(_cloud(g, 0.0), g.line(-0.68, -0.62, 0.68, 0.62, 0.15)), WHITE), (slash, CYAN)]
    if name == "Ability_SableSabotage":
        return [(g.circle(-0.12, -0.2, 0.56), STEEL), (g.circle(-0.28, -0.04, 0.12), WHITE), (union(g.box(0.22, 0.3, 0.14, 0.14, rot=0.75), g.line(0.26, 0.34, 0.5, 0.56, 0.035)), WHITE), (g.star(0.58, 0.64, 0.28, 0.1, 6), ORANGE)]
    if name == "Ability_ThorneOverdrive":
        return [(_crystal(g, 0.86, -0.04), CYAN), (union(_chevron(g, 0, 0.1, 0.22, t=0.07), _chevron(g, 0, -0.26, 0.22, t=0.07)), WHITE)]
    if name == "Ability_ThornePatch":
        plate = g.box(0, 0, 0.66, 0.6, rot=0.12, rnd=0.08)
        rivets = union(*(g.circle(x, y, 0.08) for x, y in ((-0.48, 0.34), (0.42, 0.46), (0.48, -0.34), (-0.42, -0.46))))
        return [(plate, STEEL), (rivets, WHITE), (union(g.box(0, 0, 0.28, 0.08), g.box(0, 0, 0.08, 0.28)), CYAN)]
    if name == "Ability_MorrowRadar":
        sweep = g.poly((0, 0), (0.08, 0.9), (0.84, 0.3))
        return [(clip(sweep, g.circle(0, 0, 0.8)), (0.44, 0.9, 0.56)), (union(g.ring(0, 0, 0.8, 0.045), g.ring(0, 0, 0.42, 0.035)), WHITE), (union(g.circle(0.34, 0.5, 0.075), g.circle(-0.4, -0.22, 0.075)), RED), (g.circle(0, 0, 0.07), WHITE)]
    if name == "Accolade_Controller":
        bumpers = union(g.box(-0.50, 0.42, 0.24, 0.11, rot=0.06, rnd=0.06), g.box(0.50, 0.42, 0.24, 0.11, rot=-0.06, rnd=0.06))
        shell = union(
            g.box(0.0, 0.10, 0.52, 0.32, rnd=0.14),
            g.circle(-0.48, 0.06, 0.36),
            g.circle(0.48, 0.06, 0.36),
            g.line(-0.56, 0.04, -0.70, -0.48, 0.21),
            g.line(0.56, 0.04, 0.70, -0.48, 0.21),
        )
        pads = union(g.circle(-0.48, 0.06, 0.24), g.circle(0.48, 0.06, 0.24))
        dpad = union(g.box(-0.48, 0.06, 0.17, 0.055, rnd=0.02), g.box(-0.48, 0.06, 0.055, 0.17, rnd=0.02))
        dimple = g.circle(-0.48, 0.06, 0.03)
        menu_pills = union(g.line(-0.14, 0.00, -0.05, 0.07, 0.03), g.line(0.05, 0.00, 0.14, 0.07, 0.03))
        return [
            (bumpers, BRASS),
            (shell, SMOKE),
            (pads, IRON),
            (dpad, INK),
            (dimple, IRON),
            (menu_pills, IRON_DARK),
            (g.circle(0.48, 0.19, 0.064), GOLD),
            (g.circle(0.48, -0.07, 0.064), GREEN),
            (g.circle(0.35, 0.06, 0.064), BLUE),
            (g.circle(0.61, 0.06, 0.064), RED),
        ]
    raise KeyError(name)


def _medal(g, colour, border=BORDER_GOLD):
    outer, inner = border
    return [(g.circle(0, 0, 0.98), outer), (g.circle(0, 0, 0.91), inner), (g.circle(0, 0, 0.8), colour)]


def render_glyph(name, size):
    samples = 2
    px = size * samples
    axis = (np.arange(px, dtype=np.float32) + 0.5) / px * 2 - 1
    x, y = np.meshgrid(axis, -axis)
    full = G(x, y)
    medal = MEDALS.get(name)
    scale = 0.64 if medal else 0.88  # Leaves room for the ink line and any medal rim.
    inner = G(x / scale, y / scale)
    aa = 2.0 / px * 1.2
    layers = [(sdf * scale, colour) for sdf, colour in glyph_layers(name, inner)]
    base = _medal(full, medal, SKILL_BORDERS.get(name, BORDER_GOLD)) if medal else []
    image = np.zeros((px, px, 3), dtype=np.float32)
    # Ink first, then every shape in order. The ink follows the union of the whole glyph.
    ink_width = 0.05
    if medal:
        outer = np.minimum.reduce([s for s, _ in base])
        coverage = smoothstep(aa, -aa, outer - 0.0)
        image[...] = INK
    else:
        outer = np.minimum.reduce([s for s, _ in layers])
        coverage = smoothstep(aa, -aa, outer - ink_width)
        image[...] = INK
    for sdf, colour in base:
        mask = smoothstep(aa, -aa, sdf)[..., None]
        image = image * (1 - mask) + np.array(colour, dtype=np.float32) * mask
    if medal:
        # The glyph's own ink line inside the medal.
        glyph_all = np.minimum.reduce([s for s, _ in layers])
        mask = smoothstep(aa, -aa, glyph_all - 0.035)[..., None]
        image = image * (1 - mask) + np.array(INK, dtype=np.float32) * mask
    for sdf, colour in layers:
        mask = smoothstep(aa, -aa, sdf)[..., None]
        # One hard shadow band on the lower part of each shape, for the comic look.
        shade = 1 - 0.13 * smoothstep(-0.01, 0.01, -(y + 0.3 * scale) - 0.02 * np.sin(x * 9))[..., None]
        painted = np.array(colour, dtype=np.float32) * shade
        image = image * (1 - mask) + painted * mask
    out = np.dstack((image, coverage))
    return downsample(out, samples)


# ---- model icons -----------------------------------------------------------------------------

def _view_for(icon):
    """Camera direction in Blender space, from the model towards the camera."""
    group = icon.split("_")[0]
    if group == "Ship":
        return Vector((-0.78, -1.0, 0.3))
    if group == "Weapon":
        return Vector((0.0, -1.0, 0.0))
    if group == "Module":
        return Vector((-0.8, -1.0, 0.5))
    return Vector((-0.6, -1.0, 0.55))


def _lay_flat(icon):
    """Long weapons are stood on a diagonal, so they fill the square."""
    return icon.startswith("Weapon_") or icon in ("Ammo_Harpoon", "Ammo_Missile")


def _render_model(icon, base, path, size):
    from mathutils import Matrix

    kit.clear_scene()
    asset = f"{base}_HQ"
    mb, _, _ = catalog.build(asset)
    faction = catalog.DEFAULT_FACTIONS.get(base, palette.DEFAULT_FACTION)
    obj = mb.to_object(asset, kit.palette_material(True, faction))
    if _lay_flat(icon):
        obj.matrix_world = Matrix.Rotation(np.radians(-45), 4, "Y")
    bpy.context.view_layer.update()
    view = _view_for(icon).normalized()
    data = bpy.data.cameras.new("IconCam")
    data.type = "ORTHO"
    cam = bpy.data.objects.new("IconCam", data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    rotation = (-view).to_track_quat("-Z", "Y")
    right = rotation @ Vector((1, 0, 0))
    up = rotation @ Vector((0, 1, 0))
    world = [obj.matrix_world @ v.co for v in obj.data.vertices]
    xs = [p.dot(right) for p in world]
    ys = [p.dot(up) for p in world]
    zs = [p.dot(view) for p in world]
    mid = right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2)
    data.ortho_scale = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.14
    data.clip_end = (max(zs) - min(zs)) * 3 + 10
    cam.location = mid + view * (max(zs) + 2)
    cam.rotation_euler = rotation.to_euler()
    portraits._setup_render(path, size)
    bpy.ops.render.render(write_still=True)


def _compose_model(icon, path, sizes):
    img = bpy.data.images.load(str(path))
    size = img.size[0]
    rgba = np.array(img.pixels[:], dtype=np.float32).reshape(size, size, 4)[::-1]
    bpy.data.images.remove(img)
    alpha = rgba[:, :, 3]
    ink = ink_outline(alpha, max(2, size // 90))
    # Lifted well above the in-game look: icons are small and must pop off a busy HUD.
    lifted = np.clip(rgba[:, :, :3], 0, 1) ** 0.72 * 1.12
    rgb = lifted * alpha[..., None] + np.array(INK, dtype=np.float32) * (1 - alpha[..., None])
    coverage = ink
    medal = CHOICE_MEDAL.get(icon)
    if medal:
        axis = (np.arange(size, dtype=np.float32) + 0.5) / size * 2 - 1
        x, y = np.meshgrid(axis, -axis)
        g = G(x, y)
        aa = 2.0 / size
        back = np.zeros((size, size, 3), dtype=np.float32)
        back[...] = INK
        for sdf, colour in _medal(g, medal):
            m = smoothstep(aa, -aa, sdf)[..., None]
            back = back * (1 - m) + np.array(colour, dtype=np.float32) * m
        cover = smoothstep(aa, -aa, g.circle(0, 0, 0.98))
        # The model sits inside the medal at 76 percent, centred.
        inset = np.zeros_like(rgba)
        new = int(size * 0.76)
        step = (np.arange(new) * size / new).astype(int)
        small = np.dstack((rgb, ink))[step][:, step]
        off = (size - new) // 2
        inset[off:off + new, off:off + new] = small
        m = inset[..., 3:4]
        rgb = back * (1 - m) + inset[..., :3] * m
        coverage = np.maximum(cover, inset[..., 3])
    out = np.dstack((rgb, coverage))
    written = []
    for quality, target in sizes.items():
        dest = icon_path(icon, quality)
        write_png(dest, downsample(out, size // target))
        written.append(dest)
    return written


def icon_path(name, quality):
    return palette.TEXTURE_DIR / f"T_Icon_{name}_{quality}.png"


def generate_glyphs(names=None):
    written = []
    targets = names if names else fx_catalog.GLYPH_ICONS
    for name in targets:
        for quality, size in fx_catalog.ICON_SIZES.items():
            path = icon_path(name, quality)
            write_png(path, render_glyph(name, size))
            written.append(str(path))
    return written


def generate_model_icons(scratch, names=None):
    scene = bpy.context.scene
    engine, transparent = scene.render.engine, scene.render.film_transparent
    written = []
    for icon, base in fx_catalog.MODEL_ICONS.items():
        if names and icon not in names:
            continue
        path = Path(scratch) / f"icon_{icon}.png"
        _render_model(icon, base, path, 512)
        written += [str(p) for p in _compose_model(icon, path, fx_catalog.ICON_SIZES)]
    kit.clear_scene()
    portraits.restore_scene(engine, transparent)
    return written


def generate_all(scratch):
    return generate_glyphs() + generate_model_icons(scratch)
