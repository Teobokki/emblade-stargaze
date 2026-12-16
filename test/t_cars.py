exec(open("/workspace/emblade-stargaze/test/es_h.py").read())
import fs_vehicle as V
KINDS = ["taxi", "police", "suv", "evo", "gts", "sedan", "coupe", "hatch", "kei", "van", "ambulance"]
def lineup():
    g = G(); g.paused = False; g.tod = 13.0; app.settings["tod"] = "day"; me = g.me(); me.x, me.y, me.h = 60, -300, 0; me.sync(); step(10)
    for c in list(g.cars):
        if c is not g.own: g.remove_car(c)
    cols = {"taxi": (0.98,0.78,0.05), "police": (0.04,0.05,0.09), "ambulance": (0.95,0.95,0.95)}
    cars = []
    for i, k in enumerate(KINDS):
        c = g.spawn_car(k, -30 + i * 6.2 if False else 0, 0, 0); cars.append(c)
    for i, c in enumerate(cars):
        c.x = -20 + (i % 4) * 7.5; c.y = -300 + (i // 4) * 11; c.h = 90 + 0; c.vx = c.vy = 0; c.asleep = True; c.sync(0.0)
    print("RESULT cars", [c.spec["name"] for c in cars], flush=True)
    app.camera.set_pos(-4, -332, 15); app.camera.look_at(-4, -290, 0.5); app.camLens.set_fov(60); shot("cars_lineup", False)
    for k in (0, 1, 4, 8):
        c = cars[KINDS.index(["taxi","police","suv","evo","gts","sedan","coupe","hatch","kei","van","ambulance"][k])]
    # close three-quarter views
    for k in KINDS:
        c = cars[KINDS.index(k)]
        app.camera.set_pos(c.x + 5.0, c.y - 5.5, 2.0); app.camera.look_at(c.x, c.y, 0.8); app.camLens.set_fov(50); shot("car_" + k, False)
es_run(START + [(0.1, lineup), (0.1, lambda: app.userExit())])
