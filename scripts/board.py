"""Animated project board: Shipped / In progress / Coming next."""
import sys, json
from common import *

W = 1280
COLS = [("shipped", "SHIPPED", GREEN, "✓"), ("in-progress", "IN PROGRESS", AMBER, "◐"), ("next", "COMING NEXT", VIOLET, "◇")]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def board(projects):
    groups = {k: [p for p in projects if p.get("status") == k] for k, *_ in COLS}
    ih, gap, top = 64, 12, 96
    n = max(len(v) for v in groups.values()) or 1
    H = top + n * (ih + gap) + 30
    cw, pad = 396, 22
    out = []
    order = 0
    for ci, (key, label, col, icon) in enumerate(COLS):
        x = pad + ci * (cw + 20)
        items = groups[key]
        out.append(f'<rect x="{x}" y="20" width="{cw}" height="{H-40}" rx="16" fill="#0c1226" stroke="{col}" stroke-opacity=".25"/>'
                   f'<circle cx="{x+26}" cy="52" r="6" fill="{col}"><animate attributeName="opacity" values=".4;1;.4" dur="2s" repeatCount="indefinite"/></circle>'
                   f'<text x="{x+42}" y="58" font-family="{MONO}" font-size="16" font-weight="700" letter-spacing="2.5" fill="{col}">{label}</text>'
                   f'<rect x="{x+cw-56}" y="38" width="36" height="26" rx="13" fill="{col}" fill-opacity=".15"/>'
                   f'<text x="{x+cw-38}" y="56" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{col}">{len(items)}</text>')
        for i, p in enumerate(items):
            y = top + i * (ih + gap)
            sub = p.get("short") or p.get("kicker", "")
            tags = " · ".join(p.get("tags", [])[:3])
            line = sub + "  ·  " + tags if tags and len(sub) + len(tags) + 5 <= 43 else sub
            line = line if len(line) <= 43 else line[:42] + "…"
            dash = ' stroke-dasharray="6 5"' if key == "next" else ""
            begin = f"{0.15 + order * 0.12:.2f}s"
            order += 1
            body = (f'<rect x="{x+14}" y="{y}" width="{cw-28}" height="{ih}" rx="11" fill="#111a35" stroke="{col}" stroke-opacity=".55"{dash}/>'
                    f'<text x="{x+30}" y="{y+26}" font-family="{MONO}" font-size="15" fill="{col}">{icon}</text>'
                    f'<text x="{x+52}" y="{y+26}" font-family="{SANS}" font-size="16" font-weight="700" fill="{TEXT}">{esc(p["title"])}</text>'
                    f'<text x="{x+52}" y="{y+48}" font-family="{MONO}" font-size="12" fill="{MUTED}">{esc(line)}</text>')
            if key == "in-progress":
                body += (f'<rect x="{x+14}" y="{y+ih-4}" width="{cw-28}" height="3" rx="1.5" fill="{col}" fill-opacity=".15"/>'
                         f'<rect x="{x+14}" y="{y+ih-4}" width="90" height="3" rx="1.5" fill="{col}">'
                         f'<animate attributeName="x" values="{x+14};{x+cw-104};{x+14}" dur="{2.4 + i*0.4:.1f}s" repeatCount="indefinite"/></rect>')
            if key == "next":
                body += f'<animate attributeName="opacity" values=".55;1;.55" dur="3s" repeatCount="indefinite"/>'
            out.append(f'<g>{body}</g>')
        if not items:
            out.append(f'<text x="{x+cw/2}" y="{top+36}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUTED}">nothing here yet</text>')
    return f'''{svg_open(W, H)}
<rect width="{W}" height="{H}" rx="18" fill="#080d1b"/>
{"".join(out)}
</svg>'''


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    open(sys.argv[2], "w").write(board(data["projects"]))
