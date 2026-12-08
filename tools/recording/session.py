"""Shared scenario plumbing. The runner hands scenarios a page that is already logged in
(cookie consent accepted), so recordings start directly on the page of interest."""
from .human import Actor


def start(page, cfg, path="/"):
    page.goto(cfg["base_url"] + path)
    page.wait_for_load_state("networkidle")
    return Actor(page, cfg)
