"""EMBLADE STARGAZE wardrobe overlays (hats, glasses, jackets, sleeves, skirts, shoes, beards, accessories) built from smooth primitives
that attach to the shared Person rig (model / armR / foreR / legL / legR) so they animate with walking, driving and emotes."""
import math
from panda3d.core import NodePath
from fs_avatar import Mesh, _put


def _eyes(p):
    m = p.model; e = m.find("**/eyes")
    if e.is_empty(): return (0.0, -0.032, 1.578)
    a, b = e.get_tight_bounds(m); return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2)


def _put_m(p, name, mesh, parent=None, gloss=0.15, sheen=0.4):
    n = _put(parent or p.model, name, mesh, p.app, gloss, sheen); n.set_tag("gear", name); return n


def clear(p):
    for n in p.model.find_all_matches("**/=gear"): n.remove_node()
    for n in (p.armR, p.armL, p.foreR, p.foreL, p.legL, p.legR):
        if n is not None and not n.is_empty():
            for g in n.find_all_matches("**/=gear"): g.remove_node()


# ------------------------------------------------------------------ hats
def hat(p, kind, col):
    if kind == "none": return
    ex, ey, ez = _eyes(p); c = (ex, 0.035, 1.645); m = Mesh(); dark = tuple(max(0, v * 0.6) for v in col)
    if kind == "cap":
        m.blob(c, (0.108, 0.124, 0.075), col); m.blob((ex, -0.092, 1.636), (0.085, 0.06, 0.009), dark); m.blob((ex, -0.07, 1.705), (0.014, 0.014, 0.01), dark)
    elif kind == "beanie":
        m.blob((ex, 0.035, 1.64), (0.112, 0.127, 0.09), col); m.tube((ex - 0.108, 0.02, 1.625), (ex + 0.108, 0.02, 1.625), 0.02, 0.02, dark, 8)
        m.blob((ex, 0.035, 1.735), (0.025, 0.025, 0.025), dark)
    elif kind == "fedora":
        m.blob((ex, 0.035, 1.665), (0.1, 0.115, 0.075), col); m.blob((ex, 0.025, 1.64), (0.185, 0.2, 0.01), col)
        m.tube((ex - 0.1, 0.02, 1.655), (ex + 0.1, 0.02, 1.655), 0.016, 0.016, dark, 8)
    elif kind == "bucket":
        m.blob((ex, 0.035, 1.655), (0.108, 0.122, 0.07), col); m.blob((ex, 0.02, 1.625), (0.16, 0.17, 0.012), col)
    elif kind == "hood":      # hoodie hood worn up
        m.blob((ex, 0.05, 1.64), (0.125, 0.14, 0.105), col); m.blob((ex, -0.065, 1.66), (0.08, 0.02, 0.08), tuple(v * 0.35 for v in col))
    elif kind == "headband":
        m.tube((ex - 0.1, 0.03, 1.665), (ex + 0.1, 0.03, 1.665), 0.02, 0.02, col, 8)
    _put_m(p, "gear_hat", m, gloss=0.1, sheen=0.5)


def cap(p, col, badge=False):
    hat(p, "cap", col)
    if badge:
        ex, ey, ez = _eyes(p); m = Mesh(); m.blob((ex, -0.065, 1.69), (0.016, 0.006, 0.016), (1.0, 0.85, 0.2)); _put_m(p, "gear_badge", m, gloss=0.8, sheen=0.0)


# ------------------------------------------------------------------ glasses
def glasses(p, kind, col):
    if kind == "none": return
    ex, ey, ez = _eyes(p); m = Mesh(); y = ey - 0.032; z = ez + 0.0; sp = 0.031
    lens = (0.02, 0.02, 0.025, 1) if kind in ("shades", "aviator") else (0.7, 0.85, 0.95, 1)
    rr = {"round": 0.021, "shades": 0.024, "aviator": 0.025, "square": 0.022}.get(kind, 0.022)
    for sx in (-1, 1):
        cx = ex + sx * sp
        if kind in ("round", "aviator"):
            for k in range(12):
                a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
                m.tube((cx + rr * math.cos(a0), y, z + rr * math.sin(a0)), (cx + rr * math.cos(a1), y, z + rr * math.sin(a1)), 0.003, 0.003, col, 5)
        else:
            for (a, b) in (((-rr, -rr * 0.8), (rr, -rr * 0.8)), ((rr, -rr * 0.8), (rr, rr * 0.8)), ((rr, rr * 0.8), (-rr, rr * 0.8)), ((-rr, rr * 0.8), (-rr, -rr * 0.8))):
                m.tube((cx + a[0], y, z + a[1]), (cx + b[0], y, z + b[1]), 0.0035, 0.0035, col, 5)
        m.blob((cx, y + 0.002, z), (rr * 0.92, 0.002, rr * 0.82), lens, 10, 6)
        m.tube((ex + sx * (sp + rr), y, z + 0.004), (ex + sx * 0.098, 0.03, z + 0.008), 0.0035, 0.0035, col, 5)
    m.tube((ex - sp + rr, y, z + 0.006), (ex + sp - rr, y, z + 0.006), 0.003, 0.003, col, 5)
    _put_m(p, "gear_glasses", m, gloss=0.8, sheen=0.0)


