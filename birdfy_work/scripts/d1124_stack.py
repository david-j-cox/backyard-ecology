"""usage: python3 -I d1124_stack.py OUT.jpg IN1.jpg IN2.jpg ... -> stack sheets vertically"""
import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
w = max(i.width for i in ims); h = sum(i.height for i in ims)
out = Image.new("RGB", (w, h)); y = 0
for i in ims:
    out.paste(i, (0, y)); y += i.height
out.save(sys.argv[1], quality=85); print(sys.argv[1], w, h)
