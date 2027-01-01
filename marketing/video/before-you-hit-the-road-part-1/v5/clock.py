"""The film's clock. r(t) turns a time in the recording (assets/vo/master/narration.mp3) into a time in the film; a short breath is added before each check."""
import math
LEAD=.35; FPS=30
CUTS=[(4.41,.10),(13.01,.45),(25.23,.45),(36.39,.45),(56.46,.45),(72.37,.30),(78.14,.30)]      # recording time of a pause, extra silence put there
def r(t): return LEAD+t+sum(g for c,g in CUTS if t>=c)
TAG=r(81.79)+1.4; WORDS=[(86.14,87.44,TAG),(87.44,88.85,TAG+1.65),(88.85,89.73,TAG+3.41)]       # the logo line from part1.mp3: MotorPal. / Know your vehicle / better.
SH=[("hero",0,"cut"),("lamp",r(2.71)-.45,"cutblur"),("dates",r(4.71)-.45,"whipup"),("orbit",r(9.63)-.35,"push"),("wheel",r(13.35)-.45,"whip"),("pillar_spot",r(18.42)-.35,"whip"),("sticker",r(20.96)-.45,"push"),("tread",r(25.67)-.5,"iris"),("bulge",r(32.16)-.45,"whip"),
    ("bonnet",r(36.80)-.5,"whipup"),("bay",r(38.77)-.25,"push"),("pull",r(46.95)-.4,"whip"),("cool",r(52.63)-.4,"whip"),("away",r(72.83)-.45,"iris"),("board",r(78.40)-.35,"soft"),("tag",r(81.79)+.6,"soft")]
TOTAL=round((WORDS[2][2]+.88+1.35)*FPS)/FPS
X={"cutblur":.3,"whipup":.4,"whip":.4,"push":.45,"iris":.5,"soft":.45,"cut":0}      # how long each change-over takes; the incoming shot starts at its own time
def span(n):
    i=[s[0] for s in SH].index(n); a=SH[i][1]; b=SH[i+1][1]+X[SH[i+1][2]] if i+1<len(SH) else TOTAL; return a,b
CG=["hero","lamp","dates","orbit","wheel","pillar_spot","sticker","bulge","bonnet","away"]
def frames(n): a,b=span(n); return math.ceil((b-a)*15)+2      # rendered at 15 a second, the rest filled in by flow.py
if __name__=="__main__":
    for n,a,k in SH: print("%-12s %6.2f %6.2f  %.2f %s"%(n,*span(n),span(n)[1]-a,k), frames(n) if n in CG else "")
    print("total",TOTAL,"frames",sum(map(frames,CG)))
