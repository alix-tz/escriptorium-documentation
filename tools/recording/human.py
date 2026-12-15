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

    _KEYS_JS = """(labels) => {
      let box = document.getElementById('__keys');
      if (!box) {
        box = document.createElement('div'); box.id = '__keys';
        box.style.cssText = 'position:fixed;z-index:2147483647;left:50%;bottom:90px;transform:translateX(-50%);display:flex;gap:8px;pointer-events:none';
        document.body.appendChild(box);
      }
      box.innerHTML = '';
      labels.forEach((t, i) => {
        if (i) { const p = document.createElement('span'); p.textContent = '+'; p.style.cssText = 'color:#fff;font:700 20px sans-serif;align-self:center;text-shadow:0 1px 3px #000'; box.appendChild(p); }
        const k = document.createElement('kbd'); k.textContent = t;
        k.style.cssText = 'min-width:46px;padding:10px 16px;border-radius:8px;background:linear-gradient(#fafafa,#d8d8d8);border:1px solid #888;border-bottom-width:4px;box-shadow:0 4px 12px rgba(0,0,0,.45);font:600 20px/1 system-ui,sans-serif;color:#222;text-align:center';
        box.appendChild(k);
      });
    }"""
    _NAMES = {"Control": "Ctrl", "Delete": "Del", "Escape": "Esc", "ArrowLeft": "←", "ArrowRight": "→",
              "ArrowUp": "↑", "ArrowDown": "↓", "Enter": "Enter", "Backspace": "⌫", "Shift": "Shift", "Alt": "Alt"}

    def press(self, combo):
        """Press a shortcut and show it on screen as keycaps (for shortcuts only, never for typed text)."""
        labels = [self._NAMES.get(k, k.upper() if len(k) == 1 else k) for k in combo.split("+")]
        self.page.evaluate(self._KEYS_JS, labels)
        self.wait(600)
        self.page.keyboard.press(combo)
        self.wait(900)
        self.page.evaluate("() => { const b = document.getElementById('__keys'); if (b) b.remove(); }")

    def dblclick_xy(self, x, y):
        """Double click, announced on screen like a shortcut (a "Double click" cap and a ripple at the pointer)."""
        self.move_to_xy(x, y)
        self.page.evaluate(self._KEYS_JS, ["🖱 Double click"])
        self.page.evaluate("""([x, y]) => {
          const r = document.createElement('div'); r.id = '__ripple';
          r.style.cssText = `position:fixed;z-index:2147483646;left:${x - 22}px;top:${y - 22}px;width:44px;height:44px;border-radius:50%;
            border:3px solid #e8590c;pointer-events:none;animation:__rp .6s ease-out 2`;
          const st = document.createElement('style'); st.id = '__ripple_css';
          st.textContent = '@keyframes __rp{from{transform:scale(.4);opacity:1}to{transform:scale(1.4);opacity:0}}';
          document.head.appendChild(st); document.body.appendChild(r);
        }""", [x, y])
        self.wait(600)
        self.page.mouse.dblclick(x, y)
        self.wait(900)
        self.page.evaluate("""() => { for (const id of ['__keys', '__ripple', '__ripple_css']) { const e = document.getElementById(id); if (e) e.remove(); } }""")
        self.wait(300)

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
