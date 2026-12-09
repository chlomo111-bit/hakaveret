import sys, math, random, os
import numpy as np, wave
from PIL import Image, ImageDraw, ImageFont
V = sys.argv[1]  # ruche | noise
W, H, FPS = 1080, 1920, 30
DUR = 9.0
def F(s, w=900):
    f = ImageFont.truetype("Heebo.ttf", s); f.set_variation_by_axes([w]); return f
def rtl(d, xy, t, font, fill, anchor="mm"): d.text(xy, t, font=font, fill=fill, anchor=anchor, direction="rtl")
def ease(k): k = max(0, min(1, k)); return 1 - (1 - k) ** 3
YEL = (255, 194, 75); BLK = (20, 20, 24)
TX = 540
if V == "ruche":
    BG = (236, 229, 221); PANEL = (252, 248, 240); TITLE = "כמה הודעות\nלא נקראו?"; BADGE = "הקבוצה שלנו"
    CAP = [(0.3, 2.6, "כל הודעה עם וי…"), (2.8, 4.5, "חלקן לא נקראו"), (4.7, 6.5, "כמה לא נקראו?"), (6.7, 9.0, "כתבו מספר בתגובות")]
    MSG = ["מי מביא עוגה?", "אני בדרך", "שלחתם את התמונות?", "מחר בשמונה", "תודה רבה!", "מי בא לשבת?", "ראיתם את זה?", "הכל מוכן", "אפשר לדחות?"]
    READ = [1, 1, 0, 1, 0, 1, 0, 1, 0]  # 4 non lues
else:
    BG = (30, 18, 58); PANEL = (46, 30, 84); TITLE = "מי שר\nמחוץ לטון?"; BADGE = "The Noise"
    CAP = [(0.3, 1.6, "ארבעה זמרים. שיר אחד."), (1.8, 4.4, "אחד מהם שר מחוץ לטון"), (4.7, 6.3, "הקשיבו טוב"), (6.6, 9.0, "כתבו מספר 1-4")]
    ODDV = 3
SPK = [(0, 214, 190), (255, 120, 170), (255, 194, 75), (120, 170, 255)]
GX0, GY0, GX1, GY1 = 150, 590, 850, 1390

def tick(d, x, y, col):
    for dx in (0, 12):
        d.line([(x + dx, y), (x + 6 + dx, y + 8), (x + 19 + dx, y - 10)], fill=col, width=4)

def frame(t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    k = ease(t / 0.25)
    d.rounded_rectangle((150, 305 + (1 - k) * -40, 930, 485 + (1 - k) * -40), 40, fill=BLK)
    for j, l in enumerate(TITLE.split("\n")):
        rtl(d, (TX, 355 + j * 84 + (1 - k) * -40), l, F(80), YEL)
    d.rounded_rectangle((GX0 - 20, GY0 - 14, GX1 + 20, GY1 + 14), 32, fill=PANEL, outline=BLK, width=8)
    if V == "ruche":
        rh = 84
        for i, m in enumerate(MSG):
            a = 0.8 + i * 0.4
            if t < a: continue
            kk = ease((t - a) / 0.2)
            y = GY0 + 20 + i * rh + (1 - kk) * 25
            w = 60 + len(m) * 24
            x1 = GX1 - 10
            d.rounded_rectangle((x1 - w - 70, y, x1, y + 64), 26, fill=(255, 255, 255), outline=(215, 208, 198), width=3)
            rtl(d, (x1 - 20, y + 32), m, F(32, 700), BLK, anchor="rm")
            col = (83, 189, 235) if READ[i] else (150, 150, 158)
            tick(d, x1 - w - 56, y + 36, col)
    else:
        rh = 190
        for i in range(4):
            y = GY0 + 20 + i * rh
            col = SPK[i]
            d.rounded_rectangle((GX0 + 10, y, GX1 - 10, y + 160), 36, fill=(30, 18, 58), outline=col, width=5)
            d.ellipse((GX1 - 130, y + 25, GX1 - 30, y + 125), fill=col)
            d.text((GX1 - 80, y + 75), str(i + 1), font=F(60), fill=BLK, anchor="mm")
            on = 1.6 <= t <= 6.0
            for b in range(16):
                hh = 8 + (46 * abs(math.sin(2 * math.pi * (t * (1.1 + 0.07 * i) + b * 0.23 + i))) if on else 0)
                x = GX1 - 170 - b * 30
                d.rounded_rectangle((x - 8, y + 80 - hh, x + 8, y + 80 + hh), 6, fill=col)
    d.rounded_rectangle((TX - 150, 222, TX + 150, 290), 34, fill=YEL if V == "noise" else (7, 94, 84))
    rtl(d, (TX, 256), BADGE, F(40), BLK if V == "noise" else "white")
    for a, b, tx in CAP:
        if a <= t < b:
            k = ease((t - a) / 0.15)
            w = 80 + len(tx) * 28
            y = 1425 + (1 - k) * 30
            d.rounded_rectangle((TX - w / 2, y, TX + w / 2, y + 108), 40, fill=YEL if tx.startswith("כתבו") else "white", outline=BLK, width=6)
            rtl(d, (TX, y + 54), tx, F(54), BLK)
    return im

def audio():
    sr = 44100; n = int(DUR * sr); t = np.arange(n) / sr; out = np.zeros(n)
    if V == "noise":
        base = [220.0, 277.18, 329.63, 440.0]
        base[ODDV - 1] *= 2 ** (-75 / 1200)
        env = np.clip((t - 1.6) / 0.15, 0, 1) * np.clip((6.0 - t) / 0.3, 0, 1)
        for f in base:
            vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
            ph = 2 * np.pi * np.cumsum(f * vib) / sr
            out += env * (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) / 4
        out *= 0.6
    else:
        for i in range(len(MSG)):
            a = 0.8 + i * 0.4; m = (t >= a) & (t < a + 0.25)
            tt = (t - a)
            out += m * np.sin(2 * np.pi * (700 + 60 * i) * tt) * np.exp(-tt * 18) * 0.35
        pad = 0.05 * np.sin(2 * np.pi * 110 * t) + 0.03 * np.sin(2 * np.pi * 165 * t)
        out += pad * np.clip(t / 0.5, 0, 1)
    out = np.clip(out, -1, 1)
    with wave.open(f"new_{V}.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32000).astype("<i2").tobytes())

if __name__ == "__main__":
    o = f"nf4_{V}"; os.makedirs(o, exist_ok=True)
    for i in range(int(DUR * FPS)):
        frame(i / FPS).save(f"{o}/f{i:04d}.jpg", quality=92)
    frame(5.6 if V == "ruche" else 3.0).save(f"{V}_new_cover.jpg", quality=92)
    audio()
