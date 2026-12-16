# shared harness for EMBLADE STARGAZE tests: exec'd by FS_TESTSCRIPT files via 'exec(open(...).read())'? no: tests import nothing; include via es_run(PLAN)
import os, math, traceback, time as _t
from panda3d.core import Filename
OUT = os.environ.get("ES_OUT", "/workspace/emblade-stargaze/shots"); os.makedirs(OUT, exist_ok=True)
def G(): return app.game
def step(n=1):
    for _ in range(n): G().step(1 / 30.0)
def shot(name, hud=True):
    if not hud: app.render2d.hide(); app.aspect2d.hide()
    app.graphicsEngine.render_frame(); app.graphicsEngine.render_frame()
    app.win.save_screenshot(Filename.from_os_specific(os.path.join(OUT, name + ".png"))); print("SHOT", name, flush=True)
    if not hud: app.render2d.show(); app.aspect2d.show()
def place(x, y, h, tod=13.0):
    g = G(); g.paused = False; g.tod = tod; app.settings["tod"] = "day" if 7 < tod < 17 else "cycle"
    me = g.me(); me.x, me.y, me.h = x, y, h; g.cam_yaw = h; me.sync(); g.cam_pos = None; step(25)
def look(name, dist=2.6, ang=0, z=1.2, at=1.0, fov=50, hud=False):
    g = G(); me = g.me(); h = math.radians(me.h + ang); fx, fy = -math.sin(h), math.cos(h)
    app.camera.set_pos(me.x + fx * dist, me.y + fy * dist, me.np.get_z() + z); app.camera.look_at(me.x, me.y, me.np.get_z() + at); app.camLens.set_fov(fov); shot(name, hud); app.camLens.set_fov(70)
def es_run(PLAN):
    T0 = _t.time(); state = {"i": 0, "t": 0.0}
    def runner(task):
        try:
            if state["i"] >= len(PLAN): return task.done
            d, f = PLAN[state["i"]]
            if app.world is None or (state["i"] > 2 and getattr(app, "game", None) is None): return task.cont
            if state["i"] == 0 and _t.time() - T0 < 6.0: return task.cont
            state["t"] += 0.05
            if state["t"] >= d:
                state["t"] = 0.0; state["i"] += 1; f()
        except Exception:
            print("TESTERR", traceback.format_exc(), flush=True); state["i"] += 1
        return task.cont
    app.task_mgr.add(runner, "test-runner", sort=100)
START = [(0.1, lambda: app.show_title()), (0.3, lambda: app.show_menu()), (0.3, lambda: app.start_game(None)), (1.0, lambda: None), (0.1, lambda: step(200))]
