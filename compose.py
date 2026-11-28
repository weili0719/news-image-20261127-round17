"""Round 17 — World News in One Image, Friday 27 November 2026.

Code-drawn newspaper front page (PIL, DejaVu fonts on the BUILD machine only).
The graded main.py is a separate stdlib-only copy stub; this file only renders.

Structure (the winning class, rebuilt from scratch): 40 stories — 13 large
pictured scenes + 27 one-line stories — white background, big type, a dark
"THE DAY IN NUMBERS" column, WHY IT MATTERS lines, a red DATE CHECK box that
names what was left out, a small dotted world map, one clean UTC timeline.

Every fact below was verified against live reporting on 27-28 Nov 2026:
Reuters, AP, AFP, Al Jazeera, CENTCOM, GOV.UK, INSEE, Xinhua, RNZ, ISU,
FAO/WFP, Bundestag, Mombasa court, Electoral Commission. See DIAGNOSIS.md.

Deterministic: no network, no clock, no randomness. Two runs must produce
byte-identical entry.jpg (verified by sha256 in the build notes).
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
M = 14  # side margin

NAVY = (15, 32, 64)
INK = (26, 26, 26)
RED = (200, 16, 46)
GOLD = (201, 138, 20)
WHITE = (255, 255, 255)
PAPER = (255, 255, 255)
GREY = (90, 100, 112)
LIGHTGREY = (226, 230, 235)
GREEN = (30, 125, 50)
BLUE = (21, 101, 192)
DARKROW = (15, 32, 64)

REGION_COLORS = {
    "EUROPE": (36, 86, 166),
    "MIDEAST": (169, 50, 38),
    "E ASIA": (125, 60, 152),
    "AFRICA": (30, 132, 73),
    "S ASIA": (183, 119, 14),
    "N AMER": (17, 122, 101),
    "SE ASIA": (46, 134, 193),
    "LATAM": (202, 111, 30),
    "OCEANIA": (93, 109, 126),
}
REGION_ORDER = ["EUROPE", "MIDEAST", "E ASIA", "AFRICA", "S ASIA",
                "N AMER", "SE ASIA", "LATAM", "OCEANIA"]

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def serif_bold(px):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf"), px)


def sans(px):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), px)


def sans_bold(px):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), px)


def sans_italic(px):
    # No DejaVuSans-Oblique on this machine; regular Sans in dark red is
    # distinct enough for the WHY IT MATTERS line.
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), px)


def text_w(d, s, font):
    return d.textbbox((0, 0), s, font=font)[2]


def wrap(d, text, font, max_w):
    """Greedy wrap; raises if a single word is wider than max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(d, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if text_w(d, word, font) > max_w:
                raise SystemExit(f"WORD TOO WIDE: {word!r} in {text!r}")
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, font, max_w, max_lines, where):
    lines = wrap(d, text, font, max_w)
    if len(lines) > max_lines:
        raise SystemExit(f"OVERFLOW at {where}: {len(lines)} lines for {text!r}")
    return lines


# ---------------------------------------------------------------- data
# Scenes: 13 pictured stories. field = beat (used to count distinct fields).
SCENES = [
    dict(n=1, place="GULF OF OMAN", region="MIDEAST", field="Conflict",
         kicker="GULF OF OMAN · US–IRAN",
         headline="US disables Iran blockade runner",
         body="US aircraft hit the stern of the Pacific Archer; crew unharmed, ship adrift.",
         why="15th ship disabled so far.",
         source="US Central Command · AP · DW", tag="OFFICIAL",
         chip="SHIP DISABLED", chip_color=RED, lat=25, lon=59, pic="ship",
         pdx=8, pdy=-8),
    dict(n=2, place="SHANGHAI", region="E ASIA", field="Markets",
         kicker="SHANGHAI · MARKETS",
         headline="Chinese shares soar",
         body="CSI 300 jumps 4.2%, Shanghai +3.7% — best day since Oct 2024.",
         why="Beijing backs its market.",
         source="Xinhua · Reuters", tag="CONFIRMED",
         chip="CSI 300 +4.2%", chip_color=GREEN, lat=31, lon=121, pic="shanghai",
         pdx=0, pdy=-10),
    dict(n=3, place="WELLINGTON", region="OCEANIA", field="Election",
         kicker="WELLINGTON · ELECTION",
         headline="NZ final count leaves hung House",
         body="National, ACT and NZ First hold 65 of 130 seats — one short of a majority.",
         why="Another vote is possible.",
         source="Electoral Commission · RNZ · BBC", tag="OFFICIAL",
         chip="65 OF 130", chip_color=NAVY, lat=-41, lon=174, pic="hemicycle",
         pdx=-10, pdy=-8),
    dict(n=4, place="KYIV", region="EUROPE", field="War",
         kicker="KYIV · UKRAINE WAR",
         headline="Russia fires 155 drones overnight",
         body="110 of 155 drones downed; 27 sites hit, 4 killed.",
         why=None,
         source="Ukrainian Air Force · Ukrinform", tag="OFFICIAL",
         chip="155 DRONES", chip_color=RED, lat=50, lon=30, pic="drones",
         pdx=-18, pdy=-12),
    dict(n=5, place="KUWAIT", region="MIDEAST", field="Drone war",
         kicker="KUWAIT · DRONE WAR",
         headline="Two Italians killed in Kuwait",
         body="Technicians hit at air-defence site; Italy blames Iran.",
         why=None,
         source="Reuters · CNN", tag="CONFIRMED",
         chip="2 KILLED", chip_color=RED, lat=29, lon=48, pic="airdefence",
         pdx=16, pdy=-14),
    dict(n=6, place="BRUSSELS", region="EUROPE", field="EU",
         kicker="BRUSSELS · EU SUMMIT",
         headline="EU summit fails on budget",
         body="24 states back €45bn Ukraine loan; talks fail.",
         why=None,
         source="European Council · Reuters", tag="OFFICIAL",
         chip="€45BN", chip_color=NAVY, lat=51, lon=4, pic="eubuilding",
         pdx=-20, pdy=6),
    dict(n=7, place="GAZA", region="MIDEAST", field="Ceasefire",
         kicker="GAZA · CEASEFIRE",
         headline="Israel kills Hamas official",
         body="Abu Nada killed in Deir al-Balah; third since Tue.",
         why=None,
         source="AP · Dawn", tag="CONFIRMED",
         chip="3RD IN 3 DAYS", chip_color=RED, lat=31, lon=34, pic="gaza",
         pdx=14, pdy=12),
    dict(n=8, place="E. CONGO", region="AFRICA", field="Health",
         kicker="E. CONGO · HEALTH",
         headline="Ebola passes 12,000 cases",
         body="12,021 cases, 5,904 dead; responders forced out.",
         why=None,
         source="DRC health ministry", tag="OFFICIAL",
         chip="12,021 CASES", chip_color=RED, lat=-2, lon=29, pic="virus",
         pdx=8, pdy=6),
    dict(n=9, place="NEW YORK", region="N AMER", field="Weather",
         kicker="NEW YORK · WEATHER",
         headline="Storm cuts power to nearly 1m",
         body="Peak 961,000 without power; 2,400+ flights delayed.",
         why=None,
         source="PowerOutage.us · NPR", tag="CONFIRMED",
         chip="961,000 OUT", chip_color=NAVY, lat=41, lon=-74, pic="storm",
         pdx=0, pdy=-10),
    dict(n=10, place="PARIS", region="EUROPE", field="Economy",
         kicker="PARIS · ECONOMY",
         headline="France enters recession",
         body="Q3 GDP fell 0.2%, second straight fall; deficit 5.6%.",
         why=None,
         source="INSEE", tag="OFFICIAL",
         chip="Q3 −0.2%", chip_color=RED, lat=49, lon=2, pic="paris",
         pdx=-6, pdy=-18),
    dict(n=11, place="BERLIN", region="EUROPE", field="Budget",
         kicker="BERLIN · BUDGET",
         headline="Germany backs €556bn budget",
         body="Passed 317–260; borrowing €210.4bn, near a record.",
         why=None,
         source="Bundestag · Reuters", tag="OFFICIAL",
         chip="317–260", chip_color=NAVY, lat=52, lon=13, pic="reichstag",
         pdx=18, pdy=4),
    dict(n=12, place="MOMBASA", region="AFRICA", field="Justice",
         kicker="MOMBASA · JUSTICE",
         headline="Cult pastor convicted in Kenya",
         body="Told followers to fast to death; 29 also convicted.",
         why=None,
         source="Mombasa court · Reuters · BBC", tag="OFFICIAL",
         chip="GUILTY", chip_color=RED, lat=-4, lon=40, pic="courthouse",
         pdx=8, pdy=8),
    dict(n=13, place="TOKYO", region="E ASIA", field="Sport",
         kicker="TOKYO · SPORT",
         headline="Malinin skates to world record",
         body="Beats Nathan Chen's 113.97 from the 2022 Olympics.",
         why=None,
         source="ISU · Japan Times", tag="CONFIRMED",
         chip="114.81 PTS", chip_color=NAVY, lat=36, lon=140, pic="skater",
         pdx=0, pdy=-10),
]

