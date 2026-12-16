"""EMBLADE STARGAZE v1.0.0 wanted system: 7 stars, crimes, police cars + foot officers + helicopter + roadblocks, flashing cool-down."""
import math, random
from panda3d.core import NodePath, ColorBlendAttrib, TransparencyAttrib
import fs_data as D

MAXH = 7
# crime table: key -> (stars, message)
CRIMES = {
    "hit_ped": (1, "Hit a pedestrian!"), "assault": (1, "Assault!"), "gunfire": (1, "Shots fired!"), "carjack": (1, "Carjacking!"),
    "steal_cop": (2, "Stole a police car!"), "hit_cop_car": (1, "Hit a police car!"), "attack_cop_car": (1, "Attacked a police car!"),
    "shoot_cop": (2, "Shot at an officer!"), "assault_cop": (2, "Assaulted an officer!"), "crash": (1, "Reckless driving!"),
    "speed_cop": (1, "Speeding past the police!"), "wanted_job": (3, ""),
}
CAR_WANT = [0, 2, 3, 4, 5, 6, 7, 8]
FOOT_WANT = [0, 0, 1, 2, 3, 4, 5, 6]
NAVY = (0.05, 0.07, 0.16)


def crime(g, key, why=None, cd=0.0):
    """register a crime (no witness needed); cd = per-crime cool-off in seconds so one smash isn't counted ten times"""
    n, msg = CRIMES[key]
    now = g.time; last = g.__dict__.setdefault("_crime_t", {})
    if now - last.get(key, -99) < cd: return
    last[key] = now
    g.add_heat(n, msg if why is None else why)


class FootCop:
    """a patrol officer on foot: same rig as every walker, navy uniform + cap"""
    def __init__(self, g, x, y):
        from fs_people import Person, recolor
        self.g = g; self.p = Person(g, "daniel" if random.random() < 0.55 else "ana", x, y, 0.0, ped=True)
        m = self.p.model
        for n in [m.find("**/tank")] + list(m.find_all_matches("**/sleeve*")) + list(m.find_all_matches("**/tank.*")):
            if not n.is_empty(): recolor(n, (0.07, 0.1, 0.22))
        tr = m.find("**/trousers")
        if not tr.is_empty(): recolor(tr, NAVY)
        for lg in (self.p.legL, self.p.legR):
            if not lg.is_empty(): recolor(lg, NAVY, only=lambda b: b[0] + b[1] + b[2] < 2.3)
        try:
            import es_gear; es_gear.cap(self.p, (0.05, 0.07, 0.16), badge=True)
        except Exception as e: g.app.log_error(e)
        self.seen = False; self.arrest = 0.0; self.p.np.set_tag("cop", "1")

    @property
    def x(self): return self.p.x

    @property
    def y(self): return self.p.y

    def update(self, dt, tx, ty, in_car, car_speed):
        g = self.g; p = self.p
        for c in g.cars:
            if c.speed > 5 and p.knock <= 0 and any(math.hypot(p.x - cx, p.y - cy) < r + 0.4 for cx, cy, r, _ in c.circles()):
                sp = c.speed; p.knock_down(c.vx / sp, c.vy / sp, min(sp * 0.5, 9)); break
        if p.update_knock(dt): p.sync(); return
        if getattr(p, "anim_lock", 0): p.sync(); return        # busy reacting (flinch / laugh / rub head ...)
        dx, dy = tx - p.x, ty - p.y; d = math.hypot(dx, dy) or 1.0
        self.seen = d < 45 and not g.world.grid.segment_blocked(p.x, p.y, tx, ty)
        sp = (4.2 + 0.25 * g.heat) * (0.0 if d < 1.3 else 1.0)
        p.x += dx / d * sp * dt; p.y += dy / d * sp * dt
        px, py, nx, ny, tag = g.world.grid.push_circle(p.x, p.y, 0.35); p.x += px; p.y += py
        p.h += (((math.degrees(math.atan2(-dx, dy)) - p.h + 180) % 360) - 180) * min(1, dt * 8)
        p.walk_anim(dt, sp); p.sync()

    def beat(self, dt):
        """off-duty-style patrol: wander slowly near home, cars still knock them over"""
        g = self.g; p = self.p
        for c in g.cars:
            if c.speed > 5 and p.knock <= 0 and any(math.hypot(p.x - cx, p.y - cy) < r + 0.4 for cx, cy, r, _ in c.circles()):
                sp = c.speed; p.knock_down(c.vx / sp, c.vy / sp, min(sp * 0.5, 9)); break
        if p.update_knock(dt): p.sync(); return
        if getattr(p, "anim_lock", 0): p.sync(); return
        if not hasattr(self, "home"): self.home = (p.x, p.y); self.tgt = None; self.wait = random.uniform(1, 4)
        if self.tgt is None:
            self.wait -= dt
            if self.wait <= 0:
                for _ in range(6):
                    a = random.uniform(0, 6.28); r = random.uniform(2, 7); tx, ty = self.home[0] + math.cos(a) * r, self.home[1] + math.sin(a) * r
                    if not g.world.grid.segment_blocked(p.x, p.y, tx, ty): self.tgt = (tx, ty); break
                else: self.wait = 2.0
            p.sync(); return
        dx, dy = self.tgt[0] - p.x, self.tgt[1] - p.y; d = math.hypot(dx, dy)
        if d < 0.5: self.tgt = None; self.wait = random.uniform(2, 6); p.sync(); return
        sp = 1.5; p.x += dx / d * sp * dt; p.y += dy / d * sp * dt
        px_, py_, nx, ny, tag = g.world.grid.push_circle(p.x, p.y, 0.35); p.x += px_; p.y += py_
        p.h += (((math.degrees(math.atan2(-dx, dy)) - p.h + 180) % 360) - 180) * min(1, dt * 6)
        p.walk_anim(dt, sp); p.sync()

    def destroy(self): self.p.destroy()


