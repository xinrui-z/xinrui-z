#!/usr/bin/env python3
"""
Draws the github.com/xinrui-z profile README: a headline, a cat asleep on a red
thread, writing on X, and pinned repositories.

Every picture is written to ../assets/ four times: light and dark, wide and
narrow (phones). Backgrounds are transparent, so they sit on any GitHub theme.
The README between the profile markers is rewritten too.

Pinned repositories and their stars are read from GitHub on every run. Writing
is the ARTICLES list below: add new ones at the top.

Python standard library only:
    python3 scripts/build.py
With GITHUB_TOKEN set it uses the GraphQL API; without one, or if that fails, it
reads the public profile page.
"""

from __future__ import annotations

import html
import json
import math
import os
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

import cat

# ---------------------------------------------------------------- edit me --

USER = os.environ.get("PROFILE_USER", "xinrui-z")
NAME = "Xinrui Zhou"
HEADLINE = ["Make the *first*", "call work."]  # one line each; *red*
ROLE = "DevRel & PM"
X_URL = "https://x.com/XinruiZh"
SITE_URL = "https://xinrui-z.github.io"
ARTICLES = [  # newest first: the top one is shown in full, the rest as a list
    {
        "title": "What DevRel Taught Me About AI Model Platforms",
        "about": "How a developer gets from finding a model to using it in production, "
        "and why the docs are part of the product.",
        "date": "30 Dec 2026",
        "read": "5 min",
        "url": "https://x.com/XinruiZh/status/2138215992446607729",
    },
]
BLURBS = {  # shorter wording for pinned repos; others use their GitHub description
    "free-llm": "Free LLM APIs in one place, with limits, prices and live status.",
    "xinrui-z.github.io": "My personal site, drawn in 1-bit like an old monochrome screen.",
}

THEMES = {  # ink, quiet text, the one accent, hairlines, page background
    "light": ("#1d1b19", "#6d6862", "#c23f28", "#dedad4", "#ffffff"),
    "dark": ("#ebe6dd", "#9b968d", "#ea6a50", "#2f343c", "#0d1117"),
}

# -------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
WIDE, NARROW = 846, 400

# -------------------------------------------------------------- pinned --

GQL = """query($login:String!){user(login:$login){pinnedItems(first:6,types:REPOSITORY){nodes{
... on Repository{name description url stargazerCount isPrivate}}}}}"""


def fetch(url: str, data: bytes | None = None, headers: dict | None = None) -> str:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-cards", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def pins_from_api() -> list[dict]:
    if not TOKEN:
        raise RuntimeError("no GITHUB_TOKEN set")
    body = json.dumps({"query": GQL, "variables": {"login": USER}}).encode()
    res = json.loads(fetch("https://api.github.com/graphql", body, {"Authorization": f"Bearer {TOKEN}"}))
    if res.get("errors"):
        raise RuntimeError(res["errors"][0].get("message", "graphql error"))
    return [
        {"name": r["name"], "about": r["description"] or "", "url": r["url"], "stars": f"{r['stargazerCount']:,}"}
        for r in res["data"]["user"]["pinnedItems"]["nodes"]
        if r and not r["isPrivate"]
    ]


def pins_from_page() -> list[dict]:
    page = fetch(f"https://github.com/{USER}")
    out = []
    for part in page.split('class="pinned-item-list-item-content"')[1:]:
        link = re.search(r'href="(/[^"/]+/([^"/]+))"', part)
        about = re.search(r'class="pinned-item-desc[^>]*>(.*?)</p>', part, re.S)
        stars = re.search(r'aria-label="stars?".*?</svg>\s*([\d.,k]+)', part, re.S)
        if not link:
            continue  # a pinned gist
        out.append({
            "name": html.unescape(link[2]),
            "about": html.unescape(re.sub(r"<[^>]+>", "", about[1])).strip() if about else "",
            "url": "https://github.com" + link[1],
            "stars": stars[1] if stars else "0",
        })
    if not out:
        raise RuntimeError("found no pinned repositories on the profile page")
    return out


def pinned() -> list[dict]:
    try:
        return pins_from_api()
    except Exception as e:  # noqa: BLE001
        print(f"[info] GraphQL not used ({e}), reading the profile page", file=sys.stderr)
        return pins_from_page()


