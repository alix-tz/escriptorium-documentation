from .. import selectors as S
from ..session import clear_document, clear_page, refresh_stats, start, wait_tasks_done

DOC = "/document/1/"


def _open_quick_action(page, a, label):
    a.wait(300)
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


def _lines_and_regions(page, a):
    modal = page.locator(S.MODAL)
    a.click(modal.get_by_label("Lines"))
    a.click(modal.get_by_label("Regions"))


def _confirm(page, a, label):
    a.click(page.locator(S.MODAL).get_by_role("button", name=label, exact=True))
    a.wait(2500)


def _fresh(page, cfg, kinds=("lines", "blocks"), parts=None):
    """Off-camera: reset the data a scenario will recreate, and let earlier tasks finish."""
    wait_tasks_done(page, cfg)
    if parts is None:
        clear_document(page, cfg, 1, kinds)
    else:
        for part in parts:
            clear_page(page, cfg, 1, part, kinds)
    refresh_stats(page, cfg)


# ---- whole document, from the dashboard's Quick Actions ----
def predict_segmentation(page, cfg):
    """Lines AND regions with the default segmentation model, on the whole document."""
    _fresh(page, cfg)
    a = start(page, cfg, DOC)
    _open_quick_action(page, a, "Segment Document")
    _pick(page, a, "Select or search...", "Default")
    _lines_and_regions(page, a)
    _confirm(page, a, "Segment")


def predict_regions(page, cfg):
    """Regions with the D-FINE (bounding-box) model; existing lines are kept."""
    _fresh(page, cfg, kinds=("blocks",))
    a = start(page, cfg, DOC)
    _open_quick_action(page, a, "Segment Document")
    _pick(page, a, "Select or search...", "D-FINE")
    a.click(page.locator(S.MODAL).get_by_label("Regions"))
    _confirm(page, a, "Segment")


def predict_transcription(page, cfg):
    wait_tasks_done(page, cfg)
    a = start(page, cfg, DOC)
    _open_quick_action(page, a, "Transcribe Document")
    _transcribe_dialog(page, a)


def _transcribe_dialog(page, a):
    _pick(page, a, "Select or search...", "PP-OCR")
    a.click("input[placeholder='Select or enter layer name']")
    page.keyboard.type("pp-ocr medium", delay=90 * a.pace)
    a.wait(600)
    _confirm(page, a, "Transcribe")


def _tasks_menu(page, cfg, item):
    a = start(page, cfg, "/")
    a.wait(300)
    a.click(page.locator('button:has-text("Tasks")').first)
    a.click(page.get_by_text(item, exact=True))
    page.wait_for_load_state("networkidle")
    a.wait(2500)


def go_to_task_monitoring(page, cfg):
    _tasks_menu(page, cfg, "Task Monitoring")


def go_to_task_reports(page, cfg):
    _tasks_menu(page, cfg, "My Tasks")


# ---- single page, from the Images page card menu ----
def _card_action(page, a, label, part_name="Page 3 -"):
    a.wait(300)
    card = page.locator(S.IMAGE_CARD).filter(has_text=part_name).first
    a.move_to(card)
    a.click(card.locator(S.CARD_MENU_BUTTON))
    a.click(page.get_by_text(label, exact=True))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(800)


def _select_cards(page, a, names):
    """Tick page cards (the round checkbox in the card's corner) to build a multi-page selection."""
    if page.get_by_text("Clear All").count():
        a.click(page.get_by_text("Clear All"))
    for n in names:
        card = page.locator(S.IMAGE_CARD).filter(has_text=n).first
        a.move_to(card)
        a.click(card.locator(S.IMAGE_CHECKBOX))


def _bar_action(page, a, label):
    """Run an action from the blue selection bar that appears once pages are ticked."""
    a.click(page.get_by_role("button", name=label, exact=True))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(600)


# ---- one page (card menu), then several pages (selection bar) ----
def predict_segmentation_page(page, cfg):
    _fresh(page, cfg, parts=(3, 4, 5))
    a = start(page, cfg, "/document/1/images/")
    _card_action(page, a, "Segment")                       # a single page
    _pick(page, a, "Select or search...", "Default")
    _lines_and_regions(page, a)
    _confirm(page, a, "Segment")
    _select_cards(page, a, ["Page 4 -", "Page 5 -"])      # several pages
    _bar_action(page, a, "Segment")
    _pick(page, a, "Select or search...", "Default")
    _lines_and_regions(page, a)
    _confirm(page, a, "Segment")


def predict_transcription_page(page, cfg):
    wait_tasks_done(page, cfg)
    a = start(page, cfg, "/document/1/images/")
    _card_action(page, a, "Transcribe")                    # a single page
    _transcribe_dialog(page, a)
    _select_cards(page, a, ["Page 4 -", "Page 5 -"])      # several pages
    _bar_action(page, a, "Transcribe")
    _transcribe_dialog(page, a)
