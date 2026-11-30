# MoveIt — Handoff / Continuation File

**Last updated:** 2026-11-26 (Asia/Manila)
**Project:** MoveIt (one word) — padala / pabili / food delivery / self-pickup web app, Metro Manila. Single-file HTML app with an embedded demo menu per chain.
**Live file of record:** `/home/user/index.html` (served at `/`) and `/home/user/moveit.html` — **byte-identical, always patch both**.
**Current build:** **8,270,716 bytes**, MD5 **`db66f231405b4d82506dbd59c41f5cb1`** (KFC Chicken patch, live-verified).

---

## 1. What this project is

A single-file mobile web app (`index.html`) with three logical layers:

1. **Home / Food / Orders / Account tabs** (`[data-tab='food']` opens the chain list).
2. **Chain → store → menu** flow. Each chain object looks like
   `{ id, name, emoji, cats, tags, rating, eta, fee, promo, c1, c2, chain, pickup, pickupMin, addr, menu: [ ... ] }`
   and each menu row looks like
   `{ n: "<name>", d: "<descriptor>", p: <price>, e: "<emoji>", c: "<category>", img: "<image key>" }`.
3. **Embedded image pools** — two plain JS objects built at the top of the script:
   - `const FOOD_IMG = { <key>: "data:image/jpeg;base64,...", ... }` → **256×192 thumbnails**
   - `const FOOD_BIG = { <key>: "data:image/jpeg;base64,...", ... }` → **448×336 zoom images** used by the photo viewer (`#pv`, `#pvImg`)

There is **no backend**. Everything (menu + photos) is baked into the HTML as base64. That is why the file is ~8 MB.

### Menu UI contract (do not break)
| Element | Spec |
|---|---|
| Row | `#menuBody .mi` — 92px thumb, name 15px/600, price `₱###.00` 15px/800, 36px `#0E7A3C` `+` button |
| Category chips | `#menuCats`, chip text must equal the `c:` value exactly |
| Search box | `#search` |
| Photo viewer | opens from `[data-photo]`; title `#pv .pv__bar b`; image `#pvImg`; pan/zoom; "I-pinch o i-double tap para ma-zoom · swipe pataas para isara" |
| Chain entry | `[data-chain='<id>']` then `#storeList .store-card` |

---

## 2. Standing rules (agreed with the user — do not violate)

1. **Photos must be the official menu photos of that chain.** No stock, no AI, no substitutes.
2. **Photo must match the name.** If the row says "w/ Coke", the Coke must be visible. If it says "4 sticks", exactly 4 sticks must be visible. (The user explicitly caught a 2-stick photo on a 4-stick BBQ row and a Family Pack bilao with no Coke.)
3. **Real menu, not demo data.** If a row is not a real SKU of that chain (e.g. "Pancit Bihon" at Mang Inasal, "Unli Rice", "Atsara", "Calamansi Juice"), replace it with a real SKU — verify against the live catalogue first.
4. **White seamless background, item centred, named components visible, zoomable.** Every thumbnail and zoom photo is a **4:3 white canvas**.
5. **Land on the MoveIt site**: patch **both** `index.html` and `moveit.html`, prove it live (MD5 parity + HTTP 200 + a rendered screenshot).
6. **Brand name is “MoveIt”** (one word) — never "Move It".
7. **NO line-break hyphens in user-facing text** — write words whole.
8. **Lomi stays Lomi** — never substitute another SKU (an earlier Pancit-Canton swap was rejected).
9. **Reports to the user are in Tagalog.**
10. **“ganon din ang gawin mo sa X”** = same rebuild flow for a whole category (batch of rows): grab the official menu data, grab the official photo, normalise to white 4:3, embed in both pools, rewrite the rows, verify live.

---

## 3. Current status per chain

| Chain | Items | Official photos | Status |
|---|---|---|---|
| **McDonald's** | 25 | **25/25** | ✅ **DONE, verified live** |
| **Chowking** | 20 | **20/20** | ✅ **DONE, verified live** |
| **Mang Inasal** | 21 | **21/21** | ✅ **DONE, verified live** |
| **KFC** | 21 | **10/21** | 🟡 Bucket Combos 6/6 ✅, Chicken 4/4 ✅; Burgers 2, Rice Bowls 2, Snacks & Sides 4, Desserts & Drinks 3 still on demo art |
| **Jollibee** | 102 | 78/102 | 🟡 24 rows still on demo art across 12 categories |
| **Greenwich** | 19 | 0/19 | ⛔ not started |
| **Tokyo Tokyo** | 18 | 0/18 | ⛔ not started |
| **Andok's** | 18 | 0/18 | ⛔ not started |
| Demo/local chains (juan, lola, manok, brew, sari, medi, sizzle, milk) | — | — | out of scope (non-chain demo cards) |

