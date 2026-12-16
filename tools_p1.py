import re
def rd(f): return open(f, encoding="utf-8").read()
def wr(f, s): open(f, "w", encoding="utf-8", newline="\n").write(s)
def rep(s, a, b, cnt=1, must=True):
    if a not in s:
        if must: print("MISSING:", a[:80]); 
        return s
    return s.replace(a, b, cnt)

# ------------------------------------------------------------------ fs_game
g = rd("fs_game.py")
a = g.index("    def add_heat(self, n, why=\"\"):"); b = g.index("    def make_cop(self, c):")
g = g[:a] + '''    def add_heat(self, n, why=""):
        if n <= 0 or getattr(self, "passive", False): return
        old = self.heat; self.heat = min(7, self.heat + n); self.escape_t = 0.0
        if self.heat > old:
            self.app.sfx("heat", 0.6)
            if why: self.toast(why)
            if self.heat >= 2:          # STARGAZE NEWS covers your police chases (IX NAVI browser)
                if self.news and self.news[-1][0] == "wanted" and time.time() - self.news[-1][2] < 300: self.news[-1] = ("wanted", self.heat, self.news[-1][2])
                else: self.news.append(("wanted", self.heat, time.time()))

''' + g[b:]
g = rep(g, '''            if c.kind == "police": self.add_heat(2, "Stole a police car!")
            elif any(math.hypot(pc.x - c.x, pc.y - c.y) < 60 for pc in self.police): self.add_heat(1, "Carjacking witnessed!")''',
'''            import es_wanted
            es_wanted.crime(self, "steal_cop" if c.kind == "police" else "carjack")''')
g = rep(g, '''                        self.add_heat(1, "Hit a police car!"); self.make_cop(c)''', '''                        import es_wanted; es_wanted.crime(self, "hit_cop_car", cd=3.0); self.make_cop(c)''')
g = rep(g, '''                        if any(math.hypot(pc.x - p.x, pc.y - p.y) < 50 for pc in self.police): self.add_heat(1, "Hit a pedestrian!")''',
'''                        import es_wanted; es_wanted.crime(self, "hit_ped", cd=2.5)''')
g = rep(g, '''            if other is not None and isinstance(getattr(other, "ai", None), TrafficAI) and imp > 6:''',
'''            if other is not None and imp > 11 and getattr(other, "kind", "") != "police":
                import es_wanted; es_wanted.crime(self, "crash", cd=10.0)
            if other is not None and isinstance(getattr(other, "ai", None), TrafficAI) and imp > 6:''')
g = rep(g, '''        for c in self.police: dot(c.x, c.y, (0.3, 0.45, 1.0, 1) if int(self.time * 4) % 2 else (1, 0.2, 0.2, 1))''',
'''        for c in self.police: dot(c.x, c.y, (0.3, 0.45, 1.0, 1) if int(self.time * 4) % 2 else (1, 0.2, 0.2, 1))
        import es_wanted; es_wanted.minimap_dots(self, dot)''')
g = rep(g, "        try: self.app.write_save(d)", "        try:\n            import es_game; d.update(es_game.save_extra(self)); self.app.write_save(d)")
g = rep(g, 'self.switch_char, w=0.21, h=0.15, scale=0.03, hint="Q", edge=self.accent())', 'self.open_wheel, w=0.21, h=0.15, scale=0.03, hint="U", edge=self.accent())')
g = rep(g, 'U.button(br, "WEAPONS", (col1, rows[3]), lambda: self.arsenal.toggle_wheel(), hint="Tab"', 'U.button(br, "WEAPONS", (col1, rows[3]), lambda: self.arsenal.open_wheel(), hint="TAB"')
g = rep(g, 'self.death_screen("BUSTED", "Fine $%s  -  released at home" % format(fine, ","))', 'self.death_screen("CAPITULATED", "Arrested  -  fine $%s  -  released at home" % format(fine, ","))')
g = rep(g, '''        self.me().x, self.me().y = hx, hy; self.buddy().x, self.buddy().y = hx + 1.5, hy; self.cam_pos = None
        for c in list(self.police): self.remove_car(c)''', '''        self.me().x, self.me().y = hx, hy; self.buddy().x, self.buddy().y = hx + 1.5, hy; self.cam_pos = None
        for c in list(self.police): self.remove_car(c)
        self.me().sync()''')
g = g.rstrip("\n") + "\n\n\nimport es_game\nes_game.install(Game)\n"
wr("fs_game.py", g)

