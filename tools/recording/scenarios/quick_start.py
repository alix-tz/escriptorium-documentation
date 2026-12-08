import time

from .. import selectors as S
from ..human import Actor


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
