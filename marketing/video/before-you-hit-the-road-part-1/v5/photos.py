"""Crops the licensed photos for a phone screen and takes brand marks off. Originals live in PHOTO_DIR (see CREDITS.md)."""
import os,cv2,numpy as np
D=os.environ.get("PHOTO_DIR","/tmp/claude-0/s/491817284118/scratchpad/stock"); H=os.path.dirname(os.path.abspath(__file__)); os.makedirs(H+"/photos",exist_ok=True)
def rd(i): a=cv2.imread(f"{D}/o{i}.jpg"); return a,a.shape[1]/2353
def erase(a,s,poly,r=9):   # fill from the surroundings, then put the photo's own grain back
    P=(np.array(poly)*s).astype(int); x,y=P.min(0)-60; X,Y=P.max(0)+60; c=a[y:Y,x:X].copy(); k=3; q=cv2.resize(c,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); m=np.zeros(q.shape[:2],np.uint8); cv2.fillPoly(m,[((P-[x,y])/k).astype(int)],255)
    f=cv2.inpaint(q,m,r,cv2.INPAINT_TELEA); f=cv2.GaussianBlur(f,(0,0),2.5); f=cv2.resize(f,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC).astype(float)+np.random.default_rng(1).normal(0,3,c.shape[:2])[...,None]
    w=np.zeros(c.shape[:2],np.float32); cv2.fillPoly(w,[P-[x,y]],1); w=cv2.GaussianBlur(w,(0,0),6)[...,None]; a[y:Y,x:X]=np.clip(c*(1-w)+f*w,0,255).astype(np.uint8)
def crop(a,s,cx,cy,h,out,W=1620):
    w=h*9/16; x,y=int((cx-w/2)*s),int((cy-h/2)*s); c=a[max(0,y):y+int(h*s),max(0,x):x+int(w*s)]; c=cv2.resize(c,(W,W*16//9),interpolation=cv2.INTER_LANCZOS4 if c.shape[1]<W else cv2.INTER_AREA); cv2.imwrite(f"{H}/photos/{out}.jpg",c,[1,90]); print(out,c.shape,round(w*s))
el=lambda cx,cy,rx,ry,n=40:[(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in np.linspace(0,6.283,n)]
b,t=rd(4116220); erase(b,t,el(1357,401,46,17)); erase(b,t,[(1082,790),(1140,790),(1140,812),(1082,812)]); erase(b,t,[(683,608),(750,595),(742,652),(676,664)])
if __name__=="__main__":
  crop(b,t,1085,784,1566,"bay"); crop(b,t,985,600,620,"dipstick"); crop(b,t,1215,430,640,"tanks")
  a,s=rd(6870297); erase(a,s,[(1005,800),(1075,815),(1150,590),(1130,560),(1068,560),(1040,690)],15); crop(a,s,1035,784,1566,"pull")
  c,u=rd(20303832); crop(c,u,1160,660,1320,"tread")
