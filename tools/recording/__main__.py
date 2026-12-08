"""Regenerate documentation GIFs/PNGs from a running eScriptorium instance.

Usage (from the repo root):
    python -m tools.recording --list
    python -m tools.recording --page quick_start
    python -m tools.recording --gif quick_start/browsing_homepage_and_login.gif
    python -m tools.recording --check          # run scenarios, write no files (NOTE: actions still
                                               # execute on the instance, e.g. start tasks)
"""
import argparse
import os
import time
import importlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright

from . import trim_static

HERE = Path(__file__).parent
ROOT = HERE.parent.parent

# Injected so clicks and the pointer are visible in recordings.
CURSOR_JS = """
(() => {
  // A drawn pointer that follows the mouse and takes the shape the page asks for (CSS `cursor`): arrow, hand,
  // text bar, grab/grabbing, move, crosshair, resize... so recordings show the cursor a user would really see.
  const S = (inner) => '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke-linejoin="round" stroke-linecap="round">' + inner + '</svg>';
  const W = (d, extra='') => '<path d="' + d + '" stroke="#fff" stroke-width="4.2" ' + extra + '/><path d="' + d + '" stroke="#111" stroke-width="1.8" ' + extra + '/>';
  const arrow = '<path d="M3 2l7 19 3-8 8-3z" fill="#111" stroke="#fff" stroke-width="1.5"/>';
  const hand = '<path d="M9 11V5a1.5 1.5 0 013 0v5m0 0V4a1.5 1.5 0 013 0v6m0 0V5.5a1.5 1.5 0 013 0V15c0 4-2 6-6 6-3 0-4.5-1-6-3.5L4 13c-.6-1 .6-2 1.6-1.4L9 14" fill="#fff" stroke="#111" stroke-width="1.5"/>';
  const grab = '<path d="M6 12V9a1.4 1.4 0 012.8 0v-1.5a1.4 1.4 0 012.8 0V7a1.4 1.4 0 012.8 0v1a1.4 1.4 0 012.8 0v6c0 4-2 6-6 6-3 0-4.2-1.2-5.600-3.200L3.500 13c-.5-1 .6-1.800 1.600-1.200z" fill="#fff" stroke="#111" stroke-width="1.5"/>';
  const grabbing = '<path d="M6 13v-2a1.4 1.4 0 012.8 0 1.4 1.4 0 012.8 0 1.4 1.4 0 012.8 0 1.4 1.4 0 012.8 0v4c0 3.500-2 5.500-6 5.500-3 0-4.200-1-5.600-3L3.500 14c-.5-1 .6-1.800 1.600-1.200z" fill="#fff" stroke="#111" stroke-width="1.5"/>';
  const text = W('M9 4h6M9 20h6M12 4v16');
  const cross = W('M12 3v18M3 12h18');
  const move = W('M12 3v18M3 12h18M12 3l-3 3M12 3l3 3M12 21l-3-3M12 21l3-3M3 12l3-3M3 12l3 3M21 12l-3-3M21 12l-3 3');
  const rs = (rot) => '<g transform="rotate(' + rot + ' 12 12)">' + W('M4 12h16M4 12l3-3M4 12l3 3M20 12l-3-3M20 12l-3 3') + '</g>';
  const no = W('M5.500 5.500l13 13M12 3a9 9 0 100 18 9 9 0 000-18z');
  const ICONS = { default: [arrow, -3, -4], pointer: [hand, -9, -3], text: [text, -16, -16], crosshair: [cross, -16, -16],
    grab: [grab, -16, -16], grabbing: [grabbing, -16, -16], move: [move, -16, -16], 'not-allowed': [no, -16, -16],
    ew: [rs(0), -16, -16], ns: [rs(90), -16, -16], nesw: [rs(-45), -16, -16], nwse: [rs(45), -16, -16] };
  const alias = { auto: 'default', 'e-resize': 'ew', 'w-resize': 'ew', 'ew-resize': 'ew', 'col-resize': 'ew',
    'n-resize': 'ns', 's-resize': 'ns', 'ns-resize': 'ns', 'row-resize': 'ns', 'ne-resize': 'nesw', 'sw-resize': 'nesw',
    'nesw-resize': 'nesw', 'nw-resize': 'nwse', 'se-resize': 'nwse', 'nwse-resize': 'nwse', 'all-scroll': 'move',
    'vertical-text': 'text', cell: 'crosshair', copy: 'pointer', alias: 'pointer', 'zoom-in': 'crosshair', 'zoom-out': 'crosshair',
    'context-menu': 'default', help: 'default', wait: 'default', progress: 'default', 'no-drop': 'not-allowed' };

  const d = document.createElement('div');
  d.style.cssText = 'position:fixed;left:640px;top:360px;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.5))';
  const ring = document.createElement('div');
  ring.style.cssText = 'position:fixed;z-index:2147483646;width:34px;height:34px;border-radius:50%;pointer-events:none;'
    + 'border:3px solid rgba(255,60,60,.9);transform:translate(-50%,-50%) scale(0);opacity:0;left:640px;top:360px';
  let x = 640, y = 360, shape = '', down = false;
  const show = (name) => {
    if (name === shape) return;
    shape = name;
    const [svg, mx, my] = ICONS[name];
    d.innerHTML = S(svg); d.style.margin = my + 'px 0 0 ' + mx + 'px';
  };
  const cursorAt = () => {
    const el = document.elementFromPoint(x, y);
    if (!el) return 'default';
    let c = getComputedStyle(el).cursor;
    if (c === 'auto') {
      const editable = el.closest && el.closest('input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]),textarea,[contenteditable=""],[contenteditable=true]');
      c = editable ? 'text' : 'default';
    }
    c = alias[c] || c;
    if (down && (c === 'grab')) c = 'grabbing';
    return ICONS[c] ? c : 'default';
  };
  const add = () => { document.documentElement.append(ring, d); show('default'); };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', add) : add();
  const place = () => { d.style.left = x + 'px'; d.style.top = y + 'px'; ring.style.left = x + 'px'; ring.style.top = y + 'px'; };
  addEventListener('mousemove', e => { x = e.clientX; y = e.clientY; place(); }, true);
  addEventListener('mousedown', () => {
    down = true;
    ring.animate([{transform:'translate(-50%,-50%) scale(.3)',opacity:1},{transform:'translate(-50%,-50%) scale(1.3)',opacity:0}],
      {duration:450});
  }, true);
  // A "Hold click" cap (same look as the keycaps) while the button stays down: shown for drags, not for quick clicks.
  let holdTimer = null;
  const hideHold = () => { clearTimeout(holdTimer); const h = document.getElementById('__hold'); if (h) h.remove(); };
  addEventListener('mousedown', () => {
    hideHold();
    holdTimer = setTimeout(() => {
      if (!down || document.getElementById('__keys')) return;
      const h = document.createElement('div'); h.id = '__hold';
      h.style.cssText = 'position:fixed;z-index:2147483647;left:50%;bottom:90px;transform:translateX(-50%);pointer-events:none';
      const k = document.createElement('kbd'); k.textContent = '🖱 Hold click';
      k.style.cssText = 'padding:10px 16px;border-radius:8px;background:linear-gradient(#fafafa,#d8d8d8);border:1px solid #888;border-bottom-width:4px;box-shadow:0 4px 12px rgba(0,0,0,.45);font:600 20px/1 system-ui,sans-serif;color:#222';
      h.appendChild(k); document.documentElement.append(h);
    }, 220);
  }, true);
  addEventListener('mouseup', () => { down = false; hideHold(); }, true);
  const loop = () => { if (d.isConnected) show(cursorAt()); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
})();
"""


