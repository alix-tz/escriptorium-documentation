from .. import selectors as S
from ..session import start

DOC = "/document/1/"


def _open_quick_action(page, a, label):
    a.wait(1200)
    a.click(page.get_by_text("Quick Actions"))
    a.click(page.get_by_text(label, exact=True))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(800)


def _pick(page, a, placeholder, text=None):
    """Open a 'Select or search...' field and choose an option (first one if text is None)."""
    a.click(f"input[placeholder='{placeholder}']")
    if text:
        page.keyboard.type(text, delay=90 * a.pace)
    opt = page.locator(S.AUTOCOMPLETE_OPTION).first
    opt.wait_for(state="visible")
    a.click(opt)


def predict_segmentation(page, cfg):
    """Lines with the default (baseline) segmentation model."""
    a = start(page, cfg, DOC)
    _open_quick_action(page, a, "Segment Document")
    _pick(page, a, "Select or search...", "Default")
    a.click(page.locator(S.MODAL).get_by_label("Lines"))
    a.click(page.get_by_role("button", name="Segment", exact=True))
    a.wait(3000)


def predict_regions(page, cfg):
    """Regions with the D-FINE (bounding-box) model; existing lines are kept."""
    a = start(page, cfg, DOC)
    _open_quick_action(page, a, "Segment Document")
    _pick(page, a, "Select or search...", "D-FINE")
    a.click(page.locator(S.MODAL).get_by_label("Regions"))
    a.click(page.get_by_role("button", name="Segment", exact=True))
    a.wait(3000)


def predict_transcription(page, cfg):
    a = start(page, cfg, DOC)
    _open_quick_action(page, a, "Transcribe Document")
    _pick(page, a, "Select or search...", "PP-OCR")
    a.click("input[placeholder='Select or enter layer name']")
    page.keyboard.type("pp-ocr medium", delay=90 * a.pace)
    a.wait(600)
    a.click(page.get_by_role("button", name="Transcribe", exact=True))
    a.wait(3000)


def _tasks_menu(page, cfg, item):
    a = start(page, cfg, "/")
    a.wait(1500)
    a.click(page.locator('button:has-text("Tasks")').first)
    a.click(page.get_by_text(item, exact=True))
    page.wait_for_load_state("networkidle")
    a.wait(2500)


def go_to_task_monitoring(page, cfg):
    _tasks_menu(page, cfg, "Task Monitoring")


def go_to_task_reports(page, cfg):
    _tasks_menu(page, cfg, "My Tasks")
