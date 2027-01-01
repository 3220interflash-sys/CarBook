"""The whole film, picture only. python3 film.py <frames dir> <out.mp4> [first last]   or   film.py <frames dir> stills <dir> t t t"""
import sys,os,cv2,glob,json,subprocess,functools,numpy as np; sys.argv,A=[sys.argv[0],sys.argv[1],"-"],sys.argv[1:]
from text import *; import photos as P; from flow import between; from clock import *; from preview import sm,pop,mixin,zblur,zoom,ring
cv2.setNumThreads(1); FR=A[0]; W,HH=1080,1920; AM=(226,120,0); GN=(0,196,127); TR=json.load(open(H+"/track.json")); V=["Locations may vary by vehicle.","Check your owner’s manual."]; N=round(TOTAL*FPS); ED={n:span(n) for n,_,_ in SH}
@functools.lru_cache(6)
def raw(n,i): L=sorted(glob.glob(f"{FR}/{n}/*.jpg")); return cv2.imread(L[min(i,len(L)-1)])
def crisp(a): a=cv2.resize(a,(W,HH),interpolation=cv2.INTER_CUBIC); return cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0)
def cg(n,t):
    j=max(0,round((t-ED[n][0])*FPS)); m=f"{FR}/{n}_mid/{j:04d}.jpg"   # real in-between frames where the guessed ones smudge the lettering
    if j%2 and os.path.exists(m): return crisp(cv2.imread(m))
    return crisp(raw(n,j//2) if j%2==0 else between(raw(n,j//2),raw(n,j//2+1)))
def track(n,t): L=TR[n]; x=min(max(0,(t-ED[n][0])*15),len(L)-1.001); i=int(x); f=x-i; return [(a[0]*(1-f)+b[0]*f,a[1]*(1-f)+b[1]*f) for a,b in zip(L[i],L[i+1])]
bay,sc=P.b,P.t
def path(K,t):
    if t<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K,K[1:]):
        if t<=b: k=sm((t-a)/(b-a)) if b-a<1.6 else (t-a)/(b-a); return (*(p[i]+(q[i]-p[i])*k for i in(0,1)),p[2]*(q[2]/p[2])**k)
    return K[-1][1]
WIDE=(1085,784,1560); KB=[(ED["bay"][0],WIDE),(r(40.2),(1085,784,1535)),(r(41.5),(985,600,650)),(ED["bay"][1],(985,600,560))]
KC=[(ED["cool"][0],(1000,640,900)),(r(56.6),(1085,784,1500)),(r(61.3),(1100,760,1440)),(r(62.6),(1215,430,670)),(ED["cool"][1],(1215,430,590))]
def photo(v): cx,cy,h=v; k=HH/(h*sc); return cv2.warpAffine(bay,np.float32([[k,0,W/2-cx*sc*k],[0,k,HH/2-cy*sc*k]]),(W,HH),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
at=lambda v,x,y:((x-v[0])*HH/v[2]+W/2,(y-v[1])*HH/v[2]+HH/2,HH/v[2])
pl=lambda n:cv2.imread(f"{H}/photos/{n}.jpg"); PULL,TREAD=pl("pull"),pl("tread")
def still(a,z,dx=0,dy=0): k=W/a.shape[1]*z; return cv2.warpAffine(a,np.float32([[k,0,W/2-a.shape[1]/2*k+dx],[0,k,HH/2-a.shape[0]/2*k+dy]]),(W,HH),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
show=lambda t,a,b,i=.4,o=.25:pop((t-a)/i)*(1-pop((t-b)/o))
im_=lambda f:Image.fromarray(f[...,::-1]); cv_=lambda i:np.array(i)[...,::-1].copy()
def chip(i,x,y,L,v,col=GN):
    if v<.01: return
    o=Image.new("RGBA",i.size,(0,0,0,0)); d=ImageDraw.Draw(o); f=fo("Bold",38); w=max(f.getlength(q) for q in L); y+=16*(1-v); d.rounded_rectangle((x-w/2-26,y,x+w/2+26,y+48*len(L)+24),16,fill=col+(int(255*v),)); [d.text((x,y+10+48*j),q,font=f,fill=(4,20,14,int(255*v)) if col==GN else (255,255,255,int(255*v)),anchor="ma") for j,q in enumerate(L)]; i.paste(o,(0,0),o)
def band(i,pts,v,col=GN):   # a marker pen outline round a row of the sticker
    if v<.01: return
    o=Image.new("RGBA",i.size,(0,0,0,0)); d=ImageDraw.Draw(o); a,b,c,e=pts; q=[a,b,e,c]; d.polygon(q,fill=col+(int(70*v),)); d.line(q+[a,b],fill=col+(int(255*v),),width=7,joint="curve"); i.paste(o,(0,0),o)
TK0=r(65.63)-.35; TKN=len(glob.glob(f"{FR}/tank/*.png"))
@functools.lru_cache(4)
def tank(i): return cv2.imread(f"{FR}/tank/{min(i,TKN-1):04d}.png",-1).astype(np.float32)
def put_tank(f,t):
    v=pop((t-TK0)/.55)
    if v<=0 or not TKN: return f
    x=(t-TK0)*15; i=int(x); q=x-i; a,b=tank(i),tank(i+1); m=a*(1-q)+b*q; z=(.92+.08*v)*1240/m.shape[1]; M=np.float32([[z,0,W/2+20-m.shape[1]/2*z],[0,z,1010+40*(1-v)-m.shape[0]/2*z]]); m=cv2.warpAffine(m,M,(W,HH),flags=cv2.INTER_CUBIC); al=np.clip(m[...,3:]/255,0,1)*v; return np.clip(f*(1-al)+np.clip(m[...,:3],0,255)*al,0,255).astype(np.uint8)
def shot(n,t):   # one shot with everything that is pinned to the picture
    a,b=ED[n]
    if n in("hero","lamp","dates","orbit","wheel","bonnet","away","tag"): return cg(n,t) if n!="tag" else raw("tag",round((t-a)*FPS))
    if n=="pillar_spot":
        i=im_(cg(n,t)); (x0,y0),(x,y),(x1,y1)=track(n,t); ring(i,x,y,60,(y1-y0)/2,pop((t-r(18.9))/.5),["STICKER IS IN HERE"],(x,y1+28)); return cv_(i)
    if n=="sticker":
        i=im_(cg(n,t)); q=track(n,t); band(i,q[:4],show(t,r(22.3),r(23.7))); band(i,q[4:],show(t,r(24.1),b)); small(i,["Example only. Use the numbers","on your own car."],1620,show(t,a+.5,b)); return cv_(i)
    if n=="tread":
        u=(t-a)/(b-a); f=still(TREAD,1.02+.10*u,0,-60*u); i=im_(f); v=show(t,r(27.75),r(29.4))
        if v>.01:
            o=Image.new("RGBA",i.size,(0,0,0,0)); d=ImageDraw.Draw(o); [d.rounded_rectangle(q,26,fill=GN+(int(60*v),),outline=GN+(int(255*v),),width=7) for q in((30,640,215,1480),(880,640,1050,1480))]; i.paste(o,(0,0),o); chip(i,540,1000,["SAME WEAR ON","BOTH SIDES?"],v)
        return cv_(i)
    if n=="bulge":
        i=im_(cg(n,t)); (x,y),=track(n,t); k=pop((t-r(32.75))/.5); ring(i,x,y,150+30*(t-a)/(b-a),150+30*(t-a)/(b-a),k,["BULGE"],(x,y+205),AM); return cv_(i)
    if n=="bay":
        v=path(KB,t); i=im_(photo(v)); x,y,k=at(v,980,607); t0=r(43.3)
        if t>t0: ring(i,x,y,62*k,95*k,pop((t-t0)/.5),["DIPSTICK"],(x,y+110*k))
        small(i,V,a=show(t,a+.7,b)); return cv_(i)
    if n=="pull": u=(t-a)/(b-a); i=im_(still(PULL,1.0+.10*u,0,30*u)); small(i,["No dipstick? Check the screen","or your manual."],a=show(t,a+.6,b)); return cv_(i)
    if n=="cool":
        v=path(KC,t); f=photo(v); g=sm((t-TK0+.1)/.5); i=im_(f); w=show(t,r(62.7),TK0-.1)
        if w>.01:
            x,y,k=at(v,1273,368); ring(i,x,y,68*k,58*k,pop((t-r(62.7))/.5),["COOLANT"],(x+30,y+68*k),a=w)
            if t>r(63.6): x,y,k=at(v,1155,395); ring(i,x,y,58*k,30*k,pop((t-r(63.6))/.5),["WASHER WATER","NOT THIS ONE"],(x-20,y+44*k),AM,a=w)
        small(i,V,a=show(t,r(57.3),TK0-.1)); f=cv_(i)
        if g>0: s=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(W,HH),interpolation=cv2.INTER_CUBIC)*np.float32([.30,.32,.27]); f=(f*(1-g)+s*g).astype(np.uint8); f=put_tank(f,t); i=im_(f); chip(i,665,520,["KEEP IT CLOSED"],show(t,r(67.35),r(69.0))); small(i,["Example tank. Yours may look different."],1590,show(t,TK0+.6,b)); f=cv_(i)
        return f
    if n=="board": return board(t)
@functools.lru_cache(1)
def boardbg(): f=cg("away",ED["away"][1]); return np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),(0,0),7),(W,HH),interpolation=cv2.INTER_CUBIC)*np.float32([.26,.27,.22]),0,255).astype(np.uint8)
ROWS=[("TYRE PRESSURE","Cold tyres. Number by the driver’s door."),("TYRE CONDITION","Look for wear, cuts and bulges."),("ENGINE OIL","Find the dipstick, or ask."),("COOLANT","Engine cold. Between MIN and MAX.")]
def board(t):
    a,b=ED["board"]; i=im_(zoom(boardbg(),1.02+.02*(t-a)/(b-a))); o=Image.new("RGBA",i.size,(0,0,0,0)); d=ImageDraw.Draw(o); w=lambda v,c=(255,255,255):c+(int(255*v),); v=pop((t-a-.15)/.4); spaced(d,540,330+18*(1-v),"BEFORE YOU GO",fo("Regular",46),w(v),7); spaced(d,540,392+22*(1-v),"SAVE THIS.",fo("ExtraBold",92),w(v),4.6)
    for j,(h,l) in enumerate(ROWS):
        v=pop((t-a-.35-.14*j)/.4); y=585+168*j+24*(1-v); d.ellipse((112,y,196,y+84),fill=w(v,GN)); d.text((154,y+42),str(j+1),font=fo("ExtraBold",46),fill=w(v,(4,20,14)),anchor="mm"); d.text((232,y-2),h,font=fo("ExtraBold",46),fill=w(v)); d.text((232,y+54),l,font=fo("Medium",34),fill=w(.86*v))
    v=pop((t-r(79.95))/.4); y=1292+20*(1-v)
    if v>.01: d.rounded_rectangle((112,y,968,y+170),28,fill=w(v,GN)); d.text((540,y+26),"NEXT: PART 2",font=fo("ExtraBold",52),fill=w(v,(4,20,14)),anchor="ma"); d.text((540,y+102),"Wipers · Lights · Battery · Leaks",font=fo("SemiBold",36),fill=w(v,(4,20,14)),anchor="ma")
    v=pop((t-a-.9)/.4); [d.text((540,1530+44*j),q,font=fo("Medium",32),fill=w(.8*v),anchor="ma") for j,q in enumerate(("Basic checks only. Not sure?","See a professional before you travel."))]; i.paste(o,(0,0),o); return cv_(i)
