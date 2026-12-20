"""Pick single frames at given times into one sheet: d1218_pick.py HHMMSS OUTNAME WIDTH COLS t1 t2 ... [--crop x,y,w,h]"""
import sys, subprocess, tempfile, os
from PIL import Image, ImageDraw, ImageFont
B = "/Users/davidjcox/Documents/campus-worktrees/6c828482/birdfy_work"
args = sys.argv[1:]
crop = None
if "--crop" in args:
    i = args.index("--crop"); crop = [int(v) for v in args[i + 1].split(",")]; del args[i:i + 2]
c, name, W, cols = args[0], args[1], int(args[2]), int(args[3])
ts = [float(t) for t in args[4:]]
clip = f"{B}/raw_clips/2026-12-18_{c}.mp4"
ims = []
with tempfile.TemporaryDirectory() as td:
    for k, t in enumerate(ts):
        p = f"{td}/{k}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", clip, "-frames:v", "1", p], check=True)
        im = Image.open(p).convert("RGB")
        sx, sw = 0, im.width
        if crop:
            im = im.crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3])); sx, sw = crop[0], crop[2]
        h = round(im.height * W / im.width); im = im.resize((W, h))
        d = ImageDraw.Draw(im)
        if sx <= 1152 <= sx + sw:
            x = round((1152 - sx) / sw * W); d.line([x, 0, x, h], fill="cyan", width=1)
        d.rectangle([0, 0, W // 5, W // 16], fill="black"); d.text((3, 1), f"{t:.2f}s", fill="yellow", font=ImageFont.load_default(size=max(12, W // 20)))
        ims.append(im)
w, h = ims[0].size; rows = -(-len(ims) // cols)
sheet = Image.new("RGB", (cols * w, rows * h))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
out = f"{B}/sheets/2026-12-18/{c}_{name}.jpg"; sheet.save(out, quality=85); print(out, sheet.size)
