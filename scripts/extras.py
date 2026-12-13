"""Terminal about panel, 3D tech orbit, section headers, ECG divider, footer."""
import math, random, sys
from common import *
import hero

W = 1280


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ───────────────────────── terminal / neofetch ─────────────────────────
def icosa_wire(cx, cy, R, F=36, dur=14):
    t = (1 + 5 ** .5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    n = math.sqrt(1 + t * t)
    v = [(a / n, b / n, c / n) for a, b, c in v]
    edges = [(i, j) for i in range(12) for j in range(i + 1, 12) if abs(sum((a - b) ** 2 for a, b in zip(v[i], v[j])) - (2 / n) ** 2) < 1e-6]
    fr = []
    for k in range(F + 1):
        a = 2 * math.pi * k / F
        fr.append([project(rot(p, a, a * 0.5, 0.3), cx, cy, R) + (rot(p, a, a * 0.5, 0.3)[2],) for p in v])
    out = []
    A = f'dur="{dur}s" repeatCount="indefinite"'
    for i, j in edges:
        ks = range(F + 1)
        op = ";".join(f"{0.25 + 0.6 * (fr[k][i][3] + fr[k][j][3] + 2) / 4:.2f}" for k in ks)
        out.append(f'<line stroke="url(#ig)" stroke-width="1.8" x1="{f(fr[0][i][0])}" y1="{f(fr[0][i][1])}" x2="{f(fr[0][j][0])}" y2="{f(fr[0][j][1])}">'
                   f'<animate attributeName="x1" values="{vals(fr[k][i][0] for k in ks)}" {A}/>'
                   f'<animate attributeName="y1" values="{vals(fr[k][i][1] for k in ks)}" {A}/>'
                   f'<animate attributeName="x2" values="{vals(fr[k][j][0] for k in ks)}" {A}/>'
                   f'<animate attributeName="y2" values="{vals(fr[k][j][1] for k in ks)}" {A}/>'
                   f'<animate attributeName="stroke-opacity" values="{op}" {A}/></line>')
    for i in range(12):
        ks = range(F + 1)
        out.append(f'<circle r="4" fill="{PINK}" cx="{f(fr[0][i][0])}" cy="{f(fr[0][i][1])}">'
                   f'<animate attributeName="cx" values="{vals(fr[k][i][0] for k in ks)}" {A}/>'
                   f'<animate attributeName="cy" values="{vals(fr[k][i][1] for k in ks)}" {A}/></circle>')
    return "".join(out)


def terminal():
    H = 470
    T = 16.0
    lines = [
        ("cmd", "neofetch --ai"),
        ("hdr", "hidayat@paf-iast"),
        ("sep", "────────────────────────────────────────"),
        ("kv", "Role", "AI Engineer · Medical Imaging Researcher"),
        ("kv", "Degree", "BS Artificial Intelligence @ PAF-IAST (2024 →)"),
        ("kv", "Experience", "AI Research Intern @ Sino-Pak Center for AI"),
        ("kv", "Research", "SCTREL: MRI → synthetic CT (SynthRAD2025)"),
        ("kv", "Shipping", "Social Manager · PneumoScan"),
        ("kv", "AI Stack", "PyTorch · TensorFlow · OpenCV · Hugging Face"),
        ("kv", "Web Stack", "React · TypeScript · Fastify · FastAPI · Prisma"),
        ("kv", "Leadership", "IEEE · Hult Prize · Volleyball Society"),
        ("kv", "Goal", "AI entrepreneur: products that solve real problems"),
        ("blk",),
    ]
    x0, y0, lh = 470, 92, 26.5
    rows = []
    for i, ln in enumerate(lines):
        y = y0 + i * lh
        t0 = 0.4 + i * 0.55
        t1 = t0 + (0.9 if ln[0] == "cmd" else 0.35)
        k = lambda t: f"{t / T:.4f}"
        kt = f"0;{k(t0)};{k(t1)};{k(T-0.6)};1"
        cid = f"c{i}"
        clip = (f'<clipPath id="{cid}"><rect x="{x0-4}" y="{y-20}" width="0" height="28">'
                f'<animate attributeName="width" values="0;0;780;780;0" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>')
        if ln[0] == "cmd":
            body = f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="17"><tspan fill="{GREEN}">➜ </tspan><tspan fill="{CYAN}">~ </tspan><tspan fill="{TEXT}">{esc(ln[1])}</tspan></text>'
        elif ln[0] == "hdr":
            body = f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="17" font-weight="700"><tspan fill="{CYAN}">hidayat</tspan><tspan fill="{TEXT}">@</tspan><tspan fill="{PINK}">paf-iast</tspan></text>'
        elif ln[0] == "sep":
            body = f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="17" fill="{MUTED}" fill-opacity=".5">{ln[1]}</text>'
        elif ln[0] == "kv":
            body = (f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="17"><tspan fill="{CYAN}" font-weight="700">{esc(ln[1])}</tspan>'
                    f'<tspan x="{x0+120}" fill="{TEXT}">{esc(ln[2])}</tspan></text>')
        else:
            cols = ["#1a1f36", "#ff5a5a", GREEN, AMBER, "#3b82f6", PINK, CYAN, TEXT]
            body = "".join(f'<rect x="{x0 + j*34}" y="{y-14}" width="30" height="16" rx="3" fill="{c}"/>' for j, c in enumerate(cols))
        rows.append(f'{clip}<g clip-path="url(#{cid})">{body}</g>')
    # final prompt with blinking caret, appears at end
    yend = y0 + len(lines) * lh + 4
    tl = 0.4 + len(lines) * 0.55
    rows.append(f'<text x="{x0}" y="{yend}" font-family="{MONO}" font-size="17" opacity="0">'
                f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{tl/T:.4f};{(tl+.05)/T:.4f};{(T-.6)/T:.4f};1" dur="{T}s" repeatCount="indefinite"/>'
                f'<tspan fill="{GREEN}">➜ </tspan><tspan fill="{CYAN}">~ </tspan><tspan class="caret" fill="{CYAN}">█</tspan></text>')

    return f'''{svg_open(W, H)}
<defs>
  <linearGradient id="ig" gradientUnits="userSpaceOnUse" x1="110" y1="0" x2="350" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
  <radialGradient id="glowbg" cx="20%" cy="55%" r="45%"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".28"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  <clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <style>.caret {{ animation: b 1s steps(1) infinite }} @keyframes b {{ 50% {{ opacity:0 }} }}
  .ring {{ animation: spin 18s linear infinite; transform-origin: 230px 262px; transform-box: view-box; }} @keyframes spin {{ to {{ transform: rotate(360deg) }} }}</style>
</defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="#0a0f1e"/>
<rect width="{W}" height="{H}" fill="url(#glowbg)"/>
<rect width="{W}" height="46" fill="#111833"/>
<circle cx="28" cy="23" r="7" fill="#ff5f57"/><circle cx="52" cy="23" r="7" fill="#febc2e"/><circle cx="76" cy="23" r="7" fill="#28c840"/>
<text x="{W/2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{MUTED}">hidayat@paf-iast: ~/profile (zsh)</text>
<line x1="430" y1="70" x2="430" y2="{H-30}" stroke="{VIOLET}" stroke-opacity=".25"/>
<g class="ring"><circle cx="230" cy="262" r="168" stroke="{CYAN}" stroke-opacity=".25" stroke-dasharray="3 9"/></g>
<circle cx="230" cy="262" r="140" stroke="{VIOLET}" stroke-opacity=".18"/>
{icosa_wire(230, 262, 118)}
<text x="230" y="452" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{MUTED}">ICOSAHEDRON.EXE</text>
{"".join(rows)}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="url(#bd)" stroke-opacity=".7" stroke-width="1.5"/>
</svg>'''


# ───────────────────────── 3D tech orbit ─────────────────────────
def tech_orbit():
    H = 520
    cx, cy = W / 2, 250
    F, dur = 48, 30
    rings = [
        (["PyTorch", "TensorFlow", "OpenCV", "scikit-learn", "MediaPipe", "Hugging Face", "MLflow", "NumPy"], 240, CYAN, 1, "AI · ML · VISION"),
        (["React", "TypeScript", "Fastify", "FastAPI", "Flask", "Prisma", "Tailwind", "Vite"], 400, PINK, -1, "WEB · BACKEND"),
        (["Python", "C++", "PostgreSQL", "SQLite", "Docker", "Linux", "Git", "Figma"], 560, VIOLET, 1, "LANGUAGES · DATA · OPS"),
    ]
    flat = [0.42, 0.33, 0.29]
    out_back, out_front, ell = [], [], []
    for ri, (items, R, col, dirn, _) in enumerate(rings):
        ry = R * flat[ri]
        ell.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{R}" ry="{f(ry)}" stroke="{col}" stroke-opacity=".35" stroke-dasharray="2 7"/>')
        n = len(items)
        for i, name in enumerate(items):
            phase = 2 * math.pi * i / n + ri * 0.4
            xs, ys, ss, os_ = [], [], [], []
            for k in range(F + 1):
                a = phase + dirn * 2 * math.pi * k / F
                x = cx + R * math.cos(a)
                z = math.sin(a)          # +1 front, -1 back
                y = cy + ry * z
                s = 0.72 + 0.32 * (z + 1) / 2
                xs.append(x); ys.append(y); ss.append(s); os_.append(0.35 + 0.65 * (z + 1) / 2)
            w = len(name) * 8.6 + 26
            A = f'dur="{dur}s" repeatCount="indefinite"'
            g = (f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(f"{f(a)} {f(b)}" for a, b in zip(xs, ys))}" {A}/>'
                 f'<animateTransform attributeName="transform" type="scale" additive="sum" values="{";".join(f"{v:.3f}" for v in ss)}" {A}/>'
                 f'<animate attributeName="opacity" values="{";".join(f"{v:.2f}" for v in os_)}" {A}/>'
                 f'<rect x="{f(-w/2)}" y="-15" width="{f(w)}" height="30" rx="15" fill="#0b1124" stroke="{col}" stroke-width="1.4"/>'
                 f'<circle cx="{f(-w/2+13)}" cy="0" r="3.5" fill="{col}"/>'
                 f'<text x="{f(-w/2+22)}" y="5" font-family="{MONO}" font-size="14" fill="{TEXT}">{esc(name)}</text></g>')
            out_front.append(g)
    legend = "".join(f'<circle cx="{450 + i*190}" cy="{H-26}" r="5" fill="{c}"/><text x="{462 + i*190}" y="{H-21}" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{MUTED}">{lab}</text>'
                     for i, (_, _, c, _, lab) in enumerate(rings))
    rng = random.Random(9)
    return f'''{svg_open(W, H)}
<defs>
  <radialGradient id="core"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="{CYAN}"/><stop offset=".6" stop-color="{VIOLET}" stop-opacity=".5"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  <radialGradient id="bgg" cx="50%" cy="48%" r="60%"><stop offset="0" stop-color="#18104a"/><stop offset="1" stop-color="{BG}"/></radialGradient>
  <clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <style>.tw {{ fill:#cfe9ff; animation: tw 4s ease-in-out infinite }} @keyframes tw {{ 0%,100% {{ opacity:.1 }} 50% {{ opacity:.8 }} }}</style>
</defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="url(#bgg)"/>
{stars(rng, W, H, 70)}
{"".join(ell)}
<circle cx="{cx}" cy="{cy}" r="78" fill="url(#core)"><animate attributeName="r" values="70;86;70" dur="3s" repeatCount="indefinite"/></circle>
<text x="{cx}" y="{cy+9}" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="800" fill="#0a0f1e" letter-spacing="1">HU</text>
{"".join(out_front)}
{legend}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="{VIOLET}" stroke-opacity=".35"/>
</svg>'''


