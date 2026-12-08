#!/usr/bin/env python3
"""
Pixel-art cards for the github.com/xinrui-z profile README.

Everything is drawn pixel by pixel with a homemade 5x7 font, in black and
white plus one accent colour. Writes into ../assets/ :

  header.svg          night scene: moon, clouds, mountains, fireflies, the
                      name assembling itself, and xinrui saying the motto
  status.svg          character sheet: level, class (MBTI), perks, four numbers
  quests.svg          what I'm up to now, as a quest log
  chapters.svg        life so far as a world map, with YOU ARE HERE
  achievements.svg    papers, awards, patents as achievement toasts
  cart-free-llm.svg   pinned repos as game cartridges
  cart-blog.svg
  journey.svg         the last year of contributions as a platformer level;
                      a tiny xinrui hops across, collects coins, reaches a flag

It also rewrites the "secret room" (bookshelf, kitchen, awards) and the image
alt text in ../README.md.

The personal bits (Now, chapters, habits, books, kitchen) come from
the personal site's data.js, so editing the site updates this profile on the
next daily run. A copy of what was used is kept in ../data/site.json and
used if the site can't be reached.

Python standard library, plus Node to read data.js:
    python3 scripts/build.py
With GITHUB_TOKEN set it uses the GraphQL API for the calendar; without one
it reads the public contributions page instead.
"""

from __future__ import annotations

import html
import json
import math
import os
import random
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

# ---------------------------------------------------------------- edit me --

USER = os.environ.get("PROFILE_USER", "xinrui-z")
NAME = "XINRUI"
TAGLINE = "LLM TINKERER · OSS CONTRIBUTOR"
MOTTO = ["STAYING CURIOUS, STAYING GENUINE,", "AND STAYING TRUE TO MYSELF."]
ACCENT = "#39ff88"  # the one colour; try "#ff5fa2", "#ffd23f", "#5fb4ff"
CARTRIDGES = [
    {
        "file": "cart-free-llm.svg",
        "repo": "free-llm",
        "title": "FREE-LLM",
        "lines": ["FREE LLM APIS,", "TOOLS & GUIDES"],
        "icon": "robot",
    },
    {
        "file": "cart-blog.svg",
        "repo": "xinrui-z.github.io",
        "title": "XINRUI-Z.GITHUB.IO",
        "lines": ["MY LITTLE CORNER", "OF THE WEB"],
        "icon": "web",
        "meta": "BLOG · VISIT",
    },
]
PERSONALITY = {  # 16personalities: INTJ = "Architect", -A = Assertive
    "class": "ARCHITECT",
    "type": "INTJ-A",
    "traits": "STRATEGIC · INDEPENDENT · SELF-ASSURED",
}
SITE_URL = "https://xinrui-z.github.io"
SITE_DATA = "https://raw.githubusercontent.com/xinrui-z/xinrui-z.github.io/main/data.js"
# Not on the personal site, so they live here. Write normal case: the pixel
# font uppercases it, and the README alt text uses it as written.
ACHIEVEMENTS_SPAN = "2020–2024 · college years"
ACHIEVEMENTS = [  # (icon, value, title, note); title and note wrap to fit
    ("paper", "3", "papers", "as co-first or corresponding author"),
    ("medal", "Silver", "national award · 2022", "Chinese Collegiate Computing Competition"),
    ("trophy", "20+", "provincial awards", "gold & silver"),
    ("seal", "5", "patents &", "software copyrights"),
]

# ------------------------------------------------------------------ style --

BG, FG, MID, DIM, DARK, DEEP = "#0d0d0d", "#f2f2f2", "#a6a6a6", "#6b6b6b", "#2a2a2a", "#181818"
OUT = Path(__file__).resolve().parent.parent / "assets"
STRICT = bool(os.environ.get("CI"))  # in Actions: fail rather than commit fake data
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
UA = "pixel-profile-cards"
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()

# ------------------------------------------------------- 5x7 pixel font --
# Each line: <char> then 7 rows of 5 cells. Only uppercase; input is upper()'d.

FONT_SRC = r"""
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ##### ...#. ..#.. ...#. ....# #...# .###.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. ..#.. .#...
: ..... .##.. .##.. ..... .##.. .##.. .....
/ ..... ....# ...#. ..#.. .#... #.... .....
- ..... ..... ..... ##### ..... ..... .....
_ ..... ..... ..... ..... ..... ..... #####
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
' ..#.. ..#.. .#... ..... ..... ..... .....
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
@ .###. #...# #.### #.#.# #.### #.... .###.
# .#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.
% ##... ##..# ...#. ..#.. .#... #..## ...##
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
= ..... ..... ##### ..... ##### ..... .....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
· ..... ..... ..... .##.. .##.. ..... .....
★ ..#.. ..#.. ##### .###. .#.#. #...# .....
♥ ..... .#.#. ##### ##### .###. ..#.. .....
▶ .#... .##.. .###. .#### .###. .##.. .#...
▼ ..... ##### .###. .###. ..#.. ..... .....
"""

FONT: dict[str, list[str]] = {}
for _line in FONT_SRC.strip().splitlines():
    _parts = _line.split()
    FONT[_parts[0]] = _parts[1:]
FONT[" "] = ["....."] * 7
for _k, _v in FONT.items():
    if len(_v) != 7 or any(len(_r) != 5 for _r in _v):
        raise SystemExit(f"bad glyph {_k!r}")

ALIASES = {">": "▶", "*": "★"}
ADV = 6  # 5 px glyph + 1 px gap
PUNCT = str.maketrans({"’": "'", "‘": "'", "“": "'", "”": "'", '"': "'", "–": "-", "—": "-", "→": "-", "×": "X", "é": "E"})


def norm(ch: str) -> str:
    ch = ALIASES.get(ch, ch.upper())
    return ch if ch in FONT else "?"


def clean(t: str) -> str:
    """Site text -> what the pixel font can draw."""
    t = str(t).translate(PUNCT).replace("…", "...")
    return re.sub(r"\s+", " ", t).strip().upper()


def wrap(t: str, s: int, maxw: int, max_lines: int = 3) -> list[str]:
    lines, cur = [], ""
    for w in t.split():
        cand = f"{cur} {w}".strip()
        if not cur or text_width(cand, s) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[: max_lines - 1] + [" ".join(lines[max_lines - 1 :])]
    return [fit(line, s, maxw) for line in lines]


def text_width(t: str, s: int) -> int:
    return (len(t) * ADV - 1) * s if t else 0


def fit(t: str, s: int, maxw: int) -> str:
    if text_width(t, s) <= maxw:
        return t
    while t and text_width(t + "..", s) > maxw:
        t = t[:-1]
    return t.rstrip() + ".."


def glyph_path(ch: str, x: int, y: int, s: int) -> str:
    out = []
    for r, row in enumerate(FONT[norm(ch)]):
        c = 0
        while c < 5:
            if row[c] != "#":
                c += 1
                continue
            start = c
            while c < 5 and row[c] == "#":
                c += 1
            w = (c - start) * s
            out.append(f"M{x + start * s} {y + r * s}h{w}v{s}h-{w}z")
    return "".join(out)


def label(t: str, x: int, y: int, s: int, fill: str = FG, anchor: str = "start", extra: str = "") -> str:
    if anchor == "end":
        x -= text_width(t, s)
    elif anchor == "middle":
        x -= text_width(t, s) // 2
    d = "".join(glyph_path(ch, x + i * ADV * s, y, s) for i, ch in enumerate(t))
    return f'<path d="{d}" fill="{fill}"{extra}/>' if d else ""


# ------------------------------------------------------------- sprites --
# '#' black  '.' white  'a' accent  'm' mid grey  'k' dark grey  ' ' clear
# 'o' is the white outline that with_outline() adds.

BODY = [  # 16x21 full body
    "     ######  a a",
    "   #########aaa ",
    "  ###########a  ",
    " ############## ",
    " ############## ",
    "################",
    "####........####",
    "###..........###",
    "###..#....#..###",
    "###..#....#..###",
    "###.aa....aa.###",
    "####...##...####",
    "#####......#####",
    "  ###.####.###  ",
    "  ##..####..##  ",
    "  #.########.#  ",
    "   ##########   ",
    "  ############  ",
    "  ############  ",
    "    ..    ..    ",
    "    ##    ##    ",
]

MINI = [  # 8 wide chibi, the journey walker
    "  ####  ",
    " ####a# ",
    "########",
    "##....##",
    "#.#..#.#",
    "#a....a#",
    "##....##",
    " #.##.# ",
]
MINI_LEGS = ["  #  #  ", " #    # "]

