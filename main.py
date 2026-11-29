#!/usr/bin/env python3
"""Draw the front page of THE DAILY GLOBE for Saturday 28 November 2026.

A bold, high-contrast front page built to stand out at a glance: a black
masthead band with a globe mark on warm cream paper, one dominant lead
story with a large full-width hero illustration, red story badges, and a
clear hierarchy. Four real world-news stories from 28 November 2026.

Writes 1024x1024 PNG to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
Only Pillow is used; fonts fall back gracefully if DejaVu is missing.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
CONTENT = W - 2 * MARGIN

PAPER = (247, 240, 220)
INK = (20, 20, 20)
RED = (178, 34, 34)
BLACK_BAND = (17, 17, 17)
GREY = (105, 100, 90)
WHITE = (255, 255, 255)
BURST = (232, 110, 20)
BURST_CORE = (255, 205, 66)
SMOKE = (120, 118, 112)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(paths, size):
    """Try each path in turn; fall back to Pillow's built-in font."""
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def serif(size):
    return load_font([SERIF], size)


def serif_bold(size):
    return load_font([SERIF_BOLD], size)


def serif_italic(size):
    return load_font([SERIF_ITALIC], size)


def sans(size):
    return load_font([SANS], size)


def sans_bold(size):
    return load_font([SANS_BOLD], size)


def wrap(draw, text, font, width):
    """Split text into lines that fit `width` pixels."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, font, fill=INK, leading=None):
    """Draw wrapped lines; return the y below the last line."""
    if leading is None:
        leading = int(font.size * 1.32)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_headline(draw, text, x, y, width, size, max_lines=3):
    """Draw a bold serif headline, wrapped; return y below it."""
    font = serif_bold(size)
    lines = wrap(draw, text, font, width)[:max_lines]
    return draw_lines(draw, lines, x, y, font, leading=int(size * 1.12))


def draw_body(draw, text, x, y, width, size=18):
    """Draw a serif body paragraph; return y below it."""
    font = serif(size)
    lines = wrap(draw, text, font, width)
    return draw_lines(draw, lines, x, y, font, leading=int(size * 1.34))


def draw_rule(draw, y, weight=1, x0=None, x1=None, fill=INK):
    x0 = MARGIN if x0 is None else x0
    x1 = W - MARGIN if x1 is None else x1
    draw.rectangle([x0, y, x1, y + weight - 1], fill=fill)
    return y + weight


def draw_badge(draw, number, x, y, r=14):
    """Red circle with a white story number; return x past the badge."""
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    font = sans_bold(16)
    label = str(number)
    tw = draw.textlength(label, font=font)
    th = font.size
    draw.text((x + r - tw / 2, y + r - th / 2 - 1), label, font=font,
              fill=WHITE)
    return x + 2 * r


def draw_globe(draw, cx, cy, r):
    """White globe mark: circle, meridian ellipse, equator line."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=3)
    draw.ellipse([cx - int(r * 0.45), cy - r, cx + int(r * 0.45), cy + r],
                 outline=WHITE, width=2)
    draw.line([cx - r, cy, cx + r, cy], fill=WHITE, width=2)
    draw.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340,
             fill=RED, width=4)


