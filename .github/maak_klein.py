# Haalt metadata (EXIF/GPS/XMP) uit elke foto, verkleint te grote originelen
# en maakt kleine versies voor het raster en de carrousel.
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
    with Image.open(p) as raw:
        meta = len(raw.getexif()) > 0 or any(k in raw.info for k in ("exif", "xmp", "XML:com.adobe.xmp", "photoshop", "iptc"))
    icc = im.info.get("icc_profile")
    groot = max(im.size) > MAX + 200
    if groot:                                         # origineel te groot: verkleinen
        im.thumbnail((MAX, MAX), Image.LANCZOS)
    if groot or meta:                                 # opnieuw opslaan zonder metadata (kleurprofiel blijft)
        clean = Image.new(im.mode, im.size); clean.putdata(list(im.getdata())) if im.mode == "P" else clean.paste(im)
        if im.mode == "P": clean.putpalette(im.getpalette())
        kw = {"icc_profile": icc} if icc else {}
        (clean.convert("RGB") if fmt == "JPEG" else clean).save(p, fmt, quality=82 if groot else 92, optimize=True, **kw)
        im = clean
        print("schoon:", f)
    out = os.path.join(DST, f)
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(p):
        continue
    s = KORT / min(im.size)
    sm = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) if s < 1 else im.copy()
    (sm.convert("RGB") if fmt == "JPEG" else sm).save(out, fmt, quality=78, optimize=True)
    print("klein:", f)
