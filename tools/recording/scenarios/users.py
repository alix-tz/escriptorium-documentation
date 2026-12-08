"""users.md: login/logout, profile settings, invitations."""
from ..human import Actor
from ..session import start
from .quick_start import login as _login


def _profile_menu(page, a, item):
    a.click(page.get_by_text("Profile", exact=True).locator("visible=true").first)
    a.wait(700)
    a.click(page.get_by_text(item, exact=True))


def login_logout(page, cfg):
    _login(page, cfg)                                    # keeps its own start marker: the login is part of the GIF
    a = Actor(page, cfg)
    a.wait(1200)
    _profile_menu(page, a, "Logout")
    page.wait_for_load_state("networkidle")
    a.wait(2000)


login_logout.anonymous = True


def review_edit_profile(page, cfg):
    a = start(page, cfg, "/projects/")
    a.wait(800)
    _profile_menu(page, a, "Profile Settings")
    page.wait_for_selector("text=Profile Settings")
    a.wait(1500)
    for tab in ("API key", "Files", "Invitations", "Information"):
        a.click(page.get_by_text(tab, exact=True))
        a.wait(1300)


def invite(page, cfg):
    a = start(page, cfg, "/projects/")
    a.wait(800)
    _profile_menu(page, a, "Invite Users")
    page.wait_for_selector("text=Recipient's information")
    a.wait(1000)
    for placeholder, text in (("Recipient email", "new.colleague@example.org"),
                              ("Recipient first name", "Camille"), ("Recipient last name", "Durand")):
        a.click(page.get_by_placeholder(placeholder))
        page.keyboard.type(text, delay=60 * cfg.get("pace", 1.0))
        a.wait(400)
    a.click(page.get_by_role("button", name="Send"))
    a.wait(2500)
