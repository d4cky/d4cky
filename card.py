"""Draws the profile card: an ASCII globe and a few facts. Run: python3 card.py"""
from math import acos, asin, atan2, cos, degrees, radians, sin, sqrt
from html import escape
from global_land_mask import globe

HANOI, MELBOURNE = (21.03, 105.85), (-37.81, 144.96)
CENTER = (-10, 124)
COLS, ROWS, CHAR_W, LINE_H = 84, 42, 5.4, 10.8
LEFT, TOP = 24, 60
INFO_X = LEFT + COLS * CHAR_W + 30
WIDTH, HEIGHT = 1000, 572
# paracels and spratlys: real islands, just too small for the grid to catch
SMALL_ISLANDS = [(16.5, 112.0), (10.0, 114.0)]
LAND, SEA = ".:-=+*#%@", "·"

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", text="#c9d1d9", dim="#6e7681", land="#3fb950", sea="#21364d", key="#ffa657", hot="#ff7b72"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#24292f", dim="#8c959f", land="#1a7f37", sea="#c8dcf0", key="#953800", hot="#cf222e"),
}


def distance_km(a, b):
    (la1, lo1), (la2, lo2) = [tuple(map(radians, p)) for p in (a, b)]
    return 6371 * acos(sin(la1) * sin(la2) + cos(la1) * cos(la2) * cos(lo1 - lo2))


def project(lat, lon):
    """Orthographic projection to x, y in -1..1."""
    la, lo, la0 = radians(lat), radians(lon - CENTER[1]), radians(CENTER[0])
    return cos(la) * sin(lo), cos(la0) * sin(la) - sin(la0) * cos(la) * cos(lo)


def unproject(x, y):
    z, la0 = sqrt(max(0, 1 - x * x - y * y)), radians(CENTER[0])
    lat = asin(y * cos(la0) + z * sin(la0))
    lon = atan2(x, z * cos(la0) - y * sin(la0))
    return degrees(lat), (degrees(lon) + CENTER[1] + 180) % 360 - 180, z


def land_share(x, y):
    """How much of one character cell is land, from a 4x4 sample."""
    steps = [(i + .5) / 4 - .5 for i in range(4)]
    points = [(x + dx * 2 / COLS, y + dy * 2 / ROWS) for dx in steps for dy in steps]
    points = [p for p in points if p[0] ** 2 + p[1] ** 2 <= 1]
    return sum(bool(globe.is_land(*unproject(*p)[:2])) for p in points) / max(1, len(points))


def cell_of(point):
    x, y = project(*point)
    return int((1 - y) / 2 * ROWS), int((x + 1) / 2 * COLS)


def globe_rows():
    land_rows, sea_rows = [], []
    small_islands = [cell_of(point) for point in SMALL_ISLANDS]
    for r in range(ROWS):
        land = sea = ""
        for c in range(COLS):
            x, y = (c + .5) / COLS * 2 - 1, 1 - (r + .5) / ROWS * 2
            if x * x + y * y > 1:
                land, sea = land + " ", sea + " "
                continue
            lat, lon, z = unproject(x, y)
            light = max(0, min(1, .25 + .55 * z - .35 * x + .3 * y))
            is_land = land_share(x, y) >= .4 or (r, c) in small_islands
            land += LAND[int(light * (len(LAND) - 1))] if is_land else " "
            sea += " " if is_land else SEA
        land_rows.append(land)
        sea_rows.append(sea)
    return land_rows, sea_rows


def to_px(point):
    x, y = project(*point)
    return LEFT + (x + 1) / 2 * COLS * CHAR_W, TOP + (1 - y) / 2 * ROWS * LINE_H


