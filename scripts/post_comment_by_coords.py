#!/usr/bin/env python3
import json
import os
import sys
import time

for key in ["ALL_PROXY", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "http_proxy", "https_proxy"]:
    os.environ.pop(key, None)

from playwright.sync_api import sync_playwright

if len(sys.argv) < 3:
    print(json.dumps({"ok": False, "error": "usage: post_comment_by_coords.py <thread_url> <comment_text>"}, ensure_ascii=False))
    sys.exit(1)

url = sys.argv[1]
comment = sys.argv[2]

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    time.sleep(4)

    host = page.evaluate("""() => {
      const hosts = Array.from(document.querySelectorAll('faceplate-textarea-input[placeholder="Join the conversation"]'));
      const host = hosts.find(el => { const r = el.getBoundingClientRect(); return r.width > 100 && r.height > 20; });
      if (!host) return null;
      const r = host.getBoundingClientRect();
      return {x:r.x,y:r.y,w:r.width,h:r.height};
    }""")
    if not host:
        print(json.dumps({"ok": False, "stage": "no_visible_comment_box", "url": url}, ensure_ascii=False, indent=2))
        browser.close()
        sys.exit(2)

    page.mouse.click(host['x'] + 30, host['y'] + 18)
    time.sleep(1)
    page.keyboard.type(comment, delay=18)
    time.sleep(1.5)

    geom = page.evaluate("""() => {
      const composer = document.querySelector('shreddit-composer');
      const submit = composer && composer.querySelector('[slot="submit-button"]');
      const editable = composer && composer.querySelector('[slot="rte"][contenteditable="true"]');
      function rect(el){ if(!el) return null; const r=el.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height}; }
      return {
        text: editable ? (editable.innerText || '').slice(0,240) : null,
        submit: rect(submit),
        submit_disabled: submit ? submit.disabled : null
      };
    }""")

    if not geom.get('submit') or geom.get('submit_disabled'):
        print(json.dumps({"ok": False, "stage": "submit_not_ready", "geom": geom, "url": url}, ensure_ascii=False, indent=2))
        browser.close()
        sys.exit(3)

    sr = geom['submit']
    page.mouse.click(sr['x'] + sr['w']/2, sr['y'] + sr['h']/2)
    time.sleep(6)
    thread_body = page.locator('body').inner_text(timeout=8000)
    print(json.dumps({
        "ok": True,
        "url": url,
        "thread_visible": comment[:50] in thread_body,
        "typed_prefix": comment[:80]
    }, ensure_ascii=False, indent=2))
    browser.close()
