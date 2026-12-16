"""EMBLADE STARGAZE car lineup: patches blender/cars.py (parametric generator) into blender/cars_ny.py with new body shapes, grilles, lamps, livery."""
c = open("blender/cars.py").read()
def R(a, b):
    global c
    assert a in c, a[:70]
    c = c.replace(a, b, 1)
R('"""FIREOUT SHINE - original car designs', '"""EMBLADE STARGAZE - new New York lineup (distinct from the FIREOUT SHINE cars)')
i0 = c.index("TYPES = {"); i1 = c.index("def clear():")
TYPES = '''TYPES = {
    # taxi: upright 4-door cab, round twin lamps, horizontal-bar grille, tall tail lamps, checker stripe + roof sign
    "taxi":   dict(L=4.95, W=1.80, wb=2.95, wr=0.34, ride=0.25, belt=0.99, roof=1.64, A=0.21, C=0.80, nose=0.86, tail=1.04, rw=0.84, fender=0.01, taxi=True, chrome=True,
                   hl="round", grille="bars", tl="tall", checker=True, rim=0.60, spokes=5),
    # police cruiser: wide full-size sedan, quad lamps, mesh grille, push bar, light bar, 3-block tail lamps, generic POLICE livery
    "police": dict(L=5.05, W=1.94, wb=2.98, wr=0.36, ride=0.23, belt=0.97, roof=1.52, A=0.30, C=0.80, nose=0.82, tail=0.99, rw=0.78, lightbar=True, pushbar=True, livery="POLICE",
                   hl="quad", grille="mesh", tl="blocks3", rim=0.64, spokes=6),
    # big SUV: tall slab-sided wagon, huge chrome shield grille, boxy lamps, roof rails
    "suv":    dict(L=5.25, W=2.06, wb=3.12, wr=0.45, ride=0.42, belt=1.28, roof=1.98, A=0.27, C=0.97, nose=1.12, tail=1.38, rw=0.90, boxy=True, chrome=True, roofrack=True,
                   hl="box", grille="shield", tl="tall", rim=0.66, spokes=8),
    # muscle car: long hood, short deck, low roof, hood scoop, twin racing stripes, twin round lamps, 3-block tail lamps
    "evo":    dict(L=5.02, W=1.99, wb=2.86, wr=0.39, ride=0.14, belt=0.93, roof=1.31, A=0.43, C=0.80, nose=0.80, tail=1.02, rw=0.66, fender=0.07, scoop=True, stripes=True,
                   hl="round", grille="bars", tl="blocks3", chrome=True, rim=0.74, spokes=5, caliper=(0.85, 0.05, 0.05)),
    # sports coupe: very low wedge, slim slanted lamps, low wide mesh mouth, wing, ducktail
    "gts":    dict(L=4.38, W=1.96, wb=2.62, wr=0.35, ride=0.11, belt=0.72, roof=1.10, A=0.37, C=0.84, nose=0.50, tail=0.80, rw=0.56, spoiler=True, fender=0.06, splitter=True,
                   hl="slant", grille="mesh", tl="bar", rim=0.82, spokes=10, caliper=(0.95, 0.75, 0.05)),
    # sedan: classic three-box, slim lamps, split twin-kidney grille, round tail lamps, chrome trim
    "sedan":  dict(L=4.98, W=1.86, wb=2.92, wr=0.34, ride=0.21, belt=0.91, roof=1.41, A=0.29, C=0.78, nose=0.72, tail=0.92, rw=0.74, chrome=True,
                   hl="strip", grille="split", tl="round", rim=0.70, spokes=7),
    # personal coupe: two-door fastback, single big round lamps, fine-slat grille
    "coupe":  dict(L=4.62, W=1.85, wb=2.72, wr=0.36, ride=0.19, belt=0.84, roof=1.27, A=0.36, C=0.90, nose=0.62, tail=0.86, rw=0.70, fast=True, fender=0.04, slats=True,
                   hl="round1", tl="round", chrome=True, rim=0.76, spokes=6),
    # compact hatch: tiny tall city car, big round friendly lamps, mesh grille
    "hatch":  dict(L=3.72, W=1.70, wb=2.36, wr=0.31, ride=0.22, belt=0.88, roof=1.54, A=0.24, C=0.95, nose=0.68, tail=1.06, rw=0.86, hl="round1", grille="mesh", tl="tall", rim=0.70, spokes=5),
    # pickup: crew cab + open bed, tall bumpers, shield grille, boxy lamps
    "kei":    dict(L=5.35, W=2.02, wb=3.35, wr=0.43, ride=0.36, belt=1.17, roof=1.80, A=0.25, C=0.52, nose=1.02, tail=1.16, rw=0.86, boxy=True, pickup=True, chrome=True,
                   hl="box", grille="shield", tl="tall", rim=0.66, spokes=8),
    # box van: slab sides, flat nose, wide bar grille
    "van":    dict(L=5.60, W=2.00, wb=3.45, wr=0.37, ride=0.34, belt=1.17, roof=2.45, A=0.10, C=0.30, nose=1.14, tail=2.40, rw=0.95, boxy=True, cargo=True, hl="box", grille="bars", tl="tall", rim=0.62, spokes=6),
    # ambulance: the same box shell with a light bar and red stripe (generic AMBULANCE livery)
    "ambulance": dict(L=5.60, W=2.00, wb=3.45, wr=0.37, ride=0.34, belt=1.17, roof=2.45, A=0.10, C=0.30, nose=1.14, tail=2.40, rw=0.95, boxy=True, cargo=True, lightbar=True,
                   livery="AMBULANCE", hl="box", grille="bars", tl="tall", rim=0.62, spokes=6),
}

'''
c = c[:i0] + TYPES + c[i1:]
# star badge instead of the old E emblem
j0 = c.index("def badge_E("); j1 = c.index("def join(")
c = c[:j0] + '''def badge_E(x, y, z, s, m, facing=1):
    """plain four-point star badge (original, no logo)"""
    out = [box("sb", (x, y, z), (s * 0.9, s * 0.05, s * 0.14), m), box("sb", (x, y, z), (s * 0.14, s * 0.05, s * 0.9), m)]
    out.append(box("sb", (x, y, z), (s * 0.5, s * 0.05, s * 0.5), m, rot=(0, math.radians(45), 0)))
    return out

def text3d(txt, loc, rot, size, m, ext=0.01):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object; t.data.body = txt; t.data.size = size; t.data.extrude = ext; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH"); t.data.materials.append(m); return t

def lamps_front(p, sx, hx, nz, W, surf_y, M_hl, M_hlhouse, M_chrome, lf, trim, boxy):
    st = p.get("hl", "strip")
    def disc(x, z, r, mm, d=0.05, dy=0.03):
        y = surf_y(x, z, True, 0.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=r, depth=d, location=(x, y - dy + d / 2, z), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); o.data.materials.append(mm); return o
    if st in ("round", "round1"):
        r = 0.105 if st == "round" else 0.14
        xs = [sx * W * 0.34] if st == "round1" else [sx * W * 0.25, sx * W * 0.395]
        for x in xs:
            z = nz - 0.16
            trim.append(disc(x, z, r * 1.28, M_chrome, 0.06, 0.035)); lf.append(disc(x, z, r, M_hl, 0.07, 0.02))
    elif st == "quad":
        for x, z in ((sx * W * 0.26, nz - 0.12), (sx * W * 0.40, nz - 0.12), (sx * W * 0.26, nz - 0.25), (sx * W * 0.40, nz - 0.25)):
            trim.append(disc(x, z, 0.062, M_hlhouse, 0.05, 0.03)); lf.append(disc(x, z, 0.048, M_hl, 0.06, 0.015))
    elif st == "slant":
        for k in range(3):
            lf.append(box("hl", (sx * (W * 0.30 + k * 0.10), surf_y(sx * W * 0.34, nz - 0.10, True, 0.03), nz - 0.09 - k * 0.012), (0.17, 0.08, 0.026), M_hl, rot=(0, 0, sx * math.radians(14)), bevel=0.006))
    elif st == "box":
        trim.append(box("hlh", (hx, surf_y(hx, nz - 0.18, True, 0.03), nz - 0.18), (W * 0.19, 0.09, 0.19), M_hlhouse, bevel=0.015))
        lf.append(box("hl", (hx, surf_y(hx, nz - 0.18, True, 0.0), nz - 0.18), (W * 0.15, 0.08, 0.14), M_hl, bevel=0.01))
    else:
        lf.append(box("hl", (hx, surf_y(hx, nz - 0.13, True, 0.03), nz - 0.13), (W * 0.26 if not boxy else W * 0.20, 0.10, 0.035 if not boxy else 0.12), M_hl, bevel=0.008))

def grille_custom(p, gy, gz, gw, gh, M_trim, M_chrome, M_hlhouse, trim, boxy):
    st = p["grille"]
    if st == "mesh":
        trim.append(box("gm", (0, gy + 0.03, gz), (gw * 1.05, 0.08, gh * 1.05), M_hlhouse, bevel=0.01))
        for k in range(1, 12): trim.append(box("gv", (-gw / 2 * 1.0 + gw * k / 12, gy + 0.075, gz), (0.008, 0.02, gh * 0.95), M_chrome))
        for k in range(1, 5): trim.append(box("gh", (0, gy + 0.075, gz - gh / 2 + gh * k / 5), (gw, 0.02, 0.008), M_chrome))
    elif st == "shield":
        trim.append(box("gs", (0, gy + 0.02, gz + 0.06), (gw * 1.5, 0.12, gh * 2.3), M_chrome, bevel=0.03))
        trim.append(box("gs2", (0, gy + 0.06, gz + 0.06), (gw * 1.36, 0.06, gh * 2.05), M_hlhouse, bevel=0.02))
        for k in range(1, 9): trim.append(box("gb", (-gw * 0.68 + gw * 1.36 * k / 9, gy + 0.10, gz + 0.06), (0.03, 0.04, gh * 2.0), M_chrome))
    elif st == "split":
        for sx in (-1, 1):
            trim.append(box("gk", (sx * gw * 0.26, gy + 0.03, gz), (gw * 0.42, 0.10, gh * 1.2), M_chrome, bevel=0.03))
            trim.append(box("gk2", (sx * gw * 0.26, gy + 0.07, gz), (gw * 0.36, 0.06, gh * 1.0), M_hlhouse, bevel=0.02))
            for k in range(1, 6): trim.append(box("gkb", (sx * gw * 0.26, gy + 0.10, gz - gh * 0.5 + gh * k / 6), (gw * 0.34, 0.02, 0.01), M_chrome))

'''  + c[j1:]
R('''        if not p.get("cdrl"):
            lf.append(box("hl", (hx, surf_y(hx, nz - 0.13, True, 0.03), nz - 0.13), (hlw, 0.10, 0.035 if not boxy else 0.12), M_hl, bevel=0.008))
            continue''', '''        if not p.get("cdrl"):
            lamps_front(p, sx, hx, nz, W, surf_y, M_hl, M_hlhouse, M_chrome, lf, trim, boxy)
            continue''')
