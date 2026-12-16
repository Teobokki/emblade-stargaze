"""STARGAZE ONLINE EX character creator: male / female, face, skin, hair, body, name and a wide wardrobe. Default outfit = ORANGE JUMPSUIT.
The look is saved per profile and rebuilt on the shared (realistic-skin) character models."""
import math, random, copy
from panda3d.core import TextNode
from direct.gui.DirectGui import DirectFrame, DirectButton, DirectEntry, DGG
import fs_ui as U
import es_gear as G

COLS = [("WHITE", (0.93, 0.93, 0.92)), ("BLACK", (0.07, 0.07, 0.08)), ("GREY", (0.5, 0.5, 0.53)), ("RED", (0.8, 0.1, 0.12)), ("ORANGE", (0.98, 0.45, 0.04)),
        ("YELLOW", (0.97, 0.82, 0.12)), ("GREEN", (0.12, 0.55, 0.25)), ("TEAL", (0.08, 0.58, 0.6)), ("BLUE", (0.16, 0.36, 0.85)), ("NAVY", (0.07, 0.1, 0.3)),
        ("PURPLE", (0.45, 0.2, 0.7)), ("PINK", (0.95, 0.5, 0.7)), ("BROWN", (0.32, 0.2, 0.12)), ("KHAKI", (0.65, 0.57, 0.38)), ("DENIM", (0.22, 0.32, 0.52)), ("CREAM", (0.92, 0.86, 0.7))]
SKINS = [("PALE", (1.0, 1.0, 1.0)), ("FAIR", (0.97, 0.9, 0.84)), ("LIGHT", (0.93, 0.8, 0.7)), ("OLIVE", (0.84, 0.69, 0.55)), ("TAN", (0.74, 0.55, 0.41)),
         ("BRONZE", (0.62, 0.43, 0.31)), ("BROWN", (0.46, 0.3, 0.21)), ("DEEP", (0.32, 0.21, 0.15))]
EYES = [("BROWN", (0.75, 0.55, 0.4)), ("HAZEL", (0.85, 0.8, 0.45)), ("GREEN", (0.5, 0.95, 0.55)), ("BLUE", (0.45, 0.7, 1.4)), ("GREY", (0.8, 0.85, 0.9)), ("AMBER", (1.1, 0.75, 0.3)), ("VIOLET", (0.9, 0.55, 1.2)), ("DARK", (0.45, 0.35, 0.3))]
HAIRC = [("BLACK", (1, 1, 1)), ("DARK BROWN", (2.0, 1.45, 1.1)), ("CHESTNUT", (3.2, 1.8, 1.0)), ("AUBURN", (4.5, 1.4, 0.8)), ("BLONDE", (7.0, 5.6, 3.2)),
         ("SILVER", (5.5, 5.5, 5.8)), ("RED", (6.5, 1.3, 0.8)), ("PINK", (6.5, 2.2, 3.6)), ("BLUE", (1.2, 2.6, 6.5)), ("GREEN", (1.2, 5.0, 2.0)), ("WHITE", (8.0, 8.0, 8.0)), ("GINGER", (5.0, 2.2, 1.0))]
HAIRS = [("short", "SHORT"), ("full", "FULL"), ("cropped", "CROPPED"), ("bun", "BUN"), ("ponytail", "PONYTAIL"), ("long", "LONG"), ("curly", "CURLY"), ("afro", "AFRO"),
         ("mohawk", "MOHAWK"), ("pigtails", "PIGTAILS"), ("bald", "BALD")]
BEARDS = [("none", "CLEAN"), ("stubble", "STUBBLE"), ("beard", "BEARD"), ("moustache", "MOUSTACHE"), ("goatee", "GOATEE")]
TOPS = [("jumpsuit", "ORANGE JUMPSUIT"), ("tee", "T-SHIRT"), ("striped", "STRIPED TEE"), ("tank", "TANK TOP"), ("polo", "POLO"), ("shirt", "BUTTON SHIRT"),
        ("hoodie", "HOODIE"), ("sweater", "SWEATER"), ("dress", "DRESS")]
