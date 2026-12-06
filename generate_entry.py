#!/usr/bin/env python3
"""Draw the 6 December 2026 front page (1024x1024) into entry.png.

Authoring tool only: the submitted program is main.ts, which copies the
finished entry.png to /output/entry.png. Everything here is deterministic:
fixed text, fixed shapes, no clock, no randomness, no network.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 242, 231)
INK = (20, 20, 20)
RED = (179, 32, 44)
NAVY = (18, 38, 63)
TEAL = (0, 105, 110)
AMBER = (176, 106, 0)
PURPLE = (86, 52, 128)
GREEN = (38, 110, 62)
GREY = (86, 82, 74)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, leading):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def star(draw, cx, cy, r, fill):
    pts = []
    import math
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    draw.polygon(pts, fill=fill)


def icon(draw, kind, x, y, s, bg):
    """Simple bold pictogram in a coloured square (x, y, side s)."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=10, fill=bg)
    cx, cy = x + s / 2, y + s / 2
    if kind == "star":
        star(draw, cx, cy, s * 0.34, WHITE)
    elif kind == "satellite":
        draw.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=WHITE)
        draw.rectangle([x + 8, cy - 9, cx - 17, cy + 9], fill=(170, 205, 255))
        draw.rectangle([cx + 17, cy - 9, x + s - 8, cy + 9], fill=(170, 205, 255))
        draw.line([cx, cy + 13, cx - 14, y + s - 10], fill=WHITE, width=4)
        draw.ellipse([cx - 20, y + s - 16, cx - 8, y + s - 4], fill=WHITE)
    elif kind == "mine":
        draw.polygon([(x + 8, y + s - 12), (cx - 6, y + 16), (cx + 16, y + s - 12)], fill=WHITE)
        draw.polygon([(cx + 2, y + s - 12), (x + s - 18, y + 30), (x + s - 6, y + s - 12)], fill=(255, 214, 140))
        draw.ellipse([cx - 16, y + s - 26, cx + 2, y + s - 8], fill=bg)
    elif kind == "tunnel":
        draw.pieslice([x + 10, y + 14, x + s - 10, y + s + 6], 180, 360, fill=WHITE)
        draw.rectangle([x + 10, cy, x + s - 10, y + s - 10], fill=WHITE)
        draw.pieslice([x + 22, y + 26, x + s - 22, y + s - 2], 180, 360, fill=bg)
        draw.rectangle([x + 22, cy + 4, x + s - 22, y + s - 10], fill=bg)
        draw.polygon([(cx, y + 30), (cx + 11, cy + 16), (cx - 11, cy + 16)], fill=(255, 140, 40))
    elif kind == "jet":
        draw.polygon([(x + s - 8, cy), (cx - 4, cy - 9), (x + 14, y + 12), (x + 20, cy - 2),
                      (x + 12, cy + 14), (cx + 2, cy + 8)], fill=WHITE)
        draw.line([x + 8, y + s - 14, cx + 6, y + s - 14], fill=(170, 220, 255), width=5)
    elif kind == "marble":
        draw.rectangle([cx - 20, cy - 2, cx + 20, y + s - 10], fill=WHITE)
        draw.rectangle([cx - 20, cy - 2, cx + 20, cy + 6], fill=(255, 214, 140))
        draw.ellipse([cx - 11, y + 10, cx + 11, y + 32], fill=(255, 214, 140), outline=WHITE, width=3)
        draw.line([cx, y + 32, cx, cy - 2], fill=WHITE, width=3)
    elif kind == "tent":
        draw.polygon([(x + 10, y + s - 26), (cx, y + 14), (x + s - 10, y + s - 26)], fill=WHITE)
        draw.polygon([(cx - 11, y + s - 26), (cx, cy + 2), (cx + 11, y + s - 26)], fill=bg)
        for i in range(3):
            yy = y + s - 18 + i * 6
            draw.arc([x + 8, yy - 6, cx, yy + 6], 0, 180, fill=(150, 210, 255), width=3)
            draw.arc([cx, yy - 6, x + s - 8, yy + 6], 0, 180, fill=(150, 210, 255), width=3)
    elif kind == "factory":
        draw.rectangle([x + 8, cy, x + s - 8, y + s - 8], fill=WHITE)
        draw.rectangle([x + 13, y + s * 0.34, x + 23, cy], fill=WHITE)
        draw.rectangle([x + s - 25, y + s * 0.44, x + s - 15, cy], fill=WHITE)
        star(draw, cx + 3, y + s * 0.30, s * 0.20, (255, 160, 40))


def panel(draw, x, y, w, h, colour, kind, kicker, headline, body, source):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=WHITE, outline=(205, 196, 178), width=2)
    draw.rectangle([x, y, x + w, y + 9], fill=colour)
    icon(draw, kind, x + 14, y + 26, 60, colour)
    tx = x + 86
    tw = w - 100
    draw.text((tx, y + 16), kicker, font=font(SANSB, 15), fill=colour)
    yy = text_block(draw, tx, y + 36, headline, font(SANSB, 28), INK, tw, 32)
    text_block(draw, tx, yy + 2, body, font(SANS, 17), (45, 43, 40), tw, 19)
    draw.text((tx, y + h - 20), source, font=font(SANS, 14), fill=GREY)



