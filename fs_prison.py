"""STARGAZE prison: exterior gate compound (online start + WALK INTO PRISON), explorable interior (LUNCHROOM, cells, guards, inmates),
PONDER / PRANKS (PRANK MENU, jokes, THROW PAPER BAG, SAMURAI CHOPSTICK) and LEAVE PRISON."""
import math, random
from panda3d.core import NodePath, TextNode
from direct.gui.DirectGui import DirectFrame, DirectButton, DirectScrolledFrame, DGG
from fs_geom import MB
import fs_ui as U
import fs_shaders
import es_react as R
import es_pranks as P

EXT = dict(x0=-436.0, x1=-410.0, y0=405.0, y1=435.0, gy=420.0)
PI = (-3600.0, -3600.0)               # interior origin (off-map, like the house)
W_, H_ = 44.0, 26.0
ORANGE = (0.98, 0.45, 0.04)
CREAM = (0.86, 0.84, 0.76, 1); TEAL = (0.35, 0.5, 0.52, 1); FLOOR = (0.62, 0.64, 0.66, 1); FLOOR2 = (0.55, 0.57, 0.6, 1); STEEL = (0.45, 0.47, 0.5, 1)


def _put(app, mb, parent=None, gloss=0.1, sheen=0.1):
    n = mb.node(); n.reparent_to(parent or app.render); fs_shaders.apply(n, app, gloss=gloss, sheen=sheen); return n


# ================================================================== exterior
class Exterior:
    def __init__(self, g):
        self.g = g; app = g.app; e = EXT; self.root = app.render.attach_new_node("prison-ext"); grid = g.world.grid
        mb = MB("pw"); h = 4.6; t = 0.9; gy = e["gy"]; gw = 3.4
        mb.box(e["x0"], e["y0"], -0.05, e["x1"], e["y1"], 0.06, FLOOR2)
        segs = [(e["x0"], e["y0"], e["x1"], e["y0"] + t), (e["x0"], e["y1"] - t, e["x1"], e["y1"]), (e["x0"], e["y0"], e["x0"] + t, e["y1"]),
                (e["x1"] - t, e["y0"], e["x1"], gy - gw), (e["x1"] - t, gy + gw, e["x1"], e["y1"])]
        for r in segs: mb.box(r[0], r[1], 0, r[2], r[3], h, (0.56, 0.55, 0.52, 1)); mb.box(r[0], r[1], h, r[2], r[3], h + 0.18, (0.35, 0.35, 0.38, 1)); grid.add_rect(r, "b")
        for sy in (gy - gw - 0.5, gy + gw + 0.5):
            mb.box(e["x1"] - 1.2, sy - 0.5, 0, e["x1"] + 0.2, sy + 0.5, h + 1.6, (0.4, 0.4, 0.43, 1))
        mb.box(e["x1"] - 1.2, gy - gw - 0.5, h + 0.6, e["x1"] + 0.2, gy + gw + 0.5, h + 1.6, (0.4, 0.4, 0.43, 1))
        # guard tower in the corner
        mb.box(e["x0"] + 1, e["y1"] - 5, 0, e["x0"] + 4, e["y1"] - 2, 7.0, (0.5, 0.5, 0.53, 1)); mb.box(e["x0"] + 0.6, e["y1"] - 5.4, 7.0, e["x0"] + 4.4, e["y1"] - 1.6, 8.6, (0.3, 0.45, 0.5, 1))
        mb.box(e["x0"] + 0.3, e["y1"] - 5.7, 8.6, e["x0"] + 4.7, e["y1"] - 1.3, 8.9, (0.25, 0.25, 0.28, 1)); grid.add_rect((e["x0"] + 1, e["y1"] - 5, e["x0"] + 4, e["y1"] - 2), "b")
        for k in range(6):       # razor wire
            mb.box(e["x0"] + k * 4.4, e["y0"], h + 0.18, e["x0"] + k * 4.4 + 3.6, e["y0"] + 0.15, h + 0.5, (0.7, 0.7, 0.74, 1))
        for k in range(7): mb.box(e["x0"] + 0.1, e["y0"] + k * 4.2, h + 0.18, e["x0"] + 0.25, e["y0"] + k * 4.2 + 3.4, h + 0.5, (0.7, 0.7, 0.74, 1))
        # yard bits: bench + hoop
        mb.box(e["x0"] + 3, e["y0"] + 4, 0, e["x0"] + 6, e["y0"] + 4.5, 0.5, (0.45, 0.3, 0.18, 1)); mb.box(e["x0"] + 3, e["y0"] + 4, 0.5, e["x0"] + 3.2, e["y0"] + 4.5, 0.9, (0.3, 0.2, 0.12, 1))
        self.body = _put(app, mb, self.root)
        # gate doors (hinged at the posts, swing outward)
        self.doors = []
        for sgn in (-1, 1):
            d = MB("gate"); L = gw
            d.box(-0.12, 0 if sgn > 0 else -L, 0.1, 0.12, L if sgn > 0 else 0, 0.2, STEEL); d.box(-0.12, 0 if sgn > 0 else -L, 3.5, 0.12, L if sgn > 0 else 0, 3.6, STEEL)
            for k in range(1, 8):
                yy = (L * k / 8) * sgn; d.box(-0.06, yy - 0.04, 0.1, 0.06, yy + 0.04, 3.6, STEEL)
            nd = d.node(); nd.reparent_to(self.root); nd.set_pos(e["x1"] - 0.5, gy + sgn * gw, 0); fs_shaders.apply(nd, app, gloss=0.3, sheen=0.1)
            self.doors.append((nd, sgn))
        self.set_gate(0.0)
        for (txt, z, col, sz) in (("STATE CORRECTIONAL FACILITY", h + 1.0, (1, 0.9, 0.3, 1), 0.7),):
            tn = TextNode("sign"); tn.set_text(txt); tn.set_align(TextNode.A_center); tn.set_text_color(*col)
            if U.FONT: tn.set_font(U.FONT)
            for sx, hh in ((e["x1"] + 0.3, 90), (e["x1"] - 1.4, -90)):
                s = self.root.attach_new_node(tn); s.set_pos(sx, gy, z); s.set_h(hh); s.set_scale(sz); s.set_light_off()

    def set_gate(self, k):
        """k 0 = closed, 1 = fully open (doors swing outwards, +x)"""
        for nd, sgn in self.doors: nd.set_h(-sgn * 100 * k * -1 if False else sgn * 100 * k)

    def destroy(self): self.root.remove_node()