# ------------------------------------------------------------------ facial hair
def beard(p, kind, col):
    if kind == "none": return
    ex, ey, ez = _eyes(p); m = Mesh(); y = ey - 0.02
    if kind == "stubble":
        m.blob((ex, y - 0.005, ez - 0.062), (0.066, 0.045, 0.045), tuple(v * 1.6 + 0.12 for v in col)); 
    elif kind == "beard":
        m.blob((ex, y + 0.0, ez - 0.07), (0.075, 0.062, 0.058), col); m.blob((ex, y - 0.03, ez - 0.085), (0.045, 0.035, 0.05), col)
        m.blob((ex, y - 0.04, ez - 0.04), (0.035, 0.008, 0.012), col)
    elif kind == "moustache":
        m.blob((ex, y - 0.045, ez - 0.038), (0.04, 0.012, 0.01), col)
    elif kind == "goatee":
        m.blob((ex, y - 0.045, ez - 0.095), (0.022, 0.02, 0.04), col); m.blob((ex, y - 0.045, ez - 0.04), (0.03, 0.008, 0.01), col)
    _put_m(p, "gear_beard", m, gloss=0.05, sheen=0.3)


# ------------------------------------------------------------------ hair extras
def hair_extra(p, style, col):
    ex, ey, ez = _eyes(p); m = Mesh()
    if style == "bun": m.blob((ex, 0.14, 1.72), (0.05, 0.05, 0.05), col)
    elif style == "ponytail":
        m.blob((ex, 0.13, 1.66), (0.03, 0.03, 0.03), col); m.tube((ex, 0.14, 1.65), (ex, 0.18, 1.42), 0.035, 0.02, col)
    elif style == "afro": m.blob((ex, 0.05, 1.68), (0.15, 0.15, 0.13), col, 16, 10)
    elif style == "mohawk":
        for k in range(7): m.blob((ex, -0.07 + k * 0.032, 1.745 - abs(k - 2.5) * 0.008), (0.016, 0.022, 0.05), col)
    elif style == "long":
        m.tube((ex - 0.075, 0.07, 1.62), (ex - 0.085, 0.09, 1.30), 0.03, 0.045, col); m.tube((ex + 0.075, 0.07, 1.62), (ex + 0.085, 0.09, 1.30), 0.03, 0.045, col)
        m.blob((ex, 0.11, 1.45), (0.1, 0.045, 0.17), col)
    elif style == "pigtails":
        for sx in (-1, 1): m.tube((ex + sx * 0.09, 0.05, 1.67), (ex + sx * 0.14, 0.07, 1.42), 0.03, 0.02, col)
    elif style == "curly":
        import random as _r; rng = _r.Random(5)
        for k in range(30):
            a = rng.uniform(0, 2 * math.pi); e = rng.uniform(0.1, 1.3)
            m.blob((ex + 0.11 * math.sin(e) * math.cos(a), 0.04 + 0.12 * math.sin(e) * math.sin(a), 1.62 + 0.1 * math.cos(e)), (0.04, 0.04, 0.04), col, 8, 6)
    if m.V: _put_m(p, "gear_hair", m, gloss=0.3, sheen=0.3)


# ------------------------------------------------------------------ torso / sleeves
def sleeves(p, col, length="long", dark=None, grow=0.0):
    """overlay sleeves that follow the arm swing (upper arm + forearm)"""
    for ar, fo in ((p.armR, p.foreR), (p.armL, p.foreL)):
        if ar.is_empty(): continue
        m = Mesh(); m.tube((0, 0.0, 0.035), (0, 0.0, -0.245), 0.056 + grow, 0.05 + grow, col, 12)
        _put_m(p, "gear_sleeve", m, parent=ar, gloss=0.1, sheen=0.5)
        if length == "long" and not fo.is_empty():
            m2 = Mesh(); m2.tube((0, 0, 0.0), (0, 0, -0.235), 0.05 + grow, 0.043 + grow, col, 12)
            if dark is not None: m2.tube((0, 0, -0.225), (0, 0, -0.245), 0.047, 0.047, dark, 12)
            _put_m(p, "gear_sleeve2", m2, parent=fo, gloss=0.1, sheen=0.5)