def draw_hero(draw, x, y, w, h):
    """Large hero illustration: dusk sky, dark ridges, a huge blast."""
    # dusk gradient sky, in horizontal bands
    top = (214, 82, 32)
    mid = (238, 148, 58)
    low = (250, 208, 120)
    bands = 24
    for i in range(bands):
        t = i / (bands - 1)
        if t < 0.5:
            f = t / 0.5
            c = tuple(int(top[k] + (mid[k] - top[k]) * f) for k in range(3))
        else:
            f = (t - 0.5) / 0.5
            c = tuple(int(mid[k] + (low[k] - mid[k]) * f) for k in range(3))
        y0 = y + int(h * i / bands)
        y1 = y + int(h * (i + 1) / bands)
        draw.rectangle([x, y0, x + w, y1], fill=c)
    # far ridge, then near ridge
    base = y + h
    draw.polygon([(x, base), (x + w * 0.22, y + h * 0.42),
                  (x + w * 0.48, base)], fill=(58, 56, 62))
    draw.polygon([(x + w * 0.42, base), (x + w * 0.70, y + h * 0.30),
                  (x + w, base)], fill=(38, 38, 44))
    # the blast: long rays, bright core, smoke above
    bx, by = x + int(w * 0.36), y + int(h * 0.52)
    for angle in range(0, 360, 18):
        rad = math.radians(angle)
        tip = (bx + int(72 * math.cos(rad)), by + int(72 * math.sin(rad)))
        midp = (bx + int(28 * math.cos(rad + 0.17)),
                by + int(28 * math.sin(rad + 0.17)))
        draw.line([bx, by, tip], fill=BURST, width=7)
        draw.line([bx, by, midp], fill=BURST_CORE, width=4)
    draw.ellipse([bx - 22, by - 22, bx + 22, by + 22], fill=BURST_CORE,
                 outline=BURST, width=4)
    for sx, sy, sr in [(bx - 52, by - 62, 17), (bx - 2, by - 78, 21),
                       (bx + 52, by - 58, 15), (bx + 88, by - 30, 11)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=SMOKE,
                     outline=(70, 68, 64), width=2)
    # caption strip
    draw.rectangle([x, base - 28, x + w, base], fill=(17, 17, 17))
    cap = serif_italic(15)
    draw.text((x + 10, base - 23),
              "Asadabad, Kunar province - the blast on Saturday morning",
              font=cap, fill=WHITE)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- Masthead: black band, globe mark, white title, red rule ----
    draw.rectangle([0, 0, W, 96], fill=BLACK_BAND)
    mast = serif_bold(62)
    title = "THE DAILY GLOBE"
    tw = draw.textlength(title, font=mast)
    glyph_r = 24
    total = 2 * glyph_r + 16 + tw
    start_x = (W - total) / 2
    draw_globe(draw, start_x + glyph_r, 48, glyph_r)
    draw.text((start_x + 2 * glyph_r + 16, 18), title, font=mast,
              fill=WHITE)
    draw.rectangle([0, 96, W, 102], fill=RED)

    # ---- Dateline ----
    y = 112
    dateline = sans_bold(19)
    left = "SATURDAY 28 NOVEMBER 2026"
    right = "WORLD EDITION"
    draw.text((MARGIN, y), left, font=dateline, fill=RED)
    rw = draw.textlength(right, font=dateline)
    draw.text((W - MARGIN - rw, y), right, font=dateline, fill=INK)
    y += 28
    y = draw_rule(draw, y, weight=2)

    # ---- Lead story ----
    y += 10
    tag_font = sans_bold(17)
    tag = "TOP STORY"
    tag_w = draw.textlength(tag, font=tag_font) + 20
    draw.rectangle([MARGIN, y, MARGIN + tag_w, y + 28], fill=RED)
    draw.text((MARGIN + 10, y + 5), tag, font=tag_font, fill=WHITE)
    kick = sans_bold(20)
    draw.text((MARGIN + tag_w + 12, y + 3), "AFGHANISTAN", font=kick,
              fill=RED)
    y += 38
    y = draw_headline(
        draw,
        "Blast at explosives depot kills seven pupils in Kunar",
        MARGIN, y, CONTENT, 46, max_lines=2)
    y += 6
    draw_hero(draw, MARGIN, y, CONTENT, 175)
    y += 175 + 10
    lead_a = (
        "Seven pupils were killed and up to 99 people were injured when a "
        "depot storing mining explosives beside a middle school exploded "
        "in Asadabad, in eastern Kunar province."
    )
    lead_b = (
        "Officials blamed negligence at the depot, and warned the toll "
        "may rise."
    )
    col_w = (CONTENT - 24) // 2
    end_a = draw_body(draw, lead_a, MARGIN, y, col_w, size=18)
    end_b = draw_body(draw, lead_b, MARGIN + col_w + 24, y, col_w, size=18)
    y = max(end_a, end_b) + 6

    # ---- Story 2: drone battle ----
    y = draw_rule(draw, y, weight=2)
    y += 8
    bx = draw_badge(draw, "02", MARGIN, y)
    draw.text((bx + 10, y + 2), "UKRAINE WAR", font=sans_bold(20), fill=RED)
    y += 36
    y = draw_headline(
        draw,
        "Russia says it downed 1,246 drones in a night as Kyiv offers Black Sea truce",
        MARGIN, y, CONTENT, 30, max_lines=2)
    y += 5
    body2 = (
        "Russia's Defence Ministry said its air defences shot down 1,246 "
        "Ukrainian drones overnight, including more than 400 headed towards "
        "Moscow \u2014 a record claim that could not be independently "
        "verified. Ukraine said Russia launched 162 drones, and Kyiv has "
        "proposed a Black Sea ceasefire to let food exports flow. Moscow "
        "has not yet replied."
    )
    y = draw_body(draw, body2, MARGIN, y, CONTENT, size=18)
    y += 4

    # ---- Bottom row: Taiwan and Kenya ----
    y = draw_rule(draw, y, weight=2)
    y += 8
    left_x = MARGIN
    right_x = MARGIN + col_w + 24

    bx = draw_badge(draw, "03", left_x, y)
    draw.text((bx + 10, y + 2), "TAIWAN", font=sans_bold(19), fill=RED)
    y3 = y + 34
    y3 = draw_headline(
        draw,
        "Taiwan votes in local polls and nuclear referendum as China sends warplanes",
        left_x, y3, col_w, 23, max_lines=3)
    y3 += 4
    body3 = (
        "Taiwan's 22 cities and counties voted on Saturday, with a "
        "referendum on nuclear power, as China sent 33 warplanes and "
        "eight warships around the island."
    )
    y3 = draw_body(draw, body3, left_x, y3, col_w, size=16)

    bx = draw_badge(draw, "04", right_x, y)
    draw.text((bx + 10, y + 2), "KENYA", font=sans_bold(19), fill=RED)
    y4 = y + 34
    y4 = draw_headline(
        draw,
        "Doomsday cult leader guilty over deaths of 123 followers",
        right_x, y4, col_w, 23, max_lines=3)
    y4 += 4
    body4 = (
        "A court in Mombasa found doomsday preacher Paul Mackenzie guilty "
        "of the manslaughter of 123 followers, whom he told to fast to "
        "death in Shakahola forest."
    )
    y4 = draw_body(draw, body4, right_x, y4, col_w, size=16)

    y = max(y3, y4) + 6

    # ---- Footer ----
    y = draw_rule(draw, y, weight=2)
    y += 5
    foot = sans(13)
    draw.text((MARGIN, y),
              "Sources: AP, Reuters, RFE/RL, BBC  |  THE DAILY GLOBE",
              font=foot, fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, "PNG")
    size = os.path.getsize(out_path)
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]}, {size} bytes)")


if __name__ == "__main__":
    main()
