import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
from panda3d.core import GeomVertexReader
def t1():
    g = G(); place(12, -40, 180, 13.0); g.intro_t = 0; step(40)
    w = app.world
    np_, mat = w.fac_nodes[0]
    gn = np_.node(); geom = gn.get_geom(0); vd = geom.get_vertex_data()
    print("DIAG fmt", vd.get_format().get_columns() if False else [str(vd.get_format().get_array(i)) for i in range(vd.get_num_arrays())][:1], flush=True)
    try:
        r = GeomVertexReader(vd, "color"); cs = []
        while not r.is_at_end() and len(cs) < 6: cs.append(tuple(round(x, 2) for x in r.get_data4()))
        print("DIAG vcol", cs, flush=True)
    except Exception as e: print("DIAG vcol err", e, flush=True)
    st = gn.get_geom_state(0); print("DIAG state", st, flush=True)
    app.camera.set_hpr(60, 5, 0); shot("exp0_base", hud=False)
    for np_, mat in w.fac_nodes: np_.set_color_scale(6, 6, 6, 1)
    shot("exp1_cs6", hud=False)
    for np_, mat in w.fac_nodes: np_.set_color_scale(1, 1, 1, 1); np_.clear_shader()
    shot("exp2_noshader", hud=False)
es_run(START + [(0.1, t1), (0.5, lambda: app.userExit())])
