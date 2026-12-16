import bpy, math
from bl_util import node, new_mat

def L(nt, a, ao, b, bi):
    nt.links.new(a.outputs[ao], b.inputs[bi])

def math_node(nt, op, loc, a=None, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.location = loc; n.use_clamp = clamp
    if a is not None: n.inputs[0].default_value = a
    if b is not None: n.inputs[1].default_value = b
    return n

def mixrgb(nt, loc, blend='MIX', a=(0, 0, 0, 1), b=(1, 1, 1, 1), fac=0.5):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend; n.location = loc
    n.inputs[0].default_value = fac; n.inputs[6].default_value = a; n.inputs[7].default_value = b
    return n

def attr(nt, name, loc):
    n = nt.nodes.new('ShaderNodeAttribute'); n.attribute_name = name; n.location = loc; return n

def skin_material():
    m, nt, out = new_mat('Skin')
    b = node(nt, 'ShaderNodeBsdfPrincipled', (600, 0))
    b.subsurface_method = 'RANDOM_WALK_SKIN'
    b.inputs['Subsurface Weight'].default_value = 0.8
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.22, 0.10)
    b.inputs['Subsurface Scale'].default_value = 0.0020
    b.inputs['Subsurface IOR'].default_value = 1.4
    b.inputs['Subsurface Anisotropy'].default_value = 0.8
    b.inputs['Specular IOR Level'].default_value = 0.55
    b.inputs['Coat Weight'].default_value = 0.08
    b.inputs['Coat Roughness'].default_value = 0.35
    tc = node(nt, 'ShaderNodeTexCoord', (-1800, 0))
    # --- tone variation ---
    n1 = node(nt, 'ShaderNodeTexNoise', (-1500, 400)); n1.inputs['Scale'].default_value = 28; n1.inputs['Detail'].default_value = 6
    n2 = node(nt, 'ShaderNodeTexNoise', (-1500, 200)); n2.inputs['Scale'].default_value = 140; n2.inputs['Detail'].default_value = 4
    L(nt, tc, 'Object', n1, 'Vector'); L(nt, tc, 'Object', n2, 'Vector')
    base = mixrgb(nt, (-1200, 400), 'MIX', (0.60, 0.395, 0.315, 1), (0.69, 0.465, 0.375, 1))
    L(nt, n1, 'Fac', base, 0)
    red = mixrgb(nt, (-1000, 400), 'MIX', (0, 0, 0, 1), (0.70, 0.30, 0.26, 1))
    L(nt, base, 2, red, 6)
    # blush/red regions + mottling
    bl = attr(nt, 'blush', (-1500, -50))
    mott = math_node(nt, 'MULTIPLY', (-1250, 150), b=0.35); L(nt, n2, 'Fac', mott, 0)
    blsum = math_node(nt, 'ADD', (-1100, 100), clamp=True); L(nt, bl, 'Fac', blsum, 0); L(nt, mott, 0, blsum, 1)
    blw = math_node(nt, 'MULTIPLY', (-1000, 100), b=0.95); L(nt, blsum, 0, blw, 0); L(nt, blw, 0, red, 0)
    # eyelid shadow make-up (warm mauve-brown)
    el = attr(nt, 'eyelid', (-1000, -150))
    elm = mixrgb(nt, (-800, 400), 'MIX', (0, 0, 0, 1), (0.40, 0.24, 0.25, 1)); L(nt, red, 2, elm, 6)
    elw = math_node(nt, 'MULTIPLY', (-850, -150), b=0.07); L(nt, el, 'Fac', elw, 0); L(nt, elw, 0, elm, 0)
    ue = attr(nt, 'undereye', (-1000, -300))
    uem = mixrgb(nt, (-600, 400), 'MULTIPLY', (0, 0, 0, 1), (0.96, 0.95, 0.98, 1)); L(nt, elm, 2, uem, 6); L(nt, ue, 'Fac', uem, 0)
    # lips
    lp = attr(nt, 'lips', (-1000, -450))
    lpm = mixrgb(nt, (-400, 400), 'MIX', (0, 0, 0, 1), (0.52, 0.17, 0.19, 1)); L(nt, uem, 2, lpm, 6); L(nt, lp, 'Fac', lpm, 0)
    # lid margin wet / pink
    mg = attr(nt, 'margin', (-1000, -600))
    mgm = mixrgb(nt, (-200, 400), 'MIX', (0, 0, 0, 1), (0.55, 0.22, 0.20, 1)); L(nt, lpm, 2, mgm, 6); L(nt, mg, 'Fac', mgm, 0)
    frk = node(nt, 'ShaderNodeTexVoronoi', (-200, 650)); frk.inputs['Scale'].default_value = 420; frk.inputs['Randomness'].default_value = 1.0
    L(nt, tc, 'Object', frk, 'Vector')
    fr = node(nt, 'ShaderNodeMapRange', (0, 650)); fr.inputs[1].default_value = 0.18; fr.inputs[2].default_value = 0.08
    L(nt, frk, 'Distance', fr, 0)
    frs = node(nt, 'ShaderNodeTexNoise', (-200, 850)); frs.inputs['Scale'].default_value = 90; L(nt, tc, 'Object', frs, 'Vector')
    fm1 = math_node(nt, 'MULTIPLY', (150, 700)); L(nt, fr, 0, fm1, 0); L(nt, bl, 'Fac', fm1, 1)
    fm2 = math_node(nt, 'MULTIPLY', (300, 700)); L(nt, fm1, 0, fm2, 0); L(nt, frs, 'Fac', fm2, 1)
    fm3 = math_node(nt, 'MULTIPLY', (420, 700), b=0.30); L(nt, fm2, 0, fm3, 0)
    frc = mixrgb(nt, (500, 450), 'MIX', (0, 0, 0, 1), (0.46, 0.27, 0.20, 1)); L(nt, mgm, 2, frc, 6); L(nt, fm3, 0, frc, 0)
    L(nt, frc, 2, b, 'Base Color')
    # --- roughness ---
    tz = attr(nt, 'tzone', (-600, -300))
    r0 = node(nt, 'ShaderNodeMapRange', (-300, -200)); r0.inputs[3].default_value = 0.62; r0.inputs[4].default_value = 0.44
    L(nt, n2, 'Fac', r0, 0)
    r1 = math_node(nt, 'MULTIPLY_ADD', (-100, -250), b=-0.10, ); r1.inputs[2].default_value = 0
    L(nt, tz, 'Fac', r1, 0); r1.inputs[1].default_value = -0.22; L(nt, r0, 0, r1, 2)
    r2 = mixrgb(nt, (100, -250), 'MIX'); r2.data_type = 'FLOAT'
    L(nt, lp, 'Fac', r2, 0); L(nt, r1, 0, r2, 2); r2.inputs[3].default_value = 0.22
    r3 = mixrgb(nt, (250, -300), 'MIX'); r3.data_type = 'FLOAT'
    L(nt, mg, 'Fac', r3, 0); L(nt, r2, 0, r3, 2); r3.inputs[3].default_value = 0.08
    L(nt, r3, 0, b, 'Roughness')
    # --- micro detail bump: pores + fine noise + wrinkle lines ---
    vor = node(nt, 'ShaderNodeTexVoronoi', (-1200, -800)); vor.inputs['Scale'].default_value = 1000; vor.feature = 'F1'
    vor.inputs['Randomness'].default_value = 0.9
    L(nt, tc, 'Object', vor, 'Vector')
    pr = node(nt, 'ShaderNodeMapRange', (-1000, -800)); pr.inputs[1].default_value = 0.0; pr.inputs[2].default_value = 0.35
    L(nt, vor, 'Distance', pr, 0)
    fine = node(nt, 'ShaderNodeTexNoise', (-1200, -1050)); fine.inputs['Scale'].default_value = 2600; fine.inputs['Detail'].default_value = 5
    L(nt, tc, 'Object', fine, 'Vector')
    mid = node(nt, 'ShaderNodeTexNoise', (-1200, -1250)); mid.inputs['Scale'].default_value = 600; mid.inputs['Detail'].default_value = 3
    L(nt, tc, 'Object', mid, 'Vector')
    lines = node(nt, 'ShaderNodeTexWave', (-1200, -1450)); lines.wave_type = 'BANDS'; lines.inputs['Scale'].default_value = 260
    lines.inputs['Distortion'].default_value = 14; lines.inputs['Detail'].default_value = 3; lines.inputs['Detail Scale'].default_value = 3
    L(nt, tc, 'Object', lines, 'Vector')
    h1 = math_node(nt, 'MULTIPLY', (-800, -800), b=1.0); L(nt, pr, 0, h1, 0)
    h2 = math_node(nt, 'MULTIPLY_ADD', (-650, -900)); L(nt, fine, 'Fac', h2, 0); h2.inputs[1].default_value = 0.6; L(nt, h1, 0, h2, 2)
    h3 = math_node(nt, 'MULTIPLY_ADD', (-500, -1000)); L(nt, mid, 'Fac', h3, 0); h3.inputs[1].default_value = 0.5; L(nt, h2, 0, h3, 2)
    h4 = math_node(nt, 'MULTIPLY_ADD', (-350, -1100)); L(nt, lines, 'Fac', h4, 0); h4.inputs[1].default_value = 0.12; L(nt, h3, 0, h4, 2)
    # lips: replace pores with vertical lip lines
    lipl = node(nt, 'ShaderNodeTexWave', (-650, -1300)); lipl.wave_type = 'BANDS'; lipl.bands_direction = 'X'; lipl.inputs['Scale'].default_value = 900
    lipl.inputs['Distortion'].default_value = 3
    L(nt, tc, 'Object', lipl, 'Vector')
    hl = mixrgb(nt, (-200, -1100)); hl.data_type = 'FLOAT'
    L(nt, lp, 'Fac', hl, 0); L(nt, h4, 0, hl, 2); L(nt, lipl, 'Fac', hl, 3)
    bump = node(nt, 'ShaderNodeBump', (300, -700)); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.00032
    L(nt, hl, 0, bump, 'Height')
    L(nt, bump, 'Normal', b, 'Normal')
    L(nt, b, 'BSDF', out, 'Surface')
    return m

