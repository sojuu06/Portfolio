# Maakt kleine versies van alle foto's (voor raster en carrousel) en verkleint te grote originelen.
from PIL import Image, ImageOps
import os
SRC, DST, KORT, MAX = "fotos", "fotos/klein", 720, 2400
os.makedirs(DST, exist_ok=True)
for f in sorted(os.listdir(SRC)):
    p = os.path.join(SRC, f)
    if not os.path.isfile(p) or not f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        continue
    im = ImageOps.exif_transpose(Image.open(p))
    fmt = "PNG" if f.lower().endswith(".png") else "WEBP" if f.lower().endswith(".webp") else "JPEG"
    if max(im.size) > MAX + 200:                      # origineel te groot: verkleinen
        im.thumbnail((MAX, MAX), Image.LANCZOS)
        (im.convert("RGB") if fmt == "JPEG" else im).save(p, fmt, quality=82, optimize=True)
    out = os.path.join(DST, f)
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(p):
        continue
    s = KORT / min(im.size)
    sm = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) if s < 1 else im.copy()
    (sm.convert("RGB") if fmt == "JPEG" else sm).save(out, fmt, quality=78, optimize=True)
    print("klein:", f)
