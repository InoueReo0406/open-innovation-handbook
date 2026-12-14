"""parse_md・schema・check のテスト。

uv run --no-project --with pytest pytest docs/Handbook/template -q
"""

import copy
from pathlib import Path

import pytest

from check import check_book, slug
from parse_md import Members, ThemeBlock, parse_theme, split_members, split_themes
from schema import BODY_KEYS, count_chars, count_words, validate

HANDBOOK = Path(__file__).resolve().parent.parent
BOOK = HANDBOOK / "book"
CHAPTER = BOOK / "01_physical_ai.md"


def themes_in(path: Path = CHAPTER) -> list[dict]:
    return [parse_theme(b) for b in split_themes(path.read_text(encoding="utf-8"))]


def sample() -> dict:
    return copy.deepcopy(themes_in()[0])


def errors_of(theme: dict) -> tuple[str, ...]:
    return validate(theme, CHAPTER.parent).errors


# ---- 読み取り ----


def test_chapter_has_three_themes_in_order():
    themes = themes_in()
    assert [t["id"] for t in themes] == ["t001", "t002", "t003"]
    assert [t["名前"] for t in themes] == ["Night Patrol", "Door Opening", "Proto-kun"]


def test_parse_reads_every_field_of_the_sample():
    t = sample()
    assert t["副題"].startswith("Autonomous")
    assert t["主図"]["説明"].startswith("指した所まで歩く")
    assert t["主図"]["画像2"].endswith("ops3_walk_rviz.jpg")
    assert t["副図"]["画像"].endswith("n0_map_pair.png")
    assert list(t["本文"]) == list(BODY_KEYS)
    assert t["英文"]["結果"].startswith("The real G1")
    assert [f["値"] for f in t["数字"]] == ["6 か所", "92.4%"]
    assert [w["語"] for w in t["ことば"]] == ["距離センサー", "3D の地図"]
    assert t["_参考の番号"] == [1, 2]
    assert t["参考"][1].startswith("[GitHub airlayout/G1_Hackason")
    assert t["メンバー"].startswith("井上玲於（富士通）") and t["メンバー"].endswith("ほか")
    assert t["QR"] == {"札": "動画", "行き先": None}
    assert any(s["数字"] == "92.4%" for s in t["出典"])


def test_video_link_is_read_as_url():
    text = "<!-- テーマ t009 2026-11 -->\n## X\n\n▶ [動画](https://example.com/v)\n"
    theme = parse_theme(split_themes(text)[0])
    assert theme["QR"] == {"札": "動画", "行き先": "https://example.com/v"}


def test_members_number_affiliations_in_order_of_first_appearance():
    members = split_members("井上玲於（富士通）、石川路元（大学生）、田中裕士（富士通）、ほか")
    assert members == Members(
        names=(("井上玲於", 1), ("石川路元", 2), ("田中裕士", 1)),
        affiliations=("富士通", "大学生"),
        rest="ほか",
    )


def test_members_keep_comma_inside_affiliation_and_total_after_hoka():
    members = split_members("山田太郎（A 社、代表）、鈴木花子、ほか（計 18 名）")
    assert members.names == (("山田太郎", 1), ("鈴木花子", None))
    assert members.affiliations == ("A 社、代表",)
    assert members.rest == "ほか（計 18 名）"


def test_members_of_the_book_have_ten_names_and_six_affiliations():
    members = split_members(sample()["メンバー"])
    assert len(members.names) == 10
    assert members.affiliations == (
        "富士通", "大学生", "株式会社BrainPad AAA", "株式会社BrainPad", "経営者", "株式会社LinkedVerse代表",
    )
    assert members.names[5] == ("田中裕士", 1)
    assert members.rest == "ほか"


def test_split_themes_reports_start_line():
    text = "# 章\n\n<!-- テーマ t001 2026-09 -->\n## A\n"
    assert split_themes(text)[0] == ThemeBlock("t001", "2026-09", "\n## A\n", 3)


# ---- 本全体 ----


def test_whole_book_has_no_errors():
    assert [f for f in check_book(BOOK) if f.level == "✗"] == []


