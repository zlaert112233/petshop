# FinMatrix v6：评测与反馈系统独立演进说明

这次 `v6` 的核心目标很明确：

把原来混在 `结果治理` 和 `人机执行` 里的 `评测`、`反馈`、`回灌优化`，真正拆成一条独立的生产级系统主线。

在 `v5` 里，虽然已经有：

- `LLM Evaluator`
- `Feedback Learning Loop`

但它们仍然不够独立，表达上更像“两个能力点”，而不是“一套完整的评测反馈系统”。

所以 `v6` 的演进重点是三件事：

1. 把 `Online Evaluator` 从 `The Gauntlet` 中抽成独立评测节点
2. 把 `Feedback Learning Loop` 从执行层升级成独立 `Eval & Feedback System`
3. 打通 `Trace -> Eval -> Failure Triage -> Optimization Router -> 系统回灌` 的闭环

## v6 架构图

```mermaid
flowchart TB
    classDef frontend fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef gateway fill:#fff2cc,stroke:#d6b656,stroke-width:2px;
    classDef control fill:#dae8fc,stroke:#6c8ebf,stroke-width:2px;
    classDef memory fill:#fde9d9,stroke:#c97b30,stroke-width:2px;
    classDef rag fill:#d5e8d4,stroke:#82b366,stroke-width:2px;
    classDef agent fill:#e1d5e7,stroke:#9673a6,stroke-width:2px;
    classDef validation fill:#f8cecc,stroke:#b85450,stroke-width:2px,stroke-dasharray: 5 5;
    classDef execute fill:#cce5ff,stroke:#0066cc,stroke-width:2px;
    classDef eval fill:#ffe6cc,stroke:#d79b00,stroke-width:2px;
    classDef infra fill:#e0e0e0,stroke:#666,stroke-width:2px;

    subgraph EDGE["1. 入口与接入层"]
        direction TB
        FE["Vue Frontend<br/>对话 / 看板 / 审批 / 工单"]:::frontend
        API["FastAPI API Layer<br/>REST / SSE / Auth / Rate Limit"]:::gateway
        PG["Policy Guard<br/>越权拦截 / Prompt 注入防护 / 问题边界"]:::gateway
        FE <--> API
        API --> PG
    end

    subgraph CTRL["2. 请求理解与编排控制层"]
        direction TB
        CE["Context Engineering Layer<br/>上下文装配 / 压缩 / 优先级 / Prompt Builder"]:::control
        IR["Intent Router<br/>规则优先 + LLM 兜底"]:::control
        LT["LLM Gateway / Semantic Translation<br/>模型路由 / 结构化转换 / 成本控制"]:::control
        TS["Task Service<br/>任务状态 / 幂等 / Trace 关联"]:::control
        WF["Workflow Engine<br/>同步 / 异步 / 挂起 / 重试"]:::control
        ORCH["Orchestrator Agent<br/>任务拆解 / Agent 选择 / 结果汇总策略"]:::control
        PG --> CE --> IR --> LT --> ORCH
        ORCH <--> TS
        ORCH <--> WF
    end

    subgraph MEM["3. 记忆系统"]
        direction TB
        MM["Memory Manager<br/>写入 / 检索 / 压缩 / TTL / 权限隔离"]:::memory
        WM["Working Memory<br/>短期工作记忆"]:::memory
        TM["Task Memory<br/>任务状态 / 工具轨迹"]:::memory
        UM["User Memory<br/>角色 / 偏好 / 关注维度"]:::memory
        EM["Episodic Memory<br/>历史案例 / 复盘经验"]:::memory
        MM --> WM
        MM --> TM
        MM --> UM
        MM --> EM
    end

    subgraph RAG["4. 在线 RAG 与知识平台"]
        direction TB
        QR["Query Rewrite<br/>查询重写 / 指代消解"]:::rag
        RTR["Retriever + Reranker<br/>混合检索 / 重排"]:::rag
        APK["Agent Domain KB<br/>利润 / 库存 / 渠道 / 工单知识域"]:::rag
        SKB["Shared Vector KB<br/>SOP / 规则 / 模板 / 案例"]:::rag
        MS["Metric Semantic Layer<br/>指标口径 / 维度映射 / 业务语义"]:::rag
        QR --> RTR
        RTR --> APK
        RTR --> SKB
    end

    subgraph AGT["5. 专业 Agent 集群与分析服务层"]
        direction TB
        PA["Profit Analysis Agent"]:::agent
        IA["Inventory Risk Agent"]:::agent
        CA["Channel Diagnosis Agent"]:::agent
        TA["Ticket Coordination Agent"]:::agent
        SA["Summary Agent"]:::agent
        PS["Profit Service"]:::agent
        IS["Inventory Service"]:::agent
        CS["Channel Service"]:::agent
        TKS["Ticket Service"]:::agent
        ALS["Alert Service"]:::agent
        ORCH --> PA
        ORCH --> IA
        ORCH --> CA
        ORCH --> TA
        PA --> PS
        IA --> IS
        CA --> CS
        TA --> TKS
        PS --> SA
        IS --> SA
        CS --> SA
        TKS --> SA
        ALS --> SA
    end

    subgraph VALID["6. 结果校验与治理漏斗 The Gauntlet"]
        direction TB
        OV["Pydantic Output Validator"]:::validation
        RG["Python Rule Gate"]:::validation
        TC["Trajectory Check"]:::validation
        VR["Validated Result Router"]:::validation
        SA --> OV --> RG --> TC
    end

    subgraph EXEC["7. 人机协同与执行层"]
        direction TB
        AC["Approval Center<br/>人工确认 / 任务派单 / 工单流转"]:::execute
        EXE["Deterministic Execution<br/>审批后执行外部动作"]:::execute
        CL["Work Order Closure / Execution Outcome<br/>工单闭环 / 执行结果"]:::execute
        VR --> FE
        VR --> AC --> EXE --> CL
    end

    subgraph EVAL["8. Eval & Feedback System"]
        direction TB
        TR["Observability & Trace Store<br/>Trace / Tool Log / Outcome / Cost"]:::eval
        EC["Eval Case Repository<br/>Golden Cases / Regression / Safety Cases"]:::eval
        OE["Online Evaluator<br/>LLM Judge / Rule Eval / Safety Eval"]:::eval
        RR["Offline Eval Runner<br/>能力评测 / 回归评测 / 红队测试"]:::eval
        FC["Feedback Event Collector<br/>用户纠错 / 审批结果 / 工单闭环"]:::eval
        RCA["Failure Triage & Root Cause Analyzer<br/>失败分类 / 根因归因"]:::eval
        ORT["Optimization Router<br/>回灌规则 / 上下文 / 知识 / 服务"]:::eval
        TR --> OE
        EC --> OE
        TR --> RR
        EC --> RR
        FC -. 反馈样本入库 .-> EC
        FC --> RCA
        OE --> RCA
        RR --> RCA
        RCA --> ORT
    end

    subgraph DATA["9. 数据与基础设施层"]
        direction LR
        DQ["Data Ingestion & Data Quality"]:::infra
        DWH["Data Warehouse / ODS / DM"]:::infra
        PGDB[("PostgreSQL")]:::infra
        REDIS[("Redis")]:::infra
        OSS[("Object Storage")]:::infra
        VDB[("Vector DB")]:::infra
    end

    CE -. 读写记忆 .-> MM
    IR -. 上下文补充 .-> MM
    ORCH -. 读写记忆 .-> MM
    CE --> QR

    LT -. 模型调用统一出口 .-> PA
    LT -. 模型调用统一出口 .-> IA
    LT -. 模型调用统一出口 .-> CA
    LT -. 模型调用统一出口 .-> TA
    LT -. 模型调用统一出口 .-> SA

    RTR -. 知识注入 .-> ORCH
    RTR -. 知识注入 .-> PA
    RTR -. 知识注入 .-> IA
    RTR -. 知识注入 .-> CA
    RTR -. 知识注入 .-> TA
    MS -. 指标口径约束 .-> PS
    MS -. 指标口径约束 .-> IS
    MS -. 指标口径约束 .-> CS

    PS --> DWH
    IS --> DWH
    CS --> DWH
    TKS --> PGDB
    TS --> PGDB
    WF --> REDIS
    MM -. 持久化 .-> PGDB
    MM -. 短期状态 .-> REDIS
    MM -. 语义记忆 .-> VDB
    RTR -. 检索 .-> VDB
    DQ --> DWH
    OSS -. 文档快照 .-> SKB

    TS -. 任务 Trace .-> TR
    WF -. 执行 Trace .-> TR
    ORCH -. Agent Trace .-> TR
    PA -. 工具 / 推理 Trace .-> TR
    IA -. 工具 / 推理 Trace .-> TR
    CA -. 工具 / 推理 Trace .-> TR
    TA -. 工具 / 推理 Trace .-> TR
    VR -. 结果 Outcome .-> TR
    FE -. 用户纠错 .-> FC
    AC -. 审批结果 .-> FC
    CL -. 闭环反馈 .-> FC

    TC --> OE
    OE --> VR

    ORT -. 优化意图规则 .-> IR
    ORT -. 优化上下文策略 .-> CE
    ORT -. 更新长期记忆策略 .-> MM
    ORT -. 优化知识库 / 案例 .-> SKB
    ORT -. 更新规则门 .-> RG
    ORT -. 修正分析服务 .-> PS
    ORT -. 更新评测集 .-> EC

    TR -. Trace / Eval Logs .-> PGDB
    EC -. Case / Report .-> OSS
```

