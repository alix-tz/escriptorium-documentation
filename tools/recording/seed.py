"""Seed a demo project + document (idempotent) through the REST API.

    python -m tools.recording.seed [--base-url URL]

Uses the session login (user/password from config.yaml or ESCRIPTORIUM_USER/PASSWORD).
Images come from docs/files/demo_images.zip.
"""
import argparse
import io
import os
import time
import zipfile
from pathlib import Path

import requests
import yaml

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
PROJECT, DOCUMENT = "Poems demo", "Demo poem"
SCRATCH = "Import demo"  # emptied and refilled by the import scenarios


def login(base, user, password):
    s = requests.Session()
    r = s.get(base + "/login/")
    r.raise_for_status()
    s.post(base + "/login/", data={"username": user, "password": password,
                                   "csrfmiddlewaretoken": s.cookies["csrftoken"]},
           headers={"Referer": base + "/login/"}).raise_for_status()
    s.headers.update({"X-CSRFToken": s.cookies["csrftoken"], "Referer": base + "/"})
    return s


def api(s, base, method, path, **kw):
    r = s.request(method, f"{base}/api/{path}", **kw)
    if not r.ok:
        raise RuntimeError(f"{method} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.content else None


def results(x):
    return x["results"] if isinstance(x, dict) and "results" in x else x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url")
    args = ap.parse_args()
    cfg = yaml.safe_load(open(HERE / "config.yaml"))
    base = (args.base_url or cfg["base_url"]).rstrip("/")
    s = login(base, os.environ.get("ESCRIPTORIUM_USER", cfg["username"]),
              os.environ.get("ESCRIPTORIUM_PASSWORD", cfg["password"]))

    proj = next((p for p in results(api(s, base, "get", "projects/")) if p["name"] == PROJECT), None) \
        or api(s, base, "post", "projects/", json={"name": PROJECT})
    doc = next((d for d in results(api(s, base, "get", "documents/")) if d["name"] == DOCUMENT), None) \
        or api(s, base, "post", "documents/", json={
            "name": DOCUMENT, "project": proj["slug"], "main_script": "Latin", "read_direction": "ltr"})
    print("document", doc["pk"])
    if not any(d["name"] == SCRATCH for d in results(api(s, base, "get", "documents/"))):
        api(s, base, "post", "documents/", json={
            "name": SCRATCH, "project": proj["slug"], "main_script": "Latin", "read_direction": "ltr"})
        print("created scratch document", SCRATCH)

    existing = api(s, base, "get", f"documents/{doc['pk']}/parts/")
    if not results(existing):
        with zipfile.ZipFile(ROOT / "docs/files/demo_images.zip") as z:
            for i, name in enumerate(sorted(n for n in z.namelist() if n.lower().endswith(".jpg"))):
                api(s, base, "post", f"documents/{doc['pk']}/parts/",
                    files={"image": (name, io.BytesIO(z.read(name)), "image/jpeg")},
                    data={"name": f"Page {i + 1}", "typology": ""})
                print("uploaded", name)
                time.sleep(0.5)
    print("done")


if __name__ == "__main__":
    main()
