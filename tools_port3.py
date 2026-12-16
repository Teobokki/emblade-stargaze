"""LEVSKI character: patched copies of the concept materials + game_char (Blender) for a paler, GTA-Online-like realistic skin, grey-blue eyes,
dark shaggy bob and a black-and-white striped short-sleeve tee."""
import re, os
from PIL import Image
import numpy as np
# --- stripes texture (10 stripes per tile, horizontal)
a = np.zeros((512, 512, 3), np.uint8); 
for r in range(512):
    k = (r * 10) // 512
    a[r, :, :] = (236, 236, 232) if k % 2 == 0 else (14, 14, 16)
Image.fromarray(a).save("assets/tex/tee_stripes.png")
# --- materials
m = open("/workspace/fireout-shine-concept/src/materials.py").read()
def R(a_, b_):
    global m
    assert a_ in m, a_
    m = m.replace(a_, b_)
R("(0.42, 0.24, 0.16, 1), (0.52, 0.31, 0.21, 1)", "(0.60, 0.395, 0.315, 1), (0.69, 0.465, 0.375, 1)")          # pale warm natural base (linear)
R("(0, 0, 0, 1), (0.56, 0.24, 0.20, 1)", "(0, 0, 0, 1), (0.70, 0.30, 0.26, 1)")                              # rosy blush colour
R("blw = math_node(nt, 'MULTIPLY', (-1000, 100), b=0.7)", "blw = math_node(nt, 'MULTIPLY', (-1000, 100), b=0.95)")  # stronger cheek / nose / ear blush
R("elw = math_node(nt, 'MULTIPLY', (-850, -150), b=0.12)", "elw = math_node(nt, 'MULTIPLY', (-850, -150), b=0.07)")
R("(0.28, 0.14, 0.15, 1)", "(0.40, 0.24, 0.25, 1)")
R("(0.42, 0.11, 0.11, 1)", "(0.52, 0.17, 0.19, 1)")                                                          # natural rose lips
R("fm3 = math_node(nt, 'MULTIPLY', (420, 700), b=0.9)", "fm3 = math_node(nt, 'MULTIPLY', (420, 700), b=0.30)")       # very faint freckles
R("(0.30, 0.15, 0.09, 1)", "(0.46, 0.27, 0.20, 1)")
R("(0.16, 0.075, 0.02, 1)", "(0.10, 0.17, 0.26, 1)"); R("(0.24, 0.12, 0.04, 1)", "(0.20, 0.31, 0.40, 1)"); R("(0.10, 0.05, 0.02, 1)", "(0.09, 0.14, 0.20, 1)")
R("(0.035, 0.02, 0.012, 1)", "(0.025, 0.035, 0.05, 1)"); R("(0.02, 0.012, 0.01, 1)", "(0.012, 0.016, 0.022, 1)")  # grey-blue iris, dark limbal ring
R("b.inputs['Subsurface Radius'].default_value = (1.0, 0.30, 0.14)", "b.inputs['Subsurface Radius'].default_value = (1.0, 0.22, 0.10)")
open("blender/es_materials.py", "w").write(m)
# --- game_char patch
g = open("blender/game_char.py").read()
def G(a_, b_):
    global g
    assert a_ in g, a_
    g = g.replace(a_, b_)
G('"""FIREOUT SHINE - game-ready heroine', '"""EMBLADE STARGAZE - game-ready LEVSKI (from the FIREOUT SHINE character pipeline)')
G("from materials import skin_material, eye_material", "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom es_materials import skin_material, eye_material")
G('if OUTFIT in ("bikini", "police", "swim") else None', 'if OUTFIT in ("bikini", "police", "swim", "default") else None')
G('(WHO in ("daniel", "miyo") and OUTFIT == "default") or OUTFIT == "police"', '(WHO in ("daniel", "miyo", "ana") and OUTFIT == "default") or OUTFIT == "police"')
old = '''    tcol = (0.92, 0.92, 0.90) if OUTFIT == "crop" else (0.20, 0.21, 0.24)
    tank = part("tank", "tank", 3500, tcol); straps = part("straps", "straps", 800, tcol)
    if OUTFIT == "crop": del_faces(tank, lambda c: c.z < 1.125)      # fitted crop top: bare midriff (same body)
    trousers = part("trousers", "trousers", 7000, (0.62, 0.07, 0.06), 0.85)
    belt = part("belt", "belt", 700, (0.02, 0.02, 0.02), 0.4); buckle = part("buckle", "buckle", 200, (0.8, 0.8, 0.85), 0.2, 1.0)
    choker = part("choker", "choker", 500, (0.01, 0.01, 0.012), 0.8)'''
new = '''    # LEVSKI default: black-and-white striped short-sleeve tee (the police-uniform shirt pattern re-cut), black jeans, white sneakers
    D0 = D; D = D2; tank = part("tank", "shirt", 4500, (1, 1, 1), 0.85); D = D0
    activate(tank)
    uvl = tank.data.uv_layers.new(name="UVMap") if not tank.data.uv_layers else tank.data.uv_layers.active
    for poly in tank.data.polygons:
        for li in poly.loop_indices:
            co = tank.data.vertices[tank.data.loops[li].vertex_index].co; uvl.data[li].uv = (co.x * 4.0 + 0.5, co.z * 4.0)
    fl = bpy.data.images.load(os.path.join(TEX, "tee_stripes.png")); tank.data.materials.clear(); tank.data.materials.append(tex_mat("shirt", fl, None, 0.8))
    trousers = part("trousers", "trousers", 7000, (0.035, 0.038, 0.05), 0.85)
    belt = part("belt", "belt", 700, (0.02, 0.02, 0.02), 0.4); buckle = part("buckle", "buckle", 200, (0.8, 0.8, 0.85), 0.2, 1.0)'''
G(old, new)
G('''    else:
        choker = part("choker", "choker", 500, (0.01, 0.01, 0.012), 0.8)''', '''    else:
        pass''')
G("(0.04, 0.02, 0.022), (0.11, 0.04, 0.055))", "(0.022, 0.018, 0.018), (0.075, 0.056, 0.05))")
G("_sc = (0.03, 0.02, 0.015) if WHO == \"daniel\" else ((0.05, 0.022, 0.012) if WHO == \"miyo\" else (0.04, 0.02, 0.022))", "_sc = (0.03, 0.02, 0.015) if WHO == \"daniel\" else ((0.05, 0.022, 0.012) if WHO == \"miyo\" else (0.022, 0.018, 0.018))")
G('hair = ribbons("hair", rng.choice(ns, 1500, replace=False), 11, 0.024, (0.022', 'hair = ribbons("hair", rng.choice(ns, 1900, replace=False), 11, 0.026, (0.022')
open("blender/game_char.py", "w").write(g)
print("ok")
