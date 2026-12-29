# Change Workflow

本文定义可在项目中采用的开发变更生命周期，说明什么时候建立 change unit、如何选择 Full、Bugfix lite 或快速开发、各阶段怎样流转，以及每类 unit 的门禁。

流程与能力分工、按需加载和组合见 [skill-composition](skill-composition.md)。各流程 skill 组织阶段，选中的能力提供专业方法；[`../changes/README.md`](../changes/README.md) 负责 unit 的目录、命名、文件归属和归档位置。

## 什么时候不建 unit

以下小修可以直接修改、验证和提交：

- 单文件、无行为变化、无设计决策的 typo、注释、常量值、配置目录路径或日志级别调整；
- 纯重命名、局部 inline 或删除死代码；
- 已合并 unit 的内部清洁，使用 `chore` commit 并关联原 unit。

判据是能否写出有意义的首文档：如果没有用户视角的需求、问题、架构动机或性能目标需要对齐，就不建立 unit。用户能够感知到错误行为时，建立 bugfix unit。

## Full、Bugfix lite 与快速开发

| 路径 | 适用条件 | 首文档 | 省略的阶段 |
|---|---|---|---|
| Bugfix lite | 单 milestone、影响面小、无独立设计决策、不需要独立回归矩阵的 bugfix | `fix.md` | 独立 design 和默认全产品旅程；专项按实际影响选择 |
| Full | feat、refactor、perf；或跨多个 milestone、需要独立回归矩阵、根因横跨多个模块的 bugfix | `spec.md`、`motivation.md` 或 `incident.md` | 不省略下述 Full 门禁 |
| 快速开发 | 用户明确选择边对齐、边实现、边测试，并在实现后补齐正式记录 | 实现后补 `spec.md`、`motivation.md` 或 `incident.md`，以及 as-built `design.md` | 事前 Gate 1/2、orchestrator/worker、重复用户验收 |

Bugfix 默认选择 lite；实施前发现影响面扩大时升级为 Full。快速开发必须由用户明确选择，Agent 不能因为想减少文档或门禁而自行切换。

## 总流程

```text
Full
  change-spec-author
    ├─ change-spec-reviewer（可选）
    └─ change-design-author
         → R1 创建独立 change-design-reviewer
         → 仅实质变化复审，按上下文需要复用或交接
         → 选择实施方式
            ├─ 默认简化流程：change-orchestrator-simple → 自主组织实现
            └─ 用户点名原流程：change-orchestrator → 按需派发 change-impl-worker(s)
         → 按本次问题组合独立审查能力
         → canonical spec 归并
         → 项目要求的本地检查
         → archive
         → 按项目与授权交付，适用时提交 PR / 合并请求并等待必需检查

Bugfix lite
  change-spec-author（fix.md 前两段）
    → 选择实施方式
       ├─ 默认简化流程：change-orchestrator-simple → 自主实施单个 M1-fix
       └─ 用户点名原流程：change-orchestrator → 按需派发单个 change-impl-worker
    → change-code-review + 按影响选择的能力
    → 必要的 canonical spec 归并
    → 项目要求的本地检查
    → archive
    → 按项目与授权交付，适用时提交 PR / 合并请求并等待必需检查

快速开发
  用户与 Agent 持续对齐、实现和测试
    → 用户亲自测试并确认结果
    → change-fast-close
       → 建立 unit，补首文档、as-built design 与必要的 delta-spec
       → change-code-review + 按影响选择的能力
       → canonical spec 归并
       → 项目要求的本地检查
       → archive
       → 按授权完成本地提交、push 或远端评审
```

`change-retro` 是完成后的可选取证流程，不属于交付门禁。

## 快速开发模式

快速开发适合用户希望在同一段交互中持续给反馈、Agent 持续修改、用户直接体验结果的工作。它改变的是 change 文档形成的时间：实现可以先发生，交付前仍要把最终用户意图、实际设计、契约变化和 code review 结果写回仓库。

这条路径遵守以下约束：

