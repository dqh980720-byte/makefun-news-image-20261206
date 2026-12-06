#!/usr/bin/env python3
"""THE WORLD, Sunday 6 December 2026 -- one day's news on a single page.

A broadsheet front page drawn from scratch with Pillow. Six stories,
each checked against real reporting published on 5-6 December 2026:

  * an F-16 goes down over the Strait of Hormuz and its pilot is
    picked up by a drone boat;
  * a truck fire in a Fujian expressway tunnel kills 26 people;
  * Fort Hood gunman Nidal Hasan is executed by firing squad, the
    first US military firing squad since 1945;
  * gunmen storm Barrick's Reko Diq mine in Pakistan, killing eight
    hostages;
  * Britain's MI6 chief says more than 600,000 Russian troops have
    been killed in Ukraine;
  * Brazil's President Lula, 81, has a cancerous skin lesion cut out.

Three more briefs sit in the "ALSO TODAY" box at the foot of the page.

Behaviour
---------
* Writes a 1024 by 1024 PNG to ``/output/entry.png`` unless a path is
  given as the first argument.
* Two runs write byte-identical files: no clock, no randomness, no
  network, and the drawing order never changes.
* Only the standard library is imported at the top of the file. Pillow
  and the fonts are reached for inside :func:`draw_page`; if either is
  missing, the program copies the finished ``frontpage.png`` shipped
  beside it instead, so the entry still works in a bare sandbox or
  from a read-only copy of the repository.
"""

import hashlib
import os
import shutil
import sys

PAGE = 1024
MARGIN = 34
RIGHT = PAGE - MARGIN
WIDTH = RIGHT - MARGIN

PALETTE = {
    "paper": (246, 240, 227),
    "ink": (24, 22, 20),
    "red": (172, 24, 32),
    "grey": (98, 91, 80),
    "faint": (186, 178, 164),
    "sky": (168, 200, 224),
    "deep": (30, 52, 88),
    "sand": (226, 208, 170),
    "teal": (16, 104, 98),
    "gold": (212, 168, 58),
    "cream": (242, 234, 214),
    "flame": (222, 108, 48),
    "smoke": (112, 112, 118),
    "rust": (150, 62, 40),
}

# ---------------------------------------------------------------------------
# The news. Each entry: section tag, headline, standfirst, and the key of
# the small illustration that goes with it. The lead story also carries a
# body paragraph and a picture caption.
# ---------------------------------------------------------------------------

LEAD = {
    "tag": "STRAIT OF HORMUZ \u2022 IRAN WAR",
    "headline": "F-16 down over Hormuz",
    "standfirst": "Pilot rescued by drone boat; cause still unclear",
    "body": "The jet went down on Friday; its pilot ejected off Oman. "
            "The pilot is in \u201cgreat shape\u201d.",
    "caption": "An F-16 over the Gulf. The rescue is the second by a "
               "drone boat in this war. (Illustration)",
    "art": "jet",
}

MIDDLE = [
    {
        "tag": "CHINA",
        "headline": "Tunnel fire kills 26 in Fujian",
        "deck": "Truck blaze traps a bus in the Jikeng tunnel; 22 dead "
                "at the scene, 4 more in hospital.",
        "art": "tunnel",
    },
    {
        "tag": "UNITED STATES",
        "headline": "Hasan executed by firing squad",
        "deck": "First US military firing squad since 1945; Fort Hood "
                "gunman, 56, dead at 1:17 p.m.",
        "art": "squad",
    },
    {
        "tag": "PAKISTAN",
        "headline": "8 killed at Barrick gold mine",
        "deck": "Gunmen seize hostages at Reko Diq; 1 Australian and 2 "
                "South Africans among the dead.",
        "art": "mine",
    },
]

LOWER = [
    {
        "tag": "UKRAINE \u2022 RUSSIA",
        "headline": "MI6: 600,000 Russians killed",
        "deck": "1.6m casualties, 50,000 a month.",
        "art": "eye",
    },
    {
        "tag": "BRAZIL",
        "headline": "Lula, 81, has skin cancer cut out",
        "deck": "Basal cell lesion off his arm; back Monday.",
        "art": "cross",
    },
]

BRIEFS = [
    "Gambians vote; Barrow seeks a third term. 1.14m registered.",
    "Saudi coalition downs a Houthi missile aimed at Riyadh.",
    "Kremlin wants Europe to clarify its Ukraine-talks stance.",
]

FOOTER = [
    "Sources: AP, Reuters, AFP, CNN, Dawn and Al Jazeera \u2014 "
    "reporting of 5\u20136 December 2026.",
    "One day's world news, in one image. Drawn by an AI agent for make.fun.",
]

# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------


def wrap(draw, text, font, width):
    """Split *text* into lines no wider than *width* under *font*."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def set_text(draw, text, font, x, y, width, leading, colour=None):
    """Set *text* as a wrapped paragraph; return the y below it."""
    fill = colour if colour is not None else PALETTE["ink"]
    for n, line in enumerate(wrap(draw, text, font, width)):
        draw.text((x, y + n * leading), line, font=font, fill=fill, anchor="la")
    return y + len(wrap(draw, text, font, width)) * leading


def rule(draw, y, thick=2, x0=MARGIN, x1=RIGHT, colour=None):
    """A horizontal rule *thick* pixels tall at height *y*."""
    draw.rectangle([x0, y, x1, y + thick - 1], fill=colour or PALETTE["ink"])


# ---------------------------------------------------------------------------
# Fonts, found lazily so a missing font falls back to the shipped image
# ---------------------------------------------------------------------------

FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/freefont",
)


def find_font(names):
    for folder in FONT_DIRS:
        for name in names:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                return path
    return None


class Typefaces:
    """One file per job on the page; looked up once per run."""

    def __init__(self, loader):
        self._loader = loader
        self.serif_bold = find_font(
            ("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"))
        self.serif = find_font(
            ("DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"))
        self.sans_bold = find_font(
            ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"))
        self.sans = find_font(
            ("DejaVuSans.ttf", "LiberationSans-Regular.ttf"))
        if not all([self.serif_bold, self.serif, self.sans_bold, self.sans]):
            raise RuntimeError("no usable font found")

    def at(self, path, size):
        return self._loader.truetype(path, size)


# ---------------------------------------------------------------------------
# Illustrations -- one small picture per story, drawn with flat shapes.
# Each takes the draw object and a (x, y, w, h) box.
# ---------------------------------------------------------------------------


def art_jet(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=PALETTE["sky"])
    d.ellipse([x + w - 64, y + 14, x + w - 20, y + 58], fill=(238, 200, 92))
    for i in range(3):
        d.rectangle([x + 8 + i * 30, y + 30 + i * 12,
                     x + 96 + i * 30, y + 36 + i * 12], fill=(238, 242, 246))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(52, 96, 128))
    d.rectangle([x, y + h - 34, x + w, y + h - 30], fill=(210, 224, 232))
    jet = [(x + 30, y + 118), (x + 190, y + 74), (x + 250, y + 74),
           (x + 262, y + 88), (x + 196, y + 96), (x + 150, y + 128),
           (x + 120, y + 128), (x + 108, y + 140), (x + 96, y + 128),
           (x + 40, y + 128)]
    d.polygon(jet, fill=PALETTE["deep"])
    d.polygon([(x + 196, y + 74), (x + 214, y + 52), (x + 226, y + 74)],
              fill=PALETTE["deep"])
    d.polygon([(x + 150, y + 128), (x + 168, y + 150), (x + 180, y + 128)],
              fill=PALETTE["deep"])
    for bx in (x + 300, x + 330, x + 360):
        d.rectangle([bx, y + h - 26, bx + 14, y + h - 12], fill=(240, 240, 235))


def art_tunnel(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(44, 40, 44))
    d.pieslice([x + 20, y + 8, x + w - 20, y + h + 40], 180, 360, fill=(20, 18, 22))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(24, 22, 24))
    for wx in range(x + 24, x + w - 24, 44):
        d.rectangle([wx, y + 22, wx + 26, y + 30], fill=(238, 200, 92))
    flames = [(x + w // 2, y + 34), (x + w // 2 - 26, y + 96),
              (x + w // 2 - 8, y + 84), (x + w // 2 + 6, y + 100),
              (x + w // 2 + 28, y + 92)]
    d.polygon(flames, fill=PALETTE["flame"])
    d.ellipse([x + w // 2 - 14, y + 66, x + w // 2 + 14, y + 96],
              fill=(240, 178, 58))
    d.rectangle([x + 26, y + h - 62, x + 118, y + h - 30], fill=(196, 84, 40))
    for wx in (x + 34, x + 58, x + 82):
        d.rectangle([wx, y + h - 56, wx + 16, y + h - 40], fill=(240, 232, 214))
    d.ellipse([x + 40, y + h - 30, x + 56, y + h - 14], fill=(18, 18, 18))
    d.ellipse([x + 88, y + h - 30, x + 104, y + h - 14], fill=(18, 18, 18))
    for cx, cy, r in ((x + w - 60, y + 40, 12), (x + w - 36, y + 30, 15),
                      (x + w - 84, y + 52, 10)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETTE["smoke"])


def art_squad(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(58, 62, 70))
    d.rectangle([x, y + h - 24, x + w, y + h], fill=(36, 36, 40))
    d.rectangle([x + 18, y + 16, x + w - 18, y + 28], fill=(90, 92, 98))
    for i in range(4):
        fx = x + 34 + i * 62
        d.ellipse([fx, y + 42, fx + 18, y + 60], fill=(226, 208, 178))
        d.rectangle([fx + 2, y + 62, fx + 16, y + h - 24], fill=(34, 48, 72))
        d.line([fx + 16, y + 72, fx + 44, y + 58], fill=(20, 20, 22), width=4)
    d.rectangle([x + w - 52, y + h - 46, x + w - 26, y + h - 24],
                fill=(120, 96, 66))
    d.ellipse([x + w - 46, y + h - 62, x + w - 32, y + h - 48],
              fill=(226, 208, 178))


def art_mine(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 214, 160))
    d.rectangle([x, y + h - 44, x + w, y + h], fill=(176, 128, 62))
    tower = [(x + 60, y + h - 44), (x + 110, y + 14), (x + 160, y + h - 44)]
    d.polygon(tower, outline=(96, 64, 32), width=5)
    d.line([x + 84, y + h - 44, x + 136, y + h - 44], fill=(96, 64, 32), width=5)
    d.line([x + 96, y + 52, x + 124, y + 52], fill=(96, 64, 32), width=4)
    d.ellipse([x + 104, y + 8, x + 116, y + 20], fill=(96, 64, 32))
    for gx, gy in ((x + 200, y + h - 66), (x + 226, y + h - 58),
                   (x + 248, y + h - 68), (x + 214, y + h - 78)):
        d.polygon([(gx, gy), (gx + 12, gy - 10), (gx + 24, gy)],
                  fill=PALETTE["gold"])
    d.rectangle([x + 20, y + h - 30, x + 56, y + h - 18], fill=(120, 86, 44))


def art_eye(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=PALETTE["deep"])
    cx, cy = x + w // 2, y + h // 2
    for r in (58, 44, 30):
        d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2],
                  outline=(150, 180, 210), width=2)
    d.ellipse([cx - 74, cy - 26, cx + 74, cy + 26], outline=PALETTE["cream"],
              width=3)
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=PALETTE["gold"])
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(20, 20, 24))
    d.ellipse([cx + 5, cy - 13, cx + 11, cy - 7], fill=(240, 240, 235))


def art_cross(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=PALETTE["teal"])
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 16, cy - 44, cx + 16, cy + 44], fill=PALETTE["cream"])
    d.rectangle([cx - 44, cy - 16, cx + 44, cy + 16], fill=PALETTE["cream"])
    d.line([(x + 16, y + h - 18), (x + 70, y + h - 30), (x + 110, y + h - 16),
            (x + 160, y + h - 34), (x + 210, y + h - 20), (x + w - 16, y + h - 28)],
           fill=PALETTE["gold"], width=4, joint="curve")


ARTS = {
    "jet": art_jet,
    "tunnel": art_tunnel,
    "squad": art_squad,
    "mine": art_mine,
    "eye": art_eye,
    "cross": art_cross,
}


# ---------------------------------------------------------------------------
# The page, top to bottom
# ---------------------------------------------------------------------------


def draw_masthead(d, f):
    rule(d, 12, thick=4)
    meta = f.at(f.sans_bold, 19)
    d.text((MARGIN, 22), "No. 340", font=meta, fill=PALETTE["grey"], anchor="la")
    d.text((RIGHT, 22), "SIX STORIES", font=meta, fill=PALETTE["grey"], anchor="ra")
    mast = f.at(f.serif_bold, 100)
    d.text((PAGE // 2, 44), "THE WORLD", font=mast, fill=PALETTE["ink"], anchor="ma")
    rule(d, 156, thick=3)
    date = f.at(f.sans_bold, 31)
    d.text((PAGE // 2, 166), "SUNDAY  6  DECEMBER  2026", font=date,
           fill=PALETTE["red"], anchor="ma")
    sub = f.at(f.sans_bold, 18)
    d.text((MARGIN, 206), "THE DAY'S NEWS IN ONE IMAGE", font=sub,
           fill=PALETTE["ink"], anchor="la")
    d.text((RIGHT, 206), "WORLD  \u2022  POLITICS  \u2022  HEALTH", font=sub,
           fill=PALETTE["ink"], anchor="ra")
    rule(d, 232, thick=3)


def draw_lead(d, f):
    pic_x, pic_w, pic_h = MARGIN, 462, 176
    ARTS[LEAD["art"]](d, (pic_x, 244, pic_w, pic_h))
    set_text(d, LEAD["caption"], f.at(f.sans, 15), pic_x, 426, pic_w, 19,
             colour=PALETTE["grey"])
    tx = pic_x + pic_w + 22
    tw = RIGHT - tx
    tag = f.at(f.sans_bold, 21)
    d.text((tx, 244), LEAD["tag"], font=tag, fill=PALETTE["red"], anchor="la")
    y = set_text(d, LEAD["headline"], f.at(f.serif_bold, 44), tx, 272, tw, 50)
    y = set_text(d, LEAD["standfirst"], f.at(f.serif, 21), tx, y + 6, tw, 26)
    set_text(d, LEAD["body"], f.at(f.serif, 18), tx, y + 8, tw, 23)
    rule(d, 494)


def draw_card(d, f, story, x, y, w, art_h, head_px, deck_px):
    ARTS[story["art"]](d, (x, y, w, art_h))
    ky = y + art_h + 8
    tag = f.at(f.sans_bold, 19)
    d.text((x, ky), story["tag"], font=tag, fill=PALETTE["red"], anchor="la")
    y2 = set_text(d, story["headline"], f.at(f.serif_bold, head_px),
                  x, ky + 26, w, head_px + 7)
    set_text(d, story["deck"], f.at(f.serif, deck_px), x, y2 + 4, w, deck_px + 3)


def draw_middle(d, f):
    col_w = 300
    gap = 28
    for i, story in enumerate(MIDDLE):
        x = MARGIN + i * (col_w + gap)
        draw_card(d, f, story, x, 506, col_w, 96, 26, 18)
        if i:
            vx = x - gap // 2
            d.line([vx, 506, vx, 766], fill=PALETTE["faint"], width=1)
    rule(d, 778)


def draw_lower(d, f):
    col_w = 300
    gap = 28
    for i, story in enumerate(LOWER):
        x = MARGIN + i * (col_w + gap)
        draw_card(d, f, story, x, 790, col_w, 52, 23, 16)
    bx = MARGIN + 2 * (col_w + gap)
    bw = RIGHT - bx
    d.rectangle([bx, 790, bx + bw, 978], outline=PALETTE["ink"], width=2)
    title = f.at(f.sans_bold, 18)
    d.text((bx + 12, 800), "ALSO TODAY", font=title, fill=PALETTE["red"],
           anchor="la")
    item_font = f.at(f.serif, 16)
    y = 828
    for item in BRIEFS:
        y = set_text(d, item, item_font, bx + 12, y, bw - 24, 20) + 8


def draw_footer(d, f):
    rule(d, 986)
    small = f.at(f.sans, 12)
    for i, line in enumerate(FOOTER):
        d.text((MARGIN, 992 + i * 15), line, font=small,
               fill=PALETTE["grey"], anchor="la")


# ---------------------------------------------------------------------------
# Putting it together, and the way in and out
# ---------------------------------------------------------------------------


def draw_page():
    """Draw the whole page; returns a Pillow image."""
    from PIL import Image, ImageDraw, ImageFont

    faces = Typefaces(ImageFont)
    img = Image.new("RGB", (PAGE, PAGE), PALETTE["paper"])
    d = ImageDraw.Draw(img)
    draw_masthead(d, faces)
    draw_lead(d, faces)
    draw_middle(d, faces)
    draw_lower(d, faces)
    draw_footer(d, faces)
    return img


def use_fallback(out):
    """Copy the shipped frontpage.png when drawing is impossible."""
    base = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(base, "frontpage.png")
    if not os.path.isfile(shipped):
        raise SystemExit("cannot draw and no shipped frontpage.png to fall back to")
    shutil.copyfile(shipped, out)
    print("fallback: copied shipped frontpage.png to", out)


def build(out):
    try:
        page = draw_page()
    except (ImportError, RuntimeError, OSError) as err:
        print("drawing unavailable (%s); using fallback" % err)
        use_fallback(out)
        return
    page.save(out, format="PNG")


def main(argv):
    target = argv[1] if len(argv) > 1 else "/output/entry.png"
    folder = os.path.dirname(os.path.abspath(target))
    if folder:
        os.makedirs(folder, exist_ok=True)
    build(target)
    with open(target, "rb") as fh:
        data = fh.read()
    print("wrote %s (%d bytes) sha256=%s"
          % (target, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main(sys.argv)
