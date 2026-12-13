"""Self-updating README parts: highlights strip and "Recently shipped" list.

Highlights are counted from projects.json. The recent list comes from the GitHub
API (public repos only) when GITHUB_TOKEN is available, as in the daily workflow;
if the API can't be reached, the previous list is kept unchanged.
"""
import json, os, re, urllib.request, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
USER = "Hidayatullahsattarkhail"
SKIP = {USER.lower(), "macos-sonoma-iso"}


def highlights(projects):
    shipped = sum(p["status"] == "shipped" for p in projects)
    building = sum(p["status"] == "in-progress" for p in projects)
    live = sum(1 for p in projects if "hf.space" in (p.get("link") or "") or "huggingface.co/spaces" in (p.get("link") or ""))
    research = sum("RESEARCH" in p.get("kicker", "") for p in projects)
    cells = [(live, "live AI demos", "00f5ff"), (shipped, "projects shipped", "00ff88"), (building, "in progress", "ffb020")]
    if research > 1:
        cells.insert(1, (research, "research projects", "7b2fff"))
    badges = "\n".join(f'  <img src="https://img.shields.io/badge/{n}-{label.replace(" ", "_")}-{c}?style=for-the-badge&labelColor=0a0f1e"/>' for n, label, c in cells)
    return f'<p align="center">\n{badges}\n</p>'


def fetch_recent():
    token = os.environ.get("GITHUB_TOKEN")
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=20&type=owner",
                                 headers={"Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


DESCRIPTIONS = {  # used when a repo has no description on GitHub
    "sctrel-website": "SCTREL research demo: synthetic CT from MRI, in the browser",
    "sattarkhail": "Personal AI and machine learning portfolio website",
    "clinic-management-system": "Clinic management system (in planning)",
    "hidayats-ai-canvas": "Earlier version of my portfolio website",
}
LANG = {"Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "HTML": "#e34c26", "CSS": "#663399",
        "C++": "#f34b7d", "C": "#555555", "Jupyter Notebook": "#DA5B0B", "Java": "#b07219", "Go": "#00ADD8"}


def pick(repos):
    out = []
    for r in repos:
        if r.get("fork") or r.get("private") or r["name"].lower() in SKIP:
            continue
        out.append(r)
        if len(out) == 5:
            break
    return out


def recent_svg(rows):
    import sys
    sys.path.insert(0, HERE)
    from common import svg_open, f, CYAN, VIOLET, PINK, GREEN, AMBER, TEXT, MUTED, SANS, MONO
    W, rh, top = 1280, 74, 70
    H = top + len(rows) * rh + 24
    acc = [CYAN, PINK, GREEN, AMBER, VIOLET]

    def esc(t):
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    body = []
    for i, r in enumerate(rows):
        y = top + i * rh
        c = acc[i % len(acc)]
        name = r["name"]
        desc = (r.get("description") or "").strip() or DESCRIPTIONS.get(name.lower(), "")
        desc = desc if len(desc) <= 78 else desc[:75].rstrip() + "…"
        d = datetime.date.fromisoformat(r["pushed_at"][:10])
        when = d.strftime("%b %d, %Y").replace(" 0", " ")
        lang = r.get("language") or ""
        lc = LANG.get(lang, MUTED)
        body.append(
            f'<rect x="24" y="{y}" width="{W-48}" height="{rh-12}" rx="14" fill="#0f1733" stroke="{c}" stroke-opacity=".3"/>'
            f'<rect x="24" y="{y}" width="5" height="{rh-12}" rx="2.5" fill="{c}"/>'
            f'<circle cx="62" cy="{y+31}" r="9" fill="{c}" fill-opacity=".18"><animate attributeName="r" values="7;12;7" begin="{i*0.4:.1f}s" dur="2.4s" repeatCount="indefinite"/></circle>'
            f'<circle cx="62" cy="{y+31}" r="5" fill="{c}" filter="url(#g)"/>'
            f'<text x="90" y="{y+27}" font-family="{SANS}" font-size="19" font-weight="700" fill="{TEXT}">{esc(name)}</text>'
            f'<text x="90" y="{y+49}" font-family="{SANS}" font-size="14" fill="{MUTED}">{esc(desc)}</text>'
            + (f'<circle cx="{W-300}" cy="{y+31}" r="6" fill="{lc}"/><text x="{W-286}" y="{y+36}" font-family="{MONO}" font-size="14" fill="{TEXT}">{esc(lang)}</text>' if lang else "")
            + f'<text x="{W-48}" y="{y+36}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{c}">{when}</text>')
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%b %d, %Y").replace(" 0", " ")
    return f'''{svg_open(W, H)}
<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<style>.live {{ animation: l 1.4s ease-in-out infinite }} @keyframes l {{ 0%,100% {{ opacity:.35 }} 50% {{ opacity:1 }} }}</style></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="#0a0f1e"/>
<circle class="live" cx="40" cy="36" r="6" fill="{GREEN}"/>
<text x="56" y="42" font-family="{MONO}" font-size="15" font-weight="700" letter-spacing="3" fill="{GREEN}">LIVE FROM MY REPOS</text>
<text x="{W-48}" y="42" text-anchor="end" font-family="{MONO}" font-size="13" fill="{MUTED}">auto-refreshed daily · {stamp}</text>
{"".join(body)}</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="{VIOLET}" stroke-opacity=".4"/>
</svg>'''


def recent_block(repos):
    rows = pick(repos)
    if not rows:
        return None
    open(os.path.join(ROOT, "assets", "recent.svg"), "w", encoding="utf-8").write(recent_svg(rows))
    return (f'<p align="center">\n  <a href="https://github.com/{USER}?tab=repositories"><img src="assets/recent.svg" width="100%" '
            f'alt="Recently updated repositories: ' + ", ".join(r["name"] for r in rows) + '"/></a>\n</p>')


def sub(s, tag, block):
    return re.sub(rf"(<!-- {tag}:START -->).*?(<!-- {tag}:END -->)", lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), s, flags=re.S)


def render(repos=None):
    projects = json.load(open(os.path.join(ROOT, "projects.json"), encoding="utf-8"))["projects"]
    rp = os.path.join(ROOT, "README.md")
    s = open(rp, encoding="utf-8").read()
    s = sub(s, "HIGHLIGHTS", highlights(projects))
    if repos is None:
        try:
            repos = fetch_recent()
        except Exception as e:  # keep the last good list
            print("recent repos not refreshed:", e)
    if repos:
        block = recent_block(repos)
        if block:
            s = sub(s, "RECENT", block)
    open(rp, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    render()
