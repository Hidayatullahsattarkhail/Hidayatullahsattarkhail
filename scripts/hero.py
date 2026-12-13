"""Hero banner: extruded neon name, rotating 3D neural sphere, synthwave grid."""
import math, random
from common import *

W, H = 1280, 460
F = 40            # frames for one rotation
DUR = 24          # seconds per rotation


def sphere(cx, cy, R):
    rng = random.Random(7)
    pts = fib_sphere(78)
    # jitter slightly so it looks organic, renormalise
    pts = [(x + rng.uniform(-.06, .06), y + rng.uniform(-.06, .06), z + rng.uniform(-.06, .06)) for x, y, z in pts]
    pts = [tuple(c / math.sqrt(x*x + y*y + z*z) for c in (x, y, z)) for x, y, z in pts]
    # edges: 3 nearest neighbours
    edges = set()
    for i, p in enumerate(pts):
        d = sorted(((sum((a - b) ** 2 for a, b in zip(p, q)), j) for j, q in enumerate(pts) if j != i))
        for _, j in d[:3]:
            edges.add((min(i, j), max(i, j)))
    edges = sorted(edges)
    hubs = set(rng.sample(range(len(pts)), 9))

    tilt = math.radians(-18)
    frames = []
    for k in range(F + 1):
        a = 2 * math.pi * k / F
        fr = []
        for p in pts:
            q = rot(p, a, tilt, math.radians(8))
            sx, sy, kk = project(q, cx, cy, R)
            fr.append((sx, sy, q[2], kk))
        frames.append(fr)

    out = ['<g id="sphere">']
    # edges
    for i, j in edges:
        x1 = [frames[k][i][0] for k in range(F + 1)]
        y1 = [frames[k][i][1] for k in range(F + 1)]
        x2 = [frames[k][j][0] for k in range(F + 1)]
        y2 = [frames[k][j][1] for k in range(F + 1)]
        op = [max(0.06, min(0.75, 0.38 + 0.42 * (frames[k][i][2] + frames[k][j][2]) / 2)) for k in range(F + 1)]
        a = f'dur="{DUR}s" repeatCount="indefinite"'
        out.append(
            f'<line x1="{f(x1[0])}" y1="{f(y1[0])}" x2="{f(x2[0])}" y2="{f(y2[0])}" stroke="url(#edge)" stroke-width="1">'
            f'<animate attributeName="x1" values="{vals(x1)}" {a}/>'
            f'<animate attributeName="y1" values="{vals(y1)}" {a}/>'
            f'<animate attributeName="x2" values="{vals(x2)}" {a}/>'
            f'<animate attributeName="y2" values="{vals(y2)}" {a}/>'
            f'<animate attributeName="stroke-opacity" values="{";".join(f"{o:.2f}" for o in op)}" {a}/></line>')
    # nodes
    for i in range(len(pts)):
        xs = [frames[k][i][0] for k in range(F + 1)]
        ys = [frames[k][i][1] for k in range(F + 1)]
        hub = i in hubs
        base = 4.2 if hub else 2.4
        rs = [base * frames[k][i][3] for k in range(F + 1)]
        op = [max(0.15, min(1, 0.55 + 0.5 * frames[k][i][2])) for k in range(F + 1)]
        a = f'dur="{DUR}s" repeatCount="indefinite"'
        col = PINK if hub else CYAN
        filt = ' filter="url(#glow)"' if hub else ""
        out.append(
            f'<circle cx="{f(xs[0])}" cy="{f(ys[0])}" r="{f(rs[0])}" fill="{col}"{filt}>'
            f'<animate attributeName="cx" values="{vals(xs)}" {a}/>'
            f'<animate attributeName="cy" values="{vals(ys)}" {a}/>'
            f'<animate attributeName="r" values="{";".join(f"{v:.2f}" for v in rs)}" {a}/>'
            f'<animate attributeName="opacity" values="{";".join(f"{o:.2f}" for o in op)}" {a}/></circle>')
    out.append("</g>")
    return "\n".join(out)


