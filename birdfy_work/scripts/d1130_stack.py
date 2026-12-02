"""usage: python3 -I d1130_stack.py OUT.jpg IN1.jpg IN2.jpg ... ; stacks sheets vertically with a gap."""
import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
w = max(i.width for i in ims); h = sum(i.height + 6 for i in ims)
out = Image.new("RGB", (w, h), (255, 0, 255)); y = 0
for i in ims:
    out.paste(i, (0, y)); y += i.height + 6
out.save(sys.argv[1], quality=88); print(sys.argv[1].split("/")[-1], out.size)
