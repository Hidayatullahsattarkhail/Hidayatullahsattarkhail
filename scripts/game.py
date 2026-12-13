"""Rock-Paper-Scissors vs Hidayat's AI, played through GitHub issues.

The workflow calls:  python scripts/game.py <move> <github-login>
It updates game/state.json, redraws assets/game-board.svg, rewrites the README
between GAME:START and GAME:END, and writes the reply comment to game/reply.md.
Run with no arguments to just redraw the board and README.
"""
import json, os, random, re, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATE = os.path.join(ROOT, "game", "state.json")
REPO = "Hidayatullahsattarkhail/Hidayatullahsattarkhail"

MOVES = {"rock": "🪨", "paper": "📄", "scissors": "✂️"}
BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}

TAUNT_WIN = [  # the AI won
    "Trained on 10,000 epochs of your mistakes. 🤖",
    "Gradient descent says: you descended. 📉",
    "My loss function is fine. Yours just went up. 😎",
    "Even my validation set saw that coming.",
    "Beep boop. Humanity 0, transformers 1.",
    "I'd explain with Grad-CAM, but the heatmap is just you losing. 🔥",
]
TAUNT_LOSE = [  # the human won
    "Impossible… must be overfitting. Retraining. 😤",
    "You found an adversarial example. Respect. 🫡",
    "My confidence score was 99.7%. I'm filing a bug report.",
    "Fine. Enjoy it while my next epoch loads. ⏳",
    "Error 418: I'm a teapot, not a champion. ☕",
]
TAUNT_DRAW = [
    "Great minds think alike. Mine is just bigger. 🧠",
    "Draw. Our embeddings are suspiciously close.",
    "Tie. Let's call it a stable equilibrium. ⚖️",
]


def load():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {"human": 0, "ai": 0, "draw": 0, "players": {}, "recent": []}


