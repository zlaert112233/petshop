# FinMatrix 生产级架构详细说明 v6

本文档用于系统化说明 FinMatrix 在 `v6` 阶段的生产级目标架构。

这份文档不是单纯解释 Mermaid 图，而是从工程视角说明：

- 这个系统为什么要这样分层
- 每一层在解决什么问题
- 各模块之间如何协作
- 当前项目和目标生产架构之间是什么关系
- 这套架构为什么更适合真实企业落地

## 一、先定义一下 FinMatrix 是什么

FinMatrix 的定位不是通用聊天机器人，也不是一个只靠 Prompt 的问答 Demo。

它的目标是成为一个面向电商内部运营场景的 `智能分析与协同决策系统`，主要服务于：

- 财务分析
- 利润核算
- 库存风险识别
- 渠道异常诊断
- 运营预警
- 工单协同
- 人机联合处理

它的本质不是“回答问题”，而是：

`把业务问题转成可执行的分析任务，再把分析结果转成可确认、可追踪、可优化的系统输出`

所以这个系统一定不能停留在：

- 模型自由发挥
- Prompt 堆规则
- 前端展示一个回答

而必须演进成：

- 有任务编排
- 有专业能力分工
- 有确定性分析服务
- 有知识和记忆支撑
- 有评测反馈闭环
- 有审批执行链路

这就是 `v6` 架构存在的意义。

## 二、v6 架构的总体目标

`v6` 的总体目标可以概括成一句话：

`把 FinMatrix 从“能跑的分析 Agent”，演进成“可控、可评测、可协同、可持续优化的生产级多模块系统”。`

这一版重点解决 6 个核心问题：

1. 用户的问题怎么被正确理解，而不是只靠 Prompt 猜
2. 分析过程怎么拆成专业能力，而不是都塞给一个大模型
3. 模型上下文怎么管理，而不是无限拼接聊天记录
4. 结果怎么校验和治理，而不是直接放给用户
5. 动作怎么由人确认并执行，而不是模型直接落动作
6. 系统怎么通过评测和反馈持续变好，而不是靠感觉迭代

## 三、v6 的整体分层

`v6` 可以分成 9 层。

### 1. 入口与接入层

包含：

- `Vue Frontend`
- `FastAPI API Layer`
- `Policy Guard`

这一层解决的是：

- 用户如何进入系统
- 请求如何稳定进入后端
- 哪些请求必须在最前面被拦截

它是整个系统的入口闸门。

### 2. 请求理解与编排控制层

包含：

- `Context Engineering Layer`
- `Intent Router`
- `LLM Gateway / Semantic Translation`
- `Task Service`
- `Workflow Engine`
- `Orchestrator Agent`

这一层解决的是：

- 用户到底在问什么
- 这是不是追问
- 上下文应该怎么装配
- 后面该调哪些能力
- 任务应该同步执行还是异步执行

这一层是系统的“中控大脑”。

### 3. 记忆系统

包含：

- `Memory Manager`
- `Working Memory`
- `Task Memory`
- `User Memory`
- `Episodic Memory`

这一层解决的是：

- 什么信息值得被记住
- 记住多久
- 下次什么时候能被取出来
- 任务轨迹和用户偏好如何沉淀

它不是简单会话缓存，而是独立的记忆平台。

### 4. 在线 RAG 与知识平台

包含：

- `Query Rewrite`
- `Retriever + Reranker`
- `Agent Domain KB`
- `Shared Vector KB`
- `Metric Semantic Layer`

这一层解决的是：

- 系统如何找到和当前问题最相关的知识
- 各专业 Agent 的知识边界怎么定义
- 指标口径怎么统一

它负责给模型和分析服务“补脑”，但不是替代事实计算。

### 5. 专业 Agent 集群与分析服务层

包含：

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

这一层解决的是：

- 谁负责利润分析
- 谁负责库存风险分析
- 谁负责渠道异常诊断
- 谁负责工单建议与动作协调
- 哪些能力必须由确定性代码承担

这是系统的业务分析核心。

### 6. 结果校验与治理漏斗 The Gauntlet

包含：

- `Pydantic Output Validator`
- `Python Rule Gate`
- `Trajectory Check`
- `Validated Result Router`

这一层解决的是：

- 输出结构合不合规
- 业务硬规则过不过
- 推理和工具轨迹有没有异常
- 这个结果该不该放出去

它的角色是“上线前最后一道质量门”。

### 7. 人机协同与执行层

包含：

- `Approval Center`
- `Deterministic Execution`
- `Work Order Closure / Execution Outcome`

这一层解决的是：

- 哪些动作必须人工确认
- 审批后如何执行外部动作
- 执行结果如何沉淀成闭环

它负责把分析结果真正转成业务动作。

### 8. Eval & Feedback System

包含：

- `Observability & Trace Store`
- `Eval Case Repository`
- `Online Evaluator`
- `Offline Eval Runner`
- `Feedback Event Collector`
- `Failure Triage & Root Cause Analyzer`
- `Optimization Router`