# ───────────────────────── section header ─────────────────────────
def section(num, title, sub, color):
    H = 92
    tw = len(title) * 28 + 24
    return f'''{svg_open(W, H)}
<defs>
  <linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="#ffffff"/></linearGradient>
  <linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="300" y1="0" x2="1270" y2="0"><stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>
  <style>
    .gl1 {{ animation: g1 5s steps(1) infinite }} .gl2 {{ animation: g2 5s steps(1) infinite }}
    @keyframes g1 {{ 0%,88%,100% {{ transform: translate(0,0); opacity:0 }} 90% {{ transform: translate(-4px,1px); opacity:.8 }} 94% {{ transform: translate(3px,-1px); opacity:.8 }} }}
    @keyframes g2 {{ 0%,88%,100% {{ transform: translate(0,0); opacity:0 }} 91% {{ transform: translate(4px,-1px); opacity:.8 }} 95% {{ transform: translate(-3px,1px); opacity:.8 }} }}
    .dot {{ animation: dot 2.4s ease-in-out infinite }} @keyframes dot {{ 0%,100% {{ opacity:.3 }} 50% {{ opacity:1 }} }}
  </style>
</defs>
<text x="8" y="52" font-family="{MONO}" font-size="18" fill="{color}" fill-opacity=".8">{num}</text>
<text class="gl1" x="52" y="54" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="3" fill="{PINK}">{esc(title)}</text>
<text class="gl2" x="52" y="54" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="3" fill="{CYAN}">{esc(title)}</text>
<text x="52" y="54" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="3" fill="url(#tg)">{esc(title)}</text>
<text x="54" y="80" font-family="{MONO}" font-size="14" fill="{MUTED}">{esc(sub)}</text>
<line x1="{52+tw}" y1="42" x2="{W-10}" y2="42" stroke="url(#ln)" stroke-width="2">
  <animate attributeName="x2" values="{52+tw};{W-10};{W-10}" keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></line>
<circle class="dot" cx="{52+tw}" cy="42" r="5" fill="{color}"/>
</svg>'''


