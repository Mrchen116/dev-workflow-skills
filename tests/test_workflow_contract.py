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


def test_independent_validation_blocks_inconclusive_and_preserves_live_runtime() -> (
    None
):
    orchestrators = [
        "skills/change-orchestrator-simple/SKILL.md",
        "skills/change-orchestrator/SKILL.md",
    ]
    for rel in orchestrators:
        text = _read(rel)
        assert "Blocked (Inconclusive)" in text, (
            f"{rel} must require three-state verdict"
        )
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


def test_real_e2e_evidence_and_reviewer_precedence_contract() -> None:
    design_author = _read("skills/change-design-author/SKILL.md")
    assert "不得提前降级为仅看 diff、单测、受控桩或内部 RPC 驱动" in design_author

    design_template = _read("skills/change-design-author/assets/design.md")
    assert "不得降级为纯静态/单测/内部 RPC 桩" in design_template

    design_reviewer = _read("skills/change-design-reviewer/SKILL.md")
    assert "必须作为 `CRITICAL` 阻断项打回修订" in design_reviewer
    assert "纯静态读码、单测、受控桩或内部 RPC 驱动" in design_reviewer

    context_review = _read("skills/agent-context-review/SKILL.md")
    assert "不得自我归类为“确定性装配”而以单测、受控桩或静态投影豁免" in context_review
    assert "优先级高于 caller 提示词格式" in context_review

    journey_review = _read("skills/product-journey-review/SKILL.md")
    assert (
        "不能以测试脚本直调内部 RPC / wire 接口替代真实模型端到端对话" in journey_review
    )
    assert "不能以宿主机直接起源码进程替代真实产物运行" in journey_review
    assert "优先级高于 caller 提示词格式" in journey_review

    frontend_review = _read("skills/frontend-experience-review/SKILL.md")
    assert "优先按本能力返回 `Blocked (Inconclusive)`" in frontend_review

    validation = _read("skills/change-orchestrator/references/validation.md")
    assert (
        "独立审查者必须优先服从能力 skill 返回 `Blocked (Inconclusive)`" in validation
    )

    composition = _read("docs/development/skill-composition.md")
    assert (
        "独立审查者优先服从能力 skill 的 `Blocked (Inconclusive)` 约束" in composition
    )

    context_eng = _read("docs/development/agent-context-engineering.md")
    assert "不能自我归类为“确定性装配”而以受控 stub 或单测投影豁免" in context_eng


def test_merge_review_is_reachable_from_delivery_and_later_handoffs():
    import re

    merge = _ROOT / "skills/change-merge/SKILL.md"
    review = _ROOT / "skills/change-code-review/SKILL.md"
    sources = [
        _ROOT / "docs/development/change-workflow.md",
        _ROOT / "skills/change-orchestrator/references/validation.md",
        *(
            _ROOT / "skills" / name / "SKILL.md"
            for name in (
                "dev-workflow",
                "change-orchestrator",
                "change-orchestrator-simple",
                "change-fast-close",
            )
        ),
    ]
    for source in [*sources, merge]:
        expected = review if source == merge else merge
        links = re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", source.read_text())
        assert expected.is_file()
        assert expected in {(source.parent / link).resolve() for link in links}, source


def test_journey_recording_viewer_clarity_contract() -> None:
    recording = _read("skills/product-journey-review/references/journey-recording.md")
    assert "默认合成 1 条视频交付" in recording
    assert "章节卡" in recording
    assert "跳过无关前置" in recording
    assert "画面内步骤字幕" in recording
    assert "禁止直接 `locator.click()` 瞬移操作" in recording
    assert "2.5～4 秒" in recording
    assert "交付前自检（陌生观众视角）" in recording


def test_unit_id_registry_guidance_is_aligned_and_opt_in() -> None:
    storage = _read("docs/changes/README.md")
    spec_author = _read("skills/change-spec-author/SKILL.md")
    fast_close = _read("skills/change-fast-close/SKILL.md")

    assert "docs/changes/ids/<id>.md" in storage
    assert "未创建 `docs/changes/ids/` 目录的项目" in storage
    assert "`<type> <short-desc>`" in spec_author
    assert "docs/changes/ids/<id>.md" in spec_author
    assert "`<type> <short-desc>`" in fast_close
    assert "docs/changes/ids/<id>.md" in fast_close
