def rd(f): return open(f, encoding="utf-8").read()
def wr(f, s): open(f, "w", encoding="utf-8", newline="\n").write(s)
def rep(s, a, b, cnt=1):
    if a not in s: print("MISSING:", a[:90]); return s
    return s.replace(a, b, cnt)

c = rd("fs_creator.py")
c = rep(c, '''    saved = (p.who, p.outfit)
    p.who = "daniel" if male else "ana"''', '''    saved = (p.who, p.outfit); ped0 = p.ped; p.ped = False
    p.who = "daniel" if male else "ana"''')
c = rep(c, '''    finally: p.who = "ana"; p.outfit = "custom"''', '''    finally: p.who = "ana"; p.outfit = "custom"; p.ped = ped0''')
wr("fs_creator.py", c)

e = rd("emblade_stargaze.py")
# gamepad: route through the game (prank menu nav, weapon wheel on d-pad down, character wheel on left shoulder = U)
e = rep(e, '''                for b, k in (("gp-face_a", "f"), ("gp-face_b", "h"), ("gp-face_y", "c"), ("gp-back", "r"), ("gp-start", "e"),
                             ("gp-face_x", "v"), ("gp-lshoulder", "q"), ("gp-dpad_up", "t")):
                    self.accept(b, lambda k=k: messenger.send(k))''', '''                for b, k in (("gp-face_a", "f"), ("gp-face_b", "h"), ("gp-face_y", "c"), ("gp-back", "r"), ("gp-start", "e"),
                             ("gp-face_x", "v"), ("gp-lshoulder", "u"), ("gp-dpad_up", "t"), ("gp-dpad_down", "gp-weapons")):
                    self.accept(b, lambda k=k, b=b: self._pad_evt(k, b))''')
e = rep(e, '''    def _poll_pad(self):''', '''    def _pad_evt(self, k, name):
        g = self.game
        if g is not None and getattr(g, "menu_nav", None) is not None:
            g.menu_nav(name); return
        if k == "gp-weapons":
            if g is not None: g.arsenal.pad_toggle()
            return
        messenger.send(k)

    def _poll_pad(self):''')
# pause menu
e = rep(e, '''("RESET CAR DAMAGE", lambda: (self.hide_pause(), g.repair_car())),
                 ("SETTINGS", lambda: self.open_settings(None)), ("CONTROLS", self.show_controls), ("PROFILE", self.show_profile),
                 ("SAVE & QUIT TO TITLE", self.quit_to_title), ("QUIT GAME", self.userExit))''', '''("RESET CAR DAMAGE", lambda: (self.hide_pause(), g.repair_car())),
                 ("CHARACTER SELECTOR", lambda: (self.hide_pause(), g.open_wheel())),
                 ("STARGAZE STORY MODE", lambda: (self.hide_pause(), g.switch_mode("story"))),
                 ("STARGAZE ONLINE EX", lambda: (self.hide_pause(), g.switch_mode("online"))),
                 ("WALK INTO PRISON", lambda: (self.hide_pause(), g.enter_prison())),
                 ("SETTINGS", lambda: self.open_settings(None)), ("CONTROLS", self.show_controls), ("PROFILE", self.show_profile),
                 ("SAVE & QUIT TO TITLE", self.quit_to_title), ("QUIT GAME", self.userExit))''')
e = rep(e, '''("STARGAZE ONLINE", lambda: (self.hide_pause(), g.online.open()))''', '''("ONLINE: PLAYERS / JOIN CODE", lambda: (self.hide_pause(), g.online.open()))''')
e = rep(e, '''        step = 0.078 if m is None else 0.085''', '''        step = 0.058 if m is None else 0.085''')
e = rep(e, '''            U.button(o, lab, (0, top - i * step), c, w=0.33, h=0.034, scale=0.032,
                     edge=(0.95, 0.35, 0.62, 1) if lab == "STARGAZE ONLINE" else''', '''            U.button(o, lab, (0, top - i * step), c, w=0.33, h=0.026, scale=0.027,
                     edge=(0.2, 1.0, 0.45, 1) if lab in ("STARGAZE ONLINE EX", "CHARACTER SELECTOR") else (1.0, 0.5, 0.3, 1) if lab == "WALK INTO PRISON" else (0.95, 0.35, 0.62, 1) if lab.startswith(("ONLINE", "STARGAZE STORY")) else''')
# main menu: two modes
e = rep(e, '''        items = [("CONTINUE" if has else "PLAY", lambda: self.start_game(None), U.PINK),''', '''        items = [("CONTINUE" if has else "PLAY", lambda: self.start_game(None), U.PINK),
                 ("STARGAZE STORY MODE", lambda: self.start_mode("story"), U.PINK),
                 ("STARGAZE ONLINE EX", lambda: self.start_mode("online"), (0.2, 1.0, 0.45, 1)),''')
e = rep(e, '''            U.button(s, t, (x, 0.32 - i * 0.12), c, w=0.33, h=0.045, edge=col, scale=0.04)''', '''            U.button(s, t, (x, 0.34 - i * 0.105), c, w=0.33, h=0.04, edge=col, scale=0.036)''')
e = rep(e, '''    def start_game(self, start):''', '''    def start_mode(self, mode):
        """main menu: STARGAZE STORY MODE (LEVSKI) or STARGAZE ONLINE EX (your own character)"""
        self._force_mode = mode; self.start_game(None)

    def start_game(self, start):''')
e = rep(e, "hold Tab for the weapon wheel", "TAB opens the weapon wheel (W closes it), U opens the character wheel")
wr("emblade_stargaze.py", e)
print("ok")