class Heli:
    def __init__(self, g):
        from fs_avatar import Mesh
        from fs_miyo import shade
        self.g = g; app = g.app
        self.np = app.render.attach_new_node("police-heli")
        b = Mesh(); b.blob((0, 0, 0), (1.0, 2.1, 0.95), (0.05, 0.07, 0.16)); b.blob((0, 0.9, 0.2), (0.75, 0.9, 0.5), (0.55, 0.75, 0.95))
        b.tube((0, -1.8, 0.15), (0, -6.6, 0.55), 0.38, 0.12, (0.05, 0.07, 0.16)); b.tube((0, -6.5, 0.1), (0, -6.5, 1.3), 0.06, 0.06, (0.05, 0.07, 0.16))
        b.tube((-1.2, 0.2, -0.95), (1.2, 0.2, -0.95), 0.05, 0.05, (0.3, 0.3, 0.34)); b.tube((0, 0, 0.9), (0, 0, 1.25), 0.1, 0.1, (0.3, 0.3, 0.34))
        shade(self.np.attach_new_node(b.node("heli")), app, 0.4, 0.2)
        r = Mesh(); r.tube((-4.2, 0, 1.3), (4.2, 0, 1.3), 0.07, 0.07, (0.12, 0.12, 0.14)); r.tube((0, -4.2, 1.3), (0, 4.2, 1.3), 0.07, 0.07, (0.12, 0.12, 0.14))
        self.rotor = self.np.attach_new_node("rotor"); shade(self.rotor.attach_new_node(r.node("rotor")), app, 0.2, 0.0)
        s = Mesh(); s.tube((0, 0.6, -0.9), (0, 0.6, -26.0), 0.12, 5.5, (1.0, 0.97, 0.8, 0.16), 18)
        self.beam = app.render.attach_new_node("heli-beam"); bn = self.beam.attach_new_node(s.node("beam"))
        bn.set_light_off(); bn.set_shader_off(); bn.set_transparency(TransparencyAttrib.M_alpha); bn.set_depth_write(False); bn.set_two_sided(True)
        bn.set_attrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_incoming_alpha, ColorBlendAttrib.O_one)); bn.set_bin("fixed", 45)
        px, py = g.player_pos(); self.x, self.y, self.z = px + 160, py + 160, 30.0; self.h = 0.0; self.a = random.uniform(0, 6.28); self.seen = False
        self.np.set_pos(self.x, self.y, self.z)

    def update(self, dt, px, py):
        self.a += dt * 0.5; tx, ty = px + math.cos(self.a) * 16, py + math.sin(self.a) * 16
        dx, dy = tx - self.x, ty - self.y; d = math.hypot(dx, dy) or 1.0; sp = min(d * 0.9, 46.0)
        self.x += dx / d * sp * dt; self.y += dy / d * sp * dt
        self.h = math.degrees(math.atan2(-(py - self.y), px - self.x)) + 90
        self.np.set_pos(self.x, self.y, self.z + math.sin(self.g.time * 1.3) * 0.7); self.np.set_h(self.h); self.rotor.set_h(self.g.time * 1500 % 360)
        self.seen = math.hypot(px - self.x, py - self.y) < 75
        self.beam.set_pos(self.x, self.y, self.z); self.beam.look_at(px, py, 0.0); self.beam.set_p(self.beam.get_p() + 90)
        self.beam.set_scale(1, 1, max(0.5, (self.z + 0.2) / 26.0))

    def destroy(self):
        self.np.remove_node(); self.beam.remove_node()


