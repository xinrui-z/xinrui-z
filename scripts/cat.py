"""
The cat asleep on the red thread. Drawn in its own units: it lies on y = 0,
about 340 wide, head to the left, with a paw and the tail hanging below.

INK, PAPER and RED in the CSS are filled in per theme by build.py: a black cat
on light, a white one on dark.
"""

from __future__ import annotations

BODY = "M62 0C54.1 -1.3 55.6 -12.0 56 -20C56.4 -28.0 58.0 -35.3 64 -42C70.1 -48.9 77.9 -52.5 88 -56C99.1 -59.8 108.9 -60.0 122 -62C135.8 -64.1 145.5 -64.4 160 -67C174.9 -69.7 185.4 -73.5 200 -76C213.7 -78.3 223.0 -81.0 236 -80C248.7 -79.1 257.5 -77.1 268 -71C278.5 -64.9 285.1 -57.4 291 -48C296.6 -39.2 298.0 -31.2 299 -22C299.9 -13.5 296.0 0.0 296 0C296.0 0.0 180.0 0.0 180 0C180.0 0.0 85.8 3.8 62 0z"
PAW = "M14 0C14.0 0.0 7.6 -2.7 7 -5C6.4 -7.3 8.2 -10.8 11 -12C15.4 -13.9 22.7 -14.3 30 -15C41.3 -16.1 56.6 -17.8 70 -18C81.5 -18.2 92.3 -19.4 100 -16C106.6 -13.0 110.0 0.0 110 0C110.0 0.0 14.0 0.0 14 0z"
ARM = "M83.7 -21.2L82.9 -20.7L81.8 -20.1L80.4 -19.5L78.8 -18.7L77.0 -17.9L75.1 -17.0L73.1 -16.1L71.1 -15.1L69.0 -14.1L67.0 -13.0L65.1 -11.9L63.3 -10.9L61.9 -9.8L60.5 -8.8L59.1 -7.8L57.7 -6.7L56.2 -5.6L54.7 -4.4L53.3 -3.2L51.9 -1.8L50.5 -0.3L49.2 1.3L47.9 3.0L46.8 4.9L45.8 6.9L44.9 9.0L44.3 11.0L43.8 13.1L43.4 15.0L43.1 17.0L42.9 18.9L42.7 20.7L42.5 22.4L42.4 24.0L42.3 25.5L42.1 26.8L41.8 28.3L41.5 29.8L41.2 31.2L41.0 32.6L40.8 33.9L40.6 35.2L40.4 36.3L40.3 37.4L40.1 38.3L39.9 39.2L39.8 39.9L39.6 40.4L39.5 40.8L39.3 41.2L39.2 41.5L39.0 41.8L38.8 42.1L38.6 42.4L38.4 42.7L38.2 43.0L38.0 43.3L37.7 43.7L37.3 44.2L37.1 44.7L48.9 51.3L49.0 51.2L49.0 51.2L49.1 50.9L49.4 50.5L49.7 50.0L50.1 49.3L50.5 48.6L50.9 47.8L51.3 46.9L51.7 45.9L52.1 44.8L52.4 43.6L52.6 42.4L52.8 41.2L52.9 40.0L53.0 38.8L53.1 37.7L53.1 36.5L53.2 35.3L53.3 34.1L53.4 32.9L53.5 31.7L53.7 30.5L53.9 29.2L54.3 27.7L54.7 26.1L55.1 24.4L55.5 22.8L55.8 21.2L56.3 19.6L56.7 18.2L57.2 16.8L57.7 15.6L58.2 14.5L58.7 13.7L59.2 13.1L59.8 12.5L60.6 12.0L61.4 11.5L62.3 11.0L63.3 10.5L64.4 10.1L65.6 9.6L66.9 9.0L68.2 8.5L69.7 8.0L71.2 7.4L72.7 6.9L74.0 6.3L75.5 5.8L77.2 5.3L79.0 4.7L80.9 4.2L82.8 3.6L84.7 3.1L86.5 2.6L88.2 2.2L89.7 1.8L91.2 1.5L92.3 1.2zM36.2 48.0a6.8 6.8 0 1 0 13.6 0a6.8 6.8 0 1 0 -13.6 0z"
HEAD = "M22 -37C21.3 -42.4 23.5 -46.0 25 -51C26.5 -55.8 30.0 -63.0 30 -63C30.0 -63.0 35.2 -68.5 39 -71C42.8 -73.5 50.0 -76.0 50 -76C50.0 -76.0 56.2 -78.0 60 -78C63.8 -78.0 70.0 -76.0 70 -76C70.0 -76.0 77.2 -73.5 81 -71C84.8 -68.5 90.0 -63.0 90 -63C90.0 -63.0 93.5 -55.8 95 -51C96.5 -46.0 98.7 -42.4 98 -37C97.2 -31.4 95.2 -26.8 91 -22C86.8 -17.2 81.9 -14.5 76 -12C70.2 -9.6 66.1 -9.0 60 -9C53.9 -9.0 49.8 -9.6 44 -12C38.1 -14.5 33.2 -17.2 29 -22C24.8 -26.8 22.8 -31.4 22 -37z"
EAR_LEFT = "M30 -63C30.0 -63.0 28.4 -72.3 29 -78C29.6 -83.9 33.0 -94.0 33 -94C33.0 -94.0 39.7 -89.5 43 -86C46.2 -82.6 50.0 -76.0 50 -76C50.0 -76.0 42.0 -58.0 42 -58C42.0 -58.0 30.0 -63.0 30 -63z"
EAR_RIGHT = "M90 -63C90.0 -63.0 91.4 -72.2 91 -78C90.6 -83.9 88.0 -94.0 88 -94C88.0 -94.0 81.5 -89.5 78 -86C74.5 -82.5 70.0 -76.0 70 -76C70.0 -76.0 78.0 -58.0 78 -58C78.0 -58.0 90.0 -63.0 90 -63z"
CHEEK = "M88 -68C88.6 -66.7 89.9 -63.7 91 -61C92.3 -57.7 93.8 -55.0 95 -51C96.3 -46.4 98.7 -42.4 98 -37C97.2 -31.4 95.2 -26.8 91 -22C86.8 -17.2 81.9 -14.5 76 -12C70.2 -9.6 66.1 -9.0 60 -9C53.9 -9.0 49.8 -9.7 44 -12C38.2 -14.3 32.7 -19.3 30 -21"  # the line that lifts the head off the body
FACE = ["M36 -39q7 6 14 1", "M70 -38q7 5 14 -1", "M57.6 -28.6h4.8l-2.4 2.6z"]
HAUNCH = ["M208 -5C196 -28 206 -53 236 -58", "M208 -5q22 -6 42 -2.5"]
TAIL = [  # (pivot x, pivot y, outline): each piece hangs from the one before
    (290, -14, "M276.2 -3.6L278.4 -3.2L281.2 -2.8L284.1 -2.4L287.0 -2.0L289.9 -1.4L292.4 -0.8L294.2 -0.3L295.4 0.2L296.7 0.9L298.1 2.0L299.6 3.4L300.9 4.9L302.2 6.8L303.5 8.8L319.1 3.2L318.1 -0.3L316.8 -3.7L315.3 -7.0L313.4 -10.2L311.3 -13.2L308.6 -16.2L305.0 -19.0L301.2 -21.2L297.3 -23.0L293.6 -24.5L290.2 -25.8L287.2 -26.8L285.1 -27.7L283.8 -28.4zM303.0 6.0a8.3 8.3 0 1 0 16.6 0a8.3 8.3 0 1 0 -16.6 0z"),
    (311.3, 6.0, "M303.5 8.8L304.6 11.1L305.6 13.6L306.2 16.3L306.7 19.4L307.1 22.7L307.3 26.2L307.3 29.9L307.2 33.6L320.6 34.7L321.0 30.5L321.2 26.3L321.3 22.2L321.3 18.1L321.0 14.2L320.4 10.4L319.9 6.7L319.1 3.2zM303.0 6.0a8.3 8.3 0 1 0 16.6 0a8.3 8.3 0 1 0 -16.6 0zM307.2 34.1a6.7 6.7 0 1 0 13.4 0a6.7 6.7 0 1 0 -13.4 0z"),
    (313.9, 34.1, "M307.2 33.6L307.0 37.3L306.7 41.0L306.1 44.6L305.2 48.3L304.2 52.2L303.0 56.2L314.7 60.0L316.1 55.8L317.4 51.6L318.5 47.3L319.3 43.0L320.0 38.8L320.6 34.7zM307.2 34.1a6.7 6.7 0 1 0 13.4 0a6.7 6.7 0 1 0 -13.4 0zM302.6 58.1a6.2 6.2 0 1 0 12.4 0a6.2 6.2 0 1 0 -12.4 0z"),
    (308.8, 58.1, "M303.0 56.2L301.7 60.3L300.4 64.4L299.3 68.6L298.3 72.6L297.4 76.4L296.6 80.1L307.9 82.8L308.8 79.1L309.7 75.4L310.7 71.8L311.9 68.0L313.3 64.1L314.7 60.0zM302.6 58.1a6.2 6.2 0 1 0 12.4 0a6.2 6.2 0 1 0 -12.4 0zM296.4 81.4a5.8 5.8 0 1 0 11.6 0a5.8 5.8 0 1 0 -11.6 0z"),
    (302.2, 81.4, "M296.6 80.1L295.7 83.8L295.0 87.5L294.3 91.2L293.8 94.8L293.5 98.4L293.4 102.0L304.6 102.0L304.7 99.2L305.1 96.2L305.6 93.1L306.3 89.8L307.0 86.3L307.9 82.8zM296.4 81.4a5.8 5.8 0 1 0 11.6 0a5.8 5.8 0 1 0 -11.6 0zM293.4 102.0a5.6 5.6 0 1 0 11.2 0a5.6 5.6 0 1 0 -11.2 0z"),
    (299.0, 102.0, "M293.4 102.0L293.5 105.4L293.8 108.8L294.2 112.1L294.9 115.3L295.7 118.5L296.7 121.5L306.8 117.6L306.1 115.5L305.5 113.0L305.1 110.4L304.8 107.7L304.6 104.9L304.6 102.0zM293.4 102.0a5.6 5.6 0 1 0 11.2 0a5.6 5.6 0 1 0 -11.2 0zM296.3 119.6a5.4 5.4 0 1 0 10.8 0a5.4 5.4 0 1 0 -10.8 0z"),
    (301.7, 119.6, "M296.7 121.5L298.0 124.3L299.6 127.0L301.6 129.4L303.8 131.5L306.3 133.4L308.9 134.9L313.8 126.0L312.2 124.9L310.7 123.7L309.4 122.3L308.4 121.0L307.5 119.5L306.8 117.6zM296.3 119.6a5.4 5.4 0 1 0 10.8 0a5.4 5.4 0 1 0 -10.8 0zM306.3 130.4a5.1 5.1 0 1 0 10.2 0a5.1 5.1 0 1 0 -10.2 0z"),
    (311.4, 130.4, "M308.9 134.9L311.6 136.2L314.4 137.1L317.2 137.7L320.2 137.9L323.3 137.3L326.2 136.0L328.8 134.4L331.1 132.7L333.2 130.9L335.0 129.3L336.3 128.1L337.3 127.3L332.7 120.7L331.4 121.5L329.7 122.8L327.8 124.1L325.9 125.5L323.9 126.7L322.1 127.6L320.7 128.1L319.8 128.1L318.8 127.9L317.2 127.5L315.6 126.9L313.8 126.0zM306.3 130.4a5.1 5.1 0 1 0 10.2 0a5.1 5.1 0 1 0 -10.2 0zM331.0 124.0a4 4 0 1 0 8.0 0a4 4 0 1 0 -8.0 0z"),
]