这一层解决的是：

- 系统怎么知道自己做得好不好
- 错在什么地方
- 改完后到底有没有变好

它是生产级 Agent 真正拉开差距的地方。

### 9. 数据与基础设施层

包含：

- `Data Ingestion & Data Quality`
- `Data Warehouse / ODS / DM`
- `PostgreSQL`
- `Redis`
- `Object Storage`
- `Vector DB`

这一层解决的是：

- 事实数据从哪里来
- 结构化状态存哪里
- 短期状态存哪里
- 向量知识和语义记忆存哪里
- 文档、快照、评测报告放哪里

它是全系统的底座。

## 四、这九层背后的五条主线

如果从业务运行角度看，`v6` 其实可以被压缩成五条主线。

### 主线 1：请求接入与边界控制

涉及：

- Frontend
- API Layer
- Policy Guard

解决的问题是：

- 用户请求怎么安全进入系统
- 无关问题、越权问题、Prompt 注入问题怎么挡在最前面

### 主线 2：请求理解与任务编排

涉及：

- Context Engineering
- Intent Router
- Task Service
- Workflow Engine
- Orchestrator Agent

解决的问题是：

- 这句话属于哪类业务问题
- 要不要结合上下文
- 是单点分析还是多能力协同

### 主线 3：专业分析与业务执行

涉及：

- 专业 Agent
- 分析 Service
- Summary Agent
- Approval / Execution

解决的问题是：

- 事实分析由谁完成
- 结论如何汇总
- 动作如何落地

### 主线 4：知识、记忆与数据供给

涉及：

- Memory System
- RAG
- Metric Semantic Layer
- Data Infra

解决的问题是：

- 数据是否可信
- 知识是否可用
- 指标口径是否统一
- 系统是否有历史感知能力

### 主线 5：治理、评测与持续优化

涉及：

- The Gauntlet
- Eval & Feedback System

解决的问题是：

- 结果是否可控
- 过程是否可追踪
- 错误能否归因
- 系统能否持续变好

## 五、v6 的核心运行链路

如果从一次真实请求出发，`v6` 的主链路可以分成 10 步。

### 第一步：用户发起请求

用户在前端发起一个问题，例如：

`为什么抖音 ROI 不差，但利润还是很低？`

请求先进入 `Vue Frontend`，再通过 `FastAPI API Layer` 进入后端。

### 第二步：边界检查

`Policy Guard` 会先判断：

- 这是不是电商经营分析相关问题
- 有没有越权风险
- 有没有恶意输入或明显的 Prompt 注入风险

只有通过这一层，才进入后续编排。

### 第三步：上下文工程与意图识别

`Context Engineering Layer` 会收集当前可用上下文，包括：

- 当前用户问题
- 会话摘要
- 任务状态
- 历史偏好
- 可用知识

随后 `Intent Router` 判断它属于：

- 利润分析
- 库存风险
- 渠道诊断
- 工单动作

如果规则层不能高置信判断，再由轻量 LLM 分类器兜底。

### 第四步：任务编排

`Orchestrator Agent` 根据意图和任务状态决定：

- 是否只调用一个专业能力
- 是否需要多个专业能力并行协作
- 是否需要后续进入审批流

这一层不是做最终分析，而是做任务拆解和能力调度。

### 第五步：专业分析执行

例如在“利润低但 ROI 不差”的问题上，系统可能会调：

- `Profit Analysis Agent`
- `Channel Diagnosis Agent`
- `Profit Service`
- `Channel Service`

其中：

- `Agent` 负责解释、推理、归因
- `Service` 负责确定性计算、数据加工、稳定逻辑

这一步的目标是把“自然语言问题”变成“可验证的结构化分析结果”。

### 第六步：结果汇总

各专业能力产出的中间结果，最终由 `Summary Agent` 汇总成统一答案。

这个答案必须同时满足：

- 用户能看懂
- 有证据支撑
- 可进入校验链路

### 第七步：治理漏斗校验

结果进入 `The Gauntlet`：

- `Pydantic Output Validator` 校验结构化格式
- `Python Rule Gate` 校验硬规则
- `Trajectory Check` 校验工具和过程轨迹
- `Validated Result Router` 决定结果流向

如果结果通过，就可以：

- 直接展示给用户
- 或者进入审批/执行链路

### 第八步：人机协同与动作执行

如果这次结果涉及高风险动作，例如：

- 创建紧急工单
- 通知某部门介入
- 发起某类自动化动作

就进入：

- `Approval Center`
- `Deterministic Execution`
- `Work Order Closure`

模型不能直接落动作，动作必须由规则化代码和人工审批共同控制。

### 第九步：Trace、评测和反馈沉淀

在整个运行过程中，系统会把：

- Prompt
- 上下文包
- 工具调用
- 中间结果
- 最终结果
- Token / 延迟 / 错误

沉淀到 `Observability & Trace Store`。

同时，来自以下来源的反馈会被统一收集：