COIN = [
    " aaaa ",
    "aa.aaa",
    "a.aaaa",
    "a.aaaa",
    "a.aaaa",
    "aaaaaa",
    " aaaa ",
]

FLAG = [
    [
        "aaaa    ",
        "aaaaaa  ",
        "aaaaaaaa",
        "aaaaaa  ",
        "aaaa    ",
        "aa      ",
    ],
    [
        "aaa     ",
        "aaaaaa  ",
        "aaaaaaa ",
        "aaaaaaaa",
        "aaaaa   ",
        "aa      ",
    ],
]

CLOUDS = [
    [
        "      ####        ",
        "   #########  ##  ",
        "  ############### ",
        " #################",
        "##################",
        " ################ ",
    ],
    [
        "   ####     ",
        " ########## ",
        "############",
        " ########## ",
    ],
]

ROBOT = [
    "     aa     ",
    "     ##     ",
    "  ########  ",
    " #        # ",
    " # ##  ## # ",
    " # ##  ## # ",
    " #        # ",
    " #  aaaa  # ",
    "  ########  ",
    "    ####    ",
    "  ########  ",
    "  #  ##  #  ",
]

WEB = [
    "############",
    "#a#a#a######",
    "############",
    "#          #",
    "# ######   #",
    "#          #",
    "# ######## #",
    "# ####     #",
    "#          #",
    "############",
]

ICONS = {
    "star": ["...#...", "..###..", "#######", ".#####.", "..###..", ".##.##.", "##...##"],
    "merge": ["##...##", "##...##", ".#...#.", ".#..#..", ".#.#...", ".##....", "##....."],
    "book": ["######.", "#....#.", "#.##.#.", "#....##", "#.##.##", "#....##", "#######"],
    "ally": ["..###..", "..###..", "..###..", ".......", ".#####.", "#######", "#######"],
}

# Quest-log icons, drawn light-on-dark: '#' white, 'a' accent. Picked by the
# first word of the Now label; anything unknown gets the scroll.
QUEST_ICONS = {
    "read": [
        " ###   ### ",
        "#   # #   #",
        "# ## # ## #",
        "#   # #   #",
        "# ## # ## #",
        "#   # #   #",
        "# ## # ## #",
        " ###a#a### ",
        "     a     ",
    ],
    "bak": [
        "  #######  ",
        " #       # ",
        "#  a a a  #",
        "#         #",
        " #       # ",
        " #       # ",
        " #       # ",
        " ######### ",
    ],
    "cook": [
        "   a  a    ",
        "    a  a   ",
        "  #######  ",
        "###     ###",
        "  #     #  ",
        "  #     #  ",
        "   #####   ",
    ],
    "rid": [
        "         ##  ",
        "  ###     #  ",
        "   #     #   ",
        "   #######   ",
        " ###  #  ### ",
        "#   ## ##   #",
        "# a #   # a #",
        "#   #   #   #",
        " ###     ### ",
    ],
    "think": [
        "  ######  ",
        " #      # ",
        "#  a  a  #",
        "#        #",
        " #      # ",
        "  ## ###  ",
        "    #     ",
        "  ##      ",
        " #        ",
    ],
    "scroll": [
        " ######## ",
        "#        #",
        " # aaaa # ",
        " #      # ",
        " # aaa  # ",
        " #      # ",
        "#        #",
        " ######## ",
    ],
}

# Achievement icons, dark on a white tile ('a' accent, 'm' grey).
TROPHY_ICONS = {
    "paper": [
        "#######   ",
        "#     ##  ",
        "# ### # # ",
        "#     ####",
        "# ###### #",
        "#        #",
        "# ###### #",
        "#        #",
        "# aaaa   #",
        "#        #",
        "##########",
    ],
    "medal": [
        " aa    aa ",
        "  aa  aa  ",
        "   aaaa   ",
        "    aa    ",
        "   ####   ",
        "  #mmmm#  ",
        " #mm##mm# ",
        " #m#mm#m# ",
        " #mm##mm# ",
        "  #mmmm#  ",
        "   ####   ",
    ],
    "trophy": [
        " ######### ",
        "## ##a## ##",
        "#  #aaa#  #",
        "## ##a## ##",
        "  #######  ",
        "   #####   ",
        "    ###    ",
        "     #     ",
        "    ###    ",
        "  #######  ",
    ],
    "seal": [
        "##########",
        "#        #",
        "# ###### #",
        "#        #",
        "# ####   #",
        "#     aa #",
        "#    aaaa#",
        "#     aa #",
        "######aa##",
        "     a  a ",
    ],
}

# World-map icons, dark on a white tile ('a' accent). Picked by the chapter's
# key on the site; anything unknown gets the flag.
MAP_ICONS = {
    "university": [
        "     ##     ",
        "   ######   ",
        " ########## ",
        "############",
        " ########## ",
        "  ######  # ",
        "  ######  # ",
        "   ####   # ",
        "         ## ",
    ],
    "founding": [
        "     ##     ",
        "    ####    ",
        "    #  #    ",
        "    ####    ",
        "    ####    ",
        "   ######   ",
        "  ## ## ##  ",
        "  #  ##  #  ",
        "     ##     ",
        "    a  a    ",
        "     aa     ",
    ],
    "pause": [
        "       a a  ",
        "     ##  a  ",
        "    #  #    ",
        "   #    #   ",
        "  #  ##  #  ",
        " #  #  #  # ",
        "#  #    #  #",
        "############",
    ],
    "now": [
        "  ########  ",
        "  #      #  ",
        "  # #  # #  ",
        "  #      #  ",
        "  #  ##  #  ",
        "  ########  ",
        " ########## ",
        "############",
    ],
    "flag": [
        "  #######   ",
        "  ########  ",
        "  #######   ",
        "  #         ",
        "  #         ",
        "  #         ",
        " ###        ",
    ],
}

PAL = {"#": BG, ".": FG, "o": FG, "a": ACCENT, "m": MID, "d": DIM, "k": DARK, "i": DEEP}


def pixmap(rows: list[str], x: float, y: float, s: int, palette: dict[str, str] | None = None) -> str:
    palette = PAL if palette is None else palette
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch, start = row[c], c
            while c < len(row) and row[c] == ch:
                c += 1
            color = palette.get(ch)
            if color:
                out.append(
                    f'<rect x="{x + start * s:g}" y="{y + r * s:g}" width="{(c - start) * s}" '
                    f'height="{s}" fill="{color}"/>'
                )
    return "".join(out)


def with_outline(rows: list[str], mark: str = "o") -> list[str]:
    w = max(len(r) for r in rows)
    grid = [[" "] * (w + 2)] + [[" "] + list(r.ljust(w)) + [" "] for r in rows] + [[" "] * (w + 2)]
    res = [row[:] for row in grid]
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v != " ":
                continue
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < len(grid) and 0 <= cc < len(row) and grid[rr][cc] != " ":
                    res[r][c] = mark
                    break
    return ["".join(row) for row in res]


def moon_rows(r: int = 8, halo: int = 3) -> list[str]:
    n = 2 * (r + halo)
    c = n / 2
    craters = {(4, 4), (5, 4), (4, 5), (5, 5), (10, 8), (11, 8), (10, 9), (11, 9), (11, 10), (6, 11), (7, 11), (12, 4)}
    rows = []
    for y in range(n):
        row = []
        for x in range(n):
            dist = math.hypot(x + 0.5 - c, y + 0.5 - c)
            if dist <= r:
                row.append("m" if (x - halo + 1, y - halo + 1) in craters else ".")
            elif r + 1 < dist <= r + halo and (x + y) % 2 == 0:
                row.append("k")
            else:
                row.append(" ")
        rows.append("".join(row))
    return rows


# ------------------------------------------------------------ svg bits --


def rect(x: float, y: float, w: float, h: float, fill: str, extra: str = "") -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{extra}/>'


def panel(x: int, y: int, w: int, h: int, t: int = 4, fill: str = BG, stroke: str | None = FG) -> str:
    """A box with notched pixel corners."""
    bg = (
        f'<path d="M{x + t} {y}h{w - 2 * t}v{t}h{t}v{h - 2 * t}h-{t}v{t}'
        f'h-{w - 2 * t}v-{t}h-{t}v-{h - 2 * t}h{t}z" fill="{fill}"/>'
    )
    return bg + (frame(x, y, w, h, t, stroke) if stroke else "")