- 只有用户可以明确选择快速开发；未选择时仍按 Full 或 Bugfix lite 判断；
- 首文档来自原始对话和用户决定，不能只根据最终代码反推需求；
- `design.md` 是标明事后形成的 as-built design，必须以实际代码、diff、测试和已确认决策为依据；
- 不补造没有发生过的 milestone、`tasks.md`、`progress.md`、design review 或独立产品验收记录；
- 用户亲自测试并确认结果后才能进入 `change-fast-close`；本路径不再重复产品验收；
- 保留独立代码审查，并按实际影响组合必要能力；用户已经充分确认的体验和旅程直接复用，不再默认另派产品验收。修复改变用户可观察行为时，用户重新确认受影响旅程；
- 收尾未完成或用户尚未确认时，unit 保持 active。

`change-fast-close` 负责锁定现有 diff、建立事后 unit、回填文档、执行 code review、归并 canonical spec 并按用户授权交付。

## 按任务选择能力

按 [流程与能力组合](skill-composition.md) 选择本次具体问题、能力和证据，不按角色套餐或文件名加载所有 skills。

- Full：在 design 中形成“本次审查安排”，设计 reviewer 检查重要目标与实际影响有无遗漏；能力的设计模式用于方案判断，实施模式用于最终产物。
- Bugfix lite：在 fix 中说明受影响问题和证据，保留独立代码审查；需要 Context/体验等专项时组合执行，不补 Full design 或默认全产品验收。
- 快速开发：开始时在已有记录中简述选择，随着实际改动更新；收尾在 as-built design 校正，不伪造事前计划，复用已发生且充分的用户验收。
- 不建 unit 的小修：按实际影响自检，不因使用能力自动增加 unit 或独立门禁。

模型可见内容及其生命周期受影响时选择 [Agent Context](../../skills/agent-context-review/SKILL.md)，界面信息组织或交互受影响时选择 [前端体验](../../skills/frontend-experience-review/SKILL.md)。其余按具体目标选择。实施发现新增影响则补对应问题；不自动扩大成全能力审查，也不因最初漏选而放行缺口。

## 开发基线与 PR 目标

先按 [项目规则与环境](project.md) 核对当前 checkout、工作区、开发基线、集成分支及交付方式。用户的任务约定和业务仓规则优先。项目有远端时，从约定的上游同步基线；仅本地项目以当前任务约定的本地分支或提交为基线，并记录它。首文档、设计和实施沿用同一基线约定，只提交本 unit 产物。使用 PR 或合并请求时显式设置并核对目标分支。

按授权完成本地提交、push、PR 或合并请求。暂不 PR、尚待试验或需先提交 Draft 时，遵循本次交付范围。目标分支本身不授予推送、合并或部署权限。

## 阶段 1：首文档

`change-spec-author` 与用户收口“做什么”或“出了什么问题”，产出 `spec.md`、`motivation.md`、`incident.md`，或 lite 路径的 `fix.md`。

门禁 1 通过要求：

- 原始需求和澄清记录保真；
- 用户场景、范围与非目标已经收口；
- Requirement/Scenario 只描述用户或消费者可观察结果；
- bugfix 的 RCA 已到达根因；
- 文档没有模板注释、TBD 或待澄清项。

`change-spec-reviewer` 是可选的独立复核：用户明确要求 review，或 author 希望独立复核时调用。它不是 Full 流程的默认强制门禁，`change-design-author` 的启动不依赖 `spec-review.md`。

Bugfix lite 在 `fix.md` 的“现象/复现”和“根因”两段完成后直接进入实施；“修复”和“验证”由选定的实施流程回填。

## 阶段 2：设计

Full unit 由 `change-design-author` 基于首文档、current specs 和真实代码产出：

