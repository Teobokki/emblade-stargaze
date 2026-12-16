def rd(f): return open(f, encoding="utf-8").read()
e = rd("emblade_stargaze.py")
def rep(s, a, b):
    if a not in s: print("MISSING", a[:70]); return s
    return s.replace(a, b, 1)
e = rep(e, '''("Tab (hold) / wheel", "Weapon wheel / cycle weapons"),
                ("Right / Left mouse", "Aim (over-shoulder) / attack"),''', '''("TAB  /  W", "TAB opens the weapon wheel; it stays open until W closes it (W is consumed)"),
                ("U", "Character wheel (story / ONLINE EX) - stays open until U closes it"),
                ("Left / Right mouse", "Attack / aim  -  SAMURAI CHOPSTICK: POKE / SMACK"), ("F / V near a cop", "Chopstick POKE / SMACK (in prison F = joke or poke, V = PRANK MENU or smack)"),''')
e = rep(e, '''("Gamepad", "Triggers drive, left stick steers, A enter/exit, RB handbrake")]''', '''("Gamepad", "Triggers drive, stick steers, A enter/exit, RB handbrake, LB = U wheel, D-pad down = weapon wheel (open / close)")]''')
e = rep(e, "U.text(o, a, (-0.3, 0.58 - k * 0.068), 0.032, fg=U.CYAN, align=TextNode.A_right)", "U.text(o, a, (-0.3, 0.6 - k * 0.058), 0.03, fg=U.CYAN, align=TextNode.A_right)")
e = rep(e, "U.text(o, b, (-0.25, 0.58 - k * 0.068), 0.031, align=TextNode.A_left, font=U.FONT_PLAIN)", "U.text(o, b, (-0.25, 0.6 - k * 0.058), 0.028, align=TextNode.A_left, font=U.FONT_PLAIN)")
open("emblade_stargaze.py", "w", encoding="utf-8", newline="\n").write(e)
r = rd("es_react.py")
r = r.replace('''        elif k == "poke":''', '''        elif k == "wave":
            p.set_arms((-165, 10), (0, 3), (-20 + 25 * math.sin(t * 9), 0), (-8, 0))
        elif k == "handsup":
            p.set_arms((-170, 14), (-170, 14), (-10, 0), (-10, 0)); m.set_z(0.02 * abs(math.sin(t * 4)))
        elif k == "clap":
            u = abs(math.sin(t * 7)); p.set_arms((-55, 4 + 12 * u), (-55, 4 + 12 * u), (-70, 0), (-70, 0))
        elif k == "flex":
            p.set_arms((-20, 55), (-20, 55), (-125, 0), (-125, 0)); m.set_z(0.015 * abs(math.sin(t * 6)))
        elif k == "shrug":
            e2 = math.sin(min(1.0, t / 0.5) * math.pi); p.set_arms((-25 * e2, 30 * e2), (-25 * e2, 30 * e2), (-60 * e2, 0), (-60 * e2, 0)); m.set_z(0.03 * e2)
        elif k == "dance":
            p.set_arms((-100 + 60 * math.sin(t * 6), 20), (-100 - 60 * math.sin(t * 6), 20), (-30, 0), (-30, 0)); m.set_z(0.05 * abs(math.sin(t * 6))); m.set_h(180 + 25 * math.sin(t * 3))
        elif k == "poke":''', 1)
r = r.replace('"flinch": 0.8, "rub": 1.8,', '"flinch": 0.8, "rub": 1.8,')
open("es_react.py", "w", encoding="utf-8", newline="\n").write(r)