### KFC breakdown (the active chain)
| Category | Rows | Status |
|---|---|---|
| Bucket Combos | 6 | ✅ official — 4-Pc ₱510, 6-Pc ₱780, 8-Pc ₱1010, Bucket of 6 + Spaghetti Platter ₱800, Bucket of 8 + Fixin Super Platter ₱970, Bucket of 10 + Super Platter ₱1250 |
| Chicken | 4 | ✅ official — 1-PC Ala Carte ₱115, 1-PC Meal ₱140, 2-PC Ala Carte ₱220, 2-PC Meal ₱245 |
| Burgers | 2 | ⛔ demo ("Zinger Burger ₱145", "Zinger Stacker ₱195") |
| Rice Bowls | 2 | ⛔ demo ("Chicken Rice Bowl ₱125", "Famous Bowl ₱135") |
| Snacks & Sides | 4 | ⛔ demo ("Hotshots (6pc) ₱99", "Fries ₱75", "Mashed Potato ₱65", "Coleslaw ₱55") |
| Desserts & Drinks | 3 | ⛔ demo ("Chocolate Mousse ₱65", "Iced Tea ₱55", "Coke 1.5L ₱89") |

**Recommended next step:** finish KFC in this order — **Burgers → Snacks & Sides → Rice Bowls → Desserts & Drinks** (Burgers/Sides have the cleanest official cards). Then Jollibee's remaining 24, then Greenwich → Tokyo Tokyo → Andok's.

---

## 4. The exact recipe (repeatable)

### 4.1 Get the official catalogue data
| Chain | How to get product data |
|---|---|
| Mang Inasal | Playwright response hook on `https://order.manginasal.ph/menu` → BFF JSON `https://order-web-bff.manginasal.ph/v1/products?channel=delivery&touchpoint=web` (126 SKUs). `curl` is 403/CORS — must use the browser hook. |
| KFC | Playwright on `https://www.kfc.com.ph/menu`; capture the **`text/x-component`** (Next.js RSC) response bodies → `/tmp/kfc_rsc.txt`, then regex the section objects `"id":"4.8","title":"BUCKET COMBOS"` … `"id":"4.9"` etc. Each item is `{"title":…,"image":…,"description":…,"decimalPrice":…}`. Images live at `https://cdn.tictuk.com/04d917c0-7bcd-6ced-acad-3e4db2bcbfd5/menus/<FILE>.jpg`. Note the RSC payload contains **two menus** (dine-in `4.x` and delivery `5.x`) with different prices — use the `4.x` block, which matches the page. |
| Chowking | Same Playwright-hook pattern; asset base `…/jedi/ck/prod/`; catalogue saved as `food/catalogues/chowking_products.json`. |
| McDonald's | Already finished; provenance/JSON per item under `food/mcdo_*_source.json`. |

Saved catalogue snapshots in this zip: `food/catalogues/kfc_items.json`, `food/catalogues/manginasal_products.json`, `food/catalogues/chowking_products.json`.

### 4.2 Get a big-enough official photo
Official cards are served small (KFC 573×300; Mang Inasal ~700px). To get clean large pixels:

1. Write a local HTML page that renders the CDN image at CSS width **1000–1200 px**.
2. Open it in Playwright with `device_scale_factor=2`.
3. `element.screenshot()` the `<img>` → a 2000–2400 px wide render (browser upscales, but Lanczos-down to 1000 keeps it crisp and smooths JPEG blocking).

