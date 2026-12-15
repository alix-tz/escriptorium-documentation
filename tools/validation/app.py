"""Local GIF validation app (standard library only).

    python -m tools.validation [--port 8765] [--base main] [--open]

Review every GIF under docs/img: compare with the version on the base git ref, see where each is
used in the docs, inspect a frame contact sheet, then mark it approved / needs work / rejected.
Verdicts are saved to tools/validation/verdicts.json. /summary gives the overall status.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DOCS = ROOT / "docs"
IMG = DOCS / "img"
VERDICTS = HERE / "verdicts.json"
MANIFEST = ROOT / "tools" / "recording" / "manifest.yaml"
VERDICT_VALUES = ("approved", "needs_work", "rejected")
LOCK = threading.Lock()
BASE_REF = "main"
IMG_RE = re.compile(r"!\[([^\]]*)\]\(\s*([^)\s]+)\s*(?:\"([^\"]*)\"|'([^']*)')?\s*\)")
_probe_cache = {}


# ---------- data ----------
def safe_path(rel):
    """Resolve rel under docs/img or raise ValueError."""
    p = (IMG / rel).resolve()
    if IMG.resolve() not in p.parents or p.suffix.lower() != ".gif":
        raise ValueError("bad path")
    return p


def run(*cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, **kw)


def manifest_keys():
    keys = set()
    if MANIFEST.exists():
        for line in MANIFEST.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if ":" in line:
                keys.add(line.split(":", 1)[0].strip())
    return keys


def references():
    """gif rel path (relative to docs/img) -> list of {page, line, alt, title}."""
    refs = {}
    for md in sorted(DOCS.glob("*.md")):
        for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            for m in IMG_RE.finditer(line):
                target = (md.parent / m.group(2)).resolve()
                try:
                    rel = target.relative_to(IMG.resolve()).as_posix()
                except ValueError:
                    continue
                refs.setdefault(rel, []).append({
                    "page": md.name, "line": n, "alt": m.group(1),
                    "title": m.group(3) or m.group(4) or ""})
    return refs


def probe(path):
    key = (str(path), path.stat().st_mtime)
    if key not in _probe_cache:
        out = run("ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration",
                  "-of", "json", str(path)).stdout
        try:
            j = json.loads(out)
            _probe_cache[key] = {"width": j["streams"][0]["width"], "height": j["streams"][0]["height"],
                                 "duration": round(float(j["format"]["duration"]), 1)}
        except Exception:  # noqa: BLE001 - ffprobe missing or broken file
            _probe_cache[key] = {}
    return _probe_cache[key]


def old_exists(rel):
    return run("git", "cat-file", "-e", f"{BASE_REF}:docs/img/{rel}").returncode == 0


def load_verdicts():
    return json.loads(VERDICTS.read_text()) if VERDICTS.exists() else {}


def items():
    refs, regen, verdicts = references(), manifest_keys(), load_verdicts()
    out = []
    for p in sorted(IMG.rglob("*.gif")):
        rel = p.relative_to(IMG).as_posix()
        st = p.stat()
        v = verdicts.get(rel)
        changed = bool(v) and abs(v.get("mtime", 0) - st.st_mtime) > 1
        # Not-yet-reviewed GIFs that are untouched since the base ref carry no verdict.
        out.append({
            "path": rel, "size": st.st_size, "mtime": st.st_mtime, **probe(p),
            "refs": refs.get(rel, []), "regenerated": rel in regen, "has_old": old_exists(rel),
            "verdict": (v or {}).get("verdict", "pending") if not changed else "pending",
            "note": (v or {}).get("note", ""), "stale": changed,
            "legacy": rel.startswith("old/"),
        })
    return out


def summary():
    its = items()
    count = lambda f: sum(1 for i in its if f(i))
    total = sum(i["size"] for i in its)
    by = {k: count(lambda i, k=k: i["verdict"] == k) for k in ("pending",) + VERDICT_VALUES}
    return {
        "generated": dt.datetime.now().isoformat(timespec="seconds"), "base": BASE_REF,
        "total": len(its), "by_verdict": by, "total_mb": round(total / 1e6, 1),
        "referenced": count(lambda i: i["refs"]), "regenerated": count(lambda i: i["regenerated"]),
        "regenerated_pending": [i["path"] for i in its if i["regenerated"] and i["verdict"] == "pending"],
        "unreferenced": [i["path"] for i in its if not i["refs"]],
        "legacy_in_old_folder": count(lambda i: i["legacy"]),
        "to_rerecord": [{"path": i["path"], "verdict": i["verdict"], "note": i["note"]}
                        for i in its if i["verdict"] in ("rejected", "needs_work")],
        "stale_reviews": [i["path"] for i in its if i["stale"]],
        "oversize": [{"path": i["path"], "mb": round(i["size"] / 1e6, 1)} for i in its if i["size"] > 3.5e6],
        "still_old_ui": [i["path"] for i in its if i["refs"] and not i["regenerated"] and not i["legacy"]],
    }


def summary_md(s):
    b = s["by_verdict"]
    L = [f"# GIF validation summary", f"_Generated {s['generated']} against `{s['base']}`_", "",
         f"- **{s['total']}** GIFs ({s['total_mb']} MB), **{s['referenced']}** referenced from the docs",
         f"- Approved **{b['approved']}** · Needs work **{b['needs_work']}** · Rejected **{b['rejected']}** · Pending **{b['pending']}**",
         f"- Regenerated by the recorder: **{s['regenerated']}** ({len(s['regenerated_pending'])} still awaiting review)",
         f"- Referenced but not yet regenerated (old UI): **{len(s['still_old_ui'])}**",
         f"- Unreferenced GIFs (candidates for deletion): **{len(s['unreferenced'])}**", ""]
    def section(title, rows):
        if rows:
            L.extend([f"## {title}", *rows, ""])
    section("To re-record", [f"- `{r['path']}` — {r['verdict']}" + (f": {r['note']}" if r["note"] else "")
                             for r in s["to_rerecord"]])
    section("Regenerated, awaiting review", [f"- `{p}`" for p in s["regenerated_pending"]])
    section("Reviews outdated by a newer recording", [f"- `{p}`" for p in s["stale_reviews"]])
    section("Over the size budget (3.5 MB)", [f"- `{o['path']}` ({o['mb']} MB)" for o in s["oversize"]])
    section("Still showing the old UI", [f"- `{p}`" for p in s["still_old_ui"]])
    section("Unreferenced", [f"- `{p}`" for p in s["unreferenced"]])
    return "\n".join(L)


def save_verdict(rel, verdict, note):
    safe_path(rel)
    if verdict not in VERDICT_VALUES + ("pending",):
        raise ValueError("bad verdict")
    with LOCK:
        data = load_verdicts()
        if verdict == "pending" and not note:
            data.pop(rel, None)
        else:
            data[rel] = {"verdict": verdict, "note": note, "mtime": safe_path(rel).stat().st_mtime,
                         "updated": dt.datetime.now().isoformat(timespec="seconds")}
        VERDICTS.write_text(json.dumps(data, indent=2, sort_keys=True))


def contact_sheet(rel):
    p = safe_path(rel)
    out = run("ffmpeg", "-v", "error", "-i", str(p), "-vf", "fps=1,scale=360:-1,tile=4x3", "-frames:v", "1",
              "-f", "image2pipe", "-vcodec", "png", "-")
    if out.returncode:
        raise RuntimeError(out.stderr.decode()[:200])
    return out.stdout


# ---------- http ----------
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype="text/html; charset=utf-8", status=200):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        try:
            if path == "/":
                return self.send((HERE / "index.html").read_text())
            if path == "/summary":
                return self.send((HERE / "summary.html").read_text())
            if path == "/api/items":
                return self.send(json.dumps(items()), "application/json")
            if path == "/api/summary":
                return self.send(json.dumps(summary()), "application/json")
            if path == "/summary.md":
                return self.send(summary_md(summary()), "text/markdown; charset=utf-8")
            if path.startswith("/gif/"):
                return self.send(safe_path(path[5:]).read_bytes(), "image/gif")
            if path.startswith("/old/"):
                rel = path[5:]
                safe_path(rel)
                r = run("git", "show", f"{BASE_REF}:docs/img/{rel}")
                if r.returncode:
                    return self.send("no old version", "text/plain", HTTPStatus.NOT_FOUND)
                return self.send(r.stdout, "image/gif")
            if path.startswith("/sheet/"):
                return self.send(contact_sheet(path[7:]), "image/png")
            self.send("not found", "text/plain", HTTPStatus.NOT_FOUND)
        except (ValueError, FileNotFoundError):
            self.send("bad request", "text/plain", HTTPStatus.BAD_REQUEST)
        except Exception as e:  # noqa: BLE001
            self.send(f"error: {e}", "text/plain", HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self):
        if urlparse(self.path).path != "/api/verdict":
            return self.send("not found", "text/plain", HTTPStatus.NOT_FOUND)
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            save_verdict(d["path"], d["verdict"], str(d.get("note", ""))[:2000])
            self.send(json.dumps({"ok": True}), "application/json")
        except (ValueError, KeyError, FileNotFoundError, json.JSONDecodeError):
            self.send(json.dumps({"ok": False}), "application/json", HTTPStatus.BAD_REQUEST)


def main():
    global BASE_REF
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--base", default="main", help="git ref holding the previous GIFs (default: main)")
    ap.add_argument("--open", action="store_true", help="open the browser")
    a = ap.parse_args()
    BASE_REF = a.base
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)  # local only
    url = f"http://127.0.0.1:{a.port}/"
    print(f"GIF validation on {url}  (base ref: {BASE_REF}, Ctrl+C to stop)")
    if a.open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
