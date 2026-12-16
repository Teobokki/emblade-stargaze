"""EMBLADE STARGAZE pranks: jokes, THROW PAPER BAG, SAMURAI CHOPSTICK poke / smack with escalating smack rules (city + prison)."""
import math, random
import es_react as R
from direct.showbase.ShowBaseGlobal import globalClock

# (title, joke, guard reaction)
JOKES = [
    ("THE SCARECROW", "Why did the scarecrow get promoted? He was outstanding in his field.", "laugh"),
    ("FACIAL HAIR", "I used to hate facial hair... but then it grew on me.", "eyeroll"),
    ("TRUSTY ATOMS", "Why don't scientists trust atoms? Because they make up everything.", "eyeroll"),
    ("SKELETONS", "Why don't skeletons fight each other? They don't have the guts.", "laugh"),
    ("NACHO CHEESE", "What do you call cheese that isn't yours? Nacho cheese.", "laugh"),
    ("THE PENCIL", "I told my cellmate a pencil joke. It had no point.", "annoyed"),
    ("THE LADDER", "Why did the inmate bring a ladder to lunch? He heard the food was on another level.", "laugh"),
    ("TIME FLIES", "Time flies like an arrow. Fruit flies like a banana.", "annoyed"),
    ("ESPRESSO", "I had a joke about espresso, but it was too intense.", "eyeroll"),
    ("ANTI-GRAVITY", "I'm reading a book about anti-gravity. It's impossible to put down.", "laugh"),
    ("ELEVATORS", "I'm scared of elevators, so I'm taking steps to avoid them.", "eyeroll"),
    ("THE BAKER", "Why did the baker go to work early? He kneaded the dough.", "annoyed"),
    ("FAKE NOODLE", "What do you call a fake noodle? An impasta.", "laugh"),
    ("SAD MATHS", "Why was the maths book sad? It had too many problems.", "eyeroll"),
    ("STICKY BEES", "Why do bees have sticky hair? Honeycombs.", "laugh"),
    ("TWO PAIRS", "Why did the golfer bring two pairs of trousers? In case he got a hole in one.", "annoyed"),
    ("DE-BRIE", "Did you hear about the cheese factory explosion? There was nothing left but de-brie.", "laugh"),
    ("PARROT", "What's orange and sounds like a parrot? A carrot.", "laugh"),
    ("SUNRISE", "I stayed up all night wondering where the sun went. Then it dawned on me.", "laugh"),
    ("MYSTERY MEAT", "What's the best thing about the lunchroom? The exit.", "annoyed"),
]
POKE_LINES = ["Oi!", "Oi! Watch it!", "Oi, mate! Hands to yourself.", "Hey! What was that for?"]
WARN = "That's your warning. Do it again and you're nicked."
SMACK_LINES = ["Right, that's it!", "Assaulting an officer? Bold.", "That's two. You're in trouble now.", "Oh, you've done it now!"]


def state(g):
    if not hasattr(g, "_pr"): g._pr = {"smacks": 0, "since": 0.0, "prev_heat": 0, "sched": []}
    return g._pr


def smack_table():
    """stars added by the n-th smack: 1st = warning only, then n-1 stars each time (cap 7 total)"""
    return {n: 0 if n == 1 else n - 1 for n in range(1, 9)}


def tick(g, dt):
    s = state(g)
    for it in list(s["sched"]):
        it[0] -= dt
        if it[0] <= 0: s["sched"].remove(it); it[1]()
    if g.heat == 0 and s["prev_heat"] > 0: s["smacks"] = 0
    s["prev_heat"] = g.heat
    if g.heat == 0 and s["smacks"] > 0:
        s["since"] += dt
        if s["since"] > 120.0: s["smacks"] = 0
    R.update(g, dt)


def later(g, t, fn): state(g)["sched"].append([t, fn])


def targets(g):
    """everyone you can prank: patrol / chasing officers + prison guards"""
    out = []
    try:
        import es_wanted
        s = es_wanted._st(g); out += s["foot"] + s.get("beat", [])
    except Exception: pass
    pr = getattr(g, "prison", None)
    if pr: out += pr.get("guards", [])
    return out


def nearest(g, me, r=2.8):
    best = None; fx, fy = -math.sin(math.radians(me.h)), math.cos(math.radians(me.h))
    for t in targets(g):
        dx, dy = t.x - me.x, t.y - me.y; d = math.hypot(dx, dy)
        if d < r and (dx * fx + dy * fy > -0.2 * d or d < 1.2) and (best is None or d < best[0]): best = (d, t)
    return best[1] if best else None


def _face(me, t):
    me.h = math.degrees(math.atan2(-(t.x - me.x), t.y - me.y))
    t.p.h = math.degrees(math.atan2(-(me.x - t.x), me.y - t.y)); t.p.sync()