def play(state, move, login, rng=random):
    ai = rng.choice(list(MOVES))
    if ai == move:
        res, line = "draw", rng.choice(TAUNT_DRAW)
        state["draw"] += 1
    elif BEATS[move] == ai:
        res, line = "win", rng.choice(TAUNT_LOSE)
        state["human"] += 1
    else:
        res, line = "lose", rng.choice(TAUNT_WIN)
        state["ai"] += 1
    p = state["players"].setdefault(login, {"w": 0, "l": 0, "d": 0, "streak": 0, "best": 0})
    if res == "win":
        p["w"] += 1; p["streak"] += 1; p["best"] = max(p["best"], p["streak"])
    elif res == "lose":
        p["l"] += 1; p["streak"] = 0
    else:
        p["d"] += 1
    state["recent"] = ([{"who": login, "move": move, "ai": ai, "res": res, "line": line,
                         "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")}] + state["recent"])[:5]
    return res, ai, line


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def board_svg(state):
    W, H = 1280, 340
    last = state["recent"][0] if state["recent"] else None
    total = state["human"] + state["ai"] + state["draw"]
    if last:
        verdict = {"win": ("HUMAN WINS", GREEN), "lose": ("AI WINS", PINK), "draw": ("DRAW", AMBER)}[last["res"]]
        last_txt = f'@{last["who"]} threw {last["move"].upper()} · AI threw {last["ai"].upper()}'
        quote = last["line"]
    else:
        verdict = ("WAITING FOR A CHALLENGER", CYAN)
        last_txt = "No games yet. Be the first human to try."
        quote = "I have never lost. Mostly because nobody has played me. 🤖"
    # robot head
    robot = f'''
<g transform="translate(640 150)">
  <line x1="0" y1="-92" x2="0" y2="-70" stroke="{CYAN}" stroke-width="3"/>
  <circle cx="0" cy="-98" r="7" fill="{PINK}"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>
  <rect x="-86" y="-70" width="172" height="130" rx="26" fill="#111a35" stroke="{CYAN}" stroke-width="2.5"/>
  <rect x="-98" y="-30" width="12" height="44" rx="5" fill="{VIOLET}"/><rect x="86" y="-30" width="12" height="44" rx="5" fill="{VIOLET}"/>
  <g fill="{CYAN}" filter="url(#g)">
    <rect x="-52" y="-38" width="32" height="32" rx="8"><animate attributeName="height" values="32;32;3;32;32" keyTimes="0;.46;.5;.54;1" dur="4s" repeatCount="indefinite"/>
      <animate attributeName="y" values="-38;-38;-23;-38;-38" keyTimes="0;.46;.5;.54;1" dur="4s" repeatCount="indefinite"/></rect>
    <rect x="20" y="-38" width="32" height="32" rx="8"><animate attributeName="height" values="32;32;3;32;32" keyTimes="0;.46;.5;.54;1" dur="4s" repeatCount="indefinite"/>
      <animate attributeName="y" values="-38;-38;-23;-38;-38" keyTimes="0;.46;.5;.54;1" dur="4s" repeatCount="indefinite"/></rect>
  </g>
  <g fill="{PINK}">{"".join(f'<rect x="{-50+i*13}" y="22" width="9" height="12" rx="2"><animate attributeName="height" values="4;16;4" begin="{i*0.09:.2f}s" dur=".7s" repeatCount="indefinite"/><animate attributeName="y" values="26;20;26" begin="{i*0.09:.2f}s" dur=".7s" repeatCount="indefinite"/></rect>' for i in range(8))}</g>
</g>'''

    def score(x, label, val, col, anchor):
        return (f'<text x="{x}" y="96" text-anchor="{anchor}" font-family="{MONO}" font-size="16" letter-spacing="3" fill="{col}">{label}</text>'
                f'<text x="{x}" y="176" text-anchor="{anchor}" font-family="{SANS}" font-size="84" font-weight="800" fill="{col}" filter="url(#g)">{val}</text>')

    return f'''{svg_open(W, H)}
<defs>
  <radialGradient id="bg" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#1a1046"/><stop offset="1" stop-color="{BG}"/></radialGradient>
  <filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <style>.blink {{ animation: b 1.1s steps(1) infinite }} @keyframes b {{ 50% {{ opacity:.25 }} }}</style>
</defs>
<g clip-path="url(#fr)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{score(250, "HUMANS", state["human"], GREEN, "middle")}
{score(1030, "HIDAYAT'S AI", state["ai"], PINK, "middle")}
<text x="250" y="212" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{MUTED}">draws: {state["draw"]} · games: {total}</text>
<text x="1030" y="212" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{MUTED}">model: rps-transformer-xl</text>
{robot}
<rect x="240" y="236" width="800" height="78" rx="14" fill="#0b1124" stroke="{verdict[1]}" stroke-opacity=".6"/>
<text class="blink" x="264" y="264" font-family="{MONO}" font-size="15" font-weight="700" letter-spacing="2" fill="{verdict[1]}">▶ {esc(verdict[0])}</text>
<text x="1016" y="264" text-anchor="end" font-family="{MONO}" font-size="13" fill="{MUTED}">{esc(last_txt)}</text>
<text x="264" y="296" font-family="{SANS}" font-size="17" fill="{TEXT}">“{esc(quote)}”</text>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" stroke="{VIOLET}" stroke-opacity=".5"/>
</svg>'''


def button_svg(move, color, emoji_path):
    W, H = 300, 96
    return f'''{svg_open(W, H)}
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#121a38"/><stop offset="1" stop-color="#0a0f1e"/></linearGradient>
<filter id="g" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<style>.p {{ animation: p 2.2s ease-in-out infinite }} @keyframes p {{ 0%,100% {{ stroke-opacity:.35 }} 50% {{ stroke-opacity:1 }} }}</style></defs>
<rect x="3" y="3" width="{W-6}" height="{H-6}" rx="22" fill="url(#bg)"/>
<rect class="p" x="3" y="3" width="{W-6}" height="{H-6}" rx="22" stroke="{color}" stroke-width="2.5" filter="url(#g)"/>
<g transform="translate(62 48)" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{emoji_path}</g>
<text x="112" y="44" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="2" fill="#ffffff">{move.upper()}</text>
<text x="112" y="68" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{color}">CLICK TO PLAY ▶</text>
</svg>'''


ICONS = {
    "rock": (CYAN, '<path d="M-22,10 L-24,-6 L-12,-20 L6,-22 L20,-10 L24,6 L12,20 L-10,20 Z"/><path d="M-12,-20 L-4,-2 L20,-10 M-4,-2 L-10,20 M-4,-2 L24,6" stroke-width="2"/>'),
    "paper": (GREEN, '<rect x="-18" y="-24" width="36" height="48" rx="4"/><line x1="-10" y1="-12" x2="10" y2="-12"/><line x1="-10" y1="-2" x2="10" y2="-2"/><line x1="-10" y1="8" x2="4" y2="8"/>'),
    "scissors": (PINK, '<circle cx="-12" cy="14" r="8"/><circle cx="12" cy="14" r="8"/><line x1="-7" y1="8" x2="14" y2="-24"/><line x1="7" y1="8" x2="-14" y2="-24"/>'),
}


