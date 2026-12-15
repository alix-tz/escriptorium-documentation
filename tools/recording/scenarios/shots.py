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


def _ontology_dialog(page, cfg, annotations=False):
    from ..fixtures import reset_editor_doc
    d, p = reset_editor_doc(cfg, annotations="annotated" if annotations else False)
    a = start(page, cfg, f"/document/{d}/part/{p}/edit/")
    page.wait_for_timeout(2500)
    a.click(page.get_by_role("button", name="Manage Ontology"))
    page.wait_for_selector(".escr-edit-ontology", state="visible")
    a.wait(1500)
    return a


def ontology_tab(page, cfg):
    """The Manage Ontology dialog of the editor: region and line types."""
    _ontology_dialog(page, cfg)
    page.mouse.move(1270, 710)


def ontology_annotations(page, cfg):
    """The same dialog, scrolled to the annotation categories."""
    a = _ontology_dialog(page, cfg, annotations=True)
    a.click(page.locator(".escr-edit-ontology").get_by_text("Image Annotations", exact=True))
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


def _prepare_signup(cfg):
    """Off-camera: a fresh invitation whose token the scenario opens."""
    import shlex
    import subprocess
    code = ("from users.models import Invitation, User\n"
            "u = User.objects.get(username='docs-demo')\n"
            "Invitation.objects.filter(recipient_email='camille@example.org').delete()\n"
            "i = Invitation.objects.create(sender=u, recipient_email='camille@example.org',"
            " recipient_first_name='Camille', recipient_last_name='Durand')\n"
            "print('TOKEN', i.token)\n")
    out = subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True, text=True).stdout
    cfg["_invite_token"] = out.split("TOKEN")[-1].strip()


def signup_form(page, cfg):
    _shot(page, cfg, f"/accept/{cfg['_invite_token']}/", None, wait=2000)


signup_form.anonymous = True
signup_form.prepare = _prepare_signup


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


def _editor(page, cfg):
    from ..fixtures import reset_editor_doc
    d, p = reset_editor_doc(cfg)
    a = start(page, cfg, f"/document/{d}/part/{p}/edit/")
    page.wait_for_timeout(2500)
    return a


def text_regions(page, cfg):
    """Segmentation panel with several typed text regions."""
    a = _editor(page, cfg)
    page.mouse.move(1270, 710)
    a.wait(500)


def baseline_mask(page, cfg):
    """Zoom on one line: baseline and mask."""
    a = _editor(page, cfg)
    a.move_to_xy(340, 570)
    for _ in range(5):
        page.mouse.wheel(0, -300)
        page.wait_for_timeout(300)
    a.wait(800)
    page.mouse.move(1270, 710)


def text_panel_shot(page, cfg):
    from .editor import _text_panel
    a = _editor(page, cfg)
    _text_panel(page, a)
    page.mouse.move(1270, 710)


def transcription_panel_shot(page, cfg):
    a = _editor(page, cfg)
    a.click(page.get_by_role("button", name="Change Panel").last)
    a.click(page.get_by_text("Transcription", exact=True).locator("visible=true").first)
    a.wait(1500)
    page.mouse.move(1270, 710)


def panels_menu(page, cfg):
    """The "Change Panel" menu listing the editor panels."""
    a = _editor(page, cfg)
    a.click(page.get_by_role("button", name="Change Panel").last)
    a.wait(800)
    page.mouse.move(1270, 710)


# ---------------- tasks, models, search entry points ----------------
def _prepare_clean_reports(cfg):
    """Off-camera: forget the crashed/cancelled reports left by earlier experiments."""
    import shlex
    import subprocess
    code = ("from reporting.models import TaskReport\n"
            "TaskReport.objects.exclude(workflow_state=3).delete()\n")
    subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True)


def task_reports(page, cfg):
    _shot(page, cfg, "/quotas/", "text=Task report")


def task_report_details(page, cfg):
    a = _shot(page, cfg, "/quotas/", "text=Task report")
    a.click(page.get_by_text("Details", exact=True).first)
    a.wait(1800)
    page.mouse.move(1270, 710)


def task_monitoring(page, cfg):
    _shot(page, cfg, "/documents/tasks/", "text=Task Monitoring")


task_reports.prepare = _prepare_clean_reports
task_report_details.prepare = _prepare_clean_reports


def models_list(page, cfg):
    _shot(page, cfg, "/models/", "text=Models")


def train_button(page, cfg):
    """Images selection bar, with the Train Model action."""
    a = start(page, cfg, "/document/1/images/")
    a.wait(1500)
    page.mouse.click(175, 240)
    a.wait(1000)
    page.mouse.move(1270, 710)


def document_description(page, cfg):
    a = start(page, cfg, "/document/1/")
    a.wait(1500)
    a.click_xy(690, 84)
    a.click_xy(590, 140)
    a.wait(1200)
    page.mouse.move(1270, 710)


def search_homepage(page, cfg):
    """Search entry of the sidebar, menu open."""
    a = start(page, cfg, "/projects/")
    a.wait(1000)
    a.click(page.get_by_text("Search", exact=True).locator("visible=true").first)
    a.wait(800)
    page.mouse.move(1270, 710)


def search_document(page, cfg):
    a = start(page, cfg, "/document/1/")
    a.wait(1000)
    a.click(page.get_by_text("Search Document"))
    a.wait(1000)
    page.mouse.move(1270, 710)


def overview_panel(page, cfg):
    a = _editor(page, cfg)
    a.click(page.get_by_role("button", name="Change Panel").last)
    a.click(page.get_by_text("Overview", exact=True).locator("visible=true").first)
    a.wait(2000)
    page.mouse.move(1270, 710)


def annotation_panel_shot(page, cfg):
    from ..fixtures import reset_editor_doc
    d, p = reset_editor_doc(cfg)
    a = start(page, cfg, f"/document/{d}/part/{p}/edit/")
    page.wait_for_timeout(2500)
    a.click(page.get_by_role("button", name="Change Panel").last)
    a.click(page.get_by_text("Image Annotation", exact=True).locator("visible=true").first)
    a.wait(2000)
    page.mouse.move(1270, 710)


def my_exports(page, cfg):
    _shot(page, cfg, "/downloads/", "text=My Exports")
