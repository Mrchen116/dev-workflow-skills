"""Contract tests for the documented change-* lifecycle invariants."""

from __future__ import annotations

from pathlib import Path


_ROOT = Path(__file__).resolve().parents[1]


def _read(relative: str) -> str:
    return (_ROOT / relative).read_text(encoding="utf-8")


def test_spec_review_remains_optional() -> None:
    workflow = _read("docs/development/change-workflow.md")
    storage = _read("docs/changes/README.md")

    workflow_mentions = [
        line for line in workflow.splitlines() if "`change-spec-reviewer`" in line
    ]
    storage_mentions = [
        line for line in storage.splitlines() if "`spec-review.md`" in line
    ]
    assert any("可选" in line or "按需" in line for line in workflow_mentions)
    assert any("可选" in line or "按需" in line for line in storage_mentions)


def test_independent_validation_blocks_inconclusive_and_preserves_live_runtime() -> None:
    orchestrators = [
        "skills/change-orchestrator-simple/SKILL.md",
        "skills/change-orchestrator/SKILL.md",
    ]
    for rel in orchestrators:
        text = _read(rel)
        assert "Blocked (Inconclusive)" in text, f"{rel} must require three-state verdict"
        assert "禁止停服或删除临时运行目录" in text, (
            f"{rel} must forbid tearing down isolated runtime before independent review closes"
        )

    validation = _read("skills/change-orchestrator/references/validation.md")
    assert "Blocked (Inconclusive)" in validation
    assert "不得提前停服或删除现场" in validation
    assert "作者口头成功叙述或摘要不构成可复用证据" in validation
    assert "CLI `--help`" in validation

    review_template = _read("skills/change-orchestrator/assets/review.md")
    assert "Blocked (Inconclusive)" in review_template
    assert "`validated_at`" in review_template
    assert "`effective_through`" in review_template

    for rel in (
        "skills/product-journey-review/SKILL.md",
        "skills/frontend-experience-review/SKILL.md",
        "skills/agent-context-review/SKILL.md",
    ):
        text = _read(rel)
        assert "Blocked (Inconclusive)" in text, (
            f"{rel} must return Blocked (Inconclusive) when required observation is missing"
        )

    for rel in (
        "docs/development/change-workflow.md",
        "docs/development/skill-composition.md",
    ):
        text = _read(rel)
        assert "Blocked (Inconclusive)" in text
        assert "禁止提前停服或删除" in text or "不得提前停服或删除" in text