# ------------------------------------------------------------------ fs_weapons
w = rd("fs_weapons.py")
w = rep(w, '''WEAPONS = [
''', '''WEAPONS = [
    dict(id="chopstick", name="SAMURAI CHOPSTICK", kind="melee", rng=2.4, cd=0.45, power=1.0, ammo=None, snd="swing", icon="STICK"),
''')
w = rep(w, '''    if wid == "bat":''', '''    if wid == "chopstick":
        teal = (0.05, 0.72, 0.7, 1); dk = (0.02, 0.45, 0.45, 1)
        mb.box(-0.011, -0.011, 0.0, 0.011, 0.011, 0.12, teal); mb.box(-0.0085, -0.0085, 0.12, 0.0085, 0.0085, 0.2, teal); mb.box(-0.006, -0.006, 0.2, 0.006, 0.006, 0.26, dk)
        mb.box(-0.0125, -0.0125, 0.02, 0.0125, 0.0125, 0.045, (0.95, 0.85, 0.3, 1))
    elif wid == "bat":''')
w = rep(w, 'self.cur = "fists"          # always start unarmed; nothing is held until picked from the weapon wheel', 'self.cur = "chopstick"      # SAMURAI CHOPSTICK is the default weapon: always equipped and in hand at the start')
w = rep(w, '''                       ("tab", self.open_wheel), ("tab-up", self.close_wheel)):''', '''                       ("tab", self.open_wheel), ("w", self.key_w)):''')
a = w.index("    def open_wheel(self):"); b = w.index("    def set_aim(self, on):")
w = w[:a] + '''    def rehold(self):
        self._held_id = None; self.held_for = None
        if self.held is not None: self.held.remove_node(); self.held = None
        self.refresh_held()

    def open_wheel(self):
        """TAB / the on-screen TAB button / gamepad: the weapon wheel stays open until W (key, on-screen W button or gamepad) closes it"""
        g = self.g
        if self.wheel or g.blocked() or g.phone or g.ride or getattr(g, "passive", False) and False: return
        a = self.app; o = self.wheel = DirectFrame(parent=a.aspect2d, frameColor=(0, 0, 0, 0), frameSize=(-0.95, 0.95, -0.95, 0.95), state=DGG.NORMAL); o.set_bin("gui-popup", 41)
        edge = (0.2, 1.0, 0.45, 1) if getattr(g, "mode", "story") == "online" else U.PINK
        U.panel(o, -0.85, 0.85, -0.85, 0.85, col=(0.02, 0.05, 0.04, 0.9) if edge[0] < 0.5 else U.PANEL, edge=edge)
        U.text(o, "WEAPONS", (0, 0.03), 0.06, fg=edge); U.text(o, "click a weapon  -  stays open until you press W", (0, -0.04), 0.026, font=U.FONT_PLAIN)
        n = len(WEAPONS); self.wheel_btns = {}
        for k, w in enumerate(WEAPONS):
            ang = math.pi / 2 - k * 2 * math.pi / n; x, y = math.cos(ang) * 0.5, math.sin(ang) * 0.5
            am = self.ammo[w["id"]]
            b = U.button(o, w["icon"], (x, y), self.pick, w=0.12, h=0.1, scale=0.05 if len(w["icon"]) < 5 else 0.036, extra=[w["id"]], edge=U.CYAN if w["id"] == self.cur else edge, font=a.jpfont)
            self.wheel_btns[w["id"]] = b
            U.text(o, w["name"] + ("" if am is None else "  %d" % am), (x, y - 0.14), 0.026, font=U.FONT_PLAIN)
        U.button(o, "W", (0.68, -0.68), self.close_wheel, w=0.1, h=0.1, scale=0.1, edge=edge, hint="CLOSE")
        U.text(o, "W  = close the weapon wheel", (0.62, -0.82), 0.026, font=U.FONT_PLAIN)
        g.time_scale = 0.25; self.wheel_sel = None; g.btn_state = None; g.refresh_buttons()

    def key_w(self):
        """W while the weapon wheel is open closes it and nothing else (the keypress is consumed: no step forward)"""
        if not self.wheel: return
        self.g.eat_w = True; self.close_wheel(force=True)

    def pad_toggle(self):
        if self.wheel: self.close_wheel(force=True)
        else: self.open_wheel()

    def pick(self, wid):
        self.equip(wid)
        for k, b in getattr(self, "wheel_btns", {}).items():
            try: b.set_color_scale(1, 1, 1, 1); b["frameColor"] = ((0.2, 0.9, 0.9, 1),) * 4 if False else b["frameColor"]
            except Exception: pass
        try:
            self.close_wheel(force=True, keep=True)
        except Exception: pass

    def close_wheel(self, force=False, keep=False):
        if not self.wheel: return
        if keep:           # selection keeps the wheel open: just redraw it with the new choice highlighted
            self.wheel.destroy(); self.wheel = None; self.open_wheel(); return
        self.wheel.destroy(); self.wheel = None; self.g.time_scale = 1.0; self.g.btn_state = None; self.g.refresh_buttons()

    def toggle_wheel(self):
        self.pad_toggle()

''' + w[b:]
w = rep(w, '''    def set_aim(self, on):
        self.aiming = bool(on) and self.g.pcar is None and self.g.ride is None''', '''    def set_aim(self, on):
        if self.cur == "chopstick":
            if on: self.g.chop_smack()
            return
        self.aiming = bool(on) and self.g.pcar is None and self.g.ride is None''')
