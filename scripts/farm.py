#!/usr/bin/env python3
"""Draws the animated pixel-art farm for the profile README (stdlib only).

    GITHUB_TOKEN=$(gh auth token) python3 scripts/farm.py   # regenerate assets/
    python3 scripts/farm.py --check                         # self-check, offline

One SVG unit is one art pixel. Every crop tile is one day of contributions.
"""
import datetime as dt
import json
import os
import pathlib
import random
import sys
import urllib.request

LOGIN = "Heizdoobert"
ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 280, 164
WEEKS = 26
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

# ---------------------------------------------------------------- palettes
SEASONS = {
    "SPRING": dict(grass="#6abe4a", tuft="#4f9e3b", hill="#4c9a56", far="#7fc08a", sky="#8fd3f4", low="#d8f3ff",
                   leaf="#4fa83d", leaf2="#f29ac0", crop="#f25c8a", crop2="#ffc4d8", fall="#ffb7d5"),
    "SUMMER": dict(grass="#4fae3a", tuft="#37882c", hill="#2f8048", far="#5fae72", sky="#5fc3f2", low="#c9f0ff",
                   leaf="#2f8a35", leaf2="#57b545", crop="#e8432e", crop2="#ff8b5c", fall="#fff3a0"),
    "FALL": dict(grass="#c08a3a", tuft="#99652a", hill="#a4562f", far="#cf8a4d", sky="#f2b98a", low="#ffe6bd",
                 leaf="#cf5a24", leaf2="#eda23a", crop="#f07c1c", crop2="#ffb74a", fall="#e0692a"),
    "WINTER": dict(grass="#dcebf5", tuft="#b4cde0", hill="#8fb2cc", far="#b9d3e5", sky="#93bfe3", low="#e6f3fc",
                   leaf="#3f7f6c", leaf2="#f4fbff", crop="#4f7fe0", crop2="#b9d6ff", fall="#ffffff"),
}
BASE = {
    "k": "#3b2218", "w": "#ffffff", "s": "#f2b888", "d": "#d08a5c", "h": "#5b3420", "y": "#f0c04a", "o": "#c98a2b",
    "b": "#3f6fc4", "B": "#2b4d92", "r": "#c8382e", "R": "#8f2320", "n": "#8a5530", "N": "#6a3d22", "t": "#b97a45",
    "g": "#4fa83d", "G": "#2f7a2c", "e": "#2a1a14", "c": "#f7e7c4", "x": "#8d97a3", "X": "#68717d",
}

# ---------------------------------------------------------------- sprites
CROPS = [
    None,
    ["........", "........", "........", "........", "...g.g..", "....g...", "....G...", "........"],
    ["........", "........", "..g..g..", "...gg...", ".g.Gg.g.", "..gGGg..", "...GG...", "........"],
    ["...gg...", "..gGGg..", ".g.gg.g.", ".gPgGgg.", "..gGgP..", ".gGGGGg.", "...GG...", "........"],
    ["...Gg...", ".gPPPPg.", ".PppPPP.", ".PpPPPP.", ".PPPPPP.", "..PPPP..", ".gGGGGg.", "........"],
]
FARMER = [
    "...yyyyyy...", "..yyyyyyyy..", "..orrrrrro..", "yyyyyyyyyyyy", "..hhssssss..", "..hsseSse...", "..hsssssss..",
    "...ssssss...", "..rrbrrbrr..", ".srrbbbbrrs.", ".s.bbbbbb.s.", "...bbbbbb...",
]
LEGS = [["...bb..bb...", "...bb..bb...", "...nn..nn..."], ["....bbbb....", "...bbBBb....", "..nn..nn...."]]
CHICKEN = [["......r..", ".....www.", "w....wewo", "ww.wwwwr.", "wwwwwww..", ".wwwwww..", "...o.o..."],
           [".........", "w........", "ww.www...", "wwwwwwww.", "wwwwwwww.", ".wwwwwewo", "...o.o.wr"]]