- 用户纠错
- 审批驳回
- 工单闭环结果
- 执行 outcome

### 第十步：失败归因与优化回灌

`Failure Triage & Root Cause Analyzer` 会判断问题出在：

- 意图识别
- 上下文工程
- 知识召回
- 分析服务
- 总结阶段
- 评测标准

然后 `Optimization Router` 把问题回灌到对应模块，例如：

- 更新意图规则
- 优化上下文策略
- 补知识库
- 修分析服务
- 扩评测集

这就是 `v6` 真正的闭环能力。

## 六、为什么 v6 要这样拆

这一版架构的核心思想是：

`把不稳定的部分交给 Agent，把必须稳定的部分交给工程系统。`

具体来说：

- 意图理解、归因解释、总结表达这些部分，模型更有优势
- 利润核算、库存计算、规则校验、审批执行这些部分，必须由确定性服务承担

如果不这样拆，会出现几个问题：

- 模型说得像对，但实际上算错
- 工具调了很多，但过程不可控
- 用户纠错后，系统不知道怎么改
- 每次升级 Prompt 或模型，都只能靠人工感觉判断好坏

所以 `v6` 的架构不是为了“看起来复杂”，而是为了把系统从 Demo 变成工程系统。

## 七、各模块的边界理解

### `Intent Router` 和 `Orchestrator Agent` 的区别

- `Intent Router` 解决的是：这是什么问题
- `Orchestrator Agent` 解决的是：这个问题后面该怎么做

前者是分类，后者是编排。

### `Memory System` 和 `Context Engineering` 的区别

- `Memory System` 解决的是：存什么、怎么取、保留多久
- `Context Engineering` 解决的是：这次请求到底给模型喂什么

前者是仓库，后者是拣货和装箱。

### `RAG` 和 `Analysis Service` 的区别

- `RAG` 提供知识、规则、口径、案例
- `Analysis Service` 提供事实计算和稳定逻辑

RAG 不能替代分析服务，知识也不能替代计算。

### `The Gauntlet` 和 `Eval & Feedback System` 的区别

- `The Gauntlet` 解决的是：这次结果现在能不能放行
- `Eval & Feedback System` 解决的是：系统长期来看做得好不好、该怎么优化

前者偏运行时治理，后者偏持续质量工程。

### `Approval Center` 和 `Deterministic Execution` 的区别

- `Approval Center` 决定是否允许动作发生
- `Deterministic Execution` 决定动作如何被稳定执行

一个负责授权，一个负责落地。

## 八、v6 和当前代码仓库的关系

这一点在对外讲项目时非常重要。

当前仓库并不是 `v6` 全量落地后的代码，而是：

`基于单 Agent + 工具调用 + 前后端交互的现有项目，进一步抽象和演进出的生产级架构目标。`

也就是说：

- 当前项目已经有前端交互
- 已经有 FastAPI 接口
- 已经有领域拦截
- 已经有 LangGraph 工具编排
- 已经有工单确认雏形

但：

- 专业 Agent 还没有完全拆开
- Context Engineering 还是弱化版本
- Memory 还是偏会话态
- RAG 还没有真正接上
- Eval & Feedback 还是架构设计阶段

所以最合理的讲法不是“我们已经全做完”，而是：

`当前项目实现了可运行的分析 Copilot 核心链路，并以此为基础，设计出了面向生产落地的 v6 演进架构。`

这样的表述最稳，也最可信。

## 九、v6 这套架构的真实价值

它的价值主要体现在 5 个方面。

### 1. 可控

系统不会因为模型波动，就直接把错误动作落下去。

### 2. 可解释

每个结果都能回看：

- 用了什么上下文
- 调了什么工具
- 为什么得到这个结论

### 3. 可治理

结果不是“生成完就结束”，而是有规则门、审批门、执行门。

### 4. 可演进

系统不是靠“改 Prompt 试试看”，而是通过评测和反馈闭环持续优化。

### 5. 可落地

它能和企业真实的：

- 工单系统
- 审批流
- 数据仓库
- 监控系统
- 知识库

真正结合起来。

## 十、如果对外只讲一句话，应该怎么讲

可以直接这样说：

`FinMatrix v6 是一套面向电商内部运营分析的生产级 Agent 架构，它以请求理解与任务编排为中枢，以专业分析服务为核心，以上下文工程、记忆系统和在线 RAG 作为知识支撑，以治理漏斗、人机审批和评测反馈系统保证结果可靠、动作可控、系统可持续优化。`

如果再简化一点，可以说：

`这不是一个纯 Prompt Agent，而是一套把分析、校验、审批、执行、评测、优化串成闭环的生产级智能分析系统。`

## 十一、最适合面试时的讲述顺序

建议按下面顺序讲：

1. 先讲项目目标
2. 再讲五条主线
3. 再讲一次请求的完整运行链路
4. 再讲为什么要拆 Agent 和 Service
5. 最后讲 Eval & Feedback System 为什么是生产关键

这样会比一上来按文件或按技术名词逐个讲，更像真正理解系统的人。
