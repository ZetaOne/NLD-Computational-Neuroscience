"""cover_png.py -- render each book's cover to site/art/<slug>-cover.png (link previews, other sites).
    python3 -m http.server -d site 8805 &   then   uv run --with playwright python cover_png.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from books import BOOKS
OUT = Path(__file__).resolve().parent / "site" / "art"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 800, "height": 1000}, device_scale_factor=2)
    pg.goto("http://127.0.0.1:8805/", wait_until="networkidle"); pg.wait_for_timeout(1200)
    for i, bk in enumerate(BOOKS):
        pg.evaluate("""i=>{document.getElementById('cw')?.remove();const w=document.createElement('div');w.id='cw';
          w.style.cssText='position:fixed;left:0;top:0;z-index:99;width:400px;height:600px';
          w.append(document.querySelectorAll('.sb:not(.ghost) .fr .cv')[i].cloneNode(true));document.body.append(w)}""", i)
        pg.wait_for_timeout(300)
        pg.locator("#cw").screenshot(path=str(OUT / f"{bk['slug']}-cover.png"))
    b.close()
