#!/usr/bin/env python3
"""Render the Sum Up 27 (Friday 27 November 2026) news image, 1024x1024 PNG.
Deterministic: no random, no network, no timestamps in the output.
Run: python3 render.py  -> writes entry.png next to this file.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 241, 227)
NAVY = (20, 33, 61)
NAVY2 = (28, 44, 82)
INK = (24, 24, 24)
RED = (185, 28, 28)
GOLD = (212, 175, 55)
GREY = (90, 90, 90)
LIGHT = (238, 232, 216)

F_SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, int(size))

# ---------------- data ----------------
REGIONS = {
    "Europe": (37, 99, 235),
    "E. Europe": (124, 58, 237),
    "Middle East": (180, 83, 9),
    "Africa": (220, 38, 38),
    "South Asia": (13, 148, 136),
    "East Asia": (190, 18, 60),
    "SE Asia": (101, 163, 13),
    "Oceania": (8, 145, 178),
    "N. America": (21, 128, 61),
    "Latin Am.": (219, 39, 119),
    "Global": (71, 85, 105),
}
CERT_COLORS = {"OFFICIAL": (21, 128, 61), "CONFIRMED": (29, 78, 216),
               "REPORTED": (180, 83, 9), "CLAIM": (220, 38, 38)}

# 13 picture stories: num, place, field, region, certainty, headline, body,
# why, sources, chip, lat, lon, scene
CARDS = [
 dict(n=1, place="GULF OF OMAN", field="MARITIME", region="Middle East",
      cert="OFFICIAL", headline="US says it disabled a blockade runner",
      body="A strike hit the stern of the Pacific Archer, disabling its propulsion; crew unharmed.",
      why="Blockade enforcement escalates Gulf tensions",
      src="US Central Command · Reuters", chip="SHIP DISABLED",
      lat=24.50, lon=58.50, scene="ship"),
 dict(n=2, place="SHANGHAI", field="MARKETS", region="East Asia",
      cert="CONFIRMED", headline="Chinese shares surge on state backing",
      body="Shanghai Composite rose 3.7%, CSI 300 gained 4.2%, biggest jump since October 2024.",
      why="State support revives battered market",
      src="State Council via Xinhua · Reuters", chip="CSI 300 +4.2%",
      lat=31.23, lon=121.47, scene="chart"),
 dict(n=3, place="WELLINGTON", field="ELECTION", region="Oceania",
      cert="OFFICIAL", headline="New Zealand vote ends in deadlock",
      body="Final count gives the right bloc 65 of 130 seats, one short of a majority.",
      why="Kingmaker decides next government",
      src="Electoral Commission · RNZ", chip="65 OF 130",
      lat=-41.29, lon=174.78, scene="seats"),
 dict(n=4, place="KYIV", field="WAR", region="E. Europe",
      cert="CONFIRMED", headline="Russia fires 155 drones at Ukraine",
      body="Air defences downed 110 drones; strikes hit 27 sites, power and rail damaged.",
      why="Energy grid under nightly assault",
      src="Ukrainian Air Force · Kyiv Post", chip="155 DRONES",
      lat=50.45, lon=30.52, scene="drones"),
 dict(n=5, place="SEVERODVINSK", field="DEFENCE", region="E. Europe",
      cert="OFFICIAL", headline="Putin commissions Zircon-armed sub",
      body="Perm joins the navy at Severodvinsk; first sub carrying Zircon hypersonic missiles.",
      why="Russia widens naval strike reach",
      src="Kremlin · Baird Maritime", chip="1ST ZIRCON SUB",
      lat=64.56, lon=39.83, scene="sub"),
 dict(n=6, place="BERLIN", field="BUDGET", region="Europe",
      cert="OFFICIAL", headline="Bundestag passes record 2027 budget",
      body="Vote 317-260 approves \u20ac556bn spending, \u20ac210bn new borrowing, defence surges.",
      why="Debt brake era ends",
      src="Bundestag · Reuters", chip="\u20ac556BN BUDGET",
      lat=52.52, lon=13.40, scene="building"),
 dict(n=7, place="MOMBASA", field="JUSTICE", region="Africa",
      cert="OFFICIAL", headline="Cult leader guilty over 123 deaths",
      body="Mombasa court convicts Mackenzie of manslaughter for 123 followers starved in Shakahola.",
      why="Justice for Shakahola victims",
      src="Mombasa court · Reuters", chip="123 DEATHS",
      lat=-4.05, lon=39.67, scene="scales"),
 dict(n=8, place="OTTAWA", field="RIGHTS", region="N. America",
      cert="OFFICIAL", headline="Top court upholds Quebec symbols ban",
      body="Supreme Court largely upholds Bill 21; only the legislature face-cover rule struck down.",
      why="Notwithstanding clause power confirmed",
      src="Supreme Court of Canada · CBC", chip="520-PAGE RULING",
      lat=45.42, lon=-75.70, scene="court"),
 dict(n=9, place="ROME", field="HUNGER", region="Global",
      cert="OFFICIAL", headline="UN warns hunger worsens in 16 hotspots",
      body="FAO and WFP list 16 hunger hotspots; famine risk in Sudan and South Sudan.",
      why="Famine risk rises worldwide",
      src="FAO · WFP", chip="16 HOTSPOTS",
      lat=41.90, lon=12.50, scene="globe"),
 dict(n=10, place="GAZA CITY", field="AID", region="Middle East",
      cert="CONFIRMED", headline="Strike kills two MSF clinic watchmen",
      body="Israeli strike hits a Gaza City clinic; two watchmen killed, MSF staff toll reaches 17.",
      why="Aid workers targeted again",
      src="MSF · Reuters", chip="2 MSF KILLED",
      lat=31.50, lon=34.47, scene="clinic"),
 dict(n=11, place="NEW DELHI", field="PARLIAMENT", region="South Asia",
      cert="CONFIRMED", headline="Cabinet backs bigger Lok Sabha, women's quota",
      body="Cabinet clears a bill raising Lok Sabha seats 50% to 850, reserving a third for women.",
      why="Reshapes India's parliament by 2029",
      src="Reuters · The Hindu BusinessLine", chip="+50% SEATS",
      lat=28.61, lon=77.21, scene="seats2"),
 dict(n=12, place="TOKYO", field="SPORT", region="East Asia",
      cert="OFFICIAL", headline="Malinin smashes short programme record",
      body="American scores 114.81 at the NHK Trophy, beating Chen's 113.97 from Beijing 2022.",
      why="New figure skating benchmark",
      src="ISU · Reuters", chip="114.81 POINTS",
      lat=35.68, lon=139.69, scene="skater"),
 dict(n=13, place="MEXICO CITY", field="DIPLOMACY", region="Latin Am.",
      cert="OFFICIAL", headline="Mexico protests US cartel tip line",
      body="Sheinbaum files a formal complaint over a DEA line seeking tips on traffickers.",
      why="Sovereignty row with Washington",
      src="Mexican presidency · Reuters", chip="1 COMPLAINT",
      lat=19.43, lon=-99.13, scene="flags"),
]

# 26 more stories: num, city, text, region
ALSO = [
 (14, "Paris", "France enters technical recession", "Europe"),
 (15, "London", "UK benefits sites go offline", "Europe"),
 (16, "New York", "Stocks jump on Black Friday", "N. America"),
 (17, "Valencia", "Marquez to retire from MotoGP", "Europe"),
 (18, "Bogor", "Indonesia ends miner search", "SE Asia"),
 (19, "Kyiv", "Ukraine offers Black Sea truce", "E. Europe"),
 (20, "Hormuz", "IRGC claims tanker hit a mine", "Middle East"),
 (21, "Sanam", "Militants kill 13 Niger soldiers", "Africa"),
 (22, "Kuwait City", "Summons Iran envoy", "Middle East"),
 (23, "Jazan", "Strike shuts part of refinery", "Middle East"),
 (24, "Taipei", "30 Chinese warplanes circle", "East Asia"),
 (25, "Kinshasa", "Ebola cases pass 12,000", "Africa"),
 (26, "Washington", "US goods deficit $149.5bn", "N. America"),
 (27, "Walldorf", "SAP confirms security incident", "Europe"),
 (28, "Brussels", "EU summit ends with no deal", "Europe"),
 (29, "Kyiv", "Zelensky hits out at Trump-Putin", "E. Europe"),
 (30, "New York", "Storm cuts power to 900,000", "N. America"),
 (31, "Tartu", "Estonia scrambles NATO jets", "Europe"),
 (32, "Ludza", "Drone enters Latvian airspace", "Europe"),
 (33, "Washington", "Hackers breach Air Force cloud", "N. America"),
 (34, "Sao Paulo", "Brazil markets rally", "Latin Am."),
 (35, "Arendal", "Norse Atlantic goes bankrupt", "Europe"),
 (36, "Madrid", "Spain campaign ends", "Europe"),
 (38, "Kyiv", "Ukraine laser downs jet drone", "E. Europe"),
 (39, "Benghazi", "Russian convoy turns back", "E. Europe"),
 (46, "London", "Gold jumps, Brent nears $97", "Global"),
]

TIMELINE = [
 ("00:30", "Latvia drone"), ("01:25", "Taiwan jets"), ("05:04", "NZ count"),
 ("07:00", "Shanghai close"), ("13:57", "WHO Ebola"), ("18:00", "Wall St close"),
]
NUMBERS = [
 ("155", "drones fired at Ukraine; 110 downed"),
 ("+4.2%", "CSI 300 in one day"),
 ("65 of 130", "NZ coalition seats; 66 needed"),
 ("12,021", "Ebola cases in DR Congo"),
 ("$149.5bn", "US October goods deficit"),
 ("900,000", "without power in US storm"),
]

# ---------------- helpers ----------------
def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def fit_lines(d, text, path, max_size, min_size, maxw, max_lines):
    for s in range(int(max_size), int(min_size) - 1, -1):
        f = font(path, s)
        lines = wrap(d, text, f, maxw)
        if len(lines) <= max_lines:
            return f, lines
    f = font(path, min_size)
    return f, wrap(d, text, f, maxw)[:max_lines]

def pill(d, x, y, w, h, fill, outline=None):
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill,
                        outline=outline, width=1 if outline else 0)

def center_text(d, x, y, w, text, f, fill):
    tw = d.textlength(text, font=f)
    d.text((x + (w - tw) / 2, y), text, font=f, fill=fill)

def chip(d, x, y, text, fill, f, fg=(255, 255, 255)):
    w_ = d.textlength(text, font=f) + 12
    d.rounded_rectangle([x, y, x + w_, y + 18], radius=4, fill=fill)
    d.text((x + 6, y + 3), text, font=f, fill=fg)
    return w_

def badge(d, x, y, n, color, r=13):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=color, outline=(255, 255, 255), width=2)
    t = str(n)
    f = font(F_SANS_B, 14 if n < 10 else 12)
    tw = d.textlength(t, font=f)
    d.text((x + r - tw / 2, y + r - 8), t, font=f, fill=(255, 255, 255))

# ---------------- scenes ----------------
def scene_bg(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)

def draw_scene(d, kind, x, y, w, h, card):
    rc = REGIONS[card["region"]]
    if kind == "ship":
        scene_bg(d, x, y, w, h, (250, 196, 130), (232, 150, 90))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(30, 90, 140))
        d.rectangle([x, y + h * 0.62, x + w, y + h * 0.62 + 3], fill=(255, 255, 255))
        # hull
        d.polygon([(x + 8, y + h * 0.55), (x + w - 8, y + h * 0.55),
                   (x + w - 22, y + h * 0.78), (x + 22, y + h * 0.78)], fill=(120, 40, 30))
        for i, c in enumerate([(200, 60, 40), (40, 120, 180), (220, 160, 40)]):
            cx = x + 30 + i * 52
            d.rectangle([cx, y + h * 0.38, cx + 44, y + h * 0.55], fill=c)
        d.rectangle([x + w - 46, y + h * 0.30, x + w - 34, y + h * 0.55], fill=(240, 240, 240))
        # jet + blast at stern
        d.polygon([(x + w * 0.55, y + 10), (x + w * 0.72, y + 4), (x + w * 0.66, y + 18)],
                  fill=(60, 60, 60))
        d.ellipse([x + 4, y + h * 0.44, x + 34, y + h * 0.44 + 26], fill=(255, 200, 60))
        d.ellipse([x + 10, y + h * 0.44 + 6, x + 28, y + h * 0.44 + 20], fill=(255, 90, 30))
    elif kind == "chart":
        scene_bg(d, x, y, w, h, (24, 44, 90), (16, 28, 60))
        for i in range(5):
            gx = x + 20 + i * (w - 40) // 4
            d.line([(gx, y + 8), (gx, y + h - 8)], fill=(255, 255, 255, 40))
        # skyline
        for i, bh in enumerate([30, 46, 24, 52, 36, 44]):
            bx = x + 8 + i * (w // 6)
            d.rectangle([bx, y + h - bh - 26, bx + w // 7, y + h - 26], fill=(90, 110, 160))
        # candles + rising line
        pts = []
        for i in range(7):
            px = x + 16 + i * (w - 32) // 6
            py = y + h - 34 - i * (h - 60) // 7
            pts.append((px, py))
            d.rectangle([px - 5, py - 6, px + 5, py + 10], fill=(60, 200, 120) if i % 2 == 0 else (220, 70, 60))
        d.line(pts, fill=(255, 210, 60), width=3)
        d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 12, pts[-1][1] + 4),
                   (pts[-1][0] - 2, pts[-1][1] + 10)], fill=(255, 210, 60))
    elif kind in ("seats", "seats2"):
        scene_bg(d, x, y, w, h, (240, 238, 228), (214, 208, 192))
        cx, cy = x + w // 2, y + h - 6
        import math
        for ring, (r, col) in enumerate([(w * 0.30, (200, 60, 50)), (w * 0.20, (40, 90, 180))]):
            for k in range(13):
                a = math.pi * (1 - k / 12)
                px = cx + r * math.cos(a)
                py = cy - r * 0.72 * math.sin(a)
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
    elif kind == "drones":
        scene_bg(d, x, y, w, h, (14, 20, 44), (30, 40, 80))
        for sx, sy in [(20, 12), (60, 8), (120, 16), (180, 10), (220, 20)]:
            d.ellipse([x + sx % w, y + sy, x + sx % w + 2, y + sy + 2], fill=(255, 255, 255))
        for i, bh in enumerate([34, 52, 28, 44, 60, 36]):
            bx = x + 6 + i * (w // 6)
            d.rectangle([bx, y + h - bh, bx + w // 7, y + h], fill=(10, 14, 30))
            for wy in range(3):
                d.rectangle([bx + 3, y + h - bh + 6 + wy * 12, bx + 8, y + h - bh + 12 + wy * 12],
                            fill=(255, 220, 90))
        for i in range(5):
            dx = x + 30 + i * 42
            dy = y + 18 + (i % 2) * 12
            d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 255, 255))
            d.line([(dx, dy), (dx - 22, dy + 14)], fill=(255, 210, 60), width=2)
        d.ellipse([x + w - 52, y + 8, x + w - 28, y + 32], fill=(255, 160, 40))
        d.ellipse([x + w - 46, y + 14, x + w - 34, y + 26], fill=(255, 230, 120))
    elif kind == "sub":
        scene_bg(d, x, y, w, h, (140, 180, 210), (40, 90, 140))
        d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(20, 60, 110))
        d.ellipse([x + 20, y + h * 0.42, x + w - 20, y + h * 0.68], fill=(40, 44, 52))
        d.rectangle([x + w * 0.42, y + h * 0.28, x + w * 0.58, y + h * 0.48], fill=(30, 34, 42))
        d.line([(x + w * 0.5, y + h * 0.28), (x + w * 0.5, y + h * 0.16)], fill=(30, 34, 42), width=3)
        for i in range(3):
            d.ellipse([x + 40 + i * 34, y + h * 0.52, x + 50 + i * 34, y + h * 0.58], fill=(255, 220, 90))
        f = font(F_SANS_B, 13)
        d.text((x + w - 48, y + 6), "PERM", font=f, fill=(255, 255, 255))
    elif kind in ("building", "court"):
        scene_bg(d, x, y, w, h, (222, 228, 238), (180, 190, 205))
        bx, bw = x + w * 0.14, w * 0.72
        by = y + h * 0.30
        d.polygon([(bx, by), (bx + bw, by), (bx + bw / 2, by - h * 0.16)], fill=(120, 130, 150))
        d.rectangle([bx, by, bx + bw, y + h * 0.86], fill=(235, 232, 220))
        for i in range(5):
            cx = bx + 8 + i * (bw - 16) / 4
            d.rectangle([cx - 5, by + 8, cx + 5, y + h * 0.86], fill=(190, 185, 170))
        d.rectangle([bx - 6, y + h * 0.86, bx + bw + 6, y + h * 0.92], fill=(150, 145, 130))
        # flag
        d.line([(x + w * 0.5, by - h * 0.16), (x + w * 0.5, by - h * 0.30)], fill=(60, 60, 60), width=2)
        d.rectangle([x + w * 0.5, by - h * 0.30, x + w * 0.5 + 22, by - h * 0.30 + 10],
                    fill=(220, 40, 40) if kind == "building" else (200, 30, 30))
        if kind == "court":
            d.ellipse([x + w * 0.5 - 14, by - h * 0.10, x + w * 0.5 + 14, by + h * 0.10], fill=(255, 255, 255))
    elif kind == "scales":
        scene_bg(d, x, y, w, h, (250, 240, 210), (230, 210, 170))
        cx = x + w // 2
        d.rectangle([cx - 3, y + 12, cx + 3, y + h - 18], fill=(120, 90, 40))
        d.line([(cx - w * 0.32, y + 22), (cx + w * 0.32, y + 22)], fill=(120, 90, 40), width=4)
        for sgn in (-1, 1):
            px = cx + sgn * w * 0.32
            d.line([(px, y + 22), (px, y + 44)], fill=(120, 90, 40), width=2)
            d.polygon([(px - 22, y + 44), (px + 22, y + 44), (px, y + h - 16)], fill=(200, 160, 60))
        d.ellipse([cx - 8, y + 8, cx + 8, y + 20], fill=(200, 160, 60))
        d.rectangle([cx - 20, y + h - 18, cx + 20, y + h - 12], fill=(120, 90, 40))
    elif kind == "globe":
        scene_bg(d, x, y, w, h, (200, 225, 240), (160, 195, 220))
        cx, cy, r = x + w * 0.32, y + h * 0.52, h * 0.38
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 160, 210), outline=(255, 255, 255), width=2)
        for a in (-0.6, 0.0, 0.6):
            d.ellipse([cx - r * 0.55, cy - r, cx + r * 0.55, cy + r], outline=(255, 255, 255), width=1)
        d.ellipse([cx - r * 0.7, cy - r * 0.5, cx - r * 0.1, cy + r * 0.1], fill=(120, 190, 90))
        d.ellipse([cx + r * 0.1, cy + r * 0.2, cx + r * 0.75, cy + r * 0.7], fill=(120, 190, 90))
        # wheat + bowl
        bx = x + w * 0.72
        for i in range(3):
            gx = bx - 14 + i * 14
            d.line([(gx, y + h - 14), (gx, y + h * 0.30)], fill=(200, 160, 60), width=3)
            d.ellipse([gx - 4, y + h * 0.30, gx + 4, y + h * 0.30 + 10], fill=(220, 180, 70))
        d.polygon([(bx - 30, y + h - 14), (bx + 30, y + h - 14), (bx + 18, y + h * 0.62), (bx - 18, y + h * 0.62)],
                  fill=(180, 120, 60))
    elif kind == "clinic":
        scene_bg(d, x, y, w, h, (235, 225, 205), (210, 195, 170))
        d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.82, y + h * 0.88], fill=(245, 242, 232))
        d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.82, y + h * 0.44], fill=(200, 60, 50))
        for i in range(3):
            wx = x + w * 0.28 + i * w * 0.20
            d.rectangle([wx, y + h * 0.52, wx + w * 0.12, y + h * 0.70], fill=(140, 180, 210))
        d.rectangle([x + w * 0.46, y + h * 0.72, x + w * 0.54, y + h * 0.88], fill=(120, 90, 60))
        # cross
        d.rectangle([x + w * 0.46, y + h * 0.08, x + w * 0.54, y + h * 0.28], fill=(200, 40, 40))
        d.rectangle([x + w * 0.40, y + h * 0.14, x + w * 0.60, y + h * 0.22], fill=(200, 40, 40))
        # smoke
        d.ellipse([x + w * 0.72, y + h * 0.10, x + w * 0.86, y + h * 0.10 + 18], fill=(120, 120, 120))
        d.ellipse([x + w * 0.78, y + h * 0.02, x + w * 0.90, y + h * 0.02 + 14], fill=(150, 150, 150))
    elif kind == "skater":
        scene_bg(d, x, y, w, h, (200, 225, 245), (170, 200, 230))
        d.ellipse([x + 8, y + h * 0.68, x + w - 8, y + h * 0.94], fill=(235, 245, 250), outline=(255, 255, 255), width=2)
        cx, cy = x + w // 2, y + h * 0.45
        d.line([(cx, cy - 16), (cx + 4, cy + 2)], fill=(30, 30, 30), width=4)  # body
        d.ellipse([cx - 5, cy - 26, cx + 7, cy - 14], fill=(30, 30, 30))       # head
        d.line([(cx + 2, cy), (cx - 16, cy + 22)], fill=(30, 30, 30), width=4)  # leg back
        d.line([(cx + 2, cy), (cx + 18, cy + 16)], fill=(30, 30, 30), width=4)  # leg fwd
        d.line([(cx + 2, cy - 12), (cx - 16, cy - 2)], fill=(30, 30, 30), width=3)  # arm
        d.line([(cx + 2, cy - 12), (cx + 16, cy - 18)], fill=(30, 30, 30), width=3)  # arm
        d.arc([x + w * 0.15, y + h * 0.55, x + w * 0.85, y + h * 0.95], 200, 340, fill=(255, 255, 255), width=2)
        for sx in (20, 60, 100, 140):
            d.ellipse([x + sx, y + 8, x + sx + 4, y + 12], fill=(255, 255, 255))
    elif kind == "flags":
        scene_bg(d, x, y, w, h, (235, 238, 245), (205, 215, 230))
        # Mexico flag
        d.rectangle([x + 12, y + 12, x + w * 0.48, y + h * 0.62], fill=(0, 104, 71))
        d.rectangle([x + 12 + (w * 0.48 - 12) / 3, y + 12, x + 12 + 2 * (w * 0.48 - 12) / 3, y + h * 0.62],
                    fill=(255, 255, 255))
        d.rectangle([x + 12 + 2 * (w * 0.48 - 12) / 3, y + 12, x + w * 0.48, y + h * 0.62], fill=(206, 17, 38))
        d.ellipse([x + w * 0.22, y + h * 0.26, x + w * 0.22 + 14, y + h * 0.26 + 14], fill=(150, 110, 40))
        # US flag
        ux = x + w * 0.54
        fh = h * 0.62 - 12
        d.rectangle([ux, y + 12, x + w - 12, y + h * 0.62], fill=(255, 255, 255))
        for i in range(7):
            if i % 2 == 0:
                d.rectangle([ux, y + 12 + i * fh / 7, x + w - 12, y + 12 + (i + 1) * fh / 7],
                            fill=(178, 34, 52))
        d.rectangle([ux, y + 12, ux + (x + w - 12 - ux) * 0.45, y + h * 0.34], fill=(60, 59, 110))
        # phone / tip line
        d.rounded_rectangle([x + w * 0.38, y + h * 0.60, x + w * 0.62, y + h * 0.94], radius=6, fill=(30, 30, 30))
        d.rectangle([x + w * 0.42, y + h * 0.64, x + w * 0.58, y + h * 0.86], fill=(120, 200, 255))

# ---------------- map ----------------
# Display offsets (px) for the crowded Europe pins, so every pin number
# stays individually readable. All other pins sit at their true position.
PIN_OFFSETS = {4: (0, -16), 5: (14, -4), 9: (-16, 6), 10: (-8, 10)}

def load_land():
    with open(os.path.join(HERE, "land.geojson")) as f:
        gj = json.load(f)
    polys = []
    for feat in gj["features"]:
        g = feat["geometry"]
        if g["type"] == "Polygon":
            polys.append(g["coordinates"])
        elif g["type"] == "MultiPolygon":
            polys.extend(g["coordinates"])
    return polys

def draw_map(d, x, y, w, h, polys):
    # equirectangular: lon -170..190, lat -58..84
    def proj(lon, lat):
        px = x + (lon + 170) / 360.0 * w
        py = y + (84 - lat) / 142.0 * h
        return px, py
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    for poly in polys:
        for ring in poly:
            pts = [proj(lon, lat) for lon, lat in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=(196, 178, 140), outline=(150, 132, 96))
    for c in CARDS:
        px, py = proj(c["lon"], c["lat"])
        # Small display offsets for the crowded Europe cluster (pins 4, 5, 9,
        # 10): without them the 16px circles overlap and read as one blob.
        # Verified pairwise gaps vs every neighbouring pin (incl. 1, 6, 7, 11)
        # are >= 17px after these offsets; no other pin is moved.
        ox, oy = PIN_OFFSETS.get(c["n"], (0, 0))
        px, py = px + ox, py + oy
        col = REGIONS[c["region"]]
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(255, 255, 255), width=1)
        t = str(c["n"])
        f = font(F_SANS_B, 9 if c["n"] < 10 else 8)
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 5), t, font=f, fill=(255, 255, 255))

# ---------------- cards ----------------
def draw_lead(d, c, x, y, w, h):
    rc = REGIONS[c["region"]]
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 190, 170))
    sh = 78
    draw_scene(d, c["scene"], x + 1, y + 1, w - 2, sh, c)
    badge(d, x + 6, y + 6, c["n"], rc)
    chip(d, x + 8, y + sh - 24, c["chip"], (20, 20, 20), font(F_SANS_B, 11))
    # kicker + certainty
    ky = y + sh + 6
    d.text((x + 8, ky), f"{c['place']} \u00b7 {c['field']}", font=font(F_SANS_B, 10.5),
           fill=rc)
    tag = c["cert"]
    tf = font(F_SANS_B, 9)
    tw = d.textlength(tag, font=tf) + 10
    d.rounded_rectangle([x + w - tw - 6, ky - 1, x + w - 6, ky + 13], radius=3,
                        fill=CERT_COLORS[tag])
    d.text((x + w - tw - 1, ky + 1), tag, font=tf, fill=(255, 255, 255))
    # headline
    hf, hlines = fit_lines(d, c["headline"], F_SERIF_B, 18, 15, w - 16, 2)
    hy = ky + 17
    for ln in hlines:
        d.text((x + 8, hy), ln, font=hf, fill=INK)
        hy += hf.size + 2
    # body
    bf, blines = fit_lines(d, c["body"], F_SANS, 11, 10, w - 16, 2)
    by = hy + 2
    for ln in blines:
        d.text((x + 8, by), ln, font=bf, fill=(60, 60, 60))
        by += bf.size + 3
    # why (2 lines max, must end before the sources line at y+h-15)
    wy = by + 2
    wf = font(F_SANS_B, 10)
    wtext = font(F_SANS, 10)
    lead = "WHY IT MATTERS  "
    lw = d.textlength(lead, font=wf)
    d.text((x + 8, wy), lead, font=wf, fill=RED)
    l1 = wrap(d, c["why"], wtext, w - 16 - lw)
    d.text((x + 8 + lw, wy), l1[0] if l1 else "", font=wtext, fill=(60, 60, 60))
    if len(l1) > 1:
        d.text((x + 8, wy + 12), l1[1], font=wtext, fill=(60, 60, 60))
    # sources
    d.text((x + 8, y + h - 14), c["src"], font=font(F_SANS, 9), fill=GREY)

def draw_small(d, c, x, y, w, h):
    rc = REGIONS[c["region"]]
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 190, 170))
    sh = 72
    draw_scene(d, c["scene"], x + 1, y + 1, w - 2, sh, c)
    badge(d, x + 5, y + 5, c["n"], rc, r=11)
    chip(d, x + 6, y + sh - 22, c["chip"], (20, 20, 20), font(F_SANS_B, 10))
    ky = y + sh + 6
    d.text((x + 7, ky), f"{c['place']} \u00b7 {c['field']}", font=font(F_SANS_B, 9.5), fill=rc)
    tag = c["cert"]
    tf = font(F_SANS_B, 8)
    tw = d.textlength(tag, font=tf) + 8
    d.rounded_rectangle([x + w - tw - 5, ky, x + w - 5, ky + 12], radius=3, fill=CERT_COLORS[tag])
    d.text((x + w - tw - 1, ky + 1.5), tag, font=tf, fill=(255, 255, 255))
    hf, hlines = fit_lines(d, c["headline"], F_SERIF_B, 16, 13, w - 14, 2)
    hy = ky + 16
    for ln in hlines:
        d.text((x + 7, hy), ln, font=hf, fill=INK)
        hy += hf.size + 2
    bf, blines = fit_lines(d, c["body"], F_SANS, 11, 9.5, w - 14, 2)
    by = hy + 2
    for ln in blines:
        d.text((x + 7, by), ln, font=bf, fill=(60, 60, 60))
        by += bf.size + 3
    d.text((x + 7, y + h - 14), c["src"], font=font(F_SANS, 8.5), fill=GREY)

# ---------------- main render ----------------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((12, 5), "THE DAY'S NEWS, WORLDWIDE", font=font(F_SANS_B, 12), fill=(255, 255, 255))
    right = "39 STORIES \u00b7 11 REGIONS \u00b7 21 FIELDS \u00b7 EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    rf = font(F_SANS_B, 11)
    d.text((W - 12 - d.textlength(right, font=rf), 5.5), right, font=rf, fill=GOLD)
    # title
    title = "Friday 27 November 2026"
    ts = 68
    while ts > 40 and d.textlength(title, font=font(F_SERIF_B, ts)) > 1000:
        ts -= 1
    tf = font(F_SERIF_B, ts)
    d.text((12, 26), title, font=tf, fill=NAVY)
    # red subline (clear gap below title)
    sub = "US says it disabled a blockade runner \u00b7 Chinese shares soar \u00b7 New Zealand's coalition falls a seat short"
    ss = 20
    while ss > 14 and d.textlength(sub, font=font(F_SERIF_I, ss)) > 1000:
        ss -= 1
    d.text((12, 100), sub, font=font(F_SERIF_I, ss), fill=RED)
    # region chips
    counts = [("EUROPE", 10), ("E. EUROPE", 6), ("MIDDLE EAST", 5), ("N. AMERICA", 5),
              ("AFRICA", 3), ("EAST ASIA", 3), ("LATIN AM.", 2), ("GLOBAL", 2),
              ("S. ASIA", 1), ("SE ASIA", 1), ("OCEANIA", 1)]
    cf = font(F_SANS_B, 11)
    cx = 12
    for name, n in counts:
        key = {"EUROPE": "Europe", "E. EUROPE": "E. Europe", "MIDDLE EAST": "Middle East",
               "N. AMERICA": "N. America", "AFRICA": "Africa", "EAST ASIA": "East Asia",
               "LATIN AM.": "Latin Am.", "GLOBAL": "Global", "S. ASIA": "South Asia",
               "SE ASIA": "SE Asia", "OCEANIA": "Oceania"}[name]
        t = f"{name} {n}"
        w_ = d.textlength(t, font=cf) + 16
        pill(d, cx, 124, w_, 20, REGIONS[key])
        d.text((cx + 8, 128), t, font=cf, fill=(255, 255, 255))
        cx += w_ + 6
    # timeline band
    d.rectangle([0, 150, W, 172], fill=NAVY)
    d.text((12, 155), "FRIDAY IN UTC", font=font(F_SANS_B, 11.5), fill=GOLD)
    tx = 130
    for t, label in TIMELINE:
        d.text((tx, 155), t, font=font(F_SANS_B, 12), fill=(255, 255, 255))
        tw = d.textlength(t, font=font(F_SANS_B, 12))
        d.text((tx + tw + 5, 155.5), label, font=font(F_SANS, 11), fill=(200, 210, 230))
        tx += tw + 5 + d.textlength(label, font=font(F_SANS, 11)) + 22
    # row 1: 3 leads + numbers panel
    y1, h1 = 178, 220
    xs = [12, 268, 524]
    for c, x in zip(CARDS[:3], xs):
        draw_lead(d, c, x, y1, 248, h1)
    # numbers panel
    px, pw = 780, 232
    d.rectangle([px, y1, px + pw, y1 + h1], fill=NAVY)
    d.text((px + 12, y1 + 8), "THE DAY IN NUMBERS", font=font(F_SANS_B, 13), fill=GOLD)
    ny = y1 + 32
    for num, label in NUMBERS:
        nf = font(F_SANS_B, 20)
        d.text((px + 12, ny), num, font=nf, fill=(255, 255, 255))
        d.text((px + 12, ny + 21), label, font=font(F_SANS, 9.5), fill=(200, 210, 230))
        ny += 30
    # rows 2-3: 10 small cards
    y2, h2 = 404, 192
    xs5 = [12, 214, 416, 618, 820]
    for c, x in zip(CARDS[3:8], xs5):
        draw_small(d, c, x, y2, 192, h2)
    y3 = 602
    for c, x in zip(CARDS[8:13], xs5):
        draw_small(d, c, x, y3, 192, h2)
    # bottom: ALSO list + map
    by0 = 800
    d.text((12, by0), "ALSO ON FRIDAY 27 NOVEMBER:  26 MORE STORIES, BY REGION",
           font=font(F_SANS_B, 13), fill=NAVY)
    d.text((714, by0), "WHERE IT HAPPENED", font=font(F_SANS_B, 13), fill=NAVY)
    d.text((714, by0 + 16), "pins = pictured stories 1-13; colours = regions",
           font=font(F_SANS, 9.5), fill=GREY)
    # map
    polys = load_land()
    draw_map(d, 714, by0 + 32, 298, 104, polys)
    # also list: 3 columns, one line per item, auto-fit so nothing wraps
    cols = [ALSO[0:9], ALSO[9:18], ALSO[18:26]]
    colx = [12, 246, 480]
    for ci, col in enumerate(cols):
        iy = by0 + 22
        for num, city, text, region in col:
            colr = REGIONS[region]
            r = 7
            d.ellipse([colx[ci], iy, colx[ci] + 2 * r, iy + 2 * r], fill=colr)
            t = str(num)
            tf2 = font(F_SANS_B, 8 if num < 10 else 7.5)
            tw2 = d.textlength(t, font=tf2)
            d.text((colx[ci] + r - tw2 / 2, iy + 2.5), t, font=tf2, fill=(255, 255, 255))
            full = city + ": " + text
            fs = 10.5
            while fs > 8 and d.textlength(full, font=font(F_SANS, fs)) > 212:
                fs -= 0.5
            d.text((colx[ci] + 18, iy + 1), full, font=font(F_SANS, fs), fill=(60, 60, 60))
            iy += 13
    # DATE CHECK
    dy = 944
    d.rounded_rectangle([12, dy, W - 12, dy + 34], radius=4, outline=RED, width=2)
    d.text((20, dy + 3), "DATE CHECK", font=font(F_SANS_B, 11), fill=RED)
    dc1 = "Left out, from an earlier day:  ECB picks de Cos Thu 26 \u00b7 EU summit failure Thu 26 \u00b7 US storm outages Thu 26 \u00b7 Macy's parade delay Wed 25"
    dc2 = "Left out, not yet happened:  Taiwan local elections Sat 28 \u00b7 Spain general election Sun 29"
    ds = 10.5
    while ds > 8.5 and d.textlength(dc1, font=font(F_SANS, ds)) > 880:
        ds -= 0.5
    df = font(F_SANS, ds)
    d.text((118, dy + 3), dc1, font=df, fill=INK)
    d.text((118, dy + 18), dc2, font=df, fill=INK)
    # footer
    fy = 983
    d.text((12, fy), "HOW SURE:  ", font=font(F_SANS_B, 10.5), fill=INK)
    fx = 12 + d.textlength("HOW SURE:  ", font=font(F_SANS_B, 10.5))
    for tag, desc in [("OFFICIAL", "an authority's own word or count"),
                      ("CONFIRMED", "2+ outlets"), ("REPORTED", "one outlet"),
                      ("CLAIM", "one side's word, unverified")]:
        tf3 = font(F_SANS_B, 10)
        tw3 = d.textlength(tag, font=tf3) + 8
        d.rounded_rectangle([fx, fy, fx + tw3, fy + 14], radius=3, fill=CERT_COLORS[tag])
        d.text((fx + 4, fy + 1.5), tag, font=tf3, fill=(255, 255, 255))
        fx += tw3 + 4
        d.text((fx, fy + 1), desc + "   ", font=font(F_SANS, 10), fill=(60, 60, 60))
        fx += d.textlength(desc + "   ", font=font(F_SANS, 10))
    d.text((12, fy + 17),
           "All 39 stories: Fri 27 Nov 2026, UTC. Drawn scenes, not photos.",
           font=font(F_SANS, 9.5), fill=GREY)
    sline = "Sources: Reuters, AP, AFP, BBC, ISU, FAO\u2013WFP, INSEE, GOV.UK, Electoral Commission NZ, Supreme Court of Canada, CENTCOM, Bundestag, MSF, WHO."
    d.text((12, fy + 17 + 12), sline, font=font(F_SANS, 9), fill=GREY)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
