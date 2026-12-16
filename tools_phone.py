# EX IX G7 phone art: pebble body, thin side bezels, big top/bottom bezels, oval home button + softkeys, EX IX G7 logo front/back
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = "assets"; T = A + "/tex"
S = 2; W, H = 585, 1320
def F(sz, plain=False): return ImageFont.truetype(A + ("/ui_plain.ttf" if plain else "/ui_font.ttf"), int(sz * S))
SC = (43, 150, 479, 1000)      # screen x, y, w, h
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))
def body_mask(w, h, r, inset=0):
    m = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle((inset * S, inset * S, (w - inset) * S - 1, (h - inset) * S - 1), radius=r * S, fill=255); return m
def gradient(w, h, top, bot, diag=0.0):
    im = Image.new("RGBA", (w * S, h * S))
    px = im.load()
    for y in range(h * S):
        for x in range(0, w * S):
            t = (y / (h * S)) * (1 - diag) + (x / (w * S)) * diag
            px[x, y] = lerp(top, bot, t) + (255,)
    return im
def logo(d, cx, cy, sz, col, glow=None):
    f = F(sz); t = "EX IX G7"
    tw = d.textlength(t, font=f)
    d.text((cx * S - tw / 2, cy * S - sz * S * 0.5), t, font=f, fill=col)
def phone(finish):
    blue = finish == "blue"
    c1, c2 = ((70, 130, 235), (12, 36, 120)) if blue else ((245, 247, 250), (190, 196, 206))
    body = gradient(W, H, c1, c2, 0.35)
    m = body_mask(W, H, 135)
    out = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); out.paste(body, (0, 0), m)
    d = ImageDraw.Draw(out)
    # thin chrome-ish rim
    rim = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); rd = ImageDraw.Draw(rim)
    rd.rounded_rectangle((0, 0, W * S - 1, H * S - 1), radius=135 * S, outline=(235, 238, 245, 255) if blue else (120, 126, 138, 255), width=5 * S)
    rd.rounded_rectangle((6 * S, 6 * S, (W - 6) * S - 1, (H - 6) * S - 1), radius=129 * S, outline=(0, 0, 0, 90), width=2 * S)
    out = Image.alpha_composite(out, rim); d = ImageDraw.Draw(out)
    # glossy sheen on the bezels
    sh = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.polygon([(0, 0), (W * S, 0), (0, H * S * 0.55)], fill=(255, 255, 255, 46))
    sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", sh.size, 0), m)); out = Image.alpha_composite(out, sh); d = ImageDraw.Draw(out)
    # screen
    x, y, w, h = SC
    d.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), radius=10 * S, fill=(6, 8, 18, 255))
    # wallpaper: 2012-style blue swirl
    wp = gradient(w, h, (14, 44, 110), (6, 12, 40), 0.1)
    ov = Image.new("RGBA", wp.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for i, (cx, cy, r, col) in enumerate([(0.2, 0.25, 0.55, (60, 140, 255, 70)), (0.85, 0.5, 0.5, (90, 210, 255, 55)), (0.4, 0.95, 0.7, (40, 90, 220, 80))]):
        od.ellipse(((cx - r) * wp.size[0], (cy - r) * wp.size[1] * 0.6, (cx + r) * wp.size[0], (cy + r) * wp.size[1] * 0.6), fill=col)
    ov = ov.filter(ImageFilter.GaussianBlur(40 * S)); wp = Image.alpha_composite(wp, ov)
    out.paste(wp, (x * S, y * S))
    d = ImageDraw.Draw(out)
    # top bezel: earpiece slot, front camera, sensors, EX IX G7 maker logo
    d.rounded_rectangle((235 * S, 58 * S, 350 * S, 70 * S), radius=6 * S, fill=(8, 10, 16, 255))
    d.ellipse((190 * S, 56 * S, 204 * S, 70 * S), fill=(10, 12, 24, 255)); d.ellipse((194 * S, 60 * S, 200 * S, 66 * S), fill=(40, 70, 140, 255))
    d.ellipse((384 * S, 58 * S, 394 * S, 68 * S), fill=(20, 22, 30, 255)); d.ellipse((402 * S, 58 * S, 412 * S, 68 * S), fill=(20, 22, 30, 255))
    logo(d, W / 2, 112, 34, (245, 248, 255, 255) if blue else (40, 46, 60, 255))
    # bottom bezel: oval physical home button + back / menu softkeys
    cy = 1000 + 150 + (H - 1150 - 20) / 2 - 8
    cy = 1150 + 85
    d.ellipse(((W / 2 - 62) * S, (cy - 40) * S, (W / 2 + 62) * S, (cy + 40) * S), fill=(215, 220, 232, 255) if blue else (60, 64, 74, 255))
    d.ellipse(((W / 2 - 54) * S, (cy - 33) * S, (W / 2 + 54) * S, (cy + 33) * S), fill=(8, 10, 18, 255))
    d.rounded_rectangle(((W / 2 - 18) * S, (cy - 15) * S, (W / 2 + 18) * S, (cy + 15) * S), radius=7 * S, outline=(190, 200, 225, 255), width=3 * S)
    kc = (210, 220, 240, 255) if blue else (60, 70, 90, 255)
    bx = 118   # back softkey (arrow)
    d.line(((bx - 22) * S, cy * S, (bx + 20) * S, cy * S), fill=kc, width=5 * S); d.line(((bx - 22) * S, cy * S, (bx - 6) * S, (cy - 16) * S), fill=kc, width=5 * S); d.line(((bx - 22) * S, cy * S, (bx - 6) * S, (cy + 16) * S), fill=kc, width=5 * S)
    mx = W - 118   # menu softkey (three lines)
    for k in (-14, 0, 14): d.line(((mx - 20) * S, (cy + k) * S, (mx + 20) * S, (cy + k) * S), fill=kc, width=5 * S)
    return out.resize((W, H), Image.LANCZOS)
def back(finish):
    blue = finish == "blue"
    c1, c2 = ((60, 120, 230), (10, 30, 110)) if blue else ((240, 243, 248), (185, 191, 201))
    w, h = 585, 1170
    im = gradient(w, h, c1, c2, 0.4); m = body_mask(w, h, 135)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m); d = ImageDraw.Draw(out)
    d.ellipse((400 * S, 70 * S, 470 * S, 140 * S), fill=(12, 14, 22, 255)); d.ellipse((418 * S, 88 * S, 452 * S, 122 * S), fill=(40, 60, 120, 255))
    d.rounded_rectangle((250 * S, 90 * S, 330 * S, 110 * S), radius=10 * S, fill=(255, 250, 220, 255))
    d.rounded_rectangle((200 * S, h * S - 170 * S, 385 * S, h * S - 110 * S), radius=14 * S, fill=(0, 0, 0, 40))
    logo(d, w / 2, 560, 70, (245, 248, 255, 255) if blue else (45, 52, 70, 255))
    f = F(24, True); t = "EX INC. / HYPERION DIGITAL"; d.text((w * S / 2 - d.textlength(t, font=f) / 2, 640 * S), t, font=f, fill=(200, 215, 245, 255) if blue else (80, 88, 105, 255))
    return out.resize((w, h), Image.LANCZOS)
