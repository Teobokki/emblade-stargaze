import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
from direct.showbase.MessengerGlobal import messenger
def chk(n, v): print("CHK", n, v, flush=True)
def t1():
    g = G(); place(12, -40, 180, 13.0); step(40); g.intro_t = 0
    chk("start_weapon", g.arsenal.cur); chk("mode", g.mode)
    shot("hud_story")
def t2():
    g = G(); g.key_u(); step(10); chk("wheel_open", g.wheel is not None); shot("wheel_story")
    step(120); chk("wheel_persists_after_4s", g.wheel is not None)
    g.arsenal.pick("pistol") if False else None
def t3():
    g = G(); me = g.me(); y0 = me.y; messenger.send("w"); step(30)
    chk("w_ignored_when_wheel_not_weapon", g.wheel is not None)
    g.key_u(); step(3); chk("u_closes", g.wheel is None)
def t4():
    g = G(); g.arsenal.open_wheel(); step(6); chk("weapon_wheel_open", bool(g.arsenal.wheel)); chk("blocked", g.blocked())
    shot("wheel_weapon")
    g.arsenal.pick("pistol"); step(3); chk("still_open_after_pick", bool(g.arsenal.wheel)); chk("cur", g.arsenal.cur)
    me = g.me(); y0 = me.y; messenger.send("tab"); step(3); chk("tab_noop", bool(g.arsenal.wheel))
    messenger.send("w"); step(30); chk("w_closed", not g.arsenal.wheel); chk("me_moved", round(me.y - y0, 3))
    g.arsenal.pick("chopstick"); g.arsenal.equip("chopstick")
def t5():
    g = G(); chk("heat", g.heat)
    for k in range(7): g.add_heat(1, "")
    chk("heat7", g.heat); step(60); shot("wanted7")
    chk("police", len(g.police)); chk("heli", g._ew["heli"] is not None); chk("foot", len(g._ew["foot"]))
es_run(START + [(0.1, t1), (0.1, t2), (0.1, t3), (0.1, t4), (0.1, t5), (0.5, lambda: app.userExit())])