def principled(name, color, rough, sheen=0.0, metal=0.0, extra=None):
    m, nt, out = new_mat(name)
    b = node(nt, 'ShaderNodeBsdfPrincipled', (400, 0))
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.4
    nt.links.new(b.outputs[0], out.inputs[0])
    if extra: extra(nt, b)
    return m

def tank_material():
    def ex(nt, b):
        tc = node(nt, 'ShaderNodeTexCoord', (-1000, 0))
        sep = node(nt, 'ShaderNodeSeparateXYZ', (-800, 0)); L(nt, tc, 'Object', sep, 0)
        at = math_node(nt, 'ARCTAN2', (-600, 0)); L(nt, sep, 1, at, 0); L(nt, sep, 0, at, 1)
        sc = math_node(nt, 'MULTIPLY', (-450, 0), b=260); L(nt, at, 0, sc, 0)
        sn = math_node(nt, 'SINE', (-300, 0)); L(nt, sc, 0, sn, 0)
        n = node(nt, 'ShaderNodeTexNoise', (-450, -200)); n.inputs['Scale'].default_value = 900; L(nt, tc, 'Object', n, 'Vector')
        ad = math_node(nt, 'MULTIPLY_ADD', (-150, -100)); L(nt, n, 'Fac', ad, 0); ad.inputs[1].default_value = 0.4; L(nt, sn, 0, ad, 2)
        bp = node(nt, 'ShaderNodeBump', (100, -200)); bp.inputs['Distance'].default_value = 0.0004; bp.inputs['Strength'].default_value = 0.8
        L(nt, ad, 0, bp, 'Height'); L(nt, bp, 'Normal', b, 'Normal')
    return principled('TankTop', (0.016, 0.016, 0.019), 0.72, sheen=0.6, extra=ex)

