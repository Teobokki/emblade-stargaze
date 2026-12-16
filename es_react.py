"""EMBLADE STARGAZE speech / thought bubbles and body-language reactions (laugh, eye-roll, annoyed, flinch, rub head, think, throw)."""
import math, random
from panda3d.core import TextNode, NodePath
import fs_ui as U


def make_bubble(app, text, col=(0.05, 0.05, 0.1, 1), card=(1, 1, 1, 0.97), size=0.14, wrap=16):
    holder = app.render.attach_new_node("bubble"); tn = TextNode("bt"); tn.set_text(text); tn.set_wordwrap(wrap); tn.set_align(TextNode.A_center)
    tn.set_text_color(*col); tn.set_card_color(*card); tn.set_card_as_margin(0.4, 0.4, 0.25, 0.25); tn.set_card_decal(True)
    if U.FONT_PLAIN: tn.set_font(U.FONT_PLAIN)
    t = holder.attach_new_node(tn); rows = max(1, tn.get_num_rows()); t.set_pos(0, 0, (rows - 1) * 1.0 + 0.2)
    holder.set_scale(size); holder.set_billboard_point_eye(); holder.set_light_off(); holder.set_shader_off()
    holder.set_depth_test(False); holder.set_depth_write(False); holder.set_bin("fixed", 70)
    return holder


def _st(g):
    if not hasattr(g, "_react"): g._react = {"bubbles": [], "anims": []}
    return g._react


def say(g, person, text, dur=2.6, style="speech", size=0.14):
    s = _st(g)
    for b in list(s["bubbles"]):
        if b["p"] is person: b["np"].remove_node(); s["bubbles"].remove(b)
    col, card = (0.05, 0.05, 0.1, 1), (1, 1, 1, 0.97)
    if style == "warn": col, card = (0.6, 0.05, 0.05, 1), (1.0, 0.93, 0.6, 0.98)
    elif style == "think": col, card = (0.25, 0.25, 0.4, 1), (0.92, 0.95, 1.0, 0.95)
    np_ = make_bubble(g.app, text, col, card, size, 16 if len(text) < 60 else 20)
    s["bubbles"].append({"p": person, "np": np_, "t": dur}); _place(person, np_)


def _place(person, np_):
    np_.set_pos(person.np.get_x(), person.np.get_y(), person.np.get_z() + 1.95 * (person.model.get_sz() if hasattr(person.model, "get_sz") else 1.0) + 0.2)


def react(g, person, kind, dur=None, **kw):
    s = _st(g)
    s["anims"] = [a for a in s["anims"] if a["p"] is not person]
    d = dur or {"laugh": 2.0, "slight_laugh": 1.0, "eyeroll": 2.2, "annoyed": 2.2, "flinch": 0.8, "rub": 1.8, "think": 99.0, "throw": 0.9, "joke": 2.6}.get(kind, 1.5)
    person.anim_lock = True
    s["anims"].append({"p": person, "k": kind, "t": 0.0, "d": d, "kw": kw})


def stop(g, person):
    s = _st(g)
    for a in list(s["anims"]):
        if a["p"] is person: s["anims"].remove(a); _rest(person)


def busy(g, person):
    return any(a["p"] is person for a in _st(g)["anims"])


def _rest(p):
    p.anim_lock = False
    if hasattr(p, "set_arms") and not p.armR.is_empty(): p.set_arms((0, 3), (0, 3), (-8, 0), (-8, 0))
    p.model.set_hpr(180, 0, 0); p.model.set_z(0)
    for lg in (p.legL, p.legR):
        if not lg.is_empty(): lg.set_p(0)