def torso(p, col, kind="tee", hem=0.95, grow=0.012, male=False, detail=None):
    """clothing shell over the chest / belly (used by jackets, hoodies and every top on the bare-leg body)"""
    rx = (0.208 if male else 0.19) + grow; ry = 0.118 + grow; m = Mesh(); dark = tuple(v * 0.6 for v in col)
    prof = [(hem, rx * 0.86, ry * 0.9), (hem + 0.05, rx * 0.9, ry * 0.95), (1.1, rx * 0.88, ry * 0.93), (1.2, rx * 0.95, ry), (1.3, rx * 1.02, ry), (1.38, rx * 1.0, ry * 0.92),
            (1.425, rx * 0.72, ry * 0.7), (1.445, rx * 0.4, ry * 0.5)]
    m.lathe(prof, col, 24, yoff=0.005)
    for sx in (-1, 1): m.blob((sx * (rx - 0.008), 0.01, 1.355), (0.062, 0.07, 0.06), col)
    if detail == "hoodie":
        m.blob((0, 0.085, 1.42), (0.12, 0.06, 0.07), dark); m.blob((0, -0.115, 1.12), (0.115, 0.03, 0.06), dark)
        for sx in (-1, 1): m.tube((sx * 0.035, -0.125, 1.39), (sx * 0.04, -0.135, 1.25), 0.006, 0.006, (0.95, 0.95, 0.95), 6)
    elif detail in ("jacket", "bomber", "leather", "denim", "blazer"):
        m.tube((0, -0.128, hem + 0.02), (0, -0.126, 1.4), 0.011, 0.011, (0.72, 0.72, 0.76), 6)
        m.blob((-0.07, -0.05, 1.41), (0.06, 0.08, 0.03), dark); m.blob((0.07, -0.05, 1.41), (0.06, 0.08, 0.03), dark)
        if detail == "bomber": m.tube((-rx, 0, hem + 0.02), (rx, 0, hem + 0.02), 0.03, 0.03, dark, 10)
        if detail == "blazer":
            for k in range(3): m.blob((0.03, -0.126, 1.2 - k * 0.07), (0.01, 0.004, 0.01), (0.9, 0.85, 0.5), 6, 4)
    elif detail == "puffer":
        for k in range(5): m.tube((-rx * 1.03, 0, 1.0 + k * 0.09), (rx * 1.03, 0, 1.0 + k * 0.09), 0.012, 0.012, dark, 10)
        m.blob((0, -0.02, 1.43), (0.1, 0.1, 0.045), col)
    elif detail == "shirt":
        m.tube((0, -0.123, hem + 0.02), (0, -0.121, 1.4), 0.004, 0.004, dark, 5)
        for k in range(5): m.blob((0.0, -0.124, 1.04 + k * 0.08), (0.007, 0.004, 0.007), (0.95, 0.95, 0.95), 6, 4)
        m.blob((-0.04, -0.05, 1.42), (0.04, 0.06, 0.02), col); m.blob((0.04, -0.05, 1.42), (0.04, 0.06, 0.02), col)
    elif detail == "polo":
        m.blob((-0.04, -0.05, 1.42), (0.04, 0.06, 0.02), dark); m.blob((0.04, -0.05, 1.42), (0.04, 0.06, 0.02), dark)
    elif detail == "dress":
        m.lathe([(0.55, 0.30, 0.2), (0.7, 0.26, 0.18), (0.85, 0.22, 0.15), (0.95, 0.19, 0.13)], col, 24, yoff=0.005)
    return _put_m(p, "gear_torso", m, gloss=0.1, sheen=0.5)


# ------------------------------------------------------------------ lower body
def skirt(p, col, length=0.5):
    m = Mesh(); zt = 1.0; zb = zt - length
    m.lathe([(zb, 0.25 + length * 0.1, 0.19 + length * 0.07), (zb + length * 0.5, 0.2, 0.15), (zt, 0.175, 0.125)], col, 28, yoff=0.005)
    return _put_m(p, "gear_skirt", m, gloss=0.1, sheen=0.5)


def leg_tubes(p, col, z0, z1, r0, r1):
    for lg in (p.legL, p.legR):
        if lg.is_empty(): continue
        m = Mesh(); m.tube((0, 0.0, z0), (0, 0.0, z1), r0, r1, col, 12); _put_m(p, "gear_leg", m, parent=lg, gloss=0.1, sheen=0.5)


