import math, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, DUR = 1080, 1920, 30, 10.0
def F(s, w=900):
    f = ImageFont.truetype("Heebo.ttf", s); f.set_variation_by_axes([w]); return f
def rtl(d, xy, t, font, fill, anchor="mm"): d.text(xy, t, font=font, fill=fill, anchor=anchor, direction="rtl")
def ease(k): k = max(0, min(1, k)); return 1 - (1 - k) ** 3
BG=(12,10,7); PANEL=(26,21,14); GOLD=(208,168,88); YEL=(255,194,75); CREAM=(245,236,215)
RED=(220,70,60); GREEN=(70,190,110); GREY=(60,52,40)
TX=540; GX0,GX1=150,850
NAMES=["דני","יוסי","איתי","רועי","מאור","אלון"]; TIMES=["10:00","11:00","12:00","13:00","14:00","15:00"]
NOSHOW={1:2.2,3:2.9,4:3.6}      # row -> time flips red
REMIND={1:4.6,3:5.1,4:5.6}      # row -> time reminder
CAP=[(0.3,2.1,"תור שלא הגיע = כסף שנעלם"),(4.3,6.0,"תזכורת יום לפני…"),(6.2,7.9,"ואתה יודע מראש"),(8.1,10.0,"כתבו תזכורת בתגובות")]
def state(i,t):
    if i in NOSHOW and t>=NOSHOW[i]:
        if t>=REMIND[i]: return "yellow" if i==3 else "green"
        return "red"
    return "ok"
def counter(t):
    v=0
    for i,a in NOSHOW.items(): v+=80*ease((t-a)/0.35)
    return int(round(v))
def frame(t):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # barber pole strip
    for x in range(0,W,60):
        d.polygon([(x,0),(x+30,0),(x+60,36),(x+30,36)],fill=GOLD if (x//60)%2==0 else CREAM)
    k=ease(t/0.25)
    d.rounded_rectangle((150,305-(1-k)*40,930,485-(1-k)*40),40,fill=PANEL,outline=GOLD,width=6)
    for j,l in enumerate("כמה עולה לך\nכיסא ריק?".split("\n")):
        rtl(d,(TX,355+j*84-(1-k)*40),l,F(80),YEL)
    d.rounded_rectangle((TX-170,222,TX+170,290),34,fill=GOLD)
    rtl(d,(TX,256),"BarberShops",F(40),BG)
    d.rounded_rectangle((GX0-20,576,GX1+20,1230),32,fill=PANEL,outline=GOLD,width=6)
    for i in range(6):
        a=0.3+i*0.12
        if t<a: continue
        kk=ease((t-a)/0.2); y=592+i*104+(1-kk)*20
        st=state(i,t); col={"ok":(46,38,26),"red":(110,30,28),"green":(24,78,48),"yellow":(110,84,20)}[st]
        sx=0
        if st=="red":
            sh=NOSHOW[i]
            if t-sh<0.5: sx=int(10*math.sin((t-sh)*60)*(1-(t-sh)/0.5))
        d.rounded_rectangle((GX0+sx,y,GX1+sx,y+92),28,fill=col,outline=GOLD if st=="ok" else (RED if st=="red" else (GREEN if st=="green" else YEL)),width=4)
        rtl(d,(GX1-30+sx,y+46),NAMES[i],F(44),CREAM,anchor="rm")
        d.text((GX1-190+sx,y+46),TIMES[i],font=F(40,700),fill=GOLD,anchor="rm")
        lab={"ok":"","red":"לא הגיע","green":"מגיע","yellow":"צריך לשנות"}[st]
        if lab: rtl(d,(GX0+36+sx,y+46),lab,F(36),RED if st=="red" else (GREEN if st=="green" else YEL),anchor="lm")
    # counter
    d.rounded_rectangle((GX0-20,1250,GX1+20,1395),32,fill=(0,0,0),outline=GOLD,width=6)
    lab="הפסד ביום (לדוגמה, 80 ₪ לתספורת)" if t<4.4 else "ידעת מראש — אפשר למלא את הכיסא"
    rtl(d,(TX,1290),lab,F(32,700),CREAM)
    c=counter(t); colr=RED if t<4.4 else GOLD
    d.text((TX,1352),f"{c} ₪",font=F(64),fill=colr,anchor="mm")
    for a,b,tx in CAP:
        if a<=t<b:
            kk=ease((t-a)/0.15); w=80+len(tx)*28; y=1425+(1-kk)*30
            d.rounded_rectangle((TX-w/2,y,TX+w/2,y+108),40,fill=YEL if tx.startswith("כתבו") else "white",outline=BG,width=6)
            rtl(d,(TX,y+54),tx,F(54),BG)
    return im
def audio():
    sr=44100;n=int(DUR*sr);t=np.arange(n)/sr;o=np.zeros(n)
    for a in list(NOSHOW.values())+[0.3+i*0.12 for i in range(6)]:
        m=(t>=a)&(t<a+0.3);tt=t-a
        f=180 if a>=2 else 900
        o+=m*np.sin(2*np.pi*f*tt)*np.exp(-tt*14)*0.4
    for a in REMIND.values():
        m=(t>=a)&(t<a+0.4);tt=t-a
        o+=m*(np.sin(2*np.pi*880*tt)+np.sin(2*np.pi*1320*tt))*np.exp(-tt*8)*0.2
    o+=0.04*np.sin(2*np.pi*98*t)*np.clip(t/0.6,0,1)
    o=np.clip(o,-1,1)
    with wave.open("barber2.wav","w") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32000).astype("<i2").tobytes())
os.makedirs("nf5",exist_ok=True)
for i in range(int(DUR*FPS)): frame(i/FPS).save(f"nf5/f{i:04d}.jpg",quality=92)
frame(4.0).save("barber2_cover.jpg",quality=92); audio()