def orbit_ring(cx, cy, R, tilt_deg, rot_deg, dur, color, dash, width=1.4, rev=False):
    """A circle in 3D projected to an ellipse, with a running dash."""
    ry = R * abs(math.sin(math.radians(tilt_deg)))
    sign = "-" if rev else ""
    return (f'<g transform="rotate({rot_deg} {cx} {cy})">'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{R}" ry="{f(ry)}" stroke="{color}" stroke-width="{width}" '
            f'stroke-dasharray="{dash}" stroke-linecap="round" opacity=".75">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="{sign}400" dur="{dur}s" repeatCount="indefinite"/>'
            f'</ellipse>'
            # satellite riding the ring
            f'<circle r="4" fill="{color}" filter="url(#glow)">'
            f'<animateMotion dur="{dur*0.6:.1f}s" repeatCount="indefinite" '
            f'path="M{cx-R},{cy} a{R},{f(ry)} 0 1,0 {2*R},0 a{R},{f(ry)} 0 1,0 -{2*R},0"/></circle>'
            f'</g>')


def grid_floor(horizon=318, bottom=H, vpx=640):
    out = ['<g clip-path="url(#floorclip)" mask="url(#floorfade)">']
    # converging verticals
    for i in range(-22, 23):
        xb = vpx + i * 78
        out.append(f'<line x1="{vpx}" y1="{horizon}" x2="{xb}" y2="{bottom}" stroke="{VIOLET}" stroke-opacity=".55" stroke-width="1"/>')
    # horizontal lines rushing toward the viewer
    M, FR, dur = 10, 24, 3.2
    hgt = bottom - horizon
    for i in range(M):
        ys = []
        for k in range(FR + 1):
            t = (i + k / FR) / M          # 0..1 position along depth
            z = 1 / (0.03 + t * 0.97)      # far .. near
            ys.append(horizon + hgt / z)
        ys_s = vals(ys)
        out.append(f'<line x1="0" x2="{W}" y1="{f(ys[0])}" y2="{f(ys[0])}" stroke="{CYAN}" stroke-opacity=".45" stroke-width="1">'
                   f'<animate attributeName="y1" values="{ys_s}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="y2" values="{ys_s}" dur="{dur}s" repeatCount="indefinite"/></line>')
    out.append("</g>")
    out.append(f'<line x1="0" x2="{W}" y1="{horizon}" y2="{horizon}" stroke="{PINK}" stroke-opacity=".7" stroke-width="1.5" filter="url(#glow)"/>')
    return "\n".join(out)


def extruded(text, x, y, size, depth=9):
    """3D extruded text: stacked offset copies, then the gradient face."""
    out = []
    common = f'x="{x}" font-family="{SANS}" font-size="{size}" font-weight="800" letter-spacing="2"'
    for d in range(depth, 0, -1):
        shade = 0.25 + 0.6 * (1 - d / depth)
        out.append(f'<text {common} y="{y}" transform="translate({d*0.9:.1f},{d*1.1:.1f})" fill="#2a1060" fill-opacity="{shade:.2f}">{text}</text>')
    out.append(f'<text {common} y="{y}" fill="url(#namegrad)" filter="url(#softglow)">{text}</text>')
    return "\n".join(out)


