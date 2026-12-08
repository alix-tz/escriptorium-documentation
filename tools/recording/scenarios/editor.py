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
def _fixture(page, cfg, drop_regions=None, skew_line=None, drop_lines=(), manual_text=False, annotations=False):
    from ..fixtures import reset_editor_doc
    d, p = reset_editor_doc(cfg, drop_regions, skew_line, drop_lines, manual_text, annotations)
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
    a.press("Delete")
    a.wait(1500)
    a.click(S.ADD_LINES)                       # line drawing tool
    a.wait(500)
    a.click_xy(118, 573)                       # two clicks: start and end of the line
    a.click_xy(582, 573)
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
    a.press("Enter")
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
    a.click_xy(298, 485)                       # one corner...
    a.click_xy(398, 510)                       # ...and the opposite corner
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
        a.click_xy(*corners[0])                 # one corner...
        a.click_xy(*corners[1])                 # ...then the opposite one
        a.wait(900)
        a.press("Escape")                       # finish this region before starting the next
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


# ---------------- segment.md ----------------
def baseline_straight(page, cfg):
    a = _fixture(page, cfg, drop_lines=(5,))
    _zoom(page, a)
    a.click(S.ADD_LINES)
    a.wait(500)
    a.click_xy(118, 573)                       # click where the line starts...
    a.click_xy(582, 573)                       # ...and where it stops
    a.wait(2500)


def calculate_masks(page, cfg):
    """An empty page of an empty document: masks are not computed automatically until you ask for it."""
    a = _fixture(page, cfg, drop_regions="all", drop_lines=tuple(range(30)))
    a.wait(800)
    a.click(S.ADD_LINES)
    a.wait(500)
    for y in (521, 538, 554):                  # three baselines, two clicks each
        a.click_xy(172, y)
        a.click_xy(520, y)
        a.press("Escape")
    a.wait(800)
    a.click('button[aria-label="calculate masks"]')
    a.wait(2500)
    a.click(S.VIEW_MASKS)
    a.wait(2500)


def adding_point_baseline(page, cfg):
    a = _fixture(page, cfg)
    _zoom(page, a)
    _tap(page, a, 330, 573)                    # make the line active
    a.wait(1000)
    a.dblclick_xy(350, 610)                    # double-click on the line adds a point
    a.wait(1200)
    _draw(page, a, [(350, 610), (350, 602)])   # and the new point can be moved
    a.wait(1800)


def move_point_baseline(page, cfg):
    a = _fixture(page, cfg)
    _zoom(page, a)
    _tap(page, a, 330, 573)
    a.wait(1000)
    a.move_to_xy(116, 612)                     # on the left end of the baseline (the closest point)
    a.wait(900)
    page.mouse.down()
    a.wait(500)
    page.mouse.move(100, 590, steps=int(45 * a.pace))   # a slow, visible drag
    a.wait(700)
    page.mouse.up()
    a.wait(2200)


def delete_point_baseline(page, cfg):
    a = _fixture(page, cfg)
    _zoom(page, a)
    _tap(page, a, 330, 573)
    a.wait(800)
    a.dblclick_xy(350, 610)                    # add a point first
    a.wait(1200)
    _tap(page, a, 350, 610)                    # click it to activate it
    a.wait(1000)
    a.press("Control+Delete")              # delete the point, not the line
    a.wait(2000)


def scissors(page, cfg):
    a = _fixture(page, cfg)
    _zoom(page, a)
    a.click("label:has(svg path[d*='M']) >> nth=0") if False else None
    a.press("c")                           # scissors tool (C)
    a.wait(1200)
    _draw(page, a, [(345, 560), (365, 586)])   # a rectangle through the line to cut it
    a.wait(2500)


def segmentation_panel(page, cfg):
    a = _fixture(page, cfg)
    a.wait(800)
    for sel in (S.VIEW_LINES, S.VIEW_MASKS, S.VIEW_REGIONS, S.LINE_NUMBERS, S.AUTO_ORDER, S.ADD_LINES):
        a.move_to(page.locator(sel).first)
        a.wait(1500)                           # tooltips show the name and shortcut of each tool
    a.wait(800)


