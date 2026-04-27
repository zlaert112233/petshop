# FinMatrix 财务数据整合与分析 Agent

FinMatrix 是一个面向宠物电商经营场景的 AI Agent 演示项目。它把抖音、天猫和 ERP 成本/库存数据接入同一个分析流程中，让用户可以通过自然语言追问经营异常、利润亏损、库存周转和工单处理建议。

项目由两部分组成：

- 前端：Vue 3 + Vite，负责仪表盘、AI 聊天、流式 Markdown 输出、数据预览和工单确认。
- 后端：FastAPI + LangGraph，负责 SSE 流式聊天接口、Agent 编排、工具调用和数据查询。

## 架构图

```mermaid
flowchart TB
  User[用户] --> Frontend[Vue 前端应用]

  subgraph Front["front/ 前端"]
    Frontend --> Dashboard[DashboardView<br/>经营驾驶舱]
    Frontend --> Copilot[CopilotView<br/>AI 分析对话]
    Frontend --> Tickets[TicketsView<br/>工单列表]
    Copilot --> ChatStream[useChatStream<br/>SSE 读取 + 本地打字队列]
    ChatStream --> Markdown[StreamingMarkdown<br/>Incremark 流式 Markdown 渲染]
    Frontend --> Client[api/client.js<br/>HTTP API 封装]
  end

  Client -->|POST /api/chat| APIChat[FastAPI /api/chat]
  Client -->|GET /api/scan-alerts| Alerts[FastAPI /api/scan-alerts]
  Client -->|GET /api/data-preview| Preview[FastAPI /api/data-preview]

  subgraph Backend["app/ 后端"]
    APIChat --> EventStream[event_stream<br/>SSE 输出 token/tool/error]
    EventStream --> Graph[LangGraph agent_app]
    Graph --> Reasoner[reasoner 节点<br/>LLM + Prompt + Tools]
    Reasoner --> ToolCondition{是否需要工具?}
    ToolCondition -->|是| ToolNode[ToolNode<br/>执行业务工具]
    ToolNode --> Reasoner
    ToolCondition -->|否| FinalAnswer[最终回答]
  end

  subgraph Tools["app/tools.py 业务工具"]
    ToolNode --> Tmall[get_tmall_sales_data]
    ToolNode --> Douyin[get_douyin_campaign_data]
    ToolNode --> SKU[list_available_skus]
    ToolNode --> Cost[get_product_cost_structure]
    ToolNode --> Profit[calculate_sku_net_profit]
    ToolNode --> TicketTool[create_feishu_ticket]
  end

  subgraph Data["data/ 演示数据"]
    Tmall --> TmallJson[tmall_data.json]
    Douyin --> DouyinJson[douyin_data.json]
    SKU --> ERP[erp.db]
    Cost --> ERP
  end

  EventStream -->|SSE data: token| ChatStream
  EventStream -->|SSE data: tool_start/tool_end| ChatStream
  FinalAnswer --> EventStream
```

## AI 对话流转逻辑

```mermaid
sequenceDiagram
  participant U as 用户
  participant V as Vue 前端
  participant F as FastAPI /api/chat
  participant G as LangGraph Agent
  participant T as Tools
  participant D as Data

  U->>V: 输入经营/库存/利润问题
  V->>F: POST /api/chat
  F->>G: astream_events(messages)
  G->>G: reasoner 判断是否需要工具
  alt 需要查询业务数据
    G->>T: 调用工具
    T->>D: 读取 JSON / SQLite
    D-->>T: 返回业务数据
    T-->>G: 返回工具结果
    G->>G: 基于工具结果继续分析
  end
  G-->>F: 流式输出 AI token
  F-->>V: SSE token/tool_start/tool_end
  V->>V: 本地逐字打字队列
  V->>V: Incremark 流式渲染 Markdown
  V-->>U: 展示分析结论/表格/工单确认卡片
```

## 项目逻辑说明

### 1. 前端如何工作

前端入口是 `front/src/App.vue`，页面分成三个主要视图：

- `DashboardView`：经营驾驶舱，展示 GMV、净利润、退款率、库存周转等指标，并可以触发预设问题进入 AI 分析。
- `CopilotView`：AI 对话页，负责展示用户消息、AI 流式回答、工具调用过程和确认工单卡片。
- `TicketsView`：工单页，展示用户确认后产生的待处理工单。

AI 对话的核心逻辑在 `front/src/composables/useChatStream.js`：

1. 用户发送问题。
2. 前端调用 `openChatStream()` 请求 `/api/chat`。
3. 前端读取后端 SSE 流。
4. 收到 `token` 后先放入本地 typewriter 队列。
5. 队列按字符逐个更新 `markdownText`。
6. `StreamingMarkdown.vue` 使用 `@incremark/vue` 边接收文本边渲染 Markdown。
7. 如果 AI 输出 `[CONFIRM_ACTION]`，前端会解析成确认卡片，用户确认后再发送创建工单请求。

### 2. 后端如何工作

后端入口是 `app/main.py`，主要接口有：

- `/api/chat`：AI 聊天 SSE 流式接口。
- `/api/scan-alerts`：扫描演示数据并返回经营预警。
- `/api/data-preview`：返回抖音、天猫、ERP 演示数据预览。
- `/`：返回后端服务状态。

`/api/chat` 内部会调用 `agent_app.astream_events()`，把 LangGraph 事件转成前端能消费的 SSE 消息：

- `token`：AI 输出文字片段。
- `tool_start`：工具开始调用。
- `tool_end`：工具返回结果。
- `error`：异常信息。