JACKETS = [("none", "NONE"), ("leather", "LEATHER"), ("denim", "DENIM"), ("bomber", "BOMBER"), ("blazer", "BLAZER"), ("puffer", "PUFFER"), ("jacket", "ZIP JACKET")]
BOTTOMS = [("jeans", "JEANS"), ("trousers", "TROUSERS"), ("sweat", "SWEATPANTS"), ("leggings", "LEGGINGS"), ("shorts", "SHORTS"), ("skirt", "SKIRT"), ("mini", "MINI SKIRT")]
SHOES = [("sneaker", "SNEAKERS"), ("hightop", "HIGH TOPS"), ("boots", "BOOTS"), ("loafer", "LOAFERS"), ("sandal", "SANDALS")]
HATS = [("none", "NONE"), ("cap", "BASEBALL CAP"), ("beanie", "BEANIE"), ("fedora", "FEDORA"), ("bucket", "BUCKET HAT"), ("headband", "HEADBAND"), ("hood", "HOOD UP")]
GLASSES = [("none", "NONE"), ("round", "ROUND"), ("square", "SQUARE"), ("shades", "SHADES"), ("aviator", "AVIATOR")]
ACCS = [("none", "NONE"), ("chain", "GOLD CHAIN"), ("necklace", "NECKLACE"), ("earrings", "EARRINGS"), ("scarf", "SCARF"), ("headphones", "HEADPHONES"),
        ("backpack", "BACKPACK"), ("tie", "TIE"), ("watch", "WATCH")]
BARE = ("shorts", "skirt", "mini", "leggings")
CATS = ["SEX", "NAME", "SKIN", "FACE", "HAIR", "BODY", "TOPS", "JACKETS", "BOTTOMS", "SHOES", "HATS", "GLASSES", "ACCESSORIES"]


def default_spec(sex="f"):
    return {"sex": sex, "name": "", "skin": 1, "eyes": 0, "hair": "short", "hairc": 0, "beard": "none", "height": 0.5, "build": 0.5,
            "top": ["jumpsuit", 4], "jacket": ["none", 1], "bottom": ["jeans", 14], "shoes": ["sneaker", 0], "hat": ["none", 1], "glasses": ["none", 1], "acc": ["none", 5]}


def clean(sp):
    d = default_spec(); 
    if not isinstance(sp, dict): return d
    try:
        d["sex"] = "m" if sp.get("sex") == "m" else "f"
        d["name"] = "".join(c for c in str(sp.get("name", "")).upper() if c.isalnum() or c in " -_")[:12]
        d["skin"] = int(sp.get("skin", 1)) % len(SKINS); d["eyes"] = int(sp.get("eyes", 0)) % len(EYES); d["hairc"] = int(sp.get("hairc", 0)) % len(HAIRC)
        d["height"] = max(0.0, min(1.0, float(sp.get("height", 0.5)))); d["build"] = max(0.0, min(1.0, float(sp.get("build", 0.5))))
        if sp.get("hair") in [h[0] for h in HAIRS]: d["hair"] = sp["hair"]
        if sp.get("beard") in [h[0] for h in BEARDS]: d["beard"] = sp["beard"]
        for k, L in (("top", TOPS), ("jacket", JACKETS), ("bottom", BOTTOMS), ("shoes", SHOES), ("hat", HATS), ("glasses", GLASSES), ("acc", ACCS)):
            v = sp.get(k)
            if isinstance(v, (list, tuple)) and len(v) == 2 and v[0] in [x[0] for x in L]: d[k] = [v[0], int(v[1]) % len(COLS)]
    except Exception: return default_spec()
    return d


def _recolor_leg(p, col, lo=None):
    from fs_people import recolor
    for lg in (p.legL, p.legR):
        if not lg.is_empty(): recolor(lg, col, only=lambda b: b[0] + b[1] + b[2] < 0.95)


