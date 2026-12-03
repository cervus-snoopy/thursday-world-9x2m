#!/usr/bin/env python3
"""news-image-20261203 — 'THE WORLD TODAY': Thursday 3 December 2026 in one image.

A broadsheet front page drawn entirely by this program with Pillow:
masthead, 12 illustrated stories (Buffett lead + 11 cards), a schematic
world dot-map with 10 numbered pins, a UTC timeline, a markets strip and
28 further stories. No network, no copied image, fully deterministic.

Usage:  MAKEFUN_OUTPUT_DIR=/output python3 main.py   (default: ./output)
Writes $MAKEFUN_OUTPUT_DIR/entry.png  (1024x1024 PNG, < 1 MiB).
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)   # newsprint off-white
INK = (17, 17, 17)
RED = (178, 34, 34)
BLUE = (24, 64, 110)
TEAL = (0, 110, 105)
GOLD = (176, 132, 24)
GREY = (90, 90, 86)
LIGHT = (232, 227, 214)
RULE = (60, 60, 58)

HERE = Path(__file__).resolve().parent
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None, align="left",
               box_w=None):
    """Draw lines; returns y after last line."""
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        if align == "center" and box_w is not None:
            draw.text((x + (box_w - draw.textlength(ln, font=fnt)) / 2, y),
                      ln, font=fnt, fill=fill)
        else:
            draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, y, x1, w=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


# ---------------------------------------------------------------- icons
def icon_train(d, x, y, w, h):
    """Red-carpet arrival: armored train + flags. (x,y)=top-left of scene."""
    d.rectangle([x, y + h - 14, x + w, y + h - 10], fill=INK)          # track
    d.rectangle([x + 8, y + 18, x + w - 8, y + h - 14], fill=RED)       # body
    slot = (w - 16) / 4
    for i in range(4):
        cx = x + 10 + i * slot
        d.rectangle([cx, y + 26, cx + slot - 5, y + 40], fill=PAPER)     # windows
    d.ellipse([x + 20, y + h - 22, x + 32, y + h - 10], fill=INK)       # wheels
    d.ellipse([x + w - 32, y + h - 22, x + w - 20, y + h - 10], fill=INK)
    d.polygon([(x + w - 2, y + 4), (x + w - 2, y + 18), (x + w + 10, y + 11)],
              fill=RED)                                                 # flag
    d.line([(x + w - 2, y + 4), (x + w - 2, y + 18)], fill=INK, width=2)


def icon_skyline_smoke(d, x, y, w, h):
    """Kyiv skyline with smoke columns."""
    d.rectangle([x, y + h - 6, x + w, y + h], fill=INK)
    for bx, bw, bh in [(4, 26, 34), (36, 18, 48), (60, 30, 28), (96, 20, 42),
                       (122, 26, 30)]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + bw, y + h - 6], fill=INK)
    for sx, sy, r in [(x + 44, y + 6, 7), (x + 52, y + 16, 9), (x + 106, y + 2, 6),
                      (x + 112, y + 12, 8)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 148))
    d.polygon([(x + 8, y + h - 40), (x + 16, y + h - 52), (x + 24, y + h - 40)],
              fill=(214, 90, 20))                                       # flame
    d.polygon([(x + 12, y + h - 40), (x + 16, y + h - 48), (x + 20, y + h - 40)],
              fill=(240, 180, 40))


def icon_capitol(d, x, y, w, h):
    d.rectangle([x + 8, y + h - 10, x + w - 8, y + h - 6], fill=INK)
    d.rectangle([x + 14, y + h - 22, x + w - 14, y + h - 10], fill=INK)
    d.pieslice([x + w // 2 - 16, y + 6, x + w // 2 + 16, y + 38], 180, 360,
               fill=INK)
    d.rectangle([x + w // 2 - 2, y + 2, x + w // 2 + 2, y + 10], fill=INK)
    for cx in (x + 24, x + w // 2, x + w - 24):
        d.rectangle([cx - 3, y + h - 34, cx + 3, y + h - 22], fill=INK)


def icon_clapper(d, x, y, w, h):
    d.polygon([(x + 6, y + 10), (x + w - 6, y + 2), (x + w - 6, y + 18),
               (x + 6, y + 26)], fill=INK)
    for i in range(5):
        xx = x + 10 + i * 16
        d.line([(xx, y + 8 - i), (xx + 8, y + 24 - i)], fill=PAPER, width=3)
    d.rectangle([x + 6, y + 30, x + w - 6, y + h - 6], fill=INK)
    d.ellipse([x + w // 2 - 12, y + 36, x + w // 2 + 12, y + h - 12],
              outline=GOLD, width=3)


def icon_parliament(d, x, y, w, h):
    for i in range(6):
        bx = x + 8 + i * 20
        d.rectangle([bx, y + 22, bx + 12, y + h - 8], fill=INK)
    d.rectangle([x + 4, y + 14, x + w - 4, y + 22], fill=INK)
    d.polygon([(x + w // 2 - 30, y + 14), (x + w // 2, y + 2),
               (x + w // 2 + 30, y + 14)], fill=RED)


def icon_oil(d, x, y, w, h):
    cx = x + w - 34
    d.rectangle([cx - 26, y + 8, cx + 26, y + h - 8], fill=INK)
    d.ellipse([cx - 26, y + 2, cx + 26, y + 16], fill=INK)
    d.line([(cx - 26, y + 24), (cx + 26, y + 24)], fill=PAPER, width=2)
    d.line([(cx - 26, y + h - 24), (cx + 26, y + h - 24)], fill=PAPER,
           width=2)
    for i, hh in enumerate([10, 18, 26, 34]):
        d.rectangle([x + 4 + i * 7, y + h - 8 - hh, x + 9 + i * 7, y + h - 8],
                    fill=TEAL)


def icon_rain(d, x, y, w, h):
    d.ellipse([x + 8, y + 6, x + 52, y + 34], fill=(90, 110, 140))
    d.ellipse([x + 34, y + 2, x + 78, y + 30], fill=(70, 95, 125))
    d.ellipse([x + 62, y + 10, x + w - 8, y + 36], fill=(90, 110, 140))
    d.rectangle([x + 8, y + 24, x + w - 8, y + 34], fill=(70, 95, 125))
    for i, xx in enumerate([18, 38, 58, 78, 96]):
        d.line([(x + xx, y + 40), (x + xx - 4, y + 52)], fill=BLUE, width=3)
        if i % 2 == 0:
            d.line([(x + xx + 8, y + 44), (x + xx + 4, y + 56)], fill=BLUE,
                   width=3)


def icon_chess(d, x, y, w, h):
    s = 6
    ox, oy = x + (w - 8 * s) // 2, y + 2
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                             oy + (r + 1) * s], fill=INK)
    d.ellipse([ox + 2 * s + 1, oy + 6 * s + 1, ox + 3 * s - 1,
               oy + 7 * s - 1], fill=PAPER, outline=INK)
    d.ellipse([ox + 5 * s + 1, oy + 1 * s + 1, ox + 6 * s - 1,
               oy + 2 * s - 1], fill=RED)


def icon_ball(d, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3,
              fill=(255, 255, 255))
    d.polygon([(cx, cy - 9), (cx + 9, cy - 3), (cx + 6, cy + 8), (cx - 6, cy + 8),
               (cx - 9, cy - 3)], fill=INK)
    for ang in (90, 210, 330):
        import math
        ex = cx + int(22 * math.cos(math.radians(ang)))
        ey = cy + int(22 * math.sin(math.radians(ang)))
        d.line([(cx, cy), (ex, ey)], fill=INK, width=2)


def icon_berry(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2 + 4
    d.polygon([(cx - 22, cy - 12), (cx + 22, cy - 12), (cx, cy + 22)],
              fill=RED)
    d.polygon([(cx - 14, cy - 12), (cx, cy - 26), (cx + 2, cy - 12)], fill=TEAL)
    d.polygon([(cx + 2, cy - 12), (cx + 16, cy - 24), (cx + 14, cy - 12)],
              fill=TEAL)
    for dx, dy in [(-10, -2), (10, -2), (0, 6), (-5, 12), (6, 12)]:
        d.ellipse([cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1],
                  fill=PAPER)
    d.ellipse([x + w - 22, y + 2, x + w - 6, y + 18], outline=BLUE, width=2)
    d.ellipse([x + w - 18, y + 6, x + w - 10, y + 14], fill=BLUE)


def icon_un(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=BLUE, width=3)
    for lon in (-13, 0, 13):
        d.arc([cx - 26, cy - 26, cx + 26, cy + 26], 250, 290, fill=BLUE, width=2)
    d.line([(cx - 26, cy), (cx + 26, cy)], fill=BLUE, width=2)
    d.line([(cx, cy - 26), (cx, cy + 26)], fill=BLUE, width=2)
    d.arc([cx - 12, cy - 26, cx + 12, cy + 26], 90, 270, fill=BLUE, width=2)
    d.arc([cx - 12, cy - 26, cx + 12, cy + 26], 270, 90, fill=BLUE, width=2)
    for dx in (-30, 30):
        d.line([(cx + dx, cy + 30), (cx + dx, cy + 34)], fill=TEAL, width=2)


ICONS = {"train": icon_train, "smoke": icon_skyline_smoke,
         "capitol": icon_capitol, "clapper": icon_clapper,
         "parliament": icon_parliament, "oil": icon_oil, "rain": icon_rain,
         "chess": icon_chess, "ball": icon_ball, "berry": icon_berry,
         "un": icon_un}


def icon_image(name, bw, bh):
    """Render an icon on a 120x52 canvas, scale to fit (bw, bh), keep ratio."""
    tmp = Image.new("RGB", (120, 52), LIGHT)
    ICONS[name](ImageDraw.Draw(tmp), 0, 0, 120, 52)
    s = min(bw / 120.0, bh / 52.0)
    nw, nh = max(1, int(120 * s)), max(1, int(52 * s))
    return tmp.resize((nw, nh), Image.LANCZOS)


# ---------------------------------------------------------------- map
# Coarse continent polygons in (lon, lat); schematic dot-map.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 30), (-97, 26), (-105, 20), (-110, 23), (-120, 34),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-30, 76),
     (-50, 76), (-58, 70)],
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-68, -52),
     (-70, -55), (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -5),
     (-80, 5)],
    [(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -26), (26, -34),
     (19, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8),
     (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (30, 65), (40, 68),
     (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 66),
     (178, 65), (170, 60), (162, 56), (156, 52), (150, 59), (142, 55),
     (140, 45), (135, 43), (130, 42), (127, 40), (122, 38), (120, 32),
     (110, 21), (108, 12), (105, 9), (100, 8), (98, 12), (95, 16), (92, 21),
     (88, 22), (86, 20), (80, 13), (77, 8), (74, 20), (70, 23), (66, 25),
     (62, 25), (58, 26), (55, 26), (52, 28), (50, 30), (48, 30), (44, 29),
     (40, 31), (36, 36), (30, 36), (26, 38), (23, 36), (19, 40), (15, 44),
     (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)],
    [(114, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (136, 35), (139, 38), (141, 41), (143, 43),
     (145, 44), (141, 45), (140, 39), (137, 36), (133, 34), (130, 33)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -8), (135, -5), (140, -8), (141, -2), (138, 0),
     (132, 0), (128, 2), (125, 1), (120, 0), (115, 2), (110, 1), (105, 2),
     (100, 4)],
    [(167, -45), (170, -43), (174, -41), (176, -38), (178, -37), (175, -40),
     (172, -43), (168, -46)],
]


def in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and \
                (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(in_poly(lon, lat, p) for p in CONTINENTS)


# (number, name, lon, lat)
PINS = [(1, "OMAHA", -96, 41), (2, "BEIJING", 116, 40), (3, "KYIV", 30, 50),
        (4, "WASHINGTON", -77, 39), (5, "LONDON", 0, 51),
        (6, "NEW DELHI", 77, 29), (7, "LOS ANGELES", -118, 34),
        (8, "GENEVA", 6, 46), (9, "BEIRUT", 35, 34),
        (10, "NOUAKCHOTT", -16, 18)]


# ---------------------------------------------------------------- content
LEAD = {
    "kicker": "OBITUARY  •  OMAHA, NEBRASKA",
    "headline": "BUFFETT DIES AT 96",
    "deck": ("Warren Buffett, the 'Oracle of Omaha', died peacefully on "
             "Tuesday, Berkshire Hathaway confirmed. He built a failing "
             "textile mill into a $1.2 trillion empire over six decades."),
    "stat": "1965: $20M  →  2026: $1.2 TRILLION  •  SHARES +5,500,000% SINCE 1964",
    "sub": ("Successor Greg Abel, chief executive since January, now leads "
            "alone. Howard Buffett holds the chair. Tributes poured in from "
            "presidents, central bankers and investors worldwide."),
}

CARDS_TOP = [  # right column of lead row (2 stacked)
    {"kicker": "DIPLOMACY  •  BEIJING", "icon": "train",
     "headline": "KIM GETS THE RED CARPET IN BEIJING",
     "deck": ("First state visit to China in 15 years. 21-gun salute, talks "
              "with Xi, tea at Zhongnanhai. Kim arrived by armoured train.")},
    {"kicker": "WAR  •  KYIV", "icon": "smoke",
     "headline": "DRONES SET CENTRE OF KYIV BURNING",
     "deck": ("8 killed in the capital, German embassy damaged. 35 "
              "jet-powered drones in one day; 6 more die at a Kharkiv bus stop.")},
]

CARDS_MID = [  # row of 4
    {"kicker": "USA  •  CONGRESS", "icon": "capitol",
     "headline": "EPSTEIN FILES BILL II GOES TO TRUMP",
     "deck": ("Senate passes it unanimously, a day after the House voted "
              "419-4. Survivors could sue if files stay hidden.")},
    {"kicker": "OBITUARY  •  LONDON", "icon": "clapper",
     "headline": "MICHAEL CAINE DIES AT 93",
     "deck": ("Two Oscars, close to 200 films, seven decades on screen — "
              "from Alfie to Alfred in The Dark Knight.")},
    {"kicker": "INDIA  •  NEW DELHI", "icon": "parliament",
     "headline": "INDIA VOTES TO GROW ITS PARLIAMENT",
     "deck": ("Lok Sabha passes delimitation 363-166: 543 seats become 850, "
              "a third reserved for women. Rajya Sabha next.")},
    {"kicker": "MARKETS  •  OIL", "icon": "oil",
     "headline": "BRENT CLIMBS ABOVE $96 A BARREL",
     "deck": ("Oil jumps on Hormuz shipping fears. Sensex falls 852 points "
              "to 83,630; Nifty slips to 25,670.")},
]

CARDS_LOW = [  # row of 5
    {"kicker": "WEATHER  •  CALIFORNIA", "icon": "rain",
     "headline": "LOS ANGELES UNDER WATER",
     "deck": ("Rare Level 4 flood risk. Rescues, evacuations, mudslides; "
              "3-6 inches of rain in a day.")},
    {"kicker": "CHESS  •  GENEVA", "icon": "chess",
     "headline": "SINDAROV HOLDS ON: 4.5-2.5",
     "deck": ("Game 7 drawn in 48 moves. Gukesh needs five points from "
              "seven games.")},
    {"kicker": "FOOTBALL  •  MIAMI", "icon": "ball",
     "headline": "MESSI'S MIAMI KNOCKED OUT",
     "deck": ("The defending champions fall in the MLS Cup playoffs. "
              "Messi's title defence ends early.")},
    {"kicker": "SPACE  •  NASA", "icon": "berry",
     "headline": "STRAWBERRIES GROWN FOR SPACE",
     "deck": ("NASA grows strawberries, cucumbers and melons in chambers "
              "mimicking life in orbit.")},
    {"kicker": "LAW  •  GENEVA", "icon": "un",
     "headline": "UN: WAR CRIMES IN LEBANON?",
     "deck": ("UN inquiry finds reasonable grounds Israel may have "
              "committed war crimes in Lebanon.")},
]

TIMELINE = [
    ("01 DEC — MORNING", "Kim's armoured train rolls into Beijing"),
    ("01 DEC — EVENING", "Berkshire confirms Buffett has died, aged 96"),
    ("01 DEC — EVENING", "Lok Sabha passes delimitation, 363 votes to 166"),
    ("01 DEC — NIGHT", "Los Angeles declares emergency as floods rise"),
    ("02 DEC — 14:00 UTC", "Drone blast damages German embassy in Kyiv"),
    ("02 DEC — 19:11 UTC", "Senate passes Epstein Files Bill II unanimously"),
    ("02 DEC — EVENING", "Gukesh and Sindarov draw Game 7 in 48 moves"),
]

MORE = [
    "ESTONIA — CLOSES RUSSIA BORDER INDEFINITELY OVER SABOTAGE FEARS",
    "LEBANON — GOVT HARDENS LINE ON HEZBOLLAH AMID STREET PROTESTS",
    "MAURITANIA — 50 MIGRANTS DIE AS BOAT CAPSIZES OFF THE COAST",
    "OXFORD — WORD OF THE YEAR IS 'SLOPAGANDA' AS AI PROPAGANDA SPREADS",
    "USA — SCHUMER SURVIVES LEADERSHIP CHALLENGE, STAYS SENATE LEADER",
    "ISRAEL — EISENKOT CLOSE TO FORMING NEW COALITION AS PRIME MINISTER",
    "CANADA — GOVT NETWORKS HIT BY SUSPECTED AI-ENABLED CYBERATTACK",
    "UK — PARLIAMENT BANS SMART GLASSES ON ITS GROUNDS",
    "INDIA — GDP GROWS 7.9% IN Q2 OF 2026-27",
    "INDIA — 700 MW NUCLEAR REACTOR AT RAWATBHATA GOES CRITICAL",
    "INDIA — TATA SONS PUTS RS 11,500 CRORE INTO AIR INDIA",
    "TAIWAN — EVA AIR RESUMES TAIPEI-NEW DELHI FLIGHTS AFTER SIX YEARS",
    "UGANDA — SINGER JOSE CHAMELEONE DIES AT 47",
    "CRICKET — SOUTH AFRICA BEAT BANGLADESH BY SIX WICKETS IN 1ST ODI",
    "CRICKET — INDIA-NZ 2ND TEST DRAWN; SERIES 0-0, RAHUL TOP SCORER",
    "FOOTBALL — JASON WILCOX LEAVES AS MAN UTD DIRECTOR OF FOOTBALL",
    "UKRAINE — BRITISH AMBASSADOR'S RESIDENCE HIT IN KYIV STRIKES",
    "USA — FAA FINDS FAULT BEHIND AIR CHAOS, SEEKS $10.1 BILLION",
    "CHINA — US OFFICIALS SAY BEIJING IS TESTING WEAPONS IN SPACE",
    "NATO — ALLIES' AID TO UKRAINE TOTALS EUR 67 BILLION, SAYS RUTTE",
    "EU — BOARDS RUSSIAN SHADOW-FLEET VESSEL IN GULF OF OMAN, A FIRST",
    "ISRAEL — ARROW-4 MISSILE DEFENCE TESTS SUCCESSFUL",
    "PARAGUAY — EX-FIRST LADY CHARGED AFTER UENO BANK COLLAPSE",
    "USA — SMITHSONIAN ASIAN PACIFIC MUSEUM PLANS MOVE FORWARD",
    "INDIA — TWO AAP MLAS QUIT, JOIN BJP AHEAD OF 2027 PUNJAB POLLS",
    "INDIA — NAVY PLANS 230 WARSHIPS AND 500 AIRCRAFT, SAYS NAVY CHIEF",
    "FRANCE — FOREIGN MINISTER SLAMS CALLS TO QUIT NATO",
    "WEST BANK — ISRAELI EXTREMISTS ATTACK TWO CHURCHES, CONDEMNED",
]

MARKETS = ("MARKETS   •   BRENT CRUDE ABOVE $96   •   SENSEX 83,630  (-852)   "
           "•   NIFTY 25,670   •   BERKSHIRE $1.2 TRILLION   •   "
           "OIL UP ON HORMUZ FEARS")


# ---------------------------------------------------------------- draw
def card(d, img, x, y, w, h, item, headline_size=15):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    ih = 50
    d.rectangle([x + 1, y + 1, x + w - 1, y + ih], fill=LIGHT)
    ic = icon_image(item["icon"], w - 16, ih - 6)
    img.paste(ic, (x + (w - ic.width) // 2, y + (ih - ic.height) // 2))
    yy = y + ih + 5
    d.text((x + 8, yy), item["kicker"], font=F_SANS_B(9), fill=RED)
    yy += 13
    lines = wrap(d, item["headline"], F_SERIF_B(headline_size), w - 16)
    yy = text_block(d, x + 8, yy, lines[:2], F_SERIF_B(headline_size),
                    leading=headline_size + 3)
    deck = wrap(d, item["deck"], F_SANS(10), w - 16)
    text_block(d, x + 8, yy + 2, deck[:3], F_SANS(10), fill=(40, 40, 38),
               leading=12)


def card_wide(d, img, x, y, w, h, item, headline_size=16):
    """Horizontal card: icon strip on the left, text on the right."""
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    iw = 78
    d.rectangle([x + 1, y + 1, x + iw, y + h - 1], fill=LIGHT)
    ic = icon_image(item["icon"], iw - 10, h - 10)
    img.paste(ic, (x + (iw - ic.width) // 2, y + (h - ic.height) // 2))
    tx = x + iw + 8
    tw = w - iw - 16
    yy = y + 8
    d.text((tx, yy), item["kicker"], font=F_SANS_B(9), fill=RED)
    yy += 13
    lines = wrap(d, item["headline"], F_SERIF_B(headline_size), tw)
    yy = text_block(d, tx, yy, lines[:2], F_SERIF_B(headline_size),
                    leading=headline_size + 3)
    deck = wrap(d, item["deck"], F_SANS(10), tw)
    text_block(d, tx, yy + 2, deck[:3], F_SANS(10), fill=(40, 40, 38),
               leading=12)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 14  # margin

    # ---- masthead
    title = "THE WORLD TODAY"
    tf = F_SERIF_B(62)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 6), title, font=tf, fill=INK)
    rule(d, MX, 78, W - MX, 3)
    rule(d, MX, 82, W - MX, 1)
    d.text((MX, 88), "THURSDAY 3 DECEMBER 2026", font=F_SANS_B(14), fill=INK)
    mid = "THE DAY IN ONE PAGE  •  40 STORIES  •  10 REGIONS"
    mw = d.textlength(mid, font=F_SANS(11))
    d.text(((W - mw) / 2, 90), mid, font=F_SANS(11), fill=GREY)
    d.text((W - MX - d.textlength("NO. 337  •  ONE IMAGE", font=F_SANS_B(11)),
            90), "NO. 337  •  ONE IMAGE", font=F_SANS_B(11), fill=INK)
    rule(d, MX, 108, W - MX, 2)

    # ---- lead row: Buffett (left) + Kim/Kyiv (right)
    ly, lh = 116, 224
    lx, lw = MX, 626
    rx = lx + lw + 8
    rw = W - MX - rx
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=RULE, width=1)
    d.text((lx + 12, ly + 8), LEAD["kicker"], font=F_SANS_B(11), fill=RED)
    yy = ly + 26
    hl = F_SERIF_B(48)
    yy = text_block(d, lx + 12, yy, ["BUFFETT DIES", "AT 96"], hl, leading=50)
    yy += 4
    deck = wrap(d, LEAD["deck"], F_SANS(12), lw - 24)
    yy = text_block(d, lx + 12, yy, deck, F_SANS(12), fill=(40, 40, 38),
                    leading=15)
    # chart strip: fixed zone at the bottom of the lead panel
    cz = ly + lh - 56
    d.text((lx + 12, cz), "BERKSHIRE HATHAWAY — MARKET VALUE",
           font=F_SANS_B(9), fill=GREY)
    base = ly + lh - 16
    d.line([(lx + 12, base), (lx + 200, base)], fill=RULE, width=1)
    d.rectangle([lx + 18, base - 7, lx + 54, base], fill=GREY)
    d.text((lx + 60, base - 10), "1965: $20M", font=F_SANS_B(9), fill=INK)
    d.text((lx + 18, base + 3), "1965", font=F_SANS(8), fill=GREY)
    d.rectangle([lx + 118, base - 30, lx + 154, base], fill=RED)
    d.text((lx + 160, base - 33), "$1.2 TRILLION", font=F_SANS_B(9),
           fill=RED)
    d.text((lx + 118, base + 3), "2026", font=F_SANS(8), fill=GREY)
    d.text((lx + 272, cz), "SHARES +5,500,000% SINCE 1964",
           font=F_SANS_B(10), fill=INK)
    sub = wrap(d, ("Successor Greg Abel, chief executive since January, now "
                   "leads alone. Howard Buffett holds the chair."),
               F_SANS(11), lw - 284)
    text_block(d, lx + 272, cz + 16, sub, F_SANS(11), fill=(40, 40, 38),
               leading=14)
    # right column: two stacked wide cards
    ch = (lh - 8) // 2
    card_wide(d, img, rx, ly, rw, ch, CARDS_TOP[0], headline_size=16)
    card_wide(d, img, rx, ly + ch + 8, rw, ch, CARDS_TOP[1],
              headline_size=16)

    # ---- row of 4
    ry, rh = ly + lh + 8, 146
    cw = (W - 2 * MX - 3 * 8) // 4
    for i, item in enumerate(CARDS_MID):
        card(d, img, MX + i * (cw + 8), ry, cw, rh, item, headline_size=14)

    # ---- row of 5
    ry2, rh2 = ry + rh + 8, 146
    cw2 = (W - 2 * MX - 4 * 8) // 5
    for i, item in enumerate(CARDS_LOW):
        card(d, img, MX + i * (cw2 + 8), ry2, cw2, rh2, item,
             headline_size=13)

    # ---- map + timeline row
    my, mh = ry2 + rh2 + 8, 112
    map_x, map_w = MX, 546
    d.rectangle([map_x, my, map_x + map_w, my + mh], outline=RULE, width=1)
    d.text((map_x + 8, my + 5), "WHERE IT HAPPENED — SCHEMATIC WORLD MAP",
           font=F_SANS_B(10), fill=INK)
    gx0, gy0 = map_x + 10, my + 20
    gx1, gy1 = map_x + map_w - 10, my + mh - 34
    lon0, lon1, lat0, lat1 = -180, 180, 78, -58

    def to_px(lon, lat):
        return (gx0 + (lon - lon0) / (lon1 - lon0) * (gx1 - gx0),
                gy0 + (lat0 - lat) / (lat0 - lat1) * (gy1 - gy0))

    lon = -177
    while lon <= 180:
        lat = 75
        while lat >= -55:
            if on_land(lon, lat):
                px, py = to_px(lon, lat)
                d.ellipse([px - 1.8, py - 1.8, px + 1.8, py + 1.8],
                          fill=(70, 70, 68))
            lat -= 9
        lon += 6
    for num, name, lon_, lat_ in PINS:
        px, py = to_px(lon_, lat_)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=PAPER, width=1)
        t = str(num)
        tw2 = d.textlength(t, font=F_SANS_B(8))
        d.text((px - tw2 / 2, py - 5), t, font=F_SANS_B(8), fill=(255, 255, 255))
    leg1 = "  ".join(f"{n} {nm}" for n, nm, _, _ in PINS[:5])
    leg2 = "  ".join(f"{n} {nm}" for n, nm, _, _ in PINS[5:])
    d.text((map_x + 8, my + mh - 30), leg1, font=F_SANS(9), fill=GREY)
    d.text((map_x + 8, my + mh - 17), leg2, font=F_SANS(9), fill=GREY)

    # timeline panel
    tx = map_x + map_w + 8
    twd = W - MX - tx
    d.rectangle([tx, my, tx + twd, my + mh], outline=RULE, width=1)
    d.text((tx + 8, my + 5), "THE DAY IN UTC — 1-2 DECEMBER",
           font=F_SANS_B(10), fill=INK)
    yy = my + 20
    for when, what in TIMELINE:
        d.text((tx + 8, yy), when, font=F_SANS_B(9), fill=RED)
        d.text((tx + 118, yy), what, font=F_SANS(9), fill=INK)
        yy += 11
    d.text((tx + 8, yy + 2), "All times UTC. Dates as first reported.",
           font=F_SANS(8), fill=GREY)

    # ---- markets strip
    sy = my + mh + 8
    d.rectangle([MX, sy, W - MX, sy + 24], fill=INK)
    mw2 = d.textlength(MARKETS, font=F_SANS_B(10))
    d.text(((W - mw2) / 2, sy + 6), MARKETS, font=F_SANS_B(10),
           fill=(255, 255, 255))

    # ---- the rest of the day: 28 more stories, 2 columns
    ly2 = sy + 24 + 8
    d.text((MX, ly2), "THE REST OF THE DAY — 28 MORE STORIES",
           font=F_SERIF_B(14), fill=INK)
    rule(d, MX, ly2 + 20, W - MX, 1)
    col_w = (W - 2 * MX - 16) // 2
    yy = ly2 + 26
    for i, item in enumerate(MORE):
        col = 0 if i < 14 else 1
        row = i if i < 14 else i - 14
        x = MX if col == 0 else MX + col_w + 16
        y = yy + row * 11.5
        d.text((x, y), item, font=F_SANS(10), fill=(30, 30, 28))

    # ---- footer
    fy = 1006
    rule(d, MX, fy - 6, W - MX, 1)
    foot = ("Sources: Berkshire Hathaway, WSJ, CNN, Reuters, AP, BBC, Le Monde, "
            "NPR, Fox Weather, NWS, FIDE. Drawn entirely by program — no photographs.")
    d.text((MX, fy), foot, font=F_SANS(8), fill=GREY)
    return img


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or (HERE / "output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    os.umask(0o022)
    img = build()
    out = out_dir / "entry.png"
    img.save(out, format="PNG", optimize=True)
    os.chmod(out, 0o644)
    os.chmod(out_dir, 0o755)
    print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
