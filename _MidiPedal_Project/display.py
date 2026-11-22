"""OLED output.

The panel is a 128x64 SSD1306 (or SH1106) on I2C1.  luma.oled drives the real
panel; a terminal renderer stands in during development so the whole UI can be
exercised on a laptop.
"""

from __future__ import annotations

import os
from typing import List, Optional, Tuple

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:                                  # pragma: no cover
    Image = ImageDraw = ImageFont = None
    HAVE_PIL = False

# Pi OS ships DejaVu; the bitmap fallback keeps things legible without it.
FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
)
BOLD_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
)


def _load_font(candidates, size: int):
    if not HAVE_PIL:
        return None
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default()
    except Exception:                                # pragma: no cover
        return None


class TerminalDevice:
    """Stand-in for a luma device: prints the framebuffer as block characters."""

    def __init__(self, width: int = 128, height: int = 64, scale: int = 1):
        self.size: Tuple[int, int] = (width, height)
        self.mode = "1"
        self.scale = scale
        self.frames = 0
        self.last: Optional[List[str]] = None

    def display(self, image) -> None:
        self.frames += 1
        w, h = self.size
        px = image.convert("1").load()
        rows: List[str] = []
        # Two vertical pixels per character cell via half-block glyphs;
        # scale=1 keeps one character per pixel column so 5px glyphs stay legible.
        for y in range(0, h, 2):
            line = []
            for x in range(0, w, self.scale):
                top = px[x, y] > 0
                bot = px[x, y + 1] > 0 if y + 1 < h else False
                line.append("█" if top and bot else
                            "▀" if top else
                            "▄" if bot else " ")
            rows.append("".join(line))
        self.last = rows

    def render(self) -> str:
        if not self.last:
            return "(no frame)"
        width = len(self.last[0])
        top = "┌" + "─" * width + "┐"
        bottom = "└" + "─" * width + "┘"
        body = "\n".join("│" + r + "│" for r in self.last)
        return "%s\n%s\n%s" % (top, body, bottom)

    def contrast(self, value: int) -> None:
        pass

    def cleanup(self) -> None:
        pass


def open_device(cfg, force_terminal: bool = False):
    """Return a luma device, a TerminalDevice, or None."""
    driver = cfg["display_driver"]
    if driver == "none":
        return None
    if force_terminal:
        return TerminalDevice(cfg["display_width"], cfg["display_height"])
    try:                                             # pragma: no cover - hardware
        from luma.core.interface.serial import i2c
        from luma.oled.device import sh1106, ssd1306

        serial = i2c(port=1, address=cfg["display_address"])
        cls = sh1106 if driver == "sh1106" else ssd1306
        device = cls(serial, width=cfg["display_width"],
                     height=cfg["display_height"], rotate=cfg["display_rotate"])
        device.contrast(max(1, min(255, int(cfg["contrast"]))))
        return device
    except Exception as exc:
        print("midipedal: OLED unavailable (%s), using terminal output" % exc)
        return TerminalDevice(cfg["display_width"], cfg["display_height"])


class Canvas:
    """Small drawing helper over a 1-bit PIL image."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.image = Image.new("1", (width, height), 0) if HAVE_PIL else None
        self.draw = ImageDraw.Draw(self.image) if HAVE_PIL else None
        self.font = _load_font(FONT_CANDIDATES, 10)
        self.font_small = _load_font(FONT_CANDIDATES, 8)
        self.font_big = _load_font(BOLD_CANDIDATES, 15)

    def clear(self) -> None:
        if self.draw:
            self.draw.rectangle((0, 0, self.width, self.height), fill=0)

    def text_width(self, text: str, font=None) -> int:
        if not self.draw:
            return len(text) * 6
        font = font or self.font
        try:
            box = self.draw.textbbox((0, 0), text, font=font)
            return box[2] - box[0]
        except AttributeError:                       # very old Pillow
            return self.draw.textsize(text, font=font)[0]

    def text(self, x: int, y: int, value: str, font=None, invert: bool = False) -> None:
        if not self.draw:
            return
        font = font or self.font
        if invert:
            w = self.text_width(value, font)
            self.draw.rectangle((x - 1, y - 1, x + w + 1, y + 11), fill=1)
            self.draw.text((x, y), value, font=font, fill=0)
        else:
            self.draw.text((x, y), value, font=font, fill=1)

    def text_right(self, x: int, y: int, value: str, font=None) -> None:
        self.text(x - self.text_width(value, font or self.font), y, value, font)

    def text_centre(self, y: int, value: str, font=None) -> None:
        self.text((self.width - self.text_width(value, font or self.font)) // 2,
                  y, value, font)

    def ellipsize(self, value: str, max_width: int, font=None) -> str:
        if self.text_width(value, font) <= max_width:
            return value
        while value and self.text_width(value + "…", font) > max_width:
            value = value[:-1]
        return value + "…"

    def hline(self, y: int, x0: int = 0, x1: Optional[int] = None) -> None:
        if self.draw:
            self.draw.line((x0, y, self.width - 1 if x1 is None else x1, y), fill=1)

    def rect(self, x0: int, y0: int, x1: int, y1: int, fill: bool = False) -> None:
        if self.draw:
            self.draw.rectangle((x0, y0, x1, y1), outline=1, fill=1 if fill else 0)

    def progress(self, x: int, y: int, w: int, h: int, fraction: float) -> None:
        if not self.draw:
            return
        fraction = max(0.0, min(1.0, fraction))
        self.draw.rectangle((x, y, x + w, y + h), outline=1, fill=0)
        inner = int((w - 2) * fraction)
        if inner > 0:
            self.draw.rectangle((x + 1, y + 1, x + 1 + inner, y + h - 1), fill=1)

    def play_glyph(self, x: int, y: int, state: str, size: int = 9) -> None:
        """Transport icon: triangle / double bar / square."""
        if not self.draw:
            return
        h = size
        if state == "playing":
            self.draw.polygon([(x, y), (x, y + h), (x + h - 1, y + h // 2)], fill=1)
        elif state == "paused":
            self.draw.rectangle((x, y, x + 2, y + h), fill=1)
            self.draw.rectangle((x + 5, y, x + 7, y + h), fill=1)
        else:
            self.draw.rectangle((x, y, x + h - 2, y + h), fill=1)
