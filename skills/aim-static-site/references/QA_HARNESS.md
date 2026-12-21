# `aim-static-site` — Templates & QA Harness Reference

## 1. Media Optimization Recipes

### WebP Stills (`<= 160 KiB`, `<= 1200 px`)

```python
from PIL import Image
from pathlib import Path

def save_webp(src: Path, dest: Path, max_w: int = 1200, quality: int = 82) -> None:
    im = Image.open(src).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
    q = quality
    im.save(dest, "WEBP", quality=q, method=6)
    while dest.stat().st_size > 155 * 1024 and q > 58:
        q -= 4
        im.save(dest, "WEBP", quality=q, method=6)
```

### Lazy H.264 Hero Video (`< 725 KiB`)

```bash
ffmpeg -nostdin -y -i input.mp4 \
  -vf "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720" \
  -c:v libx264 -preset slow -crf 28 -an -movflags +faststart \
  src/assets/video/hero.mp4
```

### Audio Preview Teaser (Safari/iOS + Desktop Compatible MP3)

```bash
ffmpeg -nostdin -loglevel error -y -i input.ogg \
  -t 24 -af "afade=t=out:st=22:d=2" -ac 1 -ar 32000 -b:a 64k \
  src/assets/audio/teaser.mp3
```

---

## 2. Cloudflare Pages `_headers`

```text
/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'

/*.html
  Cache-Control: public, max-age=0, must-revalidate

/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/assets/img/*
  Cache-Control: public, max-age=2592000

/assets/audio/*
  Cache-Control: public, max-age=2592000

/css/*
  Cache-Control: public, max-age=604800

/js/*
  Cache-Control: public, max-age=604800
```

## 3. Cloudflare Pages `_redirects`

Pick one extensionless route convention and stay consistent:

```text
/about /about.html 200
/about/ /about.html 200
```

---

## 4. `tests/test_site_qa.py` Template

```python
from __future__ import annotations

import http.server
import json
import re
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
ROUTES = ["/"]
IMG_BUDGET_BYTES = 160 * 1024
CF_FILE_LIMIT = 25 * 1024 * 1024


def _serve(directory: Path):
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)
        def log_message(self, format, *args):
            pass
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def test_platform_files_and_budgets():
    for rel in ["index.html", "css/tokens.css", "css/site.css", "js/main.js", "_headers", "robots.txt", "sitemap.xml", "llms.txt"]:
        assert (SRC / rel).exists(), f"Missing {rel}"
    for p in SRC.rglob("*"):
        if p.is_file():
            assert p.stat().st_size < CF_FILE_LIMIT
    for webp in (SRC / "assets" / "img").glob("*.webp"):
        assert webp.stat().st_size <= IMG_BUDGET_BYTES, webp.name
    for html_file in SRC.glob("*.html"):
        text = html_file.read_text(encoding="utf-8")
        assert "fonts.googleapis.com" not in text
        assert "`" not in text, f"Raw backtick in {html_file.name}"
    home = (SRC / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)
    assert m and json.loads(m.group(1))


def test_routes_320_and_1440():
    httpd, port = _serve(SRC)
    base = f"http://127.0.0.1:{port}"
    shot_dir = ROOT / "qa-screenshots"
    shot_dir.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for route in ROUTES:
                ctx_m = browser.new_context(viewport={"width": 320, "height": 800})
                page_m = ctx_m.new_page()
                errors = []
                page_m.on("pageerror", lambda e: errors.append(str(e)))
                page_m.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                resp = page_m.goto(base + route, wait_until="networkidle")
                assert resp and resp.status == 200
                assert page_m.evaluate("document.documentElement.scrollWidth") == 320
                assert not errors
                if route == "/":
                    page_m.screenshot(path=str(shot_dir / "home-320.png"))
                ctx_m.close()

                ctx_d = browser.new_context(viewport={"width": 1440, "height": 900})
                page_d = ctx_d.new_page()
                d_errors = []
                page_d.on("pageerror", lambda e: d_errors.append(str(e)))
                page_d.on("console", lambda m: d_errors.append(m.text) if m.type == "error" else None)
                resp_d = page_d.goto(base + route, wait_until="networkidle")
                assert resp_d and resp_d.status == 200
                assert page_d.evaluate("document.documentElement.scrollWidth <= 1440")
                assert not d_errors
                if route == "/":
                    page_d.screenshot(path=str(shot_dir / "home-1440-hero.png"))
                    page_d.screenshot(path=str(shot_dir / "home-1440-full.png"), full_page=True)
                ctx_d.close()
            browser.close()
    finally:
        httpd.shutdown()
```

---

## 5. WSL Lighthouse Command

```bash
TMPDIR=/tmp npx --yes lighthouse https://example.com \
  --only-categories=performance,accessibility,best-practices,seo \
  --output=json --output-path=/tmp/lh-report.json
```
