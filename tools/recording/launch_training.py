"""Off-camera helper: start a training from the /training/ page in a separate headless browser.
    python -m tools.recording.launch_training "<model name>" [segmentation]
Used by the monitoring scenario, which needs a training that is already running."""
import os
import sys

import yaml
from playwright.sync_api import sync_playwright

from .scenarios.train import _stage


def main(name, segmentation):
    here = os.path.dirname(__file__)
    cfg = yaml.safe_load(open(os.path.join(here, "config.yaml")))
    base = cfg["base_url"].rstrip("/")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto(base + "/login/")
        page.evaluate("() => localStorage.setItem('escriptorium.userProfile', JSON.stringify({settings: {'cookie-consent': true}}))")
        page.fill("input[name=username]", os.environ.get("ESCRIPTORIUM_USER", cfg["username"]))
        page.fill("input[name=password]", os.environ.get("ESCRIPTORIUM_PASSWORD", cfg["password"]))
        page.keyboard.press("Enter")
        page.wait_for_load_state("networkidle")
        page.goto(base + "/training/")
        page.get_by_text("Poems demo", exact=True).click()
        page.locator("tr, [role=row], li").filter(has_text="Demo poem").first.click()
        page.get_by_text("Select All", exact=True).click()
        if segmentation:
            page.get_by_text("Segmentation", exact=True).click()
        page.get_by_role("button", name="Save Collection").click()
        page.wait_for_selector("text=Collection saved")
        page.get_by_placeholder("Name your new model...").fill(name)
        page.get_by_role("button", name="Start Training").click()
        page.wait_for_selector("text=successfully queued")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2)
