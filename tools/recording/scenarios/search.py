"""search.md: full-text search (needs Elasticsearch; the index is rebuilt off-camera before each scenario)."""
from ..session import reindex_search, start
from ..widgets import choose


def _search_page(page, cfg):
    reindex_search(cfg)
    a = start(page, cfg, "/projects/")
    a.wait(1000)
    a.click(page.get_by_text("Search", exact=True).locator("visible=true").first)   # sidebar entry
    a.click(page.get_by_text("Search", exact=True).locator("visible=true").last)   # menu: Search / Find and Replace
    page.wait_for_selector("text=Search text in projects")
    a.wait(1200)
    return a


def query_from_search_bar(page, cfg):
    a = _search_page(page, cfg)
    a.click(page.locator("input[type=text]").locator("visible=true").first)
    page.keyboard.type("gold", delay=90 * cfg.get("pace", 1.0))
    a.wait(600)
    a.click(page.locator("input[type=submit], button[type=submit], form button").locator("visible=true").last)
    page.wait_for_selector("text=Results")
    a.wait(3000)


def search_scope(page, cfg):
    a = _search_page(page, cfg)
    choose(page, a, page.locator("select#id_project"), "Poems demo")
    a.wait(400)
    a.click(page.locator("input[type=text]").locator("visible=true").first)
    page.keyboard.type("gold", delay=90 * cfg.get("pace", 1.0))
    a.wait(600)
    a.click(page.locator("input[type=submit], button[type=submit], form button").locator("visible=true").last)
    page.wait_for_selector("text=Results")
    a.wait(3000)

