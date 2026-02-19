import os

from playwright.sync_api import sync_playwright

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
PATH_TO_STORAGE_STATE = ""  # path to storage state
URL_TO_LOGIN = ""  # url to login


def get_browser_args():
    return [
        "--disable-blink-features=AutomationControlled",
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-infobars",
        "--disable-background-networking",
        "--disable-default-apps",
        "--disable-extensions",
        "--disable-sync",
        "--disable-translate",
        "--disable-hang-monitor",
        "--disable-domain-reliability",
        "--disable-renderer-backgrounding",
        "--disable-backgrounding-occluded-windows",
        "--disable-client-side-phishing-detection",
        "--disable-popup-blocking",
        "--disable-prompt-on-repost",
        "--metrics-recording-only",
        "--no-first-run",
        "--safebrowsing-disable-auto-update",
        "--password-store=basic",
        "--use-mock-keychain",
        "--window-size=1920,1080",
    ]


def get_context_options(storage_state_path: str | None = None):
    options = {
        "user_agent": USER_AGENT,
        "locale": "en-US",
        "timezone_id": "America/Los_Angeles",
    }

    if storage_state_path and os.path.exists(storage_state_path):
        options["storage_state"] = storage_state_path

    return options


with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        args=get_browser_args(),
        channel="chrome",
        ignore_default_args=["--enable-automation"],
    )
    context = browser.new_context(**get_context_options(PATH_TO_STORAGE_STATE))

    page = context.new_page()
    page.goto(URL_TO_LOGIN)

    input("Press Enter to continue...")
    context.storage_state(path=PATH_TO_STORAGE_STATE)