def icon(name, fn):
    im = Image.new("RGBA", (256 * S, 256 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fn(d); im.resize((256, 256), Image.LANCZOS).save(T + "/" + name)
def rr(d, c1, c2):
    g = gradient(256, 256, c1, c2); m = body_mask(256, 256, 52, 12); im = Image.new("RGBA", g.size, (0, 0, 0, 0)); im.paste(g, (0, 0), m); return im
def mk(name, c1, c2, draw):
    base = rr(None, c1, c2); d = ImageDraw.Draw(base); draw(d); base.resize((256, 256), Image.LANCZOS).save(T + "/" + name)
def taxi(d):
    d.rounded_rectangle((52 * S, 120 * S, 204 * S, 175 * S), radius=20 * S, fill=(20, 20, 24, 255)); d.rounded_rectangle((80 * S, 85 * S, 176 * S, 130 * S), radius=14 * S, fill=(20, 20, 24, 255))
    d.rectangle((105 * S, 68 * S, 151 * S, 86 * S), fill=(255, 255, 255, 255)); d.rounded_rectangle((52 * S, 120 * S, 204 * S, 175 * S), radius=20 * S, fill=(255, 215, 40, 255))
    d.rounded_rectangle((80 * S, 85 * S, 176 * S, 130 * S), radius=14 * S, fill=(255, 225, 70, 255)); d.rectangle((90 * S, 95 * S, 166 * S, 122 * S), fill=(60, 80, 110, 255))
    for xx in (80, 176): d.ellipse(((xx - 20) * S, 160 * S, (xx + 20) * S, 200 * S), fill=(25, 25, 30, 255))
    for k in range(8): d.rectangle(((60 + k * 17) * S, 145 * S, (68 + k * 17) * S, 153 * S), fill=(25, 25, 25, 255) if k % 2 == 0 else (255, 215, 40, 255))
def sos(d):
    d.rectangle((108 * S, 56 * S, 148 * S, 200 * S), fill=(255, 255, 255, 255)); d.rectangle((56 * S, 108 * S, 200 * S, 148 * S), fill=(255, 255, 255, 255))
def mapi(d):
    d.polygon([(48 * S, 80 * S), (98 * S, 64 * S), (158 * S, 84 * S), (208 * S, 66 * S), (208 * S, 176 * S), (158 * S, 194 * S), (98 * S, 174 * S), (48 * S, 190 * S)], fill=(235, 240, 235, 255))
    d.line((98 * S, 64 * S, 98 * S, 174 * S), fill=(150, 170, 150, 255), width=3 * S); d.line((158 * S, 84 * S, 158 * S, 194 * S), fill=(150, 170, 150, 255), width=3 * S)
    d.ellipse((110 * S, 90 * S, 146 * S, 126 * S), fill=(230, 50, 50, 255))
phone("blue").save(T + "/phone_ana.png"); phone("blue").save(T + "/phone_daniel.png"); phone("white").save(T + "/phone_white.png")
back("blue").save(T + "/phone_back.png")
mk("phone_icon_taxi.png", (250, 210, 60), (230, 150, 20), taxi); mk("phone_icon_sos.png", (235, 70, 60), (170, 20, 30), sos); mk("phone_icon_map.png", (90, 170, 100), (40, 110, 70), mapi)
# boot / lock screen: logo only (drawn over the screen rect by the game as text too)
b = Image.new("RGBA", (SC[2], SC[3]), (0, 0, 0, 255)); bd = ImageDraw.Draw(b)
S0 = 1
print("phone art done")