def frame(x: int, y: int, w: int, h: int, t: int, color: str) -> str:
    d = (
        f"M{x + t} {y}h{w - 2 * t}v{t}h-{w - 2 * t}z"
        f"M{x + t} {y + h - t}h{w - 2 * t}v{t}h-{w - 2 * t}z"
        f"M{x} {y + t}h{t}v{h - 2 * t}h-{t}z"
        f"M{x + w - t} {y + t}h{t}v{h - 2 * t}h-{t}z"
    )
    return f'<path d="{d}" fill="{color}"/>'


def tab(t: str, x: int, y: int, s: int = 3) -> str:
    return panel(x, y, text_width(t, s) + 24, 7 * s + 16, 4, ACCENT, FG) + label(t, x + 12, y + 8, s, BG)


def card(w: int, h: int, title: str | None) -> list[str]:
    """Standard window: dark panel, inner hairline, accent title tab."""
    out = [panel(0, 14, w, h - 14), frame(14, 28, w - 28, h - 42, 2, DARK)]
    if title:
        out.append(tab(title, 36, 0))
    return out


def svg(w: int, h: int, body: str, css: str, title: str, defs: str = "") -> str:
    title = html.escape(title)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges" role="img" aria-label="{title}">'
        f"<title>{title}</title><style>{css}</style>{defs}{body}</svg>\n"
    )


def overlaps(x: int, y: int, w: int, h: int, zones) -> bool:
    return any(x < zx + zw and x + w > zx and y < zy + zh and y + h > zy for zx, zy, zw, zh in zones)


def character(x: int, y: int, s: int) -> str:
    """Full-body sprite; the head nods and the eyes blink."""
    spr = with_outline(BODY)
    head, torso = spr[:14], spr[14:]
    lid = (
        '<g class="lid">'
        + rect(x + 6 * s, y + 9 * s, s, 2 * s, FG)
        + rect(x + 11 * s, y + 9 * s, s, 2 * s, FG)
        + rect(x + 5 * s, y + 10 * s, 3 * s, s, BG)
        + rect(x + 10 * s, y + 10 * s, 3 * s, s, BG)
        + "</g>"
    )
    return pixmap(torso, x, y + 14 * s, s) + f'<g class="nod">{pixmap(head, x, y, s)}{lid}</g>'


def char_css(s: int) -> str:
    return (
        ".nod{animation:nod 2.6s steps(1,end) infinite}"
        f"@keyframes nod{{50%{{transform:translateY({s}px)}}}}"
        ".lid{opacity:0;animation:lid 4.2s steps(1,end) infinite}"
        "@keyframes lid{0%{opacity:0}93%{opacity:1}97%{opacity:0}100%{opacity:0}}"
    )


# Animations only ever hide things *before* they start (or flash extras on
# top), so a viewer that ignores CSS animation still shows the full picture.
COMMON_CSS = (
    ".p{animation:pop .01s steps(1,end) both}"
    "@keyframes pop{from{opacity:0}to{opacity:1}}"
    "@keyframes bl{50%{opacity:0}}"
    ".bl{animation:bl 1s steps(1,end) infinite}"
    ".tw{animation:tw 2.4s steps(1,end) infinite}"
    "@keyframes tw{50%{opacity:.15}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def drifting_clouds(specs, width: int, color: str) -> tuple[str, str]:
    """specs: (cloud index, y, scale, seconds, start fraction). Returns (svg, css)."""
    body, css = [], []
    for k, (ci, y, s, dur, frac) in enumerate(specs):
        shape = CLOUDS[ci]
        cw = len(shape[0]) * s
        body.append(f'<g class="cl{k}">{pixmap(shape, 0, y, s, {"#": color})}</g>')
        css.append(
            f".cl{k}{{animation:cl{k} {dur}s linear infinite;animation-delay:-{dur * frac:.1f}s;"
            f"transform:translateX({int(width - (width + cw) * frac)}px)}}"
            f"@keyframes cl{k}{{from{{transform:translateX({width}px)}}to{{transform:translateX(-{cw}px)}}}}"
        )
    return "".join(body), "".join(css)


# ---------------------------------------------------------------- data --

GQL = (
    "query($login:String!){user(login:$login){contributionsCollection{contributionCalendar"
    "{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
)


def _open(url: str, data: bytes | None = None, headers: dict | None = None):
    h = {"User-Agent": UA}
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30)


def api(path: str, payload: dict | None = None):
    url = path if path.startswith("http") else "https://api.github.com" + path
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    with _open(url, data, headers) as resp:
        return json.load(resp)


def safe(fn, default, what: str, strict: bool = False):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001
        if strict:
            raise
        print(f"[warn] {what}: {e}", file=sys.stderr)
        return default


def list_repos() -> list[dict]:
    out: list[dict] = []
    for page in range(1, 6):
        batch = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        out += batch
        if len(batch) < 100:
            break
    return out


def merged_prs() -> int:
    """How many of your PRs to other people's repos have been merged."""
    q = urllib.parse.quote(f"author:{USER} type:pr is:merged -user:{USER}")
    return api(f"/search/issues?q={q}&per_page=1").get("total_count", 0)


def graphql_calendar():
    if not TOKEN:
        raise RuntimeError("no GITHUB_TOKEN set")
    res = api("https://api.github.com/graphql", {"query": GQL, "variables": {"login": USER}})
    if res.get("errors"):
        raise RuntimeError(res["errors"][0].get("message", "graphql error"))
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for w in cal["weeks"]:
        days = w["contributionDays"]
        if days:
            weeks.append((days[0]["date"], days[-1]["date"], sum(x["contributionCount"] for x in days)))
    return cal["totalContributions"], weeks


def scraped_calendar():
    """Fallback without a token: the public calendar HTML that the profile page loads."""
    with _open(f"https://github.com/users/{USER}/contributions") as resp:
        page = resp.read().decode("utf-8", "replace")
    ids: dict[str, str] = {}
    for tag in re.findall(r'<td\b[^>]*\bdata-date="[^"]+"[^>]*>', page):
        dt = re.search(r'data-date="([^"]+)"', tag)
        cid = re.search(r'\bid="([^"]+)"', tag)
        if dt and cid:
            ids[cid.group(1)] = dt.group(1)
    per_day: dict[str, int] = {d: 0 for d in ids.values()}
    for fid, txt in re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if fid in ids:
            m = re.match(r"\s*([\d,]+) contribution", txt)
            per_day[ids[fid]] = int(m.group(1).replace(",", "")) if m else 0
    if not per_day:
        raise RuntimeError("could not parse the contributions page")
    weeks: list[list] = []
    for iso in sorted(per_day):
        day = date.fromisoformat(iso)
        if not weeks or day.isoweekday() == 7:  # GitHub weeks start on Sunday
            weeks.append([iso, iso, 0])
        weeks[-1][1] = iso
        weeks[-1][2] += per_day[iso]
    m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    total = int(m.group(1).replace(",", "")) if m else sum(per_day.values())
    return total, [tuple(w) for w in weeks]


def preview_calendar():
    rnd = random.Random(7)
    end = date.today()
    weeks = []
    for i in range(53):
        start = end - timedelta(days=(52 - i) * 7 + 6)
        weeks.append((start.isoformat(), (start + timedelta(days=6)).isoformat(), max(0, int(rnd.gauss(27, 15)))))
    return sum(w[2] for w in weeks), weeks


def calendar():
    for fn in (graphql_calendar, scraped_calendar):
        try:
            total, weeks = fn()
            print(f"calendar: {fn.__name__} -> {total} contributions, {len(weeks)} weeks")
            return total, weeks, True
        except Exception as e:  # noqa: BLE001
            print(f"[warn] {fn.__name__}: {e}", file=sys.stderr)
    if STRICT:
        raise SystemExit("no contribution data; refusing to commit fake numbers")
    print("[warn] using PREVIEW data", file=sys.stderr)
    total, weeks = preview_calendar()
    return total, weeks, False


# Runs the site's data.js in a bare V8 context and prints the parts we use.
NODE_DUMP = r"""
const vm = require("vm"), fs = require("fs");
const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(0, "utf8"), ctx, { timeout: 2000 });
const S = ctx.window.SITE || {}, L = ctx.window.LIFE || {};
const pick = (o, ks) => Object.fromEntries(ks.filter(k => o && o[k] !== undefined).map(k => [k, o[k]]));
process.stdout.write(JSON.stringify({
  updated: S.updated || "",
  now: S.now || [],
  reading: (S.reading || []).map(b => pick(b, ["title", "original", "author", "note"])),
  kitchen: S.kitchen || {},
  chapters: (L.limbs || []).map(l => pick(l, ["key", "name", "start", "end", "span"])),
  habits: (L.vines || []).map(v => v.title || v.label).filter(Boolean),
  records: (L.marks || []).map(m => pick(m, ["vine", "date", "title"])),
  awards: L.awards || [],
}, null, 1));
"""


