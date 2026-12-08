"""Widgets whose native rendering is not captured by the screen recorder."""


_POPUP_JS = """([el, labels]) => {
  const r = el.getBoundingClientRect();
  const box = document.createElement('div');
  box.id = '__fake_select';
  box.style.cssText = `position:fixed;z-index:2147483646;left:${r.left}px;top:${r.bottom + 2}px;width:${r.width}px;
    background:#fff;border:1px solid #888;border-radius:4px;box-shadow:0 4px 14px rgba(0,0,0,.25);
    font:${getComputedStyle(el).font};color:#222;padding:2px 0`;
  labels.forEach((t, i) => {
    const o = document.createElement('div');
    o.textContent = t; o.dataset.i = i;
    o.style.cssText = 'padding:5px 10px;cursor:default';
    box.appendChild(o);
  });
  document.body.appendChild(box);
}"""


def choose(page, a, select, label):
    """Native <select> popups are not captured by the screen recorder, so we draw an equivalent list of
    options under the field, move the pointer to the wanted one, then apply the value."""
    labels = select.evaluate("e => [...e.options].map(o => o.textContent.trim())")
    a.click(select)                                    # pointer on the field, as for a real click
    page.keyboard.press("Escape")                      # close the (invisible) native popup
    page.evaluate(_POPUP_JS, [select.element_handle(), labels])
    a.wait(500)
    target = page.locator(f"#__fake_select div[data-i='{labels.index(label)}']")
    a.move_to(target)
    target.evaluate("e => e.style.background = '#cfe3ff'")
    a.wait(500)
    page.evaluate("() => document.getElementById('__fake_select').remove()")
    select.select_option(label=label)
    a.wait(800)


def export_select_partdocuments(page, cfg):
    a = start(page, cfg, "/document/1/images/")
    a.wait(300)
    _select_cards(page, a, ["Page 1 -", "Page 2 -"])
    _bar_action(page, a, "Export")
    a.wait(1500)
