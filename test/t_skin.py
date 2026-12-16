import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
def t1():
    g = G(); place(12, -40, 180, 13.0); g.intro_t = 0; step(20); g.me().np.set_h(180)
    look("skin_face", dist=0.85, ang=0, z=1.62, at=1.58, fov=28)
    look("skin_face_3q", dist=0.9, ang=35, z=1.6, at=1.56, fov=28)
    look("skin_arm", dist=1.3, ang=90, z=1.25, at=1.18, fov=32)
    look("skin_body", dist=3.2, ang=20, z=1.3, at=0.95, fov=40)
es_run(START + [(0.1, t1), (0.5, lambda: app.userExit())])