后端现在也会在控制台打印 AI 输出日志：

- `AI TOKEN`：每个模型 token。
- `AI OUTPUT FULL`：本轮完整 AI 回答。

这可以帮助判断问题到底来自模型输出，还是来自前端 Markdown 渲染。

### 3. LangGraph Agent 如何决策

Agent 编排在 `app/graph.py`：

1. `AgentState` 保存对话消息。
2. `reasoner` 节点接收用户问题和历史消息。
3. LLM 根据系统提示词判断是否需要业务工具。
4. 如果需要工具，LangGraph 进入 `tools` 节点。
5. `ToolNode` 执行 `app/tools.py` 中注册的工具。
6. 工具结果回到 `reasoner`。
7. LLM 基于真实数据生成最终回答。

这个流程的关键点是：利润、库存、SKU 等关键业务数据不让模型凭空编造，而是通过工具查询和计算。

### 4. 工具层负责什么

`app/tools.py` 提供业务工具：

| 工具 | 作用 |
| --- | --- |
| `get_tmall_sales_data` | 查询天猫销售数据 |
| `get_douyin_campaign_data` | 汇总抖音 GMV、广告费、退款等数据 |
| `list_available_skus` | 列出 ERP 中可用 SKU |
| `get_product_cost_structure` | 查询商品成本、物流成本和库存 |
| `calculate_sku_net_profit` | 计算净利润和成本拆解 |
| `create_feishu_ticket` | 模拟创建企业工单 |

工具读取的数据来自 `data/`：

- `douyin_data.json`：抖音渠道演示数据。
- `tmall_data.json`：天猫渠道演示数据。
- `erp.db`：ERP 成本和库存 SQLite 数据。

## 目录结构

```text
.
├── app/
│   ├── main.py              # FastAPI 入口、SSE 流式接口、预警/数据预览接口
│   ├── graph.py             # LangGraph Agent 编排、模型和工具绑定
│   ├── tools.py             # 数据查询、利润核算、工单创建工具
│   ├── pyproject.toml       # 后端 uv 依赖配置
│   └── uv.lock              # 后端依赖锁文件
├── data/
│   ├── douyin_data.json     # 抖音演示数据
│   ├── tmall_data.json      # 天猫演示数据
│   └── erp.db               # ERP 成本和库存数据
├── front/
│   ├── src/
│   │   ├── api/             # 前端 API 请求封装
│   │   ├── components/      # Sidebar、流式 Markdown、确认卡片等组件
│   │   ├── composables/     # useChatStream、useTickets 等组合逻辑
│   │   ├── views/           # Dashboard、Copilot、Tickets 页面
│   │   └── utils/           # Agent 动作解析工具
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   └── init_sample_data.py  # 初始化演示数据
├── tests/
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── README.md
```

## 环境变量

复制示例文件并填写模型 API Key：

```powershell
copy .env.example .env
```

示例：

```env
model_name=deepseek-chat
openrouter_api_key=your_api_key
OPENAI_API_BASE=https://api.deepseek.com/v1
```

`.env` 已被 Git 和 Docker build context 排除，不要提交真实密钥。

## 初始化演示数据

首次启动前执行：

```powershell
python scripts\init_sample_data.py
```

如需覆盖已有数据：

```powershell
python scripts\init_sample_data.py --force
```

## 本地启动

### 1. 启动后端

```powershell
cd F:\code\petshop\pet-ecommerce-agent
python scripts\init_sample_data.py
cd app
uv sync --locked
uv run uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

接口文档：

```text
http://127.0.0.1:8001/docs
```

### 2. 启动前端

```powershell
cd F:\code\petshop\pet-ecommerce-agent\front
npm install
npm run dev
```

前端地址：

```text
http://127.0.0.1:5173
```

Vite 会把 `/api/*` 代理到后端。

## Docker 启动

```powershell
cd F:\code\petshop\pet-ecommerce-agent
docker compose up -d --build
```

访问：

```text
http://localhost
```

API 文档：

```text
http://localhost/docs
```

Docker 中：

- `frontend-builder`：构建 Vue 前端。
- `frontend`：Nginx 托管前端静态资源，并代理 `/api/`。
- `backend`：运行 FastAPI 服务。

## 主要接口

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| `/` | GET | 后端服务状态 |
| `/api/chat` | POST | Agent SSE 流式聊天接口 |
| `/api/scan-alerts` | GET | 扫描经营预警 |
| `/api/data-preview` | GET | 返回数据源预览 |

`/api/chat` 请求体示例：

```json
{
  "message": "检查一下 Deep Sea Fish Oil Cat Food - Classic 的库存情况，按目前的销量还能撑几天？",
  "thread_id": "default_thread"
}
```

## 常见问题

### 8000 端口无法启动

Windows 上如果 `0.0.0.0:8000` 被占用或权限受限，可以换成回环地址和新端口：

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### DeepSeek thinking mode 报 `reasoning_content`

项目在 `app/graph.py` 中通过：

```python
extra_body={"thinking": {"type": "disabled"}}
```

关闭 thinking mode，避免多轮工具调用时要求回传 DeepSeek 私有字段。

### Markdown 流式渲染出现异常文本

前端使用 `@incremark/vue` 进行流式 Markdown 渲染。由于默认 blockquote 组件不能处理引用块内的列表，项目新增了 `IncremarkBlockquoteRenderer.vue`，避免把内部节点类型如 `list` 直接显示到页面上。
