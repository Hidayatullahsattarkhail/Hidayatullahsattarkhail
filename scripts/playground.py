"""In-page playground for the README: things visitors can use without leaving the profile.

- Bug Sweeper: minesweeper built from <details> tiles (click to reveal). New board every day.
- A 3D "HU" monogram as an ASCII STL block, which GitHub renders as a model you can spin.

Run:  python scripts/playground.py   (the daily workflow does this)
"""
import datetime, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

N, BUGS = 6, 6
NUM = {1: "1️⃣", 2: "2️⃣", 3: "3️⃣", 4: "4️⃣", 5: "5️⃣", 6: "6️⃣", 7: "7️⃣", 8: "8️⃣"}


def sweeper(seed):
    rng = random.Random(seed)
    cells = [(r, c) for r in range(N) for c in range(N)]
    bugs = set(rng.sample(cells, BUGS))
    rows = []
    for r in range(N):
        tds = []
        for c in range(N):
            if (r, c) in bugs:
                inside = "💥🐛"
            else:
                k = sum((r + dr, c + dc) in bugs for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc)
                inside = NUM[k] if k else "✅"
            tds.append(f'<td align="center"><details><summary>🟪</summary>{inside}</details></td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return '<table align="center">\n' + "\n".join(rows) + "\n</table>"


def box(x0, y0, z0, x1, y1, z1):
    """12 triangles of an axis-aligned box, outward normals."""
    v = lambda x, y, z: (x, y, z)
    X, Y, Z = (x0, x1), (y0, y1), (z0, z1)
    faces = [
        ((0, 0, -1), [v(x0, y0, z0), v(x0, y1, z0), v(x1, y1, z0), v(x1, y0, z0)]),
        ((0, 0, 1), [v(x0, y0, z1), v(x1, y0, z1), v(x1, y1, z1), v(x0, y1, z1)]),
        ((0, -1, 0), [v(x0, y0, z0), v(x1, y0, z0), v(x1, y0, z1), v(x0, y0, z1)]),
        ((0, 1, 0), [v(x0, y1, z0), v(x0, y1, z1), v(x1, y1, z1), v(x1, y1, z0)]),
        ((-1, 0, 0), [v(x0, y0, z0), v(x0, y0, z1), v(x0, y1, z1), v(x0, y1, z0)]),
        ((1, 0, 0), [v(x1, y0, z0), v(x1, y1, z0), v(x1, y1, z1), v(x1, y0, z1)]),
    ]
    out = []
    for n, (a, b, c, d) in faces:
        for tri in ((a, b, c), (a, c, d)):
            out.append(f"facet normal {n[0]} {n[1]} {n[2]}\n outer loop\n" +
                       "".join(f"  vertex {p[0]} {p[1]} {p[2]}\n" for p in tri) + " endloop\nendfacet")
    return out


def monogram_stl():
    """'HU' letters standing on a rounded-ish base with a small 'AI chip' on top."""
    D = 4  # letter depth
    parts = [
        # base plate
        (-2, -3, -2, 26, D + 3, 0),
        # H
        (0, 0, 0, 3, D, 14), (8, 0, 0, 11, D, 14), (3, 0, 5.5, 8, D, 8.5),
        # U
        (13, 0, 3, 16, D, 14), (21, 0, 3, 24, D, 14), (13, 0, 0, 24, D, 3),
        # chip with pins on the H crossbar
        (9.5, 0.5, 14, 14.5, D - 0.5, 15.5),
    ]
    facets = [f for p in parts for f in box(*p)]
    return "solid hidayat_monogram\n" + "\n".join(facets) + "\nendsolid hidayat_monogram"


def block(today):
    seed = today.isoformat()
    return f'''### 🐛 Bug Sweeper: play it right here

<p align="center"><sub>Click a 🟪 tile to reveal it. A number tells you how many bugs touch that tile, ✅ means none do.<br/>
Reveal every safe tile without opening a 💥🐛. New board every day ({seed}). Refresh the page to start over.</sub></p>

{sweeper(seed)}

<details>
<summary><b>🧊 Spin my 3D logo</b> (click to open, then drag to rotate and scroll to zoom)</summary>
<br/>

```stl
{monogram_stl()}
```

</details>'''


def render(today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    rp = os.path.join(ROOT, "README.md")
    s = open(rp, encoding="utf-8").read()
    s = re.sub(r"(<!-- PLAYGROUND:START -->).*?(<!-- PLAYGROUND:END -->)",
               lambda m: m.group(1) + "\n\n" + block(today) + "\n\n" + m.group(2), s, flags=re.S)
    open(rp, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    render()
