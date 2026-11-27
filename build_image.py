#!/usr/bin/env python3
"""Render entry.png for the news-image-20261127 bounty.

The picture is a one-page digest of Friday 27 November 2026: a cream
masthead naming the day, a wide hero panel on the Kuwait drone strike,
then 44 further stories in seven colour-coded region blocks arranged in
three columns. Drawn with PIL primitives and DejaVu type only; the output
is a deterministic 1024x1024 PNG.
"""

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024

BACKDROP = (16, 20, 36)
BLOCK = (24, 31, 54)
BLOCK_EDGE = (48, 60, 96)
CREAM = (246, 241, 230)
CREAM_INK = (26, 30, 44)
BODY = (238, 240, 247)
SUB = (172, 181, 201)
DIM = (126, 136, 162)
RULE = (52, 65, 104)

ACCENTS = {
    "MIDDLE EAST": (204, 132, 40),
    "EUROPE": (58, 104, 178),
    "NORTH AMERICA": (176, 62, 58),
    "SOUTH AMERICA": (56, 148, 106),
    "AFRICA": (132, 90, 172),
    "ASIA": (188, 72, 118),
    "OCEANIA": (42, 152, 178),
}

# Every (headline, detail) pair below happened or was first reported on
# Friday 27 November 2026 in at least one time zone.
FEEDS = {
    "MIDDLE EAST": [
        ("Tankers hit mines off Hormuz",
         "IRGC says two oil tankers struck naval mines"),
        ("Houthi strike kills worker at Jazan refinery",
         "Coalition strikes Hodeidah and Sanaa in reply"),
        ("Israel kills third senior Hamas figure in 3 days",
         "Katz threatens mass displacement in Gaza"),
        ("Iraq closes two Kurdistan border crossings",
         "Al-Waleed (Syria) and Bashta (Iran) shut by Baghdad"),
        ("Iran rations electricity amid blackouts",
         "Rolling cuts as US economic pressure bites"),
        ("Netanyahu prosecutors resist dropping charges",
         "Court had urged rethink of main corruption case"),
    ],
    "EUROPE": [
        ("EU defers \u20ac45bn Ukraine loan to December",
         "24 of 27 states back it; final approval still pending"),
        ("EU budget talks stall on 2028\u201334 plan",
         "Leaders split on spending, farm and cohesion funds"),
        ("Zelenskyy warns of new Russian mass strike",
         "Overnight ballistic strikes on Kyiv wounded seven"),
        ("De Cos chosen as next ECB president",
         "European leaders agree on successor at summit"),
        ("Germany arrests two over synagogue plot",
         "Iraqi nationals held in Cologne investigation"),
        ("UK net migration lowest since 1997",
         "77,000 in year to June, down from 944,000 peak"),
        ("Britain contacts 100,000 veterans",
         "Readiness drive amid Russia threats"),
        ("AFP takes platform offline after cyberattack",
         "News agency pulls content service after intrusion"),
    ],
    "NORTH AMERICA": [
        ("Trump: victory over Iran 'at hand'",
         "Tells troops Tehran has 'every chance' to deal"),
        ("Black Friday shoppers defy inflation",
         "Holiday sales seen topping $1 trillion"),
        ("Storms leave ~1m Americans without power",
         "Thanksgiving winds disrupt East Coast flights"),
        ("AI stocks rebound into Black Friday session",
         "Nasdaq futures up 2.7% after Wednesday sell-off"),
        ("Trump calls GDP figures 'fake'",
         "President lashes out in Thanksgiving message"),
        ("Canada court weighs Quebec symbols ban",
         "Bill 21 faces constitutional challenge"),
        ("Michigan State tops Arkansas 70\u201367",
         "Thanksgiving Classic win for No. 11 Spartans"),
    ],
    "SOUTH AMERICA": [
        ("Venezuela defends Trump oil deal",
         "Rodr\u00edguez promises $209bn in oil revenues"),
        ("Brazil snubs Milei at Lula inauguration",
         "Argentine president left off Jan 5 guest list"),
        ("Argentina bars money-printing for spending",
         "Congress backs central bank currency mission"),
        ("Chile readies 94 crews for fire season",
         "1,200 people, 20 aircraft on standby"),
    ],
    "AFRICA": [
        ("UN warns famine risk in 16 hotspots",
         "Sudan, Somalia, S. Sudan face gravest threats"),
        ("Guinea-Bissau delays elections to 2028",
         "Military rulers extend transition by two years"),
        ("13 Niger soldiers killed near Mali border",
         "National Guard compound attacked at Sanam"),
        ("Kenya ex-governor jailed 25 years",
         "Obado sentenced over Sharon Otieno murder"),
        ("Ethiopia nears $1bn debt deal",
         "Exchange offer launched for defaulted bond"),
        ("Uganda to pull troops from DR Congo town",
         "Withdrawal amid diplomatic row, reports say"),
    ],
    "ASIA": [
        ("China stocks surge 3.7% on support pledge",
         "Shanghai's biggest daily gain in over two years"),
        ("Nvidia halts chip sales to SE Asia",
         "US licence rule tightens China restrictions"),
        ("China, Japan protest US tariff hikes",
         "Both reject 'excess capacity' claim"),
        ("N. Korea suspends military aid to Russia",
         "Pyongyang halts support, intelligence reports say"),
        ("Bangladesh garment workers clash with police",
         "36% wage rise rejected as too little"),
        ("Indonesia mine collapse kills 13",
         "13 more feared trapped after heavy rain"),
        ("Hasina sets Dec 16 return to Bangladesh",
         "Ex-PM vows comeback despite death sentence"),
        ("Taiwan votes as China sends warplanes",
         "Local election campaigns enter final day"),
        ("S. Korea repatriates six N. Koreans",
         "Rescued from drifting boat, sent home"),
    ],
    "OCEANIA": [
        ("NZ coalition one seat short of majority",
         "Needs centrist party after special votes"),
        ("Qantas, Air NZ jets too close at Sydney",
         "ATSB investigates aborted landing"),
        ("Lyon set to be dropped for NZ Test",
         "577-wicket spinner faces Perth omission"),
        ("Solomon Islands signs Australia pact",
         "Security treaty a blow to China, analysts say"),
    ],
}