- `design.md`，包括现状、关键决策、接口与数据流、风险和回退，以及本次问题、能力和证据安排；
- 有待通过画面或交互对齐的设计决定时，按 [原型边界](../../skills/frontend-experience-review/references/prototype-and-runbook.md#原型的判断范围) 提供或复用原型；
- 按[收录判据](../specs/CONTRIBUTING.md#哪些行为进入长期契约)给出面向 canonical specs 的 delta-spec，或说明沿用既有契约的依据；
- milestone 表和仅含 `.gitkeep` 的 milestone 目录骨架。

`tasks.md` 和 `progress.md` 不在设计阶段预填。原流程中，worker 开始一个已派发的 milestone 时从
模板创建两份简短记录；它们记录实际实施块、进展和验证，不预设 roadpoint 或台账字段。

### 门禁 2：独立设计审查闭环

一个 unit 的 Gate 2 由独立 `change-design-reviewer` 审查，历史保留在同一报告：

1. 没有历史 Round 时创建独立 reviewer，R1 必须做 `full` review。
2. author 核实 findings、记录 Author Resolutions 并修订受审内容。
3. 实质设计变化由 reviewer 根据实际影响选择 `closure`、`delta` 或 `full`；纯格式、路径归档等不改变设计语义的变化，由 author 记录 diff 与 retained 依据，不新增审查 Round。
4. 所有轮次按时间追加到同一个 `design-review.md`，不得覆盖旧 Round。

门禁 2 通过必须同时满足：

- 最后一个完整 Round 为 `Approved`；
- `0 CRITICAL / 0 WARNING`；
- author 核实所有 findings 和 recommendations 后确认没有实质问题，重要目标和影响没有漏选审查方法；
- 最后一轮之后，首文档、design、delta-spec、prototype 和 milestone 骨架没有未经审查的实质变化；非实质变化有 retained 依据。

设计复审按下述上下文选择规则复用或交接，记录旧/新 reviewer、原因及历史报告。替代者核实历史发现、差异与证据后自行决定范围；证据不足时 full，不能只凭上轮 Approved 放行。涉及职责或公共接口的设计需明确责任归属，并比较复用既有能力与新增机制，不能只检查依赖是否合法。

### 子 Agent 的派发与上下文

首轮只派发范围明确、可独立完成且收益足够的实施任务；后续修复、环境命令和格式收尾由主 Agent 直接完成。需要历史推理时复用原 Agent；独立新任务或旧上下文过大时可新建，并仅交接目标、范围、版本、历史 findings 和证据位置。保留必要历史而非复制整段会话。缓存失效可能让旧上下文再次产生大量输入，不假定复用一定省 Token，不规定固定 TTL，也不通过保活调用维持缓存。独立审查始终与受审实现/设计作者分离，换上下文不能把作者变成独立 reviewer。

## 阶段 3：实施

Full unit 在 Gate 2 通过后、Bugfix lite 在首文档收口后，均有两种实施方式：

| 实施方式 | 触发条件 | 实施组织 | 固定交付要求 |
|---|---|---|---|
| 原流程 | 用户点名 `$change-orchestrator` | `change-orchestrator` 建立 unit worktree；首轮按独立交付收益决定是否将 milestone（包括 Bugfix lite 的 `M1-fix`）派 worker；后续问题由主 Agent 直接修复 | 完成全部 milestone、适用门禁、契约归并、归档和适用的交付检查 |
| 简化流程 | 默认 | 默认主 Agent 在一个 unit worktree 内端到端实施与集成，仅将有独立交付收益的具体任务派给 subagent；不按层机械拆 worker，不强制 milestone worktree、roadpoint 或过程台账 | 完成全部 milestone、适用门禁、契约归并、归档和适用的交付检查 |

两种方式共享各自已经确认的首文档、milestone 目标和工程质量底线；Full 额外共享已通过 Gate 2 的 design。默认使用简化流程；用户点名 `$change-orchestrator` 时使用原流程。实施方式只改变实施组织，不改变需求、设计和交付标准。Bugfix lite 在两种方式下都保持唯一的 `M1-fix`。

原流程中已派发给 worker 的 milestone：

- orchestrator 提供精确的 milestone worktree/branch 计划；worker 作为 creator-owner 创建并核对
  自己的现场，完成实现、rebase、unit 集成和清理；
- worker 根据任务自主拆分，按 Red/Verify → Green 的验证纪律实施，并先跑最窄验证；不强制
  roadpoint 数量、plan commit 或逐步骤 push；
- 只修改 milestone 范围内的文件；
- worker 开始时创建简短 `tasks.md`、`progress.md`；`evidence/` 仍按验证需要创建。两份记录只补充
  design 行、commits、测试结果和 evidence，不替代它们；
- 在自己的 worktree 提交，完成后合入 unit 分支，按约定决定是否 push；orchestrator 根据实际 delta 判断既有 gate
  是否失效。

实施中发现 design 错误、遗漏或无法执行时，worker 必须暂停受影响编码并通知 orchestrator，并在
`progress.md` 写明事实和恢复条件。design/spec 由对应 owner 修订，worker 不维护影子方案。

两种流程都以 milestone 退出标准能够从最终 unit tree、commits、测试和实际 evidence 逐条复核为
准；两份简短过程记录用于恢复和交接，不以文档形式取代这些证据。实施提交与证据摘要在 unit 分支汇总、所需原件已按[证据规范](evidence.md#截图与录屏的交接)交接后，进入验收阶段。

## 阶段 4：selected validation gates

两条实施流程共享本次执行安排与以下底线，不在各入口复制角色矩阵：

| 路径 | 实施审查与证据 |
|---|---|
| Full | 独立代码审查包含需求/设计覆盖；按实际影响组合专项。存在用户旅程时须有真实入口与决定性结果的独立判断；零用户面不制造产品旅程 |
| Bugfix lite | 独立代码审查与受影响问题的必要证据；不默认派完整产品旅程 |
| 快速开发 | 独立代码审查及必要专项；复用已记录的用户验收，不重做已充分覆盖的体验与旅程 |

流程对同一冻结版本按 [组合规则](skill-composition.md#组合执行) 派发。审查者与受审对象作者分离；不同能力可以由同一人执行，不固定“一能力一 Agent”。同一独立审查者一次核实现正确性、需求遗漏与设计一致性，不另设 verifier。需要追加独立核验时，给出具体争议或未确认条件。

能力返回问题、判断、实际版本、证据和限制；审查编组的整体裁决采用三态（`Approved` / `Changes Requested` / `Blocked (Inconclusive)`），不得用二元裁决迫使审查者把缺失的必要观察塞进非阻塞警告后放行。流程统一归集到 `review.md` 并保留归属，不让多个执行者并行编辑/提交同一报告。同一缺陷只记录一次；等待另一项结果属于 pending，不生成新的 WARNING。必要观察无法取得是 inconclusive，**未关闭的 `fail` 或 `inconclusive` 阻断 `Approved` 与归档**。

后续问题由主 Agent 判真并修复，不派或唤醒修复 worker。批量修复后冻结版本，按真实 delta 一次复验失效问题（含受影响的运行时/旅程/Context 证据，不得沿用修复前已失效的自测摘要）；必要时扩大范围，不以提交号、报告或格式变化机械触发全审。真实需求/关键设计变化仍交回 author，快速开发的可观察变化交用户确认。

共享可信版本、测试、构建和现场；当所选门禁依赖活栈、真实画面或运行日志/轨迹时，**在所有相关独立审查者完成观察并收口前保持现场与原始运行产物可用，禁止提前停服或删除临时目录**，也不对需要实测的审查者施加“仅只读看源码”限制。所谓共享证据仅指审查者可直接读取的原始产物（日志、轨迹、状态快照、截图、命令输出），不以作者成功叙述替代。先稳定 fixture、完成窄测试再扩大验证，不因换角色重复全量。代码未变不能使从未充分观察的体验自动通过。

流程收口核对重要目标与关键设计均有对应结论、阻塞问题已关闭、必要证据充分且适用于最终版本。方法与统一模板见 [validation](../../skills/change-orchestrator/references/validation.md)。

### 关键旅程录屏

最终改动改变了用户能看到或操作的旅程时，交付附带最终版本的关键旅程录屏，让项目 owner 不读报告也能判断流程是否合理、体验是好是坏。录法见 [关键旅程录屏](../../skills/product-journey-review/references/journey-recording.md)，工具、保存位置与展示方式由项目提供。

| 本次改动 | 录屏要求 |
|---|---|
| 新增或改变界面与交互、多步用户旅程、等待与反馈状态、首次使用或配置向导，或在聊天等用户界面中可见的 Agent 行为（消息节奏、卡片、审批、委派结果） | 录 1～3 个核心场景（同平台默认加章节卡合成 1 条视频） |
| 可见缺陷修复（闪烁、跳动、点击无反应、状态错误等）或小范围界面调整 | 短的前后对照：修前复现与修后同一步骤（默认加章节卡合为 1 条） |
| 无用户可见面（内部重构、契约、CI、评测、文档与流程）、无可感知差异的性能改动、可见旅程不变的模型 Context 调整 | 不录 |

- Full 在 design 的本次审查安排中写明录屏计划（旅程或 Scenario、平台与视口、是否前后对照）或不录的依据，设计审查检查它与实际影响是否相称；Bugfix lite 在 fix 的审查安排中写一行。实施中影响变化时同步更新。
- 录屏随最终交付回复交给项目 owner，给出 owner 能直接打开的位置、章节与版本；不写进 PR 或提交到仓库，项目另有约定渠道时从其约定。
- 收尾 owner 负责交付录屏：在最终受审版本、审查所用的同类真实现场录制，可复用独立审查者操作同一版本时留下的录屏原件。之后的修复改变了所录行为时，重录受影响片段。
- 录屏是给人看的交付展示和原始产物，不是门禁裁决，不替代独立审查者的亲自观察；录制中看到的问题按审查发现处理，不能剪掉后交付。
- 适用但缺少录屏时交付未完成。只有客观限制（如必须真机、个人外部账号或付费凭据）可以豁免，须在交付说明写明原因和替代证据（如按顺序排列的截图），不能以耗时为由省略。
- 快速开发中用户已亲自体验并验收的旅程默认不录，用户要求时按同一方法补录；用户明确表示某个 unit 不需要录屏时遵循。
- 跨小时或跨天的旅程（定时、提醒、长期等待）使用项目认可的逻辑时钟或时间压缩环境录制并标注；无法压缩时录关键节点片段。

## 收尾

原流程由 `change-orchestrator` 收尾，简化流程由 `change-orchestrator-simple` 收尾，均按以下顺序完成交付：

1. 同步目标集成分支（按[开发基线与 PR 目标](#开发基线与-pr-目标)确定），比较集成增量对各问题和能力证据的影响；受影响判断须重跑、局部复验或记录 retained 依据，不能用“rebase 无冲突”或 CI 代替失效判断。
2. 在门禁对最终集成树仍然有效后，根据实际实现校正 delta-spec。由本次独立代码审查者对校正结果核对实现与测试，可并入同一任务；校正后尚未审查的部分补做 corrected-delta，已覆盖且未变的结论保留，无 delta 时记录 no spec delta，不空跑。通过后归并到 `docs/specs/<package>/<area>.md`；Bugfix lite 同样按[长期契约收录判据](../specs/CONTRIBUTING.md#哪些行为进入长期契约)决定：恢复已有保证时记录 no spec delta；确有契约变化时由当前实施流程补齐、核对并归并。
3. 执行项目要求的本地检查；有远端 CI 时，按项目配置运行适用的本地等价检查。归档前再次判断门禁后新增提交和目标集成分支推进是否使结论失效。
4. 将整个 unit 从 `docs/changes/<unit>/` 移入 `docs/changes/archive/<unit>/`。
5. 项目采用远端评审且本次已授权时，显式设置并核对目标 base，创建 PR 或合并请求，等待适用的必需远端检查；CI 或 review 小修改变代码后，重新执行受影响门禁。仅本地交付时记录最终提交和有效门禁。

适用检查通过后收尾 owner 按约定交付。归档表示 unit 已达到可交付状态，合并状态以实际集成分支为准。

每次实际执行门禁都记录 `validated_at`（实际核对的 unit tree）和 `executed_base`（执行时与目标集成分支的 merge-base）；最终 sync 后再记录 `effective_base` 和 `effective_through`。交付记录须同时展示这些值，区分“在哪里真正执行过”和“经过失效判断后结论有效到哪里”。开放 PR 后若再次同步目标集成分支，重新执行同一套门禁失效判断。

快速开发由 `change-fast-close` 收尾，继续使用已经记录的用户验收，不补独立对账或重复产品验收。若交付时需要在 code review 或用户确认后同步目标集成分支，同样必须判断其增量是否使 code review 或用户验收失效；内部变化重跑 code review，用户可观察行为可能变化时交回用户确认。

开放 PR 的同一交付会话可以继续处理自包含小修。会话退出后，恢复前必须核对 unit branch、PR head 和 clean worktree；需要修改 design 或新增 milestone 的反馈交由人判断，不能在 archive 中启动第二套生命周期。

### PR 合入前的业务语义检查

收尾同步及实际合入前均须执行 [change-merge 的集成检查](../../skills/change-merge/SKILL.md#集成检查)，适用于原流程、简化流程、快速开发与跨会话接手。检查当前变更与目标分支的业务保证能否同时成立。归档后目标分支推进或 PR 更新，即使没有再次同步，也须在合入前核对新增影响。已覆盖且仍有效的判断直接复用。仅在获得合入授权后由 change-merge 执行合入。

### PR 合入后的 worktree 清理

本规则适用于常规实施、快速开发及后续合并或部署。远端评审以合入事件触发；仅本地项目在完成约定的本地集成且无需保留 worktree 时清理。交付尚未集成时保留现场：

- PR 已创建但未合入时，保留该任务的开发 worktree 供审查和修改；CI 全绿、unit 文档归档或本轮回复结束都不触发删除。验证结束按 [测试资源回收](project.md#隔离运行与资源回收) 回收临时资源；例外保留须记录 owner 和回收触发。资源回收不等于移除 worktree。milestone 临时现场仍按原流程在集成后由 worker 清理。
- 获授权执行 PR 合并的 Agent 在确认远端已合入后，接手该任务的开发 worktree 清理，在本轮结束前完成；后续会话处理同一任务时若发现 PR 已合入而目录仍在，也补做清理，包括此前归档失败的遗留现场。不因本规则自行合并 PR。
- 清理前核实具体路径与本次交付的对应关系、提交已保存、约定的集成已完成、无其他未提交工作或活进程，并保留必要的本地测试证据。只清理本任务创建且已完成使用的 worktree。
- 按项目和宿主使用的 worktree 管理方式清理；普通 Git worktree 使用 `git worktree remove`。随后核实目录与 Git worktree 登记确实已移除。用户要求继续保留、检查不满足或清理失败时，报告路径、具体原因和下次清理触发。

## 角色边界

| 角色 | 负责 | 不负责 |
|---|---|---|
| `change-spec-author` | 用户意图、范围、验收标准、RCA | 技术方案、代码 |
| `change-spec-reviewer` | 按需独立复核首文档质量 | 修改首文档、审实现、充当默认门禁 |
| `change-design-author` | 现状 grounding、方案、delta-spec、milestone | 产品代码 |
| `change-design-reviewer` | 独立审查设计，按实质变化和证据决定复审范围 | 修改方案或实现 |
| `change-orchestrator` | sync、调度、判真、直接闭环、门禁、契约归并、归档和适用的交付检查 | 接管已派发的 implementation milestone |
| `change-orchestrator-simple` | 在 unit worktree 内自主组织实现，并负责适用门禁、契约归并、归档和适用的交付检查 | 改写已经确认的需求、设计或交付标准 |
| `change-impl-worker` | 首轮已派发 milestone 的实现、测试和适用证据 | 擅自改写需求或绕过设计 |
| `change-fast-close` | 为已完成的快速开发 diff 补 unit、as-built design、用户验收记录、code review、契约归并和归档 | 伪造事前流程、代替用户验收 |
| `change-code-review` | diff 正确性、需求覆盖、设计一致性与 delta 校对 | 替代专项证据、直接修 finding |
| 按需能力 | Context、前端体验、产品旅程、性能或架构的专业判断 | 自行新增 Gate、扩大授权或决定交付 |

## 权威边界

- 本文负责是否建立 unit、Full/Bugfix lite/快速开发路径、实施方式、生命周期、角色组合和门禁选择。
- [skill-composition](skill-composition.md) 负责流程/能力/规范分工、选择、组合及结果交接；每个 `skills/*/SKILL.md` 只维护自身方法与约束。
- [`../changes/README.md`](../changes/README.md) 负责 unit 的目录、命名、文件归属和归档位置。
- [`../specs/CONTRIBUTING.md`](../specs/CONTRIBUTING.md) 负责 canonical spec 与 delta-spec 的内容规范。

这些位置发生冲突时暂停流程，先核对已经生效的规则并同步修正文档；不能由 agent 临场选择一份顺手的版本。
