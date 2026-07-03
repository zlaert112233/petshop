# FinMatrix v5：上下文工程与记忆系统演进说明

这次 `v5` 的核心演进只有两个，但它们非常关键：

1. 把编排层里的 `Session Service` 升级成 `Context Engineering Layer`
2. 把原来隐含在会话/编排里的“记忆能力”拆成独立的 `Memory System`

这样做之后，整个系统会更接近真正的生产级 Agent，而不是“把历史消息直接拼给模型”的 Demo 形态。

## v5 架构图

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
        EJ["LLM Evaluator"]:::validation
        VR["Validated Result Router"]:::validation
        SA --> OV --> RG --> TC --> EJ --> VR
    end

    subgraph EXEC["7. 人机协同与执行层"]
        direction TB
        AC["Approval Center<br/>人工确认 / 任务派单 / 工单流转"]:::execute
        EXE["Deterministic Execution<br/>审批后执行外部动作"]:::execute
        FB["Feedback Learning Loop<br/>纠错 / 审批结果 / 工单闭环"]:::execute
        VR --> FE
        VR --> AC --> EXE
        EXE --> FB
    end

    subgraph DATA["8. 数据与基础设施层"]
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

    FB -. 优化意图规则 .-> IR
    FB -. 优化上下文策略 .-> CE
    FB -. 沉淀长期记忆 .-> MM
    FB -. 优化知识库 .-> SKB
    FB -. 回灌评测 .-> EJ
```

## 这次为什么要这样演进

### 1. `Session` 升级为 `Context Engineering`

`Session Service` 只适合保存“这个会话之前说过什么”，但在生产里真正决定模型回答质量的，不是“存了多少历史消息”，而是“这次请求到底给模型喂什么上下文”。

所以在 `v5` 里，它升级成 `Context Engineering Layer`，专门负责：

- 结合当前问题、上文、任务状态、用户画像，挑选真正有用的上下文
- 对长对话、长结果做压缩和摘要，避免上下文窗口失控
- 根据不同意图，装配不同的 Prompt 模板、输出 Schema、工具约束
- 把记忆、RAG、实时任务状态拼成一份当前请求专属的 `Context Pack`

它解决的核心问题不是“存消息”，而是“控制上下文进入模型的方式”。

### 2. 记忆系统单独拆出

如果把记忆继续混在会话服务或编排层里，会出现几个生产问题：

- 记忆读写策略无法统一，容易越写越乱
- 短期上下文、长期经验、用户偏好、任务轨迹混在一起，边界不清
- 后续做 TTL、压缩、召回、权限隔离会非常难
- 很难解释系统到底是“从哪里记住用户的”

所以 `v5` 把它单独抽成 `Memory System`，由 `Memory Manager` 统一管理，并拆成四类：

- `Working Memory`：当前对话短期工作记忆
- `Task Memory`：任务状态、工具调用轨迹、处理中间结果
- `User Memory`：角色、偏好、常看指标、可见范围
- `Episodic Memory`：历史案例、复盘结论、可复用经验

它解决的问题是“信息怎么沉淀、怎么检索、怎么衰减、怎么复用”。

## 上下文工程和记忆系统的边界

这两个概念很容易被混淆，但在生产里边界必须清楚：

- `Memory System` 负责“存什么、怎么取、保留多久、谁能看”
- `Context Engineering Layer` 负责“这次请求到底把哪些内容送进模型”

可以把它理解成：

- 记忆系统是仓库
- 上下文工程是拣货和装箱

没有记忆系统，上下文工程拿不到稳定材料；没有上下文工程，记忆系统里的内容也无法被高质量地送进模型。

## v5 各模块怎么理解

### 1. 入口与接入层

- `Vue Frontend`：承接对话、看板、审批、工单交互
- `FastAPI API Layer`：统一接口入口，负责认证、流式返回、限流
- `Policy Guard`：先做边界拦截，避免无关问题、越权问题、危险输入直接进入后续链路

### 2. 请求理解与编排控制层

- `Context Engineering Layer`：构建当前请求真正需要的上下文
- `Intent Router`：先做规则识别，不确定时再走轻量 LLM 分类
- `LLM Gateway / Semantic Translation`：统一模型调用出口，做模型路由和结构化转换
- `Task Service`：负责任务状态、幂等控制、Trace 对齐
- `Workflow Engine`：负责同步/异步/挂起/重试等执行状态机
- `Orchestrator Agent`：做任务拆解、能力编排、结果汇总策略

### 3. 记忆系统

- `Memory Manager`：统一负责记忆写入、召回、压缩、过期、权限隔离
- `Working Memory`：保存短时有效的会话工作状态
- `Task Memory`：保存任务轨迹、工具结果、处理中间态
- `User Memory`：保存用户偏好和分析习惯
- `Episodic Memory`：保存历史案例和可复用经验

### 4. 在线 RAG 与知识平台

- `Query Rewrite`：处理口语化表达、上下文指代、查询补全
- `Retriever + Reranker`：从知识库里召回并重排最相关内容
- `Agent Domain KB`：每个 Agent 专属的知识域
- `Shared Vector KB`：共享 SOP、制度、模板、案例
- `Metric Semantic Layer`：约束指标口径，避免“利润”“ROI”“可售天数”口径漂移

### 5. 专业 Agent 与分析服务层

- 各专业 `Agent` 负责判断、解释、协同
- 各 `Service` 负责确定性计算和稳定执行
- `Summary Agent` 负责把多路结果汇总成对用户可读、可执行的答案

### 6. 结果校验与治理漏斗

- `Pydantic Output Validator`：先校验结构化输出格式
- `Python Rule Gate`：再校验业务硬规则
- `Trajectory Check`：检查工具链路和轨迹是否异常
- `LLM Evaluator`：最后做内容层质量评估
- `Validated Result Router`：只有通过漏斗的结果才允许进入前端或审批执行

### 7. 人机协同与执行层

- `Approval Center`：高风险动作必须人工确认
- `Deterministic Execution`：审批通过后由代码执行，而不是让模型直接落动作
- `Feedback Learning Loop`：把纠错、审批结果、工单闭环重新反馈回系统

### 8. 数据与基础设施层

- `PostgreSQL`：任务、工单、审批、记忆元数据等结构化存储
- `Redis`：短期状态、工作流缓存、限流、快速会话态
- `Vector DB`：知识向量与语义记忆存储
- `Object Storage`：文档快照、附件、导出结果
- `Data Warehouse / ODS / DM`：承接业务事实数据与分析底座
- `Data Ingestion & Data Quality`：保证源数据接入和质量可控

## 你可以怎么向面试官解释这一版

可以直接用这句：

“我们后面把原来的 Session Service 升级成了 Context Engineering Layer，因为在生产里真正重要的不是保存聊天记录，而是控制本次请求到底送什么上下文进模型。同时我们把 Memory 拆成独立系统，单独管理短期记忆、任务记忆、用户记忆和经验记忆，这样多轮追问、角色个性化、历史案例复用和长期优化才真正可做。” 

如果面试官继续追问，再补一句：

“简单说，Memory 负责沉淀，Context Engineering 负责装配；一个解决‘存什么’，一个解决‘喂什么’。” 