def readme_block(state):
    def url(m):
        return (f"https://github.com/{REPO}/issues/new?title=rps%7C{m}"
                f"&body=Just+click+the+green+%22Create%22+button+below+to+throw+{m}.+The+AI+answers+in+about+a+minute+%F0%9F%A4%96")
    btns = "\n".join(f'  <a href="{url(m)}"><img src="assets/game-btn-{m}.svg" width="30%" alt="Play {m}"/></a>' for m in MOVES)
    ranked = sorted(state["players"].items(), key=lambda kv: (-kv[1]["w"], kv[1]["l"], -kv[1]["best"]))[:10]
    medal = ["🥇", "🥈", "🥉"]
    if ranked:
        rows = "\n".join(f'| {medal[i] if i < 3 else i+1} | [@{u}](https://github.com/{u}) | {p["w"]} | {p["l"]} | {p["d"]} | {p["best"]} 🔥 |'
                         for i, (u, p) in enumerate(ranked))
        board = "| # | Player | Wins | Losses | Draws | Best streak |\n|:-:|:--|:-:|:-:|:-:|:-:|\n" + rows
    else:
        board = "_No champions yet. The leaderboard is waiting for you._"
    recent = ""
    if state["recent"]:
        icon = {"win": "🟢", "lose": "🔴", "draw": "🟡"}
        recent = "\n\n**Recent matches**\n\n" + "\n".join(
            f'- {icon[r["res"]]} @{r["who"]} {MOVES[r["move"]]} vs {MOVES[r["ai"]]} AI: _{r["line"]}_' for r in state["recent"])
    return f'''<p align="center">
  <img src="assets/game-board.svg" width="100%" alt="Rock Paper Scissors scoreboard: humans vs Hidayat's AI"/>
</p>

<p align="center">
{btns}
</p>

<p align="center"><sub>Pick a move, then press <b>Create</b> on the page that opens. A GitHub Action plays the AI's move, replies with the result and updates this scoreboard. Needs a GitHub account.</sub></p>

<details>
<summary><b>🏆 Leaderboard</b></summary>
<br/>

{board}{recent}

</details>'''


def render(state):
    A = os.path.join(ROOT, "assets")
    open(f"{A}/game-board.svg", "w", encoding="utf-8").write(board_svg(state))
    for m, (col, path) in ICONS.items():
        open(f"{A}/game-btn-{m}.svg", "w", encoding="utf-8").write(button_svg(m, col, path))
    rp = os.path.join(ROOT, "README.md")
    s = open(rp, encoding="utf-8").read()
    s = re.sub(r"(<!-- GAME:START -->).*?(<!-- GAME:END -->)", lambda m: m.group(1) + "\n\n" + readme_block(state) + "\n\n" + m.group(2), s, flags=re.S)
    open(rp, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    state = load()
    if len(sys.argv) >= 3:
        move, login = sys.argv[1].strip().lower(), sys.argv[2].strip()
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        if move not in MOVES:
            open(os.path.join(ROOT, "game", "reply.md"), "w", encoding="utf-8").write(
                f"🤖 `{move}` is not a move I know. Try rock, paper or scissors from the profile buttons.")
            sys.exit(0)
        res, ai, line = play(state, move, login)
        json.dump(state, open(STATE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        head = {"win": "🎉 **You win!**", "lose": "💀 **The AI wins.**", "draw": "🤝 **Draw.**"}[res]
        p = state["players"][login]
        reply = (f"{head}\n\nYou threw {MOVES[move]} **{move}**, the AI threw {MOVES[ai]} **{ai}**.\n\n> 🤖 {line}\n\n"
                 f"Your record: **{p['w']}W · {p['l']}L · {p['d']}D** (best streak {p['best']}).\n"
                 f"Global score: Humans **{state['human']}**, AI **{state['ai']}**.\n\n"
                 f"[Play again or check the leaderboard](https://github.com/Hidayatullahsattarkhail)")
        open(os.path.join(ROOT, "game", "reply.md"), "w", encoding="utf-8").write(reply)
    render(state)