w = rep(w, '''        me = g.me()
        if me.knock > 0: return
        w = W[self.cur]''', '''        me = g.me()
        if me.knock > 0: return
        w = W[self.cur]
        if self.cur == "chopstick":
            g.chop_poke(); return
        if getattr(g, "passive", False): g.toast("Passive mode: weapons holstered", 1.2); return''')
w = rep(w, '''            if any(math.hypot(c.x - me.x, c.y - me.y) < 80 for c in g.cars if c.kind == "police") and g.heat < 2:
                g.add_heat(1, "Shots fired near the police!")''', '''            import es_wanted; es_wanted.crime(g, "gunfire", cd=8.0)''')
w = rep(w, '''            if any(math.hypot(c.x - me.x, c.y - me.y) < 70 for c in g.cars if c.kind == "police"): g.add_heat(1, "Assault witnessed by police!")''', '''            import es_wanted; es_wanted.crime(g, "assault", cd=3.0)''')
w = rep(w, '''            if obj.kind == "police": g.add_heat(1, "Attacked a police car!"); g.make_cop(obj)''', '''            if obj.kind == "police": import es_wanted; es_wanted.crime(g, "attack_cop_car", cd=3.0); g.make_cop(obj)''')
w = rep(w, '''        for c in g.cars_near(ox, oy, rng + 3):
            for cx, cy, rr, _ in c.circles():''', '''        import es_pranks
        for cop in es_pranks.targets(g):
            t = test(cop.x, cop.y, 0.5)
            if t is not None and (best is None or t < best[0]): best = (t, "cop", cop)
        for c in g.cars_near(ox, oy, rng + 3):
            for cx, cy, rr, _ in c.circles():''')
w = rep(w, '''        elif kind == "car":
            obj.wake()''', '''        elif kind == "cop":
            import es_wanted, es_pranks
            obj.p.knock_down(dx, dy, power * 0.5); es_wanted.crime(g, "assault_cop" if melee else "shoot_cop", cd=2.0); es_pranks.adopt(g, obj); self.app.sfx("hit", 0.7)
        elif kind == "car":
            obj.wake()''')
w = rep(w, '''    def unequip(self):
        self.cur = "fists"; self.refresh_held()''', '''    def unequip(self):
        self.cur = "chopstick"; self.refresh_held()''')
w = rep(w, '''for ev in ("mouse1", "mouse3", "mouse3-up", "wheel_up", "wheel_down", "tab", "tab-up"): self.app.ignore(ev)''', '''for ev in ("mouse1", "mouse3", "mouse3-up", "wheel_up", "wheel_down", "tab", "w"): self.app.ignore(ev)''')
wr("fs_weapons.py", w)

# ------------------------------------------------------------------ fs_online / fs_avatar
o = rd("fs_online.py")
o = rep(o, '''        g = self.g; me = g.me()
        if on and not self.guest:
            from fs_game import NAMES''', '''        g = self.g; me = g.me()
        if getattr(g, "mode", "story") == "online" and getattr(g, "online_char", None):     # ONLINE EX: you join as your own created character
            if on and not self.guest:
                from fs_game import NAMES
                self._real = (g.active, NAMES[g.active]); self.guest = True; g.guest = True
                b = g.buddy(); b.np.hide(); b.guest_hidden = True
            elif not on and self.guest:
                self.guest = False; g.guest = False
                b = g.buddy(); b.np.show(); b.guest_hidden = False
            return
        if on and not self.guest:
            from fs_game import NAMES''')
o = rep(o, '''        if who in ("ana", "daniel"):
            from fs_people import Person
            self.p = Person(game, who, 0, 0, 0, ped=True)''', '''        if isinstance(cfg, dict) and isinstance(cfg.get("spec"), dict):
            from fs_people import Person
            import fs_creator
            self.p = Person(game, "ana", 0, 0, 0, ped=True); fs_creator.apply(self.p, cfg["spec"])
        elif who in ("ana", "daniel"):
            from fs_people import Person
            self.p = Person(game, who, 0, 0, 0, ped=True)''')
wr("fs_online.py", o)
a = rd("fs_avatar.py")
a = rep(a, '''    if "number" in cfg:''', '''    if isinstance(cfg.get("spec"), dict):
        import fs_creator; out["spec"] = fs_creator.clean(cfg["spec"])
    if "number" in cfg:''')
wr("fs_avatar.py", a)
print("done")
