"""Silent motion preview: camera moves and transitions. python3 preview.py <frames dir> <out.mp4>"""
import sys,cv2,glob,subprocess,numpy as np; from PIL import Image; from text import *; import photos as P
FR,OUT=sys.argv[1:3]; FPS=30; sm=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,t))); pop=lambda t:1-(1-min(1,max(0,t)))**3
V=["Locations may vary by vehicle.","Check your owner’s manual."]; AM=(226,120,0); W,HH=1080,1920
def cg(n): L=sorted(glob.glob(f"{FR}/{n}/*.jpg")); return lambda i:cv2.resize(cv2.imread(L[min(max(i,0),len(L)-1)]),(W,HH),interpolation=cv2.INTER_CUBIC)
bay,s=P.b,P.t; KEY=[(0,(1085,784,1566)),(.5,(1085,784,1540)),(1.5,(985,600,640)),(3.1,(985,600,585)),(3.9,(1215,430,660)),(6.2,(1215,430,605))]
def view(t):
    for (a,p),(b,q) in zip(KEY,KEY[1:]):
        if t<=b: k=sm((t-a)/(b-a)) if b-a<1.2 else (t-a)/(b-a); return (*(p[i]+(q[i]-p[i])*k for i in(0,1)),p[2]*(q[2]/p[2])**k)
    return KEY[-1][1]
def photo(t):
    cx,cy,h=view(t); k=HH/(h*s); return cv2.warpAffine(bay,np.float32([[k,0,W/2-cx*s*k],[0,k,HH/2-cy*s*k]]),(W,HH),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def at(t,x,y): cx,cy,h=view(t); k=HH/h; return (x-cx)*k+W/2,(y-cy)*k+HH/2,k
# shot: name, seconds, transition into the next one
SH=[("hero",2.5,"whipup"),("dates",2.2,"push"),("wheel",2.0,"whip"),("photo",6.2,"iris"),("away",2.4,None)]; X=.40; src={n:cg(n) for n,_,_ in SH if n!="photo" and glob.glob(f"{FR}/{n}/*.jpg")}
def frame(n,t):
    if n=="photo": return photo(t)
    return src[n](round(t*FPS))
def words(im,n,t,d):
    i=Image.fromarray(im[...,::-1]); out=1-pop((t-d+.25)/.25) if n!="away" else 1
    def c(a,l,h,ch,b=99,sh=150): v=pop((t-a)/.4)*(1-pop((t-b)/.25)); v2=pop((t-a-.15)/.4)*(1-pop((t-b)/.25)); shade(i,sh*v*out) if v*out>0 else 0; card(i,l,h,ch,v*out,v2*out) if v*out>.01 else 0
    if n=="hero": c(.35,"HAVE YOU CHECKED","YOUR CAR?",0,sh=70)
    if n=="wheel": c(.42,"CHECK THEM COLD.","BEFORE YOU DRIVE.",1,sh=110)
    if n=="away": c(.45,"FOUR CHECKS.","DONE.",0,sh=70)
    if n=="photo":
        c(1.2,"FIND","THE DIPSTICK.",3,3.0); c(3.8,"ENGINE COLD.","CAP CLOSED.",4)
        v=pop((t-.9)/.4)*out; small(i,V,a=v) if v>.01 else 0
        if 1.5<t<3.3: x,y,k=at(t,980,607); ring(i,x,y,62*k,95*k,pop((t-1.5)/.5),["DIPSTICK"],(x,y+110*k),a=1-pop((t-3.0)/.2))
        if t>3.9: x,y,k=at(t,1273,368); ring(i,x,y,68*k,58*k,pop((t-3.9)/.5),["COOLANT"],(x+30,y+68*k),a=out)
        if t>4.6: x,y,k=at(t,1155,395); ring(i,x,y,58*k,30*k,pop((t-4.6)/.5),["WASHER WATER","NOT THIS ONE"],(x-20,y+44*k),AM,a=out)
    return np.array(i)[...,::-1].copy()
def blur(im,k,ax): k=int(k)|1; return im if k<3 else cv2.blur(im,(k,1) if ax==0 else (1,k))
def zoom(im,z): return cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,HH/2*(1-z)]]),(W,HH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def zblur(im,z,am): return np.mean([zoom(im,z*(1+am*j/7)).astype(np.float32) for j in range(8)],0).astype(np.uint8)
def mixin(a,b,k,kind):
    e=sm(k); sp=np.sin(np.pi*k)
    if kind in("whip","whipup"):
        ax=0 if kind=="whip" else 1; L=(W,HH)[ax]; o=int(e*L); j=np.concatenate([a,b],1) if ax==0 else np.concatenate([b,a],0); o=o if ax==0 else L-o; f=j[:,o:o+W] if ax==0 else j[o:o+HH]; return blur(f,sp*240,ax)
    if kind=="push": A=zblur(a,1+1.6*e*e,.22*sp); B=zblur(b,1.35-.35*e,.12*sp); w=sm((k-.35)/.3); return (A*(1-w)+B*w).astype(np.uint8)
    if kind=="iris":
        r=e*1180; yy,xx=np.ogrid[:HH,:W]; d=np.sqrt((xx-700)**2+(yy-800)**2); m=np.clip((r-d)/5+.5,0,1)[...,None].astype(np.float32); rg=np.clip(1-abs(d-r)/9,0,1)[...,None]*(1 if k<.97 else 0); f=a*(1-m)+zoom(b,1.18-.18*e)*m; return (f*(1-rg)+np.array((127,196,0))*rg).astype(np.uint8)
st=[0]; [st.append(st[-1]+d-(X if tr else 0)) for _,d,tr in SH]; N=round(st[-1]*FPS)
def composed(t):   # each shot owns the time up to the next one's start; its first X seconds are the change-over
    i=max(j for j in range(len(SH)) if t>=st[j]-1e-9); n,d,tr=SH[i]; u=t-st[i]
    if i and u<X: return mixin(frame(SH[i-1][0],SH[i-1][1]-X+u),frame(n,u),u/X,SH[i-1][2])
    return words(frame(n,u),n,u,d-(X if tr else 0))
if __name__=="__main__":
    if len(sys.argv)>3: [cv2.imwrite(f"{sys.argv[3]}/p_{float(t):05.2f}.jpg",composed(float(t))) for t in sys.argv[4:]]; print("length",N/FPS,st); sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(composed(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print("frames",N,N/FPS)
