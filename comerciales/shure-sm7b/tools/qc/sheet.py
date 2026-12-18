"""Hoja de contactos para revisión: python sheet.py salida.jpg img1 img2 ... (4 por fila, 360×640)."""
import sys
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
cols = 4; W, H = 360, 640
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W + (cols - 1) * 6, rows * (H + 28)), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS)
    x, y = (i % cols) * (W + 6), (i // cols) * (H + 28)
    sheet.paste(im, (x, y + 28))
    d.text((x + 6, y + 8), f.rsplit("-", 1)[-1].replace(".jpg", " s"), fill=(255, 220, 0))
sheet.save(out, quality=90)
