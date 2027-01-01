"""Soundtrack. Free and local: the instruments of the warning light reels (dashboard-lights-part-2/tools/build_audio.py), public-domain car recordings, and the recorded voice. python3 sound.py -> ../assets/audio/mix.wav"""
import sys,os,types,numpy as np
from clock import *; import clock
H=os.path.dirname(os.path.abspath(__file__)); SRC=H+"/../../dashboard-lights-part-2/tools/build_audio.py"; OUT=H+"/../assets/audio"; os.makedirs(OUT,exist_ok=True)
tm=types.ModuleType("timing"); tm.SCHED={}; tm.TOTAL=TOTAL; tm.S=tm.L=tm.E=tm.FLASH=None; tm.shots=lambda:[]; sys.modules["timing"]=tm; src=open(SRC).read()
G={"__file__":SRC}; exec(src[:src.index("# section: start")],G); exec(src[src.index("def whoosh_syn"):src.index("light = lambda")],G); exec("def glass"+src.split("def glass")[1].split("\n")[0],G); exec(src[src.index("def loudnorm"):src.index("m = loudnorm(")],G)
globals().update({k:v for k,v in G.items() if k not in("OUT","__file__","r","HERE","src")}); NN=N; r=clock.r
music=np.zeros((NN,2)); A={n:span(n) for n,_,_ in SH}; z=lambda n:A[n][0]; END=TOTAL
# ---- music: warm F major at 100 bpm, light under the voice, lifting for the drive away
SEC=[(0,z("dates"),.5,.24,.18,.3,0,.6),(z("dates"),z("wheel"),.65,.36,.28,.45,.24,.5),(z("wheel"),z("tread"),.6,.3,.2,.4,.16,.45),(z("tread"),z("bulge"),.65,.34,.22,.42,.2,.45),(z("bulge"),z("bonnet"),.7,.2,.12,.3,0,.6),(z("bonnet"),z("pull"),.65,.34,.22,.42,.2,.45),(z("pull"),z("cool"),.6,.28,.2,.4,.12,.5),(z("cool"),r(69.2),.65,.32,.22,.4,.18,.5),(r(69.2),z("away"),.6,.2,.14,.3,0,.6),(z("away"),z("board"),.75,.44,.34,.5,.36,.45),(z("board"),z("tag"),.6,.34,.26,.4,.2,.5)]
PR=[(41,[57,60,65]),(36,[55,60,64]),(38,[57,62,65]),(34,[58,62,65])]
for a,b,sb,pu,br,ti,dr,pd in SEC:
    j=j0=int(np.ceil(a/(BEAT/4)-1e-6))
    while j*BEAT/4<b-.02:
        q=j*BEAT/4; bass,ch=PR[(j//16)%4]; s16=j%16
        if s16%8==0 or j==j0:
            d=min((8-s16%8)*BEAT/4,b-q)
            if d>.15: place(music,sub(hz(bass),d+.05),q,.30*sb)
        if s16==0 or j==j0:
            d=min((16-s16)*BEAT/4,b-q)
            if d>.3: [place(music,pad_note(hz(m),d+.55),q-.05,.20*pd,p) for m,p in zip(ch,(-.5,.1,.5))]; place(music,felt(hz(ch[2]+12),2.6),q,.07*pd,.2)
        if s16 in(6,11): place(music,felt(hz(ch[(j//16+s16)%3]+12),2.0),q,.05*pd,-.25)
        acc=(1,.45,.62,.45,.85,.45,.62,.72)[j%8]; place(music,synth(hz(bass+12+(12 if j%8 in(3,7) else 0)),.19,br,1.4),q,.17*pu*acc,.18*(-1)**j)
        if j%2==0: place(music,tick(1 if j%8==4 else 0),q,.07*ti*(1 if j%4==0 else .6),.35*(-1)**(j//2))
        if dr and s16 in(0,10): place(music,kick(),q,.42*dr)
        if dr and s16==8: place(music,snare(),q,.16*dr,.05)
        j+=1
g,LK,BT=z("tag"),WORDS[0][2]-.02,WORDS[2][2]; place(music,rise(.7),LK-.72,.05)
for q,d,ch,lv in((g,LK-g+.4,[53,60,65],.16),(LK,BT-LK+.4,[53,57,60,67],.22),(BT,END-BT,[41,53,60,65,69],.3)): [place(music,pad_note(hz(m),d),q,lv,-.5+i/max(1,len(ch)-1)) for i,m in enumerate(ch)]
for q,m in((LK,.5),(BT,.55)): place(music,sub(hz(41),min(2.4,END-q)),q,.34); place(music,kick(),q,m)
for i,m in enumerate((65,72,77)): place(music,glass(hz(m)),LK+.15*i,.13,-.3+.3*i)
for i,m in enumerate((77,84)): place(music,glass(hz(m),2.6),BT+.09*i,.12,.3-.6*i)
ir=rng.standard_normal((int(2.2*SR),2))*np.exp(-np.arange(int(2.2*SR))/SR*3.2)[:,None]
for c in(0,1): n=fast(NN+len(ir)); m=np.fft.irfft(np.fft.rfft(music[:,c],n)*np.fft.rfft(lowpass(ir[:,c],3500),n),n)[:NN]; music[:,c]+=m/(np.abs(m).max()+1e-9)*np.abs(music[:,c]).max()*.22
music=lowpass(music.T,13000).T; fo=np.clip((TOTAL-np.arange(NN)/SR)/.7,0,1)[:,None]; music*=fo
# ---- voice: the recording, opened up by the silences in clock.py, then the logo line
vo=np.zeros((NN,2)); dec=lambda f:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout,np.float32).astype(float); M=H+"/../assets/vo/master/"
def say(x,a,b,t): y=x[int(a*SR):int(b*SR)].copy(); k=int(.012*SR); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); y=bandpass(y,75,15000)+.12*bandpass(y,110,260); place(vo,y,t,.7071)
x=dec(M+"narration.mp3"); e=[0]+[c for c,_ in CUTS]+[len(x)/SR]
for c,_ in CUTS: print("pause at %.2f: %.1f dB"%(c,20*np.log10(np.sqrt(np.mean(x[int((c-.02)*SR):int((c+.02)*SR)]**2))+1e-9)))
for a,b in zip(e,e[1:]): say(x,a,b,r(a+1e-6))
y=dec(M+"part1.mp3"); k=np.sqrt(np.mean(x[np.abs(x)>.02]**2))/np.sqrt(np.mean(y[np.abs(y)>.02]**2)); print("logo line level x%.2f"%k); [say(y*k,a,min(b+.03,len(y)/SR),t) for a,b,t in WORDS]
# ---- what you see, you hear
fx=np.zeros((NN,2)); C=lambda t,s,g,p=0:place(fx,s,t,g,p)
for n,a,kd in SH:
    if kd in("whip","whipup"): C(a-.1,whoosh_syn(.6,300,3600),.15)
    elif kd in("push","cutblur","iris"): C(a-.1,whoosh_syn(.75,180,1700),.13)
pin=lambda t,p=0:(C(t,relay(),.26,p),C(t+.01,tone(((784,1),(1568,.25)),.45,8),.09,p))
a,b=A["hero"]; C(0,rec("car-idle",b+.1,.3,1,fi=.25),.15); C(0,rec("wind",b+A["lamp"][1]-b,1.5,fi=.3),.05); C(b-.1,rec("car-idle",2.3,.3,1.0),.12); C(r(2.75),chime(1),.11)
C(r(6.2),lowpass(thump(),220),.24); C(r(7.3),lowpass(thump(),220),.24); a,b=A["orbit"]; C(a,rec("wind",b-a,.6,fi=.3),.05)
a=z("pillar_spot"); C(a+.25,relay(0),.4,.2); C(a+.32,lowpass(clunk(),900),.38,.2); pin(r(18.9)); pin(r(22.3)); pin(r(24.1)); pin(r(27.75)); C(r(32.75),lowpass(thump(),200),.34); C(r(32.75),tone(((294,1),(440,.4)),.9,4,.03),.12)
C(r(38.9),relay(0),.4); C(r(39.0),lowpass(clunk(),800),.42); pin(r(43.3)); C(r(47.0),whoosh_syn(.5,900,5000),.05); pin(r(62.7),.2); C(r(63.6),tone(((392,1),(784,.2)),.4,8),.09,-.2)
C(r(65.5),gurgle(1.1),.10); pin(r(67.35)); u=t_arr(1.9); C(r(69.26),np.sin(2*np.pi*np.cumsum(520*2**(-.9*u/1.9))/SR)*np.sin(np.pi*u/1.9)**1.2,.05)
a,b=A["away"]; w=b-a; C(a,rec("car-idle",w,.3,np.linspace(1.0,1.55,20),fi=.3,fo=1.6),.18); m=int(w*SR); C(a,bandpass(rng.standard_normal(m),90,1100)*np.interp(np.linspace(0,1,m),[0,.25,.6,1],[0,1,.8,0]),.05); C(a,rec("wind",w,1.5,fi=.3,fo=1),.05)
for i in range(4): pin(z("board")+.37+.14*i,-.3+.2*i)
pin(r(79.95)); [C(g+.22+.06*i,relay(),.24,-.3+.2*i) for i in range(4)]
# ---- mix
ve=np.sqrt(np.maximum(0,smooth(vo.mean(1)**2,int(.08*SR)))); ac=smooth((ve>.01).astype(float),int(.3*SR)); dk=(1-.6*np.clip(ac*1.6,0,1))[:,None]; fd=(1-.6*np.clip(ac,0,1))[:,None]; n=int(round(TOTAL*SR)); mix=(vo+music*dk*.42+fx*fd*1.0)[:n]; mix*=np.minimum(1,np.arange(n)/SR/.03)[:,None]; sf.write(OUT+"/raw.wav",mix/max(1,np.abs(mix).max()),SR,subtype="PCM_24"); print("in",loudnorm(OUT+"/raw.wav",OUT+"/mix.wav")["input_i"]); os.remove(OUT+"/raw.wav")
sp=(ac>.5)[:n]; db=lambda x,m:20*np.log10(np.sqrt(np.mean(x[:n][m]**2))+1e-9); print("speaking: voice %.1f music %.1f effects %.1f"%tuple(db(q,sp) for q in(vo,music*dk*.42,fx*fd*1.0)),"| gaps: music %.1f effects %.1f"%tuple(db(q,~sp) for q in(music*dk*.42,fx*fd*1.0)))