CSS = (
    ".cat{fill:INK}.fine{fill:none;stroke:PAPER;stroke-width:1.3;stroke-linecap:round;stroke-linejoin:round}"
    ".cheek{fill:none;stroke:PAPER;stroke-width:3.2}.thread{stroke:RED;stroke-width:1.8}"
    ".ball{fill:RED}.yarn{fill:none;stroke:PAPER;stroke-width:1.1;stroke-linecap:round}"
    ".ear{transform-origin:82px -62px}.roll{transform-box:fill-box;transform-origin:center}"
    "@keyframes breathe{50%{transform:scaleY(1.022)}}"
    "@keyframes nod{50%{transform:translateY(-.9px)}}"
    "@keyframes base{0%,52%,100%{transform:none}64%{transform:rotate(1.6deg)}78%{transform:rotate(-1.4deg)}}"
    "@keyframes flick{0%,50%,100%{transform:none}59%{transform:rotate(5.5deg)}69%{transform:rotate(-4.5deg)}79%{transform:rotate(2.5deg)}89%{transform:rotate(-1deg)}}"
    "@keyframes twitch{0%,91%,95%,100%{transform:none}93%{transform:rotate(9deg)}97%{transform:rotate(6deg)}}"
    "@keyframes roll{0%,70%,100%{transform:none}80%{transform:translateX(-2.7px) rotate(-6deg)}90%{transform:translateX(.9px) rotate(2deg)}}"
    "@media (prefers-reduced-motion:no-preference){"
    ".body{animation:breathe 4.6s ease-in-out infinite}.head{animation:nod 4.6s ease-in-out infinite}"
    ".tail{animation:flick 8s ease-in-out infinite}.t0{animation-name:base}"
    ".ear{animation:twitch 11s ease-in-out infinite}.roll{animation:roll 13s ease-in-out infinite}}"
)