# 27 more stories, numbered 14-40. (city, field, headline)
MORE = [
    ("Mar-a-Lago", "Diplomacy", "Putin welcome at G20"),
    ("Jazan", "Energy", "Houthis hit Aramco refinery"),
    ("Mexico City", "Diplomacy", "DEA tip line protest"),
    ("London", "Cyber", "Benefits sites offline"),
    ("Bogor", "Disaster", "Search ends for 14 miners"),
    ("Washington", "Retail", "Black Friday sales $9.7bn"),
    ("New Delhi", "Politics", "Lok Sabha to grow by 50%"),
    ("Rome", "Hunger", "UN warns of 16 hotspots"),
    ("Karachi", "Disaster", "Building toll 8; 13 missing"),
    ("Bangkok", "Energy", "Refinery fire; units shut"),
    ("Nairobi", "Justice", "Court halts Ebola facility"),
    ("Taiz", "Conflict", "Strike blamed on Saudis kills 11"),
    ("Quetta", "Conflict", "Convoy attack kills 7 soldiers"),
    ("Minsk", "War", "Russia, Ukraine swap war dead"),
    ("Cairo", "Cyber", "AFP hit by cyberattack"),
    ("Dhaka", "Protest", "Tear gas at garment protests"),
    ("Buenos Aires", "Economy", "Money printing banned"),
    ("Jakarta", "Disaster", "Candy factory fire toll hits 26"),
    ("Berlin", "Technology", "SAP weighs cutting 10,000 jobs"),
    ("Helsinki", "Border", "Finland extends border act"),
    ("Kyiv", "Diplomacy", "Zelenskyy warns on sea exports"),
    ("Geneva", "Sport", "Chess title match drawn"),
    ("Kyiv", "War", "1.6m Russian troops lost"),
    ("London", "Migration", "Net migration down to 77,000"),
    ("Warsaw", "Defence", "Poland to sign Palantir deal"),
    ("Taipei", "Diplomacy", "Taiwan, EU eye closer ties"),
    ("Washington", "Markets", "S&P best week since Apr"),
]

STATS = [
    ("65 of 130", "NZ coalition seats; 66 needed"),
    ("+4.2%", "CSI 300 in one day"),
    ("155", "drones fired at Ukraine"),
    ("€556bn", "Germany's 2027 budget"),
    ("961,000", "peak without power"),
]

TIMELINE = [
    ("01:00", "NZ count"),
    ("07:00", "Shanghai close"),
    ("08:11", "DWP offline"),
    ("11:35", "Malinin record"),
    ("18:15", "Pacific Archer hit"),
    ("21:00", "Wall St close"),
]

DATECHECK_LEFT = ("Cairo tanker fire Wed 25 · Macy's parade delay Wed 25 · "
                  "US tariff plan Wed 25 · Niger Sanam attack Thu 26 · "
                  "Ibiza tanker Thu 26 · Venezuela repeat parade Thu 26")
DATECHECK_NOTYET = ("Taiwan local elections Sat 28 · Victoria state election "
                    "Sat 28 · Spain's general election Sun 29")

TAG_COLORS = {"OFFICIAL": (30, 125, 50), "CONFIRMED": (21, 101, 192),
              "REPORTED": (183, 119, 14), "CLAIM": (169, 50, 38)}


