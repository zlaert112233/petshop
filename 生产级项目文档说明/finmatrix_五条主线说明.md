# FinMatrix 五条主线说明

本文档用于从整体上理解 FinMatrix 生产级 Agent 系统的核心架构，不先陷入实现细节，而是先看清系统到底由哪几条主线组成、每条主线上有哪些模块、它们分别解决什么问题。

## 主线 1：入口与人机协同

```mermaid
flowchart LR
    L1["入口与人机协同"] --> FE["Vue Frontend"]
    L1 --> API["FastAPI API Layer"]
    L1 --> AC["Approval Center"]
```

这条主线解决的是“用户怎么进入系统、系统怎么把结果返回给用户、哪些动作需要人来确认”。

涉及模块：

- `Vue Frontend`
- `FastAPI API Layer`
- `Approval Center`

它们主要解决的问题：

- 用户如何提问、查看分析、查看工单、执行审批
- 后端如何通过 `REST / SSE` 稳定向前端返回分析结果和过程事件
- 高风险动作为什么不能直接执行，而是必须进入人工确认

你可以把这条线理解成：把业务请求安全地接进来，再把分析结果和待审批动作送回去。

## 主线 2：请求理解与任务编排

```mermaid
flowchart LR
    L2["请求理解与任务编排"] --> SS["Session Service"]
    L2 --> TS["Task Service"]
    L2 --> IR["Intent Router"]
    L2 --> LT["LLM Gateway / Semantic Translation"]
    L2 --> WF["Workflow Engine"]
    L2 --> ORCH["Orchestrator Agent"]
```

这条主线解决的是“用户说了一句话之后，系统到底怎么理解、怎么拆任务、怎么决定后面谁来做”。

涉及模块：

- `Session Service`
- `Task Service`
- `Intent Router`
- `LLM Gateway / Semantic Translation`
- `Workflow Engine`
- `Orchestrator Agent`

它们主要解决的问题：

- 这是不是追问、有没有上下文、当前会话里之前说过什么
- 这句话属于利润、库存、渠道、工单，还是无关问题
- 自然语言如何转成结构化任务和标准化参数
- 一个任务应该同步执行、异步执行，还是进入后台工作流
- 到底是只调用一个专业能力，还是要协调多个能力再统一汇总

你可以把这条线理解成：把“人话”变成“系统能执行的任务”。

## 主线 3：专业分析与动作执行

```mermaid
flowchart LR
    L3["专业分析与动作执行"] --> PA["Profit Analysis Agent"]
    L3 --> IA["Inventory Risk Agent"]
    L3 --> CA["Channel Diagnosis Agent"]
    L3 --> TA["Ticket Coordination Agent"]
    L3 --> SA["Summary Agent"]
    L3 --> PS["Profit Service"]
    L3 --> IS["Inventory Service"]
    L3 --> CS["Channel Service"]
    L3 --> TKS["Ticket Service"]
    L3 --> ALS["Alert Service"]
```

这条主线解决的是“真正的业务分析由谁做、真正的业务动作由谁执行”。

涉及模块：

- `Profit Analysis Agent`
- `Inventory Risk Agent`
- `Channel Diagnosis Agent`
- `Ticket Coordination Agent`
- `Summary Agent`
- `Profit Service`
- `Inventory Service`
- `Channel Service`
- `Ticket Service`
- `Alert Service`

它们主要解决的问题：

- 利润到底怎么算，亏损原因怎么拆解
- 库存还能卖几天，是否需要补货
- 渠道 `ROI / CVR` 为什么异常
- 是否应该发起工单、工单应该发给谁、触发什么动作
- 多个分析结果如何整合成用户能看懂、能决策的输出
- 哪些部分必须走确定性服务，而不能只依赖模型自由生成

你可以把这条线理解成：`Agent` 负责判断、协调、解释，`Service` 负责稳定计算和可靠执行。

## 主线 4：数据与知识供给

```mermaid
flowchart LR
    L4["数据与知识供给"] --> DQ["Data Ingestion & Data Quality"]
    L4 --> DWH["Data Warehouse / ODS / DM"]
    L4 --> PGDB["PostgreSQL"]
    L4 --> REDIS["Redis"]
    L4 --> OBJ["Object Storage"]
    L4 --> KR["Knowledge Retrieval / Vector KB"]
    L4 --> MS["Metric Semantic Layer"]
```

这条主线解决的是“系统到底依赖什么数据、什么知识、怎么算指标、这些数据和知识是否可信”。

涉及模块：

- `Data Ingestion & Data Quality`
- `Data Warehouse / ODS / DM`
- `PostgreSQL`
- `Redis`
- `Object Storage`
- `Knowledge Retrieval / Vector KB`
- `Metric Semantic Layer`

它们主要解决的问题：

- 抖音、天猫、ERP 等数据如何接入、清洗、校验和标准化
- 分析服务应该从哪里拿事实数据
- 会话、任务、审批、工单等事务数据存在哪里
- 缓存、队列、短期状态如何承载
- 快照、附件、导出文件如何存储
- SOP、指标口径、历史案例、工单模板等知识如何被检索
- “利润”“ROI”“可售天数”等核心指标如何统一定义和解释

你可以把这条线理解成：给整个系统提供事实数据底座、知识底座和指标定义底座。

## 主线 5：治理、校验与持续优化

```mermaid
flowchart LR
    L5["治理、校验与持续优化"] --> PG["Policy Guard"]
    L5 --> OV["Output Validator"]
    L5 --> OBS["Observability & Eval"]
    L5 --> FL["Feedback Learning Loop"]
```

这条主线解决的是“系统是否可控、是否能追踪、结果是否可靠、是否能持续优化”。

涉及模块：

- `Policy Guard`
- `Output Validator`
- `Observability & Eval`
- `Feedback Learning Loop`

它们主要解决的问题：

- 哪些问题允许回答、哪些工具允许调用、哪些动作必须拦截
- 模型输出是否符合结构化格式要求
- 整个调用链能不能追踪、排查、评估和控制成本
- 用户纠错、审批结果、工单处理结果能不能反哺系统能力

你可以把这条线理解成：让系统不是“能跑”，而是“可控、可观测、可改进”。

## 整体总结

从整体上看，这五条主线分别在承担不同角色：

- 前面一条线负责接入和人机交互
- 中间一条线负责理解请求和编排任务
- 后面一条线负责专业分析和动作执行
- 下面一条线负责提供数据、知识和指标口径
- 上面一条线负责治理、校验和持续优化

如果继续往下拆，最值得优先展开的是“主线 2：请求理解与任务编排”，因为它是整套系统的中枢，决定了系统后续到底调用哪些能力、如何组织执行路径，以及最终如何把自然语言请求转成稳定的生产任务。