def shoes(p, kind, col):
    """overlays for shoes (legs sit on the foot: kind sneaker / boots / hightop / loafer / sandal)"""
    for lg in (p.legL, p.legR):
        if lg.is_empty(): continue
        a, b = lg.get_tight_bounds(lg); cx = (a[0] + b[0]) / 2; zf = a[2]
        m = Mesh(); dark = tuple(v * 0.5 for v in col); sole = (0.95, 0.95, 0.95) if kind != "boots" else (0.08, 0.08, 0.09)
        fy = a[1] * 0.55 + b[1] * 0.1
        m.blob((cx, fy, zf + 0.05), (0.058, 0.125, 0.048), col, 12, 8); m.blob((cx, fy, zf + 0.012), (0.06, 0.13, 0.014), sole, 10, 5)
        if kind in ("boots", "hightop"):
            top = 0.34 if kind == "boots" else 0.17
            m.tube((cx, 0.0, zf + 0.04), (cx, 0.0, zf + top), 0.058, 0.06, col, 12)
        if kind == "sandal": m = Mesh(); m.blob((cx, fy, zf + 0.012), (0.055, 0.125, 0.012), col, 10, 5); m.tube((cx, fy - 0.03, zf + 0.012), (cx, fy - 0.03, zf + 0.05), 0.05, 0.05, col, 8)
        _put_m(p, "gear_shoe", m, parent=lg, gloss=0.25, sheen=0.3)


# ------------------------------------------------------------------ accessories
def accessory(p, kind, col):
    if kind == "none": return
    ex, ey, ez = _eyes(p); m = Mesh(); dark = tuple(v * 0.5 for v in col)
    if kind == "chain":
        for k in range(14):
            a = math.pi * (0.1 + 0.8 * k / 13); m.blob((ex + 0.075 * math.cos(a), -0.075 - 0.06 * math.sin(a), 1.43 - 0.06 * math.sin(a)), (0.007, 0.007, 0.007), (0.95, 0.8, 0.25), 6, 4)
        m.blob((ex, -0.135, 1.36), (0.018, 0.008, 0.02), (0.95, 0.8, 0.25), 8, 5)
    elif kind == "scarf":
        m.lathe([(1.40, 0.095, 0.09), (1.46, 0.09, 0.085), (1.5, 0.075, 0.075)], col, 20, yoff=0.0)
        m.tube((ex + 0.04, -0.09, 1.42), (ex + 0.06, -0.125, 1.14), 0.032, 0.03, col, 8)
    elif kind == "headphones":
        m.tube((ex - 0.105, 0.03, 1.60), (ex - 0.1, 0.03, 1.69), 0.007, 0.007, dark, 6); m.tube((ex + 0.105, 0.03, 1.60), (ex + 0.1, 0.03, 1.69), 0.007, 0.007, dark, 6)
        m.tube((ex - 0.1, 0.03, 1.69), (ex + 0.1, 0.03, 1.69), 0.007, 0.007, dark, 6)
        for sx in (-1, 1): m.blob((ex + sx * 0.108, 0.03, 1.6), (0.025, 0.04, 0.045), col, 10, 6)
    elif kind == "earrings":
        for sx in (-1, 1): m.blob((ex + sx * 0.098, 0.02, 1.545), (0.008, 0.008, 0.012), (0.95, 0.8, 0.25), 6, 4)
    elif kind == "necklace":
        for k in range(12):
            a = math.pi * (0.12 + 0.76 * k / 11); m.blob((ex + 0.07 * math.cos(a), -0.06 - 0.05 * math.sin(a), 1.44 - 0.04 * math.sin(a)), (0.005, 0.005, 0.005), (0.95, 0.95, 0.98), 6, 4)
    elif kind == "backpack":
        m.blob((0, 0.12, 1.2), (0.14, 0.07, 0.17), col, 12, 8); m.blob((0, 0.17, 1.12), (0.09, 0.03, 0.08), dark, 10, 6)
        for sx in (-1, 1): m.tube((sx * 0.09, 0.03, 1.38), (sx * 0.1, -0.1, 1.25), 0.012, 0.012, dark, 6)
    elif kind == "tie":
        m.tube((ex, -0.126, 1.4), (ex, -0.13, 1.18), 0.014, 0.022, col, 8)
    elif kind == "watch":
        wr = p.foreL
        if not wr.is_empty():
            w = Mesh(); w.tube((0, 0, -0.2), (0, 0, -0.225), 0.048, 0.048, col, 12); w.blob((0, -0.045, -0.212), (0.02, 0.008, 0.02), (0.9, 0.9, 0.95), 8, 5)
            _put_m(p, "gear_acc", w, parent=wr, gloss=0.7, sheen=0.0)
        return
    if m.V: _put_m(p, "gear_acc", m, gloss=0.5, sheen=0.2)
