"""Temporary bespoke cel-shaded fallback portraits for the 15 Free Skies pirate captains
whose Nano Banana comic portraits hit the 5-hour image quota (HTTP 429 RESOURCE_EXHAUSTED).

None of these 15 names are added to portrait_cast.SUPPLIED so future Nano Banana
regenerations replace them cleanly once quota resets (see portrait-drafts/PENDING.md).
"""
import math

from portrait_kit import rgb


def register(cast_dict, face, finish, hair_cap, goggles, coat, _spec):
    def _simple_hat(p, brim_w, crown_w, crown_h, col, band_col=None, z0=0.58):
        p.ball((0, 0.05, z0), (brim_w, 0.92, 0.14), col, root=p.head_root)
        p.ball((0, 0.08, z0 + crown_h * 0.45), (crown_w, 0.86, crown_h), col, root=p.head_root)
        if band_col:
            p.ball((0, -0.02, z0 + 0.10), (crown_w * 1.03, 0.88, 0.10), band_col, root=p.head_root)

    def _horns(p, z0, x0, dx, dz, r, col, tip_col=None):
        for sgn in (-1, 1):
            p.sweep([(sgn * x0, 0.0, z0), (sgn * (x0 + dx * 0.7), -0.04, z0 + dz * 0.5), (sgn * (x0 + dx), -0.08, z0 + dz)], [r, r * 0.75, r * 0.25], col, root=p.head_root)
            if tip_col:
                p.ball((sgn * (x0 + dx), -0.08, z0 + dz), (r * 0.45, r * 0.45, r * 0.45), tip_col, root=p.head_root)

    def _halo_ring(p, radius, thick, z, col):
        p.ring((0, 0.42, z), radius, thick, col, gloss=0.85, root=p.body_root)

    # ---- Layer 1: scrapwinds ----

    def barnaby_tusk(p):
        skin, shade, blush = rgb(214, 166, 128), rgb(150, 96, 76), rgb(198, 108, 86)
        brown, ivory, leather = rgb(88, 52, 30), rgb(232, 222, 198), rgb(78, 48, 32)
        face(p, skin, shade, blush, rgb(92, 118, 122), brown, inner=0.14, outer=0.06, thick=0.045)
        finish(p, skin, shade, neck=0.38)
        hair_cap(p, brown, line=0.52, nape=-0.7)
        p.ball((0, -0.58, -0.82), (0.62, 0.42, 0.36), brown, root=p.head_root)  # bushy beard
        _simple_hat(p, 1.18, 0.78, 0.42, leather, rgb(186, 142, 62), z0=0.64)
        _horns(p, 0.68, 0.68, 0.48, 0.38, 0.11, ivory)
        coat(p, 1.56, leather, ivory, rgb(164, 134, 86), gap=0.34, neck=0.48)

    def pip_knuckle(p):
        skin, shade, blush = rgb(218, 166, 126), rgb(156, 100, 78), rgb(214, 122, 94)
        blond, brass, leather = rgb(224, 184, 92), rgb(198, 152, 62), rgb(96, 62, 38)
        face(p, skin, shade, blush, rgb(64, 182, 198), rgb(150, 112, 48), inner=0.08, outer=0.16, thick=0.03)
        finish(p, skin, shade, neck=0.28)
        hair_cap(p, blond, line=0.56, nape=-0.6)
        _simple_hat(p, 0.84, 0.76, 0.32, leather, brass, z0=0.54)
        goggles(p, z=0.62, y=-0.84, spread=0.32, r=0.24, lens=rgb(82, 232, 238), frame=brass)
        _halo_ring(p, 1.05, 0.08, -0.5, rgb(240, 190, 62))
        coat(p, 1.24, brass, leather, rgb(212, 204, 182), gap=0.28, neck=0.38)

    def mordo_vat(p):
        skin, shade, blush = rgb(166, 150, 118), rgb(104, 96, 70), rgb(124, 134, 78)
        black, toxic, brass = rgb(34, 34, 42), rgb(110, 214, 72), rgb(186, 142, 62)
        face(p, skin, shade, blush, toxic, black, inner=0.18, outer=0.12, thick=0.035)
        finish(p, skin, shade, neck=0.34)
        p.ball((0, 0.14, 0.28), (1.02, 1.02, 0.96), black, root=p.head_root)  # deep cowl hood
        p.plate([(-0.46, -0.96, -0.40), (0.46, -0.96, -0.40), (0.36, -0.98, -0.94), (-0.36, -0.98, -0.94)], 0.10, rgb(72, 78, 84), root=p.head_root)
        p.ball((0, 0.86, -0.40), (0.85, 0.75, 1.05), toxic, gloss=0.7, root=p.body_root)  # acid vat behind back
        p.ball((0, 0.86, 0.62), (0.90, 0.80, 0.18), brass, gloss=0.8, root=p.body_root)
        coat(p, 1.40, black, toxic, rgb(52, 68, 42), gap=0.26, neck=0.42)

    # ---- Layer 2: jetstream ----

    def tariq_saffron(p):
        skin, shade, blush = rgb(186, 128, 86), rgb(124, 74, 54), rgb(172, 92, 72)
        black, saffron, gold, ivory = rgb(28, 24, 26), rgb(224, 134, 34), rgb(242, 192, 64), rgb(236, 228, 210)
        face(p, skin, shade, blush, rgb(86, 52, 28), black, inner=0.12, outer=0.14, thick=0.04)
        finish(p, skin, shade, neck=0.35)
        p.ball((0, -0.60, -0.82), (0.46, 0.34, 0.30), black, root=p.head_root)  # pointed desert beard
        p.ball((0, 0.04, 0.78), (1.06, 0.94, 0.48), saffron, root=p.head_root)  # broad saffron turban
        p.ring((0, -0.02, 0.62), 0.92, 0.08, gold, gloss=0.85, root=p.head_root)
        p.ball((0, -0.88, 0.82), (0.16, 0.12, 0.18), rgb(206, 36, 62), gloss=0.9, root=p.head_root)  # ruby clasp
        p.sweep([(0, -0.82, 0.94), (0.04, -0.64, 1.56), (0.14, -0.44, 1.98)], [0.12, 0.22, 0.04], ivory, root=p.head_root)
        coat(p, 1.46, ivory, gold, saffron, gap=0.32, neck=0.44)

    def vittoria_masque(p):
        skin, shade, blush = rgb(232, 202, 184), rgb(168, 126, 122), rgb(214, 132, 138)
        ivory, black, gold, velvet, teal = rgb(242, 240, 232), rgb(30, 28, 38), rgb(236, 186, 62), rgb(118, 22, 54), rgb(62, 206, 196)
        face(p, skin, shade, blush, teal, black, inner=0.10, outer=0.18, thick=0.03)
        finish(p, skin, shade, neck=0.32)
        p.plate([(-0.56, -0.96, 0.34), (0.56, -0.96, 0.34), (0.48, -1.00, -0.58), (0.0, -1.02, -0.78), (-0.48, -1.00, -0.58)], 0.10, ivory, root=p.head_root)
        for sign in (-1, 1):
            p.ball((sign * 0.29, -1.02, 0.02), (0.15, 0.05, 0.09), black, root=p.head_root)
            p.ball((sign * 0.29, -1.04, 0.02), (0.07, 0.04, 0.06), teal, root=p.head_root)
        p.ball((0, 0.08, 0.72), (1.36, 0.56, 0.42), black, root=p.head_root)  # wide bicorne
        p.ball((0, -0.22, 0.70), (1.22, 0.16, 0.10), gold, gloss=0.9, root=p.head_root)
        p.sweep([(-0.62, 0.0, 0.94), (-0.98, 0.2, 1.48), (-1.12, 0.3, 1.84)], [0.16, 0.24, 0.06], teal, root=p.head_root)
        coat(p, 1.40, velvet, gold, ivory, gap=0.30, neck=0.42)

    def koa_mako(p):
        skin, shade, blush = rgb(146, 94, 62), rgb(92, 52, 36), rgb(154, 72, 54)
        black, teal, ivory, wood = rgb(26, 22, 24), rgb(44, 152, 174), rgb(236, 228, 206), rgb(142, 96, 56)
        face(p, skin, shade, blush, rgb(70, 44, 24), black, inner=0.14, outer=0.08, thick=0.042)
        finish(p, skin, shade, neck=0.38)
        hair_cap(p, black, line=0.56, nape=-0.65)
        p.ball((0, 0.12, 1.02), (0.34, 0.34, 0.32), black, root=p.head_root)  # topknot
        p.sweep([(-0.74, 0.12, 1.02), (0.74, 0.12, 1.02)], 0.055, ivory, root=p.head_root)  # bone hair-pin
        p.ring((0, 0.0, 0.56), 0.76, 0.06, teal, root=p.head_root)
        p.ring((0, -0.10, -1.28), 0.72, 0.09, ivory, root=p.body_root)  # shark-tooth collar
        coat(p, 1.54, skin, teal, wood, gap=0.62, neck=0.44)

    def freya_lindholm(p):
        skin, shade, blush = rgb(234, 192, 164), rgb(174, 118, 104), rgb(222, 126, 118)
        blond, brass, leather, crimson = rgb(226, 190, 96), rgb(196, 150, 62), rgb(94, 60, 38), rgb(186, 36, 42)
        face(p, skin, shade, blush, rgb(52, 126, 214), rgb(164, 126, 58), inner=0.08, outer=0.16, thick=0.032)
        finish(p, skin, shade, neck=0.31)
        hair_cap(p, blond, line=0.52, nape=-0.7)
        for sgn in (-1, 1):
            p.sweep([(sgn * 0.72, 0.1, 0.1), (sgn * 0.80, 0.1, -0.95)], [0.16, 0.10], blond, root=p.head_root)
            p.plate([(sgn * 0.76, 0.0, 0.36), (sgn * 1.48, 0.25, 0.86), (sgn * 1.24, 0.30, 0.22)], 0.10, rgb(238, 192, 62), root=p.head_root)
        goggles(p, z=0.62, y=-0.84, spread=0.31, r=0.20, lens=rgb(112, 206, 240), frame=brass)
        p.ring((0, 0.0, -1.26), 0.56, 0.16, crimson, root=p.body_root)  # flying scarf
        coat(p, 1.38, leather, brass, rgb(42, 62, 104), gap=0.28, neck=0.40)

    # ---- Layer 3: citadel ----

    def vespera_moth(p):
        skin, shade, blush = rgb(234, 224, 232), rgb(162, 138, 174), rgb(212, 148, 190)
        silver, violet, abyss, ivory = rgb(224, 224, 238), rgb(180, 96, 248), rgb(34, 22, 48), rgb(238, 234, 242)
        face(p, skin, shade, blush, violet, rgb(120, 88, 138), inner=0.06, outer=0.20, thick=0.028)
        finish(p, skin, shade, neck=0.30)
        hair_cap(p, silver, line=0.54, nape=-0.7)
        for sgn in (-1, 1):
            p.sweep([(sgn * 0.26, -0.05, 0.80), (sgn * 0.86, -0.08, 1.46), (sgn * 1.12, 0.02, 1.88)], [0.08, 0.15, 0.04], violet, root=p.head_root)
            p.plate([(sgn * 0.45, 0.45, -1.2), (sgn * 2.1, 0.72, 0.4), (sgn * 1.9, 0.75, -2.0)], 0.10, violet, root=p.body_root)
        p.ring((0, 0.0, -1.22), 0.74, 0.18, ivory, root=p.body_root)  # Elizabethan ruff
        coat(p, 1.34, abyss, violet, ivory, gap=0.26, neck=0.42)

    def kazimir_varga(p):
        skin, shade, blush = rgb(226, 178, 146), rgb(162, 108, 92), rgb(206, 114, 96)
        brown, steel, crimson, ivory, gold = rgb(92, 54, 34), rgb(166, 178, 192), rgb(172, 34, 40), rgb(238, 236, 228), rgb(236, 190, 62)
        face(p, skin, shade, blush, rgb(70, 56, 44), brown, inner=0.14, outer=0.10, thick=0.04)
        finish(p, skin, shade, neck=0.36)
        for sgn in (-1, 1):
            p.sweep([(sgn * 0.04, -1.03, -0.44), (sgn * 0.28, -1.02, -0.48), (sgn * 0.48, -0.92, -0.40)], [0.06, 0.075, 0.02], brown, depth=0.6)
            p.plate([(sgn * 0.55, 0.42, -1.5), (sgn * 1.48, 0.70, 1.45), (sgn * 1.18, 0.72, 1.55), (sgn * 0.45, 0.42, -0.9)], 0.10, ivory, root=p.body_root)
        p.ball((0, 0.06, 0.56), (0.88, 0.88, 0.62), steel, gloss=0.85, root=p.head_root)
        p.plate([(-0.10, -0.45, 0.96), (0.10, -0.45, 0.96), (0.10, 0.65, 1.45), (-0.10, 0.65, 1.45)], 0.10, crimson, root=p.head_root)
        coat(p, 1.50, steel, gold, crimson, gap=0.30, neck=0.44)

    def greta_voss(p):
        skin, shade, blush = rgb(232, 192, 168), rgb(168, 120, 108), rgb(214, 124, 118)
        grey, navy, gold, cyan = rgb(176, 180, 188), rgb(34, 46, 82), rgb(238, 192, 62), rgb(78, 224, 238)
        face(p, skin, shade, blush, rgb(82, 116, 138), grey, inner=0.08, outer=0.18, thick=0.032)
        finish(p, skin, shade, neck=0.33)
        hair_cap(p, grey, line=0.56, nape=-0.62)
        _simple_hat(p, 0.96, 0.74, 0.28, navy, gold, z0=0.60)
        p.ring((0.31, -1.00, 0.04), 0.22, 0.035, gold, gloss=0.9)  # magnifying monocle
        p.disc((0.31, -1.02, 0.04), 0.19, cyan, gloss=0.9, outline=0.0)
        _halo_ring(p, 1.62, 0.11, -0.05, gold)  # signature golden clock halo
        coat(p, 1.38, navy, gold, rgb(228, 222, 206), gap=0.28, neck=0.42)

    # ---- Layer 4: maelstrom ----

    def nyx_rift(p):
        skin, shade, blush = rgb(228, 218, 234), rgb(146, 122, 168), rgb(190, 126, 194)
        abyss, plasma = rgb(20, 16, 36), rgb(190, 92, 255)
        face(p, skin, shade, blush, plasma, abyss, inner=0.12, outer=0.18, thick=0.03)
        finish(p, skin, shade, neck=0.30)
        hair_cap(p, abyss, line=0.50, nape=-0.76)
        p.plate([(-0.48, -0.96, -0.44), (0.48, -0.96, -0.44), (0.38, -1.00, -0.92), (-0.38, -1.00, -0.92)], 0.10, abyss, root=p.head_root)
        p.plate([(-0.18, -0.78, 0.62), (0.18, -0.78, 0.62), (0.0, -0.74, 1.28)], 0.10, plasma, root=p.head_root)
        _halo_ring(p, 1.56, 0.09, 0.15, plasma)
        _halo_ring(p, 1.28, 0.06, 0.15, abyss)
        coat(p, 1.36, abyss, plasma, rgb(42, 26, 62), gap=0.28, neck=0.42)

    # ---- Layer 5: stratum ----

    def vikram_dev(p):
        skin, shade, blush = rgb(138, 86, 56), rgb(84, 48, 34), rgb(144, 66, 52)
        black, emerald, gold, cyan = rgb(26, 22, 24), rgb(26, 134, 88), rgb(244, 194, 62), rgb(72, 224, 236)
        face(p, skin, shade, blush, rgb(76, 48, 28), black, inner=0.10, outer=0.16, thick=0.04)
        finish(p, skin, shade, neck=0.35)
        for sgn in (-1, 1):
            p.sweep([(sgn * 0.04, -1.03, -0.44), (sgn * 0.28, -1.02, -0.48), (sgn * 0.46, -0.92, -0.40)], [0.06, 0.07, 0.02], black, depth=0.6)
        p.ball((0, 0.04, 0.80), (1.06, 0.94, 0.50), emerald, root=p.head_root)
        p.ring((0, -0.02, 0.62), 0.92, 0.08, gold, gloss=0.85, root=p.head_root)
        p.ball((0, -0.88, 0.82), (0.18, 0.12, 0.20), cyan, gloss=0.95, root=p.head_root)
        for i in range(7):
            a = -1.25 + 2.50 * i / 6.0
            tx, tz = 1.85 * math.sin(a), -0.35 + 1.85 * math.cos(a)
            p.ball((tx, 0.72, tz), (0.28, 0.10, 0.34), emerald, root=p.body_root)
            p.ball((tx, 0.62, tz), (0.13, 0.08, 0.15), cyan if i % 2 == 0 else rgb(48, 114, 222), root=p.body_root)
        coat(p, 1.48, emerald, gold, rgb(236, 228, 206), gap=0.30, neck=0.44)

    def celestine_orbis(p):
        skin, shade, blush = rgb(236, 198, 174), rgb(172, 126, 112), rgb(222, 134, 126)
        blond, navy, gold, cyan = rgb(224, 190, 108), rgb(28, 44, 88), rgb(242, 194, 64), rgb(78, 224, 238)
        face(p, skin, shade, blush, rgb(56, 168, 212), rgb(166, 130, 68), inner=0.08, outer=0.16, thick=0.03)
        finish(p, skin, shade, neck=0.31)
        hair_cap(p, blond, line=0.52, nape=-0.7)
        _simple_hat(p, 1.24, 0.76, 0.38, navy, gold, z0=0.62)
        p.ball((0, -0.78, 0.80), (0.15, 0.10, 0.15), cyan, gloss=0.95, root=p.head_root)
        _halo_ring(p, 1.62, 0.08, -0.25, gold)
        coat(p, 1.38, navy, gold, rgb(236, 232, 222), gap=0.28, neck=0.42)

    def seraphina_dawn(p):
        skin, shade, blush = rgb(234, 192, 164), rgb(172, 120, 106), rgb(222, 126, 114)
        red, gold, ember, ivory, crimson = rgb(186, 72, 34), rgb(244, 194, 60), rgb(255, 116, 36), rgb(238, 234, 224), rgb(172, 34, 40)
        face(p, skin, shade, blush, ember, red, inner=0.12, outer=0.14, thick=0.034)
        finish(p, skin, shade, neck=0.33)
        hair_cap(p, red, line=0.52, nape=-0.72)
        p.ball((0, 0.06, 0.62), (0.86, 0.86, 0.56), gold, gloss=0.9, root=p.head_root)
        p.plate([(-0.14, -0.58, 0.84), (0.14, -0.58, 0.84), (0.0, 0.10, 1.72)], 0.10, ember, root=p.head_root)
        for sgn in (-1, 1):
            p.plate([(sgn * 0.65, 0.42, -1.2), (sgn * 1.95, 0.72, 0.95), (sgn * 1.55, 0.72, -1.2)], 0.10, ember, root=p.body_root)
        coat(p, 1.44, ivory, gold, crimson, gap=0.28, neck=0.42)

    def maximilian_glass(p):
        skin, shade, blush = rgb(238, 212, 198), rgb(176, 134, 128), rgb(222, 138, 138)
        white, gold, velvet, cyan = rgb(238, 238, 242), rgb(244, 194, 62), rgb(118, 22, 54), rgb(182, 234, 255)
        face(p, skin, shade, blush, rgb(70, 96, 136), rgb(164, 164, 174), inner=0.06, outer=0.22, thick=0.028)
        finish(p, skin, shade, neck=0.34)
        p.ball((0, 0.10, 0.68), (1.02, 0.92, 0.62), white, root=p.head_root)  # powdered wig
        for sgn in (-1, 1):
            p.ball((sgn * 0.92, 0.08, -0.10), (0.34, 0.42, 0.62), white, root=p.head_root)
        p.plate([(0.02, -0.98, 0.42), (0.62, -0.90, 0.36), (0.58, -0.92, -0.34), (0.04, -1.00, -0.26)], 0.10, gold, root=p.head_root)  # half-gold opera mask
        for sgn in (-1, 1):
            p.ball((sgn * 1.02, 0.0, -1.38), (0.28, 0.24, 0.22), gold, gloss=0.9, root=p.body_root)
            p.plate([(sgn * 0.92, -0.10, -1.55), (sgn * 1.12, -0.10, -1.55), (sgn * 1.02, -0.10, -2.18)], 0.10, cyan, root=p.body_root)
        coat(p, 1.46, velvet, gold, white, gap=0.30, neck=0.44)

    cast_dict.update({
        "BarnabyTusk": _spec(barnaby_tusk, rgb(86, 70, 38), rgb(212, 168, 84), rgb(246, 212, 132), rival=True, motif="rays", turn=0.24, span=5.4, target=-0.32),
        "PipKnuckle": _spec(pip_knuckle, rgb(92, 56, 28), rgb(228, 168, 72), rgb(252, 214, 128), rival=True, motif="wind", turn=0.26, span=5.1, target=-0.28),
        "MordoVat": _spec(mordo_vat, rgb(24, 62, 40), rgb(118, 224, 86), rgb(182, 255, 146), rival=True, motif="moonharbor", turn=0.20, span=5.2, target=-0.30),
        "TariqSaffron": _spec(tariq_saffron, rgb(128, 66, 18), rgb(244, 178, 62), rgb(255, 224, 132), rival=True, motif="rays", turn=0.24, span=5.4, target=-0.24),
        "VittoriaMasque": _spec(vittoria_masque, rgb(52, 22, 68), rgb(196, 144, 214), rgb(112, 232, 222), rival=True, motif="moonharbor", turn=0.22, span=5.5, target=-0.24),
        "KoaMako": _spec(koa_mako, rgb(22, 86, 114), rgb(112, 224, 236), rgb(236, 248, 252), rival=True, motif="wind", turn=0.24, span=5.2, target=-0.28),
        "FreyaLindholm": _spec(freya_lindholm, rgb(32, 76, 138), rgb(192, 224, 252), rgb(246, 212, 122), rival=True, motif="cliffwind", turn=0.24, span=5.3, target=-0.26),
        "VesperaMoth": _spec(vespera_moth, rgb(44, 22, 76), rgb(184, 124, 244), rgb(228, 194, 255), rival=True, motif="moonharbor", turn=0.22, span=5.5, target=-0.24),
        "KazimirVarga": _spec(kazimir_varga, rgb(36, 52, 98), rgb(206, 216, 234), rgb(252, 216, 128), rival=True, motif="rays", turn=0.22, span=5.5, target=-0.22),
        "GretaVoss": _spec(greta_voss, rgb(34, 48, 78), rgb(214, 178, 92), rgb(252, 224, 132), rival=True, motif="rays", turn=0.20, span=5.6, target=-0.22),
        "NyxRift": _spec(nyx_rift, rgb(28, 14, 52), rgb(184, 86, 248), rgb(226, 168, 255), rival=True, motif="moonharbor", turn=0.22, span=5.5, target=-0.24),
        "VikramDev": _spec(vikram_dev, rgb(16, 78, 62), rgb(232, 186, 68), rgb(118, 238, 236), rival=True, motif="rays", turn=0.20, span=5.8, target=-0.24),
        "CelestineOrbis": _spec(celestine_orbis, rgb(22, 42, 92), rgb(218, 182, 88), rgb(138, 232, 252), rival=True, motif="rays", turn=0.22, span=5.6, target=-0.24),
        "SeraphinaDawn": _spec(seraphina_dawn, rgb(112, 34, 24), rgb(252, 172, 62), rgb(255, 228, 146), rival=True, motif="rays", turn=0.22, span=5.7, target=-0.24),
        "MaximilianGlass": _spec(maximilian_glass, rgb(76, 18, 42), rgb(244, 198, 92), rgb(198, 238, 255), rival=True, motif="rays", turn=0.22, span=5.5, target=-0.24),
    })