INFO = [
    ("title", "duc@melbourne"),
    ("os", "RMIT, studying AI"),
    ("host", f"Hanoi, running {round(distance_km(HANOI, MELBOURNE), -1):,.0f} km from home"),
    None,
    ("now", "finding out how LLMs get fooled,"),
    ("", "and enjoying life"),
    None,
    ("into", "old gadgets, health data,"),
    ("", "AI, philosophy"),
    None,
    ("offline", "too many cafes, Nguyễn Nhật Ánh,"),
    ("", "books that feel like my own memories"),
    None,
    ("lang.human", "Vietnamese, English, Italian (learning)"),
    ("lang.code", "Python, TypeScript, SQL, Java, C++"),
    None,
    ("ai", "MLX, LangChain, CrewAI, Ollama, SageMaker"),
    ("web", "Next.js, React, Node.js, Tailwind"),
    ("data", "Postgres, Supabase, Spark, ClickHouse"),
    ("ship", "Docker, Cloudflare Workers, Vercel"),
    None,
    ("prompt", "~ %"),
]


def draw(theme):
    c = THEMES[theme]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="Duc, studying AI, Hanoi to Melbourne">',
           '<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace;white-space:pre}'
           '.g{font-size:9px}.i{font-size:14.5px}.b{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}</style>',
           f'<rect x=".5" y=".5" width="{WIDTH-1}" height="{HEIGHT-1}" rx="10" fill="{c["bg"]}" stroke="{c["border"]}"/>']
    for rows, color in zip(globe_rows(), (c["land"], c["sea"])):
        for r, row in enumerate(rows):
            for start, run in runs(row):
                out.append(f'<text class="g" x="{LEFT + start*CHAR_W:.1f}" y="{TOP + r*LINE_H + 8.5:.1f}" fill="{color}" textLength="{len(run)*CHAR_W:.1f}" xml:space="preserve">{escape(run)}</text>')
    (x1, y1), (x2, y2) = to_px(HANOI), to_px(MELBOURNE)
    path = f"M{x1:.1f} {y1:.1f} Q{(x1+x2)/2+120:.1f} {(y1+y2)/2-80:.1f} {x2:.1f} {y2:.1f}"
    out.append(f'<path d="{path}" fill="none" stroke="{c["hot"]}" stroke-width="1.6" stroke-dasharray="4 5"/>')
    out.append(f'<circle r="4" fill="{c["hot"]}"><animateMotion dur="6s" repeatCount="indefinite" path="{path}"/></circle>')
    for (x, y), name, anchor, dx in (((x1, y1), "HAN", "end", -9), ((x2, y2), "MEL", "start", 9)):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{c["hot"]}"/>')
        out.append(f'<text class="i" x="{x+dx:.1f}" y="{y+5:.1f}" text-anchor="{anchor}" font-weight="700" fill="{c["hot"]}" stroke="{c["bg"]}" stroke-width="4" paint-order="stroke">{name}</text>')
    y = 48
    for line in INFO:
        if line:
            key, value = line
            if key == "title":
                out.append(f'<text class="i" x="{INFO_X}" y="{y}" font-weight="700" fill="{c["hot"]}">{value}</text>')
                out.append(f'<line x1="{INFO_X}" x2="{WIDTH-28}" y1="{y+10}" y2="{y+10}" stroke="{c["border"]}"/>')
                y += 10
            elif key == "prompt":
                out.append(f'<text class="i" x="{INFO_X}" y="{y}" fill="{c["dim"]}">{value}</text><rect class="b" x="{INFO_X+36}" y="{y-12}" width="8" height="15" fill="{c["text"]}"/>')
            else:
                out.append(f'<text class="i" x="{INFO_X}" y="{y}" fill="{c["key"]}">{key}</text><text class="i" x="{INFO_X+104}" y="{y}" fill="{c["text"]}">{escape(value)}</text>')
        y += 26 if line else 16
    return "\n".join(out + ["</svg>"])


def runs(row):
    """Split a row into (start, text) pieces without spaces, so columns never drift."""
    start = None
    for i, ch in enumerate(row + " "):
        if ch != " " and start is None:
            start = i
        elif ch == " " and start is not None:
            yield start, row[start:i]
            start = None


for theme in THEMES:
    with open(f"{theme}.svg", "w") as f:
        f.write(draw(theme))