### 4.3 Put it on pure white
- **Mang Inasal / Chowking cards** are already on white: just threshold `im.point(lambda x: 255 if x < 246 else 0)` → `getbbox()` → pad 16 → 4:3 white canvas.
- **KFC cards** ship on a marble table with a bokeh garden backdrop. Pipeline that works:
  1. `rembg` with the **`silueta`** model (small, ~44 MB, reliable) → alpha; `isnet-general-use` is better quality but **OOM-kills** in this 2 GB sandbox, so use silueta.
  2. `alpha > 0.5` → erode 3×3 → Gaussian blur 5×5 for a soft edge.
  3. Composite on white: `comp = rgb*alpha + 255*(1-alpha)`.
  4. **Second pass** — whiten any remaining light *yellow-green bokeh*: `(min>150) & (sat<60) & (g>=r-6) & (g>b+6)`, label, drop blobs > 200 px.
  5. Drop tiny islands, `binary_fill_holes`, close 7×7.
  6. Alternative for tricky cards: OpenCV **`grabCut` with a rect** (trim 4% margins), 8 iterations, keep `GC_FGD|GC_PR_FGD`, fill holes, keep components > 0.2% of area. This keeps the packaging edges crispest (used for the KFC Chicken rows).
- **Never blur, inpaint or repaint food.** Only background pixels are touched.

### 4.4 Bake the thumbnails
```python
W, H, pad = 1440, 1080, 24          # 4:3 anti-aliased master
sc = min((W-2*pad)/prod.width, (H-2*pad)/prod.height)
p  = prod.resize((int(prod.width*sc), int(prod.height*sc)), Image.LANCZOS)
canvas = Image.new('RGB', (W,H), 'white'); canvas.paste(p, ((W-p.width)//2, (H-p.height)//2))

# zoom 448x336
canvas.resize((448,336), Image.LANCZOS).save(buf, 'JPEG', quality=54, optimize=True, progressive=True)
# thumb 256x192
canvas.resize((256,192), Image.LANCZOS).save(buf, 'JPEG', quality=74, optimize=True, progressive=True)
```
Typical sizes: zoom **8–16 KB**, thumb **5–10 KB**. Keep each under ~20 KB.

Also save masters: `food/src/<chain>_<item>.jpg` (1000×750, q95) and `food/opt/<key>.jpg` (the 256×192 thumb).

### 4.5 Patch the HTML (both files!)
The image pools are located by a **stable anchor on an existing value**, never by `h.index('",\n')` (that produced `",,` syntax errors).

```python
h = open('index.html').read()
anchor = 'prod_kfc_chicken_2pc_meal: "data:image/jpeg;base64,'      # any existing key
m = re.search(r'(' + re.escape(anchor) + r'[A-Za-z0-9+/=]+",)', h); assert m
h = h[:m.end(1)] + ''.join(f'\n    {k}: "{v}",' for k, v in uris.items()) + h[m.end(1):]
# FOOD_BIG: insert right after the opening brace
m2 = re.search(r'const FOOD_BIG\s*=\s*\{', h)
h = h[:m2.end()] + ''.join(f'\n  {k}: "{v}",' for k, v in uris.items()) + h[m2.end():]
```

Rewrite rows **inside the chain block only**:
```python
i = h.index('{ id: "kfc"'); j = h.index('{ id: "', i+10); seg = h[i:j]
```
Replace the old row lines by exact string match, then re-slice `seg` from `h` and write back.

**Mandatory guards before writing:**
```python
for k in new_keys:      assert h.count(k) == 3      # FOOD_IMG(1) + FOOD_BIG(1) + menu row(1)
assert 'img: "soda"' not in seg                     # no placeholder left in this chain
assert 'img: "coke_cup"' in h                       # other chains untouched
open('/tmp/check.js','w').write('<br>'.join(re.findall(r'<script[^>]*>(.*?)</script>', h, re.S)))
```
then **`node --check /tmp/check.js`** (never `node --check moveit.html` — it is HTML).
Finally copy the same string into `moveit.html` and re-check MD5 parity.

### 4.6 Verify live (never skip)
Server: `python3 /home/user/serve_no_cache.py` → `0.0.0.0:3000` (no-cache, kills the "old file" class of bug). **It dies between sessions — restart it first if the root returns `000`.**

Harness: `/home/user/tools/t_ck_exact.py` is the canonical one. It takes
`python3 t_ck_exact.py "<row name>" <shot_name> "<category chip>"` and prints
```
rows: N | broken: 0
row: <name> | ₱<price>
viewer <name> | natural: 448
ERRORS: none
```
Generated per-chain variants by sed-ing the chain id, e.g.
`sed "s/chowking/kfc/" tools/t_ck_exact.py > /tmp/t_kfc.py`.
It also writes `shots/<shot_name>.png` and `shots/<shot_name>_zoom.png`.

