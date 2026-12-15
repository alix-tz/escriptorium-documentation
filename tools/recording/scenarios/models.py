import os
from pathlib import Path

from ..session import delete_models, start


def _upload(page, cfg, filename, name):
    delete_models(page, cfg, {name})
    a = start(page, cfg, "/models/")
    a.wait(300)
    a.click(page.get_by_text("Upload a model"))
    page.wait_for_selector("input[type=file]")
    a.wait(600)
    a.move_to(page.locator("input[type=file]"))
    models_dir = Path(os.environ.get("ESCRIPTORIUM_MODELS_DIR", cfg["models_dir"])).expanduser()
    page.set_input_files("input[type=file]", str(models_dir / filename))
    a.wait(900)
    a.click("input[placeholder=Name]")
    page.keyboard.press("Control+A")
    page.keyboard.type(name, delay=90 * cfg.get("pace", 1.0))
    a.wait(500)
    a.click(page.get_by_role("button", name="Upload"))
    page.wait_for_load_state("networkidle")
    a.wait(1500)


def import_recognition(page, cfg):
    _upload(page, cfg, "ppocrv6_medium.safetensors", "PP-OCRv6 medium")


def import_segmentation(page, cfg):
    _upload(page, cfg, "dfine_ladas_medium.safetensors", "D-FINE LADaS medium")