def resizing_text_region(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    a.click(S.VIEW_REGIONS)
    a.wait(800)
    _tap(page, a, 350, 520)                    # select the paragraph region
    a.wait(1200)
    # press INSIDE the polygon, close to a corner: the closest point is the one that moves
    # (the selection toolbar row shifts the page by 37 px; the bottom-right corner is then at (523, 669))
    _draw(page, a, [(500, 650), (535, 690)])
    a.wait(2000)


# ---------------- transcribe.md ----------------
LAYER_SELECT = "select:has(option:text-is('manual'))"


def transcription_version(page, cfg):
    from ..widgets import choose
    a = _fixture(page, cfg)
    a.wait(800)
    sel = page.locator(LAYER_SELECT).first
    choose(page, a, sel, "manual")             # an empty layer
    a.wait(1200)
    choose(page, a, sel, "pp-ocr medium")
    a.wait(1200)


def delete_version(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    a.click(page.get_by_role("button", name="Manage Transcriptions"))
    a.wait(1000)
    row = page.get_by_text("manual", exact=True).locator("visible=true").last
    a.move_to(row)                             # hovering a row shows its edit / delete icons
    a.wait(800)
    a.click(page.get_by_role("button", name="Delete transcription").last)
    a.wait(1500)
    confirm = page.get_by_role("button", name="Delete", exact=True)
    if confirm.count():
        a.click(confirm.last)
    a.wait(2000)


def by_hand(page, cfg):
    from ..widgets import choose
    a = _fixture(page, cfg)
    a.wait(600)
    choose(page, a, page.locator(LAYER_SELECT).first, "manual")   # work in an empty layer
    a.wait(1000)
    a.click_xy(900, 521)                        # first empty line
    page.wait_for_selector("input.display-virtual-keyboard", state="visible")
    a.wait(1000)
    page.keyboard.type("The front and side hair cropped, and combed into small curls; the hind",
                       delay=30 * cfg.get("pace", 1.0))
    a.wait(800)
    a.press("Enter")                            # next line
    a.wait(600)
    page.keyboard.type("hair turned up plain. Bonnet of purple striped velvet;",
                       delay=30 * cfg.get("pace", 1.0))
    a.wait(1000)
    a.press("Enter")
    a.wait(1000)


def toggle_history(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    a.click_xy(900, 553)
    page.wait_for_selector("input.display-virtual-keyboard", state="visible")
    a.wait(1000)
    a.click(page.get_by_text("Transcription history"))
    a.wait(2500)


def transcription_comparison(page, cfg):
    a = _fixture(page, cfg, manual_text=True)
    a.wait(600)
    a.click_xy(900, 553)
    page.wait_for_selector("input.display-virtual-keyboard", state="visible")
    a.wait(1000)
    a.click(page.get_by_text("Transcription comparison"))
    a.wait(1000)
    a.click(".escr-compare-dropdown")           # a custom dropdown (its menu is recorded as is)
    a.wait(800)
    a.click(page.locator(".v-popper__popper").get_by_text("manual", exact=True).locator("visible=true").first)
    a.wait(3000)


# ---------------- ontology (segment.md) ----------------
def _open_ontology(page, a):
    a.click(page.get_by_role("button", name="Manage Ontology"))
    page.wait_for_selector(".escr-edit-ontology", state="visible")
    a.wait(1200)


def _scroll_modal(page, a, steps, dy=180):
    a.move_to_xy(640, 400)
    for _ in range(steps):
        page.mouse.wheel(0, dy)
        a.wait(350)


def default_text_regions(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _open_ontology(page, a)
    _scroll_modal(page, a, 6)                   # the default region types (can be switched on and off)
    a.wait(1500)


def create_text_regions_ontology(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _open_ontology(page, a)
    _scroll_modal(page, a, 12, 400)             # down to "Custom Region Types"
    a.click(page.get_by_role("button", name="Add New"))
    a.wait(1200)
    inp = page.locator(".escr-edit-ontology input[type=text]").last
    a.click(inp)
    page.keyboard.type("Poem", delay=60 * cfg.get("pace", 1.0))
    a.wait(1200)
    a.click(page.locator(".escr-edit-ontology").get_by_role("button", name="Save"))
    a.wait(2500)


def labeling_text_regions(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    a.click(S.VIEW_REGIONS)
    a.wait(800)
    _tap(page, a, 350, 520)                     # select the paragraph region
    a.wait(1000)
    a.click_xy(316, 190)                        # "set type" menu (the numbers are keyboard shortcuts)
    a.wait(1500)
    a.click(page.get_by_text("MainZone (5)", exact=True))
    a.wait(1000)
    a.click_xy(186, 190)                        # toggle region labels to see the type on the page
    a.wait(2500)


def line_order(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    a.click(page.get_by_role("button", name="Change Panel").last)       # right panel: switch to Text / Line Ordering
    a.click(page.get_by_text("Text / Line Ordering", exact=True))
    a.wait(1500)
    a.click(S.LINE_NUMBERS)                                             # show the order on the page too
    a.wait(800)
    a.click_xy(988, 153)                                                # toggle sorting mode
    a.wait(1200)
    rows = page.locator(".sortmode > *")
    src, dst = rows.nth(5).bounding_box(), rows.nth(4).bounding_box()   # drag line 6 above line 5
    x, y0, y1 = src["x"] + 120, src["y"] + src["height"] / 2, dst["y"] + 4
    a.move_to_xy(x, y0)
    page.mouse.down()
    page.mouse.move(x, y0 - 8, steps=4)         # the browser starts a drag after a few pixels
    a.wait(250)
    page.mouse.move(x, y1, steps=int(30 * a.pace))
    a.wait(500)                                 # hover the drop position
    page.mouse.up()
    a.wait(2200)


def bounding_boxes_drawing(page, cfg):
    draw_all_regions(page, cfg)


# ---------------- annotate.md ----------------
def _annotation_panel(page, a):
    a.click(page.get_by_role("button", name="Change Panel").last)
    a.click(page.get_by_text("Image Annotation", exact=True))
    a.wait(1500)


def create_image_annotation(page, cfg):
    from ..widgets import choose
    a = _fixture(page, cfg)
    a.wait(600)
    _open_ontology(page, a)
    a.click(page.locator(".escr-edit-ontology").get_by_text("Image Annotations", exact=True))
    a.wait(1000)
    a.click(page.get_by_role("button", name="Add New"))
    a.wait(1000)
    modal = page.locator(".escr-edit-ontology")
    texts = modal.locator("input[type=text]")
    n = texts.count()
    for field, value in ((texts.nth(n - 3), "Fingerprints"), (texts.nth(n - 2), "Fgp"), (texts.nth(n - 1), "Image")):
        a.click(field)
        page.keyboard.type(value, delay=60 * cfg.get("pace", 1.0))
        a.wait(400)
    choose(page, a, modal.locator("select").last, "Rectangle")
    a.wait(600)
    a.click(modal.get_by_role("button", name="Save"))
    a.wait(2500)


def delete_image_annotation(page, cfg):
    a = _fixture(page, cfg, annotations="cats")
    a.wait(600)
    _open_ontology(page, a)
    a.click(page.locator(".escr-edit-ontology").get_by_text("Image Annotations", exact=True))
    a.wait(1200)
    a.click_xy(1148, 277)                       # the x at the end of the "Fingerprints" row
    a.wait(1200)
    a.click(page.locator(".escr-edit-ontology").get_by_role("button", name="Save"))
    a.wait(2500)


def use_image_annotation(page, cfg):
    a = _fixture(page, cfg, annotations="cats")
    a.wait(600)
    _annotation_panel(page, a)
    a.click(page.get_by_text("Fgp", exact=True))          # choose the category
    a.wait(800)
    _draw(page, a, [(905, 520), (1010, 550)])             # rectangles are drawn by sliding from corner to corner
    a.wait(1000)
    a.click(page.get_by_placeholder("Add a comment..."))
    page.keyboard.type("Caption of the figure", delay=40 * cfg.get("pace", 1.0))
    a.wait(600)
    a.click(page.get_by_role("button", name="Ok", exact=True))
    a.wait(2200)


def use_image_annotation_polygon(page, cfg):
    a = _fixture(page, cfg, annotations="cats")
    a.wait(600)
    _annotation_panel(page, a)
    a.click(page.get_by_text("Stp", exact=True))
    a.wait(800)
    pts = [(895, 520), (955, 512), (1015, 522), (1010, 548), (950, 552), (898, 546)]
    for p1, p2 in zip(pts, pts[1:] + pts[:1]):            # one press-and-slide per side of the polygon
        _draw(page, a, [p1, p2])
    a.wait(2500)


def remove_image_annotation(page, cfg):
    a = _fixture(page, cfg, annotations="annotated")
    a.wait(600)
    _annotation_panel(page, a)
    a.click_xy(955, 532)                                  # select the existing annotation
    a.wait(1500)
    box = page.get_by_placeholder("Add a comment...").locator("xpath=ancestor::*[.//button][1]")
    a.click(box.locator("button").first)                  # the trash-can icon of the annotation's comment box
    a.wait(2200)


def _text_panel(page, a):
    a.click(page.get_by_role("button", name="Change Panel").last)
    a.click(page.get_by_text("Text / Line Ordering", exact=True))
    a.wait(1500)


def use_text_annotation(page, cfg):
    a = _fixture(page, cfg, annotations="cats")
    a.wait(600)
    _text_panel(page, a)
    a.click(page.get_by_text("Nam", exact=True))          # choose the category
    a.wait(800)
    _draw(page, a, [(743, 318), (860, 318)])              # select a portion of text
    a.wait(1200)
    ok = page.get_by_role("button", name="Ok", exact=True)
    if ok.count():
        a.click(ok.first)
    a.wait(2200)


def remove_text_annotation(page, cfg):
    a = _fixture(page, cfg, annotations="cats")
    a.wait(600)
    _text_panel(page, a)
    a.click(page.get_by_text("Nam", exact=True))
    a.wait(500)
    _draw(page, a, [(743, 318), (860, 318)])              # first create an annotation...
    a.wait(800)
    a.click(page.get_by_role("button", name="Ok", exact=True).first)
    a.wait(1500)
    a.click_xy(800, 318)                                  # ...then click it to remove it
    a.wait(1500)
    a.click_xy(754, 380)                                  # the trash-can icon
    a.wait(2200)


# ---------------- virtual_keyboard.md ----------------
def _keyboard_on(page, a):
    _text_panel(page, a)
    a.click_xy(1217, 153)                                  # the keyboard button of the panel
    a.wait(800)
    a.click_xy(900, 288)                                   # click in a line: the keyboard appears
    a.wait(1500)


def keyboard_toggle(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _keyboard_on(page, a)
    a.wait(1500)


def _keyboard_manager(page, a):
    _keyboard_on(page, a)
    a.click(page.get_by_text("Manage keyboards"))
    a.wait(1200)


def keyboard_create(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _keyboard_manager(page, a)
    a.click(page.get_by_text("Create a new keyboard"))
    a.wait(1200)
    a.click(page.get_by_role("button", name="Edit").last)
    a.wait(1200)
    a.click_xy(370, 269)                                   # keyboard name
    page.keyboard.press("End")
    page.keyboard.press("Shift+Home")
    page.keyboard.type("Ligatures", delay=60 * cfg.get("pace", 1.0))
    a.click(page.get_by_role("button", name="Save"))
    a.wait(800)
    for xy, value in (((311, 387), "2"), ((471, 387), "4")):     # rows and columns
        a.click_xy(*xy)
        page.keyboard.press("End")
        page.keyboard.press("Backspace")
        page.keyboard.type(value, delay=80 * cfg.get("pace", 1.0))
        a.wait(500)
    a.wait(800)
    a.click_xy(258, 330)                                   # first key
    a.wait(1200)
    page.screenshot(path="tools/recording/.cache/probe/k5.png")
    a.wait(500)


def keyboard_import(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _keyboard_manager(page, a)
    a.click(page.get_by_role("button", name="Import a keyboard"))
    a.wait(1000)
    with page.expect_file_chooser() as fc:
        a.click_xy(408, 302)                               # "Choose a file..."
    fc.value.set_files("tools/recording/.cache/assets/medieval_keyboard.json")
    a.wait(1000)
    a.click_xy(872, 302)                                   # Import
    a.wait(1200)
    a.click(page.get_by_role("button", name="Go back to keyboards"))
    a.wait(2000)


# ---------------- Text panel editing (transcribe.md) ----------------
def by_hand_text_panel(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _text_panel(page, a)
    from ..widgets import choose
    choose(page, a, page.locator("select").filter(has=page.locator("option", has_text="manual")).last, "manual")
    a.wait(1200)
    a.click_xy(900, 194)                                   # first (empty) line
    a.wait(800)
    page.keyboard.type("MORNING DRESS.", delay=40 * cfg.get("pace", 1.0))
    a.press("Enter")
    a.wait(500)
    page.keyboard.type("FIG. CCXLIII.", delay=40 * cfg.get("pace", 1.0))
    a.wait(800)
    a.click_xy(500, 300)                                   # click outside: the edits are saved
    a.wait(1800)


def correct_text_panel(page, cfg):
    a = _fixture(page, cfg)
    a.wait(600)
    _text_panel(page, a)
    a.dblclick_xy(975, 311)                                # the word with the recognition mistake ("gokd")
    a.wait(600)
    page.keyboard.type("gold", delay=90 * cfg.get("pace", 1.0))
    a.wait(800)
    a.click_xy(500, 300)
    a.wait(1800)


def copy_layer(page, cfg):
    """Copy a transcription layer (this page only) under a new name."""
    import shlex
    import subprocess
    a = _fixture(page, cfg)
    a.wait(600)
    _text_panel(page, a)
    a.click(page.get_by_role("button", name="Copy layer"))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(800)
    a.click(page.locator(S.MODAL).locator("input").last)
    page.keyboard.type("pp-ocr medium (corrected)", delay=60 * cfg.get("pace", 1.0))
    a.wait(800)
    a.click(page.locator(S.MODAL).get_by_role("button", name="Copy", exact=True))
    a.wait(2500)
    code = ("from core.models import Transcription\n"
            "Transcription.objects.filter(name='pp-ocr medium (corrected)').delete()\n")
    subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True)


# ---------------- custom fonts (transcribe.md) ----------------
def _reset_doc_font(cfg):
    import shlex
    import subprocess
    code = ("from core.models import Document\n"
            "Document.objects.filter(name='Editor demo').update(transcription_font=None)\n")
    subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True)


def choose_document_font(page, cfg):
    """A user picks the font Junicode (uploaded by an administrator) for a document, then sees it in the editor."""
    from ..fixtures import reset_editor_doc
    from ..widgets import choose
    d, p = reset_editor_doc(cfg)
    a = start(page, cfg, f"/document/{d}/")
    a.wait(1200)
    a.click_xy(690, 84)                                   # the "⋮" menu of the document card
    a.click_xy(590, 140)                                  # Edit
    page.wait_for_selector("text=Transcription Font")
    a.wait(800)
    sel = page.locator("select").filter(has=page.locator("option", has_text="Junicode")).first
    sel.scroll_into_view_if_needed()
    a.wait(500)
    choose(page, a, sel, "Junicode")
    a.wait(800)
    a.click(page.get_by_role("button", name="Save"))
    a.wait(1500)
    page.goto(f"{cfg['base_url']}/document/{d}/part/{p}/edit/")
    page.wait_for_timeout(2500)
    _text_panel(page, a)
    a.wait(2500)
    _reset_doc_font(cfg)


choose_document_font.prepare = _reset_doc_font