R('''    lr = [box("tl", (0, surf_y(0, tlz, False, 0.02), tlz), (W * 0.86, 0.06, 0.028), M_tl, bevel=0.006)]
    for sx in (-1, 1): lr.append(box("tlc", (sx * W * 0.36, surf_y(sx * W * 0.36, tlz - 0.03, False, 0.03), tlz - 0.03), (W * 0.14, 0.07, 0.07), M_tl, bevel=0.01))''',
'''    tls = p.get("tl", "bar"); lr = []
    if tls == "bar":
        lr.append(box("tl", (0, surf_y(0, tlz, False, 0.02), tlz), (W * 0.86, 0.06, 0.028), M_tl, bevel=0.006))
        for sx in (-1, 1): lr.append(box("tlc", (sx * W * 0.36, surf_y(sx * W * 0.36, tlz - 0.03, False, 0.03), tlz - 0.03), (W * 0.14, 0.07, 0.07), M_tl, bevel=0.01))
    elif tls == "blocks3":
        for sx in (-1, 1):
            for k in range(3): lr.append(box("tl", (sx * (W * 0.20 + k * 0.17), surf_y(sx * W * 0.3, tlz, False, 0.025), tlz), (0.14, 0.05, 0.12), M_tl, bevel=0.012))
    elif tls == "tall":
        for sx in (-1, 1): lr.append(box("tl", (sx * W * 0.44, surf_y(sx * W * 0.44, tlz, False, 0.02), tlz + 0.02), (0.09, 0.06, 0.38), M_tl, bevel=0.015))
    else:
        for sx in (-1, 1):
            for k in range(2):
                bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.075, depth=0.05, location=(sx * (W * 0.30 + k * 0.17), surf_y(sx * W * 0.3, tlz, False, 0.02), tlz), rotation=(math.pi / 2, 0, 0))
                o_ = bpy.context.object; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); o_.data.materials.append(M_tl); lr.append(o_)''')