def to_gif(video, out, fps, width, trim=0.0, static=None):
    """video -> gif. Drops the page-load lead-in (`trim` s) and, if `static` is a dict of
    trim_static options, every stretch where nothing moves (see trim_static.py)."""
    palette = Path(video).with_suffix(".png")
    ranges = [(0.0, trim)] if trim > 0 else []
    if static is not None:
        ranges += trim_static.cuts(video, **static)[0]
    flt = f"{trim_static.select_filter(ranges, fps)},scale={width}:-1:flags=lanczos"
    run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
    run("-i", str(video), "-vf", f"{flt},palettegen=stats_mode=diff:max_colors=96", str(palette))
    run("-i", str(video), "-i", str(palette), "-lavfi",
        f"{flt}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", str(out))


def logged_in_state(browser, cfg):
    """Log in once off-camera, accept cookies, and return the storage state for recordings."""
    ctx = browser.new_context(viewport=cfg["viewport"])
    page = ctx.new_page()
    page.goto(cfg["base_url"] + "/login/")
    page.fill("input[name=username]", cfg["username"])
    page.fill("input[name=password]", cfg["password"])
    page.click("[type=submit]")
    page.wait_for_load_state("networkidle")
    if "/login" in page.url:
        sys.exit("login failed: check ESCRIPTORIUM_USER / ESCRIPTORIUM_PASSWORD (see config.yaml)")
    page.goto(cfg["base_url"] + "/")
    page.wait_for_load_state("networkidle")
    if not page.locator("#main.escr-vue-enabled").count():
        sys.exit("This account uses the LEGACY interface. Untick 'legacy mode' in Profile Settings "
                 "(or re-run tools/recording/seed_user.py) - docs must show the modern UI.")
    page.evaluate("""() => localStorage.setItem('escriptorium.userProfile',
        JSON.stringify({settings: {'cookie-consent': true}}))""")
    state = ctx.storage_state()
    ctx.close()
    return state


