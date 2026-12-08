"""Shared scenario plumbing. The runner hands scenarios a page that is already logged in
(cookie consent accepted), so recordings start directly on the page of interest."""
import shlex
import subprocess
import time

from .human import Actor


def start(page, cfg, path="/"):
    page.goto(cfg["base_url"] + path)
    page.wait_for_load_state("networkidle")
    cfg["_ready"] = time.monotonic()  # the recorder trims everything before this moment
    return Actor(page, cfg)


def clear_page(page, cfg, document, part, kinds=("lines", "blocks")):
    """Off-camera reset: delete lines and/or regions (blocks) of a page through the API."""
    base = f"{cfg['base_url']}/api/documents/{document}/parts/{part}"
    hdr = _csrf_headers(page, cfg)
    for kind in kinds:
        while True:
            r = page.request.get(f"{base}/{kind}/?page_size=100", headers=hdr).json()
            rows = r["results"] if isinstance(r, dict) else r
            if not rows:
                break
            for row in rows:
                page.request.delete(f"{base}/{kind}/{row['pk']}/", headers=hdr)


def clear_document(page, cfg, document, kinds=("lines", "blocks")):
    hdr = _csrf_headers(page, cfg)
    r = page.request.get(f"{cfg['base_url']}/api/documents/{document}/parts/?page_size=100", headers=hdr).json()
    for part in (r["results"] if isinstance(r, dict) else r):
        clear_page(page, cfg, document, part["pk"], kinds)


def flush_cache(cfg):
    """The dashboard's character list is served by a page-cached endpoint (1 h) with no refresh switch.
    If `flush_cache_cmd` is set in config.yaml, run it (clears Django's cache only, Redis db 1)."""
    cmd = cfg.get("flush_cache_cmd")
    if cmd:
        subprocess.run(shlex.split(cmd), check=True, capture_output=True)


def refresh_stats(page, cfg, document=1):
    """Dashboard statistics are cached for an hour per document; recompute them so the numbers
    shown in a recording match the data."""
    page.request.get(f"{cfg['base_url']}/api/documents/{document}/stats/?refresh=true",
                     headers=_csrf_headers(page, cfg))
    flush_cache(cfg)


def wait_tasks_done(page, cfg, timeout=300):
    """Off-camera: block until no task is queued or running (states 0/1), so scenarios can chain.
    Refreshes the cached dashboard statistics once everything has finished."""
    hdr = _csrf_headers(page, cfg)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        r = page.request.get(f"{cfg['base_url']}/api/tasks/?page_size=30", headers=hdr).json()
        rows = r["results"] if isinstance(r, dict) else r
        if not any(t["workflow_state"] in (0, 1) for t in rows):
            refresh_stats(page, cfg)
            return
        time.sleep(2)
    raise TimeoutError("tasks still running")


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


def find_document(page, cfg, name):
    """Return the pk of the document called `name` (created by seed.py)."""
    rows = page.request.get(f"{cfg['base_url']}/api/documents/?page_size=100",
                            headers=_csrf_headers(page, cfg)).json()
    for d in (rows["results"] if isinstance(rows, dict) else rows):
        if d["name"] == name:
            return d["pk"]
    raise RuntimeError(f"document {name!r} not found - run `python -m tools.recording.seed`")


def empty_document(page, cfg, document):
    """Off-camera: delete every page of a (scratch) document so an import scenario starts empty."""
    hdr = _csrf_headers(page, cfg)
    base = f"{cfg['base_url']}/api/documents/{document}/parts"
    while True:
        r = page.request.get(f"{base}/?page_size=100", headers=hdr).json()
        rows = r["results"] if isinstance(r, dict) else r
        if not rows:
            return
        for row in rows:
            page.request.delete(f"{base}/{row['pk']}/", headers=hdr)


def cancel_import(page, cfg, document):
    """Off-camera: stop a running import (e.g. a 36-page IIIF manifest we only needed the first pages of)."""
    page.request.post(f"{cfg['base_url']}/api/documents/{document}/cancel_import/", headers=_csrf_headers(page, cfg))


def delete_downloads(page, cfg):
    """Off-camera: empty the 'My Exports' list so an export scenario shows only its own result."""
    hdr = _csrf_headers(page, cfg)
    r = page.request.get(f"{cfg['base_url']}/api/downloads/?page_size=100", headers=hdr).json()
    for d in (r["results"] if isinstance(r, dict) else r):
        page.request.delete(f"{cfg['base_url']}/api/downloads/{d['fingerprint']}/", headers=hdr)


def delete_project(page, cfg, name):
    """Off-camera: delete the project called `name` (and so its documents) if it exists, so a
    'create' scenario starts from a clean state."""
    hdr = _csrf_headers(page, cfg)
    r = page.request.get(f"{cfg['base_url']}/api/projects/?page_size=100", headers=hdr).json()
    for p in (r["results"] if isinstance(r, dict) else r):
        if p["name"] == name:
            page.request.delete(f"{cfg['base_url']}/api/projects/{p['id'] if 'id' in p else p['pk']}/", headers=hdr)


def delete_document_named(page, cfg, name):
    hdr = _csrf_headers(page, cfg)
    r = page.request.get(f"{cfg['base_url']}/api/documents/?page_size=100", headers=hdr).json()
    for d in (r["results"] if isinstance(r, dict) else r):
        if d["name"] == name:
            page.request.delete(f"{cfg['base_url']}/api/documents/{d['pk']}/", headers=hdr)


def reindex_search(cfg):
    """Off-camera: rebuild the Elasticsearch index (search scenarios; needs `search_index_cmd` in config.yaml)."""
    cmd = cfg.get("search_index_cmd")
    if cmd:
        subprocess.run(shlex.split(cmd), check=True, capture_output=True)


def reset_sharing(cfg):
    """Off-camera: remove every user/group share of projects, documents and models (collaborate scenarios)."""
    code = ("from core.models import Project, Document, OcrModel\n"
            "for m in (Project, Document):\n"
            "    for o in m.objects.all():\n"
            "        o.shared_with_users.clear(); o.shared_with_groups.clear()\n"
            "for o in OcrModel.objects.all():\n"
            "    o.ocr_model_rights.all().delete()\n")
    subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True)


TEAM = "Fashion plates team"


def ensure_team(cfg, with_members=True):
    """Off-camera: a team owned by the demo user, optionally containing the colleague (sharing scenarios)."""
    code = ("from django.contrib.auth.models import Group\n"
            "from users.models import User, GroupOwner\n"
            f"Group.objects.filter(name={TEAM!r}).delete()\n"
            f"g = Group.objects.create(name={TEAM!r})\n"
            "me = User.objects.get(username='docs-demo')\n"
            "GroupOwner.objects.create(group=g, owner=me)\n"
            "me.groups.add(g)\n"
            + ("User.objects.get(username='docs-colleague').groups.add(g)\n" if with_members else ""))
    subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True)
