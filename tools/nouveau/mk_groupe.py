from PIL import Image, ImageDraw, ImageFont
import math, random
W,H=1080,1920; FPS=30; DUR=14.6
def F(s,w=700):
    f=ImageFont.truetype("Heebo.ttf",s); f.set_variation_by_axes([w]); return f
fb=F(46,500); fs=F(32,800); ft=F(26,500); fbig=F(92,900); ftit=F(46,800); fsub=F(30,500); fban=F(64,900)
BG="#0b141a"; IN="#202c33"; OUT="#005c4b"; YEL=(255,194,75)
NAMES={"דנה":"#ff9f6b","מושיק":"#7ec8ff","רחל":"#c58cff","אבי":"#6fe3a2","דייר חדש":"#ff7b9c"}
# (name, subtitle, text or None for faces, side, t)
msgs=[
("דנה","קומה 3","מי השאיר את הקרטונים במבואה?","in",0.5),
("מושיק","","לא אני","in",1.7),
("רחל","קומה 2","גם לא אני","in",2.7),
("אבי","","זה בטח של הדייר החדש","in",3.7),
("דייר חדש","","זה לא שלי! אני גר פה רק שבוע","in",4.9),
("דנה","קומה 3","אז מי זה??","in",6.1),
("מושיק","","אני חושד באבי","in",7.0),
("אבי","","אני?!","in",7.7),
("את/ה","","זה אני. אבל אל תגידו לאף אחד","out",10.5),
("דנה","קומה 3","FACES","in",11.4),
]
TYPING=(8.3,10.5)
def rtl(d,xy,t,font,fill,anchor="ra"):
    d.text(xy,t,font=font,fill=fill,anchor=anchor,direction="rtl")
def wrap(t,font,maxw):
    words=t.split(" ");lines=[];cur=""
    for w in words:
        test=(cur+" "+w).strip()
        if font.getlength(test)<=maxw: cur=test
        else: lines.append(cur);cur=w
    lines.append(cur);return lines
def face(d,cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(255,205,60))
    for sx in(-1,1):
        d.arc((cx+sx*r*0.5-r*0.28,cy-r*0.35,cx+sx*r*0.5+r*0.28,cy-r*0.0),200,340,fill=(90,50,10),width=max(3,int(r*0.1)))
        d.ellipse((cx+sx*r*0.82-r*0.13,cy+r*0.05,cx+sx*r*0.82+r*0.13,cy+r*0.55),fill=(80,170,255))
    d.pieslice((cx-r*0.55,cy-r*0.05,cx+r*0.55,cy+r*0.75),0,180,fill=(90,30,20))
    d.pieslice((cx-r*0.35,cy+r*0.25,cx+r*0.35,cy+r*0.75),0,180,fill=(235,90,100))
# layout
AV=76; GAP=26; RIGHT=W-50
lay=[]; y=0
for name,sub,tx,side,t in msgs:
    if tx=="FACES":
        lines=[];bw=300;bh=84+60+10
    else:
        lines=wrap(tx,fb,560 if side=="in" else 700)
        head=name if not sub else name+" · "+sub
        bw=max(max(fb.getlength(l) for l in lines),fs.getlength(head) if side=="in" else 0)+70
        bw=max(bw,170)
        bh=84+50*len(lines)+30
    lay.append(dict(name=name,sub=sub,tx=tx,side=side,t=t,lines=lines,bw=bw,bh=bh,y=y))
    y+=bh+GAP
TOP=370; BOTTOMV=1290
def target_scroll(i):
    m=lay[i]; return max(0,m["y"]+m["bh"]+GAP-(BOTTOMV-TOP))
def scroll(t):
    s=0
    for i,m in enumerate(lay):
        tgt=target_scroll(i)
        if t>=m["t"]:
            k=min(1,(t-m["t"])/0.3); e=1-(1-k)**3
            prev=target_scroll(i-1) if i>0 else 0
            s=prev+(tgt-prev)*e
    return s
def ease(k): k=max(0,min(1,k)); return 1-(1-k)**3
def doodle():
    im=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(im)
    random.seed(4)
    for _ in range(140):
        x=random.randint(0,W);y=random.randint(330,H);r=random.randint(10,22)
        d.ellipse((x-r,y-r,x+r,y+r),outline="#0f1b22",width=3)
    return im