# ---------------------------------------------------------------- type --

GLYPHS = json.loads((Path(__file__).parent / "type" / "glyphs.json").read_text(encoding="utf-8"))
FALLBACK = GLYPHS["text"]["adv"]
TRACK = {"display": -20, "title": -18, "text": 0}  # letter spacing, 1/1000 of the size


def clean(s: str) -> str:
    """Only characters we have outlines for; accents fall back to the plain letter."""
    out = "".join(c if c in FALLBACK else unicodedata.normalize("NFKD", c) for c in s)
    kept = "".join(c for c in out if c in FALLBACK)
    if len(kept) < len(re.sub(r"[\u0300-\u036f]", "", out)):
        print(f"[warn] no outlines for some of: {s}", file=sys.stderr)
    return kept


def advances(s: str, style: str):
    """[(char, x)], total width; in 1/1000 of the font size."""
    f, x, out = GLYPHS[style], 0, []
    for i, c in enumerate(s):
        if i:
            x += f["kern"].get(s[i - 1] + c, 0) + TRACK[style]
        out.append((c, x))
        x += f["adv"][c]
    return out, x


def width(s: str, size: float, style: str = "text") -> float:
    return advances(clean(s), style)[1] * size / 1000


def wrap(s: str, size: float, maxw: float, style: str = "text") -> list[str]:
    lines = [""]
    for word in s.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and width(longer, size, style) > maxw:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def balance(s: str, size: float, maxw: float, style: str) -> list[str]:
    """Wrapped to the same number of lines, but as even as they get."""
    lines = wrap(s, size, maxw, style)
    while maxw > size:
        maxw -= size / 4
        tighter = wrap(s, size, maxw, style)
        if len(tighter) > len(lines) or max(width(t, size, style) for t in tighter) > maxw:
            break
        lines = tighter
    return lines


def clip(lines: list[str], n: int) -> list[str]:
    return lines if len(lines) <= n else lines[: n - 1] + [lines[n - 1].rstrip(" .,;:-–—") + "…"]


def fit(s: str, size: float, maxw: float, style: str) -> float:
    """The size, or smaller if the text would be too wide."""
    return min(size, size * maxw / max(width(s, size, style), 1))


class Card:
    """One picture. Collects shapes, and the outlines of the letters used."""

    def __init__(self, w: int, h: float = 0):
        self.w, self.h, self.body, self.used, self.css = w, h, [], {}, ""

    def add(self, *parts: str) -> None:
        self.body += parts

    def text(self, s: str, x: float, y: float, size: float, cls: str = "ink", style: str = "text", end: bool = False) -> float:
        """Draws a line of text from x, or up to x with end=True. Returns where it stops."""
        run, total = advances(clean(s), style)
        k = size / 1000
        x -= total * k if end else 0
        uses = []
        for c, dx in run:
            if c == " ":
                continue
            gid = f"{style[:2]}{ord(c):x}"
            self.used[gid] = GLYPHS[style]["d"][c]
            uses.append(f'<use href="#{gid}" x="{dx}"/>')
        self.add(f'<g class="{cls}" transform="translate({x:.2f} {y:.2f}) scale({k:g})">{"".join(uses)}</g>')
        return x + total * k

    def lines(self, lines: list[str], x: float, y: float, size: float, lead: float, cls: str = "ink", style: str = "text") -> float:
        """Draws lines down from baseline y. Returns the last baseline."""
        for i, line in enumerate(lines):
            self.text(line, x, y + i * lead, size, cls, style)
        return y + (len(lines) - 1) * lead

    def rule(self, x: float, y: float, w: float) -> None:
        self.add(f'<rect class="hair" x="{x}" y="{y:.1f}" width="{w}" height="1"/>')

    def svg(self, theme: str) -> str:
        ink, quiet, red, hair, paper = THEMES[theme]
        css = f".ink{{fill:{ink}}}.quiet{{fill:{quiet}}}.red{{fill:{red}}}.hair{{fill:{hair}}}"
        css += self.css.replace("INK", ink).replace("RED", red).replace("PAPER", paper)
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in sorted(self.used.items()))
        h = math.ceil(self.h)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{h}" viewBox="0 0 {self.w} {h}">'
            f"<style>{css}</style><defs>{defs}</defs>{''.join(self.body)}</svg>\n"
        )


