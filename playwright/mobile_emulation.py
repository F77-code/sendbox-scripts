from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    iphone = p.devices["iPhone 15 Pro"]
    pixel = p.devices["Pixel 7"]

    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        **iphone,
        locale="ru-RU",
        timezone_id="Europe/Moscow",
        geolocation={"latitude": 55.7558, "longitude": 37.6173},
        permissions=["geolocation"],
        color_scheme="dark",
    )
    page = context.new_page()
    page.goto("https://whatismyviewport.com", wait_until="networkidle")

    viewport_text = page.locator("#dim").text_content()
    ua = page.evaluate("navigator.userAgent")
    lang = page.evaluate("navigator.language")
    touch = page.evaluate("navigator.maxTouchPoints")
    geo = page.evaluate(
        """() => new Promise(r => navigator.geolocation.getCurrentPosition(
        p => r({lat: p.coords.latitude, lon: p.coords.longitude}),
        e => r({error: e.message})
    ))"""
    )

    print("=== iPhone 15 Pro ===")
    print(f"Viewport:    {viewport_text}")
    print(f"User-Agent:  {ua}")
    print(f"Language:    {lang}")
    print(f"Touch pts:   {touch}")
    print(f"Geolocation: {geo}")
    page.screenshot(path="out_mobile_iphone.png")
    print("saved out_mobile_iphone.png")
    context.close()

    # --- Pixel 7 + темрень + эмуляция сети (Slow 3G) ---
    context2 = browser.new_context(**pixel, locale="en-US")
    page2 = context2.new_page()

    # эмуляция медленной сети
    page2.route("**/*", lambda route: route.continue_())
    cdp = context2.new_cdp_session(page2)
    cdp.send(
        "Network.emulateNetworkConditions",
        {
            "offline": False,
            "latency": 400,  # ms
            "downloadThroughput": 50 * 1024 / 8,  # 50 kbps
            "uploadThroughput": 20 * 1024 / 8,
        },
    )

    page2.goto("https://example.com", wait_until="load")
    print("\n=== Pixel 7 (Slow 3G) ===")
    print(f"Title: {page2.title()}")
    page2.screenshot(path="out_mobile_pixel.png")
    print("saved out_mobile_pixel.png")
    context2.close()

    browser.close()
