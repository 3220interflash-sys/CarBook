import sys; from PIL import Image, ImageDraw, ImageFont
S="/tmp/claude-0/s/491817284118/scratchpad"; FD="/home/user/CarBook/marketing/video/dashboard-lights-part-2/assets/fonts/plus-jakarta-sans/PlusJakartaSans-"
K,RD,AM,GR,WH="#1F1B18","#8E150E","#944900","#00623B","#FFF9F0"
fo=lambda w,s: ImageFont.truetype(FD+w+".ttf",s)
def tx(d,cx,y,s,f,c,tr):
    w=sum(f.getlength(q)+tr for q in s)-tr; x=cx-w/2
    for q in s: d.text((x,y),q,font=f,fill=c); x+=f.getlength(q)+tr
def w_(s,f,tr): return sum(f.getlength(q)+tr for q in s)-tr
L=[("boot",0,"HAVE YOU CHECKED","YOUR CAR?",K,GR,[]),("calendar",0,"15–17 · 22–24 JANUARY","TWO LONG WEEKENDS.",K,GR,[]),
("pressure",1,"CHECK THEM COLD.","BEFORE YOU DRIVE.",K,GR,[]),("sticker",1,"FULL CAR?","USE FULL LOAD.",WH,WH,[]),
("tread",2,"WORN, CUT OR CRACKED?","GET IT CHECKED.",K,AM,[("NAIL",(430,1152),(300,800)),("WORN EDGE",(826,945),(826,800))]),("bulge",2,"A BULGE?","DON’T START THE TRIP.",K,RD,[]),
("bay",3,"NEXT, OPEN","THE BONNET.",WH,WH,[]),("baydip",3,"FIND","THE DIPSTICK.",WH,WH,[]),("cutaway",3,"IT REACHES DOWN","INTO THE OIL.",WH,WH,[]),("dip",3,"OIL SHOULD SIT","BETWEEN THE MARKS.",K,GR,[]),
("baycool",4,"ENGINE COLD.","FIND THE COOLANT TANK.",WH,WH,[]),("coolant",4,"DON’T OPEN IT.","JUST LOOK.",K,GR,[]),("hills",5,"FOUR CHECKS.","DONE.",K,GR,[])]
import os
L=[q for q in L if os.path.exists(f"{S}/looks/{q[0]}.jpg")]
for k,ch,l,h,c1,c2,lab in L:
    im=Image.open(f"{S}/looks/{k}.jpg").convert("RGB"); im=im.resize((1080,1920)); 
    if c1==WH:
        g=Image.new("L",(1,1920)); [g.putpixel((0,y),int(120*max(0,min(1,(760-y)/420)))) for y in range(1920)]; im.paste(Image.new("RGB",im.size,(6,20,14)),(0,0),g.resize(im.size))
    d=ImageDraw.Draw(im,"RGBA")
    if k=="dip": # the blade runs behind the words: set them beside it
        pass
    if 1<=ch<=4:
        for i in range(4): x=540-198+i*100; d.rectangle((x,290,x+92,295),fill=(0,168,107,255) if i<ch else ((255,249,240,90) if c1==WH else (31,27,24,60)))
    f=fo("Regular",50); tx(d,540,330,l,f,c1,7); s=84
    while w_(h,fo("ExtraBold",s),s*.05)>900: s-=1
    tx(d,540,392,h,fo("ExtraBold",s),c2,s*.05)
    for t,(px,py),(lx,ly) in lab: f=fo("Bold",34); d.line((px,py,lx,ly+46),fill="#E07A00",width=5); tx(d,lx,ly,t,f,K,2)
    if k in("bay","baydip","baycool"): f=fo("SemiBold",34); tx(d,540,1556,"Locations may vary by vehicle.",f,"#06281B",0); tx(d,540,1600,"Check your owner’s manual.",f,"#06281B",0)
    if k=="coolant": f=fo("Medium",32); tx(d,885,1610,"Not this one:",f,K,0); tx(d,885,1652,"washer water",f,K,0)
    im.save(f"{S}/looks/c_{k}.png")
n=[q[0] for q in L]
W=420; H=747
for j,part in enumerate((n[:8],n[8:])):
    o=Image.new("RGB",(4*W,2*H),"#111"); [o.paste(Image.open(f"{S}/looks/c_{k}.png").resize((W,H),Image.LANCZOS),(W*(i%4),H*(i//4))) for i,k in enumerate(part)]; o.save(f"{S}/cs{j}.png")
