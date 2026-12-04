#!/usr/bin/env python3
"""Sum up Friday 4 December 2026 world news in one image.

Draws a 1024x1024 newspaper-style front page with four real stories
from 4 December 2026 and writes it to /output/entry.png.

Stories (all reported on 4 Dec 2026):
  1. CLIMATE - Strongest El Nino on record will persist into 2027 (WMO).
  2. DIPLOMACY - Russia warns the U.S. of retaliation after a Channel One
     reporter was detained.
  3. TECH - Nvidia CEO Jensen Huang grilled by the U.S. Senate over claims
     its AI chips reached China.
  4. MARKETS - Gold hits a record $3,756/oz; Big Tech warns AI could crack
     today's encryption, cyber stocks surge.

Deterministic: no network, no randomness, no timestamps. Running the
program twice writes identical bytes.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 234)      # warm newsprint
NAVY = (20, 33, 61)          # masthead band
GOLD = (242, 193, 78)        # masthead date
INK = (24, 24, 24)           # headline text
GREY = (74, 74, 74)          # body text
CARD = (255, 255, 255)       # story boxes
BORDER = (200, 194, 180)     # box border
ORANGE = (232, 93, 4)        # climate accent
RED = (193, 18, 31)          # diplomacy accent
GREEN = (118, 185, 0)        # tech accent (nvidia green)
DARKGREEN = (27, 67, 50)     # chip body
GOLDY = (242, 183, 5)        # gold bars
BLUE = (29, 111, 184)        # waves
AMBER = (244, 169, 0)        # sun

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    """Load a DejaVu font, fall back to PIL default if unavailable."""
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


SERIF_BOLD = lambda s: load_font("DejaVuSerif-Bold.ttf", s)
SANS_BOLD = lambda s: load_font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: load_font("DejaVuSans.ttf", s)


def wrap(draw, text, font, max_width):
    """Greedy word wrap, measured with the real font. Returns lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, font, fill, line_h, max_width=None):
    """Draw left-aligned lines; returns y after the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h
    return y


# --- icons -----------------------------------------------------------------
def icon_el_nino(draw, cx, top):
    """Sun over ocean waves."""
    # sun
    sun_cy = top + 52
    draw.ellipse([cx - 52, sun_cy - 52, cx + 52, sun_cy + 52],
                 fill=AMBER, outline=ORANGE, width=4)
    for k in range(8):
        import math
        ang = math.radians(k * 45)
        x1 = cx + int(64 * math.cos(ang))
        y1 = sun_cy + int(64 * math.sin(ang))
        x2 = cx + int(80 * math.cos(ang))
        y2 = sun_cy + int(80 * math.sin(ang))
        draw.line([x1, y1, x2, y2], fill=AMBER, width=6)
    # waves: two wide smile arcs, clear of the sun's bottom ray
    for wy in (top + 140, top + 166):
        draw.arc([cx - 120, wy, cx + 120, wy + 48],
                 180, 360, fill=BLUE, width=7)


def icon_microphone(draw, cx, top):
    """Reporter microphone with a red warning badge."""
    # stand
    draw.line([cx, top + 118, cx, top + 168], fill=INK, width=7)
    draw.line([cx - 42, top + 168, cx + 42, top + 168], fill=INK, width=7)
    # holder arc
    draw.arc([cx - 52, top + 84, cx + 52, top + 168], 0, 180,
             fill=INK, width=6)
    # mic body (capsule)
    draw.rounded_rectangle([cx - 34, top + 8, cx + 34, top + 118],
                           radius=32, fill=(43, 45, 66))
    # grille lines
    for gy in (top + 34, top + 52, top + 70):
        draw.line([cx - 26, gy, cx + 26, gy], fill=(180, 184, 200), width=4)
    # warning badge
    bx, by = cx + 56, top + 6
    draw.ellipse([bx - 27, by - 27, bx + 27, by + 27], fill=RED)
    draw.text((bx, by), "!", font=SANS_BOLD(34), fill=(255, 255, 255),
              anchor="mm")


def icon_chip(draw, cx, top):
    """AI chip with pins."""
    s = 128
    x0, y0 = cx - s // 2, top + 26
    # pins
    for i in range(4):
        px = x0 + 14 + i * 32
        draw.rectangle([px, y0 - 20, px + 12, y0], fill=(108, 117, 125))
        draw.rectangle([px, y0 + s, px + 12, y0 + s + 20],
                       fill=(108, 117, 125))
        py = y0 + 14 + i * 32
        draw.rectangle([x0 - 20, py, x0, py + 12], fill=(108, 117, 125))
        draw.rectangle([x0 + s, py, x0 + s + 20, py + 12],
                       fill=(108, 117, 125))
    # body
    draw.rectangle([x0, y0, x0 + s, y0 + s], fill=DARKGREEN,
                   outline=GREEN, width=4)
    draw.rectangle([x0 + 18, y0 + 18, x0 + s - 18, y0 + s - 18],
                   outline=GREEN, width=2)
    draw.text((cx, y0 + s // 2), "AI", font=SANS_BOLD(46),
              fill=(255, 255, 255), anchor="mm")


def icon_gold(draw, cx, top):
    """Gold bars with a rising arrow behind them."""
    # rising arrow (drawn first, bars on top)
    pts = [(cx - 138, top + 168), (cx - 62, top + 122),
           (cx - 6, top + 138), (cx + 118, top + 42)]
    draw.line(pts, fill=(45, 106, 79), width=7, joint="curve")
    hx, hy = cx + 118, top + 42
    draw.polygon([(hx, hy), (hx - 26, hy + 2), (hx - 6, hy + 24)],
                 fill=(45, 106, 79))
    # bars: two at the bottom, one stacked on top
    def bar(bx, by, w=118, h=42):
        draw.polygon([(bx + 12, by), (bx + w - 12, by),
                      (bx + w, by + h), (bx, by + h)], fill=GOLDY,
                     outline=(184, 134, 11))
        draw.polygon([(bx + 12, by), (bx + w - 12, by),
                      (bx + w - 24, by + 10), (bx + 24, by + 10)],
                     fill=(255, 214, 10))
    bar(cx - 128, top + 132)
    bar(cx + 10, top + 132)
    bar(cx - 59, top + 84)


# --- story card ------------------------------------------------------------
def story_card(draw, box, tag, accent, headline, summary, icon_fn):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=CARD, outline=BORDER, width=2)
    draw.rectangle([x0, y0, x1, y0 + 8], fill=accent)
    pad = 24
    # tag
    draw.text((x0 + pad, y0 + 24), tag, font=SANS_BOLD(19), fill=accent)
    # icon
    icon_fn(draw, (x0 + x1) // 2, y0 + 56)
    # headline
    inner_w = (x1 - x0) - 2 * pad
    hl_font = SANS_BOLD(29)
    hl_lines = wrap(draw, headline, hl_font, inner_w)[:2]
    hy = y0 + 236
    hy = draw_text_block(draw, x0 + pad, hy, hl_lines, hl_font, INK, 36)
    # summary (2 lines max so it never runs past the card bottom)
    sm_font = SANS(20)
    sm_lines = wrap(draw, summary, sm_font, inner_w)[:2]
    draw_text_block(draw, x0 + pad, hy + 6, sm_lines, sm_font, GREY, 26)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- masthead ----------------------------------------------------------
    draw.rectangle([0, 0, W, 116], fill=NAVY)
    draw.text((W // 2, 20), "THE WORLD IN ONE PICTURE",
              font=SERIF_BOLD(46), fill=(255, 255, 255), anchor="ma")
    draw.text((W // 2, 74), "FRIDAY  •  4 DECEMBER 2026",
              font=SANS_BOLD(27), fill=GOLD, anchor="ma")

    # --- 2x2 grid ----------------------------------------------------------
    m, g = 20, 20
    bw = (W - 2 * m - g) // 2          # 482
    bh = 406
    top = 136
    boxes = [
        (m, top, m + bw, top + bh),
        (m + bw + g, top, m + 2 * bw + g, top + bh),
        (m, top + bh + g, m + bw, top + 2 * bh + g),
        (m + bw + g, top + bh + g, m + 2 * bw + g, top + 2 * bh + g),
    ]
    story_card(draw, boxes[0], "CLIMATE", ORANGE,
               "STRONGEST EL NIÑO ON RECORD",
               "UN: super El Niño lasts into 2027, bringing heat, floods "
               "and droughts.",
               icon_el_nino)
    story_card(draw, boxes[1], "DIPLOMACY", RED,
               "RUSSIA WARNS U.S. OVER REPORTER",
               "Moscow wants its Channel One reporter freed, warns the U.S. "
               "of retaliation.",
               icon_microphone)
    story_card(draw, boxes[2], "TECH", GREEN,
               "NVIDIA CHIEF GRILLED BY SENATE",
               "Jensen Huang faces senators over claims its AI chips "
               "reached China.",
               icon_chip)
    story_card(draw, boxes[3], "MARKETS", (184, 134, 11),
               "GOLD HITS $3,756 — RECORD HIGH",
               "Gold +2.6% to a record as Big Tech warns AI could crack "
               "encryption.",
               icon_gold)

    # --- footer ------------------------------------------------------------
    draw.text((W // 2, 982),
              "Sources: World Meteorological Organization  •  Vietnam.vn  •  "
              "SCMP  •  Stockbiz  —  4 Dec 2026",
              font=SANS(17), fill=GREY, anchor="ma")

    os.makedirs("/output", exist_ok=True)
    img.save(OUT, format="PNG")
    # local preview copy next to this script (same bytes)
    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), format="PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