def apply(p, sp):
    """(re)build person p (the player's Person) as the custom character described by sp"""
    from fs_people import recolor
    import fs_shaders
    sp = clean(sp); male = sp["sex"] == "m"
    bottom = sp["bottom"][0]; top = sp["top"][0]
    bare = (bottom in BARE or top == "dress") and top != "jumpsuit"
    saved = (p.who, p.outfit); ped0 = p.ped; p.ped = False
    p.who = "daniel" if male else "ana"; p.outfit = ("swim" if male else "bikini") if bare else "default"
    p.model.remove_node(); p._chew_np = None
    try: p.build_model()
    finally: p.who = "ana"; p.outfit = "custom"; p.ped = ped0
    m = p.model; app = p.app
    # ---- body
    sx = 0.93 + 0.14 * sp["build"]; sz = 0.95 + 0.10 * sp["height"]; m.set_scale(sx, sx, sz)
    # ---- skin tone (face, arms, hands, bare legs)
    tone = SKINS[sp["skin"]][1] + (1,)
    for gn in m.find_all_matches("**/+GeomNode"):
        nm = gn.get_name()
        if nm.startswith("skin") or "fingers" in nm or "fist" in nm: gn.set_shader_input("tint", tone)
    ey = m.find("**/eyes")
    if not ey.is_empty(): ey.set_shader_input("tint", EYES[sp["eyes"]][1] + (1,))
    # ---- hair
    hr = m.find("**/hair"); hc = HAIRC[sp["hairc"]][1]; st = sp["hair"]
    if not hr.is_empty():
        if st == "bald": hr.hide()
        else:
            hr.show(); hr.set_shader_input("tint", hc + (1,)); b = hr.get_bounds().get_center()
            f = {"full": (1.07, 1.12, 1.05), "cropped": (0.95, 0.92, 0.9), "short": (1, 1, 1)}.get(st, (0.98, 0.97, 1.0))
            hr.set_scale(*f); hr.set_pos(b[0] * (1 - f[0]), b[1] * (1 - f[1]), b[2] * (1 - f[2]))
            if st in ("long", "curly", "afro", "bun", "ponytail", "mohawk", "pigtails"):
                rgb = tuple(min(1.0, 0.045 * c) for c in hc)
                if st == "afro": hr.hide()
                G.hair_extra(p, st, rgb)
    if male and sp["beard"] != "none": G.beard(p, sp["beard"], tuple(min(1.0, 0.05 * c) for c in hc))
    # ---- garments
    tank = m.find("**/tank"); sleeves = [n for n in m.find_all_matches("**/sleeve*")]; trs = m.find("**/trousers")
    topc = COLS[sp["top"][1]][1]; botc = COLS[sp["bottom"][1]][1]
    def untex(nodes, col):
        for n in nodes:
            if n.is_empty(): continue
            n.set_texture_off(2); n.set_shader_input("use_tex", 0.0); recolor(n, col)
    if top == "jumpsuit" and not bare:
        orange = COLS[sp["top"][1]][1]
        untex([tank] + sleeves, orange); recolor(trs, orange); _recolor_leg(p, orange)
        for nm in ("belt",):
            n = m.find("**/" + nm)
            if not n.is_empty(): recolor(n, tuple(v * 0.7 for v in orange))
        bk = m.find("**/buckle")
        if not bk.is_empty(): bk.hide()
        G.torso  # (collar only)
        ex = G._eyes(p); mm = G.Mesh(); mm.blob((ex[0], -0.06, 1.425), (0.075, 0.07, 0.022), tuple(v * 0.8 for v in orange)); G._put_m(p, "gear_collar", mm)
    else:
        if not bare:
            if bottom in ("jeans", "trousers", "sweat", "leggings"):
                recolor(trs, botc); _recolor_leg(p, botc)
            if top in ("tee", "tank", "polo"):
                untex([tank] + sleeves, topc)
                if top == "tank":
                    for n in sleeves: n.hide()
            elif top == "striped": pass
            else:                                  # shirt / hoodie / sweater: tank tinted under a shell
                untex([tank] + sleeves, topc)
                for n in sleeves: n.hide()
        else:
            if not tank.is_empty(): tank.hide()
            recolor(trs, botc if bottom in BARE else topc)
        shell_tops = ("hoodie", "shirt", "sweater", "polo", "dress", "tee", "tank", "striped") if bare else ("hoodie", "shirt", "sweater")
        if top in shell_tops:
            det = {"hoodie": "hoodie", "shirt": "shirt", "polo": "polo", "dress": "dress"}.get(top)
            hem = 0.95 if top not in ("tee", "tank", "striped") else 1.0
            G.torso(p, topc, hem=hem, male=male, detail=det)
            if top in ("hoodie", "shirt", "sweater"): G.sleeves(p, topc, "long", dark=tuple(v * 0.6 for v in topc) if top == "hoodie" else None)
            elif top in ("tee", "polo", "striped") and bare: G.sleeves(p, topc, "short")
        if bare:
            if bottom == "shorts": G.leg_tubes(p, botc, 0.03, -0.30, 0.098, 0.09)
            elif bottom == "leggings": G.leg_tubes(p, botc, 0.03, -0.80, 0.082, 0.052)
            elif bottom in ("skirt", "mini"): G.skirt(p, botc, 0.5 if bottom == "skirt" else 0.28)
    # ---- jacket
    jk = sp["jacket"][0]
    if jk != "none" and top != "jumpsuit":
        jc = COLS[sp["jacket"][1]][1]
        G.torso(p, jc, hem=0.93, grow=0.03, male=male, detail=jk); G.sleeves(p, jc, "long", grow=0.012)
    # ---- shoes
    sc = COLS[sp["shoes"][1]][1]
    if bare: G.shoes(p, sp["shoes"][0], sc)
    else:
        sk = sp["shoes"][0]
        for lg in (p.legL, p.legR):
            if lg.is_empty(): continue
            recolor(lg, sc, only=lambda b: b[0] + b[1] + b[2] > 2.55)
        if sk in ("boots", "hightop"):
            G.shoes(p, sk, sc)
    for nm in ("ffL", "ffR"):
        n = m.find("**/" + nm)
        if not n.is_empty() and sp["shoes"][0] == "sandal": recolor(n, sc)
    # ---- hats / glasses / accessories
    hk = sp["hat"][0]; G.hat(p, hk, COLS[sp["hat"][1]][1])
    G.glasses(p, sp["glasses"][0], COLS[sp["glasses"][1]][1]); G.accessory(p, sp["acc"][0], COLS[sp["acc"][1]][1])
    p.upper = [c for c in m.get_children() if c.get_name() not in ("legL", "legR")]
    p.cfg_spec = sp
    return p


