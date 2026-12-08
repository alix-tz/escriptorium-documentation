"""Import GIFs. They work on the scratch document "Import demo", emptied off-camera before each run."""
import time

from .. import selectors as S
from ..assets import demo_images, demo_pdf, export_zip
from ..session import cancel_import, empty_document, find_document, start, wait_tasks_done

SCRATCH = "Import demo"


def _open_import(page, cfg, tab):
    doc = find_document(page, cfg, SCRATCH)
    empty_document(page, cfg, doc)
    a = start(page, cfg, f"/document/{doc}/images/")
    a.wait(300)
    a.click(page.get_by_role("button", name="Import").first)
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(500)
    a.click(page.locator(S.MODAL).get_by_text(tab, exact=True))
    return a, doc


def _finish(page, a, expected_cards):
    """Upload, close the dialog and watch the imported pages appear."""
    a.click(page.locator(S.MODAL).get_by_role("button", name="Upload", exact=True))
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline and page.locator(S.IMAGE_CARD).count() < expected_cards:
        page.wait_for_timeout(500)
    a.wait(1500)


def import_local_files(page, cfg):
    a, _ = _open_import(page, cfg, "Images")
    btn = page.get_by_role("button", name="Choose files")
    a.move_to(btn)
    with page.expect_file_chooser() as fc:           # the native dialog is not recorded; we hand it the files
        page.mouse.down(); a.wait(90); page.mouse.up()
    fc.value.set_files(demo_images(3))
    a.wait(1500)
    up = page.locator(S.MODAL).get_by_role("button", name="Upload", exact=True)
    if up.count() and up.first.is_visible():          # some versions start the import automatically
        a.click(up.first)
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline and page.locator(S.IMAGE_CARD).count() < 3:
        page.wait_for_timeout(500)
    a.wait(1500)


def import_pdf(page, cfg):
    a, _ = _open_import(page, cfg, "PDF")
    a.move_to(page.locator(f"{S.MODAL} input[type=file]"))
    page.set_input_files(f"{S.MODAL} input[type=file]", demo_pdf(3))
    a.wait(1000)
    _finish(page, a, 3)


def import_iiif(page, cfg):
    a, doc = _open_import(page, cfg, "IIIF")
    a.click(f"{S.MODAL} input[type=text]")
    page.keyboard.type(cfg["iiif_manifest"], delay=25 * cfg.get("pace", 1.0))
    a.wait(800)
    _finish(page, a, 3)          # the manifest has many pages: the recording stops after the first three
    cancel_import(page, cfg, doc)
    wait_tasks_done(page, cfg)


def _upload_zip(page, a, tab, name):
    modal = page.locator(S.MODAL)
    if tab == "METS":
        a.click(modal.get_by_text("Upload file", exact=True))
    a.move_to(modal.locator("input[type=file]"))
    page.set_input_files(f"{S.MODAL} input[type=file]", export_zip())
    a.wait(1000)
    if name:
        field = modal.locator("input[type=text]").last
        a.click(field)
        page.keyboard.type(name, delay=25 * 1.6)
        a.wait(600)


def import_xml(page, cfg):
    a, _ = _open_import(page, cfg, "XML / ZIP")
    _upload_zip(page, a, "XML", "Imported from XML")
    _finish(page, a, 5)


def import_mets(page, cfg):
    a, _ = _open_import(page, cfg, "METS")
    _upload_zip(page, a, "METS", "Imported from METS")
    _finish(page, a, 5)
