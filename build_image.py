#!/usr/bin/env python3
"""Draw the Thursday 3 December 2026 front page, "THE WORLD, IN PICTURES".

One broadsheet-style image, 1024x1024, built from 16 illustration panels
in the panels/ folder next to this file. The page carries 35 numbered
stories: 3 picture leads, 12 picture features, 20 region briefs, plus a
numbers strip, a small world map with numbered pins, and a DATE CHECK
footer listing five stories that were deliberately left out because they
happened before the paper's 1-3 December window.

Everything is drawn with Pillow. No randomness, no timestamps, no network:
running the script twice produces the same file byte for byte.

Usage: python3 build_image.py   (writes entry.png next to this file)
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- files

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL_DIR = os.path.join(HERE, "panels")
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 16

# ---------------------------------------------------------------- palette

PAPER = (246, 239, 221)      # newsprint cream
INK = (28, 28, 28)           # near-black text
RULE = (60, 55, 48)          # thin rules
WINE = (139, 32, 32)         # masthead date, headlines, red bars
NAVY = (31, 42, 68)          # numbers strip
DIVIDER = (104, 116, 146)    # dividers inside the navy strip
GREY = (112, 106, 96)        # source lines, disclosure
GREEN = (34, 139, 34)        # CONFIRMED pill
BLUE = (34, 109, 195)        # OFFICIAL pill
PURPLE = (128, 28, 142)      # CLAIM pill
SEA = (178, 210, 228)        # map water
LAND = (222, 198, 154)       # map land
LAND_LINE = (188, 162, 118)  # map coastline

# ---------------------------------------------------------------- fonts

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]
_FONT_CACHE = {}


def _find_font(filename):
    for d in FONT_DIRS:
        p = os.path.join(d, filename)
        if os.path.exists(p):
            return p
    return None


def font(kind, size):
    """kind: 'serif' | 'serifb' | 'sans' | 'sansb'."""
    key = (kind, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    names = {
        "serif": ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"],
        "serifb": ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"],
        "sans": ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
        "sansb": ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    }[kind]
    path = None
    for n in names:
        path = _find_font(n)
        if path:
            break
    if path is None:
        f = ImageFont.load_default()
    else:
        f = ImageFont.truetype(path, size)
    _FONT_CACHE[key] = f
    return f


# ---------------------------------------------------------------- text tools


def wrap(text, f, max_w, draw):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_block(text, kind, sizes, max_w, max_lines, draw):
    """Pick the largest size (from sizes, descending) whose wrap fits."""
    for s in sizes:
        f = font(kind, s)
        lines = wrap(text, f, max_w, draw)
        if len(lines) <= max_lines:
            return f, lines
    f = font(kind, sizes[-1])
    return f, wrap(text, f, max_w, draw)


def centre(draw, cx, y, text, f, fill):
    draw.text((cx - draw.textlength(text, font=f) / 2, y), text, font=f, fill=fill)


# ---------------------------------------------------------------- shapes


def pill(draw, right, y, label, fill):
    """Small rounded status pill, right edge at `right`. Returns left x."""
    f = font("sansb", 9)
    w = int(draw.textlength(label, font=f)) + 14
    h = 12
    x = right - w
    draw.rounded_rectangle([x, y, right, y + h], radius=6, fill=fill)
    draw.text((x + 7, y + 1), label, font=f, fill="white")
    return x


def badge(draw, cx, cy, number):
    """Red numbered disc with a white ring, e.g. on a picture corner."""
    r = 12
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WINE,
                 outline="white", width=2)
    f = font("sansb", 12)
    t = str(number)
    draw.text((cx - draw.textlength(t, font=f) / 2, cy - 8), t,
              font=f, fill="white")


def cover(panel_name, w, h):
    """Load a panel and centre-crop it to fill a w x h box."""
    path = os.path.join(PANEL_DIR, panel_name)
    if not os.path.exists(path):
        raise SystemExit("missing panel: " + path)
    img = Image.open(path).convert("RGB")
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    img = img.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def picture(draw, page, panel_name, x, y, w, h, number):
    page.paste(cover(panel_name, w, h), (x, y))
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=RULE, width=1)
    badge(draw, x + 13, y + 13, number)


# ---------------------------------------------------------------- the stories

LEADS = [
    {
        "n": 1, "panel": "l1-hormuz.png",
        "title": "IRGC CLAIMS TANKER HIT BY MINE",
        "body": ("IRGC claims a fifth tanker blast in a week in the Strait of "
                 "Hormuz \u2014 no ship named, no independent confirmation. "
                 "US officials called the claims false; CENTCOM says the "
                 "channel is clear."),
        "stat": "\u226515 SHIPS \u00b7 \u221265% TRAFFIC",
        "source": "IRGC CLAIM \u00b7 JMIC \u00b7 UKMTO",
        "pill": ("CLAIM", PURPLE),
    },
    {
        "n": 2, "panel": "l2-quantum.png",
        "title": "QUANTUM WARNING, BITCOIN TO $50,800",
        "body": ("NSA, CISA and the White House urge faster post-quantum "
                 "encryption after AI firms report findings. Bitcoin falls "
                 "to ~$50,800, its lowest since August 2024. "
                 "NSA: no \u2018immediate and widespread\u2019 threat."),
        "stat": "$50,800 \u00b7 8 TECH GIANTS BACK MOVE",
        "source": "NSA \u00b7 CISA \u00b7 BLOOMBERG",
        "pill": ("CONFIRMED", GREEN),
    },
    {
        "n": 3, "panel": "l3-climate.png",
        "title": "NOVEMBER FIRST MONTH PAST +2\u00b0C",
        "body": ("November 2026 is the first month above 2\u00b0C vs "
                 "pre-industrial \u2014 anomaly 2.05\u00b0C (Copernicus ERA5), "
                 "beating Dec 2023\u2019s 1.78\u00b0C. 15 days above 2\u00b0C; "
                 "28 Nov peaked at 2.3\u00b0C. One month, not the Paris limit."),
        "stat": "+2.05\u00b0C \u00b7 15 DAYS ABOVE 2\u00b0C",
        "source": "COPERNICUS ERA5",
        "pill": ("OFFICIAL", BLUE),
    },
]

FEATURES = [
    {"n": 4, "panel": "04-kyiv.png", "title": "KYIV MALL HIT",
     "body": "Russian strike hits Oasis mall, Kyiv: 4 killed, 20 in hospital.",
     "source": "REUTERS", "pill": ("CONFIRMED", GREEN)},
    {"n": 5, "panel": "05-fed.png", "title": "FED HIKE EXPECTED",
     "body": "Markets almost certain of a 25bp hike; 10-year yield 5.06%.",
     "source": "", "pill": None},
    {"n": 6, "panel": "06-rubio.png", "title": "RUBIO WARNS OF SPREAD",
     "body": "Warns the Ukraine war could spread; NATO split, Germany says no.",
     "source": "NATO", "pill": None},
    {"n": 7, "panel": "07-scotus.png", "title": "COURT HEARS AR-15 CASE",
     "body": "Supreme Court hears the AR-15 ban challenge; Roberts, Barrett decisive.",
     "source": "", "pill": None},
    {"n": 8, "panel": "08-nvidia.png", "title": "HUANG GRILLED",
     "body": "Nvidia chief grilled in Senate over AI chips smuggled into China.",
     "source": "", "pill": None},
    {"n": 9, "panel": "09-gaza.png", "title": "GAZA FORCE IN 60 DAYS",
     "body": "Stabilisation force to send 500 troops to Rafah in 60 days; no US troops.",
     "source": "", "pill": None},
    {"n": 10, "panel": "10-unga.png", "title": "UNGA VOTES 151\u20138",
     "body": "Assembly urges an end to Israel\u2019s \u2018illegal presence\u2019; US, Israel refuse.",
     "source": "", "pill": None},
    {"n": 11, "panel": "11-kim.png", "title": "KIM ENDS CHINA VISIT",
     "body": "Kim closes his first state visit to China; no clarity on nuclear talks.",
     "source": "", "pill": None},
    {"n": 12, "panel": "12-haiti.png", "title": "HAITI RETAKES BASE",
     "body": "Haitian and Salvadoran forces retake a base in Carrefour.",
     "source": "", "pill": None},
    {"n": 24, "panel": "24-nobel.png", "title": "NOBEL CHAIR OUSTED",
     "body": "Nobel chair Frydnes refused a second term \u2014 a first in 125 years.",
     "source": "", "pill": ("OFFICIAL", BLUE)},
    {"n": 29, "panel": "29-elnino.png", "title": "EL NI\u00d1O RUNS INTO 2027",
     "body": "Strongest El Ni\u00f1o continues well into 2027, WMO says.",
     "source": "WMO", "pill": ("OFFICIAL", BLUE)},
    {"n": 26, "panel": "26-rupiah.png", "title": "RUPIAH AT RECORD LOW",
     "body": "Rupiah hits a record low; BI middle rate Rp18,403 per dollar.",
     "source": "BANK INDONESIA", "pill": ("OFFICIAL", BLUE)},
]

# Briefs: (region header, [(number, bold head, rest), ...])
# The third Europe brief carries the small football thumbnail.
BRIEF_COLUMNS = [
    [
        ("AMERICAS \u00b7 5 MORE", [
            (22, "FORT HOOD APPEAL",
             "Court clears the way for Nidal Hasan\u2019s execution; firing squad reset to 5 Dec."),
            (23, "CALIFORNIA STORM",
             "El Ni\u00f1o storm hits Southern California: floods and mudslides, 1 missing."),
            (31, "NFL: CHIEFS 17\u201310 RAMS",
             "Chiefs end the Rams\u2019 five-game win streak."),
            (32, "NBA: HEAT 125\u2013121",
             "Heat edge Wizards; Cavaliers beat Bulls 116\u2013104."),
            (34, "CANADA HACK",
             "AI hack in Canada steals 125,000 NEXCOL files."),
        ]),
        ("EUROPE \u00b7 3 MORE", [
            (25, "ECB HIKE EXPECTED",
             "Markets see a 97% chance of an ECB hike to 2.75% on 17 Dec."),
            (30, "KYIV & KHARKIV HIT",
             "Russian strikes on Kyiv and Kharkiv kill 14."),
            (33, "PREMIER LEAGUE",
             "Tottenham 1\u20131 Fulham; Newcastle 2\u20131 Man Utd.", "33-football.png"),
        ]),
    ],
    [
        ("MIDDLE EAST & AFRICA \u00b7 6 MORE", [
            (13, "HORN OF AFRICA HUNGER",
             "UN seeks $2.8bn to fight hunger; Sudan 19m+ at acute risk."),
            (14, "SAUDI NUCLEAR DEAL",
             "Democrats push to block the Trump\u2013Saudi nuclear deal."),
            (15, "HOUTHI DEBRIS",
             "Houthi debris hits a Riyadh tower; 4 hurt, two versions of Syrian deaths."),
            (16, "SYRIA AID CLEARED",
             "Trump: Syria eligible for US military aid; embassy in Ankara reopens."),
            (17, "BENNETT SPLIT",
             "Six MPs leave Bennett\u2019s party and open talks with Eisenkot."),
            (20, "SUDAN WELCOMES UAE EXIT",
             "Sudan welcomes the UAE leaving the Sudan Quartet."),
        ]),
        ("ASIA-PACIFIC \u00b7 5 MORE", [
            (18, "HASINA DELAYS RETURN",
             "Hasina delays her return to Bangladesh until after 16 Dec."),
            (19, "JAPAN HYPERSONIC",
             "Japan places Type-25 hypersonic missiles in Hokkaido on 11 Dec."),
            (21, "CAMBODIA SEIZES SHIPS",
             "Cambodia seizes 3 North Korean cargo ships, breaching UN sanctions."),
            (27, "NEW VP CANDIDATES",
             "MPR names Amran Sulaiman and Sugiono as VP picks to replace Gibran."),
            (28, "EX-POLICE CHIEF SUSPECT",
             "Ex-police chief Listyo Sigit named a treason suspect; sacked 30 Nov."),
        ]),
        ("GLOBAL \u00b7 1 MORE", [
            (35, "DISABILITY DAY",
             "3 December is the International Day of Persons with Disabilities."),
        ]),
    ],
]

MAP_KEY = [
    ("1. Hormuz \u2014 tanker", "5. Rafah \u2014 Gaza",
     "9. Jakarta \u2014 rupiah"),
    ("2. Kyiv \u2014 mall", "6. New York \u2014 Bitcoin",
     "10. Riyadh \u2014 Houthi"),
    ("3. Washington \u2014 Fed", "7. Haiti \u2014 base",
     "11. California \u2014 storm"),
    ("4. Beijing \u2014 Kim", "8. Oslo \u2014 Nobel",
     "12. London \u2014 football"),
]

# Pin positions (page coords) inside the map band.
PINS = {
    1: (520, 906), 2: (435, 892), 3: (140, 903), 4: (590, 894),
    5: (470, 910), 6: (180, 897), 7: (212, 914), 8: (410, 885),
    9: (600, 922), 10: (495, 913), 11: (92, 906), 12: (395, 888),
}

# Rough continent outlines, page coords, for the stylised map.
CONTINENTS = [
    # North America
    [(60, 895), (95, 888), (150, 886), (195, 890), (205, 900),
     (185, 908), (150, 912), (120, 918), (95, 912), (70, 905)],
    # Greenland
    [(225, 886), (245, 885), (250, 890), (230, 892)],
    # South America
    [(215, 910), (245, 908), (260, 914), (250, 926), (230, 930),
     (218, 921)],
    # Europe
    [(380, 888), (402, 886), (410, 892), (395, 898), (380, 895)],
    # Africa
    [(385, 900), (415, 898), (430, 905), (425, 920), (400, 928),
     (385, 918)],
    # Asia
    [(445, 888), (500, 885), (570, 886), (625, 890), (645, 898),
     (605, 908), (545, 912), (485, 910), (450, 902)],
    # South-East Asian islands
    [(560, 918), (590, 916), (610, 920), (580, 926)],
    # Australia
    [(565, 920), (615, 918), (625, 926), (580, 930)],
]


def audit_stories():
    """Every story 1..35 must appear exactly once."""
    seen = [lead["n"] for lead in LEADS]
    seen += [f["n"] for f in FEATURES]
    for column in BRIEF_COLUMNS:
        for _header, items in column:
            seen += [item[0] for item in items]
    assert sorted(seen) == list(range(1, 36)), "story audit failed: %s" % seen
    assert len(seen) == 35


# ---------------------------------------------------------------- sections


def draw_masthead(draw):
    centre(draw, PAGE_W // 2, 6, "THE WORLD, IN PICTURES",
           font("serifb", 44), INK)
    draw.line([MARGIN, 55, PAGE_W - MARGIN, 55], fill=RULE, width=1)
    draw.line([MARGIN, 59, PAGE_W - MARGIN, 59], fill=RULE, width=1)
    centre(draw, PAGE_W // 2, 64, "THURSDAY, 3 DECEMBER 2026",
           font("serifb", 30), WINE)


def draw_ticker(draw):
    draw.rectangle([MARGIN, 98, PAGE_W - MARGIN, 118], fill=WINE)
    centre(draw, PAGE_W // 2, 102,
           "35 STORIES \u00b7 HORMUZ CLAIM \u00b7 BITCOIN $50,800 \u00b7 "
           "NOVEMBER +2.05\u00b0C \u00b7 UNGA 151\u20138",
           font("sansb", 14), "white")


def draw_numbers(draw):
    draw.rectangle([MARGIN, 122, PAGE_W - MARGIN, 160], fill=NAVY)
    label_cx = (MARGIN + 211) // 2
    centre(draw, label_cx, 127, "THURSDAY", font("sansb", 13), (214, 74, 74))
    centre(draw, label_cx, 142, "IN NUMBERS", font("sansb", 13), "white")
    cells = [
        (290, "\u226515", "SHIPS ATTACKED"),
        (450, "\u221265%", "HORMUZ TRAFFIC"),
        (610, "$50,800", "BITCOIN LOW"),
        (769, "+2.05\u00b0C", "NOVEMBER ANOMALY"),
        (928, "151\u20138", "UNGA VOTE"),
    ]
    for cx, big, small in cells:
        centre(draw, cx, 127, big, font("serifb", 24), "white")
        centre(draw, cx, 151, small, font("sansb", 9), "white")
    for x in (211, 370, 530, 689, 849):
        draw.line([x, 127, x, 155], fill=DIVIDER, width=1)


def draw_leads(draw, page):
    y = 186
    img_w, img_h = 134, 144
    for i, lead in enumerate(LEADS):
        cx0 = MARGIN + i * 336
        picture(draw, page, lead["panel"], cx0 + 6, y, img_w, img_h, lead["n"])
        tx = cx0 + 146
        tw = 168
        hf, hlines = fit_block(lead["title"], "serifb", [12, 11], tw, 2, draw)
        ly = y + 2
        for line in hlines:
            draw.text((tx, ly), line, font=hf, fill=WINE)
            ly += 15
        bf, blines = fit_block(lead["body"], "serif", [10, 9], tw, 7, draw)
        ly = y + 34
        for line in blines:
            draw.text((tx, ly), line, font=bf, fill=INK)
            ly += 11
        stat_f = font("serifb", 11)
        for s in (11, 10, 9, 8):
            stat_f = font("serifb", s)
            if draw.textlength(lead["stat"], font=stat_f) <= tw:
                break
        draw.text((tx, y + 113), lead["stat"], font=stat_f, fill=WINE)
        draw.text((tx, y + 124), lead["source"],
                  font=font("sans", 9), fill=GREY)
        label, fill = lead["pill"]
        pill(draw, cx0 + 314, y + 130, label, fill)


def draw_features(draw, page):
    row_ys = [336, 490]
    for row, y in enumerate(row_ys):
        for col in range(6):
            feat = FEATURES[row * 6 + col]
            cx0 = MARGIN + col * 166
            picture(draw, page, feat["panel"], cx0, y, 160, 84, feat["n"])
            hf, hlines = fit_block(feat["title"], "serifb", [12, 11],
                                   160, 2, draw)
            ly = y + 90
            for line in hlines:
                draw.text((cx0, ly), line, font=hf, fill=WINE)
                ly += 12
            bf, blines = fit_block(feat["body"], "serif", [9, 8],
                                   160, 2, draw)
            ly = y + 116
            for line in blines:
                draw.text((cx0, ly), line, font=bf, fill=INK)
                ly += 10
            base = y + 140
            if feat["source"]:
                draw.text((cx0, base), feat["source"],
                          font=font("sans", 9), fill=GREY)
            if feat["pill"]:
                label, fill = feat["pill"]
                pill(draw, cx0 + 160, base, label, fill)


def draw_brief_line(draw, x, y, width, number, head, rest):
    """One brief on a single line; shrinks the type until it fits."""
    bold = "%d. %s" % (number, head)
    for size in (10, 9, 8):
        bf = font("serifb", size)
        rf = font("serif", size)
        total = (draw.textlength(bold, font=bf)
                 + draw.textlength(" \u2014 " + rest, font=rf))
        if total <= width:
            break
    draw.text((x, y), bold, font=bf, fill=INK)
    draw.text((x + draw.textlength(bold, font=bf), y),
              " \u2014 " + rest, font=rf, fill=INK)


def draw_briefs(draw, page):
    centre(draw, PAGE_W // 2, 644, "AND ALSO \u2014 MORE STORIES",
           font("serifb", 19), INK)
    col_xs = [MARGIN, 520]
    col_w = 488
    for ci, column in enumerate(BRIEF_COLUMNS):
        x = col_xs[ci]
        y = 660
        for header, items in column:
            draw.rectangle([x, y, x + col_w, y + 16], fill=WINE)
            draw.text((x + 6, y + 2), header, font=font("sansb", 11),
                      fill="white")
            y += 18
            for item in items:
                number, head, rest = item[0], item[1], item[2]
                indent = 0
                if len(item) > 3:
                    thumb = cover(item[3], 44, 44)
                    page.paste(thumb, (x, y - 1))
                    draw.rectangle([x, y - 1, x + 43, y + 42],
                                   outline=RULE, width=1)
                    indent = 48
                draw_brief_line(draw, x + indent, y + 1, col_w - indent,
                                number, head, rest)
                y += 11
            y += 4


def draw_map(draw):
    centre(draw, PAGE_W // 2, 858, "WHERE IT HAPPENED",
           font("serifb", 19), INK)
    mx0, my0, mx1, my1 = MARGIN, 880, 680, 930
    draw.rectangle([mx0, my0, mx1, my1], fill=SEA)
    for poly in CONTINENTS:
        draw.polygon(poly, fill=LAND, outline=LAND_LINE)
    draw.rectangle([mx0, my0, mx1, my1], outline=RULE, width=1)
    for n, (px, py) in PINS.items():
        r = 8
        draw.ellipse([px - r, py - r, px + r, py + r], fill=WINE,
                     outline="white", width=1)
        f = font("sansb", 9)
        t = str(n)
        draw.text((px - draw.textlength(t, font=f) / 2, py - 6), t,
                  font=f, fill="white")
    kx = 700
    draw.text((kx, 880), "MAP KEY", font=font("serifb", 12), fill=WINE)
    col_x = [kx, kx + 103, kx + 206]
    for row, triple in enumerate(MAP_KEY):
        y = 894 + row * 9
        for ci, entry in enumerate(triple):
            draw.text((col_x[ci], y), entry, font=font("serif", 8),
                      fill=INK)


def draw_footer(draw):
    draw.rectangle([MARGIN, 936, PAGE_W - MARGIN, 1000], fill=WINE)
    centre(draw, PAGE_W // 2, 942, "DATE CHECK \u2014 THURSDAY 3 DECEMBER 2026",
           font("sansb", 15), "white")
    centre(draw, PAGE_W // 2, 962,
           "All 35 stories happened or were first reported 1\u20133 December "
           "2026. Nothing here is older than 1 December 2026.",
           font("serif", 12), "white")
    left_out = ("LEFT OUT \u2014 NOT 1\u20133 DECEMBER: Spain\u2019s S\u00e1nchez "
                "resigns after election defeat (30 NOV) \u00b7 Duterte pleads "
                "not guilty as ICC trial opens (30 NOV) \u00b7 6.8 quake "
                "strikes southern Mexico (30 NOV) \u00b7 Meta fined \u20ac805m "
                "by Italy (30 NOV) \u00b7 Beach Boys\u2019 Mike Love dies, 85 "
                "(29 NOV)")
    f = font("serif", 10)
    lines = wrap(left_out, f, PAGE_W - 2 * MARGIN - 24, draw)
    ly = 978
    for line in lines:
        centre(draw, PAGE_W // 2, ly, line, f, "white")
        ly += 11
    centre(draw, PAGE_W // 2, 1005,
           "Scenes are editorial illustrations, not photographs. \u00b7 "
           "CONFIRMED 2+ outlets \u00b7 OFFICIAL source/agency \u00b7 CLAIM "
           "unattributed claim \u2014 sources named only where verified",
           font("serif", 9), GREY)


# ---------------------------------------------------------------- main


def build():
    audit_stories()
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    draw_masthead(draw)
    draw_ticker(draw)
    draw_numbers(draw)
    draw_leads(draw, page)
    draw_features(draw, page)
    draw_briefs(draw, page)
    draw_map(draw)
    draw_footer(draw)
    page.save(OUT_PATH)
    with open(OUT_PATH, "rb") as fh:
        digest = hashlib.md5(fh.read()).hexdigest()
    size = os.path.getsize(OUT_PATH)
    print("wrote %s (%d bytes, md5 %s)" % (OUT_PATH, size, digest))


if __name__ == "__main__":
    build()
