"""Stack sheets vertically: d1218_stack.py OUT.jpg IN1.jpg IN2.jpg ... (scaled to common width)."""
import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
W = max(i.width for i in ims)
ims = [i if i.width == W else i.resize((W, round(i.height * W / i.width))) for i in ims]
out = Image.new("RGB", (W, sum(i.height for i in ims)), "red")
y = 0
for i in ims:
    out.paste(i, (0, y)); y += i.height + 0
out.save(sys.argv[1], quality=85)
print(sys.argv[1], out.size)
