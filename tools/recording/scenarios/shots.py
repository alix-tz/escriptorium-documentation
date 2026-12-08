"""Still screenshots (.png entries of the manifest): the scenario only has to leave the page in the right state."""
from ..session import reindex_search, start
from .predict import DOC


def _shot(page, cfg, path, ready=None, wait=1500):
    a = start(page, cfg, path)
    if ready:
        page.wait_for_selector(ready)
    a.wait(wait)
    page.mouse.move(1270, 710)                                # park the cursor out of the way
    return a


def ontology_tab(page, cfg):
    """The Ontology card of the document dashboard (region/line types in use)."""
    a = _shot(page, cfg, "/document/1/", "text=Document Statistics")
    page.get_by_text("Ontology", exact=True).first.scroll_into_view_if_needed()
    a.wait(600)
    page.mouse.move(1270, 710)


def ontology_annotations(page, cfg):
    """Image/text annotation categories in the Ontology Overview page."""
    from ..fixtures import reset_editor_doc
    d, _ = reset_editor_doc(cfg, annotations="annotated")
    a = _shot(page, cfg, f"/document/{d}/ontology-overview/", "text=Ontology Overview")
    a.click(page.get_by_text("Image Annotations", exact=True))
    a.wait(1500)
    page.mouse.move(1270, 710)


def ontology_overview(page, cfg):
    _shot(page, cfg, "/document/1/ontology-overview/", "text=Ontology Overview")


def search_results(page, cfg):
    reindex_search(cfg)
    a = start(page, cfg, "/search/")
    page.wait_for_selector("text=Search text in projects")
    page.locator("input[type=text]").locator("visible=true").first.fill("gold")
    page.keyboard.press("Enter")
    page.wait_for_selector("text=Results")
    a.wait(2500)
    page.mouse.move(1270, 710)


def signup_form(page, cfg):
    raise NotImplementedError


signup_form.anonymous = True


def segment_dialog(page, cfg):
    """The segmentation form as filled in the quick start."""
    from .. import selectors as S
    from .predict import _pick
    a = start(page, cfg, "/document/1/images/")
    a.wait(1500)
    page.mouse.click(175, 240)                               # select the first image
    page.get_by_role("button", name="Segment").first.click()
    page.wait_for_selector(S.MODAL, state="visible")
    _pick(page, a, "Select or search...", "Default")
    page.locator(S.MODAL).get_by_label("Lines").click()
    a.wait(800)
    page.mouse.move(1270, 710)
