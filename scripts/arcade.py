"""Neural Defender arcade section: teaser art, play button and high-score leaderboard.

The game itself lives in docs/index.html (served by GitHub Pages).
Players can post a score from the game-over screen; that opens an issue titled
"score|<points>|<epoch>", and the workflow calls:
    python scripts/arcade.py <issue-title> <github-login>
Run with no arguments to just redraw the art and the README section.
"""
import json, os, re, sys, random, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATE = os.path.join(ROOT, "game", "scores.json")
PLAY_URL = "https://hidayatullahsattarkhail.github.io/Hidayatullahsattarkhail/"
MAX_SCORE = 5_000_000


def load():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {"players": {}, "plays": 0}


def submit(state, title, login):
    m = re.fullmatch(r"score\|(\d{1,9})\|(\d{1,4})", title.strip())
    if not m:
        return False, "🤖 I couldn't read that score. Post it from the game-over screen in Neural Defender."
    pts, ep = int(m.group(1)), int(m.group(2))
    if pts > MAX_SCORE:
        return False, "🤖 That score is beyond what the model can represent. Nice try though. 😏"
    state["plays"] += 1
    p = state["players"].get(login, {"best": 0, "epoch": 0, "posts": 0})
    p["posts"] += 1
    new_best = pts > p["best"]
    if new_best:
        p["best"], p["epoch"] = pts, ep
        p["date"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    state["players"][login] = p
    ranked = sorted(state["players"].items(), key=lambda kv: -kv[1]["best"])
    rank = [u for u, _ in ranked].index(login) + 1
    lines = ["Your model has officially converged. 🧠", "Hidayat's bugs fear you now. 🐛", "Loss: 0.000. Legendary. 📉"]
    msg = (f"🏆 **Score posted!**\n\n{'🎉 New personal best: ' if new_best else 'Your best is still '}**{p['best']:,}** (epoch {p['epoch']}).\n"
           f"You're **#{rank}** on the leaderboard. {random.choice(lines)}\n\n[Play again]({PLAY_URL}) · [See the leaderboard](https://github.com/Hidayatullahsattarkhail)")
    return True, msg


def teaser_svg():
    """Animated mini scene of the game: ship strafing, lasers, bugs popping."""
    W, H = 1280, 400
    rng = random.Random(4)
    hz = 300
    out = []
    # grid floor
    for i in range(-18, 19):
        out.append(f'<line x1="640" y1="{hz}" x2="{640 + i*90}" y2="{H}" stroke="{VIOLET}" stroke-opacity=".5"/>')
    for i in range(7):
        vals_ = ";".join(f(hz + (H - hz) * (((i + k / 12) / 7) ** 2)) for k in range(13))
        out.append(f'<line x1="0" x2="{W}" y1="{hz}" y2="{hz}" stroke="{CYAN}" stroke-opacity=".35"><animate attributeName="y1" values="{vals_}" dur="2.4s" repeatCount="indefinite"/><animate attributeName="y2" values="{vals_}" dur="2.4s" repeatCount="indefinite"/></line>')
    # sun
    sun = (f'<g clip-path="url(#sky)"><circle cx="640" cy="{hz}" r="110" fill="url(#sun)" filter="url(#g)"/>'
           + "".join(f'<rect x="530" y="{hz-62+i*11}" width="220" height="{2+i*1.4:.1f}" fill="#140b33"/>' for i in range(6)) + '</g>')
    # ship path (strafe), 6s loop
    xs = [380, 560, 760, 900, 700, 480, 380]
    path_vals = ";".join(f"{x} 262" for x in xs)
    ship = (f'<g><animateTransform attributeName="transform" type="translate" values="{path_vals}" dur="6s" repeatCount="indefinite"/>'
            f'<path d="M0,-20 L17,14 L0,7 L-17,14 Z" fill="#0b1226" stroke="{CYAN}" stroke-width="2.5" filter="url(#g)"/>'
            f'<circle cx="0" cy="-3" r="3.5" fill="{PINK}"/><path d="M-6,13 L0,24 L6,13 Z" fill="{AMBER}"><animate attributeName="opacity" values="1;.4;1" dur=".2s" repeatCount="indefinite"/></path>'
            # lasers fired from the ship
            + "".join(f'<rect x="-1.5" y="-30" width="3" height="14" fill="#c8fdff" filter="url(#g)"><animate attributeName="y" values="-30;-300" begin="{k*0.25:.2f}s" dur=".5s" repeatCount="indefinite"/></rect>' for k in range(2))
            + '</g>')
    # bugs that descend and pop
    bugs = []
    for i in range(7):
        x = 330 + i * 100 + rng.uniform(-20, 20)
        d = rng.uniform(2.6, 4.2)
        b = rng.uniform(0, 3)
        col = [GREEN, PINK, AMBER][i % 3]
        label = ["", "NaN", "404"][i % 3]
        body = (f'<ellipse cx="0" cy="0" rx="10" ry="12" fill="#0b1226" stroke="{col}" stroke-width="2"/>'
                f'<path d="M-10,-2 L-17,-6 M-10,4 L-17,6 M10,-2 L17,-6 M10,4 L17,6 M-3,-12 L-7,-19 M3,-12 L7,-19" stroke="{col}" stroke-width="2"/>') if not label else \
               (f'<rect x="-22" y="-13" width="44" height="26" rx="6" fill="#0b1226" stroke="{col}" stroke-width="2"/>'
                f'<text x="0" y="5" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{col}">{label}</text>')
        bugs.append(f'<g filter="url(#g)"><animateTransform attributeName="transform" type="translate" values="{f(x)} 120;{f(x)} 250" begin="-{b:.2f}s" dur="{d:.2f}s" repeatCount="indefinite"/>'
                    f'<g><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.82;.84;1" begin="-{b:.2f}s" dur="{d:.2f}s" repeatCount="indefinite"/>{body}</g>'
                    f'<circle r="4" fill="none" stroke="{col}" stroke-width="3" opacity="0"><animate attributeName="r" values="4;4;30;30" keyTimes="0;.82;.95;1" begin="-{b:.2f}s" dur="{d:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;.82;.84;.97" begin="-{b:.2f}s" dur="{d:.2f}s" repeatCount="indefinite"/></circle></g>')
    return f'''{svg_open(W, H)}
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".7" stop-color="#140b33"/><stop offset="1" stop-color="#1c0f3f"/></linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
  <linearGradient id="tt" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
  <filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="sky"><rect width="{W}" height="{hz}"/></clipPath>
  <clipPath id="floor"><rect y="{hz}" width="{W}" height="{H-hz}"/></clipPath>
  <clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <style>.tw {{ fill:#cfe9ff; animation: tw 3s ease-in-out infinite }} @keyframes tw {{ 0%,100% {{ opacity:.15 }} 50% {{ opacity:.9 }} }}
  .blink {{ animation: bl 1.2s steps(1) infinite }} @keyframes bl {{ 50% {{ opacity:0 }} }}</style>
</defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{stars(rng, W, H, 70, ymax=hz)}
{sun}
<g clip-path="url(#floor)">{"".join(out)}</g>
<line x1="0" x2="{W}" y1="{hz}" y2="{hz}" stroke="{PINK}" stroke-width="1.5" filter="url(#g)"/>
{"".join(bugs)}
{ship}
<text x="640" y="74" text-anchor="middle" font-family="{SANS}" font-size="58" font-weight="900" letter-spacing="6" fill="url(#tt)" filter="url(#g)">NEURAL DEFENDER</text>
<text x="640" y="108" text-anchor="middle" font-family="{MONO}" font-size="16" letter-spacing="3" fill="{PINK}">defend the network from bugs, NaNs and 404s</text>
<g font-family="{MONO}" font-size="14" fill="{TEXT}">
  <text x="36" y="372">⚡ GPU BOOST · 🛡 DROPOUT · 🔱 ENSEMBLE · ☕ COFFEE</text>
  <text class="blink" x="{W-36}" y="372" text-anchor="end" fill="{GREEN}">● NO ACCOUNT NEEDED · PLAYS ON PHONE TOO</text>
</g>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="{VIOLET}" stroke-opacity=".6" stroke-width="1.5"/>
</svg>'''


def play_button_svg():
    W, H = 520, 110
    return f'''{svg_open(W, H)}
<defs><linearGradient id="bg" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<filter id="g" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<style>.p {{ animation: p 1.8s ease-in-out infinite; transform-origin: 260px 55px }} @keyframes p {{ 0%,100% {{ transform: scale(.97) }} 50% {{ transform: scale(1) }} }}</style></defs>
<g class="p"><rect x="14" y="14" width="{W-28}" height="{H-28}" rx="26" fill="url(#bg)" filter="url(#g)"/>
<path d="M150,38 L150,72 L178,55 Z" fill="#060a13"/>
<text x="198" y="66" font-family="{SANS}" font-size="32" font-weight="900" letter-spacing="5" fill="#060a13">PLAY NOW</text></g>
</svg>'''


def readme_block(state):
    ranked = sorted(state["players"].items(), key=lambda kv: -kv[1]["best"])[:10]
    medal = ["🥇", "🥈", "🥉"]
    if ranked:
        rows = "\n".join(f'| {medal[i] if i < 3 else i+1} | [@{u}](https://github.com/{u}) | **{p["best"]:,}** | {p["epoch"]} | {p.get("date", "")} |'
                         for i, (u, p) in enumerate(ranked))
        board = "| # | Player | High score | Epoch | Date |\n|:-:|:--|--:|:-:|:-:|\n" + rows
    else:
        board = "_No scores yet. Be the first name on the board._"
    return f'''<p align="center">
  <a href="{PLAY_URL}"><img src="assets/arcade-teaser.svg" width="100%" alt="Neural Defender: an arcade shooter you can play in the browser"/></a>
</p>

<p align="center">
  <a href="{PLAY_URL}"><img src="assets/arcade-play.svg" width="46%" alt="Play Neural Defender now"/></a>
</p>

<p align="center"><sub>Anyone can play, no account needed. Works with keyboard, mouse or touch. Want your name below? Hit <b>Post to leaderboard</b> after a game (needs a GitHub account).</sub></p>

<details>
<summary><b>🏆 Neural Defender leaderboard</b></summary>
<br/>

{board}

</details>'''


def render(state):
    A = os.path.join(ROOT, "assets")
    open(f"{A}/arcade-teaser.svg", "w", encoding="utf-8").write(teaser_svg())
    open(f"{A}/arcade-play.svg", "w", encoding="utf-8").write(play_button_svg())
    rp = os.path.join(ROOT, "README.md")
    s = open(rp, encoding="utf-8").read()
    s = re.sub(r"(<!-- GAME:START -->).*?(<!-- GAME:END -->)", lambda m: m.group(1) + "\n\n" + readme_block(state) + "\n\n" + m.group(2), s, flags=re.S)
    open(rp, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    state = load()
    if len(sys.argv) >= 3:
        ok, msg = submit(state, sys.argv[1], sys.argv[2].strip())
        os.makedirs(os.path.join(ROOT, "game"), exist_ok=True)
        open(os.path.join(ROOT, "game", "reply.md"), "w", encoding="utf-8").write(msg)
        if ok:
            json.dump(state, open(STATE, "w", encoding="utf-8"), indent=2)
    render(state)
