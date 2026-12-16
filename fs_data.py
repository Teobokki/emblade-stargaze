"""Static game data for EMBLADE STARGAZE. All names / sign texts are original and fictional."""
TITLE_JP = ""
TITLE_EN = "EMBLADE STARGAZE"
DISTRICT_JP = ""
DISTRICT_EN = "MIDTOWN - STARGAZE SQUARE"

# made-up shop / signboard texts (fictional, no real businesses)
SIGNS_H = ["CORNER DELI", "HOTEL MERIDIAN", "COFFEE & BAGELS", "BROADWAY THEATRE", "PIZZA SLICE", "KARAOKE LOUNGE", "24H PHARMACY", "BOOKS & MORE",
           "OYSTER BAR", "ELECTRONICS", "THE GRAND HOTEL", "STEAKHOUSE", "BREWING CO.", "DINER", "BOWLING", "FITNESS GYM",
           "STARGAZE 24", "LOUNGE", "DAY SPA", "JAZZ CLUB", "NOODLE HOUSE", "SKY BAR", "PHOTO STUDIO", "ARCADE",
           "AUTO GARAGE", "TAXI STAND", "CINEMA", "HOT DOGS", "SUNRISE CAFE", "CITY MALL", "IRISH PUB", "HYPER NIGHT"]
SIGNS_V = ["HOTEL", "DELI", "CAFE", "THEATRE", "PIZZA", "BAR", "DRUGS", "BOOKS",
           "DINER", "GYM", "SPA", "JAZZ", "PUB", "MOTEL", "LIQUOR", "BANK",
           "OPEN", "SHOES", "TAILOR", "CINEMA", "BAGELS", "ARCADE", "NEWS", "TACOS",
           "STEAK", "SUSHI", "VINYL", "BIKES", "FLORIST", "TIRES", "PARKING", "STARGAZE"]
NEON = [(1.0, 0.18, 0.55), (0.15, 0.85, 1.0), (1.0, 0.55, 0.1), (0.75, 0.25, 1.0), (0.2, 1.0, 0.45),
        (1.0, 0.9, 0.2), (1.0, 0.2, 0.2), (0.3, 0.45, 1.0)]

# UI strings that use Japanese glyphs (used to subset the JP font)
UI_JP = []

HEROINE = "LEVSKI"
HEROINE_JP = ""

CARS = {
    "player": {"name": "STAR RUNNER", "jp": "", "body": (0.06, 0.06, 0.08), "accent": (1.0, 0.18, 0.55)},
    "rival1": {"name": "RAZORBACK SS", "jp": "", "body": (0.9, 0.85, 0.15), "accent": (0.15, 0.85, 1.0)},
    "rival2": {"name": "VESPERA GT", "jp": "", "body": (0.85, 0.25, 0.05), "accent": (1.0, 0.9, 0.2)},
    "rival3": {"name": "ORIOLE S", "jp": "", "body": (0.10, 0.25, 0.85), "accent": (0.75, 0.25, 1.0)},
}
PAINTS = [("ONYX", (0.05, 0.05, 0.07)), ("ROSE", (0.95, 0.35, 0.62)), ("HARBOR TEAL", (0.05, 0.65, 0.70)),
          ("CRIMSON", (0.75, 0.04, 0.08)), ("PEARL", (0.88, 0.88, 0.92)), ("VOLT", (0.75, 0.95, 0.10)),
          ("VIOLET", (0.40, 0.12, 0.85)), ("SUNSET", (1.0, 0.45, 0.08))]