# ───────────────────────── ECG divider ─────────────────────────
def ecg():
    H = 70
    pts, x, mid = [], 0, 35
    while x < W:
        seg = [(x, mid), (x + 50, mid), (x + 60, mid - 6), (x + 70, mid), (x + 84, mid), (x + 90, mid + 8), (x + 98, mid - 30),
               (x + 106, mid + 18), (x + 114, mid), (x + 135, mid), (x + 150, mid - 9), (x + 165, mid), (x + 200, mid)]
        pts += seg
        x += 200
    d = "M" + " L".join(f"{f(a)},{f(b)}" for a, b in pts if a <= W)
    return f'''{svg_open(W, H)}
<defs><linearGradient id="eg" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".15" stop-color="{CYAN}"/><stop offset=".85" stop-color="{PINK}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>
<filter id="g" x="-5%" y="-100%" width="110%" height="300%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<style>.beat {{ stroke-dasharray: 260 2600; animation: beat 3.2s linear infinite }} @keyframes beat {{ from {{ stroke-dashoffset: 260 }} to {{ stroke-dashoffset: -2600 }} }}</style></defs>
<path d="{d}" stroke="url(#eg)" stroke-opacity=".18" stroke-width="1.5" fill="none"/>
<path class="beat" d="{d}" stroke="url(#eg)" stroke-width="2.6" fill="none" filter="url(#g)" pathLength="2600"/>
</svg>'''