R('''    if p.get("slats"):
        xs_ = [-gw / 2 + gw * k / 12 for k in range(13)]''', '''    if p.get("grille") in ("mesh", "shield", "split"):
        grille_custom(p, gy, gz, gw, gh, M_trim, M_chrome, M_hlhouse, trim, boxy)
    elif p.get("slats"):
        xs_ = [-gw / 2 + gw * k / 12 for k in range(13)]''')
# only sporty cars keep diffuser fins / lower intake splitter details
R('''    trim.append(box("diff", (0, surf_y(0, p["ride"] + 0.08, False, 0.05), p["ride"] + 0.08), (W * 0.80, 0.12, 0.12), M_trim, bevel=0.01))
    for k in range(5):
        trim.append(box("fin", (-W * 0.30 + k * W * 0.15, surf_y(0, p["ride"] + 0.08, False, 0.02), p["ride"] + 0.04), (0.012, 0.18, 0.08), M_trim))''',
'''    trim.append(box("diff", (0, surf_y(0, p["ride"] + 0.08, False, 0.05), p["ride"] + 0.08), (W * 0.80, 0.12, 0.12), M_trim, bevel=0.01))
    if p.get("spoiler") or p.get("fast"):
        for k in range(5):
            trim.append(box("fin", (-W * 0.30 + k * W * 0.15, surf_y(0, p["ride"] + 0.08, False, 0.02), p["ride"] + 0.04), (0.012, 0.18, 0.08), M_trim))''')
