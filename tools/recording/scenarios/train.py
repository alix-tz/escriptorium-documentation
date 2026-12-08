"""train.md: the /training/ page (collections of pages) and monitoring a training from the Models page."""
from ..fixtures import reset_training
from ..session import start
from ..widgets import choose


def _stage(page, a, layer=None):
    a.click(page.get_by_text("Poems demo", exact=True))
    a.wait(800)
    a.click(page.locator("tr, [role=row], li").filter(has_text="Demo poem").first)
    a.wait(1000)
    a.click(page.get_by_text("Select All", exact=True))
    a.wait(900)
    if layer:                                           # transcription layer that holds the ground truth
        choose(page, a, page.locator("select").first, layer)
        a.wait(500)
        a.click(page.get_by_role("button", name="Apply to selected"))
        a.wait(900)
    a.click(page.get_by_role("button", name="Save Collection"))
    a.wait(1500)


def _train(page, a, cfg, name, segmentation=False):
    if segmentation:
        a.click(page.get_by_text("Segmentation", exact=True))
        a.wait(600)
    a.click(page.get_by_placeholder("Name your new model..."))
    page.keyboard.type(name, delay=60 * cfg.get("pace", 1.0))
    a.wait(600)
    a.click(page.get_by_role("button", name="Start Training"))
    a.wait(3000)


def train_recognizer(page, cfg):
    reset_training(cfg)
    a = start(page, cfg, "/training/")
    a.wait(1000)
    _stage(page, a, "pp-ocr medium")
    _train(page, a, cfg, "Fashion recognizer")


def train_segmenter(page, cfg):
    reset_training(cfg)
    a = start(page, cfg, "/training/")
    a.wait(1000)
    _stage(page, a)
    _train(page, a, cfg, "Fashion segmenter", segmentation=True)


def monitor_models_list(page, cfg):
    import subprocess
    import sys
    reset_training(cfg)
    subprocess.run([sys.executable, "-m", "tools.recording.launch_training", "Fashion segmenter", "segmentation"],
                   check=True, capture_output=True)
    a = start(page, cfg, "/models/")
    a.wait(2500)
    label = page.get_by_text("Fashion segmenter").locator("visible=true").first
    label.wait_for()
    row = label.locator("xpath=ancestor::*[.//button][1]")
    a.move_to(row)
    a.wait(1500)
    a.click(row.locator("button").first)                 # cancel the running training
    a.wait(3000)
