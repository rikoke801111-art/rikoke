#!/usr/bin/env python3
import json
import os
import time
from urllib.parse import urljoin

for key in ["ALL_PROXY", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "http_proxy", "https_proxy"]:
    os.environ.pop(key, None)

from playwright.sync_api import sync_playwright

TARGETS = [
    "https://www.reddit.com/r/RepTime/new/",
    "https://www.reddit.com/r/ChinaTime/new/",
]

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    out = []
    for target in TARGETS:
        page.goto(target, wait_until="domcontentloaded", timeout=30000)
        time.sleep(4)
        for _ in range(2):
            page.mouse.wheel(0, 900)
            time.sleep(1.5)
        anchors = page.locator("a[href*='/comments/']")
        seen = set()
        for i in range(min(30, anchors.count())):
            try:
                a = anchors.nth(i)
                href = a.get_attribute("href")
                text = (a.inner_text() or "").strip().replace("\n", " ")
                if not href or "/comments/" not in href:
                    continue
                full = href if href.startswith("http") else urljoin("https://www.reddit.com", href)
                if full in seen:
                    continue
                seen.add(full)
                out.append({"subreddit": target, "url": full, "title": text[:220]})
            except Exception:
                pass
    print(json.dumps(out, ensure_ascii=False, indent=2))
    browser.close()
