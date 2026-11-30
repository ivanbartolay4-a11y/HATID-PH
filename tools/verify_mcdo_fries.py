"""Finite local HTTP + browser checks for the actual MoveIt root page."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from functools import partial
import hashlib
import json
import urllib.request
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
NAME = 'Fries (Large)'
PORT = 3000
URL = f'http://127.0.0.1:{PORT}/'


class NoCache(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', PORT), partial(NoCache, directory=str(ROOT)))
worker = Thread(target=server.serve_forever, daemon=True)
worker.start()
result = {}
try:
    with urllib.request.urlopen(URL) as response:
        body = response.read()
        result['http_status'] = response.status
    original = (ROOT / 'index.html').read_bytes()
    assert body == original == (ROOT / 'moveit.html').read_bytes()
    result['root_index_moveit_md5'] = hashlib.md5(body).hexdigest()
    result['html_bytes'] = len(body)
    assert body.count(b'prod_mcdo_fries_large') == 3
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        page.goto(URL, wait_until='load')
        page.wait_for_timeout(550)
        page.locator("[data-tab='food']").click()
        page.locator("[data-chain='mcdonalds']").click()
        page.locator('#storeList .store-card').first.click()
        page.wait_for_timeout(500)
        chip = page.locator('#menuCats').get_by_text('Sides & Desserts', exact=True)
        chip.click()
        chip.scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        rows = page.locator('#menuBody .mi')
        result['sides_desserts_rows'] = rows.count()
        row = rows.filter(has=page.get_by_text(NAME, exact=True))
        assert row.count() == 1
        row.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        assert '₱89.00' in row.inner_text()
        result['row'] = row.inner_text().replace('\n', ' | ')
        img = row.locator('img').first
        img.evaluate('(i) => i.decode()')
        result['thumbnail_px'] = img.evaluate('(i) => i.naturalWidth')
        assert result['thumbnail_px'] == 256
        # A screenshot is evidence, not an extra page/design.
        page.wait_for_timeout(2200)
        row.screenshot(path=str(ROOT / 'proof_mcdo_fries_large.png'))
        page.screenshot(path=str(ROOT / 'proof_mcdo_fries_large_menu.png'))
        row.locator('[data-photo]').first.click()
        page.wait_for_timeout(500)
        zoom = page.locator('#pvImg')
        zoom.evaluate('(i) => i.decode()')
        result['zoom_px'] = zoom.evaluate('(i) => i.naturalWidth')
        assert result['zoom_px'] == 448
        assert NAME in page.locator('#pv .pv__bar b').inner_text()
        page.screenshot(path=str(ROOT / 'proof_mcdo_fries_large_zoom.png'))
        result['broken_images'] = page.evaluate('() => [...document.images].filter(i => i.complete && i.naturalWidth === 0).length')
        assert result['broken_images'] == 0
        result['js_errors'] = errors
        assert not errors
        # Open a separate desktop viewport and check this same single design.
        desktop = browser.new_page(viewport={'width': 1440, 'height': 1000})
        desktop.goto(URL, wait_until='load')
        desktop.locator("[data-tab='food']").click()
        desktop.locator("[data-chain='mcdonalds']").click()
        desktop.locator('#storeList .store-card').first.click()
        desktop.wait_for_timeout(500)
        desktop.locator('#menuCats').get_by_text('Sides & Desserts', exact=True).click()
        desktop.wait_for_timeout(500)
        drow = desktop.locator('#menuBody .mi').filter(has=desktop.get_by_text(NAME, exact=True))
        drow.scroll_into_view_if_needed()
        desktop.wait_for_timeout(2200)
        assert drow.locator('img').first.evaluate('(i) => i.naturalWidth') == 256
        result['desktop_row_visible'] = drow.is_visible()
        assert result['desktop_row_visible']
        desktop.screenshot(path=str(ROOT / 'proof_mcdo_fries_large_desktop.png'))
        browser.close()
    print(json.dumps(result, ensure_ascii=False, indent=2))
finally:
    server.shutdown()
    server.server_close()