def site_data() -> dict:
    """The personal site's data.js, with a committed copy as the fallback."""
    cache = OUT.parent / "data" / "site.json"
    try:
        with _open(SITE_DATA) as resp:
            js = resp.read().decode("utf-8")
        out = subprocess.run(
            ["node", "-e", NODE_DUMP], input=js, capture_output=True, text=True, timeout=30, check=True
        ).stdout
        data = json.loads(out)
        if not data.get("now") or not data.get("chapters"):
            raise RuntimeError("data.js parsed, but has no Now box or chapters")
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"site: {len(data['now'])} now, {len(data['chapters'])} chapters, {len(data['records'])} records")
        return data
    except Exception as e:  # noqa: BLE001
        print(f"[warn] site data: {e}", file=sys.stderr)
        if cache.exists():
            print("site: using data/site.json")
            return json.loads(cache.read_text(encoding="utf-8"))
        if STRICT:
            raise
        return {"now": [], "chapters": [], "records": [], "habits": [], "reading": [], "kitchen": {}, "awards": []}


def fetch() -> dict:
    user = safe(lambda: api(f"/users/{USER}"), {}, "profile", STRICT)
    repos = safe(list_repos, [], "repos", STRICT)
    prs = safe(merged_prs, 0, "merged PRs", STRICT)
    total, weeks, real = calendar()
    return {
        "site": site_data(),
        "since": int(str(user.get("created_at") or "2021")[:4]),
        "followers": user.get("followers", 0),
        "public_repos": user.get("public_repos", len(repos)),
        "stars": sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork")),
        "repos": {r["name"].lower(): r for r in repos},
        "prs": prs,
        "total": total,
        "weeks": weeks,
        "real": real,
    }


# -------------------------------------------------------------- header --


def ridge(seed: int, n: int, lo: int, hi: int) -> list[int]:
    rnd = random.Random(seed)
    p = [rnd.random() * 6.283 for _ in range(3)]
    vals = [0.55 * math.sin(i * 0.21 + p[0]) + 0.3 * math.sin(i * 0.47 + p[1]) + 0.15 * math.sin(i * 1.3 + p[2]) for i in range(n)]
    mn, mx = min(vals), max(vals)
    return [int(round((lo + (v - mn) / (mx - mn) * (hi - lo)) / 4)) * 4 for v in vals]


