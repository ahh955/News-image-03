#!/usr/bin/env python3
"""News-image-03 v4 generator: the 3 December 2026 paper, illustrated.

Renders entry.png (1024x1024) from the 16 cropped illustration panels
in panels/ and the 35 verified stories in ../makefun-news03-v3b/NEWS.md.
Every fact, figure and attribution comes from NEWS.md; nothing is
invented. Sources and status pills appear only where NEWS.md names a
source. Deterministic: identical inputs give a byte-identical file.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL_DIR = os.path.join(HERE, "panels")

PAGE_W, PAGE_H = 1024, 1024
EDGE = 16
INNER = PAGE_W - 2 * EDGE

CREAM = (246, 239, 221)
BLACK = (26, 26, 26)
WINE = (122, 31, 31)
BRICK = (163, 35, 35)
INKBLUE = (31, 42, 68)
MUTE = (107, 107, 107)
FAINT = (150, 150, 150)
LEAF = (46, 125, 50)
SKY = (21, 101, 192)
GRAPE = (106, 27, 154)
SEA = (184, 210, 230)
SHORE = (220, 207, 169)
SHORELINE = (180, 164, 120)

BOLD_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(BOLD, size)


def split_lines(draw, text, font, width):
    """Greedy wrap of text to the given pixel width."""
    out, current = [], ""
    for word in text.split(" "):
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def fill_cover(picture, tw, th):
    """Centre-crop a picture to the target aspect, then scale it."""
    iw, ih = picture.size
    if iw / ih > tw / th:
        nw = int(ih * tw / th)
        x0 = (iw - nw) // 2
        box = (x0, 0, x0 + nw, ih)
    else:
        nh = int(iw * th / tw)
        y0 = (ih - nh) // 2
        box = (0, y0, iw, y0 + nh)
    return picture.crop(box).resize((tw, th), Image.LANCZOS)


def num_disc(draw, cx, cy, n, radius=10):
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                 fill=BRICK, outline="white", width=2)
    f = get_font(BOLD, 12 if len(str(n)) == 1 else 10)
    w = draw.textlength(str(n), font=f)
    draw.text((cx - w / 2, cy - 7 if len(str(n)) == 1 else cy - 6),
              str(n), fill="white", font=f)


def pill(draw, right, top, text, colour, size=8):
    """Right-aligned status pill; returns its left edge."""
    f = get_font(BOLD, size)
    w = int(draw.textlength(text, font=f)) + 12
    h = 13
    draw.rounded_rectangle([right - w, top, right, top + h], radius=6,
                           fill=colour)
    draw.text((right - w + 6, top + 2), text, fill="white", font=f)
    return right - w


def source_size(draw, src, tag, width):
    """Biggest source font (7 / 6.5 / 6) that fits beside the pill."""
    for size in (7, 6.5, 6):
        f = get_font(PLAIN, size)
        bf = get_font(BOLD, 7)
        need = (draw.textlength(src, font=f)
                + draw.textlength(tag, font=bf) + 18)
        if need <= width:
            return size
    return 6


# ------------------------------------------------------------------ data
# Pills only where NEWS.md names a source. Stories 5-12 carry none.
TOP3 = [
    dict(n=1, pic="l1-hormuz.png",
         title="IRGC CLAIMS TANKER HIT BY MINE",
         text="IRGC claims a fifth tanker blast in a week in the Strait "
              "of Hormuz \u2014 no ship named, no independent "
              "confirmation. US officials called the claims false; "
              "CENTCOM says the channel is clear.",
         big="\u226515 SHIPS \u00b7 \u221265% TRAFFIC",
         src="IRGC CLAIM \u00b7 JMIC \u00b7 UKMTO",
         tag=("CLAIM", GRAPE)),
    dict(n=2, pic="l2-quantum.png",
         title="QUANTUM WARNING, BITCOIN TO $50,800",
         text="NSA, CISA and the White House urge faster post-quantum "
              "encryption after AI firms report findings. The same day, "
              "Bitcoin falls to ~$50,800, its lowest since August 2024. "
              "NSA: no \u2018immediate and widespread\u2019 threat.",
         big="$50,800 \u00b7 8 TECH GIANTS BACK MOVE",
         src="NSA \u00b7 CISA \u00b7 BLOOMBERG",
         tag=("CONFIRMED", LEAF)),
    dict(n=3, pic="l3-climate.png",
         title="NOVEMBER FIRST MONTH PAST +2\u00b0C",
         text="November 2026 is the first month above 2\u00b0C vs "
              "pre-industrial \u2014 anomaly 2.05\u00b0C (Copernicus "
              "ERA5), beating Dec 2023\u2019s 1.78\u00b0C. 15 days above "
              "2\u00b0C; 28 Nov peaked at 2.3\u00b0C. One month, not the "
              "Paris limit.",
         big="+2.05\u00b0C \u00b7 15 DAYS ABOVE 2\u00b0C",
         src="COPERNICUS ERA5",
         tag=("OFFICIAL", SKY)),
]

GRID12 = [
    dict(n=4, pic="04-kyiv.png", title="KYIV MALL HIT",
         text="Russian strike hits Oasis mall, Kyiv: 4 killed, 20 in "
              "hospital.",
         src="REUTERS", tag=("CONFIRMED", LEAF)),
    dict(n=5, pic="05-fed.png", title="FED HIKE EXPECTED",
         text="Markets almost certain of a 25bp hike; 10-year yield "
              "5.06%.",
         src="", tag=None),
    dict(n=6, pic="06-rubio.png", title="RUBIO WARNS OF SPREAD",
         text="Warns the Ukraine war could spread; NATO split, Germany "
              "says no.",
         src="NATO", tag=None),
    dict(n=7, pic="07-scotus.png", title="COURT HEARS AR-15 CASE",
         text="Supreme Court hears the AR-15 ban challenge; Roberts, "
              "Barrett decisive.",
         src="", tag=None),
    dict(n=8, pic="08-nvidia.png", title="HUANG GRILLED",
         text="Nvidia chief grilled in Senate over AI chips smuggled "
              "into China.",
         src="", tag=None),
    dict(n=9, pic="09-gaza.png", title="GAZA FORCE IN 60 DAYS",
         text="Stabilization force to send 500 troops to Rafah in 60 "
              "days; no US troops.",
         src="", tag=None),
    dict(n=10, pic="10-unga.png", title="UNGA VOTES 151\u20138",
         text="Assembly urges an end to Israel\u2019s \u2018illegal "
              "presence\u2019; US, Israel refuse.",
         src="", tag=None),
    dict(n=11, pic="11-kim.png", title="KIM ENDS CHINA VISIT",
         text="Kim closes his first state visit to China; no clarity on "
              "nuclear talks.",
         src="", tag=None),
    dict(n=12, pic="12-haiti.png", title="HAITI RETAKES BASE",
         text="Haitian and Salvadoran forces retake a base in Carrefour.",
         src="", tag=None),
    dict(n=24, pic="24-nobel.png", title="NOBEL CHAIR OUSTED",
         text="Nobel chair Frydnes refused a second term \u2014 a first "
              "in 125 years.",
         src="", tag=None),
    dict(n=29, pic="29-elnino.png", title="EL NI\u00d1O RUNS INTO 2027",
         text="Strongest El Ni\u00f1o continues well into 2027, WMO "
              "says.",
         src="WMO", tag=("OFFICIAL", SKY)),
    dict(n=26, pic="26-rupiah.png", title="RUPIAH AT RECORD LOW",
         text="Rupiah hits a record low: BI middle rate Rp18,403 per "
              "dollar.",
         src="BANK INDONESIA", tag=("OFFICIAL", SKY)),
]

# Briefs: the 20 stories not illustrated above (33 gets a thumbnail).
BRIEF_GROUPS = [
    ("AMERICAS", [
        (22, "FORT HOOD APPEAL \u2014 Court clears the way for "
             "Nidal Hasan\u2019s execution; firing squad reset to 5 Dec."),
        (23, "CALIFORNIA STORM \u2014 El Ni\u00f1o storm hits Southern "
             "California: floods and mudslides, 1 missing."),
        (31, "NFL: CHIEFS 17\u201310 RAMS \u2014 Chiefs end the Rams\u2019 "
             "five-game win streak."),
        (32, "NBA: HEAT 125\u2013121 \u2014 Heat edge Wizards; Cavaliers "
             "beat Bulls 116\u2013104."),
        (34, "CANADA HACK \u2014 AI hack in Canada steals 125,000 NEXCOL "
             "files."),
    ]),
    ("EUROPE", [
        (25, "ECB HIKE EXPECTED \u2014 Markets see a 97% chance of an ECB "
             "hike to 2.75% on 17 Dec."),
        (30, "KYIV & KHARKIV HIT \u2014 Russian strikes on Kyiv and "
             "Kharkiv kill 14."),
        (33, "PREMIER LEAGUE \u2014 Tottenham 1\u20131 Fulham; Newcastle "
             "2\u20131 Man Utd."),
    ]),
    ("MIDDLE EAST & AFRICA", [
        (13, "HORN OF AFRICA HUNGER \u2014 UN seeks $2.8bn to fight "
             "hunger; Sudan 19m+ at acute risk."),
        (14, "SAUDI NUCLEAR DEAL \u2014 Democrats push to block the "
             "Trump\u2013Saudi nuclear deal."),
        (15, "HOUTHI DEBRIS \u2014 Houthi debris hits a Riyadh tower, 4 "
             "hurt; two versions of Syrian deaths."),
        (16, "SYRIA AID CLEARED \u2014 Trump: Syria eligible for US "
             "military aid; embassy in Ankara reopens."),
        (17, "BENNETT SPLIT \u2014 Six MPs leave Bennett\u2019s party and "
             "open talks with Eisenkot."),
        (20, "SUDAN WELCOMES UAE EXIT \u2014 Sudan welcomes the UAE "
             "leaving the Sudan Quartet."),
    ]),
    ("ASIA-PACIFIC", [
        (18, "HASINA DELAYS RETURN \u2014 Hasina delays her return to "
             "Bangladesh until after 16 Dec."),
        (19, "JAPAN HYPERSONIC \u2014 Japan places Type-25 hypersonic "
             "missiles in Hokkaido on 11 Dec."),
        (21, "CAMBODIA SEIZES SHIPS \u2014 Cambodia seizes 3 North Korean "
             "cargo ships, breaching UN sanctions."),
        (27, "NEW VP CANDIDATES \u2014 MPR names Amran Sulaiman and "
             "Sugiono as VP picks to replace Gibran."),
        (28, "EX-POLICE CHIEF SUSPECT \u2014 Ex-police chief Listyo Sigit "
             "named a treason suspect; sacked 30 Nov."),
    ]),
    ("GLOBAL", [
        (35, "DISABILITY DAY \u2014 3 December is the International Day of "
             "Persons with Disabilities."),
    ]),
]

BIG_NUMBERS = [
    ("\u226515", "SHIPS ATTACKED"),
    ("\u221265%", "HORMUZ TRAFFIC"),
    ("$50,800", "BITCOIN LOW"),
    ("+2.05\u00b0C", "NOVEMBER ANOMALY"),
    ("151\u20138", "UNGA VOTE"),
]

LEFT_OUT = ("LEFT OUT \u2014 NOT 1\u20133 DECEMBER: Spain\u2019s S\u00e1nchez "
            "resigns after election defeat (30 NOV) \u00b7 Duterte pleads "
            "not guilty as ICC trial opens (30 NOV) \u00b7 6.8 quake "
            "strikes southern Mexico (30 NOV) \u00b7 Meta fined "
            "\u20ac805m by Italy (30 NOV) \u00b7 Beach Boys\u2019 Mike Love "
            "dies, 85 (29 NOV)")

# Map pins: (lon, lat, nudge dx, nudge dy, label). Crowded dots are
# nudged apart with a thin leader line from their true position.
PINS = [
    (56.3, 26.5, 16, 8, "1. Hormuz \u2014 tanker claim"),
    (30.5, 50.5, -4, -8, "2. Kyiv \u2014 mall strike"),
    (-77.0, 38.9, -12, -6, "3. Washington \u2014 Fed & court"),
    (116.4, 39.9, 10, -6, "4. Beijing \u2014 Kim visit"),
    (34.3, 31.3, -14, 8, "5. Rafah \u2014 Gaza force"),
    (-74.0, 40.7, 12, 10, "6. New York \u2014 Bitcoin"),
    (-72.3, 18.5, 2, 12, "7. Haiti \u2014 base retaken"),
    (10.7, 59.9, -12, 0, "8. Oslo \u2014 Nobel"),
    (106.8, -6.2, 0, 8, "9. Jakarta \u2014 rupiah"),
    (46.7, 24.7, 10, -8, "10. Riyadh \u2014 Houthi debris"),
    (-120.0, 36.0, -10, 0, "11. California \u2014 storm"),
    (-0.1, 51.5, -4, -6, "12. London \u2014 football"),
]

# Schematic continent shapes (lon, lat) — rough outlines, not precise.
LANDMASSES = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 80), (-80, 73),
     (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-81, 25),
     (-90, 20), (-97, 16), (-105, 20), (-112, 28), (-120, 35),
     (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -54), (-73, -40),
     (-72, -20), (-78, -5)],
    [(-10, 36), (-9, 43), (0, 46), (5, 54), (8, 57), (18, 56),
     (21, 55), (28, 59), (30, 62), (24, 66), (18, 70), (10, 64),
     (5, 58), (-5, 50), (-2, 48), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 10), (48, 0), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -30), (12, -18), (9, -5), (9, 4),
     (-8, 4), (-13, 8), (-17, 12)],
    [(30, 60), (40, 68), (60, 70), (80, 72), (100, 76), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (160, 55), (150, 50),
     (140, 45), (135, 40), (130, 35), (127, 38), (122, 32), (120, 25),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 15), (75, 10), (70, 20), (65, 25), (60, 25), (55, 26),
     (50, 28), (45, 30), (40, 35), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (118, -35), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (150, -25), (146, -20), (142, -15), (140, -12), (135, -12),
     (130, -13), (125, -15), (120, -20), (115, -21)],
]


def render():
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM)
    d = ImageDraw.Draw(page)
    y = 4

    # ---- masthead
    f = get_font(BOLD_SERIF, 44)
    head = "THE WORLD, IN PICTURES"
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y), head,
           fill=BLACK, font=f)
    y += 52
    d.line([EDGE, y, PAGE_W - EDGE, y], fill=BLACK, width=2)
    d.line([EDGE, y + 3, PAGE_W - EDGE, y + 3], fill=BLACK, width=1)
    y += 8

    # ---- date line
    f = get_font(BOLD_SERIF, 26)
    head = "THURSDAY, 3 DECEMBER 2026"
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y), head,
           fill=WINE, font=f)
    y += 34

    # ---- ticker
    d.rectangle([EDGE, y, PAGE_W - EDGE, y + 20], fill=WINE)
    f = get_font(BOLD, 11)
    head = ("35 STORIES \u00b7 HORMUZ CLAIM \u00b7 BITCOIN $50,800 "
            "\u00b7 NOVEMBER +2.05\u00b0C \u00b7 UNGA 151\u20138")
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y + 4), head,
           fill="white", font=f)
    y += 24

    # ---- numbers strip
    d.rectangle([EDGE, y, PAGE_W - EDGE, y + 38], fill=INKBLUE)
    lab_w = 128
    cell = (INNER - lab_w) / 5
    f = get_font(BOLD, 13)
    d.text((EDGE + 8, y + 4), "THURSDAY", fill=BRICK, font=f)
    d.text((EDGE + 8, y + 19), "IN NUMBERS", fill="white", font=f)
    d.line([EDGE + lab_w, y + 5, EDGE + lab_w, y + 33],
           fill=(90, 100, 130), width=1)
    for i, (num, lab) in enumerate(BIG_NUMBERS):
        cx = EDGE + lab_w + cell * i
        f = get_font(BOLD, 21)
        w = d.textlength(num, font=f)
        d.text((cx + (cell - w) / 2, y + 2), num, fill="white", font=f)
        f = get_font(BOLD, 8)
        w = d.textlength(lab, font=f)
        d.text((cx + (cell - w) / 2, y + 25), lab,
               fill=(200, 205, 220), font=f)
        if i:
            d.line([cx, y + 5, cx, y + 33], fill=(90, 100, 130), width=1)
    y += 42

    # ---- section header
    f = get_font(BOLD_SERIF, 15)
    head = "TOP STORIES, IN PICTURES"
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y), head,
           fill=BLACK, font=f)
    y += 20

    # ---- three leads: picture left, words right
    lead_w = (INNER - 2 * 8) // 3
    pic = 150
    for i, L in enumerate(TOP3):
        x = EDGE + i * (lead_w + 8)
        shot = Image.open(os.path.join(PANEL_DIR, L["pic"])).convert("RGB")
        page.paste(shot.resize((pic, pic), Image.LANCZOS), (x, y))
        d.rectangle([x, y, x + pic, y + pic], outline=(120, 110, 90),
                    width=1)
        num_disc(d, x + 12, y + 12, L["n"])
        tx = x + pic + 8
        tw = lead_w - pic - 8
        ty = y + 2
        f = get_font(BOLD_SERIF, 13)
        for line in split_lines(d, L["title"], f, tw):
            d.text((tx, ty), line, fill=WINE, font=f)
            ty += 16
        ty += 2
        f = get_font(SERIF, 9)
        for line in split_lines(d, L["text"], f, tw):
            d.text((tx, ty), line, fill=BLACK, font=f)
            ty += 11
        ty += 2
        done = False
        for sz in (8, 7.5, 7):
            fs = get_font(BOLD, sz)
            if d.textlength(L["big"], font=fs) <= tw:
                d.text((tx, ty), L["big"], fill=BRICK, font=fs)
                ty += 11
                done = True
                break
        if not done:
            f = get_font(BOLD, 8)
            for line in split_lines(d, L["big"], f, tw)[:2]:
                d.text((tx, ty), line, fill=BRICK, font=f)
                ty += 11
        f = get_font(PLAIN, 7)
        d.text((tx, ty), L["src"], fill=MUTE, font=f)
        ty += 13
        tag, colour = L["tag"]
        pill(d, x + lead_w, ty, tag, colour)
    y += pic + 8

    # ---- twelve features: two rows of six, picture on top
    fw = (INNER - 5 * 7) // 6
    fh = 88
    for row in range(2):
        for col in range(6):
            F = GRID12[row * 6 + col]
            x = EDGE + col * (fw + 7)
            shot = Image.open(os.path.join(PANEL_DIR, F["pic"])).convert("RGB")
            page.paste(fill_cover(shot, fw, fh), (x, y))
            d.rectangle([x, y, x + fw, y + fh], outline=(120, 110, 90),
                        width=1)
            num_disc(d, x + 11, y + 11, F["n"], radius=9)
            ty = y + fh + 4
            f = get_font(BOLD_SERIF, 11)
            for line in split_lines(d, F["title"], f, fw)[:2]:
                d.text((x, ty), line, fill=WINE, font=f)
                ty += 13
            f = get_font(SERIF, 8)
            for line in split_lines(d, F["text"], f, fw)[:2]:
                d.text((x, ty), line, fill=BLACK, font=f)
                ty += 10
            if F["tag"]:
                tag, colour = F["tag"]
                sz = source_size(d, F["src"], tag, fw)
                f = get_font(PLAIN, sz)
                d.text((x, ty + 1), F["src"], fill=MUTE, font=f)
                pill(d, x + fw, ty, tag, colour, size=7)
            elif F["src"]:
                f = get_font(PLAIN, 7)
                d.text((x, ty + 1), F["src"], fill=MUTE, font=f)
        y += fh + 56
        if row == 0:
            y += 8

    # ---- briefs header
    f = get_font(BOLD_SERIF, 13)
    head = "AND ALSO \u2014 MORE STORIES"
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y), head,
           fill=BLACK, font=f)
    y += 17

    # ---- briefs in two columns
    half = (INNER - 8) // 2
    xs = [EDGE, EDGE + half + 8]
    left_groups = BRIEF_GROUPS[0:2]
    right_groups = BRIEF_GROUPS[2:5]
    thumb = Image.open(os.path.join(PANEL_DIR, "33-football.png"))
    thumb = thumb.convert("RGB").resize((44, 44), Image.LANCZOS)
    deepest = y
    for gi, groups in enumerate((left_groups, right_groups)):
        cx = xs[gi]
        cy = y
        for name, items in groups:
            d.rectangle([cx, cy, cx + half, cy + 15], fill=WINE)
            f = get_font(BOLD, 9)
            d.text((cx + 5, cy + 3), f"{name} \u00b7 {len(items)} MORE",
                   fill="white", font=f)
            cy += 17
            for num, text in items:
                f = get_font(SERIF, 9)
                if num == 33:
                    page.paste(thumb, (cx, cy))
                    d.rectangle([cx, cy, cx + 44, cy + 44],
                                outline=(120, 110, 90), width=1)
                    lines = split_lines(d, f"{num}. {text}", f, half - 50)
                    ly = cy + 1
                    for line in lines[:3]:
                        d.text((cx + 50, ly), line, fill=BLACK, font=f)
                        ly += 11
                    cy += 48
                else:
                    for line in split_lines(d, f"{num}. {text}", f, half)[:1]:
                        d.text((cx, cy), line, fill=BLACK, font=f)
                    cy += 11
            cy += 3
        deepest = max(deepest, cy)
    y = deepest + 2

    # ---- map
    f = get_font(BOLD_SERIF, 13)
    head = "WHERE IT HAPPENED"
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y), head,
           fill=BLACK, font=f)
    y += 16
    mx0, my0 = EDGE, y
    mw, mh = 624, 68
    mx1, my1 = mx0 + mw, my0 + mh
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=(120, 110, 90),
                width=1)

    def project(lon, lat):
        return (mx0 + (lon + 170) / 360 * mw,
                my0 + (75 - lat) / 130 * mh)

    for shape in LANDMASSES:
        pts = [project(lon, lat) for lon, lat in shape]
        d.polygon(pts, fill=SHORE, outline=SHORELINE)
    f = get_font(BOLD, 8)
    for lon, lat, dx, dy, _label in PINS:
        px, py = project(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, cx, cy], fill=(90, 90, 90), width=1)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=BRICK,
                  outline="white", width=1)
        num = _label.split(".")[0]
        w = d.textlength(num, font=f)
        d.text((cx - w / 2, cy - 5), num, fill="white", font=f)
    kx = mx1 + 12
    f = get_font(BOLD, 9)
    d.text((kx, my0), "MAP KEY", fill=WINE, font=f)
    f = get_font(SERIF, 8)
    for i, (_lon, _lat, _dx, _dy, label) in enumerate(PINS):
        col, row = divmod(i, 4)
        d.text((kx + col * 118, my0 + 14 + row * 11), label, fill=BLACK,
               font=f)
    y = my1 + 6

    # ---- date-check box
    d.rectangle([EDGE, y, PAGE_W - EDGE, y + 62], fill=WINE)
    f = get_font(BOLD, 11)
    head = "DATE CHECK \u2014 THURSDAY 3 DECEMBER 2026"
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y + 4), head,
           fill="white", font=f)
    f = get_font(SERIF, 9)
    head = ("All 35 stories happened or were first reported 1\u20133 "
            "December 2026. Nothing here is older than 1 December 2026.")
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y + 20), head,
           fill="white", font=f)
    f = get_font(SERIF, 8)
    for i, line in enumerate(split_lines(d, LEFT_OUT, f, INNER - 24)):
        d.text(((PAGE_W - d.textlength(line, font=f)) / 2, y + 33 + i * 10),
               line, fill=(235, 220, 200), font=f)
    y += 66

    # ---- disclosure
    f = get_font(PLAIN, 8)
    head = ("Scenes are editorial illustrations, not photographs. \u00b7 "
            "CONFIRMED 2+ outlets \u00b7 OFFICIAL source/agency \u00b7 "
            "CLAIM unattributed claim \u2014 sources named only where "
            "verified")
    d.text(((PAGE_W - d.textlength(head, font=f)) / 2, y), head,
           fill=MUTE, font=f)
    y += 12

    assert y <= PAGE_H, f"layout overflow: used {y}px > {PAGE_H}"
    return page, y


def main():
    seen = [L["n"] for L in TOP3]
    seen += [F["n"] for F in GRID12]
    for _name, items in BRIEF_GROUPS:
        seen += [n for n, _t in items]
    assert sorted(seen) == list(range(1, 36)), \
        f"story audit failed: {sorted(seen)}"
    page, used_h = render()
    out = os.path.join(HERE, "entry.png")
    page.save(out)
    data = open(out, "rb").read()
    print(f"entry.png {len(data)} bytes  "
          f"md5 {hashlib.md5(data).hexdigest()}  used height "
          f"{used_h}/1024")


if __name__ == "__main__":
    main()
