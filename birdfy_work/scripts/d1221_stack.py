"""usage: d1221_stack.py OUT.jpg IN1.jpg IN2.jpg ... -> stack sheets vertically with a white gap."""
import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
W = max(i.width for i in ims); H = sum(i.height + 6 for i in ims)
out = Image.new("RGB", (W, H), "white"); y = 0
for i in ims:
    out.paste(i, (0, y)); y += i.height + 6
out.save(sys.argv[1], quality=85)
