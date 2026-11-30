import sys
import pathlib
from playwright.sync_api import sync_playwright

name = sys.argv[1] if len(sys.argv) > 1 else "Royal (Regular)"
shot_base = sys.argv[2] if len(sys.argv) > 2 else "royal"

SH = "/home/user/shots"
pathlib.Path(SH).mkdir(exist_ok=True)
errs = []

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.goto("file:///home/user/moveit.html", wait_until="load")
    pg.wait_for_timeout(1000)
    pg.click("[data-tab='food']"); pg.wait_for_timeout(400)
    pg.click("[data-chain='jollibee']"); pg.wait_for_timeout(400)
    pg.click("#storeList .store-card"); pg.wait_for_timeout(1000)

    rows = pg.evaluate("()=>document.querySelectorAll('#menuBody .mi').length")
    broken = pg.evaluate("()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0).length")
    print(f"rows: {rows} | broken: {broken}")

    # Find row and highlight
    found = pg.evaluate("""(n)=>{
        const r=[...document.querySelectorAll('#menuBody .mi')].find(x=>x.innerText.includes(n));
        if(!r) return false;
        r.scrollIntoView({block:'center'});
        r.style.outline='4px solid #0E7A3C';
        return true;
    }""", name)
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{SH}/{shot_base}.png")

    # Click photo to open viewer
    if found:
        pg.evaluate("""(n)=>{
            const r=[...document.querySelectorAll('#menuBody .mi')].find(x=>x.innerText.includes(n));
            const th = r ? r.querySelector('[data-photo]') : null;
            if(th) th.click();
        }""", name)
        pg.wait_for_timeout(600)
        nat = pg.evaluate("()=>document.querySelector('#pvImg') ? document.querySelector('#pvImg').naturalWidth : 0")
        print(f"viewer: {name} | natural: {nat}")
        pg.screenshot(path=f"{SH}/{shot_base}_zoom.png")

    print("ERRORS:", errs if errs else "none")
    b.close()
