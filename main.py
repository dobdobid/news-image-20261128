#!/usr/bin/env python3
"""THE DAILY GLOBE -- 28 November 2026. Pure-stdlib newspaper renderer.

Draws a 1024x1024 newspaper front page using only the Python standard
library (zlib + struct for the PNG encoder, math for geometry) and writes
it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

No network, no third-party packages, no randomness: every run writes
byte-identical output.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (245, 236, 215)      # cream newsprint
INK = (22, 22, 22)           # body ink
BLACK = (12, 12, 12)         # masthead black
RED = (178, 34, 27)          # headline red / badges
WHITE = (255, 255, 255)
SKY_TOP = (224, 122, 32)     # dusk sky, top
SKY_MID = (240, 154, 53)     # dusk sky, middle
SKY_BOT = (246, 194, 94)     # dusk sky, bottom
MOUNTAIN = (35, 35, 43)      # dark ridge silhouettes
HALO = (246, 139, 31)        # explosion halo
RAY1 = (242, 109, 33)
RAY2 = (232, 93, 4)
CORE = (255, 207, 63)        # explosion core
SMOKE_EDGE = (88, 88, 88)
SMOKES = [(125, 125, 125), (138, 138, 138), (118, 118, 118), (107, 107, 107)]

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': ("....#", ".....", "...##", "....#", "....#", "....#", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".###.", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '*': (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    ',': (".....", ".....", ".....", ".....", "..##.", "..#..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".#...", "#...."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '\\': ("#....", "#....", ".#...", ".#...", "..#..", "..#..", "...#."),
    '^': ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '`': ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '{': ("...##", "..#..", "..#..", ".##..", "..#..", "..#..", "...##"),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    '}': (".##..", "..#..", "..#..", "..##.", "..#..", "..#..", ".##.."),
    '~': (".....", ".....", ".##.#", "#.#..", ".....", ".....", "....."),
}

# ------------------------------------------------------------------ canvas
buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def fill_rect(x, y, w, h, c):
    if w <= 0 or h <= 0:
        return
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def vgrad(x, y, w, h, stops):
    """Vertical gradient. stops: [(pos 0..1, (r, g, b)), ...]."""
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        col = stops[-1][1]
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
                col = tuple(round(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
                break
        fill_rect(x, yy, w, 1, col)


def fill_circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)


def ellipse_outline(cx, cy, rx, ry, c):
    steps = max(32, int(2 * math.pi * max(rx, ry)))
    for i in range(steps):
        a = 2 * math.pi * i / steps
        set_px(round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)), c)


def line(x0, y0, x1, y1, c, w=1):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        t = i / steps
        x = round(x0 + dx * t)
        y = round(y0 + dy * t)
        if w <= 1:
            set_px(x, y, c)
        else:
            fill_circle(x, y, w // 2, c)


def fill_polygon(pts, c):
    ys = [p[1] for p in pts]
    y0, y1 = min(ys), max(ys)
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, ya = pts[i]
            x1, yb = pts[(i + 1) % n]
            if ya == yb:
                continue
            if min(ya, yb) <= y < max(ya, yb):
                xs.append(x0 + (y - ya) * (x1 - x0) / (yb - ya))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa = int(math.ceil(xs[i]))
            xb = int(math.floor(xs[i + 1]))
            fill_rect(xa, y, xb - xa + 1, 1, c)


# --------------------------------------------------------------------- text
def normalize(s):
    return (s.replace("\u2019", "'").replace("\u2018", "'")
             .replace("\u2014", "-").replace("\u2013", "-")
             .replace("\u201c", '"').replace("\u201d", '"'))


def _draw_glyph(x, y, ch, scale, c):
    g = FONT.get(ch)
    if g is None:
        return
    for r in range(7):
        row = g[r]
        for col in range(5):
            if row[col] == '#':
                fill_rect(x + col * scale, y + r * scale, scale, scale, c)


def draw_text(x, y, s, scale, c, bold=False):
    """Draw text at scale; bold draws the string twice, 1 px apart."""
    s = normalize(s)
    cx = x
    for ch in s:
        _draw_glyph(cx, y, ch, scale, c)
        if bold:
            _draw_glyph(cx + 1, y, ch, scale, c)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(normalize(s)) * 6 * scale


def wrap(s, maxw, scale):
    words = normalize(s).split(' ')
    lines = []
    cur = ''
    for w_ in words:
        trial = (cur + ' ' + w_).strip()
        if text_w(trial, scale) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, maxw, scale, c, leading, bold=False):
    for ln in wrap(s, maxw, scale):
        draw_text(x, y, ln, scale, c, bold)
        y += leading
    return y


def num_badge(cx, cy, label, r=14):
    fill_circle(cx, cy, r, RED)
    tw = text_w(label, 2)
    draw_text(cx - tw // 2, cy - 7, label, 2, WHITE, bold=True)


# --------------------------------------------------------------------- hero
def hero(x, y, w, h):
    vgrad(x, y, w, h, [(0.0, SKY_TOP), (0.55, SKY_MID), (1.0, SKY_BOT)])
    # mountain ridges
    fill_polygon([(x, y + h), (x + 170, y + 58), (x + 340, y + h)], MOUNTAIN)
    fill_polygon([(x + 520, y + h), (x + 660, y + 42), (x + w, y + h)], MOUNTAIN)
    # drifting smoke
    for (sx, sy, r, c) in [(368, 332, 15, SMOKES[0]),
                            (418, 310, 19, SMOKES[1]),
                            (472, 326, 14, SMOKES[2]),
                            (512, 348, 10, SMOKES[3])]:
        fill_circle(sx, sy, r + 1, SMOKE_EDGE)
        fill_circle(sx, sy, r, c)
    # explosion burst
    ex, ey = 390, 378
    fill_circle(ex, ey, 32, HALO)
    for i in range(16):
        ang = 2 * math.pi * i / 16
        ln = 72 if i % 2 == 0 else 56
        line(ex, ey,
             round(ex + ln * math.cos(ang)), round(ey + ln * math.sin(ang)),
             RAY1 if i % 2 == 0 else RAY2, w=5)
    fill_circle(ex, ey, 19, CORE)
    # frame
    fill_rect(x, y, w, 2, INK)
    fill_rect(x, y + h - 2, w, 2, INK)
    fill_rect(x, y, 2, h, INK)
    fill_rect(x + w - 2, y, 2, h, INK)
    # caption bar
    fill_rect(x, y + h - 28, w, 28, BLACK)
    draw_text(x + 12, y + h - 20,
              "Asadabad, Kunar province - the blast on Saturday morning",
              2, WHITE)


# --------------------------------------------------------------------- page
def draw_page():
    # masthead
    fill_rect(0, 0, W, 94, BLACK)
    fill_circle(200, 47, 28, WHITE)
    ellipse_outline(200, 47, 11, 26, INK)
    ellipse_outline(200, 47, 26, 11, RED)
    fill_rect(174, 46, 52, 2, INK)
    draw_text(250, 22, "THE DAILY GLOBE", 7, WHITE, bold=True)
    fill_rect(0, 94, W, 6, RED)
    # dateline
    draw_text(40, 108, "SATURDAY 28 NOVEMBER 2026", 2, RED, bold=True)
    draw_text(984 - text_w("WORLD EDITION", 2), 108, "WORLD EDITION", 2, INK, bold=True)
    fill_rect(40, 132, 944, 2, INK)
    # top story
    fill_rect(40, 144, 128, 28, RED)
    draw_text(50, 151, "TOP STORY", 2, WHITE, bold=True)
    draw_text(180, 148, "AFGHANISTAN", 2, RED, bold=True)
    y = 182
    for ln in wrap("Blast at explosives depot kills seven pupils in Kunar", 944, 5):
        draw_text(40, y, ln, 5, INK, bold=True)
        y += 44
    # hero picture
    hero(40, 280, 944, 170)
    # lead body, two columns
    draw_para(40, 462,
              "Seven pupils were killed and up to 99 people were injured when "
              "a depot storing mining explosives beside a middle school exploded "
              "in Asadabad, in eastern Kunar province.",
              460, 2, INK, 18)
    draw_para(524, 462,
              "Officials blamed negligence at the depot, and warned the toll "
              "may rise.",
              460, 2, INK, 18)
    fill_rect(40, 564, 944, 2, INK)
    # story 02 -- Ukraine war
    num_badge(54, 590, "02")
    draw_text(76, 583, "UKRAINE WAR", 2, RED, bold=True)
    y = 612
    for ln in wrap("Russia says it downed 1,246 drones in a night as Kyiv "
                   "offers Black Sea truce", 944, 3):
        draw_text(40, y, ln, 3, INK, bold=True)
        y += 26
    draw_para(40, 672,
              "Russia's Defence Ministry said its air defences shot down 1,246 "
              "Ukrainian drones overnight, including more than 400 headed towards "
              "Moscow - a record claim that could not be independently verified. "
              "Ukraine said Russia launched 162 drones, and Kyiv has proposed a "
              "Black Sea ceasefire to let food exports flow. Moscow has not yet "
              "replied.",
              944, 2, INK, 18)
    fill_rect(40, 774, 944, 2, INK)
    # stories 03 and 04, side by side
    num_badge(54, 800, "03")
    draw_text(76, 793, "TAIWAN", 2, RED, bold=True)
    num_badge(574, 800, "04")
    draw_text(596, 793, "KENYA", 2, RED, bold=True)
    y = 820
    for ln in wrap("Taiwan votes in local polls and nuclear referendum as "
                   "China sends warplanes", 500, 3):
        draw_text(40, y, ln, 3, INK, bold=True)
        y += 26
    y = 820
    for ln in wrap("Doomsday cult leader guilty over deaths of 123 followers",
                   424, 3):
        draw_text(560, y, ln, 3, INK, bold=True)
        y += 26
    draw_para(40, 904,
              "Taiwan's 22 cities and counties voted on Saturday, with a "
              "referendum on nuclear power, as China sent 33 warplanes and "
              "eight warships around the island.",
              500, 2, INK, 18)
    draw_para(560, 904,
              "A court in Mombasa found doomsday preacher Paul Mackenzie guilty "
              "of the manslaughter of 123 followers, whom he told to fast to "
              "death in Shakahola forest.",
              424, 2, INK, 18)
    # footer
    fill_rect(40, 1004, 944, 2, INK)
    draw_text(40, 1008, "Sources: AP, Reuters, RFE/RL, BBC | THE DAILY GLOBE",
              2, INK)


# ---------------------------------------------------------------------- png
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += buf[yy * W * 3:(yy + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    fill_rect(0, 0, W, H, PAPER)
    draw_page()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