def load_grid():
    grid = []
    with open(os.path.join(HERE, "worldmap.txt")) as f:
        for line in f:
            line = line.rstrip("\n")
            if line:
                grid.append(line)
    return grid

# ---------------------------------------------------------------- pictures
# Flat code-drawn illustrations. Each draws inside (x, y, w, h) only.


def _sky(d, x, y, w, h, top, bot=None):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=top)
    if bot is not None:
        d.rectangle([x, y + int(h * 0.62), x + w - 1, y + h - 1], fill=bot)


def _sun(d, cx, cy, r, color=(255, 200, 60)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def _burst(d, cx, cy, r, color=(255, 140, 0)):
    pts = []
    import math
    for i in range(12):
        ang = i * math.pi / 6
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)
    d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35],
              fill=(255, 220, 80))


def pic_ship(d, x, y, w, h):
    _sky(d, x, y, w, h, (178, 216, 235), (18, 58, 110))
    _sun(d, x + int(w * 0.82), y + int(h * 0.22), max(6, h // 10))
    # aircraft
    ax, ay = x + int(w * 0.60), y + int(h * 0.16)
    d.polygon([(ax, ay), (ax + 16, ay + 3), (ax, ay + 6)], fill=(40, 40, 40))
    d.rectangle([ax + 2, ay - 3, ax + 12, ay + 2], fill=(40, 40, 40))
    # ship: hull + containers + bridge
    hy = y + int(h * 0.62)
    d.polygon([(x + int(w * 0.06), hy), (x + int(w * 0.94), hy),
               (x + int(w * 0.86), hy + int(h * 0.30)),
               (x + int(w * 0.14), hy + int(h * 0.30))], fill=(30, 30, 40))
    cw = int(w * 0.13)
    cols = [(200, 60, 40), (40, 120, 200), (220, 180, 40), (60, 160, 90)]
    for i, c in enumerate(cols):
        cx0 = x + int(w * 0.10) + i * (cw + 2)
        d.rectangle([cx0, hy - int(h * 0.20), cx0 + cw, hy - 2], fill=c)
    d.rectangle([x + int(w * 0.72), hy - int(h * 0.34),
                 x + int(w * 0.86), hy - 2], fill=(240, 240, 240))
    # stern hit: burst + smoke at the left end
    _burst(d, x + int(w * 0.10), hy - int(h * 0.06), max(7, h // 9))
    for i, r in enumerate((9, 7, 5)):
        d.ellipse([x + int(w * 0.06) + i * 6, hy - int(h * 0.34) - i * 4,
                   x + int(w * 0.06) + i * 6 + r * 2,
                   hy - int(h * 0.34) - i * 4 + r * 2], fill=(120, 120, 120))


def pic_shanghai(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(16, 32, 64))
    # skyline silhouettes
    base = y + h
    for bx, bw, bh in [(0.02, 0.10, 0.42), (0.14, 0.08, 0.55), (0.24, 0.12, 0.38),
                       (0.62, 0.09, 0.48), (0.74, 0.12, 0.60), (0.88, 0.10, 0.40)]:
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * (bx + bw)), base - 1], fill=(8, 18, 40))
    # Oriental Pearl tower: stem + two spheres
    tx = x + int(w * 0.48)
    d.rectangle([tx - 2, y + int(h * 0.18), tx + 2, base - 1], fill=(220, 120, 160))
    d.ellipse([tx - 9, y + int(h * 0.30), tx + 9, y + int(h * 0.30) + 18],
              fill=(230, 130, 170))
    d.ellipse([tx - 6, y + int(h * 0.55), tx + 6, y + int(h * 0.55) + 12],
              fill=(230, 130, 170))
    # candlesticks rising
    prices = [0.30, 0.26, 0.34, 0.28, 0.40, 0.34, 0.52, 0.44, 0.62, 0.55, 0.72]
    bw = max(3, int(w * 0.045))
    for i, p in enumerate(prices):
        cx0 = x + int(w * 0.05) + i * int(w * 0.085)
        top = y + int(h * (0.85 - p))
        bot = top + max(6, int(h * 0.10))
        col = (60, 200, 110) if i % 2 == 0 else (240, 80, 60)
        d.rectangle([cx0, top, cx0 + bw, bot], fill=col)
        d.line([cx0 + bw // 2, top - 5, cx0 + bw // 2, bot + 5], fill=col, width=1)
    # gold arrow up
    d.line([x + int(w * 0.06), y + int(h * 0.72),
            x + int(w * 0.94), y + int(h * 0.18)], fill=(255, 200, 60), width=3)
    d.polygon([(x + int(w * 0.94), y + int(h * 0.18)),
               (x + int(w * 0.86), y + int(h * 0.18)),
               (x + int(w * 0.94), y + int(h * 0.28))], fill=(255, 200, 60))


def pic_hemicycle(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(242, 244, 247))
    import math
    cx, cy = x + w // 2, y + int(h * 0.98)
    total, got = 130, 65
    idx = 0
    for ring in range(5):
        r = int(h * (0.30 + ring * 0.13))
        n = 16 + ring * 6
        for i in range(n):
            if idx >= total:
                break
            ang = math.pi * (0.08 + 0.84 * i / max(1, n - 1))
            px = cx + int(r * math.cos(ang))
            py = cy - int(r * math.sin(ang) * 0.82)
            col = (36, 86, 166) if idx < got else (180, 186, 192)
            if idx == got:
                col = (200, 16, 46)
            rr = max(2, h // 34)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)
            idx += 1
    d.rectangle([cx - int(w * 0.16), cy - 4, cx + int(w * 0.16), cy - 1],
                fill=(120, 90, 60))


def pic_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(12, 20, 44))
    # city silhouette
    base = y + h
    for bx, bw, bh in [(0.00, 0.12, 0.30), (0.14, 0.09, 0.42), (0.25, 0.13, 0.26),
                       (0.40, 0.10, 0.36), (0.52, 0.11, 0.28), (0.65, 0.09, 0.44),
                       (0.76, 0.12, 0.30), (0.90, 0.10, 0.38)]:
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * (bx + bw)), base - 1], fill=(4, 8, 20))
        for wy in range(2):
            d.rectangle([x + int(w * bx) + 3, base - int(h * bh) + 4 + wy * 9,
                         x + int(w * bx) + 6, base - int(h * bh) + 7 + wy * 9],
                        fill=(255, 200, 60))
    # drones: small dark bodies with red lights
    for fx, fy in [(0.20, 0.22), (0.48, 0.14), (0.74, 0.26)]:
        dx, dy = x + int(w * fx), y + int(h * fy)
        d.ellipse([dx - 5, dy - 3, dx + 5, dy + 3], fill=(60, 60, 70))
        d.line([dx - 9, dy - 4, dx + 9, dy - 4], fill=(150, 150, 160), width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 60, 60))
    _burst(d, x + int(w * 0.86), y + int(h * 0.55), max(6, h // 10))
    _burst(d, x + int(w * 0.10), y + int(h * 0.42), max(5, h // 12))


def pic_airdefence(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 214, 170), (206, 178, 130))
    _sun(d, x + int(w * 0.84), y + int(h * 0.20), max(6, h // 11))
    # radar dish
    rx, ry = x + int(w * 0.24), y + int(h * 0.52)
    d.line([rx, ry, rx, y + int(h * 0.86)], fill=(90, 80, 70), width=3)
    d.pieslice([rx - 16, ry - 16, rx + 16, ry + 6], 180, 360, fill=(150, 150, 150))
    # missile launcher
    lx = x + int(w * 0.55)
    d.rectangle([lx, y + int(h * 0.72), lx + int(w * 0.34), y + int(h * 0.86)],
                fill=(90, 100, 80))
    d.line([lx + 6, y + int(h * 0.72), lx + int(w * 0.30), y + int(h * 0.40)],
           fill=(70, 80, 60), width=4)
    d.line([lx + 16, y + int(h * 0.72), lx + int(w * 0.36), y + int(h * 0.46)],
           fill=(70, 80, 60), width=4)
    # drone in the sky
    dx, dy = x + int(w * 0.68), y + int(h * 0.18)
    d.ellipse([dx - 6, dy - 3, dx + 6, dy + 3], fill=(40, 40, 40))
    d.line([dx - 11, dy - 4, dx + 11, dy - 4], fill=(40, 40, 40), width=2)
    # smoke column
    for i, r in enumerate((7, 9, 11)):
        d.ellipse([x + int(w * 0.88) - r, y + int(h * 0.30) + i * 8 - r,
                   x + int(w * 0.88) + r, y + int(h * 0.30) + i * 8 + r],
                  fill=(110, 110, 110))


def pic_eubuilding(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(214, 226, 240))
    # Berlaymont block with window grid
    bx0, by0 = x + int(w * 0.10), y + int(h * 0.30)
    bx1, by1 = x + int(w * 0.90), y + int(h * 0.92)
    d.rectangle([bx0, by0, bx1, by1], fill=(140, 150, 165))
    d.rectangle([bx0, by0, bx1, by0 + 6], fill=(90, 100, 115))
    for r in range(3):
        for c in range(9):
            wx0 = bx0 + 6 + c * int((bx1 - bx0 - 12) / 9)
            wy0 = by0 + 12 + r * int((by1 - by0 - 18) / 3)
            d.rectangle([wx0, wy0, wx0 + 8, wy0 + 8], fill=(230, 235, 245))
    # circle of stars above
    import math
    cx, cy, rr = x + w // 2, y + int(h * 0.16), max(5, h // 9)
    for i in range(12):
        ang = i * math.pi / 6 - math.pi / 2
        sx, sy = cx + int(rr * math.cos(ang)), cy + int(rr * math.sin(ang) * 0.7)
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 200, 40))
    # flag pole
    fx = x + int(w * 0.06)
    d.line([fx, y + int(h * 0.28), fx, y + int(h * 0.92)], fill=(80, 80, 80), width=2)
    d.rectangle([fx, y + int(h * 0.28), fx + 16, y + int(h * 0.28) + 10],
                fill=(20, 50, 150))


def pic_gaza(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 228, 205), (214, 196, 160))
    base = y + h
    for bx, bw, bh, col in [(0.02, 0.20, 0.55, (190, 170, 135)),
                            (0.26, 0.16, 0.70, (170, 150, 118)),
                            (0.46, 0.22, 0.48, (200, 180, 145)),
                            (0.72, 0.26, 0.62, (178, 158, 124))]:
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * (bx + bw)), base - 1], fill=col)
        for r in range(2):
            for c in range(3):
                d.rectangle([x + int(w * bx) + 4 + c * 12,
                             base - int(h * bh) + 6 + r * 12,
                             x + int(w * bx) + 10 + c * 12,
                             base - int(h * bh) + 12 + r * 12],
                            fill=(90, 80, 65))
    # smoke plume
    for i, r in enumerate((8, 11, 14, 10)):
        d.ellipse([x + int(w * 0.60) - r + i * 3, y + int(h * 0.12) + i * 9 - r,
                   x + int(w * 0.60) + r + i * 3, y + int(h * 0.12) + i * 9 + r],
                  fill=(105, 105, 105))
    # rubble
    for i in range(6):
        d.polygon([(x + int(w * (0.05 + i * 0.15)), base - 2),
                   (x + int(w * (0.10 + i * 0.15)), base - 10),
                   (x + int(w * (0.15 + i * 0.15)), base - 2)],
                  fill=(140, 125, 100))


