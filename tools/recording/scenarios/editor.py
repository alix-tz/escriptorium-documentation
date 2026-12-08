"""Editor GIFs (segmentation panel + transcription panel) on the 'Demo poem' document."""
from .. import selectors as S
from ..session import start

PART = "/document/1/part/3/edit/"      # a text page with lines and regions


def _open(page, cfg, part=PART):
    a = start(page, cfg, part)
    page.wait_for_timeout(1500)
    return a


def view_segmentation_results(page, cfg):
    a = _open(page, cfg)
    a.wait(800)
    a.click(S.VIEW_MASKS)
    a.wait(1500)
    a.click(S.VIEW_REGIONS)
    a.wait(1500)
    a.click(S.VIEW_LINES)
    a.wait(800)
    a.click(S.LINE_NUMBERS)
    a.wait(1800)
