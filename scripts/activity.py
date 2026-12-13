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


def recent_block(repos):
    rows = []
    for r in repos:
        if r.get("fork") or r.get("private") or r["name"].lower() in SKIP:
            continue
        d = (r.get("description") or "").replace("|", "/").strip()
        d = d if len(d) <= 90 else d[:87] + "…"
        when = r["pushed_at"][:10]
        lang = f'`{r["language"]}`' if r.get("language") else ""
        rows.append(f'| [{r["name"]}]({r["html_url"]}) | {d} | {lang} | {when} |')
        if len(rows) == 5:
            break
    if not rows:
        return None
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    return ("| Repository | What it is | Language | Last update |\n|:--|:--|:-:|:-:|\n" + "\n".join(rows)
            + f"\n\n<sub>Updated automatically every day · last refresh {stamp}</sub>")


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
