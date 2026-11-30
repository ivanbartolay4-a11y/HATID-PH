from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}, device_scale_factor=2)
    pg.on("pageerror", lambda e: errs.append(str(e)[:140]))
    pg.goto("file:///home/user/index.html"); pg.wait_for_timeout(1400)
    pg.click("[data-tab='food']"); pg.wait_for_timeout(350)
    pg.click("[data-chain='jollibee']"); pg.wait_for_timeout(300)
    pg.click("#storeList .store-card"); pg.wait_for_timeout(900)
    d=pg.evaluate("""async()=>{const rows=[...document.querySelectorAll('#menuBody .mi')];
      for(const x of rows){try{x.scrollIntoView({block:'center'});}catch(e){} await new Promise(z=>setTimeout(z,7));}
      await new Promise(z=>setTimeout(z,1000));
      return {rows:rows.length, tap:rows.filter(r=>r.querySelector('[data-photo]')).length,
              broken:rows.filter(r=>{const i=r.querySelector('img');return !i||i.naturalWidth===0;}).map(r=>r.innerText.split('\\n')[0])};}""")
    print("rows:",d["rows"],"| tappable:",d["tap"],"| broken:",d["broken"])
    for name in ["1-pc Chickenjoy w/ Palabok","1-pc Chickenjoy w/ Jolly Spaghetti","2-pc Burger Steak w/ Drink","8-pc Chickenjoy w/ Palabok Family Pan"]:
        pg.evaluate("""(n)=>{const r=[...document.querySelectorAll('#menuBody .mi')].find(x=>x.innerText.startsWith(n));
                             r.scrollIntoView({block:'center'}); r.querySelector('[data-photo]').click();}""", name)
        pg.wait_for_timeout(700)
        print(f"  zoom -> {pg.inner_text('#pv .pv__bar b')} | hi-res {pg.evaluate('()=>document.querySelector(\"#pvImg\").naturalWidth')}")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(450)
        print("     Escape closed:", pg.evaluate("()=>!document.querySelector('#pv')"))
    print("ERRORS:", errs if errs else "none")
    b.close()