# words across the top: in, second line in, out, small line, big line, check number, shade behind
C=[(.15,r(1.33),r(2.55),"TRIP PLANNED.","BAGS PACKED.",0,80),(r(2.75),r(3.15),r(4.35),"HAVE YOU CHECKED","YOUR CAR?",0,145),(r(9.9),r(10.9),r(12.95),"FOUR QUICK CHECKS","BEFORE YOU GO.",0,120),
 (r(13.3),r(13.55),r(15.2),"FIRST","TYRE PRESSURE.",1,130),(r(15.5),r(15.9),r(17.95),"CHECK THEM COLD.","BEFORE YOU DRIVE.",1,160),(r(18.5),r(18.9),r(20.45),"YOUR NUMBER IS BY","THE DRIVER’S DOOR.",1,150),(r(21.05),r(21.9),r(23.6),"FULL CAR?","USE FULL LOAD.",1,120),(r(23.85),r(24.1),r(25.1),"DON’T FORGET","THE SPARE.",1,190),
 (r(25.6),r(25.85),r(27.55),"NOW LOOK AT","THE TYRES.",2,190),(r(29.6),r(30.5),r(31.7),"CUT, CRACKED OR NAILED?","GET IT CHECKED.",2,190),(r(32.3),r(33.3),r(35.95),"A BULGE?","DON’T START THE TRIP.",2,110),(r(36.7),r(36.95),r(38.4),"NEXT","ENGINE OIL.",3,120),(r(38.85),r(39.1),r(40.3),"OPEN","THE BONNET.",3,175),(r(40.9),r(41.3),r(46.45),"FIND","THE DIPSTICK.",3,175),
 (r(47.0),r(48.5),r(52.1),"HOW TO CHECK IT?","FULL VIDEO COMING.",3,175),(r(52.7),r(54.2),r(56.2),"NOT SURE?","ASK YOUR MECHANIC.",3,175),(r(56.75),r(57.0),r(58.5),"LAST ONE","COOLANT.",4,175),(r(58.85),r(59.3),r(61.4),"ENGINE COLD.","CAP CLOSED.",4,175),(r(61.95),r(62.3),r(65.1),"LOOK FOR A","SEE-THROUGH TANK.",4,175),(r(65.63),r(66.2),r(68.95),"LEVEL BETWEEN","MIN AND MAX.",4,90),(r(69.3),r(70.4),r(72.05),"KEEPS DROPPING?","GET IT CHECKED.",4,90),
 (r(73.6),r(74.0),r(78.0),"FOUR CHECKS.","DONE.",0,90)]
