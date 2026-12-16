import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
from direct.showbase.MessengerGlobal import messenger
def chk(n, v): print("CHK", n, v, flush=True)
def safe(n, f):
    try: f()
    except Exception: print("TESTERR", n, traceback.format_exc(), flush=True)
def m0():
    app.show_menu()
def m1():
    app.show_menu(); shot("main_menu"); app.start_game(None)
def t1():
    g = G(); place(12, -40, 180, 13.0); step(40); g.intro_t = 0
    chk("mode", g.mode); chk("weapon", g.arsenal.cur); shot("ship_hud")
    messenger.send("escape"); step(3); chk("esc_paused", bool(app.pause_ui)); 
    messenger.send("e"); step(3); chk("e_paused", bool(app.pause_ui)); shot("ship_pause")
    safe("hide", app.hide_pause); step(3)
def t2():
    g = G(); g.key_u(); step(60); chk("charwheel_persist", g.wheel is not None); shot("ship_wheel_char"); g.key_u(); step(3); chk("u_close", g.wheel is None)
    g.arsenal.open_wheel(); step(30); chk("wwheel", bool(g.arsenal.wheel)); shot("ship_wheel_weapon"); messenger.send("w"); step(5); chk("w_close", not g.arsenal.wheel)
def t3():
    g = G(); safe("phone", g.toggle_phone); step(20); shot("ship_phone"); safe("phone2", g.toggle_phone); step(3)
def t4():
    g = G(); safe("smack", lambda: [g.chop_smack() for _ in range(1)]); step(5); chk("heat_after_1smack", g.heat)
    for k in range(7): g.add_heat(1, "")
    step(60); chk("heat7", g.heat); shot("ship_wanted7")
    safe("busted", g.busted); step(20); shot("ship_capitulated")
    step(200); chk("weapon_after_capit", g.arsenal.cur)
def t5():
    g = G(); safe("prison", g.enter_prison_now); step(80); chk("in_prison", getattr(g, "prison", None) is not None); shot("ship_prison")
    try:
        import es_pranks; pw = g.prison["p"]; gd = (getattr(pw, "guards", None) or [None])[0]
        if gd is not None:
            me = g.me(); gp = gd.p if hasattr(gd, "p") else gd; me.x, me.y = gp.x + 1.2, gp.y; me.sync(); step(5)
        chk("guard_near", es_pranks.nearest(g, g.me(), 3.2) is not None)
    except Exception: print("TESTERR guard", traceback.format_exc(), flush=True)
    safe("pmenu", g.open_prison_menu); step(10); shot("ship_prank_menu"); chk("prank_items", len(getattr(g, "pm_items", []) or []))
    safe("bag", lambda: g.prison_menu_do("bag")); step(90); shot("ship_paper_bag")
    safe("leave", g.leave_prison); step(40); chk("weapon_after_prison", g.arsenal.cur)
def t6():
    g = G(); safe("online", lambda: g.switch_mode("online")); step(60); chk("mode_online", g.mode); shot("ship_online")
es_run(START[:1] + [(0.5, m1), (1.5, lambda: None), (0.1, lambda: step(200)), (0.1, t1), (0.1, t2), (0.1, t3), (0.1, t4), (0.1, t5), (0.1, t6), (0.5, lambda: app.userExit())])