## 为什么 `v5` 还不够

`v5` 的问题不是没有评测，而是评测和反馈还没有被真正系统化：

- `LLM Evaluator` 还混在 `The Gauntlet` 里，不容易看出它其实属于评测系统
- `Feedback Learning Loop` 只放在执行层后面，容易让人误以为反馈只来自“执行后”
- 图里没有明确体现 `Golden Case`、`回归评测`、`安全评测`、`失败归因`
- 图里虽然画出了“优化意图规则 / 优化上下文策略”，但没有画出中间的处理链

所以 `v6` 要解决的不是“多加一个框”，而是把：

`线上运行 -> 评测 -> 失败分类 -> 优化回灌`

这条链彻底画清楚。

## v6 的核心边界

### 6. `The Gauntlet`

这层只回答一个问题：

`这个结果现在能不能放出去？`

它负责运行时治理：

- 结构是否合规
- 业务规则是否通过
- 轨迹是否异常
- 是否需要进入在线评测
- 最终结果该不该被路由到前端或审批

### 7. 人机协同与执行层

这层只回答一个问题：

`这个结果如果要落动作，应该怎么由人确认并执行？`

它负责：

- 人工确认
- 任务派单
- 工单流转
- 执行结果沉淀

### 8. `Eval & Feedback System`

