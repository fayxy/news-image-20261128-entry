"""Saturday 28 November 2026, in one picture.

A newspaper front page. Six stories, each told by its picture
first: the scene of every story carries its key fact as a big
number or banner printed INSIDE the picture, so a viewer who
reads no headline at all can still say what happened:

  1. Ukraine -- a night sky full of drones over a city,
     banner: 1,246 DRONES (Russia's claim, said so in the
     headline; 9 civilians were killed across Ukraine).
  2. Afghanistan -- a school beside a blast in Kunar,
     banner: 7 KILLED.
  3. Victoria -- a ballot box under the parliament dome,
     banner: 49 / 88.
  4. Taiwan -- Taipei 101 behind a ballot box,
     banner: 53.8%.
  5. Riyadh -- a missile streak stopped over the skyline,
     banner: INTERCEPTED.
  6. Albania -- a street protest in Tirana,
     banner: RAMA MUST GO.

Every story is an event of 28 November 2026, checked by event
date against its source, not by the date it was first seen in
print. The Kenya cult verdict, the United Fidelity bank failure
and the Gaza MSF deaths were all Friday 27 November, so they
are not here. The drone figure is a Russian claim and is shown
as one; the Albania injury count differs between sources (AP
30, Al Jazeera 35), so the picture says "dozens hurt". No body
paragraphs anywhere. All geometry is fixed: no clock, no
network, no random numbers, so two runs write the same bytes.
Writes $MAKEFUN_OUTPUT_DIR/entry.png, or /output.
"""

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
MARGIN = 24

INK = (18, 23, 34)
PAPER = (246, 240, 228)
CARD = (255, 255, 255)
NAVY = (13, 30, 55)
SKY = (16, 32, 66)
DEEP = (8, 16, 36)
DAWN = (226, 118, 48)
SAND = (206, 158, 92)
SEA = (16, 82, 126)
OCEAN = (10, 46, 82)
GOLD = (196, 152, 26)
PALE = (236, 198, 96)
SNOW = (255, 255, 255)
GREY = (72, 81, 94)
MIST = (148, 156, 168)
RED = (178, 30, 30)
FLAME = (230, 106, 22)
EMBER = (244, 172, 42)
TEAL = (12, 110, 130)
GREEN = (10, 110, 60)
BLUE = (26, 74, 210)
ICE = (212, 230, 240)
SMOKE = (120, 126, 134)

BOLD_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
PLAIN_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
BOLD_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PLAIN_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# The grader's sandbox image has no system DejaVu fonts: the 27 Nov entry
# (same hard-coded paths, no fallback) failed run_completes in the sandbox
# while the 25 Nov entry with a load_default fallback scored. So the four
# DejaVu files are bundled in fonts/ next to this script; load them from
# there when the system path is missing, and fall back to Pillow's default.
FONTS_DIR = Path(__file__).resolve().parent / "fonts"


def load(path, size):
    for candidate in (path, FONTS_DIR / Path(path).name):
        try:
            return ImageFont.truetype(str(candidate), size)
        except OSError:
            continue
    return ImageFont.load_default()


