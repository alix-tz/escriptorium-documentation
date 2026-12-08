"""Export GIFs. `export_download` also saves the real PageXML+images ZIP used by the XML/METS import GIFs."""
import time
from pathlib import Path

from .. import selectors as S
from ..assets import export_zip
from ..session import delete_downloads, start, wait_tasks_done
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


_POPUP_JS = """([el, labels]) => {
  const r = el.getBoundingClientRect();
  const box = document.createElement('div');
  box.id = '__fake_select';
  box.style.cssText = `position:fixed;z-index:2147483646;left:${r.left}px;top:${r.bottom + 2}px;width:${r.width}px;
    background:#fff;border:1px solid #888;border-radius:4px;box-shadow:0 4px 14px rgba(0,0,0,.25);
    font:${getComputedStyle(el).font};color:#222;padding:2px 0`;
  labels.forEach((t, i) => {
    const o = document.createElement('div');
    o.textContent = t; o.dataset.i = i;
    o.style.cssText = 'padding:5px 10px;cursor:default';
    box.appendChild(o);
  });
  document.body.appendChild(box);
}"""


def _choose(page, a, select, label):
    """Native <select> popups are not captured by the screen recorder, so we draw an equivalent list of
    options under the field, move the pointer to the wanted one, then apply the value."""
    labels = [t.strip() for t in select.locator("option").all_inner_texts()]
    a.click(select)                                    # pointer on the field, as for a real click
    page.keyboard.press("Escape")                      # close the (invisible) native popup
    page.evaluate(_POPUP_JS, [select.element_handle(), labels])
    a.wait(500)
    target = page.locator(f"#__fake_select div[data-i='{labels.index(label)}']")
    a.move_to(target)
    target.evaluate("e => e.style.background = '#cfe3ff'")
    a.wait(500)
    page.evaluate("() => document.getElementById('__fake_select').remove()")
    select.select_option(label=label)
    a.wait(800)


def export_select_partdocuments(page, cfg):
    a = start(page, cfg, "/document/1/images/")
    a.wait(300)
    _select_cards(page, a, ["Page 1 -", "Page 2 -"])
    _bar_action(page, a, "Export")
    a.wait(1500)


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