def build():
    rng = random.Random(3)
    roles = ["AI Engineer", "Medical Imaging Researcher", "Full-Stack Builder", "Computer Vision Developer"]
    n = len(roles); per = 3.0; T = n * per
    role_svg = []
    for i, r in enumerate(roles):
        # fade in, hold, fade out within its slot
        a0, a1, a2, a3 = i / n, (i + .12) / n, (i + .85) / n, (i + 1) / n
        kt = sorted({0, a0, a1, a2, a3, 1})
        def v(t):
            return 1 if a1 <= t <= a2 else 0
        values = ";".join(str(v(t)) for t in kt)
        ys = ";".join("0" if a1 <= t <= a2 else ("8" if t <= a0 else "-8") for t in kt)
        role_svg.append(
            f'<text x="92" y="258" font-family="{MONO}" font-size="26" fill="{CYAN}" opacity="0">'
            f'<tspan fill="{PINK}">&gt; </tspan>{r}<tspan class="caret" fill="{CYAN}">_</tspan>'
            f'<animate attributeName="opacity" values="{values}" keyTimes="{";".join(f"{t:.4f}" for t in kt)}" dur="{T}s" begin="-1.5s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="{";".join("0 "+s for s in ys.split(";"))}" keyTimes="{";".join(f"{t:.4f}" for t in kt)}" dur="{T}s" begin="-1.5s" repeatCount="indefinite"/>'
            f'</text>')

    chips = [("◆ BS Artificial Intelligence · PAF-IAST", CYAN), ("◆ Islamabad, Pakistan", VIOLET), ("◆ Open to research", GREEN)]
    chip_svg, x = [], 92
    for label, col in chips:
        w = len(label) * 8.1 + 28
        chip_svg.append(f'<g><rect x="{f(x)}" y="290" width="{f(w)}" height="32" rx="16" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".6"/>'
                        f'<text x="{f(x+14)}" y="311" font-family="{MONO}" font-size="13.5" fill="{TEXT}">{label}</text></g>')
        x += w + 12

    cx, cy, R = 1010, 196, 138
    svg = f'''{svg_open(W, H)}
<defs>
  <radialGradient id="bg" cx="70%" cy="35%" r="85%"><stop offset="0" stop-color="#16123a"/><stop offset=".55" stop-color="#0a0f22"/><stop offset="1" stop-color="{BG}"/></radialGradient>
  <linearGradient id="namegrad" x1="0" x2="1" y1="0" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".45" stop-color="#ffffff"/><stop offset=".55" stop-color="#b7f9ff"/><stop offset="1" stop-color="{VIOLET}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-0.6 0;0.6 0;-0.6 0" dur="7s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="860" y1="0" x2="1160" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
  <radialGradient id="core"><stop offset="0" stop-color="{PINK}" stop-opacity=".55"/><stop offset=".4" stop-color="{VIOLET}" stop-opacity=".25"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  <linearGradient id="fadeg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <mask id="floorfade"><rect x="0" y="318" width="{W}" height="{H-318}" fill="url(#fadeg)"/></mask>
  <clipPath id="floorclip"><rect x="0" y="318" width="{W}" height="{H-318}"/></clipPath>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="softglow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feColorMatrix in="b" values="0 0 0 0 0  0 0 0 0 .9  0 0 0 0 1  0 0 0 .55 0"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <style>
    .tw {{ fill:#cfe9ff; animation: tw 4s ease-in-out infinite; }}
    @keyframes tw {{ 0%,100% {{ opacity:.15 }} 50% {{ opacity:.9 }} }}
    .caret {{ animation: blink 1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity:0 }} }}
    .sun {{ animation: sunpulse 5s ease-in-out infinite; transform-origin: 1010px 318px; }}
    @keyframes sunpulse {{ 0%,100% {{ opacity:.55 }} 50% {{ opacity:.85 }} }}
    .scan {{ animation: scan 6s linear infinite; }}
    @keyframes scan {{ 0% {{ transform: translateY(-40px) }} 100% {{ transform: translateY({H}px) }} }}
  </style>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{stars(rng, W, H, 90, ymax=310)}
<circle class="sun" cx="{cx}" cy="318" r="180" fill="url(#core)"/>
{grid_floor()}
<circle cx="{cx}" cy="{cy}" r="{R*0.9}" fill="url(#core)"><animate attributeName="r" values="{R*0.75};{R*0.95};{R*0.75}" dur="4s" repeatCount="indefinite"/></circle>
{orbit_ring(cx, cy, R+46, 16, -14, 14, CYAN, "2 10")}
{orbit_ring(cx, cy, R+30, 70, 32, 19, PINK, "60 16 4 16", rev=True)}
{sphere(cx, cy, R)}
<text x="92" y="118" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{PINK}">&lt;/&gt; HELLO WORLD, I AM</text>
{extruded("HIDAYAT ULLAH", 88, 200, 80)}
{"".join(role_svg)}
{"".join(chip_svg)}
<rect class="scan" x="0" y="0" width="{W}" height="2" fill="{CYAN}" fill-opacity=".07"/>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" stroke="url(#edge)" stroke-opacity=".6" stroke-width="1.5"/>
</svg>'''
    return svg


if __name__ == "__main__":
    import sys
    open(sys.argv[1], "w").write(build())