def load_scenario(spec):
    module, func = spec.split(":")
    return getattr(importlib.import_module(f"tools.recording.scenarios.{module}"), func)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(HERE / "config.yaml"))
    ap.add_argument("--base-url")
    ap.add_argument("--page", help="scenario module / output folder, e.g. segment")
    ap.add_argument("--gif", help="one output path relative to output_root")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true", help="run scenarios only, report failures (UI drift)")
    ap.add_argument("--headed", action="store_true")
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.config))
    if args.base_url:
        cfg["base_url"] = args.base_url.rstrip("/")
    cfg["username"] = os.environ.get("ESCRIPTORIUM_USER", cfg["username"])
    cfg["password"] = os.environ.get("ESCRIPTORIUM_PASSWORD", cfg["password"])
    manifest = yaml.safe_load(open(HERE / "manifest.yaml")) or {}

    targets = {
        k: v for k, v in manifest.items()
        if (not args.gif or k == args.gif) and (not args.page or k.split("/")[0] == args.page)
    }
    if args.list:
        print("\n".join(f"{k}  <-  {v}" for k, v in targets.items()))
        return
    if not targets:
        sys.exit("No matching entries in manifest.yaml")

    out_root = ROOT / cfg["output_root"]
    failures = []
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser = pw.chromium.launch(headless=not args.headed)
        state = logged_in_state(browser, cfg)
        for rel, spec in targets.items():
            is_gif = rel.endswith(".gif")
            vp = cfg["viewport"]
            scenario = load_scenario(spec)
            if hasattr(scenario, "prepare"):      # slow off-camera setup runs before the video starts
                scenario.prepare(cfg)
            ctx = browser.new_context(
                storage_state=None if getattr(scenario, "anonymous", False) else state,
                viewport=vp,
                record_video_dir=tmp if is_gif else None,
                record_video_size=vp if is_gif else None,
            )
            ctx.add_init_script(CURSOR_JS)
            page = ctx.new_page()
            cfg["_t0"], cfg["_ready"] = time.monotonic(), None
            try:
                scenario(page, cfg)
                if not is_gif and not args.check:
                    (out_root / rel).parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(out_root / rel))
                print(f"ok    {rel}")
            except Exception as e:  # noqa: BLE001 - report every drifting scenario
                failures.append(rel)
                print(f"FAIL  {rel}: {e}")
            video = page.video.path() if is_gif else None
            ctx.close()  # flushes the video
            if is_gif and rel not in failures and not args.check:
                dest = out_root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                # cut the page-load lead-in: keep only a short lead before the first ready page
                lead = cfg.get("lead_in", 0.4)
                trim = max(0.0, cfg["_ready"] - cfg["_t0"] - lead) if cfg.get("_ready") else 0.0
                static = cfg["gif"].get("trim_static")
                to_gif(video, dest, cfg["gif"]["fps"], cfg["gif"]["width"], trim,
                       static={} if static is True else (static or None))
                if dest.stat().st_size > cfg["gif"]["max_bytes"]:
                    print(f"warn  {rel} is {dest.stat().st_size // 1024} kB")
        browser.close()
    if failures:
        sys.exit(f"{len(failures)} scenario(s) failed")


if __name__ == "__main__":
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is required")
    main()
