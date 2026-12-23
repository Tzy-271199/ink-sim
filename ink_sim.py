"""墨珠 · 单局接口，Python 3.8+，只用标准库。

python ink_sim.py --demo
python ink_sim.py --seed 0 --actions R.D. --svg path.svg
python ink_sim.py --actions ............

from ink_sim import reset, step
s = reset(seed=0)
s, reward, done, info = step("R")

观察 s=(横坐标,纵坐标,横速度,纵速度,剩余步数)，左上角为原点。
U/D/L/R 倾斜，. 放平。每轴速度先向零衰减 1，再施加 2 格推力，
限速 2，撞墙清零该轴速度。每步落点为 (4,4) 即吸附成功，最多 12 步。
得分=100-12×曼哈顿距离，奖励=分差-1+命中奖励20。终局后请 reset。
种子按 16 循环，训练可用 0~11，留 12~15 检验，建议新题均分达到
100 分时停止训练。命令行每行输出一个 JSON，动作耗尽可提前结束输入。
"""
import argparse
import json
from pathlib import Path

MOVES = {"U": (0, -2), "D": (0, 2), "L": (-2, 0), "R": (2, 0), ".": (0, 0)}
_state = None


def reset(seed=0):
    global _state
    starts = (1, 7, 2, 6)
    _state = (starts[seed % 4], starts[seed // 4 % 4], 0, 0, 12)
    return _state


def score(state):
    x, y = state[:2]
    return 100 - 12 * (abs(x - 4) + abs(y - 4))


def axis(p, v, push):
    v += (v < 0) - (v > 0)
    v = max(-2, min(2, v + push))
    p = max(0, min(8, p + v))
    return p, 0 if p in (0, 8) else v


def step(action):
    global _state
    if _state is None or not _state[-1] or score(_state) == 100:
        raise RuntimeError("Call reset() before starting another episode")
    if action not in MOVES:
        raise ValueError("Expected U D L R or .")
    x, y, vx, vy, left = _state
    old = score(_state)
    dx, dy = MOVES[action]
    x, vx = axis(x, vx, dx)
    y, vy = axis(y, vy, dy)
    hit = (x, y) == (4, 4)
    if hit:
        vx = vy = 0
    _state = x, y, vx, vy, left - 1
    points = score(_state)
    reason = "hit" if hit else "timeout" if left == 1 else "running"
    return _state, points - old - 1 + 20 * hit, reason != "running", {
        "score": points, "reason": reason}


def render(history, path):
    def pos(s):
        return 80 + 60 * s[0], 128 + 60 * s[1]

    last = history[-1]
    svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="720" viewBox="0 0 640 720">
<title>墨珠轨迹</title>
<defs>
 <pattern id="grid" width="60" height="60" x="50" y="98" patternUnits="userSpaceOnUse">
  <circle cx="30" cy="30" r="2" fill="#c2b9a4"/>
 </pattern>
 <radialGradient id="ink" cx=".32" cy=".24" r=".78">
  <stop stop-color="#557a79"/><stop offset="1" stop-color="#0b2029"/>
 </radialGradient>
</defs>
<rect width="640" height="720" fill="#f6f1e5"/>
<g font-family="sans-serif" fill="#18383d">
<text x="44" y="62" font-size="28" font-weight="bold" letter-spacing="5">墨珠</text>
<text x="136" y="60" font-size="14" letter-spacing="3">INK TRAIL</text>
<rect x="40" y="88" width="560" height="560" rx="24" fill="#fffbef" stroke="#ddd3bd"/>
<rect x="50" y="98" width="540" height="540" fill="url(#grid)"/>
<circle cx="320" cy="368" r="32" fill="#fbe2ce" stroke="#d45336" stroke-width="3"/>
<circle cx="320" cy="368" r="23" fill="none" stroke="#d45336"/>
<circle cx="320" cy="368" r="6" fill="#d45336"/>''']
    svg.append(f'<text x="594" y="61" text-anchor="end" font-size="23">{score(last)} / 100</text>')
    for i, (a, b) in enumerate(zip(history, history[1:])):
        x, y = pos(a)
        u, v = pos(b)
        svg.append(f'<path d="M{x} {y}L{u} {v}" stroke="#105559" stroke-width="{9+i}" opacity="{0.42+i*.04:.2f}" stroke-linecap="round"/>')
    for i, s in enumerate(history[:-1]):
        x, y = pos(s)
        svg.append(f'<circle cx="{x}" cy="{y}" r="{9 if i==0 else 4}" fill="#d49c48" stroke="#fffbee" stroke-width="2"/>')
    x, y = pos(last)
    svg.append(f'''<ellipse cx="{x+2}" cy="{y+6}" rx="18" ry="15" opacity=".2"/>
<circle cx="{x}" cy="{y}" r="18" fill="url(#ink)"/>
<circle cx="{x-6}" cy="{y-7}" r="4" fill="white" opacity=".8"/>
<text x="45" y="691" font-size="16">金色起点 · 朱红靶心</text>
<text x="595" y="691" text-anchor="end" font-size="16">STEP  {12-last[-1]:02d} / 12</text>
</g></svg>''')
    Path(path).write_text("\n".join(svg), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Ink trail")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--actions", type=str.upper)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--svg", default="ink_trail.svg")
    args = parser.parse_args()
    state = reset(args.seed)
    x, y = state[:2]
    actions = args.actions
    if args.demo:
        h = "R" if x < 4 else "L"
        v, reverse_v = ("D", "U") if y < 4 else ("U", "D")
        if abs(x - 4) == 3:
            actions = h + "." + v + "." * (abs(y - 4) - 2)
        elif abs(y - 4) == 3:
            actions = v + "." + h
        else:
            actions = (reverse_v + v) * 2 + h
    if not actions or any(a not in MOVES for a in actions):
        parser.error("Expected a sequence using U D L R .")
    history = [state]
    print(json.dumps(dict(t=0, seed=args.seed, state=state, score=score(state), done=False)))
    for t, action in enumerate(actions, 1):
        state, reward, done, info = step(action)
        history.append(state)
        print(json.dumps(dict(t=t, action=action, state=state, reward=reward, done=done, **info)))
        if done:
            break
    render(history, args.svg)


if __name__ == "__main__":
    main()