这层回答的是另外一个问题：

`我们怎么知道这次做得对不对，以及以后怎么做得更好？`

它负责：

- 存 Trace
- 做在线评测
- 跑离线回归
- 收用户纠错和审批结果
- 对失败样本做分类和根因归因
- 把优化动作回灌给系统其他模块

## `Eval & Feedback System` 各模块在做什么

### 1. `Observability & Trace Store`

统一沉淀：

- Prompt
- 上下文包
- 工具调用
- 参数
- 输出
- Token
- 延迟
- 最终 Outcome

这块是后续做在线评测、离线回放、问题排查的基础。

### 2. `Eval Case Repository`

这里沉淀评测资产，而不是运行态数据。

主要包含三类：

- `Golden Cases`
- `Regression Cases`
- `Safety / Red Team Cases`

这意味着线上真实问题修复后，不是结束，而是要补回评测集。

### 3. `Online Evaluator`

它是运行时评分器，不负责分析业务，只负责判定结果质量。

通常会做：

- `LLM-as-a-judge`
- 规则评测
- 安全评测

在 `v6` 里，它不再隐含在治理层中，而是明确属于独立评测系统，只是运行时会被 `The Gauntlet` 调用。

### 4. `Offline Eval Runner`

这是生产级系统必须要有的一层。

它负责：

- 能力评测
- 回归评测
- 红队测试
- 大版本升级后的批量对比

如果没有这一层，系统每次改 Prompt、改模型、改路由、改上下文策略后，都只能靠人工感觉判断。

### 5. `Feedback Event Collector`

这是 `Feedback` 的真正来源汇合点。

它会统一收集：

- 用户纠错
- 审批通过 / 驳回
- 工单闭环结果
- 执行结果

所以从 `v6` 开始，反馈不再被理解成“只有执行后才有”，而是来自多个出口的真实世界信号。

### 6. `Failure Triage & Root Cause Analyzer`

这层的价值非常大，因为它决定了系统是不是“会改对地方”。

它要回答：

- 是意图识别错了？
- 还是上下文给少了？
- 还是知识没召回？
- 还是分析服务口径错了？
- 还是总结阶段幻觉？
- 还是评分器标准本身写得不够好？

### 7. `Optimization Router`

它不是简单把失败样本存起来，而是把问题分发给正确的优化入口。

在这版图里，主要回灌到：

- `Intent Router`
- `Context Engineering`
- `Memory Manager`
- `Shared Vector KB`
- `Python Rule Gate`
- `Profit Service`
- `Eval Case Repository`

如果后面继续细化，还可以继续扩到更多专业服务和安全策略模块。

## `v6` 的完整闭环怎么跑

你可以把这版系统理解成下面这条链：

1. 用户请求进入系统
2. 多 Agent 和分析服务产出结果
3. `The Gauntlet` 做运行时治理
4. `Online Evaluator` 参与上线前质量判断
5. 结果进入前端或审批执行
6. 运行过程和结果被写入 `Trace Store`
7. 用户纠错、审批驳回、工单闭环进入 `Feedback Event Collector`
8. 离线评测持续跑能力集、回归集、安全集
9. `Failure Triage` 对失败样本做分类归因
10. `Optimization Router` 把问题回灌到规则、上下文、记忆、知识库、分析服务和评测集

这才是真正意义上的：

`可观测 -> 可评测 -> 可归因 -> 可优化`

## 面试里可以怎么讲这一版

可以直接说：

“我们在 v6 把评测和反馈从原来的治理层、执行层里彻底拆出来，独立成了一个 Eval & Feedback System。这样系统不只是有一个 LLM Evaluator，也不只是记录用户纠错，而是形成了一条完整的生产闭环：Trace 采集、在线评测、离线回归、反馈收集、失败归因、优化路由。这样每次回答错了，我们不只是知道错了，而是知道错在意图、上下文、知识、服务还是总结阶段，并且能把问题回灌到正确模块。” 

如果再补一句，可以这样说：

“`The Gauntlet` 负责判断结果能不能放行，`Execution Layer` 负责动作怎么落地，`Eval & Feedback System` 负责系统怎么持续变好，这三层从 v6 开始边界就清楚了。” 