SHD=[(c[0]-.3,(C[k+1][0]+.1 if k+1<len(C) and C[k+1][0]-c[2]<1.3 else c[2]),c[6]) for k,c in enumerate(C)]   # shade behind the words: eases in and out, and stays on between cards that follow closely
def words(f,t):
    L=[c for c in C if c[0]<t<c[2]+.25]; k=max(v*sm(min(1,max(0,(t-a)/.5)))*(1-sm(min(1,max(0,(t-b)/.6)))) for a,b,v in SHD)
    if not L and k<.5: return f
    i=im_(f); shade(i,k)
    for a,a2,b,l,h,ch,_ in L: z=1-pop((t-b)/.25); card(i,l,h,ch,pop((t-a)/.4)*z,pop((t-a2)/.4)*z)
    return cv_(i)
def composed(t):
    j=max(k for k in range(len(SH)) if t>=SH[k][1]-1e-6); n,a,kind=SH[j]; f=shot(n,t); x=X[kind]
    if j and t-a<x:
        k=(t-a)/x; p=shot(SH[j-1][0],t)
        if kind=="soft": e=sm(k); f=(zoom(p,1+.05*e)*(1-e)+f*e).astype(np.uint8)
        else: f=mixin(p,f,k,"push" if kind=="cutblur" else kind)
    return words(f,t)
if __name__=="__main__":
    if A[1]=="stills": os.makedirs(A[2],exist_ok=True); [cv2.imwrite(f"{A[2]}/f_{float(t):06.2f}.jpg",composed(float(t))) for t in A[3:]]; sys.exit()
    a,b=(int(A[2]),min(int(A[3]),N)) if len(A)>2 else (0,N); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-","-threads","1","-c:v","libx264","-crf","10","-preset","ultrafast","-vf","scale=out_color_matrix=bt709:out_range=tv","-pix_fmt","yuv420p",A[1]],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(composed(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print("ok",a,b)
