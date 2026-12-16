import re
s = open("fs_vehicle.py", encoding="utf-8").read()
i0 = s.index("SPECS = {"); i1 = s.index("_models = {}")
new = '''SPECS = {   # accel m/s2, vmax m/s, grip, mass, half length, half width, roof height, seat x   (EMBLADE STARGAZE lineup - all names invented)
    "evo":    dict(acc=13.0, vmax=71.0, grip=8.6, mass=1750, hl=2.50, hw=1.0, roof=1.31, name="RAZORBACK SS"),         # muscle car
    "gts":    dict(acc=13.8, vmax=75.0, grip=9.6, mass=1380, hl=2.18, hw=0.98, roof=1.10, name="VESPERA GT"),          # sports coupe
    "coupe":  dict(acc=11.0, vmax=65.0, grip=8.4, mass=1400, hl=2.30, hw=0.93, roof=1.27, name="ORIOLE S"),            # personal coupe
    "sedan":  dict(acc=8.5, vmax=54.0, grip=7.0, mass=1550, hl=2.48, hw=0.93, roof=1.41, name="HALCYON LX"),           # sedan
    "taxi":   dict(acc=8.0, vmax=52.0, grip=7.0, mass=1600, hl=2.47, hw=0.90, roof=1.64, name="LINDEN CAB"),           # yellow cab
    "police": dict(acc=11.5, vmax=70.0, grip=8.5, mass=1800, hl=2.52, hw=0.97, roof=1.52, name="VANGUARD CRUISER"),    # police cruiser
    "hatch":  dict(acc=8.5, vmax=49.0, grip=7.5, mass=1100, hl=1.86, hw=0.85, roof=1.54, name="SPARROW"),              # compact
    "kei":    dict(acc=8.0, vmax=50.0, grip=6.5, mass=2100, hl=2.67, hw=1.01, roof=1.80, name="DROVER PICKUP"),        # pickup
    "suv":    dict(acc=8.0, vmax=53.0, grip=6.6, mass=2400, hl=2.62, hw=1.03, roof=1.98, name="GRANDVIEW XL"),         # big SUV
    "van":    dict(acc=6.0, vmax=42.0, grip=6.0, mass=2500, hl=2.80, hw=1.0, roof=2.45, name="HAULMASTER"),            # box van
    "ambulance": dict(acc=9.0, vmax=56.0, grip=7.0, mass=2500, hl=2.80, hw=1.0, roof=2.45, name="HAULMASTER MEDIC"),
}
TRAFFIC_KINDS = ["sedan", "taxi", "taxi", "taxi", "hatch", "suv", "van", "coupe", "kei", "taxi", "evo", "suv", "sedan", "sedan", "gts", "taxi"]
TRAFFIC_COLS = [(0.06, 0.06, 0.07), (0.82, 0.83, 0.86), (0.45, 0.47, 0.50), (0.05, 0.08, 0.20), (0.55, 0.06, 0.08),
                (0.92, 0.92, 0.94), (0.08, 0.22, 0.18), (0.62, 0.60, 0.54), (0.10, 0.10, 0.12), (0.30, 0.32, 0.36),
                (0.78, 0.78, 0.80), (0.04, 0.05, 0.10), (0.35, 0.18, 0.10), (0.20, 0.30, 0.52), (0.88, 0.88, 0.86)]
'''
s = s[:i0] + new + s[i1:]
s = s.replace('random.choice(["新光", "灯", "港", "桜"])', 'random.choice(["NYC", "EMB", "STG", "NY"])')
open("fs_vehicle.py", "w", encoding="utf-8", newline="\n").write(s)
g = open("fs_game.py", encoding="utf-8").read()
g = g.replace('if kind == "police": paint = (0.92, 0.92, 0.94)', 'if kind == "police": paint = (0.04, 0.05, 0.09)')
g = g.replace('paint = (0.95, 0.75, 0.1)', 'paint = (0.98, 0.78, 0.05)')
g = re.sub(r'CAR_TYPES = \{.*?\}\n', 'CAR_TYPES = {"evo": "Muscle car  * RECOMMENDED *", "gts": "Sports coupe", "coupe": "Personal coupe", "sedan": "Sedan (4-door)", "hatch": "Compact hatchback", "kei": "Pickup truck", "suv": "Big SUV", "van": "Box van", "taxi": "Yellow cab", "police": "Police cruiser"}\n', g, flags=re.S)
g = g.replace('("SAKURA", (0.95, 0.35, 0.62))', '("ROSE", (0.95, 0.35, 0.62))')
open("fs_game.py", "w", encoding="utf-8", newline="\n").write(g)
