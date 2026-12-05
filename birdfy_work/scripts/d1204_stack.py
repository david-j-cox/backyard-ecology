"""usage: d1204_stack.py OUT.jpg IN1.jpg IN2.jpg ... (stack sheets vertically)"""
import sys
from PIL import Image
ims = [Image.open(f) for f in sys.argv[2:]]
W = max(i.width for i in ims); H = sum(i.height for i in ims) + 4 * len(ims)
s = Image.new("RGB", (W, H), "white"); y = 0
for i in ims:
    s.paste(i, (0, y)); y += i.height + 4
s.save(sys.argv[1], quality=85); print(sys.argv[1], s.size)