def random_spec(sex=None):
    r = random.Random(); sex = sex or r.choice("fm"); d = default_spec(sex)
    d["skin"] = r.randrange(len(SKINS)); d["eyes"] = r.randrange(len(EYES)); d["hairc"] = r.randrange(len(HAIRC)); d["hair"] = r.choice([h[0] for h in HAIRS])
    d["build"] = r.random(); d["height"] = r.random()
    if sex == "m": d["beard"] = r.choice([b[0] for b in BEARDS])
    d["top"] = [r.choice([t[0] for t in TOPS if t[0] != "jumpsuit"]), r.randrange(len(COLS))]
    d["bottom"] = [r.choice([b[0] for b in BOTTOMS]), r.randrange(len(COLS))]
    d["jacket"] = [r.choice([j[0] for j in JACKETS]), r.randrange(len(COLS))]
    d["shoes"] = [r.choice([s[0] for s in SHOES]), r.randrange(len(COLS))]
    d["hat"] = [r.choice([h[0] for h in HATS]), r.randrange(len(COLS))]; d["glasses"] = [r.choice([h[0] for h in GLASSES]), 1]; d["acc"] = [r.choice([h[0] for h in ACCS]), r.randrange(len(COLS))]
    return d


NAMES_FALLBACK = ["ALEX", "JORDAN", "SKYLER", "RILEY", "MORGAN", "CASEY"]


