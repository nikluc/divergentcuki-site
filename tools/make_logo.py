"""Pixel-art Divergent CuKi logo: a white beam enters a cookie and leaves as six rainbow arrows.

Draws on small pixel grids, then writes crisp SVGs (merged runs, shape-rendering crispEdges) and
PNG exports. Re-run after changing anything here:

    python tools/make_logo.py
    -> assets/mark.svg (beam + cookie + rays), assets/logo.svg (mark + DIVERGENT / CuKi wordmark),
       assets/icon.svg (square, for the favicon), assets/og.png (1200x630 share image),
       assets/icon-180.png, assets/icon-32.png
"""
import math, random, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

# ---- palette (brand: dough, chocolate, teal/orange from the S3-A mark; rainbow from the reference) ----
DOUGH, DOUGH_HI, DOUGH_LO, DOUGH_SPECK = "#e5a456", "#f6c77c", "#b86f2e", "#cf8a42"
OUTLINE, CHIP, CHIP_HI = "#4a2612", "#2e1a12", "#5c3a24"
BEAM = ["#5a6a8c", "#9fb4e6", "#dfe8ff", "#ffffff"]
RAYS = [("#ff3b5c", "#ff8aa0"), ("#ff8a1f", "#ffc07a"), ("#ffd93d", "#fff29a"),
        ("#3ee07a", "#a2f5c2"), ("#2fc4ff", "#9ee6ff"), ("#9b5cff", "#cfb0ff")]
SILVER = ["#ffffff", "#ffffff", "#eef2fb", "#dbe2f2", "#c3cde3", "#a9b5d0", "#8e9bbb"]
ORANGE = ["#ffd36b", "#ffc04d", "#ffaa3a", "#ff942b", "#ff7f1f", "#f56a16", "#e0560f"]


