---
name: change-fast-close
description: "用户明确选择快速开发或事后补 unit，已有实现且已亲自验收，需要补齐文档、code review 和交付时使用。"
---

# Change Fast Close

为已实现、已获用户实际验收的快速开发结果补齐可追溯 unit。已有 active unit 则沿用，不另起生命周期；没有用户确认时保留 active 状态，不伪造验收。

派发独立审查时按当前执行环境的适配规则选择模型配置；Codex 读取 [派发适配](../change-orchestrator/references/codex-execution-notes.md)。

## 约束与产物

- 只处理本次 diff/commits，保留其他修改；从用户原话与决定写需求，从代码和证据写实际实现，二者不能倒置。
- 新建时以目标 worktree/业务仓根为工作目录，按 [编号规则](../../docs/changes/README.md#命名与编号)从实际加载的技能库调用 [编号脚本](../change-spec-author/scripts/next_unit_id.py) `<type> <short-desc>`（在启用 `docs/changes/ids/` 的项目中会自动生成 `docs/changes/ids/<id>.md`，提交时与本 unit 一并纳入）；按类型选择 [首文档模板](../change-spec-author/assets/TEMPLATES_README.md)、[as-built design](assets/design.md) 和 [统一 review](../change-orchestrator/assets/review.md)。
- design 明示事后形成，记录真实模块、调用链、已采用决定、兼容/失败/回滚边界和验证定位。没有发生的 milestone、tasks/progress、design review 或独立产品验收报告不补造。
- 实际实现需要一次性部署迁移时，按 [部署提示词约定](../../docs/changes/README.md#一次性部署提示词) 编写或校正 `deployment-prompt.md`，从 as-built design 链接并交本次 code review；无迁移不生成。引用已有有效的隔离/副本证据，缺失时在隔离环境补齐，不将用户已经完成的功能验收改写为上线后重测要求。
- 依据已确认的用户意图与现行契约，按 [CONTRIBUTING](../../docs/specs/CONTRIBUTING.md#哪些行为进入长期契约) 写最窄 delta 或说明 `no spec delta` 的依据。无关漂移单列，不顺手决定预期。

## 完成

主会话按 [能力组合](../../docs/development/skill-composition.md) 校正本次问题与证据安排，对完整本次 diff 派发独立 change-code-review，并组合实际影响需要的专项；用户已充分验收的体验/旅程直接复用，不另跑一套。将执行者、base/head、dirty 范围、结论/限制及 findings/resolutions 归集到 review.md。修复成立的阻塞项，运行适当验证，按实际 delta 做 patch/closure。改变用户可观察结果时重新取得受影响旅程的用户确认。用户已亲自验收的旅程不另录屏；用户要求录屏时按[录屏方法](../product-journey-review/references/journey-recording.md)补录。

用户验收、首文档/as-built design、code review、项目要求的本地检查和 canonical 归并均完成后，按 [change-workflow](../../docs/development/change-workflow.md) 完整归档。基线与适用的远端评审目标 按 [分支规则](../../docs/development/change-workflow.md#开发基线与-pr-目标)确定，交付做到当前授权范围；阻塞时留下事实、未完成项与恢复入口。

按 [worktree 保留与清理规则](../../docs/development/change-workflow.md#pr-合入后的-worktree-清理) 保留或清理开发 worktree，并核实结果。验证结束按 [测试资源回收](../../docs/development/project.md#隔离运行与资源回收) 回收本轮资源并核实；例外保留须交代 owner 和回收触发。最终回复说明 worktree 保留/清理状态。

收尾同步时按 [change-merge 的集成检查](../change-merge/SKILL.md#集成检查) 核对双方业务保证。另有合入授权时由该 skill 执行合入。