# --------------------------------------------------------------- cards --

# The top row is three pictures side by side, so each link is its own. Widths in
# percent, the same on phones.
TOP = {"name": 74, "x": 12, "website": 14}


def top_card(key: str, narrow: bool) -> Card:
    c = Card(round((NARROW if narrow else WIDE) * TOP[key] / 100), 40)
    size, y = (16, 18) if narrow else (19, 21)
    if key == "name":
        c.text(NAME, 0, y, size)
    elif key == "x":
        c.text("X", c.w - (12 if narrow else 0), y, size, "quiet", end=True)
    else:
        c.text("Website", c.w, y, fit("Website", size, c.w, "text"), "quiet", end=True)
    return c


def hero_card(narrow: bool) -> Card:
    """Headline, cat and newest article. One picture, because the tail hangs into the article."""
    c = Card(NARROW if narrow else WIDE)
    c.css = cat.CSS + ".strand{fill:none;stroke:RED;stroke-width:%s;stroke-linecap:round}" % (2 if narrow else 2.6)
    size, lead, y = (60, 62, 74) if narrow else (88, 90, 118)
    for line in HEADLINE:
        x = 0.0
        for i, part in enumerate(re.split(r"\*", line)):  # odd parts were between asterisks
            if part:
                start, x = x, c.text(part, x, y, size, "red" if i % 2 else "ink", "display") + TRACK["display"] * size / 1000
                if i % 2:  # a loose strand of the same thread, as an underline
                    k = (x - start) / 140
                    c.add(f'<path class="strand" d="M{start + 3 * k:.1f} {y + 21 * k:.1f}c{34 * k:.1f} {-7 * k:.1f} {88 * k:.1f} {-10 * k:.1f} {135 * k:.1f} {-4 * k:.1f}"/>')
        y += lead
    y += -lead + (40 if narrow else 63)
    c.text(ROLE, 0, y, 20 if narrow else 23, "quiet")

    y += 102  # the thread
    end, r = (378, 20) if narrow else (818, 26)
    c.add(f'<path class="thread" d="M0 {y}H{end - 8}"/>', cat.ball(end, y + 1, r))
    c.add(cat.cat(82, y, 0.8) if narrow else cat.cat(432, y, 1.06))

    a = ARTICLES[0]
    y += 116 if narrow else 77  # on phones the tail swings above the title
    c.text("Writing", 0, y, 17 if narrow else 19, "quiet")
    size, lead = (29, 33) if narrow else (36, 41)
    y = c.lines(balance(a["title"], size, 400 if narrow else 560, "title"), 0, y + (40 if narrow else 53), size, lead, style="title")
    size, lead = (17, 25) if narrow else (18, 27)
    y = c.lines(wrap(a["about"], size, 390 if narrow else 560), 0, y + (34 if narrow else 42), size, lead, "quiet")
    y += 38 if narrow else 43
    x = c.text("Read on X", 0, y, size, "red")
    c.text(f"{a['date']}, {a['read']}", x + 24, y, size, "quiet")
    c.h = y + (22 if narrow else 34)
    return c


def article_card(a: dict, narrow: bool) -> Card:
    """An older article: title left, date right (below it on phones)."""
    c = Card(NARROW if narrow else WIDE)
    c.rule(0, 0, c.w)
    size, lead = (20, 25) if narrow else (22, 28)
    y = c.lines(balance(a["title"], size, 390 if narrow else 660, "title"), 0, 34, size, lead, style="title")
    if narrow:
        y += 26
        c.text(a["date"], 0, y, 16, "quiet")
    else:
        c.text(a["date"], c.w, 34, 18, "quiet", end=True)
    c.h = y + 20
    return c


