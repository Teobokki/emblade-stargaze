def rd(f): return open(f, encoding="utf-8").read()
s = rd("es_wanted.py")
def rep(s, a, b):
    if a not in s: print("MISSING", a[:70]); return s
    return s.replace(a, b, 1)
s = rep(s, '''        if p.update_knock(dt): p.sync(); return
        dx, dy = tx - p.x, ty - p.y; d = math.hypot(dx, dy) or 1.0''', '''        if p.update_knock(dt): p.sync(); return
        if getattr(p, "anim_lock", 0): p.sync(); return        # busy reacting (flinch / laugh / rub head ...)
        dx, dy = tx - p.x, ty - p.y; d = math.hypot(dx, dy) or 1.0''')
s = rep(s, '''    def destroy(self): self.p.destroy()


class Heli:''', '''    def beat(self, dt):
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


class Heli:''')
s = rep(s, '''    if getattr(g, "prison", None) is not None:
        if h or s["foot"] or s["heli"]: g.heat = 0; clear(g)
        return''', '''    if getattr(g, "prison", None) is not None:       # inside the prison: guards do the chasing; stars cool off if you stay away from them
        if s["foot"] or s["heli"] or s["rbs"] or s["beat"]: clear(g); s["beat"] = []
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
                    b = FootCop(g, a[0], a[1]); b.home = (a[0], a[1]); b.tgt = None; b.wait = random.uniform(1, 4); s["beat"].append(b); break''')
s = rep(s, '''"rb_t": 3.0, "foot_t": 2.0,''', '''"rb_t": 3.0, "foot_t": 2.0, "beat": [],''')
open("es_wanted.py", "w", encoding="utf-8", newline="\n").write(s)
