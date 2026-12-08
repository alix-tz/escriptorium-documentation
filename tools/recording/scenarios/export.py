"""Export GIFs. `export_download` also saves the real PageXML+images ZIP used by the XML/METS import GIFs."""
import time
from pathlib import Path

from .. import selectors as S
from ..assets import export_zip
from ..session import delete_downloads, start, wait_tasks_done
from ..widgets import choose as _choose
from .predict import _bar_action, _select_cards

DOC = "/document/1/"
LAYER = "pp-ocr medium"


def _open_export(page, cfg):
    a = start(page, cfg, DOC)
    a.wait(300)
    a.click(page.get_by_text("Quick Actions"))
    a.click(page.get_by_text("Export Document", exact=True))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(700)
    return a


def _fill(modal, layer=True, fmt=True):
    """Set the required fields without the demo (quick, for the part that is not the point of the GIF)."""
    if layer:
        modal.locator("select").nth(0).select_option(label=LAYER)
    if fmt:
        modal.locator("select").nth(1).select_option(label="PageXML")


def _click_export(page, a, modal):
    a.click(modal.get_by_role("button", name="Export", exact=True))
    a.wait(2500)                                       # "export queued" toast


def export_transcription_version(page, cfg):
    a = _open_export(page, cfg)
    modal = page.locator(S.MODAL)
    _choose(page, a, modal.locator("select").nth(0), LAYER)
    _fill(modal, layer=False)
    _click_export(page, a, modal)


def export_format(page, cfg):
    a = _open_export(page, cfg)
    modal = page.locator(S.MODAL)
    _fill(modal, fmt=False)
    _choose(page, a, modal.locator("select").nth(1), "PageXML")
    _click_export(page, a, modal)


def export_include_images(page, cfg):
    a = _open_export(page, cfg)
    modal = page.locator(S.MODAL)
    _fill(modal)
    a.click(modal.get_by_label("Include images"))
    a.wait(1000)
    _click_export(page, a, modal)


def export_region_types(page, cfg):
    a = _open_export(page, cfg)
    modal = page.locator(S.MODAL)
    _fill(modal)
    trigger = modal.locator(S.MULTI_TRIGGER)
    trigger.scroll_into_view_if_needed()
    a.wait(500)
    a.click(trigger)                    # all region types start selected
    page.mouse.wheel(0, 400)            # the option list opens at the bottom of the dialog
    a.wait(500)
    for box in modal.locator(S.MULTI_OPTION).all()[:2]:   # untick two types to leave them out
        a.click(box)
    a.wait(800)
    page.keyboard.press("Escape")
    _click_export(page, a, modal)


def export_download(page, cfg):
    delete_downloads(page, cfg)
    wait_tasks_done(page, cfg)
    a = _open_export(page, cfg)
    modal = page.locator(S.MODAL)
    _choose(page, a, modal.locator("select").nth(0), LAYER)
    _choose(page, a, modal.locator("select").nth(1), "PageXML")
    a.click(modal.get_by_label("Include images"))
    a.click(modal.get_by_role("button", name="Export", exact=True))
    a.wait(1500)
    a.click(page.locator('button:has-text("Tasks")').first)
    a.click(page.get_by_text("My Exports", exact=True))
    link = page.locator('a:has-text("Download")')
    deadline = time.monotonic() + 180            # the export runs as a background task
    while not link.count() and time.monotonic() < deadline:
        page.wait_for_timeout(3000)
        page.reload()
        page.wait_for_load_state("networkidle")
    a.wait(800)
    dest = Path(export_zip())
    dest.parent.mkdir(parents=True, exist_ok=True)
    with page.expect_download() as dl:
        a.click(link.first)
    dl.value.save_as(dest)
    a.wait(1500)


def export_select_partdocuments(page, cfg):
    a = start(page, cfg, "/document/1/images/")
    a.wait(300)
    _select_cards(page, a, ["Page 1 -", "Page 2 -"])
    _bar_action(page, a, "Export")
    a.wait(1500)
