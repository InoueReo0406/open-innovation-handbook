"""book/*.md を下見用の PDF にする（参考と同じ 162×210 mm）。

  uv run --no-project --with markdown python docs/Handbook/template/to_pdf.py
      → docs/Handbook/out/book.pdf（と book.html）

- 表紙・章の頭（テーマの印より前の部分）は Markdown をそのまま組む
- テーマページは parse_md で欄を読み、参考の NaviCam に近い 2 段組みで 1 ページに組む
- 元は Markdown だけ。PDF と HTML は出力なので消してよい
"""

from __future__ import annotations

import html
import logging
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

from parse_md import THEME_MARK, parse_theme, split_members, split_themes
from schema import BODY_KEYS

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent / "book"
OUT = HERE.parent / "out"
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LINUX_CHROMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
CHROME_WAIT_MS = 6000
CHROME_TIMEOUT_S = 120

log = logging.getLogger("handbook")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def with_dropcap(text: str) -> str:
    return f'<span class="dropcap">{esc(text[:1])}</span>{esc(text[1:])}'


def render_markdown_part(md_text: str) -> str:
    body = markdown.markdown(md_text, extensions=["tables", "toc", "sane_lists"])
    body = re.sub(r"([。、」）])\n", r"\1", body)  # 和文の行のつなぎ目に空白を入れない
    body = re.sub(r"(\s*<hr\s*/?>\s*)+$", "", body)  # 終わりの区切り線は次のページ替えと重なるので消す
    return f'<section class="part">{body}</section>'


def render_figure(fig: dict | None, cls: str) -> str:
    if not fig or not fig.get("画像"):
        return ""
    alt = esc(fig.get("説明") or "")
    paths = [fig["画像"]] + ([fig["画像2"]] if fig.get("画像2") else [])
    imgs = "".join(f'<img src="{esc(p)}" alt="{alt}">' for p in paths)
    two = " two" if len(paths) == 2 else ""
    return f'<figure class="{cls}{two}">{imgs}</figure><p class="cap">{alt}</p>'


def render_link(text: str) -> str:
    """「[見える文字](URL)」をリンクに、それ以外はそのまま文字に。"""
    match = re.fullmatch(r"\[(.+?)\]\((.+?)\)", text.strip())
    if not match:
        return esc(text)
    return f'<a href="{esc(match.group(2))}">{esc(match.group(1))}</a>'


def render_video(qr: dict | None) -> str:
    qr = qr or {}
    if qr.get("行き先"):
        return f'<p class="video">▶ <a href="{esc(qr["行き先"])}">{esc(qr.get("札") or "動画")}</a></p>'
    return f'<p class="video">▶ {esc(qr.get("札") or "動画")}：未定</p>'


def render_side(theme: dict) -> str:
    facts = "".join(f'<div><b>{esc(f["値"])}</b><span>{esc(f["札"])}</span></div>' for f in theme.get("数字") or [])
    terms = "".join(f'<p><b>{esc(w["語"])}</b>{esc(w["説明"])}</p>' for w in theme.get("ことば") or [])
    return (
        f'<div class="right">{render_figure(theme.get("副図"), "sub")}'
        f'<div class="facts">{facts}</div><div class="terms">{terms}</div></div>'
    )


def render_members(text: str) -> str:
    """論文の形：名前に所属の番号を上付きで付け、所属は次の行にまとめる。"""
    members = split_members(text)
    names = [
        f'<span class="m">{esc(name)}{f"<sup>{n}</sup>" if n else ""}</span>' for name, n in members.names
    ]
    if members.rest:
        names.append(f'<span class="m">{esc(members.rest)}</span>')
    affs = [f'<span class="m"><sup>{i}</sup>{esc(a)}</span>' for i, a in enumerate(members.affiliations, 1)]
    affils = f'<p class="affils">{"　".join(affs)}</p>' if affs else ""  # 所属が無ければ行ごと出さない
    return f'<div class="members"><p class="names">{"　".join(names)}</p>{affils}</div>'


def render_theme(theme: dict) -> str:
    ja = "".join(theme["本文"].get(k, "") for k in BODY_KEYS)
    en = " ".join(theme["英文"].get(k, "") for k in BODY_KEYS)
    refs = "".join(f"<li>{render_link(r)}</li>" for r in theme.get("参考") or [])
    return (
        f'<section class="theme"><h2>{esc(theme["名前"])}</h2><p class="subtitle">{esc(theme["副題"])}</p>'
        f'{render_figure(theme.get("主図"), "hero")}{render_video(theme.get("QR"))}'
        f'<div class="cols"><div class="left"><p class="ja">{with_dropcap(ja)}</p>'
        f'<p class="en" lang="en">{with_dropcap(en)}</p></div>{render_side(theme)}</div>'
        f'<div class="records"><h3>メンバー / Members</h3>{render_members(theme.get("メンバー") or "")}'
        f"<h3>参考 / References</h3><ol>{refs}</ol></div></section>"
    )