class Creator:
    """full-screen creator: 3D preview of the player's own character + tabs on the right"""
    def __init__(self, g, spec, done, first=False, spot=None, title="CREATE YOUR CHARACTER"):
        self.g = g; self.app = g.app; self.done = done; self.spec = clean(spec); self.first = first; self.cat = "SEX"; self.ui = None; self.rot = 0.0
        self.title = title
        me = g.me(); self.saved = (me.x, me.y, me.h, me.np.get_z()); self.spot = spot or (me.x, me.y)
        g.arsenal.unequip(); g.paused = True; g.creator = self
        a = self.app
        self.hidden = [n for n in (a.a2dTopLeft, a.a2dTopRight, a.a2dBottomLeft, a.a2dBottomRight, a.a2dBottomCenter) if not n.is_hidden()]
        for n in self.hidden: n.hide()
        me.x, me.y = self.spot; me.h = 180.0; me.sync(); me.walk_anim(0.016, 0.0)
        apply(me, self.spec); self.build_ui()
        a.task_mgr.add(self.tick, "creator-cam")

    # ---------------------------------------------------------------- ui
    def build_ui(self):
        if self.ui: self.ui.destroy()
        a = self.app; sp = self.spec
        o = self.ui = DirectFrame(parent=a.a2dRightCenter, frameColor=(0, 0, 0, 0), pos=(-0.62, 0, 0))
        edge = (0.2, 1.0, 0.45, 1)
        U.panel(o, -0.6, 0.6, -0.93, 0.93, edge=edge)
        U.text(o, "STARGAZE ONLINE EX", (0, 0.86), 0.04, fg=edge); U.text(o, self.title, (0, 0.8), 0.034, font=U.FONT_PLAIN)
        for k, c in enumerate(CATS):
            U.button(o, c, (-0.37 + (k % 3) * 0.37, 0.72 - (k // 3) * 0.075), self.set_cat, w=0.175, h=0.03, scale=0.026, extra=[c], edge=edge if c == self.cat else (0.4, 0.4, 0.5, 1))
        y0 = 0.72 - 5 * 0.075 - 0.02
        items = None; key = None; cols = None
        c = self.cat
        if c == "SEX":
            for k, (v, lab) in enumerate((("f", "FEMALE"), ("m", "MALE"))):
                U.button(o, lab, (-0.26 + k * 0.52, y0 - 0.1), self.set_sex, w=0.24, h=0.06, scale=0.04, extra=[v], edge=edge if sp["sex"] == v else (0.4, 0.4, 0.5, 1))
            U.text(o, "Pick a body, then style everything else.\nYou start in the ORANGE JUMPSUIT.", (0, y0 - 0.26), 0.03, font=U.FONT_PLAIN)
        elif c == "NAME":
            U.text(o, "TYPE YOUR NAME", (0, y0 - 0.05), 0.034, fg=edge)
            self.entry = DirectEntry(parent=o, initialText=sp["name"], scale=0.06, width=10, numLines=1, pos=(-0.4, 0, y0 - 0.15), text_fg=(1, 1, 1, 1), frameColor=(0.05, 0.1, 0.07, 1),
                                     command=self.set_name, focusOutCommand=lambda: self.set_name(self.entry.get()), focus=0, text_font=U.FONT_PLAIN, relief=DGG.FLAT, frameSize=(-0.2, 8.2, -0.5, 1.2))
            U.button(o, "RANDOM NAME", (0, y0 - 0.4), self.random_name, w=0.25, h=0.045, scale=0.032)
            U.text(o, "Up to 12 letters. It shows over your head\nand in the join screen.", (0, y0 - 0.55), 0.028, font=U.FONT_PLAIN)
        elif c == "SKIN": items = [(str(i), n) for i, (n, _) in enumerate(SKINS)]; key = "skin"; cols = [SKINS[i][1] for i in range(len(SKINS))]
        elif c == "FACE":
            self.grid(o, [(str(i), n) for i, (n, _) in enumerate(EYES)], "EYE COLOUR", y0, "eyes", 4)
            if sp["sex"] == "m": self.grid(o, [(b[0], b[1]) for b in BEARDS], "FACIAL HAIR", y0 - 0.34, "beard", 3)
        elif c == "HAIR":
            self.grid(o, HAIRS, "STYLE", y0, "hair", 3); self.swatches(o, "HAIR COLOUR", y0 - 0.46, [h[1] for h in HAIRC], "hairc", scale=0.2, names=[h[0] for h in HAIRC])
        elif c == "BODY":
            for k, (lab, key2) in enumerate((("HEIGHT", "height"), ("BUILD", "build"))):
                yy = y0 - 0.08 - k * 0.2; U.text(o, lab, (0, yy), 0.034, fg=edge)
                U.button(o, "-", (-0.4, yy - 0.07), self.nudge, w=0.07, h=0.04, scale=0.05, extra=[key2, -0.1]); U.button(o, "+", (0.4, yy - 0.07), self.nudge, w=0.07, h=0.04, scale=0.05, extra=[key2, 0.1])
                DirectFrame(parent=o, frameColor=(0.15, 0.2, 0.17, 1), frameSize=(-0.28, 0.28, yy - 0.085, yy - 0.055)); DirectFrame(parent=o, frameColor=edge, frameSize=(-0.28, -0.28 + 0.56 * sp[key2], yy - 0.085, yy - 0.055))
        elif c in ("TOPS", "JACKETS", "BOTTOMS", "SHOES", "HATS", "GLASSES", "ACCESSORIES"):
            lst, k = {"TOPS": (TOPS, "top"), "JACKETS": (JACKETS, "jacket"), "BOTTOMS": (BOTTOMS, "bottom"), "SHOES": (SHOES, "shoes"), "HATS": (HATS, "hat"),
                      "GLASSES": (GLASSES, "glasses"), "ACCESSORIES": (ACCS, "acc")}[c]
            self.grid(o, lst, c, y0, k, 3, wardrobe=True)
            if sp[k][0] != "none": self.swatches(o, "COLOUR", y0 - 0.12 - 0.075 * ((len(lst) + 2) // 3) - 0.04, [x[1] for x in COLS], k, names=[x[0] for x in COLS], wardrobe=True)
            if k == "bottom" and sp["top"][0] == "jumpsuit": U.text(o, "(the JUMPSUIT covers your legs - pick another top to see these)", (0, -0.62), 0.024, font=U.FONT_PLAIN, fg=(1, 0.85, 0.4, 1))
        if items is not None:
            self.swatches(o, "SKIN TONE", y0 - 0.05, cols, key, names=[n for n, _ in SKINS], scale=0.3)
        # bottom row
        U.button(o, "RANDOM", (-0.4, -0.74), self.randomise, w=0.17, h=0.045, scale=0.032, edge=(1.0, 0.75, 0.2, 1))
        U.button(o, "ORANGE JUMPSUIT", (0.0, -0.74), self.reset_jumpsuit, w=0.2, h=0.045, scale=0.028, edge=(1.0, 0.5, 0.1, 1))
        U.button(o, "<", (-0.52, -0.84), self.turn, w=0.06, h=0.04, scale=0.04, extra=[-30]); U.button(o, ">", (-0.4, -0.84), self.turn, w=0.06, h=0.04, scale=0.04, extra=[30])
        U.button(o, "DONE", (0.27, -0.84), self.finish, w=0.3, h=0.05, scale=0.04, edge=edge)
        U.text(o, "Typed name: " + (sp["name"] or "-"), (0.0, -0.64) if not (c == "BOTTOMS" and sp["top"][0] == "jumpsuit") else (0, -0.68), 0.024, font=U.FONT_PLAIN, fg=(0.7, 0.9, 0.75, 1))

    def grid(self, o, lst, title, y, key, ncol, wardrobe=False):
        U.text(o, title, (0, y), 0.032, fg=(0.2, 1.0, 0.45, 1)); sp = self.spec
        for k, (v, lab) in enumerate(lst):
            cur = (sp[key][0] == v) if wardrobe else (str(sp[key]) == v)
            x = -0.38 + (k % ncol) * 0.38; yy = y - 0.075 - (k // ncol) * 0.07
            U.button(o, lab, (x, yy), self.pick, w=0.175, h=0.028, scale=0.024, extra=[key, v, wardrobe], edge=(0.2, 1.0, 0.45, 1) if cur else (0.4, 0.4, 0.5, 1))

    def swatches(self, o, title, y, cols, key, names=None, scale=0.2, wardrobe=False):
        U.text(o, title, (0, y), 0.03, fg=(0.2, 1.0, 0.45, 1)); sp = self.spec
        n = len(cols); per = 8
        for k, c in enumerate(cols):
            x = -0.5 + (k % per) * 0.145; yy = y - 0.07 - (k // per) * 0.075
            cur = (sp[key][1] == k) if wardrobe else (sp[key] == k)
            b = U.button(o, "", (x, yy), self.pick_col, w=0.052, h=0.03, extra=[key, k, wardrobe], col=tuple(c) + (1,), edge=(1, 1, 1, 1) if cur else (0.15, 0.15, 0.18, 1))
        cur_i = sp[key][1] if wardrobe else sp[key]
        if names: U.text(o, names[cur_i % len(names)], (0, y - 0.07 - ((n + per - 1) // per) * 0.075 - 0.01), 0.026, font=U.FONT_PLAIN)

    # ---------------------------------------------------------------- actions
    def refresh(self, rebuild=True):
        apply(self.g.me(), self.spec)
        if rebuild: self.build_ui()

    def set_cat(self, c): self.cat = c; self.build_ui()
    def set_sex(self, v):
        if self.spec["sex"] != v:
            self.spec["sex"] = v
            if v == "f": self.spec["beard"] = "none"
            self.refresh()
    def set_name(self, t): self.spec["name"] = "".join(ch for ch in str(t).upper() if ch.isalnum() or ch in " -_")[:12]; self.build_ui()
    def random_name(self): self.spec["name"] = random.choice(NAMES_FALLBACK + ["REX", "NOVA", "ZED", "MAYA", "JUNO", "KAI"]); self.build_ui()
    def nudge(self, key, d): self.spec[key] = max(0.0, min(1.0, self.spec[key] + d)); self.refresh()
    def pick(self, key, v, wardrobe):
        if wardrobe: self.spec[key][0] = v
        elif key in ("skin", "eyes"): self.spec[key] = int(v)
        else: self.spec[key] = v
        self.refresh()
    def pick_col(self, key, k, wardrobe):
        if wardrobe: self.spec[key][1] = k
        else: self.spec[key] = k
        self.refresh()
    def randomise(self):
        nm = self.spec["name"]; self.spec = random_spec(); self.spec["name"] = nm; self.refresh()
    def reset_jumpsuit(self):
        d = default_spec(self.spec["sex"]); d.update({k: self.spec[k] for k in ("name", "skin", "eyes", "hair", "hairc", "beard", "height", "build")}); self.spec = d; self.refresh()
    def turn(self, d): self.rot += d

    def tick(self, task):
        me = self.g.me(); a = self.app; close = self.cat in ("FACE", "HAIR", "HATS", "GLASSES")
        me.h = (180.0 + self.rot) % 360; me.sync()
        x, y = self.spot; dist = 1.35 if close else 3.4; z = 1.55 if close else 1.05
        a.camera.set_pos(x, y - dist, z + 0.08); a.camera.look_at(x - (0.4 if not close else 0.25), y, z - (0.0 if close else 0.05)); a.camLens.set_fov(32 if close else 42)
        return task.cont

    def finish(self):
        if not self.spec["name"]: self.spec["name"] = random.choice(NAMES_FALLBACK)
        self.close(); self.done(self.spec)

    def close(self):
        self.app.task_mgr.remove("creator-cam")
        if self.ui: self.ui.destroy(); self.ui = None
        for n in self.hidden: n.show()
        self.g.paused = False; self.g.creator = None; self.app.camLens.set_fov(70); self.g.cam_pos = None
