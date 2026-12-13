"""Rebuild every profile SVG and the README projects section from projects.json.

Run from the repo root:  python scripts/build.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import hero, cards, extras, board, playground, activity  # noqa: E402

A = os.path.join(ROOT, "assets")
os.makedirs(A, exist_ok=True)
data = json.load(open(os.path.join(ROOT, "projects.json"), encoding="utf-8"))
P = data["projects"]

# static art
open(f"{A}/hero.svg", "w", encoding="utf-8").write(hero.build())
open(f"{A}/terminal.svg", "w", encoding="utf-8").write(extras.terminal())
open(f"{A}/tech-orbit.svg", "w", encoding="utf-8").write(extras.tech_orbit())
open(f"{A}/divider.svg", "w", encoding="utf-8").write(extras.ecg())
open(f"{A}/footer.svg", "w", encoding="utf-8").write(extras.footer())
for num, t, s, c in [("01", "WHOAMI", "// the human behind the commits", extras.CYAN),
                     ("02", "EXPERIENCE", "// research, engineering and leadership", extras.GREEN),
                     ("03", "FEATURED WORK", "// research, products and experiments", extras.PINK),
                     ("04", "TECH UNIVERSE", "// tools orbiting my daily work", extras.VIOLET),
                     ("05", "GITHUB ANALYTICS", "// live numbers, auto-updated", extras.CYAN),
                     ("06", "ARCADE", "// my game, playable by anyone, right in the browser", extras.PINK),
                     ("07", "CONNECT", "// research, internships and freelance", extras.AMBER)]:
    open(f"{A}/section-{num}.svg", "w", encoding="utf-8").write(extras.section(num, t, s, c))

# data-driven art: remove stale cards, then redraw
for fn in os.listdir(A):
    if fn.startswith("card-"):
        os.remove(os.path.join(A, fn))
cards.build_cards(P, A)
open(f"{A}/project-board.svg", "w", encoding="utf-8").write(board.board(P))
EXP = json.load(open(os.path.join(ROOT, "experience.json"), encoding="utf-8"))["experience"]
open(f"{A}/experience.svg", "w", encoding="utf-8").write(extras.experience(EXP))
EXPD = json.load(open(os.path.join(ROOT, "experience.json"), encoding="utf-8"))
open(f"{A}/certifications.svg", "w", encoding="utf-8").write(extras.certs(EXPD.get("certifications", [])))
for k in extras.SUBHEADS:
    open(f"{A}/sub-{k}.svg", "w", encoding="utf-8").write(extras.subhead(k))
for fn in os.listdir(A):
    if fn.startswith("course-"):
        os.remove(os.path.join(A, fn))
CC = [extras.CYAN, extras.PINK, extras.GREEN, extras.AMBER, extras.VIOLET]
for i, c_ in enumerate(EXPD.get("coursework", [])):
    open(f"{A}/course-{c_['repo'].lower()}.svg", "w", encoding="utf-8").write(extras.chip(c_["name"], CC[i % len(CC)]))


# README projects section
def link(p):
    return p.get("link") or p.get("repo") or "https://github.com/Hidayatullahsattarkhail"


def card_rows(items):
    rows = []
    for i in range(0, len(items), 2):
        pair = items[i:i + 2]
        imgs = "\n".join(f'  <a href="{link(p)}"><img src="assets/card-{p["slug"]}.svg" width="49%" alt="{p["title"]}"/></a>' for p in pair)
        rows.append(f'<p align="center">\n{imgs}\n</p>')
    return "\n".join(rows)


feat = [p for p in P if p.get("featured")]
shipped = [p for p in feat if p["status"] == "shipped"]
building = [p for p in feat if p["status"] == "in-progress"]
nextup = [p for p in feat if p["status"] == "next"]
others = [p for p in P if not p.get("featured")]

parts = []
if shipped:
    parts.append('<img src="assets/sub-shipped.svg" width="100%" alt="Shipped and live"/>\n\n' + card_rows(shipped))
if building:
    parts.append('<img src="assets/sub-building.svg" width="100%" alt="Currently building"/>\n\n' + card_rows(building))
if nextup:
    parts.append('<img src="assets/sub-next.svg" width="100%" alt="Coming next"/>\n\n' + card_rows(nextup))
parts.append('<img src="assets/sub-board.svg" width="100%" alt="Project board"/>\n\n<p align="center"><img src="assets/project-board.svg" width="100%" alt="Project board: shipped, in progress, coming next"/></p>')
if others:
    icon = {"shipped": "🟢", "in-progress": "🛠️", "next": "🧭"}
    rows = "\n".join(
        f'| {icon.get(p["status"], "")} | ' + (f'[{p["title"]}]({p["link"]})' if p.get("link") else f'**{p["title"]}**')
        + f' | {p.get("short", "")} | ' + " ".join(f"`{t}`" for t in p.get("tags", [])) + " |"
        for p in others)
    parts.append("<details>\n<summary><b>📦 More projects & client work</b></summary>\n<br/>\n\n| | Project | What it is | Stack |\n|:-:|:--|:--|:--|\n" + rows + "\n\n</details>")

block = "\n\n".join(parts)
rp = os.path.join(ROOT, "README.md")
readme = open(rp, encoding="utf-8").read()
new = re.sub(r"(<!-- PROJECTS:START -->).*?(<!-- PROJECTS:END -->)",
             lambda m: m.group(1) + "\n\n" + block + "\n\n" + m.group(2), readme, flags=re.S)
open(rp, "w", encoding="utf-8").write(new)
playground.render()
activity.render()
print(f"built {len(os.listdir(A))} assets, {len(feat)} cards, {len(P)} projects")
