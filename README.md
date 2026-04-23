# 案例15：企业级财务数据整合与分析 Agent

> **项目特色**：
> 本项目是一个**完整的端到端 AI Agent 应用**，涵盖了从数据整合、智能分析、可视化展示到人机协同决策的全链路。它取材于真实的电商企业咨询案例，演示如何让 Agent 真正解决跨系统、高精度的财务分析难题。

---

## 🎯 项目概述

### 核心功能
| 功能模块 | 说明 |
| :--- | :--- |
| **经营驾驶舱** | 实时 KPI 卡片（GMV、净利润、退货率）、趋势图表、动态智能预警 |
| **智能归因 (Copilot)** | 自然语言对话分析，实时思维链展示，支持复杂的跨数据源查询 |
| **任务工单** | 人机协同审批，Agent 建议 → 用户确认 → 自动执行 |
| **数据源状态** | 可视化展示多数据源连接状态，支持原始数据预览 |

### 技术栈
- **后端框架**: Python + FastAPI + LangGraph 1.0
- **前端界面**: 单文件 HTML + TailwindCSS + Chart.js + marked.js
- **大模型**: 支持 OpenRouter（Claude、GPT-4o、DeepSeek 等）
- **数据存储**: SQLite (ERP) + JSON (外部 API 模拟)

---

## 📁 项目结构

```
案例15-财务数据分析/
├── app/
│   ├── main.py          # FastAPI 服务入口 + 流式事件处理
│   ├── graph.py         # LangGraph Agent 定义 + 工具绑定
│   └── tools.py         # 6个核心工具函数
├── data/
│   ├── douyin_data.json # 抖音渠道数据 (模拟外部 API)
│   ├── tmall_data.json  # 天猫渠道数据 (模拟外部 API)
│   └── erp.db           # ERP 成本数据 (SQLite)
├── 财务数据整合与分析Agent.html  # 完整前端界面 (单文件)
├── requirements.txt
├── .env                 # 环境变量配置
└── README.md
```

---

## 🔧 核心工程逻辑

### 1. LangGraph Agent 架构 (`app/graph.py`)

```mermaid
graph TD
    User[用户提问] --> Reasoner[🧠 推理节点]
    Reasoner -->|需要数据| Tools[🛠️ 工具节点]
    Tools -->|返回结果| Reasoner
    Reasoner -->|完成分析| Response[📊 结构化回答]
    
    subgraph 工具集
        T1[get_douyin_campaign_data<br>查抖音数据]
        T2[get_tmall_sales_data<br>查天猫数据]
        T3[get_product_cost_structure<br>查 ERP 成本]
        T4[calculate_sku_net_profit<br>精确利润核算]
        T5[list_available_skus<br>列出所有 SKU]
        T6[create_feishu_ticket<br>创建工单]
    end
```

**关键代码片段**：
```python
# 状态定义 - 使用 add_messages 确保消息追加而非覆盖
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# 工具绑定 - 6个核心工具
tools = [
    get_tmall_sales_data,      # 天猫数据查询
    get_douyin_campaign_data,  # 抖音数据查询 (返回汇总)
    get_product_cost_structure,# ERP 成本查询
    calculate_sku_net_profit,  # 精确利润计算 (避免LLM幻觉)
    list_available_skus,       # SKU 列表查询 (解决ID不匹配问题)
    create_feishu_ticket       # 工单创建 (人机协同)
]

# 图编译 - 带持久化记忆
graph = builder.compile(checkpointer=MemorySaver())
```

### 2. 流式事件处理 (`app/main.py`)

后端通过 **Server-Sent Events (SSE)** 实时推送 Agent 的思考过程：

```python
async for event in agent_app.astream_events(inputs, config=config, version="v1"):
    kind = event["event"]
    
    if kind == "on_chat_model_stream":      # LLM Token 流
        yield f"data: {json.dumps({'type': 'token', 'content': content})}\n\n"
    
    elif kind == "on_tool_start":           # 工具调用开始
        yield f"data: {json.dumps({'type': 'tool_start', 'tool': tool_name, 'input': params})}\n\n"
    
    elif kind == "on_tool_end":             # 工具返回结果
        yield f"data: {json.dumps({'type': 'tool_end', 'tool': tool_name, 'output': result})}\n\n"
```

### 3. 人机协同机制 (Human-in-the-loop)

```
┌─────────────────────────────────────────────────────────────┐
│  Agent 分析发现亏损                                          │
│      ↓                                                      │
│  输出 [CONFIRM_ACTION] 格式的工单建议                        │
│      ↓                                                      │
│  前端解析 → 渲染确认按钮卡片                                  │
│      ↓                                                      │
│  用户点击 [确认发送]                                         │
│      ↓                                                      │
│  前端组装完整信息 → 发送给 Agent                              │
│      ↓                                                      │
│  Agent 调用 create_feishu_ticket 工具                        │
│      ↓                                                      │
│  工单创建成功 → 更新任务工单列表                              │
└─────────────────────────────────────────────────────────────┘
```

