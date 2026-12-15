"""tags.md: tags on the project dashboard (throw-away project "Tags demo")."""
from ..fixtures import reset_tags_project
from ..session import start

HEADER_TAGS = (1182, 36)


def _row(page, name):
    return page.locator("tr", has=page.get_by_text(name, exact=True))


def _start(page, cfg, with_tags):
    slug, _ = reset_tags_project(cfg, with_tags)
    a = start(page, cfg, f"/project/{slug}/documents/")
    a.wait(1500)
    return a


def _type_tag(page, a, cfg, text):
    a.click(page.get_by_placeholder("Type to add a tag").locator("visible=true").first)
    page.keyboard.type(text, delay=70 * cfg.get("pace", 1.0))
    a.wait(500)


def one_tag_to_one_doc(page, cfg):
    a = _start(page, cfg, False)
    a.click(_row(page, "Letters 1850").locator("button").first)
    a.wait(1000)
    _type_tag(page, a, cfg, "French")
    a.click_xy(640, 262)                                  # click outside of the field: the tag is created
    a.wait(1200)
    a.click(page.get_by_role("button", name="Save"))      # first save: the tag now exists...
    a.wait(1800)
    a.click(_row(page, "Letters 1850").locator("button").first)
    a.wait(800)
    a.click(page.get_by_text("Nothing selected"))         # ...and is offered in the select menu
    a.wait(800)
    a.click_xy(578, 411)                                  # the tag in the list
    a.wait(800)
    a.click_xy(640, 262)
    a.wait(600)
    a.click(page.get_by_role("button", name="Save"))
    a.wait(1200)
    page.reload()                                         # the list shows the new tag after a refresh
    page.wait_for_load_state("networkidle")
    a.wait(2200)


def one_tag_to_several_docs(page, cfg):
    a = _start(page, cfg, False)
    a.click(_row(page, "Receipts").locator("input[type=checkbox]"))
    a.click(_row(page, "Poems").locator("input[type=checkbox]"))
    a.click_xy(*HEADER_TAGS)
    a.wait(1000)
    _type_tag(page, a, cfg, "To review")
    a.click_xy(640, 270)
    a.wait(1500)
    a.wait(1800)
    close = page.locator("button.close[data-dismiss=modal]:visible")
    if close.count():
        a.click(close.last)
    a.wait(1000)
    page.reload()
    page.wait_for_load_state("networkidle")
    a.wait(2200)


def filter_by_tag(page, cfg):
    a = _start(page, cfg, True)
    a.click_xy(102, 114)                                  # French
    a.wait(1800)
    a.click_xy(102, 186)                                  # Gold: only documents with both tags remain
    a.wait(2000)
    a.click_xy(102, 114)
    a.wait(1800)


def change_tag_color_or_text(page, cfg):
    a = _start(page, cfg, True)
    a.click_xy(*HEADER_TAGS)
    a.wait(1000)
    a.click_xy(138, 420)                                  # rename "French"
    page.keyboard.press("Control+A")
    page.keyboard.type("Français", delay=70 * cfg.get("pace", 1.0))
    a.wait(600)
    a.click_xy(640, 290)
    a.wait(800)
    box = page.locator("input[id^=color-tag-]").first      # the native colour picker is not recorded: set the value directly
    a.move_to_xy(359, 419)
    box.evaluate("e => { e.value = '#457B9D'; e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); }")
    a.wait(2200)


def delete_a_tag(page, cfg):
    a = _start(page, cfg, True)
    a.click_xy(*HEADER_TAGS)
    a.wait(1000)
    a.click_xy(1172, 421)                                 # trash-can next to "Gold"
    a.wait(2200)
