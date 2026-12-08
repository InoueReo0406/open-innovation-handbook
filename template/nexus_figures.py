"""章の頭の 2 つの図（サイトの 03 循環・04 つなぐ 4 者を描き直したもの）を SVG のファイルにする。

python3 docs/Handbook/template/nexus_figures.py
  → docs/Handbook/book/images/nexus_flywheel.svg・nexus_four.svg（章「Physical AI」の頭で使う）
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ACCENT = "#e4007f"
INK = "#1a1a1a"
SOFT = "#555555"
CELL = "#f3f3f3"
TITLE_FONT = "'Avenir Next', 'Hiragino Sans', sans-serif"
BODY_FONT = "'Hiragino Sans', 'Hiragino Kaku Gothic ProN', sans-serif"

# 時計回り：上から（英語の札, 和文の札, 角度［度］。0 度が右、90 度が下）
NODES = (
    ("FIELD", "現場に入る", -90),
    ("DEPLOY", "実際に動かす", -30),
    ("DATA", "データが生まれる", 30),
    ("LEARN", "AIが学習する", 90),
    ("IMPROVE", "実装を改善する", 150),
    ("SCALE", "次の現場へ展開する", 210),
)
CX, CY, R = 50.0, 33.0, 21.0


def _on_circle(deg: float, radius: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return CX + radius * math.cos(rad), CY + radius * math.sin(rad)


def _label(en: str, ja: str, deg: float) -> str:
    x, y = _on_circle(deg, R + 3.2)
    if deg == -90:
        anchor, ey, jy = "middle", y - 3.4, y - 0.6
    elif deg == 90:
        anchor, ey, jy = "middle", y + 1.6, y + 4.4
    else:
        anchor = "start" if math.cos(math.radians(deg)) > 0 else "end"
        ey, jy = y - 0.6, y + 2.4
    return (
        f'<text x="{x:.1f}" y="{ey:.1f}" text-anchor="{anchor}" class="en">{en}</text>'
        f'<text x="{x:.1f}" y="{jy:.1f}" text-anchor="{anchor}" class="ja">{ja}</text>'
    )


def _node(deg: float) -> str:
    x, y = _on_circle(deg, R)
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="#ffffff" stroke="{ACCENT}" stroke-width="0.5"/>'


def _arrow(deg: float) -> str:
    x, y = _on_circle(deg, R)
    return (
        f'<path d="M 1.3 0 L -0.9 -1.1 L -0.9 1.1 Z" fill="{ACCENT}" '
        f'transform="translate({x:.1f} {y:.1f}) rotate({deg + 90:.0f})"/>'
    )


def flywheel() -> str:
    parts = [f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="{ACCENT}" stroke-width="0.45"/>']
    parts += [_arrow(deg + 30) for _, _, deg in NODES]  # 点と点の間に、時計回りの向きの矢印
    parts += [_node(deg) for _, _, deg in NODES]
    parts += [_label(en, ja, deg) for en, ja, deg in NODES]
    parts.append(f'<text x="{CX}" y="{CY - 0.6}" text-anchor="middle" class="hub-en">USE CASE</text>')
    parts.append(f'<text x="{CX}" y="{CY + 3.2}" text-anchor="middle" class="hub-ja">ユースケースが生まれ続ける</text>')
    style = (
        f".en{{font:700 2.1px {TITLE_FONT};letter-spacing:.25px;fill:{INK}}}"
        f".ja{{font:400 2.5px {BODY_FONT};fill:{SOFT}}}"
        f".hub-en{{font:800 2.4px {TITLE_FONT};letter-spacing:.3px;fill:{ACCENT}}}"
        f".hub-ja{{font:600 2.4px {BODY_FONT};fill:{INK}}}"
    )
    return _svg(100, 66, style, parts)


# 04：左上・右上・左下・右下の順（英語の札, 役目, 相手）
CELLS = (
    ("TECHNOLOGY", "AI・ロボティクスをつくる", "スタートアップ・開発者"),
    ("FIELD", "解くべき課題と実証の現場を持つ", "事業会社"),
    ("CAPITAL", "挑戦と成長を支える", "投資家・支援者"),
    ("COMPUTE / PLATFORM", "学習・シミュレーション・実装を支える", "基盤を担う企業"),
)
W, H, GAP = 138.0, 34.0, 0.6


def _cell(i: int, en: str, role: str, who: str) -> str:
    cw, ch = (W - GAP) / 2, (H - GAP) / 2
    x0, y0 = (i % 2) * (cw + GAP), (i // 2) * (ch + GAP)
    right = i % 2 == 1
    tx, anchor = (x0 + cw - 3, "end") if right else (x0 + 3, "start")
    return (
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="{CELL}"/>'
        f'<text x="{tx:.1f}" y="{y0 + 4.6:.1f}" text-anchor="{anchor}" class="en">{en}</text>'
        f'<text x="{tx:.1f}" y="{y0 + 9.4:.1f}" text-anchor="{anchor}" class="role">{role}</text>'
        f'<text x="{tx:.1f}" y="{y0 + 13.2:.1f}" text-anchor="{anchor}" class="who">{who}</text>'
    )


def four() -> str:
    parts = [_cell(i, *c) for i, c in enumerate(CELLS)]
    cx, cy = W / 2, H / 2
    parts += [
        f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="{INK}" stroke="#ffffff" stroke-width="1.2"/>',
        f'<text x="{cx}" y="{cy - 3.6:.1f}" text-anchor="middle" class="hub-s">PHYSICAL AI</text>',
        f'<text x="{cx}" y="{cy + 1.5:.1f}" text-anchor="middle" class="hub-b">NEXUS</text>',
        f'<text x="{cx}" y="{cy + 5.0:.1f}" text-anchor="middle" class="hub-s">JAPAN</text>',
    ]
    style = (
        f".en{{font:700 2.0px {TITLE_FONT};letter-spacing:.3px;fill:{ACCENT}}}"
        f".role{{font:700 2.7px {BODY_FONT};fill:{INK}}}"
        f".who{{font:400 2.1px {BODY_FONT};fill:{SOFT}}}"
        f".hub-s{{font:700 1.6px {TITLE_FONT};letter-spacing:.3px;fill:#bbbbbb}}"
        f".hub-b{{font:800 4.2px {TITLE_FONT};fill:#ffffff}}"
    )
    return _svg(W, H, style, parts)


def _svg(w: float, h: float, style: str, parts: list[str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w:g} {h:g}">\n'
        "<!-- Physical AI Nexus Japan のサイト（https://painexusjapan.com/）の図を、本の見た目で描き直したもの -->\n"
        f"<style>{style}</style>\n" + "\n".join(parts) + "\n</svg>\n"
    )


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "book" / "images"
    (out / "nexus_flywheel.svg").write_text(flywheel(), encoding="utf-8")
    (out / "nexus_four.svg").write_text(four(), encoding="utf-8")
    print(out / "nexus_flywheel.svg", out / "nexus_four.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
