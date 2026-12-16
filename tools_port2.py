import re
s = open("fs_data.py", encoding="utf-8").read()
def sub(a, b, cnt=1):
    global s
    assert a in s, a
    s = s.replace(a, b)
s = re.sub(r'TITLE_JP = ".*?"', 'TITLE_JP = ""', s)
s = re.sub(r'DISTRICT_JP = ".*?"', 'DISTRICT_JP = ""', s)
s = re.sub(r'DISTRICT_EN = ".*?"', 'DISTRICT_EN = "MIDTOWN - STARGAZE SQUARE"', s)
s = re.sub(r'SIGNS_H = \[.*?\]\nSIGNS_V = \[.*?\]\n', '''SIGNS_H = ["CORNER DELI", "HOTEL MERIDIAN", "COFFEE & BAGELS", "BROADWAY THEATRE", "PIZZA SLICE", "KARAOKE LOUNGE", "24H PHARMACY", "BOOKS & MORE",
           "OYSTER BAR", "ELECTRONICS", "THE GRAND HOTEL", "STEAKHOUSE", "BREWING CO.", "DINER", "BOWLING", "FITNESS GYM",
           "STARGAZE 24", "LOUNGE", "DAY SPA", "JAZZ CLUB", "NOODLE HOUSE", "SKY BAR", "PHOTO STUDIO", "ARCADE",
           "AUTO GARAGE", "TAXI STAND", "CINEMA", "HOT DOGS", "SUNRISE CAFE", "CITY MALL", "IRISH PUB", "HYPER NIGHT"]
SIGNS_V = ["HOTEL", "DELI", "CAFE", "THEATRE", "PIZZA", "BAR", "DRUGS", "BOOKS",
           "DINER", "GYM", "SPA", "JAZZ", "PUB", "MOTEL", "LIQUOR", "BANK",
           "OPEN", "SHOES", "TAILOR", "CINEMA", "BAGELS", "ARCADE", "NEWS", "TACOS",
           "STEAK", "SUSHI", "VINYL", "BIKES", "FLORIST", "TIRES", "PARKING", "STARGAZE"]
''', s, flags=re.S)
s = re.sub(r'UI_JP = \[.*?\]\n', 'UI_JP = []\n', s, flags=re.S)
s = s.replace('HEROINE_JP = "アナ"', 'HEROINE_JP = ""')
s = re.sub(r'"jp": "[^"]*"', '"jp": ""', s)
s = re.sub(r'\("(crossing|akari|kurogane|tower|sakura|beach)", "([A-Z \-]+)", "[^"]*",', r'("\1", "\2", "",', s)
s = s.replace('GET_WANTED_JP = "\\u6307\\u540d\\u624b\\u914d\\u3055\\u308c\\u308b"          # 指名手配される', 'GET_WANTED_JP = ""')
s = s.replace('GET_WANTED = "\\1jp\\1" + GET_WANTED_JP + "\\2 GET WANTED"', 'GET_WANTED = "GET WANTED"')
s = s.replace("NIGHT SPRINT", "DAY SPRINT").replace("NEON DASH", "CITY DASH").replace("NIGHT COURIER", "CITY COURIER").replace("Neon token", "Star token")
s = s.replace('("SAKURA", ', '("ROSE", ')
s = s.replace("KAGEROU GT-S", "STAR RUNNER").replace("RAIJIN R9", "RAZORBACK SS").replace("KITSUNE VX", "VESPERA GT").replace("AOI SPECTRE", "ORIOLE S")
s = s.replace("MIDNIGHT", "ONYX").replace("SAKURA", "ROSE").replace("CYBER TEAL", "HARBOR TEAL").replace("ULTRAVIOLET", "VIOLET")
open("fs_data.py", "w", encoding="utf-8", newline="\n").write(s)