BGIM=doodle()
def timestr(i): return "08:%02d"%(12+i)
def frame(t):
    im=BGIM.copy();d=ImageDraw.Draw(im)
    s=scroll(t)
    sh=0
    if 7.7<=t<8.05: sh=int(16*math.sin((t-7.7)*70)*(1-(t-7.7)/0.35))
    over=Image.new("RGBA",(W,H),(0,0,0,0));od=ImageDraw.Draw(over)
    for i,m in enumerate(lay):
        if t<m["t"]: continue
        age=t-m["t"];k=ease(age/0.25)
        yy=TOP+m["y"]-s+(1-k)*50+(sh if i==7 else 0)
        if yy>H or yy+m["bh"]<300: continue
        L=Image.new("RGBA",(W,H),(0,0,0,0));ld=ImageDraw.Draw(L)
        if m["side"]=="in":
            x1=RIGHT-AV-14; x0=x1-m["bw"]
            col=IN
            # avatar
            ac=NAMES[m["name"]]
            ld.ellipse((RIGHT-AV,yy,RIGHT,yy+AV),fill=ac)
            ld.text((RIGHT-AV/2,yy+AV/2),m["name"][0],font=fs,fill="#0b141a",anchor="mm")
        else:
            x0=60; x1=60+m["bw"]; col=OUT
        ld.rounded_rectangle((x0,yy,x1,yy+m["bh"]),34,fill=col)
        if m["side"]=="in":
            head=m["name"] if not m["sub"] else m["name"]+" · "+m["sub"]
            rtl(ld,(x1-30,yy+14),head,fs,NAMES[m["name"]])
        else:
            rtl(ld,(x1-30,yy+14),"את/ה",fs,"#9ee7d3")
        if m["tx"]=="FACES":
            for j in range(3): face(ld,x1-70-j*84,yy+84,34)
        else:
            for j,l in enumerate(m["lines"]):
                rtl(ld,(x1-30,yy+58+50*j),l,fb,"white")
        ld.text((x0+26,yy+m["bh"]-14),timestr(i),font=ft,fill="#8aa2ad",anchor="ls")
        if m["side"]=="out":
            bx=x0+26+78;by=yy+m["bh"]-26
            for o in (0,16):
                ld.line([(bx+o,by),(bx+o+7,by+8),(bx+o+20,by-10)],fill="#53bdeb",width=4)
        sc=0.9+0.1*k
        if sc<1:
            L=L.resize((int(W*sc),int(H*sc)),Image.BILINEAR)
            cx=(x0+x1)/2*sc; 
            canvas=Image.new("RGBA",(W,H),(0,0,0,0))
            canvas.paste(L,(int((x0+x1)/2-cx),int(yy+m["bh"]/2-(yy+m["bh"]/2)*sc)))
            L=canvas
        a=L.split()[3].point(lambda v,k=k:int(v*k)); L.putalpha(a)
        over=Image.alpha_composite(over,L)
    im=im.convert("RGBA"); im=Image.alpha_composite(im,over).convert("RGB")
    d=ImageDraw.Draw(im)
    # typing bubble (before each incoming message, and the suspense one)
    def dots(xr,yy,left=False,col=IN):
        x0=xr-210;d.rounded_rectangle((x0,yy,xr,yy+86),40,fill=col)
        for q in range(3):
            r=11+5*max(0,math.sin(t*12-q*1.1))
            d.ellipse((x0+50+q*55-r,yy+43-r,x0+50+q*55+r,yy+43+r),fill="#8aa2ad")
    status="9 פעילים עכשיו"
    nxt=next((m for m in lay if m["t"]>t),None)
    if TYPING[0]<=t<TYPING[1]:
        status="את/ה מקליד..."
        idx=8; yy=TOP+lay[idx]["y"]-target_scroll(7)
        dots(60+210,min(yy,BOTTOMV-40))
    elif nxt and nxt["side"]=="in" and 0<nxt["t"]-t<0.55:
        status=nxt["name"]+" מקליד..."
    # header
    d.rectangle((0,150,W,330),fill="#1f2c34")
    d.ellipse((W-250,185,W-130,305),fill=YEL)
    d.text((W-190,245),"14",font=F(48,900),fill="#12141c",anchor="mm")
    rtl(d,(W-290,205),"ועד בית – רח׳ הורדים 14",ftit,"white")
    rtl(d,(W-290,268),status,fsub,"#53d4a0" if "מקליד" in status else "#8aa2ad")
    # top banner
    d.rectangle((0,0,W,150),fill="#12141c")
    ttl="כל ועד בית בישראל" if t<2.4 else "הקבוצה"
    rtl(d,(W/2,78),ttl,fban if t>=2.4 else F(60,900),YEL,"mm")
    # input bar
    d.rectangle((0,1560,W,1700),fill="#0f1a20")
    d.rounded_rectangle((60,1585,W-200,1675),45,fill="#202c33")
    d.ellipse((W-170,1585,W-80,1675),fill="#00a884")
    # CTA
    if t>=12.3:
        k=ease((t-12.3)/0.35)
        yy=1330+(1-k)*300
        d.rounded_rectangle((70,yy,W-70,yy+190),55,fill=YEL)
        rtl(d,(W/2,yy+95),"שלחו לקבוצה שלכם",fbig,"#12141c","mm")
    # camera
    z=1+0.035*t/DUR
    if t>=10.5: z+=0.10*max(0,1-(t-10.5)/0.7)**2
    if z>1.0005:
        cw,ch=W/z,H/z
        cx,cy=W/2,860
        x0=max(0,min(W-cw,cx-cw/2)); y0=max(0,min(H-ch,cy-ch/2))
        im=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.BILINEAR)
    return im
for i in range(int(DUR*FPS)):
    frame(i/FPS).save(f"frames/f{i:04d}.png")
