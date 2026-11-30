"""Use the real McDonald's Hot Fudge Sundae product photo for the McDo Hot Fudge Sundae row only.

The PNG is downloaded unmodified from the official McDonald's media-assets
US Hot Fudge Sundae product page. No image generation, no logo edits, no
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
KEY = "prod_mcdo_hot_fudge_sundae"
SOURCE = ROOT / "food/src/mcdo_hot_fudge_sundae_official.png"
MASTER = ROOT / "food/src/mcdo_hot_fudge_sundae.jpg"
OPT = ROOT / "food/opt/prod_mcdo_hot_fudge_sundae.jpg"

im = Image.open(SOURCE).convert("RGBA")
white = Image.new("RGBA", im.size, (255, 255, 255, 255))
white.alpha_composite(im)
rgb = white.convert("RGB")
# Crop white canvas only, never the food, cup, logo or its existing shadow.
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

old = '{ n: "Hot Fudge Sundae", d: "Vanilla + chocolate sauce", p: 55, e: "🍨", c: "Sides & Desserts", img: "ice_cream" }'
new = '{ n: "Hot Fudge Sundae", d: "Vanilla soft serve na may mainit at malapot na chocolate fudge topping", p: 55, e: "🍨", c: "Sides & Desserts", img: "prod_mcdo_hot_fudge_sundae" }'
if old in h:
    assert h.count(old) == 1
    h = h.replace(old, new, 1)
else:
    assert new in h, "Unexpected menu row; not changing it blindly"

assert h.count(KEY) == 3
# Ensure every other named menu row remains byte-for-byte the same.
row_pattern = r'\{ n: "[^"\n]*"[^\n]*?\}'
old_rows = [s for s in re.findall(row_pattern, before) if not s.startswith('{ n: "Hot Fudge Sundae"')]
new_rows = [s for s in re.findall(row_pattern, h) if not s.startswith('{ n: "Hot Fudge Sundae"')]
assert old_rows == new_rows, "An unrelated menu row changed"
for name in ("index.html", "moveit.html"):
    (ROOT / name).write_text(h)
Path('/tmp/moveit_check.js').write_text('\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', h, re.S)))

provenance = {
    "item": "McDonald's — Hot Fudge Sundae",
    "source_kind": "Official McDonald's Hot Fudge Sundae product photography, not AI-generated",
    "source_page": "https://www.mcdonalds.com/us/en-us/product/hot-fudge-sundae.html",
    "source_image": "https://s7d1.scene7.com/is/image/mcdonalds/DC_201907_0337_HotFudgeSundae_1564x1564-1?wid=2000&fmt=png-alpha&resmode=sharp2",
    "ph_photo_note": "mcdonalds.com.ph returns HTTP 403 to this sandbox. This is the official McDonald's Hot Fudge Sundae asset (clear sundae cup, vanilla soft serve swirl, hot fudge poured on top).",
    "source_png_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "processing": "White alpha composite, white-canvas crop, center in square, resize; no food/logo retouching.",
    "menu_price_php": 55,
    "price_note": "Existing MoveIt demo price preserved; not asserted as a current McDelivery PH price.",
    "thumbnail_px": 256,
    "zoom_px": 448,
}
(ROOT / "food/mcdo_hot_fudge_sundae_source.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + '\n')
print('Updated McDo Hot Fudge Sundae, price unchanged: ₱55')
print('Encoded JPEGs:', len(small), '/', len(big), 'bytes (256px / 448px)')
print('Unrelated menu rows: unchanged')
print('HTML bytes:', len(h.encode()))
print('index.html = moveit.html:', (ROOT/'index.html').read_bytes() == (ROOT/'moveit.html').read_bytes())
print('MD5:', hashlib.md5(h.encode()).hexdigest())
