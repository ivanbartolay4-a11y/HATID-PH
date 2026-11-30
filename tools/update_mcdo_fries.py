"""Use the real McDonald's Large Fries product photo for the McDo row only.

The PNG is downloaded unmodified from the image linked on McDonald's US
Large French Fries product page. No image generation, logo edits, or food
retouching. Export only: composite transparency onto white, center, resize.
"""
from pathlib import Path
from PIL import Image
import base64
import hashlib
import io
import json
import re

ROOT = Path(__file__).resolve().parents[1]
KEY = "prod_mcdo_fries_large"
SOURCE = ROOT / "food/src/mcdo_fries_large_official.png"
MASTER = ROOT / "food/src/mcdo_fries_large.jpg"
OPT = ROOT / "food/opt/prod_mcdo_fries_large.jpg"

im = Image.open(SOURCE).convert("RGBA")
white = Image.new("RGBA", im.size, (255, 255, 255, 255))
white.alpha_composite(im)
rgb = white.convert("RGB")
# Crop white canvas, never the food or its existing shadow.
mask = rgb.point(lambda x: 255 if x < 246 else 0).convert("L")
bbox = mask.getbbox()
assert bbox, "No product in the downloaded source"
product = rgb.crop(bbox)
side = max(product.size) + 64
square = Image.new("RGB", (side, side), "white")
square.paste(product, ((side - product.width) // 2, (side - product.height) // 2))
square.resize((900, 900), Image.Resampling.LANCZOS).save(MASTER, quality=96)


def encode(size, quality):
    photo = square.resize((size, size), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    photo.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()


small, big = encode(256, 68), encode(448, 52)
OPT.write_bytes(small)
uris = ["data:image/jpeg;base64," + base64.b64encode(b).decode() for b in (small, big)]
h = (ROOT / "index.html").read_text()
before = h

for map_name, uri in zip(("FOOD_PHOTOS", "FOOD_BIG"), uris):
    marker = f"const {map_name} = {{"
    assert h.count(marker) == 1
    start = h.index(marker) + len(marker)
    end = h.index("\n};", start)
    section = h[start:end]
    decl = f'\n  {KEY}: "{uri}",'
    if re.search(rf'\b{KEY}\s*:', section):
        section, count = re.subn(rf'\n\s*{KEY}: "data:image/jpeg;base64,[^"]*",?', decl, section)
        assert count == 1
    else:
        section = decl + section
    h = h[:start] + section + h[end:]

old = '{ n: "Fries (Large)", d: "Golden, salted, hot", p: 89, e: "🍟", c: "Sides & Desserts", img: "fries" }'
new = '{ n: "Fries (Large)", d: "Deep fried potato stripes straight cut from whole potatoes, salted, and served hot and crunchy", p: 89, e: "🍟", c: "Sides & Desserts", img: "prod_mcdo_fries_large" }'
if old in h:
    assert h.count(old) == 1
    h = h.replace(old, new, 1)
else:
    assert new in h, "Unexpected menu row; not changing it blindly"

assert h.count(KEY) == 3
# Ensure every other named menu row remains byte-for-byte the same.
row_pattern = r'\{ n: "[^"\n]*"[^\n]*?\}'
old_rows = [s for s in re.findall(row_pattern, before) if not s.startswith('{ n: "Fries (Large)"')]
new_rows = [s for s in re.findall(row_pattern, h) if not s.startswith('{ n: "Fries (Large)"')]
assert old_rows == new_rows, "An unrelated menu row changed"
for name in ("index.html", "moveit.html"):
    (ROOT / name).write_text(h)
Path('/tmp/moveit_check.js').write_text('\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', h, re.S)))

provenance = {
    "item": "McDonald's — Fries (Large)",
    "source_kind": "Official McDonald's US Large Fries product photography, not AI-generated",
    "source_page": "https://www.mcdonalds.com/us/en-us/product/large-french-fries.html",
    "source_image": "https://s7d1.scene7.com/is/image/mcdonalds/DC_202002_6053_LargeFries_1564x1564-1?wid=1200&fmt=png-alpha&resmode=sharp2",
    "description_source": "https://www.mcdonalds.com.ph/our-food/fries",
    "ph_photo_note": "The PH Fries page links a FriesMedium image, not a verified Large-specific photo. Its CloudFront image returned HTTP 403. The Large-specific photo used here is from the official US menu; not represented as an exact PH branch card.",
    "source_png_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "processing": "White alpha composite, white-canvas crop, center in square, resize; no food/logo retouching.",
    "menu_price_php": 89,
    "price_note": "Existing MoveIt demo price preserved; not asserted as a current McDelivery PH price.",
    "thumbnail_px": 256,
    "zoom_px": 448,
}
(ROOT / "food/mcdo_fries_large_source.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + '\n')
print('Updated McDo Fries (Large), price unchanged: ₱89')
print('Encoded JPEGs:', len(small), '/', len(big), 'bytes (256px / 448px)')
print('Unrelated menu rows: unchanged')
print('HTML bytes:', len(h.encode()))
print('index.html = moveit.html:', (ROOT/'index.html').read_bytes() == (ROOT/'moveit.html').read_bytes())
print('MD5:', hashlib.md5(h.encode()).hexdigest())
