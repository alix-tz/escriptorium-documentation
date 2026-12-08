"""Shared scenario plumbing. The runner hands scenarios a page that is already logged in
(cookie consent accepted), so recordings start directly on the page of interest."""
import time

from .human import Actor


def start(page, cfg, path="/"):
    page.goto(cfg["base_url"] + path)
    page.wait_for_load_state("networkidle")
    cfg["_ready"] = time.monotonic()  # the recorder trims everything before this moment
    return Actor(page, cfg)


def clear_page(page, cfg, document, part):
    """Off-camera reset: delete every line and region of a page through the API (session cookies)."""
    base = f"{cfg['base_url']}/api/documents/{document}/parts/{part}"
    token = next(c["value"] for c in page.context.cookies() if c["name"] == "csrftoken")
    hdr = {"X-CSRFToken": token, "Referer": cfg["base_url"] + "/"}
    for kind in ("lines", "blocks"):
        while True:
            r = page.request.get(f"{base}/{kind}/?page_size=100", headers=hdr).json()
            rows = r["results"] if isinstance(r, dict) else r
            if not rows:
                break
            for row in rows:
                page.request.delete(f"{base}/{kind}/{row['pk']}/", headers=hdr)


def _csrf_headers(page, cfg):
    token = next(c["value"] for c in page.context.cookies() if c["name"] == "csrftoken")
    return {"X-CSRFToken": token, "Referer": cfg["base_url"] + "/"}


def delete_models(page, cfg, names):
    """Off-camera: remove models with these names so a scenario that uploads them is repeatable."""
    hdr = _csrf_headers(page, cfg)
    rows = page.request.get(f"{cfg['base_url']}/api/models/?page_size=100", headers=hdr).json()
    for m in (rows["results"] if isinstance(rows, dict) else rows):
        if m["name"] in names:
            page.request.delete(f"{cfg['base_url']}/api/models/{m['pk']}/", headers=hdr)
