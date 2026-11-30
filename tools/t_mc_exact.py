import sys
import pathlib
from playwright.sync_api import sync_playwright

name = sys.argv[1]
shot_base = sys.argv[2]
chip = sys.argv[3] if len(sys.argv) > 3 else ""
url = sys.argv[4] if len(sys.argv) > 4 else "http://127.0.0.1:3000/"

SH = "/home/user/shots"
pathlib.Path(SH).mkdir(exist_ok=True)
errs = []

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.on("console", lambda m: errs.append(m.text[:160]) if m.type == "error" else None)
    pg.goto(url, wait_until="load")
    pg.wait_for_timeout(1000)
    pg.click("[data-tab='food']"); pg.wait_for_timeout(400)
    pg.click("[data-chain='mcdonalds']"); pg.wait_for_timeout(400)
    pg.click("#storeList .store-card"); pg.wait_for_timeout(1000)

    if chip:
        ok = pg.evaluate("""(c)=>{
            const b=[...document.querySelectorAll('#menuCats *')].find(x=>x.textContent.trim()===c);
            if(!b) return false; b.click(); return true;
        }""", chip)
        pg.wait_for_timeout(600)
        if not ok:
            print("CHIP NOT FOUND:", chip)

    rows = pg.evaluate("()=>document.querySelectorAll('#menuBody .mi').length")
    broken = pg.evaluate("()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0).length")
    print(f"rows: {rows} | broken: {broken}")

    found = pg.evaluate("""(n)=>{
        const r=[...document.querySelectorAll('#menuBody .mi')].find(x=>{
            const t=x.querySelector('.mi__name, b, strong, h3, h4');
            return (t ? t.textContent.trim() : x.innerText.split('\\n')[0].trim()) === n;
        });
        if(!r) return null;
        r.scrollIntoView({block:'center'});
        r.style.outline='4px solid #0E7A3C';
        const price=(r.innerText.match(/\\u20b1[\\d,]+\\.\\d\\d/)||[''])[0];
        return (r.innerText.split('\\n')[0].trim()||'')+' | '+price;
    }""", name)
    print("row:", found if found else "NOT FOUND")
    pg.wait_for_timeout(700)
    pg.screenshot(path=f"{SH}/{shot_base}.png")

    if found:
        pg.evaluate("""(n)=>{
            const r=[...document.querySelectorAll('#menuBody .mi')].find(x=>{
                const t=x.querySelector('.mi__name, b, strong, h3, h4');
                return (t ? t.textContent.trim() : x.innerText.split('\\n')[0].trim()) === n;
            });
            const th = r ? r.querySelector('[data-photo]') : null;
            if(th) th.click();
        }""", name)
        pg.wait_for_timeout(700)
        nat = pg.evaluate("()=>document.querySelector('#pvImg') ? document.querySelector('#pvImg').naturalWidth : 0")
        bar = pg.evaluate("()=>document.querySelector('#pv .pv__bar b') ? document.querySelector('#pv .pv__bar b').textContent.trim() : ''")
        print(f"viewer {bar} | natural: {nat}")
        pg.screenshot(path=f"{SH}/{shot_base}_zoom.png")

    print("ERRORS:", errs if errs else "none")
    b.close()
