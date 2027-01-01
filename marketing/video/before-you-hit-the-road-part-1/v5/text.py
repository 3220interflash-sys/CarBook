"""Words over the look frames, same type style as the warning light reels."""
import os; from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__)); FD=H+"/../../dashboard-lights-part-2/assets/fonts/plus-jakarta-sans/PlusJakartaSans-"; fo=lambda w,s:ImageFont.truetype(FD+w+".ttf",int(s)); WH,GR="#FFFFFF","#00C47F"
def width(s,f,tr): return sum(f.getlength(q)+tr for q in s)-tr
def spaced(d,cx,y,s,f,c,tr):
    x=cx-width(s,f,tr)/2
    for q in s: d.text((x,y),q,font=f,fill=c); x+=f.getlength(q)+tr
def shade(im,a=150,to=820):
    g=Image.new("L",(1,1920)); [g.putpixel((0,y),int(a*max(0,min(1,(to-y)/480)))) for y in range(1920)]; im.paste(Image.new("RGB",im.size,(4,14,10)),(0,0),g.resize(im.size))
def card(im,l,h,ch=0,a=1,a2=None):   # a and a2: how far the two lines have come in
    a2=a if a2 is None else a2; o=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    for i in range(4 if ch else 0): x=342+i*100; d.rectangle((x,290,x+92,295),fill=(0,196,127,int(255*a)) if i<ch else (255,255,255,int(95*a)))
    A=lambda c,k:tuple(int(c[j:j+2],16) for j in(1,3,5))+(int(255*k),)
    spaced(d,540,330+18*(1-a),l,fo("Regular",50),A(WH,a),7); s=84
    while width(h,fo("ExtraBold",s),s*.05)>900: s-=1
    spaced(d,540,392+24*(1-a2),h,fo("ExtraBold",s),A(WH,a2),s*.05); im.paste(o,(0,0),o)
def small(im,lines,y=1540,a=1):
    o=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(o); f=fo("SemiBold",34); w=max(f.getlength(t) for t in lines); d.rounded_rectangle((540-w/2-30,y-18,540+w/2+30,y+46*len(lines)+8),18,fill=(6,16,12,int(190*a))); [d.text((540,y+46*i),t,font=f,fill=(255,255,255,int(255*a)),anchor="ma") for i,t in enumerate(lines)]; im.paste(o,(0,0),o)
def ring(im,cx,cy,rx,ry,k=1,label=None,at=None,col=(0,196,127),a=1):   # drawn on in the order a pen would, then the label
    o=Image.new("RGBA",(im.width*2,im.height*2),(0,0,0,0)); d=ImageDraw.Draw(o); b=[2*v for v in(cx-rx,cy-ry,cx+rx,cy+ry)]; d.arc(b,-90,-90+360*k,fill=col+(int(255*a),),width=18); o=o.resize(im.size,Image.LANCZOS)
    if label and k>=1:
        d=ImageDraw.Draw(o); f=fo("Bold",38); w=max(f.getlength(t) for t in label); x,y=at; h=48*len(label)+24; d.rounded_rectangle((x-w/2-26,y,x+w/2+26,y+h),16,fill=col+(int(255*a),)); [d.text((x,y+10+48*i),t,font=f,fill=(255,255,255,int(255*a)) if col[0]>100 else (4,20,14,int(255*a)),anchor="ma") for i,t in enumerate(label)]
    im.paste(o,(0,0),o)