TREE = [
    ".....LLLLLL.....", "...LLLlLLLLLL...", "..LLlLLLLLlLLL..", ".LLLLLLlLLLLLLL.", ".LlLLLLLLLLLlLL.",
    "LLLLlLLLLLLLLLLL", "LLLLLLLLlLLLLLLL", ".DLLLLLLLLLLlLD.", ".DDLLlLLLLLLLDD.", "..DDDLLLLLLDDD..",
    "....DDDnnDDD....", "......NnnN......", "......NnnN......", "......NnnN......", ".....NNnnnN.....",
]
PORTRAIT = [
    "........yyyyyyyy........", "......yyyyyyyyyyyy......", ".....yyyoyyyyyyoyyy.....", ".....yyyyyyyyyyyyyy.....",
    "....rrrrrrrrrrrrrrrr....", "....RrrrrrrrrrrrrrrR....", "..yyyyyyyyyyyyyyyyyyyy..", ".yyoyyyyoyyyyyyoyyyyoyy.",
    ".ooooooooooooooooooooo..", "....hhhhsshhhhsshhhh....", "....hhssssssssssssss....", "....hssshhsssshhssss....",
    "....hsssssssssssssss....", "...dsssweesssseewsssd...", "...dssswEesssseEwsssd...", "....sssssssssssssss.....",
    "....sdsssssddsssssds....", ".....sssssssssssss......", "......sssrrrrssss.......", ".......ssssssss.........",
    ".........dddd...........", "....rrrbbrrrrrrbbrrr....", "...rrrrbbrrrrrrbbrrrr...", "..rrrrrbbbbbbbbbbrrrrr..",
]
COIN = [".yyy.", "yycyy", "ycyoy", "yyyoy", ".ooo."]
HEART = [".r.r.", "rcrrr", "rrrrr", ".rrr.", "..r.."]

# 5x7 capitals, one row per string
GLYPHS = {
    "A": ".###. #...# #...# ##### #...# #...# #...#", "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.", "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####", "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .###.", "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.", "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "K": "#...# #..#. #.#.. ##... #.#.. #..#. #...#", "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#", "N": "#...# ##..# #.#.# #..## #...# #...# #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.", "P": "####. #...# #...# ####. #.... #.... #....",
    "Q": ".###. #...# #...# #...# #.#.# #..#. .##.#", "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.", "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.", "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# ##.## #...#", "X": "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..", "Z": "##### ....# ...#. ..#.. .#... #.... #####",
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.", "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ..##. .#... #.... #####", "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.", "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.", "7": "##### ....# ...#. ..#.. .#... .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.", "9": ".###. #...# #...# .#### ....# ....# .###.",
    " ": "..... ..... ..... ..... ..... ..... .....", ".": "..... ..... ..... ..... ..... .##.. .##..",
    ",": "..... ..... ..... ..... .##.. ..#.. .#...", "!": "..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..",
    "'": "..#.. ..#.. .#... ..... ..... ..... .....", ":": "..... .##.. .##.. ..... .##.. .##.. .....",
}


# ---------------------------------------------------------------- drawing
def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def sprite(rows, x=0, y=0, pal=None):
    """Turn rows of palette characters into one run-length path per colour."""
    pal = {**BASE, "S": BASE["s"], "E": BASE["B"], **(pal or {})}
    paths = {}
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            n = 1
            while i + n < len(row) and row[i + n] == row[i]:
                n += 1
            if row[i] != ".":
                paths.setdefault(pal[row[i]], []).append(f"M{x + i} {y + j}h{n}v1h-{n}z")
            i += n
    return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items())


def text(s, x, y, fill, scale=1):
    rows = [".".join(GLYPHS[c].split()[r] for c in s) for r in range(7)]
    return f'<g transform="translate({x} {y}) scale({scale})">{sprite(rows, pal={"#": fill})}</g>'


def text_width(s, scale=1):
    return (len(s) * 6 - 1) * scale


def panel(x, y, w, h):
    """Wooden frame around parchment."""
    return (rect(x + 1, y, w - 2, h, "#5b2c12") + rect(x, y + 1, w, h - 2, "#5b2c12")
            + rect(x + 1, y + 1, w - 2, h - 2, "#d98a3d") + rect(x + 2, y + 2, w - 4, h - 4, "#a85a22")
            + rect(x + 3, y + 3, w - 6, h - 6, "#fbdca0"))


def svg(w, h, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 3}" height="{h * 3}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{label}"><title>{label}</title>'
            f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n")


