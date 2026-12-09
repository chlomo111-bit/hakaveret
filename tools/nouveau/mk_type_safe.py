import sys, math, random, os, subprocess
from PIL import Image, ImageDraw, ImageFont
V = sys.argv[1]  # ruche | noise
W, H, FPS = 1080, 1920, 30
OFF = 0.4
def F(s, w=900):
    f = ImageFont.truetype("Heebo.ttf", s); f.set_variation_by_axes([w]); return f
def rtl(d, xy, t, font, fill, anchor="mm"): d.text(xy, t, font=font, fill=fill, anchor=anchor, direction="rtl")
def ease(k): k = max(0, min(1, k)); return 1 - (1 - k) ** 3
YEL = (255, 194, 75); BLK = (20, 20, 24)
if V == "ruche":
    DUR = 8.6; BG = (236, 229, 221); PANEL = (252, 248, 240); TITLE = "מי לא\nמקליד?"
    CAP = [(0.4, 1.74, "כולם מקלידים בקבוצה…"), (2.3, 3.13, "חוץ מאחד"), (3.85, 4.67, "מי לא מקליד?"), (5.23, 5.96, "תגיבו איפה"), (6.49, 8.6, "שלחו לקבוצה שלכם")]
    BADGE = "הקבוצה שלנו"
else:
    DUR = 7.0; BG = (30, 18, 58); PANEL = (46, 30, 84); TITLE = "איזה זמר\nשותק?"
    CAP = [(0.4, 1.62, "כל הזמרים שרים…"), (2.16, 2.95, "חוץ מאחד"), (3.83, 4.56, "מי שותק?"), (5.59, 7.0, "תגיבו איפה")]
    BADGE = "The Noise"
COLS, ROWS = 6, 8
CX = 500  # centre de la grille (x 150..850, hors icônes à droite)
TX = 540  # centre des titres / sous-titres (zone sûre x 151..929)
GX0, GY0, GX1, GY1 = 150, 590, 850, 1390
CW, CH = (GX1 - GX0) / COLS, (GY1 - GY0) / ROWS
random.seed(21 if V == "ruche" else 8)
ODD = (4, 2) if V == "ruche" else (1, 6)  # col index from right (0=א), row index (0=1) -> ג-6
cells = {}
for r in range(ROWS):
    for c in range(COLS):
        cells[(c, r)] = dict(ph=random.uniform(0, 3), per=random.uniform(1.1, 2.0), col=random.randrange(4))
LET = "אבגדהו"
SPK = [(0, 214, 190), (255, 120, 170), (255, 194, 75), (120, 170, 255)]

def tick(d, x, y, col, s):
    for dx in (0, 14 * s):
        d.line([(x + dx, y), (x + 6 * s + dx, y + 8 * s), (x + 20 * s + dx, y - 10 * s)], fill=col, width=max(3, int(4 * s)))

def draw_cell(d, cx, cy, c, r, t):
    st = cells[(c, r)]; odd = (c, r) == ODD
    if V == "ruche":
        w, h = 92, 70
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 24, fill=(255, 255, 255), outline=(215, 208, 198), width=3)
        d.polygon([(cx - w / 2 + 6, cy + h / 2 - 8), (cx - w / 2 - 8, cy + h / 2 + 8), (cx - w / 2 + 22, cy + h / 2 - 2)], fill=(255, 255, 255), outline=(215, 208, 198))
        for i in range(3):
            if odd:
                oy = 0; col = (170, 176, 184)
            else:
                oy = -13 * max(0.0, math.sin(2 * math.pi * ((t + st["ph"]) / 0.95 - i * 0.16)))
                col = (83, 189, 235) if oy < -4 else (120, 130, 140)
            x = cx - 22 + i * 22
            d.ellipse((x - 8, cy - 8 + oy, x + 8, cy + 8 + oy), fill=col)
    else:
        col = SPK[st["col"]]
        for i in range(5):
            if odd:
                hh = 5
            else:
                hh = 8 + 34 * abs(math.sin(2 * math.pi * ((t + st["ph"]) / st["per"] * 0.9 + i * 0.21)))
            x = cx - 36 + i * 18
            d.rounded_rectangle((x - 5, cy - hh, x + 5, cy + hh), 4, fill=col)

def frame(t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # title
    k = ease(t / 0.25)
    d.rounded_rectangle((150, 305 + (1 - k) * -40, 930, 485 + (1 - k) * -40), 40, fill=BLK)
    for j, l in enumerate(TITLE.split("\n")):
        rtl(d, (TX, 355 + j * 84 + (1 - k) * -40), l, F(84), YEL)
    # panel
    d.rounded_rectangle((GX0 - 20, GY0 - 14, GX1 + 20, GY1 + 14), 32, fill=PANEL, outline=BLK, width=8)
    for c in range(COLS):
        rtl(d, (GX1 - CW * (c + .5), GY0 - 40), LET[c], F(34), (150, 150, 160) if V == "noise" else (90, 90, 90))
    for r in range(ROWS):
        d.text((GX0 - 36, GY0 + CH * (r + .5)), str(r + 1), font=F(30), fill=(150, 150, 160) if V == "noise" else (90, 90, 90), anchor="mm")
    pop = ease((t - 0.1) / 0.5)
    for r in range(ROWS):
        for c in range(COLS):
            if pop <= 0: continue
            cx = GX1 - CW * (c + .5); cy = GY0 + CH * (r + .5)
            draw_cell(d, cx, cy, c, r, t)
    # badge
    d.rounded_rectangle((TX - 150, 222, TX + 150, 290), 34, fill=YEL if V == "noise" else (7, 94, 84))
    rtl(d, (TX, 256), BADGE, F(40), BLK if V == "noise" else "white")
    # captions
    for a, b, tx in CAP:
        if a <= t < b:
            k = ease((t - a) / 0.15)
            w = 80 + len(tx) * 28
            y = 1425 + (1 - k) * 30
            d.rounded_rectangle((TX - w / 2, y, TX + w / 2, y + 108), 40, fill=YEL if tx.startswith("תגיבו") or tx.startswith("שלחו") else "white", outline=BLK, width=6)
            rtl(d, (TX, y + 54), tx, F(54), BLK)
    return im

if __name__ == "__main__":
    out = f"nf2_{V}"; os.makedirs(out, exist_ok=True)
    n = int(DUR * FPS)
    for i in range(n):
        frame(i / FPS).save(f"{out}/f{i:04d}.jpg", quality=92)
    ODD = (99, 99); frame(1.5).save(f"{V}_type_cover.jpg", quality=92)
    print("frames", n)
