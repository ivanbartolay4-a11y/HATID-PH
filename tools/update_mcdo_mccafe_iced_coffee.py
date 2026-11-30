"""Use the real McDonald's McCafe Iced Coffee product photo for the McDo McCafe Iced Coffee row only.

The PNG is downloaded unmodified from the official McDonald's media-assets
(US McCafe Iced Coffee product page, Scene7). No image generation, no logo
edits, no food retouching. Export only: composite transparency onto white,
crop the white canvas, center on 4:3, resize.
"""
from pathlib import Path
from PIL import Image
import base64
import hashlib
import io
import json
import re

ROOT = Path(__file__).resolve().parents[1]
KEY = "prod_mcdo_mccafe_iced_coffee"
SOURCE = ROOT / "food/src/mcdo_mccafe_iced_coffee_official.png"
MASTER = ROOT / "food/src/mcdo_mccafe_iced_coffee.jpg"
OPT = ROOT / "food/opt/prod_mcdo_mccafe_iced_coffee.jpg"

im = Image.open(SOURCE).convert("RGBA")
# Guard: the background must be truly transparent, not opaque black.
corners = [im.getpixel((x, y))[3] for x in (0, im.width - 1) for y in (0, im.height - 1)]
assert max(corners) < 10, f"Source bg not transparent: {corners}"
white = Image.new("RGBA", im.size, (255, 255, 255, 255))
white.alpha_composite(im)
rgb = white.convert("RGB")
# Crop white canvas only, never the glass, logo, beans or ice.
mask = rgb.point(lambda x: 255 if x < 246 else 0).convert("L")
bbox = mask.getbbox()
assert bbox, "No product in the downloaded source"
product = rgb.crop(bbox)
print("bbox:", bbox, "product:", product.size)

# Portrait/liquid item: center on a 4:3 canvas, 1000x750, with padding.
canvas = Image.new("RGB", (1000, 750), "white")
pad = 24
scale = min((1000 - 2 * pad) / product.width, (750 - 2 * pad) / product.height)
nw, nh = int(product.width * scale), int(product.height * scale)
product = product.resize((nw, nh), Image.Resampling.LANCZOS)
canvas.paste(product, ((1000 - nw) // 2, (750 - nh) // 2))
canvas.save(MASTER, quality=96)


def encode(w, h, quality):
    photo = canvas.resize((w, h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    photo.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()


thumb, big = encode(256, 192, 72), encode(448, 336, 52)
OPT.write_bytes(thumb)
uri_big = "data:image/jpeg;base64," + base64.b64encode(big).decode()
h = (ROOT / "index.html").read_text()
before = h

for map_name in ("FOOD_PHOTOS", "FOOD_BIG"):
    marker = f"const {map_name} = {{"
    assert h.count(marker) == 1
    start = h.index(marker) + len(marker)
    end = h.index("\n};", start)
    section = h[start:end]
    decl = f'\n  {KEY}: "{uri_big}",'
    if re.search(rf'\b{KEY}\s*:', section):
        section, count = re.subn(rf'\n\s*{KEY}: "data:image/jpeg;base64,[^"]*",?', decl, section)
        assert count == 1
    else:
        section = decl + section
    h = h[:start] + section + h[end:]

old = '{ n: "McCafe Iced Coffee", d: "Chilled, brewed", p: 89, e: "☕", c: "Drinks", img: "coffee" }'
new = '{ n: "McCafe Iced Coffee", d: "Ice-cold McCafé coffee na may cream at yelo, gawa sa 100% Arabica beans", p: 89, e: "☕", c: "Drinks", img: "prod_mcdo_mccafe_iced_coffee" }'
assert h.count(old) == 1, "McCafe Iced Coffee row not found exactly once"
h = h.replace(old, new, 1)

assert h.count(KEY) == 3
# Ensure every other named menu row remains byte-for-byte the same.
row_pattern = r'\{ n: "[^"\n]*"[^\n]*?\}'
old_rows = [s for s in re.findall(row_pattern, before) if not s.startswith('{ n: "McCafe Iced Coffee"')]
new_rows = [s for s in re.findall(row_pattern, h) if not s.startswith('{ n: "McCafe Iced Coffee"')]
assert old_rows == new_rows, "An unrelated menu row changed"
for name in ("index.html", "moveit.html"):
    (ROOT / name).write_text(h)
Path('/tmp/moveit_check.js').write_text('\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', h, re.S)))

provenance = {
    "item": "McDonald's — McCafe Iced Coffee",
    "source_kind": "Official McDonald's McCafe Iced Coffee product photography, not AI-generated",
    "source_page": "https://www.mcdonalds.com/us/en-us/product/iced-coffee-small.html",
    "source_image": "https://s7d1.scene7.com/is/image/mcdonalds/DC_202601_1212_MediumIcedCoffee_1564x1564-1?wid=2000&fmt=png-alpha&resmode=sharp2",
    "ph_photo_note": "mcdonalds.com.ph Drinks & Desserts lists only McCafe Premium Roast Coffee (hot); no iced coffee on the PH menu. This is the official McDonald's McCafe Iced Coffee asset (clear McCafe glass, iced coffee with cream, coffee beans).",
    "source_png_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "processing": "White alpha composite, white-canvas crop, center on 4:3, resize; no food/logo retouching.",
    "menu_price_php": 89,
    "price_note": "Existing MoveIt demo price preserved; not asserted as a current McDelivery PH price.",
    "thumbnail_px": 256,
    "zoom_px": 448,
}
(ROOT / "food/mcdo_mccafe_iced_coffee_source.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + '\n')
print('Updated McDo McCafe Iced Coffee, price unchanged: ₱89')
print('Encoded JPEGs:', len(thumb), '/', len(big), 'bytes (256px thumb file / 448px live)')
print('Unrelated menu rows: unchanged')
print('HTML bytes:', len(h.encode()))
print('index.html = moveit.html:', (ROOT / 'index.html').read_bytes() == (ROOT / 'moveit.html').read_bytes())
print('MD5:', hashlib.md5(h.encode()).hexdigest())
