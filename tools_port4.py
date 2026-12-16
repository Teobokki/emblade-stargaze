import re
def edit(fn, pairs, rx=()):
    s = open(fn, encoding="utf-8").read()
    for a, b in pairs:
        if a not in s: print("MISSING in", fn, ":", a[:80]); continue
        s = s.replace(a, b)
    for a, b in rx:
        s2 = re.sub(a, b, s, flags=re.S)
        if s2 == s: print("RX no-op in", fn, ":", a[:60])
        s = s2
    open(fn, "w", encoding="utf-8", newline="\n").write(s)

# ---------------- fs_people: solo crew, NoBuddy, outfits, tee stripes
edit("fs_people.py", [
 ('''OUTFITS = [("default", "DEFAULT", "Tank top, red slacks, sneakers"), ("crop", "CROP TOP", "White fitted crop top, red slacks, sneakers"), ("bikini", "BIKINI", "Coral two-piece swimsuit, flip-flops"),
           ("police", "POLICE", "CITY POLICE uniform: shirt, cap, badge, boots")]''',
  '''OUTFITS = [("default", "STRIPED TEE", "Black-and-white striped tee, black jeans, white sneakers"), ("bikini", "SWIMSUIT", "Coral two-piece swimsuit, flip-flops")]'''),
 ('CREW_OUTFITS = {"ana": OUTFITS,\n                "daniel": [("default", "DEFAULT", "Floral shirt, navy trousers, sneakers"), ("swim", "SWIM SHORTS", "Blue swim shorts, bare feet")]}',
  'CREW_OUTFITS = {"ana": OUTFITS, "pal": OUTFITS}'),
 ('if base == "daniel" and not sh.is_empty():', 'if (base == "daniel" or (base == "ana" and not ped and self.outfit == "default")) and not sh.is_empty():'),
 ('n.set_texture(tex(app, "floral.png"), 1)', 'n.set_texture(tex(app, "floral.png" if base == "daniel" else "tee_stripes.png"), 1)'),
])
s = open("fs_people.py", encoding="utf-8").read()
s += '''


class NoBuddy:
    """EMBLADE STARGAZE is a solo story: this invisible stand-in keeps the old two-person code paths (follow, seat, bench...) harmless."""
    who = "pal"
    def __init__(self, game, x=0.0, y=0.0):
        from panda3d.core import NodePath
        self.g = game; self.app = game.app; self.x, self.y, self.h = x, y, 0.0; self.vx = self.vy = 0.0
        self.np = NodePath("nobuddy"); self.np.reparent_to(game.app.render); self.np.hide()
        self.knock = 0.0; self.health = 100.0; self.in_car = None; self.hidden = True; self.benched = True; self.outfit = "default"; self.phase = 0.0
        self.expression = "neutral"; self.model = NodePath("m"); self.swim = False; self.arm_pose = None
    def update_knock(self, dt): return False
    def knock_down(self, *a, **k): pass
    def __getattr__(self, name):
        if name.startswith("__"): raise AttributeError(name)
        return lambda *a, **k: None
'''
open("fs_people.py", "w", encoding="utf-8", newline="\n").write(s)