**关键设计**：
- Agent 输出特定格式：`[CONFIRM_ACTION]...[/CONFIRM_ACTION]`
- 前端解析格式并渲染交互按钮
- 备用检测：当 Agent 用自然语言询问时，也能智能识别并显示按钮

### 4. 数据源汇总优化

**问题**：原始抖音数据返回所有记录，导致 LLM 上下文过大、响应慢

**解决方案**：`get_douyin_campaign_data` 返回汇总数据
```python
return {
    "date_range": "2025-10-20 to 2025-10-20",
    "total_gmv": 1430739.77,
    "total_orders": 23860,
    "total_ad_fee": 428845.55,
    "return_rate": 29.9,
    "ad_fee_ratio": 30.0,
    "top_sku_by_gmv": "sku_cat_001"
}
```

---

## 🎬 演示场景

### 场景一：抖音渠道亏损分析

**用户输入**：
> "帮我分析一下为什么昨天抖音渠道GMV虽然高，但是显示亏损？具体数据是多少？"

**Agent 行为链路**：
1. 调用 `get_douyin_campaign_data` → 获取抖音汇总数据
2. 调用 `list_available_skus` → 获取所有 SKU 列表
3. 调用 `get_product_cost_structure` → 查询主推 SKU 的成本
4. 调用 `calculate_sku_net_profit` → 精确计算净利润

**分析结果**：
| 指标 | 数值 | 状态 |
|------|------|------|
| GMV | ¥143 万 | - |
| 广告费占比 | 30% | 🔴 过高 |
| 退货率 | 29.9% | 🔴 严重超标 |
| 净利率 | -39.65% | 🔴 严重亏损 |

**人机协同**：Agent 自动弹出工单确认卡片，用户点击确认后发送至运营部。

---

### 场景二：库存告急预警

**用户输入**：
> "检查一下猫粮经典款的库存情况，按目前的销量还能撑几天？"

**Agent 分析**：
- 当前库存：50,000 件
- 日均销量：~20,000 件
- 可支撑天数：**2.5 天** ⚠️

**预警行动**：建议创建供应链紧急工单，通知备货。

---

## 🖥️ 前端界面特色

### 经营驾驶舱
- **KPI 卡片**：GMV、净利润、退货率、库存周转（带涨跌指示）
- **趋势图表**：7日 GMV/利润走势、渠道利润占比饼图
- **智能预警**："一键巡检" 动态生成预警卡片
- **数据源状态栏**：点击可预览原始数据

### 智能归因 (Copilot)
- **快捷场景按钮**：一键发起常见分析任务
- **实时思维链**：展示工具调用过程和参数/结果
- **Markdown 渲染**：表格、列表、加粗等格式美化
- **确认按钮卡片**：Agent 建议工单时自动渲染

### 任务工单
- **工单列表**：显示所有待处理/已完成工单
- **状态徽章**：导航栏显示待办数量
- **操作按钮**：标记完成、删除

---

## 🚀 快速开始

### 环境要求
- Python 3.9+
- 支持 OpenRouter / OpenAI 兼容 API

### 安装步骤

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **配置环境变量**
   创建 `.env` 文件：
   ```env
   # 推荐使用 Claude 系列模型（响应快、Tool Calling 支持好）
   model_name=anthropic/claude-sonnet-4.5
   openrouter_api_key=sk-or-v1-xxxxxx
   ```

3. **启动服务**
   ```bash
   python app/main.py
   ```

4. **访问界面**
   打开浏览器访问 `http://localhost:8000`

---

## 💡 核心设计亮点

### 1. 确定性计算 vs LLM 幻觉
- **问题**：LLM 做加减乘除容易出错
- **方案**：`calculate_sku_net_profit` 工具承担所有数值计算

### 2. SKU ID 自动发现
- **问题**：Agent 不知道数据库中的真实 SKU ID
- **方案**：`list_available_skus` 工具 + System Prompt 明确指引

### 3. 日期上下文感知
- **问题**：Agent 不知道数据的时间范围
- **方案**：System Prompt 明确告知 "昨天 = 2025-10-20"

### 4. 人机协同的前端兜底
- **问题**：LLM 不一定严格遵循输出格式
- **方案**：正则匹配 + 自然语言关键词检测双重机制

### 5. 流式思维链
- **实现**：后端 SSE + 前端实时渲染
- **效果**：用户可观察 Agent 的完整推理过程

---

## 📚 延伸学习

- **LangGraph 官方文档**: https://langchain-ai.github.io/langgraph/
- **Human-in-the-loop 模式**: 参考 `graph.py` 中的 `interrupt_before` 配置
- **多 Agent 协作**: 可扩展为财务 Agent + 供应链 Agent 协同

---