def test_reference_numbers_start_at_one_in_each_theme():
    theme = sample()
    theme["_参考の番号"] = [5, 6]
    assert any("参考の番号" in e for e in errors_of(theme))


def test_missing_members_is_an_error():
    theme = sample()
    del theme["メンバー"]
    assert any("メンバー がありません" in e for e in errors_of(theme))


def test_reference_length_counts_link_text_only():
    theme = sample()
    theme["参考"] = ["[短い題](https://example.com/" + "x" * 200 + ")"]
    theme["_参考の番号"] = [1]
    assert errors_of(theme) == ()


def test_slug_matches_markdown_heading_ids():
    assert slug("Night Patrol") == "night-patrol"


# ---- 欄と字数 ----


def test_count_chars_ignores_ascii_spaces_and_newlines():
    assert count_chars("紙 2 枚で\n5 秒") == 6


def test_count_words_splits_on_whitespace():
    assert count_words("One sheet gives\nthe position.") == 5


def test_japanese_title_is_an_error():
    theme = sample()
    theme["名前"] = "夜の巡回"
    assert any("名前 は英語" in e for e in errors_of(theme))


def test_too_long_subtitle_is_an_error():
    theme = sample()
    theme["副題"] = "word " * 13
    assert any("副題" in e for e in errors_of(theme))


def test_missing_japanese_line_is_an_error():
    theme = sample()
    theme["本文"] = {k: v for k, v in theme["本文"].items() if k != "結果"}
    theme["_行数"] = {**theme["_行数"], "本文": 4}
    errors = errors_of(theme)
    assert any("本文.結果" in e for e in errors)
    assert any("和文は 5 行" in e for e in errors)


def test_body_total_over_limit_is_an_error():
    theme = sample()
    theme["本文"] = {k: "あ" * 69 + "。" for k in BODY_KEYS}
    assert any("本文の合計" in e for e in errors_of(theme))


def test_english_over_word_limit_is_an_error():
    theme = sample()
    theme["英文"] = {k: "word " * 23 for k in BODY_KEYS}
    assert any("英文の合計" in e for e in errors_of(theme))


def test_short_english_is_a_warning_not_an_error():
    theme = sample()
    theme["英文"] = {k: "Short." for k in BODY_KEYS}
    report = validate(theme, CHAPTER.parent)
    assert report.errors == ()
    assert any("英文の合計" in w for w in report.warnings)


def test_missing_image_file_is_an_error():
    theme = sample()
    theme["主図"] = {**theme["主図"], "画像": "no/such/image.jpg"}
    assert any("主図.画像" in e for e in errors_of(theme))


def test_plain_form_sentence_is_a_warning_not_an_error():
    theme = sample()
    theme["本文"] = {**theme["本文"], "結果": "6 か所を 1 周した。"}
    report = validate(theme, CHAPTER.parent)
    assert report.errors == ()
    assert any("です・ます" in w for w in report.warnings)


@pytest.mark.parametrize("bad_id", ["1", "t1", "theme1"])
def test_bad_theme_id_is_an_error(bad_id):
    theme = sample()
    theme["id"] = bad_id
    assert any("t001 の形" in e for e in errors_of(theme))


def test_validate_does_not_change_the_input():
    theme = sample()
    before = copy.deepcopy(theme)
    validate(theme, CHAPTER.parent)
    assert theme == before


def test_pdf_render_has_one_page_per_part_and_theme():
    pytest.importorskip("markdown")
    from to_pdf import render_book

    page, expected = render_book(BOOK)
    assert expected == 5  # 表紙・章の頭・テーマ 3 件
    assert page.count('<section class="theme">') == 3
    assert page.count("メンバー / Members") == 3
    assert page.count('<p class="affils">') == 2  # 所属は上付きの番号つきで 1 行にまとめる
    assert "井上玲於<sup>1</sup>" in page and "<sup>6</sup>株式会社LinkedVerse代表" in page
    assert "井上玲於（富士通）" not in page
    assert 'href="https://github.com/airlayout/G1_Hackason/tree/main"' in page