def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # Masthead + date bar: the day is named before anything else.
    d.rectangle([0, 0, W, 7], fill=RED)
    title = "THE WORLD TODAY"
    f = font(SERIF, 44)
    d.text(((W - d.textlength(title, font=f)) / 2, 10), title, font=f, fill=INK)
    d.rectangle([0, 64, W, 108], fill=INK)
    date = "SUNDAY  6  DECEMBER  2026"
    f = font(SANSB, 34)
    d.text(((W - d.textlength(date, font=f)) / 2, 69), date, font=f, fill=WHITE)

    # Lead story, full width.
    d.rounded_rectangle([16, 116, 1008, 292], radius=12, fill=NAVY)
    d.rectangle([16, 116, 1008, 125], fill=RED)
    icon(d, "star", 34, 158, 92, RED)
    d.text((146, 134), "LEAD STORY  ·  FORT HOOD, TEXAS  ·  SAT 5 DEC", font=font(SANSB, 17), fill=(255, 196, 120))
    text_block(d, 146, 154, "FIRST US MILITARY EXECUTION IN 65 YEARS", font(SANSB, 42), WHITE, 840, 46)
    text_block(d, 146, 248,
               "Nidal Hasan, who killed 13 at Fort Hood in 2009, was executed by firing squad Saturday — "
               "the first US military firing-squad execution since WWII.  (AP/CNN/Reuters via BBC)",
               font(SANS, 18), (225, 232, 245), 840, 20)

    col_w, gap, row_h = 488, 16, 178
    x0, x1 = 16, 16 + col_w + gap
    rows = [300, 486, 672]
    panel(d, x0, rows[0], col_w, row_h, PURPLE, "satellite",
          "ORBIT  ·  REPORTED SAT 5 DEC", "CHINA SPACE WEAPON ALARM",
          "US Adm. Paparo called China's late-October satellite test “brazen”: a projectile from orbit "
          "tried to intercept a missile from Earth.",
          "Source: Reuters, 5 Dec")
    panel(d, x1, rows[0], col_w, row_h, AMBER, "mine",
          "BALOCHISTAN  ·  FRI NIGHT–SAT", "PAKISTAN MINE ATTACK: 8 DEAD",
          "Separatists attacked the Reko Diq mine: 8 killed (1 Australian, 2 South African, "
          "5 Pakistani). Hostages freed; mine halted.",
          "Source: CNN / AP / Reuters")
    panel(d, x0, rows[1], col_w, row_h, RED, "tunnel",
          "FUJIAN, CHINA  ·  FRI ~23:50", "CHINA TUNNEL FIRE KILLS 26",
          "A burning truck filled the Jikeng Tunnel with smoke, trapping a bus behind it. "
          "26 died; 10 were treated in hospital.",
          "Source: CCTV / Xinhua / Reuters")
    panel(d, x1, rows[1], col_w, row_h, TEAL, "jet",
          "STRAIT OF HORMUZ  ·  FRI 4 DEC", "F-16 DOWN NEAR HORMUZ",
          "The pilot ejected, was rescued by a Saronic Corsair drone boat and is in good condition. "
          "Friendly fire is being investigated.",
          "Source: CNN / WSJ / CENTCOM")
    panel(d, x0, rows[2], col_w, row_h, GREEN, "marble",
          "GAMBIA  ·  SAT VOTE, RESULT DUE SUN", "GAMBIA COUNTS MARBLES",
          "Voters dropped marbles into metal drums to pick a president. Barrow seeks a third term "
          "vs Darboe; early counts put Barrow ahead.",
          "Source: AP / Reuters")
    panel(d, x1, rows[2], col_w, row_h, NAVY, "tent",
          "GAZA STORMS  ·  FRI NIGHT–SAT", "GAZA TENTS FLOOD AGAIN",
          "A third storm wave damaged 11,130 tents. Since 7 Nov: 103,630 tents hit, over 220,000 "
          "people affected, Gaza's media office says.",
          "Source: EFE / Al Jazeera")

    # Ukraine, wide strip: headline and body side by side so nothing overflows.
    d.rounded_rectangle([16, 858, 1008, 942], radius=10, fill=WHITE, outline=(205, 196, 178), width=2)
    d.rectangle([16, 858, 1008, 867], fill=RED)
    icon(d, "factory", 30, 880, 52, RED)
    d.text((96, 876), "TVER, RUSSIA  ·  OVERNIGHT INTO SUN 6 DEC",
           font=font(SANSB, 15), fill=RED)
    d.text((96, 898), "UKRAINE HITS RUSSIAN PLANT", font=font(SANSB, 25), fill=INK)
    text_block(d, 568, 880,
               "Missiles/drones reportedly struck the Redkino plant (cruise-missile fuel); "
               "at least 10 explosions reported. (Kyiv Independent)",
               font(SANS, 17), (45, 43, 40), 420, 19)

    # Bottom strip: markets + chess.
    d.rounded_rectangle([16, 950, 1008, 1014], radius=10, fill=INK)
    d.text((32, 958), "BITCOIN SINKS TO $40,833", font=font(SANSB, 23), fill=(255, 196, 120))
    d.text((32, 988), "lowest since Jan 2024 · CoinDesk / Bloomberg", font=font(SANS, 14), fill=(210, 210, 210))
    d.line([500, 958, 500, 1006], fill=(120, 120, 120), width=2)
    d.text((518, 958), "CHESS: SINDAROV LEADS 5.5–3.5", font=font(SANSB, 23), fill=WHITE)
    d.text((518, 988), "vs Gukesh · Game 10 today, Geneva · Chess.com", font=font(SANS, 14), fill=(210, 210, 210))

    img.save("entry.png", optimize=True)

if __name__ == "__main__":
    main()