Then:
```bash
md5sum index.html moveit.html
curl -s -o /dev/null -w '%{http_code} %{size_download}' http://127.0.0.1:3000/
curl -s http://127.0.0.1:3000/ | md5sum
curl -s http://127.0.0.1:3000/ | grep -c <new_key>      # expect 3
```
Finally crop the rendered band into a proof PNG named `proof_<chain>_<category>.png`, delete `shots/`, write the provenance JSON (section 6), and report **in Tagalog**.

---

## 5. Image key naming convention

`prod_<chain>_<item>` — e.g. `prod_mi_pm1_coke`, `prod_ck_lomi`, `prod_kfc_bucket6_spag`, `prod_kfc_chk_2pc_meal`.
`prod_<chain>_chk_*` = KFC Chicken rows (to avoid clashing with `prod_kfc_bucket*`).
Generic demo art keys (`chicken_rice`, `coke_cup`, `soda`, `fries`, `rice_bowl`, `cake_slice`, `mashed_potato`, `coleslaw`, `nuggets`, `chicken_sandwich`, `kfc_bucket8`) are the **placeholder keys still to be replaced** in unfinished chains.

Every new key must appear **exactly 3 times**: `FOOD_IMG`, `FOOD_BIG`, and the menu row's `img:`.

---

## 6. Provenance JSON pattern

One file per rebuilt category, `food/<chain>_<category>_source.json`:
```json
{
  "chain": "KFC",
  "category": "Bucket Combos",
  "source_kind": "Official KFC Philippines menu data + product photography (www.kfc.com.ph/menu, tictuk CDN)",
  "changes": "which demo rows were replaced and why",
  "items": [
    { "row": "4-Pc Bucket Combo", "price_php": 510,
      "source_image": "https://cdn.tictuk.com/.../BMEAL4.jpg",
      "official_card": "4-Pc Bucket Combo",
      "note": "optional" }
  ],
  "thumbnail_px": "256x192",
  "zoom_px": "448x336"
}
```
Written so far: `food/mcdo_*`, `food/chowking_*` (13 files), `food/manginasal_{inasal_combos,chicken_inasal,sisig_bbq,rice_noodles,sides_desserts,drinks,p1_coke}_source.json`, `food/kfc_{bucket_combos,chicken}_source.json`.

---

## 7. Current prices baked into the app

### Mang Inasal (official catalogue)
Inasal Combos — PM1 w/ Rice & Coke ₱175 · Pa-a Large w/ Coke ₱219 · Pecho Inasal w/ Coke ₱229 · Family Pack w/ Coke ₱749
Chicken Inasal — PM1 ₱145 · Pa-a Large ₱189 · Pecho ₱199 · PM2 ₱175
Sisig & BBQ — Bangus Sisig ₱165 · Pork Sisig ₱155 · Pork BBQ 2 sticks ₱99 · Pork BBQ 4 sticks ₱185
Rice & Noodles — Palabok ₱99 · Java Rice ₱40
Sides & Desserts — Plain Rice ₱29 · Sabaw ₱12 · Chicken Oil ₱7 · Halo-Halo Small ₱86 · Halo-Halo Regular ₱109
Drinks — Coke Medium ₱56 · Iced Tea ₱45

### KFC (official catalogue, dine-in block `4.x`)
Bucket Combos — 4-Pc ₱510 · 6-Pc ₱780 · 8-Pc ₱1010 · Bucket of 6 + Spaghetti Platter ₱800 · Bucket of 8 + Fixin Super Platter ₱970 · Bucket of 10 + Super Platter ₱1250
Chicken — 1-PC Ala Carte ₱115 · 1-PC Meal ₱140 · 2-PC Ala Carte ₱220 · 2-PC Meal ₱245
(Real KFC also has: Bucket of 6 ₱595 / 8 ₱765 / 10 ₱895 / 15 ₱1260 / 20 ₱1575, Bucket of 6 + Fixin Platter ₱800, Ala King Zinger Steak Bucket ₱550 / Meal ₱660 / Combo ₱840, Doom Tenders + Bucket Combo ₱1255, 6Pc Doom Bucket Combo ₱805 — available if the user wants more bucket rows.)

### Chowking & McDonald's
Demo-era prices were replaced by official ones per item; see the per-item JSONs in `food/`.

