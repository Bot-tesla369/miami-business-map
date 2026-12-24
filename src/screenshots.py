"""Save docs/preview-light.webp and docs/preview-dark.webp (needs Playwright and Pillow).

    python3 src/screenshots.py
"""
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"

with sync_playwright() as p:
    browser = p.chromium.launch()
    for theme in ("light", "dark"):
        page = browser.new_page(viewport={"width": 1280, "height": 800}, color_scheme=theme)
        page.goto((DOCS / "index.html").as_uri())
        page.add_style_tag(content="::-webkit-scrollbar{display:none}")
        Image.open(io.BytesIO(page.screenshot())).save(DOCS / f"preview-{theme}.webp", quality=88)
        page.close()
    browser.close()