# ---------------- world layout
N_BLOCKS = 8; PITCH = 100.0; ROAD_W = 22.0; SIDEWALK = 4.0
CITY_MIN = -400.0; CITY_MAX = 400.0
STADIUM = (505.5, 166.5, 601.5, 298.5)       # v1.0.5 STARGAZE SFC 27 STADIUM footprint (Harbor Beach)
STADIUM_GATE = (503.0, 232.5)
BEACH_ROAD_X = 460.0; BEACH_ROAD_W = 16.0; BOARDWALK = (470.0, 478.0); SAND = (478.0, 602.0); SEA_X = 602.0
WORLD = (-440.0, -440.0, 690.0, 440.0)      # xmin, ymin, xmax, ymax (drivable bounds)
DISTRICTS = [  # id, name, jp, tint (minimap), popup colour
    ("crossing", "STARGAZE SQUARE", "", (0.95, 0.25, 0.60)),
    ("akari", "UPTOWN", "", (1.00, 0.62, 0.15)),
    ("kurogane", "THE DOCKS", "", (0.35, 0.55, 0.95)),
    ("tower", "SKYLINE HEIGHTS", "", (0.75, 0.30, 1.00)),
    ("sakura", "MAPLE PARK", "", (1.00, 0.45, 0.70)),
    ("beach", "HARBOR BEACH", "", (0.20, 0.90, 0.85)),
]
def district_at(x, y):
    if x > 411: return "beach"
    if abs(x) <= 150 and abs(y) <= 150: return "crossing"
    if x < 0: return "akari" if y >= 0 else "kurogane"
    return "tower" if y >= 0 else "sakura"
DISTRICT = {d[0]: d for d in DISTRICTS}

GARAGE_POS = (50.0, -105.5)          # STAR GARAGE entrance marker (on the road in front of the garage)
GARAGE_BLOCK = (4, 2)
TOWER_BLOCK = (6, 6)
HOSPITAL_POS = (-150.0, 106.0)
HOME_POS = (436.0, -285.5)            # LEVSKI'S HOUSE front door marker (Sakura side of the coast road)
HOME_CAR = (443.0, -294.5, -90.0)     # carport / driveway
HOME_INT = (-2600.0, -2600.0)         # interior set (off-map)
SPAWN = (443.0, -294.5, -90.0)        # game starts at home: x, y, heading(deg)

# race routes: lists of checkpoints (x, y)
RACES = [
    {"id": "sprint", "name": "STARGAZE DAY SPRINT", "jp": "", "start": (-100.0, 0.0, -90.0), "laps": 2,
     "cps": [(100, 0), (100, 200), (-100, 200), (-100, 100), (-300, 100), (-300, -100), (-100, -100), (-100, 0)]},
    {"id": "tower", "name": "SKYLINE HEIGHTS CIRCUIT", "jp": "", "start": (200.0, 100.0, -90.0), "laps": 2,
     "cps": [(300, 100), (300, 300), (100, 300), (100, 400), (400, 400), (400, 100), (200, 100)]},
    {"id": "coast", "name": "HARBOR COASTAL RUN", "jp": "", "start": (300.0, -400.0, -90.0), "laps": 1,
     "cps": [(400, -400), (460, -400), (460, -100), (460, 200), (460, 400), (400, 400), (200, 400), (200, 0), (0, 0), (0, -300), (200, -300), (300, -400)]},
]
TIME_TRIAL = {"id": "tt", "name": "CITY DASH TIME TRIAL", "start": (-300.0, -200.0, 0.0), "time": 75.0,
              "cps": [(-300, 0), (-300, 300), (-100, 300), (0, 100), (0, -100), (200, -100), (200, -200), (300, -300), (400, -300), (460, -300)]}
DRIFT_ZONE = {"id": "drift", "name": "BEACH DRIFT ZONE", "rect": (480.0, -330.0, 575.0, -220.0), "start": (520.0, -275.0, 0.0), "time": 60.0}
GET_WANTED_JP = ""
GET_WANTED = "GET WANTED"              # display name of the police-chase activity (JP run in Noto Sans JP)
CHASE_MISSION = {"id": "chase", "name": GET_WANTED, "start": (-300.0, 300.0, 90.0)}
DELIVERY = {"id": "delivery", "name": "CITY COURIER", "start": (100.0, 300.0, 0.0),
            "drops": [(-300, -300), (460, 250), (-200, 400), (300, -100), (0, -400)]}
SPEED_CAMS = [(-200.0, 50.0, "UPTOWN AVENUE"), (250.0, -400.0, "MAPLE BAYSIDE"), (460.0, 0.0, "COAST HIGHWAY"), (0.0, 350.0, "TOWER ROAD")]
TOKENS = [(-350, 350), (-250, 150), (-150, 380), (-380, -50), (-250, -250), (-150, -380), (-50, -150), (50, 150), (150, 50),
          (250, 380), (380, 250), (150, 250), (250, -150), (350, -350), (150, -250), (440, -380), (540, 100), (520, -100),
          (580, 300), (500, 380)]
