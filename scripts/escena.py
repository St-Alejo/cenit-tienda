import sys
from PIL import Image
src, nombre, cx = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(src).convert("RGB")
w, h = im.size
im.resize((1920, round(1920 * h / w)), Image.LANCZOS).save(f"public/img/{nombre}.webp", quality=78, method=6)
pw = round(h * 3 / 4)
x0 = min(max(0, round(cx * w - pw / 2)), w - pw)
im.crop((x0, 0, x0 + pw, h)).resize((900, 1200), Image.LANCZOS).save(f"public/img/{nombre}-p.webp", quality=78, method=6)
print(nombre, "ok")
