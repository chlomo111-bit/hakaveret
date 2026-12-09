from PIL import Image, ImageDraw, ImageFont
W,H=1080,1350
ESP=(12,10,7); CREAM=(246,238,222); GOLD=(208,168,88); YEL=(255,194,75)
def F(s,w=900):
    f=ImageFont.truetype("Heebo.ttf",s); f.set_variation_by_axes([w]); return f
def T(d,xy,t,f,c,a="mm"): d.text(xy,t,font=f,fill=c,anchor=a,direction="rtl")
im=Image.new("RGB",(W,H),ESP); d=ImageDraw.Draw(im)
# subtle diagonal barber stripes top band
for i in range(-4,40):
    x=i*60; d.polygon([(x,0),(x+30,0),(x+30-40,40),(x-40,40)],fill=(194,69,47) if i%3==0 else ((47,90,160) if i%3==1 else CREAM))
d.rectangle((0,40,W,46),fill=GOLD)
d.text((W/2,112),"Barber",font=F(46,900),fill=CREAM,anchor="rm")
d.text((W/2,112),"Shops",font=F(46,900),fill=GOLD,anchor="lm")
T(d,(W/2,225),"הלקוח לא הגיע",F(104),CREAM)
T(d,(W/2,338),"והכיסא נשאר ריק?",F(104),YEL)
# phone
px0,py0,px1,py1=250,430,830,1170
d.rounded_rectangle((px0,py0,px1,py1),64,fill=(28,24,18),outline=GOLD,width=6)
d.rounded_rectangle((px0+22,py0+22,px1-22,py1-22),46,fill=(11,20,20))
d.rounded_rectangle((px0+22,py0+22,px1-22,py0+120),46,fill=(7,94,84))
d.rectangle((px0+22,py0+80,px1-22,py0+120),fill=(7,94,84))
d.ellipse((px0+50,py0+36,px0+100,py0+86),fill=GOLD)
T(d,(px1-60,py0+72),"תזכורת תור",F(38,800),"white","rm")
# bubble
bx0,by0,bx1,by1=px0+52,py0+170,px1-52,py0+470
d.rounded_rectangle((bx0,by0,bx1,by1),30,fill=(30,60,52))
T(d,(bx1-26,by0+56),"היי דניאל ✂",F(40,800),"white","rm") if False else T(d,(bx1-26,by0+56),"היי דניאל",F(42,800),"white","rm")
T(d,(bx1-26,by0+128),"מחר ב-17:30 יש לך תור",F(40,700),(225,235,230),"rm")
T(d,(bx1-26,by0+190),"לתספורת אצלנו 💈"[:-2],F(40,700),(225,235,230),"rm")
T(d,(bx1-26,by0+252),"מגיע או צריך לשנות?",F(40,800),YEL,"rm")
# buttons
def btn(y,txt,col,fg,check):
    d.rounded_rectangle((px0+52,y,px1-52,y+88),44,fill=col)
    T(d,((px0+px1)/2+30,y+44),txt,F(44),fg)
    if check:
        cx,cy=px0+52+80,y+44
        d.line([(cx-18,cy),(cx-4,cy+14),(cx+22,cy-16)],fill=fg,width=9,joint="curve")
    else:
        cx,cy=px0+52+80,y+44
        d.line([(cx-16,cy+16),(cx+14,cy-14)],fill=fg,width=9)
        d.polygon([(cx+14,cy-14),(cx+22,cy-22),(cx+8,cy-22)],fill=fg)
btn(py0+500,"מגיע",(37,160,96),"white",True)
btn(py0+612,"צריך לשנות",(70,62,50),CREAM,False)
T(d,(W/2,1240),"בלי להתקשר. בלי תורים ריקים.",F(56),CREAM)
d.rounded_rectangle((W/2-240,1268,W/2+240,1330),31,fill=GOLD)
T(d,(W/2,1299),"99 ₪ לחודש, בלי התחייבות",F(34,900),ESP)
im.save("barber_reminder.jpg",quality=93)
