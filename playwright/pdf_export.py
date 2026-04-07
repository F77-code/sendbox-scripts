import os
from playwright.sync_api import sync_playwright

URL = "https://en.wikipedia.org/wiki/Python_(programming_language)"
OUT_DIR = "out_pdf"

os.makedirs(OUT_DIR, exist_ok=True)

with sync_playwright() as p:
    # PDF работает только в headless Chromium
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(URL, wait_until="networkidle")

    # базовый PDF
    page.pdf(path=f"{OUT_DIR}/page.pdf")
    print("saved page.pdf")

    # PDF с настройками
    page.pdf(
        path=f"{OUT_DIR}/page_custom.pdf",
        format="A4",
        print_background=True,       # рисовать фоны/цвета
        margin={
            "top": "20mm",
            "bottom": "20mm",
            "left": "15mm",
            "right": "15mm",
        },
        display_header_footer=True,
        header_template="<div style='font-size:10px;width:100%;text-align:center;color:#aaa'>My Header</div>",
        footer_template="<div style='font-size:10px;width:100%;text-align:center;color:#aaa'><span class='pageNumber'></span> / <span class='totalPages'></span></div>",
    )
    print("saved page_custom.pdf (A4, header/footer, margins)")

    # только первые N страниц через page_ranges
    page.pdf(
        path=f"{OUT_DIR}/page_first2.pdf",
        format="A4",
        page_ranges="1-2",
    )
    print("saved page_first2.pdf (pages 1-2 only)")

    browser.close()