def render_file(text: str) -> tuple[str, int]:
    """1 ファイルを HTML にする。返り値は（HTML, ページ数の見込み）。"""
    first = THEME_MARK.search(text)
    head = text[: first.start()] if first else text
    parts = [render_markdown_part(head)] if head.strip() else []
    themes = [render_theme(parse_theme(b)) for b in split_themes(text)]
    return "".join(parts + themes), len(parts) + len(themes)


# 目次の日本語名（テーマの題は英語なので、ここで対にする。無ければ英語のまま）
TOC_JA = {"Night Patrol": "夜の巡回", "Door Opening": "扉を開ける", "Proto": "プロト"}


def render_toc(texts: list[str]) -> str:
    """参考の研究集録の形の目次：左に 3 桁のページ番号、線で区切り、和文の組のあとに英文の組。右に縦の題。"""
    areas, themes, page = [], [], 3  # 表紙が 1、目次が 2
    for text in texts[1:]:
        first = THEME_MARK.search(text)
        head = text[: first.start()] if first else text
        if head.strip():
            if title := re.search(r"^# (.+)$", head, re.M):
                areas.append((page, title.group(1)))
            page += 1 + len(re.findall(r"<hr\s*/?>", render_markdown_part(head)))
        for block in split_themes(text):
            themes.append((page, parse_theme(block)["名前"]))
            page += 1

    def group(label: str, rows: list, names: dict) -> str:
        items = "".join(f"<li><span>{n:03d}</span><span>{esc(names.get(t, t))}</span></li>" for n, t in rows)
        return f'<div class="group"><h2>{label}</h2><ul>{items}</ul></div>'

    return (
        '<section class="part toc"><div class="list">'
        f'{group("研究領域", areas, {})}{group("研究集", themes, TOC_JA)}'
        f'<div class="lang" lang="en">{group("Research Area", areas, {})}{group("Research Archive", themes, {})}</div>'
        '</div><div class="side"><b>OPEN INNOVATION</b><span>Outcomes (tentative title)</span></div></section>'
    )


def render_book(book_dir: Path) -> tuple[str, int]:
    files = sorted(book_dir.glob("*.md"))
    if not files:
        raise FileNotFoundError(f"{book_dir} に Markdown がありません")
    texts = [p.read_text(encoding="utf-8") for p in files]
    rendered = [render_file(t) for t in texts]
    cover, *rest = [h for h, _ in rendered]
    body = cover + render_toc(texts) + "".join(rest)
    css = (HERE / "pdf.css").as_uri()
    page = (
        f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><base href="{book_dir.resolve().as_uri()}/">'
        f'<title>オープンイノベーション施設の成果（仮称）</title><link rel="stylesheet" href="{css}"></head>'
        f"<body>{body}</body></html>"
    )
    return page, sum(n for _, n in rendered) + 1  # +1 は目次


def find_chrome() -> Path:
    """Chrome の場所。環境変数 CHROME_PATH → Mac の決まった場所 → PATH の上（Linux・GitHub Actions）の順に探す。"""
    if os.environ.get("CHROME_PATH"):
        return Path(os.environ["CHROME_PATH"])
    if Path(MAC_CHROME).exists():
        return Path(MAC_CHROME)
    for name in LINUX_CHROMES:
        if found := shutil.which(name):
            return Path(found)
    raise FileNotFoundError("Chrome が見つかりません（CHROME_PATH で場所を渡せます）")


def write_pdf(html_path: Path, pdf_path: Path) -> None:
    chrome = find_chrome()
    if not chrome.exists():
        raise FileNotFoundError(f"Chrome が見つかりません: {chrome}")
    pdf_path.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        cmd = [
            str(chrome), "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
            f"--virtual-time-budget={CHROME_WAIT_MS}", "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}", html_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=CHROME_TIMEOUT_S, check=False)
    if not pdf_path.exists():
        raise RuntimeError(f"PDF ができませんでした: {result.stderr[-400:]}")


def count_pages(pdf_path: Path) -> int | None:
    if shutil.which("pdfinfo") is None:
        return None
    out = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=False).stdout
    match = re.search(r"^Pages:\s+(\d+)", out, re.M)
    return int(match.group(1)) if match else None


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    OUT.mkdir(exist_ok=True)
    page, expected = render_book(BOOK)
    html_path, pdf_path = OUT / "book.html", OUT / "book.pdf"
    html_path.write_text(page, encoding="utf-8")
    write_pdf(html_path, pdf_path)
    pages = count_pages(pdf_path)
    if pages is not None and pages != expected:
        log.warning("△ %d ページになった（見込み %d）。1 ページに収まらないテーマがある", pages, expected)
    log.info("○ %s（%s ページ）", pdf_path, pages if pages is not None else "?")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