# ---------------- fs_game
edit("fs_game.py", [
 ('NAMES = {"ana": "LEVSKI", "daniel": "DANIEL"}\nCREW = ("ana", "daniel")', 'NAMES = {"ana": "LEVSKI", "pal": ""}\nCREW = ("ana",)'),
 ('self.mate = sd.get("mate") if sd.get("mate") in CREW and sd.get("mate") != self.active else ("daniel" if self.active != "daniel" else "ana")', 'self.mate = "pal"'),
 ('self.outfit = sd.get("outfit", "default") if sd.get("outfit") in ("default", "crop", "bikini", "police") else "default"', 'self.outfit = sd.get("outfit", "default") if sd.get("outfit") in ("default", "bikini") else "default"'),
 ('self.outfits = {"ana": self.outfit, "daniel": so.get("daniel", "default") if isinstance(so.get("daniel"), str) else "default"}', 'self.outfits = {"ana": self.outfit, "pal": "default"}'),
 ('self.chars = {"ana": Person(self, "ana", x - 1.0, y - 4.0, 180), "daniel": Person(self, "daniel", x + 1.0, y - 4.2, 180)}', 'from fs_people import NoBuddy\n        self.chars = {"ana": Person(self, "ana", x - 1.0, y - 4.0, 180), "pal": NoBuddy(self, x + 1.0, y - 4.2)}'),
 ('self.caption("%s & %s" % (NAMES["ana"], NAMES["daniel"]), "%s  -  %s" % (D.TITLE_JP, D.DISTRICT_EN), 4.5)', 'self.caption(NAMES["ana"], "EMBLADE STARGAZE  -  %s" % D.DISTRICT_EN, 4.5)'),
 ('self.toast("You\'re a guest in a STARGAZE ONLINE session - leave it to play as LEVSKI or DANIEL")', 'self.toast("You\'re a guest in a STARGAZE ONLINE session - leave it to play as LEVSKI")'),
 ('me.set_outfit({"ana": "bikini", "daniel": "swim"}.get(me.who, me.outfit))', 'me.set_outfit("bikini")'),
 ('U.text(o, "%s  -  %s & %s" % (c.spec["name"], NAMES["ana"], NAMES["daniel"]), (0, 0.6), 0.032, font=U.FONT_PLAIN)', 'U.text(o, "%s  -  %s" % (c.spec["name"], NAMES["ana"]), (0, 0.6), 0.032, font=U.FONT_PLAIN)'),
 ('n = {"ana": NAMES["ana"], "daniel": NAMES["daniel"]}', 'n = {"ana": NAMES["ana"], "pal": ""}'),
 ('return [n["ana"], n["daniel"]]', 'return [n["ana"], ""]'),
 ('def switch_char(self):\n        if self.camapp: return', 'def switch_char(self):\n        return\n        if self.camapp: return'),
 ('def follow(self, bud, me, dt):\n', 'def follow(self, bud, me, dt):\n        if getattr(bud, "who", "") == "pal": return\n'),
 ("Neon token", "Star token"), ("Neon tokens", "Star tokens"),
])
edit("fs_game_banter.py", [], [(r'BANTER = \[.*', 'BANTER = [("ana", "This city never sleeps. Neither do I, apparently."), ("ana", "Hold on, I know a shortcut."), ("ana", "Yellow cabs everywhere. Of course."),\n          ("ana", "Eyes on the road, Levski."), ("ana", "Nice day for a drive."), ("ana", "Traffic in this town is its own sport."),\n          ("ana", "Look at those skyscrapers. Never gets old."), ("ana", "If the cops show up, I was never here.")]\n')])
# ---------------- main app texts
edit("emblade_stargaze.py", [
 ('("Starring", "LEVSKI (アナ)  &  DANIEL")', '("Starring", "LEVSKI")'),
 ('U.text(s, "LEVSKI", (0.12, -0.78), 0.06, fg=(0.4, 0.7, 1, 1)); U.text(s, "DANIEL", (0.62, -0.78), 0.06, fg=(0.5, 1, 0.4, 1))', 'U.text(s, "LEVSKI", (0.37, -0.78), 0.06, fg=(0.4, 0.7, 1, 1))'),
 ('for k, w in enumerate(("ana", "daniel")):\n            try: self._img(o, "tex/portrait_%s.png" % w, pos=(-1.05 + k * 2.1, 0.7), scale=(0.11, 0.11))', 'for k, w in enumerate(("ana",)):\n            try: self._img(o, "tex/portrait_%s.png" % w, pos=(-1.05 + k * 2.1, 0.7), scale=(0.11, 0.11))'),
 ("Tip: F takes any car, Q switches LEVSKI / DANIEL, T opens the phone, hold Tab for the weapon wheel.", "Tip: F takes any car, T opens the phone, hold Tab for the weapon wheel. Behave, or the police will find you."),
 ('("Q", "Switch LEVSKI / DANIEL"), ', ''),
 ('for k, w in enumerate(("ana", "daniel")):\n            x = -0.32 + k * 0.64', 'for k, w in enumerate(("ana",)):\n            x = 0.0'),
 ('{"ana": "LEVSKI  アナ", "daniel": "DANIEL"}[w]', '{"ana": "LEVSKI"}[w]'),
 ('fg={"ana": (0.4, 0.7, 1, 1), "daniel": (0.5, 1, 0.4, 1)}[w]', 'fg={"ana": (0.4, 0.7, 1, 1)}[w]'),
 ('"Neon tokens  %d / %d"', '"Star tokens  %d / %d"'),
])
edit("fs_menu_stage.py", [
 ('self.dan = Person(g, "daniel", 3.0, -41.4, 165.0)\n', ''),
 ('for p in (self.ana, self.dan): p.sync()', 'self.ana.sync()'),
 (' self.dan.model.set_r(math.sin(task.time * 1.1 + 1) * 0.8)', ''),
 ('self.ana.destroy(); self.dan.destroy()', 'self.ana.destroy()'),
 ('"SHINE 01"', '"STARGAZE"'),
])
print("done")