def update(g, dt):
    s = _st(g)
    for b in list(s["bubbles"]):
        b["t"] -= dt
        if b["t"] <= 0 or b["p"].np.is_empty(): b["np"].remove_node(); s["bubbles"].remove(b); continue
        _place(b["p"], b["np"])
    for a in list(s["anims"]):
        p = a["p"]; a["t"] += dt; t = a["t"]; k = a["k"]
        if p.np.is_empty() or t > a["d"]:
            s["anims"].remove(a)
            if not p.np.is_empty(): _rest(p)
            continue
        m = p.model; hp = lambda: (m.set_hpr(180, 0, 0))
        if k == "laugh" or k == "slight_laugh":
            amp = 0.05 if k == "laugh" else 0.02
            m.set_z(abs(math.sin(t * 13)) * amp); m.set_p(-7 * math.sin(t * 6.5) if k == "laugh" else -3); m.set_h(180)
            p.set_arms((-38, 8), (-38, 8), (-75, 0), (-75, 0)) if k == "laugh" else p.set_arms((-12, 4), (-12, 4), (-30, 0), (-30, 0))
        elif k == "eyeroll":
            m.set_h(180 + 30 * math.sin(t * 3.2)); m.set_p(-4); p.set_arms((-48, 0), (-48, 0), (-100, 0), (-100, 0))
        elif k == "annoyed":
            m.set_z(0.015 * abs(math.sin(t * 9))); m.set_h(180 + 4 * math.sin(t * 7)); p.set_arms((-8, 40), (-8, 40), (-85, 0), (-85, 0))
        elif k == "flinch":
            e = math.exp(-t * 3.5); m.set_p(-16 * e); m.set_z(0.05 * e); p.set_arms((-65 * e, 12), (-65 * e, 12), (-60 * e, 0), (-60 * e, 0))
        elif k == "rub":
            p.set_arms((-150, 8), (0, 3), (-125 + 10 * math.sin(t * 12), 0), (-8, 0)); m.set_p(-4 * math.sin(t * 4))
        elif k == "think":
            p.set_arms((-38, 5), (-45, -8), (-132, 0), (-75, 0)); m.set_h(180 + 22 * math.sin(t * 1.0)); m.set_p(2)
        elif k == "throw":
            u = min(1.0, t / 0.45); pr = 55 - 190 * u * u * (3 - 2 * u) if t < 0.5 else -135 + 20 * min(1.0, (t - 0.5) / 0.4)
            p.set_arms((pr, 4), (-10, 4), (-30 if t < 0.5 else -8, 0), (-8, 0)); m.set_p(-6 * min(1.0, t * 3))
        elif k == "wave":
            p.set_arms((-165, 10), (0, 3), (-20 + 25 * math.sin(t * 9), 0), (-8, 0))
        elif k == "handsup":
            p.set_arms((-170, 14), (-170, 14), (-10, 0), (-10, 0)); m.set_z(0.02 * abs(math.sin(t * 4)))
        elif k == "clap":
            u = abs(math.sin(t * 7)); p.set_arms((-55, 4 + 12 * u), (-55, 4 + 12 * u), (-70, 0), (-70, 0))
        elif k == "flex":
            p.set_arms((-20, 55), (-20, 55), (-125, 0), (-125, 0)); m.set_z(0.015 * abs(math.sin(t * 6)))
        elif k == "shrug":
            e2 = math.sin(min(1.0, t / 0.5) * math.pi); p.set_arms((-25 * e2, 30 * e2), (-25 * e2, 30 * e2), (-60 * e2, 0), (-60 * e2, 0)); m.set_z(0.03 * e2)
        elif k == "dance":
            p.set_arms((-100 + 60 * math.sin(t * 6), 20), (-100 - 60 * math.sin(t * 6), 20), (-30, 0), (-30, 0)); m.set_z(0.05 * abs(math.sin(t * 6))); m.set_h(180 + 25 * math.sin(t * 3))
        elif k == "poke":
            u = math.sin(min(1.0, t / 0.35) * math.pi); p.set_arms((-80 - 25 * u, 4), (-10, 4), (-20 - 40 * (1 - u), 0), (-8, 0))
        elif k == "smack":
            u = math.sin(min(1.0, t / 0.4) * math.pi); p.set_arms((-100 + 70 * u, 4 + 30 * u), (-10, 4), (-35, 0), (-8, 0))