# ───────────────────────── footer ─────────────────────────
def footer():
    H = 300
    hz = 190
    rng = random.Random(11)
    sun_cx, sun_r = W / 2, 92
    # sun with horizontal cut stripes
    stripes = "".join(f'<rect x="{sun_cx-sun_r}" y="{hz - 48 + i*9}" width="{2*sun_r}" height="{2 + i*1.3:.1f}" fill="#0a0f22"/>' for i in range(6))
    old_H = hero.H
    hero.H = H
    grid = hero.grid_floor(horizon=hz, bottom=H)
    hero.H = old_H
    grid = grid.replace('y="318"', f'y="{hz}"')
    return f'''{svg_open(W, H)}
<defs>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#1c0f3f"/></linearGradient>
  <linearGradient id="fadeg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <mask id="floorfade"><rect x="0" y="{hz}" width="{W}" height="{H-hz}" fill="url(#fadeg)"/></mask>
  <clipPath id="floorclip"><rect x="0" y="{hz}" width="{W}" height="{H-hz}"/></clipPath>
  <clipPath id="sunclip"><rect x="0" y="0" width="{W}" height="{hz}"/></clipPath>
  <clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <style>.tw {{ fill:#cfe9ff; animation: tw 4s ease-in-out infinite }} @keyframes tw {{ 0%,100% {{ opacity:.1 }} 50% {{ opacity:.9 }} }}</style>
</defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars(rng, W, H, 60, ymax=hz-10)}
<g clip-path="url(#sunclip)" filter="url(#glow)"><circle cx="{sun_cx}" cy="{hz}" r="{sun_r}" fill="url(#sun)"><animate attributeName="cy" values="{hz+8};{hz-6};{hz+8}" dur="8s" repeatCount="indefinite"/></circle>{stripes}</g>
{grid}
<text x="{W/2}" y="56" text-anchor="middle" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="4" fill="#fff" filter="url(#glow)">THANKS FOR VISITING</text>
<text x="{W/2}" y="84" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{CYAN}">// let's build intelligent systems together</text>
</g>
</svg>'''


