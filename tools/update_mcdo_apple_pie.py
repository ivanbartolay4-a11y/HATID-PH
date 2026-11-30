"""Use the real McDonald's Baked Apple Pie product photo for the McDo Apple Pie row only.

The PNG is downloaded unmodified from the official McDonald's media-assets
library entry for "Baked Apple Pie". No image generation, no logo edits, no
food retouching. Export only: composite transparency onto white, crop the white
canvas, center, resize.
"""
from pathlib import Path
from PIL import Image
import base64
import hashlib
import io
import json
import re

ROOT = Path(__file__).resolve().parents[1]
KEY = "prod_mcdo_apple_pie"
SOURCE = ROOT / "food/src/mcdo_apple_pie_official.png"
MASTER = ROOT / "food/src/mcdo_apple_pie.jpg"
OPT = ROOT / "food/opt/prod_mcdo_apple_pie.jpg"

im = Image.open(SOURCE).convert("RGBA")
white = Image.new("RGBA", im.size, (255, 255, 255, 255))
white.alpha_composite(im)
rgb = white.convert("RGB")
# Crop white canvas only, never the food or its existing shadow.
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

old = '{ n: "Apple Pie", d: "Baked, cinnamon apple", p: 45, e: "🥧", c: "Sides & Desserts", img: "apple_pie" }'
new = '{ n: "Apple Pie", d: "Baked apple pie, cinnamon apple filling sa flaky golden crust", p: 45, e: "🥧", c: "Sides & Desserts", img: "prod_mcdo_apple_pie" }'
if old in h:
    assert h.count(old) == 1
    h = h.replace(old, new, 1)
else:
    assert new in h, "Unexpected menu row; not changing it blindly"

assert h.count(KEY) == 3
# Ensure every other named menu row remains byte-for-byte the same.
row_pattern = r'\{ n: "[^"\n]*"[^\n]*?\}'
old_rows = [s for s in re.findall(row_pattern, before) if not s.startswith('{ n: "Apple Pie"')]
new_rows = [s for s in re.findall(row_pattern, h) if not s.startswith('{ n: "Apple Pie"')]
assert old_rows == new_rows, "An unrelated menu row changed"
for name in ("index.html", "moveit.html"):
    (ROOT / name).write_text(h)
Path('/tmp/moveit_check.js').write_text('\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', h, re.S)))

provenance = {
    "item": "McDonald's — Apple Pie",
    "source_kind": "Official McDonald's Baked Apple Pie product photography, not AI-generated",
    "source_page": "https://corporate.mcdonalds.com/corpmcd/our-stories/media-assets-library/media-article/baked_apple_pie.html",
    "source_image": "https://s7d1.scene7.com/is/image/mcdonalds/NR_202004_0706_BakedApplePie_Broken_2000x2000?wid=2000&fmt=png-alpha&resmode=sharp2",
    "ph_photo_note": "mcdonalds.com.ph returns HTTP 403 to this sandbox; no PH-specific Apple Pie card could be downloaded. This is the official global McDonald's Baked Apple Pie asset (whole pie + broken half showing the cinnamon apple filling).",
    "source_png_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "processing": "White alpha composite, white-canvas crop, center in square, resize; no food/logo retouching.",
    "menu_price_php": 45,
    "price_note": "Existing MoveIt demo price preserved; not asserted as a current McDelivery PH price.",
    "thumbnail_px": 256,
    "zoom_px": 448,
}
(ROOT / "food/mcdo_apple_pie_source.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + '\n')
print('Updated McDo Apple Pie, price unchanged: ₱45')
print('Encoded JPEGs:', len(small), '/', len(big), 'bytes (256px / 448px)')
print('Unrelated menu rows: unchanged')
print('HTML bytes:', len(h.encode()))
print('index.html = moveit.html:', (ROOT/'index.html').read_bytes() == (ROOT/'moveit.html').read_bytes())
print('MD5:', hashlib.md5(h.encode()).hexdigest())
