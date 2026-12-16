import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
def t1():
    place(12, -40, 180, 13.0); step(60); shot("base_street")
    look("base_levski", 3.0, 15, 1.1, 0.95, 45); look("base_face", 0.8, 12, 1.6, 1.55, 35)
es_run(START + [(0.1, t1), (0.1, lambda: app.userExit())])
