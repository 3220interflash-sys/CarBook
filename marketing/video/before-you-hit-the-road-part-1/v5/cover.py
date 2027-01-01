"""Cover picture. python3 cover.py <frames dir> <out.png>"""
import sys; FRD,OUT=sys.argv[1:3]
from film import *
f=crisp(raw("hero",12)); f=cv2.warpAffine(f,np.float32([[1,0,0],[0,1,40]]),(W,HH),borderMode=cv2.BORDER_REFLECT); i=im_(f); shade(i,70)
o=Image.new("RGBA",i.size,(0,0,0,0)); d=ImageDraw.Draw(o); w=(255,255,255,255)
spaced(d,540,330,"BEFORE YOU",fo("Regular",74),w,9); spaced(d,540,420,"HIT THE ROAD",fo("ExtraBold",124),w,2)
ft=fo("Bold",46); tx="4 checks to do at home"; L=ft.getlength(tx); d.rounded_rectangle((540-L/2-40,600,540+L/2+40,692),46,fill=GN+(255,)); d.text((540,646),tx,font=ft,fill=(4,20,14,255),anchor="mm")
i.paste(o,(0,0),o); d=ImageDraw.Draw(i); d.text((540,1462),"PART 1: THE ESSENTIALS",font=fo("SemiBold",44),fill=(255,255,255),anchor="mm")
i.save(OUT); print(i.size)
