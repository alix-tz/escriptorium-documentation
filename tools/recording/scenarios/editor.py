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


# ---------- editing on the "Editor demo" fixture (restored off-camera before each run) ----------
def _fixture(page, cfg, drop_regions=None, skew_line=None):
    from ..fixtures import reset_editor_doc
    d, p = reset_editor_doc(cfg, drop_regions, skew_line)
    a = start(page, cfg, f"/document/{d}/part/{p}/edit/")
    page.wait_for_timeout(2000)
    return a


def _zoom(page, a, x=340, y=570, steps=3):
    a.move_to_xy(x, y)
    for _ in range(steps):
        page.mouse.wheel(0, -300)
        page.wait_for_timeout(300)
    a.wait(800)


def _tap(page, a, x, y):
    """A click that the canvas editor registers (it needs a short press)."""
    a.move_to_xy(x, y)
    page.mouse.down()
    a.wait(90)
    page.mouse.up()
    a.wait(500)


def _draw(page, a, points):
    a.move_to_xy(*points[0])
    page.mouse.down()
    for x, y in points[1:]:
        page.mouse.move(x, y, steps=int(25 * a.pace))
    page.mouse.up()
    a.wait(700)


def fix_baseline_by_redrawing(page, cfg):
    a = _fixture(page, cfg)
    _zoom(page, a)
    # the line "ends falling down..." sits at y=573 after zooming
    _tap(page, a, 330, 573)                    # select its baseline
    a.wait(800)
    page.keyboard.press("Delete")
    a.wait(1500)
    a.click(S.ADD_LINES)                       # line drawing tool
    a.wait(500)
    _draw(page, a, [(118, 573), (350, 572), (582, 572)])
    a.wait(1800)


def fix_transcription(page, cfg):
    a = _fixture(page, cfg)
    a.wait(800)
    a.click_xy(900, 553)                       # the line with the recognition mistake ("gokd cord")
    page.wait_for_selector("input.display-virtual-keyboard", state="visible")
    a.wait(1500)
    field = page.locator("input.display-virtual-keyboard").first
    field.press("Control+a")
    page.keyboard.type("of the crown and fixed with a gold cord and tassels, tied into a bow, the",
                       delay=30 * cfg.get("pace", 1.0))
    a.wait(1200)
    page.keyboard.press("Enter")
    a.wait(1500)
    a.click_xy(1247, 105)                      # close the line modal
    a.wait(1500)


def add_region(page, cfg):
    a = _fixture(page, cfg, drop_regions="fig")
    a.wait(800)
    a.click(S.VIEW_REGIONS)                    # regions mode
    a.wait(800)
    a.click(S.ADD_REGIONS)
    a.wait(500)
    _draw(page, a, [(298, 485), (398, 510)])   # opposite corners of the missing caption region
    a.wait(2000)


def draw_all_regions(page, cfg):
    a = _fixture(page, cfg, drop_regions="all")
    a.wait(800)
    a.click(S.VIEW_REGIONS)
    a.wait(800)
    a.click(S.ADD_REGIONS)
    a.wait(500)
    for corners in ([(274, 443), (415, 474)],
                    [(298, 485), (398, 510)],
                    [(166, 510), (527, 636)]):
        _draw(page, a, corners)
        a.wait(900)
        page.keyboard.press("Escape")           # finish this region before starting the next
        a.wait(700)
    a.wait(1500)


def check_line_order(page, cfg):
    a = _fixture(page, cfg)
    a.wait(800)
    a.click(S.LINE_NUMBERS)                    # show the reading order on the page
    a.wait(3000)


def fix_baseline(page, cfg):
    a = _fixture(page, cfg, skew_line=5)       # the baseline of "ends falling down..." ends too low
    _zoom(page, a)
    _tap(page, a, 330, 580)                    # select the baseline: its points show as handles
    a.wait(1200)
    _draw(page, a, [(582, 628), (582, 610)])   # selecting adds a 2nd toolbar row (+37 px): drag the end point back onto the text
    a.wait(2000)
