---
name: reddit-browser-ops-portable
description: "Portable Reddit browser ops skill for installing on other Hermes agents: Chrome CDP attach, warm-up, candidate selection, and reliable Reddit comment posting via visible-coordinate interaction."
version: 1.0.0
author: RW + Hermes
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [reddit, browser-automation, cdp, playwright, social-media, community-ops, portable]
    related_skills: [hermes-agent]
---

# Reddit Browser Ops Portable

Use this skill on another Hermes agent when operating Reddit through a **real logged-in Chrome session** from Linux/WSL via **Playwright CDP**.

This is the portable version distilled from a proven live session.

## What this skill is for

- attach to a real Chrome profile already logged into Reddit
- warm up an account before interacting
- scan `r/RepTime` / `r/ChinaTime` for candidate threads
- prefer low-risk, human-looking discussion comments
- reliably post comments on Reddit web where naive DOM fill fails

## Environment pattern

### Windows / Chrome launch
Run Chrome with remote debugging:

```powershell
Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList "--remote-debugging-port=9222", "--user-data-dir=$env:USERPROFILE\chrome-debug-reddit", "https://www.reddit.com/"
```

### Linux / WSL side
Before CDP attach:

```bash
unset ALL_PROXY HTTP_PROXY HTTPS_PROXY
export PLAYWRIGHT_NODEJS_PATH="$HOME/.nvm/versions/node/v22.22.2/bin/node"
```

Then verify attach:

```bash
python3 - <<'PY'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp('http://127.0.0.1:9222')
    pages = []
    for ctx in browser.contexts:
        pages.extend(ctx.pages)
    print({'contexts': len(browser.contexts), 'pages': len(pages), 'urls': [pg.url for pg in pages[:5]]})
    browser.close()
PY
```

## Warm-up rule

Before posting/commenting:

1. visit `r/ChinaTime`
2. scroll a few screens
3. open several posts and dwell briefly
4. then visit `r/RepTime`
5. browse first, interact second

Do not burst comments immediately on cold start.

## Best candidate thread types

Prefer:
- sizing / fit questions
- first-buy uncertainty
- daily wear / tradeoff questions
- dial / model / configuration preference threads
- experience-seeking `General Question` posts with few replies

Prefer `r/RepTime` when the goal is stable public discussion comments.

Be more cautious with `r/ChinaTime` threads focused on:
- seller / WhatsApp routing
- QC gambling
- vague quality uncertainty

Those may look usable at first but can be less durable.

## Comment quality rules

- answer the thread first
- sound like a normal enthusiast, not a seller
- no links in first touch
- no store pitch
- one concrete observation per comment
- vary wording across threads

## Reliable Reddit comment posting method

### Important
Do **not** rely on:
- direct `fill()` into the editor
- setting `innerHTML` on the editable node
- `Ctrl+Enter`
- `submit.click()` after DOM mutation only

Reddit's `shreddit-composer` uses a rich-text editor state model. Direct DOM edits may not update the internal draft state.

### Proven method

1. open the target thread
2. locate the **visible** `faceplate-textarea-input[placeholder="Join the conversation"]`
3. choose the one whose bounding box is real (`width > 100`, `height > 20`)
4. click inside it by screen coordinates with `page.mouse.click(...)`
5. type the full draft with `page.keyboard.type(..., delay=18..20)`
6. inspect `shreddit-composer [slot="rte"][contenteditable="true"]` and confirm text is present
7. inspect `shreddit-composer [slot="submit-button"]` and confirm it has a non-zero bounding box
8. click the `Comment` button by coordinates
9. verify on both:
   - the thread page
   - `https://www.reddit.com/user/<account>/comments/`

## Verified DOM structure

Useful selectors observed in practice:

- idle visible host:
  - `faceplate-textarea-input[placeholder="Join the conversation"]`
- shadow child inside that host:
  - `textarea#innerTextArea`
- Reddit composer container:
  - `shreddit-composer`
- light DOM children on composer:
  - `div[slot="rte"][contenteditable="true"]`
  - `span[slot="placeholder-html"]`
  - `button[slot="cancel-button"]`
  - `button[slot="submit-button"]`

Caveat:
- multiple matching nodes may exist
- some will be `0x0` and not interactive
- always select the visible one by bounding box

## Verification checklist

After every real comment:

- [ ] comment text appears on the thread page
- [ ] comment text appears on `/user/<name>/comments/`
- [ ] if not visible on either, treat as failed / not durable

## Minimal operator handoff

If CDP is not reachable, give the operator one command only:

```powershell
Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList "--remote-debugging-port=9222", "--user-data-dir=$env:USERPROFILE\chrome-debug-reddit", "https://www.reddit.com/r/RepTime/"
```

Then resume automation after login is present.

## Practical workflow

1. verify CDP
2. clear proxy env
3. set `PLAYWRIGHT_NODEJS_PATH`
4. warm up account
5. scan `/new/`
6. select low-risk threads
7. post via visible-coordinate method
8. verify on thread + profile
9. report only compact state/results