def trouser_material():
    def ex(nt, b):
        tc = node(nt, 'ShaderNodeTexCoord', (-1000, 0))
        w = node(nt, 'ShaderNodeTexWave', (-700, 0)); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = 1400
        w.inputs['Distortion'].default_value = 1.5; L(nt, tc, 'Object', w, 'Vector')
        n = node(nt, 'ShaderNodeTexNoise', (-700, -200)); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 5; L(nt, tc, 'Object', n, 'Vector')
        cm = mixrgb(nt, (-300, 200), 'MIX', (0.30, 0.012, 0.018, 1), (0.42, 0.022, 0.028, 1)); L(nt, n, 'Fac', cm, 0)
        L(nt, cm, 2, b, 'Base Color')
        bp = node(nt, 'ShaderNodeBump', (100, -200)); bp.inputs['Distance'].default_value = 0.0002; bp.inputs['Strength'].default_value = 0.6
        L(nt, w, 'Fac', bp, 'Height'); L(nt, bp, 'Normal', b, 'Normal')
    return principled('RedSlacks', (0.38, 0.018, 0.024), 0.62, sheen=0.35, extra=ex)

def leather(name, color, rough):
    def ex(nt, b):
        tc = node(nt, 'ShaderNodeTexCoord', (-800, 0))
        v = node(nt, 'ShaderNodeTexVoronoi', (-600, -100)); v.inputs['Scale'].default_value = 900; v.feature = 'DISTANCE_TO_EDGE'
        L(nt, tc, 'Object', v, 'Vector')
        bp = node(nt, 'ShaderNodeBump', (100, -200)); bp.inputs['Distance'].default_value = 0.00015; bp.inputs['Strength'].default_value = 0.5
        L(nt, v, 'Distance', bp, 'Height'); L(nt, bp, 'Normal', b, 'Normal')
    return principled(name, color, rough, extra=ex)

