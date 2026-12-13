"""Animated 3D-styled project cards (620x400 each)."""
import math, random, re
from common import *

CW, CH = 620, 400
VH = 196  # visual area height


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def card(slug, accent, accent2, kicker, title, lines, tags, badge, visual):
    pills, x = [], 28
    for t in tags:
        w = len(t) * 7.6 + 22
        pills.append(f'<rect x="{f(x)}" y="344" width="{f(w)}" height="26" rx="13" fill="{accent}" fill-opacity=".1" stroke="{accent}" stroke-opacity=".45"/>'
                     f'<text x="{f(x+11)}" y="361.5" font-family="{MONO}" font-size="12.5" fill="{TEXT}">{esc(t)}</text>')
        x += w + 8
    desc = "".join(f'<text x="28" y="{290 + i*22}" font-family="{SANS}" font-size="15" fill="{MUTED}">{esc(l)}</text>' for i, l in enumerate(lines))
    bw = len(badge) * 7.8 + 30
    return f'''{svg_open(CW, CH)}
<defs>
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
  <linearGradient id="vbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f1530"/><stop offset="1" stop-color="#090d1c"/></linearGradient>
  <radialGradient id="halo" cx="50%" cy="55%" r="60%"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
  <clipPath id="cc"><rect width="{CW}" height="{CH}" rx="20"/></clipPath>
  <clipPath id="vc"><rect x="14" y="14" width="{CW-28}" height="{VH}" rx="14"/></clipPath>
  <filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <style>
    .run {{ stroke-dasharray: 220 1800; animation: run 6s linear infinite; }}
    @keyframes run {{ to {{ stroke-dashoffset: -2020; }} }}
    .pulse {{ animation: pulse 2s ease-in-out infinite; }}
    @keyframes pulse {{ 0%,100% {{ opacity:.45 }} 50% {{ opacity:1 }} }}
  </style>
</defs>
<g clip-path="url(#cc)">
  <rect width="{CW}" height="{CH}" fill="#0a0f1e"/>
  <rect x="14" y="14" width="{CW-28}" height="{VH}" rx="14" fill="url(#vbg)"/>
  <g clip-path="url(#vc)">
    <rect x="14" y="14" width="{CW-28}" height="{VH}" fill="url(#halo)"/>
    {visual}
  </g>
  <rect x="14.5" y="14.5" width="{CW-29}" height="{VH-1}" rx="14" stroke="{accent}" stroke-opacity=".18"/>
  <text x="28" y="240" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="{accent}">{esc(kicker)}</text>
  <text x="28" y="268" font-family="{SANS}" font-size="25" font-weight="700" fill="{TEXT}">{esc(title)}</text>
  <g>
    <rect x="{f(CW-28-bw)}" y="224" width="{f(bw)}" height="26" rx="13" fill="{accent2}" fill-opacity=".14" stroke="{accent2}" stroke-opacity=".7"/>
    <circle class="pulse" cx="{f(CW-28-bw+14)}" cy="237" r="4" fill="{accent2}"/>
    <text x="{f(CW-28-bw+24)}" y="241.5" font-family="{MONO}" font-size="12" font-weight="700" fill="{accent2}">{esc(badge)}</text>
  </g>
  {desc}
  {"".join(pills)}
</g>
<rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="19.5" stroke="{accent}" stroke-opacity=".22"/>
<rect class="run" x="1" y="1" width="{CW-2}" height="{CH-2}" rx="19.5" stroke="url(#bd)" stroke-width="2" pathLength="2020"/>
</svg>'''


# ───────────────────────── visuals ─────────────────────────

def iso(x, y, z, ox, oy, s=1.0):
    """isometric projection"""
    return ox + (x - y) * 0.866 * s, oy + (x + y) * 0.5 * s - z * s


def slice_poly(ox, oy, z, w=86, d=86):
    pts = [iso(0, 0, z, ox, oy), iso(w, 0, z, ox, oy), iso(w, d, z, ox, oy), iso(0, d, z, ox, oy)]
    return " ".join(f"{f(a)},{f(b)}" for a, b in pts)


