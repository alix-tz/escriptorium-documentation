import time

from .. import selectors as S
from ..human import Actor
from ..session import start


def login(page, cfg):
    a = Actor(page, cfg)
    page.goto(cfg["base_url"] + "/")
    page.evaluate("""() => localStorage.setItem('escriptorium.userProfile',
        JSON.stringify({settings: {'cookie-consent': true}}))""")
    page.reload()
    page.wait_for_load_state("networkidle")
    cfg["_ready"] = time.monotonic()
    a.wait(1500)
    a.click("a[href='/login/']")
    a.type(S.LOGIN_USER, cfg["username"])
    a.type(S.LOGIN_PASSWORD, cfg["password"])
    a.click(S.LOGIN_SUBMIT)
    page.wait_for_load_state("networkidle")
    if "/login" in page.url:
        raise RuntimeError("login failed: check ESCRIPTORIUM_USER / ESCRIPTORIUM_PASSWORD")
    a.wait(2000)


login.anonymous = True  # start logged out


# ---- first steps: project -> document -> images (a throw-away "My first ..." project) ----
FIRST_PROJECT = "My first project"
FIRST_DOC = "My first document"


def create_project(page, cfg):
    from ..session import delete_project
    delete_project(page, cfg, FIRST_PROJECT)
    a = start(page, cfg, "/projects/")
    a.wait(500)
    a.click(page.get_by_role("button", name="Create New"))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(500)
    a.click(page.locator(S.MODAL).get_by_placeholder("Enter project name"))
    page.keyboard.type(FIRST_PROJECT, delay=40 * cfg.get("pace", 1.0))
    a.wait(800)
    a.click(page.locator(S.MODAL).get_by_role("button", name="Create", exact=True))
    page.wait_for_url("**/project/**")
    a.wait(2000)


def create_document(page, cfg):
    from ..session import delete_document_named
    from ..widgets import choose
    delete_document_named(page, cfg, FIRST_DOC)
    a = start(page, cfg, "/projects/")
    a.wait(300)
    a.click(page.get_by_text(FIRST_PROJECT, exact=True).locator("visible=true").first)
    page.wait_for_url("**/project/**")
    a.wait(800)
    a.click(page.get_by_role("button", name="Create New"))
    page.wait_for_selector(S.MODAL, state="visible")
    a.wait(500)
    modal = page.locator(S.MODAL)
    a.click(modal.get_by_placeholder("Name"))
    page.keyboard.type(FIRST_DOC, delay=40 * cfg.get("pace", 1.0))
    selects = modal.locator("select")
    choose(page, a, selects.nth(0), "Latin")
    choose(page, a, selects.nth(1), "Left to right")
    choose(page, a, selects.nth(2), "Baseline")
    a.wait(500)
    a.click(modal.get_by_role("button", name="Create", exact=True))
    page.wait_for_url("**/document/**")
    a.wait(2000)


def import_images(page, cfg):
    """Open the document created in the previous step and import the five demo images."""
    from ..assets import demo_images
    from .imports import _loaded_cards, _open_import
    a, _ = _open_import(page, cfg, "Images", dashboard=True, name=FIRST_DOC)
    btn = page.get_by_role("button", name="Choose files")
    a.move_to(btn)
    with page.expect_file_chooser() as fc:
        page.mouse.down(); a.wait(90); page.mouse.up()
    fc.value.set_files(demo_images(5))
    a.wait(1500)
    up = page.locator(S.MODAL).get_by_role("button", name="Upload", exact=True)
    if up.count() and up.first.is_visible():
        a.click(up.first)
    a.wait(2500)
    a.click(page.get_by_role("button", name="View All").last)
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline and _loaded_cards(page) < 5:
        page.wait_for_timeout(500)
    a.wait(2500)