def pin_cards(pins: list[dict], narrow: bool) -> list[Card]:
    """Two to a row, each its own link. The first row carries the heading."""
    w, gap = (NARROW // 2, 12) if narrow else (WIDE // 2, 28)
    inner = w - gap
    size, lead, most = (16, 22, 6) if narrow else (18, 27, 3)
    about = [clip(wrap(clean(BLURBS.get(p["name"], p["about"])), size, inner), most) for p in pins]
    cards = []
    for i, p in enumerate(pins):
        c, x = Card(w), gap if i % 2 else 0
        y = 20 if i > 1 else (74 if narrow else 88)
        if i == 0:
            c.text("Open source", 0, y - 28, 17 if narrow else 19, "quiet")
        c.rule(x, y, inner)
        y += 36 if narrow else 43
        c.text(p["name"], x, y, fit(p["name"], 21 if narrow else 26, inner, "title"), style="title")
        y += 28 if narrow else 35
        c.lines(about[i], x, y, size, lead, "quiet")
        row = about[i - i % 2 : i - i % 2 + 2]  # stars line up across the row
        y += (max(len(t) for t in row) - 1) * lead + (32 if narrow else 39)
        if p["stars"] != "0":
            c.text(f"{p['stars']} star{'' if p['stars'] == '1' else 's'}", x, y, size)
        c.h = y + 16
        cards.append(c)
    return cards


# -------------------------------------------------------------- readme --


def picture(name: str, alt: str, percent: int = 100) -> str:
    a = f"assets/{name}"
    return (
        "<picture>"
        f'<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="{a}-narrow-dark.svg">'
        f'<source media="(max-width: 640px)" srcset="{a}-narrow-light.svg">'
        f'<source media="(prefers-color-scheme: dark)" srcset="{a}-dark.svg">'
        f'<img src="{a}-light.svg" width="{percent}%" align="top" alt="{html.escape(alt, quote=True)}">'
        "</picture>"
    )


def link(url: str, pic: str) -> str:
    return f'<a href="{html.escape(url, quote=True)}">{pic}</a>'


def profile(pins: list[dict]) -> str:
    """One paragraph, no spaces inside a row, so the pictures meet edge to edge."""
    first, headline = ARTICLES[0], " ".join(HEADLINE).replace("*", "")
    rows = [
        picture("name", NAME, TOP["name"])
        + link(X_URL, picture("x", "X", TOP["x"]))
        + link(SITE_URL, picture("website", "Website", TOP["website"])),
        link(first["url"], picture(
            "hero",
            f"{headline} {ROLE}. A cat asleep on a red thread. Writing: {first['title']}. {first['about']} "
            f"Read on X, {first['date']}, {first['read']}.",
        )),
    ]
    rows += [link(a["url"], picture(f"article-{i}", f"{a['title']}, {a['date']}")) for i, a in enumerate(ARTICLES[1:], 2)]
    cells = [
        link(p["url"], picture(f"pin-{i}", f"{p['name']}: {BLURBS.get(p['name'], p['about'])} Stars: {p['stars']}.", 50))
        for i, p in enumerate(pins, 1)
    ]
    rows += ["".join(cells[i : i + 2]) for i in range(0, len(cells), 2)]
    return "<p>\n" + "\n".join(rows) + "\n</p>"


def main() -> None:
    pins = pinned()
    print("pinned: " + ", ".join(f"{p['name']} ({p['stars']})" for p in pins))
    files = {}
    for narrow in (False, True):
        cards = {key: top_card(key, narrow) for key in TOP}
        cards["hero"] = hero_card(narrow)
        cards |= {f"article-{i}": article_card(a, narrow) for i, a in enumerate(ARTICLES[1:], 2)}
        cards |= {f"pin-{i}": c for i, c in enumerate(pin_cards(pins, narrow), 1)}
        for name, card in cards.items():
            for theme in THEMES:
                files[f"{name}{'-narrow' if narrow else ''}-{theme}.svg"] = card.svg(theme)

    readme = ROOT / "README.md"
    text, n = re.subn(
        r"(<!-- profile:start -->).*?(<!-- profile:end -->)",
        lambda m: f"{m.group(1)}\n\n{profile(pins)}\n\n{m.group(2)}",
        readme.read_text(encoding="utf-8"),
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("README.md needs one pair of profile:start / profile:end markers")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
    for old in OUT.glob("*.svg"):  # say, a repo that is no longer pinned
        if old.name not in files:
            old.unlink()
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