def pic_virus(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(250, 240, 240))
    import math
    for (fx, fy, fr) in [(0.30, 0.42, 0.20), (0.68, 0.34, 0.16), (0.58, 0.72, 0.13)]:
        cx, cy, r = x + int(w * fx), y + int(h * fy), int(min(w, h) * fr)
        for i in range(10):
            ang = i * math.pi / 5
            x1, y1 = cx + int(r * 0.95 * math.cos(ang)), cy + int(r * 0.95 * math.sin(ang))
            x2, y2 = cx + int(r * 1.35 * math.cos(ang)), cy + int(r * 1.35 * math.sin(ang))
            d.line([x1, y1, x2, y2], fill=(200, 40, 50), width=2)
            d.ellipse([x2 - 2, y2 - 2, x2 + 2, y2 + 2], fill=(200, 40, 50))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 48, 58))
        d.ellipse([cx - r // 3, cy - r // 3, cx, cy], fill=(235, 120, 120))
    for (fx, fy) in [(0.12, 0.80), (0.88, 0.82), (0.90, 0.12)]:
        d.ellipse([x + int(w * fx) - 3, y + int(h * fy) - 3,
                   x + int(w * fx) + 3, y + int(h * fy) + 3], fill=(214, 48, 58))


def pic_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(70, 80, 95))
    # clouds
    for (fx, fy, fr) in [(0.25, 0.22, 0.20), (0.62, 0.16, 0.24), (0.85, 0.30, 0.16)]:
        cx, cy, r = x + int(w * fx), y + int(h * fy), int(w * fr)
        d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=(45, 52, 66))
    # lightning
    lx, ly = x + int(w * 0.48), y + int(h * 0.30)
    d.polygon([(lx, ly), (lx - 8, ly + 18), (lx - 1, ly + 18),
               (lx - 9, ly + 36), (lx + 4, ly + 14), (lx - 3, ly + 14)],
              fill=(255, 220, 60))
    # rain
    for i in range(14):
        rx = x + int(w * (0.05 + i * 0.065))
        ry = y + int(h * (0.42 + (i % 3) * 0.10))
        d.line([rx, ry, rx - 4, ry + 12], fill=(180, 200, 220), width=1)
    # leaning power poles + sagging lines
    base = y + h
    for px0, lean in [(0.12, 6), (0.55, -5)]:
        px = x + int(w * px0)
        d.line([px, base - int(h * 0.34), px + lean, base - int(h * 0.05)],
               fill=(40, 40, 40), width=3)
        d.line([px - 10, base - int(h * 0.30), px + 12, base - int(h * 0.30)],
               fill=(40, 40, 40), width=2)
    d.arc([x + int(w * 0.12), base - int(h * 0.32), x + int(w * 0.55),
           base - int(h * 0.10)], 20, 160, fill=(40, 40, 40), width=1)