---

## 8. Gotchas / errors already hit (don't repeat)

1. **Dangling image keys** — a row may reference a key never inserted into the pools → blank photo. Always assert `h.count(key) == 3` for **every** key named in the rows of the category you touched.
2. **Anchor bug** — inserting after `h.index('",\n')` produced `",,` and a syntax error. Always anchor on a regex of an existing value and run `node --check` on the extracted script.
3. **`node --check index.html` fails** — extract `<script>` blocks to a `.js` first.
4. **Server dies between sessions** → root returns `000` → restart `serve_no_cache.py` before verifying.
5. **Playwright browsers are not persisted** → run `playwright install chromium-headless-shell` after an env refresh (symptom: `Executable doesn't exist … chrome-headless-shell`).
6. **`curl` to the Mang Inasal BFF is 403/CORS** — only a Playwright response hook works.
7. **`asset.jfcapps.com` returns HTTP 200 with a ~43-byte stub** for a wrong path/ID. Always check `size_download`.
8. **Mang Inasal has NO** Unli Rice, Atsara, Calamansi Juice, pancit/bihon/canton/mami/lomi (0 hits across 126 SKUs).
9. **Mang Inasal has no single card** combining a bilao + 1.5L Coke — compose side by side.
10. **`CREAMY_HALOHALO_…140144.jpg` and `…140234.jpg` are byte-identical** — the Regular row uses Crema de Leche Regular instead.
11. **KFC images ignore `?width=`/`?w=` query params** (always 573×300) — render bigger in the browser instead.
12. **`isnet-general-use` OOMs in this sandbox** (2 GB RAM, ~1.0 GB peak per inference). Use **`silueta`** (44 MB) or OpenCV `grabCut`. Retry-on-kill loops do not help once memory is fragmented — rerun in a fresh process on a different image.
13. **Promo ribbons** (`PAA` / `PECHO` / `NEW!` / `Good for 4-6`) sit on white — crop below them, then whiten faint grey in a second pass (a single pass left a visible line). Never blur/inpaint food.
14. **Mang Inasal 4-stick BBQ** — the "Buddy Size" card is the only one with 4 sticks + sawsawan and no rice/drink; the 2-stick card must not be used for the 4-stick row.

---

## 9. File map in this zip

```
index.html                     ← the app (8,270,716 B, MD5 db66f231…) — SAME as moveit.html
moveit.html                    ← byte-identical copy
serve_no_cache.py              ← 0.0.0.0:3000 static server, no-cache headers
continuation.md               ← this file
food/
  src/                         ← 1000×750 white masters + *_official.jpg / *_official.png raw downloads
  opt/                         ← 256×192 thumbnails actually embedded in the HTML
  catalogues/                  ← kfc_items.json, manginasal_products.json, chowking_products.json
  *_source.json                ← provenance per rebuilt category
tools/
  t_ck_exact.py                ← canonical Playwright harness (rows/broken/natural/ERRORS + shots)
  t_mc_exact.py, t_file.py, update_mcdo_*.py, verify_*.py
scripts/
  compose.py, cut.py, jollibee_full.py, verify_menu.py, jb_official_map.json
image-search/                  ← raw candidate photos used during research (kept for audit)
uploads/                       ← user-supplied assets, if any
proof_*.png                    ← rendered proof crops (one per verified category)
```

`food/src/` is ~72 MB (all masters). If a lighter zip is needed, drop `food/src/*_official.*` first — the embedded copies already live inside `index.html`.

---

## 10. Quick start for the next session

```bash
cd /home/user
# 1. server (dies between sessions)
python3 serve_no_cache.py &            # or start_process in the agent
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/

# 2. playwright browsers if missing
playwright install chromium-headless-shell

# 3. harness for KFC
sed "s/chowking/kfc/" tools/t_ck_exact.py > /tmp/t_kfc.py
python3 /tmp/t_kfc.py "Zinger Burger" kfc_burgers "Burgers"

# 4. after patching, always
md5sum index.html moveit.html && curl -s http://127.0.0.1:3000/ | md5sum
```

**Next action:** KFC **Burgers** (2 rows) — pull `ZINGER`, `ZINGERSTK`-style cards from the `4.9 BURGERS` RSC section, white-out the marble/bokeh, bake, patch, verify, Tagalog report.
