"""The Korean brief preset is routed from the root and keeps the report laws."""

import re
from pathlib import Path

import last30days as cli

from tests.skill_contract import reference_text, root_text, routing_table


ROOT = Path(__file__).resolve().parents[1]
CONDITION = "Korean, table, or morning brief"
TABLE_HEADER = "| 플랫폼 | 핵심 화제 | 반응(추천·조회수) | 시사점/링크 |"


def test_korean_brief_is_reachable_from_the_root_routing_gate():
    assert routing_table()[CONDITION] == ("korean-brief",)
    assert "references/korean-brief.md" in root_text()


def test_korean_preset_changes_presentation_only():
    text = reference_text("korean-brief")
    assert "표현 형식만" in text
    # The engine footer, citations, and coverage disclosure survive the preset.
    assert "LAW 5" in text
    assert "LAW 8" in text
    assert "부분 수집" in text
    # Scoped modes keep their own templates.
    for template in ("comparison.md", "discovery.md", "hiring-signals.md"):
        assert template in text


def test_korean_preset_uses_the_agreed_table_columns():
    text = reference_text("korean-brief")
    assert TABLE_HEADER in text
    assert "| 플랫폼 | 핵심 화제 | 반응 | 시사점 |" not in text
    for column in ("플랫폼", "핵심 화제", "반응(추천·조회수)", "시사점/링크"):
        assert column in TABLE_HEADER


def test_daily_brief_keeps_badge_label_patterns_and_footer_order():
    text = reference_text("korean-brief")
    section = text.split("## 매일 아침 브리핑 형태", 1)[1].split("## 하지 말 것", 1)[0]
    anchors = (
        "엔진 배지",
        "`배운 것:`",
        "KEY PATTERNS from the research:",
        "엔진 푸터",
        "초대 문장",
    )
    positions = [section.index(anchor) for anchor in anchors]
    assert positions == sorted(positions)


def test_korean_preset_names_only_real_engine_flags():
    actions = cli.build_parser()._actions
    known = {
        option
        for action in actions
        for option in action.option_strings
        if option.startswith("--")
    }
    mentioned = set(re.findall(r"--[a-z][a-z-]+", reference_text("korean-brief")))
    assert mentioned
    assert mentioned <= known, sorted(mentioned - known)


def test_korean_preset_does_not_invent_domestic_engagement_counts():
    text = reference_text("korean-brief")
    assert "엔진 소스가 아니다" in text
    assert "수치를 추정하거나" in text
    assert "네이버에서 화제" in text


def test_korean_readme_documents_the_fork_customization():
    readme = (ROOT / "README.ko.md").read_text(encoding="utf-8")
    assert "## 한국어 커스터마이징 (이 포크)" in readme
    assert "references/korean-brief.md" in readme
    assert (ROOT / "skills" / "last30days" / "references" / "korean-brief.md").is_file()
