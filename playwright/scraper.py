import json
import os

from playwright.sync_api import sync_playwright

BASE_URL = "https://quotes.toscrape.com"
MAX_PAGES = 5
OUT_FILE = "out_quotes.json"


def scrape_page(page, url: str) -> list[dict]:
    page.goto(url, wait_until="domcontentloaded")

    quotes = []
    for card in page.locator("div.quote").all():
        text = card.locator("span.text").text_content().strip('""\u201c\u201d')
        author = card.locator("small.author").text_content().strip()
        tags = [t.text_content().strip() for t in card.locator("a.tag").all()]
        quotes.append({"text": text, "author": author, "tags": tags})

    next_btn = page.locator("li.next > a")
    next_url = BASE_URL + next_btn.get_attribute("href") if next_btn.count() else None
    return quotes, next_url


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    all_quotes = []
    url = BASE_URL
    page_num = 1

    while url and page_num <= MAX_PAGES:
        quotes, url = scrape_page(page, url)
        all_quotes.extend(quotes)
        print(f"page {page_num}: got {len(quotes)} quotes (total: {len(all_quotes)})")
        page_num += 1

    browser.close()

with open(OUT_FILE, "w", encoding="utf-8") as f:
    json.dump(all_quotes, f, ensure_ascii=False, indent=2)

print(f"\nsaved {len(all_quotes)} quotes → {OUT_FILE}")

# статистика по авторам
from collections import Counter

authors = Counter(q["author"] for q in all_quotes)
print("\nTop authors:")
for author, count in authors.most_common(5):
    print(f"  {author}: {count}")
