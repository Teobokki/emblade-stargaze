import re, glob
# 1) taxi app name everywhere
for f in glob.glob("*.py"):
    if f.startswith("tools_"): continue
    s = open(f, encoding="utf-8").read(); o = s
    s = s.replace("CITY CAB", "KIMS CABBIES").replace("JP Taxi", "KIMS CABBIES").replace("EX IX G9", "EX IX G7")
    if s != o: open(f, "w", encoding="utf-8", newline="\n").write(s); print("edited", f)
g = open("fs_game.py", encoding="utf-8").read()
a = g.index("    def phone_screen(self, which):")
b = g.index("    # ================================================================ CAMERA app")
new = '''    def phone_screen(self, which):
        """EX IX G7 phone (pebble body, thin side bezels, big top / bottom bezels, oval home button + back / menu softkeys).
        Anchored bottom-right in aspect2d (scales with window height)."""
        if self.phone: self.phone.destroy()
        acc = self.accent(); who = "ana"
        T = lambda n: Filename.from_os_specific(os.path.join(self.app.BASE, "assets", "tex", n)).get_fullpath()
        PH = 1.30; k = PH / 1320.0; PW = 585 * k                 # phone art is 585x1320 px, screen at (43,150) 479x1000
        sx0, sy1 = (43 - 292.5) * k, (660 - 150) * k; sw, sh = 479 * k, 1000 * k
        cx = sx0 + sw / 2; top = sy1
        drv = self.pcar is not None
        root = DirectFrame(parent=self.app.a2dBottomRight, frameColor=(0, 0, 0, 0), pos=((-0.86 if drv else -0.06) - PW / 2, 0, PH / 2 + 0.04))
        root.set_bin("gui-popup", 60); self.phone = root; root.which = which; root.driving = drv
        img = OnscreenImage(parent=root, image=T("phone_ana.png"), scale=(PW / 2, 1, PH / 2)); img.set_transparency(TransparencyAttrib.M_alpha)
        W = lambda t, y, sc, fg=(1, 1, 1, 1), font=None, wrap=None: U.text(root, t, (cx, top - y), sc, fg=fg, font=font or U.FONT_PLAIN, wrap=wrap)
        items = []
        hb = lambda px, py, w, h, fn: DirectButton(parent=root, frameColor=(0, 0, 0, 0), frameSize=(-w * k / 2, w * k / 2, -h * k / 2, h * k / 2), pos=((px - 292.5) * k, 0, (660 - py) * k),
                                                  relief=DGG.FLAT, command=fn, pressEffect=0)
        hb(292.5, 1235, 130, 90, lambda: self.phone_screen("home") if which != "home" else self.toggle_phone())      # oval home button
        hb(118, 1235, 90, 80, lambda: self.phone_screen("home") if which != "home" else self.toggle_phone())          # BACK softkey
        hb(467, 1235, 90, 80, lambda: self.phone_screen("home"))                                                      # MENU softkey
        if which == "boot":          # boot / lock screen: the EX IX G7 logo, then the home screen
            DirectFrame(parent=root, frameColor=(0.02, 0.03, 0.08, 1), frameSize=(sx0, sx0 + sw, top - sh, top))
            W("EX IX G7", 0.40, 0.11, fg=(0.85, 0.92, 1, 1), font=U.FONT)
            W("HYPERION DIGITAL", 0.52, 0.03, fg=(0.5, 0.65, 0.95, 1))
            W(time.strftime("%H:%M"), 0.14, 0.07)
            W("slide to unlock...", 0.82, 0.026, fg=(0.7, 0.75, 0.9, 1))
            self.app.task_mgr.do_method_later(0.9, lambda t, r=root: (self.phone_screen("home") if self.phone is r else None, None)[1], "phone-boot")
            self.phone.items = [("UNLOCK", lambda: self.phone_screen("home"))]; self.phone.sel = 0
            self.refresh_buttons(); return
        # 2012-style status bar: signal, carrier, battery, clock
        DirectFrame(parent=root, frameColor=(0, 0, 0, 0.55), frameSize=(sx0, sx0 + sw, top - 0.05, top))
        for n in range(4): DirectFrame(parent=root, frameColor=(0.8, 0.9, 1, 1), frameSize=(0, 0.007, 0, 0.006 + n * 0.004), pos=(sx0 + 0.015 + n * 0.011, 0, top - 0.043))
        W("EX-NET", 0.025, 0.02, fg=(0.8, 0.9, 1, 1)); U.text(root, time.strftime("%H:%M"), (sx0 + sw - 0.045, top - 0.034), 0.026, fg=(1, 1, 1, 1), font=U.FONT_PLAIN)
        DirectFrame(parent=root, frameColor=(0.4, 1, 0.5, 1), frameSize=(0, 0.024, 0, 0.012), pos=(sx0 + sw - 0.025, 0, top - 0.04))
        W("EX IX G7  -  Hi, %s" % NAMES[who], 0.075, 0.024, fg=acc)
        def btn(lbl, fn, y, w=0.2):
            U.button(root, lbl, (cx, top - y), fn, w=w, h=0.042, scale=0.032, edge=acc); items.append((lbl, fn))
        if which == "home":
            import fs_misto
            apps = [("phone_icon_contacts.png", "Contacts", lambda: self.phone_screen("contacts")), ("phone_icon_taxi.png", "KIMS CABBIES", lambda: self.phone_screen("taxi")),
                    ("phone_icon_camera.png", "Camera", self.open_camera), ("ix_icon_misto2.png", "MISTO 2", lambda: fs_misto.open_app(self)),
                    ("phone_icon_map.png", "Maps", lambda: (self.toggle_phone(), self.toggle_map())), ("phone_icon_sos.png", "Emergency", self.call_emergency)]
            if hasattr(self, "online_app"): apps.append(("ix_icon_online.png", "Online", self.online_app))
            if getattr(self, "events", None) is not None: apps.append(("ix_icon_festival.png", "Festival", lambda: self.phone_screen("festival")))
            for n, (ic, lbl, fn) in enumerate(apps):
                x = cx + ((n % 4) - 1.5) * 0.113; yo = (n // 4) * 0.16
                b = DirectButton(parent=root, image=T(ic), image_scale=0.043, relief=None, pos=(x, 0, top - 0.20 - yo), command=fn)
                b.set_transparency(TransparencyAttrib.M_alpha)
                U.text(root, lbl, (x, top - 0.275 - yo), 0.019 if len(lbl) > 8 else 0.022, font=U.FONT_PLAIN); items.append((lbl, fn))
        elif which == "festival" and getattr(self, "events", None) is not None:
            self.events.page(root, cx, top, btn, W)
            btn("BACK", lambda: self.phone_screen("home"), 0.86)
        elif which == "contacts":
            W("CONTACTS", 0.15, 0.045, fg=acc, font=U.FONT)
            btn("Emergency Services  911", self.call_emergency, 0.27, w=0.30)
            btn("Paramedics (ambulance)", self.call_emergency, 0.37, w=0.30)
            btn("KIMS CABBIES", lambda: self.phone_screen("taxi"), 0.47, w=0.30)
            btn("BACK", lambda: self.phone_screen("home"), 0.80)
        elif which == "taxi":
            W("KIMS CABBIES", 0.15, 0.05, fg=(1.0, 0.8, 0.15, 1), font=U.FONT)
            if self.taxi:
                st = "Driver arriving" if not self.taxi_ai_arrived() else "Your taxi is here - press F"
                W(st, 0.28, 0.03, wrap=14)
                btn("CANCEL TAXI", self.cancel_taxi, 0.45)
            else:
                W("Base fare $500 + distance", 0.28, 0.028)
                btn("REQUEST TAXI", self.request_taxi, 0.45)
            btn("BACK", lambda: self.phone_screen("home"), 0.80)
        self.phone.items = items or [("HOME", lambda: self.phone_screen("home"))]; self.phone.sel = 0
        self.refresh_buttons()

'''
g = g[:a] + new + g[b:]
g = g.replace('        self.phone_screen("home"); self.app.sfx("click", 0.6)', '        self.phone_screen("boot"); self.app.sfx("click", 0.6)')
# selfie prop: the EX IX G7 back (logo) on the back face
g = g.replace('        n = b.node(); n.reparent_to(hand); n.set_pos(0, 0, -0.045); ca["prop"] = n',
'''        n = b.node(); n.reparent_to(hand); n.set_pos(0, 0, -0.045); ca["prop"] = n
        try:
            cm = CardMaker("g7back"); cm.set_frame(-0.036, 0.036, -0.075, 0.075); bk = n.attach_new_node(cm.generate()); bk.set_pos(0, -0.0066, 0); bk.set_h(180)
            bk.set_texture(Texture_load(self.app, "phone_back.png")); bk.set_transparency(TransparencyAttrib.M_alpha); bk.set_light_off(); bk.set_two_sided(True)
        except Exception as e: self.app.log_error(e)''')
if "def Texture_load" not in g:
    g = g.replace("\nclass Game", '''
def Texture_load(app, name):
    return app.loader.load_texture(Filename.from_os_specific(os.path.join(app.BASE, "assets", "tex", name)))


class Game''', 1)
open("fs_game.py", "w", encoding="utf-8", newline="\n").write(g)
