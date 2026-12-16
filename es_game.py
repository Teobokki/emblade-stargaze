"""EMBLADE STARGAZE: game-level systems bolted onto fs_game.Game - persistent wheels (U / TAB / W), modes (STARGAZE STORY MODE /
STARGAZE ONLINE EX), character creator hand-off + prison walk-out, WALK INTO PRISON, wanted-system hooks and extra HUD buttons."""
import math, random, os
from panda3d.core import TextNode
from direct.gui.DirectGui import DirectFrame, DirectButton, DirectScrolledFrame, DGG
import fs_data as D
import fs_ui as U
import es_wanted, es_pranks, es_react as R, fs_creator as C

GREEN = (0.2, 1.0, 0.45, 1); PINK = (1.0, 0.55, 0.85, 1)
MOVE_KEYS = ("w", "a", "s", "d", "arrow_up", "arrow_down", "arrow_left", "arrow_right", "v_up", "v_down", "v_left", "v_right", "shift", "v_nitro", "space", "v_hand")


def _names():
    import fs_game
    return fs_game.NAMES


# ================================================================== install
def install(Game):
    o_init = Game.__init__; o_down = Game.down; o_blocked = Game.blocked; o_step = Game.step; o_bind = Game.bind_keys; o_unbind = Game.unbind
    o_ref = Game.refresh_buttons; o_hud = Game.update_hud; o_kf = Game.key_f; o_ke = Game.key_e; o_busted = Game.busted; o_ko = Game.knocked_out
    o_up = Game.key_up; o_ent = Game.key_enter; o_destroy = Game.destroy; o_cam = Game.update_camera

    def init(self, app, save, start=None):
        self.mode = "story"; self.online_char = None; self.prison = None; self.creator = None; self.passive = False; self.wheel = None; self.wheel_kind = None
        self.eat_w = False; self.script = None; self.ext = None; self.menu_nav = None; self.prison_menu = None; self.wheel_resume = False; self._es_btn_root = None
        sd = save or {}
        self.mode = getattr(app, "_force_mode", None) or sd.get("mode", "story")
        if sd.get("online_char"): self.online_char = C.clean(sd["online_char"])
        app._force_mode = None
        o_init(self, app, save, start)
        self.mode_lbl = U.text(app.a2dTopCenter, "", (0, -0.06), 0.034, fg=GREEN, font=U.FONT)
        if self.mode == "online" and self.online_char:
            self.enter_online_look()
        elif self.mode == "online":
            self.mode = "online"; self.intro_t = 0.0
            app.do_method_later(0.8, lambda t: self.start_creator(first=True), "es-first-create")
        self.arsenal.cur = "chopstick"; self.arsenal.rehold()
    Game.__init__ = init

    # ---- input plumbing
    def down(self, *keys):
        if self.wheel is not None or self.wheel_kind or getattr(self.arsenal, "wheel", None) or self.prison_menu or self.script:
            return False
        if self.eat_w and "w" in keys:
            if not o_down(self, "w"): self.eat_w = False
            return False
        return o_down(self, *keys)
    Game.down = down

    def blocked(self):
        return (o_blocked(self) or self.wheel is not None or bool(getattr(self.arsenal, "wheel", None)) or self.prison_menu is not None or self.creator is not None
                or self.script is not None)
    Game.blocked = blocked

    def bind_keys(self):
        o_bind(self); a = self.app
        a.accept("u", self.key_u); a.accept("arrow_down", self.menu_key_down)
    Game.bind_keys = bind_keys

    def unbind(self):
        o_unbind(self); self.app.ignore("u"); self.app.ignore("arrow_down")
    Game.unbind = unbind

    def key_u(self):
        if self.creator is not None or self.paused or self.camapp: return
        if self.wheel is not None: self.close_wheel()
        else: self.open_wheel()
    Game.key_u = key_u

    def menu_key_down(self):
        if self.prison_menu: self.prison_menu_move(1)
    Game.menu_key_down = menu_key_down

    def key_up(self):
        if self.prison_menu: self.prison_menu_move(-1); return
        o_up(self)
    Game.key_up = key_up

    def key_enter(self):
        if self.prison_menu: self.prison_menu_pick(); return
        o_ent(self)
    Game.key_enter = key_enter

    def key_f(self):
        if self.script is not None or self.creator is not None: return
        if self.prison: self.prison_act("f"); return
        if self.arsenal.cur == "chopstick" and self.pcar is None and not self.blocked():
            t = es_pranks.nearest(self, self.me(), 2.6)
            if t is not None: es_pranks.poke(self, t); return
        o_kf(self)
    Game.key_f = key_f

    def key_e(self):
        if self.script is not None or self.creator is not None: return
        if self.prison: self.prison_act("v"); return
        if self.arsenal.cur == "chopstick" and self.pcar is None and not self.blocked():
            t = es_pranks.nearest(self, self.me(), 2.6)
            if t is not None: es_pranks.smack(self, t); return
        o_ke(self)
    Game.key_e = key_e

    # ---- steps
    def step(self, dt):
        if self.prison is not None and self.creator is None:
            return self.prison_step(dt)
        o_step(self, dt)
        es_pranks.tick(self, dt)
        if self.script is not None: self.run_script(dt)
        self.mode_lbl.setText("STARGAZE ONLINE EX" + ("   [PASSIVE]" if self.passive else "") if self.mode == "online" else "")
        if self.mode == "online": self.mode_lbl.setFg(GREEN)
        self.mode_lbl.show() if self.creator is None and self.prison is None else self.mode_lbl.hide()
    Game.step = step

    def update_hud(self, dt):
        o_hud(self, dt)
        t, on = es_wanted.stars_text(self, self.time)
        self.stars_t.setText(t); self.stars_t.setFg((1, 0.85, 0.2, 1) if on else (1, 0.85, 0.2, 0.0))
        if self.prison is not None:
            for n in (self.mm_root, self.speedo_root): n.hide()
    Game.update_hud = update_hud

    def busted(self):
        if self.prison is not None: self.leave_prison(quiet=True)
        es_wanted.clear(self); self.smack_reset()
        o_busted(self)
        self.arsenal.cur = "chopstick"; self.arsenal.rehold()
    Game.busted = busted

    def knocked_out(self):
        if self.prison is not None: self.leave_prison(quiet=True)
        es_wanted.clear(self)
        o_ko(self); self.arsenal.cur = "chopstick"; self.arsenal.rehold()
    Game.knocked_out = knocked_out

    def smack_reset(self): es_pranks.state(self)["smacks"] = 0
    Game.smack_reset = smack_reset

    def update_police(self, dt): es_wanted.update_police(self, dt)
    Game.update_police = update_police

    def destroy(self):
        try:
            if self.wheel is not None: self.close_wheel()
            if self.prison is not None: self.prison["p"].destroy(); self.prison = None
            if self.ext is not None: self.ext.destroy()
            self.mode_lbl.destroy()
            es_wanted.clear(self)
        except Exception as e: self.app.log_error(e)
        o_destroy(self)
    Game.destroy = destroy

    def update_camera(self, dt):
        if self.creator is not None: return
        if self.prison is not None: self.prison_cam(dt); return
        o_cam(self, dt)
    Game.update_camera = update_camera

    # ---- HUD buttons (U, CHARACTER, TAB) + prison buttons
    def refresh_buttons(self):
        if self.prison is not None:
            self.prison_buttons(); return
        o_ref(self)
        if self._es_btn_root is self.btn_root: return
        self._es_btn_root = self.btn_root
        a = self.app
        if not a.settings.get("buttons", True) or self.garage or self.home or self.camapp or getattr(self, "match", None) is not None: return
        tl = DirectFrame(parent=a.a2dTopLeft, frameColor=(0, 0, 0, 0)); self.btn_nodes.append(tl)
        edge = GREEN if self.mode == "online" else PINK
        U.button(tl, "U", (0.60, -0.27), self.open_wheel, w=0.08, h=0.075, scale=0.1, edge=edge)
        U.text(tl, "WHEEL", (0.60, -0.37), 0.022, font=U.FONT_PLAIN)
        U.button(tl, "CHARACTER", (0.93, -0.20), self.open_wheel, w=0.14, h=0.04, scale=0.028, edge=edge)
        U.button(tl, "TAB", (0.93, -0.30), lambda: self.arsenal.open_wheel(), w=0.14, h=0.04, scale=0.034, edge=U.GOLD)
        if getattr(self, "arsenal", None) is not None and self.arsenal.cur == "chopstick" and not self.pcar and not self.ride:
            br = DirectFrame(parent=a.a2dBottomRight, frameColor=(0, 0, 0, 0)); self.btn_nodes.append(br)
            U.button(br, "POKE", (-0.42, 0.9), self.chop_poke, w=0.115, h=0.045, scale=0.028, hint="LMB", edge=(0.2, 0.85, 0.8, 1))
            U.button(br, "SMACK", (-0.16, 0.9), self.chop_smack, w=0.115, h=0.045, scale=0.028, hint="RMB", edge=(1.0, 0.45, 0.3, 1))
    Game.refresh_buttons = refresh_buttons

    def chop_poke(self):
        if self.blocked() or self.pcar: return
        es_pranks.poke(self, es_pranks.nearest(self, self.me(), 2.8))
    def chop_smack(self):
        if self.blocked() or self.pcar: return
        es_pranks.smack(self, es_pranks.nearest(self, self.me(), 2.8))
    Game.chop_poke = chop_poke; Game.chop_smack = chop_smack

    # ================================================================== wheels
    def open_wheel(self):
        if self.wheel is not None or self.creator is not None or self.paused or self.camapp or self.overlay or getattr(self.arsenal, "wheel", None): return
        if self.phone: self.toggle_phone()
        a = self.app; online = self.mode == "online"; edge = GREEN if online else PINK
        self.wheel_kind = online and "online" or "story"
        o = self.wheel = DirectFrame(parent=a.aspect2d, frameColor=(0, 0, 0, 0), frameSize=(-0.95, 0.95, -0.95, 0.95), state=DGG.NORMAL); o.set_bin("gui-popup", 40)
        col = (0.02, 0.07, 0.04, 0.92) if online else U.PANEL
        U.panel(o, -0.86, 0.86, -0.86, 0.86, col=col, edge=edge)
        U.text(o, ("PLAYER WHEEL" if online else "CHARACTER WHEEL"), (0, 0.76), 0.06, fg=edge, font=U.FONT)
        U.text(o, ("STARGAZE ONLINE EX" if online else "STARGAZE STORY MODE"), (0, 0.69), 0.032, font=U.FONT_PLAIN)
        self.wheel_page = "main"; self.draw_wheel()
        self.time_scale = 0.25 if self.prison is None else 1.0
        self.btn_state = None; self.refresh_buttons()
    Game.open_wheel = open_wheel

    def draw_wheel(self):
        o = self.wheel
        for c in list(getattr(self, "_wheel_items", [])): c.destroy()
        self._wheel_items = []
        online = self.mode == "online"; edge = GREEN if online else PINK; nm = _names()["ana"]
        add = self._wheel_items.append
        if self.wheel_page == "emotes":
            items = [(n, (lambda e=e: self.emote(e))) for n, e in (("WAVE", "wave"), ("HANDS UP", "handsup"), ("CLAP", "clap"), ("FLEX", "flex"), ("SHRUG", "shrug"), ("DANCE", "dance"), ("THINK", "think"))]
            items.append(("BACK", lambda: self.wheel_goto("main")))
        elif online:
            items = [("OUTFIT / CREATOR", lambda: self.wheel_modal(lambda: self.start_creator(first=False))), ("EMOTES", lambda: self.wheel_goto("emotes")),
                     ("PLAYERS / INVITE", lambda: self.wheel_modal(self.online.open)), ("PASSIVE MODE: " + ("ON" if self.passive else "OFF"), self.toggle_passive),
                     ("QUICK GPS", self.quick_gps), ("STORY MODE", lambda: self.switch_mode("story")), ("CLEAR WAYPOINT", self.clear_gps)]
        else:
            items = [("LEVSKI", lambda: self.toast("LEVSKI is playing", 1.2)), ("OUTFIT", self.cycle_outfit), ("STORY MODE", lambda: self.toast("You are in STARGAZE STORY MODE", 1.5)),
                     ("ONLINE EX", lambda: self.switch_mode("online")), ("QUICK GPS", self.quick_gps), ("CLEAR WAYPOINT", self.clear_gps)]
        n = len(items); r = 0.5
        for k, (lab, fn) in enumerate(items):
            ang = math.pi / 2 - k * 2 * math.pi / n; x, y = math.cos(ang) * r * 1.35, math.sin(ang) * r * 0.95 - 0.02
            cur = (lab == "STORY MODE" and self.mode == "story") or (lab == "ONLINE EX" and self.mode == "online") or lab == "LEVSKI"
            b = U.button(o, lab, (x, y), fn, w=0.24, h=0.075, scale=0.032, edge=(1, 1, 1, 1) if cur and not online else edge)
            add(b)
        hub = U.text(o, nm if online else "LEVSKI", (0, 0.0), 0.06, fg=edge, font=U.FONT); add(hub)
        add(U.text(o, "(persists - press U to close)", (0, -0.07), 0.026, font=U.FONT_PLAIN))
        add(U.button(o, "U", (0.7, -0.7), self.close_wheel, w=0.1, h=0.1, scale=0.1, edge=edge, hint="CLOSE"))
        add(U.text(o, "U  = close this wheel", (0.7, -0.84), 0.026, font=U.FONT_PLAIN))
    Game.draw_wheel = draw_wheel

    def wheel_goto(self, p): self.wheel_page = p; self.draw_wheel()
    Game.wheel_goto = wheel_goto

    def close_wheel(self):
        if self.wheel is None: return
        self.wheel.destroy(); self.wheel = None; self.wheel_kind = None; self.time_scale = 1.0; self.btn_state = None; self.refresh_buttons()
    Game.close_wheel = close_wheel

    def wheel_modal(self, fn):
        """opens a full-screen tool (creator, players): the wheel is hidden meanwhile and comes straight back"""
        self.wheel.hide(); self.wheel_resume = True; fn()
        if self.creator is None and not self.overlay: self.wheel.show(); self.wheel_resume = False
    Game.wheel_modal = wheel_modal

    def toggle_passive(self):
        self.passive = not self.passive; self.toast("PASSIVE MODE " + ("ON - no wanted level, weapons holstered" if self.passive else "OFF"), 2.0)
        if self.passive: self.heat = 0; self.arsenal.unequip()
        self.draw_wheel()
    Game.toggle_passive = toggle_passive

    def quick_gps(self):
        px, py = self.player_pos(); best = None
        for m in list(self.markers) + list(self.pois):
            d = math.hypot(m["x"] - px, m["y"] - py)
            if d > 25 and (best is None or d < best[0]): best = (d, m)
        if best: self.waypoint = (best[1]["x"], best[1]["y"]); self.toast("GPS set: %s  (%d m)" % (best[1].get("name", best[1].get("id", "PLACE")), best[0]), 2.5)
    Game.quick_gps = quick_gps

    def clear_gps(self): self.waypoint = None; self.toast("Waypoint cleared", 1.2)
    Game.clear_gps = clear_gps

    def cycle_outfit(self):
        from fs_people import outfits_for
        L = [o[0] for o in outfits_for(self.app.BASE, "ana")]; me = self.me()
        i = (L.index(me.outfit) + 1) % len(L) if me.outfit in L else 0
        me.set_outfit(L[i]); self.outfits["ana"] = L[i]; self.outfit = L[i]; self.arsenal.rehold(); self.toast("Outfit: " + L[i].upper(), 1.2)
    Game.cycle_outfit = cycle_outfit

    def emote(self, kind):
        me = self.me()
        if self.pcar or self.prison and self.prison.get("seat"): return
        R.react(self, me, kind, {"think": 6.0}.get(kind, 2.6)); self.app.sfx("click", 0.4)
    Game.emote = emote

    # ================================================================== modes
    def enter_online_look(self):
        me = self.me(); ch = self.online_char
        if ch is None: return
        _names()["ana"] = ch["name"] or "PLAYER"; C.apply(me, ch); self.arsenal.rehold(); me.sync()
        try:
            import fs_avatar as A
            self.online.profile = A.clean(dict(self.online.profile, name=ch["name"] or "PLAYER", spec=ch))
        except Exception as e: self.app.log_error(e)
    Game.enter_online_look = enter_online_look

    def switch_mode(self, m):
        if m == self.mode or self.creator is not None: return
        if self.pcar: self.exit_car(force=True)
        self.heat = 0; es_wanted.clear(self)
        if self.prison is not None: self.leave_prison(quiet=True)
        if m == "online":
            self.mode = "online"
            if self.online_char: self.enter_online_look(); self.toast("STARGAZE ONLINE EX  -  %s" % _names()["ana"], 2.5)
            else: self.wheel_modal(lambda: self.start_creator(first=True)) if self.wheel is not None else self.start_creator(first=True)
        else:
            self.mode = "story"; me = self.me(); me.who = "ana"; _names()["ana"] = "LEVSKI"
            me.outfit = self.outfit if self.outfit in [o[0] for o in __import__("fs_people").outfits_for(self.app.BASE, "ana")] else "default"
            me.model.remove_node(); me._chew_np = None; me.build_model(); me.sync(); self.arsenal.rehold()
            self.toast("STARGAZE STORY MODE  -  LEVSKI", 2.5)
        self.btn_state = None; self.refresh_buttons()
        if self.wheel is not None: self.draw_wheel()
        self.save()
    Game.switch_mode = switch_mode

    # ---- creator + prison walk-out
    def start_creator(self, first=False):
        if self.creator is not None: return
        if self.prison is not None: self.leave_prison(quiet=True)
        if self.pcar: self.exit_car(force=True)
        self.mode = "online"; me = self.me(); self.close_overlay() if self.overlay else None
        if self.ext is None:
            import fs_prison; self.ext = fs_prison.Exterior(self)
        e = __import__("fs_prison").EXT; spot = ((e["x0"] + e["x1"]) / 2 - 1.0, e["gy"])
        spec = self.online_char or C.default_spec("f")
        def done(sp):
            self.online_char = sp; self.enter_online_look(); self.btn_state = None; self.refresh_buttons()
            if first:
                me2 = self.me(); me2.x, me2.y, me2.h = spot[0] + 2.0, e["gy"], 270.0; me2.sync(); self.cam_yaw = 270.0; self.cam_pos = None
                self.script = {"kind": "walkout", "t": 0.0}; self.caption("STARGAZE ONLINE EX", "Welcome out, %s." % sp["name"], 5.0)
            else:
                x, y, h, _ = cr.saved; me2 = self.me(); me2.x, me2.y, me2.h = x, y, h; me2.sync(); self.cam_pos = None
            self.save()
            if self.wheel is not None: self.wheel.show(); self.wheel_resume = False; self.draw_wheel()
        cr = C.Creator(self, spec, done, first=first, spot=spot, title="CREATE YOUR CHARACTER" if first else "WARDROBE / CREATOR")
    Game.start_creator = start_creator

    def run_script(self, dt):
        s = self.script; s["t"] += dt; t = s["t"]; me = self.me(); e = __import__("fs_prison").EXT
        if s["kind"] == "walkout":
            if self.ext is not None: self.ext.set_gate(min(1.0, t / 1.2) if t < 6.5 else max(0.0, 1 - (t - 6.5) / 1.5))
            me.h = 270.0; sp = 3.2 if t > 1.0 else 0.0; me.x += sp * dt; me.walk_anim(dt, sp); me.sync(); self.cam_yaw = 270.0
            if t > 8.0 or me.x > e["x1"] + 14:
                self.script = None; self.ext.set_gate(0.0); self.refresh_buttons()
        elif s["kind"] == "walkin":
            if self.ext is not None: self.ext.set_gate(min(1.0, t / 1.0))
            me.h = 90.0; sp = 3.4; me.x -= sp * dt; me.walk_anim(dt, sp); me.sync(); self.cam_yaw = 90.0
            if me.x < e["x1"] - 2.5 and not s.get("faded"):
                s["faded"] = True; self.fade(0.7)
                self.app.task_mgr.do_method_later(0.45, lambda tk: self.enter_prison_now(), "prison-in")
    Game.run_script = run_script

    # ================================================================== prison
    def enter_prison(self):
        if self.prison is not None or self.creator is not None: return
        if self.heat > 0: self.toast("Lose the police first!", 2.0); return
        if self.match is not None: self.toast("Finish the match first", 2.0); return
        if self.pcar: self.exit_car(force=True)
        if self.home: self.leave_home()
        if self.phone: self.toggle_phone()
        if self.wheel is not None: self.close_wheel()
        self.app.hide_pause() if self.app.pause_ui else None
        if self.ext is None:
            import fs_prison; self.ext = fs_prison.Exterior(self)
        e = __import__("fs_prison").EXT; me = self.me()
        self._prison_ret = (me.x, me.y, me.h)
        me.x, me.y, me.h = e["x1"] + 12.0, e["gy"], 90.0; me.sync(); self.cam_yaw = 90.0; self.cam_pos = None
        self.script = {"kind": "walkin", "t": 0.0}; self.caption("STATE CORRECTIONAL FACILITY", "Walking in...", 3.0)
    Game.enter_prison = enter_prison

    def enter_prison_now(self):
        import fs_prison
        self.script = None
        if getattr(self, "_prison_world", None) is None: self._prison_world = fs_prison.Prison(self)
        pw = self._prison_world; pw.root.show(); me = self.me(); X, Y = fs_prison.PI
        me.x, me.y, me.h = X + 3.0, Y + 12.0, 270.0; me.sync(); me.walk_anim(0.016, 0.0)
        self.cam_yaw = 270.0; self.cam_pos = None
        self.prison = {"p": pw, "seat": None, "ctx": None, "ponder_t": 0.0}
        if self.ext is not None: self.ext.set_gate(0.0)
        self.refresh_buttons(); self.btn_state = None; self.refresh_buttons()
        self.caption("STATE CORRECTIONAL FACILITY", "Lunchroom, cells and guards. F / V or the buttons.", 4.0)
    Game.enter_prison_now = enter_prison_now

    def leave_prison(self, quiet=False):
        if self.prison is None: return
        pr = self.prison; me = self.me()
        if pr.get("seat"): self.prison_stand(force=True)
        R.stop(self, me); self.close_prison_menu()
        self.prison = None; pr["p"].root.hide()
        import fs_prison; e = fs_prison.EXT
        me.x, me.y, me.h = e["x1"] + 5.0, e["gy"], 270.0; me.sync(); self.cam_yaw = 270.0; self.cam_pos = None
        self.arsenal.cur = "chopstick"; self.arsenal.rehold()
        self.btn_state = None; self.refresh_buttons()
        if not quiet: self.fade(0.6); self.toast("Back on the street", 2.0)
    Game.leave_prison = leave_prison

    def prison_cam(self, dt):
        pw = self.prison["p"]; me = self.me(); cam = self.app.camera; r = math.radians(self.cam_yaw); fx, fy = -math.sin(r), math.cos(r)
        b = pw.bounds; x = max(b[0] + 0.3, min(b[2] - 0.3, me.x - fx * 3.0)); y = max(b[1] + 0.3, min(b[3] - 0.3, me.y - fy * 3.0))
        cam.set_pos(x, y, 2.1); cam.look_at(me.x, me.y, 1.2); self.app.camLens.set_fov(62); self.cam_h = cam.get_h()
    Game.prison_cam = prison_cam

    def prison_step(self, dt):
        pr = self.prison; pw = pr["p"]; me = self.me(); self.time += dt
        try: self.online.update(dt)
        except Exception as e: self.app.log_error(e)
        if self._tackle_cd(dt): pass
        if pr.get("seat") is None and not self.blocked() and me.knock <= 0: self.prison_move(me, dt)
        elif me.knock > 0: me.update_knock(dt); me.sync()
        pw.update(dt); es_pranks.tick(self, dt); self.arsenal.update(dt) if hasattr(self.arsenal, "update") else None
        self.update_police(dt); self.update_camera(dt)
        if pr.get("seat") and pr.get("ponder"):
            pr["ponder_t"] -= dt
            if pr["ponder_t"] <= 0 and not self.prison_menu:
                pr["ponder_t"] = 3.4
                R.say(self, me, random.choice(("Hmm...", "What if the pudding is the real warden?", "Is it Taco Tuesday?", "I should write a cookbook.", "Do trays have feelings?", "What's for dessert...?", "Deep thoughts, shallow soup.")), 3.2, style="think")
        ctx = self.prison_ctx()
        if ctx != pr["ctx"]: pr["ctx"] = ctx; self.btn_state = None; self.refresh_buttons()
        self.update_hud(dt); self.app.update_audio(self, dt)
        if self.cap_k > 0: pass
    Game.prison_step = prison_step

    def _tackle_cd(self, dt):
        t = getattr(self, "_tackle", 0)
        if t > 0: self._tackle = t - dt
        return t > 0
    Game._tackle_cd = _tackle_cd

    def prison_move(self, me, dt):
        pw = self.prison["p"]
        f = (1 if self.down("w", "arrow_up", "v_up") else 0) - (1 if self.down("s", "arrow_down", "v_down") else 0)
        s = (1 if self.down("d", "arrow_right", "v_right") else 0) - (1 if self.down("a", "arrow_left", "v_left") else 0)
        run = self.down("shift", "v_nitro"); sp = 0.0
        if (f or s) and not self.phone and not self.arsenal.aiming:
            yaw = math.radians(self.cam_yaw); fx, fy = -math.sin(yaw), math.cos(yaw); rx, ry = fy, -fx
            dx, dy = fx * f + rx * s, fy * f + ry * s; L = math.hypot(dx, dy) or 1; dx /= L; dy /= L
            sp = 4.6 if run else 2.1; me.x += dx * sp * dt; me.y += dy * sp * dt
            th = math.degrees(math.atan2(-dx, dy)); wrap = lambda a: (a + 180) % 360 - 180
            me.h += wrap(th - me.h) * min(1, dt * 10)
            if f > 0 and not s: self.cam_yaw += wrap(me.h - self.cam_yaw) * min(1, dt * 1.2)
            elif s and not f: self.cam_yaw += wrap(me.h - self.cam_yaw) * min(1, dt * 0.6)
        for _ in range(2):
            px, py, nx, ny, tag = pw.grid.push_circle(me.x, me.y, 0.32); me.x += px; me.y += py
        b = pw.bounds; me.x = max(b[0], min(b[2], me.x)); me.y = max(b[1], min(b[3], me.y))
        if not R.busy(self, me): me.walk_anim(dt, sp)
        me.sync()
    Game.prison_move = prison_move

    def prison_ctx(self):
        pr = self.prison; me = self.me(); pw = pr["p"]; X, Y = pw.X, pw.Y
        near_g = es_pranks.nearest(self, me, 2.8) is not None
        seat = pw.nearest_seat(me) if not pr.get("seat") else None
        door = me.x < X + 3.2 and Y + 9 < me.y < Y + 14.5
        return (bool(pr.get("seat")), bool(pr.get("ponder")), near_g, seat is not None, door, self.arsenal.cur == "chopstick", self.prison_menu is not None, self.mode)
    Game.prison_ctx = prison_ctx

    def prison_act(self, which):
        pr = self.prison; me = self.me(); pw = pr["p"]
        if self.prison_menu or self.blocked() and not pr.get("seat"): return
        g = es_pranks.nearest(self, me, 2.8); seat = pw.nearest_seat(me) if not pr.get("seat") else None
        chop = self.arsenal.cur == "chopstick"
        if which == "f":
            if pr.get("seat"): self.prison_stand()
            elif g is not None: (es_pranks.poke(self, g) if chop else es_pranks.tell_joke(self, g))
            elif seat is not None: self.prison_sit(seat)
        else:
            if pr.get("seat"): self.prison_ponder()
            elif g is not None: (es_pranks.smack(self, g) if chop else self.open_prison_menu())
            elif me.x < pw.X + 3.2 and pw.Y + 9 < me.y < pw.Y + 14.5: self.leave_prison()
    Game.prison_act = prison_act

    def prison_sit(self, seat):
        pr = self.prison; me = self.me(); pw = pr["p"]; seat["busy"] = me; pr["seat"] = seat
        me.x, me.y, me.h = seat["x"], seat["y"], seat["h"]; me.sync(); R.stop(self, me); pw.sit_pose(me, True); me.sync(); self.app.sfx("click", 0.4)
        self.toast("Seated. PONDER (V) or STAND UP (F)", 2.0)
    Game.prison_sit = prison_sit

    def prison_stand(self, force=False):
        pr = self.prison; me = self.me(); pw = pr["p"]; s = pr.get("seat")
        if not s: return
        R.stop(self, me); pw.sit_pose(me, False); s["busy"] = None; pr["seat"] = None; pr["ponder"] = False
        r = math.radians(s["h"]); me.x -= -math.sin(r) * 0.9; me.y -= math.cos(r) * 0.9; me.sync()
    Game.prison_stand = prison_stand

    def prison_ponder(self):
        pr = self.prison; me = self.me()
        if pr.get("ponder"): pr["ponder"] = False; R.stop(self, me); self.prison["p"].sit_pose(me, True); return
        pr["ponder"] = True; pr["ponder_t"] = 0.0; R.react(self, me, "think", 99.0)
        pr["p"].sit_pose  # model z stays lowered by react? keep legs bent
        me.model.set_z(-0.43); me.legL.set_p(-88); me.legR.set_p(-88)
    Game.prison_ponder = prison_ponder

    # ---- prison buttons
    def prison_buttons(self):
        a = self.app; pr = self.prison
        for n in getattr(self, "btn_nodes", []): n.destroy()
        self.btn_nodes = []
        if self.btn_root: self.btn_root.destroy()
        self.vb.clear(); self._es_btn_root = None
        root = self.btn_root = DirectFrame(parent=a.aspect2d, frameColor=(0, 0, 0, 0))
        if not a.settings.get("buttons", True): return
        tl = DirectFrame(parent=a.a2dTopLeft, frameColor=(0, 0, 0, 0)); self.btn_nodes.append(tl); sm = dict(w=0.105, h=0.04, scale=0.03)
        U.button(tl, "MENU", (0.13, -0.07), self.key_menu, hint="E", **sm); U.button(tl, "PHONE", (0.36, -0.07), self.toggle_phone, hint="T", edge=self.accent(), **sm)
        edge = GREEN if self.mode == "online" else PINK
        U.button(tl, "U", (0.60, -0.27), self.open_wheel, w=0.08, h=0.075, scale=0.1, edge=edge); U.text(tl, "WHEEL", (0.60, -0.37), 0.022, font=U.FONT_PLAIN)
        U.button(tl, "CHARACTER", (0.93, -0.20), self.open_wheel, w=0.14, h=0.04, scale=0.028, edge=edge)
        U.button(tl, "TAB", (0.93, -0.30), lambda: self.arsenal.open_wheel(), w=0.14, h=0.04, scale=0.034, edge=U.GOLD)
        br = DirectFrame(parent=a.a2dBottomRight, frameColor=(0, 0, 0, 0)); self.btn_nodes.append(br); bw = dict(w=0.2, h=0.045, scale=0.028)
        ctx = pr.get("ctx") or (False,) * 8; seated, pond, near_g, near_s, door, chop, menu = ctx[:7]
        rows = []
        if seated:
            rows += [("STAND UP", self.prison_stand, "F"), ("PONDER" if not pond else "STOP PONDERING", self.prison_ponder, "V")]
        elif near_g:
            rows += [("PRANK MENU", self.open_prison_menu, "V" if not chop else ""), ("PRANK WITH JOKE", lambda: es_pranks.tell_joke(self, es_pranks.nearest(self, self.me(), 2.8)), "F" if not chop else ""),
                     ("THROW PAPER BAG", lambda: es_pranks.throw_bag(self, es_pranks.nearest(self, self.me(), 2.8)), "")]
            if chop: rows += [("POKE", self.chop_poke, "F / LMB"), ("SMACK", self.chop_smack, "V / RMB")]
        elif near_s: rows += [("SIT DOWN", lambda: self.prison_sit(self.prison["p"].nearest_seat(self.me())), "F")]
        elif chop: rows += [("POKE", self.chop_poke, "LMB"), ("SMACK", self.chop_smack, "RMB")]
        rows.append(("LEAVE PRISON", self.leave_prison, "V" if door else ""))
        for i, (lab, fn, hint) in enumerate(reversed(rows)):
            U.button(br, lab, (-0.26, 0.12 + i * 0.115), fn, hint=hint or None, edge=(1.0, 0.4, 0.4, 1) if lab == "LEAVE PRISON" else (GREEN if i else U.GOLD), **bw)
        bl = DirectFrame(parent=a.a2dBottomLeft, frameColor=(0, 0, 0, 0)); self.btn_nodes.append(bl); pd = dict(w=0.065, h=0.065, scale=0.045, font=a.jpfont)
        for key, lbl, pos, hint in (("v_up", "▲", (0.25, 0.37), "W"), ("v_down", "▼", (0.25, 0.1), "S"), ("v_left", "◀", (0.11, 0.1), "A"), ("v_right", "▶", (0.39, 0.1), "D")):
            p, r = self.hold(key); U.button(bl, lbl, pos, None, hint=hint, press=p, release=r, **pd)
    Game.prison_buttons = prison_buttons

    # ---- PRANK MENU
    def open_prison_menu(self):
        if self.prison_menu is not None or self.prison is None: return
        a = self.app; chop = True
        o = self.prison_menu = DirectFrame(parent=a.aspect2d, frameColor=(0, 0, 0, 0.55), frameSize=(-3, 3, -1.2, 1.2), state=DGG.NORMAL); o.set_bin("gui-popup", 45)
        U.panel(o, -0.8, 0.8, -0.88, 0.88, edge=GREEN)
        U.text(o, "PRANK MENU", (0, 0.78), 0.07, fg=GREEN, font=U.FONT)
        U.text(o, "mouse / arrows + Enter / D-pad + A  -  or press CLOSE", (0, 0.71), 0.026, font=U.FONT_PLAIN)
        ent = [("THROW PAPER BAG", "bag"), ("POKE  (SAMURAI CHOPSTICK)", "poke"), ("SMACK  (SAMURAI CHOPSTICK)", "smack"), ("RANDOM JOKE", "rand")]
        ent += [("%d. %s  -  %s" % (i + 1, t, (x[:36] + "...") if len(x) > 36 else x), ("joke", i)) for i, (t, x, k) in enumerate(es_pranks.JOKES)]
        self.pm_items = ent; self.pm_sel = 0; self.pm_btns = []
        sf = self.pm_scroll = DirectScrolledFrame(parent=o, frameColor=(0, 0, 0, 0.35), frameSize=(-0.74, 0.74, -0.62, 0.62), canvasSize=(-0.7, 0.7, -0.075 * len(ent) - 0.02, 0.02),
                                                  pos=(0, 0, 0.04), manageScrollBars=True, autoHideScrollBars=False, scrollBarWidth=0.04, verticalScroll_relief=DGG.FLAT,
                                                  horizontalScroll_relief=DGG.FLAT, state=DGG.NORMAL)
        sf.horizontalScroll.hide()
        for i, (lab, key) in enumerate(ent):
            b = U.button(sf.getCanvas(), lab, (0, -0.045 - i * 0.075), self.prison_menu_do, w=0.68, h=0.03, scale=0.026, extra=[key], edge=GREEN if i < 4 else (0.4, 0.5, 0.45, 1))
            self.pm_btns.append(b)
        U.button(o, "CLOSE", (0, -0.78), self.close_prison_menu, w=0.25, h=0.05, scale=0.04, edge=(1.0, 0.4, 0.4, 1))
        self.menu_nav = self.pm_pad; self.prison["ctx"] = None
        self.prison_menu_hl()
    Game.open_prison_menu = open_prison_menu

    def prison_menu_hl(self):
        for i, b in enumerate(self.pm_btns): b["frameColor"] = (1, 1, 1, 1) if i == self.pm_sel else (0.2, 1.0, 0.45, 1) if i < 4 else (0.4, 0.5, 0.45, 1)
        n = len(self.pm_btns)
        if n > 1: self.pm_scroll.verticalScroll["value"] = min(1.0, max(0.0, self.pm_sel / float(n - 1)))
    Game.prison_menu_hl = prison_menu_hl

    def prison_menu_move(self, d): self.pm_sel = (self.pm_sel + d) % len(self.pm_items); self.prison_menu_hl()
    Game.prison_menu_move = prison_menu_move

    def prison_menu_pick(self): self.prison_menu_do(self.pm_items[self.pm_sel][1])
    Game.prison_menu_pick = prison_menu_pick

    def prison_menu_do(self, key):
        me = self.me(); g = es_pranks.nearest(self, me, 3.2)
        self.close_prison_menu()
        if g is None: self.toast("Walk up to a guard first", 1.6); return
        if key == "bag": es_pranks.throw_bag(self, g)
        elif key == "poke": es_pranks.poke(self, g)
        elif key == "smack": es_pranks.smack(self, g)
        elif key == "rand": es_pranks.tell_joke(self, g)
        else: es_pranks.tell_joke(self, g, key[1])
    Game.prison_menu_do = prison_menu_do

    def close_prison_menu(self):
        if self.prison_menu is not None: self.prison_menu.destroy(); self.prison_menu = None
        self.menu_nav = None
        if self.prison: self.prison["ctx"] = None
    Game.close_prison_menu = close_prison_menu

    def pm_pad(self, name):
        if name == "gp-dpad_up": self.prison_menu_move(-1); return True
        if name == "gp-dpad_down": self.prison_menu_move(1); return True
        if name == "gp-face_a": self.prison_menu_pick(); return True
        if name == "gp-face_b": self.close_prison_menu(); return True
        return True
    Game.pm_pad = pm_pad


def save_extra(g):
    return {"mode": g.mode, "online_char": g.online_char}
