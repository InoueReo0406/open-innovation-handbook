"""テーマページの欄と字数の決まりと、それを確かめる関数。

欄の意味と字数の理由は docs/Handbook/README.md の「テーマページの型」を見る。
入力の辞書は parse_md.parse_theme が book/*.md から作る。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

BODY_KEYS = ("背景", "課題", "解決策", "仕組み", "結果")  # 参考の主流の型（課題先行型）の順

LIMITS = {
    "名前.字": 24,
    "副題.語": 12,
    "主図.説明": 40,
    "副図.説明": 30,
    "本文.各欄": 70,
    "本文.合計": 300,
    "本文.下限": 220,
    "英文.語数": 110,
    "英文.下限": 70,
    "数字.値": 8,
    "数字.札": 18,
    "数字.個数": 2,
    "ことば.語": 12,
    "ことば.説明": 35,
    "ことば.個数": 2,
    "参考.各行": 55,
    "参考.個数": 4,
    "メンバー.字": 160,
    "文の長さ": 60,
}

REQUIRED = (
    ("id", "名前", "副題", "月", "主図.画像", "メンバー", "参考")
    + tuple(f"本文.{k}" for k in BODY_KEYS)
    + tuple(f"英文.{k}" for k in BODY_KEYS)
)

POLITE_ENDINGS = ("です", "ます", "でした", "ました", "ません", "でしょう", "ましょう")
MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
ID_RE = re.compile(r"^t\d{3}$")
LINK_TEXT = re.compile(r"\[(.+?)\]\((.+?)\)")
JAPANESE = re.compile(r"[぀-ヿ㐀-鿿]")


@dataclass(frozen=True)
class Report:
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors


def count_chars(text: Any) -> int:
    """字数。半角の空白と改行は数えない（「5 秒」は 2 字）。"""
    return len(str(text).replace(" ", "").replace("\n", ""))


def count_words(text: Any) -> int:
    return len(str(text).split())


def get_field(theme: dict, dotted: str) -> Any:
    """「主図.画像」のような点つきの名前で欄を引く。無ければ None。"""
    current: Any = theme
    for key in dotted.split("."):
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def _over(label: str, text: Any, limit: int) -> list[str]:
    n = count_chars(text)
    return [f"{label} が {n} 字（{limit} 字まで）"] if n > limit else []


def _check_required(theme: dict) -> list[str]:
    return [f"{key} がありません" for key in REQUIRED if get_field(theme, key) in (None, "", [])]


def _check_title(theme: dict) -> list[str]:
    """題と副題は英語（参考の「NaviCam」「A Magnifying Glass Approach to …」の形）。"""
    errors: list[str] = []
    name, subtitle = theme.get("名前") or "", theme.get("副題") or ""
    for label, text in (("名前", name), ("副題", subtitle)):
        if JAPANESE.search(text):
            errors.append(f"{label} は英語で書く")
    if len(name) > LIMITS["名前.字"]:
        errors.append(f"名前 が {len(name)} 字（{LIMITS['名前.字']} 字まで）")
    if count_words(subtitle) > LIMITS["副題.語"]:
        errors.append(f"副題 が {count_words(subtitle)} 語（{LIMITS['副題.語']} 語まで）")
    return errors


def _check_captions(theme: dict) -> list[str]:
    errors: list[str] = []
    for key in ("主図.説明", "副図.説明"):
        value = get_field(theme, key)
        if value:
            errors += _over(key, value, LIMITS[key])
    return errors


def _check_line_counts(theme: dict) -> list[str]:
    counts = theme.get("_行数") or {}
    n = len(BODY_KEYS)
    return [
        f"{label}は {n} 行（背景・課題・解決策・仕組み・結果を 1 行ずつ）で書く（今 {got} 行）"
        for label, got in (("和文", counts.get("本文", n)), ("英文", counts.get("英文", n)))
        if got != n
    ]


def _check_body(theme: dict) -> list[str]:
    body = theme.get("本文") or {}
    errors: list[str] = []
    for key in BODY_KEYS:
        errors += _over(f"本文.{key}", body.get(key) or "", LIMITS["本文.各欄"])
    total = sum(count_chars(body.get(k) or "") for k in BODY_KEYS)
    if total > LIMITS["本文.合計"]:
        errors.append(f"本文の合計が {total} 字（{LIMITS['本文.合計']} 字まで）")
    return errors


def _check_english(theme: dict) -> list[str]:
    english = theme.get("英文") or {}
    total = sum(count_words(english.get(k) or "") for k in BODY_KEYS)
    if total > LIMITS["英文.語数"]:
        return [f"英文の合計が {total} 語（{LIMITS['英文.語数']} 語まで）"]
    return []


def _check_list(items: Any, label: str, limit_key: str, fields: Iterable[tuple[str, str]]) -> list[str]:
    items = items or []
    errors: list[str] = []
    if len(items) > LIMITS[limit_key]:
        errors.append(f"{label} が {len(items)} 個（{LIMITS[limit_key]} 個まで）")
    for i, item in enumerate(items, 1):
        for field, limit in fields:
            errors += _over(f"{label}[{i}].{field}", item.get(field, ""), LIMITS[limit])
    return errors


def _check_records(theme: dict) -> list[str]:
    records = theme.get("参考") or []
    errors: list[str] = []
    if len(records) > LIMITS["参考.個数"]:
        errors.append(f"参考 が {len(records)} 個（{LIMITS['参考.個数']} 個まで）")
    for i, line in enumerate(records, 1):
        errors += _over(f"参考[{i}]", LINK_TEXT.sub(r"\1", line), LIMITS["参考.各行"])  # 字数は見える文字だけ
    errors += _over("メンバー", theme.get("メンバー") or "", LIMITS["メンバー.字"])
    numbers = theme.get("_参考の番号")
    if numbers is not None and numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"参考の番号はテーマごとに 1 から（今 {numbers}）")
    return errors


def _check_ids(theme: dict) -> list[str]:
    errors: list[str] = []
    if not ID_RE.match(str(theme.get("id", ""))):
        errors.append("テーマの印の番号は t001 の形")
    if not MONTH_RE.match(str(theme.get("月", ""))):
        errors.append("テーマの印の月は 2026-09 の形")
    return errors


def _check_images(theme: dict, base_dir: Path) -> list[str]:
    errors: list[str] = []
    for key in ("主図.画像", "主図.画像2", "副図.画像"):
        rel = get_field(theme, key)
        if rel and not (base_dir / rel).is_file():
            errors.append(f"{key} のファイルがありません: {rel}")
    return errors


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=。)", text) if s.strip()]


def _style_warnings(theme: dict) -> list[str]:
    body = theme.get("本文") or {}
    warnings: list[str] = []
    for key in BODY_KEYS:
        for sentence in _sentences(body.get(key) or ""):
            core = sentence.strip().rstrip("。")
            if count_chars(core) > LIMITS["文の長さ"]:
                warnings.append(f"本文.{key} に {count_chars(core)} 字の文（{LIMITS['文の長さ']} 字まで）")
            if not core.endswith(POLITE_ENDINGS):
                warnings.append(f"本文.{key} がです・ます調でない文:「{core[-12:]}」")
    return warnings


def _length_warnings(theme: dict) -> list[str]:
    body = theme.get("本文") or {}
    english = theme.get("英文") or {}
    warnings: list[str] = []
    total = sum(count_chars(body.get(k) or "") for k in BODY_KEYS)
    if total < LIMITS["本文.下限"]:
        warnings.append(f"本文の合計が {total} 字で短い（{LIMITS['本文.下限']} 字ほどは欲しい）")
    words = sum(count_words(english.get(k) or "") for k in BODY_KEYS)
    if words < LIMITS["英文.下限"]:
        warnings.append(f"英文の合計が {words} 語で短い（{LIMITS['英文.下限']} 語ほどは欲しい）")
    return warnings


def _source_warnings(theme: dict) -> list[str]:
    sources = {str(s.get("数字")) for s in theme.get("出典") or []}
    warnings = [
        f"数字「{f.get('値')}」の出典がありません"
        for f in theme.get("数字") or []
        if str(f.get("値")) not in sources
    ]
    if not get_field(theme, "QR.行き先"):
        warnings.append("動画の行き先が未定")
    return warnings


def validate(theme: dict, base_dir: Path) -> Report:
    """1 テーマ分を確かめる。errors は直すまで本に載せない、warnings は読んで判断する。"""
    errors = (
        _check_required(theme)
        + _check_ids(theme)
        + _check_title(theme)
        + _check_captions(theme)
        + _check_line_counts(theme)
        + _check_body(theme)
        + _check_english(theme)
        + _check_list(theme.get("数字"), "数字", "数字.個数", (("値", "数字.値"), ("札", "数字.札")))
        + _check_list(theme.get("ことば"), "ことば", "ことば.個数", (("語", "ことば.語"), ("説明", "ことば.説明")))
        + _check_records(theme)
        + _check_images(theme, base_dir)
    )
    warnings = _style_warnings(theme) + _length_warnings(theme) + _source_warnings(theme)
    return Report(errors=tuple(errors), warnings=tuple(warnings))