def eye_material():
    m, nt, out = new_mat('Eyeball')
    b = node(nt, 'ShaderNodeBsdfPrincipled', (700, 0)); b.inputs['Roughness'].default_value = 0.12
    b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Radius'].default_value = (1, 0.5, 0.4); b.inputs['Subsurface Scale'].default_value = 0.001
    tc = node(nt, 'ShaderNodeTexCoord', (-1600, 0))
    sep = node(nt, 'ShaderNodeSeparateXYZ', (-1400, 0)); L(nt, tc, 'Object', sep, 0)
    # radial distance from forward (-Y) axis
    x2 = math_node(nt, 'MULTIPLY', (-1200, 100)); L(nt, sep, 0, x2, 0); L(nt, sep, 0, x2, 1)
    z2 = math_node(nt, 'MULTIPLY', (-1200, -50)); L(nt, sep, 2, z2, 0); L(nt, sep, 2, z2, 1)
    s2 = math_node(nt, 'ADD', (-1050, 50)); L(nt, x2, 0, s2, 0); L(nt, z2, 0, s2, 1)
    rr = math_node(nt, 'SQRT', (-900, 50)); L(nt, s2, 0, rr, 0)
    front = math_node(nt, 'LESS_THAN', (-900, -150), b=0.0); L(nt, sep, 1, front, 0)
    ang = math_node(nt, 'ARCTAN2', (-1050, -300)); L(nt, sep, 2, ang, 0); L(nt, sep, 0, ang, 1)
    # iris fibres: noise on (angle*k, r)
    cmb = node(nt, 'ShaderNodeCombineXYZ', (-850, -300))
    angk = math_node(nt, 'MULTIPLY', (-950, -400), b=6.0); L(nt, ang, 0, angk, 0)
    rk = math_node(nt, 'MULTIPLY', (-950, -500), b=300.0); L(nt, rr, 0, rk, 0)
    L(nt, angk, 0, cmb, 0); L(nt, rk, 0, cmb, 1)
    fib = node(nt, 'ShaderNodeTexNoise', (-700, -300)); fib.inputs['Scale'].default_value = 1.0; fib.inputs['Detail'].default_value = 8
    fib.noise_dimensions = '2D'
    L(nt, cmb, 0, fib, 'Vector')
    # iris ramp by radius (pupil 0.0021, collarette 0.0032, limbus 0.0058)
    ir = node(nt, 'ShaderNodeValToRGB', (-650, 100)); L(nt, rr, 0, ir, 0)
    # map radius 0..0.0065 -> 0..1 first
    mr = node(nt, 'ShaderNodeMapRange', (-750, 250)); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 0.0066
    L(nt, rr, 0, mr, 0); L(nt, mr, 0, ir, 0)
    cr = ir.color_ramp; cr.interpolation = 'EASE'
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.003, 0.003, 0.003, 1)
    cr.elements[1].position = 0.30; cr.elements[1].color = (0.004, 0.003, 0.003, 1)
    for pos, col in [(0.34, (0.10, 0.17, 0.26, 1)), (0.50, (0.20, 0.31, 0.40, 1)), (0.72, (0.09, 0.14, 0.20, 1)),
                     (0.85, (0.025, 0.035, 0.05, 1)), (0.90, (0.012, 0.016, 0.022, 1)), (0.94, (0.62, 0.56, 0.52, 1)), (1.0, (0.70, 0.66, 0.62, 1))]:
        e = cr.elements.new(pos); e.color = col
    # fibre modulation (only on iris)
    fm = mixrgb(nt, (-350, 100), 'MULTIPLY', fac=0.7); L(nt, ir, 'Color', fm, 6)
    fr = node(nt, 'ShaderNodeMapRange', (-500, -300)); fr.inputs[1].default_value = 0.3; fr.inputs[2].default_value = 0.7; fr.inputs[3].default_value = 0.45; fr.inputs[4].default_value = 1.6
    L(nt, fib, 'Fac', fr, 0)
    frc = node(nt, 'ShaderNodeCombineColor', (-400, -300)); L(nt, fr, 0, frc, 0); L(nt, fr, 0, frc, 1); L(nt, fr, 0, frc, 2)
    L(nt, frc, 0, fm, 7)
    isir = math_node(nt, 'LESS_THAN', (-500, 400), b=0.0059); L(nt, rr, 0, isir, 0)
    isf = math_node(nt, 'MULTIPLY', (-350, 400)); L(nt, isir, 0, isf, 0); L(nt, front, 0, isf, 1)
    # sclera with veins near the edge
    vn = node(nt, 'ShaderNodeTexNoise', (-700, -650)); vn.inputs['Scale'].default_value = 500; vn.inputs['Detail'].default_value = 10; vn.inputs['Distortion'].default_value = 2
    L(nt, tc, 'Object', vn, 'Vector')
    vr = node(nt, 'ShaderNodeValToRGB', (-500, -650)); L(nt, vn, 'Fac', vr, 0)
    vr.color_ramp.elements[0].position = 0.47; vr.color_ramp.elements[0].color = (0.62, 0.20, 0.17, 1)
    vr.color_ramp.elements[1].position = 0.53; vr.color_ramp.elements[1].color = (0.78, 0.72, 0.68, 1)
    edge = node(nt, 'ShaderNodeMapRange', (-500, -450)); edge.inputs[1].default_value = 0.007; edge.inputs[2].default_value = 0.012
    L(nt, rr, 0, edge, 0)
    scl = mixrgb(nt, (-250, -450), 'MIX', (0.80, 0.76, 0.72, 1)); L(nt, vr, 'Color', scl, 7)
    ew = math_node(nt, 'MULTIPLY', (-300, -350), b=0.5); L(nt, edge, 0, ew, 0); L(nt, ew, 0, scl, 0)
    fin = mixrgb(nt, (0, 200), 'MIX'); L(nt, isf, 0, fin, 0); L(nt, scl, 2, fin, 6); L(nt, fm, 2, fin, 7)
    L(nt, fin, 2, b, 'Base Color')
    L(nt, b, 0, out, 0)
    return m