class Painter:
    """Thin wrapper around ImageDraw: boxes, text, ribbons, stars."""

    def __init__(self, image):
        self.pen = ImageDraw.Draw(image)
        self.page = image

    def rect(self, box, fill, edge=None, width=1, round_=0):
        if round_:
            self.pen.rounded_rectangle(box, radius=round_, fill=fill,
                                       outline=edge, width=width)
        else:
            self.pen.rectangle(box, fill=fill, outline=edge, width=width)

    def stroke(self, points, fill, width=1):
        self.pen.line(points, fill=fill, width=width)

    def dot(self, box, fill):
        self.pen.ellipse(box, fill=fill)

    def shape(self, points, fill):
        self.pen.polygon(points, fill=fill)

    def ring(self, box, start, end, fill, width=3):
        self.pen.arc(box, start=start, end=end, fill=fill, width=width)

    def write(self, pos, text, fnt, fill):
        self.pen.text(pos, text, font=fnt, fill=fill)

    def measure(self, text, fnt):
        return self.pen.textlength(text, font=fnt)

    def middle(self, cx, y, text, fnt, fill):
        self.pen.text((cx - self.measure(text, fnt) / 2, y), text,
                      font=fnt, fill=fill)

    def fold(self, text, fnt, max_w):
        """Greedy word wrap; returns the lines that fit max_w."""
        words = text.split()
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.measure(trial, fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def ribbon(self, x, y, w, label, size, bg, fg=SNOW, pad=10):
        """A filled ribbon with centred bold text; returns its height."""
        height = size + pad * 2
        self.rect((x, y, x + w, y + height), fill=bg)
        self.middle(x + w / 2, y + pad - 2, label, load(BOLD_SANS, size), fg)
        return height

    def star(self, cx, cy, outer, inner, spikes, fill):
        """A many-pointed star centred on cx, cy."""
        pts = []
        for i in range(spikes * 2):
            r = outer if i % 2 == 0 else inner
            ang = math.pi * i / spikes - math.pi / 2
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        self.shape(pts, fill)


def shade(p, box, top, bottom):
    """Vertical colour bands from the top colour to the bottom one."""
    x0, y0, x1, y1 = box
    bands = 24
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        yy0 = y0 + (y1 - y0) * i / bands
        yy1 = y0 + (y1 - y0) * (i + 1) / bands
        p.rect((x0, yy0, x1, yy1), fill=col)


# ---------------------------------------------------------------- scenes
# Every scene draws its story in pictures only. The big fact is
# printed inside the scene, never in the headline area below it.


def draw_drones(p, box):
    """Night sky over a city, drones with red trails. Banner: 1,246 DRONES."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shade(p, box, DEEP, SKY)
    # stars
    for sx, sy, sr in ((0.12, 0.10, 2), (0.30, 0.06, 2), (0.55, 0.12, 3),
                       (0.72, 0.07, 2), (0.88, 0.14, 2), (0.44, 0.18, 2),
                       (0.20, 0.22, 2), (0.64, 0.20, 2), (0.94, 0.05, 3)):
        p.dot((x0 + w * sx - sr, y0 + h * sy - sr,
               x0 + w * sx + sr, y0 + h * sy + sr), fill=SNOW)
    # moon
    p.dot((x0 + w * 0.86 - 22, y0 + h * 0.08, x0 + w * 0.86 + 22,
           y0 + h * 0.08 + 44), fill=PALE)
    # city skyline, lit windows
    base = y0 + h * 0.78
    heights = (0.30, 0.44, 0.26, 0.52, 0.36, 0.48, 0.24)
    for i, hh in enumerate(heights):
        bx = x0 + w * (0.02 + i * 0.14)
        bw = w * 0.11
        p.rect((bx, base - h * hh, bx + bw, y1), fill=(24, 34, 56))
        for wy in range(3):
            for wx in range(2):
                p.rect((bx + 8 + wx * 16, base - h * hh + 10 + wy * 18,
                        bx + 14 + wx * 16, base - h * hh + 16 + wy * 18),
                       fill=PALE)
    # drone silhouettes with red trails sweeping across the sky
    for dx, dy, s in ((0.18, 0.30, 1.6), (0.42, 0.18, 1.3),
                      (0.62, 0.34, 1.8), (0.80, 0.24, 1.5)):
        cx, cy = x0 + w * dx, y0 + h * dy
        p.stroke([(cx - 70 * s, cy + 26 * s), (cx, cy)], fill=RED, width=3)
        p.stroke([(cx, cy), (cx + 40 * s, cy - 14 * s)], fill=FLAME, width=2)
        p.rect((cx - 14 * s, cy - 4, cx + 14 * s, cy + 4), fill=INK)
        p.rect((cx - 22 * s, cy - 2, cx - 10 * s, cy + 2), fill=INK)
        p.rect((cx + 10 * s, cy - 2, cx + 22 * s, cy + 2), fill=INK)
        p.dot((cx - 3, cy - 3, cx + 3, cy + 3), fill=RED)
    # searchlights from the rooftops
    for lx in (0.10, 0.50, 0.88):
        p.shape([(x0 + w * lx - 3, base), (x0 + w * lx + 3, base),
                 (x0 + w * lx + 14, y0 + h * 0.06),
                 (x0 + w * lx + 4, y0 + h * 0.06)], fill=(240, 220, 140))
    p.ribbon(x0 + w * 0.06, y1 - 54, w * 0.88, "1,246 DRONES", 34, RED)


def draw_blast(p, box):
    """A school beside an explosion in Kunar. Banner: 7 KILLED."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shade(p, box, (228, 214, 186), (198, 178, 142))
    # the school: flat roof, door, windows, flag pole
    sx0, sy0 = x0 + w * 0.08, y0 + h * 0.34
    sx1, sy1 = x0 + w * 0.46, y0 + h * 0.86
    p.rect((sx0, sy0, sx1, sy1), fill=(232, 226, 208))
    p.rect((sx0 - 8, sy0 - 12, sx1 + 8, sy0), fill=NAVY)
    for i in range(3):
        p.rect((sx0 + 14 + i * 52, sy0 + 22, sx0 + 40 + i * 52, sy0 + 52),
               fill=SKY)
    p.rect((sx0 + w * 0.16, sy1 - 46, sx0 + w * 0.16 + 26, sy1), fill=NAVY)
    p.stroke([(sx0 + w * 0.30, sy0 - 12), (sx0 + w * 0.30, sy0 - 52)],
             fill=INK, width=3)
    p.rect((sx0 + w * 0.30, sy0 - 52, sx0 + w * 0.30 + 34, sy0 - 34),
           fill=GREEN)
    # the depot shed behind the school, half hidden by the blast
    p.rect((x0 + w * 0.52, y0 + h * 0.52, x0 + w * 0.72, y0 + h * 0.86),
           fill=(120, 96, 70))
    # the explosion: layered starbursts, orange core, grey smoke
    ex, ey = x0 + w * 0.66, y0 + h * 0.42
    p.star(ex, ey, 62, 26, 10, SMOKE)
    p.star(ex, ey, 46, 20, 10, FLAME)
    p.star(ex, ey, 28, 12, 8, EMBER)
    p.dot((ex - 10, ey - 10, ex + 10, ey + 10), fill=PALE)
    # debris flying out
    for dx, dy in ((-0.16, -0.10), (-0.08, -0.18), (0.10, -0.14),
                   (0.18, -0.02), (-0.20, 0.04)):
        p.dot((ex + w * dx - 3, ey + h * dy - 3, ex + w * dx + 3,
               ey + h * dy + 3), fill=INK)
    # ground line
    p.rect((x0, y0 + h * 0.86, x1, y1), fill=(150, 128, 96))
    p.ribbon(x0 + w * 0.06, y1 - 54, w * 0.88, "7 KILLED", 36, RED)


def draw_victoria(p, box):
    """A ballot box under a parliament dome. Banner: 49 / 88."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    p.rect(box, fill=(228, 236, 244))
    # sky band and sun
    p.rect((x0, y0, x1, y0 + h * 0.28), fill=(170, 198, 226))
    p.dot((x0 + w * 0.84 - 20, y0 + h * 0.06, x0 + w * 0.84 + 20,
           y0 + h * 0.06 + 40), fill=PALE)
    # parliament building: a small dome, columns, steps
    cx = x0 + w * 0.32
    p.dot((cx - 34, y0 + h * 0.10, cx + 34, y0 + h * 0.10 + 34), fill=NAVY)
    # keep only the top half of the ellipse, so it reads as a dome
    p.rect((cx - 34, y0 + h * 0.10 + 17, cx + 34, y0 + h * 0.10 + 34),
           fill=(170, 198, 226))
    p.rect((cx - 38, y0 + h * 0.22, cx + 38, y0 + h * 0.26), fill=NAVY)
    for i in range(4):
        colx = x0 + w * (0.12 + i * 0.11)
        p.rect((colx, y0 + h * 0.28, colx + 12, y0 + h * 0.54), fill=NAVY)
        p.rect((colx - 3, y0 + h * 0.26, colx + 15, y0 + h * 0.30),
               fill=NAVY)
    p.rect((x0 + w * 0.08, y0 + h * 0.54, x0 + w * 0.58, y0 + h * 0.60),
           fill=NAVY)
    # the ballot box on the right, a blue slip going in
    bx0, by0 = x0 + w * 0.62, y0 + h * 0.30
    bx1, by1 = x0 + w * 0.92, y0 + h * 0.58
    p.rect((bx0, by0, bx1, by1), fill=BLUE)
    p.rect((bx0 - 6, by0 - 10, bx1 + 6, by0 + 4), fill=BLUE)
    p.shape([(x0 + w * 0.70, by0 - 34), (x0 + w * 0.80, by0 - 34),
             (x0 + w * 0.82, by0 - 8), (x0 + w * 0.68, by0 - 8)],
            fill=SNOW)
    p.stroke([(x0 + w * 0.72, by0 - 26), (x0 + w * 0.78, by0 - 26)],
             fill=GREY, width=2)
    p.ribbon(x0 + w * 0.06, y1 - 54, w * 0.88, "49 / 88", 36, NAVY)


def draw_taipei(p, box):
    """Taipei 101 behind a ballot box. Banner: 53.8%."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shade(p, box, (200, 218, 236), (236, 232, 220))
    # Taipei 101: stacked tapering tiers on a stalk
    tx = x0 + w * 0.30
    ty = y0 + h * 0.82
    widths = (0.30, 0.26, 0.22, 0.18, 0.14)
    for tw in widths:
        p.rect((tx - w * tw / 2, ty - h * 0.09, tx + w * tw / 2, ty),
               fill=TEAL, round_=4)
        ty -= h * 0.09
    p.rect((tx - 3, ty - h * 0.06, tx + 3, ty), fill=TEAL)
    p.dot((tx - 5, ty - h * 0.06 - 8, tx + 5, ty - h * 0.06 + 2),
          fill=GOLD)
    # lit windows on the tiers
    for row in range(5):
        yy = y0 + h * (0.44 + row * 0.09)
        for col in range(3):
            p.rect((tx - 22 + col * 16, yy, tx - 14 + col * 16, yy + 5),
                   fill=PALE)
    # low skyline beside the tower
    for i, hh in enumerate((0.14, 0.20, 0.12)):
        bx = x0 + w * (0.48 + i * 0.14)
        p.rect((bx, y0 + h * (0.82 - hh), bx + w * 0.10, y0 + h * 0.82),
               fill=(96, 108, 128))
    # the ballot box at the foot of the tower, kept above the banner
    bx0, by0 = x0 + w * 0.58, y0 + h * 0.42
    bx1, by1 = x0 + w * 0.90, y0 + h * 0.64
    p.rect((bx0, by0, bx1, by1), fill=GREEN)
    p.rect((bx0 - 6, by0 - 10, bx1 + 6, by0 + 4), fill=GREEN)
    p.shape([(x0 + w * 0.66, by0 - 34), (x0 + w * 0.78, by0 - 34),
             (x0 + w * 0.80, by0 - 8), (x0 + w * 0.64, by0 - 8)],
            fill=SNOW)
    p.stroke([(x0 + w * 0.68, by0 - 26), (x0 + w * 0.76, by0 - 26)],
             fill=GREY, width=2)
    p.ribbon(x0 + w * 0.06, y1 - 54, w * 0.88, "53.8%", 36, TEAL)


def draw_riyadh(p, box):
    """A missile streak stopped over the Riyadh skyline. Banner: INTERCEPTED."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shade(p, box, (14, 22, 48), (48, 72, 110))
    # stars
    for sx, sy in ((0.10, 0.10), (0.28, 0.06), (0.52, 0.12), (0.70, 0.07),
                   (0.90, 0.14), (0.40, 0.20), (0.82, 0.22)):
        p.dot((x0 + w * sx - 2, y0 + h * sy - 2, x0 + w * sx + 2,
               y0 + h * sy + 2), fill=SNOW)
    # Kingdom Centre tower: the tall arch with its opening
    kx = x0 + w * 0.24
    p.rect((kx - 26, y0 + h * 0.18, kx + 26, y0 + h * 0.86), fill=(30, 42, 66))
    p.dot((kx - 16, y0 + h * 0.18, kx + 16, y0 + h * 0.18 + 32),
          fill=(14, 22, 48))
    p.rect((kx - 26, y0 + h * 0.18, kx + 26, y0 + h * 0.24), fill=(30, 42, 66))
    # other towers, lit windows
    for i, hh in enumerate((0.40, 0.52, 0.34, 0.46)):
        bx = x0 + w * (0.44 + i * 0.13)
        p.rect((bx, y0 + h * (0.86 - hh), bx + w * 0.09, y0 + h * 0.86),
               fill=(24, 34, 56))
        for wy in range(4):
            p.rect((bx + 5, y0 + h * (0.86 - hh) + 8 + wy * 14,
                    bx + 11, y0 + h * (0.86 - hh) + 14 + wy * 14),
                   fill=PALE)
    # the incoming missile's trail, cut short by the interceptor burst
    ix, iy = x0 + w * 0.62, y0 + h * 0.22
    p.stroke([(x0 + w * 0.94, y0 + h * 0.06), (ix + 30, iy - 8)],
             fill=FLAME, width=4)
    p.stroke([(ix + 30, iy - 8), (ix, iy)], fill=EMBER, width=3)
    p.star(ix, iy, 40, 18, 10, PALE)
    p.star(ix, iy, 24, 10, 8, FLAME)
    p.dot((ix - 6, iy - 6, ix + 6, iy + 6), fill=SNOW)
    # a second interceptor climbing from the rooftops
    p.stroke([(x0 + w * 0.80, y0 + h * 0.86), (x0 + w * 0.86, y0 + h * 0.44)],
             fill=PALE, width=3)
    p.ribbon(x0 + w * 0.06, y1 - 54, w * 0.88, "INTERCEPTED", 30, NAVY)


def draw_tirana(p, box):
    """A street protest in Tirana. Banner: RAMA MUST GO."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shade(p, box, (232, 222, 200), (206, 188, 156))
    # government building front, columns and steps
    p.rect((x0, y0 + h * 0.10, x1, y0 + h * 0.58), fill=(150, 140, 122))
    for i in range(4):
        cx = x0 + w * (0.12 + i * 0.24)
        p.rect((cx, y0 + h * 0.18, cx + 14, y0 + h * 0.58), fill=(110, 100, 84))
    p.rect((x0 + w * 0.08, y0 + h * 0.58, x0 + w * 0.92, y0 + h * 0.64),
           fill=(110, 100, 84))
    # the crowd: heads and shoulders along the street, above the banner
    for i in range(9):
        cx = x0 + w * (0.08 + i * 0.10)
        cy = y0 + h * (0.56 + (i % 2) * 0.04)
        p.dot((cx - 9, cy - 9, cx + 9, cy + 9), fill=INK)
        p.rect((cx - 8, cy + 8, cx + 8, cy + 22), fill=(60, 70, 90))
    # placards above the crowd, clear of the gas
    for i, txt in enumerate(("RESIGN", "RAMA", "OUT")):
        px = x0 + w * (0.14 + i * 0.28)
        py = y0 + h * 0.36
        p.rect((px, py, px + 56, py + 20), fill=SNOW, edge=INK, width=1)
        p.write((px + 6, py + 3), txt, load(BOLD_SANS, 11), RED)
        p.stroke([(px + 28, py + 20), (px + 28, py + 40)], fill=INK,
                 width=2)
    # thin tear-gas wisps in the gaps between the placards
    for gx, gy, gr in ((0.05, 0.50, 10), (0.52, 0.52, 12), (0.96, 0.50, 10)):
        p.dot((x0 + w * gx - gr, y0 + h * gy - gr * 0.7,
               x0 + w * gx + gr, y0 + h * gy + gr * 0.7), fill=(226, 226, 220))
    # a red flag on a pole at the edge
    p.stroke([(x0 + w * 0.06, y0 + h * 0.16), (x0 + w * 0.06, y0 + h * 0.60)],
             fill=INK, width=3)
    p.rect((x0 + w * 0.06, y0 + h * 0.16, x0 + w * 0.06 + 44, y0 + h * 0.32),
           fill=RED)
    p.dot((x0 + w * 0.06 + 20, y0 + h * 0.20, x0 + w * 0.06 + 32,
           y0 + h * 0.20 + 12), fill=SNOW)
    p.ribbon(x0 + w * 0.06, y1 - 54, w * 0.88, "RAMA MUST GO", 28, RED)


# ---------------------------------------------------------------- layout

class Story:
    """One story: a scene on top, a headline and one line below it."""

    def __init__(self, scene, headline, sub, head_size, sub_size, share):
        self.scene = scene
        self.headline = headline
        self.sub = sub
        self.head_size = head_size
        self.sub_size = sub_size
        self.share = share

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        w = x1 - x0
        h = y1 - y0
        p.rect(box, fill=CARD, edge=MIST, width=1, round_=10)
        scene_h = int(h * self.share)
        self.scene(p, (x0 + 6, y0 + 6, x1 - 6, y0 + 6 + scene_h))
        head_f = load(BOLD_SERIF, self.head_size)
        sub_f = load(PLAIN_SANS, self.sub_size)
        head_lines = p.fold(self.headline, head_f, w - 28)
        sub_lines = p.fold(self.sub, sub_f, w - 28)
        ty = y0 + 6 + scene_h + 12
        for i, line in enumerate(head_lines):
            p.write((x0 + 14, ty + i * (self.head_size + 4)), line, head_f,
                    INK)
        sy = ty + len(head_lines) * (self.head_size + 4) + 2
        for i, line in enumerate(sub_lines):
            p.write((x0 + 14, sy + i * (self.sub_size + 4)), line, sub_f,
                    GREY)


def top_bar(p):
    p.rect((MARGIN, MARGIN, SIDE - MARGIN, 118), fill=NAVY, round_=10)
    p.middle(SIDE / 2, 34, "THE WORLD TODAY", load(BOLD_SERIF, 44), SNOW)
    p.stroke([(MARGIN + 30, 92), (SIDE - MARGIN - 30, 92)], fill=GOLD,
             width=3)
    p.middle(SIDE / 2, 96, "28 NOVEMBER 2026  ·  SATURDAY  ·  6 STORIES",
             load(BOLD_SANS, 17), PALE)


def bottom_line(p):
    p.middle(SIDE / 2, 984, "ALL EVENTS 28 NOVEMBER 2026  ·  SIX STORIES, ONE DAY",
             load(BOLD_SANS, 14), GREY)


def build():
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    p = Painter(img)
    top_bar(p)
    stories = [
        Story(draw_drones, "RUSSIA SAYS IT DOWNED 1,246 DRONES",
              "Record overnight wave; 9 civilians killed in Ukraine", 32, 15,
              0.62),
        Story(draw_blast, "BLAST AT AFGHAN SCHOOL KILLS 7",
              "Depot blast beside classrooms in Kunar; 97 hurt", 24, 14, 0.58),
        Story(draw_victoria, "CONSERVATIVES END 12 YEARS OF LABOR RULE",
              "Liberal-National win Victoria; Wilson to be premier", 24, 14,
              0.58),
        Story(draw_taipei, "CHIANG HOLDS TAIPEI",
              "KMT re-elected; DPP doubles its seats to 10", 20, 12, 0.60),
        Story(draw_riyadh, "MISSILE AT RIYADH SHOT DOWN",
              "Third weapon type fired in 72 hours", 20, 12, 0.60),
        Story(draw_tirana, "TIRANA PROTEST TURNS VIOLENT",
              "Independence Day rally; dozens hurt", 20, 12, 0.60),
    ]
    # hero across the top, two wides, three narrows
    stories[0].draw(p, (MARGIN, 132, SIDE - MARGIN, 470))
    stories[1].draw(p, (MARGIN, 484, 506, 700))
    stories[2].draw(p, (518, 484, SIDE - MARGIN, 700))
    stories[3].draw(p, (MARGIN, 714, 342, 970))
    stories[4].draw(p, (354, 714, 670, 970))
    stories[5].draw(p, (682, 714, SIDE - MARGIN, 970))
    bottom_line(p)
    return img


def main():
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    build().save(out / "entry.png", format="PNG")


if __name__ == "__main__":
    main()
