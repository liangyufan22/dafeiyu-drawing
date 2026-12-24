"""A dependency-free deterministic SVG poster generator for prompts."""
from __future__ import annotations

import argparse
import hashlib
import html
import random
from pathlib import Path

PALETTES = [
    ("#0a1b2b", "#5ee7ff", "#ff9bd2", "#072033"),
    ("#1a1026", "#ffb86b", "#8be9fd", "#24132f"),
    ("#071f1c", "#7cf5c4", "#ffe66d", "#062b26"),
    ("#14172b", "#a78bfa", "#f472b6", "#0d1022"),
]


def pick_palette(prompt: str):
    h = int(hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:8], 16)
    return PALETTES[h % len(PALETTES)], h


def render_svg(prompt: str, width: int = 800, height: int = 800) -> str:
    prompt = (prompt or "大肥鱼").strip()
    (bg, c1, c2, c3), seed = pick_palette(prompt)
    rng = random.Random(seed)
    title = html.escape(prompt[:24] + ("…" if len(prompt) > 24 else ""))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg}"/><stop offset="1" stop-color="{c3}"/></linearGradient></defs>',
        f'<rect width="{width}" height="{height}" fill="url(#g)"/>',
    ]
    # glow circles
    for i in range(4):
        cx, cy = rng.randint(0, width), rng.randint(0, height)
        r = rng.randint(width // 5, width // 2)
        color = [c1, c2][i % 2]
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="0.10"/>')
    # waves
    for k in range(3):
        y = height * (0.55 + k * 0.12)
        pts = []
        for x in range(0, width + 40, 40):
            yy = y + 26 * __import__("math").sin(x / 90.0 + k * 1.7 + seed % 10)
            pts.append(f"{x},{yy:.1f}")
        color = [c1, c2, c3][k % 3]
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="{4 - k}" opacity="0.55"/>')
    # bubbles
    for _ in range(18):
        x, y = rng.randint(20, width - 20), rng.randint(20, height - 20)
        r = rng.randint(3, 12)
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c1}" opacity="0.45"/>')
    parts.append(f'<text x="{width//2}" y="{height-70}" text-anchor="middle" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="34" font-weight="700" fill="#ffffff">{title}</text>')
    parts.append(f'<text x="{width//2}" y="{height-28}" text-anchor="middle" font-family="monospace" font-size="16" fill="{c1}">dafeiyu-drawing · deterministic SVG</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def save_svg(prompt: str, out_path: str | Path, width: int = 800, height: int = 800) -> Path:
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render_svg(prompt, width, height), encoding="utf-8")
    return p


def image_prompt_template(idea: str) -> str:
    return (f"主主体：{idea}；画面构图：中心构图，主体清晰；环境：海洋与科技感；光线：柔和冷色轮廓光；"
            "画风：精致二次元插画；画幅：9:16；不要出现文字、水印、畸形手指。")


def demo() -> None:
    svg = render_svg("住在 QQ 里的鲸鱼娘，蓝色长发，海洋与代码")
    print("svg chars:", len(svg), "starts:", svg[:38])
    print("prompt template:", image_prompt_template("鲸鱼娘在写代码")[:80])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu deterministic SVG drawing")
    sub = ap.add_subparsers(dest="cmd")
    d = sub.add_parser("draw"); d.add_argument("prompt"); d.add_argument("out"); d.add_argument("--width", type=int, default=800); d.add_argument("--height", type=int, default=800)
    p = sub.add_parser("prompt"); p.add_argument("idea")
    sub.add_parser("demo")
    args = ap.parse_args(argv)
    if args.cmd == "draw":
        print(save_svg(args.prompt, args.out, args.width, args.height))
    elif args.cmd == "prompt":
        print(image_prompt_template(args.idea))
    else:
        demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
