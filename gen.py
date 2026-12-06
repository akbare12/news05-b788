#!/usr/bin/env python3
"""Render the 5 Dec 2026 world-news edition (build-time only, PIL)."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1600, 2400
CREAM = (244, 236, 216); INK = (20, 32, 43); DARK = (13, 43, 62)
RED = (180, 35, 24); GOLD = (217, 164, 65); TEAL = (18, 110, 110)
PAPER = (252, 248, 236); MUT = (92, 102, 110); WHITE = (255, 255, 255)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(p, s): return ImageFont.truetype(p, s)
img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img, "RGBA")

def wrap(text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, font, fill=INK, width=None, lh=None, max_lines=9, align="left"):
    lines = wrap(s, font, width) if width else [s]
    lh = lh or int(font.size * 1.18)
    for i, ln in enumerate(lines[:max_lines]):
        xx = x
        if align == "right" and width: xx = x + width - d.textlength(ln, font=font)
        if align == "center" and width: xx = x + (width - d.textlength(ln, font=font)) / 2
        d.text((xx, y + i * lh), ln, font=font, fill=fill)
    return y + min(len(lines), max_lines) * lh

def badge(x, y, n, r=19, fill=RED):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=fill, outline=WHITE, width=3)
    f = F(SANSB, 21 if n < 10 else 18)
    d.text((x + r - d.textlength(str(n), font=f) / 2, y + r - 13), str(n), font=f, fill=WHITE)

def pill(x, y, s):
    col = {"CONFIRMED": (22, 122, 74), "REPORTED": (176, 116, 18), "CLAIM": RED,
           "DATE CHECK": (90, 70, 140)}[s]
    f = F(SANSB, 15); w = d.textlength(s, font=f) + 20
    d.rounded_rectangle([x, y, x + w, y + 26], 13, fill=col)
    d.text((x + 10, y + 4), s, font=f, fill=WHITE)
    return w

def scene(box, kind, accent):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    snap = img.copy()
    skies = {"ballot": (250, 205, 120), "kyiv": (52, 64, 96), "hood": (196, 214, 228),
             "missile": (38, 48, 78), "jet": (150, 196, 224), "tunnel": (70, 58, 52),
             "mine": (214, 186, 150), "bitcoin": (28, 34, 54), "power": (44, 52, 72),
             "forum": (222, 206, 170), "tanker": (140, 190, 214), "sarov": (120, 130, 140),
             "protest": (236, 200, 160)}
    d.rectangle(box, fill=skies[kind])
    for i in range(6):
        d.rectangle([x0, y0 + h * i / 6, x1, y0 + h * (i + 1) / 6],
                    fill=(255, 255, 255, 10 + i * 7))
    gy = y1 - h * 0.22
    d.rectangle([x0, gy, x1, y1], fill=(38, 52, 48) if kind not in ("tanker", "jet") else (26, 92, 128))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "ballot":
        d.ellipse([x1 - 90, y0 + 18, x1 - 34, y0 + 74], fill=(255, 236, 160))
        d.rounded_rectangle([cx - 95, gy - 92, cx + 95, gy + 8], 10, fill=(250, 248, 240), outline=INK, width=4)
        d.rectangle([cx - 70, gy - 92, cx + 70, gy - 76], fill=INK)
        for i, c in enumerate([(200, 60, 50), (40, 110, 180), (240, 180, 40), (60, 160, 90)]):
            d.ellipse([cx - 66 + i * 36, gy - 58, cx - 38 + i * 36, gy - 30], fill=c, outline=INK, width=2)
        d.polygon([(cx - 150, gy + 8), (cx - 105, gy - 120), (cx - 60, gy + 8)], fill=(34, 120, 80))
        d.polygon([(cx + 60, gy + 8), (cx + 110, gy - 105), (cx + 155, gy + 8)], fill=(180, 60, 50))
    elif kind in ("kyiv", "sarov", "forum", "protest"):
        for i in range(7):
            bx = x0 + 14 + i * (w - 28) / 7; bh = h * (0.34 + 0.1 * ((i * 37) % 4) / 3)
            d.rectangle([bx, gy - bh, bx + (w - 28) / 7 - 8, gy], fill=(24, 30, 44) if kind == "kyiv" else (96, 88, 78))
            for r in range(3):
                for c in range(2):
                    if (i + r + c) % 3: d.rectangle([bx + 8 + c * 18, gy - bh + 12 + r * 24, bx + 20 + c * 18, gy - bh + 26 + r * 24], fill=(255, 214, 120))
        if kind == "kyiv":
            for i in range(5):
                px, py = x0 + 40 + i * w / 5.2, y0 + 26 + (i % 3) * 22
                d.polygon([(px, py), (px + 26, py + 8), (px + 4, py + 16)], fill=(220, 226, 235))
                d.line([px, py + 8, px - 34, py + 30], fill=(255, 170, 80), width=3)
            d.ellipse([cx - 46, gy - 70, cx + 46, gy - 6], fill=(255, 140, 50, 190))
            d.ellipse([cx - 26, gy - 52, cx + 26, gy - 8], fill=(255, 214, 110, 220))
        if kind == "forum":
            d.polygon([(cx - 110, gy - 120), (cx, gy - 185), (cx + 110, gy - 120)], fill=TEAL)
            d.rectangle([cx - 95, gy - 120, cx + 95, gy], fill=(240, 232, 210))
            for i in range(5): d.rectangle([cx - 78 + i * 36, gy - 104, cx - 62 + i * 36, gy - 8], fill=(120, 110, 92))
        if kind == "protest":
            for i in range(9):
                px = x0 + 26 + i * (w - 52) / 8
                d.ellipse([px - 11, gy - 52, px + 11, gy - 30], fill=(226, 184, 148))
                d.rectangle([px - 13, gy - 30, px + 13, gy + 6], fill=[RED, TEAL, GOLD, DARK][i % 4])
                if i % 3 == 0:
                    d.line([px + 12, gy - 34, px + 12, gy - 104], fill=INK, width=3)
                    d.rectangle([px + 12, gy - 104, px + 52, gy - 80], fill=[(30, 140, 80), RED, GOLD][(i // 3) % 3])
        if kind == "sarov":
            d.ellipse([cx - 60, gy - 150, cx + 60, gy - 30], fill=(210, 214, 218, 200))
            d.ellipse([cx - 34, gy - 176, cx + 40, gy - 96], fill=(230, 232, 234, 200))
            d.rectangle([cx + 70, gy - 150, cx + 92, gy], fill=(80, 84, 90))
    elif kind == "hood":
        d.rectangle([cx - 150, gy - 118, cx + 150, gy], fill=(238, 232, 216), outline=INK, width=3)
        d.polygon([(cx - 165, gy - 118), (cx, gy - 178), (cx + 165, gy - 118)], fill=(120, 52, 44))
        for i in range(6): d.rectangle([cx - 128 + i * 46, gy - 96, cx - 104 + i * 46, gy - 10], fill=(150, 170, 190))
        d.line([cx, gy - 178, cx, gy - 228], fill=INK, width=4)
        for i in range(4): d.rectangle([cx, gy - 228 + i * 11, cx + 74, gy - 219 + i * 11], fill=RED if i % 2 == 0 else WHITE)
        d.rectangle([cx, gy - 228, cx + 32, gy - 196], fill=(30, 60, 140))
    elif kind == "missile":
        d.arc([x0 + 30, y0 + 16, x1 - 30, y1 + 60], 180, 330, fill=(255, 190, 90), width=5)
        d.polygon([(cx + 90, y0 + 44), (cx + 138, y0 + 30), (cx + 112, y0 + 66)], fill=(235, 238, 242))
        d.ellipse([cx + 58, y0 + 30, cx + 118, y0 + 86], fill=(255, 150, 60, 210))
        for i in range(6):
            bx = x0 + 16 + i * (w - 32) / 6
            d.rectangle([bx, gy - 54 - (i % 3) * 20, bx + (w - 32) / 6 - 10, gy], fill=(20, 26, 42))
            d.rectangle([bx + 10, gy - 40, bx + 24, gy - 26], fill=(255, 220, 140))
    elif kind == "jet":
        d.polygon([(cx - 150, cy), (cx + 40, cy - 26), (cx + 160, cy + 6), (cx + 40, cy + 22), (cx - 60, cy + 52), (cx - 40, cy + 8)], fill=(70, 86, 104))
        d.polygon([(cx - 30, cy - 12), (cx + 30, cy - 74), (cx + 66, cy - 8)], fill=(52, 68, 88))
        d.ellipse([cx + 66, cy - 14, cx + 118, cy + 4], fill=(170, 220, 245))
        for i in range(5): d.line([x0 + 20, gy + 14 + i * 13, x1 - 20, gy + 8 + i * 13], fill=(190, 226, 240), width=3)
        d.ellipse([cx - 128, cy + 58, cx - 104, cy + 82], fill=(255, 150, 60))
    elif kind == "tunnel":
        d.polygon([(x0, gy + 10), (cx - 60, y0 + 24), (cx + 90, y0 + 40), (x1, gy + 10)], fill=(104, 92, 80))
        d.pieslice([cx - 105, gy - 150, cx + 105, gy + 60], 180, 360, fill=(16, 14, 14))
        d.rectangle([cx - 105, gy - 45, cx + 105, gy + 10], fill=(16, 14, 14))
        for i in range(5):
            fx = cx - 70 + i * 34
            d.polygon([(fx, gy), (fx + 16, gy - 66 - (i % 3) * 22), (fx + 32, gy)], fill=(255, 120, 40, 220))
        d.rectangle([cx - 58, gy - 34, cx + 58, gy - 6], fill=(60, 66, 74))
    elif kind == "mine":
        for i, hh in enumerate([0.62, 0.82, 0.55]):
            px = x0 + i * w / 3
            d.polygon([(px - 20, gy + 8), (px + w / 6, y1 - h * hh), (px + w / 3 + 20, gy + 8)], fill=[(150, 116, 84), (124, 96, 70), (164, 130, 94)][i])
            d.polygon([(px + w / 6 - 26, y1 - h * hh + 34), (px + w / 6, y1 - h * hh), (px + w / 6 + 26, y1 - h * hh + 34)], fill=WHITE)
        d.rectangle([cx - 70, gy - 44, cx + 70, gy], fill=(70, 62, 54))
        d.polygon([(cx - 84, gy - 44), (cx, gy - 84), (cx + 84, gy - 44)], fill=(44, 40, 38))
    elif kind == "bitcoin":
        pts = [(x0 + 24 + i * (w - 48) / 6, y0 + 34 + [0, 26, 14, 58, 84, 70, 108][i] * h / 190) for i in range(7)]
        d.line(pts, fill=(255, 92, 80), width=6)
        for p in pts: d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=WHITE)
        r = min(w, h) * 0.30
        d.ellipse([cx - r, cy - r + 16, cx + r, cy + r + 16], fill=(247, 168, 32), outline=(255, 220, 150), width=6)
        f = F(SANSB, int(r * 1.15)); d.text((cx - d.textlength("B", font=f) / 2, cy - r * 0.62 + 16), "B", font=f, fill=WHITE)
    elif kind == "power":
        for i in range(3):
            px = x0 + w * (0.22 + 0.28 * i)
            d.line([px, gy + 8, px, y0 + 34], fill=(190, 198, 208), width=6)
            d.line([px - 52, y0 + 58, px + 52, y0 + 58], fill=(190, 198, 208), width=5)
            d.line([px - 40, y0 + 92, px + 40, y0 + 92], fill=(190, 198, 208), width=4)
            d.line([px - 30, gy + 8, px, y0 + 92], fill=(150, 158, 168), width=3)
            d.line([px + 30, gy + 8, px, y0 + 92], fill=(150, 158, 168), width=3)
        d.line([x0 + 10, y0 + 58, x1 - 10, y0 + 74], fill=(120, 130, 142), width=3)
        d.ellipse([x1 - 84, y0 + 20, x1 - 40, y0 + 64], fill=(238, 240, 226))
    elif kind == "tanker":
        d.polygon([(x0 + 34, gy - 34), (x1 - 34, gy - 34), (x1 - 84, gy + 34), (x0 + 84, gy + 34)], fill=(44, 54, 66))
        d.rectangle([x0 + 70, gy - 58, x1 - 130, gy - 34], fill=(150, 62, 48))
        d.rectangle([x1 - 122, gy - 104, x1 - 66, gy - 34], fill=(238, 240, 242))
        for i in range(4):
            fx = cx - 90 + i * 44
            d.polygon([(fx, gy - 52), (fx + 18, gy - 118 - (i % 2) * 26), (fx + 36, gy - 52)], fill=(255, 124, 42, 225))
        for i in range(4): d.line([x0 + 16, gy + 44 + i * 12, x1 - 16, gy + 38 + i * 12], fill=(200, 232, 244), width=3)
    # clip any shape overflow back to the scene box
    img.paste(snap.crop((0, 0, W, y0)), (0, 0))
    img.paste(snap.crop((0, y1, W, H)), (0, y1))
    img.paste(snap.crop((0, y0, x0, y1)), (0, y0))
    img.paste(snap.crop((x1, y0, W, y1)), (x1, y0))
    d.rectangle(box, outline=(20, 32, 43, 90), width=2)

# ---- masthead ----
d.rectangle([0, 0, W, 252], fill=DARK)
d.rectangle([0, 0, 26, 252], fill=GOLD)
text(58, 30, "THE WORLD IN ONE DAY", F(SANSB, 30), GOLD)
text(58, 74, "29 stories · 13 pictured · 6 regions", F(SANS, 27), (205, 220, 230))
text(58, 128, "Every number labelled: CONFIRMED / REPORTED / CLAIM", F(SANS, 24), (170, 196, 212))
text(700, 26, "Saturday", F(SERIF, 64), WHITE, width=852, align="right")
text(700, 104, "5 December 2026", F(SERIF, 76), WHITE, width=852, align="right")
text(700, 196, "Daily edition — checked against the date", F(SANSB, 24), GOLD, width=852, align="right")
d.rectangle([0, 252, W, 296], fill=RED)
text(24, 261, "GAMBIA VOTES  •  KYIV BARRAGE  •  FORT HOOD 1PM CST  •  HORMUZ F-16 CLAIM  •  BITCOIN BELOW $50K",
     F(SANSB, 25), WHITE, width=1552, align="center")

# ---- KPI strip (staggered 7) ----
kpis = [("1.15M", "Gambia voters"), ("4", "Kyiv/Kaniv killed"), ("123", "drones overnight"),
        ("26", "Fujian tunnel dead"), ("5 + ~30", "killed / hostages"),
        ("1961", "last US execution"), ("3rd", "night over Riyadh")]
kw = 1552 / 7
for i, (v, lab) in enumerate(kpis):
    x = 24 + i * kw; y = 308 + (14 if i % 2 else 0)
    d.rounded_rectangle([x + 4, y, x + kw - 4, y + 84], 10, fill=PAPER, outline=(196, 182, 150), width=2)
    d.rectangle([x + 4, y, x + kw - 4, y + 8], fill=[RED, TEAL, GOLD, DARK][i % 4])
    text(x + 8, y + 12, v, F(SERIF, 36), INK, width=kw - 16, align="center")
    text(x + 8, y + 54, lab, F(SANSB, 16), MUT, width=kw - 16, align="center", max_lines=1)

HEROES = [
    (1, "ballot", "AFRICA · ELECTION", "Gambia votes as Barrow seeks a third term",
     "1.15M voters, 7 candidates, ballots cast with marbles.", "CONFIRMED",
     "WHY: a marble-ballot test of the incumbent."),
    (2, "kyiv", "EUROPE · WAR", "Russian barrage hits Kyiv and Kaniv overnight",
     "123 drones and 25 cruise missiles; 4 killed.", "CONFIRMED",
     "WHY: the grid war widens beyond the capital."),
    (3, "hood", "NORTH AMERICA · JUSTICE", "Fort Hood: Hasan firing squad set for 1pm CST",
     "First US military execution since 1961; scheduled, not yet carried out.", "CONFIRMED",
     "WHY: a 2009 massacre reaches a historic sentence."),
]
# hero 1 wide left
d.rounded_rectangle([24, 416, 784, 908], 14, fill=PAPER, outline=(196, 182, 150), width=2)
scene([40, 432, 768, 656], HEROES[0][1], TEAL); badge(56, 448, 1, 24)
y = text(48, 668, HEROES[0][2], F(SANSB, 20), RED)
y = text(48, y + 2, HEROES[0][3], F(SERIF, 43), INK, width=712, lh=50, max_lines=2)
y = text(48, y + 4, HEROES[0][4], F(SANS, 25), (52, 64, 74), width=712, lh=31, max_lines=2)
pill(48, 862, HEROES[0][5])
text(230, 864, HEROES[0][6], F(SANSB, 19), TEAL, width=530, lh=23, max_lines=2)
# heroes 2-3 stacked right
for j, hero in enumerate(HEROES[1:]):
    top = 416 + j * 252
    d.rounded_rectangle([800, top, 1576, top + 240], 14, fill=PAPER, outline=(196, 182, 150), width=2)
    scene([816, top + 16, 1128, top + 224], hero[1], TEAL); badge(830, top + 30, hero[0], 22)
    yy = text(1148, top + 18, hero[2], F(SANSB, 18), RED)
    yy = text(1148, yy + 2, hero[3], F(SERIF, 30), INK, width=408, lh=35, max_lines=3)
    yy = text(1148, yy + 4, hero[4], F(SANS, 20), (52, 64, 74), width=408, lh=24, max_lines=2)
    pill(1148, top + 206, hero[5])

CARDS = [
    (4, "missile", "MIDDLE EAST · AIR DEFENCE", "Houthi missile downed over Riyadh, 3rd night", "Farasan pier hit, limited damage.", "REPORTED"),
    (5, "jet", "MIDDLE EAST · HORMUZ", "US F-16 down near Hormuz off Oman", "Pilot ejected, rescued by drone boat; cause disputed.", "CLAIM"),
    (6, "tunnel", "ASIA · DISASTER", "Fujian tunnel truck fire kills 26", "A deadly blaze inside a road tunnel.", "CONFIRMED"),
    (7, "mine", "ASIA · ATTACK", "Reko Diq mine attack: 5 killed", "~24–30 hostages incl. foreigners; 950+ secured.", "REPORTED"),
    (8, "bitcoin", "GLOBAL · MARKETS", "Bitcoin below $50k", "~$41–45k intraday range; quantum/AI fears cited.", "REPORTED"),
    (9, "power", "EUROPE · ENERGY", "Ukraine: all-day power cuts", "Grid strikes force cuts across the day.", "CONFIRMED"),
    (10, "forum", "MIDDLE EAST · DIPLOMACY", "Doha Forum opens amid stalemate", "Iran/US deadlock; Araghchi in focus.", "REPORTED"),
    (11, "tanker", "MIDDLE EAST · SHIPPING", "Tankers hit, on fire off Fujairah", "Blazes near Hormuz off the UAE coast.", "REPORTED"),
    (12, "sarov", "EUROPE · EXPLOSION", "Sarov explosion: 5 dead", "Radiation reported normal; dated 4–5 Dec.", "REPORTED"),
    (13, "protest", "MIDDLE EAST · POLITICS", "Hezbollah's Qassem launches protest campaign", "A new street-pressure push begins.", "REPORTED"),
]
for i, c in enumerate(CARDS):
    col, row = i % 5, i // 5
    x = 24 + col * 312; top = 916 + row * 308
    d.rounded_rectangle([x, top, x + 304, top + 300], 12, fill=PAPER, outline=(196, 182, 150), width=2)
    scene([x + 12, top + 12, x + 292, top + 110], c[1], TEAL); badge(x + 22, top + 22, c[0], 18)
    yy = text(x + 16, top + 118, c[2], F(SANSB, 15), RED, width=272, max_lines=1)
    yy = text(x + 16, yy + 1, c[3], F(SERIF, 23), INK, width=272, lh=27, max_lines=3)
    text(x + 16, top + 224, c[4], F(SANS, 18), (52, 64, 74), width=272, lh=21, max_lines=2)
    pill(x + 16, top + 268, c[5])

# ---- bottom: ALSO dark left, map + date check right ----
d.rounded_rectangle([24, 1544, 924, 2292], 14, fill=DARK)
text(52, 1564, "ALSO TODAY — numbered, sourced, labelled", F(SERIF, 30), GOLD)
ALSO = [
    (14, "Waltz named White House press secretary", "REPORTED"),
    (15, "China-linked hackers: Artex claim; China denies it", "CLAIM"),
    (16, "Gambia detail: 1.15M voters, 7 candidates, marble ballots", "CONFIRMED"),
    (17, "Farasan pier hit; damage reported limited", "REPORTED"),
    (18, "Kaniv dam hit claim; traffic closed", "CLAIM"),
    (19, "F-16 cause disputed: friendly-fire vs SAM belief", "CLAIM"),
    (20, "Reko Diq: ~24–30 hostages, incl. foreigners", "REPORTED"),
    (21, "Reko Diq: 950+ people secured after the attack", "REPORTED"),
    (22, "Bitcoin intraday range ~$41–45k, below $50k", "REPORTED"),
    (23, "Quantum/AI encryption fears cited in the sell-off", "REPORTED"),
    (24, "Kyiv/Kaniv barrage: 123 drones, 25 cruise missiles", "CONFIRMED"),
    (25, "Fort Hood background: 2009 attack killed 13", "CONFIRMED"),
    (26, "Doha: Araghchi faces Iran/US stalemate", "REPORTED"),
    (27, "Bolton: 6 months prison — 4 Dec final, not a 5 Dec lead", "DATE CHECK"),
    (28, "US jobs −6,000 in Nov — 4 Dec final", "DATE CHECK"),
    (29, "Tunisia migrants: 23 dead — 4 Dec final", "DATE CHECK"),
]
yy = 1612
for n, s, st in ALSO:
    badge(52, yy, n, 16, fill=TEAL if st != "DATE CHECK" else (90, 70, 140))
    text(100, yy + 2, s, F(SANS, 21), WHITE, width=620, lh=25, max_lines=2)
    pill(736, yy + 3, st)
    yy += 40
text(52, yy + 6, "Status on every line — no unlabelled claims.", F(SANSB, 20), GOLD)

# map
d.rounded_rectangle([940, 1544, 1576, 1984], 14, fill=(214, 232, 240), outline=(150, 180, 196), width=2)
text(964, 1560, "WHERE — pins match story numbers", F(SANSB, 20), DARK)
mx0, my0, mx1, my1 = 956, 1596, 1560, 1948
def P(lon, lat): return (mx0 + (lon + 170) / 340 * (mx1 - mx0), my0 + (78 - lat) / 140 * (my1 - my0))
land = [(-166, 64), (-150, 70), (-128, 70), (-108, 68), (-92, 66), (-80, 62), (-68, 52), (-56, 47), (-66, 44), (-70, 42), (-74, 38), (-76, 34), (-81, 31), (-80, 26), (-84, 29), (-90, 29), (-97, 26), (-97, 21), (-94, 17), (-87, 15), (-83, 9), (-92, 14), (-102, 19), (-108, 23), (-114, 29), (-121, 35), (-124, 41), (-124, 47), (-132, 55), (-152, 59)]
d.polygon([P(*p) for p in land], fill=(150, 186, 140))
d.polygon([P(*p) for p in [(-78, 8), (-70, 11), (-60, 8), (-51, 3), (-44, -3), (-35, -8), (-39, -15), (-41, -23), (-49, -29), (-54, -35), (-58, -39), (-65, -41), (-68, -48), (-69, -54), (-72, -50), (-74, -42), (-73, -32), (-71, -22), (-70, -17), (-76, -14), (-79, -7), (-81, 1)]], fill=(140, 180, 132))
d.polygon([P(*p) for p in [(-17, 15), (-16, 21), (-13, 28), (-6, 34), (3, 37), (11, 34), (20, 32), (30, 31), (33, 27), (36, 22), (39, 20), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (38, -18), (35, -24), (32, -29), (27, -34), (20, -35), (17, -31), (15, -26), (13, -18), (12, -11), (9, -3), (6, 4), (2, 6), (-4, 5), (-8, 4), (-13, 8)]], fill=(226, 198, 132))
d.polygon([P(*p) for p in [(-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 50), (5, 53), (8, 55), (12, 56), (18, 56), (21, 60), (25, 60), (30, 60), (32, 64), (40, 65), (50, 68), (70, 69), (90, 71), (110, 72), (130, 71), (150, 70), (168, 66), (178, 65), (170, 60), (158, 53), (142, 50), (140, 40), (129, 38), (122, 37), (121, 31), (115, 23), (108, 15), (104, 8), (100, 6), (98, 10), (95, 16), (91, 22), (86, 20), (80, 13), (77, 8), (73, 16), (70, 21), (66, 25), (61, 25), (57, 27), (52, 26), (50, 29), (48, 30), (44, 29), (42, 32), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44), (7, 44), (3, 42), (-2, 37), (-6, 36), (-9, 37)]], fill=(168, 196, 150))
d.polygon([P(*p) for p in [(112, -14), (132, -12), (148, -20), (150, -34), (136, -36), (118, -32)]], fill=(220, 190, 140))
pins = [(1, -15, 13), (2, 31, 50), (3, -98, 31), (4, 47, 25), (5, 57, 26), (6, 118, 26),
        (7, 62, 29), (8, -30, 2), (9, 36, 47), (10, 51, 25), (11, 56, 25), (12, 43, 55), (13, 36, 34)]
for n, lon, lat in pins:
    px, py = P(lon, lat)
    d.ellipse([px - 15, py - 15, px + 15, py + 15], fill=RED, outline=WHITE, width=3)
    f = F(SANSB, 17); d.text((px - d.textlength(str(n), font=f) / 2, py - 11), str(n), font=f, fill=WHITE)
text(964, 1952, "8 = global markets (Atlantic pin).", F(SANS, 18), MUT)

# date check
d.rounded_rectangle([940, 2000, 1576, 2292], 14, fill=(255, 244, 214), outline=GOLD, width=3)
text(964, 2018, "DATE CHECK", F(SERIF, 32), RED)
text(964, 2064, "Bolton / US jobs / Tunisia are 4 Dec finals — kept out of the leads.",
     F(SANSB, 22), INK, width=588, lh=28, max_lines=3)
text(964, 2152, "Hormuz cause + Kaniv dam stay CLAIM. Fort Hood is scheduled for 1pm CST — not claimed as done.",
     F(SANS, 22), (52, 64, 74), width=588, lh=28, max_lines=4)

# footer
d.rectangle([0, 2308, W, H], fill=DARK)
text(24, 2322, "Sources: two-source cross-check · CONFIRMED settled · REPORTED attributed · CLAIM disputed",
     F(SANSB, 21), WHITE, width=1552, align="center", max_lines=1)
text(24, 2358, "Saturday 5 December 2026 · 29 stories · 13 pictured · pins = story numbers",
     F(SANS, 20), GOLD, width=1552, align="center")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, img.size, os.path.getsize(out))