class Grid:
    def __init__(self, w, h):
        self.w, self.h, self.px = w, h, {}

    def set(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h and c:
            self.px[(x, y)] = c

    def get(self, x, y):
        return self.px.get((x, y))


def line(g, x0, y0, x1, y1, c, c_top=None):
    """2-pixel-thick line centred on (x0,y0)-(x1,y1); the upper row gets c_top (a light edge)."""
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(n + 1):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        top = math.floor(y - 1)
        g.set(math.floor(x), top, c_top or c)
        g.set(math.floor(x), top + 1, c)


def tri(g, a, b, c, col):
    xs, ys = [p[0] for p in (a, b, c)], [p[1] for p in (a, b, c)]
    def side(p, q, r): return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            p = (x + .5, y + .5)
            d1, d2, d3 = side(p, a, b), side(p, b, c), side(p, c, a)
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                g.set(x, y, col)


def draw_mark():
    W, H = 80, 40
    g = Grid(W, H)
    cx, cy, r = 40, 20, 11.5
    # rainbow arrows fan out from behind the cookie
    ends = [(74, 4), (76, 11), (77, 18), (77, 24), (76, 31), (74, 37)]
    for (ex, ey), (col, hi) in zip(ends, RAYS):
        dx, dy = ex - cx, ey - cy
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        bx, by = ex - ux * 6, ey - uy * 6  # arrowhead base
        line(g, cx, cy, bx + ux, by + uy, col, hi)
        tri(g, (ex, ey), (bx + nx * 3.6, by + ny * 3.6), (bx - nx * 3.6, by - ny * 3.6), col)
    # white beam in from the left, fading tail, arrowhead touching the cookie
    tip = 29
    for x in range(1, tip - 5):
        stage = min(3, x * 4 // (tip - 5))
        for y in (19, 20, 21):
            if stage == 0 and (x + y) % 2: continue  # dithered tail
            g.set(x, y, BEAM[stage] if y == 20 else BEAM[max(0, stage - 1)])
    tri(g, (tip + 1, 20.5), (tip - 6, 15.5), (tip - 6, 25.5), "#ffffff")
    for x in range(tip - 5, tip - 1): g.set(x, 20, "#ffffff")
    for x in range(4, tip - 6, 3): g.set(x, 17 if x % 2 else 23, "#3c4a6b")  # glow specks
    # cookie: outline, light from the top left, speckles, chips
    rnd = random.Random(7)
    for y in range(H):
        for x in range(W):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if d <= r:
                if d > r - 1.1:
                    g.set(x, y, OUTLINE); continue
                light = (-(x - cx) - (y - cy)) / r
                c = DOUGH_HI if light > .55 else DOUGH_LO if light < -.45 else DOUGH
                if c == DOUGH and rnd.random() < .06: c = DOUGH_SPECK
                g.set(x, y, c)
    for (x, y, w, h) in [(34, 13, 3, 2), (42, 11, 2, 2), (45, 17, 3, 3), (36, 20, 2, 2), (40, 24, 3, 2), (32, 25, 2, 2), (46, 24, 2, 2)]:
        for dx in range(w):
            for dy in range(h):
                g.set(x + dx, y + dy, CHIP)
        g.set(x, y, CHIP_HI)
        g.set(x + w, y + h - 1, DOUGH_LO)  # little shadow under each chip
    # crumbs flying off the impact
    for (x, y, c) in [(26, 9, DOUGH), (28, 6, DOUGH_LO), (24, 12, DOUGH_HI), (53, 7, DOUGH), (56, 10, DOUGH_LO),
                      (51, 4, DOUGH_HI), (27, 31, DOUGH_LO), (24, 28, DOUGH), (54, 33, DOUGH), (58, 30, DOUGH_LO),
                      (31, 35, DOUGH_HI), (49, 36, DOUGH_LO)]:
        g.set(x, y, c)
    for (x, y) in [(25, 9), (52, 4), (55, 33)]:
        g.set(x + 1, y, DOUGH_LO)
    # sparkles
    for (x, y) in [(65, 2), (8, 30), (63, 38), (19, 14)]:
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            g.set(x + dx, y + dy, "#ffffff" if (dx, dy) == (0, 0) else "#bcd2ff")
    return g


FONT = {
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "V": ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "u": ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "i": ["00100", "00000", "01100", "00100", "00100", "00100", "01110"],
}


def text(g, s, x0, y0, rows, gap=1, bold=False):
    """bold = each lit pixel also lights the one to its right (chunky arcade letters)."""
    x = x0
    for ch in s:
        for yy, row in enumerate(FONT[ch]):
            for xx, bit in enumerate(row):
                if bit == "1":
                    g.set(x + xx, y0 + yy, rows[yy])
                    if bold: g.set(x + xx + 1, y0 + yy, rows[yy])
        x += 5 + gap + (1 if bold else 0)
    return x - gap


def text_width(s, gap=1, bold=False):
    return len(s) * (5 + gap + (1 if bold else 0)) - gap


def draw_logo(mark):
    W = 80
    g = Grid(W, 64)
    for (x, y), c in mark.px.items(): g.set(x, y, c)
    s1, s2 = "DIVERGENT", "CuKi"
    w1 = text_width(s1, gap=2, bold=True)
    if w1 > W:  # the bold word is wider than the mark: widen the canvas, mark centred
        g2 = Grid(w1 + 4, 64); off = (g2.w - W) // 2
        for (x, y), c in mark.px.items(): g2.set(x + off, y, c)
        g, W = g2, g2.w
    # drop shadow under the letters, then the letters
    for (dx, dy, rows) in [(1, 1, ["#1a1030"] * 7), (0, 0, SILVER)]:
        text(g, s1, (W - w1) // 2 + dx, 44 + dy, rows, gap=2, bold=True)
    w2 = text_width(s2, gap=2)
    x2 = (W - w2) // 2
    for (dx, dy, rows) in [(1, 1, ["#3a1a08"] * 7), (0, 0, ORANGE)]:
        text(g, s2, x2 + dx, 55 + dy, rows, gap=2)
    # orange rules either side of CuKi, fading outwards
    for i, x in enumerate(range(x2 - 4, x2 - 26, -1)):
        if i < 14 or i % 2 == 0: g.set(x, 59, ORANGE[3] if i < 8 else ORANGE[6])
    for i, x in enumerate(range(x2 + w2 + 3, x2 + w2 + 25)):
        if i < 14 or i % 2 == 0: g.set(x, 59, ORANGE[3] if i < 8 else ORANGE[6])
    return g


def crop(g, x0, y0, w, h):
    c = Grid(w, h)
    for (x, y), col in g.px.items():
        if x0 <= x < x0 + w and y0 <= y < y0 + h: c.set(x - x0, y - y0, col)
    return c


def svg(g, title):
    rects = []
    for y in range(g.h):
        x = 0
        while x < g.w:
            c = g.get(x, y)
            if not c: x += 1; continue
            x1 = x
            while x1 + 1 < g.w and g.get(x1 + 1, y) == c: x1 += 1
            rects.append(f'<rect x="{x}" y="{y}" width="{x1 - x + 1}" height="1" fill="{c}"/>')
            x = x1 + 1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g.w} {g.h}" shape-rendering="crispEdges" role="img" aria-label="{title}">'
            f'<title>{title}</title>' + "".join(rects) + "</svg>\n")


def png(g, scale, bg=None, size=None):
    img = Image.new("RGBA", (g.w * scale, g.h * scale), bg or (0, 0, 0, 0))
    for (x, y), c in g.px.items():
        rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        for dy in range(scale):
            for dx in range(scale):
                img.putpixel((x * scale + dx, y * scale + dy), rgb)
    if size:
        canvas = Image.new("RGBA", size, bg or (0, 0, 0, 0))
        canvas.paste(img, ((size[0] - img.width) // 2, (size[1] - img.height) // 2), img)
        img = canvas
    return img


def main():
    OUT.mkdir(exist_ok=True)
    mark = draw_mark()
    logo = draw_logo(mark)
    icon = crop(mark, 20, 0, 40, 40)
    (OUT / "mark.svg").write_text(svg(mark, "Divergent CuKi"), encoding="utf-8")
    (OUT / "logo.svg").write_text(svg(logo, "Divergent CuKi Studio"), encoding="utf-8")
    (OUT / "icon.svg").write_text(svg(icon, "Divergent CuKi"), encoding="utf-8")
    png(logo, 8, bg=(12, 8, 32, 255), size=(1200, 630)).convert("RGB").save(OUT / "og.png")
    png(icon, 4, bg=(12, 8, 32, 255), size=(180, 180)).convert("RGB").save(OUT / "icon-180.png")
    png(crop(mark, 24, 4, 32, 32), 1, bg=(12, 8, 32, 255)).save(OUT / "icon-32.png")
    png(logo, 6, bg=(12, 8, 32, 255)).save(ROOT / "tools" / "logo-preview.png")
    print("logo grid", logo.w, "x", logo.h, "-> assets/")


if __name__ == "__main__":
    main()
