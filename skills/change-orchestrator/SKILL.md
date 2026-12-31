---
name: change-orchestrator
description: "用户点名 $change-orchestrator，要求按原流程实施已通过 Gate 2 的 Full unit 或首文档已收口的 Bugfix lite 并完成约定交付时使用；默认实施入口为 change-orchestrator-simple。"
---

# Change Orchestrator

实施已确认的 unit，完成适用门禁和约定交付。生命周期、准入与收尾权威见 [change-workflow](../../docs/development/change-workflow.md)。

## 实施边界

- 在专属 unit worktree 操作，保留主仓 branch、dirty/untracked；唯一解析 active/archive/retired 中的 unit。依赖未完成、准入缺失、来源不明现场或 retired unit 不启动。
- Full 要求 Gate 2 通过且无未经审查的实质变化；lite 保持唯一 `M1-fix`，超出小范围或需要独立设计时升级 Full。
- 涉及一次性部署迁移时，按 [部署提示词约定](../../docs/changes/README.md#一次性部署提示词) 核对 `deployment-prompt.md` 与最终实现；lite 由主 Agent 编写并从 fix 链接，Full 设计变化交回 author。隔离迁移验证在交付前完成，不把功能回归留给生产部署；提示词随最终 diff 交现有 code review，无迁移不生成。
- 首轮仅在独立交付收益明确时将 milestone 派发 `change-impl-worker`；给 assignment、退出标准、unit 与 milestone 路径和精确 worktree/branch 计划。worker 自建并拥有现场，不设置 harness 自动 worktree isolation，不接管已派出的实施。
- 仅在无依赖和写冲突时并行。后续审查、验收、CI 或用户反馈发现的问题由主 Agent 修复，不新派或唤醒修复 worker；修复后仍需适用的独立复验。
- 派发与复用遵循 workflow 的职责边界与下述派发适配；Codex 派发前读取 [适配表](references/codex-execution-notes.md)；等待完成或 attention 通知，不轮询催进度。收到 blocker 后处理授权范围内问题，已确认需求或关键设计变化交回 author。
- 实施中发现新增影响时补充本次问题与能力选择；专项可与代码审查合并或按工作量分开，不能因最初未选而遗漏。
- 签收以最终 unit tree 的退出标准和所选能力证据为准，commits 与运行产物必须可达；口头 DONE 不足以签收。整体体验或判据反馈按受影响流程查明共同成因，集中修正后复验。

## 独立审查

按 [workflow 审查阶段](../../docs/development/change-workflow.md#阶段-4selected-validation-gates) 保持本生命周期底线，按 unit 已划分的审查编组和 [能力组合](../../docs/development/skill-composition.md) 派发（新增影响时按需调整编组）。代码正确性、实现覆盖与 delta 校对一次完成；专项按影响组合，不按能力逐行拆 Agent。

真实旅程、前端体验或运行时 Context 审查需要启动服务或运行产物时，由主 Agent 按[项目规则与环境](../../docs/development/project.md)集中准备隔离现场，交接活着的运行入口、版本、授权、配置清单、原始日志/轨迹/截图路径与场景增量。**在所有依赖该现场或运行产物的独立审查者完成观察并收口前，禁止停服或删除临时运行目录**，也不对需要实测活栈的审查者施加“仅只读看源码”限制。共享有效构建和原始产物，不以作者成功摘要替代独立观察。

派发前必须读取 [审查输入与收口](references/validation.md) 后对冻结版本派发，要求审查者按三态裁决返回（`Approved` / `Changes Requested` / `Blocked (Inconclusive)`）；执行者只返回结论或写 caller 指定的独占结果位置，由 owner 串行归集 `review.md`。任何未关闭的 `fail` 或 `inconclusive` 均阻断 `Approved` 与归档。判真实际问题，主 Agent 批量修复后一次复验失效判断（含受影响的运行时/旅程/Context 证据，不得沿用修复前已失效的 E2E 摘要）。检查尚在执行记 pending，不能为等待另一份报告再制造 findings 或复审。

## 交付与恢复

沿 [分支规则](../../docs/development/change-workflow.md#开发基线与-pr-目标)确定的基线/交付分支按 change-workflow 完成 final sync 与门禁有效性判断、delta 校正及适用的 corrected-delta 核对（可并入静态审查，无 delta 不空跑）、canonical 归并、项目要求的本地检查、完整 archive（目录名不变时既有 `docs/changes/ids/<id>.md` 无需修改；提交本 unit 时确认已纳入登记文件）及约定交付。使用远端评审时读 [PR 模板](references/pr-body-templates.md)。有真实 Promotion Candidates 才归并到唯一权威位置，不强制生产新知识。

改动适用[关键旅程录屏](../../docs/development/change-workflow.md#关键旅程录屏)时，由主 Agent 在最终受审版本按[录屏方法](../product-journey-review/references/journey-recording.md)录制并自看，修复改变所录行为则重录；录屏随最终输出交给 owner，不写进 PR，不替代独立审查观察。

用户明确要求仅推送试验分支或暂不 PR 时只完成授权交付，尚待试验的 unit 保持 active，后续依据明确的交付约定继续。

按 [worktree 保留与清理规则](../../docs/development/change-workflow.md#pr-合入后的-worktree-清理) 保留或清理开发 worktree，并核实结果。验证结束按 [测试资源回收](../../docs/development/project.md#隔离运行与资源回收) 回收本轮资源并核实；例外保留须交代 owner 和回收触发；阻塞时保留恢复证据并停掉自己启动的进程。milestone 临时现场仍由 worker 在集成后清理。未经授权不 merge。

开放 PR 恢复和现场规则见 [recovery](references/recovery.md)；在 Codex 派发且需工具适配时读 [execution notes](references/codex-execution-notes.md)。输出最终 head、有效门禁摘要、关键旅程录屏位置（或不适用依据）、worktree 保留/清理状态和残留事项。存在 PR 或合并请求时报告链接和必需检查的状态。

收尾同步时按 [change-merge 的集成检查](../change-merge/SKILL.md#集成检查) 核对双方业务保证。另有合入授权时由该 skill 执行合入。
