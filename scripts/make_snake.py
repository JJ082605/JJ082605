#!/usr/bin/env python3
"""Generate the contribution-grid snake that eats the letters "JJ082605".

Writes assets/snake.svg (paper) and assets/snake-dark.svg (night).
Standard library only. Animation is pure CSS inside the SVG, so it works
when GitHub renders the README image. Run from the repo root:

    python3 scripts/make_snake.py
"""
import os

TEXT = "JJ082605"
COLS, ROWS = 52, 7
CELL, GAP = 11, 3
PITCH = CELL + GAP
PAD = 10
LOOP = 60.0          # seconds per loop (~144 ms per cell step)
TRAVEL_END = 0.90    # share of the loop the snake spends moving
FADE_START, FADE_END = 0.93, 0.98  # short pause, then letters fade back
SEGMENTS = 4

# 5x7 pixel font, '#' = lit.
FONT = {
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
}

THEMES = {
    "snake.svg": dict(bg="#FAF9F6", empty="#EBE8E0",
                      lit=["#F8BE7A", "#F59E42", "#E58A2C", "#C26A12"],
                      body="#141413", head="#3D3D3A"),
    "snake-dark.svg": dict(bg="#131B33", empty="#1C2748",
                           lit=["#FBD9B0", "#F8BE7A", "#F59E42", "#C26A12"],
                           body="#EDF0F8", head="#FFFFFF"),
}


def lit_cells():
    width = len(TEXT) * 5 + (len(TEXT) - 1)
    start = (COLS - width) // 2
    cells = set()
    for i, ch in enumerate(TEXT):
        for r, row in enumerate(FONT[ch]):
            for c, px in enumerate(row):
                if px == "#":
                    cells.add((start + i * 6 + c, r))
    return cells


def snake_path():
    """Enter from the left on row 0, zig-zag column by column, exit right."""
    path = [(c, 0) for c in range(-SEGMENTS - 1, 0)]
    for c in range(COLS):
        rows = range(ROWS) if c % 2 == 0 else range(ROWS - 1, -1, -1)
        path += [(c, r) for r in rows]
    last_row = path[-1][1]
    path += [(c, last_row) for c in range(COLS, COLS + SEGMENTS + 2)]
    return path


def xy(c, r):
    return PAD + c * PITCH, PAD + r * PITCH


def pct(x):
    return f"{x * 100:.3f}%"


def build(theme):
    lit = lit_cells()
    path = snake_path()
    n = len(path)
    step = TRAVEL_END / n            # loop fraction per step
    arrival = {cell: k for k, cell in enumerate(path)}

    w = PAD * 2 + COLS * PITCH - GAP
    h = PAD * 2 + ROWS * PITCH - GAP
    css = [
        f"rect{{rx:2px;ry:2px}}",
        f".e{{fill:{theme['empty']}}}",
        f".s{{animation:mv {LOOP}s step-end infinite both}}",
        f".b{{fill:{theme['body']}}}",
        f".h{{fill:{theme['head']}}}",
    ]
    # snake movement keyframes (shared by every segment, offset by delay)
    kf = []
    for k, (c, r) in enumerate(path):
        x, y = xy(c, r)
        kf.append(f"{pct(k * step)}{{transform:translate({x}px,{y}px)}}")
    x, y = xy(*path[-1])
    kf.append(f"100%{{transform:translate({x}px,{y}px)}}")
    css.append("@keyframes mv{" + "".join(kf) + "}")

    rects = []
    for c in range(COLS):
        for r in range(ROWS):
            x, y = xy(c, r)
            rects.append(f'<rect class="e" x="{x}" y="{y}" width="{CELL}" height="{CELL}"/>')

    for i, (c, r) in enumerate(sorted(lit)):
        x, y = xy(c, r)
        shade = theme["lit"][(c * 7 + r * 3 + c * r) % len(theme["lit"])]
        t = arrival[(c, r)] * step
        css.append(
            f"@keyframes l{i}{{0%,{pct(t)}{{opacity:1}}{pct(t + 0.0001)},"
            f"{pct(FADE_START)}{{opacity:0}}{pct(FADE_END)},100%{{opacity:1}}}}"
            f".l{i}{{animation:l{i} {LOOP}s linear infinite}}"
        )
        rects.append(f'<rect class="l{i}" x="{x}" y="{y}" width="{CELL}" '
                     f'height="{CELL}" fill="{shade}"/>')

    # segment 0 is the head; later segments trail by one step each
    seg = []
    for i in range(SEGMENTS - 1, -1, -1):
        cls = "h" if i == 0 else "b"
        delay = i * step * LOOP
        seg.append(f'<rect class="s {cls}" style="animation-delay:{delay:.3f}s" '
                   f'x="0" y="0" width="{CELL}" height="{CELL}"/>')

    css.append("@media (prefers-reduced-motion:reduce){.s{display:none}"
               "[class^=l]{animation:none!important;opacity:1}}")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Contribution grid with a snake eating the letters {TEXT}">'
        f"<title>{TEXT}</title>"
        f"<style>{''.join(css)}</style>"
        f'<rect width="{w}" height="{h}" rx="8" fill="{theme["bg"]}"/>'
        + "".join(rects)
        + f'<g>{"".join(seg)}</g>'
        + "</svg>\n"
    )


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "assets")
    os.makedirs(out_dir, exist_ok=True)
    for name, theme in THEMES.items():
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(build(theme))
        print("wrote", os.path.join("assets", name))


if __name__ == "__main__":
    main()
