#!/usr/bin/env python3
"""Render the news-image-20261129 front page: "The World in One Page".

One-page newspaper for Sunday 29 November 2026: 1 lead + 6 grid stories +
18 one-line briefs = 25 stories, all first reported on 29 November 2026
(verified this morning from Reuters, BBC, NYT, The Hindu, AP roundups).
Drawn with Pillow and local Noto fonts only; no network. Deterministic:
same input bytes give the same entry.png every run.

Run:  python3 tools/make_image.py   (writes entry.png next to main.ts)
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (26, 26, 26)
RED = (179, 35, 27)
BLUE = (31, 78, 121)
GREY = (90, 86, 78)
RULE = (26, 26, 26)
PANEL = (232, 238, 242)
YELLOW = (241, 191, 0)

FONT_DIR = "/usr/share/fonts/truetype/noto/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


SERIF = "NotoSerif-Bold.ttf"
SERIF_REG = "NotoSerif-Regular.ttf"
SERIF_IT = "NotoSerif-Italic.ttf"
SANS = "NotoSans-Regular.ttf"
SANS_B = "NotoSans-Bold.ttf"


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hrule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "SPAIN DECIDES",
    "headline": "Spain votes in snap election",
    "body": (
        "Spaniards vote today in a snap general election. Polls favour the "
        "conservative People's Party, which would lead a right-wing "
        "government for the first time in 50 years."
    ),
}

GRID = [
    {
        "kicker": "MYANMAR",
        "headline": "Airstrikes kill 60, 21 at a wedding",
        "body": "Three days of strikes; witnesses say 21 died at a wedding venue in Moe Bye, five of them children.",
        "icon": "burst",
    },
    {
        "kicker": "UKRAINE",
        "headline": "Drones kill 10 civilians",
        "body": "Russian drone attacks kill at least ten, seven in Nizhyn; Moscow claims 1,246 Ukrainian drones downed.",
        "icon": "drone",
    },
    {
        "kicker": "CALIFORNIA",
        "headline": "M5.0 quake shakes Los Angeles",
        "body": "Quake off Manhattan Beach, no major damage; a strong aftershock follows as smoke rises at a refinery.",
        "icon": "crack",
    },
    {
        "kicker": "AFGHANISTAN",
        "headline": "School blast toll rises to 10 dead",
        "body": "Blast at a mining-explosives depot beside a school in Asadabad wounds 110, mostly children.",
        "icon": "school",
    },
    {
        "kicker": "GAZA",
        "headline": "Hamas: Israel tried to kill al-Hayya",
        "body": "Hamas says Israel tried to kill negotiator Izz al-Din al-Hayya in Gaza City; he and his family survived.",
        "icon": "branch",
    },
    {
        "kicker": "SPORT",
        "headline": "Alcaraz sends Spain into Davis Cup final",
        "body": "Alcaraz powers Spain past Britain 2-0; Spain reach the final.",
        "icon": "ball",
    },
]

BRIEFS = [
    ("ISRAEL", "Netanyahu offers rival Eisenkot first turn as PM"),
    ("COSTA RICA", "UN rapporteur Albanese barred, held two nights"),
    ("BRITAIN", "DWP confirms cyberattack; pension systems offline"),
    ("YEMEN", "Ship hijack in Gulf of Aden ends; crew safe"),
    ("IRAN", "Tehran claims it downed a drone over Hormuz"),
    ("ARGENTINA", "Loses bid to halt Sea Lion oil project"),
    ("SAUDI ARABIA", "Intercepts missiles; Houthis claim Riyadh hits"),
    ("CHESS", "Gukesh v Sindarov, Game 4 drawn; 2-2"),
    ("UNITED STATES", "Hackers breach Air Force Cloud One system"),
    ("NEW ZEALAND", "Election ends in deadlock; outsider kingmaker"),
    ("NEW YORK", "Macy's parade marks 100th edition after delay"),
    ("ECUADOR", "El Nino floods kill at least 34 since August"),
    ("CRICKET", "Pant passes Stokes as top WTC six-hitter"),
    ("BRAZIL", "Brazilians duped into fighting for Russia"),
    ("FRANCE", "Far-right vigilantes inflamed unrest, officials say"),
    ("SHOPPING", "Black Friday shoppers spend big on tech"),
    ("SYRIA", "Freed from notorious prison, still trapped by terror"),
    ("TECHNOLOGY", "AI labs near maths shift for encryption, experts say"),
]


# ---------------------------------------------------------------- icons
def icon(draw, kind, cx, cy, s=26):
    """Small flat geometric motif, centred on (cx, cy), size s."""
    if kind == "burst":
        for a in range(8):
            import math
            ang = a * math.pi / 4
            x1 = cx + int(6 * math.cos(ang))
            y1 = cy + int(6 * math.sin(ang))
            x2 = cx + int(s // 2 * math.cos(ang))
            y2 = cy + int(s // 2 * math.sin(ang))
            draw.line([(x1, y1), (x2, y2)], fill=RED, width=3)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    elif kind == "drone":
        draw.rectangle([cx - 8, cy - 4, cx + 8, cy + 4], fill=INK)
        for dx, dy in ((-12, -8), (12, -8), (-12, 8), (12, 8)):
            draw.line([(cx + dx - 6, cy + dy), (cx + dx + 6, cy + dy)],
                      fill=INK, width=2)
            draw.ellipse([cx + dx - 2, cy + dy - 2, cx + dx + 2, cy + dy + 2],
                         fill=RED)
    elif kind == "crack":
        pts = [(cx - 12, cy - 12), (cx - 3, cy - 4), (cx - 8, cy + 3),
               (cx + 2, cy + 8), (cx - 1, cy + 13), (cx + 12, cy + 12)]
        draw.line(pts, fill=INK, width=3, joint="curve")
    elif kind == "school":
        draw.polygon([(cx - 13, cy + 2), (cx, cy - 11), (cx + 13, cy + 2)],
                     fill=RED)
        draw.rectangle([cx - 10, cy + 2, cx + 10, cy + 13], fill=INK)
        draw.rectangle([cx - 3, cy + 5, cx + 3, cy + 13], fill=PAPER)
    elif kind == "branch":
        draw.line([(cx - 12, cy + 10), (cx + 12, cy - 10)], fill=INK, width=3)
        for dx, dy in ((-6, 4), (0, -2), (6, -8)):
            draw.ellipse([cx + dx - 4, cy + dy - 3, cx + dx + 4, cy + dy + 3],
                         fill=(74, 120, 62))
    elif kind == "ball":
        draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12],
                     outline=INK, width=3)
        draw.arc([cx - 12, cy - 12, cx + 12, cy + 12], 300, 60,
                 fill=RED, width=3)
        draw.arc([cx - 12, cy - 12, cx + 12, cy + 12], 120, 240,
                 fill=RED, width=3)


def ballot_box(draw, x0, y0, x1, y1):
    """Flat ballot-box illustration with a Spanish-flag stripe."""
    draw.rectangle([x0, y0, x1, y1], fill=PANEL)
    # flag stripe along the bottom of the panel
    fy = y1 - 26
    draw.rectangle([x0, fy, x1, fy + 8], fill=RED)
    draw.rectangle([x0, fy + 8, x1, fy + 18], fill=YELLOW)
    draw.rectangle([x0, fy + 18, x1, fy + 26], fill=RED)
    # box
    bx0, by0, bx1, by1 = x0 + 78, y0 + 108, x1 - 78, y1 - 52
    draw.polygon([(bx0, by0), (bx0 + 34, by0 - 30), (bx1 + 34, by0 - 30),
                  (bx1, by0)], fill=(196, 205, 212))
    draw.rectangle([bx0, by0, bx1, by1], fill=BLUE)
    draw.rectangle([bx0 + 60, by0 - 30, bx1 - 26, by0 - 22], fill=INK)
    # ballot paper sliding into the slot
    px0, py0, px1, py1 = bx0 + 96, by0 - 108, bx0 + 168, by0 - 26
    draw.rectangle([px0, py0, px1, py1], fill=(255, 255, 255),
                   outline=INK, width=2)
    draw.line([(px0 + 14, py0 + 26), (px0 + 22, py0 + 38),
               (px0 + 40, py0 + 12)], fill=RED, width=4)
    draw.line([(px0 + 14, py0 + 52), (px1 - 14, py0 + 52)], fill=GREY, width=2)
    draw.line([(px0 + 14, py0 + 64), (px1 - 14, py0 + 64)], fill=GREY, width=2)
    # caption
    draw.text((x0 + 16, y0 + 12), "SPAIN VOTES TODAY",
              font=font(SANS_B, 15), fill=RED)


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 40  # margin
    # --- masthead
    d.text((W // 2, 16), "THE WORLD IN ONE PAGE",
           font=font(SERIF, 56), fill=INK, anchor="ma")
    hrule(d, mx, W - mx, 92, 3)
    d.text((mx, 102), "SUNDAY, 29 NOVEMBER 2026",
           font=font(SANS_B, 16), fill=RED)
    d.text((W - mx, 102), "ONE DAY  ·  ONE PAGE  ·  25 STORIES",
           font=font(SANS_B, 16), fill=INK, anchor="ra")
    hrule(d, mx, W - mx, 130, 2)
    # --- lead
    lx, lw = mx, 560
    ly = 146
    d.text((lx, ly), LEAD["kicker"], font=font(SANS_B, 15), fill=RED)
    y = draw_wrapped(d, lx, ly + 26, LEAD["headline"], font(SERIF, 40), lw)
    y = draw_wrapped(d, lx, y + 8, LEAD["body"], font(SERIF_REG, 18), lw,
                     leading=24)
    d.text((lx, y + 12), "Voting is under way across Spain; results tonight.",
           font=font(SERIF_IT, 16), fill=GREY)
    ballot_box(d, 640, 146, W - mx, 452)
    hrule(d, mx, W - mx, 470, 2)
    # --- grid: 3 columns x 2 rows
    gx, gy = mx, 486
    cw, ch = 304, 148
    gap = 16
    for i, s in enumerate(GRID):
        col, row = i % 3, i // 3
        x = gx + col * (cw + gap)
        yy = gy + row * ch
        icon(d, s["icon"], x + 14, yy + 12)
        d.text((x + 34, yy), s["kicker"], font=font(SANS_B, 13), fill=RED)
        y2 = draw_wrapped(d, x, yy + 26, s["headline"], font(SERIF, 18), cw,
                          leading=22)
        draw_wrapped(d, x, y2 + 4, s["body"], font(SANS, 14), cw, leading=18)
        if col < 2:
            d.line([(x + cw + 8, yy + 4), (x + cw + 8, yy + ch - 22)],
                   fill=(200, 194, 178), width=1)
    hrule(d, mx, W - mx, 782, 2)
    # --- briefs header
    d.text((mx, 794), "MORE FROM THE DAY",
           font=font(SANS_B, 15), fill=INK)
    d.text((W - mx, 794), "ALL FIRST REPORTED 29 NOVEMBER 2026",
           font=font(SANS_B, 13), fill=GREY, anchor="ra")
    # --- briefs: 2 columns x 9 rows
    bw = 458
    for i, (region, text) in enumerate(BRIEFS):
        col, row = i % 2, i // 2
        x = mx + col * (bw + 28)
        yy = 824 + row * 19
        d.text((x, yy), region, font=font(SANS_B, 13), fill=RED)
        rw = d.textlength(region, font=font(SANS_B, 13))
        full = " — " + text
        # trim the text until it fits the column
        fnt = font(SANS, 14)
        while d.textlength(full, font=fnt) > bw - rw - 4 and len(full) > 8:
            full = full[:-4] + "…"
        d.text((x + rw, yy), full, font=fnt, fill=INK)
    # --- footer
    hrule(d, mx, W - mx, 996, 1)
    d.text((W // 2, 1004),
           "Sources: Reuters · BBC · The New York Times · The Hindu · AP  —  "
           "Illustrations are symbolic, drawn without photographs.",
           font=font(SANS, 11), fill=GREY, anchor="ma")
    return img


def main():
    img = render()
    img.save("entry.png", format="PNG", optimize=True)
    data = open("entry.png", "rb").read()
    print(f"entry.png: {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
