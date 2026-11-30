"""book/ の Markdown（共通部分と章ごとのファイル）を確かめる。

  python3 docs/Handbook/template/check.py

- ファイル名の順（00_common.md → 01_physical_ai.md → …）に読み、記録の通し番号が本全体で続くかを見る
- テーマページ 1 件ずつ、欄・字数・英文の語数・画像の有無・出典を schema.validate で確かめる
- 終了コード：0＝✗ なし（△ は残っていてよい）、1＝✗ あり
"""

from __future__ import annotations

import logging
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from parse_md import parse_theme, split_themes
from schema import validate

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent / "book"
HEADING = re.compile(r"^#{1,3} (.+)$", re.M)
ANCHOR_LINK = re.compile(r"\]\(#([^)]+)\)")

log = logging.getLogger("handbook")


@dataclass(frozen=True)
class Finding:
    level: str  # ✗＝直すまで載せない、△＝読んで判断する
    where: str
    message: str


def slug(heading: str) -> str:
    """見出しからリンクの行き先を作る（GitHub・VS Code の見出しの印と同じ作り）。"""
    text = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return text.replace(" ", "-")


def check_anchors(path: Path, text: str) -> list[Finding]:
    slugs = {slug(h) for h in HEADING.findall(text)}
    return [
        Finding("△", path.name, f"リンク #{a} の行き先の見出しがありません")
        for a in ANCHOR_LINK.findall(text)
        if a not in slugs
    ]


def check_themes(path: Path, text: str, first_record: int, seen: dict) -> tuple[list[Finding], int]:
    findings: list[Finding] = []
    next_record = first_record
    for block in split_themes(text):
        where = f"{path.name}:{block.line_no} {block.id}"
        theme = parse_theme(block)
        report = validate(theme, path.parent)
        findings += [Finding("✗", where, e) for e in report.errors]
        findings += [Finding("△", where, w) for w in report.warnings]
        numbers = theme.get("_記録の番号") or []
        expected = list(range(next_record, next_record + len(numbers)))
        if numbers != expected:
            findings.append(Finding("✗", where, f"記録の番号は {next_record} から続ける（今 {numbers}）"))
        next_record += len(numbers)
        if block.id in seen:
            findings.append(Finding("✗", where, f"テーマの番号 {block.id} が {seen[block.id]} と重なっています"))
        seen.setdefault(block.id, where)
    return findings, next_record


def check_book(book_dir: Path) -> tuple[Finding, ...]:
    files = sorted(book_dir.glob("*.md"))
    if not files:
        return (Finding("✗", str(book_dir), "Markdown がありません"),)
    findings: list[Finding] = []
    next_record, seen = 1, {}
    for path in files:
        text = path.read_text(encoding="utf-8")
        findings += check_anchors(path, text)
        found, next_record = check_themes(path, text, next_record, seen)
        findings += found
    return tuple(findings)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    args = sys.argv[1:] if argv is None else argv
    book_dir = Path(args[0]) if args else BOOK
    findings = check_book(book_dir)
    for f in findings:
        (log.error if f.level == "✗" else log.warning)("%s %s %s", f.level, f.where, f.message)
    n_errors = sum(f.level == "✗" for f in findings)
    log.info("確かめ終わり：✗ %d 件・△ %d 件", n_errors, len(findings) - n_errors)
    return 1 if n_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
