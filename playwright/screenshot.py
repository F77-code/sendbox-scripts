import os

from playwright.sync_api import sync_playwright

URL = "https://news.ycombinator.com"
OUT_DIR = "out_screenshots"

os.makedirs(OUT_DIR, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(URL, wait_until="networkidle")

    # full page PNG
    page.screenshot(
        path=f"{OUT_DIR}/full_page.png",
        full_page=True,
    )
    print("saved full_page.png")

    # visible viewport only
    page.screenshot(
        path=f"{OUT_DIR}/viewport.png",
        full_page=False,
    )
    print("saved viewport.png")

    # JPG with quality
    page.screenshot(
        path=f"{OUT_DIR}/viewport.jpg",
        type="jpeg",
        quality=60,
    )
    print("saved viewport.jpg (quality=60)")

    # clip — конкретная область экрана
    page.screenshot(
        path=f"{OUT_DIR}/clip.png",
        clip={"x": 0, "y": 0, "width": 600, "height": 300},
    )
    print("saved clip.png (600x300)")

    # скриншот конкретного элемента
    first_row = page.locator("tr.athing").first
    first_row.screenshot(path=f"{OUT_DIR}/element.png")
    print("saved element.png (first story row)")

    browser.close()
