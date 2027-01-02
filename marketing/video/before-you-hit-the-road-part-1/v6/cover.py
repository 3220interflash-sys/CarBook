"""Cover picture, from the packed boot. python3 cover.py <frame.jpg> <out.png>"""
import sys; SRC, DST = sys.argv[1:3]; sys.argv = ["x", "."]; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../v5")
from film import *
f = cv2.resize(cv2.imread(SRC), (W, HH), interpolation=cv2.INTER_CUBIC); f = cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.5), -.3, 0); i = im_(f); d = ImageDraw.Draw(i); ink, g = (31, 27, 24), (0, 98, 59)
spaced(d, 540, 330, "BEFORE YOU", fo("Regular", 74), ink, 9); spaced(d, 540, 420, "HIT THE ROAD", fo("ExtraBold", 124), g, 2)
ft = fo("Bold", 46); tx = "4 checks to do at home"; L = ft.getlength(tx); d.rounded_rectangle((540 - L / 2 - 40, 600, 540 + L / 2 + 40, 692), 46, fill=g); d.text((540, 646), tx, font=ft, fill=(255, 255, 255), anchor="mm")
i.save(DST); print(i.size)
