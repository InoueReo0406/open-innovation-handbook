"""book.md のテーマページを読み取り、schema.validate が確かめられる辞書にする。

テーマページの書き方は template/theme_template.md と README.md の「テーマページの型」を見る。
1 テーマは `<!-- テーマ t001 2026-09 -->` の印から、次の印か本の終わりまで。
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from schema import BODY_KEYS

THEME_MARK = re.compile(r"^<!--\s*テーマ\s+(\S+)\s+(\S+)\s*-->\s*$", re.M)
SOURCE_BLOCK = re.compile(r"<!--\s*出典[^\n]*\n(.*?)-->", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
JAPANESE = re.compile(r"[぀-ヿ㐀-鿿]")
IMAGE = re.compile(r"^!\[(主図|副図)\]\((.+?)\)$")
ITALIC = re.compile(r"^\*([^*].*[^*]|[^*])\*$")
LINK = re.compile(r"\[(.+?)\]\((.+?)\)")
TERM = re.compile(r"^- \*\*(.+?)\*\*[\s　]+(.+)$")
RECORD = re.compile(r"^(\d+)\.\s+(.+)$")
SOURCE_ITEM = re.compile(r"^- (.+?)\s*←\s*(.+)$")
TERMS_LABEL = "**ことば / Terms**"
RECORDS_LABEL = "**参考 / References**"
MEMBERS_LABEL = "**メンバー / Members**"


@dataclass(frozen=True)
class ThemeBlock:
    id: str
    month: str
    text: str
    line_no: int  # book.md の何行目から始まるか


def split_themes(book_text: str) -> tuple[ThemeBlock, ...]:
    marks = list(THEME_MARK.finditer(book_text))
    blocks = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(book_text)
        line_no = book_text.count("\n", 0, m.start()) + 1
        blocks.append(ThemeBlock(m.group(1), m.group(2), book_text[m.end() : end], line_no))
    return tuple(blocks)


def _paragraphs(text: str) -> list[list[str]]:
    """コメントと区切り線を除き、空行で段落に分ける（段落は行のリスト）。"""
    cleaned = COMMENT.sub("", text)
    paras = []
    for chunk in re.split(r"\n\s*\n", cleaned):
        lines = [ln.rstrip() for ln in chunk.strip().splitlines() if ln.strip()]
        if lines and lines != ["---"]:
            paras.append(lines)
    return paras


def _sources(text: str) -> list[dict]:
    block = SOURCE_BLOCK.search(text)
    if not block:
        return []
    items = (SOURCE_ITEM.match(ln.strip()) for ln in block.group(1).splitlines())
    return [{"数字": m.group(1), "場所": m.group(2)} for m in items if m]


def _table(lines: list[str]) -> list[dict]:
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines]
    if len(rows) < 3:
        return []
    return [{"値": v, "札": lab} for v, lab in zip(rows[0], rows[2])]


def _qr(line: str) -> dict:
    link = LINK.search(line)
    if link:
        return {"札": link.group(1), "行き先": link.group(2)}
    label = line.lstrip("▶").split("：")[0].strip()
    return {"札": label or "動画", "行き先": None}


def _lines_to_fields(lines: list[str]) -> dict:
    return {key: line for key, line in zip(BODY_KEYS, lines)}


def _is_text(lines: list[str]) -> bool:
    first = lines[0]
    return not (first.startswith(("#", "!", "|", "▶", "- ", "**")) or ITALIC.match(first) or RECORD.match(first))


def parse_theme(block: ThemeBlock) -> dict:
    theme: dict = {"id": block.id, "月": block.month, "出典": _sources(block.text)}
    paras = _paragraphs(block.text)
    waiting_caption: str | None = None
    label: str | None = None
    texts: list[list[str]] = []
    for lines in paras:
        first = lines[0]
        if first.startswith("## ") and "名前" not in theme:
            theme["名前"] = first[3:].strip()
        elif waiting_caption and ITALIC.match(first):
            theme[waiting_caption]["説明"] = ITALIC.match(first).group(1)
            waiting_caption = None
        elif ITALIC.match(first) and "副題" not in theme and "名前" in theme:
            theme["副題"] = ITALIC.match(first).group(1)
        elif IMAGE.match(first):
            kind, path = IMAGE.match(first).groups()
            theme[kind] = {"画像": path}
            more = [m.group(2) for m in map(IMAGE.match, lines[1:]) if m]  # 続けて書いた 2 枚目
            if more:
                theme[kind]["画像2"] = more[0]
            waiting_caption = kind
        elif first.startswith("▶"):
            theme["QR"] = _qr(first)
        elif first.startswith("|"):
            theme["数字"] = _table(lines)
        elif first in (TERMS_LABEL, RECORDS_LABEL, MEMBERS_LABEL):
            label = first
        elif label == MEMBERS_LABEL:
            theme["メンバー"] = "".join(lines)
            label = None
        elif label == TERMS_LABEL and TERM.match(first):
            theme["ことば"] = [{"語": m.group(1), "説明": m.group(2)} for m in map(TERM.match, lines) if m]
            label = None
        elif label == RECORDS_LABEL and RECORD.match(first):
            matches = [m for m in map(RECORD.match, lines) if m]
            theme["参考"] = [m.group(2) for m in matches]
            theme["_参考の番号"] = [int(m.group(1)) for m in matches]
            label = None
        elif _is_text(lines):
            texts.append(lines)
    ja = next((p for p in texts if JAPANESE.search(" ".join(p))), [])
    en = next((p for p in texts if not JAPANESE.search(" ".join(p))), [])
    theme["本文"] = _lines_to_fields(ja)
    theme["英文"] = _lines_to_fields(en)
    theme["_行数"] = {"本文": len(ja), "英文": len(en)}
    return theme