if __name__ == "__main__":
    o = sys.argv[1]
    open(f"{o}/terminal.svg", "w").write(terminal())
    open(f"{o}/tech-orbit.svg", "w").write(tech_orbit())
    open(f"{o}/divider.svg", "w").write(ecg())
    open(f"{o}/footer.svg", "w").write(footer())
    secs = [("01", "WHOAMI", "// the human behind the commits", CYAN),
            ("02", "FEATURED WORK", "// research, products and experiments", PINK),
            ("03", "TECH UNIVERSE", "// tools orbiting my daily work", VIOLET),
            ("04", "GITHUB ANALYTICS", "// live numbers, auto-updated", GREEN),
            ("05", "CONNECT", "// research, internships and freelance", AMBER)]
    for num, t, s, c in secs:
        open(f"{o}/section-{num}.svg", "w").write(section(num, t, s, c))


# ───────────────────────── experience timeline ─────────────────────────
def experience(items):
    COL = {"cyan": CYAN, "violet": VIOLET, "pink": PINK, "green": GREEN, "amber": AMBER}
    groups = [("tech", "TECH & RESEARCH", CYAN, 24), ("leadership", "LEADERSHIP & CREATIVE", PINK, 664)]
    ih = 96
    n = max(sum(1 for i in items if i["group"] == g) for g, *_ in groups)
    H = 110 + n * ih - 4
    out = []
    for gi, (g, label, gc, x0) in enumerate(groups):
        rows = [i for i in items if i["group"] == g]
        lx = x0 + 22
        out.append(f'<text x="{x0}" y="46" font-family="{MONO}" font-size="15" font-weight="700" letter-spacing="3" fill="{gc}">{esc(label)}</text>'
                   f'<line x1="{x0}" y1="60" x2="{x0+592}" y2="60" stroke="{gc}" stroke-opacity=".25"/>')
        if rows:
            y_end = 110 + (len(rows) - 1) * ih
            out.append(f'<line x1="{lx}" y1="110" x2="{lx}" y2="{y_end}" stroke="{gc}" stroke-opacity=".35" stroke-width="2"/>'
                       f'<line x1="{lx}" y1="110" x2="{lx}" y2="{y_end}" stroke="{gc}" stroke-width="2.5" stroke-dasharray="40 {y_end}" filter="url(#g)">'
                       f'<animate attributeName="stroke-dashoffset" values="40;-{y_end}" dur="{3 + gi}s" repeatCount="indefinite"/></line>')
        for k, it in enumerate(rows):
            y = 110 + k * ih
            c = COL.get(it.get("accent", "cyan"), CYAN)
            out.append(
                f'<circle cx="{lx}" cy="{y}" r="11" fill="{c}" fill-opacity=".15"><animate attributeName="r" values="8;14;8" begin="{k*0.35:.2f}s" dur="2.4s" repeatCount="indefinite"/></circle>'
                f'<circle cx="{lx}" cy="{y}" r="6" fill="{c}" filter="url(#g)"/>'
                f'<rect x="{lx+24}" y="{y-41}" width="{592-46}" height="{ih-14}" rx="12" fill="#0f1733" stroke="{c}" stroke-opacity=".35"/>'
                f'<text x="{lx+42}" y="{y-15}" font-family="{SANS}" font-size="18" font-weight="700" fill="{TEXT}">{esc(it["role"])}</text>'
                f'<text x="{x0+592-14}" y="{y-15}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{c}">{esc(it["dates"])}</text>'
                f'<text x="{lx+42}" y="{y+6}" font-family="{MONO}" font-size="13" fill="{c}">{esc(it["org"])}</text>'
                f'<text x="{lx+42}" y="{y+27}" font-family="{SANS}" font-size="14" fill="{MUTED}">{esc(it["line"])}</text>')
    return f'''{svg_open(W, H)}
<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="#0a0f1e"/>
{"".join(out)}</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="{VIOLET}" stroke-opacity=".4"/>
</svg>'''


# ───────────────────────── sub-headings, certificates, coursework chips ─────────────────────────
SUBHEADS = {
    "shipped": ("SHIPPED & LIVE", GREEN), "building": ("CURRENTLY BUILDING", AMBER), "next": ("COMING NEXT", VIOLET),
    "board": ("PROJECT BOARD", CYAN), "recent": ("RECENTLY UPDATED", GREEN), "certs": ("CERTIFICATIONS", AMBER),
    "coursework": ("COURSEWORK", CYAN), "sweeper": ("BUG SWEEPER · PLAY IT RIGHT HERE", PINK),
}