R('''    if p.get("lightbar"):
        rz = p["roof"]''', '''    # ---- style extras
    zroof = p["roof"]
    if p.get("scoop"):
        trim.append(box("scoop", (0, L / 2 - L * p["A"] * 0.55, p["nose"] + 0.10), (0.46, 0.55, 0.09), M_trim, bevel=0.03))
    if p.get("stripes"):
        for sx in (-1, 1):
            trim.append(box("stripe", (sx * 0.20, L / 2 - L * p["A"] * 0.5, p["nose"] + 0.03), (0.16, L * p["A"] * 0.95, 0.012), M_trim))
            trim.append(box("stripe", (sx * 0.20, -L * 0.36, p["tail"] + 0.02), (0.16, L * 0.22, 0.012), M_trim))
    if p.get("pushbar"):
        trim.append(box("pushbar", (0, surf_y(0, p["ride"] + 0.25, True, -0.06), p["ride"] + 0.27), (W * 0.62, 0.07, 0.34), M_trim, bevel=0.02))
    if p.get("roofrack"):
        for sx in (-1, 1): trim.append(box("rail", (sx * W * 0.36, -0.2, zroof + 0.04), (0.04, L * 0.52, 0.05), M_chrome))
    if p.get("pickup"):
        yb0 = L / 2 - L * p["C"] - 0.05; yb1 = -L / 2 + 0.06; zb = p["belt"]
        trim.append(box("bedfloor", (0, (yb0 + yb1) / 2, zb + 0.015), (W * 0.80, abs(yb0 - yb1) - 0.12, 0.04), M_dark))
        for sx in (-1, 1): trim.append(box("bedwall", (sx * W * 0.45, (yb0 + yb1) / 2, zb + 0.10), (0.07, abs(yb0 - yb1), 0.20), M_paint, bevel=0.02))
        trim.append(box("bedgate", (0, yb1, zb + 0.10), (W * 0.9, 0.07, 0.20), M_paint, bevel=0.02))
        trim.append(box("bedfront", (0, yb0, zb + 0.10), (W * 0.9, 0.07, 0.20), M_paint, bevel=0.02))
    if p.get("checker"):
        for sx in (-1, 1):
            for k in range(26):
                if k % 2: trim.append(box("chk", (sx * (W / 2 + 0.004), L / 2 - 0.35 - k * (L - 0.7) / 26, p["belt"] - 0.20), (0.01, (L - 0.7) / 26, 0.07), M_trim))
    if p.get("livery"):
        txt = p["livery"]
        for sx in (-1, 1):
            trim.append(box("ldoor", (sx * (W / 2 + 0.003), 0.15, p["belt"] - 0.26), (0.012, L * 0.46, 0.34), M_white if txt == "POLICE" else M_white, bevel=0.01))
            trim.append(text3d(txt, (sx * (W / 2 + 0.012), 0.15, p["belt"] - 0.26), (math.pi / 2, 0, sx * math.pi / 2), 0.20 if txt == "POLICE" else 0.17, M_trim if txt == "POLICE" else M_red))
        if txt == "AMBULANCE":
            for sx in (-1, 1): trim.append(box("redstripe", (sx * (W / 2 + 0.006), -0.3, p["belt"] + 0.15), (0.012, L * 0.80, 0.12), M_red))
    if p.get("lightbar"):
        rz = p["roof"]''')
R('''        trim.append(box("taxisign", (0, -0.25, p["roof"] + 0.10), (0.42, 0.18, 0.16), M_taxi, bevel=0.03))''', '''        trim.append(box("taxisign", (0, -0.25, p["roof"] + 0.10), (0.62, 0.20, 0.17), M_taxi, bevel=0.03))
        trim.append(text3d("TAXI", (0, -0.25 + 0.103, p["roof"] + 0.10), (math.pi / 2, 0, 0), 0.12, M_trim)); trim.append(text3d("TAXI", (0, -0.25 - 0.103, p["roof"] + 0.10), (math.pi / 2, 0, math.pi), 0.12, M_trim))''')
R('cam.rotation_euler = (math.radians(58), 0, math.radians(32))', 'cam.rotation_euler = (math.radians(58), 0, math.radians(32))')
open("blender/cars_ny.py", "w").write(c)
print("ok")
