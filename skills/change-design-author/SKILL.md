---
name: change-design-author
description: "Full unit 首文档已定稿，需要对齐技术方案、delta-spec 和 milestone 时使用；Bugfix lite、直接实施和事后补文档不触发。"
---

# Change Design Author

把已确认需求落成可供人审查、下游无歧义实施的设计。只修改 unit 内的设计产物，不写产品代码、不创建实施分支。

## 约束与产物

- 首文档未收口时先完成需求对齐；需求、验收或范围变化交回 spec-author。Bugfix lite 直接进入实施。
- 方案建立在受影响路径的 current specs、实际生产接线和可复用机制上；证据沿用仍有效的调查，发现漂移明确记录。
- 关键架构决定和 milestone 拆分逐项与用户对齐，一次一个问题；已有决定不重问，授权范围内的实施细节自主处理。
- 使用 [design 模板](assets/design.md)：上层写整体思路、关键取舍，下层写接口、数据流、退出标准。图只用于解释难懂的结构/交互，选型可查 [diagrams](references/diagrams.md)。设计期 Changelog 留空。
- 默认单 M1。只有可独立交付、真实无冲突并行或分阶段验证/容量需要时拆分；不按数据层/API/UI/测试横切，不用固定行数、文件数或小时数决定。
- milestone 表包含 ID、依赖、并行组、文件范围和两轨退出标准：`[reviewer]` 用户可观察结果，`[worker]` 实现与验证证据。骨架只放 `.gitkeep`，不预填 tasks/progress。
- 仅为需要通过画面或交互对齐的设计决定提供最小原型，按[原型边界与平台选择](../frontend-experience-review/references/prototype-and-runbook.md#原型的判断范围)走查。iOS 原生界面默认跳过 HTML 原型，设计已明确时直接写入实施与验收标准。制作或修订时逐项落实[原型生成与评审标准](../frontend-experience-review/references/prototype-and-runbook.md#原型生成与评审标准)并实测。
- 先按 [Context 影响规则](../../docs/development/agent-context-engineering.md#范围与影响判断) 判断是否改变模型信息或消费生命周期；相关设计在现有 design.md 就近说明 Consumer、Context Lifecycle、必要的 Before/After、Interactions 与 Validation，并进入 milestone 退出标准。无影响不生成冗余章节，不另建设计文件。
- 按 [specs/CONTRIBUTING](../../docs/specs/CONTRIBUTING.md#哪些行为进入长期契约) 比较本次前后的消费者保证，在现有设计中写受影响的条款及 delta，或说明 `no spec delta` 的依据，不提前覆盖 current spec。
- 设计涉及从旧状态到新状态的一次性部署迁移时，在 unit 根目录生成固定命名的 `deployment-prompt.md`，并从 design 链接；无此需要不生成。写作前读取 [部署提示词约定](../../docs/changes/README.md#一次性部署提示词)，分清迁移必需修改、隔离验证证据与生产有限结果核对。将功能、幂等性和失败恢复验证纳入 milestone 的隔离/副本验收，不转交上线后补测；将生产验证限于项目 runbook 和实际授权范围。一次性历史整理交由部署 Agent 执行，不为此加入冗余的产品启动迁移或长期兼容逻辑。

在已有 design 中按 [能力组合](../../docs/development/skill-composition.md) 写明审查编组、本次问题、能力/阶段、证据方法及共享定位；设计审查检查遗漏与不必要拆组。选择与实际影响相称，共享材料或运行现场的问题归入同一编组，不固定能力或 Agent 数。**凡改动新增/修改工具语义或返回状态字段、模型可读状态与通知、行为引导 Skill 或 Prompt 决策逻辑，或引入跨进程用户旅程、容器镜像/安装包等真实交付载体，必须在审查安排与 Runbook 中纳入对应的 `agent-context-review` / `product-journey-review` 及真实模型或真实产物端到端证据方法，不得提前降级为仅看 diff、单测、受控桩或内部 RPC 驱动。**

按 [关键旅程录屏](../../docs/development/change-workflow.md#关键旅程录屏) 判断本次是否需要交付录屏，在审查安排中写明要录的旅程/Scenario、平台与视口、是否前后对照，或不录的依据。

模块接口、职责或测试边界需要设计时可用 [codebase-design](../codebase-design/SKILL.md)；普通配置、文案或局部实现不必调用。

## Gate 2 与交付

Gate 2 首轮创建独立 `change-design-reviewer`，仅实质变化复审，后续按 workflow 的上下文规则复用或交接；将适用的 `deployment-prompt.md` 一并交审，审查期间冻结首文档、design、delta-spec、prototype、部署提示词和骨架。具体派发、恢复和追加报告契约见 [设计审查闭环](references/review-loop.md)。

完成条件：需求与设计覆盖一致、接口和依赖闭合、适用验收资源已落实，最后完整 Round 为 `Approved` 且 `0 CRITICAL / 0 WARNING`，author 判真后无实质问题，受审产物此后无未经审查的实质变化；纯格式或归档变化记录 diff 与 retained 依据即可。常规修订自主完成；只有推翻用户决定才重新对齐。

沿用已发布 unit 的编号，按 [分支规则](../../docs/development/change-workflow.md#开发基线与-pr-目标)只提交本 unit 产物，按授权推送；non-fast-forward 按 [编号与跨机推送规则](../../docs/changes/README.md#命名与编号) 同步，不重新分配已发布编号、不 force-push。交给默认 `change-orchestrator-simple` 或用户点名的 `change-orchestrator`。
