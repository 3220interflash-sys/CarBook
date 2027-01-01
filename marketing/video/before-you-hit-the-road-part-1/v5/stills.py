"""Puts the words on the look frames. python3 stills.py <folder with the 3D stills>"""
import sys; from text import *
F=sys.argv[1]; O=H+"/../looks"; V=["Locations may vary by vehicle.","Check your owner’s manual."]; AM=(226,120,0)
L=[("hero",0,"HAVE YOU CHECKED","YOUR CAR?"),("dates",0,"",""),("wheel",1,"CHECK THEM COLD.","BEFORE YOU DRIVE."),("pillar_spot",1,"YOUR NUMBER IS BY","THE DRIVER’S DOOR."),("sticker",1,"FULL CAR?","USE FULL LOAD."),("tread",2,"WORN, CUT OR CRACKED?","GET IT CHECKED."),("bulge",2,"A BULGE?","DON’T START THE TRIP."),("bay",3,"NEXT, OPEN","THE BONNET."),("dipstick",3,"FIND","THE DIPSTICK."),("pull",3,"HOW TO CHECK IT?","FULL VIDEO COMING."),("tanks",4,"ENGINE COLD.","CAP CLOSED."),("away",0,"FOUR CHECKS.","DONE.")]
for n,(k,ch,l,h) in enumerate(L,1):
    p=f"{F}/{k}.png"; p=p if os.path.exists(p) else f"{H}/photos/{k}.jpg"
    if not os.path.exists(p): print("missing",k); continue
    im=Image.open(p).convert("RGB").resize((1080,1920),Image.LANCZOS)
    if h: shade(im,70 if k in("hero","away","bulge") else 175); card(im,l,h,ch)
    if k=="pillar_spot": ring(im,428,1010,62,150,1,["STICKER IS IN HERE"],(428,1190))
    if k=="sticker": small(im,["Example only. Use the numbers","on your own car."],1660)
    if k=="dipstick": ring(im,520,985,190,290,1,["DIPSTICK"],(520,1300)); small(im,V)
    if k=="tanks": ring(im,745,760,205,172,1,["COOLANT"],(860,960)); ring(im,348,855,172,86,1,["WASHER WATER","NOT THIS ONE"],(300,970),AM); small(im,V)
    if k in("bay","pull"): small(im,V)
    im.save(f"{O}/{n:02d}-{k}.jpg",quality=91)
