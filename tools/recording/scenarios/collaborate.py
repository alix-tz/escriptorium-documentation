"""collaborate.md: sharing projects, documents and models with another user (docs-colleague)."""
from ..fixtures import reset_tags_project
from ..widgets import choose
from ..session import ensure_team, reset_sharing, start

COLLEAGUE = "docs-colleague"


def _type_user(page, a, cfg, field):
    a.click(field)
    page.keyboard.type(COLLEAGUE, delay=70 * cfg.get("pace", 1.0))
    a.wait(800)


def _prepare_share_project(cfg):
    reset_sharing(cfg)
    ensure_team(cfg)
    cfg["_slug"], _ = reset_tags_project(cfg, True)


def share_project(page, cfg):
    a = start(page, cfg, f"/project/{cfg['_slug']}/documents/")
    a.wait(1000)
    a.click_xy(1226, 36)                                  # "Share this project"
    a.wait(1000)
    a.click(page.get_by_text(COLLEAGUE, exact=True).locator("visible=true").first)   # tick the box of the team member
    a.wait(800)
    a.click(page.get_by_role("button", name="Share"))
    a.wait(2500)


share_project.prepare = _prepare_share_project


def _prepare_share_document(cfg):
    reset_sharing(cfg)
    ensure_team(cfg)


def share_document(page, cfg):
    a = start(page, cfg, "/document/1/")
    a.wait(1500)
    a.click(page.get_by_text("Groups &", exact=False).first)
    a.wait(1000)
    a.click(page.get_by_role("button", name="Add Group or User"))
    a.wait(1200)
    a.click(page.get_by_placeholder("Enter username of registered user"))
    page.keyboard.type(COLLEAGUE, delay=70 * cfg.get("pace", 1.0))
    a.wait(1500)
    a.click(page.get_by_text(COLLEAGUE, exact=True).locator("visible=true").last)   # pick the suggestion
    a.wait(800)
    a.click(page.get_by_role("button", name="Submit"))
    a.wait(2500)


share_document.prepare = _prepare_share_document


def _prepare_share_model(cfg):
    reset_sharing(cfg)
    ensure_team(cfg)


def share_model(page, cfg):
    a = start(page, cfg, "/models/")
    a.wait(1500)
    label = page.get_by_text("PP-OCRv6 medium").locator("visible=true").first
    a.click(label.locator("xpath=ancestor::tr[1]//a[contains(@href, '/rights/')]"))   # share icon
    page.wait_for_selector("text=shares")
    a.wait(1200)
    a.click_xy(703, 188)                                  # the "Choose a user" dropdown
    a.wait(1000)
    a.click(page.get_by_text(COLLEAGUE, exact=True).locator("visible=true").first)
    a.wait(800)
    a.click_xy(1175, 188)                                 # the "+" button
    a.wait(2500)


share_model.prepare = _prepare_share_model


TEAM_NAME = "Reading group"


def _prepare_create_team(cfg):
    import shlex
    import subprocess
    code = ("from django.contrib.auth.models import Group\n"
            f"Group.objects.filter(name={TEAM_NAME!r}).delete()\n")
    subprocess.run(shlex.split(cfg["shell_cmd"]) + [code], check=True, capture_output=True)


def create_team(page, cfg):
    a = start(page, cfg, "/profile/teams/")
    a.wait(1200)
    a.click(page.get_by_placeholder("Name"))
    page.keyboard.type(TEAM_NAME, delay=70 * cfg.get("pace", 1.0))
    a.wait(600)
    a.click(page.get_by_role("button", name="Create"))
    a.wait(2000)
    a.click(page.get_by_text(f"{TEAM_NAME} (owner)"))
    a.wait(1500)
    a.click_xy(313, 210)                                   # the "Email or username" field
    page.keyboard.type("docs-coll", delay=70 * cfg.get("pace", 1.0))
    a.wait(1200)
    a.click(page.get_by_text("docs-colleague", exact=True).locator("visible=true").last)
    a.wait(800)
    a.click(page.get_by_role("button", name="Send invitation"))
    a.wait(2500)


create_team.prepare = _prepare_create_team
