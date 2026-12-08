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
    DUR = 9.0; BG = (236, 229, 221); PANEL = (252, 248, 240); TITLE = "איזו הודעה\nלא נקראה?"
    CAP = [(0.4, 1.9, "כולם קראו את ההודעה…"), (2.55, 3.5, "חוץ מאחד"), (4.17, 5.0, "תמצאו מי?"), (5.2, 6.4, "תגיבו איפה"), (6.66, 9.0, "שלחו לקבוצה שלכם")]
    BADGE = "הקבוצה שלנו"
else:
    DUR = 7.6; BG = (30, 18, 58); PANEL = (46, 30, 84); TITLE = "איזה רמקול\nשותק?"
    CAP = [(0.4, 2.4, "כל הרמקולים משמיעים צליל"), (2.7, 3.7, "חוץ מאחד"), (4.22, 5.6, "איזה רמקול שותק?"), (5.88, 7.6, "תגיבו איפה")]
    BADGE = "The Noise"
COLS, ROWS = 6, 8
GX0, GY0, GX1, GY1 = 90, 560, 990, 1560
CW, CH = (GX1 - GX0) / COLS, (GY1 - GY0) / ROWS
random.seed(11 if V == "ruche" else 5)
ODD = (2, 5)  # col index from right (0=א), row index (0=1) -> ג-6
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
    ph = ((t + st["ph"]) % st["per"]) / st["per"]
    if V == "ruche":
        blink = (not odd) and ph < 0.16
        sy = 1.0 if not blink else max(0.12, abs(ph - 0.08) / 0.08)
        w, h = 104, 82 * sy
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill=(255, 255, 255), outline=(215, 208, 198), width=3)
        if sy > 0.5:
            line = (190, 196, 204)
            d.line([(cx - 36, cy - 12 * sy), (cx + 12, cy - 12 * sy)], fill=line, width=7)
            d.line([(cx - 36, cy + 4 * sy), (cx - 6, cy + 4 * sy)], fill=line, width=7)
            col = (134, 150, 160) if odd else (83, 189, 235)
            tick(d, cx + 8, cy + 20 * sy, col, 1.0)
    else:
        col = SPK[st["col"]]
        bx, by = cx - 26, cy
        d.rounded_rectangle((bx - 22, by - 14, bx - 2, by + 14), 5, fill=col)
        d.polygon([(bx - 4, by - 14), (bx + 22, by - 36), (bx + 22, by + 36), (bx - 4, by + 14)], fill=col)
        if not odd:
            n = 1 + int(((t + st["ph"]) / st["per"] * 3) % 3)
            for k in range(1, n + 1):
                rr = 18 + k * 17
                d.arc((bx + 22 - rr, by - rr, bx + 22 + rr, by + rr), -42, 42, fill=col, width=6)

def frame(t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # title
    k = ease(t / 0.25)
    d.rounded_rectangle((120, 270 + (1 - k) * -40, W - 120, 500 + (1 - k) * -40), 44, fill=BLK)
    for j, l in enumerate(TITLE.split("\n")):
        rtl(d, (W / 2, 340 + j * 98 + (1 - k) * -40), l, F(98), YEL)
    # panel
    d.rounded_rectangle((GX0 - 20, GY0 - 14, GX1 + 20, GY1 + 14), 36, fill=PANEL, outline=BLK, width=8)
    for c in range(COLS):
        rtl(d, (GX1 - CW * (c + .5), GY0 - 42), LET[c], F(36), (150, 150, 160) if V == "noise" else (90, 90, 90))
    for r in range(ROWS):
        d.text((GX0 - 42, GY0 + CH * (r + .5)), str(r + 1), font=F(36), fill=(150, 150, 160) if V == "noise" else (90, 90, 90), anchor="mm")
    pop = ease((t - 0.1) / 0.5)
    for r in range(ROWS):
        for c in range(COLS):
            if pop <= 0: continue
            cx = GX1 - CW * (c + .5); cy = GY0 + CH * (r + .5)
            draw_cell(d, cx, cy, c, r, t)
    # badge
    d.rounded_rectangle((W / 2 - 150, 150, W / 2 + 150, 226), 38, fill=YEL if V == "noise" else (7, 94, 84))
    rtl(d, (W / 2, 188), BADGE, F(44), BLK if V == "noise" else "white")
    # captions
    for a, b, tx in CAP:
        if a <= t < b:
            k = ease((t - a) / 0.15)
            w = 90 + len(tx) * 33
            y = 1600 + (1 - k) * 30
            d.rounded_rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 120), 44, fill=YEL if tx.startswith("תגיבו") or tx.startswith("שלחו") else "white", outline=BLK, width=6)
            rtl(d, (W / 2, y + 60), tx, F(62), BLK)
    return im

if __name__ == "__main__":
    out = f"nf_{V}"; os.makedirs(out, exist_ok=True)
    n = int(DUR * FPS)
    for i in range(n):
        frame(i / FPS).save(f"{out}/f{i:04d}.jpg", quality=92)
    frame(1.5).save(f"{V}_eyes_cover.jpg", quality=92)
    print("frames", n)
