#!/usr/bin/env python3
"""v2 front page for Friday 4 December 2026 world news.

Layout: masthead, then six pictured stories in three rows of two
(lead row tallest), then a navy "also today" band with four more
one-line briefs. Ten stories in total, every one reported on
4 December 2026 and checked against wire reports before drawing.

Pictured stories:
  1. El Nino, strongest since 1950, lasts into 2027 (WMO).
  2. Russian strike hits the Oasis mall in Kyiv, 4 killed.
  3. Nvidia chief Jensen Huang grilled by the US Senate.
  4. Russia warns the US over its detained Channel One reporter.
  5. US November payrolls fall 6,000, far below forecasts.
  6. Gold up 2.6% to $3,756, a two-week high.
Briefs: Kim Jong Un home after China state visit; India passes
electoral-overhaul bills; Trump on the Nobel chair; Bitcoin slides
as an AI code-breaking warning rattles crypto.

Deterministic: fixed text, fixed geometry, no network, no random
numbers, no clock. The PNG bytes are identical on every run.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
OUTFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 234)
NAVY = (18, 30, 58)
NAVY_BAND = (24, 42, 78)
GOLD = (242, 193, 78)
INK = (22, 22, 22)
BODY = (70, 70, 70)
CARD = (255, 255, 255)
EDGE = (198, 192, 178)
WHITE = (255, 255, 255)

FONTDIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONTDIR, name), size)
    except OSError:
        return ImageFont.load_default()


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def wrap_text(d, text, fnt, width):
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def lines_upto(d, text, fnt, width, limit):
    return wrap_text(d, text, fnt, width)[:limit]


# ---------------------------------------------------------------- icons
def sun_icon(d, cx, top):
    cy = top + 30
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30],
              fill=(244, 169, 0), outline=(232, 93, 4), width=3)
    for k in range(8):
        a = math.radians(k * 45 + 22)
        d.line([cx + 38 * math.cos(a), cy + 38 * math.sin(a),
                cx + 50 * math.cos(a), cy + 50 * math.sin(a)],
               fill=(244, 169, 0), width=5)
    for wy in (top + 66, top + 80):
        d.arc([cx - 62, wy, cx + 62, wy + 30], 180, 360,
              fill=(29, 111, 184), width=5)


def mall_icon(d, cx, top):
    # Three-storey block with a burst above the roof.
    bx0, by0, bx1, by1 = cx - 52, top + 34, cx + 52, top + 88
    d.rectangle([bx0, by0, bx1, by1], fill=(120, 124, 132),
                outline=(60, 62, 70), width=2)
    for r in range(2):
        for c in range(3):
            wx = bx0 + 12 + c * 32
            wy = by0 + 10 + r * 24
            d.rectangle([wx, wy, wx + 16, wy + 13], fill=(255, 214, 130))
    d.polygon([(cx, top - 6), (cx + 8, top + 12), (cx + 26, top + 4),
               (cx + 14, top + 18), (cx + 22, top + 32), (cx + 4, top + 26),
               (cx, top + 40), (cx - 4, top + 26), (cx - 22, top + 32),
               (cx - 14, top + 18), (cx - 26, top + 4), (cx - 8, top + 12)],
              fill=(232, 93, 4))


def chip_icon(d, cx, top):
    s = 74
    x0, y0 = cx - s // 2, top + 8
    for i in range(3):
        px = x0 + 12 + i * 26
        d.rectangle([px, y0 - 12, px + 8, y0], fill=(108, 117, 125))
        d.rectangle([px, y0 + s, px + 8, y0 + s + 12], fill=(108, 117, 125))
        py = y0 + 12 + i * 26
        d.rectangle([x0 - 12, py, x0, py + 8], fill=(108, 117, 125))
        d.rectangle([x0 + s, py, x0 + s + 12, py + 8], fill=(108, 117, 125))
    d.rectangle([x0, y0, x0 + s, y0 + s], fill=(27, 67, 50),
                outline=(118, 185, 0), width=3)
    d.text((cx, y0 + s // 2), "AI", font=sans_b(30), fill=WHITE, anchor="mm")


def mic_icon(d, cx, top):
    d.rounded_rectangle([cx - 22, top + 4, cx + 22, top + 66],
                        radius=20, fill=(43, 45, 66))
    for gy in (top + 20, top + 34, top + 48):
        d.line([cx - 15, gy, cx + 15, gy], fill=(180, 184, 200), width=3)
    d.line([cx, top + 66, cx, top + 88], fill=INK, width=5)
    d.arc([cx - 30, top + 52, cx + 30, top + 96], 0, 180, fill=INK, width=4)
    d.line([cx - 32, top + 88, cx + 32, top + 88], fill=INK, width=5)
    bx, by = cx + 40, top + 2
    d.ellipse([bx - 17, by - 17, bx + 17, by + 17], fill=(193, 18, 31))
    d.text((bx, by), "!", font=sans_b(24), fill=WHITE, anchor="mm")


def jobs_icon(d, cx, top):
    # Three bars falling left to right, with a red down arrow.
    heights = (52, 36, 20)
    for i, h in enumerate(heights):
        x0 = cx - 58 + i * 40
        d.rectangle([x0, top + 62 - h, x0 + 28, top + 62],
                    fill=(29, 111, 184))
    d.line([(cx - 62, top + 8), (cx + 62, top + 52)],
           fill=(193, 18, 31), width=6)
    d.polygon([(cx + 62, top + 52), (cx + 38, top + 44),
               (cx + 54, top + 70)], fill=(193, 18, 31))


def gold_icon(d, cx, top):
    d.line([(cx - 78, top + 76), (cx - 30, top + 48),
            (cx + 2, top + 60), (cx + 70, top + 10)],
           fill=(45, 106, 79), width=5, joint="curve")
    d.polygon([(cx + 70, top + 10), (cx + 48, top + 12),
               (cx + 64, top + 30)], fill=(45, 106, 79))

    def bar(bx, by):
        d.polygon([(bx + 8, by), (bx + 62, by), (bx + 70, by + 26),
                   (bx, by + 26)], fill=(242, 183, 5),
                  outline=(184, 134, 11))
        d.polygon([(bx + 8, by), (bx + 62, by), (bx + 54, by + 7),
                   (bx + 16, by + 7)], fill=(255, 214, 10))
    bar(cx - 72, top + 58)
    bar(cx + 4, top + 58)
    bar(cx - 34, top + 28)


ICONS = {"sun": sun_icon, "mall": mall_icon, "chip": chip_icon,
         "mic": mic_icon, "jobs": jobs_icon, "gold": gold_icon}


# ---------------------------------------------------------------- cards
def story(d, box, tag, accent, headline, summary, icon, sizes):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=EDGE, width=2)
    d.rectangle([x0, y0, x1, y0 + 7], fill=accent)
    pad = 20
    inner = (x1 - x0) - 2 * pad
    tag_s, head_s, body_s, icon_h = sizes
    d.text((x0 + pad, y0 + 16), tag, font=sans_b(tag_s), fill=accent)
    # Icon drawn once on a transparent tile, then scaled to fit its
    # slot exactly, so no icon can ever overlap the headline below it.
    tile = Image.new("RGBA", (220, 110), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    ICONS[icon](td, 110, 8)
    tw = int(220 * icon_h / 110)
    tile = tile.resize((tw, icon_h), Image.LANCZOS)
    img.paste(tile, ((x0 + x1) // 2 - tw // 2, y0 + 40), tile)
    hy = y0 + 40 + icon_h + 8
    hl = sans_b(head_s)
    hl_lines = lines_upto(d, headline, hl, inner, 2)
    for line in hl_lines:
        d.text((x0 + pad, hy), line, font=hl, fill=INK)
        hy += head_s + 7
    sm = sans(body_s)
    sm_lines = lines_upto(d, summary, sm, inner, 2)
    sy = hy + 4
    for line in sm_lines:
        d.text((x0 + pad, sy), line, font=sm, fill=BODY)
        sy += body_s + 6


def main():
    global img
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, SIZE, 104], fill=NAVY)
    d.text((SIZE // 2, 16), "THE WORLD IN ONE PICTURE",
           font=serif_b(44), fill=WHITE, anchor="ma")
    d.text((SIZE // 2, 66), "FRIDAY  •  4 DECEMBER 2026",
           font=sans_b(25), fill=GOLD, anchor="ma")

    m, gap = 18, 14
    cw = (SIZE - 2 * m - gap) // 2
    rows = [(118, 250), (382, 230), (626, 196)]
    boxes = []
    for (ry, rh) in rows:
        boxes.append((m, ry, m + cw, ry + rh))
        boxes.append((m + cw + gap, ry, m + 2 * cw + gap, ry + rh))

    lead = (17, 26, 18, 66)
    mid = (16, 24, 17, 58)
    small = (16, 22, 16, 44)

    story(d, boxes[0], "CLIMATE", (232, 93, 4),
          "STRONGEST EL NIÑO ON RECORD",
          "WMO: the super El Niño lasts into 2027, bringing heat, "
          "floods and drought.",
          "sun", lead)
    story(d, boxes[1], "WAR IN UKRAINE", (193, 18, 31),
          "KYIV MALL HIT — 4 KILLED",
          "Russian strike hits the Oasis mall in Kyiv, on a third "
          "straight day of attacks on the capital.",
          "mall", lead)
    story(d, boxes[2], "TECH", (118, 185, 0),
          "NVIDIA CHIEF GRILLED BY SENATE",
          "Jensen Huang faces senators over claims its AI chips were "
          "smuggled into China.",
          "chip", mid)
    story(d, boxes[3], "DIPLOMACY", (193, 18, 31),
          "RUSSIA WARNS U.S. OVER REPORTER",
          "Moscow demands its Channel One correspondent be freed, and "
          "threatens reciprocal action.",
          "mic", mid)
    story(d, boxes[4], "ECONOMY", (29, 111, 184),
          "U.S. JOBS SHRINK IN NOVEMBER",
          "Payrolls fell 6,000, far below the ~90,000 gain expected; "
          "jobless rate 4.0%.",
          "jobs", small)
    story(d, boxes[5], "MARKETS", (184, 134, 11),
          "GOLD UP 2.6% TO $3,756",
          "Two-week high as weak jobs data and a crypto sell-off drive "
          "safe-haven buying.",
          "gold", small)

    # "Also today" band: four more verified briefs.
    d.rectangle([0, 836, SIZE, 998], fill=NAVY_BAND)
    d.text((m, 848), "ALSO ON FRIDAY", font=sans_b(18), fill=GOLD)
    briefs = [
        "KIM GOES HOME — Kim Jong Un returns to North Korea after his "
        "first state visit to China.",
        "INDIA VOTES OVERHAUL — Parliament approves bills to expand "
        "legislatures and redraw the electoral map.",
        "TRUMP ON NOBEL — Trump says the Nobel chair's ouster shows "
        "the Peace Prize is “politically controlled”.",
        "BITCOIN SLIDES — Bitcoin falls about 9% as a U.S. warning "
        "that AI could crack encryption rattles crypto.",
    ]
    bf = sans_b(15)
    cells = [(m, 880), (m + cw + gap, 880), (m, 928), (m + cw + gap, 928)]
    for (bx, by), text in zip(cells, briefs):
        yy = by
        for line in lines_upto(d, text, bf, cw, 2):
            d.text((bx, yy), line, font=bf, fill=WHITE)
            yy += 20

    d.text((SIZE // 2, 1006),
           "Sources: WMO • Reuters • AP • U.S. Bureau of Labor Statistics — 4 Dec 2026",
           font=sans(14), fill=BODY, anchor="ma")

    img.save(OUTFILE, format="PNG")
    print("wrote", OUTFILE, os.path.getsize(OUTFILE), "bytes")


if __name__ == "__main__":
    main()
