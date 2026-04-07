import os

from playwright.sync_api import sync_playwright

OUT_DIR = "out_video"

os.makedirs(OUT_DIR, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir=OUT_DIR,
        record_video_size={"width": 1280, "height": 720},
    )

    page = context.new_page()

    page.goto("https://www.google.com")
    page.wait_for_timeout(1000)

    page.locator("textarea[name='q']").fill("playwright python")
    page.wait_for_timeout(500)
    page.keyboard.press("Enter")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1500)

    page.goto("https://playwright.dev/python/")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(2000)

    # скролл вниз
    for _ in range(5):
        page.mouse.wheel(0, 400)
        page.wait_for_timeout(400)

    # путь к видео известен только после закрытия контекста
    video_path = page.video.path()

    context.close()
    browser.close()

print(f"video saved: {video_path}")
