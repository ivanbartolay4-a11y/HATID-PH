from playwright.sync_api import sync_playwright
import pathlib, re, hashlib

SH = "/home/user/shots"
pathlib.Path(SH).mkdir(exist_ok=True)
errs = []
URL = "http://127.0.0.1:3000/"

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1500)

    # localStorage clearance so the site starts fresh
    pg.click("[data-tab='food']"); pg.wait_for_timeout(500)
    pg.click("[data-chain='jollibee']"); pg.wait_for_timeout(400)
    pg.click("#storeList .store-card"); pg.wait_for_timeout(1200)

    print("rows:", pg.evaluate("()=>document.querySelectorAll('#menuBody .mi').length"),
          "| broken:", pg.evaluate("()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0).length"))

    # open the row's photo viewer for 1-pc Breakfast Chickenjoy Solo
    pg.evaluate("""()=>{
        const r=[...document.querySelectorAll('#menuBody .mi')]
          .find(x=>x.innerText.includes('1-pc Breakfast Chickenjoy Solo'));
        r.scrollIntoView({block:'center'});
        r.style.outline='4px solid #0E7A3C';
        const t=r.querySelector('[data-photo]'); if(t) t.click();
    }""")
    pg.wait_for_timeout(1200)
    print("viewer naturalWidth:", pg.evaluate("()=>{const i=document.querySelector('#pvImg'); return i?i.naturalWidth:null;}"))
    pg.screenshot(path=f"{SH}/cj_solo_zoom.png")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(600)
    pg.evaluate("""()=>{const r=[...document.querySelectorAll('#menuBody .mi')]
          .find(x=>x.innerText.includes('1-pc Breakfast Chickenjoy Solo'));
        r.scrollIntoView({block:'center'});}""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{SH}/cj_solo_row.png")

    # crop proofs
    from PIL import Image
    im = Image.open(f"{SH}/cj_solo_row.png"); w, h = im.size
    im.crop((0, int(h*0.30), w, int(h*0.62))).save("/home/user/proof_moveit_live_breakfast_chickenjoy_solo.png")
    im2 = Image.open(f"{SH}/cj_solo_zoom.png")
    im2.save("/home/user/proof_moveit_live_breakfast_chickenjoy_solo_zoom.png")

    print("ERRORS:", errs if errs else "none")
    b.close()