def poke(g, t):
    me = g.me(); g.app.sfx("swing", 0.4); R.react(g, me, "poke", 0.45); later(g, 0.45, lambda: R.stop(g, me))
    if t is None: return
    _face(me, t); later(g, 0.2, lambda: (R.react(g, t.p, "flinch"), R.say(g, t.p, random.choice(POKE_LINES), 2.0)))


def smack(g, t):
    me = g.me(); s = state(g); g.app.sfx("hit", 0.5); R.react(g, me, "smack", 0.5); later(g, 0.5, lambda: R.stop(g, me))
    if t is None: return
    _face(me, t); s["smacks"] += 1; s["since"] = 0.0; n = s["smacks"]; stars = smack_table().get(min(n, 8), 7)
    def hit():
        R.react(g, t.p, "rub", 1.9)
        if n == 1:
            R.say(g, t.p, WARN, 3.6, style="warn", size=0.15); g.toast("WARNING  -  that's your one warning", 3.0); g.app.sfx("heat", 0.4)
        else:
            R.say(g, t.p, random.choice(SMACK_LINES), 2.6, style="warn")
            g.add_heat(stars, "Smacked an officer!  (smack #%d: +%d star%s)" % (n, stars, "" if stars == 1 else "s"))
            adopt(g, t)
    later(g, 0.25, hit)


def adopt(g, t):
    """an attacked beat cop / guard joins the chase"""
    try:
        import es_wanted
        s = es_wanted._st(g)
        if t in s.get("beat", []): s["beat"].remove(t); s["foot"].append(t)
    except Exception: pass


def tell_joke(g, t, idx=None):
    me = g.me()
    if idx is None: idx = random.randrange(len(JOKES))
    title, text, kind = JOKES[idx]
    if t is not None: _face(me, t)
    R.say(g, me, text, 5.2, size=0.12); R.react(g, me, "joke", 2.6)
    g.app.sfx("click", 0.4)
    def react():
        if t is None: return
        R.react(g, t.p, kind, 2.4)
        R.say(g, t.p, {"laugh": "HA HA HA!  Good one.", "eyeroll": "...Really?", "annoyed": "Not funny."}[kind], 2.6, style="warn" if kind == "annoyed" else "speech")
    later(g, 2.4, react)


def throw_bag(g, t):
    from fs_avatar import Mesh
    from fs_miyo import shade
    me = g.me(); app = g.app
    if t is not None: _face(me, t)
    R.react(g, me, "throw", 1.0); g.app.sfx("swing", 0.5)
    tx, ty = (t.x, t.y) if t is not None else (me.x - math.sin(math.radians(me.h)) * 4, me.y + math.cos(math.radians(me.h)) * 4)
    def launch():
        m = Mesh(); col = (0.62, 0.46, 0.28)
        for (x, y, z, rx, ry, rz) in ((0, 0, 0, 0.09, 0.07, 0.11), (0.05, 0.02, 0.04, 0.06, 0.05, 0.07), (-0.04, -0.02, 0.05, 0.05, 0.05, 0.06), (0.0, 0.0, 0.13, 0.05, 0.04, 0.03)):
            m.blob((x, y, z), (rx, ry, rz), col, 8, 6)
        bag = shade(app.render.attach_new_node(m.node("bag")), app, 0.05, 0.2)
        x0, y0 = me.x + (-math.sin(math.radians(me.h))) * 0.4, me.y + math.cos(math.radians(me.h)) * 0.4; z0 = 1.45
        pr = {"t": 0.0}
        def fly(task):
            pr["t"] += min(0.05, globalClock.get_dt()); u = pr["t"] / 0.75
            if u < 1.0:
                x = x0 + (tx - x0) * u; y = y0 + (ty - y0) * u; z = z0 + (1.2 - z0) * u + 1.3 * math.sin(math.pi * u)
                bag.set_pos(x, y, z); bag.set_hpr(u * 900, u * 700, 0); return task.cont
            # hit: drop to the floor with a small bounce
            v = pr.setdefault("v", 1.8); pr.setdefault("z", 1.1); pr["v"] -= 11 * 0.016; pr["z"] += pr["v"] * 0.016
            if pr["z"] <= 0.07: pr["z"] = 0.07; pr["v"] = abs(pr["v"]) * 0.35 if abs(pr["v"]) > 0.6 else 0.0
            bag.set_pos(tx + 0.1, ty + 0.1, pr["z"])
            if pr["v"] == 0.0 and pr["z"] <= 0.07: pr["k"] = pr.get("k", 0) + 1
            if pr.get("k", 0) > 150: bag.remove_node(); return task.done
            return task.cont
        app.task_mgr.add(fly, "bag-fly")
        if t is not None:
            later(g, 0.78, lambda: (R.react(g, t.p, "slight_laugh", 1.2), R.say(g, t.p, "ha.", 1.0, size=0.12)))
            later(g, 1.9, lambda: R.say(g, t.p, "No littering, mate.", 3.2))
    later(g, 0.42, launch)