def build_header(d: dict) -> str:
    W, H, G = 880, 320, 284  # G = ground line
    rnd = random.Random(42)
    nx, ny, ns = 212, 46, 10
    tag = fit(TAGLINE, 3, W - nx - 40)
    sub = fit(f"PLAYING SINCE {d['since']} · {d['total']} EXP IN THE LAST YEAR", 2, W - nx - 40)
    ty = ny + 7 * ns + 20
    sy = ty + 21 + 14
    s = 4
    kx, ky = 60, G - 22 * s  # character
    mx, my, ms = 726, 22, 4  # moon
    moon = moon_rows()
    mw = len(moon) * ms
    css = [COMMON_CSS, char_css(s)]

    defs = (
        '<defs><clipPath id="in"><rect x="4" y="4" width="872" height="312"/></clipPath>'
        f'<pattern id="d1" width="4" height="4" patternUnits="userSpaceOnUse">{rect(0, 0, 2, 2, DEEP)}</pattern>'
        f'<pattern id="d2" width="4" height="4" patternUnits="userSpaceOnUse">'
        f"{rect(0, 0, 2, 2, DEEP)}{rect(2, 2, 2, 2, DEEP)}</pattern></defs>"
    )
    scene = [rect(0, 0, W, H, BG)]
    # sky gets a little lighter towards the horizon (dithered bands)
    scene.append(rect(4, 192, W - 8, 24, "url(#d1)"))
    scene.append(rect(4, 216, W - 8, G - 216, "url(#d2)"))

    # stars
    zones = [
        (mx - 8, my - 8, mw + 16, mw + 16),
        (nx - 14, ny - 14, len(NAME) * ADV * ns + 5 * ns + 28, 7 * ns + 28 + ns // 2),
        (nx - 40, ty - 12, text_width(tag, 3) + 80, 21 + 24),
        (nx - 40, sy - 12, text_width(sub, 2) + 80, 14 + 24),
        (kx - 16, ky - 16, 18 * s + 32, G - ky + 16),
    ]
    stars = []
    for _ in range(60):
        for _t in range(40):
            r = rnd.random()
            sz = 9 if r < 0.22 else (4 if r < 0.65 else 2)
            x, y = rnd.randrange(12, W - 12 - sz), rnd.randrange(12, 176 - sz)
            if not overlaps(x, y, sz, sz, zones):
                break
        else:
            continue
        st = f'style="animation-delay:-{rnd.random() * 2.4:.2f}s;animation-duration:{1.8 + rnd.random() * 1.6:.1f}s"'
        fill = MID if sz > 2 else DIM
        if sz == 9:
            stars.append(f'<path class="tw" {st} fill="{FG}" d="M{x + 3} {y}h3v9h-3zM{x} {y + 3}h9v3h-9z"/>')
        else:
            stars.append(rect(x, y, sz, sz, fill, f' class="tw" {st}'))
    scene += stars

    # shooting star (hidden between passes)
    sx0, sy0 = 560, 18
    scene.append(
        '<g class="shoot">'
        + rect(sx0, sy0, 4, 4, FG)
        + rect(sx0 - 8, sy0 - 4, 4, 4, ACCENT)
        + rect(sx0 - 16, sy0 - 8, 4, 4, ACCENT, ' opacity=".6"')
        + rect(sx0 - 24, sy0 - 12, 4, 4, ACCENT, ' opacity=".3"')
        + "</g>"
    )
    css.append(
        ".shoot{opacity:0;animation:shoot 9s linear 2s infinite}"
        "@keyframes shoot{0%{opacity:1;transform:translate(0,0)}7%{opacity:1;transform:translate(120px,60px)}"
        "7.1%{opacity:0}100%{opacity:0}}"
    )

    # clouds
    cl_svg, cl_css = drifting_clouds(
        [(0, 40, 4, 90, 0.15), (1, 112, 4, 70, 0.55), (0, 150, 3, 120, 0.8), (1, 20, 3, 100, 0.4)], W, "#202020"
    )
    scene.append(cl_svg)
    css.append(cl_css)

    # moon (after the clouds, so they pass behind it)
    scene.append(pixmap(moon, mx, my, ms))

    # mountains, far then near
    cols = (W - 8) // 8
    for i, h in enumerate(ridge(3, cols, 36, 88)):
        x, top = 4 + i * 8, G - h
        scene.append(rect(x, top, 8, h, DARK))
        if h >= 76:
            scene.append(rect(x, top, 8, 4, MID))
        elif h >= 68:
            scene.append(rect(x + 2, top, 4, 4, DIM))
    for i, h in enumerate(ridge(11, cols, 8, 32)):
        scene.append(rect(4 + i * 8, G - h, 8, h, DEEP))

    # ground: grass line, tufts, flowers
    scene.append(rect(4, G, W - 8, H - 4 - G, BG))
    scene.append(rect(4, G, W - 8, 4, DIM))
    for _ in range(40):
        x = rnd.randrange(8, W - 12, 2)
        scene.append(rect(x, G - 4, 2, 4, MID if rnd.random() < 0.5 else DIM))
    placed = 0
    while placed < 9:
        x = rnd.randrange(12, W - 20, 2)
        if kx - 12 < x < kx + 18 * s + 8:
            continue
        scene.append(rect(x + 1, G - 6, 2, 6, DIM))
        scene.append(rect(x, G - 10, 4, 4, ACCENT))
        placed += 1
    for _ in range(30):
        scene.append(rect(rnd.randrange(8, W - 12, 4), rnd.randrange(G + 10, H - 10, 4), 2, 2, DARK))

    # the character
    scene.append(character(kx, ky, s))

    # fireflies
    for _ in range(9):
        x, y = rnd.randrange(620, W - 30, 2), rnd.randrange(196, 262, 2)
        st = f'style="animation-duration:{2.6 + rnd.random() * 2.4:.1f}s;animation-delay:-{rnd.random() * 4:.1f}s"'
        scene.append(rect(x, y, 4, 4, ACCENT, f' class="ff" {st}'))
    css.append(
        ".ff{animation:ff 3s steps(1,end) infinite}"
        "@keyframes ff{0%{transform:translate(0,0);opacity:1}25%{transform:translate(4px,-6px);opacity:.35}"
        "50%{transform:translate(0,-12px);opacity:1}75%{transform:translate(-4px,-6px);opacity:.2}}"
    )

    # the name assembles pixel by pixel; each pixel has an accent shadow
    # (all shadows are drawn before all whites so no shadow covers a white pixel)
    off = ns // 2
    shadow_px, white_px = [], []
    for i, ch in enumerate(NAME):
        gx = nx + i * ADV * ns
        for r, row in enumerate(FONT[norm(ch)]):
            for c, v in enumerate(row):
                if v == "#":
                    delay = f' class="p" style="animation-delay:{0.2 + (i * ADV + c) * 0.018 + rnd.random() * 0.35:.2f}s"'
                    px, py = gx + c * ns, ny + r * ns
                    shadow_px.append(rect(px + off, py + off, ns, ns, ACCENT, delay))
                    white_px.append(rect(px, py, ns, ns, FG, delay))
    shadows, whites = "".join(shadow_px), "".join(white_px)
    cursor = rect(nx + len(NAME) * ADV * ns, ny + 6 * ns, 5 * ns, ns, FG, ' class="bl"')

    # speech bubble: the character says the motto. White with black text, so it
    # reads as a different surface from the night scene behind it.
    bs = 2
    lines = [fit(line, bs, 520) for line in MOTTO[:2]]
    lgap = 7 * bs + 10
    bw = max(text_width(line, bs) for line in lines) + 44
    bh = lgap * len(lines) - 10 + 28
    bx, by = kx + 18 * s + 20, 202
    bubble = [
        panel(bx, by, bw, bh, 4, FG, None),
        rect(bx - 4, by + 22, 4, 12, FG),  # tail, pointing at the character
        rect(bx - 8, by + 26, 4, 6, FG),
        rect(bx - 12, by + 28, 4, 2, FG),
    ]
    chars, t = [], 1.6  # start once the name has assembled
    for li, line in enumerate(lines):
        for ci, ch in enumerate(line):
            t += 0.045
            if ch != " ":
                dpath = glyph_path(ch, bx + 22 + ci * ADV * bs, by + 14 + li * lgap, bs)
                chars.append(f'<path class="p" style="animation-delay:{t:.2f}s" d="{dpath}"/>')
            if ch in ",.!?":
                t += 0.25
    bubble.append(f'<g fill="{BG}">{"".join(chars)}</g>')
    bubble.append(
        label("▼", bx + bw - 20, by + bh - 18, 2, ACCENT, extra=f' class="more" style="animation-delay:{t:.2f}s"')
    )
    css.append(".more{animation:pop .01s steps(1,end) both,bl 1s steps(1,end) infinite}")

    text = [
        shadows,
        whites,
        cursor,
        label(tag, nx, ty, 3, FG),
        label(sub, nx, sy, 2, MID),
        "".join(bubble),
    ]
    body = f'<g clip-path="url(#in)">{"".join(scene)}</g>{"".join(text)}{frame(0, 0, W, H, 4, FG)}'
    return svg(W, H, body, "".join(css), f"{NAME} · {TAGLINE} · {' '.join(MOTTO)}", defs)


# -------------------------------------------------------------- status --


def level_of(exp: int) -> tuple[int, int, int]:
    lv = math.isqrt(max(exp, 0) // 10)
    return lv, lv * lv * 10, (lv + 1) * (lv + 1) * 10


def chip(x: int, y: int, w: int, icon: str, value: str, name: str) -> str:
    return (
        panel(x, y, w, 64, 4, DEEP, DARK)
        + pixmap(ICONS[icon], x + 16, y + 11, 3, {"#": MID})
        + label(fit(value, 4, w - 60), x + 48, y + 8, 4, FG)
        + label(fit(name, 2, w - 20), x + 16, y + 42, 2, MID)
    )


def build_status(d: dict) -> str:
    """Character sheet. Top: level + EXP | class, traits, perks. Bottom: four numbers."""
    W, H = 880, 270
    lv, lo, hi = level_of(d["total"])
    body = card(W, H, "STATUS")

    # level + EXP
    lx = 44
    body.append(label("LV", lx, 73, 3, MID))
    body.append(label(str(lv), lx + 44, 52, 6, ACCENT))
    frac = (d["total"] - lo) / (hi - lo) if hi > lo else 0
    filled = max(0, min(14, round(frac * 14)))
    by = 108
    body += [rect(lx + k * 10, by, 8, 14, DARK) for k in range(14)]
    body += [
        rect(lx + k * 10, by, 8, 14, ACCENT, f' class="p" style="animation-delay:{0.4 + k * 0.07:.2f}s"')
        for k in range(filled)
    ]
    body.append(label(f"{d['total']}/{hi} EXP", lx, by + 24, 2, MID))

    sep = 220
    body += [rect(sep, yy, 2, 6, DARK) for yy in range(52, 150, 12)]

    # class / traits / perks
    kx = sep + 24
    vx = kx + 7 * ADV * 2
    vw = W - 44 - vx
    body.append(label("CLASS", kx, 60, 2, MID))
    cls = PERSONALITY["class"]
    body.append(label(cls, vx, 56, 3, FG))
    tx = vx + text_width(cls, 3) + 16
    tw = text_width(PERSONALITY["type"], 2) + 20
    body.append(panel(tx, 52, tw, 28, 4, ACCENT, None))
    body.append(label(PERSONALITY["type"], tx + 10, 59, 2, BG))
    body.append(label("TRAITS", kx, 96, 2, MID))
    body.append(label(fit(clean(PERSONALITY["traits"]), 2, vw), vx, 96, 2, FG))
    perks = " · ".join(clean(h) for h in d["site"].get("habits", []))
    if perks:
        body.append(label("PERKS", kx, 128, 2, MID))
        body.append(label(fit(perks, 2, vw), vx, 128, 2, FG))

    body += [rect(xx, 162, 6, 2, DARK) for xx in range(lx, W - 44, 12)]

    # four numbers
    stats = [
        ("star", str(d["stars"]), "STARS"),
        ("merge", str(d["prs"]), "MERGED PRS"),
        ("book", str(d["public_repos"]), "REPOS"),
        ("ally", str(d["followers"]), "FOLLOWERS"),
    ]
    gap = 12
    cw = (W - 2 * lx - gap * (len(stats) - 1)) // len(stats)
    for k, (icon, value, name) in enumerate(stats):
        body.append(chip(lx + k * (cw + gap), 176, cw, icon, value, name))

    return svg(W, H, "".join(body), COMMON_CSS, status_alt(d))


def status_alt(d: dict) -> str:
    lv = level_of(d["total"])[0]
    perks = ", ".join(d["site"].get("habits", []))
    return (
        f"Status: LV {lv} · {d['total']} EXP · class {PERSONALITY['class'].title()} ({PERSONALITY['type']}) · "
        f"{PERSONALITY['traits'].title()}" + (f" · perks: {perks}" if perks else "") + " · "
        f"{d['stars']} stars · {d['prs']} merged PRs · {d['public_repos']} repos · {d['followers']} followers"
    )


# --------------------------------------------------------------- quests --

KM = re.compile(r"(\d+(?:\.\d+)?)\s*km", re.I)


def ride_progress(site: dict, text: str):
    """(best, goal) for a riding quest whose text names a km goal, else None."""
    goal = KM.search(text)
    best = []
    for r in site.get("records", []):
        m = KM.search(r.get("title", ""))
        if r.get("vine") == "cycling" and m:
            best.append(float(m.group(1)))
    if not goal or not best:
        return None
    return max(best), float(goal.group(1))


def quest_icon(verb: str) -> list[str]:
    v = verb.lower()
    return next((rows for k, rows in QUEST_ICONS.items() if v.startswith(k)), QUEST_ICONS["scroll"])


def build_quests(d: dict) -> str:
    site = d["site"]
    W = 880
    ix, lx, tx = 48, 104, 268  # icon, verb, text columns
    tw = W - 44 - tx
    rows, y = [], 84
    for verb, text in site.get("now", [])[:5]:
        lines = wrap(clean(text), 2, tw, 2)
        prog = ride_progress(site, text) if verb.lower().startswith("rid") else None
        bottom = 4 + len(lines) * 22 + 12 if prog else 4 + (len(lines) - 1) * 22 + 14
        bottom = max(bottom, 21)  # the verb label is 21px tall
        rows.append((y, verb, lines, prog))
        last_bottom = y + bottom
        y += bottom + 15 + 28
    H = max(last_bottom + 30, 140) if rows else 140

    body = card(W, H, "NOW")
    if site.get("updated"):
        body.append(label(f"UPDATED {clean(site['updated'])}", W - 44, 46, 2, DIM, anchor="end"))
    for k, (y, verb, lines, prog) in enumerate(rows):
        if k:
            body += [rect(xx, y - 16, 6, 2, DARK) for xx in range(ix, W - 44, 12)]
        body.append(pixmap(quest_icon(verb), ix, y - 2, 3, {"#": FG, "a": ACCENT}))
        body.append(label(fit(clean(verb), 3, tx - lx - 12), lx, y, 3, FG))
        for i, line in enumerate(lines):
            body.append(label(line, tx, y + 4 + i * 22, 2, MID))
        if prog:
            best, goal = prog
            py = y + 4 + len(lines) * 22
            n = 20
            done = max(0, min(n, round(best / goal * n)))
            body += [rect(tx + i * 10, py, 8, 12, DARK) for i in range(n)]
            body += [
                rect(tx + i * 10, py, 8, 12, ACCENT, f' class="p" style="animation-delay:{0.4 + i * 0.05:.2f}s"')
                for i in range(done)
            ]
            body.append(label(f"BEST {best:g} / {goal:g} KM", tx + n * 10 + 12, py, 2, FG))
    if not rows:
        body.append(label("NOTHING ON THE LOG RIGHT NOW", ix, 64, 2, MID))
    return svg(W, H, "".join(body), COMMON_CSS, quests_alt(d))


def quests_alt(d: dict) -> str:
    items = "; ".join(f"{v}: {t}" for v, t in d["site"].get("now", []))
    return f"Now — {items}" if items else "Now"


# ------------------------------------------------------------- chapters --


def build_chapters(d: dict) -> str:
    chapters = d["site"].get("chapters", [])[-5:]
    n = max(1, len(chapters))
    W = 880
    seg_w = (W - 88) // max(1, len(chapters))
    name_lines = max((len(wrap(clean(c.get("name", "")), 2, seg_w - 16, 2)) for c in chapters), default=1)
    H = 96 + 64 + 18 + name_lines * 20 + 4 + 14 + 30  # tile top + tile + gap + name + date + padding
    body = card(W, H, "CHAPTERS")
    css = [COMMON_CSS]
    seg = (W - 88) // n
    ts, tile, ty = 4, 64, 96  # icon pixel size, tile size, tile top
    cy = ty + tile // 2
    centers = [44 + seg * i + seg // 2 for i in range(n)]
    cur = next((i for i, c in enumerate(chapters) if c.get("end") == "now"), n - 1)

    # the path: solid where it has been walked, dim ahead
    for i in range(n - 1):
        a, b = centers[i] + tile // 2 + 8, centers[i + 1] - tile // 2 - 8
        color = FG if i < cur else DIM
        body += [rect(x, cy - 2, 6, 4, color) for x in range(a, b - 4, 12)]

    for i, c in enumerate(chapters):
        x = centers[i] - tile // 2
        now = i == cur
        body.append(panel(x + 4, ty + 4, tile, tile, 4, DARK, None))  # drop shadow
        body.append(panel(x, ty, tile, tile, 4, FG, ACCENT if now else None))
        icon = MAP_ICONS.get(c.get("key", ""), MAP_ICONS["flag"])
        iw, ih = len(icon[0]) * ts, len(icon) * ts
        body.append(pixmap(icon, x + (tile - iw) // 2, ty + (tile - ih) // 2, ts))
        if i < cur:  # cleared: a check badge on the tile's top-right corner
            body.append(panel(x + tile - 14, ty - 12, 26, 26, 4, BG, ACCENT))
            body.append(pixmap(["    a", "   a ", "a a  ", " a   "], x + tile - 9, ty - 5, 3, {"a": ACCENT}))
        name = wrap(clean(c.get("name", "")), 2, seg - 16, 2)
        ly = ty + tile + 18
        for k, line in enumerate(name):
            body.append(label(line, centers[i], ly + k * 20, 2, FG, anchor="middle"))
        span = fit(clean(c.get("span", "")), 2, seg - 16)
        body.append(label(span, centers[i], ly + len(name) * 20 + 4, 2, ACCENT if now else MID, anchor="middle"))

    if chapters:
        # YOU ARE HERE + the walker hopping beside the current tile
        mx = centers[cur]
        body.append(label("YOU ARE HERE", mx, 52, 2, ACCENT, anchor="middle", extra=' class="bl"'))
        body.append(label("▼", mx, 70, 2, ACCENT, anchor="middle", extra=' class="bl"'))
        spr = with_outline(MINI + [MINI_LEGS[0]])
        sp = 3
        wx = mx + tile // 2 + 6
        wy = ty + tile - len(spr) * sp
        body.append(f'<g class="hop">{pixmap(spr, wx, wy, sp, {"#": BG, ".": FG, "o": FG, "a": ACCENT})}</g>')
        css.append(".hop{animation:hop 1.2s steps(1,end) infinite}@keyframes hop{50%{transform:translateY(-6px)}}")
    else:
        body.append(label("NO CHAPTERS YET", 44, 96, 2, MID))
    return svg(W, H, "".join(body), "".join(css), chapters_alt(d))


def chapters_alt(d: dict) -> str:
    parts = [f"{c.get('span', '')}: {c.get('name', '')}" for c in d["site"].get("chapters", [])]
    return ("Chapters — " + " → ".join(parts) + " (you are here)") if parts else "Chapters"


# --------------------------------------------------------- achievements --


def build_achievements() -> str:
    """Achievement toasts in a 2x2 grid: icon tile, big value, title, note."""
    W = 880
    cols, gap, top = 2, 16, 76
    tw_ = (W - 88 - gap * (cols - 1)) // cols  # toast width
    tile, ts = 64, 4
    tx_off = 14 + tile + 18  # text column inside a toast
    text_w = tw_ - tx_off - 14

    toasts = []
    for icon, value, title, note in ACHIEVEMENTS:
        lines = [(l, FG) for l in wrap(clean(title), 2, text_w, 2)]
        lines += [(l, MID) for l in wrap(clean(note), 2, text_w, 4 - len(lines))] if note else []
        toasts.append((icon, clean(value), lines[:4]))
    rows = (len(toasts) + cols - 1) // cols
    def block(lines):  # height of value + text lines
        return 28 + 14 + (len(lines) - 1) * 20 + 14

    th = max(tile + 28, max((block(t[2]) for t in toasts), default=0) + 32)
    H = top + rows * th + (rows - 1) * gap + 30

    body = card(W, H, "ACHIEVEMENTS")
    body.append(label(clean(ACHIEVEMENTS_SPAN), W - 44, 46, 2, DIM, anchor="end"))
    for k, (icon, value, lines) in enumerate(toasts):
        x = 44 + (k % cols) * (tw_ + gap)
        y = top + (k // cols) * (th + gap)
        parts = [panel(x, y, tw_, th, 4, DEEP, DARK)]
        # icon on a white tile, vertically centred
        iy = y + (th - tile) // 2
        rows_ = TROPHY_ICONS.get(icon, MAP_ICONS["flag"])
        iw, ih = len(rows_[0]) * ts, len(rows_) * ts
        parts.append(panel(x + 14, iy, tile, tile, 4, FG, None))
        parts.append(pixmap(rows_, x + 14 + (tile - iw) // 2, iy + (tile - ih) // 2, ts, {"#": BG, "a": ACCENT, "m": DIM}))
        tx = x + tx_off
        top_y = y + (th - block(lines)) // 2
        parts.append(label(fit(value, 4, text_w), tx, top_y, 4, ACCENT))
        for n, (line, color) in enumerate(lines):
            parts.append(label(line, tx, top_y + 28 + 14 + n * 20, 2, color))
        body.append(f'<g class="p" style="animation-delay:{0.3 + k * 0.25:.2f}s">{"".join(parts)}</g>')
    return svg(W, H, "".join(body), COMMON_CSS, achievements_alt())


def achievements_alt() -> str:
    items = "; ".join(" ".join(x for x in (v, t, n) if x).replace(" · ", ", ") for _, v, t, n in ACHIEVEMENTS)
    return f"Achievements ({ACHIEVEMENTS_SPAN.replace(' · ', ', ')}): {items}"


# ----------------------------------------------------------- cartridges --


def cart_path(x: int, y: int, w: int, h: int, c: int, notch: int, st: int) -> str:
    p = [(x + c, y), (x + w - notch, y)]
    cx, cy = x + w - notch, y
    while cx < x + w:
        cy += st
        p.append((cx, cy))
        cx += st
        p.append((cx, cy))
    p += [
        (x + w, y + h - c), (x + w - c, y + h - c), (x + w - c, y + h), (x + c, y + h),
        (x + c, y + h - c), (x, y + h - c), (x, y + c), (x + c, y + c),
    ]
    return "M" + "L".join(f"{a} {b}" for a, b in p) + "Z"


def build_cart(c: dict, d: dict) -> str:
    W, H = 430, 250
    repo = d["repos"].get(c["repo"].lower(), {})
    stars = repo.get("stargazers_count", 0)
    lang = (repo.get("language") or "").upper()

    body = [
        f'<path d="{cart_path(0, 0, W, H, 4, 36, 6)}" fill="{FG}"/>',
        f'<path d="{cart_path(4, 4, W - 8, H - 8, 4, 36, 6)}" fill="#1c1c1c"/>',
    ]
    body += [rect(40, 16 + k * 8, W - 130, 3, "#2e2e2e") for k in range(3)]

    # label
    lx, ly, lw, lh = 26, 48, W - 52, 150
    body.append(panel(lx, ly, lw, lh, 4, FG, None))
    body.append(rect(lx + 4, ly, lw - 8, 4, ACCENT))
    body.append(rect(lx, ly + 4, lw, 32, ACCENT))
    body.append(label(fit(c["title"], 3, lw - 24), lx + 12, ly + 9, 3, BG))

    ix, iy, isz = lx + 16, ly + 54, 4
    if c["icon"] == "robot":
        body.append(pixmap(ROBOT, ix, iy, isz))
        body.append(rect(ix + 5 * isz, iy, 2 * isz, isz, FG, ' class="bl"'))
    else:
        body.append(pixmap(WEB, ix, iy, isz))
        body.append(rect(ix + 7 * isz, iy + 7 * isz, isz, isz, ACCENT, ' class="bl"'))

    tx = lx + 82
    for i, line in enumerate(c["lines"][:2]):
        body.append(label(fit(line, 2, lw - 96), tx, ly + 56 + i * 24, 2, BG))
    my = ly + lh - 32
    if c.get("meta"):
        body.append(label(c["meta"], tx, my, 2, DIM))
    else:
        x = tx
        if stars:
            body.append(label("★", x, my, 2, ACCENT))
            body.append(label(str(stars), x + 16, my, 2, BG))
            x += 16 + text_width(str(stars), 2) + 12
        if lang:
            body.append(label(fit(("· " if stars else "") + lang, 2, lx + lw - 40 - x), x, my, 2, DIM))
    body.append(label("▶", lx + lw - 28, my, 2, ACCENT, extra=' class="bl"'))

    # contacts at the bottom edge
    body.append(rect(64, H - 38, W - 128, 26, "#111111"))
    body += [rect(x, H - 34, 6, 18, "#8a8a8a") for x in range(72, W - 72, 12)]

    css = COMMON_CSS + ".ins{animation:ins .4s steps(4,end) both}@keyframes ins{from{transform:translateY(20px)}}"
    return svg(W, H, f'<g class="ins">{"".join(body)}</g>', css, c["title"])


# ------------------------------------------------------------- journey --

def build_journey(d: dict) -> str:
    weeks = d["weeks"] or [("", "", 0)]
    n = len(weeks)
    W, H = 880, 300
    x0 = 40
    cw = max(4, (W - x0 - 140) // n)
    span = cw * n
    base, L, bh = H - 58, 11, 8
    counts = [w[2] for w in weeks]
    peak = max(counts)
    # sqrt keeps one huge week from flattening everything else
    levels = [0 if c <= 0 else max(1, math.ceil(math.sqrt(c / max(peak, 1)) * L)) for c in counts]
    tops = [base - lv * bh for lv in levels]
    fx = x0 + span + 64  # flagpole

    best = counts.index(peak)
    thresh = sorted(counts)[int(n * 0.68)]
    coin_idx = [i for i in range(n) if counts[i] >= thresh and counts[i] > 0 and i != best]

    css = [COMMON_CSS]
    defs = (
        '<defs><clipPath id="in"><rect x="16" y="30" width="848" height="254"/></clipPath>'
        '<pattern id="br" width="8" height="16" patternUnits="userSpaceOnUse">'
        f"{rect(0, 0, 8, 16, DARK)}{rect(0, 6, 8, 2, DEEP)}{rect(2, 0, 2, 6, DEEP)}"
        f"{rect(0, 14, 8, 2, DEEP)}{rect(6, 8, 2, 6, DEEP)}</pattern></defs>"
    )
    body = card(W, H, "JOURNEY")
    scene = []
    cl_svg, cl_css = drifting_clouds([(0, 66, 3, 80, 0.3), (1, 96, 3, 60, 0.75)], W, "#1f1f1f")
    scene.append(cl_svg)
    css.append(cl_css)

    # terrain
    scene.append(rect(x0, base, fx + 24 - x0, 4, DIM))
    for i, lv in enumerate(levels):
        if not lv:
            continue
        x, top, w = x0 + i * cw, tops[i], cw
        cap = ACCENT if i == best and peak > 0 else FG
        scene.append(
            f'<g class="col" style="animation-delay:{i * 0.015:.3f}s">'
            f"{rect(x, top + 4, w, lv * bh - 4, 'url(#br)')}{rect(x, top, w, 4, cap)}</g>"
        )
    css.append(
        ".col{transform-box:fill-box;transform-origin:50% 100%;animation:rise .6s steps(5,end) both}"
        "@keyframes rise{from{transform:scaleY(0)}}"
    )

    # walker path: x glides; y stands on the highest column under the
    # sprite's whole footprint, with a small hop whenever it steps up
    sp = 3
    frames = [with_outline(MINI + [legs]) for legs in MINI_LEGS]
    sw = len(frames[0][0]) * sp
    foot = (len(frames[0]) - 1) * sp
    half = sw / 2
    WF = 0.88  # share of the loop spent walking; the rest is the goal scene
    cx0, cx1 = x0 + half, fx - 8 - half
    dur = round(n * 0.5, 1)

    def pct(x: float) -> float:
        return max(0.0, min(WF, WF * (x - cx0) / (cx1 - cx0))) * 100

    ground_y = base - foot
    ys = [t - foot for t in tops]

    def stand(cx: float) -> int:
        a = math.floor((cx - half - x0) / cw)
        b = math.floor((cx + half - 1 - x0) / cw)
        return min(ys[j] if 0 <= j < n else ground_y for j in range(a, b + 1))

    cur = stand(cx0)
    raw = [(0.0, cur)]
    c = cx0
    while c < cx1:
        c += 1
        y = stand(c)
        if y == cur:
            continue
        if y < cur:  # step up: hop
            raw += [(pct(c - 1.5), cur), (pct(c), y - 6), (pct(c + 1.5), y)]
        else:  # step down: drop
            raw += [(pct(c), cur), (pct(c + 1.5), y)]
        cur = y
    pts, last = [], -1.0
    for p, y in raw:
        if p > last:
            pts.append((p, y))
            last = p
    end = WF * 100
    pts += [(end + 0.01, cur), (end + 2, cur - 12), (end + 4, cur), (100.0, cur)]
    kf_y = "".join(f"{p:.3f}%{{transform:translateY({y}px)}}" for p, y in pts)
    css.append(
        f".wx{{animation:wx {dur}s linear infinite}}"
        f"@keyframes wx{{0%{{transform:translateX({cx0 - half:.1f}px)}}{end:.0f}%{{transform:translateX({cx1 - half:.1f}px)}}"
        f"100%{{transform:translateX({cx1 - half:.1f}px)}}}}"
        f".wy{{animation:wy {dur}s linear infinite}}@keyframes wy{{{kf_y}}}"
        f".wo{{animation:wo {dur}s steps(1,end) infinite}}@keyframes wo{{0%{{opacity:1}}99%{{opacity:0}}100%{{opacity:0}}}}"
        ".fa{animation:bl .4s steps(1,end) infinite}"
        ".fb{opacity:0;animation:fb .4s steps(1,end) infinite}"
        "@keyframes fb{0%{opacity:0}50%{opacity:1}100%{opacity:1}}"
        f".cc{{opacity:0;animation:cc {dur}s steps(1,end) infinite}}"
        f"@keyframes cc{{0%{{opacity:0}}{end + 2:.1f}%{{opacity:1}}99%{{opacity:0}}100%{{opacity:0}}}}"
    )

    # coins: spin, vanish when the walker passes, "+1" pops up
    for k, i in enumerate(coin_idx):
        ccx = x0 + i * cw + cw // 2
        cx, cy = ccx - 6, tops[i] - 28
        p = pct(ccx)
        scene.append(
            f'<g class="p" style="animation-delay:{i * 0.015 + 0.6:.2f}s">'
            f'<g class="c{k}"><g class="spin">{pixmap(COIN, cx, cy, 2)}</g></g></g>'
            + label("+1", ccx, cy - 18, 2, ACCENT, anchor="middle", extra=f' class="s{k}"')
        )
        css.append(
            f".c{k}{{animation:c{k} {dur}s steps(1,end) infinite}}"
            f"@keyframes c{k}{{0%{{opacity:1}}{p:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
            f".s{k}{{opacity:0;animation:s{k} {dur}s steps(1,end) infinite}}"
            f"@keyframes s{k}{{0%{{opacity:0}}{p:.3f}%{{opacity:1}}{min(p + 1.5, 99):.3f}%{{opacity:0}}100%{{opacity:0}}}}"
        )
    css.append(
        ".spin{transform-box:fill-box;transform-origin:center;animation:spin .9s steps(1,end) infinite}"
        "@keyframes spin{0%{transform:scaleX(1)}25%{transform:scaleX(.6)}50%{transform:scaleX(.2)}75%{transform:scaleX(.6)}}"
    )

    # best week gets a star
    if peak > 0:
        scene.append(
            f'<g class="p" style="animation-delay:{best * 0.015 + 0.6:.2f}s">'
            + label("★", x0 + best * cw + cw // 2 - 5, tops[best] - 24, 2, ACCENT, extra=' class="bl"')
            + "</g>"
        )

    # goal flag
    scene.append(rect(fx - 6, base - 8, 16, 8, DARK))
    scene.append(rect(fx, base - 88, 4, 80, FG))
    scene.append(rect(fx - 2, base - 96, 8, 8, FG))
    scene.append(f'<g class="ga">{pixmap(FLAG[0], fx + 4, base - 86, 3)}</g>')
    scene.append(f'<g class="gb">{pixmap(FLAG[1], fx + 4, base - 86, 3)}</g>')
    css.append(
        ".ga{animation:bl .6s steps(1,end) infinite}"
        ".gb{opacity:0;animation:fb .6s steps(1,end) infinite}"
    )

    # goal scene: sparks around the flag + COURSE CLEAR
    sparks = "".join(
        rect(fx + 2 + round(22 * math.cos(a)), base - 78 + round(22 * math.sin(a)), 4, 4, ACCENT)
        for a in (k * math.pi / 4 for k in range(8))
    )
    scene.append(
        f'<g class="cc">{sparks}'
        + label("COURSE CLEAR!", (x0 + fx) // 2, 96, 4, FG, anchor="middle")
        + "</g>"
    )

    # walker (pops in once the terrain has risen; hidden for the final frame before the loop restarts)
    pal = {"#": BG, ".": FG, "o": FG, "a": ACCENT}
    scene.append(
        f'<g class="p" style="animation-delay:.6s"><g class="wo">'
        f'<g class="wx" transform="translate({cx0 - half:.1f} 0)"><g class="wy" transform="translate(0 {stand(cx0)})">'
        f'<g class="fa">{pixmap(frames[0], 0, 0, sp, pal)}</g>'
        f'<g class="fb">{pixmap(frames[1], 0, 0, sp, pal)}</g></g></g></g></g>'
    )

    body.append(f'<g clip-path="url(#in)">{"".join(scene)}</g>')

    # month ticks
    last_x, prev = -999, None
    for i, (st, _, _) in enumerate(weeks):
        m = st[5:7] if st else None
        if m and m != prev:
            x = x0 + i * cw
            if (i == 0 or x - last_x >= 44) and x + 34 <= x0 + span:
                body.append(label(MONTHS[int(m) - 1], x, base + 12, 2, DIM))
                last_x = x
        prev = m

    # HUD
    body.append(pixmap(COIN, 40, 46, 2))
    body.append(label(f"X {len(coin_idx)}", 60, 48, 2, FG))
    hud = f"{d['total']} CONTRIBUTIONS · BEST WEEK {peak}" + ("" if d["real"] else " · PREVIEW DATA")
    body.append(label(fit(hud, 2, W - 200), W - 40, 48, 2, MID, anchor="end"))
    return svg(W, H, "".join(body), "".join(css), f"{d['total']} contributions in the last year", defs)


# ---------------------------------------------------------------- main --


def main() -> None:
    d = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "header.svg": build_header(d),
        "status.svg": build_status(d),
        "quests.svg": build_quests(d),
        "chapters.svg": build_chapters(d),
        "achievements.svg": build_achievements(),
        "journey.svg": build_journey(d),
    }
    for c in CARTRIDGES:
        files[c["file"]] = build_cart(c, d)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote assets/{name} ({len(content) / 1024:.1f} KB)")
    update_readme(d)


def secret_room(site: dict) -> str:
    """The <details> body: bookshelf, kitchen and awards as plain text (Chinese titles included)."""
    e = html.escape
    out = ["<sub>You found the secret room ✨</sub>", ""]
    books = site.get("reading", [])
    if books:
        out += ["<b>📚 On my bookshelf</b>", "", "<sub>"]
        for b in books:
            orig = f" {e(b['original'])}" if b.get("original") else ""
            by = f" · {e(b['author'])}" if b.get("author") else ""
            note = f" — <i>{e(b['note'])}</i>" if b.get("note") else ""
            out.append(f"<b>{e(b.get('title', ''))}</b>{orig}{by}{note}<br />")
        out += ["</sub>", ""]
    k = site.get("kitchen") or {}
    lines = []
    if k.get("dishes"):
        lines.append("🍲 " + " · ".join(e(x) for x in k["dishes"]))
    if k.get("pastries"):
        lines.append("🥖 " + " · ".join(e(x) for x in k["pastries"]))
    if k.get("filled"):
        fav = f" (favourite filling: {e(k['favoriteFilling'].lower())})" if k.get("favoriteFilling") else ""
        lines.append("🥟 " + " &amp; ".join(e(x) for x in k["filled"]) + fav)
    if lines:
        out += ["<b>🍳 In my kitchen</b>", "", "<sub>" + "<br />\n".join(lines) + "</sub>", ""]
    if site.get("awards"):
        out += ["<b>🏅 Awards</b>", "", "<sub>" + "<br />\n".join(e(a) for a in site["awards"]) + "</sub>", ""]
    out += [
        f'<sub>More on <a href="{SITE_URL}">{SITE_URL.split("//")[1]}</a> · '
        "every card above is drawn pixel by pixel by a tiny script in this repo and redrawn every day.</sub>",
    ]
    return "\n".join(out)


def update_readme(d: dict) -> None:
    """Keep the alt text (all a screen reader gets) and the secret room in step with the data."""
    readme = OUT.parent / "README.md"
    if not readme.exists():
        return
    peak = max((w[2] for w in d["weeks"]), default=0)
    alts = {
        "status.svg": status_alt(d),
        "quests.svg": quests_alt(d),
        "chapters.svg": chapters_alt(d),
        "achievements.svg": achievements_alt(),
        "journey.svg": f"The last year as a platformer level: {d['total']} contributions, best week {peak}",
    }
    text = readme.read_text(encoding="utf-8")
    for name, alt in alts.items():
        text = re.sub(
            rf'(<img src="assets/{re.escape(name)}"[^>]*?\balt=")[^"]*(")',
            lambda m, a=html.escape(alt, quote=True): m.group(1) + a + m.group(2),
            text,
        )
    text = re.sub(
        r"(<!-- secret-room:start -->).*?(<!-- secret-room:end -->)",
        lambda m: m.group(1) + "\n" + secret_room(d["site"]) + "\n" + m.group(2),
        text,
        flags=re.S,
    )
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
