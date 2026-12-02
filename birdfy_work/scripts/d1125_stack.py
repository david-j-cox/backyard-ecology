"""usage: python3 -I d1125_stack.py OUT.jpg IN1.jpg IN2.jpg ... -> vertical stack"""
import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
w = max(i.width for i in ims); h = sum(i.height for i in ims)
o = Image.new("RGB", (w, h)); y = 0
for i in ims: o.paste(i, (0, y)); y += i.height
o.save(sys.argv[1], quality=85); print(sys.argv[1].split("/")[-1], w, h)
