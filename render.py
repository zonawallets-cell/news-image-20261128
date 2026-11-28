#!/usr/bin/env python3
"""Render the 28 November 2026 world-news front page to entry.png.

Deterministic: no clock, no network, no randomness. Pure PIL drawing.
Layout: masthead, lead story with illustration, three stories in the right
column, a schematic world map with numbered pins, six more stories in a
two-column grid, an ALSO TODAY band, and a footer. 1024x1024, <= 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 28)
NAVY = (18, 38, 74)
NAVY_LIGHT = (34, 64, 112)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
GREY = (110, 108, 100)
MAP_LAND = (214, 206, 188)
MAP_SEA = (226, 233, 238)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, w, number, headline, body, head_size=17, body_size=13,
          max_head_lines=2, max_body_lines=2, head_color=INK):
    """One numbered story block. Returns the y just below the block."""
    num_f = F_SANS_B(13)
    draw.text((x, y), str(number), font=num_f, fill=RED)
    num_w = draw.textlength(str(number), font=num_f)
    hx = x + num_w + 8
    hf = F_SANS_B(head_size)
    lines = wrap(draw, headline, hf, w - (hx - x))[:max_head_lines]
    yy = y
    for ln in lines:
        draw.text((hx, yy), ln, font=hf, fill=head_color)
        yy += head_size + 4
    bf = F_SANS(body_size)
    blines = wrap(draw, body, bf, w)[:max_body_lines]
    yy += 2
    for ln in blines:
        draw.text((x, yy), ln, font=bf, fill=(52, 52, 56))
        yy += body_size + 4
    return yy


def draw_lead_scene(draw, x0, y0, x1, y1):
    """Night blast scene: dark sky, explosion glow, school + mountains."""
    draw.rectangle([x0, y0, x1, y1], fill=(16, 22, 44))
    # stars
    for sx, sy in [(40, 18), (120, 40), (210, 14), (300, 44), (380, 20),
                   (460, 38), (90, 70), (250, 64), (420, 70), (170, 30)]:
        draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                     fill=(220, 220, 200))
    # mountains
    draw.polygon([(x0, y1), (x0 + 90, y1 - 90), (x0 + 190, y1),
                  (x0 + 300, y1 - 110), (x0 + 420, y1), (x0 + 536, y1 - 70),
                  (x1, y1)], fill=(28, 38, 66))
    # smoke (behind the glow)
    for sx, sy, sr in [(150, 66, 24), (180, 48, 28), (360, 60, 26),
                       (395, 76, 20)]:
        draw.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr],
                     fill=(90, 88, 92))
    # explosion glow
    cx, cy = x0 + 268, y0 + 118
    for r, col in [(86, (226, 110, 20)), (62, (240, 150, 40)),
                   (40, (250, 196, 70)), (22, (255, 230, 140))]:
        draw.ellipse([cx - r, cy - r, cx + r, cy - r + 40], fill=col)
    # school building silhouette
    draw.rectangle([x0 + 30, y1 - 62, x0 + 150, y1], fill=(10, 14, 30))
    draw.rectangle([x0 + 160, y1 - 44, x0 + 250, y1], fill=(12, 16, 34))
    for wx in range(x0 + 44, x0 + 140, 24):
        draw.rectangle([wx, y1 - 48, wx + 12, y1 - 30], fill=(250, 196, 70))
    draw.rectangle([x0 + 176, y1 - 32, x0 + 234, y1 - 14], fill=(250, 196, 70))
    # ground line
    draw.rectangle([x0, y1 - 4, x1, y1], fill=(8, 10, 22))


def draw_map(draw, x0, y0, x1, y1, pins):
    """Schematic world map: sea, rough continent blobs, numbered pins.

    Continents and pins are laid out in a virtual 976x180 space and scaled
    vertically into the band, so nothing is drawn outside the box.
    """
    draw.rectangle([x0, y0, x1, y1], fill=MAP_SEA)
    draw.rectangle([x0, y0, x1, y1], outline=NAVY, width=2)
    sy = (y1 - y0) / 180.0

    def pt(px, py):
        return (x0 + px, y0 + py * sy)

    # rough continents as polygons (equirectangular-ish, schematic)
    continents = [
        # North America
        [(60, 22), (150, 8), (210, 20), (200, 55), (150, 70), (90, 60),
         (55, 42)],
        # South America
        [(150, 92), (200, 88), (215, 120), (185, 165), (160, 140)],
        # Europe
        [(430, 22), (480, 12), (505, 30), (480, 52), (440, 48)],
        # Africa
        [(435, 62), (500, 58), (520, 90), (495, 140), (460, 128), (438, 95)],
        # Asia
        [(520, 14), (640, 6), (760, 18), (800, 45), (740, 70), (660, 78),
         (580, 66), (525, 45)],
        # SE Asia / Indonesia
        [(700, 84), (760, 80), (770, 96), (710, 100)],
        # Australia
        [(730, 118), (800, 112), (812, 138), (745, 142)],
    ]
    for poly in continents:
        draw.polygon([pt(px, py) for px, py in poly], fill=MAP_LAND,
                     outline=(150, 142, 122))
    # graticule
    for gx in range(x0 + 80, x1, 80):
        draw.line([gx, y0, gx, y1], fill=(200, 208, 214), width=1)
    for gy in range(y0 + 40, y1, 40):
        draw.line([x0, gy, x1, gy], fill=(200, 208, 214), width=1)
    for (px, py, num) in pins:
        cx, cy = pt(px, py)
        draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED,
                     outline=(255, 255, 255), width=2)
        draw.text((cx, cy), str(num), font=F_SANS_B(11),
                  fill=(255, 255, 255), anchor="mm")
    draw.text((x0 + 8, y0 + 4), "THE DAY ON THE MAP — 10 flashpoints",
              font=F_SANS_B(13), fill=NAVY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 96], fill=NAVY)
    d.text((512, 12), "THE WORLD IN ONE DAY", font=F_SERIF_B(46),
           fill=(255, 255, 255), anchor="ma")
    d.text((512, 66), "SATURDAY, 28 NOVEMBER 2026", font=F_SANS_B(20),
           fill=GOLD, anchor="ma")
    d.line([24, 104, 1000, 104], fill=RED, width=3)
    d.line([24, 110, 1000, 110], fill=INK, width=1)

    # ---- lead story (left) ----
    lx0, lx1 = 24, 560
    draw_lead_scene(d, lx0, 122, lx1, 300)
    d.text((lx0, 306), "1  BLAST BESIDE AFGHAN SCHOOL",
           font=F_SANS_B(19), fill=INK)
    d.text((lx0, 332), "KILLS SEVEN STUDENTS",
           font=F_SANS_B(19), fill=INK)
    lead_body = ("An explosion at a depot storing mining explosives beside a "
                 "middle school in Asadabad, Kunar province, killed seven "
                 "students and hurt nearly 100 on Saturday morning.")
    yy = 362
    for ln in wrap(d, lead_body, F_SANS(13), lx1 - lx0)[:3]:
        d.text((lx0, yy), ln, font=F_SANS(13), fill=(52, 52, 56))
        yy += 17

    # ---- stories 2-4 (right column) ----
    rx0, rx1 = 584, 1000
    y = 122
    y = block(d, rx0, y, rx1 - rx0, 2,
              "Russia claims 1,246 drones downed in a night",
              "Moscow calls it a record; Kyiv says Russia fired 162 drones "
              "and offers a Black Sea ceasefire. Moscow has not replied.")
    y += 12
    d.line([rx0, y, rx1, y], fill=(200, 196, 184), width=1)
    y += 12
    y = block(d, rx0, y, rx1 - rx0, 3,
              "Houthi missile at Riyadh intercepted",
              "Saudi defences destroyed a cruise missile aimed at the "
              "capital — the third weapon type fired in 72 hours.")
    y += 12
    d.line([rx0, y, rx1, y], fill=(200, 196, 184), width=1)
    y += 12
    y = block(d, rx0, y, rx1 - rx0, 4,
              "Israeli strike kills two MSF staff in Gaza",
              "Two guards of Médecins Sans Frontières died outside a Gaza "
              "City clinic; the army acknowledged the strike.")
    d.line([24, 412, 1000, 412], fill=INK, width=2)

    # ---- map band ----
    pins = [(655, 45, 1), (560, 60, 3), (518, 55, 4), (535, 28, 2),
            (745, 50, 6), (775, 120, 5), (452, 30, 7), (478, 95, 8),
            (170, 115, 9), (690, 62, 10)]
    draw_map(d, 24, 424, 1000, 544, pins)
    d.line([24, 556, 1000, 556], fill=INK, width=2)

    # ---- stories 5-10, two columns ----
    col_w = 476
    grid = [
        (5, "Victoria turns: Labor out after 12 years",
         "Australia's conservatives won a landslide in Victoria; Premier "
         "Ben Carroll conceded and Jess Wilson becomes premier."),
        (6, "Taiwan votes as China sends warplanes",
         "Local elections across 22 cities and counties, plus a referendum "
         "on nuclear power, as 33 warplanes circled the island."),
        (7, "Spain votes Sunday in snap election",
         "Final polls put the conservative People's Party ahead of PM "
         "Sánchez's Socialists, with far-right Vox third."),
        (8, "Kenya cult leader guilty over 123 deaths",
         "Paul Mackenzie was convicted of the manslaughter of followers he "
         "told to fast to death in Shakahola forest."),
        (9, "Peru helicopter crash kills eight",
         "An Air Force helicopter went down in the VRAEM valley on a rescue "
         "mission; the pilot was the sole survivor."),
        (10, "Myanmar airstrike hits wedding, ~20 dead",
         "Witnesses say an airstrike on a wedding venue killed about 20 "
         "people, in the day's deadliest single attack after Kunar."),
    ]
    y0 = 568
    for i, (num, head, body) in enumerate(grid):
        col = i % 2
        row = i // 2
        x = 24 + col * (col_w + 24)
        y = y0 + row * 108
        block(d, x, y, col_w, num, head, body,
              head_size=15, body_size=12)
        if row < 2:
            d.line([x, y + 96, x + col_w, y + 96], fill=(200, 196, 184), width=1)

    # ---- ALSO TODAY band ----
    d.rectangle([0, 892, W, 976], fill=NAVY)
    d.text((24, 900), "ALSO TODAY", font=F_SANS_B(16), fill=GOLD)
    also_left = ("Germany passes record €556bn budget  •  US disables ship "
                 "in Gulf of Oman  •  Ukraine says it sank warship Merkury")
    also_right = ("S&P 500 rebounds 1.6%, Brent ~$90.84  •  South Sudan "
                  "voter sign-up closes  •  Tribunal rejects Argentina's "
                  "Falklands bid")
    yy = 926
    for ln in wrap(d, also_left, F_SANS(12), 452)[:2]:
        d.text((24, yy), ln, font=F_SANS(12), fill=(235, 235, 230))
        yy += 16
    yy = 926
    for ln in wrap(d, also_right, F_SANS(12), 452)[:2]:
        d.text((524, yy), ln, font=F_SANS(12), fill=(235, 235, 230))
        yy += 16

    # ---- footer ----
    d.text((512, 988), "Compiled from wire reports  •  Saturday 28 November 2026  •  make.fun news-image-20261128",
           font=F_SANS(11), fill=GREY, anchor="ma")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
