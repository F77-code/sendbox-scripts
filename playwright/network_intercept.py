import json

from playwright.sync_api import Request, Route, sync_playwright

URL = "https://news.ycombinator.com"


# --- 1. логгируем все запросы и ответы ---
def on_request(request: Request):
    print(f">> {request.method} {request.url[:80]}")


def on_response(response):
    print(f"<< {response.status} {response.url[:80]}")


# --- 2. блокируем картинки и шрифты ---
BLOCK_TYPES = {"image", "font", "media"}


def block_resources(route: Route):
    if route.request.resource_type in BLOCK_TYPES:
        route.abort()
    else:
        route.continue_()


# --- 3. мокаем API — подменяем ответ ---
MOCK_URL_PATTERN = "**/api/**"


def mock_api(route: Route):
    route.fulfill(
        status=200,
        content_type="application/json",
        body=json.dumps({"mocked": True, "data": [1, 2, 3]}),
    )


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # слушаем все запросы/ответы
    page.on("request", on_request)
    page.on("response", on_response)

    # блокируем картинки и шрифты
    page.route("**/*", block_resources)

    # подменяем ответы на /api/* (на HN не сработает, но шаблон правильный)
    page.route(MOCK_URL_PATTERN, mock_api)

    print("=== Loading page (images/fonts blocked) ===")
    page.goto(URL, wait_until="networkidle")

    # --- 4. читаем ответ конкретного запроса ---
    print("\n=== Fetching JSON via page.request ===")
    resp = page.request.get("https://hacker-news.firebaseio.com/v0/topstories.json")
    top_ids = resp.json()
    print(f"Top story IDs (first 5): {top_ids[:5]}")

    # --- 5. перехватываем и модифицируем заголовки запроса ---
    def add_custom_header(route: Route):
        headers = {**route.request.headers, "X-Custom-Header": "playwright-test"}
        route.continue_(headers=headers)

    page.route("https://hacker-news.firebaseio.com/**", add_custom_header)

    browser.close()