# ================================================================== interior
class Prison:
    def __init__(self, g):
        self.g = g; app = g.app; X, Y = PI; self.X, self.Y = X, Y
        from fs_world import Grid
        self.grid = Grid(cell=4.0); self.root = app.render.attach_new_node("prison-int"); self.seats = []; self.guards = []; self.inmates = []; self.tables = []
        self.build()
        self.bounds = (X + 0.5, Y + 0.5, X + W_ - 0.5, Y + H_ - 0.5)
        from es_wanted import FootCop
        for (x, y, h, kind) in ((7.5, 11.0, 270, "desk"), (13.2, 7.0, 270, "door"), (26.0, 15.5, 0, "walk")):
            c = FootCop(g, X + x, Y + y); c.p.h = h; c.p.sync(); c.home = (X + x, Y + y); c.kind = kind; c.walk = random.uniform(0, 6); self.guards.append(c)
        self.cell_inm = []
        self.spawn_inmates()

    # ---------------------------------------------------------------- geometry
    def rect(self, x0, y0, x1, y1, z0, z1, col, solid=True, top=True):
        X, Y = self.X, self.Y; self.mb.box(X + x0, Y + y0, z0, X + x1, Y + y1, z1, col, top=top)
        if solid: self.grid.add_rect((X + x0, Y + y0, X + x1, Y + y1), "b")

    def wall(self, x0, y0, x1, y1, h=4.0):
        self.rect(x0, y0, x1, y1, 0, 1.5, TEAL); self.rect(x0, y0, x1, y1, 1.5, h, CREAM, solid=False)

    def build(self):
        g = self.g; app = g.app; X, Y = self.X, self.Y; self.mb = MB("prison"); t = 0.4
        self.rect(-1, -1, W_ + 1, H_ + 1, -0.3, 0.0, FLOOR, solid=False)
        for i in range(0, int(W_), 4):               # floor tiles stripe
            for j in range(0, int(H_), 4):
                if (i // 4 + j // 4) % 2: self.mb.box(X + i, Y + j, 0.0, X + i + 4, Y + j + 4, 0.012, FLOOR2)
        self.wall(0, 0, W_, t); self.wall(0, H_ - t, W_, H_); self.wall(0, 0, t, H_); self.wall(W_ - t, 0, W_, H_)
        # entry hall (x 0..10) | wall with a doorway toward the corridor
        self.wall(10, 0, 10 + t, 8.0); self.wall(10, 14.0, 10 + t, 16.0)
        # lunchroom (x 14..W, y 0..14) | corridor wall at y=14.6 with 2 doorways
        self.wall(10, 14.6, 20, 15.0); self.wall(24, 14.6, 36, 15.0); self.wall(40, 14.6, W_, 15.0)
        self.wall(10 + t, 0, 13, 0 + t) if False else None
        # reception desk + exit door
        self.rect(5.5, 9.5, 9.5, 10.6, 0, 1.1, (0.4, 0.28, 0.18, 1)); self.rect(6.0, 9.7, 9.0, 10.4, 1.1, 1.14, (0.2, 0.2, 0.22, 1), solid=False)
        self.mb.box(X + 0.4, Y + 10.4, 0, X + 0.55, Y + 13.4, 2.8, (0.3, 0.45, 0.5, 1))                      # exit door (visual)
        self.mb.box(X + 0.4, Y + 10.4, 2.8, X + 0.7, Y + 13.4, 3.1, (0.9, 0.2, 0.2, 1))
        # lunchroom: 6 tables with benches + trays; serving counter
        self.tab_pos = [(19, 4), (19, 9), (28.5, 4), (28.5, 9), (38, 4), (38, 9)]
        for (cx, cy) in self.tab_pos:
            self.rect(cx - 2.5, cy - 0.55, cx + 2.5, cy + 0.55, 0.72, 0.78, (0.72, 0.62, 0.45, 1))
            for sx in (-2.2, 2.2):
                for sy in (-0.35, 0.35): self.mb.box(X + cx + sx - 0.05, Y + cy + sy - 0.05, 0, X + cx + sx + 0.05, Y + cy + sy + 0.05, 0.72, STEEL)
            self.grid.add_rect((X + cx - 2.5, Y + cy - 0.55, X + cx + 2.5, Y + cy + 0.55), "b")
            for sgn in (-1, 1):
                by = cy + sgn * 1.0; self.rect(cx - 2.5, by - 0.22, cx + 2.5, by + 0.22, 0.42, 0.48, (0.5, 0.35, 0.2, 1), solid=False)
                for off in (-1.7, -0.6, 0.6, 1.7):
                    self.seats.append({"x": X + cx + off, "y": Y + by, "h": 180.0 if sgn > 0 else 0.0, "busy": None, "tx": X + cx + off, "ty": Y + cy + sgn * 0.3})
                    ty = cy + sgn * 0.3; tx = cx + off
                    self.mb.box(X + tx - 0.22, Y + ty - 0.16, 0.78, X + tx + 0.22, Y + ty + 0.16, 0.81, (0.7, 0.72, 0.75, 1))
                    for k, col in enumerate(((0.35, 0.65, 0.25, 1), (0.6, 0.35, 0.18, 1), (0.9, 0.8, 0.3, 1))):
                        self.mb.box(X + tx - 0.19 + k * 0.13, Y + ty - 0.09, 0.81, X + tx - 0.08 + k * 0.13, Y + ty + 0.09, 0.86, col)
                    self.mb.box(X + tx + 0.14, Y + ty + 0.10, 0.81, X + tx + 0.2, Y + ty + 0.15, 0.9, (0.9, 0.9, 0.95, 1))
        self.rect(15, 12.4, 29, 13.6, 0, 1.05, (0.5, 0.52, 0.55, 1)); self.rect(15, 12.5, 29, 13.5, 1.05, 1.1, (0.8, 0.8, 0.84, 1), solid=False)
        for k in range(5): self.mb.box(X + 16 + k * 2.6, Y + 12.8, 1.1, X + 17.4 + k * 2.6, Y + 13.3, 1.2, [(0.6, 0.35, 0.18, 1), (0.9, 0.8, 0.3, 1), (0.35, 0.65, 0.25, 1), (0.75, 0.2, 0.2, 1), (0.85, 0.85, 0.8, 1)][k])
        # menu board
        self.mb.box(X + 22, Y + 13.9, 2.2, X + 28, Y + 14.0, 3.4, (0.1, 0.1, 0.12, 1))
        # cell block y 15.4..H : 6 cells along x 14..W
        for k in range(6):
            x0 = 14 + k * 5.0
            self.wall(x0, 17.0, x0 + 0.3, H_ - 0.4, 3.2)
            for b in range(0, 7): self.mb.box(X + x0 + 0.3 + b * 0.62, Y + 17.0, 0, X + x0 + 0.3 + b * 0.62 + 0.06, Y + 17.1, 3.0, STEEL)
            self.mb.box(X + x0 + 0.3, Y + 17.0, 2.95, X + x0 + 4.7, Y + 17.1, 3.05, STEEL)
            self.rect(x0 + 0.7, H_ - 2.6, x0 + 2.2, H_ - 0.7, 0.35, 0.55, (0.3, 0.38, 0.6, 1), solid=False); self.mb.box(X + x0 + 0.7, Y + H_ - 0.7, 0.5, X + x0 + 2.2, Y + H_ - 0.5, 0.9, (0.9, 0.9, 0.85, 1))
        self.wall(W_ - 0.3 - 0.1, 17.0, W_ - 0.3, H_ - 0.4, 3.2) if False else None
        self.body = _put(app, self.mb, self.root, 0.08, 0.1)
        # mess hall sign (3D text)
        for txt, x, y, z, hh, sz in (("LUNCHROOM", X + 16.5, Y + 13.85, 3.0, 180, 0.8), ("CELL BLOCK", X + 26, Y + 15.1, 3.4, 0, 0.8), ("VISITORS / EXIT", X + 0.9, Y + 11.9, 3.3, -90, 0.5), ("RECEPTION", X + 7.5, Y + 10.65, 2.2, 0, 0.45)):
            tn = TextNode("s"); tn.set_text(txt); tn.set_align(TextNode.A_center); tn.set_text_color(1, 0.92, 0.45, 1)
            if U.FONT: tn.set_font(U.FONT)
            s = self.root.attach_new_node(tn); s.set_pos(x, y, z); s.set_h(hh); s.set_scale(sz); s.set_light_off()

    def spawn_inmates(self):
        from fs_people import Person, recolor
        g = self.g; random.seed(7)
        seats = list(self.seats); random.shuffle(seats)
        def inmate(x, y, h):
            p = Person(g, "daniel" if random.random() < 0.5 else "ana", x, y, h, ped=True)
            m = p.model
            for n in [m.find("**/tank")] + list(m.find_all_matches("**/sleeve*")) + list(m.find_all_matches("**/tank.*")): 
                if not n.is_empty(): recolor(n, ORANGE)
            tr = m.find("**/trousers")
            if not tr.is_empty(): recolor(tr, ORANGE)
            for lg in (p.legL, p.legR):
                if not lg.is_empty(): recolor(lg, ORANGE, only=lambda b: b[0] + b[1] + b[2] < 2.3)
            return p
        for k, s in enumerate(seats[:9]):
            p = inmate(s["x"], s["y"], s["h"]); s["busy"] = p; self.sit_pose(p); self.inmates.append({"p": p, "seat": s, "t": random.uniform(0, 5), "say": random.uniform(4, 12)})
        for (x, y) in ((24, 16.0), (33, 16.0), (17, 15.9)):
            p = inmate(self.X + x, self.Y + y, random.uniform(0, 360)); self.inmates.append({"p": p, "seat": None, "t": random.uniform(0, 5), "say": random.uniform(5, 12), "dir": random.choice((-1, 1)), "ax": self.X + x})
        # server behind the counter
        p = inmate(self.X + 22, self.Y + 13.0, 0.0); self.inmates.append({"p": p, "seat": None, "t": 0, "say": 8, "server": True})

    @staticmethod
    def sit_pose(p, on=True):
        p.anim_lock = on
        if on:
            p.model.set_z(-0.43); p.legL.set_p(-88); p.legR.set_p(-88); p.set_arms((-25, 4), (-25, 4), (-70, 0), (-70, 0))
        else:
            p.model.set_z(0); p.legL.set_p(0); p.legR.set_p(0); p.set_arms((0, 3), (0, 3), (-8, 0), (-8, 0))

    # ---------------------------------------------------------------- per frame
    def update(self, dt):
        g = self.g; me = g.me()
        for gd in self.guards:
            p = gd.p
            if g.heat > 0:                                  # wanted: guards chase and tackle
                gd.update(dt, me.x, me.y, False, 0.0)
                if math.hypot(gd.x - me.x, gd.y - me.y) < 1.4 and getattr(g, "_tackle", 0) <= 0:
                    g._tackle = 1.0; self.tackle(gd)
                continue
            if R.busy(g, p) or getattr(p, "anim_lock", False): p.sync(); continue
            if gd.kind == "walk":
                gd.walk += dt * 0.35; tx = self.X + 26 + math.sin(gd.walk) * 9.0; d = tx - p.x
                p.x += max(-1, min(1, d)) * 1.2 * dt; p.h = -90 if d > 0 else 90; p.walk_anim(dt, 1.2); p.sync()
            else:
                d = math.hypot(me.x - p.x, me.y - p.y)
                if d < 6: p.h += (((math.degrees(math.atan2(-(me.x - p.x), me.y - p.y)) - p.h + 180) % 360) - 180) * min(1, dt * 3)
                p.walk_anim(dt, 0.0); p.sync()
        for it in self.inmates:
            p = it["p"]; it["say"] -= dt
            if it["seat"] is not None:
                if it["seat"]["busy"] is not p: pass
                if not R.busy(g, p):
                    p.model.set_h(180 + 12 * math.sin(g.time * 0.5 + it["t"]))
            elif it.get("server"): p.walk_anim(dt, 0.0)
            else:
                if not R.busy(g, p):
                    tx = it["ax"] + 4 * math.sin(g.time * 0.25 + it["t"]); d = tx - p.x
                    p.x += max(-1, min(1, d)) * 0.9 * dt; p.h = -90 if d > 0 else 90; p.walk_anim(dt, 0.9)
            p.sync()
            if it["say"] <= 0:
                it["say"] = random.uniform(9, 18)
                if math.hypot(p.x - me.x, p.y - me.y) < 12:
                    R.say(g, p, random.choice(("Mystery meat again.", "Is it Taco Tuesday?", "Pass the jelly.", "Don't tell the warden.", "I swear that was a carrot.", "Anyone want my pudding?", "Quiet day...", "Lights out at nine.")), 3.0, size=0.12)

    def tackle(self, gd):
        g = self.g; me = g.me()
        R.say(g, gd.p, "Got you!", 1.6, style="warn"); me.knock_down(me.x - gd.x, me.y - gd.y, 3.0)
        g.app.task_mgr.do_method_later(0.9, lambda t: g.busted(), "prison-bust")

    def nearest_seat(self, me, r=1.5):
        best = None
        for s in self.seats:
            if s["busy"] is not None and s["busy"] is not me: continue
            d = math.hypot(s["x"] - me.x, s["y"] - me.y)
            if d < r and (best is None or d < best[0]): best = (d, s)
        return best[1] if best else None

    def destroy(self):
        for gd in self.guards: gd.destroy()
        for it in self.inmates: it["p"].destroy()
        self.root.remove_node()