def _paths(ds: list[str], cls: str = "") -> str:
    attr = f' class="{cls}"' if cls else ""
    return "".join(f'<path{attr} d="{d}"/>' for d in ds)


def cat(x: float, y: float, scale: float) -> str:
    tail = ""
    for i, (px, py, d) in reversed(list(enumerate(TAIL))):  # each a little later than the last, like a whip
        tail = f'<g class="tail t{i}" style="transform-origin:{px}px {py}px;animation-delay:{i * 0.09:.2f}s"><path d="{d}"/>{tail}</g>'
    cheek = _paths([CHEEK], "cheek")
    tilt = 'transform="rotate(-7 60 -30)"'  # asleep, so the head leans
    return (
        f'<g transform="translate({x} {y}) scale({scale})"><g class="cat">'
        f'{tail}'
        f'<g class="body">{_paths([BODY])}<g class="fine">{_paths(HAUNCH)}</g></g>{_paths([PAW, ARM])}'
        f'<g class="head"><g {tilt}>{cheek}<path class="ear" d="{EAR_RIGHT}"/>'
        f'{_paths([EAR_LEFT, HEAD])}<g class="fine">{_paths(FACE)}</g></g></g></g></g>'
    )


def ball(x: float, y: float, r: float) -> str:
    """The ball of yarn the thread comes from, resting on y."""
    k = r / 26
    strands = [
        "M-24.2 -9.4Q0 -1.3 16.1 20.3", "M-15.6 -20.8Q9.1 -7.8 24.2 9.4", "M-26 1.3Q-7.8 5.2 2.6 25.7",
        "M9.1 -24.2Q-1.3 -9.1 -10.9 -3.1", "M19.5 -17.2Q10.4 -7.8 7.8 -2.1",
    ]
    return (
        f'<g transform="translate({x} {y - r}) scale({k:.3f})"><g class="roll">'
        f'<circle class="ball" r="26"/><g class="yarn">{_paths(strands)}</g></g></g>'
    )
