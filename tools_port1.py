"""one-off port script (Shine -> EMBLADE STARGAZE): global brand / place renames in the python sources. Applied once."""
import re, glob, os
SKIP = ("tools_", "make_", "test/")
subs = [
 ("ファイアアウト・シャイン / ", ""), ("FIREOUT SHINE", "EMBLADE STARGAZE"), ("fireout-shine", "emblade-stargaze"), ("fireout_shine", "emblade_stargaze"), ("FIREOUT FRAME", "STARGAZE FRAME"),
 ("FIREOUT", "STARGAZE"),
 ("SHINE ONLINE", "STARGAZE ONLINE"), ("SHINE SFC 27", "STARGAZE SFC 27"), ("SHINE TOKYO FC", "STARGAZE FC"), ("SHINE 24", "STARGAZE 24"),
 ("SHINE-", "STAR-"), ("HIKARI BEACH UNITED", "MIDTOWN UNITED"), ("SAKURA HILL ROVERS", "MAPLE HILL ROVERS"), ("KUROGANE ATHLETIC", "DOCKSIDE ATHLETIC"), ("AKARI WANDERERS", "UPTOWN WANDERERS"),
 ("NEON TOKYO NEWS", "STARGAZE NEWS"), ("NEON TOKYO WEATHER", "STARGAZE WEATHER"), ("Neon Tokyo News", "Stargaze News"), ("Neon Tokyo web", "Stargaze web"), ("Neon Tokyo", "Stargaze"),
 ("neontokyo.jp", "stargaze.web"), ("TOKYO NEON PD", "CITY POLICE"), ("TOKYO FRAME", "NEW YORK FRAME"), ("TOKYO", "NEW YORK"), ("Tokyo", "New York"),
 ("HIKARI BEACH", "HARBOR BEACH"), ("Hikari Beach", "Harbor Beach"), ("HIKARI BANK", "HARBOR BANK"), ("HIKARI", "HARBOR"), ("Hikari", "Harbor"),
 ("SHINKO CROSSING", "STARGAZE SQUARE"), ("Shinko Crossing", "Stargaze Square"), ("SHINKO TOWER", "STARGAZE TOWER"), ("Shinko Tower", "Stargaze Tower"), ("SHINKO WARD", "MIDTOWN"), ("Shinko Ward", "Midtown"),
 ("SHINKO", "STARGAZE"), ("Shinko", "Stargaze"), ("AKARI-CHO", "UPTOWN"), ("AKARI AVENUE", "UPTOWN AVENUE"), ("KUROGANE DOCKS", "THE DOCKS"), ("TOWER HILL", "SKYLINE HEIGHTS"), ("SAKURADAI", "MAPLE PARK"), ("Sakuradai", "Maple Park"),
 ("SAKURA BAYSIDE", "MAPLE BAYSIDE"), ("SPRING SAKURA", "SPRING BLOOM"), ("SAKURA DRIVE", "BLOOM DRIVE"), ("HANAMI PHOTO", "BLOSSOM PHOTO"), ("Hanami Park", "Maple Park"), ("MOMIJI PHOTO", "FOLIAGE PHOTO"), ("the Sakura district", "Maple Park"), ("cherry blossoms", "spring blossoms"),
 ("JP TAXI", "CITY CAB"), ("KAZAN SUPPLY", "LIBERTY SUPPLY"), ("FRGARAGE", "STAR GARAGE"), ("ENERASTIC MG EVO SEDAN", "RAZORBACK SS"), ("ENERASTIC SEDAN EVO", "RAZORBACK SS"),
 ("ANA & DANIEL'S HOUSE", "LEVSKI'S HOUSE"), ("Ana and Daniel's house", "Levski's house"),
 ("¥", "$"),
]
for f in sorted(glob.glob("*.py")):
    if f.startswith(SKIP): continue
    s = open(f, encoding="utf-8").read(); o = s
    for a, b in subs: s = s.replace(a, b)
    s = re.sub(r"\bANA's\b", "LEVSKI's", s); s = re.sub(r"\bANA\b", "LEVSKI", s); s = re.sub(r"\bAna's\b", "Levski's", s); s = re.sub(r"\bAna\b", "Levski", s)
    if s != o: open(f, "w", encoding="utf-8", newline="\n").write(s); print("edited", f)
os.rename("fireout_shine.py", "emblade_stargaze.py")