def cornea_material():
    m, nt, out = new_mat('Cornea')
    g = node(nt, 'ShaderNodeBsdfPrincipled', (200, 100)); g.inputs['Transmission Weight'].default_value = 1.0
    g.inputs['Roughness'].default_value = 0.0; g.inputs['IOR'].default_value = 1.376; g.inputs['Base Color'].default_value = (1, 1, 1, 1)
    t = node(nt, 'ShaderNodeBsdfTransparent', (200, -100))
    lp = node(nt, 'ShaderNodeLightPath', (0, 300))
    mx = node(nt, 'ShaderNodeMixShader', (500, 0)); L(nt, lp, 'Is Shadow Ray', mx, 0); L(nt, g, 0, mx, 1); L(nt, t, 0, mx, 2)
    L(nt, mx, 0, out, 0)
    return m

def hair_material(name='Hair', melanin=0.92, redness=0.25, rough=0.28):
    m, nt, out = new_mat(name)
    h = node(nt, 'ShaderNodeBsdfHairPrincipled', (300, 0))
    h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = melanin; h.inputs['Melanin Redness'].default_value = redness
    h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = 0.35; h.inputs['Coat'].default_value = 0.1
    h.inputs['Random Roughness'].default_value = 0.25; h.inputs['Random Color'].default_value = 0.12
    L(nt, h, 0, out, 0)
    return m

def emission(name, color, strength):
    m, nt, out = new_mat(name)
    e = node(nt, 'ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    L(nt, e, 0, out, 0)
    return m
