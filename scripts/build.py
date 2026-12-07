#!/usr/bin/env python3
"""
Pixel-art cards for the github.com/xinrui-z profile README.

Everything is drawn pixel by pixel with a homemade 5x7 font, in black and
white plus one accent colour. Writes into ../assets/ :

  header.svg          night scene: moon, clouds, mountains, fireflies, the
                      name assembling itself, and xinrui saying the motto
  status.svg          level, EXP and four numbers
  cart-free-llm.svg   pinned repos as game cartridges
  cart-blog.svg
  journey.svg         the last year of contributions as a platformer level;
                      a tiny xinrui hops across, collects coins, reaches a flag

Standard library only:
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

# ------------------------------------------------------------------ style --

BG, FG, MID, DIM, DARK, DEEP = "#0d0d0d", "#f2f2f2", "#a6a6a6", "#6b6b6b", "#2a2a2a", "#181818"
OUT = Path(__file__).resolve().parent.parent / "assets"
STRICT = bool(os.environ.get("CI"))  # in Actions: fail rather than commit fake data
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
UA = "pixel-profile-cards"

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


def norm(ch: str) -> str:
    ch = ALIASES.get(ch, ch.upper())
    return ch if ch in FONT else "?"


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


def fetch() -> dict:
    user = safe(lambda: api(f"/users/{USER}"), {}, "profile", STRICT)
    repos = safe(list_repos, [], "repos", STRICT)
    prs = safe(merged_prs, 0, "merged PRs", STRICT)
    total, weeks, real = calendar()
    return {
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
        + pixmap(ICONS[icon], x + 16, y + 14, 3, {"#": MID})
        + label(fit(value, 4, w - 60), x + 48, y + 10, 4, FG)
        + label(fit(name, 2, w - 20), x + 16, y + 44, 2, MID)
    )


def build_status(d: dict) -> str:
    """One row: level + EXP on the left, four numbers on the right."""
    W, H = 880, 172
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
    body += [rect(sep, yy, 2, 6, DARK) for yy in range(52, H - 30, 12)]

    # four numbers
    stats = [
        ("star", str(d["stars"]), "STARS"),
        ("merge", str(d["prs"]), "MERGED PRS"),
        ("book", str(d["public_repos"]), "REPOS"),
        ("ally", str(d["followers"]), "FOLLOWERS"),
    ]
    gap, x0 = 12, sep + 20
    cw = (W - 44 - x0 - gap * (len(stats) - 1)) // len(stats)
    for k, (icon, value, name) in enumerate(stats):
        body.append(chip(x0 + k * (cw + gap), 58, cw, icon, value, name))

    title = (
        f"{NAME}: LV {lv}, {d['total']} EXP · {d['stars']} stars · {d['prs']} merged PRs · "
        f"{d['public_repos']} repos · {d['followers']} followers"
    )
    return svg(W, H, "".join(body), COMMON_CSS, title)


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

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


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
        "journey.svg": build_journey(d),
    }
    for c in CARTRIDGES:
        files[c["file"]] = build_cart(c, d)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote assets/{name} ({len(content) / 1024:.1f} KB)")
    update_readme_alts(d)


def update_readme_alts(d: dict) -> None:
    """Screen readers only see the README alt text, so keep the numbers in it current."""
    readme = OUT.parent / "README.md"
    if not readme.exists():
        return
    lv = level_of(d["total"])[0]
    peak = max((w[2] for w in d["weeks"]), default=0)
    alts = {
        "status.svg": f"Status: LV {lv} · {d['total']} EXP · {d['stars']} stars · "
        f"{d['prs']} merged PRs · {d['public_repos']} repos · {d['followers']} followers",
        "journey.svg": f"The last year as a platformer level: {d['total']} contributions, best week {peak}",
    }
    text = readme.read_text(encoding="utf-8")
    for name, alt in alts.items():
        text = re.sub(
            rf'(<img src="assets/{re.escape(name)}"[^>]*?\balt=")[^"]*(")',
            lambda m, a=html.escape(alt, quote=True): m.group(1) + a + m.group(2),
            text,
        )
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