def vis_sctrel():
    out = []
    n = 7
    dur = 5
    # left: MRI stack (grey), right: synthetic CT stack (bone-bright)
    for side, ox, label, fill, stroke in [(0, 138, "MRI", "#5b6b88", "#9fb3d1"), (1, 472, "sCT", "#151a2c", "#ffffff")]:
        oy = 128
        for i in range(n):
            z = i * 11
            poly = slice_poly(ox - 37, oy - 40, z)
            cxx, cyy = iso(43, 43, z, ox - 37, oy - 40)
            if side == 0:
                out.append(f'<polygon points="{poly}" fill="{fill}" fill-opacity=".35" stroke="{stroke}" stroke-opacity=".7"/>'
                           f'<ellipse cx="{f(cxx)}" cy="{f(cyy)}" rx="26" ry="13" fill="#c9d6ea" fill-opacity=".35"/>')
            else:
                t0 = (i + 1) / (n + 2)
                kt = f"0;{t0:.3f};{t0+0.04:.3f};0.92;1"
                out.append(f'<g opacity=".15"><animate attributeName="opacity" values=".15;.15;1;1;.15" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                           f'<polygon points="{poly}" fill="#0b1226" stroke="{CYAN}" stroke-opacity=".8"/>'
                           f'<ellipse cx="{f(cxx)}" cy="{f(cyy)}" rx="27" ry="13.5" stroke="#f4f7ff" stroke-width="3" fill="#232c47"/>'
                           f'<ellipse cx="{f(cxx)}" cy="{f(cyy)}" rx="17" ry="8" fill="#3a4466"/></g>')
        out.append(f'<text x="{ox}" y="196" text-anchor="middle" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{MUTED}">{label}</text>')
    # scanning plane over left stack
    y0, y1 = 112, 46
    out.append(f'<g filter="url(#gl)"><polygon points="{slice_poly(101, 88, 0, 86, 86)}" fill="{CYAN}" fill-opacity=".18" stroke="{CYAN}" stroke-width="1.5">'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -{y0-y1};0 -{y0-y1};0 0" keyTimes="0;.8;.92;1" dur="{dur}s" repeatCount="indefinite"/></polygon></g>')
    # network in the middle
    mid = []
    layers = [3, 5, 5, 3]
    xs = [255, 285, 315, 345]
    nodes = []
    for li, (cnt, xx) in enumerate(zip(layers, xs)):
        col = []
        for j in range(cnt):
            yy = 105 + (j - (cnt - 1) / 2) * 20
            col.append((xx, yy))
        nodes.append(col)
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                mid.append(f'<line x1="{p[0]}" y1="{f(p[1])}" x2="{q[0]}" y2="{f(q[1])}" stroke="{VIOLET}" stroke-opacity=".35"/>')
    for li, col in enumerate(nodes):
        for p in col:
            mid.append(f'<circle cx="{p[0]}" cy="{f(p[1])}" r="4.5" fill="{VIOLET}"><animate attributeName="fill" values="{VIOLET};{CYAN};{VIOLET}" begin="{li*0.35:.2f}s" dur="1.6s" repeatCount="indefinite"/></circle>')
    # signal particles flowing
    for k in range(5):
        mid.append(f'<circle r="3" fill="{PINK}" filter="url(#gl)"><animateMotion dur="1.8s" begin="{k*0.36:.2f}s" repeatCount="indefinite" path="M205,105 C240,{80+k*12} 330,{130-k*12} 395,105"/></circle>')
    out.append("".join(mid))
    out.append(f'<text x="300" y="196" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{VIOLET}">2.5D U-Net++</text>')
    return "".join(out)


def vis_pneumo():
    out = []
    cx, top = 200, 30
    # torso + ribs
    out.append(f'<path d="M{cx-120},205 C{cx-125},120 {cx-95},45 {cx},34 C{cx+95},45 {cx+125},120 {cx+120},205" stroke="#7d8bb0" stroke-opacity=".35" stroke-width="2"/>')
    for i in range(7):
        y = 70 + i * 18
        w = 70 + i * 6
        out.append(f'<path d="M{cx-8},{y} C{cx-40},{y-8} {cx-w},{y} {cx-w-6},{y+22}" stroke="#b7c3e0" stroke-opacity=".28" stroke-width="3" stroke-linecap="round"/>'
                   f'<path d="M{cx+8},{y} C{cx+40},{y-8} {cx+w},{y} {cx+w+6},{y+22}" stroke="#b7c3e0" stroke-opacity=".28" stroke-width="3" stroke-linecap="round"/>')
    out.append(f'<rect x="{cx-6}" y="40" width="12" height="160" rx="5" fill="#c7d2ec" fill-opacity=".22"/>')
    # lungs
    out.append(f'<path d="M{cx-16},62 C{cx-60},58 {cx-100},120 {cx-92},190 L{cx-20},190 Z" fill="#1d2948" stroke="#8fa6d6" stroke-opacity=".5"/>'
               f'<path d="M{cx+16},62 C{cx+60},58 {cx+100},120 {cx+92},190 L{cx+20},190 Z" fill="#1d2948" stroke="#8fa6d6" stroke-opacity=".5"/>')
    # grad-cam heat blob
    out.append('<defs><radialGradient id="cam"><stop offset="0" stop-color="#ff2b2b" stop-opacity=".95"/><stop offset=".35" stop-color="#ffb020" stop-opacity=".7"/>'
               '<stop offset=".7" stop-color="#00ff88" stop-opacity=".25"/><stop offset="1" stop-color="#00f5ff" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<ellipse cx="{cx+55}" cy="150" rx="46" ry="38" fill="url(#cam)"><animate attributeName="opacity" values=".35;1;.35" dur="2.6s" repeatCount="indefinite"/>'
               f'<animate attributeName="rx" values="38;50;38" dur="2.6s" repeatCount="indefinite"/></ellipse>')
    # scanline
    out.append(f'<g><rect x="60" y="30" width="280" height="2" fill="{GREEN}" filter="url(#gl)"/><rect x="60" y="10" width="280" height="20" fill="{GREEN}" fill-opacity=".07"/>'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;0 170;0 0" dur="4s" repeatCount="indefinite"/></g>')
    # readout panel
    px = 380
    out.append(f'<rect x="{px}" y="40" width="210" height="150" rx="10" fill="#0b1226" stroke="{GREEN}" stroke-opacity=".35"/>'
               f'<text x="{px+14}" y="64" font-family="{MONO}" font-size="12" fill="{MUTED}">model: DenseNet121</text>'
               f'<text x="{px+14}" y="84" font-family="{MONO}" font-size="12" fill="{MUTED}">explain: Grad-CAM</text>')
    for i, (lab, col, w) in enumerate([("NORMAL", CYAN, 46), ("PNEUMONIA", "#ff5a5a", 160)]):
        y = 108 + i * 38
        out.append(f'<text x="{px+14}" y="{y}" font-family="{MONO}" font-size="12" fill="{col}">{lab}</text>'
                   f'<rect x="{px+14}" y="{y+7}" width="180" height="8" rx="4" fill="#1a2340"/>'
                   f'<rect x="{px+14}" y="{y+7}" width="0" height="8" rx="4" fill="{col}">'
                   f'<animate attributeName="width" values="0;{w};{w};0" keyTimes="0;.35;.9;1" dur="4s" repeatCount="indefinite"/></rect>')
    return "".join(out)


def vis_social():
    out = []
    ox, oy = 300, 40
    cols, rows, s = 7, 4, 30
    rng = random.Random(5)
    dur = 6
    order = list(range(cols * rows)); rng.shuffle(order)
    colors = [PINK, "#1877f2", VIOLET, CYAN]
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * s, r * s
            top = [iso(x0, y0, 0, ox, oy), iso(x0 + s - 4, y0, 0, ox, oy), iso(x0 + s - 4, y0 + s - 4, 0, ox, oy), iso(x0, y0 + s - 4, 0, ox, oy)]
            pts = " ".join(f"{f(a)},{f(b)}" for a, b in top)
            out.append(f'<polygon points="{pts}" fill="#141c36" stroke="#2c3a66"/>')
    # blocks that rise up (posts being scheduled)
    for idx, cell in enumerate(order[:14]):
        r, c = divmod(cell, cols)
        x0, y0 = c * s + 3, r * s + 3
        w = s - 10
        h = 18
        col = colors[idx % 4]
        A = iso(x0, y0, h, ox, oy); B = iso(x0 + w, y0, h, ox, oy); C = iso(x0 + w, y0 + w, h, ox, oy); D = iso(x0, y0 + w, h, ox, oy)
        B0 = iso(x0 + w, y0, 0, ox, oy); C0 = iso(x0 + w, y0 + w, 0, ox, oy); D0 = iso(x0, y0 + w, 0, ox, oy)
        P = lambda *ps: " ".join(f"{f(a)},{f(b)}" for a, b in ps)
        t0 = idx / 16
        kt = f"0;{t0:.3f};{t0+0.06:.3f};.93;1"
        out.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0 -40;0 -40;0 0;0 0;0 0" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<polygon points="{P(D, C, C0, D0)}" fill="{col}" fill-opacity=".55"/>'
                   f'<polygon points="{P(B, C, C0, B0)}" fill="{col}" fill-opacity=".35"/>'
                   f'<polygon points="{P(A, B, C, D)}" fill="{col}"/></g>')
    # paper plane
    out.append(f'<g filter="url(#gl)"><path d="M0,0 L22,8 L0,16 L5,8 Z" fill="{TEXT}">'
               f'<animateMotion dur="4s" repeatCount="indefinite" rotate="auto" path="M40,170 C140,40 300,180 600,30"/></path></g>')
    for i, (lab, col) in enumerate([("Instagram", PINK), ("Facebook", "#1877f2")]):
        out.append(f'<circle cx="40" cy="{40+i*22}" r="5" fill="{col}"/><text x="52" y="{44+i*22}" font-family="{MONO}" font-size="12" fill="{MUTED}">{lab}</text>')
    return "".join(out)


def vis_os():
    out = []
    procs = [("P1", CYAN), ("P2", VIOLET), ("P3", PINK), ("P4", GREEN), ("P5", AMBER)]
    sched = [(0, 0, 3), (1, 3, 2), (2, 5, 4), (0, 9, 2), (3, 11, 3), (4, 14, 2), (2, 16, 2)]  # (proc, start, len)
    total = 18
    x0, x1, y0 = 80, 580, 46
    sx = (x1 - x0) / total
    dur = 7
    for i, (p, c) in enumerate(procs):
        y = y0 + i * 26
        out.append(f'<text x="44" y="{y+15}" font-family="{MONO}" font-size="12" fill="{c}">{p}</text>'
                   f'<line x1="{x0}" y1="{y+19}" x2="{x1}" y2="{y+19}" stroke="#1f2a4a"/>')
    for k in range(total + 1):
        x = x0 + k * sx
        out.append(f'<line x1="{f(x)}" y1="{y0-6}" x2="{f(x)}" y2="{y0+130}" stroke="#1a2442" stroke-dasharray="2 4"/>')
    for p, s, l in sched:
        y = y0 + p * 26
        ts, te = s / total * 0.85, (s + l) / total * 0.85
        out.append(f'<rect x="{f(x0+s*sx)}" y="{y}" width="0" height="18" rx="4" fill="{procs[p][1]}" fill-opacity=".85">'
                   f'<animate attributeName="width" values="0;0;{f(l*sx-2)};{f(l*sx-2)};0" keyTimes="0;{ts:.3f};{te:.3f};.95;1" dur="{dur}s" repeatCount="indefinite"/></rect>')
    out.append(f'<g><line x1="{x0}" y1="{y0-10}" x2="{x0}" y2="{y0+134}" stroke="{TEXT}" stroke-width="1.5" filter="url(#gl)"/>'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;{x1-x0} 0;{x1-x0} 0;0 0" keyTimes="0;.85;.95;1" dur="{dur}s" repeatCount="indefinite"/></g>')
    out.append(f'<text x="80" y="198" font-family="{MONO}" font-size="12" fill="{MUTED}">CPU · Round Robin (q=2)   Gantt timeline</text>')
    return "".join(out)


def vis_mirror():
    out = []
    # mirror frame
    out.append(f'<rect x="200" y="26" width="220" height="176" rx="18" stroke="{CYAN}" stroke-opacity=".5" fill="#0b1226"/>'
               f'<text x="216" y="50" font-family="{MONO}" font-size="12" fill="{MUTED}">09:41</text>'
               f'<text x="404" y="50" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">24°C ☀</text>')
    # hand skeleton: palm + 5 fingers, fingers curl and uncurl
    wx, wy = 310, 192
    fingers = [(-66, -70, 3), (-34, -118, 4), (0, -128, 4), (32, -118, 4), (62, -92, 4)]
    dur = 3
    pts_all = [f'<circle cx="{wx}" cy="{wy}" r="5" fill="{PINK}"/>']
    for fx, fy, nseg in fingers:
        base = (wx + fx * 0.45, wy + fy * 0.4)
        segs_open, segs_closed = [], []
        for k in range(1, nseg + 1):
            t = k / nseg
            segs_open.append((base[0] + fx * 0.55 * t, base[1] + fy * 0.6 * t))
            # curled: points fold back toward the palm
            ang = t * 2.2
            segs_closed.append((base[0] + fx * 0.25 * math.sin(ang) + fx * .08, base[1] + fy * 0.28 * math.sin(ang) * 0.9 + 14 * (1 - math.cos(ang))))
        chain_o = [base] + segs_open
        chain_c = [base] + segs_closed
        pts_all.append(f'<line x1="{wx}" y1="{wy}" x2="{f(base[0])}" y2="{f(base[1])}" stroke="{CYAN}" stroke-width="2"/>')
        for a in range(len(chain_o) - 1):
            v = lambda ch, i, j: f"{f(ch[i][j])}"
            pts_all.append(f'<line stroke="{CYAN}" stroke-width="2" x1="{v(chain_o,a,0)}" y1="{v(chain_o,a,1)}" x2="{v(chain_o,a+1,0)}" y2="{v(chain_o,a+1,1)}">'
                           + "".join(f'<animate attributeName="{n}" values="{v(chain_o,i,j)};{v(chain_c,i,j)};{v(chain_o,i,j)}" dur="{dur}s" repeatCount="indefinite"/>'
                                     for n, i, j in [("x1", a, 0), ("y1", a, 1), ("x2", a + 1, 0), ("y2", a + 1, 1)]) + '</line>')
        for a in range(len(chain_o)):
            pts_all.append(f'<circle r="3.5" fill="{PINK}" cx="{f(chain_o[a][0])}" cy="{f(chain_o[a][1])}">'
                           f'<animate attributeName="cx" values="{f(chain_o[a][0])};{f(chain_c[a][0])};{f(chain_o[a][0])}" dur="{dur}s" repeatCount="indefinite"/>'
                           f'<animate attributeName="cy" values="{f(chain_o[a][1])};{f(chain_c[a][1])};{f(chain_o[a][1])}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    out.append(f'<g filter="url(#gl)">{"".join(pts_all)}</g>')
    # gesture label swap
    for i, lab in enumerate(["✋ OPEN · next", "✊ FIST · select"]):
        out.append(f'<text x="455" y="{110}" font-family="{MONO}" font-size="12" fill="{GREEN}" opacity="{1-i}">'
                   f'<animate attributeName="opacity" values="{"1;0;1" if i==0 else "0;1;0"}" keyTimes="0;.5;1" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>{lab}</text>')
    # voice wave
    for i in range(14):
        h = 6 + (i * 7) % 18
        out.append(f'<rect x="{40+i*9}" y="{110-h/2}" width="5" height="{h}" rx="2.5" fill="{VIOLET}">'
                   f'<animate attributeName="height" values="{h};{h*2.2:.0f};{h}" begin="{i*0.07:.2f}s" dur=".9s" repeatCount="indefinite"/>'
                   f'<animate attributeName="y" values="{110-h/2};{110-h*1.1:.0f};{110-h/2}" begin="{i*0.07:.2f}s" dur=".9s" repeatCount="indefinite"/></rect>')
    out.append(f'<text x="40" y="150" font-family="{MONO}" font-size="12" fill="{MUTED}">"hey mirror…"</text>')
    return "".join(out)


def vis_notify():
    out = []
    # tilted notebook page (3D via skew)
    out.append('<g transform="translate(150 22) skewX(-8)">')
    out.append(f'<rect width="320" height="178" rx="10" fill="#0f1733" stroke="{AMBER}" stroke-opacity=".45"/>'
               f'<line x1="96" y1="12" x2="96" y2="134" stroke="{AMBER}" stroke-opacity=".5"/>'
               f'<line x1="10" y1="134" x2="310" y2="134" stroke="{AMBER}" stroke-opacity=".5"/>'
               f'<text x="14" y="30" font-family="{MONO}" font-size="11" fill="{AMBER}">CUES</text>'
               f'<text x="108" y="30" font-family="{MONO}" font-size="11" fill="{AMBER}">NOTES</text>'
               f'<text x="14" y="152" font-family="{MONO}" font-size="11" fill="{AMBER}">SUMMARY</text>')
    dur = 6
    lines = [(14, 52, 64), (14, 76, 54), (14, 100, 70),
             (108, 52, 190), (108, 68, 160), (108, 84, 175), (108, 100, 120), (108, 116, 150),
             (76, 152, 220), (14, 168, 260)]
    for i, (x, y, w) in enumerate(lines):
        t0 = i / (len(lines) + 2)
        t1 = t0 + 0.07
        out.append(f'<rect x="{x}" y="{y-5}" width="0" height="5" rx="2.5" fill="{TEXT}" fill-opacity=".55">'
                   f'<animate attributeName="width" values="0;0;{w};{w};0" keyTimes="0;{t0:.3f};{t1:.3f};.95;1" dur="{dur}s" repeatCount="indefinite"/></rect>')
    out.append('</g>')
    # feynman gap bubbles
    for i, (x, y, q) in enumerate([(520, 70, "Why?"), (540, 120, "How?"), (505, 168, "Gap!")]):
        out.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{.3+i*.15:.2f};{.38+i*.15:.2f};.95;1" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<rect x="{x-30}" y="{y-18}" width="62" height="26" rx="13" fill="{PINK}" fill-opacity=".15" stroke="{PINK}"/>'
                   f'<text x="{x+1}" y="{y}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{PINK}">{q}</text></g>')
    # sparkle
    out.append(f'<path d="M80,60 l5,15 15,5 -15,5 -5,15 -5,-15 -15,-5 15,-5z" fill="{AMBER}" filter="url(#gl)">'
               f'<animateTransform attributeName="transform" type="rotate" values="0 80 80;180 80 80;360 80 80" dur="6s" repeatCount="indefinite"/></path>')
    return "".join(out)



def vis_pactflow():
    """Escrow shield: coin drops into a locked vault, AI check passes, Face ID releases it."""
    E, M = "#10b981", "#34d399"
    out = []
    # shield vault
    out.append(f'<g transform="translate(150 112)"><path d="M0,-78 L62,-54 L62,8 C62,48 32,70 0,84 C-32,70 -62,48 -62,8 L-62,-54 Z" fill="#0b1f17" stroke="{E}" stroke-width="3" filter="url(#gl)"/>'
               f'<rect x="-22" y="-8" width="44" height="36" rx="7" fill="none" stroke="{M}" stroke-width="3"/>'
               f'<path d="M-13,-8 v-12 a13,13 0 0 1 26,0 v12" fill="none" stroke="{M}" stroke-width="3"><animate attributeName="d" values="M-13,-8 v-12 a13,13 0 0 1 26,0 v12;M-13,-8 v-12 a13,13 0 0 1 26,0 v12;M-13,-8 v-22 a13,13 0 0 1 26,0 v6;M-13,-8 v-12 a13,13 0 0 1 26,0 v12" keyTimes="0;.62;.75;1" dur="6s" repeatCount="indefinite"/></path>'
               f'<circle cx="0" cy="10" r="4" fill="{M}"/></g>')
    # coin falling into the vault
    out.append(f'<g filter="url(#gl)"><circle cx="150" r="11" fill="{AMBER}"><animate attributeName="cy" values="-10;-10;112;112" keyTimes="0;.05;.28;1" dur="6s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="1;1;1;0;0" keyTimes="0;.05;.28;.3;1" dur="6s" repeatCount="indefinite"/></circle></g>')
    # steps
    steps = [("🔐", "Passkey sign-in"), ("🤖", "AI checks the PR"), ("✅", "Score 100/100 · PASS"), ("💸", "Face ID release")]
    for i, (ic, t) in enumerate(steps):
        y = 46 + i * 38
        a = 0.15 + i * 0.17
        out.append(f'<g opacity=".25"><animate attributeName="opacity" values=".25;.25;1;1;.25" keyTimes="0;{a:.2f};{a+.06:.2f};.95;1" dur="6s" repeatCount="indefinite"/>'
                   f'<rect x="270" y="{y-20}" width="300" height="30" rx="15" fill="#0b1f17" stroke="{E}" stroke-opacity=".6"/>'
                   f'<text x="286" y="{y}" font-family="{SANS}" font-size="14" fill="{TEXT}">{ic}  {t}</text></g>')
    # released coin flies out
    out.append(f'<g filter="url(#gl)"><circle r="9" fill="{AMBER}" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.8;.82;.97;1" dur="6s" repeatCount="indefinite"/>'
               f'<animateMotion dur="6s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;.8;.97;1" calcMode="linear" path="M150,112 C220,30 480,20 590,186"/></circle></g>')
    return "".join(out)


def vis_generic():
    """Rotating wireframe cube with a code glyph, for any new project."""
    import math
    pts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    edges = [(i, j) for i in range(8) for j in range(i + 1, 8) if sum(a != b for a, b in zip(pts[i], pts[j])) == 1]
    F, dur, cx, cy, R = 36, 10, 310, 112, 52
    fr = [[project(rot(p, 2 * math.pi * k / F, 0.5, 0.2), cx, cy, R) for p in pts] for k in range(F + 1)]
    A = f'dur="{dur}s" repeatCount="indefinite"'
    out = []
    for i, j in edges:
        ks = range(F + 1)
        out.append(f'<line stroke="{CYAN}" stroke-width="2" x1="{f(fr[0][i][0])}" y1="{f(fr[0][i][1])}" x2="{f(fr[0][j][0])}" y2="{f(fr[0][j][1])}">'
                   + "".join(f'<animate attributeName="{n}" values="{vals(fr[k][a][b] for k in ks)}" {A}/>' for n, a, b in [("x1", i, 0), ("y1", i, 1), ("x2", j, 0), ("y2", j, 1)]) + '</line>')
    out.append(f'<text x="{cx}" y="{cy+10}" text-anchor="middle" font-family="{MONO}" font-size="30" font-weight="700" fill="{PINK}" filter="url(#gl)">&lt;/&gt;</text>')
    return "".join(out)


VIS = {"pactflow": vis_pactflow, "sctrel": vis_sctrel, "pneumo": vis_pneumo, "social": vis_social, "os": vis_os,
       "mirror": vis_mirror, "notify": vis_notify, "generic": vis_generic}
COL = {"cyan": CYAN, "violet": VIOLET, "pink": PINK, "green": GREEN, "amber": AMBER, "red": "#ff5a5a"}


def build_cards(projects, outdir):
    for p in projects:
        if not p.get("featured"):
            continue
        vis = VIS.get(p.get("visual", "generic"), vis_generic)
        # start looping animations mid-cycle so the first frame is never empty
        v = vis()
        v = re.sub(r'<(animate|animateTransform|animateMotion)((?:(?!begin=)[^>])*?)repeatCount="indefinite"', r'<\1\2begin="-3s" repeatCount="indefinite"', v)
        vis = lambda v=v: v
        svg = card(p["slug"], COL[p.get("accent", "cyan")], COL[p.get("accent2", "violet")], p["kicker"], p["title"],
                   p["lines"], p["tags"], p["badge"], vis())
        open(f"{outdir}/card-{p['slug']}.svg", "w").write(svg)


if __name__ == "__main__":
    import sys, json
    data = json.load(open(sys.argv[1]))
    build_cards(data["projects"], sys.argv[2])
