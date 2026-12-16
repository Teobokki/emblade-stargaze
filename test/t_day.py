import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
def t1():
    g = G(); place(12, -40, 180, 13.0); g.intro_t = 0; step(40)
    w = app.world
    print("DIAG tod", g.tod, "dayk", w.dayk, "dayfac", w._dayfac, "nfac", len(w.fac_nodes), "setting", app.settings.get("tod"), flush=True)
    try: print("DIAG shader dayk", app.render.get_shader_input("dayk").get_vector(), flush=True)
    except Exception as e: print("DIAG err", e, flush=True)
    print("DIAG static cs", w.static.get_color_scale(), flush=True)
    shot("day_street", hud=False)
    app.camera.set_hpr(0, 25, 0); shot("day_up", hud=False)
es_run(START + [(0.1, t1), (0.5, lambda: app.userExit())])