def _st(g):
    if not hasattr(g, "_ew"):
        g._ew = {"foot": [], "heli": None, "rb_t": 3.0, "foot_t": 2.0, "beat": [], "rbs": [], "cool": 0.0}
    return g._ew


def clear(g, remove_cars=False):
    s = _st(g)
    for f in s["foot"]: f.destroy()
    s["foot"] = []
    if s["heli"] is not None: s["heli"].destroy(); s["heli"] = None
    for c in s["rbs"]:
        if c in g.cars: g.remove_car(c)
    s["rbs"] = []


def make_fast(c, heat):
    c.spec = dict(c.spec); k = 1.0 + 0.045 * heat
    c.spec["vmax"] = c.spec["vmax"] * k; c.spec["acc"] = c.spec["acc"] * (1.0 + 0.06 * heat)


def update_police(g, dt):
    from fs_ai import PoliceAI, TrafficAI
    s = _st(g); px, py = g.player_pos(); h = g.heat
    if getattr(g, "prison", None) is not None:       # inside the prison: guards do the chasing; stars cool off if you stay away from them
        for b in s["beat"]: b.destroy()
        s["beat"] = []
        if s["foot"] or s["heli"] or s["rbs"]: clear(g)
        if h:
            near = any(math.hypot(gd.x - px, gd.y - py) < 9 for gd in g.prison.guards)
            s["pcool"] = 0.0 if near else s.get("pcool", 0.0) + dt
            if s["pcool"] > 9: g.heat = h - 1; s["pcool"] = 0.0
        return
    # beat officers: a couple of patrol cops stroll around town when you are not wanted
    if h == 0:
        s["beat"] = [b for b in s["beat"] if b.p.alive if hasattr(b.p, "alive")] if False else s["beat"]
        for b in list(s["beat"]):
            b.beat(dt)
            if math.hypot(b.x - px, b.y - py) > 150: b.destroy(); s["beat"].remove(b)
        s["beat_t"] = s.get("beat_t", 2.0) - dt
        if len(s["beat"]) < 3 and s["beat_t"] <= 0:
            s["beat_t"] = 6.0
            loops = [lp for lp in g.world.ped_loops if math.hypot(lp[0][0] - px, lp[0][1] - py) < 110]
            for _ in range(8):
                if not loops: break
                lp = random.choice(loops); a = random.choice(lp); d = math.hypot(a[0] - px, a[1] - py)
                if 25 < d < 90 and not g.in_view(a[0], a[1]):
                    b = FootCop(g, a[0], a[1]); b.home = (a[0], a[1]); b.tgt = None; b.wait = random.uniform(1, 4); s["beat"].append(b); break
    if h > 0:
        want = CAR_WANT[h]; g.heat_t -= dt
        cops = [c for c in g.police if not getattr(c, "rb", False)]
        if len(cops) < want and g.heat_t <= 0:
            g.heat_t = max(1.2, 3.2 - 0.3 * h)
            x, y, hh = g.offscreen_road_point(90, 170)
            c = g.spawn_car("police", x, y, hh, role="police"); g.make_cop(c); make_fast(c, h)
        # foot officers
        s["foot_t"] -= dt
        if len(s["foot"]) < FOOT_WANT[h] and s["foot_t"] <= 0:
            s["foot_t"] = 3.0
            loops = [lp for lp in g.world.ped_loops if math.hypot(lp[0][0] - px, lp[0][1] - py) < 130]
            for _ in range(10):
                if not loops: break
                lp = random.choice(loops); a = random.choice(lp); d = math.hypot(a[0] - px, a[1] - py)
                if 28 < d < 70 and not g.in_view(a[0], a[1]):
                    s["foot"].append(FootCop(g, a[0], a[1])); break
        # helicopter at 6-7
        if h >= 6 and s["heli"] is None: s["heli"] = Heli(g); g.toast("POLICE HELICOPTER OVERHEAD", 2.5)
        if h < 6 and s["heli"] is not None: s["heli"].destroy(); s["heli"] = None
        # roadblocks at 6-7
        s["rb_t"] -= dt
        if h >= 6 and s["rb_t"] <= 0 and len(s["rbs"]) < (2 * (h - 4)):
            s["rb_t"] = 16.0 if h == 6 else 11.0
            if g.pcar: vx, vy = g.pcar.vx, g.pcar.vy
            else: vx, vy = random.uniform(-1, 1), random.uniform(-1, 1)
            L = math.hypot(vx, vy) or 1.0; dd = random.uniform(115, 150)
            x, y, hh = g.world.nearest_road_point(px + vx / L * dd, py + vy / L * dd)
            if math.hypot(x - px, y - py) > 70:
                rr = math.radians(hh + 90); ox, oy = -math.sin(rr) * 3.0, math.cos(rr) * 3.0
                for sgn in (-1, 1):
                    c = g.spawn_car("police", x + ox * sgn, y + oy * sgn, hh + 90, role="police"); c.rb = True
                    c.lights_on = True; c.driver = "ai"; c.ai = None; c.hand = True; c.asleep = False
                    if c not in g.police: g.police.append(c)
                    s["rbs"].append(c)
        # who can see you? (cars, foot cops, helicopter)
        seen = any(isinstance(c.ai, PoliceAI) and c.ai.seen for c in g.police) or any(f.seen for f in s["foot"]) or (s["heli"] is not None and s["heli"].seen)
        if seen: s["cool"] = 0.0; g.escape_t = 0.0
        else:
            s["cool"] += dt; g.escape_t = s["cool"]
            if s["cool"] > 5.0:               # stars flash while you're out of sight, then drop one by one
                s["cool"] = 0.0; g.heat -= 1
                if g.heat <= 0:
                    g.heat = 0; g.toast("You lost them!"); g.app.sfx("win", 0.5)
                else: g.toast("Cooling down...  %d star%s left" % (g.heat, "" if g.heat == 1 else "s"), 1.8)
        g.hidden_from_cops = not seen
        g._cop_cd = getattr(g, "_cop_cd", 2.0) - dt
        if g._cop_cd <= 0:
            near = [c for c in g.police if c is not g.pcar and math.hypot(c.x - px, c.y - py) < 40]
            if near: g.npc_say("police", min(near, key=lambda c: math.hypot(c.x - px, c.y - py))); g._cop_cd = random.uniform(6, 10)
        tx, ty, tvx, tvy = g.player_target(); sp = g.pcar.speed if g.pcar else 0.0
        for f in list(s["foot"]):
            f.update(dt, tx, ty, g.pcar is not None, sp)
            if math.hypot(f.x - px, f.y - py) > 150: f.destroy(); s["foot"].remove(f)
        if s["heli"] is not None: s["heli"].update(dt, px, py)
        close = any(math.hypot(c.x - px, c.y - py) < 7.5 for c in g.police if c is not g.pcar and not getattr(c, "rb", False))
        near_foot = any(math.hypot(f.x - px, f.y - py) < 2.0 and f.p.knock <= 0 for f in s["foot"])
        if (close or near_foot) and sp < 2.5: g.bust_t += dt * (1.6 if near_foot else 1.0)
        else: g.bust_t = max(0.0, g.bust_t - dt)
        if g.bust_t > 2.5: clear(g); g.busted()
    else:
        g.bust_t = 0.0; g.hidden_from_cops = False
        if s["foot"] or s["heli"] is not None or s["rbs"]:
            for f in s["foot"]: f.destroy()
            s["foot"] = []
            if s["heli"] is not None: s["heli"].destroy(); s["heli"] = None
            for c in s["rbs"]:
                c.rb = False; c.hand = False
            s["rbs"] = []
        for c in list(g.police):
            if c is g.pcar: g.police.remove(c); continue
            c.lights_on = False
            if isinstance(c.ai, PoliceAI) or c.ai is None:
                n = g.world.nearest_node(c.x, c.y); c.ai = TrafficAI(g, c, n); c.hand = False
            if math.hypot(c.x - px, c.y - py) > 150: g.remove_car(c)
        if g.pcar:
            for c in g.cars_near(px, py, 22):
                if c.kind == "police" and c is not g.pcar and g.pcar.speed > 33 and c.driver == "ai":
                    crime(g, "speed_cop"); g.make_cop(c); break


def stars_text(g, t):
    """7 star slots; flashes while out of sight"""
    h = g.heat
    if not h: return "", True
    flash = getattr(g, "hidden_from_cops", False)
    on = (int(t * 3.5) % 2 == 0) or not flash
    return "\u2605" * h + "\u2606" * (MAXH - h), on


def minimap_dots(g, dot):
    s = _st(g)
    blink = int(g.time * 4) % 2
    for f in s["foot"]: dot(f.x, f.y, (0.35, 0.55, 1.0, 1) if blink else (1.0, 0.3, 0.3, 1), 0.009)
    if s["heli"] is not None: dot(s["heli"].x, s["heli"].y, (1, 1, 1, 1) if blink else (0.3, 0.5, 1, 1), 0.018)
