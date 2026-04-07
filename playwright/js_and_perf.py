from playwright.sync_api import sync_playwright

URL = "https://playwright.dev/python/"

console_messages = []
js_errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # перехватываем console.log / warn / error
    page.on(
        "console",
        lambda msg: console_messages.append({"type": msg.type, "text": msg.text}),
    )
    # JS-ошибки на странице
    page.on("pageerror", lambda err: js_errors.append(str(err)))

    page.goto(URL, wait_until="networkidle")

    # --- запускаем JS прямо в браузере ---

    # читаем DOM
    title = page.evaluate("document.title")
    links_count = page.evaluate("document.querySelectorAll('a').length")
    print(f"Title:       {title}")
    print(f"Links count: {links_count}")

    # инжектируем переменную и читаем обратно
    page.evaluate("window.__myVar = 42 * 2")
    result = page.evaluate("window.__myVar")
    print(f"window.__myVar = {result}")

    # evaluate с аргументом
    doubled = page.evaluate("n => n * 2", 21)
    print(f"evaluate(n => n*2, 21) = {doubled}")

    # скролл через JS
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(500)

    # expose python function в браузер (вызывается из JS)
    def py_add(a, b):
        return a + b

    page.expose_function("pyAdd", py_add)
    sum_result = page.evaluate("pyAdd(10, 32)")
    print(f"pyAdd(10, 32) = {sum_result}")

    # --- Performance Timing API ---
    timing = page.evaluate(
        """() => {
        const t = performance.timing;
        return {
            dns:        t.domainLookupEnd - t.domainLookupStart,
            tcp:        t.connectEnd - t.connectStart,
            ttfb:       t.responseStart - t.requestStart,
            dom_loaded: t.domContentLoadedEventEnd - t.navigationStart,
            total_load: t.loadEventEnd - t.navigationStart,
        }
    }"""
    )
    print("\n=== Performance (ms) ===")
    for k, v in timing.items():
        print(f"  {k:<12} {v}")

    # --- Web Vitals через PerformanceObserver ---
    lcp = page.evaluate(
        """() => new Promise(resolve => {
        let value = null;
        const obs = new PerformanceObserver(list => {
            const entries = list.getEntries();
            value = entries[entries.length - 1].startTime;
        });
        obs.observe({type: 'largest-contentful-paint', buffered: true});
        setTimeout(() => resolve(value), 500);
    })"""
    )
    print(f"\n  LCP (ms):    {lcp}")

    # --- cookies ---
    cookies = page.context.cookies()
    print(f"\n=== Cookies ({len(cookies)}) ===")
    for c in cookies[:3]:
        print(f"  {c['name']} = {c['value'][:30]}")

    browser.close()

print(f"\n=== Console messages ({len(console_messages)}) ===")
for m in console_messages[:5]:
    print(f"  [{m['type']}] {m['text'][:80]}")

if js_errors:
    print(f"\n=== JS Errors ({len(js_errors)}) ===")
    for e in js_errors:
        print(f"  {e}")