# Region blocks per column, balanced by story count.
STACKS = [
    ["EUROPE", "SOUTH AMERICA"],
    ["ASIA", "MIDDLE EAST"],
    ["NORTH AMERICA", "AFRICA", "OCEANIA"],
]

HERO_TITLE = "DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT"
HERO_LINE = ("Italy blames Iranian drones; Tehran denies role \u00b7 "
             "oil nears $95 \u00b7 Trump says victory 'at hand'")
HERO_BADGE = "TOP STORY \u00b7 MIDDLE EAST"

FONT_ROOT = "/usr/share/fonts/truetype/dejavu/"
_faces = {}


def face(points, bold=False, serif=False):
    key = (points, bold, serif)
    if key not in _faces:
        if serif:
            name = "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"
        else:
            name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        _faces[key] = ImageFont.truetype(FONT_ROOT + name, points)
    return _faces[key]


def width_of(pen, text, fnt):
    return pen.textlength(text, font=fnt)


def break_lines(pen, text, fnt, limit):
    """Greedy word wrap: lines of text that each fit `limit` pixels."""
    out, current = [], ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if width_of(pen, candidate, fnt) <= limit or not current:
            current = candidate
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def letterspaced(text):
    return "\u2009".join(text)


def paint_drone(pen, cx, cy, s):
    """A flat quadcopter silhouette with four rotor discs."""
    ink = (18, 22, 38)
    arm = int(34 * s)
    pen.line([(cx - arm, cy - int(10 * s)), (cx + arm, cy + int(10 * s))],
             fill=ink, width=max(2, int(5 * s)))
    pen.line([(cx - arm, cy + int(10 * s)), (cx + arm, cy - int(10 * s))],
             fill=ink, width=max(2, int(5 * s)))
    bw, bh = int(30 * s), int(14 * s)
    pen.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2],
                          radius=4, fill=ink)
    for dx, dy in ((-arm, -int(10 * s)), (arm, int(10 * s)),
                   (-arm, int(10 * s)), (arm, -int(10 * s))):
        rx, ry = cx + dx, cy + dy
        pen.ellipse([rx - int(15 * s), ry - int(4 * s), rx + int(15 * s),
                     ry + int(4 * s)], outline=(210, 218, 235), width=2)
    pen.ellipse([cx - 3, cy + bh // 2, cx + 3, cy + bh // 2 + 6], fill=(226, 84, 70))


def paint_hero_art(pen, rect):
    """Night scene for the hero: Kuwait's twin towers, a radar dish and a
    drone sweeping a searchlight across the skyline."""
    x0, y0, x1, y1 = rect
    pen.rectangle([x0, y0, x1, y1], fill=(30, 46, 82))
    pen.rectangle([x0, y1 - 30, x1, y1], fill=(20, 30, 56))
    for i in range(14):  # stars
        sx = x0 + 18 + (i * 37) % (x1 - x0 - 36)
        sy = y0 + 10 + (i * 23) % 60
        pen.ellipse([sx, sy, sx + 2, sy + 2], fill=(190, 202, 230))
    ground = y1 - 30
    # twin towers with spheres (Kuwait Towers)
    for tx, tall in ((x0 + 56, 120), (x0 + 104, 96)):
        pen.rectangle([tx - 5, ground - tall, tx + 5, ground], fill=(16, 20, 36))
        r = 16 if tall > 100 else 12
        cy = ground - tall + 26
        pen.ellipse([tx - r, cy - r, tx + r, cy + r], fill=(96, 140, 196),
                    outline=(16, 20, 36), width=2)
        pen.line([(tx - r + 3, cy), (tx + r - 3, cy)], fill=(16, 20, 36), width=1)
    # radar dish on a mast
    mx = x0 + 196
    pen.rectangle([mx - 4, ground - 74, mx + 4, ground], fill=(16, 20, 36))
    pen.pieslice([mx - 30, ground - 104, mx + 30, ground - 44], start=200, end=340,
                 fill=(150, 168, 200), outline=(16, 20, 36))
    pen.line([(mx, ground - 74), (mx + 16, ground - 92)], fill=(16, 20, 36), width=2)
    # low skyline blocks
    heights = [34, 52, 28, 44, 38, 56, 30]
    bx = x0 + 250
    for h in heights:
        pen.rectangle([bx, ground - h, bx + 34, ground], fill=(22, 28, 48))
        for wy in range(ground - h + 7, ground - 6, 11):
            pen.rectangle([bx + 6, wy, bx + 11, wy + 5], fill=(240, 196, 110))
            pen.rectangle([bx + 20, wy, bx + 25, wy + 5], fill=(240, 196, 110))
        bx += 40
    # drone + searchlight cone
    dx, dy = x0 + 330, y0 + 46
    pen.polygon([(dx, dy + 8), (dx - 66, ground), (dx + 40, ground)],
                fill=(240, 214, 130))
    paint_drone(pen, dx, dy, 1.0)


def paint_masthead(pen):
    pen.rectangle([0, 0, SIDE, 94], fill=CREAM)
    pen.rectangle([0, 94, SIDE, 98], fill=(172, 44, 40))
    pen.text((22, 12), letterspaced("THE WORLD IN ONE PICTURE"),
             font=face(15, bold=True), fill=(150, 40, 36))
    pen.text((20, 34), "FRIDAY 27 NOVEMBER 2026",
             font=face(40, bold=True, serif=True), fill=CREAM_INK)
    meta_font = face(15, bold=True)
    for i, line in enumerate(("45 stories \u00b7 7 regions", "one day, one picture")):
        pen.text((SIDE - 22 - width_of(pen, line, meta_font), 16 + i * 24),
                 line, font=meta_font, fill=(92, 98, 114))


def paint_hero(pen):
    top, bottom = 108, 306
    pen.rounded_rectangle([14, top, SIDE - 14, bottom], radius=10,
                          fill=(112, 28, 26), outline=(66, 14, 12), width=2)
    paint_hero_art(pen, (24, top + 10, 556, bottom - 10))
    tx = 580
    y = top + 22
    for line in break_lines(pen, HERO_TITLE, face(29, bold=True), SIDE - 28 - tx):
        pen.text((tx, y), line, font=face(29, bold=True), fill=(252, 244, 230))
        y += 35
    y += 8
    for line in break_lines(pen, HERO_LINE, face(15), SIDE - 28 - tx):
        pen.text((tx, y), line, font=face(15), fill=(244, 214, 200))
        y += 20
    badge_font = face(13, bold=True)
    bw = width_of(pen, HERO_BADGE, badge_font) + 18
    pen.rounded_rectangle([tx, y + 4, tx + bw, y + 28], radius=6,
                          fill=(252, 244, 230))
    pen.text((tx + 9, y + 9), HERO_BADGE, font=badge_font, fill=(136, 28, 24))


COL_W = (SIDE - 32 - 24) // 3
GRID_TOP, GRID_BOT = 318, 990


def block_height(pen, region, scale):
    head_font = face(max(11, int(15 * scale)), bold=True)
    det_font = face(max(9, int(12 * scale)))
    inner = COL_W - 20
    total = int(30 * scale) + 6
    for head, det in FEEDS[region]:
        total += len(break_lines(pen, head, head_font, inner)) * int(19 * scale)
        total += len(break_lines(pen, det, det_font, inner)) * int(15 * scale)
        total += int(7 * scale)
    return total + 6


def paint_block(pen, region, x, y, scale):
    accent = ACCENTS[region]
    head_font = face(max(11, int(15 * scale)), bold=True)
    det_font = face(max(9, int(12 * scale)))
    reg_font = face(max(12, int(16 * scale)), bold=True)
    h = block_height(pen, region, scale)
    pen.rounded_rectangle([x, y, x + COL_W, y + h], radius=8, fill=BLOCK,
                          outline=BLOCK_EDGE, width=1)
    header_h = int(30 * scale)
    pen.rounded_rectangle([x, y, x + COL_W, y + header_h], radius=8, fill=accent)
    pen.rectangle([x, y + header_h - 12, x + COL_W, y + header_h], fill=accent)
    pen.text((x + 10, y + int(6 * scale)), letterspaced(region), font=reg_font,
             fill=(255, 255, 255))
    count = f"{len(FEEDS[region])} stories"
    cnt_font = face(max(9, int(11 * scale)), bold=True)
    pen.text((x + COL_W - 10 - width_of(pen, count, cnt_font), y + int(8 * scale)),
             count, font=cnt_font, fill=(255, 255, 255))
    cy = y + header_h + 6
    inner = COL_W - 20
    for i, (head, det) in enumerate(FEEDS[region]):
        for line in break_lines(pen, head, head_font, inner):
            pen.text((x + 10, cy), line, font=head_font, fill=BODY)
            cy += int(19 * scale)
        for line in break_lines(pen, det, det_font, inner):
            pen.text((x + 10, cy), line, font=det_font, fill=SUB)
            cy += int(15 * scale)
        cy += int(7 * scale)
        if i < len(FEEDS[region]) - 1:
            pen.line([(x + 10, cy - int(4 * scale)),
                      (x + COL_W - 10, cy - int(4 * scale))], fill=RULE, width=1)
    return h


def render():
    img = Image.new("RGB", (SIDE, SIDE), BACKDROP)
    pen = ImageDraw.Draw(img)
    paint_masthead(pen)
    paint_hero(pen)

    room = GRID_BOT - GRID_TOP
    scale = 0.75
    for cand in (1.0, 0.95, 0.9, 0.85, 0.8, 0.75):
        fits = all(
            sum(block_height(pen, name, cand) for name in stack) + 12 * (len(stack) - 1) <= room
            for stack in STACKS
        )
        if fits:
            scale = cand
            break

    for ci, stack in enumerate(STACKS):
        x = 16 + ci * (COL_W + 12)
        y = GRID_TOP
        for name in stack:
            y += paint_block(pen, name, x, y, scale) + 12

    foot = ("All 45 stories happened or were first reported on Friday 27 November 2026 "
            "\u00b7 drawn with Python PIL")
    foot_font = face(12)
    pen.text(((SIDE - width_of(pen, foot, foot_font)) / 2, 998), foot,
             font=foot_font, fill=DIM)
    return img


if __name__ == "__main__":
    render().save("entry.png", format="PNG", optimize=False)
    print("wrote entry.png")
