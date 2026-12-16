import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
from panda3d.core import GeomVertexReader, TextureStage
def t1():
    g = G(); place(12, -40, 180, 13.0); g.intro_t = 0; step(40)
    w = app.world
    print("DIAG dayk", w.dayk, w._dayfac, flush=True)
    for np_, mat in w.fac_nodes[:4]:
        t = np_.find_texture("*") ; ts = np_.find_all_textures()
        print("DIAG", mat, [ (x.get_name(), x.get_x_size(), x.get_y_size(), x.get_format(), x.get_num_components()) for x in ts], np_.get_color_scale(), flush=True)
        gn = np_.node(); vd = gn.get_geom(0).get_vertex_data(); r = GeomVertexReader(vd, "texcoord"); us=[]; 
        while not r.is_at_end() and len(us) < 2000: us.append(tuple(r.get_data2()))
        print("DIAG uv", min(u[0] for u in us), max(u[0] for u in us), min(u[1] for u in us), max(u[1] for u in us), flush=True)
        st = np_.get_state(); print("DIAG st", str(st)[:400], flush=True)
        print("DIAG geomstate", str(gn.get_geom_state(0))[:300], flush=True)
es_run(START + [(0.1, t1), (0.5, lambda: app.userExit())])
