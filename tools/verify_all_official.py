from playwright.sync_api import sync_playwright
import pathlib

SH = "/home/user/shots"
pathlib.Path(SH).mkdir(exist_ok=True)
errs = []

TARGETS = [
    ("1-pc Breakfast Chickenjoy Solo", "v_cjsolo"),
    ("1-pc Chickenjoy w/ Drink", "v_cjdrink"),
    ("2-pc Chickenjoy w/ Rice", "v_cj2rice"),
    ("2-pc Chickenjoy Solo", "v_cj2solo"),
]

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.goto("http://127.0.0.1:3000/", wait_until="load")
    pg.wait_for_timeout(1500)
    pg.click("[data-tab='food']"); pg.wait_for_timeout(500)
    pg.click("[data-chain='jollibee']"); pg.wait_for_timeout(400)
    pg.click("#storeList .store-card"); pg.wait_for_timeout(1200)

    print("rows:", pg.evaluate("()=>document.querySelectorAll('#menuBody .mi').length"),
          "| broken:", pg.evaluate("()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0).length"))

    for label, shot in TARGETS:
        pg.evaluate("""(n)=>{
            const r=[...document.querySelectorAll('#menuBody .mi')].find(x=>x.innerText.includes(n));
            if(!r) return;
            r.scrollIntoView({block:'center'});
            r.style.outline='4px solid #0E7A3C';
        }""", label)
        pg.wait_for_timeout(600)
        pg.screenshot(path=f"{SH}/{shot}.png")
        print("shot:", label)

    print("ERRORS:", errs if errs else "none")
    b.close()
