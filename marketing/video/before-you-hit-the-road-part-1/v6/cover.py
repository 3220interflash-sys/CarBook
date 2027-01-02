"""Cover picture, in the family of the warning light covers. Frame: story.py cover 1 <dir> --at 0 --w 1080 --s 24.   python3 cover.py <frame.jpg> <out.png>"""
import sys; SRC, DST = sys.argv[1:3]; sys.argv = ["x", "."]; import os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../v5")
from film import *
f = cv2.resize(cv2.imread(SRC), (W, HH), interpolation=cv2.INTER_CUBIC); f = cv2.addWeighted(f, 1.2, cv2.GaussianBlur(f, (0, 0), 1.3), -.2, 0); i = im_(f).convert("RGB"); d = ImageDraw.Draw(i); ink, g, red = (31, 27, 24), (0, 98, 59), (142, 21, 14)
d.text((540, 316), "Long weekend. Bags packed.", font=fo("SemiBold", 54), fill=ink, anchor="mm")
for y, t in ((440, "CHECKED"), (602, "THE CAR?")): d.text((540, y), t, font=fo("ExtraBold", 168), fill=g, anchor="mm")
ic = Image.open(H + "/../../../logo/final/motorpal-icon.png").convert("RGBA").resize((64, 64), Image.LANCZOS); i.paste(ic, (70, 1590), ic); d.text((152, 1622), "MotorPal", font=fo("Bold", 42), fill=ink, anchor="lm"); d.text((1010, 1622), "Part 1", font=fo("Bold", 42), fill=ink, anchor="rm")
i.save(DST); print(i.size)