def pic_paris(d, x, y, w, h):
    _sky(d, x, y, w, h, (196, 222, 240), (232, 220, 200))
    base = y + h
    # Haussmann buildings
    for bx, bw, bh in [(0.00, 0.22, 0.34), (0.72, 0.28, 0.38)]:
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * (bx + bw)), base - 1], fill=(214, 196, 168))
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * (bx + bw)), base - int(h * bh) + 8], fill=(120, 120, 125))
        for r in range(2):
            for c in range(3):
                d.rectangle([x + int(w * bx) + 5 + c * 14,
                             base - int(h * bh) + 12 + r * 13,
                             x + int(w * bx) + 12 + c * 14,
                             base - int(h * bh) + 20 + r * 13],
                            fill=(90, 80, 70))
    # Eiffel Tower: two legs + crossbars + spire
    cx = x + w // 2
    leg_w = int(w * 0.30)
    d.polygon([(cx - leg_w // 2, base - 1), (cx - 3, y + int(h * 0.10)),
               (cx + 3, y + int(h * 0.10)), (cx + leg_w // 2, base - 1)],
              fill=(150, 110, 70))
    d.rectangle([cx - leg_w // 2 + 2, base - int(h * 0.42),
                 cx + leg_w // 2 - 2, base - int(h * 0.42) + 4], fill=(120, 85, 50))
    d.rectangle([cx - leg_w // 4, base - int(h * 0.66),
                 cx + leg_w // 4, base - int(h * 0.66) + 4], fill=(120, 85, 50))
    d.rectangle([cx - 2, y + int(h * 0.02), cx + 2, y + int(h * 0.12)],
                fill=(150, 110, 70))
    # closed shutters on the street
    d.rectangle([x + int(w * 0.30), base - int(h * 0.16),
                 x + int(w * 0.42), base - 1], fill=(110, 110, 110))
    d.rectangle([x + int(w * 0.58), base - int(h * 0.16),
                 x + int(w * 0.70), base - 1], fill=(110, 110, 110))


def pic_reichstag(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(226, 232, 238))
    base = y + h
    # stone building with columns
    bx0, by0 = x + int(w * 0.08), y + int(h * 0.42)
    bx1 = x + int(w * 0.92)
    d.rectangle([bx0, by0, bx1, base - 1], fill=(196, 182, 158))
    d.rectangle([bx0, by0, bx1, by0 + 8], fill=(160, 145, 120))
    for i in range(6):
        cx0 = bx0 + 8 + i * int((bx1 - bx0 - 16) / 6)
        d.rectangle([cx0, by0 + 10, cx0 + 7, base - 1], fill=(225, 214, 192))
    # glass dome
    cx = x + w // 2
    dr = int(w * 0.20)
    d.pieslice([cx - dr, by0 - int(dr * 0.85), cx + dr, by0 + int(dr * 0.35)],
               180, 360, fill=(120, 180, 210))
    d.line([cx - dr, by0, cx + dr, by0], fill=(90, 140, 170), width=2)
    # German flag
    fx = x + int(w * 0.04)
    d.line([fx, y + int(h * 0.20), fx, y + int(h * 0.90)], fill=(80, 80, 80), width=2)
    for i, c in enumerate([(0, 0, 0), (220, 0, 0), (255, 200, 0)]):
        d.rectangle([fx, y + int(h * 0.20) + i * 5, fx + 16,
                     y + int(h * 0.20) + (i + 1) * 5], fill=c)


def pic_courthouse(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(238, 236, 230))
    base = y + h
    # pediment + columns + steps
    bx0, by0 = x + int(w * 0.12), y + int(h * 0.34)
    bx1 = x + int(w * 0.88)
    cx = x + w // 2
    d.polygon([(bx0, by0), (cx, y + int(h * 0.12)), (bx1, by0)], fill=(210, 204, 190))
    d.rectangle([bx0, by0, bx1, by0 + 6], fill=(180, 172, 156))
    for i in range(5):
        cx0 = bx0 + 10 + i * int((bx1 - bx0 - 20) / 5)
        d.rectangle([cx0, by0 + 6, cx0 + 8, base - int(h * 0.14)], fill=(250, 248, 242))
    d.rectangle([bx0 - 6, base - int(h * 0.14), bx1 + 6, base - int(h * 0.10)],
                fill=(190, 184, 172))
    d.rectangle([bx0 - 12, base - int(h * 0.08), bx1 + 12, base - int(h * 0.04)],
                fill=(170, 164, 152))
    # scales of justice on the pediment
    sx, sy = cx, y + int(h * 0.20)
    d.line([sx, sy - 6, sx, sy + 6], fill=(120, 100, 60), width=2)
    d.line([sx - 8, sy - 4, sx + 8, sy - 4], fill=(120, 100, 60), width=2)
    d.polygon([(sx - 8, sy - 4), (sx - 12, sy + 4), (sx - 4, sy + 4)],
              fill=(120, 100, 60))
    d.polygon([(sx + 8, sy - 4), (sx + 12, sy + 4), (sx + 4, sy + 4)],
              fill=(120, 100, 60))


def pic_skater(d, x, y, w, h):
    _sky(d, x, y, w, h, (228, 240, 248), (168, 205, 228))
    # rink lines
    d.line([x, y + int(h * 0.78), x + w, y + int(h * 0.78)],
           fill=(255, 255, 255), width=2)
    d.line([x, y + int(h * 0.88), x + w, y + int(h * 0.88)],
           fill=(255, 255, 255), width=1)
    # skater: head, torso, arms, legs, blade
    cx, cy = x + int(w * 0.48), y + int(h * 0.42)
    d.ellipse([cx - 6, cy - 16, cx + 6, cy - 4], fill=(30, 30, 40))  # head
    d.line([cx, cy - 4, cx + 4, cy + 16], fill=(30, 30, 40), width=4)  # torso
    d.line([cx + 2, cy + 2, cx + 18, cy - 8], fill=(30, 30, 40), width=3)  # arm up
    d.line([cx + 2, cy + 2, cx - 14, cy + 10], fill=(30, 30, 40), width=3)  # arm back
    d.line([cx + 4, cy + 16, cx + 2, cy + 34], fill=(30, 30, 40), width=4)  # standing leg
    d.line([cx + 4, cy + 16, cx + 22, cy + 26], fill=(30, 30, 40), width=4)  # free leg
    d.line([cx - 2, cy + 34, cx + 10, cy + 34], fill=(180, 180, 190), width=2)  # blade
    # motion lines
    for i in range(3):
        d.line([x + int(w * 0.08), y + int(h * (0.55 + i * 0.08)),
                x + int(w * 0.30), y + int(h * (0.55 + i * 0.08))],
               fill=(255, 255, 255), width=2)


PICS = {"ship": pic_ship, "shanghai": pic_shanghai, "hemicycle": pic_hemicycle,
        "drones": pic_drones, "airdefence": pic_airdefence,
        "eubuilding": pic_eubuilding, "gaza": pic_gaza, "virus": pic_virus,
        "storm": pic_storm, "paris": pic_paris, "reichstag": pic_reichstag,
        "courthouse": pic_courthouse, "skater": pic_skater}

# ---------------------------------------------------------------- layout

def draw_scene(d, s, x, y, w, h, size):
    pic_h = {"big": 112, "mid": 76, "small": 48}[size]
    head_px = {"big": 23, "mid": 18, "small": 17}[size]
    body_px = {"big": 13, "mid": 11, "small": 11}[size]
    kick_px = {"big": 13, "mid": 12, "small": 11}[size]
    src_px = {"big": 11, "mid": 10, "small": 10}[size]
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=(198, 204, 210), width=1)
    PICS[s["pic"]](d, x + 1, y + 1, w - 2, pic_h)
    # stat chip, top-right on the picture
    cf = sans_bold(11 if size == "big" else 10)
    tw = text_w(d, s["chip"], cf)
    cx0 = x + w - tw - 13
    d.rectangle([cx0, y + 6, cx0 + tw + 10, y + 6 + cf.size + 6],
                fill=s["chip_color"])
    d.text((cx0 + 5, y + 9), s["chip"], font=cf, fill=WHITE)
    # number badge, top-left on the picture
    r = 11 if size == "big" else 9
    bx, by = x + 6, y + 6
    d.ellipse([bx, by, bx + 2 * r, by + 2 * r], fill=RED, outline=WHITE, width=1)
    nf = sans_bold(13 if size == "big" else 11)
    num = str(s["n"])
    d.text((bx + r - text_w(d, num, nf) // 2, by + r - nf.size // 2 - 1),
           num, font=nf, fill=WHITE)
    # kicker
    ky = y + pic_h + 5
    kf = sans_bold(kick_px)
    if text_w(d, s["kicker"], kf) > w - 12:
        raise SystemExit(f"kicker too wide at scene {s['n']}: {s['kicker']!r}")
    d.text((x + 6, ky), s["kicker"], font=kf, fill=REGION_COLORS[s["region"]])
    # headline
    hy = ky + kick_px + 4
    hf = serif_bold(head_px)
    hlines = fit_lines(d, s["headline"], hf, w - 12, 2,
                       f"scene {s['n']} headline")
    for i, ln in enumerate(hlines):
        d.text((x + 6, hy + i * (head_px + 2)), ln, font=hf, fill=INK)
    # body
    byy = hy + len(hlines) * (head_px + 2) + 3
    bf = sans(body_px)
    blines = fit_lines(d, s["body"], bf, w - 12, 2, f"scene {s['n']} body")
    for i, ln in enumerate(blines):
        d.text((x + 6, byy + i * (body_px + 2)), ln, font=bf, fill=(40, 44, 50))
    yy = byy + len(blines) * (body_px + 2) + 2
    # why-it-matters (top row only)
    if size == "big" and s.get("why"):
        wf = sans_italic(11)
        wline = fit_lines(d, "WHY IT MATTERS: " + s["why"], wf, w - 12, 1,
                          f"scene {s['n']} why")
        d.text((x + 6, yy), wline[0], font=wf, fill=(120, 30, 30))
        yy += 14
    # source + verification tag
    sy = yy + 1
    sf = sans(src_px)
    tf = sans_bold(10)
    tag = s["tag"]
    tagw = text_w(d, tag, tf) + 8
    d.rectangle([x + w - 6 - tagw, sy, x + w - 6, sy + 13],
                fill=TAG_COLORS[tag])
    d.text((x + w - 6 - tagw + 4, sy + 1), tag, font=tf, fill=WHITE)
    src = s["source"]
    if text_w(d, src, sf) > w - 12 - tagw - 6:
        src = src.split("·")[0].strip()
    d.text((x + 6, sy), src, font=sf, fill=GREY)
    if sy + 13 > y + h - 1:
        raise SystemExit(f"scene {s['n']} overflows bottom: {sy + 13} > {y + h - 1}")


def draw_stats(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=NAVY)
    tf = sans_bold(13)
    title = "THE DAY IN NUMBERS"
    d.text((x + (w - text_w(d, title, tf)) // 2, y + 8), title, font=tf,
           fill=(255, 200, 60))
    d.line([x + 10, y + 30, x + w - 10, y + 30], fill=(90, 110, 150), width=1)
    slot = (h - 38) // len(STATS)
    for i, (big, label) in enumerate(STATS):
        sy = y + 38 + i * slot
        bf = serif_bold(29)
        d.text((x + 12, sy), big, font=bf, fill=WHITE)
        lf = sans(11)
        llines = fit_lines(d, label, lf, w - 24, 1, f"stat {i}")
        d.text((x + 12, sy + 32), llines[0], font=lf, fill=(190, 200, 215))


def draw_pills(d, x, y, total_w, counts):
    # widths proportional to counts, min 70px; leftover goes to the largest
    widths = {r: max(70, int(counts[r] * 22)) for r in REGION_ORDER}
    leftover = total_w - sum(widths.values()) - 4 * (len(REGION_ORDER) - 1)
    biggest = max(REGION_ORDER, key=lambda r: counts[r])
    widths[biggest] += leftover
    cx = x
    f = sans_bold(11)
    for r in REGION_ORDER:
        wpx = widths[r]
        d.rounded_rectangle([cx, y, cx + wpx - 1, y + 23], radius=11,
                            fill=REGION_COLORS[r])
        label = f"{r} {counts[r]}"
        d.text((cx + (wpx - text_w(d, label, f)) // 2, y + 5), label, font=f,
               fill=WHITE)
        cx += wpx + 4


def draw_timeline(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=NAVY)
    label = "FRIDAY IN UTC"
    # auto-shrink the font until the whole line fits
    for px in (12, 11, 10):
        f = sans_bold(px)
        segs = []
        total = text_w(d, label + "  ", f)
        for t, ev in TIMELINE:
            total += text_w(d, t + " " + ev + " · ", f)
        total -= text_w(d, " · ", f)
        if total <= w - 16:
            break
    else:
        raise SystemExit(f"timeline too wide even at 10px: {total} > {w - 16}")
    cx = x + (w - total) // 2
    cy = y + (h - f.size) // 2 - 1
    d.text((cx, cy), label, font=f, fill=(255, 200, 60))
    cx += text_w(d, label + "  ", f)
    for i, (t, ev) in enumerate(TIMELINE):
        d.text((cx, cy), t, font=f, fill=(255, 200, 60))
        cx += text_w(d, t + " ", f)
        d.text((cx, cy), ev, font=f, fill=WHITE)
        cx += text_w(d, ev, f)
        if i < len(TIMELINE) - 1:
            d.text((cx, cy), " · ", font=f, fill=(140, 160, 190))
            cx += text_w(d, " · ", f)


def draw_map(d, x, y, w, h, grid):
    rows, cols = len(grid), len(grid[0])
    cw, ch = w / cols, h / rows
    dot = (64, 74, 84)
    for r, line in enumerate(grid):
        for c, ch_ in enumerate(line):
            if ch_ == "#":
                px, py = x + c * cw + cw / 2, y + r * ch + ch / 2
                rr = 1.2
                d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=dot)
    # pins: dot at the true position, numbered label offset with a leader
    nf = sans_bold(9)
    for s in SCENES:
        px = x + (s["lon"] + 180) / 360 * w
        py = y + (84 - s["lat"]) / 142 * h
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        lx, ly = px + s["pdx"], py + s["pdy"]
        d.line([px, py, lx, ly], fill=(120, 120, 120), width=1)
        r = 6.5
        d.ellipse([lx - r, ly - r, lx + r, ly + r],
                  fill=REGION_COLORS[s["region"]], outline=WHITE, width=1)
        num = str(s["n"])
        d.text((lx - text_w(d, num, nf) // 2, ly - nf.size // 2 - 1), num,
               font=nf, fill=WHITE)


def render():
    # counts, computed from the data (never hard-coded in the artwork)
    regions = {}
    fields = set()
    for s in SCENES:
        regions[s["region"]] = regions.get(s["region"], 0) + 1
        fields.add(s["field"])
    for city, field, _ in MORE:
        fields.add(field)
    # region of each list item is implied by its city; counted by hand-check:
    # list regions: N AMER 2 (Mar-a-Lago, Washington x2 -> 3), MIDEAST 1,
    # LATAM 2, EUROPE 10, SE ASIA 3, S ASIA 4, AFRICA 2, E ASIA 0... -> total
    # computed below from the explicit per-item region table.
    list_regions = ["N AMER", "MIDEAST", "LATAM", "EUROPE", "SE ASIA",
                    "N AMER", "S ASIA", "EUROPE", "S ASIA", "SE ASIA",
                    "AFRICA", "MIDEAST", "S ASIA", "EUROPE", "AFRICA",
                    "S ASIA", "LATAM", "SE ASIA", "EUROPE", "EUROPE",
                    "EUROPE", "EUROPE", "EUROPE", "EUROPE", "EUROPE",
                    "E ASIA", "N AMER"]
    assert len(list_regions) == len(MORE) == 27
    for r in list_regions:
        regions[r] = regions.get(r, 0) + 1
    total = len(SCENES) + len(MORE)
    assert total == 40, total
    assert sum(regions.values()) == 40, regions
    n_regions = len([r for r in regions if regions[r] > 0])
    n_fields = len(fields)
    grid = load_grid()

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top band
    d.rectangle([0, 0, W - 1, 23], fill=NAVY)
    bf = sans_bold(13)
    d.text((M, 5), "THE WORLD IN ONE DAY", font=bf, fill=WHITE)
    counts_txt = f"{total} STORIES · {n_regions} REGIONS · {n_fields} FIELDS"
    d.text((W - M - text_w(d, counts_txt, bf), 5), counts_txt, font=bf,
           fill=(255, 200, 60))
    # masthead (shrink until it fits)
    mast = "Friday 27 November 2026"
    mpx = 76
    while text_w(d, mast, serif_bold(mpx)) > W - 2 * M and mpx > 40:
        mpx -= 2
    mf = serif_bold(mpx)
    d.text(((W - text_w(d, mast, mf)) // 2, 26), mast, font=mf, fill=NAVY)
    d.line([M, 112, W - M, 112], fill=NAVY, width=2)
    # kicker (shrink until it fits)
    kicker = ("US disables Iran blockade runner · Chinese shares soar · "
              "New Zealand's coalition falls a seat short")
    kpx = 18
    while text_w(d, kicker, sans_bold(kpx)) > W - 2 * M and kpx > 12:
        kpx -= 1
    kf = sans_bold(kpx)
    d.text(((W - text_w(d, kicker, kf)) // 2, 116), kicker, font=kf, fill=RED)
    # region pills
    draw_pills(d, M, 138, W - 2 * M, regions)
    # timeline
    draw_timeline(d, M, 164, W - 2 * M, 26)
    # top row: 3 big scenes + stats column
    top_y, top_h = 194, 264
    sw, gap = 258, 8
    for i, s in enumerate(SCENES[:3]):
        draw_scene(d, s, M + i * (sw + gap), top_y, sw, top_h, "big")
    stat_x = M + 3 * (sw + gap)
    draw_stats(d, stat_x, top_y, W - M - stat_x, top_h)
    # row 2: scenes 4-8
    row2_y, row2_h = 466, 190
    mw = 192
    for i, s in enumerate(SCENES[3:8]):
        draw_scene(d, s, M + 2 + i * (mw + gap), row2_y, mw, row2_h, "mid")
    # row 3: scenes 9-13
    row3_y, row3_h = 664, 152
    for i, s in enumerate(SCENES[8:13]):
        draw_scene(d, s, M + 2 + i * (mw + gap), row3_y, mw, row3_h, "small")
    # section header
    hf = sans_bold(13)
    d.text((M, 822), "ALSO ON FRIDAY 27 NOVEMBER — 27 MORE STORIES",
           font=hf, fill=NAVY)
    d.text((W - M - text_w(d, "WHERE IT HAPPENED · PINS = PICTURED STORIES 1–13",
                           hf), 822),
           "WHERE IT HAPPENED · PINS = PICTURED STORIES 1–13", font=hf,
           fill=NAVY)
    d.line([M, 838, W - M, 838], fill=NAVY, width=1)
    # list: 3 columns x 9 rows
    list_x0, list_y0 = M, 844
    col_w = 212
    lf = sans(10)
    nlf = sans_bold(10)
    for i, (city, field, head) in enumerate(MORE):
        col, row = divmod(i, 9)
        lx = list_x0 + col * (col_w + 4)
        ly = list_y0 + row * 12
        num = str(14 + i)
        d.text((lx, ly), num, font=nlf, fill=RED)
        item = f"{city}: {head}"
        if text_w(d, item, lf) > col_w - text_w(d, num + " ", nlf):
            raise SystemExit(f"list item too wide: {item!r}")
        d.text((lx + text_w(d, num + " ", nlf), ly), item, font=lf, fill=INK)
    # map, bottom-right (caption omitted: the header already says it)
    map_x, map_y, map_w, map_h = 668, 844, W - M - 668, 102
    draw_map(d, map_x, map_y, map_w, map_h, grid)
    # date check box (3 lines)
    by0, by1 = 950, 994
    d.rectangle([M, by0, W - M - 1, by1], outline=RED, width=2)
    df = sans(11)
    dbf = sans_bold(11)
    l1 = ("Left out, from an earlier day: Cairo tanker fire "
          "Wed 25 · Macy's parade delay Wed 25 · US tariff plan Wed 25")
    l2 = ("Niger Sanam attack Thu 26 · Ibiza tanker Thu 26 · "
          "Venezuela repeat parade Thu 26")
    l3 = ("Not yet happened: Taiwan local elections Sat 28 · Victoria state "
          "election Sat 28 · Spain's general election Sun 29")
    # line 1: bold red label + text; lines 2-3: plain
    lab = "DATE CHECK   "
    if text_w(d, lab, dbf) + text_w(d, l1, df) > W - 2 * M - 16:
        raise SystemExit("date-check line 1 too wide")
    d.text((M + 8, by0 + 5), lab, font=dbf, fill=RED)
    d.text((M + 8 + text_w(d, lab, dbf), by0 + 5), l1, font=df, fill=INK)
    for j, ln in enumerate((l2, l3), start=1):
        if text_w(d, ln, df) > W - 2 * M - 16:
            raise SystemExit(f"date-check line too wide: {ln!r}")
        d.text((M + 8, by0 + 5 + j * 13), ln, font=df, fill=INK)
    # how-sure legend
    hsf = sans(10)
    hs = ("HOW SURE   OFFICIAL = an authority's own word or count  ·  "
          "CONFIRMED = carried by 2+ outlets  ·  REPORTED = one named outlet  ·  "
          "CLAIM = one side's account, not verified")
    d.text((M, 998), hs, font=hsf, fill=(40, 44, 50))
    # footer
    ff = sans(10)
    d.text((M, 1011),
           "Sources: Reuters · AP · AFP · Al Jazeera · CENTCOM · GOV.UK · "
           "INSEE · Xinhua · RNZ · ISU · FAO/WFP. "
           "Pictures and map drawn in code.",
           font=ff, fill=GREY)
    foot_r = "PAGE 1 · WORLD NEWS · 40 STORIES · ALL VERIFIED 27 NOV 2026"
    d.text((W - M - text_w(d, foot_r, ff), 1011), foot_r, font=ff, fill=GREY)
    return img


def main():
    img = render()
    out = os.path.join(HERE, "entry.jpg")
    img.save(out, "JPEG", quality=88)
    data = open(out, "rb").read()
    print("bytes:", len(data))
    print("sha256:", hashlib.sha256(data).hexdigest())
    assert len(data) <= 1048576, "over 1 MiB"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
