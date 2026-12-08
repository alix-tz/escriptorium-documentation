"""Human-paced interaction helpers: glide the pointer, pause, type slowly.

All scenarios should use these instead of page.click/page.fill so recordings are readable.
Pacing is scaled by cfg["pace"] (1.0 = default, 2.0 = twice as slow).
"""


class Actor:
    def __init__(self, page, cfg):
        self.page, self.pace = page, cfg.get("pace", 1.0)
        self.x, self.y = cfg["viewport"]["width"] / 2, cfg["viewport"]["height"] / 2
        page.mouse.move(self.x, self.y)

    def wait(self, ms):
        self.page.wait_for_timeout(ms * self.pace)

    def move_to_xy(self, x, y, steps=35):
        self.x, self.y = x, y
        self.page.mouse.move(x, y, steps=int(steps * self.pace))
        self.wait(250)

    def click_xy(self, x, y):
        self.move_to_xy(x, y)
        self.page.mouse.down()
        self.wait(90)
        self.page.mouse.up()
        self.wait(400)

    def move_to(self, target, steps=35):
        box = target.bounding_box() if hasattr(target, "bounding_box") else None
        if box is None:
            raise RuntimeError("target has no bounding box (not visible?)")
        self.x, self.y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        self.page.mouse.move(self.x, self.y, steps=int(steps * self.pace))
        self.wait(250)

    def click(self, selector_or_locator):
        loc = self.page.locator(selector_or_locator).first if isinstance(selector_or_locator, str) else selector_or_locator
        loc.wait_for(state="visible")
        self.move_to(loc)
        self.page.mouse.down(); self.wait(90); self.page.mouse.up()
        self.wait(700)

    def type(self, selector, text, delay=90):
        self.click(selector)
        self.page.keyboard.type(text, delay=delay * self.pace)
        self.wait(500)

    def drag(self, x0, y0, x1, y1, steps=40):
        self.page.mouse.move(x0, y0, steps=int(25 * self.pace)); self.wait(200)
        self.page.mouse.down(); self.wait(150)
        self.page.mouse.move(x1, y1, steps=int(steps * self.pace)); self.wait(150)
        self.page.mouse.up(); self.wait(600)


def dismiss_cookies(page, timeout=6000):
    """Click the cookie banner's Accept if it shows up (it renders with a delay)."""
    try:
        btn = page.get_by_role("button", name="Accept").first
        btn.wait_for(state="visible", timeout=timeout)
        btn.click()
        btn.wait_for(state="hidden", timeout=2000)
    except Exception:  # noqa: BLE001 - banner absent is fine
        pass