def subhead(key):
    title, c = SUBHEADS[key]
    H = 56
    tw = len(title) * 15 + 40
    return f'''{svg_open(W, H)}
<defs><linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="{f(tw)}" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="{c}" stop-opacity=".7"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>
<filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect x="4" y="16" width="5" height="26" rx="2.5" fill="{c}" filter="url(#g)"><animate attributeName="opacity" values=".5;1;.5" dur="2s" repeatCount="indefinite"/></rect>
<text x="22" y="37" font-family="{MONO}" font-size="19" font-weight="700" letter-spacing="3.5" fill="{c}">{esc(title)}</text>
<line x1="{f(tw)}" y1="30" x2="{W-4}" y2="30" stroke="url(#ln)" stroke-width="1.5"/>
<circle cx="{f(tw)}" cy="30" r="3.5" fill="{c}"><animate attributeName="cx" values="{f(tw)};{W-60};{f(tw)}" dur="7s" repeatCount="indefinite"/></circle>
</svg>'''


def certs(items):
    COL = {"cyan": CYAN, "violet": VIOLET, "pink": PINK, "green": GREEN, "amber": AMBER}
    cw, ch, gap = 604, 104, 24
    rows = (len(items) + 1) // 2
    H = 24 + rows * (ch + gap)
    out = []
    for i, it in enumerate(items):
        x = 24 + (i % 2) * (cw + gap)
        y = 24 + (i // 2) * (ch + gap)
        c = COL.get(it.get("accent", "cyan"), CYAN)
        name = it["name"]
        # wrap the name onto two lines if long
        words, l1, l2 = name.split(), "", ""
        for w_ in words:
            if len(l1) + len(w_) + 1 <= 44 and not l2:
                l1 = (l1 + " " + w_).strip()
            else:
                l2 = (l2 + " " + w_).strip()
        ty = y + (40 if l2 else 50)
        out.append(
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="#0f1733" stroke="{c}" stroke-opacity=".35"/>'
            # ribbon medal
            f'<g transform="translate({x+52} {y+52})" filter="url(#g)"><path d="M-10,8 L-16,34 L-6,28 L0,38 L4,12 Z M10,8 L16,34 L6,28 L0,38 L-4,12 Z" fill="{c}" fill-opacity=".55"/>'
            f'<circle r="20" fill="#0a0f1e" stroke="{c}" stroke-width="3"/><path d="M-8,0 L-2,6 L9,-6" stroke="{c}" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle r="26" fill="none" stroke="{c}" stroke-opacity=".5"><animate attributeName="r" values="22;30;22" begin="{i*0.5:.1f}s" dur="3s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0;.6" begin="{i*0.5:.1f}s" dur="3s" repeatCount="indefinite"/></circle></g>'
            f'<text x="{x+100}" y="{ty}" font-family="{SANS}" font-size="18" font-weight="700" fill="{TEXT}">{esc(l1)}</text>'
            + (f'<text x="{x+100}" y="{ty+23}" font-family="{SANS}" font-size="18" font-weight="700" fill="{TEXT}">{esc(l2)}</text>' if l2 else "")
            + f'<text x="{x+100}" y="{ty + (47 if l2 else 25)}" font-family="{MONO}" font-size="13" fill="{c}">{esc(it["issuer"])}</text>')
    return f'''{svg_open(W, H)}
<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="#0a0f1e"/>{"".join(out)}</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="{AMBER}" stroke-opacity=".35"/>
</svg>'''


def chip(label, c):
    w = int(len(label) * 9.2 + 64)
    H = 52
    return f'''{svg_open(w, H)}
<defs><filter id="g" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<style>.p {{ animation: p 2.6s ease-in-out infinite }} @keyframes p {{ 0%,100% {{ stroke-opacity:.35 }} 50% {{ stroke-opacity:.95 }} }}</style></defs>
<rect x="3" y="3" width="{w-6}" height="{H-6}" rx="23" fill="#0f1733"/>
<rect class="p" x="3" y="3" width="{w-6}" height="{H-6}" rx="23" stroke="{c}" stroke-width="2" filter="url(#g)"/>
<path d="M24,18 h10 l3,4 h9 v12 h-22 z" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>
<text x="56" y="32" font-family="{SANS}" font-size="15.5" font-weight="600" fill="{TEXT}">{esc(label)}</text>
</svg>'''