# ---------------------------------------------------------------- data
def fetch():
    query = ("query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions "
             "weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": query, "variables": {"l": LOGIN}}).encode(),
        {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-farm"})
    with urllib.request.urlopen(req, timeout=30) as r:
        reply = json.load(r)
    if reply.get("errors"):
        raise SystemExit(f"GitHub API error: {reply['errors']}")
    return reply["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def season_of(date):
    return ["WINTER", "SPRING", "SUMMER", "FALL"][date.month % 12 // 3]


def streak(days):
    """Consecutive active days up to now; today only counts once it has a contribution."""
    counts = [d["contributionCount"] for d in days]
    if counts and counts[-1] == 0:
        counts.pop()
    n = 0
    while counts and counts.pop() > 0:
        n += 1
    return n


# ---------------------------------------------------------------- scenes
def farm(cal):
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    today = dt.date.fromisoformat(days[-1]["date"])
    season = season_of(today)
    p = SEASONS[season]
    winter = season == "WINTER"
    rnd = random.Random(season)  # stable layout, so daily diffs only contain crops
    o = []

    # sky, sun, clouds
    o += [rect(0, 0, W, 70, p["sky"]), rect(0, 34, W, 14, p["low"], 'opacity=".35"'),
          rect(0, 48, W, 22, p["low"], 'opacity=".7"')]
    o.append('<g class="sun">' + rect(168, 9, 12, 16, "#ffe27a") + rect(166, 11, 16, 12, "#ffe27a")
             + rect(169, 12, 10, 10, "#fff6c4") + "</g>")
    o.append(rect(0, 0, W, 70, "#141a4a", 'class="night" style="--o:.6"'))
    for y, dur, delay, s in ((26, 70, 10, 1), (38, 95, 60, .7), (30, 82, 45, .8)):
        o.append(f'<g class="cloud" style="animation-duration:{dur}s;animation-delay:-{delay}s">'
                 f'<g transform="translate(0 {y}) scale({s})">{rect(6, 0, 12, 4, "#fff")}{rect(2, 3, 26, 4, "#fff")}'
                 f'{rect(0, 6, 32, 3, "#e8f2fa")}</g></g>')

    # hills: stepped silhouettes
    for color, base, amp in ((p["far"], 52, 9), (p["hill"], 60, 6)):
        h, d = 0, ""
        for x in range(0, W, 4):
            h = max(0, min(amp, h + rnd.choice((-1, 0, 1, 1) if h < amp / 2 else (-1, -1, 0, 1))))
            d += f"M{x} {base - h}h4V72h-4z"
        o.append(f'<path fill="{color}" d="{d}"/>')

    # ground, tufts, path
    o.append(rect(0, 66, W, H - 66, p["grass"]))
    o.append(f'<path fill="{p["tuft"]}" d="' + "".join(
        f"M{x} {y}h1v2h-1zM{x + 2} {y}h1v2h-1z" for x, y in
        ((rnd.randrange(W - 4), rnd.randrange(70, H - 3)) for _ in range(90))) + '"/>')
    o += [rect(0, 85, W, 9, "#d9b27a" if not winter else "#c9b9a4"), rect(0, 93, W, 1, "#a87f4c" if not winter else "#9d8d7a")]

    # trees behind the path
    tree_pal = {"L": p["leaf"], "l": p["leaf2"], "D": "#24503a" if season != "FALL" else "#8f3a1a"}
    for i, (x, y) in enumerate(((2, 56), (76, 62), (170, 64), (192, 58), (214, 65), (240, 57), (262, 64))):
        o.append(f'<g class="sway" style="animation-delay:-{i * .7:.1f}s">{sprite(TREE, x, y, tree_pal)}</g>')

    # farmhouse
    roof, roof2 = ("#eef7ff", "#c4d9ea") if winter else ("#c8452e", "#8f2a20")
    o.append(rect(24, 58, 46, 27, "#5b3420") + rect(25, 58, 44, 26, "#c98a52"))
    o += [rect(25, y, 44, 1, "#a86c3a") for y in range(61, 84, 4)]
    o.append(rect(58, 36, 6, 14, "#7d7f8a") + rect(57, 35, 8, 2, "#5e606b"))
    o += [rect(33 - 2 * i, 42 + 2 * i, 28 + 4 * i, 2, roof if i % 3 else roof2) for i in range(8)]
    o.append(rect(19, 58, 56, 2, roof2) + rect(42, 68, 10, 17, "#5b2c12") + rect(43, 69, 8, 16, "#8a4a22")
             + rect(49, 77, 1, 2, "#f0c04a"))
    o += [rect(x, 66, 9, 9, "#5b2c12") + rect(x + 1, 67, 7, 7, "#8fd0ee") for x in (29, 56)]
    o += [rect(60, 30, 3, 3, "#fff", f'class="smoke" style="animation-delay:-{i * 1.5}s"') for i in range(4)]

    # pond with drifting glints
    water = "#4aa3dc" if not winter else "#a9d4ee"
    o.append(rect(112, 71, 46, 10, "#8a6a42") + rect(115, 69, 40, 14, "#8a6a42") + rect(114, 72, 42, 8, water)
             + rect(117, 70, 36, 12, water))
    o += [rect(x, y, 6, 1, "#e4f7ff", f'class="glint" style="animation-delay:-{i}s"')
          for i, (x, y) in enumerate(((120, 73), (134, 77), (143, 72)))]

    # crop field: one tile per day
    fx, fy = (W - WEEKS * 9) // 2, 97
    o.append(rect(fx - 2, fy - 1, WEEKS * 9 + 4, 65, "#5a3520") + rect(fx - 1, fy, WEEKS * 9 + 2, 63, "#7a4a2b"))
    o.append("<defs>" + "".join(
        f'<g id="c{i}">{sprite(c, pal={"P": p["crop"], "p": p["crop2"]})}</g>' for i, c in enumerate(CROPS) if c) + "</defs>")
    for wi, week in enumerate(cal["weeks"][-WEEKS:]):
        for day in week["contributionDays"]:
            x, y, lvl = fx + wi * 9, fy + day["weekday"] * 9, LEVELS.index(day["contributionLevel"])
            o.append(rect(x, y + 7, 8, 1, "#5f371f") + rect(x + 1, y + 3, 6, 1, "#8d5834"))
            if lvl:
                o.append(f'<use href="#c{lvl}" x="{x}" y="{y}" class="crop" style="animation-delay:-{(wi + day["weekday"]) % 8 * .4:.1f}s"/>')
            if day["date"] == today.isoformat():
                o.append(f'<path class="today" fill="#fff3a0" d="M{x - 1} {y - 1}h3v1h-2v2h-1zM{x + 6} {y - 1}h3v3h-1v-2h-2z'
                         f'M{x - 1} {y + 6}h1v2h2v1h-3zM{x + 8} {y + 6}h1v3h-3v-1h2z"/>')

    # farmer and chickens on the path
    legs = "".join(f'<g class="f{i}">{sprite(l, 0, 12)}</g>' for i, l in enumerate(LEGS))
    o.append(f'<g class="walk"><g transform="translate(0 77)"><g class="flip">{sprite(FARMER)}{legs}</g></g></g>')
    for x, y, d in ((82, 84, 0), (164, 85, 1.1), (226, 83, .5)):
        o.append(f'<g transform="translate({x} {y})">' + "".join(
            f'<g class="p{i}" style="animation-delay:-{d}s">{sprite(c)}</g>' for i, c in enumerate(CHICKEN)) + "</g>")

    # night tint, then things that glow through it
    o.append(rect(0, 0, W, H, "#10164a", 'class="night" style="--o:.5"'))
    o.append('<g class="night" style="--o:1">' + "".join(
        rect(rnd.randrange(W), rnd.randrange(32), 1, 1, "#fff", f'class="star" style="animation-delay:-{i % 7 * .6:.1f}s"')
        for i in range(46)) + rect(168, 9, 10, 14, "#f4f0d0") + rect(166, 11, 14, 10, "#f4f0d0")
        + rect(171, 13, 3, 3, "#d8d2a8") + rect(175, 18, 2, 2, "#d8d2a8") + "</g>")
    o.append('<g class="night" style="--o:1">' + "".join(
        rect(x + 1, 67, 7, 7, "#ffd766") + rect(x - 2, 64, 13, 13, "#ffd766", 'opacity=".25"') for x in (29, 56)) + "</g>")

    # seasonal particles
    for i in range(34 if winter else 18):
        size = rnd.choice((1, 1, 2))
        o.append(rect(rnd.randrange(-20, W), -4, size, size, p["fall"],
                      f'class="fall" style="animation-duration:{rnd.randrange(9, 18)}s;animation-delay:-{rnd.randrange(18)}s"'))

    # signboard and HUD
    title, tw = "HUY'S FARM", text_width("HUY'S FARM", 2)
    o.append(panel(4, 3, tw + 14, 22) + text(title, 12, 8, "#c98a4a", 2) + text(title, 11, 7, "#5b2c12", 2))
    n_streak = streak(days)
    rows = [(None, f"{season} {today.day}"), (COIN, f"{cal['totalContributions']:,}"),
            (HEART, f"{n_streak} DAY{'S' if n_streak != 1 else ''}")]
    hw = max(text_width(t) + (8 if icon else 0) for icon, t in rows) + 12
    hx = W - hw - 4
    o.append(panel(hx, 3, hw, 39))
    for i, (icon, t) in enumerate(rows):
        y = 9 + i * 10
        o.append((sprite(icon, hx + 6, y + 1) if icon else "") + text(t, hx + (14 if icon else 6), y, "#5b2c12"))

    css = """
.night{opacity:0;animation:night 60s linear infinite}
@keyframes night{0%,45%{opacity:0}58%,86%{opacity:var(--o)}98%,100%{opacity:0}}
.sun{animation:sun 60s linear infinite}@keyframes sun{0%,42%{transform:none}56%,88%{transform:translateY(60px)}100%{transform:none}}
.star{animation:blink 4s steps(2) infinite}@keyframes blink{50%{opacity:.25}}
.cloud{animation:cloud 80s linear infinite}@keyframes cloud{from{transform:translateX(-40px)}to{transform:translateX(290px)}}
.sway{animation:sway 5s steps(1) infinite}@keyframes sway{50%{transform:translateX(1px)}}
.crop{animation:bob 3.2s steps(1) infinite}@keyframes bob{50%{transform:translateY(-1px)}}
.today{animation:blink 1.6s steps(1) infinite}
.smoke{opacity:0;animation:smoke 6s linear infinite}@keyframes smoke{0%{opacity:.8;transform:none}100%{opacity:0;transform:translate(9px,-22px)}}
.glint{animation:glint 3s steps(4) infinite alternate}@keyframes glint{to{transform:translateX(5px);opacity:.3}}
.walk{transform:translateX(100px);animation:walk 44s linear infinite}
@keyframes walk{0%{transform:translateX(14px)}46%,50%{transform:translateX(250px)}96%,100%{transform:translateX(14px)}}
.flip{transform-origin:6px 0;animation:flip 44s steps(1) infinite}@keyframes flip{50%{transform:scaleX(-1)}}
.f1,.p1{opacity:0}.f0{animation:hide .5s steps(1) infinite}.f1{animation:show .5s steps(1) infinite}
.p0{animation:hide 1.8s steps(1) infinite}.p1{animation:show 1.8s steps(1) infinite}
@keyframes hide{0%{opacity:1}50%{opacity:0}}@keyframes show{0%{opacity:0}50%{opacity:1}}
.fall{animation:fall 12s linear infinite}@keyframes fall{to{transform:translate(34px,172px)}}
"""
    label = (f"Animated pixel-art farm in {season.lower()}. {cal['totalContributions']:,} GitHub contributions in the last "
             f"year, current streak {n_streak} days. Each crop is one day of contributions.")
    return svg(W, H, label, css, "".join(o))


PAGES = [
    ["HI! I'M DANG DUONG HUY,", "AN EXPERIENCED PYTHON", "DEVELOPER AT PIXON GAMES."],
    ["THESE DAYS I'M LEARNING", "CYBER SECURITY. ASK ME", "ABOUT PYTHON, AI, LINUX!"],
    ["FUN FACT: I LOVE F1 AND", "MOTORBIKES. THANKS FOR", "VISITING MY FARM!"],
]


def dialogue():
    w, h, cycle = 280, 62, 27
    share = 100 / len(PAGES)
    o = [panel(0, 0, w, h), rect(222, 4, 1, h - 8, "#a85a22"), rect(233, 7, 36, 36, "#5b2c12"),
         rect(234, 8, 34, 34, "#8fd3f4"), rect(234, 32, 34, 10, "#6abe4a"),
         f'<g transform="translate(236.5 12) scale(1.21)">{sprite(PORTRAIT)}</g>',
         text("HUY", 251 - text_width("HUY") // 2, 48, "#5b2c12")]
    css = (f".pg{{opacity:0;animation:pg {cycle}s steps(1) infinite}}.pg0{{opacity:1}}"
           f"@keyframes pg{{0%{{opacity:1}}{share:.3f}%,100%{{opacity:0}}}}"
           ".next{animation:nx 1s steps(1) infinite}@keyframes nx{50%{transform:translateY(1px)}}")
    for pi, page in enumerate(PAGES):
        lines = ""
        start = 0
        for li, line in enumerate(page):
            # a parchment-coloured cover slides off one character at a time
            a, b = start / 10 / cycle * 100, (start + len(line)) / 10 / cycle * 100
            css += (f"@keyframes t{pi}{li}{{0%,{a:.3f}%{{transform:none;animation-timing-function:steps({len(line)})}}"
                    f"{b:.3f}%,100%{{transform:translateX({len(line) * 6}px)}}}}"
                    f".t{pi}{li}{{transform:translateX({len(line) * 6}px);animation:t{pi}{li} {cycle}s infinite {pi * cycle / len(PAGES) - cycle:.2f}s}}")
            y = 12 + li * 14
            lines += (f'<clipPath id="k{pi}{li}"><rect class="t{pi}{li}" x="{12 - len(line) * 6}" y="{y}" '
                      f'width="{len(line) * 6}" height="8"/></clipPath><g clip-path="url(#k{pi}{li})">{text(line, 12, y, "#5b2c12")}</g>')
            start += len(line)
        o.append(f'<g class="pg pg{pi}" style="animation-delay:{pi * cycle / len(PAGES) - cycle:.2f}s">{lines}</g>')
    o.append(f'<g class="next">{sprite(["rrrrr", ".rrr.", "..r.."], 212, 53)}</g>')
    return svg(w, h, " ".join(" ".join(p) for p in PAGES).capitalize(), css, "".join(o))


def inventory():
    w, h, pitch = 280, 98, 37
    icons = (ROOT / "scripts/skillicons.svg").read_text()  # from skillicons.dev, 7 per row, 300-unit grid
    x0, y0, k = (w - 7 * pitch + 3) // 2, 19, pitch / 300
    o = [panel(0, 0, w, h), text("INVENTORY", x0, 8, "#5b2c12")]
    for i in range(14):
        x, y = x0 + i % 7 * pitch, y0 + i // 7 * pitch
        o.append(rect(x - 1, y - 1, 34, 34, "#a85a22") + rect(x, y, 32, 32, "#e8b56c") + rect(x, y, 32, 1, "#c98a42"))
    icons = icons.strip().replace('width="385.5" height="104.25"', f'x="{x0}" y="{y0}" width="{2056 * k}" height="{556 * k}" shape-rendering="auto"', 1)
    o.append(f'<g transform="translate(0.2 0.2)">{icons}</g>')
    # selection cursor hops through the slots
    css = ".cur{animation:cx 14s steps(1) infinite}@keyframes cx{" + "".join(
        f"{i / 14 * 100:.2f}%{{transform:translate({i % 7 * pitch}px,{i // 7 * pitch}px)}}" for i in range(14)) + "}"
    o.append(f'<path class="cur" fill="#d8281e" fill-rule="evenodd" d="M{x0 - 2} {y0 - 2}h36v36h-36zm2 2v32h32v-32z"/>')
    label = ("Skills: Python, Django, Flask, TypeScript, React, Node.js, Java, Spring, Dart, Flutter, "
             "Android Studio, Docker, Git, Linux")
    return svg(w, h, label, css, "".join(o))


def check():
    import xml.dom.minidom as m
    day = lambda n: {"contributionCount": n}
    assert streak([day(1), day(0), day(2), day(3)]) == 2
    assert streak([day(2), day(3), day(0)]) == 2 and streak([day(0)]) == 0 and streak([]) == 0
    assert [season_of(dt.date(2026, n, 1)) for n in (12, 2, 3, 6, 9, 11)] == ["WINTER", "WINTER", "SPRING", "SUMMER", "FALL", "FALL"]
    assert all(len(r) == 5 for g in GLYPHS.values() for r in g.split()) and all(len(g.split()) == 7 for g in GLYPHS.values())
    for month in (1, 4, 7, 10):
        start = dt.date(2026, month, 1)
        weeks = [{"contributionDays": [{"date": (start + dt.timedelta(w * 7 + d)).isoformat(), "weekday": d,
                                        "contributionCount": (w + d) % 5, "contributionLevel": LEVELS[(w + d) % 5]}
                                       for d in range(7)]} for w in range(4)]
        m.parseString(farm({"totalContributions": 1234, "weeks": weeks}))
    m.parseString(dialogue()), m.parseString(inventory())
    print("ok")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        scenes = {"farm": farm(fetch()), "dialogue": dialogue(), "inventory": inventory()}
        (ROOT / "assets").mkdir(exist_ok=True)
        for name, content in scenes.items():
            (ROOT / f"assets/{name}.svg").write_text(content)
